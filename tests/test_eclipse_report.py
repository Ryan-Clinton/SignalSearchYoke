"""The report's check: numbers that differ by anything that matters are refused."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    from eclipse_report import SHARE, SHARE_SHELF, SPREAD, SPREAD_ONE, depth, differences, freeze_from, kept_from, limits, near, qlp, same, whole
except ImportError as e:
    raise unittest.SkipTest(f"needs the ground tools: {e}") from None


class Check(unittest.TestCase):
    def test_one_light_curve_a_sector_the_latest(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            for name in ("s0076-0000000000000007_tess_v01", "s0076-0000000000000007_tess_v02", "s0017-0000000000000007_tess_v01", "s0017-0000000000000008_tess_v01"):
                (Path(d) / f"hlsp_qlp_tess_ffi_{name}_llc.fits").write_bytes(b"")
            self.assertEqual([f.name for f in qlp(Path(d), 7)], ["hlsp_qlp_tess_ffi_s0017-0000000000000007_tess_v01_llc.fits", "hlsp_qlp_tess_ffi_s0076-0000000000000007_tess_v02_llc.fits"])

    def test_a_new_version_keeps_the_old_tables(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for d, tess, period in ((a, None, 7.0), (b, [1], 7.0)):
                (Path(d) / "results.json").write_text(json.dumps({"commit": d, "stars": [{"period": period, "tess": tess}]}), encoding="utf-8")
                (Path(d) / "eclipses.csv").write_text("x\n1\n", encoding="utf-8")
            self.assertTrue(kept_from(Path(a), Path(b)))
            (Path(b) / "eclipses.csv").write_text("x\n2\n", encoding="utf-8")
            self.assertFalse(kept_from(Path(a), Path(b)))

    def test_a_date_that_moved_is_refused(self):
        for a, b in ((2458048.72, 2458050.72), (61476.29, 61476.34), (2458048.72, 2458048.72 + 1 / 86400), (12.354078, 12.354088)):
            self.assertFalse(same({"next": [[a, 0.5]]}, {"next": [[b, 0.5]]}), (a, b))

    def test_a_small_error_that_changed_is_refused(self):
        self.assertFalse(same(8.7e-06, 9.0e-06))
        self.assertFalse(same(0.0, 1e-5))

    def test_the_last_places_may_differ(self):
        self.assertTrue(same({"a": [2458048.72, 8.7e-06, 0.0, "x", 3]}, {"a": [2458048.72 + 1e-8, 8.7e-06 * (1 + 1e-6), 0.0, "x", 3]}))


    SHORT = {"stars": [{"eclipses": [{"bjd": 2459000.123456, "period": 12.354078, "period_error": 0.000009, "depth": 0.6055, "depths": [0.587, 0.6512],
                                       "whole": 0.49, "flat": 0.05, "errors": [0.0021, 0.0233, 0.004, 0.01], "next": [[62716.5785, 0.0031]]}],
                        "periods": [["This report", 12.354078, 36, 38, 18]], "blind": 12.3541}]}

    def moved(self, change):
        import copy
        other = copy.deepcopy(self.SHORT)
        change(other["stars"][0])
        return other

    def test_elsewhere_each_number_may_move_by_a_twentieth_of_its_own_error(self):
        e = lambda s: s["eclipses"][0]                                         # noqa: E731
        within = self.moved(lambda s: (e(s).update(period=12.354078 + 0.04 * 0.000009, bjd=2459000.123456 + 0.04 * 0.0021, depth=0.6055 + 0.001),
                                        e(s)["next"][0].__setitem__(0, 62716.5785 + 0.0001), e(s)["errors"].__setitem__(1, 0.0233 * 1.03)))
        self.assertTrue(near(self.SHORT, within))
        self.assertFalse(same(self.SHORT, within))

    def test_elsewhere_a_moved_period_depth_date_or_count_is_refused(self):
        e = lambda s: s["eclipses"][0]                                         # noqa: E731
        for change in (lambda s: e(s).update(period=12.354078 + 0.0001),         # 11 of its errors: 1 part in 120,000, which 1 in 1,000 let through
                       lambda s: e(s).update(period=12.354078 + 0.1 * 0.000009),
                       lambda s: e(s).update(depth=0.648),                       # a fit stopped elsewhere on a shelf
                       lambda s: e(s)["depths"].__setitem__(0, 0.59),
                       lambda s: e(s).update(bjd=2459000.123456 + 0.01),         # 14 minutes, the giant's error of about 3 minutes
                       lambda s: e(s)["next"][0].__setitem__(0, 62716.5785 + 0.001),
                       lambda s: e(s)["errors"].__setitem__(1, 0.0233 * 1.1),    # an error that changed by a tenth
                       lambda s: s["periods"][0].__setitem__(2, 35),             # a count, from the same measurements and the same draws
                       lambda s: s["periods"][0].__setitem__(0, "Half of it"),
                       lambda s: s.update(blind=12.3542)):                       # a number given with no error, to same()
            self.assertFalse(near(self.SHORT, self.moved(change)))

    def test_a_period_tried_and_a_fade_s_place_are_held_by_the_period_s_and_the_eclipse_s_errors(self):
        self.assertTrue(near(self.SHORT, self.moved(lambda s: s["periods"][0].__setitem__(1, 12.354078 + 0.04 * 0.000009))))
        self.assertFalse(near(self.SHORT, self.moved(lambda s: s["periods"][0].__setitem__(1, 12.354078 + 0.1 * 0.000009))))

    GIANT = {"stars": [{"eclipses": [{"errors": [0.6, 0.014, 0.98, 1.08]}, {"errors": [0.6, 0.012, 1.315, 2.3]}],
                        "test": {"scatter": 0.01, "nights": [[58048.1, 0.2, 3, 0.19, 0.012], [58040.1, 0.0, 2, 3e-7, 2e-5]]}}]}

    def test_the_shallow_eclipse_s_spreads_from_one_eclipse_may_move_a_fifth_and_no_more(self):
        import copy
        def moved(change):
            other = copy.deepcopy(self.GIANT)
            change(other["stars"][0])
            return other
        self.assertTrue(near(self.GIANT, moved(lambda s: s["eclipses"][1]["errors"].__setitem__(2, 1.451))))       # Windows against Linux
        self.assertFalse(near(self.GIANT, moved(lambda s: s["eclipses"][1]["errors"].__setitem__(2, 1.315 * 1.3))))
        self.assertFalse(near(self.GIANT, moved(lambda s: s["eclipses"][0]["errors"].__setitem__(2, 0.98 * 1.1))))  # the deep one's, 1 in 20

    def test_519576350012736640_alone_may_move_a_fifth_of_its_errors(self):
        import copy
        two = {"stars": [copy.deepcopy(self.SHORT["stars"][0]), copy.deepcopy(self.SHORT["stars"][0])]}
        def moved(i, by):
            other = copy.deepcopy(two)
            other["stars"][i]["eclipses"][0]["bjd"] += by * 0.0021
            return other
        self.assertTrue(near(two, moved(1, 0.094)))          # as GitHub's machines moved it
        self.assertFalse(near(two, moved(1, 0.3)))
        self.assertFalse(near(two, moved(0, 0.094)))         # any other star, a twentieth

    def test_a_night_s_foretold_fading_is_held_by_the_error_it_is_tested_with(self):
        import copy
        def moved(change):
            other = copy.deepcopy(self.GIANT)
            change(other["stars"][0]["test"]["nights"])
            return other
        self.assertTrue(near(self.GIANT, moved(lambda n: n[1].__setitem__(3, 1.4e-5))))          # far from the eclipse: 0.001 of 0.01
        self.assertTrue(near(self.GIANT, moved(lambda n: n[1].__setitem__(4, 3.4e-4))))          # a spread that hardly moves sqrt(scatter^2 + it^2)
        self.assertFalse(near(self.GIANT, moved(lambda n: n[0].__setitem__(3, 0.19 + 0.002))))   # in the eclipse: 0.13 of 0.0156
        self.assertFalse(near(self.GIANT, moved(lambda n: n[0].__setitem__(4, 0.02))))          # a spread that moves it by a fifth

    def test_the_differences_are_listed_with_how_far_each_moved_in_its_errors(self):
        got = differences(self.SHORT, self.moved(lambda s: s["eclipses"][0].update(period=12.354078 + 0.0001)))
        self.assertEqual([(d["place"], round(d["moved"], 1), d["within"]) for d in got], [("stars[0].eclipses[0].period", 11.1, False)])

    def test_a_depth_is_a_range_only_where_the_range_is_wider_than_its_error(self):
        self.assertEqual(depth({"depth": 0.587, "depths": [0.587, 0.6512], "errors": [0, 0.0233]}), "0.59 to 0.65")
        self.assertEqual(depth({"depth": 0.6975, "depths": [0.6476, 0.7342], "errors": [0, 0.0537]}), "0.70 ± 0.05")


    def test_a_correction_takes_the_earlier_version_s_files_only_as_deposited(self):
        with tempfile.TemporaryDirectory() as old, tempfile.TemporaryDirectory() as new:
            old, new = Path(old), Path(new)
            files = {"measurements.csv": "t,off\n", "gaia.json": "{}", "earlier_catalogues.tsv": "x\n", "hlsp_qlp_tess_ffi_s0001-1_llc.fits": "f"}
            for name, text in files.items():
                (old / name).write_text(text, encoding="utf-8")
            (old / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256((old / n).read_bytes()).hexdigest()}  {n}\n" for n in files), encoding="utf-8")
            (old / "results.json").write_text(json.dumps({"asassn_files_sha256": {"a.csv": "1"}}), encoding="utf-8")
            self.assertEqual(freeze_from(old, new), {"a.csv": "1"})
            self.assertEqual(sorted(p.name for p in new.iterdir()), sorted(files))
            (old / "gaia.json").write_text("{ }", encoding="utf-8")
            with self.assertRaises(SystemExit):
                freeze_from(old, new)

    def test_a_package_is_refused_with_a_file_it_does_not_list_or_a_source_zip_of_another_commit(self):
        import zipfile
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "results.json").write_text(json.dumps({"commit": "abcdef123456", "stars": []}), encoding="utf-8")
            with zipfile.ZipFile(folder / "SignalSearchYoke-source-1234567.zip", "w") as z:
                z.writestr("SignalSearchYoke-source-1234567/README.md", "x")

            def listed():
                names = sorted(p.name for p in folder.iterdir() if p.name != "SHA256SUMS.txt")
                (folder / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256((folder / n).read_bytes()).hexdigest()}  {n}\n" for n in names), encoding="utf-8")
            listed()
            with self.assertRaisesRegex(SystemExit, "not the one of commit abcdef123456"):
                whole(folder)
            (folder / "extra.txt").write_text("not listed", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "not listed \\['extra.txt'\\]"):
                whole(folder)

    def test_the_report_says_the_limits_the_check_holds_to(self):
        words = {0.05: "a twentieth", 0.2: "a fifth"}
        for x in (SHARE, SHARE_SHELF, SPREAD, SPREAD_ONE):
            self.assertIn(words[x], limits())
        self.assertIn("counts exactly", limits())


if __name__ == "__main__":
    unittest.main()
