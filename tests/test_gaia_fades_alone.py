"""A shallow eclipse in as few points as Gaia has, and the same points with no period."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Alone(unittest.TestCase):
    def test_an_eclipse_is_found_and_shuffled_points_are_not(self):
        import gaia_fades_alone as fa
        r = np.random.default_rng(3)
        t = np.sort(r.uniform(56900, 57900, 110))
        y = 0.06 * ((t / 3.2187) % 1 < 0.1) + r.normal(0, 0.002, 110)
        got = fa.searched(t, y)
        self.assertTrue(got["found"], got)
        self.assertAlmostEqual(got["period"], 3.2187, delta=0.003)
        self.assertFalse(fa.searched(t, r.permutation(y))["found"])


if __name__ == "__main__":
    unittest.main()
