"""A fade another survey saw, one it did not see, and one it did not look at are told apart."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Single(unittest.TestCase):
    def test_what_another_survey_says(self):
        import gaia_fades_single as fs
        t, error = np.array([100.0, 100.01, 200.0, 300.5, 400.02]), np.full(5, 0.02)
        off = np.array([0.19, 0.21, 0.0, 0.0, 0.2])
        got = [fs.looked_for({"mjd": [a, a], "depth": 0.2}, {"ZTF": (t, off, error)})["ZTF"] for a in (100.3, 200.01, 300.0, 400.0)]
        self.assertEqual(got, ["faint within a day", "not seen", "no measurement", "seen"])     # 7 hours off is not the same moment
        noisy = fs.looked_for({"mjd": [200.0, 200.0], "depth": 0.2}, {"ZTF": (t, off, 5 * error)})["ZTF"]
        self.assertEqual(noisy, "no measurement")                                  # too poor a measurement says nothing

    def test_a_normal_measurement_at_the_moment_outweighs_faint_ones_later(self):
        import gaia_fades_single as fs
        t, off, error = np.array([500.0 + 1 / 24, 500.0 + 19 / 24, 500.0 + 21 / 24]), np.array([0.0, 0.2, 0.2]), np.full(3, 0.01)
        self.assertEqual(fs.looked_for({"mjd": [500.0, 500.0], "depth": 0.2}, {"ZTF": (t, off, error)})["ZTF"], "not seen")
        self.assertEqual(fs.standing({"fades": [{"ASAS-SN": "seen", "ZTF": "not seen"}], "verdict": "x", "goes with the scan": False}), "surveys disagree")


if __name__ == "__main__":
    unittest.main()
