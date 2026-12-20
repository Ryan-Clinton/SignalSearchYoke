"""Lines that shrink, and two stars in one spectrum, are found in made-up measurements."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import gaia_widths as gw
except ImportError as e:
    raise unittest.SkipTest(f"needs the Gaia environment: {e}") from None


class Widths(unittest.TestCase):
    def test_a_width_that_falls_is_told_from_one_that_does_not(self):
        r = np.random.default_rng(2)
        t = np.sort(r.uniform(56900, 58900, 30))
        fall, errors = gw.trend(t, 12 - 3 * (t - t.mean()) / 365.25 + r.normal(0, 3, 30))
        self.assertAlmostEqual(fall, -3, delta=1.2)
        self.assertLess(errors, -4)
        self.assertLess(abs(gw.trend(t, r.normal(10, 3, 30))[1]), 3)

    def test_two_stars_in_one_spectrum(self):
        r, noise = np.random.default_rng(3), 0.02
        line = sum(d * np.exp(-0.5 * ((gw.GRID - np.log(x)) * gw.C / 15) ** 2) for x, d in ((850.0, 0.5), (854.4, 0.7), (861.5, 0.3), (866.4, 0.7)))
        two = (np.interp(gw.GRID, gw.GRID + 12 / gw.C, 1 - line) + np.interp(gw.GRID, gw.GRID - 12 / gw.C, 1 - line)) / 2
        flux = np.array([two] * 8 + [1 - line] * 8) + r.normal(0, noise, (16, len(gw.GRID)))
        got = gw.compared(flux, np.full_like(flux, noise), np.arange(16) >= 8)
        self.assertLess(got["doubled"][0] + 50, got["moved"][0])
        self.assertAlmostEqual(got["doubled"][1], 24, delta=3)


if __name__ == "__main__":
    unittest.main()
