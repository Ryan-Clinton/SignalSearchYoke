"""A period is found from dips made up on one, and a star normal in mid-eclipse rules it out."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Period(unittest.TestCase):
    def test_the_period_left(self):
        import gaia_tess_period as tp
        true, start = 14.731, 58739.58
        t = np.concatenate([a + np.arange(0, 26, 1 / 24) for a in (58738, 59790, 59820, 60370)])
        away = np.abs((t - start) / true - np.round((t - start) / true)) * true
        off = np.where(away < 0.1, 0.1, 0.0)
        dips = [(start + n * true, 0.1, 0.2, False) for n in range(120) if np.min(np.abs(t - start - n * true)) < 0.03]
        fade = {"mjd": [start - 60 * true] * 2, "depth": 0.1}
        got = tp.left(dips, fade, [(t, off, 0.1, 0.002, False)])
        self.assertEqual(len(got), 1)
        self.assertAlmostEqual(got[0]["period"], true, places=2)
        self.assertEqual(tp.left(dips, fade, [(t, off, 0.1, 0.002, False), (np.array([start + 9 * true, start + 9 * true + 0.01]), np.zeros(2), 0.1, 0.002, True)]), [])

    def test_two_kinds_of_eclipse_unevenly_spaced(self):
        import gaia_tess_period as tp
        period, start, second = 20.0, 58700.0, 0.3
        t = np.concatenate([a + np.arange(0, 26, 1 / 24) for a in (58695, 59400, 60100)])
        def light(at):
            turn = (at - start) / period
            return np.where(np.abs(turn - np.round(turn)) * period < 0.15, 0.2, 0.0) + np.where(np.abs(turn - second - np.round(turn - second)) * period < 0.15, 0.13, 0.0)
        dips = [(start + (n + k) * period, d, 0.3, False) for n in range(-5, 100) for k, d in ((0, 0.2), (second, 0.13)) if np.min(np.abs(t - start - (n + k) * period)) < 0.03]
        self.assertEqual([len(k) for k in tp.kinds(dips)], [sum(d[1] == 0.2 for d in dips), sum(d[1] == 0.13 for d in dips)])
        fade = {"mjd": [start + (-40 + second) * period] * 2, "depth": 0.13}           # Gaia caught the shallower kind
        series = lambda deep: [(t, light(t), deep, 0.002, False)]
        self.assertEqual(tp.left(dips, fade, series(0.165)), [])                     # one kind: nothing fits
        got = tp.two_kinds(dips, fade, series)
        self.assertTrue(got)
        self.assertTrue(all(abs(g["period"] - period) < 0.01 and g["fade in"] == "shallower" for g in got))
        self.assertAlmostEqual(got[0]["other kind"][0], 1 - second, places=2)
        self.assertEqual(got[0]["length"], 0.3)
        # one of the other kind's dips two run together, long and its middle 0.25 days off: still at one place round
        joined = [(d[0] + 0.25, d[1], 1.0, d[3]) if d[1] == 0.13 and k == 0 else d for k, d in enumerate(dips)]
        self.assertTrue(tp.two_kinds(joined, fade, series))
        alone = tp.two_kinds(dips, None, series)
        self.assertTrue(alone and all(abs(g["period"] - period) < 0.01 for g in alone))
        # the shallower dips moved off one place round: no period
        moved = [(d[0] + (0.0 if d[1] == 0.2 else 3.0 * (i % 2)), *d[1:]) for i, d in enumerate(dips)]
        self.assertEqual(tp.two_kinds(moved, None, lambda deep: [(t, np.zeros(len(t)), deep, 0.002, False)]), [])

    def test_two_kinds_alike_in_depth_parted_by_place(self):
        import gaia_tess_period as tp
        period, start, second = 34.1, 60579.25, 0.339           # a third of the way round, near enough: folded on 11.37 days the two kinds look one
        t = np.concatenate([a + np.arange(0, b, 1 / 24) for a, b in ((58738.7, 20), (59852.9, 28), (60558.9, 51))])
        def light(at):
            turn = (at - start) / period
            return np.where((np.abs(turn - np.round(turn)) * period < 0.15) | (np.abs(turn - second - np.round(turn - second)) * period < 0.15), 0.6, 0.0)
        dips = [(start + (n + k) * period, 0.6, 0.4, False) for n in range(-60, 10) for k in (0, second) if np.min(np.abs(t - start - (n + k) * period)) < 0.03]
        self.assertGreaterEqual(len(dips), 3)
        self.assertIsNone(tp.kinds(dips))                                           # alike in depth
        fade = {"mjd": [start + (-76 + second) * period] * 2, "depth": 0.43}
        series = lambda deep: [(t, light(t), deep, 0.002, False)]
        self.assertEqual([p for p in tp.left(dips, fade, series(0.6)) if abs(p["period"] - period) < 0.1], [])
        got = tp.two_kinds(dips, fade, series)
        self.assertTrue(got)
        self.assertTrue(all(abs(g["period"] - period) < 0.02 and g["fade in"] == "alike" for g in got))
        self.assertAlmostEqual(min(got[0]["other kind"][0], 1 - got[0]["other kind"][0]), second, places=2)
        self.assertGreater(len(tp.by_place(dips + [(start + 7.3 + 11 * k, 0.6, 0.4, False) for k in range(30)], fade)), 0)  # many: the ways are counted

    def test_a_long_dip_has_a_middle_less_sure(self):
        import gaia_tess_period as tp
        period, start = 3.15, 58700.0
        t = start + np.arange(-1, 60, 1 / 24)
        turn = (t - start) / period
        light = np.where(np.abs(turn - np.round(turn)) * period < 0.06, 0.06, 0.0)
        dips = [(start + k * period, 0.06, 0.17, False) for k in range(19)]
        dips[7] = (dips[7][0] + 0.2, 0.06, 0.75, False)                            # two run together: 18 hours, its middle 0.2 days late
        fade = {"mjd": [start - 400 * period] * 2, "depth": 0.07}
        near = [p for p in tp.left(dips, fade, [(t, light, 0.06, 0.002, False)]) if abs(p["period"] - period) < 0.01]
        self.assertEqual(len(near), 1)

    def test_one_absent_eclipse_rules_a_period_out(self):
        import gaia_tess_period as tp
        start, period = 58700.0, 10.0
        t = np.concatenate([np.arange(start - 2 + k * period, start + 2 + k * period, 1 / 24) for k in range(5)])
        middle = np.abs(t - start - np.round((t - start) / period) * period) < 0.15
        dips, fade = [(start + k * period, 0.1, 0.3, False) for k in range(4)], {"mjd": [start - 600] * 2, "depth": 0.1}
        near = [p for p in tp.left(dips, fade, [(t, np.where(middle, 0.1, 0.0), 0.1, 0.002, False)]) if abs(p["period"] - period) < 0.1]
        self.assertEqual(len(near), 1)
        self.assertEqual(tp.left(dips, fade, [(t, np.where(middle & (t < start + 35), 0.1, 0.0), 0.1, 0.002, False)]), [])

    def test_surveys_that_disagree_on_an_eclipse_are_not_averaged(self):
        import gaia_tess_period as tp
        start, long = 58700.0, 0.3
        tess = (start + np.arange(-0.04, 0.04, 0.004), np.full(20, 0.2), 0.2, 0.002, False)        # twenty of TESS's, in eclipse
        ground = (np.array([start - 0.01, start + 0.01]), np.zeros(2), 0.2, 0.005, True)         # two good ones from the ground, normal
        each = tp.turns(10.0, start, long, [tess, ground])
        self.assertEqual(tp.verdict(*each[0]), "disputed")
        self.assertIsNone(tp.settled([{"period": 10.0, "disputed": 1, "normal": 0, "seen from the ground": 3, "measured from the ground": 3}], [ground]))

    def test_no_period_shorter_than_twice_the_dip(self):
        import gaia_tess_period as tp
        dips = [(58700.0 + k * 3.0, 0.1, 1.0, False) for k in range(4)]          # day-long dips every 3 days
        self.assertTrue(all(p["period"] >= 2.0 for p in tp.left(dips, None, [])))

    def test_tess_alone_needs_two_dips(self):
        import gaia_tess_period as tp
        self.assertEqual(tp.left([(58700.0, 0.1, 0.3, False)], None, []), [])

    def test_the_ground_chooses_between_periods(self):
        import gaia_tess_period as tp
        start, period, r = 59800.0, 41.28, np.random.default_rng(2)
        dips, fade = [(start, 0.12, 0.3, False), (start + 18 * period, 0.12, 0.3, False)], {"mjd": [start - 39 * period] * 2, "depth": 0.12}
        t = np.sort(np.r_[start + r.uniform(-1500, 900, 400), [start + n * period for n in (-17, -10, -2, 1, 11)]])
        t = t[(np.abs(t - start) > 0.3)]
        off = np.where(np.abs(t - start - np.round((t - start) / period) * period) < 0.15, 0.12, 0.0) + r.normal(0, 0.01, len(t))
        watched = np.concatenate([middle + np.arange(-13, 13, 1 / 24) for middle in (start, start + 18 * period, start + 500)])
        came = np.abs(watched - start - np.round((watched - start) / period) * period) < 0.15
        series = [(t, off, 0.12, 0.01, True), (watched, np.where(came, 0.12, 0.0), 0.12, 0.002, False)]
        kept = tp.left(dips, fade, series)
        self.assertAlmostEqual(tp.settled(kept, series)["period"], period, places=1)
        self.assertIsNone(tp.settled([kept[0], dict(kept[0])], series))


if __name__ == "__main__":
    unittest.main()
