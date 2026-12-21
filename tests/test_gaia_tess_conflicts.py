"""A fade TESS's timetable leaves out, looked at again: Gaia's own eclipses re-time the period, and Gaia's orbit may put the fade at its other line-up."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Conflicts(unittest.TestCase):
    def eclipse(self, t, middle, period, depth=0.2, half=0.1):
        away = np.abs(((t - middle) / period + 0.5) % 1 - 0.5) * period
        return depth * (away < half)

    def test_gaia_own_eclipses_retime_a_period_tess_has_slightly_wrong(self):
        import gaia_tess_conflicts as gc
        true, told, middle = 4.92809, 4.92850, 60191.34
        r = np.random.default_rng(3)
        tt = np.sort(np.r_[59770 + r.uniform(0, 25, 3000), 60505 + r.uniform(0, 25, 3000)])
        phases, depths = gc.shape(tt, self.eclipse(tt, middle, told), middle, told)
        gt = np.sort(56900 + r.uniform(0, 1800, 300))
        fade = np.array([middle - 362 * true + 0.02])
        gt = np.sort(np.r_[gt, fade, middle + true * np.round((gt[:40] - middle) / true)])      # some in eclipse, besides the fade
        gm = self.eclipse(gt, middle, true) + r.normal(0, 0.003, len(gt))
        got = gc.retimed(gt, gm, fade, middle, told, phases, depths)
        self.assertLess(abs(got["period"] - true), 2e-5)
        self.assertFalse(got["at an edge"])
        self.assertTrue(gc.deep_enough(got["foretold"], [0.2]))
        # TESS's own timetable leaves the fade out
        self.assertLess(np.interp(((fade - middle) / told + 0.5) % 1 - 0.5, phases, depths, period=1)[0], 0.05)

    def test_a_fade_much_deeper_or_shallower_than_foretold_is_not_the_eclipse(self):
        import gaia_tess_conflicts as gc
        self.assertFalse(gc.deep_enough([0.0], [0.07]))
        self.assertFalse(gc.deep_enough([0.12, 0.03], [0.146, 0.12]))
        self.assertTrue(gc.deep_enough([0.17, 0.065], [0.182, 0.063]))

    def test_the_fade_place_looked_at_or_not(self):
        import gaia_tess_conflicts as gc
        got = {"period": 10.0, "middle": 60000.0, "length": 0.4}
        fade = np.array([58003.0, 58003.07])                    # 0.3 of the way round
        t = np.arange(60000, 60025, 1 / 48)
        flat = np.zeros(len(t))
        gt, gm = np.array([57000.0]), np.array([0.0])
        self.assertTrue(gc.place(fade, 0.1, 1.0, got, t, flat, gt, gm)["looked at and normal"])
        dimmer = np.where(np.abs((t - 58003.03) / 10 - np.round((t - 58003.03) / 10)) * 10 < 0.15, 0.08, 0.0)
        self.assertFalse(gc.place(fade, 0.1, 1.0, got, t, dimmer, gt, gm)["looked at and normal"])      # a second kind there
        self.assertFalse(gc.place(fade, 0.1, 1.0, got, t[(t % 10) < 2], flat[(t % 10) < 2], gt, gm)["looked at and normal"])   # nothing looked

    def test_the_fade_at_one_line_up_and_tess_eclipses_at_the_other(self):
        import gaia_tess_conflicts as gc
        from gaia_orbit import crossing
        row = {"period": 104.3, "period_error": 0.15, "t_periastron": -34.5, "t_periastron_error": 2.0, "eccentricity": 0.41, "eccentricity_error": 0.02,
               "arg_periastron": 347.0, "arg_periastron_error": 3.0}
        p, c, e, w = 104.3, -34.5, 0.41, 347.0
        first = crossing(p, c, e, w, 270, 59872.0)
        eclipses = [first, first + 7 * p]
        fade = crossing(p, c, e, w, 90, 57290.0)
        got = gc.other_line_up(row, fade, eclipses)
        self.assertTrue(got["both"])
        self.assertEqual((got["fade at"], got["shares"]), (90, [7]))
        self.assertFalse(gc.other_line_up(row, fade + 20, eclipses)["both"])


if __name__ == "__main__":
    unittest.main()
