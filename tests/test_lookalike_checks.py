"""Check 7's measured chance counts some hits twice (docs/method-audits.md M01-R08): pinned as it is, with the
drifts it reaches."""
import synth  # noqa: F401  (first: the tests' own data folder)

import unittest

import numpy as np

import lookalike_checks
import occupancy

F, STEP = 1500.0, 0.010204255741


def occ(drifts):
    return {"nu_by_block": {k: np.sort(np.array(drifts) / (F * 1e6)) for k in range(100)}, "blocks": {}}


class CountedTwice(unittest.TestCase):
    def chances(self, k, drifts, observed):
        drift = round(k * STEP, 4)                                      # as searching.py writes a drift
        return (occupancy.lookalikes(occ(drifts), F, drift, STEP, observed)["chance"],
                lookalike_checks.counted_once(occ(drifts), F, drift, STEP, observed))

    def test_a_zero_drift_hit_is_two_look_alikes_at_two_steps(self):
        """One hit at zero drift in every block, two asked for: no block has two."""
        self.assertEqual(self.chances(2, [0.0], 2), (1.0, 0.01))

    def test_at_no_other_step(self):
        for k in (0, 1, 3, 4, 10):
            for d in range(-12, 13):
                now, once = self.chances(k, [round(d * STEP, 4)], 2)
                self.assertEqual(now, once, (k, d))

    def test_only_zero_drift_hits_at_two_steps(self):
        for d in range(-12, 13):
            if d:
                now, once = self.chances(2, [round(d * STEP, 4)], 2)
                self.assertEqual(now, once, d)

    def test_where_the_windows_overlap(self):
        self.assertEqual([k for k in range(6) if lookalike_checks.overlaps(round(k * STEP, 4), STEP)], [2])


if __name__ == "__main__":
    unittest.main()
