"""The share of a disc hidden, and the pull of a body in front, against cases worked by hand."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Crossing(unittest.TestCase):
    def test_share_hidden(self):
        import gaia_crossing as gc
        self.assertAlmostEqual(float(gc.covered(np.array(0.0), 0.5)), 0.25)
        self.assertAlmostEqual(float(gc.covered(np.array(3.0), 0.5)), 0.0)
        self.assertAlmostEqual(float(gc.covered(np.array(1.0), 1.0)), 0.391, places=3)            # two equal discs, one radius apart

    def test_a_body_in_front_pulls_the_giant_towards_us(self):
        import gaia_crossing as gc
        d = gc.MIDDLE + np.array([-30.0, 0, 30])
        for e, w in ((0, 0.0), (0.5, 0.3), (0.5, 4.0)):
            v = gc.carried(d, 2.0, 2.0, 20.0, e, w)
            far = gc.PULL * 4 / 400 if not e else None
            self.assertLess(v[2], v[0])
            if far:                                                                                # a round orbit: G m / r^2, in km/s a year
                self.assertAlmostEqual((v[0] - v[2]) / (60 / 365.25), gc.PULL * 2 / far ** 2 * 365.25 * 86400 / 1.495979e8, delta=0.05)


if __name__ == "__main__":
    unittest.main()
