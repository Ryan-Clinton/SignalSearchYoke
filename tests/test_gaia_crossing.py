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

    def test_light_shared_by_two_alike_makes_each_smaller(self):
        import gaia_crossing as gc
        (one, heavy), (two, light) = gc.giant(), gc.giant(1.0)
        self.assertAlmostEqual(one / two, 2 ** 0.5)
        self.assertAlmostEqual(heavy / light, 2.0)

    def test_the_swing_on_the_sky_goes_with_the_velocity(self):
        import gaia_crossing as gc
        d = gc.MIDDLE + np.arange(-900, 901, 1.0)
        for e, w in ((0.0, 0.0), (0.6, 1.0)):
            across, size = gc.swung(d, 20.0, 4.0, e, w)
            self.assertAlmostEqual(abs(np.gradient(across, d)[900]) * gc.AU_A_DAY, 20.0, delta=0.05)     # the speed of the crossing
            self.assertAlmostEqual(across[900], 0, places=6)

    def test_a_dark_body_is_found_on_the_sky_and_a_steady_star_is_not(self):
        import gaia_crossing as gc
        r = np.random.default_rng(1)
        d, turn = np.sort(r.uniform(56900, 58900, 90)), r.uniform(0, 2 * np.pi, 90)
        noise, factor = r.normal(0, 0.05, 90), r.uniform(-0.7, 0.7, 90)
        swing = -0.5 * gc.swung(d, 20.0, 4.0, 0.0, 0.0)[0] * 0.55
        steady = gc.Sky(d, noise, np.full(90, 0.05), turn, factor)
        self.assertGreater(steady.with_body(swing) - steady.alone, 25)
        self.assertLess(steady.with_body(0 * swing) - steady.alone, 1e-9)

if __name__ == "__main__":
    unittest.main()
