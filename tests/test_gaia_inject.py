"""Made-up events put into made-up stars: the summaries, and that what is found is what was put in."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy_healpix", "pyarrow", "fsspec", "scipy"))


def star(rng, n=60):
    t = np.sort(rng.uniform(1700, 3700, n))
    return {"t": t, **{b: 13 + rng.normal(0, 0.005, n) for b in ("g_fov", "bp", "rp")}}


@unittest.skipUnless(READY, "needs docs/environments/gaia-windows.txt")
class Inject(unittest.TestCase):
    def test_a_deep_fade_is_found_and_an_ordinary_star_is_not(self):
        import gaia_everyone as every
        import gaia_inject as inject
        rng = np.random.default_rng(1)
        crowd = [inject.summary(star(rng)) for _ in range(6000)]
        s = {c: np.array([r[c] for r in crowd], float) for c in crowd[0]}
        cell = np.zeros(len(crowd), int)
        judge = inject.Judge(s, cell)
        some = [star(rng) for _ in range(100)]
        zeros, typical = np.zeros(100, int), np.full(100, judge.mad[0])
        _, plain, _ = judge.odd([inject.summary(x) for x in some], zeros, typical)
        self.assertLess(plain.mean(), 0.05)

        def faded(x, colour):
            part = inject.dip(x["t"], x["t"][30], 20)
            return inject.summary({"t": x["t"], **{b: x[b] + 0.3 * colour[b] * part for b in inject.BANDS}})
        each, found, taken = judge.odd([faded(x, inject.DUST) for x in some], zeros, typical)
        self.assertGreater(found.mean(), 0.95)
        self.assertGreater(each["fades"].mean(), 0.95)
        _, alone, alone_taken = judge.odd([faded(x, {"g_fov": 1, "bp": 0, "rp": 0}) for x in some], zeros, typical)       # G alone: a close double, not a fade
        self.assertLess(alone.mean(), 0.1)
        self.assertGreater(taken.mean(), 0.95)
        self.assertEqual(alone_taken.sum(), 0)
        self.assertEqual(every.LIMIT, 0.001)

    def test_only_what_gaia_took_is_used(self):
        import gaia_inject as inject
        curve = {"t": np.arange(4.0), "g_fov": np.array([13.0, 13.1, 15.0, 13.0]), "bp": np.array([13.5, 11.0, 13.5, np.nan]), "rp": np.full(4, 12.5)}
        got = inject.accepted(curve, {"g_fov": 13.0, "bp": 13.4, "rp": 12.4}, {"g_fov": 13.1, "bp": 13.6, "rp": 12.6})
        self.assertEqual(got["t"].tolist(), [0, 1, 3])
        self.assertEqual(np.isfinite(got["bp"]).tolist(), [True, False, False])

    def test_shapes(self):
        import gaia_inject as inject
        self.assertAlmostEqual(inject.dip(np.array([105.0]), 100, 10)[0], 0.5)
        t = np.linspace(0, 300, 300001)
        self.assertAlmostEqual(inject.eclipse(t, 12, 30, 1).mean(), 1 / 30, places=3)
        for name, (colour, shape) in inject.events(np.random.default_rng(1)).items():
            part = shape(t, 0, 300)
            self.assertTrue((part >= 0).all() and part.max() <= 1, name)
            self.assertEqual(set(colour), set(inject.BANDS))


if __name__ == "__main__":
    unittest.main()
