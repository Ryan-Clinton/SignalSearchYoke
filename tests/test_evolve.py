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
                     "def judge(looks) return []",
                     "def judge(looks):\n    return getattr(looks, 'x')",
                     "def judge(looks):\n    g = (x for x in looks)\n    return g.gi_frame.f_back",
                     "def judge(looks):\n    return looks['__class__']"):
            with self.subTest(code=code):
                self.assertTrue(evolve.guard(code))


class Written(unittest.TestCase):
    def test_reasons_cannot_become_code(self):
        why = 'Better.\n"""\nimport os\nos.system("x")\n"""'
        text = evolve.candidate_file("refine", why, "def judge(looks):\n    return []\n")
        self.assertEqual(evolve.guard(text), [], "the reasons are comments: nothing of them runs")
        namespace = {}
        exec(text, namespace)
        self.assertNotIn("os", namespace)

    def test_quick_stage_gate(self):
        base = {"score": [1, 0.30, -0.05]}
        self.assertTrue(evolve.quick_enough({"score": [1, 0.29, -0.2]}, base))
        self.assertFalse(evolve.quick_enough({"score": [1, 0.27, 0.0]}, base))
        self.assertFalse(evolve.quick_enough({"score": [0, 0.90, 0.0]}, base))
        self.assertTrue(evolve.quick_enough({"score": [0, 0.0, 0.0]}, None))


class Stages(unittest.TestCase):
    def setUp(self):
        self.saved = (evolve.score_file, evolve.board, evolve._log_pop, evolve.family_of)
        self.stages = []
        evolve.family_of = lambda t: "f"
        evolve._log_pop = lambda row: None

    def tearDown(self):
        evolve.score_file, evolve.board, evolve._log_pop, evolve.family_of = self.saved

    def _take(self, kind, quick_score):
        def score_file(path, note, stage="full"):
            self.stages.append(stage)
            return {"score": quick_score, "sessions": {}, "stage": stage}
        evolve.score_file = score_file
        evolve.board = lambda stage="full", experiment=None: [{"sha": evolve._sha(evolve.SEED), "score": [1, 0.5, 0]}]
        evolve.take("```python\ndef judge(looks):\n    return []\n```", f"g900_{kind}", kind,
                    say=lambda *a, **k: None, parents_=[{"candidate": "g000_production.py"}])

    def test_a_poor_quick_score_stops_short_of_the_full_blocks(self):
        self._take("refine", [0, 0.1, -1])
        self.assertEqual(self.stages, ["quick"])

    def test_a_close_quick_score_goes_on(self):
        self._take("combine", [1, 0.49, 0])
        self.assertEqual(self.stages, ["quick", "full"])

    def test_a_new_family_always_goes_on(self):
        self._take("explore", [0, 0.0, -1])
        self.assertEqual(self.stages, ["quick", "full"])


class Boards(unittest.TestCase):
    def test_each_stage_ranks_its_own_experiment(self):
        saved = (evolve.trials, evolve._experiment)
        rows = [{"sha": "p", "experiment": "Q", "stage": "quick", "score": [1, 0.5, 0]},
                {"sha": "p", "experiment": "F", "stage": "full", "score": [1, 0.4, 0]},
                {"sha": "c", "experiment": "F-old", "stage": "full", "score": [2, 0.9, 0]}]
        evolve.trials = lambda: rows
        evolve._experiment = lambda stage="full": {"quick": "Q", "full": "F"}[stage]
        try:
            self.assertEqual([t["experiment"] for t in evolve.board("quick")], ["Q"])
            self.assertEqual([t["experiment"] for t in evolve.board("full")], ["F"])
        finally:
            evolve.trials, evolve._experiment = saved


class Live(unittest.TestCase):
    def test_refused_without_a_check_pass(self):
        with self.assertRaises(yoke.Refusal):
            evolve.run(1, live=True, generator="manual", say=lambda *a, **k: None)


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

    def test_reserve_is_the_worst_case(self):
        dearest_out = max(p[1] for p in evolve.PRICES.values())
        self.assertGreaterEqual(evolve.call_reserve_usd("a" * 1000, "b" * 1000),
                                evolve.MAX_TOKENS * dearest_out / 1e6)
        self.assertGreater(evolve.call_reserve_usd("a" * 10 ** 6, ""), evolve.call_reserve_usd("a", ""))

    def test_no_reading_stops_the_calls(self):
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"generator": "claude", "seven_day": None}) + "\n")
        with self.assertRaises(yoke.Refusal):
            evolve.call_claude("text")

    def test_week_checked_before_a_retry(self):
        calls = []

        def once(*a):
            calls.append(1)
            with self.path.open("a", encoding="utf-8") as fh:     # the call used the week up, then failed
                fh.write(json.dumps({"generator": "claude", "seven_day": {"utilization": 0.8,
                                     "resetsAt": time.time() + 3600},
                                     "five_hour": {"utilization": 1.0, "status": "rejected",
                                                   "resetsAt": time.time() - 1}}) + "\n")
            raise RuntimeError("failed")
        with self.path.open("a", encoding="utf-8") as fh:         # the week half used before the call
            fh.write(json.dumps({"generator": "claude", "seven_day": {"utilization": 0.5,
                                                                      "resetsAt": time.time() + 3600}}) + "\n")
        saved = evolve._claude_once
        evolve._claude_once = once
        try:
            with self.assertRaises(yoke.Refusal):
                evolve.call_claude("text")
        finally:
            evolve._claude_once = saved
        self.assertEqual(len(calls), 1)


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
