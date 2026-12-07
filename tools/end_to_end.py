"""Both pipelines through the same checks (docs/end-to-end.md, fixed before any block ran; changes logged there).

    python tools/end_to_end.py choose --draw N      a draw: 8 crowded and 8 clean blocks of each session
    python tools/end_to_end.py run --draw N [--from-end] [--target T]   each block of it (resumes; lanes claim)
    python tools/end_to_end.py trial BLOCK [--target T]   one block outside both draws, to show it runs
    python tools/end_to_end.py tables --draw N      the matched cuts, the paired difference and its reading

Draw 1 (seed 20261127) was run first on 27 Nov 2026 with faults in this tool, found after its result was seen; it is
now the draw the fix was developed on. Draw 2 (seed 20261130) leaves out draw 1 and turbo_checks' 16 and is the
confirmatory test.

For each block: the matched record's own signals planted again; this search and turboSETI 2.3.2 run whole (as
tools/turbo_checks.py runs them, "ours" and "turbo"); every candidate of both, the planted block's (the true ON
looks) and the unplanted block's under the 19 wrong choices, measured (onoff.measure_event) and put through the
checks in force (vetting.VERSION, version 6) with the session's store behind them, on one common evidence: this
search's hits at the search's cut, as the store holds them, with the candidate's own hits in place of their twins
(EVIDENCE). At each cut of turbo_checks.CUTS a record holds, for each pipeline: each planted signal found in all
three ON looks and whether its candidate was kept (left unexplained), and how many distinct wrong-choice
candidates the checks left unexplained.

Records: data/analysis/end_to_end/drawN/ (choice.json, TARGET_BLOCK.json, tables.json); the first run of draw 1 in
data/analysis/end_to_end/first_run/ with its SHA256SUMS.txt.

--protocol 2 (docs/end-to-end.md, "For a later comparison"; 1, the protocol draws 1 and 2 were run and read by, is the
default and unchanged): each look's completeness carried into the common evidence (check 1); a candidate's own hits
in the store left out of check 6 (`own`, as a sweep's candidates have it: wrong choices; a planted cadence's hits are
not in the store); a planted signal matched to the closest fitting candidate, whatever the candidates' order
(closest_fit); and each turboSETI candidate with member hits that have no twin in the evidence judged again without
them, its kept and left counts so recorded beside the others (turbo_without_twinless). Its records go to
drawN_protocol2/ and trial_protocol2/, and carry "protocol": 2, and each pipeline's computing time on the block apart
("seconds": its search, for turboSETI the files written for it and tools/turbo_diag.py's whole run; its candidates
made and checked; of that, the checks), for tools/parkes_comparison.py.
"""
import argparse
import json
import os
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import records  # noqa: E402
import yoke  # noqa: E402

SEED = 20261127
DRAWS = {1: 20261127, 2: 20261130}  # 1: run first on 27 Nov, now used to develop the fix; 2: the confirmatory draw
BOOT = 4000
PER_CLASS = 8
SESSIONS = ("KIC8462852", "HIP17147")
DC_BY_CHUNK = {"HIP17147"}          # its matched records were read under the earlier DC rule; read again the same way
PIPELINES = ("ours", "turbo")
OUT = yoke.DATA / "analysis" / "end_to_end"
OWN = ("tools/end_to_end.py", "tools/turbo_checks.py", "tools/turbo_diag.py")
PROTOCOL = 1                        # the default: the protocol of 27 Nov as changed on 30 Nov, which draws 1 and 2 ran by
LATER = 2                           # the five points of "For a later comparison" (docs/end-to-end.md)
PROTOCOLS = (PROTOCOL, LATER)
READINGS = {"ours": "this search's lead survives the same checks", "turbo": "turboSETI keeps more",
            "neither": "not shown either way"}


def cuts():
    import turbo_checks
    return turbo_checks.CUTS


def _session(target):
    import matched
    import store
    db = store.connect_readonly()
    try:
        session, urls = store.cadence_files(db, target)
    finally:
        db.close()
    base = matched.folder(target, session)
    meta = json.loads((base / "blocks.json").read_text(encoding="utf-8"))
    return session, urls, base, {int(b): c for b, c in meta["chosen"].items()}


def draw(classes, excluded, seed=SEED, n=0, per_class=PER_CLASS):
    """per_class crowded and clean blocks of one session's matched run ({block: class}), by seed from the classes
    alone, leaving out `excluded`."""
    rng = np.random.default_rng([seed, n])
    out = {}
    for cls in ("crowded", "clean"):
        pool = sorted(b for b, c in classes.items() if c == cls and b not in excluded)
        if len(pool) < per_class:
            raise yoke.Refusal("INVALID_REQUEST", f"too few {cls} blocks left to draw")
        out |= {int(b): cls for b in rng.choice(pool, per_class, replace=False)}
    return dict(sorted(out.items()))


def folder(n_draw, protocol=PROTOCOL):
    return OUT / (f"draw{n_draw}" if protocol == PROTOCOL else f"draw{n_draw}_protocol{protocol}")


def chosen_for(target, n_draw=1):
    """The protocol's draw for one session, made again from the matched run's classes (not taken from choice.json),
    and the blocks it leaves out: turbo_checks' 16 (seed 12), and for draw 2 draw 1's blocks too."""
    import turbo_checks
    _, _, _, classes = _session(target)
    excluded = set(turbo_checks._picks(target)[4])
    for k in range(1, n_draw):
        excluded |= set(draw(classes, excluded, seed=DRAWS[k], n=SESSIONS.index(target)))
    return draw(classes, excluded, seed=DRAWS[n_draw], n=SESSIONS.index(target)), sorted(excluded)


def choose(n_draw, say=print):
    path = folder(n_draw) / "choice.json"
    if path.exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{path} exists: the blocks are chosen once")
    out = {}
    for target in SESSIONS:
        chosen, excluded = chosen_for(target, n_draw)
        out[target] = {"session": _session(target)[0], "blocks": {str(k): v for k, v in chosen.items()},
                       "left_out": excluded}
        say(f"{target}: {chosen}")
    yoke.write(path, {"draw": n_draw, "seed": DRAWS[n_draw], "per_class": PER_CLASS, "sessions": out, "kind": "measured"}, indent=1, stamp=True)


# ----------------------------------------------------------------------------- one block

def _versions_now():
    import seti
    import vetting
    return {"search": seti.SEARCH_VERSION, "checks": vetting.VERSION}


def _unexplained(verdict):
    return str(verdict).startswith("unexplained")


EVIDENCE_CUT = 10.0                 # searching.SNR_MIN: the store's hits at the search's cut, shadow below it
EVIDENCE = ("this search's hits at the search's cut (S/N 10, shadow below), as the store holds them, for every "
            "candidate of both pipelines at every cut; a candidate's own hits in place of their twins by look, "
            "frequency and drift; one verdict cache a block")
EVIDENCE_LATER = EVIDENCE + ("; each look's completeness carried; a candidate's own hits in the store left out of its "
                             "checks (wrong choices); a planted signal matched to the closest fitting candidate")


def evidence_of(protocol):
    """The evidence a record of `protocol` names."""
    if protocol not in PROTOCOLS:
        raise yoke.Refusal("INVALID_REQUEST", f"no protocol {protocol}")
    return EVIDENCE if protocol == PROTOCOL else EVIDENCE_LATER


def _looks(cad, per_look, ons, cut, caches):
    """Hits ([(hits, flat, complete)] a look) in CachedLooks, with `ons` as the ON looks and hits under the cut made
    shadow, as matched.our_events orders them: (looks, look index of each position)."""
    import matched
    offs = [j for j in range(6) if j not in ons]
    order = [x for pair in zip(ons, offs) for x in pair]
    looks = []
    for pos, j in enumerate(order):
        s = cad[j]["s"]
        hits = [dict(h, shadow=h["snr"] < cut) for h in per_look[j][0]]
        looks.append(matched.CachedLook(hits, s["tstart"], s["fch1"], s["foff"], s["tsamp"], per_look[j][1], pos,
                                        cache=caches[j]))
    return looks, order


def _turbo_looks(cad, th, ons, cut, caches):
    """turboSETI's hits (as this search writes its own: turbo_checks._turbo_hits_as_ours), as _looks."""
    return _looks(cad, th, ons, cut, caches)


def turbo_members(ev, looks, order, cad):
    """A turboSETI event's member hits ({position: index into that look's hits}): each member row [look, None,
    MHz at its first spectrum's middle, Hz/s] is the hit written at MHz less half a spectrum's drift. None if a
    member is not among the hits."""
    out = {}
    for j, _, f, d in ev["members"]:
        pos = order.index(j)
        start = f - d * cad[j]["s"]["tsamp"] / 2 / 1e6
        best = min(((abs(h["frequency_mhz"] - start), i) for i, h in enumerate(looks[pos].hits)
                    if abs(h["drift_hz_s"] - d) < 1e-6), default=None)
        if best is None or best[0] > 1e-9:
            return None
        out[pos] = best[1]
    return out


def evidence_looks(cad, searched, ons, caches, complete=False):
    """The cadence evidence every candidate is measured and checked against, whichever pipeline found it and at
    whatever cut: this search's hits at the search's own cut, shadow below it, as the store holds them and as the
    session's occupancy (check 7's measured chance) counts them.

    With `complete` (protocol 2) each look carries whether its search ran whole (searched[j][2]), which check 1
    reads. Without it (protocol 1) the looks carry none, and check 1 takes every look as complete."""
    import searching
    assert EVIDENCE_CUT == searching.SNR_MIN
    looks, order = _looks(cad, searched, ons, EVIDENCE_CUT, caches)
    if complete:
        for lk, j in zip(looks, order):
            lk.complete = None if searched[j][2] is None else bool(searched[j][2])
    return looks


def same_hit(a, b, lk):
    """Two hits of one look are the same physical hit: within a channel and a half in frequency and one drift
    step in drift (two pipelines write one hit a little differently)."""
    return (abs(a["frequency_mhz"] - b["frequency_mhz"]) * 1e6 <= 1.5 * lk.width_hz
            and abs(a["drift_hz_s"] - b["drift_hz_s"]) <= lk.step)


def on_evidence(evidence, cand_looks, members):
    """A candidate's looks for measuring and checking: the common evidence, with the candidate's own member hits
    (as its pipeline wrote them) in place of their twins, found by identity, not by index into another hit list.
    So its own hits are left out of the evidence and every other hit is the same for both pipelines.
    Returns (looks, members as {position: index into those looks' hits})."""
    import copy
    out, mem = [], {}
    for pos, lk in enumerate(evidence):
        if pos not in members:
            out.append(lk)
            continue
        h = cand_looks[pos].hits[members[pos]]
        hits = [x for x in lk.hits if not same_hit(x, h, lk)]
        hits.append(dict(h, shadow=False))
        c = copy.copy(lk)
        c.hits = hits
        out.append(c)
        mem[pos] = len(hits) - 1
    return out, mem


def own_hit_ids(db, files, looks, mem, ons):
    """The store's hits that are the candidate's member hits, by look, frequency and drift (same_hit); `files`
    {cadence position: file_id}."""
    offs = [j for j in range(6) if j not in ons]
    order = [x for pair in zip(ons, offs) for x in pair]
    out = set()
    for pos, i in mem.items():
        h, lk = looks[pos].hits[i], looks[pos]
        w = 2 * lk.width_hz / 1e6
        for r in db.execute("SELECT hit_id, f_start_mhz, drift_hz_s FROM hits WHERE file_id=? AND superseded_run IS NULL"
                            " AND f_start_mhz BETWEEN ? AND ?",
                            (files[order[pos]], h["frequency_mhz"] - w, h["frequency_mhz"] + w)):
            if same_hit({"frequency_mhz": r["f_start_mhz"], "drift_hz_s": r["drift_hz_s"]}, h, lk):
                out.add(r["hit_id"])
    return out


def twinless(evidence, cand_looks, members):
    """The positions of the member hits that have no twin (same_hit) among the evidence's hits of their look."""
    return sorted(p for p, i in members.items()
                  if not any(same_hit(x, cand_looks[p].hits[i], evidence[p]) for x in evidence[p].hits))


NO_TWIN_AT_ALL = "not measured without them (no member hit has a twin)"


class Verdict(str):
    """A verdict of protocol 2, as the records read it (a string), with what was found on the way: how many of the
    store's hits were the candidate's own and left out, and for a turboSETI candidate how many of its member hits
    had no twin and the verdict without them (`without_twinless`; the verdict itself when all had one)."""
    own_ids = 0
    n_twinless = 0
    without_twinless = None
    result = None
    measured = None


class Checker:
    """The checks in force on a pipeline's candidates, one block at a time. A candidate is measured
    (onoff.measure_event) and checked on the common evidence (on_evidence), so its verdict depends only on the
    block's cadence (planted or not), the ON looks, its own hits and the evidence, never on the cut; it is
    remembered under all of those.

    `protocol` 2 (LATER): the candidate's own hits in the store are left out of its checks (wrong choices: a
    planted cadence's hits are not in the store), and a turboSETI candidate whose member hits include some with no
    twin in the evidence is judged a second time with only those that have one (Verdict)."""

    files = None                        # {cadence position: file_id}, read from the store when first needed

    def __init__(self, db, session, target, hits, block=None, protocol=PROTOCOL):
        self.db, self.session, self.target, self.hits, self.block, self.seen = db, session, target, hits, block, {}
        self.calls = 0
        self.protocol = protocol
        self.seconds = Counter()        # time spent judging, by pipeline (protocol 2 records it)

    def verdict(self, pipeline, kind, ons, cand_looks, members, evidence):
        import check
        import onoff
        own = tuple(sorted((p, round(cand_looks[p].hits[i]["frequency_mhz"], 9),
                            round(cand_looks[p].hits[i]["drift_hz_s"], 6)) for p, i in members.items()))
        key = (self.block, kind, pipeline, tuple(ons), EVIDENCE_CUT, own)
        if key not in self.seen:
            self.calls += 1
            if self.protocol != PROTOCOL:
                t0 = time.perf_counter()
                self.seen[key] = self._later(pipeline, kind, ons, cand_looks, members, evidence)
                self.seconds[pipeline] += time.perf_counter() - t0
                return self.seen[key]
            looks, mem = on_evidence(evidence, cand_looks, members)
            event = onoff.measure_event(looks, mem)
            v = check.vet_from_store(self.db, event, looks, self.session, self.target, own=(),
                                     on_positions=set(ons), hits=self.hits)
            self.seen[key] = v["verdict"]
        return self.seen[key]

    def _own(self, kind, looks, mem, ons):
        if kind != "plain":
            return set()
        if self.files is None:
            import store
            self.files = {r["cadence_position"]: r["file_id"] for r in store.cadence_rows(self.db, self.session)}
        return own_hit_ids(self.db, self.files, looks, mem, ons)

    def _judge(self, kind, ons, cand_looks, members, evidence):
        import check
        import onoff
        looks, mem = on_evidence(evidence, cand_looks, members)
        event = onoff.measure_event(looks, mem)
        ids = self._own(kind, looks, mem, ons)
        res = check.vet_from_store(self.db, event, looks, self.session, self.target, own=ids,
                                   on_positions=set(ons), hits=self.hits)
        return res, event, ids

    def _later(self, pipeline, kind, ons, cand_looks, members, evidence):
        res, event, ids = self._judge(kind, ons, cand_looks, members, evidence)
        v = Verdict(res["verdict"])
        v.result, v.measured, v.own_ids = res, event, len(ids)
        v.without_twinless = str(v)
        if pipeline == "turbo":
            alone = twinless(evidence, cand_looks, members)
            v.n_twinless = len(alone)
            if alone:
                rest = {p: i for p, i in members.items() if p not in alone}
                v.without_twinless = (self._judge(kind, ons, cand_looks, rest, evidence)[0]["verdict"] if rest
                                      else NO_TWIN_AT_ALL)
        return v


def closest_fit(t_f, t_drift, cands, test, tracks=False):
    """The verdict of the candidate that fits a planted signal best, by a rule that does not depend on the
    candidates' order (protocol 2): of the candidates `test` accepts (matched._event_fit), the one whose ON members
    (with `tracks`, also its tracks) lie closest to the signal, as the mean of (frequency off / TOL_HZ)^2 +
    (drift off / TOL_DRIFT)^2 over them; a tie goes to the candidate first in the order of its members' frequencies
    and drifts, then of its verdict. None when none fits. cands: [(kept event, verdict)]."""
    import matched
    best = None
    for k, v in cands:
        if not test(*matched._event_fit(t_f, t_drift, k, tracks)):
            continue
        looks = [m[:1] + m[2:4] for m in k["members"]] + ([x[:3] for x in k.get("tracks", [])] if tracks else [])
        d = [((f - t_f[j]) * 1e6 / matched.TOL_HZ) ** 2 + ((dd - t_drift) / matched.TOL_DRIFT) ** 2
             for j, f, dd in looks if j in t_f]
        key = (sum(d) / len(d), tuple(sorted((int(j), round(f, 9), round(dd, 6)) for j, f, dd in looks)), str(v))
        if best is None or key < best[0]:
            best = (key, v)
    return None if best is None else best[1]


def _ours(cad, searched, ons, cut, caches, checker, kind, evidence):
    """This search's candidates at the cut with `ons` as ON: [(kept event, verdict)]."""
    import matched
    looks, events, order = matched.our_events(cad, searched, ons, cut, caches)
    cands = [e for e in events if e["label"] == "candidate"]
    kept = matched._our_kept(looks, events, order)
    out = []
    for e, k in zip(cands, kept):
        members = {p: i for p, i in enumerate(e["matches"]) if i is not None and looks[p].on}
        out.append((k, checker.verdict("ours", kind, ons, looks, members, evidence)))
    for lk in looks:
        lk.flat = None
    return out


def _turbo(cad, th, rows, ons, cut, caches, checker, kind, evidence):
    """turboSETI's events at the cut with `ons` as ON (rows from its find_events): [(kept event, verdict)], each
    with the frequency and drift turboSETI reports for its member hits, measured and checked as this search's."""
    import matched
    looks, order = _turbo_looks(cad, th, ons, cut, caches)
    out = []
    for k in matched._turbo_kept(rows):
        members = turbo_members(k, looks, order, cad)
        if not members:
            out.append((k, "not measured (a member hit not among turboSETI's hits)"))
            continue
        out.append((k, checker.verdict("turbo", kind, ons, looks, members, evidence)))
    return out


def one_block(target, session, urls, base, b, cls, block_list, ctx, say=print, protocol=PROTOCOL):
    import matched
    import seti
    import turbo_checks as tc
    t_start = time.perf_counter()
    rec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
    cad = matched._cadence(seti.read_looks(urls, *block_list[b]), urls)
    if [c["s"]["tstart"] for c in cad] != rec["tstarts"]:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} read again is not the one recorded")
    ts = rec["tones"]
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, matched.plant(cad, ts))]
    work = OUT / f"work_{os.getpid()}_{target}_{b:03d}"
    shutil.rmtree(work, ignore_errors=True)
    spent = {p: Counter() for p in PIPELINES}       # seconds, by pipeline and stage (protocol 2 records them)
    t_read = time.perf_counter()
    try:
        paths = {k: [seti.save(dict(c["s"], spectra=c["spectra"]), work / k / f"{j}.h5") for j, c in enumerate(cs)]
                 for k, cs in (("plain", cad), ("planted", cad_p))}
        t_saved = time.perf_counter()
        s_plain, s_planted = matched.our_search(cad), matched.our_search(cad_p)
        t_ours = time.perf_counter()
        spent["ours"]["search"] = t_ours - t_saved
        foff = cad[0]["s"]["foff"]

        def ours_list(searched):
            return [tc.turbo_order([{"freq_mhz": h["frequency_mhz"], "drift_hz_s": h["drift_hz_s"], "snr": h["snr"]}
                                    for h in x[0]], foff) for x in searched]
        diag = tc._diag({"planted": [str(p) for p in paths["planted"]], "plain": [str(p) for p in paths["plain"]],
                         "cuts": list(cuts()), "ours": {"planted": ours_list(s_planted), "plain": ours_list(s_plain)}},
                        work / "diag.json")
        spent["turbo"]["search"] = (t_saved - t_read) + (time.perf_counter() - t_ours)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    def timed(p, f, *a):
        t0 = time.perf_counter()
        try:
            return f(*a)
        finally:
            spent[p]["candidates_and_checks"] += time.perf_counter() - t0
    th_plain = tc._turbo_hits_as_ours(cad, diag["plain"]["native"]["hits"], [x[1] for x in s_plain])
    th_planted = tc._turbo_hits_as_ours(cad_p, diag["planted"]["native"]["hits"], [x[1] for x in s_planted])
    c_plain, c_planted = [{} for _ in range(6)], [{} for _ in range(6)]
    later = protocol != PROTOCOL
    evidence_of(protocol)
    checker = Checker(*ctx, block=b, protocol=protocol)   # a block's own: no verdict carried from another block
    ev = {}

    def evidence(kind, ons):
        if (kind, ons) not in ev:
            cad_k, s_k, c_k = (cad_p, s_planted, c_planted) if kind == "planted" else (cad, s_plain, c_plain)
            ev[(kind, ons)] = evidence_looks(cad_k, s_k, ons, c_k, complete=later)
        return ev[(kind, ons)]
    true = matched.TRUE
    test = matched.RECOVERY[3][2]                    # three looks
    strict = matched.RECOVERY[1][2]
    signals = [{"x0": t["x0"], "drift": t["drift"], "s_in": t["s_in"], "bin": t["bin"], "at": {}} for t in ts]
    left, candidates = {p: {} for p in PIPELINES}, {p: {} for p in PIPELINES}
    no_twin = {"kept": {}, "left": {}}                # protocol 2: turboSETI's verdicts without its twinless hits
    wrong = [ons for ons in tc.CHOICES if ons != true]
    for c in cuts():
        ck, cf = str(c), str(float(c))
        ours_p = timed("ours", _ours, cad_p, s_planted, true, c, c_planted, checker, "planted",
                       evidence("planted", true))
        ours_u = [k for k, _ in timed("ours", _ours, cad, s_plain, true, c, c_plain, checker, "plain",
                                      evidence("plain", true))]
        rows_p = diag["planted"]["native"]["events"][tc.TRUE_KEY][cf]
        rows_u = diag["plain"]["native"]["events"][tc.TRUE_KEY][cf]
        turbo_p = timed("turbo", _turbo, cad_p, th_planted, rows_p, true, c, c_planted, checker, "planted",
                        evidence("planted", true))
        kept_nt = 0
        for t, sig in zip(ts, signals):
            t_f, t_ft = tc._t_f(cad, t)
            found_o = matched._status(t_f, t["drift"], [k for k, _ in ours_p], ours_u)["three_looks"] == "recovered"
            if later:
                v_o = closest_fit(t_f, t["drift"], ours_p, test, tracks=True)
            else:
                v_o = next((v for k, v in ours_p if test(*matched._event_fit(t_f, t["drift"], k, True))), None)
            found_t, _ = tc._turbo_found(t_ft, t["drift"], rows_p, rows_u, diag["planted"]["native"]["hits"], c)
            if later:
                v_t = closest_fit(t_ft, t["drift"], turbo_p, strict)
            else:
                v_t = next((v for k, v in turbo_p if strict(*matched._event_fit(t_ft, t["drift"], k))), None)
            sig["at"][ck] = {"ours": {"found": found_o, "verdict": v_o if found_o else None,
                                      "kept": bool(found_o and _unexplained(v_o))},
                             "turbo": {"found": bool(found_t), "verdict": v_t if found_t else None,
                                       "kept": bool(found_t and _unexplained(v_t))}}
            if later:
                kept_nt += bool(found_t and _unexplained(_no_twin(v_t)))
        # the 19 wrong choices on the unplanted block: distinct candidates, and those the checks leave unexplained
        by = {p: {} for p in PIPELINES}
        for ons in wrong:
            by["ours"][str(ons)] = timed("ours", _ours, cad, s_plain, ons, c, c_plain, checker, "plain",
                                         evidence("plain", ons))
            key = ",".join(map(str, ons))
            by["turbo"][str(ons)] = timed("turbo", _turbo, cad, th_plain, diag["plain"]["native"]["events"][key][cf],
                                          ons, c, c_plain, checker, "plain", evidence("plain", ons))
        for p in PIPELINES:
            candidates[p][ck] = len(matched.shared_hits({ch: [k for k, _ in v] for ch, v in by[p].items()}))
            left[p][ck] = len(matched.shared_hits({ch: [k for k, v_ in v if _unexplained(v_)]
                                                   for ch, v in by[p].items()}))
        if later:
            no_twin["left"][ck] = len(matched.shared_hits({ch: [k for k, v_ in v if _unexplained(_no_twin(v_))]
                                                           for ch, v in by["turbo"].items()}))
            no_twin["kept"][ck] = kept_nt
        say(f"  {target} block {b} at {c}: kept ours {sum(s['at'][ck]['ours']['kept'] for s in signals)}, "
            f"turbo {sum(s['at'][ck]['turbo']['kept'] for s in signals)}; left ours {left['ours'][ck]}, "
            f"turbo {left['turbo'][ck]} ({checker.calls} checked)", flush=True)
    if not later:
        return {"target": target, "session": session, "block": b, "class": cls, "versions": _versions_now(),
                "evidence": EVIDENCE, "signals": signals, "left": left, "wrong_choice_candidates": candidates,
                "kind": "measured"}
    return {"target": target, "session": session, "block": b, "class": cls, "versions": _versions_now(),
            "protocol": protocol, "evidence": evidence_of(protocol), "signals": signals, "left": left,
            "wrong_choice_candidates": candidates, "turbo_without_twinless": dict(no_twin, **_twinless_counts(checker)),
            "seconds": _seconds(spent, checker, t_read - t_start, time.perf_counter() - t_start), "kind": "measured"}


def _seconds(spent, checker, read, whole):
    """A block's computing time (protocol 2), each pipeline apart: its search ("search"; turboSETI's includes the
    files written for it and every run of tools/turbo_diag.py), its candidates made and checked at every cut and
    choice ("candidates_and_checks"), and of that the checks alone ("checks"); the block read and planted, and the
    whole block, scoring included."""
    out = {p: {k: round(spent[p][k], 2) for k in ("search", "candidates_and_checks")} for p in PIPELINES}
    for p in PIPELINES:
        out[p]["checks"] = round(checker.seconds[p], 2)
    return dict(out, read_and_plant=round(read, 2), block=round(whole, 2))


def _no_twin(v):
    """A verdict as it would be without the candidate's twinless member hits (protocol 2); the verdict itself for
    anything else."""
    w = getattr(v, "without_twinless", None)
    return str(v) if w is None else w


def _twinless_counts(checker):
    """Over every turboSETI candidate the block's checker judged: how many had member hits with no twin, how many
    of those were judged differently without them, and how many changed between unexplained and not."""
    out = {"candidates": Counter(), "with_twinless": Counter(), "verdict_changed": Counter(),
           "unexplained_changed": Counter(), "no_twin_at_all": Counter()}
    for key, v in checker.seen.items():
        if key[2] != "turbo" or not isinstance(v, Verdict):
            continue
        kind = key[1]
        out["candidates"][kind] += 1
        if v.n_twinless:
            out["with_twinless"][kind] += 1
            out["verdict_changed"][kind] += v.without_twinless != str(v)
            out["unexplained_changed"][kind] += _unexplained(v.without_twinless) != _unexplained(v)
            out["no_twin_at_all"][kind] += v.without_twinless == NO_TWIN_AT_ALL
    return {k: {kind: c.get(kind, 0) for kind in ("planted", "plain")} for k, c in out.items()}


def record_problems(rec, target, b, cls, matched_rec, code=records.code_problems, protocol=PROTOCOL):
    """Why a block record is not this block's whole result under the protocol: its session, block and class, every
    signal the matched record's in order, every cut with both pipelines, the versions in force, and the code. A
    record of protocol 1 carries no "protocol"; one of protocol 2 says so, and holds turboSETI's counts without its
    twinless hits at every cut."""
    name = f"{target} block {b}"
    if not isinstance(rec, dict):
        return [f"{name}: no record"]
    out = []
    if (rec.get("target"), rec.get("block"), rec.get("class")) != (target, b, cls):
        out.append(f"{name}: the record is of another block")
    sig, want = rec.get("signals", []), matched_rec.get("tones", [])
    if len(sig) != len(want) or any((round(s["x0"], 6), round(s["drift"], 6), s["s_in"], s["bin"])
                                    != (round(w["x0"], 6), round(w["drift"], 6), w["s_in"], w["bin"])
                                    for s, w in zip(sig, want)):
        out.append(f"{name}: the signals are not the matched record's")
    ks = {str(c) for c in cuts()}
    if any(set(s.get("at", {})) != ks or any(set(s["at"][c]) != set(PIPELINES) for c in ks) for s in sig):
        out.append(f"{name}: a signal is not scored at every cut for both pipelines")
    if any(set(rec.get(k, {}).get(p, {})) != ks for k in ("left", "wrong_choice_candidates") for p in PIPELINES):
        out.append(f"{name}: the wrong choices are not counted at every cut for both pipelines")
    if rec.get("protocol", PROTOCOL) != protocol:
        out.append(f"{name}: made under protocol {rec.get('protocol', PROTOCOL)}, not {protocol}")
    if rec.get("evidence") != evidence_of(protocol):
        out.append(f"{name}: not made on the common evidence ({evidence_of(protocol)})")
    if protocol != PROTOCOL and any(set((rec.get("turbo_without_twinless") or {}).get(k, {})) != ks
                                    for k in ("kept", "left")):
        out.append(f"{name}: turboSETI's counts without its twinless hits are not at every cut")
    if rec.get("versions") != _versions_now():
        out.append(f"{name}: made by versions {rec.get('versions')}, not {_versions_now()}")
    out += [f"{name}: {x}" for x in code(rec.get("provenance"), own=OWN)]
    return out


def _whole(target, b, cls, matched_rec, protocol=PROTOCOL):
    return lambda r: not record_problems(r, target, b, cls, matched_rec, protocol=protocol)


def _ctx(target, session):
    import check
    import store
    db = store.connect_readonly()
    return db, check.target_of(db, session), check.session_hits(db, session)


def _run_blocks(target, todo, folder, say, protocol=PROTOCOL):
    import seti
    if target in DC_BY_CHUNK:
        os.environ["SSY_DC_BY_CHUNK"] = "1"
    session, urls, base, _ = _session(target)
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    db, tgt, hits = _ctx(target, session)
    ctx = (db, session, tgt, hits)
    try:
        for b, cls in todo:
            out = folder / f"{target}_{b:03d}.json"
            mrec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
            if out.exists() and not yoke.whole(out, _whole(target, b, cls, mrec, protocol)):
                got = record_problems(json.loads(out.read_text(encoding="utf-8")), target, b, cls, mrec,
                                      protocol=protocol)
                raise yoke.Refusal("INVALID_REQUEST", f"{out.name} is not this run's whole result ({'; '.join(got)}): "
                                                      "move it aside")
            with records.claim(out) as mine:
                if not mine or yoke.whole(out, _whole(target, b, cls, mrec, protocol)):
                    continue
                got = one_block(target, session, urls, base, b, cls, block_list, ctx, say, protocol=protocol)
                yoke.write(out, got, indent=None, stamp=True)
    finally:
        db.close()


def run(n_draw, say=print, from_end=False, only=None, protocol=PROTOCOL):
    path = folder(n_draw) / "choice.json"
    if not path.exists():
        raise yoke.Refusal("INVALID_REQUEST", "No choice.json: run `choose` first.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    for target in ((only,) if only else SESSIONS):
        chosen, _ = chosen_for(target, n_draw)
        if {int(k): v for k, v in saved["sessions"][target]["blocks"].items()} != chosen:
            raise yoke.Refusal("INVALID_REQUEST", "The recorded choice is not the protocol's draw.")
        todo = list(chosen.items())
        _run_blocks(target, todo[::-1] if from_end else todo, folder(n_draw, protocol), say, protocol)


def trial(b, target="KIC8462852", say=print, protocol=PROTOCOL):
    """One block outside the draw and outside turbo_checks' 16, to show the tool runs end to end: not part of the
    result, kept apart in trial/."""
    chosen, excluded = chosen_for(target, max(DRAWS))
    if b in chosen or b in excluded:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} is in a draw or in turbo_checks' 16")
    classes = _session(target)[3]
    if b not in classes:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} is not in the matched run")
    _run_blocks(target, [(b, classes[b])], OUT / ("trial" if protocol == PROTOCOL else f"trial_protocol{protocol}"),
                say, protocol)


# ----------------------------------------------------------------------------- tables

def _rate(counts, rng):
    n = np.array(counts, float)
    lo, hi = np.percentile([rng.choice(n, len(n)).mean() for _ in range(BOOT)], [2.5, 97.5])
    return {"per_block": round(float(n.mean()), 4), "interval": [round(float(lo), 4), round(float(hi), 4)]}


def paired(kept_o, kept_t, signals, seed=SEED, boot=BOOT):
    """This search's share kept less turboSETI's, paired by block (counts a block), with a 95% interval over
    blocks drawn again."""
    a, b_, n = (np.asarray(x, float) for x in (kept_o, kept_t, signals))
    d = float((a.sum() - b_.sum()) / n.sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(n), (boot, len(n)))
    draws = (a[idx].sum(axis=1) - b_[idx].sum(axis=1)) / n[idx].sum(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"difference": round(d, 4), "interval": [round(float(lo), 4), round(float(hi), 4)]}


def reading(pair, cut_o, cut_t):
    """The reading fixed in the protocol."""
    missing = [name for name, c in (("this search", cut_o), ("turboSETI", cut_t)) if c is None]
    if missing:
        return f"no matched cut for {' and '.join(missing)}: its false candidates left never reach 0.1 a block"
    if pair["interval"][0] > 0:
        return READINGS["ours"]
    if pair["interval"][1] < 0:
        return READINGS["turbo"]
    return READINGS["neither"]


def session_tables(blocks, seed=SEED):
    """One session's result from its block records (`seed`: the resampling's)."""
    import matched_tables
    from injection_checks import _drift_bin
    rng = np.random.default_rng(seed)
    ks = [str(c) for c in cuts()]
    sigs = [s for b in blocks for s in b["signals"]]
    out = {"blocks": len(blocks), "signals": len(sigs), "pipelines": {}}
    at = {}
    for p in PIPELINES:
        curve = {k: _rate([b["left"][p][k] for b in blocks], rng) for k in ks}
        m = matched_tables._matched_cut(curve)
        at[p] = m["cut"]
        out["pipelines"][p] = {
            "matched_cut": m["cut"], "matched_cut_interval": m["interval"], "left_curve": curve,
            "wrong_choice_candidates": {k: sum(b["wrong_choice_candidates"][p][k] for b in blocks) for k in ks},
            "found": {k: sum(s["at"][k][p]["found"] for s in sigs) for k in ks},
            "kept": {k: sum(s["at"][k][p]["kept"] for s in sigs) for k in ks}}
        if m["cut"] is not None:
            c = m["cut"]
            out["pipelines"][p]["at_matched_cut"] = {
                "kept": sum(s["at"][c][p]["kept"] for s in sigs),
                "found": sum(s["at"][c][p]["found"] for s in sigs),
                "kept_by_drift": dict(sorted(Counter(_drift_bin(s["drift"]) for s in sigs
                                                     if s["at"][c][p]["kept"]).items())),
                "found_not_kept_called": dict(Counter(
                    str(s["at"][c][p]["verdict"]).split(" (")[0] for s in sigs
                    if s["at"][c][p]["found"] and not s["at"][c][p]["kept"]).most_common())}
    if at["ours"] is not None and at["turbo"] is not None:
        pair = paired([sum(s["at"][at["ours"]]["ours"]["kept"] for s in b["signals"]) for b in blocks],
                      [sum(s["at"][at["turbo"]]["turbo"]["kept"] for s in b["signals"]) for b in blocks],
                      [len(b["signals"]) for b in blocks], seed=seed)
    else:
        pair = None
    out["paired_difference"] = pair
    out["reading"] = reading(pair or {"interval": [0, 0]}, at["ours"], at["turbo"])
    return out


def twinless_tables(blocks):
    """Protocol 2: what turboSETI's member hits with no twin in the evidence do to its verdicts, over one session's
    blocks: its kept and left at every cut with and without them, and the verdicts they change. It decides nothing."""
    ks = [str(c) for c in cuts()]
    out = {"kept": {k: sum(s["at"][k]["turbo"]["kept"] for b in blocks for s in b["signals"]) for k in ks},
           "kept_without_twinless": {k: sum(b["turbo_without_twinless"]["kept"][k] for b in blocks) for k in ks},
           "left": {k: sum(b["left"]["turbo"][k] for b in blocks) for k in ks},
           "left_without_twinless": {k: sum(b["turbo_without_twinless"]["left"][k] for b in blocks) for k in ks}}
    for name in ("candidates", "with_twinless", "verdict_changed", "unexplained_changed", "no_twin_at_all"):
        out[name] = {kind: sum(b["turbo_without_twinless"][name][kind] for b in blocks) for kind in ("planted", "plain")}
    return out


def tables(n_draw, say=print, protocol=PROTOCOL):
    path = folder(n_draw) / "choice.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    out = {"protocol": "docs/end-to-end.md", "draw": n_draw, "seed": DRAWS[n_draw], "evidence": evidence_of(protocol),
           "sessions": {}}
    if protocol != PROTOCOL:
        out["protocol_version"] = protocol
    for target in SESSIONS:
        chosen, _ = chosen_for(target, n_draw)
        if {int(k): v for k, v in saved["sessions"][target]["blocks"].items()} != chosen:
            raise yoke.Refusal("INVALID_REQUEST", "The recorded choice is not the protocol's draw.")
        _, _, base, _ = _session(target)
        blocks = []
        for b, cls in chosen.items():
            p = folder(n_draw, protocol) / f"{target}_{b:03d}.json"
            mrec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
            if not yoke.whole(p, _whole(target, b, cls, mrec, protocol)):
                got = record_problems(json.loads(p.read_text(encoding="utf-8")), target, b, cls, mrec,
                                      protocol=protocol) if p.exists() else []
                raise yoke.Refusal("INVALID_REQUEST", f"{target} block {b} not done or not whole"
                                                      + (f": {'; '.join(got)}" if got else ""))
            blocks.append(json.loads(p.read_text(encoding="utf-8")))
        out["sessions"][target] = session_tables(blocks)
        if protocol != PROTOCOL:
            out["sessions"][target]["turbo_without_twinless"] = twinless_tables(blocks)
        s = out["sessions"][target]
        say(f"{target}: matched cuts ours {s['pipelines']['ours']['matched_cut']}, turbo "
            f"{s['pipelines']['turbo']['matched_cut']}; {s['reading']}")
    yoke.write(folder(n_draw, protocol) / "tables.json", dict(out, kind="measured"), indent=1, stamp=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("choose", "run", "trial", "tables"))
    ap.add_argument("block", nargs="?", type=int)
    ap.add_argument("--target", choices=SESSIONS)
    ap.add_argument("--from-end", action="store_true")
    ap.add_argument("--draw", type=int, choices=sorted(DRAWS), default=None)
    ap.add_argument("--protocol", type=int, choices=PROTOCOLS, default=PROTOCOL,
                    help="1 (the default): as draws 1 and 2 were run; 2: the later comparison's five points")
    args = ap.parse_args(argv)
    if args.what in ("choose", "run", "tables") and args.draw is None:
        ap.error(f"{args.what} needs --draw (1 or 2)")
    if args.what == "choose":
        choose(args.draw)
    elif args.what == "run":
        run(args.draw, from_end=args.from_end, only=args.target, protocol=args.protocol)
    elif args.what == "trial":
        if args.block is None:
            ap.error("trial needs a block")
        trial(args.block, args.target or "KIC8462852", protocol=args.protocol)
    else:
        tables(args.draw, protocol=args.protocol)


if __name__ == "__main__":
    main()
