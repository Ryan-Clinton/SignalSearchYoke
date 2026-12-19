"""The quicker search against the project's own: the same hits, to the last bit."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import searching  # noqa: E402

try:
    import quick_search  # noqa: E402
except ImportError as e:
    raise unittest.SkipTest(f"needs docs/environments/quick-windows.txt: {e}") from None


def crowded(seed, n_t=19, n_f=40000, signals=60):
    """Noise with drifting and steady lines, some of them wide, some at the edges."""
    rng = np.random.default_rng(seed)
    x = rng.chisquare(60, (n_t, n_f)).astype(np.float32)
    for at in np.r_[3, n_f - 4, rng.integers(0, n_f, signals)]:
        drift, power, wide = rng.uniform(-4, 4), rng.uniform(10, 400), int(rng.choice([1, 1, 1, 40]))
        for t in range(n_t):
            c = int(round(at + drift * t))
            x[t, max(c, 0):max(c + wide, 0)] += power
    return x


class Same(unittest.TestCase):
    def both(self, x, foff, **more):
        own, got = searching.Plane, []
        for plane in (own, quick_search.Plane):
            searching.Plane = plane
            try:
                details = {}
                got.append((searching.search(x.copy(), foff, 15.3, 1400.0, details=details, **more), details))
            finally:
                searching.Plane = own
        for d in got[0][1], got[1][1]:
            flat = d.pop("flat", None)
            d["flat"] = None if flat is None else flat.tobytes()
        self.assertEqual(got[0], got[1])
        return got[0][0]

    def test_the_same_hits_in_a_crowded_band(self):
        for seed, foff in ((1, -2.79e-6), (2, 2.79e-6), (3, 2.79e-6)):
            self.assertGreater(len(self.both(crowded(seed), foff, sk=False)), 30)

    def test_the_same_when_the_limit_of_hits_is_reached(self):
        self.assertEqual(len(self.both(crowded(4), 2.79e-6, sk=False, max_hits=20)), 20)

    def test_the_same_by_every_method_of_summing(self):
        for method in searching.METHODS:
            self.both(crowded(5, signals=25), 2.79e-6, sk=False, method=method)


if __name__ == "__main__":
    unittest.main()
