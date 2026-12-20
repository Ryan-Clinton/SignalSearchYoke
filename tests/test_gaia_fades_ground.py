"""What a ground survey says of a star Gaia saw fade, on made-up nights."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs astropy, scipy and pandas")
class Ground(unittest.TestCase):
    def test_a_period_and_a_fade_are_told(self):
        import gaia_fades_ground as ground
        t = np.sort(np.random.default_rng(1).uniform(57000, 59000, 400))
        off = 0.05 * np.sin(2 * np.pi * t / 47.3)
        got = ground.told(t, off, [{"mjd": [58000, 58005]}, {"mjd": [50000, 50001]}])
        self.assertAlmostEqual(got["period"], 47.3, delta=0.2)
        self.assertGreater(got["share"], 0.9)
        self.assertGreater(got["during Gaia's fades"][0][0], 0)
        self.assertEqual(got["during Gaia's fades"][1], (0, None))
        self.assertEqual(ground.told(t[:5], off[:5], []), {"nights": 5})


if __name__ == "__main__":
    unittest.main()
