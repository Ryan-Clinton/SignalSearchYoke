"""A fade when the stars line up is told from one when they don't, on a made-up oval orbit."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))
ROW = {"solution_type": "SB1", "bit_index": "127", "period": "400", "period_error": "0.5", "t_periastron": "30", "t_periastron_error": "2", "eccentricity": "0.4", "eccentricity_error": "0.02",
       "arg_periastron": "60", "arg_periastron_error": "2"}


def lined_up(degrees):
    """The MJD at which a star stepped along ROW's orbit comes `degrees` round from the sky's plane."""
    t = np.linspace(0, 400, 400001)
    mean = 2 * np.pi * t / 400
    ecc = mean.copy()
    for _ in range(60):
        ecc = mean + 0.4 * np.sin(ecc)
    round_ = (2 * np.degrees(np.arctan2(np.sqrt(1.4) * np.sin(ecc / 2), np.sqrt(0.6) * np.cos(ecc / 2))) + 60) % 360
    return 57936.375 + 30 + t[np.argmin(np.abs(round_ - degrees))]


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Orbits(unittest.TestCase):
    def test_both_eclipses_are_where_the_orbit_puts_them(self):
        import gaia_fades_orbits as fo
        for degrees in (90, 270):
            got = fo.against(ROW, lined_up(degrees) - 800)
            self.assertTrue(got["lined up"], got)
            self.assertEqual(got["which"], degrees)
            self.assertAlmostEqual(got["off, days"], 0, delta=0.05)
            turns = (got["the same eclipse next"] - lined_up(degrees)) / 400
            self.assertAlmostEqual(turns, round(turns), delta=0.001)
            self.assertGreaterEqual(got["the same eclipse next"], fo.TODAY)

    def test_a_fade_elsewhere_or_a_tilted_orbit_is_not_lined_up(self):
        import gaia_fades_orbits as fo
        self.assertFalse(fo.against(ROW, lined_up(90) + 40)["lined up"])
        self.assertFalse(fo.against({**ROW, "inclination": "60"}, lined_up(90))["lined up"])
        self.assertFalse(fo.against({**ROW, "t_periastron_error": "60"}, lined_up(90))["lined up"])


if __name__ == "__main__":
    unittest.main()
