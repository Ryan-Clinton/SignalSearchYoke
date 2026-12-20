"""Light taken from a star, or from its neighbour, in made-up TESS images is put on the right one."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Pixels(unittest.TestCase):
    def test_the_star_that_dims_is_found(self):
        import gaia_tess_pixels as gp
        r, shift = np.random.default_rng(1), (0.2, -0.1)
        stars = [("asked", 5.1, 4.9, 1.0), ("near", 6.4, 5.3, 0.6), ("faint", 5.2, 5.1, 0.01), ("far", 1.5, 8.2, 2.0)]
        t = 59000 + np.arange(-3, 3, 1 / 144)
        for which, loses in (("asked", 0.15), ("near", 0.3)):
            frames = []
            for a in t:
                gone = loses if abs(a - 59000) < 0.15 else 0
                clean = sum(3000 * f * (1 - gone * (n == which)) * gp.image(x + shift[0], y + shift[1], 0.75) for n, x, y, f in stars)
                frames.append(clean + 80 + r.normal(0, 2, clean.shape))
            lost, error, usual, many = gp.missing(t, np.array(frames), [59000.0], 0.3)
            got = gp.whose(lost, error, usual, stars)
            self.assertEqual(many, 1)
            self.assertEqual(gp.possible(got["each"]), [which])
            self.assertAlmostEqual(got["each"][which]["share of its light lost"], loses, delta=0.03)


if __name__ == "__main__":
    unittest.main()
