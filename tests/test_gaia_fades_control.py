"""Shuffling keeps the visits whole and the times where they were."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Control(unittest.TestCase):
    def test_visits_are_exchanged_whole(self):
        import gaia_fades_control as fc
        t = np.sort(np.r_[np.arange(0, 400, 10.0), np.arange(0, 400, 10.0) + 0.07])
        off = np.where(np.isin(np.round(t // 10), (3, 17)), 0.2, 0.0)
        got, = fc.shuffled(t, off, r=np.random.default_rng(1))
        self.assertEqual(got.sum(), off.sum())
        self.assertTrue((got[::2] == got[1::2]).all())                            # a fade seen twice in two hours still is
        self.assertFalse((got == off).all())


if __name__ == "__main__":
    unittest.main()
