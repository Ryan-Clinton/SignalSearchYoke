"""Three fades that repeat at a known period are told from three that don't."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Repeats(unittest.TestCase):
    def test_fades_at_the_orbits_period_are_believed_and_others_are_not(self):
        import gaia_fades_repeats as fr
        fr.MADE_UP = 200
        r = np.random.default_rng(2)
        t = np.sort(r.integers(0, 3500, 900) + r.uniform(0.1, 0.4, 900)) + 57000
        normal = t[np.abs((t - 57130.2 + 25) % 50.73 - 25) > 0.6]
        fades = 57130.2 + 50.73 * np.array([0, 26, 52])
        got = fr.repeats(fades, normal, 50.77, 0.06)
        self.assertTrue(got["found"], got)
        self.assertAlmostEqual(got["period"], 50.73, delta=0.03)
        self.assertFalse(fr.repeats(fades + [0, 11, 0], normal, 50.77, 0.06)["found"])

    def test_two_fades_prove_little_where_the_star_was_seldom_measured(self):
        import gaia_fades_repeats as fr
        fr.MADE_UP = 200
        r = np.random.default_rng(4)
        normal = np.sort(r.uniform(57000, 60500, 60))
        got = fr.repeats(57130.2 + 50.0 * np.array([0, 30]), normal[np.abs((normal - 57130.2 + 25) % 50 - 25) > 0.6], 50.0, 0.5)
        self.assertGreater(got["made-up sets as good"], 0.05 * fr.MADE_UP)          # no made-up fade is contradicted by the measurement it was put on
        self.assertFalse(got["found"])


if __name__ == "__main__":
    unittest.main()
