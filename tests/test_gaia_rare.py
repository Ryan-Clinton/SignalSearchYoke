"""Rare fades and the periods behind them, on stars made up here."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import scipy  # noqa: F401

    import gaia_rare as rare
    from gaia_eclipse import shape
except ImportError as e:
    raise unittest.SkipTest(f"needs scipy: {e}") from None


class Rare(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(3)
        self.t = np.sort(rng.uniform(56200, 61400, 9000))
        self.off = shape([56625.4, 550.05, 0.65, 0.7, 0.1], self.t)

    def test_the_period_behind_rare_fades_is_found(self):
        fades, normal = self.t[self.off > 0.2], self.t[self.off < 0.01]
        bad, period = rare.fits(fades, normal, 1.3)[0]
        self.assertEqual(bad, 0)
        self.assertAlmostEqual(period, 550.05, delta=0.4)
        self.assertEqual(len(rare.events(fades)), len(np.unique(np.round((fades - 56625.4) / 550.05))))

    def test_a_normal_night_in_the_middle_of_an_eclipse_contradicts(self):
        fades, normal = self.t[self.off > 0.2], self.t[self.off < 0.01]
        bad = min(b for b, p in rare.fits(fades, np.r_[normal, 56625.4 + 4 * 550.05], 1.3) if abs(p - 550.05) < 0.3)
        self.assertEqual(bad, 1)

    def test_fades_at_random_have_no_clean_period(self):
        real = 56400 + np.array([37.1, 911.6, 1702.3, 2555.9, 3301.2, 4444.7])
        self.assertGreater(rare.made_up((real, self.t, 1.3, False, 1)), 0)

    def test_eclipses_that_did_not_come_count_against_a_period(self):
        fades = 56625.0 + 550.0 * np.arange(5)
        missed = 56625.0 + 550.0 * np.array([5, 6])
        self.assertEqual(min(b for b, p in rare.fits(fades, missed, 1.3) if abs(p - 550) < 0.01), 2)

    def test_each_eclipse_due_gets_its_verdict(self):
        p = np.array([100.0, 50.0, 0.6, 0.7, 0.1])
        t = np.array([60.0, 100.0, 149.9, 150.1, 200.6, 310.0])              # seen; down and up missed; only its edge; never measured
        off = np.array([0.0, 0.6, 0.01, 0.0, 0.0, 0.0])
        what = {round(at): v for _, at, v, _ in rare.verdicts(t, off, np.full(6, 0.02), p)}
        self.assertEqual(what, {100: "observed", 150: "contradicted", 200: "too little", 250: "not measured", 300: "not measured"})
        loose = {round(at): v for _, at, v, _ in rare.verdicts(t, off, np.full(6, 0.2), p)}
        self.assertEqual(loose[150], "too little")                             # errors too wide to say

    def test_a_fit_that_misses_a_fade_says_so(self):
        p = np.array([100.0, 50.0, 0.6, 0.3, 0.1])
        self.assertEqual(list(rare.unexplained(np.array([100.0, 150.0, 200.5]), np.array([0.6, 0.6, 0.4]), p)), [200.5])

    def test_the_next_eclipse(self):
        off = self.off + np.random.default_rng(1).normal(0, 0.01, len(self.t))
        best, _, dates = rare.ahead(self.t, off, np.full(len(off), 0.01), self.t[self.off > 0.2], 550.0, 1.3, 61420)
        self.assertAlmostEqual(dates[0][0], 56625.4 + 9 * 550.05, delta=0.1)
        self.assertNotIn("contradicted", [v for _, _, v, _ in rare.verdicts(self.t, off, np.full(len(off), 0.01), best)])

    @unittest.skipUnless(importlib.util.find_spec("astropy"), "needs astropy")
    def test_clocks_agree(self):
        from gaia_eclipse import from_earth
        there = rare.at_the_sun(np.array([59125.3]), 16.0, 39.6)[0]
        self.assertAlmostEqual(from_earth(there, 16.0, 39.6)[0], 59125.3, delta=1e-6)

    def test_eclipses_of_days_are_fitted_whole(self):
        import gaia_rare as rare
        r = np.random.default_rng(5)
        t = np.sort(r.integers(0, 4000, 1800) + r.uniform(0.1, 0.4, 1800)) + 57000
        off = sum(rare.shape(p, t) for p in ((57803.0, 904.7, 0.25, 7.5, 4.8), (57598.0, 904.7, 0.21, 5.0, 2.0)))
        got = rare.fitted(t, off + r.normal(0, 0.02, len(t)), np.full(len(t), 0.02), t[off > 0.15], 904.5, 16)
        self.assertAlmostEqual(got[1], 904.7, delta=0.3)
        for n, want in ((2, 0.25), (6, 0.21)):
            self.assertAlmostEqual(got[n], want, delta=0.03)
        for n, want in ((3, 7.5), (7, 5.0)):
            self.assertAlmostEqual(got[n], want, delta=0.6)

    @unittest.skipUnless(importlib.util.find_spec("pandas"), "needs pandas")
    def test_smeared_and_hazy_ztf_images_are_left_out_and_a_sharp_fade_is_kept(self):
        import pandas as pd

        from gaia_rare import clean
        d = pd.DataFrame({"oid": 1, "mag": 14.0, "catflags": 0, "sharp": 0.01, "chi": 0.7, "limitmag": 20.5}, index=range(30))
        d.loc[3, ["mag", "sharp", "chi"]] = 15.0, 0.6, 8.0        # smeared
        d.loc[4, ["mag", "limitmag"]] = 14.5, 17.0                # hazy
        d.loc[5, "mag"] = 14.8                                    # a fade
        d.loc[6, "catflags"] = 32768
        self.assertEqual(sorted(set(range(30)) - set(clean(d).index)), [3, 4, 6])


if __name__ == "__main__":
    unittest.main()
