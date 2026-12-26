"""Tzanidakis et al.'s ZTF dip finding and score, told from made-up light."""
import importlib.util
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("numpy", "scipy", "astropy"))


def light(seed, dip=None, g_dip=True, n=600):
    """Two bands measured about every 2.5 days over 1,500 days, scatter 0.01 mag, with an optional Gaussian dip (depth, centre, FWHM)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    out = {}
    for band in ("r", "g"):
        t = np.sort(rng.uniform(58200, 59700, n))
        m = rng.normal(0, 0.01, n)
        if dip and (band == "r" or g_dip):
            depth, centre, fwhm = dip
            m = m + depth * np.exp(-0.5 * ((t - centre) / (fwhm / 2.3548)) ** 2)
        out[band] = (t, m, np.full(n, 0.01))
    return out


@unittest.skipUnless(READY, "needs numpy, scipy and astropy")
class ZtfDips(unittest.TestCase):
    def test_a_wide_dip_in_both_bands_is_kept_and_scored(self):
        import gaia_ztf_dips as z
        summary, found = z.dips(light(1, (0.2, 59000.0, 12.0)), faint=[59001.0, 58500.0])
        kept = [d for d in found if d["kept"]]
        self.assertEqual(len(kept), 1)
        d = kept[0]
        self.assertLess(abs(d["peak"] - 59000.0), 4)
        self.assertGreaterEqual(d["points"], z.MIN_DET)
        self.assertLess(abs(d["FWHM"] - 12.0), 3)
        self.assertLess(abs(d["depth"] - 0.2), 0.04)
        self.assertTrue(d["coincides with Gaia"])
        self.assertEqual(d["Gaia faint visits in it"], [59001.0])
        self.assertAlmostEqual(summary["score"], d["adds"] / math.log(2), delta=0.02)
        self.assertGreater(summary["skewness"], 0)

    def test_flat_light_has_no_dip(self):
        import gaia_ztf_dips as z
        summary, found = z.dips(light(2))
        self.assertEqual(summary["kept dips"], 0)
        self.assertEqual(summary["score"], 0.0)
        self.assertFalse(summary["passes"])
        self.assertIsNone(summary["log10 score"])

    def test_no_g_dip_means_not_kept(self):
        import gaia_ztf_dips as z
        _, found = z.dips(light(3, (0.2, 59000.0, 12.0), g_dip=False))
        self.assertTrue(found)
        self.assertFalse(any(d["kept"] for d in found))

    def test_a_dip_narrower_than_a_day_adds_nothing(self):
        import gaia_ztf_dips as z
        _, found = z.dips(light(4, (0.3, 59000.0, 0.3)))
        self.assertFalse(any(d["kept"] for d in found))

    def test_too_few_measurements(self):
        import gaia_ztf_dips as z
        summary, found = z.dips(light(5, n=30))
        self.assertFalse(summary["enough"])
        self.assertEqual(found, [])

    def test_a_planted_dip_has_its_depth_at_its_centre_and_is_recovered(self):
        import numpy as np
        import gaia_ztf_dips as z
        base = light(6)
        got = z.plant(base, 0.15, 10.0, 0.4, 59100.0)
        t, m, _ = got["r"]
        tt = np.array([59100.0])
        self.assertAlmostEqual(float(z.skewed(tt, 0.0, 0.15, 59100.0, 1.0, 0.0)[0]), 0.15, places=3)
        self.assertGreater(float(np.max(m - base["r"][1])), 0.14)
        self.assertLess(float(np.max(m - base["r"][1])), 0.1501)
        self.assertTrue(z.recovered(got, 59100.0, 10.0)["kept"])

    def test_table_bins(self):
        import gaia_ztf_dips as z
        done = [(0.07, 2.0, 0.0, {"peak": True, "found": True, "kept": True, "paper": False, "with skew": False}),
                (0.07, 2.5, 0.0, {"peak": True, "found": False, "kept": False, "paper": False, "with skew": False}),
                (0.25, 20.0, 0.0, {"peak": True, "found": True, "kept": True, "paper": True, "with skew": True})]
        t = z.table(done)
        self.assertEqual(t["planted"], 3)
        first = t["cells"][0]
        self.assertEqual((first["planted"], first["found"], first["paper"]), (2, 0.5, 0.0))
        self.assertEqual(t["cells"][-1]["with skew"], 1.0)


if __name__ == "__main__":
    unittest.main()
