"""tools/status.py: a good measurement is not a night of usual brightness unless it is long enough (docs/stellar-workflow.md)."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import status  # noqa: E402

ASKED = {"id": "ssy-1", "status": "open", "baseline": {"nights": 5, "minutes": 30},
         "events": [{"what": "eclipse", "start": "2027-01-09T17:00Z", "end": "2027-01-24T07:00Z"}]}


def run(good, exposure=16.0, quality="good", in_event=False, start="2026-12-20T18:31:12Z", filter="L", **more):
    return {"start": start, "exposure_s": exposure, "quality": quality, "in_event": in_event, "filter": filter,
            "points": [{"quality": "good"}] * good + [{"quality": "bad"}] * 16, **more}


class Baseline(unittest.TestCase):
    def test_the_three_nights_of_20_december(self):
        # 50 good frames of 16 s, 89 of 4 s and 73 of 16 s, against 60% of 30 minutes asked
        self.assertEqual(status.baseline_verdict(ASKED, run(50))[0], False)
        self.assertEqual(status.baseline_verdict(ASKED, run(89, exposure=4.0))[0], False)
        self.assertEqual(status.baseline_verdict(ASKED, run(73))[0], True)
        self.assertIn("13.3 of the 18", status.baseline_verdict(ASKED, run(50))[1])

    def test_a_long_run_still_fails_for_other_reasons(self):
        self.assertFalse(status.baseline_verdict(ASKED, run(200, quality="doubtful"))[0])
        self.assertFalse(status.baseline_verdict(ASKED, run(200, start="2027-01-10T19:00:00Z"))[0])
        self.assertFalse(status.baseline_verdict(dict(ASKED, filter="V"), run(200))[0])

    def test_the_events_as_the_request_now_stands(self):
        # a run recorded outside the events (in_event False, of the old request) that a revised prediction now covers does not count
        moved = dict(ASKED, events=[{"what": "eclipse", "start": "2026-12-20T17:00Z", "end": "2026-12-21T07:00Z"}])
        ok, why, _ = status.baseline_verdict(moved, run(200, in_event=False))
        self.assertFalse(ok)
        self.assertIn("as the request now stands", why)
        # the middle's error widens a timed event, as askedfor.events_in has it
        timed = dict(ASKED, events=[{"what": "eclipse", "start": "2026-12-20T19:30Z", "middle": "2026-12-20T20:00Z",
                                     "end": "2026-12-20T20:30Z", "error_minutes": 90}])
        self.assertFalse(status.baseline_verdict(timed, run(200))[0])

    def test_the_default_filter_is_telescopeyokes(self):
        # no filter in the request: TelescopeYoke takes L, so a run in R is not of the series
        self.assertFalse(status.baseline_verdict(ASKED, run(200, filter="R"))[0])
        self.assertTrue(status.baseline_verdict(ASKED, run(200, filter="L"))[0])
        self.assertTrue(status.baseline_verdict(dict(ASKED, filter="R"), run(200, filter="R"))[0])

    def test_telescopeyokes_verdict_wins_and_ours_is_an_upper_bound(self):
        said = run(200, baseline={"counts": False, "why": "not comparable: other comparison stars"})
        self.assertEqual(status.baseline_verdict(ASKED, said), (False, "not comparable: other comparison stars", "TelescopeYoke"))
        self.assertEqual(status.baseline_verdict(ASKED, run(5, baseline={"counts": True, "why": "x"}))[2], "TelescopeYoke")
        self.assertEqual(status.baseline_verdict(ASKED, run(200))[2], "here")

    def test_rows_count_nights_once(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "requests").mkdir()
            (d / "results").mkdir()
            (d / "requests" / "ssy-1.json").write_text(json.dumps(ASKED), encoding="utf-8")
            runs = [run(73), run(80, start="2026-12-20T22:00:00Z"), run(10, start="2026-12-22T19:00:00Z")]
            (d / "results" / "ssy-1.json").write_text(json.dumps({"runs": runs}), encoding="utf-8")
            row, = status.observing_rows(d, datetime(2026, 12, 21, tzinfo=timezone.utc))
            self.assertEqual(row["baseline"], "at most 1 of 5")
            self.assertTrue(row["next"].startswith("2027-01-09 17:00"))


    def test_rows_say_the_count_plainly_when_telescopeyoke_judged_it(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "requests").mkdir()
            (d / "results").mkdir()
            (d / "requests" / "ssy-1.json").write_text(json.dumps(ASKED), encoding="utf-8")
            runs = [run(73, baseline={"counts": True, "why": "19.5 of 18"})]
            (d / "results" / "ssy-1.json").write_text(json.dumps({"runs": runs}), encoding="utf-8")
            row, = status.observing_rows(d, datetime(2026, 12, 21, tzinfo=timezone.utc))
            self.assertEqual(row["baseline"], "1 of 5")


class Grades(unittest.TestCase):
    def test_short_and_long_apart_and_unknown_levels_shown(self):
        conf = {"a": {"level": "repeating"}, "b": {"level": "not explained"}, "c": {"level": "not explained"}, "d": {"level": "new word"}}
        g = status.grades(conf, {"a": "one fade, confirmed", "b": "one fade, confirmed", "c": status.LONG, "d": "one fade, confirmed"})
        self.assertEqual(sum(g["short"].values()), 3)
        rows = dict(status.grade_rows(g["short"]))
        self.assertEqual(sum(g["unknown"].values()), 0)
        self.assertEqual(rows["firm: seen to repeat"], 1)
        self.assertEqual(rows["other (a level this page does not know)"], 1)

    def test_a_star_ranked_json_lacks_is_of_unknown_kind(self):
        conf = {"a": {"level": "repeating"}, "b": {"level": "not explained"}}
        g = status.grades(conf, {"a": status.LONG})
        self.assertEqual((sum(g["long"].values()), sum(g["short"].values()), sum(g["unknown"].values())), (1, 0, 1))
        g = status.grades(conf, {})                 # no ranked.json at all
        self.assertEqual(sum(g["unknown"].values()), 2)

    def test_the_once_measured_groups_and_their_control_are_shown_apart(self):
        records = {"single.json": {"x": {"standing": "seen by another survey"}, "y": {"standing": "no other measurement, all bands"}},
                   "confidence_single.json": {"x": {"another survey then": "seen by another survey", "level": "repeating"}},
                   "dips_alone.json": {"y": {}}, "confidence_alone.json": {"y": {"level": "repeating"}},
                   "confidence_alone_moved.json": {"y": {"level": "possible"}}}
        text = "\n".join(status.once_part(records))
        self.assertIn("| seen by another survey | 1 |", text)
        self.assertIn("| firm: seen to repeat | 1 | 0 |", text)        # as measured against the control
        self.assertIn("| provisional: possible | 0 | 1 |", text)
        self.assertEqual(status.overlap({"confidence.json": {"x": {}}, "single.json": records["single.json"]}),
                         [("confidence.json", "single.json", 1)])


class Page(unittest.TestCase):
    def test_a_page_is_not_overwritten_by_one_made_without_its_records(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "status.md"
            out.write_text("page\n<!-- sources: {\"confidence.json\": \"abc\", \"observing\": \"def\"} -->\n", encoding="utf-8")
            empty = Path(d) / "fades"
            empty.mkdir()
            with mock.patch.object(status, "OUT", out), mock.patch.object(status, "FADES", empty), mock.patch.object(status, "ROOT", Path(d)):
                with self.assertRaises(SystemExit):
                    status.main(["--observing", str(Path(d) / "none")])
                self.assertIn("abc", out.read_text(encoding="utf-8"))
                status.main(["--partial"])
                self.assertNotIn("abc", out.read_text(encoding="utf-8"))

    def test_the_page_matches_the_records_on_this_machine(self):
        """docs/status.md must be written again whenever a record it was made from changes; on a machine without the records
        (GitHub's) there is nothing to compare, and the test says so by skipping."""
        written = status.written_from(status.OUT.read_text(encoding="utf-8"))
        here = {name: status.checksum(status.FADES / name) for name in written if name in status.RECORDS and (status.FADES / name).exists()}
        folder = os.environ.get("SSY_OBSERVING")
        if "observing" in written and folder and (Path(folder) / "requests").is_dir():
            here["observing"] = status.observing_checksum(Path(folder))
        if not here:
            self.skipTest("the records are not on this machine")
        stale = {k: (written[k], v) for k, v in here.items() if written[k] != v}
        self.assertFalse(stale, f"docs/status.md is out of date for {sorted(stale)}: run python tools/status.py")


if __name__ == "__main__":
    unittest.main()
