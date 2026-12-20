"""A fade in all three bands is told from one in G alone."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Bands(unittest.TestCase):
    def test_a_fade_in_every_band_is_real_and_one_in_g_alone_is_not(self):
        import gaia_fades_bands as fb
        r = np.random.default_rng(1)
        fade = np.where(np.arange(90) % 15 == 3, 0.08, 0)
        g, blue, red = (12 + fade + r.normal(0, s, 90) for s in (0.002, 0.012, 0.01))
        part, error, many, each = fb.share(g, (blue, red), 0.08)
        self.assertEqual((fb.verdict(part, error, each), many), (fb.SUPPORTED, 6))
        part, error, _, each = fb.share(g, (blue - fade, red - fade), 0.08)
        self.assertEqual(fb.verdict(part, error, each), fb.ARTEFACT)
        self.assertIsNone(fb.share(g, (blue, np.full(90, np.nan)), 0.08))

    def test_a_fade_of_one_colour_is_not_called_one_of_all(self):
        import gaia_fades_bands as fb
        r = np.random.default_rng(1)
        fade = np.where(np.arange(90) % 15 == 3, 0.1, 0)
        g, blue, red = (12 + f + r.normal(0, 0.003, 90) for f in (fade, 0 * fade, 2 * fade))
        part, error, _, each = fb.share(g, (blue, red), 0.1)
        self.assertEqual((fb.verdict(part, error, each), fb.colours(each)), (fb.ALONE, "red alone"))
        _, _, _, each = fb.share(g, (blue + 1.4 * fade, red - fade), 0.1)
        self.assertEqual(fb.colours(each), "deeper in blue")


if __name__ == "__main__":
    unittest.main()
