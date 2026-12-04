"""tools/evolve.py without any model: the guard that refuses a candidate
before it runs, taking the code out of an answer, the monthly cap refusing
a call before anything is sent, and a dry run writing its request only."""
import json
import time
import unittest

import synth  # noqa: F401  (a data folder of the test run's own)

import evolve
import yoke


class Guard(unittest.TestCase):
    def test_production_seed_passes(self):
        self.assertEqual(evolve.guard(evolve.SEED), [])

    def test_a_plain_judge_passes(self):
        code = "import numpy as np\nimport onoff\n\ndef judge(looks):\n    return onoff.judge(looks)\n"
        self.assertEqual(evolve.guard(code), [])

    def test_refused(self):
        for code in ("import os\ndef judge(looks): return []",
                     "def judge(looks):\n    return open('x').read()",
                     "import numpy as np\ndef judge(looks):\n    np.load('t.npy')\n    return []",
                     "def judge(looks):\n    return looks.__class__.__subclasses__()",
                     "from pathlib import Path\ndef judge(looks): return []",
                     "def other(looks): return []",
                     "def judge(looks) return []"):
            with self.subTest(code=code):
                self.assertTrue(evolve.guard(code))


class Answers(unittest.TestCase):
    def test_last_block_taken(self):
        answer = "Idea: x.\n```python\nfirst = 1\n```\nthen\n```python\ndef judge(looks):\n    return []\n```\n"
        code, why = evolve.extract(answer)
        self.assertIn("def judge", code)
        self.assertEqual(why, "Idea: x.")

    def test_no_block(self):
        self.assertIsNone(evolve.extract("no code here")[0])


class Spending(unittest.TestCase):
    def setUp(self):
        evolve.OUT.mkdir(parents=True, exist_ok=True)
        self.path = evolve.OUT / "calls.jsonl"
        month = time.strftime("%Y-%m", time.gmtime())
        rows = [{"utc": f"{month}-01T00:00:00Z", "generator": "api", "cost_usd": 60.0},
                {"utc": f"{month}-02T00:00:00Z", "generator": "api", "cost_usd": 39.0},
                {"utc": f"{month}-02T00:00:00Z", "generator": "claude", "cost_usd": 500.0},
                {"utc": "2000-01-01T00:00:00Z", "generator": "api", "cost_usd": 500.0}]
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def tearDown(self):
        self.path.unlink()

    def test_this_month_on_the_api_only(self):
        self.assertAlmostEqual(evolve.spent_this_month(), 99.0)

    def test_weekly_stop_refuses_before_sending(self):
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"generator": "claude", "seven_day": {"utilization": 0.75,
                                                                      "resetsAt": time.time() + 3600}}) + "\n")
        self.assertEqual(evolve.weekly_reading()[0], 0.75)
        with self.assertRaises(yoke.Refusal):
            evolve.call_claude("text")

    def test_an_ended_week_is_no_reading(self):
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"generator": "claude", "seven_day": {"utilization": 0.9,
                                                                      "resetsAt": time.time() - 1}}) + "\n")
        self.assertIsNone(evolve.weekly_reading())

    def test_cap_refuses_before_sending(self):
        with self.assertRaises(yoke.Refusal):
            evolve.call_api("fixed", "varying", cap=100.0)


class DryRun(unittest.TestCase):
    def test_writes_the_request_and_sends_nothing(self):
        said = []
        evolve.run(1, live=False, say=said.append)
        written = sorted(evolve.INBOX.glob("g*.md"))
        self.assertTrue(written)
        self.assertIn("not sent", said[-1])
        self.assertIn("The production cadence test", written[-1].read_text(encoding="utf-8"))
        self.assertFalse((evolve.OUT / "calls.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
