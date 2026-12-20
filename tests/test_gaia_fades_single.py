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
        self.assertEqual(got, ["seen", "not seen", "no measurement", "seen"])
        noisy = fs.looked_for({"mjd": [200.0, 200.0], "depth": 0.2}, {"ZTF": (t, off, 5 * error)})["ZTF"]
        self.assertEqual(noisy, "no measurement")                                  # too poor a measurement says nothing


if __name__ == "__main__":
    unittest.main()
