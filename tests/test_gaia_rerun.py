"""Running a step again after what it reads has changed: a kept answer is reused only while it still answers the same question
(docs/stellar-workflow.md, "Running steps again")."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))

FADE = {"mjd": [58055.497, 58055.497], "depth": 0.096, "confirmed": True, "faint measurements": 1}
STAR = {"source_id": "1", "fades": [FADE], "longest": 0.1}


@unittest.skipUnless(READY, "needs astropy, scipy and pandas")
class PeriodsKept(unittest.TestCase):
    def test_a_kept_period_stands_while_its_fade_is_the_same(self):
        import gaia_fades_period as fp
        kept = {"found": True, "days": {"found": False}, "fade": {"mjd": FADE["mjd"], "depth": FADE["depth"]}}
        self.assertTrue(fp.current(kept, STAR))               # keys ranked.json gained since do not matter
        self.assertFalse(fp.current({k: v for k, v in kept.items() if k != "days"}, STAR))   # interrupted: resumed
        self.assertFalse(fp.current(None, STAR))

    def test_a_star_whose_fade_changed_upstream_is_searched_again(self):
        # 671116819282372608, 21 December 2026: single.json's word on which fade another survey saw changed, and the kept period was of
        # the old fade
        import gaia_fades_period as fp
        kept = {"found": True, "days": {"found": False}, "fade": {"mjd": FADE["mjd"], "depth": FADE["depth"]}}
        moved = dict(STAR, fades=[dict(FADE, mjd=[58240.756, 58240.756], depth=0.075)])
        self.assertFalse(fp.current(kept, moved))
        deeper = dict(STAR, fades=[dict(FADE, depth=0.12)])
        self.assertFalse(fp.current(kept, deeper))


@unittest.skipUnless(READY, "needs astropy, scipy and pandas")
class PixelsAgain(unittest.TestCase):
    def setUp(self):
        import gaia_tess_after as after
        self.after = after
        self.dir = Path(tempfile.mkdtemp())
        self.patches = [mock.patch.object(after, "HERE", self.dir), mock.patch.object(after, "KEPT", self.dir / "tess_times_pixelled.json")]
        for p in self.patches:
            p.start()
        self.ran = []
        self.run = mock.patch.object(after.subprocess, "run", side_effect=lambda cmd, check: self.ran.append([Path(cmd[1]).name, *cmd[2:]]))
        self.run.start()

    def tearDown(self):
        self.run.stop()
        for p in self.patches:
            p.stop()

    def write(self, name, value):
        (self.dir / name).write_text(json.dumps(value), encoding="utf-8")

    def test_a_changed_period_goes_to_the_pixels_without_an_earlier_file_given(self):
        self.write("tess_pixels.json", {"a": {}, "b": {}})
        self.write("tess_times.json", {"a": {"period": 10.0}, "b": {"period": 20.0}})
        self.after.main(None)                        # the first run: nothing kept, so it can only say so
        self.assertEqual(self.ran[0][0], "gaia_fades_confidence.py")
        self.assertTrue((self.dir / "tess_times_pixelled.json").exists())
        self.ran.clear()
        self.write("tess_times.json", {"a": {"period": 10.0}, "b": {"period": 20.5}})     # retimed: b's period moved
        self.after.main(None)
        self.assertEqual(self.ran[0], ["gaia_tess_pixels.py", "b"])

    def test_an_earlier_file_given_wins(self):
        self.write("tess_pixels.json", {"a": {}})
        self.write("tess_times.json", {"a": {"period": 10.0}})
        self.write("before.json", {"a": {"period": 9.0}})
        self.after.main(self.dir / "before.json")
        self.assertEqual(self.ran[0], ["gaia_tess_pixels.py", "a"])


class Forget(unittest.TestCase):
    def test_a_star_is_forgotten_in_every_record_that_keeps_answers_and_nothing_else(self):
        import gaia_forget
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            here = out / "fades"
            (out / "ground").mkdir(parents=True)
            here.mkdir()
            for name in ("periods.json", "dips.json", "single.json"):
                (here / name).write_text(json.dumps({"1": {}, "2": {}}), encoding="utf-8")
            (here / "confidence.json").write_text(json.dumps({"1": {}}), encoding="utf-8")          # written whole: not touched
            (out / "ground" / "1.csv").write_text("x", encoding="utf-8")
            (out / "ground" / "ztf-1.csv").write_text("x", encoding="utf-8")
            self.assertEqual(len(gaia_forget.forget(["1"], True, dry=True, here=here, out=out)), 5)
            self.assertTrue((out / "ground" / "1.csv").exists())
            gone = gaia_forget.forget(["1"], here=here, out=out)
            self.assertEqual(sorted(w for w, _ in gone), ["dips.json", "periods.json", "single.json"])
            self.assertEqual(json.loads((here / "periods.json").read_text(encoding="utf-8")), {"2": {}})
            self.assertIn("1", json.loads((here / "confidence.json").read_text(encoding="utf-8")))
            self.assertTrue((out / "ground" / "1.csv").exists())                   # measurements only when asked
            (here / "dips.json").write_text(json.dumps({"1": {}}), encoding="utf-8")
            (here / "single.json").write_text(json.dumps({"1": {}}), encoding="utf-8")
            self.assertEqual(gaia_forget.forget(["1"], here=here, out=out, only=["dips.json"]), [("dips.json", "1")])
            self.assertIn("1", json.loads((here / "single.json").read_text(encoding="utf-8")))        # the step above keeps its answer
            with self.assertRaises(SystemExit):
                gaia_forget.forget(["1"], here=here, out=out, only=["confidence.json"])
            gaia_forget.forget(["1"], True, here=here, out=out)
            self.assertFalse((out / "ground" / "1.csv").exists() or (out / "ground" / "ztf-1.csv").exists())


if __name__ == "__main__":
    unittest.main()
