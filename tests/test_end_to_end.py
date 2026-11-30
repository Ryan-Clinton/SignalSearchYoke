"""tools/end_to_end.py on synthetic records (docs/end-to-end.md): the draw by class alone with turbo_checks' blocks
left out, the paired difference and its interval, the reading as the protocol fixes it, each pipeline's matched cut
on the false candidates left, a turboSETI event's members found among its hits, and a block record refused when it
is another block's, incomplete or made by other versions. Nothing here reads the archive."""
import synth  # noqa: F401  (first: the tests' own data folder)

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import end_to_end as e2e  # noqa: E402

NONE = staticmethod(lambda pv, own=(): [])
CUTS = [str(c) for c in e2e.cuts()]


def signal(i, kept_o=True, kept_t=False, found=True):
    return {"x0": 1000.0 + 26 * i, "drift": 0.1 * (i % 5), "s_in": 30, "bin": i % 5,
            "at": {c: {"ours": {"found": found, "kept": kept_o, "verdict": "unexplained, weak" if kept_o else
                                "likely interference (indicated: crowding)"},
                       "turbo": {"found": found, "kept": kept_t, "verdict": "unexplained, weak" if kept_t else
                                 "likely interference (indicated: crowding)"}} for c in CUTS}}


def block(b, n=110, left_o=0, left_t=0, kept_o=60, kept_t=10, cls="clean"):
    sigs = [signal(i, kept_o=i < kept_o, kept_t=i < kept_t) for i in range(n)]
    return {"target": "KIC8462852", "block": b, "class": cls, "versions": e2e._versions_now(), "evidence": e2e.EVIDENCE, "signals": sigs,
            "left": {"ours": {c: left_o for c in CUTS}, "turbo": {c: left_t for c in CUTS}},
            "wrong_choice_candidates": {"ours": {c: left_o for c in CUTS}, "turbo": {c: left_t for c in CUTS}}}


class Draw(unittest.TestCase):
    def test_by_class_alone_leaving_blocks_out(self):
        classes = {b: ("crowded" if b % 2 else "clean") for b in range(120)}
        got = e2e.draw(classes, excluded={1, 2, 3, 4})
        self.assertEqual(sorted(got.values()), ["clean"] * 8 + ["crowded"] * 8)
        self.assertFalse(set(got) & {1, 2, 3, 4})
        self.assertEqual(got, e2e.draw(classes, excluded={1, 2, 3, 4}))           # the same seed, the same draw
        self.assertNotEqual(got, e2e.draw(classes, excluded={1, 2, 3, 4}, n=1))   # each session its own stream

    def test_too_few_blocks_are_refused(self):
        with self.assertRaises(e2e.yoke.Refusal):
            e2e.draw({b: "clean" for b in range(20)}, excluded=set())


class Reading(unittest.TestCase):
    def test_paired_difference(self):
        got = e2e.paired([60] * 16, [10] * 16, [110] * 16)
        self.assertAlmostEqual(got["difference"], 50 / 110, places=4)
        self.assertEqual(got["interval"][0], got["interval"][1])                  # no spread over blocks

    def test_the_three_readings_and_no_matched_cut(self):
        self.assertEqual(e2e.reading({"interval": [0.1, 0.3]}, "10", "30"), e2e.READINGS["ours"])
        self.assertEqual(e2e.reading({"interval": [-0.3, -0.1]}, "10", "30"), e2e.READINGS["turbo"])
        self.assertEqual(e2e.reading({"interval": [-0.1, 0.2]}, "10", "30"), e2e.READINGS["neither"])
        self.assertIn("no matched cut for turboSETI", e2e.reading({"interval": [0.1, 0.3]}, "10", None))

    def test_a_session_from_its_blocks(self):
        blocks = [block(b, kept_o=60 + b % 3, kept_t=10) for b in range(16)]
        got = e2e.session_tables(blocks)
        self.assertEqual(got["pipelines"]["ours"]["matched_cut"], CUTS[0])         # nothing left at any cut
        self.assertEqual(got["reading"], e2e.READINGS["ours"])
        self.assertEqual(got["pipelines"]["ours"]["at_matched_cut"]["found_not_kept_called"],
                         {"likely interference": sum(110 - (60 + b % 3) for b in range(16))})

    def test_too_many_left_means_no_matched_cut(self):
        blocks = [block(b, left_t=1) for b in range(16)]                          # 1 a block left at every cut
        got = e2e.session_tables(blocks)
        self.assertIsNone(got["pipelines"]["turbo"]["matched_cut"])
        self.assertIsNone(got["paired_difference"])
        self.assertIn("no matched cut for turboSETI", got["reading"])


class TurboMembers(unittest.TestCase):
    def test_a_member_is_the_hit_half_a_spectrum_earlier(self):
        class L:
            def __init__(self, hits):
                self.hits = hits
        tsamp, d = 18.25, 0.5
        cad = [{"s": {"tsamp": tsamp}} for _ in range(6)]
        looks = [L([{"frequency_mhz": 1400.0 - d * tsamp / 2 / 1e6 + 1e-3 * j, "drift_hz_s": d}]) for j in range(6)]
        order = [0, 1, 2, 3, 4, 5]
        ev = {"members": [[j, None, 1400.0 + 1e-3 * j, d] for j in (0, 2, 4)]}
        self.assertEqual(e2e.turbo_members(ev, looks, order, cad), {0: 0, 2: 0, 4: 0})
        ev["members"][1][3] = 0.6                                                 # another drift: not among them
        self.assertIsNone(e2e.turbo_members(ev, looks, order, cad))


class Records(unittest.TestCase):
    def problems(self, rec, b=7, cls="clean"):
        want = {"tones": [{k: s[k] for k in ("x0", "drift", "s_in", "bin")} for s in rec["signals"]]}
        return e2e.record_problems(rec, "KIC8462852", b, cls, want, code=lambda pv, own=(): [])

    def test_a_whole_record_passes(self):
        self.assertEqual(self.problems(block(7)), [])

    def test_another_block_or_class_is_refused(self):
        self.assertTrue(self.problems(block(8)))
        self.assertTrue(self.problems(block(7), cls="crowded"))

    def test_a_missing_cut_or_pipeline_is_refused(self):
        rec = block(7)
        del rec["signals"][3]["at"][CUTS[2]]
        self.assertTrue(self.problems(rec))
        rec = block(7)
        del rec["left"]["turbo"][CUTS[0]]
        self.assertTrue(self.problems(rec))

    def test_a_record_without_the_common_evidence_is_refused(self):
        rec = block(7)
        del rec["evidence"]
        self.assertTrue(self.problems(rec))

    def test_other_versions_are_refused(self):
        rec = block(7)
        rec["versions"] = dict(rec["versions"], checks="5")
        self.assertTrue(self.problems(rec))


def _planted(tones, seed=4):
    """A synthetic cadence with `tones` (x0, Hz/s, S/N in) in its three ON looks, searched by this search."""
    import math
    import numpy as np
    import matched
    import measure
    cad = synth.cadence(seed)
    out = []
    for j, c in enumerate(cad):
        raw = c["raw"]
        if j in (0, 2, 4):
            dt = (c["s"]["tstart"] - cad[0]["s"]["tstart"]) * 86400
            sigma = float(np.median(c["sigma"]))
            raw = measure.plant(raw, [(x0 + d * dt / (c["s"]["foff"] * 1e6), d, snr * sigma / math.sqrt(raw.shape[0]))
                                      for x0, d, snr in tones], c["s"]["tsamp"], c["s"]["foff"])
        out.append(dict(c, raw=raw, spectra=raw, s=dict(c["s"], spectra=raw)))
    return out, matched.our_search(out)


class CommonEvidence(unittest.TestCase):
    """The checks read one evidence for both pipelines at every cut (docs/end-to-end.md, changes of 30 Nov)."""

    @classmethod
    def setUpClass(cls):
        import check
        import vetting
        # Five tones of one drift over frequency in the ON looks, as a planted block's other signals are.
        tones = [(3000.0 + 2500 * i, -0.4, 60) for i in range(5)]
        cls.cad, cls.searched = _planted(tones)
        cls.calls = []

        def vet(db, e, looks, session, target, own=(), on_positions=None, hits=None):
            cls.calls.append((e, looks))
            return vetting.vet(e, looks, None, (), [])
        cls._real = check.vet_from_store
        check.vet_from_store = vet

    @classmethod
    def tearDownClass(cls):
        import check
        check.vet_from_store = cls._real

    def checker(self, block=1):
        return e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=block)

    def ours(self, cut, checker, ons=(0, 2, 4)):
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        return e2e._ours(self.cad, self.searched, ons, cut, caches, checker, "planted", evidence)

    def test_the_evidence_is_the_store_cut_whatever_the_cut(self):
        self.calls.clear()
        for cut in (5, 30):
            self.ours(cut, self.checker())
        for _, looks in self.calls:
            for lk in looks:
                own_last = lk.hits[-1:] if lk.on else []
                for h in lk.hits:
                    if h not in own_last:
                        self.assertEqual(bool(h["shadow"]), h["snr"] < e2e.EVIDENCE_CUT)

    def test_the_order_of_the_cuts_changes_nothing(self):
        cuts = [5, 10, 30]
        up, down = self.checker(), self.checker()
        a = {c: [v for _, v in self.ours(c, up)] for c in cuts}
        b = {c: [v for _, v in self.ours(c, down)] for c in reversed(cuts)}
        self.assertEqual(a, b)
        fresh = {c: [v for _, v in self.ours(c, self.checker())] for c in cuts}   # no cache carried at all
        self.assertEqual(a, fresh)

    def test_one_physical_candidate_one_verdict_through_either_adapter(self):
        import matched
        import onoff
        import vetting
        ons = (0, 2, 4)
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        looks, events, _ = matched.our_events(self.cad, self.searched, ons, 10, caches)
        ev = next(e for e in events if e["label"] == "candidate")
        members = {p: i for p, i in enumerate(ev["matches"]) if i is not None and looks[p].on}
        # The same hits as another pipeline lists them: in reverse order, so every index differs.
        rev = [(list(reversed(h)), f, c) for h, f, c in self.searched]
        tlooks, _ = e2e._turbo_looks(self.cad, rev, ons, 10, caches)
        tmembers = {p: len(looks[p].hits) - 1 - i for p, i in members.items()}
        self.assertNotEqual(members, tmembers)
        got = []
        for cand_looks, mem in ((looks, members), (tlooks, tmembers)):
            lk, m = e2e.on_evidence(evidence, cand_looks, mem)
            got.append(vetting.vet(onoff.measure_event(lk, m), lk, None, (), []))
        strip = [{k: v for k, v in c.items() if k != "evidence"} for c in got[0]["checks"]]
        self.assertEqual(strip, [{k: v for k, v in c.items() if k != "evidence"} for c in got[1]["checks"]])
        self.assertEqual(got[0]["verdict"], got[1]["verdict"])

    def test_own_hits_left_out_by_identity_not_index(self):
        ons = (0, 2, 4)
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        h = dict(evidence[0].hits[0])
        twin = dict(h, frequency_mhz=h["frequency_mhz"] + 0.5 * evidence[0].width_hz / 1e6)   # written a little apart
        other = type("L", (), {"hits": [{"x": 1}, twin]})()
        looks, mem = e2e.on_evidence(evidence, [other] + [None] * 5, {0: 1})
        self.assertEqual(len(looks[0].hits), len(evidence[0].hits))                 # the twin replaced, not added
        self.assertEqual(looks[0].hits[mem[0]]["frequency_mhz"], twin["frequency_mhz"])
        self.assertNotIn(h, looks[0].hits)
        self.assertIs(looks[2], evidence[2])                                        # no member there: untouched

    def test_other_planted_signals_are_not_look_alikes(self):
        """Signals of one drift over frequency planted in the ON looks only: check 7 finds none in the OFF looks,
        so it does not count against them."""
        self.calls.clear()
        self.ours(10, self.checker())
        self.assertTrue(self.calls)
        import vetting
        for e, looks in self.calls:
            c7 = next(c for c in vetting.vet(e, looks, None, (), [])["checks"] if c["n"] == 7)
            self.assertEqual(c7["evidence"]["in_off"], 0)
            self.assertIsNone(c7["strength"])

    def test_a_verdict_is_never_carried_to_another_block(self):
        ch = self.checker(block=1)
        self.ours(10, ch)
        n = ch.calls
        ch2 = self.checker(block=2)
        self.ours(10, ch2)
        self.assertEqual(ch2.calls, n)                                              # every one judged again
        self.assertFalse(set(ch.seen) & set(ch2.seen))


class Draws(unittest.TestCase):
    def test_the_second_draw_leaves_the_first_out(self):
        classes = {b: ("crowded" if b % 2 else "clean") for b in range(120)}
        one = e2e.draw(classes, {1, 2}, seed=e2e.DRAWS[1])
        two = e2e.draw(classes, {1, 2} | set(one), seed=e2e.DRAWS[2])
        self.assertFalse(set(one) & set(two))
        self.assertFalse({1, 2} & set(two))


if __name__ == "__main__":
    unittest.main()
