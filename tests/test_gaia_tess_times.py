"""Eclipses made up with a known period are timed to within their errors, and the error of a date grows with the turns since."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Times(unittest.TestCase):
    def test_timed_within_its_errors(self):
        import gaia_tess_times as gt
        r, off = np.random.default_rng(4), []
        for _ in range(12):
            middle, period, curves = 59000.123, 14.7268, []
            for a, step in ((58995, 1 / 48), (59750, 1 / 144), (60480, 1 / 432)):
                t = a + np.arange(0, 26, step)
                x = t - middle - np.round((t - middle) / period) * period
                curves.append((t, (1 - 0.1 * gt.blurred(x, 0.25, 0.3, step)) * (1 + 1e-4 * (t - a)) + r.normal(0, 0.002, len(t))))
            got = gt.fit(curves, middle + 0.02, period + 0.0002, 0.22)
            n = round((61500 - got["middle"]) / got["period"])
            at, error = gt.due(got, n)
            off.append((at - middle - round((at - middle) / period) * period) / error)
            self.assertLess(gt.due(got, 0)[1], error)
            self.assertAlmostEqual(got["eclipses"][0]["depth"], -2.5 * np.log10(0.9), delta=0.01)
        self.assertLess(np.sqrt(np.mean(np.square(off))), 1.7)
        self.assertGreater(np.sqrt(np.mean(np.square(off))), 0.4)

    def test_a_pause_just_before_an_eclipse_does_not_leave_it_untimed(self):
        """Two eclipses of 0.4 days, a pause from 0.4 to 0.2 days before the first. Chosen by the fitted length, the first has no light before it; kept
        at the length first given, both are timed."""
        import gaia_tess_times as gt
        middle, period, step, r = 59874.5, 34.1, 1 / 432, np.random.default_rng(2)
        curves = []
        for a in (59860, middle + 21 * period - 14):
            t = a + np.arange(0, 26, step)
            t = t[~((t > middle - 0.4) & (t < middle - 0.2))]
            x = t - middle - np.round((t - middle) / period) * period
            curves.append((t, 1 - 0.4 * gt.blurred(x, 0.4, 0.3, step) + r.normal(0, 0.002, len(t))))
        self.assertIsNone(gt.fit(curves, middle, period, 0.375))                   # the dips' length, too short to choose by
        self.assertIsNone(gt.fit(curves, middle, period, 0.6))                     # longer, but shortened by the fit
        got = gt.fit(curves, middle, period, 0.6, True)
        self.assertEqual(sorted(e["turn"] for e in got["eclipses"]), [-10, 11])    # counted from the middle of them
        self.assertAlmostEqual(got["period"], period, delta=1e-4)

    def test_a_period_is_pinned_by_tess_only_when_its_light_rules_out_the_others(self):
        """Two eclipses a turn apart, and TESS watching half way between with nothing there: pinned. A hand-picked period with no such light is not."""
        import gaia_tess_times as gt
        middle, period, step = 59000.0, 10.0, 1 / 48
        got = {"middle": middle, "period": period, "length": 0.3, "eclipses": [{"turn": 0, "depth": 0.1}, {"turn": 1, "depth": 0.1}]}
        t = middle - 1 + np.arange(0, 22, step)
        x = t - middle - np.round((t - middle) / period) * period
        clean = [(t, 1 - 0.09 * (np.abs(x) < 0.15))]
        self.assertTrue(gt.pinned(clean, got))
        x2 = t - middle - np.round((t - middle) / (period / 2)) * (period / 2)         # the half period's eclipses are really there
        self.assertFalse(gt.pinned([(t, 1 - 0.09 * (np.abs(x2) < 0.15))], got))
        self.assertFalse(gt.pinned(clean, {**got, "eclipses": [{"turn": 0, "depth": 0.1}, {"turn": 3, "depth": 0.1}]}))   # never a turn apart
        short = t < middle + 4                                                          # nothing watched half way round
        self.assertFalse(gt.pinned([(t[short], clean[0][1][short])], got))

    def test_a_shallow_second_kind_is_found_in_the_folded_light(self):
        from unittest import mock

        import gaia_tess_times as gt
        period, middle, length = 10.09, 60000.0, 0.24
        r = np.random.default_rng(4)
        t = np.concatenate([a + np.arange(0, 26, 1 / 48) for a in (58460, 59200, 60650)])
        turn = (t - middle) / period
        m = 0.35 * (np.abs(turn - np.round(turn)) * period < length / 2) + r.normal(0, 0.003, len(t))
        got = {"period": period, "middle": middle, "length": length}
        with mock.patch("gaia_tess.sectored", lambda s, v: [(1, t, m, m)]):
            self.assertIsNone(gt.second_kind("x", {}, got))
            shallow = m + 0.03 * (np.abs(turn - 0.63 - np.round(turn - 0.63)) * period < length / 2)
        with mock.patch("gaia_tess.sectored", lambda s, v: [(1, t, shallow, shallow)]):
            found = gt.second_kind("x", {}, got)
        self.assertIsNotNone(found)
        self.assertAlmostEqual(found[0], 0.63, delta=0.01)

    def test_an_eclipse_that_did_not_happen_is_not_timed(self):
        """Two eclipses 10 days apart are watched, and only the first happens: none is timed, and no period comes of it."""
        import gaia_tess_times as gt
        r, curves = np.random.default_rng(7), []
        for a, deep in ((58995.0, 0.12), (59005.0, 0.0)):
            t = a + np.arange(0, 10, 1 / 144)
            x = t - 59000.0 - np.round((t - 59000.0) / 10) * 10
            curves.append((t, 1 - deep * gt.blurred(x, 0.3, 0.3, 1 / 144) + r.normal(0, 0.002, len(t))))
        self.assertIsNone(gt.fit(curves, 59000.0, 10.0, 0.3))
        self.assertFalse(gt.seen((1, curves[1][0], curves[1][1], 1 / 144), 59000.0, 10.0, 0.3))
        self.assertTrue(gt.seen((0, curves[0][0], curves[0][1], 1 / 144), 59000.0, 10.0, 0.3))


if __name__ == "__main__":
    unittest.main()
