"""tools/report.py refuses records that do not belong together (docs/audits.md 18)."""
import importlib.util
import sys
import unittest
from unittest import mock

import synth  # noqa: F401  (paths and a throwaway data folder)
import yoke

_spec = importlib.util.spec_from_file_location("report_tool", str(yoke.ROOT / "tools" / "report.py"))
rt = importlib.util.module_from_spec(_spec)
sys.modules["report_tool"] = rt
_spec.loader.exec_module(rt)


def good():
    b = {"target": "KIC8462852", "session": "AGBT17A_999_68"}
    s10 = {"target": "HIP17147", "session": "AGBT16A_999_192", "config_sha256": rt.FROZEN_CONFIG_SHA[10]}
    s12 = {"target": "NGC6946", "session": "AGBT19B_999_104", "config_sha256": rt.FROZEN_CONFIG_SHA[12]}
    ops = {"sessions": [{"target": t, "session": s} for t, s in rt.SESSIONS.items()]}
    return b, s10, s12, ops


class Records(unittest.TestCase):
    def test_the_right_records_pass(self):
        self.assertEqual(rt.record_problems(*good()), [])

    def test_mixed_records_refused(self):
        b, s10, s12, ops = good()
        self.assertTrue(rt.record_problems(dict(b, session="AGBT16A_999_192"), s10, s12, ops))
        self.assertTrue(rt.record_problems(b, dict(s10, config_sha256="0" * 64), s12, ops))
        self.assertTrue(rt.record_problems(b, s10, dict(s12, target="HIP17147"), ops))
        self.assertTrue(rt.record_problems(b, s10, s12, {"sessions": [{"target": "NGC6946", "session": "X"}]}))


def _e2e():
    """Two sessions' made-up block records, and the tables they give."""
    sys.path.insert(0, str(yoke.ROOT / "tools"))
    import json
    import end_to_end as e2e
    cuts = [str(c) for c in e2e.cuts()]

    def rec(target, b):
        sigs = [{"drift": 0.1 * (i % 5), "at": {c: {
            "ours": {"found": True, "kept": i < 6 + b % 3, "verdict": "unexplained, weak" if i < 6 + b % 3 else
                     "likely interference (indicated: x)"},
            "turbo": {"found": i < 3, "kept": i < 2, "verdict": "unexplained, weak"}} for c in cuts}} for i in range(10)]
        left = {"ours": {c: int(b == 0 and c == "5") for c in cuts}, "turbo": {c: 0 for c in cuts}}
        return {"target": target, "block": b, "signals": sigs, "left": left,
                "wrong_choice_candidates": {p: {c: 1 for c in cuts} for p in e2e.PIPELINES}}
    blocks = {d: {s: [rec(s, b) for b in range(16)] for s, _ in rt.E2E_SESSIONS} for d in ("first", "draw1", "draw2")}
    tabs = {d: {"sessions": {s: json.loads(json.dumps(e2e.session_tables(r))) for s, r in v.items()}}
            for d, v in blocks.items()}
    return tabs, blocks


class EndToEnd(unittest.TestCase):
    """The report refuses end-to-end tables that their block records do not give, whatever the figure."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(yoke.ROOT / "tools"))
        import end_to_end
        cls.e2e, cls.boot = end_to_end, end_to_end.BOOT
        end_to_end.BOOT = 40                                    # the tables are made and made again with the same
        cls.tabs, cls.blocks = _e2e()

    @classmethod
    def tearDownClass(cls):
        cls.e2e.BOOT = cls.boot

    def test_the_right_tables_pass(self):
        self.assertEqual(rt.end_to_end_problems(self.tabs, self.blocks), [])

    def test_any_changed_figure_is_refused(self):
        import copy
        s = "KIC8462852"
        for d in self.tabs:
            for change in (
                    lambda v: v["pipelines"]["ours"]["found"].update({"10": 1}),
                    lambda v: v["pipelines"]["turbo"]["kept"].update({"10": 1}),
                    lambda v: v["pipelines"]["ours"]["left_curve"]["5"].update(per_block=0.0),
                    lambda v: v["pipelines"]["ours"]["left_curve"]["5"].update(interval=[0, 0.5]),
                    lambda v: v["pipelines"]["ours"].update(matched_cut="30"),
                    lambda v: v["pipelines"]["ours"]["at_matched_cut"].update(kept=1),
                    lambda v: v["paired_difference"].update(difference=0.9),
                    lambda v: v["paired_difference"].update(interval=[0.1, 0.2]),
                    lambda v: v.update(reading="turboSETI keeps more")):
                tabs = copy.deepcopy(self.tabs)
                change(tabs[d]["sessions"][s])
                self.assertTrue(rt.end_to_end_problems(tabs, self.blocks), d)

    def test_records_missing_twice_or_of_another_session_are_refused(self):
        import copy
        for change in (lambda r: r.pop(), lambda r: r.__setitem__(1, r[0]), lambda r: r[0].update(target="HIP17147")):
            blocks = copy.deepcopy(self.blocks)
            change(blocks["draw2"]["KIC8462852"])
            self.assertTrue(rt.end_to_end_problems(self.tabs, blocks))
        self.assertTrue(rt.end_to_end_problems(self.tabs, {k: v for k, v in self.blocks.items() if k != "first"}))

    def test_the_poisson_bound(self):
        v = self.tabs["draw2"]["sessions"]["KIC8462852"]
        c, k, lo, hi = rt.left_bound(v, "turbo")
        self.assertEqual((k, lo), (0, 0.0))
        self.assertAlmostEqual(hi, 3.6889 / 16, places=4)                      # none in 16 blocks: 0.23 a block
        c, k, lo, hi = rt.left_bound(v, "ours")
        self.assertEqual((c, k), ("5", 1))                                     # 1 in 16 blocks is under the 0.1
        self.assertGreater(hi, 0.3)

    def test_what_the_matched_cuts_show_is_said(self):
        text = "\n".join(rt.end_to_end_uncertainty(self.tabs))
        self.assertIn("not evidence that the two pipelines' underlying rates are equal", text)
        self.assertIn("do not show either pipeline's rate below 0.1", text)

    def test_totals_their_records_do_not_give_are_refused(self):
        import end_to_end_checks as ec
        r = {"block": 1, "class": "clean",
             "same_as_record": {"signals": True, "left": True, "wrong_choice_candidates": True}, "provenance": {},
             "looks_complete": [True] * 6, "left": {}, "left_own_out": {}, "own_hits_in_store": {},
             "verdicts_changed_own_out": {}, "twins": {"turbo plain 0": 2}, "matched_by_several": {},
             "depends_on_order": {}, "high": []}
        import copy
        recs = {s: [dict(r, target=s)] for s, _ in rt.E2E_SESSIONS}
        kept = {s: [{"block": 1, "class": "clean", "left": {}}] for s in recs}
        tot = {"sessions": {s: ec.session_totals(v) for s, v in recs.items()}}
        self.assertTrue(rt.end_to_end_checks_problems(tot, recs, kept))              # no committed code named
        with mock.patch.object(ec.records, "code_problems", lambda pv, own=(): []):
            self.assertEqual(rt.end_to_end_checks_problems(tot, recs, kept), [])
            for change in (lambda x: x["same_as_record"].update(signals=False), lambda x: x.update({"class": "crowded"}),
                           lambda x: x.update(left={"ours": {"5": 1}}), lambda x: x.update(target="other"),
                           lambda x: x.update(block=2)):
                bad = copy.deepcopy(recs)
                change(bad["HIP17147"][0])
                # totals made from the changed records, so only the records' own checks can refuse
                tb = {"sessions": {s: ec.session_totals(v) for s, v in bad.items()}}
                self.assertTrue(rt.end_to_end_checks_problems(tb, bad, kept))
            self.assertTrue(rt.end_to_end_checks_problems(tot, dict(recs, HIP17147=[]), kept))
            tot["sessions"]["HIP17147"]["member_hits_by_twins"]["turbo plain 0"] = 1
            self.assertTrue(rt.end_to_end_checks_problems(tot, recs, kept))

    @staticmethod
    def frozen():
        blocks = {d: {s: [{"block": b, "class": c, "signals": [0] * 110}
                          for c, bs in zip(("crowded", "clean"), v) for b in bs] for s, v in by.items()}
                  for d, by in rt.E2E_DRAWN.items()}
        tabs = {d: {"sessions": {s: {"blocks": 16, "signals": 1760} for s in by}} for d, by in rt.E2E_DRAWN.items()}
        return tabs, blocks

    def test_the_blocks_drawn_and_their_signals_are_held_to(self):
        self.assertEqual(rt.end_to_end_frozen_problems(*self.frozen()), [])
        for d in rt.E2E_DRAWN:
            for change in (lambda v: v[0].update(block=1), lambda v: v[0].update({"class": "clean"}),
                           lambda v: v[0]["signals"].pop(), lambda v: v.pop()):
                tabs, blocks = self.frozen()
                change(blocks[d]["HIP17147"])
                self.assertTrue(rt.end_to_end_frozen_problems(tabs, blocks), d)
            for k in ("blocks", "signals"):
                tabs, blocks = self.frozen()
                tabs[d]["sessions"]["HIP17147"][k] -= 1
                self.assertTrue(rt.end_to_end_frozen_problems(tabs, blocks), d)
            tabs, blocks = self.frozen()
            del tabs[d], blocks[d]
            self.assertTrue(rt.end_to_end_frozen_problems(tabs, blocks), d)

    def test_the_fixed_blocks_are_the_kept_draws(self):
        import json
        for d, sub in (("draw1", "draw1"), ("draw2", "draw2"), ("first", "first_run")):
            p = yoke.ROOT / "data" / "analysis" / "end_to_end" / sub / "choice.json"
            if not p.exists():
                self.skipTest("the kept draws are not here")
            got = json.loads(p.read_text(encoding="utf-8"))["sessions"]
            for s, (crowded, clean) in rt.E2E_DRAWN[d].items():
                self.assertEqual({int(k): v for k, v in got[s]["blocks"].items()},
                                 {**{b: "crowded" for b in crowded}, **{b: "clean" for b in clean}})


def _parkes():
    """Made-up Parkes records that belong together: two cadences of two blocks, one crowded and one clean."""
    sys.path.insert(0, str(yoke.ROOT / "tools"))
    import measure
    pv = {"git_commit": "a" * 40, "uncommitted_changes": False}
    stars = ("HIPA", "HIPB")
    curve = {"5": {"per_block": 0.5, "interval": [0.0, 1.0]}, "10": {"per_block": 0.0, "interval": [0.0, 0.0]}}

    def pipe(kept):
        return {"matched_cut": "10", "matched_cut_interval": ["10", "10"], "left_curve": curve,
                "wrong_choice_candidates": {"5": 3, "10": 1}, "found": {"5": kept + 9, "10": kept + 5},
                "kept": {"5": kept + 4, "10": kept},
                "at_matched_cut": {"kept": kept, "found": kept + 5, "kept_by_drift": {"0.0-0.15": kept - 1, "2.0-4.0": 1},
                                   "found_not_kept_called": {"likely interference": 5}},
                "left_at_matched_cut": {"left": 0, "blocks": 2, "per_block": 0.0, "decides": False,
                                        "poisson_interval": [round(x / 2, 3) for x in measure.poisson_interval(0)],
                                        "resampled_interval": [0.0, 0.0]}}
    tables = {"protocol": "docs/parkes-comparison.md", "protocol_version": 2, "seed": 20261207, "boot": 4000,
              "evidence": "this search's hits", "provenance": pv, "cadences": {
                  s: {"blocks": 2, "signals": 220, "pipelines": {"ours": pipe(100), "turbo": pipe(40)},
                      "paired_difference": {"difference": 0.27, "interval": [0.2, 0.3]},
                      "reading": "this search's lead survives the same checks",
                      "turbo_without_twinless": {"kept": {"5": 44, "10": 40}, "kept_without_twinless": {"5": 30, "10": 28}}}
                  for s in stars}}
    return {"gate": {"cadence": {"star": "HIPDEV"}, "provenance": pv,
                     "gate": {"passed": True, "share": 0.35, "needed": 0.31, "green_bank": 0.349}},
            "selection": {"seed": 20261207, "provenance": pv,
                          "chosen": [{"star": s, "blocks": 239, "mjd": 57859.2, "centre_mhz": 3094.0} for s in stars]},
            "false": {"provenance": pv, "cadences": {f"Parkes_{s}": {"target": s, "blocks": 239} for s in stars}},
            "blocks": {"per_class": 1, "seed": 20261207, "provenance": pv, "cadences": {
                s: {"of": {"crowded": 4, "clean": 9}, "blocks": {"3": "crowded", "7": "clean"}} for s in stars}},
            "tables": tables}


class Parkes(unittest.TestCase):
    def test_records_that_belong_together_pass(self):
        self.assertEqual(rt.parkes_problems(_parkes()), [])

    def test_a_changed_reading_cut_count_or_cadence_is_refused(self):
        import copy
        for change in (lambda pk: pk["tables"]["cadences"]["HIPA"].update(reading="turboSETI keeps more"),
                       lambda pk: pk["tables"]["cadences"]["HIPB"]["pipelines"]["ours"].update(matched_cut="5"),
                       lambda pk: pk["tables"]["cadences"]["HIPA"]["pipelines"]["turbo"]["at_matched_cut"].update(kept=41),
                       lambda pk: pk["tables"]["cadences"]["HIPA"]["pipelines"]["ours"]["left_at_matched_cut"].update(left=1),
                       lambda pk: pk["tables"]["cadences"]["HIPA"].update(signals=200),
                       lambda pk: pk["blocks"]["cadences"]["HIPA"]["blocks"].update({"8": "clean"}),
                       lambda pk: pk["selection"]["chosen"][1].update(star="HIPC"),
                       lambda pk: pk["false"]["cadences"]["Parkes_HIPA"].update(blocks=238),
                       lambda pk: pk["gate"]["gate"].update(passed=False),
                       lambda pk: pk["gate"]["cadence"].update(star="HIPA"),
                       lambda pk: pk["tables"].update(protocol_version=1)):
            pk = copy.deepcopy(_parkes())
            change(pk)
            self.assertTrue(rt.parkes_problems(pk))

    def test_a_record_missing_or_made_with_changes_is_refused(self):
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d, mock.patch.object(rt, "DATA", Path(d)):
            pk = _parkes()
            for name, rel in rt.PARKES:
                (Path(d) / rel).parent.mkdir(parents=True, exist_ok=True)
                (Path(d) / rel).write_text(json.dumps(pk[name]), encoding="utf-8")
            self.assertEqual(rt.parkes_records(), pk)
            tab = Path(d) / dict(rt.PARKES)["tables"]
            tab.write_text(json.dumps(dict(pk["tables"], provenance={"git_commit": "a" * 40,
                                                                     "uncommitted_changes": True})), encoding="utf-8")
            with self.assertRaises(SystemExit):
                rt.parkes_records()
            tab.unlink()
            with self.assertRaises(SystemExit):
                rt.parkes_records()


if __name__ == "__main__":
    unittest.main()
