"""BLISS's flag counter, measured on the comparison (docs/method-bliss.md).
Supplementary: the published comparison (matched.py, tools/bliss_curves.py)
and its records are unchanged and only read.

    python tools/bliss_flags.py synthetic      the counter around 255 and 256, on lines of known width (GPU and CPU)
    python tools/bliss_flags.py grid           BLISS's drifts and this search's, from the sessions' own headers
    python tools/bliss_flags.py run [--shard i/n]    every block of the 2017 comparison
    python tools/bliss_flags.py tables         what they show
    python tools/bliss_flags.py restamp        records of 97b5fe5 to today's fingerprint (see below)

BLISS counts a line's flagged samples in 8 bits (tools/bliss/flag_counts.py),
so a count from 256 on wraps, and its hit filter then drops a hit it should
keep. **run** reads each of step 4's 121 blocks again and plants its signals
again, as matched.add_bliss_judge does (the same checks), runs the pinned
BLISS once, and takes each hit twice: as its filter decides (as published) and
as the same filter would with the whole count. Both go through this search's
cadence test, every choice of ON looks (the hits found at S/N 5), and through
BLISS's event stage (its own hits at each of NATIVE_CUTS). The published half
must equal the published records exactly (hits, candidates, every planted
signal), or the block is refused. So the two halves differ by the counter
alone.

Each block's record holds a fingerprint of the code that measured it
(`fingerprint`: CODE, with this file's TABLES_ONLY functions left out) and is
made again if that differs. `tables` refuses unless it has every block by the
measuring code as it stands, with BLISS's pins in both runs' provenance, and
with its published half equal to the published records as they are read now
(`differs`, again). Its summary also records the fingerprint of the code that
summed it (SUMMARY). **restamp** moves records made under the whole-file
fingerprint used until 97b5fe5 (MEASURED_AT) to this one, only where git shows
that commit's measuring code to be today's; the old fingerprint is kept as
code_was.

Runs BLISS in WSL as matched.py does (SSY_BLISS_DISTRO, SSY_BLISS_PYTHON,
SSY_BLISS_LD_PATH). Writes data/analysis/bliss_flags*.json and bliss_flags/.
"""
import hashlib
import itertools
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import independent  # noqa: E402
import matched  # noqa: E402
import matched_tables  # noqa: E402
import seti  # noqa: E402
import store  # noqa: E402
import yoke  # noqa: E402

TARGET = "KIC8462852"
SESSIONS = ("KIC8462852", "HIP17147", "NGC6946")
OUT = yoke.DATA / "analysis"
BLOCKS = OUT / "bliss_flags"
WAYS = ("kept", "kept_whole")           # as the pinned filter decides; with the whole count
NATIVE_CUTS = (10.0, 30.0, 100.0)       # BLISS's event stage on the unplanted block; planted at 10 only
CODE = ("tools/bliss_flags.py", "tools/bliss/flag_counts.py", "tools/bliss_curves.py", "tools/bliss/bliss_events.py",
        "onoff.py", "searching.py", "matched.py", "measure.py", "injection.py", "seti.py", "reading.py")
TONE_KEYS = ("f_mhz", "drift", "s_in")
# Functions of this file that only sum records: left out of the measuring fingerprint
TABLES_ONLY = ("_records", "_bin", "tables", "whole_fingerprint", "fingerprint", "summary_fingerprint",
               "_source_at", "restamp", "main")
# The code that sums the records into bliss_flags.json
SUMMARY = ("tools/bliss_flags.py", "matched_tables.py", "independent.py", "matched.py")
# Records measured before measure_fingerprint, by the whole-file fingerprint: {that fingerprint: its commit}.
# Accepted only while measure_fingerprint of that commit's files equals today's.
MEASURED_AT = {"d3a5b55b8ccdbd16": "97b5fe5"}


def _say(*a, **k):
    print(*a, flush=True)


def whole_fingerprint(read=None):
    """The whole files of CODE (how records were fingerprinted until MEASURED_AT's commit)."""
    read = read or (lambda f: (ROOT / f).read_bytes())
    h = hashlib.sha256()
    for f in CODE:
        h.update(read(f).replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def fingerprint(read=None):
    """CODE, with this file's docstring, its TABLES_ONLY functions and the
    names above left out: what decides a block's record."""
    import ast
    read = read or (lambda f: (ROOT / f).read_bytes())
    h = hashlib.sha256()
    for f in CODE:
        b = read(f).replace(b"\r\n", b"\n")
        if f == "tools/bliss_flags.py":
            body = [n for n in ast.parse(b.decode("utf-8")).body[1:]
                    if not (isinstance(n, ast.FunctionDef) and n.name in TABLES_ONLY)
                    and not (isinstance(n, ast.Assign) and any(getattr(t, "id", None) in
                             ("TABLES_ONLY", "SUMMARY", "MEASURED_AT") for t in n.targets))]
            b = "\n".join(ast.dump(n) for n in body).encode()
        h.update(b)
    return h.hexdigest()[:16]


def summary_fingerprint():
    h = hashlib.sha256()
    for f in SUMMARY:
        h.update((ROOT / f).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def _source_at(commit):
    def read(f):
        return subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{f}"], check=True,
                              capture_output=True).stdout
    return read


def restamp(say=_say):
    """Records made under MEASURED_AT's whole-file fingerprints, moved to
    today's measuring fingerprint where that commit's measuring code is
    today's (from git); refused otherwise."""
    now, moved = fingerprint(), 0
    for old, commit in MEASURED_AT.items():
        read = _source_at(commit)
        if whole_fingerprint(read) != old:
            raise yoke.Refusal("INVALID_REQUEST", f"{commit}'s files do not give {old}")
        if fingerprint(read) != now:
            raise yoke.Refusal("INVALID_REQUEST", f"the measuring code has changed since {commit}: run again")
        for p in sorted(BLOCKS.glob("block_*.json")):
            r = json.loads(p.read_text(encoding="utf-8"))
            if r.get("code") == old:
                r.update(code=now, code_was=old)
                yoke.write(p, r, indent=None)
                moved += 1
    say(f"{moved} records moved to {now}")
    return moved


def _tool(out, *args):
    python, ld = matched.bliss_where()
    done = subprocess.run(["wsl", "-d", matched.BLISS_DISTRO, "--", "env", f"LD_LIBRARY_PATH={ld}", python,
                           matched._wsl_path(ROOT / "tools" / "bliss" / "flag_counts.py"), args[0],
                           matched._wsl_path(out), *args[1:]], capture_output=True, text=True, timeout=4 * 3600)
    if done.returncode:
        raise yoke.Refusal("INTERNAL_ERROR", f"flag_counts.py failed: {(done.stderr or done.stdout).strip()[-400:]}")
    return json.loads(Path(out).read_text(encoding="utf-8"))


# --- the counter itself -------------------------------------------------------

def synthetic(say=_say):
    work = OUT / "bliss_flags_work"
    work.mkdir(parents=True, exist_ok=True)
    try:
        rec = _tool(work / "synthetic.json", "synthetic")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    matched._check_pins(rec["provenance"])
    yoke.write(OUT / "bliss_flags_synthetic.json", dict(rec, kind="measured"), indent=1, stamp=True)
    for dev in ("cuda:0", "cpu"):
        hit = [c for c in rec[dev]["cases"] if c["hit"] and c["hit"]["channel"] == c["channel"]]
        say(f"{dev}: {len(hit)} of {len(rec[dev]['cases'])} lines found where they are; the filter keeps "
            f"{sum(c['hit']['kept'] for c in hit)}, with the whole count {sum(c['hit']['kept_whole'] for c in hit)}")
    return rec


# --- the drifts searched ------------------------------------------------------

def _round(x):
    return math.copysign(math.floor(abs(x) + 0.5), x)


def bliss_grid(foff_mhz, tsamp, n_t, low=-4.0, high=4.0):
    """compute_drifts (integrate_drifts.cpp) in doubles, as it computes: the
    drifts in Hz/s."""
    unit = foff_mhz * 1e6 / ((n_t - 1) * tsamp)
    lo, hi = _round(low / unit) * unit, _round(high / unit) * unit
    number = abs((hi - lo) / unit)
    out, i = [], 0
    while i < number:
        out.append(lo + i * abs(unit))
        i += 1
    return out, number


def grid(say=_say):
    """Each session's drifts from its first file's header. The GPU keeps no
    peak whose neighbourhood (distance 7: -7 to +6 drifts of it) runs off the
    plane's drifts, so the last drifts can't hold one."""
    db = store.connect_readonly()
    kept = {t: store.cadence_files(db, t) for t in SESSIONS}
    db.close()
    out = {}
    for target, (session, urls) in kept.items():
        idx = seti.reading.prepare(urls[:1])[0]
        foff, tsamp, n_t = float(idx["attrs"]["foff"]), float(idx["attrs"]["tsamp"]), int(idx["shape"][0])
        drifts, number = bliss_grid(foff, tsamp, n_t)
        step = abs(foff) * 1e6 / ((n_t - 1) * tsamp)
        ours = int(np.floor(4.0 / step + 1e-9))
        peaks = drifts[7:len(drifts) - 6]
        widths = [max(1, int(_round(abs(d) * tsamp / (abs(foff) * 1e6)))) for d in drifts]
        base = matched.folder(target, session)
        tones = [t["drift"] for p in sorted(base.glob("block_*.json"))
                 for t in json.loads(p.read_text(encoding="utf-8"))["tones"]]
        past = [d for d in tones if d > peaks[-1] + matched.TOL_DRIFT or d < peaks[0] - matched.TOL_DRIFT]
        out[target] = {
            "session": session, "channel_hz": abs(foff) * 1e6, "tsamp_s": tsamp, "spectra": n_t, "step_hz_s": step,
            "bliss": {"number_computed": number, "drifts": len(drifts), "first_hz_s": drifts[0], "last_hz_s": drifts[-1],
                      "first_peak_hz_s": peaks[0], "last_peak_hz_s": peaks[-1], "peak_drifts": len(peaks),
                      "largest_box": max(widths)},
            "ours": {"drifts": 2 * ours + 1, "last_hz_s": ours * step,
                     "largest_box": max(1, math.ceil(ours / (n_t - 1) - 1e-9))},
            "box_differs_at": sum(w != max(1, math.ceil(abs(round(d / step)) / (n_t - 1) - 1e-9))
                                  for d, w in zip(drifts, widths)),
            "counter_can_wrap_from_hz_s": min((abs(d) for d, w in zip(drifts, widths) if w * n_t > 255), default=None),
            "planted": len(tones), "planted_past_peaks": len(past),
            "planted_where_it_can_wrap": sum(abs(d) >= 15.5 * (n_t - 1) * step for d in tones)}
        say(f"{target}: {json.dumps(out[target])}")
    yoke.write(OUT / "bliss_flags_grid.json", {"sessions": out, "kind": "measured"}, indent=1, stamp=True)
    return out


# --- the comparison's blocks --------------------------------------------------

def _hits(rec, way, cut):
    return {"hits": {str(float(cut)): [[h for h in look if h[way]] for look in rec["hits"][str(float(cut))]]}}


def _rows(rec, way, ons, cut):
    return next(e["rows"] for e in rec["events"] if e["which"] == way and tuple(e["as_on"]) == tuple(ons)
                and e["cut"] == cut)


def _judge(cad, cad_p, plain, planted, way):
    """This search's cadence test on the hits found at S/N 5: (false
    candidates by cut and wrong choice, true_plain, true_planted)."""
    searched = matched._bliss_searched(cad, _hits(plain, way, matched.BLISS_HIT_CUT))
    false, true_plain = {}, {}
    caches = [{} for _ in range(6)]
    for ons in itertools.combinations(range(6), 3):
        for cut in matched.CUTS_OURS:
            looks, events, order = matched.our_events(cad, searched, ons, cut, caches)
            kept = matched._our_kept(looks, events, order)
            if ons == matched.TRUE:
                true_plain[matched.ck(cut)] = kept
            else:
                false.setdefault(matched.ck(cut), {})[str(ons)] = kept
            for lk in looks:
                lk.flat = None
    true_planted = matched._ours_true(cad_p, matched._bliss_searched(cad_p, _hits(planted, way, matched.BLISS_HIT_CUT)))
    return false, true_plain, true_planted


def _changed(rec):
    """The hits whose keeping the counter changes, by cut and look."""
    return {c: [[{k: h[k] for k in ("freq_mhz", "drift_hz_s", "snr", "samples", "flagged", "counted")}
                 for h in look if h["kept"] != h["kept_whole"]] for look in v] for c, v in rec["hits"].items()}


def _plain(x):
    """As JSON gives it back (tuples to lists, keys to strings)."""
    return json.loads(json.dumps(x))


def one(rec, cad, work):
    paths = [seti.save(c["s"], work / "plain" / f"{j}.h5") for j, c in enumerate(cad)]
    wsl = [matched._wsl_path(p) for p in paths]
    cuts = ",".join(str(c) for c in (matched.BLISS_HIT_CUT, *NATIVE_CUTS))
    plain = _tool(work / "plain.json", "looks", cuts, "all", *wsl)
    shutil.rmtree(work / "plain", ignore_errors=True)
    looks_p = matched.plant(cad, rec["tones"])
    cad_p = [dict(c, spectra=x["spectra"]) for c, x in zip(cad, looks_p)]
    paths = [seti.save(dict(c["s"], spectra=c["spectra"]), work / "planted" / f"{j}.h5") for j, c in enumerate(cad_p)]
    planted = _tool(work / "planted.json", "looks", f"{matched.BLISS_HIT_CUT},10.0", "true",
                    *[matched._wsl_path(p) for p in paths])
    matched._check_pins(plain["provenance"], planted["provenance"])
    out = {"provenance": {"plain": plain["provenance"], "planted": planted["provenance"]},
           "changed": {"plain": _changed(plain), "planted": _changed(planted)},
           "hits": {w: {"plain": {c: [sum(h[w] for h in look) for look in v] for c, v in plain["hits"].items()},
                        "planted": {c: [sum(h[w] for h in look) for look in v] for c, v in planted["hits"].items()}}
                    for w in WAYS},
           "ways": {}}
    t_f = [{j: matched.where(cad, t, j)[1] for j in matched.TRUE} for t in rec["tones"]]
    for way in WAYS:
        false, tp, tplanted = _judge(cad, cad_p, plain, planted, way)
        judged = [{matched.ck(c): matched._status(f, t["drift"], tplanted[str(c)], tp[matched.ck(c)])
                   for c in matched.CUTS_OURS} for f, t in zip(t_f, rec["tones"])]
        native = [matched._status(f, t["drift"], matched._bliss_kept(_rows(planted, way, matched.TRUE, 10.0)),
                                  matched._bliss_kept(_rows(plain, way, matched.TRUE, 10.0)))
                  for f, t in zip(t_f, rec["tones"])]
        pl = _hits(planted, way, 10.0)
        on_hits = [matched._bliss_on_hits(pl, f, t["drift"], 10) for f, t in zip(t_f, rec["tones"])]
        nfalse = {matched.ck(c): {str(ons): matched._bliss_kept(_rows(plain, way, ons, c))
                                  for ons in itertools.combinations(range(6), 3) if ons != matched.TRUE}
                  for c in NATIVE_CUTS}
        out["ways"][way] = _plain({"false": false, "true_plain": tp, "judged": judged, "native_10": native,
                                   "native_on_hits_10": on_hits, "native_false": nfalse})
    return out


def differs(new, judged, native):
    """Where the published half of a block differs from the published records
    ([] when nowhere)."""
    a, bad = new["ways"]["kept"], []
    if new["hits"]["kept"]["plain"]["5.0"] != judged["hits"]["plain"]:
        bad.append("hits at 5, unplanted")
    if new["hits"]["kept"]["planted"]["5.0"] != judged["hits"]["planted"]:
        bad.append("hits at 5, planted")
    for c in (10, 30, 100):
        if new["hits"]["kept"]["plain"][f"{c}.0"] != native["hits_plain"][f"{c}.0"]:
            bad.append(f"hits at {c}, unplanted")
        if a["native_false"][str(c)] != native["false"][str(c)]:
            bad.append(f"BLISS's events at {c}")
    if a["false"] != judged["false"]:
        bad.append("the cadence test's false candidates")
    if a["true_plain"] != judged["true_plain"]:
        bad.append("the cadence test's true choice")
    if a["judged"] != [t["judged"] for t in judged["tones"]]:
        bad.append("planted signals through the cadence test")
    if a["native_10"] != [t["bliss"]["10"] for t in native["tones"]]:
        bad.append("planted signals through BLISS's event stage")
    if a["native_on_hits_10"] != [t["bliss_on_hits"]["10"] for t in native["tones"]]:
        bad.append("planted signals' matching hits")
    return bad


def _published(session, block):
    j = json.loads((matched.judge_folder(TARGET, session) / f"block_{block:03d}.json").read_text(encoding="utf-8"))
    n = json.loads((matched.bliss_folder(TARGET, session) / f"block_{block:03d}.json").read_text(encoding="utf-8"))
    return j, n


def run(shard=(0, 1), only=None, say=_say):
    db = store.connect_readonly()
    session, urls = store.cadence_files(db, TARGET)
    db.close()
    base = matched.folder(TARGET, session)
    BLOCKS.mkdir(parents=True, exist_ok=True)
    lock = matched._run_lock(BLOCKS / f"run_{shard[0]}.lock")  # noqa: F841 -- held until the process ends
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    work = OUT / f"bliss_flags_work_{shard[0]}"
    code = fingerprint()
    recs = sorted(base.glob("block_*.json"))
    if only:
        recs = [p for p in recs if int(p.stem.split("_")[1]) in only]
    for i, p in enumerate(recs):
        if i % shard[1] != shard[0]:
            continue
        out = BLOCKS / p.name
        if out.exists() and json.loads(out.read_text(encoding="utf-8")).get("code") == code:
            continue
        started = time.monotonic()
        rec = json.loads(p.read_text(encoding="utf-8"))
        cad = matched._cadence(seti.read_looks(urls, *block_list[rec["block"]]), urls)
        if [c["s"]["tstart"] for c in cad] != rec["tstarts"]:
            raise yoke.Refusal("INVALID_REQUEST", f"block {rec['block']} read again is not the one recorded")
        moved = [t["f_mhz"] for t in rec["tones"] if round(matched.where(cad, t, 0)[1], 6) != t["f_mhz"]]
        if moved:
            raise yoke.Refusal("INVALID_REQUEST", f"block {rec['block']}: signals not where recorded: {moved[:3]}")
        shutil.rmtree(work, ignore_errors=True)
        try:
            new = one(rec, cad, work)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        bad = differs(new, *_published(session, rec["block"]))
        if bad:
            raise yoke.Refusal("INTERNAL_ERROR", f"block {rec['block']}: not the published result: {'; '.join(bad)}")
        a, b = (new["ways"][w]["judged"] for w in WAYS)
        new.update(block=rec["block"], **{"class": rec["class"]}, code=code, published_repeated=True,
                   tones=[{k: t[k] for k in TONE_KEYS} for t in rec["tones"]], s=round(time.monotonic() - started, 1),
                   finished_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        yoke.write(out, new, indent=None)
        got = [sum(t["30"]["three_looks"] == "recovered" for t in x) for x in (a, b)]
        say(f"block {rec['block']} ({rec['class']}): published repeated; found at 30 {got[0]}, with whole counts "
            f"{got[1]}; hits changed planted {sum(map(len, new['changed']['planted']['5.0']))}, unplanted "
            f"{sum(map(len, new['changed']['plain']['5.0']))}; {new['s']} s")


def _records():
    db = store.connect_readonly()
    session, _ = store.cadence_files(db, TARGET)
    db.close()
    _, meta, recs = matched_tables.load(TARGET)
    want = {r["block"] for r in recs}
    got = {}
    for p in sorted(BLOCKS.glob("block_*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        got[r["block"]] = r
    code = fingerprint()
    bad = [b for b, r in got.items() if r.get("code") != code or r.get("published_repeated") is not True]
    if set(got) != want or bad:
        raise yoke.Refusal("INVALID_REQUEST", f"the records are not the comparison's {len(want)} blocks by this code: "
                           f"missing {sorted(want - set(got))}, extra {sorted(set(got) - want)}, other code {sorted(bad)}")
    by_block = {r["block"]: r for r in recs}
    config, jconfig = matched.bliss_config(), matched.bliss_judge_config()
    for b, r in sorted(got.items()):
        pv = r.get("provenance") or {}
        matched._check_pins(pv.get("plain"), pv.get("planted"))
        j, n = _published(session, b)
        wrong = matched.bliss_record_problems(n, config) + matched.bliss_record_problems(j, jconfig)
        if [{k: t[k] for k in TONE_KEYS} for t in by_block[b]["tones"]] != r.get("tones"):
            wrong.append("planted signals not the block's")
        wrong += differs(r, j, n)
        if wrong:
            raise yoke.Refusal("INVALID_REQUEST", f"block {b}: not the published result: {'; '.join(wrong)}")
    return session, meta, recs, got


def _bin(d):
    d = abs(d)
    return "0-0.15" if d < 0.15 else "0.15-0.5" if d < 0.5 else "0.5-1" if d < 1 else "1-2" if d < 2 else \
        "2-2.378" if d < 2.378 else "2.378-3" if d < 3 else "3-4"


def tables(say=_say):
    session, meta, recs, got = _records()
    total = meta["of"]["clean"] + meta["of"]["crowded"]
    weights = {c: meta["of"][c] / total for c in ("clean", "crowded")}
    out = {"target": TARGET, "session": session, "blocks": len(got), "ways": {}}

    def found(way, cut):
        return {(b, i): t[matched.ck(cut)]["three_looks"] == "recovered"
                for b, r in got.items() for i, t in enumerate(r["ways"][way]["judged"])}
    ours = {(r["block"], i): t["ours"]["30"]["three_looks"] == "recovered"
            for r in recs for i, t in enumerate(r["tones"])}
    drift = {(b, i): t["drift"] for b, r in got.items() for i, t in enumerate(r["tones"])}
    s_in = {(b, i): t["s_in"] for b, r in got.items() for i, t in enumerate(r["tones"])}
    for way in WAYS:
        rng = np.random.default_rng(1)
        curve = {matched.ck(c): matched_tables._rate(
            recs, lambda r, c=c: matched_tables.distinct(r, got[r["block"]]["ways"][way]["false"].get(matched.ck(c), {}),
                                                         "shared hits"), weights, rng) for c in matched.CUTS_OURS}
        m = matched_tables._matched_cut(curve)
        nat = {matched.ck(c): matched_tables._rate(
            recs, lambda r, c=c: matched_tables.distinct(r, got[r["block"]]["ways"][way]["native_false"][matched.ck(c)],
                                                         "shared hits"), weights, rng) for c in NATIVE_CUTS}
        w = {"matched": m, "false_a_block": {c: v["per_block"] for c, v in curve.items()},
             "false_interval": {c: v["interval"] for c, v in curve.items()},
             "native_false_a_block": {c: v["per_block"] for c, v in nat.items()},
             "found": {matched.ck(c): sum(found(way, c).values()) for c in matched.CUTS_OURS},
             "native_found_10": sum(t["three_looks"] == "recovered" for r in got.values()
                                    for t in r["ways"][way]["native_10"]),
             "native_three_hits_10": sum(n == 3 for r in got.values() for n in r["ways"][way]["native_on_hits_10"])}
        g = found(way, 30)
        by = {}
        for k in g:
            by.setdefault(k[0], []).append((ours[k], g[k]))
        pb = independent._paired(list(by.values()))
        w["against_ours_30"] = {"both": pb["both"], "ours_only": pb["first_only"], "bliss_hits_only": pb["second_only"],
                                "difference": pb["difference"], "interval": pb["interval"], "how": pb["how"]}
        w["found_30_by_drift"] = {}
        for k in g:
            x = w["found_30_by_drift"].setdefault(_bin(drift[k]), [0, 0])
            x[0] += 1
            x[1] += g[k]
        out["ways"][way] = w
    a, b = (found(w, 30) for w in WAYS)
    na, nb = ({(bl, i): t["three_looks"] == "recovered" for bl, r in got.items()
               for i, t in enumerate(r["ways"][w]["native_10"])} for w in WAYS)
    gain = [k for k in a if b[k] and not a[k]]
    out["found_30_gained"] = len(gain)
    out["found_30_lost"] = sum(a[k] and not b[k] for k in a)
    out["gained_by_s_in"] = {str(s): sum(s_in[k] == s for k in gain) for s in sorted({s_in[k] for k in gain})}
    out["gained_drifts"] = [round(min((abs(drift[k]) for k in gain), default=0), 3),
                            round(max((abs(drift[k]) for k in gain), default=0), 3)]
    out["native_10_gained"] = sum(nb[k] and not na[k] for k in na)
    out["native_10_lost"] = sum(na[k] and not nb[k] for k in na)
    out["hits_changed"] = {part: {c: sum(len(x) for r in got.values() for x in r["changed"][part][c])
                                  for c in next(iter(got.values()))["changed"][part]} for part in ("plain", "planted")}
    out["hits_changed_other_way"] = sum(h["counted"] >= h["flagged"] for r in got.values() for part in ("plain", "planted")
                                        for v in r["changed"][part].values() for look in v for h in look)
    out["hits_in_all"] = {way: {part: sum(sum(v) for r in got.values() for v in [r["hits"][way][part]["5.0"]])
                                for part in ("plain", "planted")} for way in WAYS}
    yoke.write(OUT / "bliss_flags.json", dict(out, code=fingerprint(), summary_code=summary_fingerprint(),
                                                      kind="measured"), indent=1, stamp=True)
    say(json.dumps(out, indent=1))
    return out


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    what = a[0] if a else "tables"
    try:
        if what == "run":
            shard = tuple(int(x) for x in a[a.index("--shard") + 1].split("/")) if "--shard" in a else (0, 1)
            only = {int(x) for x in a[a.index("--blocks") + 1].split(",")} if "--blocks" in a else None
            run(shard, only)
        else:
            {"synthetic": synthetic, "grid": grid, "tables": tables, "restamp": restamp}[what]()
    except yoke.Refusal as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
