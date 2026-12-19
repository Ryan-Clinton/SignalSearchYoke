import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy_healpix", "pyarrow", "fsspec", "scipy"))


@unittest.skipUnless(READY, "needs docs/environments/gaia-windows.txt")
class North(unittest.TestCase):
    def test_the_sky_taken_is_what_rises_high_enough(self):
        import gaia_north
        share = len(gaia_north.pixels()) / (12 * 4 ** 8)
        self.assertAlmostEqual(share, (1 + 0.0872) / 2, places=2)          # of a sphere, north of -5 degrees

    def test_which_stars_are_looked_at_closely(self):
        import gaia_north
        star = {"vsx": None, "odd": {}, "range": 0.5}
        self.assertFalse(gaia_north.faded(star))
        self.assertTrue(gaia_north.faded({**star, "odd": {"fades": 1e-5}}))
        self.assertFalse(gaia_north.faded({**star, "odd": {"fades": 1e-5}, "vsx": ["V1", "EA", "2"]}))
        self.assertTrue(gaia_north.faded({**star, "odd": {"slow": 1e-5}}))
        self.assertFalse(gaia_north.faded({**star, "odd": {"slow": 1e-5}, "range": 0.05}))


if __name__ == "__main__":
    unittest.main()
