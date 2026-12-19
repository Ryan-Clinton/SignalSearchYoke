"""The check of an orbit on the sky against the star's velocities, on pairs made up here."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import gaia_velocity as vel
except ImportError as e:
    raise unittest.SkipTest(f"needs the Gaia environment: {e}") from None


def pair(star, other, share, period=90.0, tilt=55.0, parallax=0.56):
    """The orbit on the sky, and the star's half swing, of two stars of which the second gives `share` of the light."""
    apart = np.cbrt((star + other) * (period / 365.25) ** 2)
    own = apart * other / (star + other)
    light = apart * abs(other / (star + other) - share)
    orbit = {"semi_major_axis": (light * parallax, 0.002 * light), "parallax": (parallax, 0.001), "inclination": (tilt, 0.2),
             "period": (period, 0.01), "eccentricity": (0.0, 1e-6)}
    return orbit, 2 * np.pi * own * vel.AU_DAY * np.sin(np.radians(tilt)) / period


class Velocity(unittest.TestCase):
    def test_a_dark_companion_is_weighed_and_found_dark(self):
        orbit, swing = pair(4, 9, 0)
        got = vel.judged(orbit, swing, 0.3, draws=20000)
        self.assertGreater(got["draws in which a dark companion would do"], 0.2)
        one = got["companion"]["star of 4 Suns"]
        self.assertAlmostEqual(one["Suns"][1], 9, delta=0.2)
        self.assertLess(one["share of the light"][0], 0)

    def test_a_shining_companion_is_not_taken_for_a_dark_one(self):
        orbit, swing = pair(4, 9, 0.12)
        got = vel.judged(orbit, swing, 0.3, draws=20000)
        self.assertEqual(got["draws in which a dark companion would do"], 0)
        self.assertAlmostEqual(got["companion"]["star of 4 Suns"]["share of the light"][1], 0.12, delta=0.01)

    def test_the_orbit_comes_back_from_the_velocities(self):
        rng = np.random.default_rng(1)
        mjd = np.sort(rng.uniform(56870, 58860, 25))
        v = vel.velocity([88.4, 30, 0.1, 0.05, 60, 12], mjd) + rng.normal(0, 1, 25)
        p, errors, scatter = vel.fitted(mjd, v, 88.9)
        self.assertAlmostEqual(p[0], 88.4, delta=0.1)
        self.assertAlmostEqual(abs(p[4]), 60, delta=2)
        self.assertLess(scatter, 2)

    def test_a_poor_velocity_counts_for_little_and_the_period_is_found_unasked(self):
        rng = np.random.default_rng(1)
        mjd, error = np.sort(rng.uniform(56870, 58860, 25)), np.full(25, 0.5)
        v = vel.velocity([88.4, 30, 0, 0, 60, 12], mjd) + rng.normal(0, 0.5, 25)
        v[7], error[7] = v[7] + 60, 60
        self.assertAlmostEqual(abs(vel.fitted(mjd, v, 88.9, error)[0][4]), 60, delta=1)
        self.assertAlmostEqual(vel.any_period(mjd, v, error)[0][0], 88.4, delta=0.3)

    def test_correlations_are_read_in_their_order(self):
        n = len(vel.ORDER)
        want = np.eye(n)
        a, i = vel.ORDER.index("semi_major_axis"), vel.ORDER.index("inclination")
        want[a, i] = want[i, a] = 0.5
        text = "(" + ",".join(str(want[r, c]) for c in range(1, n) for r in range(c)) + ")"
        self.assertEqual(vel.related(text, ("semi_major_axis", "inclination")).tolist(), [[1, 0.5], [0.5, 1]])
        self.assertEqual(vel.related(text, ("semi_major_axis", "period")).tolist(), [[1, 0], [0, 1]])

    def test_velocities_with_no_orbit_in_them_leave_their_scatter(self):
        rng = np.random.default_rng(4)
        mjd, v = np.sort(rng.uniform(56870, 58860, 40)), rng.normal(0, 50, 40)
        self.assertGreater(vel.fitted(mjd, v, 500.0)[2], vel.SETTLED * v.std(ddof=1))


if __name__ == "__main__":
    unittest.main()
