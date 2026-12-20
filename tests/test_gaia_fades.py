"""What a star did, told from made-up measurements."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy_healpix", "pyarrow", "fsspec", "scipy"))


@unittest.skipUnless(READY, "needs docs/environments/gaia-windows.txt")
class Fades(unittest.TestCase):
    def test_fades_are_parted_confirmed_and_measured(self):
        import gaia_fades as fades
        t = np.array([10, 10.07, 100, 100.07, 200, 200.07, 300, 300.07, 400, 400.07])
        g, bp, rp = (np.full(10, 13.0) for _ in range(3))
        g[2:4], bp[2:4], rp[2:4] = 13.2, 13.25, 13.15            # twice in two hours
        g[6], bp[6], rp[6] = 13.1, 13.1, 13.1                    # once, and back two hours later
        g[8] = 13.3                                              # in G alone: not a fade
        got = fades.told(t, g, bp, rp, 0.003)
        self.assertEqual([(f["confirmed"], f["depth"], f["blue less red"], f["faint measurements"]) for f in got], [(True, 0.2, 0.1, 2), (False, 0.1, 0.0, 1)])
        self.assertEqual(fades.told(t, np.full(10, 13.0), bp, rp, 0.003), [])

    def test_two_short_fades_are_not_one_long_one(self):
        import gaia_fades as fades
        t = np.r_[[10, 10.07, 15, 20, 20.07, 300, 310, 310.07, 320], np.arange(400, 600, 10)]
        g = np.full(len(t), 13.0)
        g[[0, 1, 3, 4]] = 13.1                                  # back to normal on day 15
        g[[5, 6, 7, 8]] = 13.1                                  # faint all through
        got = fades.told(t, g, g, g, 0.003)
        self.assertEqual([round(f["mjd"][1] - f["mjd"][0], 2) for f in got], [0.07, 0.07, 20])
        self.assertEqual([len(f["stretches"]) for f in got], [1, 1, 3])              # what it did between those visits is not known
        self.assertAlmostEqual(got[2]["longest gap"], 10, places=1)

    def test_neighbours_that_dimmed_too_are_told(self):
        import gaia_fades as fades
        t = np.arange(0, 1000, 10.0)
        g = np.full(len(t), 13.0)
        g[50] = 13.1
        fade = {"mjd": [500 + fades.GAIA_MJD] * 2, "depth": 0.1}
        steady, dimmed = [(t + 0.001, np.full(len(t), 12.0))] * 10, [(t + 0.001, g - 1)] * 10
        self.assertEqual(fades.beside(fade, steady), {"neighbours measured then": 10, "their middle change": 0.0, "share half as faint": 0.0})
        self.assertEqual(fades.beside(fade, dimmed)["share half as faint"], 1.0)
        self.assertEqual(fades.beside(fade, [(t + 3, g)])["neighbours measured then"], 0)

    def test_a_double_that_jumps_is_no_eclipse(self):
        import gaia_fades as fades
        r = np.random.default_rng(4)
        usual, down = np.zeros(90), np.arange(90) % 3 == 0
        told = [{"depth": 0.26}, {"depth": 0.261}, {"depth": 0.262}, {"depth": 0.26}, {"depth": 0.259}]
        self.assertTrue(fades.two_levels(usual + 0.26 * down + r.normal(0, 0.002, 90), told))
        sides = usual + 0.26 * down
        sides[[1, 4, 7]] = 0.1                                  # caught on the way down
        self.assertFalse(fades.two_levels(sides, told))
        self.assertFalse(fades.two_levels(usual + 0.26 * (np.arange(90) % 9 == 0), told))

    def test_the_rule(self):
        import gaia_fades as fades
        self.assertEqual(fades.fading(np.array([12, 12, 9]), np.array([0.06, 0.04, 0.06])).tolist(), [True, False, False])


if __name__ == "__main__":
    unittest.main()
