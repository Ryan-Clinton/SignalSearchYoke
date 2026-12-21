"""A dip in TESS's light is found with its depth and length, and noise is not."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Tess(unittest.TestCase):
    def test_tess_is_asked_about_every_star_still_unexplained(self):
        import gaia_tess as gt
        explained = {"a": {"level": "repeating"}, "b": {"level": "not explained"}, "c": {"level": "eclipses in TESS"}}
        self.assertEqual(gt.waiting({"a": 1, "b": 1, "c": 1, "d": 1}, explained), ["b", "d"])
        explained |= {"e": {"level": "possible"}, "f": {"level": "conflicted"}}
        self.assertEqual(gt.waiting({s: 1 for s in "abcdef"}, explained), ["b", "d", "e", "f"])          # the unexplained first, then the provisional
        self.assertEqual(gt.waiting({s: 1 for s in "abcdef"}, explained, provisional=False), ["b", "d"])

    def test_a_dip_is_found_and_noise_is_not(self):
        import gaia_tess as gt
        r = np.random.default_rng(3)
        t = 59000 + np.arange(0, 26, 1 / 144)
        t = t[(t < 59012) | (t > 59013.5)]
        quiet = r.normal(0, 0.002, len(t)) + 0.01 * np.sin(t / 4)
        self.assertEqual(gt.dips(t, quiet)[0], [])
        (dip,), noise, hours = gt.dips(t, quiet + 0.03 * (np.abs(t - 59005.5) < 0.2))
        self.assertAlmostEqual(dip[0], 59005.5, delta=0.011)
        self.assertAlmostEqual(dip[1], 0.03, delta=0.004)
        self.assertTrue(8 <= dip[2] <= 11 and not dip[3])
        self.assertTrue(gt.dips(t, quiet + 0.03 * (np.abs(t - 59011.8) < 0.1))[0][0][3])

    def test_a_dip_in_the_light_as_measured_only_counts_where_it_is_steady_around(self):
        import gaia_tess as gt
        t = 60550 + np.arange(0, 10, 1 / 720)
        noise = np.random.default_rng(3).normal(0, 0.002, len(t))
        eclipse = 0.2 * np.clip(1 - np.abs(t - 60555) / 0.8, 0, 1)                 # 40 hours long, 0.2 deep
        self.assertTrue(gt.steady(t, noise + eclipse, 60555, 40))
        drift = noise + eclipse + 0.05 * (t - 60550)                               # the light wandering, as a fault's does
        self.assertFalse(gt.steady(t, drift, 60555, 40))
        self.assertFalse(gt.steady(t[t < 60555.5], (noise + eclipse)[t < 60555.5], 60555, 40))   # one side not measured
        paused = (t < 60555.1) | (t > 60555.5)                                     # a pause of nine hours near its deepest, as TESS's to send its data
        self.assertFalse(gt.steady(t[paused], (noise + eclipse)[paused], 60555, 40))
        self.assertTrue(gt.trusted({"in both": False, "steady in raw": True}))
        self.assertFalse(gt.trusted({"in both": False}))


if __name__ == "__main__":
    unittest.main()
