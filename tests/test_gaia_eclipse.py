"""Eclipses timed from scattered nights, on stars made up here."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import scipy  # noqa: F401

    import gaia_eclipse as ecl
except ImportError as e:
    raise unittest.SkipTest(f"needs scipy: {e}") from None


def nights(late=lambda t: 0.0, seed=1):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(57000, 61400, 9000))
    return t, ecl.shape([58718.9, 19.5737, 0.5, 0.35, 0.1], t - np.array([late(x) for x in t])) + rng.normal(0, 0.03, len(t))


class Eclipses(unittest.TestCase):
    def test_a_tie_is_settled_by_its_middle_not_by_rounding(self):
        tries = np.arange(10.0)
        self.assertEqual(ecl.least(tries, [5, 3, 1, 1, 1, 1, 1, 2, 4, 6]), (4.0, False))       # five tied: the third of them
        self.assertEqual(ecl.least(tries, [5, 3, 1, 1 + 1e-12, 2, 3, 4, 5, 6, 7]), (2.0, False))  # rounding apart counts as tied
        self.assertEqual(ecl.least(tries, [1, 1, 1, 2, 3, 4, 5, 6, 7, 8]), (1.0, True))         # reaching an end of the search
        self.assertEqual(ecl.least(tries, [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]), (9.0, True))

    def test_the_next_eclipse_is_found_to_within_its_error(self):
        t, off = nights()
        best, others = ecl.timed(t, off, (58718.8, 19.5757), draws=30)
        self.assertAlmostEqual(best[1], 19.5737, delta=0.001)
        self.assertAlmostEqual(best[0] + 137 * best[1], 58718.9 + 137 * 19.5737, delta=max(0.02, 4 * (others[:, 0] + 137 * others[:, 1]).std()))
        self.assertAlmostEqual(best[2], 0.5, delta=0.03)

    def test_an_eclipse_of_days_seen_three_times_is_timed(self):
        rng = np.random.default_rng(4)
        t = np.sort(rng.uniform(57000, 61400, 3000))
        off = ecl.shape([58048.6, 1556.0, 0.26, 6.4, 4.0], t) + rng.normal(0, 0.015, len(t))
        best, others = ecl.timed(t, off, (58048, 1555.8), draws=30, reach=15)
        for k, (true, least) in enumerate(((58048.6, 0.3), (1556.0, 0.2), (0.26, 0.02), (6.4, 0.5), (4.0, 0.8))):
            self.assertAlmostEqual(best[k], true, delta=max(least, 4 * others[:, k].std()))

    def test_a_period_from_three_eclipses_is_as_unsure_as_their_times(self):
        wrong = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            t = np.sort(rng.uniform(57000, 61400, 4000))
            off = ecl.shape([58048.6, 1556.0, 0.26, 6.4, 4.0], t) + rng.normal(0, 0.015, len(t))
            best, cov = ecl.line(ecl.alone(t, off, np.array([58048.6, 1556.0, 0.26, 6.4, 4.0]), np.array([[0.26, 6.4, 4.0]]), 15, draws=40))
            wrong.append((best[1] - 1556.0) / cov[1, 1] ** 0.5)
        self.assertLess(np.sqrt(np.mean(np.square(wrong))), 1.8)
        best, cov = ecl.line([(0, 100.0, 0.1), (1, 200.0, 0.1), (2, 302.0, 0.1)])              # times that disagree widen the error
        self.assertGreater(cov[1, 1] ** 0.5, 0.4)

    def test_an_eclipse_seen_on_one_faded_night_is_not_timed(self):
        best = np.array([58364.1, 1556.0, 0.10, 8.2, 2.4])
        t = np.repeat([58354.0, 58359.3, 58361.5, 58362.4, 58367.4, 58375.0, 59911.1, 59913.1, 59915.1, 59927.2, 59931.1], 3) + np.tile([0, 0.001, 0.002], 11)
        events = ecl.alone(t, ecl.shape(best, t), best, best[None, 2:], 15, draws=20)
        self.assertEqual([e[0] for e in events], [0])                               # the second has one night at half its depth
        drawn = ecl.shared([(0, 58364.1, 0.6)], 1556.0, 0.2, 4000)
        self.assertAlmostEqual((drawn[:, 0] + 2 * drawn[:, 1]).std(), np.hypot(0.6, 0.4), delta=0.03)

    def test_an_eclipse_that_did_not_happen_is_not_timed(self):
        best = np.array([58364.1, 1556.0, 0.10, 8.2, 2.4])
        nights = np.arange(-14, 15) + 0.1
        t = np.sort(np.concatenate([58364 + nights, 59920 + nights, 61476 + nights[:8]]))
        off = ecl.shape(best, t)
        off[t > 59000] = 0.0                                                          # the light stayed constant when the second was due
        self.assertEqual([ecl.windows(t, off, best, 15)[n][0] for n in (0, 1, 2)], ["seen", "not faded", "too few nights"])
        self.assertEqual([e[0] for e in ecl.alone(t, off, best, best[None, 2:], 15, draws=20)], [0])

    def test_a_less_certain_shape_makes_a_less_certain_time(self):
        best = np.array([58364.1, 1556.0, 0.10, 8.2, 2.4])
        t = np.sort(np.concatenate([58350 + np.arange(0, 14) + 0.1, 58700 + np.arange(40.0)]))       # the way down and the floor, never the way up
        off = ecl.shape(best, t) + np.random.default_rng(1).normal(0, 0.003, len(t))
        loose = best[2:] * np.random.default_rng(2).normal(1, [0.01, 0.15, 0.15], (200, 3))
        sure, unsure = (ecl.alone(t, off, best, shapes, 15, draws=100)[0][2] for shapes in (best[None, 2:], loose))
        self.assertGreater(unsure, 1.5 * sure)

    def test_a_time_at_the_edge_of_the_search_is_refused(self):
        best = np.array([58364.1, 1556.0, 0.10, 8.2, 2.4])
        t = 58350 + np.arange(0, 12) + 0.1                                            # fading as the window opens, and never seen to end
        t, off = np.concatenate([t, 58700 + np.arange(40.0)]), np.repeat([0.1, 0.0], [12, 40])
        self.assertEqual(ecl.windows(t, off, best, 15)[0][0], "seen")
        self.assertEqual(ecl.alone(t, off, best, best[None, 2:], 15, draws=20), [])

    def test_the_floor_never_outlasts_the_eclipse(self):
        rng = np.random.default_rng(5)
        t = np.sort(rng.uniform(57000, 61400, 4000))
        off = np.where(ecl.shape([57010, 12.354, 1, 0.2, 0.19], t) > 0, 0.4, 0) + rng.normal(0, 0.02, len(t))
        for fit in (ecl.fitted(t, off, (57010, 12.354)), ecl.second(t, off, 57010, 12.354, draws=2)[0]):
            self.assertLess(fit[-1], fit[-2])

    def test_only_the_true_period_explains_the_fadings(self):
        rng = np.random.default_rng(2)
        t = np.sort(rng.uniform(57000, 61400, 5000))
        off = ecl.shape([57010, 12.354, 0.5, 0.2, 0.02], t) + ecl.shape([57019, 12.354, 0.4, 0.2, 0.02], t) + rng.normal(0, 0.02, len(t))
        caught, all_, normal = ecl.explained(t, off, 12.354, (0.22, 0.22), 0.25)
        self.assertGreater(caught, 0.95 * all_)
        self.assertLess(normal, 0.2 * caught)
        self.assertLess(ecl.explained(t, off, 64.40, (0.22, 0.22), 0.25)[0], 0.3 * all_)

    def test_the_second_eclipse_is_timed_with_the_period_held(self):
        rng = np.random.default_rng(2)
        t = np.sort(rng.uniform(57000, 61400, 5000))
        off = ecl.shape([57010.07, 12.354, 0.5, 0.2, 0.02], t) + rng.normal(0, 0.02, len(t))
        best, others = ecl.second(t, off, 57010.0, 12.354, draws=20)
        self.assertAlmostEqual(best[0], 57010.07, delta=0.01)
        self.assertAlmostEqual(best[1], 0.5, delta=0.05)
        self.assertLess(others[:, 0].std(), 0.01)

    @unittest.skipUnless(importlib.util.find_spec("astropy"), "needs astropy")
    def test_a_time_at_the_suns_centre_is_not_a_clock_on_earth(self):
        ra, dec = 90.0, 23.4                                                        # on the ecliptic, opposite the Sun about 21 December
        utc, hjd = ecl.from_earth(61395.0, ra, dec)
        self.assertAlmostEqual((61395.0 - utc) * 86400, 69.2 + 490, delta=15)      # Earth is nearer the star then, so it sees it sooner
        self.assertAlmostEqual((61395.0 + 2400000.5 - hjd) * 86400, 69.2, delta=6)

    def test_eclipses_that_come_early_and_late_are_seen_to(self):
        t, off = nights(lambda x: 0.1 * np.sin(2 * np.pi * (x - 57000) / 4400))
        best = np.array([58718.9, 19.5737, 0.5, 0.35, 0.1])
        late = [x[2] for x in ecl.early_or_late(t, off, best)]
        self.assertGreater(late[1] - late[3], 0.1)
        self.assertLess(np.ptp([x[2] for x in ecl.early_or_late(*nights(), best)]), 0.04)


if __name__ == "__main__":
    unittest.main()
