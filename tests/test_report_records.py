"""tools/report.py refuses records that do not belong together (docs/audits.md 18)."""
import importlib.util
import sys
import unittest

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
        r = {"block": 1, "looks_complete": [True] * 6, "left": {}, "left_own_out": {}, "own_hits_in_store": {},
             "verdicts_changed_own_out": {}, "twins": {"turbo plain 0": 2}, "matched_by_several": {},
             "depends_on_order": {}, "high": []}
        recs = {s: [r] for s, _ in rt.E2E_SESSIONS}
        tot = {"sessions": {s: ec.session_totals(v) for s, v in recs.items()}}
        self.assertEqual(rt.end_to_end_checks_problems(tot, recs), [])
        tot["sessions"]["HIP17147"]["member_hits_by_twins"]["turbo plain 0"] = 1
        self.assertTrue(rt.end_to_end_checks_problems(tot, recs))


if __name__ == "__main__":
    unittest.main()
