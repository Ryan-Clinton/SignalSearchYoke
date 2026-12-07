"""tools/end_to_end.py --protocol 2 and tools/end_to_end_checks.py's kept rerun counts (docs/end-to-end.md, "For a
later comparison"), on synthetic cadences and made-up records; protocol 1, the default, unchanged beside them.
Nothing here reads the archive."""
import synth  # noqa: F401  (first: the tests' own data folder)

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))

import end_to_end as e2e  # noqa: E402
import end_to_end_checks as ec  # noqa: E402
from test_end_to_end import _planted, block, CUTS  # noqa: E402

ONS = (0, 2, 4)


def _fake_vet(calls):
    import vetting

    def vet(db, e, looks, session, target, own=(), on_positions=None, hits=None):
        calls.append({"event": e, "looks": looks, "own": own})
        return vetting.vet(e, looks, None, (), [])
    return vet


class Synthetic(unittest.TestCase):
    """The checks replaced by vetting.vet on the cadence alone (no store), to see what reaches them."""

    @classmethod
    def setUpClass(cls):
        import check
        import matched
        cls.cad, cls.searched = _planted([(3000.0 + 2500 * i, -0.4, 60) for i in range(5)])
        cls.calls = []
        cls._real = check.vet_from_store
        check.vet_from_store = _fake_vet(cls.calls)
        caches = [{} for _ in range(6)]
        cls.looks, events, _ = matched.our_events(cls.cad, cls.searched, ONS, 10, caches)
        cls.events = [e for e in events if e["label"] == "candidate"]

    @classmethod
    def tearDownClass(cls):
        import check
        check.vet_from_store = cls._real

    def evidence(self, searched=None, complete=False):
        return e2e.evidence_looks(self.cad, searched or self.searched, ONS, [{} for _ in range(6)], complete=complete)

    def members(self, e):
        return {p: i for p, i in enumerate(e["matches"]) if i is not None and self.looks[p].on}

    # --- point 2: each look's completeness reaches check 1
    def test_completeness_reaches_check_1_only_under_protocol_2(self):
        import vetting
        cut_short = [(h, f, j != 3) for j, (h, f, _) in enumerate(self.searched)]      # look 3's search cut short
        e = self.events[0]
        for complete, want in ((False, True), (True, False)):
            ev = self.evidence(cut_short, complete=complete)
            looks, mem = e2e.on_evidence(ev, self.looks, self.members(e))
            import onoff
            c1 = vetting.vet(onoff.measure_event(looks, mem), looks, None, (), [])["checks"][0]
            self.assertEqual(c1["evidence"]["every_look_complete"], want)
            self.assertEqual(c1["result"], "sound" if want else "not sound")
        self.assertFalse(any(hasattr(lk, "complete") for lk in self.evidence(cut_short)))    # protocol 1: none carried
        ev = self.evidence(complete=True)
        self.assertTrue(all(lk.complete is True for lk in ev))

    def test_completeness_through_the_checker(self):
        cut_short = [(h, f, j != 1) for j, (h, f, _) in enumerate(self.searched)]
        for protocol, want in ((e2e.PROTOCOL, True), (e2e.LATER, False)):
            self.calls.clear()
            ch = e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=1, protocol=protocol)
            ev = self.evidence(cut_short, complete=protocol == e2e.LATER)
            ch.verdict("ours", "planted", ONS, self.looks, self.members(self.events[0]), ev)
            states = [getattr(lk, "complete", True) for lk in self.calls[-1]["looks"]]
            self.assertEqual(all(states), want)

    # --- point 1: turboSETI's hits without a twin
    def test_a_twinless_member_is_judged_again_without_it(self):
        e = self.events[0]
        mem = self.members(e)
        p0 = min(mem)
        # the same candidate as another pipeline writes it, its first member far from any of this search's hits
        cand = [type("L", (), {"hits": list(lk.hits)})() for lk in self.looks]
        far = dict(cand[p0].hits[mem[p0]], frequency_mhz=cand[p0].hits[mem[p0]]["frequency_mhz"] + 0.01)
        cand[p0].hits.append(far)
        tmem = dict(mem)
        tmem[p0] = len(cand[p0].hits) - 1
        ev = self.evidence()
        self.assertEqual(e2e.twinless(ev, cand, tmem), [p0])
        self.assertEqual(e2e.twinless(ev, self.looks, mem), [])
        self.calls.clear()
        ch = e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=1, protocol=e2e.LATER)
        v = ch.verdict("turbo", "planted", ONS, cand, tmem, ev)
        self.assertIsInstance(v, e2e.Verdict)
        self.assertEqual((v.n_twinless, len(self.calls)), (1, 2))                    # judged twice
        self.assertEqual(len(self.calls[1]["looks"][p0].hits), len(ev[p0].hits))   # nothing added to that look
        # this search's own candidate: judged once, the verdict the same without anything to leave out
        self.calls.clear()
        w = ch.verdict("ours", "planted", ONS, self.looks, mem, ev)
        self.assertEqual((w.n_twinless, w.without_twinless, len(self.calls)), (0, str(w), 1))
        got = e2e._twinless_counts(ch)
        self.assertEqual((got["candidates"]["planted"], got["with_twinless"]["planted"]), (1, 1))

    def test_no_member_with_a_twin(self):
        e = self.events[0]
        mem = self.members(e)
        cand = [type("L", (), {"hits": list(lk.hits)})() for lk in self.looks]
        tmem = {}
        for p, i in mem.items():
            cand[p].hits.append(dict(cand[p].hits[i], frequency_mhz=cand[p].hits[i]["frequency_mhz"] + 0.01))
            tmem[p] = len(cand[p].hits) - 1
        ch = e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=1, protocol=e2e.LATER)
        v = ch.verdict("turbo", "planted", ONS, cand, tmem, self.evidence())
        self.assertEqual(v.without_twinless, e2e.NO_TWIN_AT_ALL)
        self.assertFalse(e2e._unexplained(e2e._no_twin(v)))
        self.assertEqual(e2e._twinless_counts(ch)["no_twin_at_all"], {"planted": 1, "plain": 0})

    def test_protocol_1_judges_once_with_nothing_left_out(self):
        self.calls.clear()
        ch = e2e.Checker(None, "S", {"name": "SYNTH"}, [], block=1)
        v = ch.verdict("turbo", "plain", ONS, self.looks, self.members(self.events[0]), self.evidence())
        self.assertNotIsInstance(v, e2e.Verdict)
        self.assertEqual((len(self.calls), self.calls[0]["own"]), (1, ()))


class Store(unittest.TestCase):
    """Point 3 on a real store: the candidate's own hits reach the checks as `own` under protocol 2 only."""

    @classmethod
    def setUpClass(cls):
        from test_end_to_end import DatabaseBacked
        DatabaseBacked.setUpClass()
        cls.d = DatabaseBacked

    @classmethod
    def tearDownClass(cls):
        cls.d.tearDownClass()

    def test_own_hits_left_out_under_protocol_2(self):
        import check
        import matched
        d = self.d
        caches = [{} for _ in range(6)]
        looks, events, _ = matched.our_events(d.cad, d.searched, ONS, 10, caches)
        evidence = e2e.evidence_looks(d.cad, d.searched, ONS, caches, complete=True)
        e = d.cands[0]
        mem = {p: i for p, i in enumerate(e["matches"]) if i is not None and looks[p].on}
        # its member in look 0 written as the other session's store holds it there
        row = d.db.execute("SELECT f_start_mhz, drift_hz_s FROM hits WHERE file_id=?", (d.other[0],)).fetchone()
        looks[0].hits.append(dict(looks[0].hits[mem[0]], frequency_mhz=row["f_start_mhz"],
                                  drift_hz_s=row["drift_hz_s"]))
        mem[0] = len(looks[0].hits) - 1
        tgt = check.target_of(d.db, d.OTHER)
        real, seen = check.vet_from_store, []

        def watched(*a, **k):
            seen.append(k.get("own"))
            return real(*a, **k)
        check.vet_from_store = watched
        try:
            for protocol in (e2e.PROTOCOL, e2e.LATER):
                for kind in ("plain", "planted"):
                    ch = e2e.Checker(d.db, d.OTHER, tgt, check.session_hits(d.db, d.OTHER), block=1,
                                     protocol=protocol)
                    ch.verdict("ours", kind, ONS, looks, mem, evidence)
        finally:
            check.vet_from_store = real
        ids = {r["hit_id"] for r in d.db.execute("SELECT hit_id FROM hits WHERE file_id=?", (d.other[0],))}
        self.assertEqual(seen[:2], [(), ()])                                          # protocol 1: nothing left out
        self.assertEqual(seen[2], ids)                                                # a wrong choice's own hit
        self.assertEqual(seen[3], set())                                              # a planted cadence: none

    def test_the_diagnostic_checker_keeps_its_files_under_protocol_1(self):
        """end_to_end_checks.Checker sets its files on the class; the base must not hide them."""
        import matched
        import store
        d = self.d
        caches = [{} for _ in range(6)]
        looks, _, _ = matched.our_events(d.cad, d.searched, ONS, 10, caches)
        evidence = e2e.evidence_looks(d.cad, d.searched, ONS, caches)
        e = d.cands[0]
        mem = {p: i for p, i in enumerate(e["matches"]) if i is not None and looks[p].on}
        ec.Checker.files = {r["cadence_position"]: r["file_id"] for r in store.cadence_rows(d.db, d.SESSION)}
        ec.Checker.twins = ec.Counter()
        try:
            ch = ec.Checker(d.db, d.SESSION, d.target, d.hits, block=1)
            v = ch.verdict("ours", "plain", ONS, looks, mem, evidence)
        finally:
            ec.Checker.files = ec.Checker.twins = None
        self.assertIsInstance(v, ec.Verdict)
        self.assertTrue(str(v).startswith(("unexplained", "likely", "not")))            # judged, files found
        self.assertIsNotNone(v.own_out)

class ClosestFit(unittest.TestCase):
    """Point 4: a planted signal's candidate by a rule that does not depend on the candidates' order."""

    T_F, D = {0: 1400.0, 2: 1400.001, 4: 1400.002}, 0.2

    def cand(self, off_hz, d_off=0.0):
        return {"members": [[j, None, f + off_hz / 1e6, self.D + d_off] for j, f in self.T_F.items()]}

    def test_the_closest_whatever_the_order(self):
        import itertools
        import matched
        strict = matched.RECOVERY[1][2]
        cands = [(self.cand(4.0), "likely interference"), (self.cand(0.5), "unexplained, weak"),
                 (self.cand(30.0), "unexplained, strong")]                            # the last does not fit
        for perm in itertools.permutations(cands):
            self.assertEqual(e2e.closest_fit(self.T_F, self.D, list(perm), strict), "unexplained, weak")
        first = next(v for k, v in cands if strict(*matched._event_fit(self.T_F, self.D, k)))
        self.assertEqual(first, "likely interference")                              # protocol 1 takes the first
        self.assertIsNone(e2e.closest_fit(self.T_F, self.D, cands[2:], strict))

    def test_a_tie_does_not_depend_on_the_order(self):
        import matched
        strict = matched.RECOVERY[1][2]
        a, b = (self.cand(2.0), "unexplained, weak"), (self.cand(-2.0), "likely interference")
        self.assertEqual(e2e.closest_fit(self.T_F, self.D, [a, b], strict),
                         e2e.closest_fit(self.T_F, self.D, [b, a], strict))

    def test_tracks_count_for_this_search(self):
        import matched
        test = matched.RECOVERY[3][2]
        near = {"members": [[0, 1, 1400.0, self.D]], "tracks": [[2, 1400.001, self.D], [4, 1400.002, self.D]]}
        far = {"members": [[0, 1, 1400.0, self.D]], "tracks": [[2, 1400.001 + 5e-6, self.D], [4, 1400.002, self.D]]}
        self.assertEqual(e2e.closest_fit(self.T_F, self.D, [(far, "far"), (near, "near")], test, tracks=True), "near")


def later_block(b=7):
    rec = block(b)
    z = {"planted": 0, "plain": 0}
    rec.update(protocol=e2e.LATER, evidence=e2e.EVIDENCE_LATER,
               turbo_without_twinless={"kept": {c: 9 for c in CUTS}, "left": {c: 1 for c in CUTS}, "candidates": z,
                                       "with_twinless": z, "verdict_changed": z, "unexplained_changed": z,
                                       "no_twin_at_all": z})
    return rec


class Records(unittest.TestCase):
    def problems(self, rec, protocol=e2e.PROTOCOL):
        want = {"tones": [{k: s[k] for k in ("x0", "drift", "s_in", "bin")} for s in rec["signals"]]}
        return e2e.record_problems(rec, "KIC8462852", 7, "clean", want, code=lambda pv, own=(): [], protocol=protocol)

    def test_each_protocol_takes_only_its_own_records(self):
        self.assertEqual(self.problems(block(7)), [])                                 # protocol 1 as before
        self.assertTrue(self.problems(block(7), e2e.LATER))
        self.assertEqual(self.problems(later_block(), e2e.LATER), [])
        self.assertTrue(self.problems(later_block()))
        rec = later_block()
        del rec["turbo_without_twinless"]["left"][CUTS[1]]
        self.assertTrue(self.problems(rec, e2e.LATER))
        with self.assertRaises(e2e.yoke.Refusal):
            e2e.evidence_of(3)

    def test_folders_apart(self):
        self.assertEqual(e2e.folder(2), e2e.OUT / "draw2")
        self.assertEqual(e2e.folder(2, e2e.LATER), e2e.OUT / "draw2_protocol2")
        self.assertEqual(ec.folder(2), e2e.OUT / "checks" / "draw2")

    def test_twinless_tables(self):
        got = e2e.twinless_tables([later_block(b) for b in range(4)])
        self.assertEqual(got["kept_without_twinless"][CUTS[0]], 36)
        self.assertEqual(got["left_without_twinless"][CUTS[0]], 4)
        self.assertEqual(got["kept"][CUTS[0]], 4 * 10)


class Rerun(unittest.TestCase):
    """Point 5: the diagnostic record keeps the rerun's own counts, and is checked by them."""

    def problems(self, rec, kept, protocol=e2e.PROTOCOL):
        real, ec.records.code_problems = ec.records.code_problems, lambda pv, own=(): []
        try:
            return ec.record_problems(rec, "KIC8462852", 7, "clean", kept, protocol=protocol)
        finally:
            ec.records.code_problems = real

    def rec(self, kept, **over):
        from test_end_to_end import Diagnostic
        import copy
        return Diagnostic.rec(left=kept["left"], rerun=copy.deepcopy({k: kept[k] for k in ec.RERUN}), **over)

    def test_the_rerun_counts_are_compared_again(self):
        kept = block(7)
        self.assertEqual(self.problems(self.rec(kept), kept), [])
        bad = self.rec(kept)
        bad["rerun"]["signals"][0]["at"][CUTS[0]]["ours"]["kept"] = False             # says it matched; it did not
        self.assertTrue(self.problems(bad, kept))
        bad = self.rec(kept)
        bad["rerun"]["wrong_choice_candidates"]["turbo"][CUTS[0]] = 99
        self.assertTrue(self.problems(bad, kept))

    def test_old_records_without_them_read_as_before_but_not_under_protocol_2(self):
        kept = block(7)
        old = self.rec(kept)
        del old["rerun"]
        self.assertEqual(self.problems(old, kept), [])
        later = later_block()
        self.assertTrue(self.problems(dict(old, protocol=e2e.LATER), later, e2e.LATER))
        self.assertEqual(self.problems(self.rec(later, protocol=e2e.LATER), later, e2e.LATER), [])
        self.assertTrue(self.problems(self.rec(later, protocol=e2e.LATER), later))   # another protocol's


if __name__ == "__main__":
    unittest.main()
