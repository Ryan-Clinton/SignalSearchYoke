"""tools/end_to_end.py on synthetic records (docs/end-to-end.md): the draw by class alone with turbo_checks' blocks
left out, the paired difference and its interval, the reading as the protocol fixes it, each pipeline's matched cut
on the false candidates left, a turboSETI event's members found among its hits, and a block record refused when it
is another block's, incomplete or made by other versions. Nothing here reads the archive."""
import synth  # noqa: F401  (first: the tests' own data folder)

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import end_to_end as e2e  # noqa: E402

NONE = staticmethod(lambda pv, own=(): [])
CUTS = [str(c) for c in e2e.cuts()]


def signal(i, kept_o=True, kept_t=False, found=True):
    return {"x0": 1000.0 + 26 * i, "drift": 0.1 * (i % 5), "s_in": 30, "bin": i % 5,
            "at": {c: {"ours": {"found": found, "kept": kept_o, "verdict": "unexplained, weak" if kept_o else
                                "likely interference (indicated: crowding)"},
                       "turbo": {"found": found, "kept": kept_t, "verdict": "unexplained, weak" if kept_t else
                                 "likely interference (indicated: crowding)"}} for c in CUTS}}


def block(b, n=110, left_o=0, left_t=0, kept_o=60, kept_t=10, cls="clean"):
    sigs = [signal(i, kept_o=i < kept_o, kept_t=i < kept_t) for i in range(n)]
    return {"target": "KIC8462852", "block": b, "class": cls, "versions": e2e._versions_now(), "evidence": e2e.EVIDENCE, "signals": sigs,
            "left": {"ours": {c: left_o for c in CUTS}, "turbo": {c: left_t for c in CUTS}},
            "wrong_choice_candidates": {"ours": {c: left_o for c in CUTS}, "turbo": {c: left_t for c in CUTS}}}


class Draw(unittest.TestCase):
    def test_by_class_alone_leaving_blocks_out(self):
        classes = {b: ("crowded" if b % 2 else "clean") for b in range(120)}
        got = e2e.draw(classes, excluded={1, 2, 3, 4})
        self.assertEqual(sorted(got.values()), ["clean"] * 8 + ["crowded"] * 8)
        self.assertFalse(set(got) & {1, 2, 3, 4})
        self.assertEqual(got, e2e.draw(classes, excluded={1, 2, 3, 4}))           # the same seed, the same draw
        self.assertNotEqual(got, e2e.draw(classes, excluded={1, 2, 3, 4}, n=1))   # each session its own stream

    def test_too_few_blocks_are_refused(self):
        with self.assertRaises(e2e.yoke.Refusal):
            e2e.draw({b: "clean" for b in range(20)}, excluded=set())


class Reading(unittest.TestCase):
    def test_paired_difference(self):
        got = e2e.paired([60] * 16, [10] * 16, [110] * 16)
        self.assertAlmostEqual(got["difference"], 50 / 110, places=4)
        self.assertEqual(got["interval"][0], got["interval"][1])                  # no spread over blocks

    def test_the_three_readings_and_no_matched_cut(self):
        self.assertEqual(e2e.reading({"interval": [0.1, 0.3]}, "10", "30"), e2e.READINGS["ours"])
        self.assertEqual(e2e.reading({"interval": [-0.3, -0.1]}, "10", "30"), e2e.READINGS["turbo"])
        self.assertEqual(e2e.reading({"interval": [-0.1, 0.2]}, "10", "30"), e2e.READINGS["neither"])
        self.assertIn("no matched cut for turboSETI", e2e.reading({"interval": [0.1, 0.3]}, "10", None))

    def test_a_session_from_its_blocks(self):
        blocks = [block(b, kept_o=60 + b % 3, kept_t=10) for b in range(16)]
        got = e2e.session_tables(blocks)
        self.assertEqual(got["pipelines"]["ours"]["matched_cut"], CUTS[0])         # nothing left at any cut
        self.assertEqual(got["reading"], e2e.READINGS["ours"])
        self.assertEqual(got["pipelines"]["ours"]["at_matched_cut"]["found_not_kept_called"],
                         {"likely interference": sum(110 - (60 + b % 3) for b in range(16))})

    def test_too_many_left_means_no_matched_cut(self):
        blocks = [block(b, left_t=1) for b in range(16)]                          # 1 a block left at every cut
        got = e2e.session_tables(blocks)
        self.assertIsNone(got["pipelines"]["turbo"]["matched_cut"])
        self.assertIsNone(got["paired_difference"])
        self.assertIn("no matched cut for turboSETI", got["reading"])


class TurboMembers(unittest.TestCase):
    def test_a_member_is_the_hit_half_a_spectrum_earlier(self):
        class L:
            def __init__(self, hits):
                self.hits = hits
        tsamp, d = 18.25, 0.5
        cad = [{"s": {"tsamp": tsamp}} for _ in range(6)]
        looks = [L([{"frequency_mhz": 1400.0 - d * tsamp / 2 / 1e6 + 1e-3 * j, "drift_hz_s": d}]) for j in range(6)]
        order = [0, 1, 2, 3, 4, 5]
        ev = {"members": [[j, None, 1400.0 + 1e-3 * j, d] for j in (0, 2, 4)]}
        self.assertEqual(e2e.turbo_members(ev, looks, order, cad), {0: 0, 2: 0, 4: 0})
        ev["members"][1][3] = 0.6                                                 # another drift: not among them
        self.assertIsNone(e2e.turbo_members(ev, looks, order, cad))


class Records(unittest.TestCase):
    def problems(self, rec, b=7, cls="clean"):
        want = {"tones": [{k: s[k] for k in ("x0", "drift", "s_in", "bin")} for s in rec["signals"]]}
        return e2e.record_problems(rec, "KIC8462852", b, cls, want, code=lambda pv, own=(): [])

    def test_a_whole_record_passes(self):
        self.assertEqual(self.problems(block(7)), [])

    def test_another_block_or_class_is_refused(self):
        self.assertTrue(self.problems(block(8)))
        self.assertTrue(self.problems(block(7), cls="crowded"))

    def test_a_missing_cut_or_pipeline_is_refused(self):
        rec = block(7)
        del rec["signals"][3]["at"][CUTS[2]]
        self.assertTrue(self.problems(rec))
        rec = block(7)
        del rec["left"]["turbo"][CUTS[0]]
        self.assertTrue(self.problems(rec))

    def test_a_record_without_the_common_evidence_is_refused(self):
        rec = block(7)
        del rec["evidence"]
        self.assertTrue(self.problems(rec))

    def test_other_versions_are_refused(self):
        rec = block(7)
        rec["versions"] = dict(rec["versions"], checks="5")
        self.assertTrue(self.problems(rec))


def _planted(tones, seed=4):
    """A synthetic cadence with `tones` (x0, Hz/s, S/N in) in its three ON looks, searched by this search."""
    import math
    import numpy as np
    import matched
    import measure
    cad = synth.cadence(seed)
    out = []
    for j, c in enumerate(cad):
        raw = c["raw"]
        if j in (0, 2, 4):
            dt = (c["s"]["tstart"] - cad[0]["s"]["tstart"]) * 86400
            sigma = float(np.median(c["sigma"]))
            raw = measure.plant(raw, [(x0 + d * dt / (c["s"]["foff"] * 1e6), d, snr * sigma / math.sqrt(raw.shape[0]))
                                      for x0, d, snr in tones], c["s"]["tsamp"], c["s"]["foff"])
        out.append(dict(c, raw=raw, spectra=raw, s=dict(c["s"], spectra=raw)))
    return out, matched.our_search(out)


class CommonEvidence(unittest.TestCase):
    """The checks read one evidence for both pipelines at every cut (docs/end-to-end.md, changes of 30 Nov)."""

    @classmethod
    def setUpClass(cls):
        import check
        import vetting
        # Five tones of one drift over frequency in the ON looks, as a planted block's other signals are.
        tones = [(3000.0 + 2500 * i, -0.4, 60) for i in range(5)]
        cls.cad, cls.searched = _planted(tones)
        cls.calls = []

        def vet(db, e, looks, session, target, own=(), on_positions=None, hits=None):
            cls.calls.append((e, looks))
            return vetting.vet(e, looks, None, (), [])
        cls._real = check.vet_from_store
        check.vet_from_store = vet

    @classmethod
    def tearDownClass(cls):
        import check
        check.vet_from_store = cls._real

    def checker(self, block=1):
        return e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=block)

    def ours(self, cut, checker, ons=(0, 2, 4)):
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        return e2e._ours(self.cad, self.searched, ons, cut, caches, checker, "planted", evidence)

    def test_the_evidence_is_the_store_cut_whatever_the_cut(self):
        self.calls.clear()
        for cut in (5, 30):
            self.ours(cut, self.checker())
        for _, looks in self.calls:
            for lk in looks:
                own_last = lk.hits[-1:] if lk.on else []
                for h in lk.hits:
                    if h not in own_last:
                        self.assertEqual(bool(h["shadow"]), h["snr"] < e2e.EVIDENCE_CUT)

    def test_the_order_of_the_cuts_changes_nothing(self):
        cuts = [5, 10, 30]
        up, down = self.checker(), self.checker()
        a = {c: [v for _, v in self.ours(c, up)] for c in cuts}
        b = {c: [v for _, v in self.ours(c, down)] for c in reversed(cuts)}
        self.assertEqual(a, b)
        fresh = {c: [v for _, v in self.ours(c, self.checker())] for c in cuts}   # no cache carried at all
        self.assertEqual(a, fresh)

    def test_one_physical_candidate_one_verdict_through_either_adapter(self):
        import matched
        import onoff
        import vetting
        ons = (0, 2, 4)
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        looks, events, _ = matched.our_events(self.cad, self.searched, ons, 10, caches)
        ev = next(e for e in events if e["label"] == "candidate")
        members = {p: i for p, i in enumerate(ev["matches"]) if i is not None and looks[p].on}
        # The same hits as another pipeline lists them: in reverse order, so every index differs.
        rev = [(list(reversed(h)), f, c) for h, f, c in self.searched]
        tlooks, _ = e2e._turbo_looks(self.cad, rev, ons, 10, caches)
        tmembers = {p: len(looks[p].hits) - 1 - i for p, i in members.items()}
        self.assertNotEqual(members, tmembers)
        got = []
        for cand_looks, mem in ((looks, members), (tlooks, tmembers)):
            lk, m = e2e.on_evidence(evidence, cand_looks, mem)
            got.append(vetting.vet(onoff.measure_event(lk, m), lk, None, (), []))
        strip = [{k: v for k, v in c.items() if k != "evidence"} for c in got[0]["checks"]]
        self.assertEqual(strip, [{k: v for k, v in c.items() if k != "evidence"} for c in got[1]["checks"]])
        self.assertEqual(got[0]["verdict"], got[1]["verdict"])

    def test_own_hits_left_out_by_identity_not_index(self):
        ons = (0, 2, 4)
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        h = dict(evidence[0].hits[0])
        twin = dict(h, frequency_mhz=h["frequency_mhz"] + 0.5 * evidence[0].width_hz / 1e6)   # written a little apart
        other = type("L", (), {"hits": [{"x": 1}, twin]})()
        looks, mem = e2e.on_evidence(evidence, [other] + [None] * 5, {0: 1})
        self.assertEqual(len(looks[0].hits), len(evidence[0].hits))                 # the twin replaced, not added
        self.assertEqual(looks[0].hits[mem[0]]["frequency_mhz"], twin["frequency_mhz"])
        self.assertNotIn(h, looks[0].hits)
        self.assertIs(looks[2], evidence[2])                                        # no member there: untouched

    def test_other_planted_signals_are_not_look_alikes(self):
        """Signals of one drift over frequency planted in the ON looks only: check 7 finds none in the OFF looks,
        so it does not count against them."""
        self.calls.clear()
        self.ours(10, self.checker())
        self.assertTrue(self.calls)
        import vetting
        for e, looks in self.calls:
            c7 = next(c for c in vetting.vet(e, looks, None, (), [])["checks"] if c["n"] == 7)
            self.assertEqual(c7["evidence"]["in_off"], 0)
            self.assertIsNone(c7["strength"])

    def test_a_verdict_is_never_carried_to_another_block(self):
        ch = self.checker(block=1)
        self.ours(10, ch)
        n = ch.calls
        ch2 = self.checker(block=2)
        self.ours(10, ch2)
        self.assertEqual(ch2.calls, n)                                              # every one judged again
        self.assertFalse(set(ch.seen) & set(ch2.seen))


class DatabaseBacked(unittest.TestCase):
    """The checks as the comparison runs them, through check.vet_from_store itself and a store: nothing replaced."""

    SESSION, OTHER = "AGBT99E_999_01", "AGBT99E_999_02"

    @classmethod
    def setUpClass(cls):
        import tempfile
        import check
        import matched
        import store
        cls.where = Path(tempfile.mkdtemp(prefix="ssy-e2e-store-")) / "ssy.sqlite"
        cls.db = store.connect(cls.where)
        with cls.db:
            cls.db.execute("INSERT INTO runs (run_id, started_utc, command) VALUES (1, ?, 'test')", (store.now(),))
        cls.cad, cls.searched = _planted([(3000.0 + 2500 * i, -0.4, 60) for i in range(5)])
        cls.base = matched.our_search([dict(c, spectra=c["raw"]) for c in synth.cadence(4)])   # the sweep's hits: the cadence without the tones

        def index(url, t):
            return {"url": url, "etag": "v1", "size": 1, "shape": [synth.N_T, 1, synth.N_F],
                    "attrs": {"tstart": t, "fch1": synth.FCH1, "foff": synth.FOFF, "tsamp": synth.TSAMP,
                              "nchans": synth.N_F, "src_raj": 1.0, "src_dej": 2.0}}

        def keep(session, target, t0, hits):
            urls = [f"https://example.invalid/{session}_{j}.h5" for j in range(6)]
            ids = [store.upsert_file(cls.db, index(u, t0 + j * synth.LOOK_S / 86400), session=session,
                                     target=target if j % 2 == 0 else "OFF", cadence_target=target, position=j,
                                     is_on=j % 2 == 0) for j, u in enumerate(urls)]
            key = store.register_cadence(cls.db, session, target, urls, ids)
            lo = synth.FCH1 + synth.N_F * synth.FOFF
            store.save_block(cls.db, 1, key, 0, lo, synth.FCH1, ids, hits, [], {}, scans=[{"complete": True}] * 6)
            return ids
        cls.files = keep(cls.SESSION, "SYNTH", 60000.0, [h for h, _, _ in cls.base])
        # another target, ten days on, with a hit where the first planted candidate is and nothing at the others
        looks, events, _ = matched.our_events(cls.cad, cls.searched, (0, 2, 4), 10, [{} for _ in range(6)])
        cls.cands = sorted((e for e in events if e["label"] == "candidate"), key=lambda e: -e["frequency_mhz"])
        e = cls.cands[0]
        again = dict(looks[0].hits[e["matches"][0]], frequency_mhz=e["frequency_mhz"], drift_hz_s=e["drift_hz_s"],
                     shadow=False)
        cls.other = keep(cls.OTHER, "ELSEWHERE", 60010.0, [[again]] + [[]] * 5)
        cls.db.close()
        cls.db = store.connect_readonly(cls.where)
        cls.target = check.target_of(cls.db, cls.SESSION)
        cls.hits = check.session_hits(cls.db, cls.SESSION)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def run_ours(self, cut=10, rev=False, block=1):
        """Every candidate's whole result from the real checks: {MHz: result}, and the verdicts the Checker gave.
        With `rev`, the same hits listed in reverse and given through the other adapter's looks."""
        import check
        import matched
        ons = (0, 2, 4)
        caches = [{} for _ in range(6)]
        evidence = e2e.evidence_looks(self.cad, self.searched, ons, caches)
        looks, events, _ = matched.our_events(self.cad, self.searched, ons, cut, caches)
        back = [(list(reversed(h)), f, c) for h, f, c in self.searched]
        tlooks, _ = e2e._turbo_looks(self.cad, back, ons, cut, caches)
        ch = e2e.Checker(self.db, self.SESSION, self.target, self.hits, block=block)
        real, got = check.vet_from_store, []

        def watched(*a, **k):                              # the real one, its result kept
            got.append(real(*a, **k))
            return got[-1]
        check.vet_from_store = watched
        out = {}
        try:
            for e in (x for x in events if x["label"] == "candidate"):
                mem = {p: i for p, i in enumerate(e["matches"]) if i is not None and looks[p].on}
                if rev:
                    mem = {p: len(looks[p].hits) - 1 - i for p, i in mem.items()}
                v = ch.verdict("turbo" if rev else "ours", "planted", ons, tlooks if rev else looks, mem, evidence)
                self.assertEqual(v, got[-1]["verdict"])
                out[round(e["frequency_mhz"], 6)] = got[-1]
        finally:
            check.vet_from_store = real
        return out

    def test_recurrence_comes_from_the_store(self):
        got = self.run_ours()
        self.assertEqual(len(got), len(self.cands))
        by = {f: next(c for c in r["checks"] if c["n"] == 6) for f, r in got.items()}
        first = round(self.cands[0]["frequency_mhz"], 6)
        self.assertIsNotNone(by[first]["strength"], by[first])                     # the other target's hit is there
        for f, c in by.items():                       # noise hits in the OFF looks may match by chance; this one not
            there = [m for m in c["evidence"]["matches"] if m["target"] == "ELSEWHERE"]
            self.assertEqual(len(there), int(f == first), (f, c))

    def test_every_check_ran_on_real_evidence(self):
        for r in self.run_ours().values():
            self.assertEqual({c["n"] for c in r["checks"]} - {10}, set(range(1, 10)))

    def test_one_physical_candidate_the_same_through_either_adapter(self):
        a, b = self.run_ours(), self.run_ours(rev=True)
        self.assertEqual(set(a), set(b))
        for f in a:
            self.assertEqual(a[f]["verdict"], b[f]["verdict"])
            for x, y in zip(a[f]["checks"], b[f]["checks"]):
                self.assertEqual((x["n"], x["result"], x["strength"]), (y["n"], y["result"], y["strength"]), f)

    def test_the_same_hits_get_the_same_checks_at_any_cut(self):
        at = {c: self.run_ours(cut=c) for c in (5, 10, 20)}        # every member hit is over S/N 20
        self.assertEqual(len(at[20]), len(self.cands))
        for c in (5, 10):
            self.assertEqual(set(at[c]), set(at[20]))
            for f, r in at[20].items():
                self.assertEqual([(x["n"], x["result"], x["strength"]) for x in at[c][f]["checks"]],
                                 [(x["n"], x["result"], x["strength"]) for x in r["checks"]])
                self.assertEqual(at[c][f]["verdict"], r["verdict"])

    def test_a_cut_that_leaves_some_of_its_hits_out_gives_another_candidate(self):
        """At a cut above some of its looks' hits, a signal's candidate has fewer member hits, and is judged with
        those: what may differ is strong or weak."""
        at10, at30 = self.run_ours(cut=10), self.run_ours(cut=30)
        self.assertTrue(at30)
        for f, r in at30.items():
            self.assertIn(f, at10)
            self.assertEqual(e2e._unexplained(r["verdict"]), e2e._unexplained(at10[f]["verdict"]))

    def test_nothing_is_written(self):
        import store
        before = store.content(self.db)
        self.run_ours()
        self.assertEqual(store.content(self.db), before)

    def test_own_hits_found_in_the_store_by_identity(self):
        """The diagnostic's own hits: a candidate's member that the store holds is found, and left out of check 6."""
        import end_to_end_checks as ec
        caches = [{} for _ in range(6)]
        looks = e2e.evidence_looks(self.cad, self.searched, (0, 2, 4), caches)
        row = self.db.execute("SELECT f_start_mhz, drift_hz_s FROM hits WHERE file_id=?", (self.other[0],)).fetchone()
        hit = {"frequency_mhz": row["f_start_mhz"], "drift_hz_s": row["drift_hz_s"]}
        looks[0].hits.append(dict(looks[0].hits[0], **hit))
        mem = {0: len(looks[0].hits) - 1}
        there = ec.own_hit_ids(self.db, {0: self.other[0]}, looks, mem, (0, 2, 4))
        self.assertEqual(len(there), 1)
        self.assertEqual(ec.own_hit_ids(self.db, {0: self.files[0]}, looks, mem, (0, 2, 4)), set())


class Diagnostic(unittest.TestCase):
    """tools/end_to_end_checks.py's totals and their refusals, on made-up records."""

    @staticmethod
    def rec(b=7, **over):
        return dict({"target": "KIC8462852", "block": b, "class": "clean", "left": {"ours": {}, "turbo": {}},
                     "left_own_out": {"ours": {}, "turbo": {}}, "looks_complete": [True] * 6,
                     "same_as_record": {"signals": True, "left": True, "wrong_choice_candidates": True},
                     "own_hits_in_store": {"ours some": 2, "ours none": 1}, "verdicts_changed_own_out": {},
                     "twins": {"turbo planted 0": 3, "turbo planted 1": 4}, "matched_by_several": {"ours 5": 1},
                     "depends_on_order": {"ours 5": 1}, "high": [], "provenance": {}}, **over)

    def problems(self, rec, **kept):
        import end_to_end_checks as ec
        real, ec.records.code_problems = ec.records.code_problems, lambda pv, own=(): []
        try:
            return ec.record_problems(rec, "KIC8462852", 7, "clean", dict({"left": {"ours": {}, "turbo": {}}}, **kept))
        finally:
            ec.records.code_problems = real

    def test_what_is_refused(self):
        self.assertEqual(self.problems(self.rec()), [])
        self.assertTrue(self.problems(self.rec(b=8)))
        for k in ("signals", "left", "wrong_choice_candidates"):
            self.assertTrue(self.problems(self.rec(same_as_record=dict(self.rec()["same_as_record"], **{k: False}))))
        self.assertTrue(self.problems(self.rec(), left={"ours": {"5": 1}, "turbo": {}}))
        self.assertTrue(self.problems(self.rec(provenance={"code_changed_while_running": {"git_commit": "x"}})))

    def test_totals(self):
        import end_to_end_checks as ec
        high = [{"pipeline": "ours", "cut": c, "as_on": "(3, 4, 5)", "verdict": "unexplained, weak",
                 "event": {"frequency_mhz": 1600.0, "drift_hz_s": 0.1, "snr": 120.0},
                 "checks": [{"n": 7, "name": "look-alikes", "result": "r", "strength": "coincidence possible"},
                            {"n": 3, "name": "band", "result": "r", "strength": None}]} for c in ("30", "100", "50")]
        got = ec.session_totals([self.rec(), self.rec(9, looks_complete=[True] * 5 + [False], high=high,
                                                      left_own_out={"ours": {"5": 1}, "turbo": {}},
                                                      depends_on_order={})])
        self.assertEqual(got["incomplete_blocks"], [9])
        self.assertEqual(got["wrong_choice_candidates_with_own_hits_in_the_store"], {"ours": 4, "turbo": 0})
        self.assertEqual(got["member_hits_by_twins"], {"turbo planted 0": 6, "turbo planted 1": 8})
        self.assertEqual(got["blocks_with_left_changed_own_out"], [9])
        self.assertEqual((got["planted_depending_on_order"], got["order_blocks"]), ({"ours 5": 1}, [7]))
        (c,) = got["left_at_30_and_over"]                                    # one candidate, at its highest cut
        self.assertEqual((c["block"], c["highest_cut"], [x["check"] for x in c["cited"]]), (9, "100", [7]))


class Draws(unittest.TestCase):
    def test_the_second_draw_leaves_the_first_out(self):
        classes = {b: ("crowded" if b % 2 else "clean") for b in range(120)}
        one = e2e.draw(classes, {1, 2}, seed=e2e.DRAWS[1])
        two = e2e.draw(classes, {1, 2} | set(one), seed=e2e.DRAWS[2])
        self.assertFalse(set(one) & set(two))
        self.assertFalse({1, 2} & set(two))


if __name__ == "__main__":
    unittest.main()
