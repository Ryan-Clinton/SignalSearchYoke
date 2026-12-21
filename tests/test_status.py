"""tools/status.py: a good measurement is not a night of usual brightness unless it is long enough (docs/stellar-workflow.md)."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import status  # noqa: E402

ASKED = {"id": "ssy-1", "status": "open", "baseline": {"nights": 5, "minutes": 30},
         "events": [{"what": "eclipse", "start": "2027-01-09T17:00Z", "end": "2027-01-24T07:00Z"}]}


def run(good, exposure=16.0, quality="good", in_event=False, start="2026-12-20T18:31:12Z", **more):
    return {"start": start, "exposure_s": exposure, "quality": quality, "in_event": in_event, "filter": "L",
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
        self.assertFalse(status.baseline_verdict(ASKED, run(200, in_event=True))[0])
        self.assertFalse(status.baseline_verdict(dict(ASKED, filter="V"), run(200))[0])

    def test_rows_count_nights_once(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "requests").mkdir()
            (d / "results").mkdir()
            (d / "requests" / "ssy-1.json").write_text(json.dumps(ASKED), encoding="utf-8")
            runs = [run(73), run(80, start="2026-12-20T22:00:00Z"), run(10, start="2026-12-22T19:00:00Z")]
            (d / "results" / "ssy-1.json").write_text(json.dumps({"runs": runs}), encoding="utf-8")
            row, = status.observing_rows(d, datetime(2026, 12, 21, tzinfo=timezone.utc))
            self.assertEqual(row["baseline"], "1 of 5")
            self.assertTrue(row["next"].startswith("2027-01-09 17:00"))


class Grades(unittest.TestCase):
    def test_short_and_long_apart_and_unknown_levels_shown(self):
        conf = {"a": {"level": "repeating"}, "b": {"level": "not explained"}, "c": {"level": "not explained"}, "d": {"level": "new word"}}
        g = status.grades(conf, {"c": status.LONG})
        self.assertEqual(sum(g["short"].values()), 3)
        rows = dict(status.grade_rows(g["short"]))
        self.assertEqual(rows["firm: seen to repeat"], 1)
        self.assertEqual(rows["other (a level this page does not know)"], 1)


if __name__ == "__main__":
    unittest.main()
