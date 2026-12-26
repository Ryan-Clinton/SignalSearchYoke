"""Faint visits shared across the sky, told from made-up times."""
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("numpy", "scipy"))


def sky(seed):
    """36 stars at least 30 degrees apart, all visited on the same 60 crowded days (one scanning law), each faint on 2 visits of its own."""
    import numpy as np
    rng = np.random.default_rng(seed)
    ra = np.tile(np.arange(0, 360, 30.0), 3)
    dec = np.repeat([-40.0, 0.0, 40.0], 12)
    days = np.sort(rng.choice(np.arange(100, 1900), 60, replace=False)).astype(float)
    faint, ordinary = [], []
    for i in range(len(ra)):
        visits = days + 0.05 + rng.uniform(0, 0.1, len(days))      # every star in the same spin of each day, as a scan crowds them
        k = rng.choice(len(visits), 2, replace=False)
        faint.append(visits[k])
        ordinary.append(np.delete(visits, k))
    return ra, dec, days, faint, ordinary


@unittest.skipUnless(READY, "needs numpy and scipy")
class FadeTimes(unittest.TestCase):
    def test_a_burst_across_the_sky_is_flagged(self):
        import numpy as np
        import gaia_fade_times as ft
        ra, dec, days, faint, ordinary = sky(3)
        burst = days[30] + 0.12
        for i in range(0, 36, 3):                       # 12 stars far apart, faint in the same spin
            faint[i] = np.append(faint[i], burst)
        got = ft.judge(faint, ordinary, ra, dec, draws=200, calibration=5)
        for width in ("day", "spin"):
            bins = [f["bin"] for f in got[width]["flagged"]]
            self.assertIn(int(np.floor(burst / ft.WIDTHS[width])), bins, width)
            hit = next(f for f in got[width]["flagged"] if f["bin"] == int(np.floor(burst / ft.WIDTHS[width])))
            self.assertGreaterEqual(hit["groups"], 12)
            self.assertTrue(set(range(0, 36, 3)) <= set(hit["stars"]))

    def test_visits_crowded_by_the_scan_alone_are_not_flagged(self):
        import gaia_fade_times as ft
        for seed in (3, 4):
            ra, dec, _, faint, ordinary = sky(seed)
            got = ft.judge(faint, ordinary, ra, dec, draws=200, calibration=5)
            for width in ("day", "spin"):
                self.assertEqual(got[width]["flagged"], [], (seed, width))

    def test_neighbours_count_as_one_place(self):
        import numpy as np
        import gaia_fade_times as ft
        ra, dec = np.array([10.0, 11.0, 12.0, 100.0]), np.array([20.0, 20.5, 21.0, 20.0])
        self.assertEqual(ft.groups(ra, dec), 2)
        self.assertEqual(ft.places(np.array([5.1, 5.2, 5.3, 5.4]), ft.cell(ra[:3], dec[:3]).tolist() + [ft.cell(ra[3:], dec[3:])[0]], 1.0)[5],
                         len(set(ft.cell(ra, dec).tolist())))


if __name__ == "__main__":
    unittest.main()
