"""What a star did, told from made-up measurements."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy_healpix", "pyarrow", "fsspec", "scipy"))


@unittest.skipUnless(READY, "needs docs/environments/gaia-windows.txt")
class Fades(unittest.TestCase):
    def test_fades_are_parted_confirmed_and_measured(self):
        import gaia_fades as fades
        t = np.array([10, 10.07, 100, 100.07, 200, 200.07, 300, 300.07, 400, 400.07])
        g, bp, rp = (np.full(10, 13.0) for _ in range(3))
        g[2:4], bp[2:4], rp[2:4] = 13.2, 13.25, 13.15            # twice in two hours
        g[6], bp[6], rp[6] = 13.1, 13.1, 13.1                    # once, and back two hours later
        g[8] = 13.3                                              # in G alone: not a fade
        got = fades.told(t, g, bp, rp, 0.003)
        self.assertEqual([(f["confirmed"], f["depth"], f["blue less red"], f["faint measurements"]) for f in got], [(True, 0.2, 0.1, 2), (False, 0.1, 0.0, 1)])
        self.assertEqual(fades.told(t, np.full(10, 13.0), bp, rp, 0.003), [])

    def test_the_rule(self):
        import gaia_fades as fades
        self.assertEqual(fades.fading(np.array([12, 12, 9]), np.array([0.06, 0.04, 0.06])).tolist(), [True, False, False])


if __name__ == "__main__":
    unittest.main()
