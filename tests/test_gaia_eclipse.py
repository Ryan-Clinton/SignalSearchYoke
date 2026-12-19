"""Eclipses timed from scattered nights, on stars made up here."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import scipy  # noqa: F401

    import gaia_eclipse as ecl
except ImportError as e:
    raise unittest.SkipTest(f"needs scipy: {e}") from None


def nights(late=lambda t: 0.0, seed=1):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(57000, 61400, 9000))
    return t, ecl.shape([58718.9, 19.5737, 0.5, 0.35, 0.1], t - np.array([late(x) for x in t])) + rng.normal(0, 0.03, len(t))


class Eclipses(unittest.TestCase):
    def test_the_next_eclipse_is_found_to_within_its_error(self):
        t, off = nights()
        best, others = ecl.timed(t, off, (58718.8, 19.5757), draws=30)
        self.assertAlmostEqual(best[1], 19.5737, delta=0.001)
        self.assertAlmostEqual(best[0] + 137 * best[1], 58718.9 + 137 * 19.5737, delta=max(0.02, 4 * (others[:, 0] + 137 * others[:, 1]).std()))
        self.assertAlmostEqual(best[2], 0.5, delta=0.03)

    def test_an_eclipse_of_days_seen_three_times_is_timed(self):
        rng = np.random.default_rng(4)
        t = np.sort(rng.uniform(57000, 61400, 3000))
        off = ecl.shape([58048.6, 1556.0, 0.26, 6.4, 4.0], t) + rng.normal(0, 0.015, len(t))
        best, others = ecl.timed(t, off, (58048, 1555.8), draws=30, reach=15)
        for k, (true, least) in enumerate(((58048.6, 0.3), (1556.0, 0.2), (0.26, 0.02), (6.4, 0.5), (4.0, 0.8))):
            self.assertAlmostEqual(best[k], true, delta=max(least, 4 * others[:, k].std()))

    def test_eclipses_that_come_early_and_late_are_seen_to(self):
        t, off = nights(lambda x: 0.1 * np.sin(2 * np.pi * (x - 57000) / 4400))
        best = np.array([58718.9, 19.5737, 0.5, 0.35, 0.1])
        late = [x[2] for x in ecl.early_or_late(t, off, best)]
        self.assertGreater(late[1] - late[3], 0.1)
        self.assertLess(np.ptp([x[2] for x in ecl.early_or_late(*nights(), best)]), 0.04)


if __name__ == "__main__":
    unittest.main()
