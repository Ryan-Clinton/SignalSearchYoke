"""Rare fades and the periods behind them, on stars made up here."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import scipy  # noqa: F401

    import gaia_rare as rare
    from gaia_eclipse import shape
except ImportError as e:
    raise unittest.SkipTest(f"needs scipy: {e}") from None


class Rare(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        self.t = np.sort(rng.uniform(56200, 61400, 9000))
        self.off = shape([56625.4, 550.05, 0.65, 0.7, 0.1], self.t)

    def test_the_period_behind_rare_fades_is_found(self):
        fades, normal = self.t[self.off > 0.2], self.t[self.off < 0.01]
        bad, period = rare.fits(fades, normal, 1.3)[0]
        self.assertEqual(bad, 0)
        self.assertAlmostEqual(period, 550.05, delta=0.4)
        self.assertEqual(len(rare.events(fades)), len(np.unique(np.round((fades - 56625.4) / 550.05))))

    def test_a_normal_night_in_the_middle_of_an_eclipse_contradicts(self):
        fades, normal = self.t[self.off > 0.2], self.t[self.off < 0.01]
        bad = min(b for b, p in rare.fits(fades, np.r_[normal, 56625.4 + 4 * 550.05], 1.3) if abs(p - 550.05) < 0.3)
        self.assertEqual(bad, 1)

    def test_fades_at_random_have_no_clean_period(self):
        real = 56400 + np.array([37.1, 911.6, 1702.3, 2555.9, 3301.2, 4444.7])
        self.assertGreater(rare.made_up((real, self.t, 1.3, False, 1)), 0)

    def test_the_next_eclipse(self):
        off = self.off + np.random.default_rng(1).normal(0, 0.01, len(self.t))
        _, _, dates = rare.ahead(self.t, off, 550.0, 56625.5, 1.3, 61420)
        self.assertAlmostEqual(dates[0][0], 56625.4 + 9 * 550.05, delta=0.1)


if __name__ == "__main__":
    unittest.main()
