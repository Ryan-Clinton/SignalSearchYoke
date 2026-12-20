"""A period is found from dips made up on one, and a star normal in mid-eclipse rules it out."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Period(unittest.TestCase):
    def test_the_period_left(self):
        import gaia_tess_period as tp
        true, start = 14.731, 58739.58
        t = np.concatenate([a + np.arange(0, 26, 1 / 24) for a in (58738, 59790, 59820, 60370)])
        away = np.abs((t - start) / true - np.round((t - start) / true)) * true
        off = np.where(away < 0.1, 0.1, 0.0)
        dips = [(start + n * true, 0.1, 0.2, False) for n in range(120) if np.min(np.abs(t - start - n * true)) < 0.03]
        fade = {"mjd": [start - 60 * true] * 2, "depth": 0.1}
        got = tp.left(dips, fade, [(t, off, 0.1)])
        self.assertEqual(len(got), 1)
        self.assertAlmostEqual(got[0][0], true, places=2)
        self.assertEqual(tp.left(dips, fade, [(t, off, 0.1), (np.array([d[0] for d in dips] * 2), np.zeros(2 * len(dips)), 0.1)]), [])


if __name__ == "__main__":
    unittest.main()
