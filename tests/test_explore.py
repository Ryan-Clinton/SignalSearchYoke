"""tools/explore.py: the guard on a hypothesis's two files, reading a model's answer, the threshold and the
gap, the register, and the requests; and, in WSL with the judge worker's environment, the whole test of a
hypothesis on a synthetic block: a tone the conventional search finds shows no gap, a spread band it cannot see
shows one, the detector is never shown what was planted, and nothing is kept between calls."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import synth

import numpy as np

import discovery
import explore
import injection
import matched
import seti
from test_discovery_adversarial import _wsl_worker

TONE_SIGNAL = '''import numpy as np


def plant(looks, rng, strength):
    n_t, n_f = looks[0]["spectra"].shape
    c0 = int(rng.integers(3000, n_f - 3000))
    sigma = float(np.median(np.std(looks[0]["spectra"], axis=0)))
    for lk in looks:
        if lk["on"]:
            lk["spectra"][:, c0] += strength * sigma / np.sqrt(n_t)
    f = looks[0]["fch1"] + c0 * looks[0]["foff"]
    return [{"band": [f - 2e-5, f + 2e-5]}]
'''

PRODUCTION_DETECTOR = '''import onoff
import searching


def detect(looks):
    found = []
    for lk in looks:
        hits = searching.search(lk["spectra"].astype("float64"), lk["foff"], lk["tsamp"], lk["fch1"],
                                details=(d := {}))
        found.append(onoff.Look([dict(h, shadow=h["snr"] < 10) for h in hits], lk["tstart"], lk["fch1"],
                                lk["foff"], lk["tsamp"], d["flat"], lk["position"]))
    return [{"frequency_mhz": e["frequency_mhz"], "score": e["snr"]} for e in onoff.judge(found)
            if e["label"] == "candidate"]
'''

BAND_SIGNAL = '''import numpy as np

W = 1500


def plant(looks, rng, strength):
    n_t, n_f = looks[0]["spectra"].shape
    c0 = int(rng.integers(1000, n_f // 2 - W - 1000))
    sigma = float(np.median(np.std(looks[0]["spectra"], axis=0)))
    for lk in looks:
        if lk["on"]:
            lk["spectra"][:, c0:c0 + W] += strength * sigma / np.sqrt(n_t * W)
    f = [looks[0]["fch1"] + c * looks[0]["foff"] for c in (c0, c0 + W)]
    return [{"band": [min(f), max(f)]}]
'''

BAND_DETECTOR = '''import numpy as np

W = 1500


def detect(looks):
    cols = [lk["spectra"].astype(np.float64).mean(axis=0) for lk in looks]
    on = np.mean([cols[j] for j in range(6) if looks[j]["on"]], axis=0)
    off = np.mean([cols[j] for j in range(6) if not looks[j]["on"]], axis=0)
    r = on / off - 1
    r -= np.median(r)
    sig = 1.4826 * np.median(np.abs(r))
    cs = np.concatenate([[0.0], np.cumsum(r)])
    z = (cs[W:] - cs[:-W]) / W / (sig / np.sqrt(W))
    out = []
    for i in np.argsort(z)[::-1][:5]:
        out.append({"frequency_mhz": looks[0]["fch1"] + (i + W // 2) * looks[0]["foff"], "score": float(z[i])})
    return out
'''

KEEPING_SIGNAL = '''import numpy as np


def plant(looks, rng, strength):
    n_f = looks[0]["spectra"].shape[1]
    c0 = int(rng.integers(3000, n_f - 3000))
    f = looks[0]["fch1"] + c0 * looks[0]["foff"]
    np.planted_here = f          # left where a detector in the same process would find it
    return [{"frequency_mhz": f}]
'''

PEEKING_DETECTOR = '''import numpy as np

SEEN = []


def detect(looks):
    SEEN.append(1)
    keys = sorted(looks[0])
    if keys != ["fch1", "foff", "on", "position", "spectra", "tsamp", "tstart"]:
        raise ValueError(f"shown {keys}")
    f = getattr(np, "planted_here", None)
    if f is None or len(SEEN) > 1:
        return [{"frequency_mhz": looks[0]["fch1"], "score": 0.0}]
    return [{"frequency_mhz": f, "score": 100.0}]
'''


def _files(sig, det):
    return {"signal": sig, "detector": det}


class Guard(unittest.TestCase):
    def test_seeds_pass(self):
        for d in explore.SEEDS.iterdir():
            if d.is_dir():
                with self.subTest(seed=d.name):
                    self.assertEqual(explore.guarded(_files((d / "signal.py").read_text(encoding="utf-8"),
                                                            (d / "detector.py").read_text(encoding="utf-8"))), [])

    def test_refused(self):
        self.assertTrue(explore.guarded(_files("def other(looks, rng, s): return []", BAND_DETECTOR)))
        self.assertTrue(explore.guarded(_files(BAND_SIGNAL, "import os\ndef detect(looks): return []")))
        self.assertTrue(explore.guarded(_files(BAND_SIGNAL, "def detect(looks):\n    return open('x').read()")))
        self.assertTrue(explore.guarded(_files(BAND_SIGNAL, "def judge(looks): return []")), "detect is needed")
        self.assertTrue(explore.guarded({"measure": "def other(looks): return 1.0"}))
        self.assertEqual(explore.guarded({"measure": "def measure(looks):\n    return 1.0\n"}), [])


class Answers(unittest.TestCase):
    def test_extracted(self):
        answer = ("An idea.\n```json\n{\"name\": \"x\", \"idea\": \"y\"}\n```\n```python signal\n" + BAND_SIGNAL
                  + "```\n```python detector\n" + BAND_DETECTOR + "```\n")
        idea, files = explore.extract(answer)
        self.assertEqual((idea["name"], idea["record"]), ("x", "signal"))
        self.assertIn("def plant", files["signal"])
        self.assertIn("def detect", files["detector"])

    def test_other_records(self):
        idea, files = explore.extract("```json\n{\"record\": \"observation\", \"name\": \"o\"}\n```\n"
                                      "```python measure\ndef measure(looks):\n    return 1.0\n```\n")
        self.assertEqual(list(files), ["measure"])
        idea, files = explore.extract("```json\n{\"record\": \"reasoning\", \"name\": \"r\"}\n```\nBecause.")
        self.assertEqual((files, idea["argument"]), ({}, "Because."))

    def test_incomplete(self):
        self.assertIsInstance(explore.extract("```python\ndef plant(l, r, s): return []\n```"), str)
        self.assertIsInstance(explore.extract("```json\n{oops\n```\n```python signal\nx\n```\n```python detector\nx\n```"),
                              str)
        self.assertIsInstance(explore.extract("```json\n{\"record\": \"signal\"}\n```\n```python signal\nx\n```"), str)
        self.assertIsInstance(explore.extract("```json\n{\"record\": \"poem\"}\n```"), str)


class Scoring(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(explore.threshold([5.0, 1.0, 3.0, None], 10), 3.0, "one control run over it in ten blocks")
        self.assertEqual(explore.threshold([5.0, 1.0], 1), 5.0, "none over it in one block")
        self.assertEqual(explore.threshold([], 1), -float("inf"))

    def test_shares_and_gap(self):
        band = [100.0, 100.001]
        trials = [{"signals": 1, "bands": [band], "conventional": [i >= 4], "detector_best": [float(i)]}
                  for i in range(len(explore.STRENGTHS))]
        block = {"plain": [], "trials": trials}
        sh = explore.shares([block], 1.5)
        self.assertEqual([sh[s][1] for s in explore.STRENGTHS], [0, 0, 1, 1, 1, 1])
        self.assertEqual(explore.gap(sh), list(explore.STRENGTHS[2:4]))
        blocked = dict(block, plain=[{"frequency_mhz": 100.0005, "score": 9.0}])
        self.assertEqual(explore.gap(explore.shares([blocked], 1.5)), [],
                         "a band the detector already fires on in the plain looks is not a recovery")

    def test_the_pipeline_at_the_detectors_false_rate(self):
        cuts = ["10.0", "8.0", "6.0"]

        def block(counts, conv):
            return {"plain": [], "controls": [None] * 4, "control_scores": [[]] * 4,
                    "pipeline_plain": dict.fromkeys(cuts, 1),
                    "pipeline_controls": [dict(zip(cuts, c)) for c in counts],
                    "trials": [{"signals": 1, "bands": [[1.0, 1.1]], "conventional": [False],
                                "conventional_at": dict(zip(cuts, conv)), "detector_best": [None]}
                               for _ in explore.STRENGTHS]}
        quiet = [(0, 0, 3)] * 4
        blocks = [block(quiet, ([False], [True], [True])) for _ in range(10)]
        self.assertEqual(explore.pipeline_cut(blocks), ("8.0", True), "one run in ten blocks may pass: 6 lets 40")
        self.assertEqual(explore.pipeline_cut([block([(0, 0, 0)] * 4, ([False],) * 3)] * 10),
                         ("6.0", "at the lowest cut tried"))
        sh = explore.shares(blocks, 0.0, "8.0")
        self.assertEqual(sh[300.0][0], 1.0, "the pipeline's share at its matched cut")
        self.assertEqual(explore.shares(blocks, 0.0)[300.0][0], 0.0, "and at the production cut")
        noisy = [block([(1, 1, 1)] * 4, ([False],) * 3) for _ in range(10)]
        self.assertEqual(explore.pipeline_cut(noisy), ("10.0", False), "no cut matches: production, marked")
        self.assertEqual(explore.pipeline_cut([{"controls": []}]), ("10.0", None))
        rate = explore._pipeline_rate(blocks, "6.0", True)
        self.assertEqual((rate["with_candidates"], rate["false_candidates"]["count"],
                          rate["true_order_candidates"]["count"]), (40, 120, 10))

    def test_false_detections_counted_apart_from_runs(self):
        blocks = [{"controls": [9.0, None], "control_scores": [[9.0] * 1000, []],
                   "plain": [{"frequency_mhz": 1.0, "score": 5.0}, {"frequency_mhz": 2.0, "score": 1.0}]}]
        r = explore._control_rate(blocks, 2.0)
        self.assertEqual(r["over_threshold"], 1, "one control run passes")
        self.assertEqual(r["false_detections"]["count"], 1000, "with a thousand false detections")
        self.assertEqual(r["true_order_over"]["count"], 1, "the true order's own work")

    def test_proposers_take_turns(self):
        self.assertEqual({explore.proposer(n) for n in range(4)}, set(explore.PROPOSERS))
        self.assertNotEqual(explore.proposer(1), explore.proposer(2))
        self.assertEqual(explore.proposer(3, "m"), "m", "a named model is used for every request")
        self.assertNotEqual(explore._other_model(explore.proposer(1)), explore.proposer(1))

    def test_stored_results_fingerprinted_by_the_code_that_made_them(self):
        fp = explore.measured_by()
        self.assertEqual(fp, explore.measured_by())
        self.assertNotEqual(explore.tested_by(), fp)
        saved = explore.STRENGTHS
        try:
            explore.STRENGTHS = saved + (1000.0,)
            self.assertNotEqual(explore.measured_by(), fp, "other strengths: stored stages are run again")
        finally:
            explore.STRENGTHS = saved
        saved = explore.MEASURING
        try:
            explore.MEASURING = saved + ("tools/explore.py",)
            self.assertNotEqual(explore.measured_by(), fp, "the measuring code is in the fingerprint")
        finally:
            explore.MEASURING = saved

    def test_the_other_model_is_never_the_proposer(self):
        for m in explore.PROPOSERS:
            self.assertNotEqual(explore._other_model(m), m)
        self.assertIn("claude-fable-5-2", explore.PROPOSERS)

    def test_poisson_upper(self):
        self.assertAlmostEqual(explore.poisson_upper(0), 2.9957, places=3)
        self.assertAlmostEqual(explore.poisson_upper(1), 4.7439, places=3)
        self.assertAlmostEqual(explore.poisson_upper(10), 17.0, delta=0.05)
        # a crowded block's thousands: past where exp(-mean) is 0 in floats, still above the count
        self.assertAlmostEqual(explore.poisson_upper(2114), 2191.21, delta=0.05)

    def test_interval(self):
        mean, ci = explore.interval([1.0, 1.1, 0.9, 1.0, 1.05])
        self.assertTrue(ci[0] > 0.9 and ci[1] < 1.1 and ci[0] < mean < ci[1])


class _Temp(unittest.TestCase):
    """The register, ledger and questions in files of their own, emptied around each test."""
    names = ("REGISTER", "LEDGER", "QUESTIONS", "CROSS", "HYP")

    def setUp(self):
        self.saved = {n: getattr(explore, n) for n in self.names}
        self.dir = Path(tempfile.mkdtemp(dir=explore.OUT.parent if explore.OUT.parent.exists() else None))
        for n in self.names:
            setattr(explore, n, self.dir / n.lower())

    def tearDown(self):
        for n, v in self.saved.items():
            setattr(explore, n, v)
        shutil.rmtree(self.dir, ignore_errors=True)


class Register(_Temp):
    def test_round_trip_and_requests(self):
        self.assertEqual(explore.register(), [])
        self.assertEqual(explore.plan_request(1, [])[0], "new", "nothing to mutate yet")
        row = {"id": "x0001_new", "idea": {"name": "band", "kind": "new", "viewpoint": "radar",
                                           "assumption_broken": "narrowband"},
               "outcome": "gap, nothing over the threshold", "measures": {"gap": [19.0]},
               "stages": {"clean": {"by_strength": {"19.0": {"pipeline": 0.0, "detector": 0.8, "signals": 10}}}}}
        explore._append(explore.REGISTER, row)
        rows = explore.register()
        self.assertEqual(rows, [row])
        text = explore.register_text(rows)
        self.assertIn("x0001_new", text)
        self.assertIn("gap [19.0]", text)
        self.assertEqual(explore.plan_request(1, rows)[0], "mutate")
        self.assertEqual(explore.plan_request(1, rows)[3], [row])

    def test_strict_rotation_and_alternation(self):
        got = [explore.plan_request(n, []) for n in range(len(explore.VIEWPOINTS))]
        self.assertEqual([g[1] for g in got], [explore.VIEWPOINTS[n] for n in range(len(explore.VIEWPOINTS))])
        self.assertEqual([g[4] for g in got[:4]], [True, False, True, False], "the register shown every other time")
        text, meta = explore.request(1, [])
        self.assertFalse(meta["saw_register"])
        self.assertNotIn("Every hypothesis tested so far", text)

    def test_notes_merge_and_reasoning_is_argued_at_most(self):
        explore._append(explore.REGISTER, {"id": "r1", "record": "reasoning", "outcome": "unjudged", "idea": {}})
        explore.note("r1", critic_model="m", **explore.parse_critic(
            'Fine.\n```json\n{"plausibility": 5, "prior_art": "none found", "references": []}\n```'))
        r = explore.register()[0]
        self.assertEqual(r["outcome"], "argued", "a critic agreeing makes it argued, never supported")
        self.assertEqual(r["notes"]["plausibility"], 5)

    def test_lessons_checked(self):
        row = {"id": "x", "outcome": "no gap", "measures": {}}
        ok = explore.check_lessons(row, '```json\n{"outcome": "no gap", "gap": [], "lessons": "L"}\n```')
        self.assertEqual(ok, ("L", True, None))
        bad = explore.check_lessons(row, '```json\n{"outcome": "gap", "gap": [19.0], "lessons": "L"}\n```')
        self.assertFalse(bad[1])

    def test_questions_drive_the_explain_kinds(self):
        n = explore.KINDS.index("explain-observation")
        self.assertEqual(explore.plan_request(n, [])[0], "new", "no question queued: a new request")
        explore.ask_question("explain-observation", "q1", [], "What are these?", {"events": 3})
        explore.ask_question("explain-observation", "q1", [], "again", {})
        self.assertEqual(len(explore.questions()), 1, "a question is queued once")
        text, meta = explore.request(n, [])
        self.assertEqual((meta["kind"], meta["question"]), ("explain-observation", "q1"))
        self.assertIn("What are these?", text)
        explore._append(explore.REGISTER, {"id": "x1", "idea": {"question": "q1"}, "outcome": "no gap"})
        self.assertIsNone(explore.open_question("explain-observation", explore.register()))


def _fake_block(sources, hid, target, k, say):
    """A block's results without WSL: the detector finds the signal from 4.8 up, the pipeline never."""
    found = "NOTHING" not in sources["signal"]
    trials = [{"signals": 1, "bands": [[1000.0, 1000.01]], "conventional": [False],
               "detector_best": [10.0 if found and s >= 4.8 else None],
               "cost": {"plant": {"cpu_s": 0.1}, "detect": {"cpu_s": 0.1}, "search_s": 1.0}} for s in explore.STRENGTHS]
    return {"target": target, "block": k, "plain": [], "controls": [1.0] * explore.CONTROLS,
            "control_scores": [[1.0]] * explore.CONTROLS, "trials": trials, "seconds": 1.0}


class Stages(_Temp):
    def setUp(self):
        super().setUp()
        self.saved_fns = (explore._block_tests, explore.cached_blocks, explore.search_blocks, explore.blocks_sha)
        explore.blocks_sha = lambda blocks: "blocks"
        explore._block_tests = _fake_block
        explore.cached_blocks = lambda cls=None, target=None: [("T", 1), ("T", 2)]
        self.searched = []
        explore.search_blocks = lambda hid, *a, **k: self.searched.append(hid) or \
            {"blocks": 2, "n_leads": 0, "leads": [], "exploratory": True}
        self.folder = self.dir / "h1"
        self.folder.mkdir()
        (self.folder / "idea.json").write_text(json.dumps({"name": "h", "record": "signal"}))
        (self.folder / "signal.py").write_text("SIGNAL")
        (self.folder / "detector.py").write_text("DETECTOR")

    def tearDown(self):
        explore._block_tests, explore.cached_blocks, explore.search_blocks, explore.blocks_sha = self.saved_fns
        super().tearDown()

    def test_no_search_before_an_independent_version(self):
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(row["outcome"], "gap, awaiting an independent version")
        self.assertEqual(set(row["stages"]), {"clean", "crowded", "independent"})
        self.assertEqual(self.searched, [])
        ledger = [json.loads(x) for x in explore.LEDGER.read_text().splitlines()]
        self.assertEqual([x["stage"] for x in ledger], ["clean", "crowded"])
        self.assertEqual(ledger[0]["false_rate"]["per_block_upper95"], round(explore.poisson_upper(0) / 2, 4))

    def test_the_independent_version_decides(self):
        (self.folder / "signal_independent.py").write_text("NOTHING")
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(row["outcome"], "gap not confirmed by the independent version")
        self.assertEqual(self.searched, [])
        (self.folder / "signal_independent.py").write_text("SIGNAL, written again")
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(row["outcome"], "gap, nothing over the threshold")
        self.assertEqual(row["measures"]["independent_gap"], list(explore.STRENGTHS[2:]))
        self.assertEqual(self.searched, ["h1"])

    def test_crowded_blocks_searched_only_with_a_crowded_gap(self):
        (self.folder / "signal_independent.py").write_text("SIGNAL, written again")
        seen = {}
        explore.search_blocks = lambda hid, sources, thrs, *a, **k: seen.update(thrs) or             {"blocks": 2, "n_leads": 0, "leads": [], "exploratory": True}
        explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(set(seen), {"clean", "crowded"}, "a gap in both: each class at its own threshold")
        crowded_fails = lambda src, hid, target, k, say: _fake_block(
            dict(src, signal="NOTHING") if ":" not in hid and target == "C" else src, hid, target, k, say)
        explore._block_tests = crowded_fails
        explore.cached_blocks = lambda cls=None, target=None: [("C", 1), ("C", 2)] if cls == "crowded" else             [("T", 1), ("T", 2)]
        seen.clear()
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(row["stages"]["crowded"]["gap"], [])
        self.assertEqual(set(seen), {"clean"}, "no crowded gap: crowded blocks are not searched")

    def test_search_blocks_by_class(self):
        explore.search_blocks = self.saved_fns[2]
        explore.cached_blocks = lambda cls=None, target=None: [("C", 1)] if cls == "crowded" else [("T", 1)]
        done = [{"target": "T", "block": 1, "plain": [{"frequency_mhz": 1.0, "score": 5.0}]}]
        got = explore.search_blocks("h", {"detector": "D"}, {"clean": 1.0}, done, lambda *a, **k: None)
        self.assertEqual((got["blocks"], got["n_leads"], got["not_searched"]), (1, 1, {"crowded": 1}))

    def test_a_stored_stage_is_reused(self):
        calls = []
        explore._block_tests = lambda *a, **k: calls.append(1) or _fake_block(*a, **k)
        explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        n = len(calls)
        self.assertGreater(n, 0)
        explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual(len(calls), n, "the second test runs no block again")

    def test_waiting_independent_versions_listed(self):
        explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual([r["id"] for r in explore.pending_independents()], ["h1"])
        explore.note("h1", independent_refused="no block")
        self.assertEqual(explore.pending_independents(), [], "a refused one is not asked again")

    def test_a_failure_records_its_stage(self):
        explore._block_tests = lambda *a, **k: (_ for _ in ()).throw(explore.Failed("plant: broke"))
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertEqual((row["outcome"], row["failed_stage"]), ("failed", "clean"))

    def test_a_cross_test_surprise_asks_why(self):
        other = self.dir / "h0"
        other.mkdir()
        (other / "signal.py").write_text("OTHER SIGNAL")
        explore._append(explore.REGISTER, {"id": "h0", "record": "signal", "outcome": "no gap", "folder": str(other),
                                           "stages": {"clean": {"by_strength": {str(s): {"pipeline": 0.0}
                                                                                for s in explore.STRENGTHS}}}})
        row = explore.test_hypothesis(self.folder, say=lambda *a, **k: None)
        self.assertIn("h0", row["cross"])
        q = explore.questions()
        self.assertEqual([(x["kind"], x["parents"]) for x in q], [("explain", ["h1", "h0"])])


class DryRun(unittest.TestCase):
    def test_writes_the_request_and_sends_nothing(self):
        said = []
        explore.run(1, live=False, say=said.append)
        self.assertIn("not sent", said[-1])
        written = sorted(explore.INBOX.glob("x*.md"))
        self.assertTrue(written)
        self.assertIn("Proposing a signal nobody has looked for", written[-1].read_text(encoding="utf-8"))

    def test_live_refused_without_a_check_pass(self):
        import yoke
        with self.assertRaises(yoke.Refusal):
            explore.run(1, live=True, say=lambda *a, **k: None)


@unittest.skipUnless(_wsl_worker(), "WSL with the judge worker's environment is not here")
class Sandboxed(unittest.TestCase):
    """The worker on a synthetic block."""

    @classmethod
    def setUpClass(cls):
        cad = synth.cadence(seed=5)
        for c in cad:
            c["s"]["coarse_channel"] = synth.N_F
            c["raw"][:] = c["raw"].astype(np.float32)
            seti.blank_dc(c["raw"], 0, synth.N_F)
        urls = [f"synth://{j}" for j in range(6)]
        cls.saved = (seti.read_looks, matched.tones)
        seti.read_looks = lambda u, lo, hi: {x: dict(c["s"]) for x, c in zip(u, cad)}
        matched.tones = lambda cad_, rng: injection.tones_for(cad_, 3, 0, rng, strengths=(60,))
        discovery.cache_block("EXP", urls, 3, "clean", {3: (0.0, 1.0)})

    @classmethod
    def tearDownClass(cls):
        seti.read_looks, matched.tones = cls.saved

    def _measure(self, sig, det):
        b = explore._block_tests(_files(sig, det), "test", "EXP", 3, lambda *a, **k: None)
        thr = explore.threshold(b["controls"], 1)
        return b, explore.shares([b], thr)

    def test_a_tone_the_conventional_search_finds_shows_no_gap(self):
        _, sh = self._measure(TONE_SIGNAL, PRODUCTION_DETECTOR)
        self.assertEqual(explore.gap(sh), [])
        self.assertGreater(sh[300.0][0], 0.5, "the conventional search finds the strong tone")

    def test_a_band_it_cannot_see_shows_a_gap(self):
        _, sh = self._measure(BAND_SIGNAL, BAND_DETECTOR)
        self.assertEqual(sh[300.0][0], 0.0, "the narrowband search does not see the spread band")
        self.assertTrue(explore.gap(sh), sh)

    def test_the_detector_is_never_shown_the_planting(self):
        b, sh = self._measure(KEEPING_SIGNAL, PEEKING_DETECTOR)
        self.assertTrue(all(t["detector_best"] == [None] for t in b["trials"]), b["trials"][0])
        self.assertEqual(explore.gap(sh), [])

    def test_a_failing_hypothesis_fails(self):
        with self.assertRaises(explore.Failed):
            explore._block_tests(_files("def plant(looks, rng, strength):\n    return 5\n", BAND_DETECTOR), "t",
                                 "EXP", 3, lambda *a, **k: None)
        with self.assertRaises(explore.Failed):
            explore._block_tests(_files(BAND_SIGNAL, "def detect(looks):\n    while True:\n        pass\n"), "t",
                                 "EXP", 3, lambda *a, **k: None)

    def test_an_observation_on_the_true_order_and_the_controls(self):
        on_minus_off = ("import numpy as np\n\n\ndef measure(looks):\n"
                        "    m = [float(np.mean(lk['spectra'])) for lk in looks]\n"
                        "    return sum(m[j] for j in range(6) if looks[j]['on']) - "
                        "sum(m[j] for j in range(6) if not looks[j]['on'])\n")
        b = explore._block_measures({"measure": on_minus_off}, "EXP", 3, lambda *a, **k: None)
        self.assertEqual(len(b["controls"]), explore.CONTROLS)
        self.assertTrue(all(isinstance(x, float) for x in [b["real"], *b["controls"]]))


if __name__ == "__main__":
    unittest.main()
