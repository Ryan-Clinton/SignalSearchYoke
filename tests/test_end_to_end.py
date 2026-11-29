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
    return {"target": "KIC8462852", "block": b, "class": cls, "versions": e2e._versions_now(), "signals": sigs,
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

    def test_other_versions_are_refused(self):
        rec = block(7)
        rec["versions"] = dict(rec["versions"], checks="5")
        self.assertTrue(self.problems(rec))


if __name__ == "__main__":
    unittest.main()
