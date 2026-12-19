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


class Events(unittest.TestCase):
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
