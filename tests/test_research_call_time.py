"""A proposal's call time, measured before its test (tools/research_call_time.py, both domains' feasible()).

The decision is tested on a stand-in engine whose worker reports what common's worker reports (the judged child's
cost); the probe at the end runs common's own worker in WSL on a real cached block, to show the CPU seconds the
check reads come back from a real call. The probe is skipped where WSL, the engine or the blocks are missing.

    cd tests; PYTHONPATH="..;../tools" ../.venv/Scripts/python.exe -m unittest test_research_call_time
"""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import research_call_time as ct  # noqa: E402
import research_domain as dom  # noqa: E402
import research_domain_r4 as dom4  # noqa: E402
from test_research_engine import PROBES, _run  # noqa: E402


class Failed(Exception):
    """As common's engine.Failed: the stand-in engine's module is this one, so the check finds these here."""


class Contended(Failed):
    pass


class FakeWorker:
    def __init__(self, answer):
        self.answer, self.asked, self.closed = answer, [], False

    def ask(self, req):
        self.asked.append(req)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def close(self):
        self.closed = True


class FakeEngine:
    def __init__(self, answer, call_s=120):
        self.d = SimpleNamespace(CALL_S=call_s)
        self.answer, self.workers, self.said = answer, [], []

    def worker(self, sources, block, record="recovery"):
        if isinstance(self.answer, OSError):
            raise self.answer
        w = FakeWorker(self.answer)
        w.sources, w.block, w.record = sources, block, record
        self.workers.append(w)
        return w

    def say(self, *a, **k):
        self.said.append(" ".join(map(str, a)))


DET = {"detector": "def detect(looks):\n    return []\n", "signal": "def plant(looks, rng, strength):\n    return []\n"}
MEASURE = {"measure": "def measure(looks):\n    return 0.0\n"}
SIZE = "the size of a test block"


def cost(op, cpu, wall=None):
    return {"cost": {op: {"cpu_s": cpu, "wall_s": cpu if wall is None else wall}}}


class Decision(unittest.TestCase):
    def test_a_detect_over_half_is_refused_with_its_seconds(self):
        e = FakeEngine(dict(cost("detect", 74.6), detections=[]))
        why = ct.too_slow(e, "recovery", DET, "/x/heavy-000", SIZE)
        self.assertIn("detect took 75 s of CPU", why)
        self.assertIn("120 s", why)
        self.assertIn("(60 s)", why)
        self.assertIn(SIZE, why)
        w = e.workers[0]
        self.assertEqual(w.asked, [{"op": "detect"}])
        self.assertEqual(set(w.sources), {"detector"})       # only the code timed goes to the worker
        self.assertEqual(w.block, "/x/heavy-000")
        self.assertTrue(w.closed)

    def test_a_fast_detect_passes(self):
        self.assertIsNone(ct.too_slow(FakeEngine(cost("detect", 3.2)), "recovery", DET, "/x/b", SIZE))

    def test_just_under_half_passes(self):
        self.assertIsNone(ct.too_slow(FakeEngine(cost("detect", 60.0)), "recovery", DET, "/x/b", SIZE))

    def test_a_call_over_its_time_is_refused(self):
        e = FakeEngine(Failed("detect: over its time (120.0 s)"))
        why = ct.too_slow(e, "recovery", DET, "/x/b", SIZE)
        self.assertIn("detect went over its time (120 s of CPU)", why)
        self.assertTrue(e.workers[0].closed)

    def test_a_call_starved_of_cpu_is_not_refused(self):
        # the engine's own rule (CONTENDED_CPU): a timeout with under half its CPU was the machine, not the code.
        # A detect that sleeps looks the same from outside, so it is not refused here either.
        e = FakeEngine(Contended("detect: over its time (120.0 s), using 4.0 s of CPU"))
        self.assertIsNone(ct.too_slow(e, "recovery", DET, "/x/b", SIZE))

    def test_cpu_not_wall_time_is_judged(self):
        self.assertIsNone(ct.too_slow(FakeEngine(cost("detect", 20.0, wall=110.0)), "recovery", DET, "/x/b", SIZE))

    def test_an_error_of_the_codes_own_is_left_to_the_test(self):
        e = FakeEngine(Failed("detect: ValueError: bad shape"))
        self.assertIsNone(ct.too_slow(e, "recovery", DET, "/x/b", SIZE))

    def test_a_worker_that_does_not_start_is_not_the_proposals_fault(self):
        e = FakeEngine(OSError("no sandbox"))
        self.assertIsNone(ct.too_slow(e, "recovery", DET, "/x/b", SIZE))
        self.assertTrue(any("not measured" in s for s in e.said))

    def test_an_observation_times_its_measure(self):
        e = FakeEngine(dict(cost("measure", 90.0), value=1.0))
        why = ct.too_slow(e, "observation", MEASURE, "/x/b", SIZE)
        self.assertIn("measure took 90 s of CPU", why)
        self.assertEqual(e.workers[0].asked, [{"op": "measure"}])
        self.assertEqual(e.workers[0].record, "observation")

    def test_reasoning_has_nothing_to_time(self):
        e = FakeEngine(cost("detect", 500.0))
        self.assertIsNone(ct.too_slow(e, "reasoning", {}, "/x/b", SIZE))
        self.assertEqual(e.workers, [])


class Domains(unittest.TestCase):
    def test_the_synthetic_blocks_are_not_held_out_and_others_still_are(self):
        self.assertFalse(dom.held_out(dom.SYNTHETIC))
        self.assertFalse(dom.held_out(str(dom.SYNTHETIC)))
        self.assertTrue(dom.held_out(dom.SYNTHETIC.with_name("heavy-001")))
        self.assertTrue(dom.held_out(dom.DISCOVERY / "synthetic" / "x"))
        self.assertFalse(dom4.held_out(dom4.SYNTHETIC))
        self.assertTrue(dom4.held_out(dom4.SYNTHETIC.with_name("other")))

    def test_the_synthetic_blocks_are_outside_every_listing(self):
        self.assertNotEqual(dom.SYNTHETIC.parent, dom.BLOCKS)
        self.assertNotIn(dom.SYNTHETIC, [Path(b) for c in dom.CLASSES for b in dom.blocks(c)])
        self.assertNotEqual(dom4.SYNTHETIC.parent.parent, dom4.BLOCKS)

    def test_r5_feasible_times_the_detector_on_its_synthetic_block(self):
        e = FakeEngine(cost("detect", 80.0))
        with mock.patch.object(ct, "make_r5", return_value=dom.SYNTHETIC) as made:
            why = dom.feasible(e, {"record": "recovery", "idea": {}, "sources": DET})
        made.assert_called_once()
        self.assertIn("detect took 80 s", why)
        self.assertIn("1,048,575 channels", why)
        self.assertEqual(e.workers[0].block, str(dom.SYNTHETIC))

    def test_r4_feasible_times_the_detector_on_its_synthetic_block(self):
        e = FakeEngine(cost("detect", 5.0))
        with mock.patch.object(ct, "make_r4", return_value=dom4.SYNTHETIC):
            self.assertIsNone(dom4.feasible(e, {"record": "recovery", "idea": {}, "sources": DET}))
        e = FakeEngine(cost("detect", 61.0))
        with mock.patch.object(ct, "make_r4", return_value=dom4.SYNTHETIC):
            why = dom4.feasible(e, {"record": "recovery", "idea": {}, "sources": DET})
        self.assertIn("13 beams", why)


BUSY = """import time
def detect(looks):
    t = time.process_time()
    while time.process_time() - t < 3.0:
        pass
    return []
"""


@PROBES
class Probe(unittest.TestCase):
    def test_a_real_calls_cpu_seconds_come_back(self):
        """common's worker on a real block: a detect that spins 3 s of CPU comes back with cpu_s about 3 s over one
        that returns at once, the figure the check reads. Both carry the cost of taking in the block's view in the
        call's child (about 3 s for a block of six 1,048,575-channel looks, 31 December 2026), which counts against
        CALL_S in the test as well."""
        busy = _run({"detector": BUSY}, [{"op": "detect"}])["answers"][0]["cost"]["detect"]
        fast = _run({"detector": "def detect(looks):\n    return []\n"}, [{"op": "detect"}])["answers"][0]["cost"]["detect"]
        self.assertGreaterEqual(busy["cpu_s"] - fast["cpu_s"], 2.5, (busy, fast))
        self.assertLess(busy["cpu_s"] - fast["cpu_s"], 4.5, (busy, fast))

if __name__ == "__main__":
    unittest.main()
