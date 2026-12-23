"""Four grading cases that once went wrong: an eclipse timing too loose to explain a fade, one survey's contradiction outvoted by the others,
two weak colours called support in every band, and a chance of zero for a triple's eclipse when no faint night fell outside its windows."""
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Grading(unittest.TestCase):
    def test_a_loose_timing_does_not_explain_a_fade(self):
        import gaia_fades_confidence as fc
        # 2-day period, 0.2-day eclipse, period error 0.001 days, the fade half-way between eclipses about 500 turns before TESS
        kind = {"period": 2.0, "middle": 60000.0, "length": 0.2, "covariance": [[1e-6, 0.0], [0.0, 1e-6]], "eclipses": [{"depth": 0.3}] * 4}
        timed, pixels = {"s": kind}, {"s": {"could be it": ["s"]}}
        level, why = fc.tess_says("s", {"mjd": [59001.0], "depth": 0.1}, timed, pixels)
        self.assertEqual(level, "not explained")
        self.assertGreater(why["timing widens the eclipse"], fc.LOOSE)
        self.assertGreater(why["chance of an eclipse then"], 0.5)
        kind["covariance"] = [[1e-8, 0.0], [0.0, 1e-12]]                 # a sharp timing: the same fade, half-way, is not in an eclipse
        self.assertEqual(fc.tess_says("s", {"mjd": [59001.0], "depth": 0.1}, timed, pixels)[0], "not explained")
        level, why = fc.tess_says("s", {"mjd": [59000.0], "depth": 0.1}, timed, pixels)  # and one in the eclipse is
        self.assertEqual(level, "eclipses in TESS")
        self.assertLess(why["timing widens the eclipse"], fc.LOOSE)
        self.assertAlmostEqual(why["eclipse's own share of the orbit"], 0.1)

    def test_one_survey_normal_in_every_mid_eclipse_contradicts_by_itself(self):
        import gaia_fades_confidence as fc
        sees = {"as good at random": 0.0, "eclipses": [1, 2, 3, 4], "errors": 9.0}
        got = {"surveys": {"A": {**sees, "in the middle": 100, "normal there": 0}, "B": {**sees, "in the middle": 100, "normal there": 0},
                           "C": {"as good at random": 1.0, "eclipses": [], "errors": 0.0, "in the middle": 10, "normal there": 10}}}
        self.assertNotEqual(fc.level(got, False, False, False), "repeating")
        got["surveys"]["C"]["normal there"] = 1
        self.assertEqual(fc.level(got, False, False, False), "repeating")

    def test_two_weak_colours_are_joint_support_not_every_band(self):
        import gaia_fades_bands as fb
        each = [(0.6, 0.4), (0.6, 0.4)]                                  # 1.5 errors each, neither seen by itself
        self.assertEqual(fb.verdict(0.6, 0.28, each), fb.JOINT)
        self.assertEqual(fb.verdict(1.0, 0.1, [(1.0, 0.1), (1.0, 0.1)]), fb.SUPPORTED)

    def test_no_faint_night_outside_the_windows_is_no_chance_of_zero(self):
        import gaia_third_ground as tg
        self.assertAlmostEqual(tg.inside(1, 1, 20 / 1000), 0.02)
        self.assertGreater(tg.inside(1, 1, 0.02), 0)
        self.assertEqual(tg.events([100, 101, 102, 400]), [100, 400])  # three nights of one fade are one event


if __name__ == "__main__":
    unittest.main()
