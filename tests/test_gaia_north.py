import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

    def test_vsx_is_taken_whole_and_a_part_of_it_is_refused(self):
        import gaia_north
        asked = []

        def answer(url, params, timeout):
            asked.append(params)
            return mock.Mock(text="#\nRAJ2000\tDEJ2000\tName\tType\tPeriod\tmax\ndeg\tdeg\t\t\td\tmag\n--\t--\t--\t--\t--\t--\n"
                                  "108.47103\t-0.51654\tFASTT 308\tM\t452.36\t18.650\n\n")
        with tempfile.TemporaryDirectory() as d, mock.patch.object(gaia_north, "HERE", Path(d)), mock.patch.object(gaia_north.catalogues.requests, "get", answer):
            gaia_north.vsx()
            self.assertEqual(len(asked), 24)
            self.assertFalse([p for p in asked if "max" in p])
            got = gaia_north.in_vsx([7, 8], [108.47102, 108.48], [-0.51654, -0.51654])
            self.assertEqual({i: v[0] for i, v in got.items()}, {7: "FASTT 308"})
            (Path(d) / "vsx_whole" / "05.json").unlink()
            with self.assertRaises(SystemExit):
                gaia_north.in_vsx([7], [108.47102], [-0.51654])


if __name__ == "__main__":
    unittest.main()
