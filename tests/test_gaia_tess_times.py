"""Eclipses made up with a known period are timed to within their errors, and the error of a date grows with the turns since."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Times(unittest.TestCase):
    def test_timed_within_its_errors(self):
        import gaia_tess_times as gt
        r, off = np.random.default_rng(4), []
        for _ in range(12):
            middle, period, curves = 59000.123, 14.7268, []
            for a, step in ((58995, 1 / 48), (59750, 1 / 144), (60480, 1 / 432)):
                t = a + np.arange(0, 26, step)
                x = t - middle - np.round((t - middle) / period) * period
                curves.append((t, (1 - 0.1 * gt.blurred(x, 0.25, 0.3, step)) * (1 + 1e-4 * (t - a)) + r.normal(0, 0.002, len(t))))
            got = gt.fit(curves, middle + 0.02, period + 0.0002, 0.22)
            n = round((61500 - got["middle"]) / got["period"])
            at, error = gt.due(got, n)
            off.append((at - middle - round((at - middle) / period) * period) / error)
            self.assertLess(gt.due(got, 0)[1], error)
            self.assertAlmostEqual(got["eclipses"][0]["depth"], -2.5 * np.log10(0.9), delta=0.01)
        self.assertLess(np.sqrt(np.mean(np.square(off))), 1.7)
        self.assertGreater(np.sqrt(np.mean(np.square(off))), 0.4)


if __name__ == "__main__":
    unittest.main()
