"""The Gaia census' rules, offline: which recorded places are trusted, how
files become recordings, and which stars a beam holds."""
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import gaia_census as census  # noqa: E402
import gaia_curves as curves  # noqa: E402
import gaia_ground as ground  # noqa: E402
import gaia_orbit as orbit  # noqa: E402
import gaia_rank as rank  # noqa: E402
from gaia_overlap import days_outside, unit  # noqa: E402


def row(**over):
    return {"id": 0, "url": "u", "target": "HIP1", "telescope": "GBT", "ra": 10.0, "decl": 20.0, "mjd": 57000.0,
            "center_freq": 1500.0, **over}


def field(node, offset, start="58372_57927", target="G303.22-42.92"):
    """A field's file of one node, `offset` arcminutes (east + north j) from the field's centre."""
    lon, lat = np.radians(303.22), np.radians(-42.92)
    c = census.GALACTIC.T @ np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    east = np.cross([0, 0, 1], c)
    east /= np.linalg.norm(east)
    v = c + (offset.real * east + offset.imag * np.cross(c, east)) / 60 * np.pi / 180
    v /= np.linalg.norm(v)
    return row(telescope="Parkes", target=target, url=f"http://x/blc{node}/guppi_{start}_1_{target}_0001.0000.h5",
               ra=float(np.degrees(np.arctan2(v[1], v[0])) % 360), decl=float(np.degrees(np.arcsin(v[2]))))


NODES = [f"{n // 8}{n % 8}" for n in range(1, 27)]


def scan(turn=40, **moved):
    """All 26 files of a scan with the receiver turned by some degrees; `moved` puts a beam elsewhere."""
    out = []
    for n in NODES:
        b = census.node_beam(*n)
        r, a = census.RECEIVER[b]
        out.append(field(n, moved.get(f"b{b}", r * np.exp(1j * np.radians(a + turn)))))
    return out


class Places(unittest.TestCase):
    def test_north_is_taken_as_recorded(self):
        self.assertEqual(census.place(row(), {}, {}), ("north", 20.0))

    def test_an_unchecked_southern_record_is_not_trusted(self):
        self.assertIsNone(census.place(row(decl=-20.0), {}, {})[1])

    def test_a_correction_replaces_the_record_and_an_empty_one_rejects_it(self):
        self.assertEqual(census.place(row(decl=-5.9), {"u": "-6.1"}, {})[1], -6.1)
        self.assertIsNone(census.place(row(), {"u": ""}, {})[1])

    def test_nodes_to_beams(self):
        self.assertEqual([census.node_beam(*n) for n in ("01", "02", "03", "32", "30", "00")], [1, 1, 2, 13, 12, 12])

    def test_every_beam_of_a_scan_in_place_is_trusted(self):
        self.assertTrue(all(ok for _, _, ok in census.field_beams(scan()).values()))

    def test_an_outer_beam_filed_at_the_centre_is_not(self):
        bad = {b for _, b, ok in census.field_beams(scan(b9=0j)).values() if not ok}
        self.assertEqual(bad, {9})

    def test_a_beam_on_its_ring_at_another_beams_place_is_not(self):
        r, a = census.RECEIVER[3]
        bad = {b for _, b, ok in census.field_beams(scan(b2=r * np.exp(1j * np.radians(a + 40)))).values() if not ok}
        self.assertEqual(bad, {2})

    def test_with_every_beam_at_the_centre_only_the_central_one_is_trusted(self):
        good = {b for _, b, ok in census.field_beams(scan(**{f"b{b}": 0j for b in range(1, 14)})).values() if ok}
        self.assertEqual(good, {1})


class Recordings(unittest.TestCase):
    def test_files_of_one_minute_and_place_are_one_recording(self):
        files = [row(), row(url="v", center_freq=1700.0), row(url="w", mjd=57000.01), row(url="x", telescope="APF")]
        got, _ = census.looks(files, {})
        self.assertEqual(len(got), 2)
        self.assertEqual([(b["mhz"], len(b["files"])) for b in got[0]["bands"]], [(1500.0, 1), (1700.0, 1)])

    def test_a_scan_is_thirteen_recordings_that_keep_their_files(self):
        files = [{**f, "id": k} for k, f in enumerate(scan())]
        got, _ = census.looks(files, {})
        self.assertEqual(sorted(r["beam"] for r in got), list(range(1, 14)))
        self.assertEqual(sorted(i for r in got for b in r["bands"] for i in b["files"]), list(range(26)))
        self.assertTrue(all(b["fine"] for r in got for b in r["bands"]))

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

    def test_bracketed_changed_and_normal(self):
        self.assertEqual(self.verdict({100, 110}, 105), "bracketed")
        self.assertEqual(self.verdict({100}, 105), "changed between")
        self.assertEqual(self.verdict({100, 200}, 155), "normal on both sides")     # between two dips, in neither

    def test_two_eclipses_are_not_one_dimming(self):
        at = [2105.0 + curves.GAIA_MJD]
        rows = self.rows({100, 110})
        self.assertEqual(curves.judge(rows, at, 2.5)["recordings"][0]["verdict"], "bracketed by eclipses")
        self.assertEqual(curves.judge(rows, at, 2000.0)["recordings"][0]["verdict"], "bracketed")

    def test_a_recording_outside_the_light_curve_is_not_judged(self):
        self.assertEqual(curves.judge(self.rows(set()), [2000.0 - 5 + curves.GAIA_MJD])["recordings"], [])

    def test_far_measurements_say_nothing(self):
        rows = [r for r in self.rows({100, 200}) if not 100 < r[0] - 2000 < 200]
        self.assertEqual(curves.judge(rows, [2150.0 + curves.GAIA_MJD])["recordings"][0]["verdict"], "unknown")
        self.assertEqual(curves.judge(rows, [2110.0 + curves.GAIA_MJD])["recordings"][0]["verdict"], "dim, other side unknown")

    def test_a_poor_measurement_does_not_make_a_recording_bracketed(self):
        rows = [[*r, 8, 500.0] for r in self.rows({100, 110})]
        at = [2105.0 + curves.GAIA_MJD]
        self.assertEqual(curves.judge(rows, at)["recordings"][0]["verdict"], "bracketed")
        rows[11][2] = 3                             # three detectors only: left out, and the next one is normal
        self.assertEqual(curves.judge(rows, at)["recordings"][0]["verdict"], "changed between")


class FromTheGround(unittest.TestCase):
    def test_a_fading_is_measured_against_the_neighbours(self):
        rng, t = np.random.default_rng(2), np.arange(58000.0, 60000.0)
        haze = 0.05 * ((t > 58500) & (t < 58560))                     # every star fainter: not the star
        peers = [(t, haze + rng.normal(0, 0.02, len(t))) for _ in range(5)]
        star = (t, haze + rng.normal(0, 0.02, len(t)) + 0.04 * ((t >= 59000) & (t <= 59050)))
        seen = ground.fading(star, peers, 59000, 59050)
        self.assertAlmostEqual(seen["ground_depth"], 0.04, delta=0.01)
        self.assertEqual((seen["as_deep"], seen["neighbours_as_deep"]), (0, 0))
        self.assertGreaterEqual(seen["like_stretches"], 10)
        self.assertLess(abs(ground.fading(star, peers, 58501, 58559)["ground_depth"]), 0.01)
        self.assertIsNone(ground.fading(star, peers, 61000, 61010)["ground_depth"])

    @unittest.skipUnless(find_spec("astropy"), "needs docs/environments/gaia-ground-windows.txt")
    def test_a_repeat_is_found_through_the_gaps_between_seasons(self):
        rng, t = np.random.default_rng(3), np.arange(58000.0, 60500.0)
        t = t[(t % 365.25 < 220) & (rng.uniform(size=len(t)) < 0.6)]
        got = ground.rhythm((t, 0.02 * np.sin(2 * np.pi * t / 102.6) + rng.normal(0, 0.02, len(t))))
        self.assertAlmostEqual(got["days"], 102.6, delta=1.0)
        self.assertAlmostEqual(got["half_swing"], 0.02, delta=0.004)


class Orbits(unittest.TestCase):
    def row(self, **over):
        """A made-up solution whose period and time of closest approach go together, and nothing else does."""
        order = orbit.NAMES
        pairs = [(i, j) for j in range(12) for i in range(j)]
        tied = {tuple(sorted((order.index("period"), order.index("t_periastron"))))}
        value = {"parallax": 1.0, "semi_major_axis": 1.0, "period": 1000.0, "eccentricity": 0.3, "inclination": 90.0}
        return {"solution_type": "Orbital", "bit_index": "8191", "correlations": "(" + ", ".join("0.9" if p in tied else "0.0" for p in pairs) + ")",
                **{n: value.get(n, 0.0) for n in order}, **{f"{n}_error": 0.01 for n in order}, "period_error": 10.0, "t_periastron_error": 20.0, **over}

    def test_the_correlations_are_in_the_tables_own_order(self):
        self.assertEqual(orbit.NAMES[5:], ("semi_major_axis", "arg_periastron", "pos_ascending_node", "inclination", "eccentricity", "period",
                                           "t_periastron"))
        x, _ = orbit.draws(self.row(), 20000)
        together = np.corrcoef([x[n] for n in orbit.NAMES])
        k, m = orbit.NAMES.index("period"), orbit.NAMES.index("t_periastron")
        self.assertAlmostEqual(together[k, m], 0.9, delta=0.02)
        together[k, m] = together[m, k] = 0
        self.assertLess(np.abs(together - np.eye(12)).max(), 0.05)
        self.assertAlmostEqual(x["t_periastron"].std(), 20, delta=1)

    def test_the_last_correlation_is_the_period_with_the_closest_approach(self):
        made = self.row()["correlations"].strip("()").split(", ")
        self.assertEqual(made.index("0.9"), 65)

    def test_an_orbit_from_movement_and_velocity_has_its_own_order(self):
        names, _ = orbit.ORDERS["AstroSpectroSB1"]                             # the manual's entry for bit_index, 32767
        self.assertEqual(names[8:], ("inclination", "semi_amplitude_primary", "center_of_mass_velocity", "eccentricity", "period", "t_periastron"))
        pairs = [(i, j) for j in range(14) for i in range(j)]
        tied = (names.index("arg_periastron"), names.index("t_periastron"))
        row = self.row(solution_type="AstroSpectroSB1", bit_index="32767", correlations="(" + ", ".join("0.8" if p == tied else "0.0" for p in pairs) + ")",
                       **{n: 1.0 for n in names[9:11]}, **{f"{n}_error": 0.01 for n in names[9:11]})
        x, _ = orbit.draws(row, 20000)
        self.assertAlmostEqual(np.corrcoef(x["arg_periastron"], x["t_periastron"])[0, 1], 0.8, delta=0.02)
        self.assertLess(abs(np.corrcoef(x["period"], x["t_periastron"])[0, 1]), 0.05)

    def test_a_solution_of_another_kind_is_refused(self):
        for over in ({"bit_index": "8155"}, {"solution_type": "OrbitalAlternative"}):
            with self.assertRaises(SystemExit):
                orbit.draws(self.row(**over))

    def test_crossings_of_a_round_orbit_are_half_a_period_apart(self):
        a, b = (float(orbit.crossing(1000.0, 0.0, 0.0, 0.0, d, orbit.EPOCH + 400)) - orbit.EPOCH for d in (90, 270))
        self.assertAlmostEqual(a, 250)
        self.assertAlmostEqual(abs(a - b), 500)

    def test_the_distance_at_a_crossing_of_a_long_orbit(self):
        near, fast = orbit.there(2.0, 0.5, 90.0, 90, 365.25)               # closest approach at the crossing
        far, slow = orbit.there(2.0, 0.5, 90.0, 270, 365.25)
        self.assertAlmostEqual(near, 1.0)
        self.assertAlmostEqual(far, 3.0)
        self.assertAlmostEqual(near * fast, far * slow)                    # equal areas in equal times

    def test_a_companion_gives_a_smaller_share_of_a_brighter_stars_light(self):
        masses, shares = orbit.ordinary(1.0)
        self.assertAlmostEqual(shares[-1], 0.5)                             # its equal gives half
        self.assertLess(orbit.ordinary(1.0, 3.0)[1][-1], 0.25)

    def test_an_equal_dark_companion(self):
        size = 0.5 * 2 ** (1 / 3)                   # two Suns, a year: 2^(1/3) au apart, each half of it from the middle
        self.assertAlmostEqual(float(orbit.dark_mass(1.0, np.array([size]), np.array([1.0]))[0]), 1.0, places=5)
        self.assertAlmostEqual(float(orbit.swing(1.0, 1.0, 0.0, 1.0)), size)
        self.assertAlmostEqual(float(orbit.swing(1.0, 1.0, 0.5, 1.0)), 0.0)          # two equal stars: the light's centre stays still


class Events(unittest.TestCase):
    def test_a_band_that_cannot_tell_is_not_a_band_that_does_not_show_it(self):
        self.assertEqual(rank.in_colours(0.03, (0.03, 0.005, 2), (0.028, 0.005, 2)), "both bands")
        self.assertEqual(rank.in_colours(0.03, (0.02, 0.05, 2), (0.028, 0.005, 2)), "red only")
        self.assertEqual(rank.in_colours(0.03, None, (0.02, 0.05, 1)), "unknown")
        self.assertEqual(rank.in_colours(0.30, (0.0, 0.01, 2), (0.01, 0.01, 2)), "neither band")

    def test_the_event_is_the_run_round_the_largest_departure_or_the_recording(self):
        t, off = np.arange(8.0), np.array([0, .3, .2, 0, 0, .1, .1, 0])
        self.assertEqual(rank.event(t, off, 0.01), (1, 2, 1))
        self.assertEqual(rank.event(t, off, 0.01, at=5.5), (5, 6, 1))
        self.assertEqual(rank.event(t, -off, 0.01), (1, 2, -1))
        self.assertIsNone(rank.event(t, off, 0.1))

    def test_runs(self):
        self.assertEqual(rank.runs_of(None, np.array([True, False, True, True])), [(0, 0), (2, 3)])

    def test_the_weakest_transmitter_grows_as_distance_squared_and_off_centre(self):
        near = rank.weakest(1.0, 1, 1.0)
        self.assertAlmostEqual(near / 2.63e15, 1, places=2)
        self.assertAlmostEqual(rank.weakest(2.0, 1, 0.5) / near, 8)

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
