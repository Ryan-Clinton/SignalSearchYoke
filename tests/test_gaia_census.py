"""The Gaia census' rules, offline: which recorded places are trusted, how
files become recordings, and which stars a beam holds."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import gaia_census as census  # noqa: E402
import gaia_curves as curves  # noqa: E402
import gaia_rank as rank  # noqa: E402
from gaia_overlap import days_outside, unit  # noqa: E402


def row(**over):
    return {"url": "u", "target": "HIP1", "telescope": "GBT", "ra": 10.0, "decl": 20.0, "mjd": 57000.0,
            "center_freq": 1500.0, **over}


class Places(unittest.TestCase):
    def test_north_is_taken_as_recorded(self):
        self.assertEqual(census.place(row(), {}), ("north", 20.0))

    def test_an_unchecked_southern_record_is_not_trusted(self):
        self.assertIsNone(census.place(row(decl=-20.0), {})[1])

    def test_a_correction_replaces_the_record_and_an_empty_one_rejects_it(self):
        self.assertEqual(census.place(row(decl=-5.9), {"u": "-6.1"})[1], -6.1)
        self.assertIsNone(census.place(row(), {"u": ""})[1])

    def test_a_field_is_trusted_on_the_receivers_pattern_only(self):
        # the galactic centre, 17 h 45 m 37.2 s, -28 d 56 m 10 s
        field = {"telescope": "Parkes", "target": "G0.00+0.00", "ra": 266.405}
        self.assertEqual(census.place(row(**field, decl=-28.936), {})[1], -28.936)
        self.assertIsNotNone(census.place(row(**field, decl=-28.936 + 29.3 / 60), {})[1])
        self.assertIsNone(census.place(row(**field, decl=-28.936 + 15 / 60), {})[1])


class Recordings(unittest.TestCase):
    def test_files_of_one_minute_and_place_are_one_recording(self):
        files = [row(), row(url="v", center_freq=1700.0), row(url="w", mjd=57000.01), row(url="x", telescope="APF")]
        got, _ = census.looks(files, {})
        self.assertEqual(len(got), 2)
        self.assertEqual(got[0]["mhz"], 1600.0)

    def test_a_beam_holds_what_is_within_half_its_width(self):
        half = census.half_width("GBT", 1400.0)
        self.assertAlmostEqual(half * 120, 9.0)
        beams, edge = unit(np.array([10.0]), np.array([0.0])), np.cos(np.radians([half]))
        stars = unit(np.array([10.0, 10.0, 10.0]), np.array([0.0, half * 0.99, half * 1.01]))
        self.assertEqual([(k, list(at)) for k, at in census.in_beams(stars, beams, edge, chunk=2)], [(0, [0]), (1, [0])])

    def test_days_outside(self):
        self.assertEqual([days_outside(10, 20, np.array(t)) for t in ([15.0], [1.0, 23.0], [4.0])], [0, 3, 6])


class Dimness(unittest.TestCase):
    def rows(self, dim):
        """A measurement every 10 days, quiet to a millimagnitude, fainter by 0.1 on the given days."""
        return [[2000.0 + d, 12.0 + 0.001 * (d // 10 % 2) + (0.1 if d in dim else 0.0)] for d in range(0, 400, 10)]

    def verdict(self, dim, day):
        return curves.judge(self.rows(dim), [2000.0 + day + curves.GAIA_MJD])["recordings"][0]["verdict"]

    def test_bracketed_one_side_and_not_dim(self):
        self.assertEqual(self.verdict({100, 110}, 105), "bracketed")
        self.assertEqual(self.verdict({100}, 105), "one side")
        self.assertEqual(self.verdict({100, 200}, 150), "not dim")     # between two dips, in neither

    def test_two_eclipses_are_not_one_dimming(self):
        at = [2105.0 + curves.GAIA_MJD]
        rows = self.rows({100, 110})
        self.assertEqual(curves.judge(rows, at, 2.5)["recordings"][0]["verdict"], "bracketed by eclipses")
        self.assertEqual(curves.judge(rows, at, 2000.0)["recordings"][0]["verdict"], "bracketed")

    def test_a_recording_outside_the_light_curve_is_not_judged(self):
        self.assertEqual(curves.judge(self.rows(set()), [2000.0 - 5 + curves.GAIA_MJD])["recordings"], [])

    def test_far_measurements_do_not_bracket(self):
        rows = [r for r in self.rows({100, 200}) if not 100 < r[0] - 2000 < 200]
        self.assertEqual(curves.judge(rows, [2150.0 + curves.GAIA_MJD])["recordings"][0]["verdict"], "not dim")


class Events(unittest.TestCase):
    def test_the_event_is_the_run_round_the_largest_departure_or_the_recording(self):
        t, off = np.arange(8.0), np.array([0, .3, .2, 0, 0, .1, .1, 0])
        self.assertEqual(rank.event(t, off, 0.01), (1, 2, 1))
        self.assertEqual(rank.event(t, off, 0.01, at=5.5), (5, 6, 1))
        self.assertEqual(rank.event(t, -off, 0.01), (1, 2, -1))
        self.assertIsNone(rank.event(t, off, 0.1))

    def test_close_doubles(self):
        self.assertEqual(rank.close_double(["1 60.0 8 9", "2 0.3 9.1 9.4"]), "2 0.3 9.1 9.4")
        self.assertIsNone(rank.close_double(["1 0.6 7.7 10.0", "2 1.0 9.1"]))

    def test_scores_compare_with_stars_of_like_brightness(self):
        star = {"median_mag_g_fov": "9", "mad_mag_g_fov": "0.002", "max_mag_g_fov": "9.01", "min_mag_g_fov": "8.99"}
        rows = [{**star, "source_id": str(k)} for k in range(9)] + [{**star, "source_id": "9", "max_mag_g_fov": "9.2"}]
        got = rank.scores(rows)
        self.assertAlmostEqual(got["0"]["dims"], 5.0)
        self.assertAlmostEqual(got["9"]["dims"], 100.0)
        self.assertAlmostEqual(got["9"]["brightens"], 5.0)


if __name__ == "__main__":
    unittest.main()
