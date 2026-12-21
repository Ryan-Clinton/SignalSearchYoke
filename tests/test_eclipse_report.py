"""The report's check: numbers that differ by anything that matters are refused."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    from eclipse_report import kept_from, qlp, same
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


if __name__ == "__main__":
    unittest.main()
