"""Two surveys that each see a period are told from a period only one sees, and from one at the wrong phase."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Confidence(unittest.TestCase):
    def survey(self, seed, late=0.0, deep=0.2):
        r = np.random.default_rng(seed)
        t = np.sort(57000 + r.integers(0, 3000, 900) + r.uniform(0, 0.4, 900))
        away = np.abs((t - 57100.3 - late + 3.6175) % 7.235 - 3.6175)
        return t, deep * (away < 0.1) + r.normal(0, 0.015, 900)

    def test_levels(self):
        import gaia_fades_confidence as fc

        def said(**surveys):
            return fc.level(fc.weighed(surveys, 57100.3, 0.2, 7.235), False, False, False)
        self.assertEqual(said(a=self.survey(1), b=self.survey(2)), "repeating")
        self.assertEqual(said(a=self.survey(1)), "one survey")
        self.assertEqual(said(a=self.survey(1), b=self.survey(2, late=2.0)), "one survey")     # the same period at another phase is no agreement
        self.assertEqual(said(a=self.survey(1, deep=0), b=self.survey(2, deep=0)), "possible")
        self.assertEqual(fc.level(None, False, True, False), "orbit")


if __name__ == "__main__":
    unittest.main()
