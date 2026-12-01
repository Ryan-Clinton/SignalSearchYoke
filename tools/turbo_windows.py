"""turboSETI 2.3.2's own method, measured where reading its source was not
enough (docs/method-turboseti.md). Supplementary: the published comparison
(matched.py, tools/turbo_curves.py) and steps 4, 10 and 12 are unchanged.

    python tools/turbo_windows.py reach          the drifts turboSETI searches, seen as it runs
    python tools/turbo_windows.py records        from the matched records: signals past its reach, on its DC channel
    python tools/turbo_windows.py run [--shard i/n]   turboSETI on turbo_checks' 16 blocks again
    python tools/turbo_windows.py tables         what they show (turbo_windows.json)

**run**, for each block (read and planted again with its record's signals):
turboSETI's hits, its events, and where it lost each signal (turbo_checks.stage
with its own two windows: the top-hit window, and the OFF window of
calc_freq_range), beside what turbo_checks found with the windows it had. Its
signals found must be those of turbo_checks' record. And its candidates under
the 19 wrong choices of ON looks on the unplanted block, at each cut, three
ways: from one search at SNR 5 cut to it (as published), the same numbered
afresh, and, at 10 and 30, searched at it. find_events drops an event whose
hits' numbers it has already written, so the numbering alone can change them.

**records**: a planted signal "past its reach" has a drift more than the
matching tolerance over the last drift searched. Its DC channel is the middle
one of the slice, which FindDoppler overwrites by default with its neighbours'
mean, after planting; the reader has by then blanked the coarse channel's own.

Each block's record holds a fingerprint of the code that made it and is made
again if the code differs; `tables` refuses unless the records are exactly the
16 blocks, each made by the code as it stands.

Writes data/analysis/turbo_reach.json, turbo_windows_records.json,
turbo_windows/*.json and turbo_windows.json.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import matched  # noqa: E402
import seti  # noqa: E402
import store  # noqa: E402
import turbo_checks  # noqa: E402
import yoke  # noqa: E402

OUT = yoke.DATA / "analysis"
BLOCKS = OUT / "turbo_windows"
CUTS = (8, 10, 15, 20, 30, 50)
DIRECT = (10, 30)
SESSIONS = ("KIC8462852", "HIP17147", "NGC6946")
CODE = (*turbo_checks.CODE, "tools/turbo_windows.py", "reading.py", "injection.py")
_say = turbo_checks._say


def fingerprint():
    h = hashlib.sha256()
    for f in CODE:
        h.update((ROOT / f).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]

_SEEN = """
import sys, os, json, tempfile
from turbo_seti.find_doppler import find_doppler as fd
seen = []
real = fd.hitsearch
def spy(f, spectrum, a, b, snr, drift, *rest):
    seen.append(float(drift))
    return real(f, spectrum, a, b, snr, drift, *rest)
fd.hitsearch = spy
os.chdir(os.path.dirname(sys.argv[1]))
with tempfile.TemporaryDirectory() as out:
    f = fd.FindDoppler(os.path.basename(sys.argv[1]), max_drift=4.0, snr=5.0, out_dir=out, n_coarse_chan=1, log_level_int=40)
    f.search()
print("SEEN " + json.dumps(seen))
"""


def _headers():
    """{target: (session, the first file's header as the reader has it)}"""
    db = store.connect_readonly()
    kept = {t: store.cadence_files(db, t) for t in SESSIONS}
    db.close()
    return {t: (session, seti.reading.prepare(urls[:1])[0]) for t, (session, urls) in kept.items()}


def reach(say=_say):
    """The drifts turboSETI passes to its hit search at max_drift 4 for each
    session's channel width and spectrum length, on a small synthetic file
    with a tone strong enough that it does not skip the search."""
    seti.need_turboseti()
    work = OUT / "turbo_work" / "reach"
    out = {}
    for target, (session, idx) in _headers().items():
        a = idx["attrs"]
        foff, tsamp, n_t = float(a["foff"]), float(a["tsamp"]), int(idx["shape"][0])
        spectra = np.random.default_rng(12).chisquare(102, size=(n_t, 8192)) * 1e3
        spectra[:, 3000] *= 5
        path = seti.save({"spectra": spectra, "fch1": 2000.0, "foff": foff, "tsamp": tsamp, "tstart": 60000.0,
                          "target": "SYNTH", "first_channel": 0, "coarse_channel": 8192, "nchans": 8192},
                         work / f"{target}.h5")
        done = subprocess.run([str(seti.TURBOSETI_PYTHON), "-I", "-c", _SEEN, str(path.resolve())],
                              capture_output=True, text=True, timeout=1800)
        line = next((x for x in done.stdout.splitlines() if x.startswith("SEEN ")), None)
        if line is None:
            raise yoke.Refusal("INTERNAL_ERROR", f"turboSETI did not run: {done.stderr.strip()[-400:]}")
        seen = json.loads(line[5:])
        step = abs(foff) * 1e6 / ((n_t - 1) * tsamp)
        steps = sorted({round(d / step) for d in seen})
        ours = int(np.floor(turbo_checks.MAX_DRIFT / step + 1e-9))
        out[target] = {"session": session, "channel_hz": abs(foff) * 1e6, "tsamp_s": tsamp, "spectra": n_t,
                       "step_hz_s": step, "calls": len(seen), "distinct_drifts": len(steps),
                       "zero_searched": 0 in steps, "largest_step": max(steps), "smallest_step": min(steps),
                       "largest_hz_s": max(map(abs, seen)), "steps_to_4_hz_s": ours, "every_step_reaches_hz_s": step * ours}
        say(f"{target}: turboSETI searched {len(steps)} distinct drifts in {len(seen)} passes, to "
            f"{out[target]['largest_hz_s']:.4f} Hz/s ({max(steps)} steps); every step to 4 Hz/s would reach "
            f"{step * ours:.4f} ({ours} steps)")
    shutil.rmtree(work, ignore_errors=True)
    yoke.write(OUT / "turbo_reach.json", {"sessions": out, "kind": "measured"}, indent=1, stamp=True)
    return out


def _found(t, c):
    """A matched record's signal found by each pipeline at a cut."""
    c = matched.ck(c)
    return {"ours": t["ours"][c]["three_looks"] == "recovered",
            "turboseti": t["turboseti"][c]["three_looks"] == "recovered" and t["turboseti_on_hits"][c] == 3}


def records(say=_say):
    top = json.loads((OUT / "turbo_reach.json").read_text(encoding="utf-8"))["sessions"]
    out = {}
    for target, (session, idx) in _headers().items():
        a = idx["attrs"]
        fch1, foff, tsamp = float(a["fch1"]), float(a["foff"]), float(a["tsamp"])
        n_t, chunk, nchans = int(idx["shape"][0]), int(idx["chunk_shape"][2]), int(idx["shape"][-1])
        coarse = seti.coarse_width(a, chunk)
        blocks, recs = seti.blocks(idx), {}
        for p in sorted(matched.folder(target, session).glob("block_*.json")):
            r = json.loads(p.read_text(encoding="utf-8"))
            recs[r["block"]] = r
        limit = top[target]["largest_hz_s"] + matched.TOL_DRIFT
        past, on_dc, offsets = [], [], []
        for b, r in recs.items():
            first, last = seti.channels(fch1, foff, nchans, *blocks[b])       # the slice, as read_looks reads it
            middle = first + (last - first) // 2
            off = middle % coarse - coarse // 2
            offsets.append((abs(off), off))
            f_mid, width = fch1 + middle * foff, abs(foff)
            for t in r["tones"]:
                if abs(t["drift"]) > limit:
                    past.append(t)
                for j in matched.TRUE:
                    f0 = t["f_mhz"] + t["drift"] * (r["tstarts"][j] - r["tstarts"][0]) * 86400 / 1e6
                    f1 = f0 + t["drift"] * n_t * tsamp / 1e6
                    if min(f0, f1) - width <= f_mid <= max(f0, f1) + width:
                        on_dc.append(t)
                        break

        def tally(ts):
            return {"signals": len(ts), **{f"{p}_{c}": sum(_found(t, c)[p] for t in ts)
                                           for p in ("ours", "turboseti") for c in (10, 30)}}
        every = [t for r in recs.values() for t in r["tones"]]
        out[target] = {"session": session, "blocks": len(recs), "coarse_channel": coarse, "chunk": chunk,
                       "slice_middle_from_the_coarse_channels_dc": {str(o[1]): offsets.count(o) for o in sorted(set(offsets))}
                       if len(set(offsets)) < 8 else {"same": offsets.count((0, 0)), "nearest": min(offsets)[0],
                                                      "within_8": sum(o[0] <= 8 for o in offsets), "of": len(offsets)}, "all": tally(every),
                       "past_turboseti_reach": {"over_hz_s": limit, **tally(past)},
                       "over_its_last_drift": tally([t for t in every if abs(t["drift"]) > top[target]["largest_hz_s"]]),
                       "largest_planted_drift": max(abs(t["drift"]) for t in every),
                       "crossing_the_slice_middle": tally(on_dc)}
        say(f"{target}: {json.dumps(out[target])}")
    yoke.write(OUT / "turbo_windows_records.json", {"sessions": out, "kind": "measured"}, indent=1, stamp=True)
    return out


def _names(rows):
    return sorted({(r["look"], r["hit_id"], round(r["freq_mhz"], 6)) for r in rows})


def block(target, session, urls, base, b, cls, block_list):
    old = json.loads((OUT / "turbo_checks" / f"{target}_{b:03d}.json").read_text(encoding="utf-8"))
    rec = json.loads((base / f"block_{b:03d}.json").read_text(encoding="utf-8"))
    cad = matched._cadence(seti.read_looks(urls, *block_list[b]), urls)
    if [c["s"]["tstart"] for c in cad] != rec["tstarts"]:
        raise yoke.Refusal("INVALID_REQUEST", f"block {b} read again is not the one recorded")
    ts = rec["tones"]
    work = OUT / "turbo_work" / f"windows_{target}_{b:03d}"
    shutil.rmtree(work, ignore_errors=True)
    looks = {"plain": [dict(c["s"], spectra=c["spectra"]) for c in cad],
             "planted": [dict(p["s"], spectra=p["spectra"]) for p in matched.plant(cad, ts)]}
    paths = {k: [str(seti.save(s, work / k / f"{j}.h5")) for j, s in enumerate(v)] for k, v in looks.items()}
    d = turbo_checks._diag({**paths, "cuts": list(CUTS), "windows": True, "direct_cuts": list(DIRECT)}, work / "diag.json")
    shutil.rmtree(work, ignore_errors=True)
    hits, plain = d["planted"]["hits"], d["plain"]
    s = cad[0]["s"]
    n_t, width = cad[0]["spectra"].shape[0], abs(s["foff"]) * 1e6
    was = 2 * np.ceil(turbo_checks.MAX_DRIFT / (width / (n_t * s["tsamp"]))) * width
    window, off = turbo_checks._window_hz(cad), turbo_checks._off_hz(cad)
    rows, not_same = [], []
    for i, t in enumerate(ts):
        _, t_ft = turbo_checks._t_f(cad, t)
        r = {"s_in": t["s_in"], "drift": t["drift"]}
        for c in turbo_checks.SCORE:
            cf = str(float(c))
            ok, st = turbo_checks._turbo_found(t_ft, t["drift"], d["planted"]["events"][cf],
                                               plain["cut"][turbo_checks.TRUE_KEY][cf], hits, c)
            if ok != (c in old["rows"][i]["found"]["turbo"]):
                not_same.append([i, c])
            r[f"stage_{c}"] = turbo_checks.stage(t_ft, t["drift"], hits, ok, st, c, window, off)
            r[f"was_{c}"] = old["rows"][i][f"stage_{c}"]
            if r[f"stage_{c}"] and "no event" in r[f"stage_{c}"]:
                r[f"detail_{c}"] = why(t_ft, t["drift"], hits, c, off, cad)
        rows.append(r)
    wrong = [k for k in plain["cut"] if k != turbo_checks.TRUE_KEY]
    false = {str(c): {how: len(matched.shared_hits({k: matched._turbo_kept(plain[how][k][str(float(c))]) for k in wrong}))
                      for how in ("cut", "renumbered")} for c in CUTS}
    for c in DIRECT:
        false[str(c)]["direct"] = len(matched.shared_hits({k: matched._turbo_kept(plain["direct"][str(float(c))][k])
                                                           for k in wrong}))
    return {"target": target, "session": session, "block": b, "class": cls, "code": fingerprint(), "rows": rows,
            "found_not_as_turbo_checks": not_same, "windows_hz": {"top_hit": window, "top_hit_was": float(was), "off": off},
            "false": false, "direct_tables_are_the_renumbered": plain["direct_tables_same"],
            "direct_events_are_the_renumbered": {str(c): all(
                _names(plain["direct"][str(float(c))][k]) == _names(plain["renumbered"][k][str(float(c))])
                for k in plain["cut"]) for c in DIRECT}, "kind": "measured"}


def why(t_ft, drift, hits, cut, off_hz, cad):
    """For a signal with a matching hit in each ON look, not all of any look's
    vetoed, and no event of its own: find_events' following of every first ON
    look hit it could start from (over the cut, no OFF hit in the OFF window).
    A seed is followed when each later ON look holds such a hit within its
    window: its frequency projected along its own drift, +-|its drift| x twice
    the look's length."""
    obs = cad[0]["spectra"].shape[0] * cad[0]["s"]["tsamp"]
    dt = {j: (cad[j]["s"]["tstart"] - cad[0]["s"]["tstart"]) * 86400 for j in matched.TRUE}

    def clear(h):
        return not any(abs((x["freq_mhz"] - h["freq_mhz"]) * 1e6) < off_hz and x["snr"] > cut
                       for o in (1, 3, 5) for x in hits[o])
    over = {j: [h for h in hits[j] if h["snr"] > cut and clear(h)] for j in matched.TRUE}

    def reached(h):
        half = abs(h["drift_hz_s"]) * 2 * obs
        return {j: [x for x in over[j] if abs((x["freq_mhz"] - h["freq_mhz"] - h["drift_hz_s"] * dt[j] / 1e6) * 1e6) < half]
                for j in matched.TRUE[1:]}
    own = turbo_checks._match(over[0], t_ft[0], drift, cut)
    seeds = []
    for h in own:
        got = reached(h)
        seeds.append({"drift": h["drift_hz_s"], "window_hz": abs(h["drift_hz_s"]) * 2 * obs,
                      "followed": {str(j): bool(x) for j, x in got.items()}})
    # Any other seed of the block, followed into each later ON look, whose hits there include one of the signal's.
    others = 0
    for h in over[0]:
        if h in own:
            continue
        got = reached(h)
        if all(got.values()) and any(turbo_checks._match(got[j], t_ft[j], drift, cut) for j in got):
            others += 1
    ok = sum(all(s["followed"].values()) for s in seeds)
    return {"seeds": seeds, "own_seeds_followed": ok, "other_seeds_reaching_it": others,
            "cause": "followed into each ON look; its rows left out (TopHitNum already written)" if ok else
            "no seed of its own followed: no hit in the window in a later ON look"}


def problem(r, target, b):
    """Why a block's record is not this block's by the code as it stands, or None."""
    if (r.get("target"), r.get("block")) != (target, b):
        return f"{target} {b}: the record is of {r.get('target')} {r.get('block')}"
    if r.get("code") != fingerprint():
        return f"{target} {b}: made by other code ({r.get('code')}, now {fingerprint()})"
    if len(r["rows"]) != 110:
        return f"{target} {b}: {len(r['rows'])} signals"
    return None


def expected():
    return {f"{t}_{b:03d}.json": (t, b) for t in turbo_checks.SESSIONS for b in turbo_checks._picks(t)[4]}


def read_blocks(want, folder):
    """The records of exactly the wanted blocks {name: (target, block)}, or a refusal naming what is wrong."""
    there = {p.name for p in folder.glob("*.json")}
    wrong = [f"{n} missing" for n in sorted(want.keys() - there)] + [f"{n} not one of them" for n in sorted(there - want.keys())]
    rs = []
    for n in sorted(want.keys() & there):
        rs.append(json.loads((folder / n).read_text(encoding="utf-8")))
        wrong += [x for x in [problem(rs[-1], *want[n])] if x]
    if wrong:
        raise yoke.Refusal("INVALID_REQUEST", "; ".join(wrong))
    return rs


def run(shard=(0, 1), say=_say):
    k = -1
    for target in turbo_checks.SESSIONS:
        session, urls, base, chosen, picks = turbo_checks._picks(target)
        block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
        for b in picks:
            k += 1
            path = BLOCKS / f"{target}_{b:03d}.json"
            if k % shard[1] != shard[0] or yoke.whole(path, lambda r, t=target, b=b: not problem(r, t, b)):
                continue
            r = block(target, session, urls, base, b, chosen[b], block_list)
            path.parent.mkdir(parents=True, exist_ok=True)
            yoke.write(path, r, indent=1, stamp=True)
            say(f"{target} {b}: not as before {r['found_not_as_turbo_checks']}; false at 30 {r['false']['30']}, at 10 "
                f"{r['false']['10']}")


def tables(say=_say):
    rs = read_blocks(expected(), BLOCKS)
    out = {"blocks": len(rs), "signals": sum(len(r["rows"]) for r in rs),
           "found_not_as_turbo_checks": sum(len(r["found_not_as_turbo_checks"]) for r in rs),
           "windows_hz": {r["target"]: r["windows_hz"] for r in rs}, "stages": {}, "moved": {}, "no_event": {}, "false": {}, "code": fingerprint(),
           "seeds": {str(c): {"signals": 0, "own_seeds": 0, "own_seeds_followed": 0, "other_seeds_reaching": 0}
                     for c in turbo_checks.SCORE},
           "blocks_with_another_false_count": {str(c): {how: sum(r["false"][str(c)][how] != r["false"][str(c)]["cut"] for r in rs)
                                                        for how in rs[0]["false"][str(c)] if how != "cut"} for c in CUTS},
           "direct_tables_are_the_renumbered": {str(c): all(all(r["direct_tables_are_the_renumbered"][str(float(c))])
                                                            for r in rs) for c in DIRECT},
           "direct_events_are_the_renumbered": {str(c): sum(r["direct_events_are_the_renumbered"][str(c)] for r in rs)
                                                for c in DIRECT}}
    for c in turbo_checks.SCORE:
        st, mv, ne = {}, {}, {}
        for r in (x for b in rs for x in b["rows"]):
            new, was = r[f"stage_{c}"] or "found", r[f"was_{c}"] or "found"
            st[new] = st.get(new, 0) + 1
            if new != was:
                mv[f"{was} -> {new}"] = mv.get(f"{was} -> {new}", 0) + 1
            if f"detail_{c}" in r:
                d, s = r[f"detail_{c}"], out["seeds"][str(c)]
                ne[d["cause"]] = ne.get(d["cause"], 0) + 1
                s["signals"] += 1
                s["own_seeds"] += len(d["seeds"])
                s["own_seeds_followed"] += d["own_seeds_followed"]
                s["other_seeds_reaching"] += d["other_seeds_reaching_it"]
        out["stages"][str(c)], out["moved"][str(c)], out["no_event"][str(c)] = st, mv, ne
    for t in turbo_checks.SESSIONS:
        mine = [r for r in rs if r["target"] == t]
        out["false"][t] = {str(c): {how: sum(r["false"][str(c)][how] for r in mine) for how in mine[0]["false"][str(c)]}
                           for c in CUTS}
    out["kind"] = "measured"
    yoke.write(OUT / "turbo_windows.json", out, indent=1, stamp=True)
    say(json.dumps(out, indent=1))
    return out


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "run":
        i, n = (int(x) for x in sys.argv[3].split("/")) if "--shard" in sys.argv else (1, 1)
        run((i - 1, n))
    elif what in ("reach", "records", "tables"):
        {"reach": reach, "records": records, "tables": tables}[what]()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
