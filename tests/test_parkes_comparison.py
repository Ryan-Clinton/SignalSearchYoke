"""tools/parkes_comparison.py on synthetic classes and made-up block records (docs/parkes-comparison.md): the draw by
class alone with its fill rule, made the same again from the same classes, and refused on a cadence not searched
whole; the readings by cadence, with the exact Poisson interval of "left" a block and its interval over blocks
resampled beside them. Nothing here reads the archive or a real store."""
import synth  # noqa: F401  (first: the tests' own data folder)

import os
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))

import end_to_end as e2e  # noqa: E402
_WAITING = os.environ.get("SSY_WAIT_FOR_NETWORK")
import parkes_comparison as pc  # noqa: E402  (sets SSY_WAIT_FOR_NETWORK on import, for its runs)
if _WAITING is None:
    os.environ.pop("SSY_WAIT_FOR_NETWORK", None)   # not for the other tests
from test_end_to_end import CUTS, block as gb_block  # noqa: E402

SECONDS = {"ours": {"search": 10.0, "candidates_and_checks": 30.0, "checks": 20.0},
           "turbo": {"search": 50.0, "candidates_and_checks": 5.0, "checks": 4.0}, "read_and_plant": 3.0,
           "block": 100.0}


def block(b, left_o=0, left_t=0, kept_o=60, kept_t=10, cls="clean", left_o_at=None):
    """A protocol 2 block record: `left_o_at` {cut: left} overrides this search's left at those cuts."""
    rec = gb_block(b, left_o=left_o, left_t=left_t, kept_o=kept_o, kept_t=kept_t, cls=cls)
    for c, n in (left_o_at or {}).items():
        rec["left"]["ours"][c] = n
    zero = {"planted": 0, "plain": 0}
    rec.update(target="HIP23452", protocol=e2e.LATER, evidence=e2e.EVIDENCE_LATER, seconds=SECONDS,
               turbo_without_twinless={"kept": {c: kept_t for c in CUTS}, "left": {c: left_t for c in CUTS},
                                       **{k: dict(zero) for k in ("candidates", "with_twinless", "verdict_changed",
                                                                  "unexplained_changed", "no_twin_at_all")}})
    return rec


class Draw(unittest.TestCase):
    def classes(self, crowded, clean):
        return {b: ("crowded" if b < crowded else "clean") for b in range(crowded + clean)}

    def test_32_of_each_class(self):
        got = pc.draw(self.classes(100, 139))
        self.assertEqual(sorted(got.values()), ["clean"] * 32 + ["crowded"] * 32)
        self.assertTrue(all(c == ("crowded" if b < 100 else "clean") for b, c in got.items()))

    def test_the_same_classes_give_the_same_draw(self):
        cl = self.classes(100, 139)
        self.assertEqual(pc.draw(cl), pc.draw(cl))
        self.assertNotEqual(pc.draw(cl), pc.draw(cl, seed=pc.SEED + 1))
        self.assertEqual(pc.draw(dict(reversed(list(cl.items())))), pc.draw(cl))      # by class, not by order

    def test_a_short_class_is_taken_whole_and_the_other_fills(self):
        got = pc.draw(self.classes(10, 229))
        self.assertEqual(sorted(got.values()).count("crowded"), 10)
        self.assertEqual(len(got), 64)
        self.assertTrue(set(range(10)) <= set(got))
        got = pc.draw(self.classes(229, 5))
        self.assertEqual(sorted(got.values()).count("clean"), 5)
        self.assertEqual(len(got), 64)

    def test_both_short_takes_everything(self):
        cl = self.classes(20, 30)
        self.assertEqual(pc.draw(cl), cl)

    def test_classed_as_matched_classes_them(self):
        import matched
        self.assertEqual(pc.classes_of([(0, matched.CROWDED_HITS), (1, matched.CROWDED_HITS + 1), (2, 0)]),
                         {0: "clean", 1: "crowded", 2: "clean"})

    def test_a_cadence_not_searched_whole_is_refused(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE blocks (session TEXT, block_idx INTEGER, hits INTEGER, status TEXT)")
        db.executemany("INSERT INTO blocks VALUES ('S', ?, ?, 'done')", [(b, b) for b in range(5)])
        self.assertEqual(pc.store_classes(db, "S", 5), {b: ("crowded" if b > 20 else "clean") for b in range(5)})
        with self.assertRaises(pc.yoke.Refusal):
            pc.store_classes(db, "S", 6)
        db.execute("UPDATE blocks SET status='failed' WHERE block_idx=2")
        with self.assertRaises(pc.yoke.Refusal):
            pc.store_classes(db, "S", 5)


class Tables(unittest.TestCase):
    def test_nothing_left_in_64_blocks(self):
        blocks = [block(b, kept_o=60 + b % 3) for b in range(64)]
        got = pc.cadence_tables(blocks)
        for p in e2e.PIPELINES:
            at = got["pipelines"][p]["left_at_matched_cut"]
            self.assertEqual(got["pipelines"][p]["matched_cut"], CUTS[0])
            self.assertEqual((at["left"], at["blocks"]), (0, 64))
            self.assertEqual(at["poisson_interval"], [0.0, 0.058])                 # as the protocol says
            self.assertEqual(at["resampled_interval"], [0.0, 0.0])
            self.assertFalse(at["decides"])
        self.assertEqual(got["reading"], e2e.READINGS["ours"])

    def test_the_resampling_is_the_protocols(self):
        blocks = [block(b, kept_o=10 + 90 * (b % 2), kept_t=50 + b % 7) for b in range(64)]
        got = pc.cadence_tables(blocks)
        want = e2e.paired([10 + 90 * (b % 2) for b in range(64)], [50 + b % 7 for b in range(64)], [110] * 64,
                          seed=20261207, boot=4000)
        self.assertEqual(got["paired_difference"], want)
        self.assertNotEqual(got["paired_difference"], e2e.paired([10 + 90 * (b % 2) for b in range(64)],
                                                                 [50 + b % 7 for b in range(64)], [110] * 64))

    def test_left_at_the_matched_cut_and_its_intervals(self):
        lo = CUTS[:2]                                       # too many left at the two lowest cuts
        blocks = [block(b, left_o=1 if b < 3 else 0, left_o_at={c: 1 for c in lo} if b < 20 else None)
                  for b in range(64)]
        got = pc.cadence_tables(blocks)
        q = got["pipelines"]["ours"]
        self.assertEqual(q["matched_cut"], CUTS[2])
        self.assertEqual(q["left_at_matched_cut"]["left"], 3)
        self.assertEqual(q["left_at_matched_cut"]["poisson_interval"], [round(0.619 / 64, 3), round(8.767 / 64, 3)])
        self.assertEqual(q["left_at_matched_cut"]["resampled_interval"], q["left_curve"][CUTS[2]]["interval"])

    def test_no_matched_cut_is_the_result(self):
        got = pc.cadence_tables([block(b, left_t=1) for b in range(64)])
        self.assertIsNone(got["pipelines"]["turbo"]["matched_cut"])
        self.assertNotIn("left_at_matched_cut", got["pipelines"]["turbo"])
        self.assertIsNone(got["paired_difference"])
        self.assertIn("no matched cut for turboSETI", got["reading"])

    def test_signals_by_drift_and_strength_at_every_cut(self):
        got = pc.cadence_tables([block(b, kept_o=60, kept_t=10) for b in range(4)])
        for k in CUTS:
            by = got["pipelines"]["ours"]["signals_at_every_cut"][k]
            self.assertEqual(sum(v["signals"] for v in by["by_drift"].values()), 440)
            self.assertEqual(by["by_strength"], {"30": {"signals": 440, "found": 440, "kept": 240}})
            self.assertEqual(got["pipelines"]["turbo"]["signals_at_every_cut"][k]["by_strength"]["30"]["kept"], 40)

    def test_time_a_block_for_each_pipeline(self):
        got = pc.cadence_tables([block(b) for b in range(4)])["seconds_a_block"]
        self.assertEqual(got["ours"]["search"], {"mean": 10.0, "median": 10.0, "total": 40.0})
        self.assertEqual(got["turbo"]["search"]["total"], 200.0)

    def test_green_bank_resampling_unchanged(self):
        blocks = [gb_block(b, kept_o=55 + b % 11) for b in range(16)]
        self.assertEqual(e2e.session_tables(blocks), e2e.session_tables(blocks, seed=e2e.SEED))


class Records(unittest.TestCase):
    def problems(self, rec):
        want = {"tones": [{k: s[k] for k in ("x0", "drift", "s_in", "bin")} for s in rec["signals"]]}
        real = pc.records.code_problems
        pc.records.code_problems = lambda pv, own=(): []
        try:
            return pc.record_problems(rec, "HIP23452", 7, "clean", want)
        finally:
            pc.records.code_problems = real

    def test_a_whole_record_passes(self):
        self.assertEqual(self.problems(block(7)), [])

    def test_a_record_without_each_pipelines_time_is_refused(self):
        rec = block(7)
        rec["seconds"] = {"ours": SECONDS["ours"]}
        self.assertTrue(self.problems(rec))
        del rec["seconds"]
        self.assertTrue(self.problems(rec))

    def test_a_protocol_1_record_is_refused(self):
        rec = gb_block(7)
        rec.update(target="HIP23452", seconds=SECONDS)
        self.assertTrue(any("protocol 1" in x for x in self.problems(rec)))


class ReadOnce(unittest.TestCase):
    def test_a_kept_read_is_given_once(self):
        import seti
        calls = []
        real = seti.read_looks
        seti.read_looks = lambda urls, lo, hi: calls.append((tuple(urls), lo, hi)) or "archive"
        try:
            with pc.read_once({(("a", "b"), 1.0, 2.0): "kept"}):
                self.assertEqual(seti.read_looks(["a", "b"], 1.0, 2.0), "kept")
                self.assertEqual(seti.read_looks(["a", "b"], 1.0, 2.0), "archive")
            self.assertEqual(calls, [(("a", "b"), 1.0, 2.0)])
        finally:
            seti.read_looks = real


if __name__ == "__main__":
    unittest.main()
