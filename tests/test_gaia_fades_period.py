"""The period search on made-up eclipses, and on nights with none."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


def nights(period, seed, depth=0.2, n=900, half=0.1):
    r = np.random.default_rng(seed)
    t = np.sort(r.integers(0, 3500, n) + r.uniform(0.1, 0.4, n)) + 57000
    off = r.normal(0, 0.02, n)
    if period:
        d = np.abs((t - 57500.3 + period / 2) % period - period / 2)
        off += depth * np.clip(1.5 * (1 - d / half), 0, 1)
    return t, off


@unittest.skipUnless(READY, "needs astropy, scipy and pandas")
class Period(unittest.TestCase):
    def test_a_period_is_found_and_none_is_made_up(self):
        import gaia_fades_period as fp
        got = fp.search([nights(7.2345, 1)], 57500.3, 0.2)
        self.assertTrue(got["found"], got)
        self.assertAlmostEqual(got["period"], 7.2345, delta=0.001)
        self.assertFalse(fp.search([nights(None, 2)], 57500.3, 0.2)["found"])


if __name__ == "__main__":
    unittest.main()
