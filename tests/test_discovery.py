"""tools/discovery.py on a synthetic cadence: a block cached and loaded back
exactly, the production cadence test scored through it, a candidate that
keeps nothing scoring nothing, and the sealed blocks used once. No archive
is read: the web read is replaced by synth's looks."""
import json
import os
import shutil
import unittest

import synth

import numpy as np

import discovery
import injection
import matched
import onoff
import seti
import yoke


def _never(looks):
    return [dict(e, label="interference") for e in onoff.judge(looks)]


def _in(judge):
    return lambda cad, searched: discovery.InProcess(judge, cad, searched)


class Discovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cad = synth.cadence(seed=3)
        for c in cls.cad:       # as a read from the archive gives them: one coarse channel, its DC bin blanked
            c["s"]["coarse_channel"] = synth.N_F
            c["raw"][:] = c["raw"].astype(np.float32)       # the files hold float32
            seti.blank_dc(c["raw"], 0, synth.N_F)
        cls.urls = [f"synth://{j}" for j in range(6)]
        cls.saved = (seti.read_looks, matched.tones)
        seti.read_looks = lambda urls, lo, hi: {u: dict(c["s"]) for u, c in zip(urls, cls.cad)}
        matched.tones = lambda cad, rng: injection.tones_for(cad, 6, 0, rng, strengths=(60,))
        discovery.cache_block("SYNTH", cls.urls, 1, "clean", {1: (0.0, 1.0)})

    @classmethod
    def tearDownClass(cls):
        seti.read_looks, matched.tones = cls.saved

    def test_loaded_back_exactly(self):
        _, cad, _, _, _ = discovery.load_block("SYNTH", 1)
        for a, b in zip(cad, self.cad):
            np.testing.assert_array_equal(a["raw"], b["raw"])

    def test_a_reference_copy_is_read_by_chunk_and_kept_apart(self):
        seen, read = [], seti.read_looks

        def spy(urls, lo, hi):
            seen.append(os.environ.get("SSY_DC_BY_CHUNK"))
            return read(urls, lo, hi)
        seti.read_looks = spy
        before = os.environ.get("SSY_DC_BY_CHUNK")
        d = discovery.OUT / "check_blocks" / "SYNTH-001"
        try:
            self.assertTrue(discovery.cache_block("SYNTH", self.urls, 1, "clean", {1: (0.0, 1.0)}, d=d,
                                                  dc_by_chunk=True))
        finally:
            seti.read_looks = read
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(seen, ["1"])
        self.assertEqual(os.environ.get("SSY_DC_BY_CHUNK"), before)      # put back as it was
        # one coarse channel of synth.N_F: its middle is not a 2^20 chunk's
        self.assertTrue(discovery.dc_rules_differ("SYNTH", 1))

    def test_cached_once(self):
        self.assertFalse(discovery.cache_block("SYNTH", self.urls, 1, "clean", {1: (0.0, 1.0)}))

    def test_production_test_finds_the_planted(self):
        got = discovery.score_block("SYNTH", 1, _in(onoff.judge), "real", "published")
        n = len(json.loads((discovery._dir("SYNTH", 1) / "block.json").read_text(encoding="utf-8"))["tones"])
        self.assertGreater(n, 0)
        self.assertEqual(got["refused"], 0)
        for how in ("open", "production_rules"):
            with self.subTest(how=how):
                self.assertEqual(sorted(got[how]["false"]), sorted(matched.CUTS_OURS))
                self.assertEqual(len(got[how]["tones"]), n)
                self.assertGreaterEqual(sum(t[10] == "recovered" for t in got[how]["tones"]), n - 1)

    def test_keeping_nothing_scores_nothing(self):
        got = discovery.score_block("SYNTH", 1, _in(_never), "real", "published")
        for how in ("open", "production_rules"):
            self.assertTrue(all(v == 0 for v in got[how]["false"].values()))
            self.assertFalse(any(t[10] == "recovered" for t in got[how]["tones"]))

    def test_matched_cut_and_score(self):
        tones = [{c: "recovered" for c in matched.CUTS_OURS}, {c: None for c in matched.CUTS_OURS}]
        quiet = {"class": "clean", "false": {c: 0 for c in matched.CUTS_OURS}, "tones": tones}
        loud = {"class": "crowded", "false": {c: 5 for c in matched.CUTS_OURS}, "tones": tones}
        ok = discovery.session_score([quiet, dict(quiet, **{"class": "crowded"})], {"clean": 1, "crowded": 1})
        real = dict(quiet, true_order={c: 5 for c in matched.CUTS_OURS})
        self.assertIsNone(discovery.session_score([real, real], {"clean": 1, "crowded": 1})["cut"],
                          "the true order's own false rate counts towards the matched cut")
        self.assertEqual(ok["cut"], "8")
        self.assertEqual(ok["share"], 0.5)
        bad = discovery.session_score([quiet, loud], {"clean": 1, "crowded": 1})
        self.assertIsNone(bad["cut"])
        self.assertIsNone(bad["share"])
        self.assertEqual(discovery.overall({"a": ok, "b": bad}), [1, 0.25, -2.5])

    def test_extra_events_on_the_planted_looks(self):
        rec, cad, _, _, _ = discovery.load_block("SYNTH", 1)
        tones = rec["tones"]

        def at(t, df=0.0, dd=0.0):
            f = matched.where(cad, t, 0)[1] + df
            return (f, t["drift"] + dd, f, 0)
        one_each = [at(t) for t in tones]
        self.assertEqual(discovery.planted_extra(cad, tones, one_each, []), 0)
        sprayed = one_each + [at(tones[0], dd=x) for x in (0.2, 0.4, -0.2)]
        self.assertEqual(discovery.planted_extra(cad, tones, sprayed, []), 3, "every guess past one a signal counts")
        far = (min(matched.where(cad, t, 0)[1] for t in tones) - 0.5, 0.0, None, 0)
        far = (far[0], 0.0, far[0], 0)
        self.assertEqual(discovery.planted_extra(cad, tones, one_each + [far], []), 1, "an event near no signal")
        self.assertEqual(discovery.planted_extra(cad, tones, one_each + [far], [far]), 0,
                         "interference the plain looks also have is counted there, not here")

    def test_quick_stage_blocks(self):
        def plan(n):
            return {"blocks": {str(k): ("clean" if k % 2 else "crowded") for k in range(n)},
                    "of": {"clean": 1, "crowded": 1}}
        plans = {"A": plan(30), "B": plan(24)}
        quick = discovery.quick_plans(plans)
        self.assertEqual(sum(len(p["blocks"]) for p in quick.values()), 20)
        for target, p in quick.items():
            for cls in ("clean", "crowded"):
                self.assertEqual(sum(c == cls for c in p["blocks"].values()), 5, (target, cls))
            self.assertEqual(p["of"], plans[target]["of"])
        self.assertEqual(discovery.quick_plans({"A": plan(4)})["A"]["blocks"], plan(4)["blocks"],
                         "fewer than five a class: all of them")

    def test_quick_and_full_fingerprints_differ(self):
        two = discovery._dir("SYNTH", 2)
        if not two.exists():
            shutil.copytree(discovery._dir("SYNTH", 1), two)
        full = {"SYNTH": {"blocks": {"1": "clean", "2": "clean"}, "of": {"clean": 1, "crowded": 1}}}
        quick = discovery.quick_plans(full, per_class=1)
        self.assertNotEqual(discovery.experiment(full, "published", "chronological")[0],
                            discovery.experiment(quick, "published", "chronological")[0])

    def test_scored_blocks_reused_not_run_again(self):
        block = discovery.score_block("SYNTH", 1, _in(onoff.judge), "chronological", "published")
        back = discovery._cut_keys(json.loads(json.dumps(block)))
        self.assertEqual(back, block, "a scored block read back from JSON is the same block")
        calls = []

        def make(cad, searched):
            calls.append(1)
            return discovery.InProcess(onoff.judge, cad, searched)
        plans = {"SYNTH": {"blocks": {"1": "clean"}, "of": {"clean": 1, "crowded": 1}}}
        sessions, per = discovery.evaluate(plans, make, say=lambda *a, **k: None, planting="published",
                                           done={"SYNTH": {1: back}})
        self.assertEqual(calls, [])
        self.assertEqual(per["SYNTH"], [back])

    def test_sealed_used_once(self):
        discovery.OUT.mkdir(parents=True, exist_ok=True)
        (discovery.OUT / "sealed.jsonl").write_text(json.dumps({"sha": "x"}) + "\n", encoding="utf-8")
        try:
            with self.assertRaises(yoke.Refusal):
                discovery.final(__file__)
        finally:
            (discovery.OUT / "sealed.jsonl").unlink()


if __name__ == "__main__":
    unittest.main()
