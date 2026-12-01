"""The general padding for BLISS (tools/bliss/pad.py) gives what
bliss_curves.padded gives on the 2017 layout, and handles others."""
import sys
import unittest
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "bliss"))
from pad import pad_to_coarse  # noqa: E402

PER = 64


def published(x, first):
    """bliss_curves.padded's arithmetic on the 2017 layout (one channel short, offset 0 or 1)."""
    offset = first % PER
    assert x.shape[2] == PER - 1 and offset in (0, 1)
    return np.concatenate([x, x[:, :, -1:]] if offset == 0 else [x[:, :, :1], x], axis=2), offset


class Pad(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)

    def test_the_2017_layout_is_unchanged(self):
        for first in (0, 1, PER * 5, PER * 5 + 1):
            x = self.rng.normal(size=(16, 1, PER - 1))
            a, fa = published(x, first)
            b, fb = pad_to_coarse(x, first, PER)
            self.assertEqual(fa, fb)
            np.testing.assert_array_equal(a, b)

    def test_other_layouts(self):
        x = self.rng.normal(size=(16, 1, PER - 2))           # a channel off each side
        y, front = pad_to_coarse(x, PER * 3 + 1, PER)
        self.assertEqual((y.shape[2], front), (PER, 1))
        np.testing.assert_array_equal(y[:, :, 1:-1], x)
        z, front = pad_to_coarse(self.rng.normal(size=(16, 1, PER)), PER * 2, PER)   # a whole coarse channel
        self.assertEqual((z.shape[2], front), (PER, 0))

    def test_refuses_a_slice_past_its_coarse_channel(self):
        with self.assertRaises(ValueError):
            pad_to_coarse(self.rng.normal(size=(16, 1, PER)), 3, PER)


class Records(unittest.TestCase):
    def test_failure_kinds(self):
        import subprocess
        import matched
        import yoke
        self.assertEqual(matched.failure_kind(yoke.Refusal("INTERNAL_ERROR", "bliss_curves.py failed: AssertionError: "
                                                           "x.h5: 1048574 channels, not one coarse channel less one")),
                         "incompatible_input")
        self.assertEqual(matched.failure_kind(yoke.Refusal("INTERNAL_ERROR", "ValueError: 5 channels from 3 into a "
                                                           "coarse channel of 4: past its end")), "incompatible_input")
        self.assertEqual(matched.failure_kind(yoke.Refusal("INTERNAL_ERROR", "CUDA error: out of memory")),
                         "failed_to_run")
        self.assertEqual(matched.failure_kind(subprocess.TimeoutExpired("wsl", 1)), "timeout")

    def test_done_needs_the_pins(self):
        import json
        import tempfile
        import matched
        config = {"x": 1}
        rec = {"config": config, "tones": [{}] * matched.TONES,
               "provenance": {"plain": dict(matched.BLISS_PINS), "planted": dict(matched.BLISS_PINS)}}
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "block_000.json"
            f.write_text(json.dumps(rec), encoding="utf-8")
            self.assertTrue(matched.bliss_done(f, config))
            rec["provenance"]["planted"]["response_sha"] = "0000000000000000"
            f.write_text(json.dumps(rec), encoding="utf-8")
            self.assertFalse(matched.bliss_done(f, config))
            f.write_text(json.dumps({"config": config, "failed": "x", "failed_kind": "incompatible_input"}),
                         encoding="utf-8")
            self.assertTrue(matched.bliss_done(f, config))
            f.write_text(json.dumps({"config": config, "failed": "x", "failed_kind": "failed_to_run", "attempts": 1}),
                         encoding="utf-8")
            self.assertFalse(matched.bliss_done(f, config))


class TablesNeedTheRecordsPinned(unittest.TestCase):
    """matched_tables.write_bliss, judge_whole and the report's control take no
    record that did not run BLISS as pinned."""

    def record(self, config):
        import matched
        wrong = {str(o): [] for o in __import__("itertools").combinations(range(6), 3) if o != matched.TRUE}
        cuts = [matched.ck(c) for c in matched.CUTS_OURS]
        return {"format": matched.FORMAT, "block": 0, "class": "clean", "config": config,
                "provenance": {"plain": dict(matched.BLISS_PINS), "planted": dict(matched.BLISS_PINS)},
                "tones": [{"judged": {c: {"three_looks": None} for c in cuts}} for _ in range(matched.TONES)],
                "false": {c: wrong for c in cuts}, "true_plain": {c: [] for c in cuts}}

    BREAKS = {"a run's provenance missing": lambda r: r["provenance"].pop("planted"),
              "no provenance": lambda r: r.pop("provenance"),
              "another checkout": lambda r: r["provenance"]["plain"].update(bliss_checkout="0" * 40),
              "another local change": lambda r: r["provenance"]["planted"].update(bliss_local_changes_sha="0" * 16),
              "another response": lambda r: r["provenance"]["planted"].update(response_sha="0" * 16),
              "a signal missing": lambda r: r["tones"].pop()}

    def test_judge_whole(self):
        import matched
        config = {"x": 1}
        self.assertTrue(matched.judge_whole(self.record(config), config))
        for name, break_ in self.BREAKS.items():
            r = self.record(config)
            break_(r)
            self.assertFalse(matched.judge_whole(r, config), name)
            self.assertTrue(matched.bliss_record_problems(r, config), name)

    def write(self, native, judged):
        """write_bliss over these records; stopped after the records are read."""
        import json
        import tempfile
        from unittest import mock
        import matched
        import matched_tables
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            for sub, r in (("bliss", native), ("judge", judged)):
                (d / sub).mkdir()
                (d / sub / "block_000.json").write_text(json.dumps(r), encoding="utf-8")
            base = {"block": 0, "class": "clean", "tones": [{"f_mhz": 1.0}]}
            native_read = mock.Mock(side_effect=RuntimeError("read on"))
            with mock.patch.object(matched, "bliss_folder", lambda *a: d / "bliss"),                     mock.patch.object(matched, "judge_folder", lambda *a: d / "judge"),                     mock.patch.object(matched, "bliss_config", lambda: {"x": 1}),                     mock.patch.object(matched, "bliss_judge_config", lambda: {"x": 2}),                     mock.patch.object(matched_tables, "load", lambda t: ("S", {"of": {"clean": 1, "crowded": 0}}, [base])),                     mock.patch.object(matched_tables, "_has_tracks", lambda r: True),                     mock.patch.object(matched_tables.np.random, "default_rng", native_read):
                matched_tables.write_bliss("T", say=lambda *a, **k: None)

    def both(self):
        native, judged = self.record({"x": 1}), self.record({"x": 2})
        for r in (native, judged):
            for t in r["tones"]:
                t.update(f_mhz=1.0, bliss={}, bliss_on_hits={}, bliss_on_hits_unfiltered={}, bliss_flagged=[])
        return native, judged

    def test_the_tables_refuse(self):
        import matched
        import yoke
        from unittest import mock
        with mock.patch.object(matched, "TONES", 1):
            with self.assertRaisesRegex(RuntimeError, "read on"):      # sound records are read past the checks
                self.write(*self.both())
            for name, break_ in self.BREAKS.items():
                for which in (0, 1):
                    pair = self.both()
                    break_(pair[which])
                    with self.assertRaises(yoke.Refusal, msg=f"{name}, record {which}"):
                        self.write(*pair)

    def test_the_report_refuses_a_control_not_pinned(self):
        import importlib.util
        import matched
        import yoke
        spec = importlib.util.spec_from_file_location("report_tool", str(yoke.ROOT / "tools" / "report.py"))
        report = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(report)
        good = {"block": 1, "provenance": dict(matched.BLISS_PINS)}
        self.assertEqual(report.control_problems([good]), [])
        self.assertTrue(report.control_problems([good, {"block": 2}]))
        self.assertTrue(report.control_problems([{"block": 3, "provenance": dict(matched.BLISS_PINS, response_sha="x")}]))


if __name__ == "__main__":
    unittest.main()
