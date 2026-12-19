"""The census of every star in a beam, offline: that full or slow answers are split, and that odd means odd among like stars.
Needs the packages of docs/environments/gaia-windows.txt, and is skipped without them."""
import collections
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
try:
    import gaia_everyone as every
    import pyarrow as pa
except ImportError:
    every = None


@unittest.skipIf(every is None, "needs pyarrow, astropy-healpix, scipy and fsspec")
class Everyone(unittest.TestCase):
    def test_neighbouring_pixels_are_one_run_of_numbers(self):
        n = every.PIXEL[8]
        self.assertEqual(every.ranges([3, 4, 9]), [[3 * n, 5 * n - 1], [9 * n, 10 * n - 1]])

    def test_a_full_or_slow_answer_is_asked_again_in_halves(self):
        def ask(query):
            pixels = [int(x) for x in query.split(",")]
            if 7 in pixels and len(pixels) > 2:
                raise every.TooLong
            return pa.table({"source_id": np.repeat(pixels, every.FULL // 4)})
        kept = every.ranges
        every.ranges = lambda pixels: [(p, p) for p in pixels]
        try:
            got = every.whole(lambda where: ",".join(w.split(" AND ")[1].strip(")") for w in where.split(" OR ")), list(range(8)), ask)
        finally:
            every.ranges = kept
        ids, counts = np.unique(pa.concat_tables(got)["source_id"].to_numpy(), return_counts=True)
        self.assertEqual(ids.tolist(), list(range(8)))
        self.assertEqual(set(counts.tolist()), {every.FULL // 4})
        with self.assertRaises(RuntimeError):
            every.whole(lambda where: where, [1], lambda q: pa.table({"source_id": np.zeros(every.FULL)}))

    def test_a_region_of_a_bulk_file_holds_its_own_pixels_only(self):
        pixel = int("A", 16) * 4 ** 8 + int("03130113", 4)
        self.assertTrue(every.touches("A0313", np.array([5, pixel])))
        self.assertFalse(every.touches("A0312", np.array([5, pixel])))

    def test_each_beam_holds_what_is_within_its_own_width(self):
        places = np.array([(10.0, 0.0, 0.1), (20.0, 60.0, 0.2)])
        ra, dec = np.array([10.09, 10.11, 20.3, 20.5, 190.0]), np.array([0.0, 0.0, 60.0, 60.0, 0.0])
        self.assertEqual(every.held(ra, dec, places).tolist(), [True, False, True, False, False])

    def test_a_blank_figure_is_no_second_star(self):
        s = {"ipd_frac_multi_peak": np.array([0.0, 0.0, 0.0, 9.0]), "ipd_gof_harmonic_amplitude": np.array([np.nan, 0.1, 0.5, 0.1])}
        self.assertEqual(every.single(s).tolist(), [True, True, False, False])

    def test_a_double_seen_now_as_one_and_now_as_two_has_not_changed(self):
        """Star 0 fades in every band. Star 1 jumps in G and its blue and red light hardly move."""
        n = every.MEASURED + 5
        s = collections.defaultdict(lambda: np.full(2, np.nan))
        s.update({"light_num_selected_g_fov": np.full(2, n), "ipd_frac_multi_peak": np.zeros(2), "orbit_solution_type": np.array(["", ""]),
                  "phot_g_mean_mag": np.full(2, 13.0)})
        for band, jump in (("g_fov", 0.5), ("bp", (0.5, 0.05)), ("rp", (0.5, 0.05))):
            s.update({f"light_median_mag_{band}": np.full(2, 13.0), f"light_min_mag_{band}": np.full(2, 12.99),
                      f"light_max_mag_{band}": 13.0 + np.broadcast_to(jump, 2), f"light_mad_mag_{band}": np.broadcast_to(jump, 2) / 50})
        light = every.measures(s, np.zeros(2, int))["light"]
        self.assertGreater(light["fades"][0], 10)
        self.assertEqual(light["fades"][1], 0)
        self.assertGreater(light["restless"][0], 5 * light["restless"][1])

    def test_odd_is_odd_among_like_stars(self):
        value = np.concatenate([np.arange(100.0), 1000 + np.arange(100.0)])
        cell = np.repeat([0, 1], 100)
        rare = every.rarity(value, cell)
        self.assertEqual((rare[99], rare[199], rare[100]), (0.01, 0.01, 1.0))
        self.assertEqual(every.rarity(np.zeros(10), np.zeros(10, int)).tolist(), [1.0] * 10)            # none stands out among equals
        self.assertTrue(np.isnan(every.rarity(np.array([np.nan, 1.0]), np.zeros(2, int))[0]))

    def test_cells_hold_equal_numbers(self):
        rng = np.random.default_rng(1)
        a, b = rng.uniform(size=1200), rng.uniform(size=1200)
        a[0] = np.nan
        cell = every.cells(a, b, parts=(3, 4))
        self.assertEqual(cell[0], -1)
        self.assertEqual(len(np.unique(cell[1:])), 12)
        self.assertLessEqual(np.ptp(np.bincount(cell[1:])), 2)

    def test_chance_is_worked_out_within_the_cells(self):
        rng, n = np.random.default_rng(2), 200000
        cell = np.repeat([0, 1], n // 2)
        often = np.where(cell == 0, 0.05, 0.001)                         # both channels odd more often in one kind of star
        a, b = (np.where(rng.uniform(size=n) < often, 0.0001, 0.5) for _ in range(2))
        tied = every.together({"a": a, "b": b, "c": a}, cell, 0.001)
        self.assertLessEqual(tied["a and b"]["odd_in_both"], tied["a and b"]["by_chance_at_most"] * 1.2)
        self.assertAlmostEqual(tied["a and b"]["by_chance"], 250, delta=40)
        self.assertGreater(tied["a and c"]["odd_in_both"], 10 * tied["a and c"]["by_chance"])

    def test_controls_are_alike_and_used_once(self):
        rng = np.random.default_rng(3)
        x = rng.normal(size=5000)
        pairs = every.alike(np.arange(100), np.arange(100, 5000), [x], each=5)
        used = np.concatenate([b for _, b in pairs])
        self.assertEqual(len(used), len(set(used.tolist())))
        self.assertLess(np.median([abs(x[b] - x[a]).max() for a, b in pairs]), 0.05)


if __name__ == "__main__":
    unittest.main()
