"""A period from every fade at once, on made-up fades of a long orbit and on fades with none."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


def nights(seed, period=None, lasts=1.0, number=12):
    """(times of the fades, times of normal measurements)."""
    r = np.random.default_rng(seed)
    t = np.sort(r.integers(0, 3500, 1500) + r.uniform(0.1, 0.4, 1500)) + 57000
    if period:
        low = np.abs((t - 57100) % period - period / 2) < lasts / 2
    else:
        low = np.isin(np.arange(1500), r.choice(1500, number, replace=False))
    return t[low], t[~low]


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Events(unittest.TestCase):
    def test_a_long_orbit_is_found_with_a_stray_fade_among_them(self):
        import gaia_fades_events as fe
        fades, normal = nights(1, 120.4)
        got = fe.timed(fades, normal, 1.3, number=20)
        self.assertTrue(got["found"], got)
        self.assertAlmostEqual(got["period"], 120.4, delta=0.1)
        got = fe.timed(np.sort(np.append(fades, 58321.7)), normal, 1.3, number=3)
        self.assertTrue(got["found"], got)                        # left out, or taken as the other eclipse
        self.assertAlmostEqual(got["period"], 120.4, delta=0.1)

    def test_a_noisy_night_rules_out_nothing(self):
        import gaia_fades_events as fe
        got = fe.telling(np.array([1.0]), np.array([0.06]), np.array([2.0, 3.0, 4.0]), np.array([0.0, 0.0, 0.03]), np.array([0.004, 0.04, 0.004]))
        self.assertEqual(list(got), [2.0])

    def test_a_fade_is_disputed_only_by_the_same_moment(self):
        import gaia_fades_events as fe
        error = np.full(4, 0.01)
        got = fe.disputed(np.array([10.0, 20.0]), np.array([0.2, 0.2]), np.array([10.0, 10.005, 20.0, 20.021]), np.array([0.2, 0.0, 0.2, 0.0]), error)
        self.assertEqual(list(got), [True, False])               # the second is a fade of half an hour, normal again at the next visit

    def test_a_fade_of_one_colour_is_kept_and_still_searched(self):
        import gaia_fades_events as fe
        fades, normal = nights(1, 120.4)
        t = np.r_[fades, normal, fades + 0.004]                  # a second filter at the same moments sees nothing
        off, error = np.r_[np.full(len(fades), 0.2), np.zeros(len(normal) + len(fades))], np.full(len(t), 0.01)
        was, tried = (fe.seen, fe.timed), []
        fe.seen = lambda star, where: (fades, np.full(len(fades), 0.2), normal, (t, off, error))
        fe.timed = lambda some, usual, longest: tried.append(len(some))
        try:
            _, got = fe.one({"source_id": "1", "ra": 0, "dec": 0})
        finally:
            fe.seen, fe.timed = was
        self.assertEqual((len(got["disputed"]), len(got["fades"]), tried[0]), (len(fades),) * 3)

    def test_fades_at_random_have_no_period(self):
        import gaia_fades_events as fe
        for seed in (2, 3):
            got = fe.timed(*nights(seed), 1.3, number=20)
            self.assertFalse(got["found"], got)
        self.assertIsNone(fe.timed(*nights(4, number=2), 1.3, number=20))


if __name__ == "__main__":
    unittest.main()
