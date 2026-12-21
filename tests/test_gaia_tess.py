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


if __name__ == "__main__":
    unittest.main()
