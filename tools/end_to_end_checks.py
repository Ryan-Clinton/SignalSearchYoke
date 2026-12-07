"""What the end-to-end comparison's counts depend on, measured (docs/end-to-end.md). Diagnostic only: it changes no
record and no reading.

    python tools/end_to_end_checks.py block BLOCK --target T [--draw N]   one block (N 2 unless given)
    python tools/end_to_end_checks.py run --draw N [--target T] [--from-end]   each block of a draw (resumes)
    python tools/end_to_end_checks.py totals --draw N     the draw's totals, from its records alone

Each block is run again by tools/end_to_end.py's own code, with bookkeeping added beside it:

- the block's record made again: every count the same as the one kept;
- each candidate's checks a second time with its own hits in the store left out (`own`, as a sweep's candidates have
  it), and the counts those give;
- whether every look of the block is complete, which the records' verdicts did not carry (it can only turn
  "unexplained, strong" into "unexplained, weak", both unexplained);
- how many hits of the common evidence were taken as each member hit's twin: none, one, or several;
- planted signals matched by more than one candidate, and those whose result depends on which is taken first;
- the wrong-choice candidates left unexplained at S/N 30 and over, with all their checks.

Each record also keeps the rerun's own counts (`rerun`: its signals, left counts and wrong-choice counts), so its
match with the kept record can be checked again from the two records alone; records made before 7 Dec 2026 hold only
the left counts and are read as before.

--protocol 2 runs the block as tools/end_to_end.py --protocol 2 does and compares it with that protocol's kept record
(drawN_protocol2/); its records go to checks/drawN_protocol2/ and must hold `rerun`.

Records: data/analysis/end_to_end/checks/drawN/TARGET_BLOCK.json; totals, checks/drawN_totals.json.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import end_to_end as e2e  # noqa: E402
import records  # noqa: E402
import yoke  # noqa: E402

HIGH = 30                    # wrong-choice candidates left at this cut and over are kept whole


class Verdict(str):
    """A verdict as the comparison reads it, with what it would be with the candidate's own hits left out."""
    own_out = None
    own_ids = 0
    checks = None
    event = None


own_hit_ids = e2e.own_hit_ids       # the store's hits that are the candidate's member hits (moved, unchanged)
RERUN = ("signals", "left", "wrong_choice_candidates")


VERDICTS = (Verdict, e2e.Verdict)    # the bookkept verdicts: protocol 1's made here, protocol 2's by e2e.Checker


class Checker(e2e.Checker):
    """e2e.Checker, each verdict made as it makes it and once more with the candidate's own hits left out."""
    files = None
    twins = None

    def _count_twins(self, pipeline, kind, cand_looks, members, evidence):
        for p, i in members.items():
            h = cand_looks[p].hits[i]
            k = sum(e2e.same_hit(x, h, evidence[p]) for x in evidence[p].hits)
            self.twins[f"{pipeline} {kind} {'several' if k > 1 else k}"] += 1

    def verdict(self, pipeline, kind, ons, cand_looks, members, evidence):
        import check
        import onoff
        own = tuple(sorted((p, round(cand_looks[p].hits[i]["frequency_mhz"], 9),
                            round(cand_looks[p].hits[i]["drift_hz_s"], 6)) for p, i in members.items()))
        key = (self.block, kind, pipeline, tuple(ons), e2e.EVIDENCE_CUT, own)
        if self.protocol != e2e.PROTOCOL:
            # protocol 2: the verdict is already made with the own hits left out; the bookkeeping is added to it
            new = key not in self.seen
            v = super().verdict(pipeline, kind, ons, cand_looks, members, evidence)
            if new:
                self._count_twins(pipeline, kind, cand_looks, members, evidence)
                v.own_out = str(v)
                v.checks = [{k: c[k] for k in ("n", "name", "result", "strength")} for c in v.result["checks"]
                            if c["n"] != 10]
                v.event = {k: v.measured[k] for k in ("frequency_mhz", "drift_hz_s", "snr", "off_snr_max",
                                                      "on_snr_min", "drift_spread_steps", "dot_max")}
            return v
        if key not in self.seen:
            self.calls += 1
            self._count_twins(pipeline, kind, cand_looks, members, evidence)
            looks, mem = e2e.on_evidence(evidence, cand_looks, members)
            event = onoff.measure_event(looks, mem)
            args = dict(on_positions=set(ons), hits=self.hits)
            full = check.vet_from_store(self.db, event, looks, self.session, self.target, own=(), **args)
            # planted candidates are not in the store; a wrong choice's are
            ids = own_hit_ids(self.db, self.files, looks, mem, ons) if kind == "plain" else set()
            v = Verdict(full["verdict"])
            v.own_ids = len(ids)
            v.own_out = (check.vet_from_store(self.db, event, looks, self.session, self.target, own=ids,
                                              **args)["verdict"] if ids else full["verdict"])
            v.checks = [{k: c[k] for k in ("n", "name", "result", "strength")} for c in full["checks"] if c["n"] != 10]
            v.event = {k: event[k] for k in ("frequency_mhz", "drift_hz_s", "snr", "off_snr_max", "on_snr_min",
                                             "drift_spread_steps", "dot_max")}
            self.seen[key] = v
        return self.seen[key]


def again(target, b, cls, ctx, urls, base, block_list, kept, say, protocol=e2e.PROTOCOL):
    """One block run by e2e.one_block with the bookkeeping: the diagnostic record."""
    import matched
    import store
    import turbo_checks as tc
    db, session, _, _ = ctx
    got = {}                                          # (pipeline, kind, ons, cut): (cad, [(event, verdict)])
    Checker.files = {r["cadence_position"]: r["file_id"] for r in store.cadence_rows(db, session)}
    Checker.twins = Counter()
    real = {k: getattr(e2e, k) for k in ("Checker", "_ours", "_turbo")}

    def keep(name, fn, at_cut, at_kind, at_ons):
        def wrapped(*a):
            out = fn(*a)
            got[(name, a[at_kind], tuple(a[at_ons]), str(a[at_cut]))] = (a[0], out)
            return out
        return wrapped
    e2e.Checker = Checker
    e2e._ours = keep("ours", real["_ours"], 3, 6, 2)
    e2e._turbo = keep("turbo", real["_turbo"], 4, 7, 3)
    try:
        rec = e2e.one_block(target, session, urls, base, b, cls, block_list, ctx, say=lambda *a, **k: None,
                            protocol=protocol)
    finally:
        for k, v in real.items():
            setattr(e2e, k, v)
    cuts = [str(c) for c in e2e.cuts()]
    rerun = {k: json.loads(json.dumps(rec[k])) for k in RERUN}
    same = {k: rerun[k] == kept[k] for k in RERUN}

    def left_of(v):
        return getattr(v, "own_out", None) or str(v)
    by = {p: {c: {} for c in cuts} for p in e2e.PIPELINES}
    for (p, kind, ons, c), (_, out) in got.items():
        if kind == "plain" and ons != matched.TRUE:
            by[p][c][str(ons)] = out
    left_own_out = {p: {c: len(matched.shared_hits({o: [k for k, v in out if e2e._unexplained(left_of(v))]
                                                    for o, out in by[p][c].items()})) for c in cuts} for p in by}
    changed, reasons, own_found = Counter(), Counter(), Counter()
    for p in by:
        seen = {id(v): v for c in cuts for out in by[p][c].values() for _, v in out if isinstance(v, VERDICTS)}
        for v in seen.values():
            own_found[f"{p} {'some' if v.own_ids else 'none'}"] += 1
            if v.own_out != str(v):
                changed[f"{p}: {str(v)} -> {v.own_out}"] += 1
            if e2e._unexplained(v):
                reasons[f"{p}: {str(v)}"] += 1
    high = []
    for p in by:
        for c in cuts:
            if float(c) < HIGH:
                continue
            for ons, out in by[p][c].items():
                high += [{"pipeline": p, "cut": c, "as_on": ons, "members": k["members"], "verdict": str(v),
                          "own_out": v.own_out, "own_ids": v.own_ids, "event": v.event, "checks": v.checks}
                         for k, v in out if isinstance(v, VERDICTS) and e2e._unexplained(v)]
    # planted signals: every candidate that matches, not the first only
    ts = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))["tones"]
    test, strict = matched.RECOVERY[3][2], matched.RECOVERY[1][2]
    several, order = Counter(), Counter()
    for c in cuts:
        for p in e2e.PIPELINES:
            cad, out = got[(p, "planted", matched.TRUE, c)]
            for t, sig in zip(ts, rec["signals"]):
                if not sig["at"][c][p]["found"]:
                    continue
                t_f, t_ft = tc._t_f(cad, t)
                fits = ([v for k, v in out if test(*matched._event_fit(t_f, t["drift"], k, True))] if p == "ours"
                        else [v for k, v in out if strict(*matched._event_fit(t_ft, t["drift"], k))])
                several[f"{p} {c}"] += len(fits) > 1
                if len({e2e._unexplained(v) for v in fits}) > 1:
                    order[f"{p} {c}"] += 1
    mrec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
    out = {"target": target, "block": b, "class": cls, "same_as_record": same, "rerun": rerun,
           "looks_complete": mrec["complete"],
           "left": rec["left"], "left_own_out": left_own_out, "own_hits_in_store": dict(own_found),
           "verdicts_changed_own_out": dict(changed), "unexplained_wrong_choice": dict(reasons),
           "twins": dict(Checker.twins), "matched_by_several": {k: v for k, v in several.items() if v},
           "depends_on_order": dict(order), "high": high, "kind": "measured"}
    if protocol != e2e.PROTOCOL:
        out["protocol"] = protocol
    say(f"{target} {b} {cls}: same {same}; own out changes {dict(changed)}; left at 100 {rec['left']['ours']['100']} -> "
        f"{left_own_out['ours']['100']}; depends on order {dict(order)}; twins {dict(Checker.twins)}", flush=True)
    return out


def _setup(target):
    import os
    import seti
    if target in e2e.DC_BY_CHUNK:
        os.environ["SSY_DC_BY_CHUNK"] = "1"
    session, urls, base, _ = e2e._session(target)
    db, tgt, hits = e2e._ctx(target, session)
    return (db, session, tgt, hits), urls, base, seti.blocks(seti.reading.prepare(urls[:1])[0])


def folder(n_draw, protocol=e2e.PROTOCOL):
    return e2e.OUT / "checks" / e2e.folder(n_draw, protocol).name


def do(target, todo, n_draw, say=print, protocol=e2e.PROTOCOL):
    folder_ = folder(n_draw, protocol)
    ctx, urls, base, block_list = _setup(target)
    try:
        for b, cls in todo:
            out = folder_ / f"{target}_{b:03d}.json"
            with records.claim(out) as mine:
                if not mine or out.exists():
                    continue
                kept = json.loads((e2e.folder(n_draw, protocol) / f"{target}_{b:03d}.json").read_text(encoding="utf-8"))
                yoke.write(out, again(target, b, cls, ctx, urls, base, block_list, kept, say, protocol=protocol),
                           indent=None, stamp=True)
    finally:
        ctx[0].close()


def record_problems(rec, target, b, cls, kept, protocol=e2e.PROTOCOL):
    """Why a diagnostic record is not a whole one of this block, made by committed code, that reproduced the block's
    kept record: [] when it is. A record that keeps the rerun's own counts (`rerun`) is checked against the kept
    record by them, not only by what it says; under protocol 2 it must keep them."""
    name = f"{target} block {b}"
    pv = rec.get("provenance") or {}
    out = []
    if (rec.get("target"), rec.get("block"), rec.get("class")) != (target, b, cls):
        out.append(f"{name}: the record is of another block")
    same = rec.get("same_as_record") or {}
    if set(same) != {"signals", "left", "wrong_choice_candidates"} or not all(same.values()):
        out.append(f"{name}: the block's kept record was not reproduced")
    if rec.get("left") != kept["left"]:
        out.append(f"{name}: its left counts are not the kept record's")
    if rec.get("protocol", e2e.PROTOCOL) != protocol:
        out.append(f"{name}: made under protocol {rec.get('protocol', e2e.PROTOCOL)}, not {protocol}")
    rerun = rec.get("rerun")
    if rerun is None and protocol != e2e.PROTOCOL:
        out.append(f"{name}: the rerun's own counts are not kept")
    elif rerun is not None and (set(rerun) != set(RERUN) or any(rerun[k] != kept.get(k) for k in RERUN)):
        out.append(f"{name}: the rerun's own counts are not the kept record's")
    if pv.get("code_changed_while_running"):
        out.append(f"{name}: the code changed while it ran")
    return out + [f"{name}: {x}" for x in records.code_problems(pv, own=e2e.OWN)]


def session_totals(recs):
    """One session's totals from its blocks' diagnostic records."""
    def add(key):
        c = Counter()
        for r in recs:
            c.update(r[key])
        return dict(sorted(c.items()))
    cand = {}
    for r in recs:                                    # one row a candidate, at the highest cut that keeps it
        for h in r["high"]:
            k = (r["block"], h["pipeline"], str(h["as_on"]), round(h["event"]["frequency_mhz"], 6))
            if k not in cand or float(h["cut"]) > float(cand[k]["highest_cut"]):
                cand[k] = {"block": r["block"], "pipeline": h["pipeline"], "as_on": h["as_on"],
                           "highest_cut": h["cut"], "frequency_mhz": h["event"]["frequency_mhz"],
                           "drift_hz_s": h["event"]["drift_hz_s"], "snr": h["event"]["snr"], "verdict": h["verdict"],
                           "cited": [{"check": c["n"], "name": c["name"], "result": c["result"], "strength": c["strength"]}
                                     for c in h["checks"] if c["strength"]]}
    return {"blocks": len(recs),
            "incomplete_blocks": [r["block"] for r in recs if not all(r["looks_complete"])],
            "wrong_choice_candidates_with_own_hits_in_the_store": {
                p: sum(r["own_hits_in_store"].get(f"{p} some", 0) for r in recs) for p in e2e.PIPELINES},
            "verdicts_changed_own_out": add("verdicts_changed_own_out"),
            "blocks_with_left_changed_own_out": [r["block"] for r in recs if r["left_own_out"] != r["left"]],
            "member_hits_by_twins": add("twins"),
            "planted_matched_by_several": add("matched_by_several"),
            "planted_depending_on_order": add("depends_on_order"),
            "order_blocks": [r["block"] for r in recs if r["depends_on_order"]],
            "left_at_30_and_over": [cand[k] for k in sorted(cand)]}


def totals(n_draw, say=print, protocol=e2e.PROTOCOL):
    """The draw's totals, from its block records alone; refused unless every one is whole."""
    recs, bad = {}, []
    for target in e2e.SESSIONS:
        recs[target] = []
        for b, cls in e2e.chosen_for(target, n_draw)[0].items():
            p = folder(n_draw, protocol) / f"{target}_{b:03d}.json"
            if not p.exists():
                bad.append(f"{target} block {b}: not done")
                continue
            kept = json.loads((e2e.folder(n_draw, protocol) / f"{target}_{b:03d}.json").read_text(encoding="utf-8"))
            rec = json.loads(p.read_text(encoding="utf-8"))
            bad += record_problems(rec, target, b, cls, kept, protocol=protocol)
            recs[target].append(rec)
    if bad:
        raise yoke.Refusal("INVALID_REQUEST", "; ".join(bad))
    out = {"draw": n_draw, "block_commits": sorted({r["provenance"]["git_commit"] for v in recs.values() for r in v}),
           "sessions": {t: session_totals(v) for t, v in recs.items()}, "kind": "measured"}
    if protocol != e2e.PROTOCOL:
        out["protocol"] = protocol
    yoke.write(e2e.OUT / "checks" / f"{folder(n_draw, protocol).name}_totals.json", out, indent=1, stamp=True)
    for t, s in out["sessions"].items():
        say(f"{t}: {json.dumps(s)}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("block", "run", "totals"))
    ap.add_argument("block", nargs="?", type=int)
    ap.add_argument("--target", choices=e2e.SESSIONS)
    ap.add_argument("--draw", type=int, choices=sorted(e2e.DRAWS), default=2)
    ap.add_argument("--from-end", action="store_true")
    ap.add_argument("--protocol", type=int, choices=e2e.PROTOCOLS, default=e2e.PROTOCOL)
    a = ap.parse_args(argv)
    if a.what == "totals":
        totals(a.draw, protocol=a.protocol)
        return
    for target in ((a.target,) if a.target else e2e.SESSIONS):
        chosen = e2e.chosen_for(target, a.draw)[0]
        todo = list(chosen.items())[::-1 if a.from_end else 1]
        if a.what == "block":
            if not a.target or a.block not in chosen:
                ap.error("block needs --target and a block of the draw")
            todo = [(a.block, chosen[a.block])]
        do(target, todo, a.draw, protocol=a.protocol)


if __name__ == "__main__":
    main()
