"""Both pipelines through the same checks (docs/end-to-end.md, fixed before any block ran).

    python tools/end_to_end.py choose           the draw: 8 crowded and 8 clean blocks of each session (seed 20261127)
    python tools/end_to_end.py run [--from-end] [--target T]   each block of the draw (resumes; lanes share by claim)
    python tools/end_to_end.py trial BLOCK [--target T]        one block outside the draw, to show it runs
    python tools/end_to_end.py tables           the matched cuts, the paired difference and its reading

For each block: the matched record's own signals planted again; this search and turboSETI 2.3.2 run whole (as
tools/turbo_checks.py runs them, "ours" and "turbo"); every candidate of both, the planted block's (the true ON
looks) and the unplanted block's under the 19 wrong choices, put through the checks in force (vetting.VERSION,
version 6) with the session's store behind them. A turboSETI candidate is measured along its own track by
onoff.measure_event, from its member hits, before the checks see it. At each cut of turbo_checks.CUTS a record
holds, for each pipeline: each planted signal found in all three ON looks and whether its candidate was kept (left
unexplained), and how many distinct wrong-choice candidates the checks left unexplained.

Records: data/analysis/end_to_end/ (choice.json, TARGET_BLOCK.json, tables.json).
"""
import argparse
import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import records  # noqa: E402
import yoke  # noqa: E402

SEED = 20261127
BOOT = 4000
PER_CLASS = 8
SESSIONS = ("KIC8462852", "HIP17147")
DC_BY_CHUNK = {"HIP17147"}          # its matched records were read under the earlier DC rule; read again the same way
PIPELINES = ("ours", "turbo")
OUT = yoke.DATA / "analysis" / "end_to_end"
OWN = ("tools/end_to_end.py", "tools/turbo_checks.py", "tools/turbo_diag.py")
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


def chosen_for(target):
    """The protocol's draw for one session, made again from the matched run's classes (not taken from choice.json),
    and the blocks it leaves out (turbo_checks' 16, seed 12)."""
    import turbo_checks
    _, _, _, classes = _session(target)
    excluded = set(turbo_checks._picks(target)[4])
    return draw(classes, excluded, n=SESSIONS.index(target)), sorted(excluded)


def choose(say=print):
    path = OUT / "choice.json"
    if path.exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{path} exists: the blocks are chosen once")
    out = {}
    for target in SESSIONS:
        chosen, excluded = chosen_for(target)
        out[target] = {"session": _session(target)[0], "blocks": {str(k): v for k, v in chosen.items()},
                       "left_out": excluded}
        say(f"{target}: {chosen}")
    yoke.write(path, {"seed": SEED, "per_class": PER_CLASS, "sessions": out, "kind": "measured"}, indent=1, stamp=True)


# ----------------------------------------------------------------------------- one block

def _versions_now():
    import seti
    import vetting
    return {"search": seti.SEARCH_VERSION, "checks": vetting.VERSION}


def _unexplained(verdict):
    return str(verdict).startswith("unexplained")


def _turbo_looks(cad, th, ons, cut, caches):
    """turboSETI's hits (as this search writes its own: turbo_checks._turbo_hits_as_ours) in CachedLooks, with
    `ons` as the ON looks and hits under the cut made shadow, as matched.our_events orders them."""
    import matched
    offs = [j for j in range(6) if j not in ons]
    order = [x for pair in zip(ons, offs) for x in pair]
    looks = []
    for pos, j in enumerate(order):
        s = cad[j]["s"]
        hits = [dict(h, shadow=h["snr"] < cut) for h in th[j][0]]
        looks.append(matched.CachedLook(hits, s["tstart"], s["fch1"], s["foff"], s["tsamp"], th[j][1], pos,
                                        cache=caches[j]))
    return looks, order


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


class Checker:
    """The checks in force on a pipeline's candidate events, each judged once (an event's measure does not depend
    on the cut, only on its ON looks and member hits)."""

    def __init__(self, db, session, target, hits):
        self.db, self.session, self.target, self.hits, self.seen = db, session, target, hits, {}
        self.calls = 0

    def verdict(self, key, event, looks, ons):
        import check
        if key not in self.seen:
            self.calls += 1
            v = check.vet_from_store(self.db, event, looks, self.session, self.target, own=(), on_positions=set(ons),
                                     hits=self.hits)
            self.seen[key] = v["verdict"]
        return self.seen[key]


def _ours(cad, searched, ons, cut, caches, checker):
    """This search's candidates at the cut with `ons` as ON: [(kept event, verdict)]."""
    import matched
    looks, events, order = matched.our_events(cad, searched, ons, cut, caches)
    cands = [e for e in events if e["label"] == "candidate"]
    kept = matched._our_kept(looks, events, order)
    out = []
    for e, k in zip(cands, kept):
        key = ("ours", tuple(ons), tuple((p, i) for p, i in enumerate(e["matches"]) if i is not None and looks[p].on))
        out.append((k, checker.verdict(key, e, looks, ons)))
    for lk in looks:
        lk.flat = None
    return out


def _turbo(cad, th, rows, ons, cut, caches, checker):
    """turboSETI's events at the cut with `ons` as ON (rows from its find_events): [(kept event, verdict)], each
    measured along its own track by onoff.measure_event before the checks."""
    import matched
    import onoff
    looks, order = _turbo_looks(cad, th, ons, cut, caches)
    out = []
    for k in matched._turbo_kept(rows):
        members = turbo_members(k, looks, order, cad)
        if not members:
            out.append((k, "not measured (a member hit not among turboSETI's hits)"))
            continue
        key = ("turbo", tuple(ons), tuple(sorted(members.items())))
        event = onoff.measure_event(looks, members)
        out.append((k, checker.verdict(key, event, looks, ons)))
    return out


def one_block(target, session, urls, base, b, cls, block_list, checker, say=print):
    import matched
    import seti
    import turbo_checks as tc
    rec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
    cad = matched._cadence(seti.read_looks(urls, *block_list[b]), urls)
    if [c["s"]["tstart"] for c in cad] != rec["tstarts"]:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} read again is not the one recorded")
    ts = rec["tones"]
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, matched.plant(cad, ts))]
    work = OUT / f"work_{os.getpid()}_{target}_{b:03d}"
    shutil.rmtree(work, ignore_errors=True)
    try:
        paths = {k: [seti.save(dict(c["s"], spectra=c["spectra"]), work / k / f"{j}.h5") for j, c in enumerate(cs)]
                 for k, cs in (("plain", cad), ("planted", cad_p))}
        s_plain, s_planted = matched.our_search(cad), matched.our_search(cad_p)
        foff = cad[0]["s"]["foff"]

        def ours_list(searched):
            return [tc.turbo_order([{"freq_mhz": h["frequency_mhz"], "drift_hz_s": h["drift_hz_s"], "snr": h["snr"]}
                                    for h in x[0]], foff) for x in searched]
        diag = tc._diag({"planted": [str(p) for p in paths["planted"]], "plain": [str(p) for p in paths["plain"]],
                         "cuts": list(cuts()), "ours": {"planted": ours_list(s_planted), "plain": ours_list(s_plain)}},
                        work / "diag.json")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    th_plain = tc._turbo_hits_as_ours(cad, diag["plain"]["native"]["hits"], [x[1] for x in s_plain])
    th_planted = tc._turbo_hits_as_ours(cad_p, diag["planted"]["native"]["hits"], [x[1] for x in s_planted])
    c_plain, c_planted = [{} for _ in range(6)], [{} for _ in range(6)]
    true = matched.TRUE
    test = matched.RECOVERY[3][2]                    # three looks
    strict = matched.RECOVERY[1][2]
    signals = [{"x0": t["x0"], "drift": t["drift"], "s_in": t["s_in"], "bin": t["bin"], "at": {}} for t in ts]
    left, candidates = {p: {} for p in PIPELINES}, {p: {} for p in PIPELINES}
    wrong = [ons for ons in tc.CHOICES if ons != true]
    for c in cuts():
        ck, cf = str(c), str(float(c))
        ours_p = _ours(cad_p, s_planted, true, c, c_planted, checker)
        ours_u = [k for k, _ in _ours(cad, s_plain, true, c, c_plain, checker)]
        rows_p = diag["planted"]["native"]["events"][tc.TRUE_KEY][cf]
        rows_u = diag["plain"]["native"]["events"][tc.TRUE_KEY][cf]
        turbo_p = _turbo(cad_p, th_planted, rows_p, true, c, c_planted, checker)
        for t, sig in zip(ts, signals):
            t_f, t_ft = tc._t_f(cad, t)
            found_o = matched._status(t_f, t["drift"], [k for k, _ in ours_p], ours_u)["three_looks"] == "recovered"
            v_o = next((v for k, v in ours_p if test(*matched._event_fit(t_f, t["drift"], k, True))), None)
            found_t, _ = tc._turbo_found(t_ft, t["drift"], rows_p, rows_u, diag["planted"]["native"]["hits"], c)
            v_t = next((v for k, v in turbo_p if strict(*matched._event_fit(t_ft, t["drift"], k))), None)
            sig["at"][ck] = {"ours": {"found": found_o, "verdict": v_o if found_o else None,
                                      "kept": bool(found_o and _unexplained(v_o))},
                             "turbo": {"found": bool(found_t), "verdict": v_t if found_t else None,
                                       "kept": bool(found_t and _unexplained(v_t))}}
        # the 19 wrong choices on the unplanted block: distinct candidates, and those the checks leave unexplained
        by = {p: {} for p in PIPELINES}
        for ons in wrong:
            by["ours"][str(ons)] = _ours(cad, s_plain, ons, c, c_plain, checker)
            key = ",".join(map(str, ons))
            by["turbo"][str(ons)] = _turbo(cad, th_plain, diag["plain"]["native"]["events"][key][cf], ons, c,
                                           c_plain, checker)
        for p in PIPELINES:
            candidates[p][ck] = len(matched.shared_hits({ch: [k for k, _ in v] for ch, v in by[p].items()}))
            left[p][ck] = len(matched.shared_hits({ch: [k for k, v_ in v if _unexplained(v_)]
                                                   for ch, v in by[p].items()}))
        say(f"  {target} block {b} at {c}: kept ours {sum(s['at'][ck]['ours']['kept'] for s in signals)}, "
            f"turbo {sum(s['at'][ck]['turbo']['kept'] for s in signals)}; left ours {left['ours'][ck]}, "
            f"turbo {left['turbo'][ck]} ({checker.calls} checked)", flush=True)
    return {"target": target, "session": session, "block": b, "class": cls, "versions": _versions_now(),
            "signals": signals, "left": left, "wrong_choice_candidates": candidates, "kind": "measured"}


def record_problems(rec, target, b, cls, matched_rec, code=records.code_problems):
    """Why a block record is not this block's whole result under the protocol: its session, block and class, every
    signal the matched record's in order, every cut with both pipelines, the versions in force, and the code."""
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
    if rec.get("versions") != _versions_now():
        out.append(f"{name}: made by versions {rec.get('versions')}, not {_versions_now()}")
    out += [f"{name}: {x}" for x in code(rec.get("provenance"), own=OWN)]
    return out


def _whole(target, b, cls, matched_rec):
    return lambda r: not record_problems(r, target, b, cls, matched_rec)


def _ctx(target, session):
    import check
    import store
    db = store.connect_readonly()
    return db, check.target_of(db, session), check.session_hits(db, session)


def _run_blocks(target, todo, folder, say):
    import seti
    if target in DC_BY_CHUNK:
        os.environ["SSY_DC_BY_CHUNK"] = "1"
    session, urls, base, _ = _session(target)
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    db, tgt, hits = _ctx(target, session)
    checker = Checker(db, session, tgt, hits)
    try:
        for b, cls in todo:
            out = folder / f"{target}_{b:03d}.json"
            mrec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
            if out.exists() and not yoke.whole(out, _whole(target, b, cls, mrec)):
                got = record_problems(json.loads(out.read_text(encoding="utf-8")), target, b, cls, mrec)
                raise yoke.Refusal("INVALID_REQUEST", f"{out.name} is not this run's whole result ({'; '.join(got)}): "
                                                      "move it aside")
            with records.claim(out) as mine:
                if not mine or yoke.whole(out, _whole(target, b, cls, mrec)):
                    continue
                got = one_block(target, session, urls, base, b, cls, block_list, checker, say)
                yoke.write(out, got, indent=None, stamp=True)
    finally:
        db.close()


def run(say=print, from_end=False, only=None):
    path = OUT / "choice.json"
    if not path.exists():
        raise yoke.Refusal("INVALID_REQUEST", "No choice.json: run `choose` first.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    for target in ((only,) if only else SESSIONS):
        chosen, _ = chosen_for(target)
        if {int(k): v for k, v in saved["sessions"][target]["blocks"].items()} != chosen:
            raise yoke.Refusal("INVALID_REQUEST", "The recorded choice is not the protocol's draw.")
        todo = list(chosen.items())
        _run_blocks(target, todo[::-1] if from_end else todo, OUT, say)


def trial(b, target="KIC8462852", say=print):
    """One block outside the draw and outside turbo_checks' 16, to show the tool runs end to end: not part of the
    result, kept apart in trial/."""
    chosen, excluded = chosen_for(target)
    if b in chosen or b in excluded:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} is in the draw or in turbo_checks' 16")
    classes = _session(target)[3]
    if b not in classes:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} is not in the matched run")
    _run_blocks(target, [(b, classes[b])], OUT / "trial", say)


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


def session_tables(blocks):
    """One session's result from its block records."""
    import matched_tables
    from injection_checks import _drift_bin
    rng = np.random.default_rng(SEED)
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
                      [len(b["signals"]) for b in blocks])
    else:
        pair = None
    out["paired_difference"] = pair
    out["reading"] = reading(pair or {"interval": [0, 0]}, at["ours"], at["turbo"])
    return out


def tables(say=print):
    path = OUT / "choice.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    out = {"protocol": "docs/end-to-end.md", "seed": SEED, "sessions": {}}
    for target in SESSIONS:
        chosen, _ = chosen_for(target)
        if {int(k): v for k, v in saved["sessions"][target]["blocks"].items()} != chosen:
            raise yoke.Refusal("INVALID_REQUEST", "The recorded choice is not the protocol's draw.")
        _, _, base, _ = _session(target)
        blocks = []
        for b, cls in chosen.items():
            p = OUT / f"{target}_{b:03d}.json"
            mrec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
            if not yoke.whole(p, _whole(target, b, cls, mrec)):
                got = record_problems(json.loads(p.read_text(encoding="utf-8")), target, b, cls, mrec) \
                    if p.exists() else []
                raise yoke.Refusal("INVALID_REQUEST", f"{target} block {b} not done or not whole"
                                                      + (f": {'; '.join(got)}" if got else ""))
            blocks.append(json.loads(p.read_text(encoding="utf-8")))
        out["sessions"][target] = session_tables(blocks)
        s = out["sessions"][target]
        say(f"{target}: matched cuts ours {s['pipelines']['ours']['matched_cut']}, turbo "
            f"{s['pipelines']['turbo']['matched_cut']}; {s['reading']}")
    yoke.write(OUT / "tables.json", dict(out, kind="measured"), indent=1, stamp=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("choose", "run", "trial", "tables"))
    ap.add_argument("block", nargs="?", type=int)
    ap.add_argument("--target", choices=SESSIONS)
    ap.add_argument("--from-end", action="store_true")
    args = ap.parse_args(argv)
    if args.what == "choose":
        choose()
    elif args.what == "run":
        run(from_end=args.from_end, only=args.target)
    elif args.what == "trial":
        if args.block is None:
            ap.error("trial needs a block")
        trial(args.block, args.target or "KIC8462852")
    else:
        tables()


if __name__ == "__main__":
    main()
