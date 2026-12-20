"""The search for dips at any phase, on a made-up close pair and on nights with none."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


def nights(period, seed, n=250):
    r = np.random.default_rng(seed)
    t = np.sort(r.integers(0, 500, n) + r.uniform(0.1, 0.4, n)) + 57000
    off = r.normal(0, 0.02, n)
    if period:
        off[(t - 57000.7) / period % 1 < 0.1] += 0.1
    return t, off


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Dips(unittest.TestCase):
    def test_a_close_pair_is_found_and_none_is_made_up(self):
        import gaia_fades_dips as fd
        got = fd.judged({"ASAS-SN": nights(3.2673, 1), "ZTF": nights(3.2673, 2)})
        self.assertTrue(got["found"] and got["both"], got)
        self.assertAlmostEqual(got["ZTF"]["period"], 3.2673, delta=0.002)
        got = fd.judged({"ASAS-SN": nights(None, 3)})
        self.assertFalse(got["found"] or got["both"], got)


if __name__ == "__main__":
    unittest.main()
