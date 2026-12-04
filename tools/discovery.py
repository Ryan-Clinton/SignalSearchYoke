"""Scoring a candidate cadence test on blocks held on disk, so that methods
proposed by people or by AI models can be tried many times against the
same planted signals and false-candidate counts (docs/research/ai-discovery-tools.md).

The detector is held fixed: its hits on every look, plain and planted, are
found once when a block is cached. What a candidate replaces is the cadence
test: a Python file defining `judge(looks)` with onoff.judge's arguments and
result (events with "label", "matches", "looks", "frequency_mhz",
"drift_hz_s", "snr", "seed_position"). It is scored exactly as matched.py
scores this search's own test:

- false candidates: every wrong choice of three ON looks at every cut in
  matched.CUTS_OURS, distinct by shared hits, per block, weighted by class
  as each session's matched run was (matched_tables._rate);
- the cut: matched_tables._matched_cut, the lowest from which every higher
  cut stays at 0.1 a block or under;
- recovery at that cut: planted signals matched in all three ON looks
  (matched.RECOVERY's "three_looks"), with false associations not counted.

A session that reaches no matched cut scores no recovery. The score ranks
by sessions matched, then by the mean share recovered over the sessions,
then by the lowest false rate reached, so a candidate cannot win on 2017 by
losing 2016.

Commands:

    python tools/discovery.py plan               the development blocks, from the matched runs' records (local only)
    python tools/discovery.py plan-sealed TARGET [--unused-blocks]
                                                 the sealed blocks: a swept session not in data/matched, or
                                                 the blocks a matched run left out
    python tools/discovery.py cache [--sealed]   read, plant and search the planned blocks (network, ~2.5 min a block)
    python tools/discovery.py check              the production test through the scorer, against matched's records
    python tools/discovery.py score FILE.py      a candidate on the development blocks, logged in trials.jsonl
    python tools/discovery.py final FILE.py      a frozen candidate on the sealed blocks: once, logged, refused after

A candidate is code: it runs in this process with this process's access.
Read it before scoring it, and keep the sealed blocks' signals from it
(they are on this disk) by reviewing it, not by trust.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matched           # noqa: E402
import matched_tables    # noqa: E402
import measure           # noqa: E402
import onoff             # noqa: E402
import searching         # noqa: E402
import seti              # noqa: E402
import store             # noqa: E402
import yoke              # noqa: E402

OUT = yoke.DATA / "discovery"
DEV = {"KIC8462852": "light interference (2017)", "HIP17147": "crowded (2016)"}
PER_CLASS = 30          # development blocks a class a session: 120 in all (fewer gave 0-2 false events a session, too noisy to rank by)
SEED = 11
SEALED_PER_CLASS = 30
HEADER = ("fch1", "foff", "tsamp", "tstart", "first_channel", "coarse_channel", "target")


# --- choosing blocks -------------------------------------------------------------

def _stratified(chosen, per_class, seed):
    rng = np.random.default_rng(seed)
    out = {}
    for cls in ("clean", "crowded"):
        pool = sorted(b for b, c in chosen.items() if c == cls)
        pick = rng.choice(pool, size=min(per_class, len(pool)), replace=False) if pool else []
        out |= {int(b): cls for b in pick}
    return dict(sorted(out.items()))


def plan(say=print):
    """PER_CLASS blocks of each class from each DEV session's matched run,
    with the class totals the run's rates are weighted by."""
    db = store.connect()
    sessions = {}
    for target, why in DEV.items():
        session, urls = store.cadence_files(db, target)
        meta = json.loads((matched.folder(target, session) / "blocks.json").read_text(encoding="utf-8"))
        chosen = {int(b): c for b, c in meta["chosen"].items()}
        sessions[target] = {"session": session, "urls": urls, "why": why, "of": meta["of"],
                            "blocks": _stratified(chosen, PER_CLASS, SEED)}
    db.close()
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "per_class": PER_CLASS, "seed": SEED,
           "sessions": sessions}
    yoke.write(OUT / "plan.json", rec)
    for t, s in sessions.items():
        say(f"{t} {s['session']}: {len(s['blocks'])} blocks {sorted(s['blocks'])}")
    return rec


def plan_sealed(target, unused_blocks=False, say=print):
    """SEALED_PER_CLASS blocks of each class, chosen once (a second plan is
    refused): from a swept session no matched run has used, or, with
    `unused_blocks`, from the blocks a session's matched run left out, which
    have never been planted or judged (the same session's interference, so a
    weaker test than a new one)."""
    path = OUT / "sealed_plan.json"
    if path.exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{path} exists: the sealed blocks are chosen once")
    db = store.connect()
    got = store.cadence_files(db, target)
    if not got:
        raise yoke.Refusal("NOT_FOUND", f"No swept cadence of {target} in the store.")
    session, urls = got
    used = set()
    if matched.folder(target, session).exists():
        if not unused_blocks:
            raise yoke.Refusal("INVALID_REQUEST", f"{target} {session} has a matched run: its results are not "
                                                  f"sealed (--unused-blocks takes the blocks it left out)")
        meta = json.loads((matched.folder(target, session) / "blocks.json").read_text(encoding="utf-8"))
        used = {int(b) for b in meta["chosen"]}
    rows = db.execute("SELECT block_idx, hits FROM blocks WHERE session = ? AND status = 'done'", (session,)).fetchall()
    db.close()
    chosen = {int(b): ("crowded" if h > matched.CROWDED_HITS else "clean") for b, h in rows if int(b) not in used}
    of = {c: sum(v == c for v in chosen.values()) for c in ("clean", "crowded")}
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "target": target, "session": session,
           "urls": urls, "of": of, "unused_blocks_of_a_matched_run": bool(used), "blocks": _stratified(chosen, SEALED_PER_CLASS, SEED)}
    yoke.write(path, rec)
    say(f"sealed: {target} {session}, {len(rec['blocks'])} blocks")
    return rec


# --- caching ----------------------------------------------------------------------

def _dir(target, block):
    return OUT / "blocks" / f"{target}-{block:03d}"


def cache_block(target, urls, k, cls, block_list):
    """One block's six looks (float32, as the files hold them), its planted
    signals (matched.tones with matched.run's seed for the block, so they are
    the published run's) and this search's hits on the plain and planted looks."""
    d = _dir(target, k)
    if yoke.whole(d / "block.json"):
        return False
    slices = seti.read_looks(urls, *block_list[k])
    cad = matched._cadence(slices, urls)
    d.mkdir(parents=True, exist_ok=True)
    for j, c in enumerate(cad):
        np.save(d / f"look{j}.npy", c["raw"].astype(np.float32))
    ts = matched.tones(cad, np.random.default_rng([matched.SEED, k]))
    planted = matched.plant(cad, ts)
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, planted)]
    hits = [x[0] for x in matched.our_search(cad)]
    hits_p = [x[0] for x in matched.our_search(cad_p)]
    yoke.write(d / "block.json", {
        "target": target, "block": k, "class": cls, "headers": [{h: c["s"][h] for h in HEADER} for c in cad],
        "tones": [{key: (int(v) if isinstance(v, (np.integer,)) else float(v) if isinstance(v, np.floating) else v)
                   for key, v in t.items()} for t in ts],
        "hits": hits, "hits_planted": hits_p, "cached_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
        indent=None)
    return True


def cache(sealed=False, say=print):
    plans = [json.loads((OUT / "sealed_plan.json").read_text(encoding="utf-8"))] if sealed else \
        [dict(s, target=t) for t, s in json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["sessions"].items()]
    for p in plans:
        block_list = seti.blocks(seti.reading.prepare(p["urls"][:1])[0])
        for k, cls in p["blocks"].items():
            t = time.monotonic()
            new = cache_block(p["target"], p["urls"], int(k), cls, block_list)
            say(f"{p['target']} block {k} ({cls}): {'cached' if new else 'already cached'}"
                f" in {time.monotonic() - t:.0f} s", flush=True)


def load_block(target, k):
    """A cached block as matched.block has it: (record, cad, plain searched, planted cad, planted searched),
    each searched look (hits, flat spectra, complete)."""
    d = _dir(target, k)
    rec = json.loads((d / "block.json").read_text(encoding="utf-8"))
    cad = []
    for j, h in enumerate(rec["headers"]):
        raw = np.load(d / f"look{j}.npy").astype(np.float64)
        seti.blank_dc(raw, h["first_channel"], h["coarse_channel"])     # the one column float32 does not hold exactly
        s = dict(h, spectra=raw)
        cad.append({"s": s, "raw": raw, "spectra": raw, "sigma": measure.channel_noise(raw)})
    planted = matched.plant(cad, rec["tones"])
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, planted)]

    def searched(c, hits):
        return [(h, searching.flatten(x["spectra"]).astype(np.float32), True) for x, h in zip(c, hits)]
    return rec, cad, searched(cad, rec["hits"]), cad_p, searched(cad_p, rec["hits_planted"])


# --- scoring ----------------------------------------------------------------------

def _events(cad, searched, ons, cut, caches, judge):
    """matched.our_events with `judge` in place of onoff.judge."""
    offs = [j for j in range(6) if j not in ons]
    order = [x for pair in zip(ons, offs) for x in pair]
    looks = []
    for pos, j in enumerate(order):
        s = cad[j]["s"]
        hits = [dict(h, shadow=h["snr"] < cut) for h in searched[j][0]]
        looks.append(matched.CachedLook(hits, s["tstart"], s["fch1"], s["foff"], s["tsamp"], searched[j][1], pos,
                                        cache=caches[j]))
    return looks, judge(looks), order


def score_block(target, k, judge):
    """One block: distinct false candidates at each cut, and each planted
    signal's three-look status at each cut."""
    rec, cad, plain, cad_p, planted = load_block(target, k)
    caches, caches_p = [{} for _ in range(6)], [{} for _ in range(6)]
    false, true_plain, true_planted = {}, {}, {}
    for cut in matched.CUTS_OURS:
        by_choice = {}
        for ons in itertools.combinations(range(6), 3):
            looks, events, order = _events(cad, plain, ons, cut, caches, judge)
            kept = matched._our_kept(looks, events, order)
            if ons == matched.TRUE:
                true_plain[cut] = kept
            else:
                by_choice[str(ons)] = kept
        false[cut] = len(matched.shared_hits(by_choice))
        looks, events, order = _events(cad_p, planted, matched.TRUE, cut, caches_p, judge)
        true_planted[cut] = matched._our_kept(looks, events, order)
    tones = []
    for t in rec["tones"]:
        t_f = {j: matched.where(cad, t, j)[1] for j in matched.TRUE}
        tones.append({cut: matched._status(t_f, t["drift"], true_planted[cut], true_plain[cut])["three_looks"]
                      for cut in matched.CUTS_OURS})
    return {"block": k, "class": rec["class"], "false": false, "tones": tones}


def session_score(blocks, of):
    """A session's false-rate curve, matched cut and recovery there."""
    weights = {c: of[c] / sum(of.values()) for c in of}
    rng = np.random.default_rng(0)
    curve = {str(c): matched_tables._rate(blocks, lambda b, c=c: b["false"][c], weights, rng)
             for c in matched.CUTS_OURS}
    m = matched_tables._matched_cut(curve)
    n = sum(len(b["tones"]) for b in blocks)
    cut = None if m["cut"] is None else next(c for c in matched.CUTS_OURS if str(c) == m["cut"])
    got = None if cut is None else sum(t[cut] == "recovered" for b in blocks for t in b["tones"])
    return {"cut": m["cut"], "planted": n, "recovered": got, "share": None if got is None else round(got / n, 4),
            "lowest_rate": min(v["per_block"] for v in curve.values()),
            "rates": {c: v["per_block"] for c, v in curve.items()}}


def overall(sessions):
    """(sessions matched, mean share recovered, minus the worst session's lowest rate): higher is better."""
    shares = [s["share"] or 0.0 for s in sessions.values()]
    return [sum(s["cut"] is not None for s in sessions.values()), round(sum(shares) / len(shares), 4),
            -max(s["lowest_rate"] for s in sessions.values())]


def load_judge(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "judge", None)):
        raise yoke.Refusal("INVALID_REQUEST", f"{path} defines no judge(looks)")
    return mod.judge


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def evaluate(plans, judge, say=print):
    sessions = {}
    for target, p in plans.items():
        blocks = []
        for k in p["blocks"]:
            t = time.monotonic()
            blocks.append(score_block(target, int(k), judge))
            say(f"  {target} block {k}: {time.monotonic() - t:.0f} s", flush=True)
        sessions[target] = session_score(blocks, p["of"])
    return sessions


def _log(name, entry):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def score(path, note="", say=print):
    plans = json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["sessions"]
    started = time.monotonic()
    sessions = evaluate(plans, load_judge(path), say)
    entry = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "candidate": str(path), "sha": _sha(path),
             "note": note, "sessions": sessions, "score": overall(sessions),
             "seconds": round(time.monotonic() - started)}
    _log("trials.jsonl", entry)
    say(json.dumps({"score": entry["score"], **{t: {k: s[k] for k in ("cut", "share", "lowest_rate")}
                                                 for t, s in sessions.items()}}))
    return entry


def final(path, say=print):
    """The sealed blocks, once: refused if any candidate has been scored on them."""
    log = OUT / "sealed.jsonl"
    if log.exists() and log.read_text(encoding="utf-8").strip():
        raise yoke.Refusal("INVALID_REQUEST", f"{log} already holds a sealed result: the sealed blocks are used once")
    p = json.loads((OUT / "sealed_plan.json").read_text(encoding="utf-8"))
    sessions = evaluate({p["target"]: p}, load_judge(path), say)
    entry = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "candidate": str(path), "sha": _sha(path),
             "sessions": sessions}
    _log("sealed.jsonl", entry)
    say(json.dumps(entry["sessions"]))
    return entry


def check(say=print):
    """The production test (onoff.judge) through the scorer, block by block,
    against the matched run's own records of the same blocks: the false
    counts and the three-look statuses at every cut should be equal."""
    plans = json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["sessions"]
    differ = 0
    for target, p in plans.items():
        base = matched.folder(target, p["session"])
        for k in p["blocks"]:
            k = int(k)
            mine = score_block(target, k, onoff.judge)
            rec = json.loads((base / f"block_{k:03d}.json").read_text(encoding="utf-8"))
            theirs_false = {c: len(matched.shared_hits(rec["ours"]["false"][str(c)])) for c in matched.CUTS_OURS}
            theirs_tones = [{c: t["ours"][str(c)]["three_looks"] for c in matched.CUTS_OURS} for t in rec["tones"]]
            same = mine["false"] == theirs_false and mine["tones"] == theirs_tones
            differ += not same
            say(f"{target} block {k}: {'same' if same else 'DIFFERENT'}", flush=True)
    say(f"{differ} block(s) differ")
    return differ


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("plan-sealed")
    p.add_argument("target")
    p.add_argument("--unused-blocks", action="store_true")
    sub.add_parser("cache").add_argument("--sealed", action="store_true")
    sub.add_parser("check")
    s = sub.add_parser("score")
    s.add_argument("candidate")
    s.add_argument("--note", default="")
    sub.add_parser("final").add_argument("candidate")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        plan()
    elif a.cmd == "plan-sealed":
        plan_sealed(a.target, a.unused_blocks)
    elif a.cmd == "cache":
        cache(sealed=a.sealed)
    elif a.cmd == "check":
        sys.exit(1 if check() else 0)
    elif a.cmd == "score":
        score(a.candidate, a.note)
    elif a.cmd == "final":
        final(a.candidate)


if __name__ == "__main__":
    main()
