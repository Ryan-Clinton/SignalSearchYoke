"""The port of BLISS's event stage (tools/bliss/bliss_events.py) in BLISS's own
arithmetic, against the port as the comparison ran it (docs/method-bliss.md).
Supplementary: nothing recorded is changed.

    python tools/bliss_event_precision.py run [--blocks 35,129,49,139] [--cuts 10,30]
    python tools/bliss_event_precision.py wsl OUT.json CUTS F0.h5 ... F5.h5     (in BLISS's environment)

event_search.cpp works its distance out in doubles with its weights and eps
held as floats, returns it as a float, adds the OFF distances up in floats and
compares floats with 50. The port uses doubles throughout. `distance_float` and
`event_search_float` are the original's arithmetic, so the two can differ where
a distance falls within a float's rounding of 50, or where two hits' distances
are equal as floats and not as doubles.

**run** reads each block again, finds BLISS's hits at each cut as the
comparison did, and runs both over the 20 choices of ON looks, in the fixed
order and in three seeded orders, comparing every event's member hits.
"""
import itertools
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "bliss"))
import bliss_events  # noqa: E402

F = np.float32
W_FREQ, W_DRIFT, EPS = float(F(0.01)), float(F(10.0)), float(F(1e-8))
MATCH = F(50.0)


def distance_float(a, b):
    """distance_func of event_search.cpp for hits or arrays of hits a and b
    (dicts of the fields), as it returns it: a float. The weight of the S/N
    difference is zero."""
    da, db = a["drift_rate_Hz_per_sec"], b["drift_rate_Hz_per_sec"]
    drift = np.abs(da - db) / (EPS + da * da + db * db)
    first = np.minimum(a["start_time_sec"], b["start_time_sec"])
    last = np.maximum(a["start_time_sec"] + b["duration_sec"], b["start_time_sec"] + b["duration_sec"])
    mid = (last + first) / 2
    fa = a["start_freq_MHz"] * 1e6 + da * (mid - a["start_time_sec"])
    fb = b["start_freq_MHz"] * 1e6 + db * (mid - b["start_time_sec"])
    return F(W_FREQ * np.abs(fa - fb) + W_DRIFT * (drift * drift))


def _arrays(hits):
    return {k: np.array([h[k] for h in hits], dtype=np.float64) for k in bliss_events.FIELDS}


def event_search_float(on_scans, off_scans):
    """The events as event_search.cpp makes them: lists of member hits."""
    on_hits = [list(h) for _, _, h in on_scans]
    on_arr = [_arrays(h) for h in on_hits]
    alive = [np.ones(len(h), dtype=bool) for h in on_hits]
    off_arr = [_arrays(o) for o in off_scans if len(o)]
    events = []
    for i in range(len(on_scans)):
        for start in [on_hits[i][k] for k in np.flatnonzero(alive[i])]:
            hits = [start]
            for j in range(i + 1, len(on_scans)):
                idx = np.flatnonzero(alive[j])
                if not len(idx):
                    continue
                sub = {k: v[idx] for k, v in on_arr[j].items()}
                low = None
                for h in hits:
                    d = distance_float(h, sub)
                    low = d if low is None else np.minimum(low, d)
                k = int(np.argmin(low))
                if low[k] < MATCH:
                    alive[j][idx[k]] = False
                    hits.append(on_hits[j][idx[k]])
            in_off = 0
            for off in off_arr:
                total = np.zeros(len(off["snr"]), dtype=F)
                for h in hits:
                    total = total + distance_float(off, h)
                in_off += int(np.count_nonzero(total / F(len(hits)) < MATCH))
            if len(hits) > 1 and in_off == 0:
                events.append(hits)
    return events


def key(hits):
    return [(h["_look"], h["start_freq_MHz"], h["drift_rate_Hz_per_sec"], h["snr"]) for h in hits]


def compare(looks, orders=3):
    """Both over every choice of ON looks and order: the cases, the events and
    the events not in both."""
    out = {"cases": 0, "cases_differing": 0, "events_port": 0, "events_float": 0, "events_not_in_both": 0}
    for j, (_, _, hs) in enumerate(looks):
        for h in hs:
            h["_look"] = j
    for n in range(orders + 1):
        rng = np.random.default_rng([n, 7])
        order = [np.arange(len(hs)) if n == 0 else rng.permutation(len(hs)) for _, _, hs in looks]
        at = [(t0, d, [hs[i] for i in o]) for (t0, d, hs), o in zip(looks, order)]
        for ons in itertools.combinations(range(6), 3):
            on, off = [at[j] for j in ons], [at[j][2] for j in range(6) if j not in ons]
            a = [key(e["hits"]) for e in bliss_events.event_search_fast(on, off)]
            b = [key(e) for e in event_search_float(on, off)]
            out["cases"] += 1
            out["cases_differing"] += a != b
            out["events_port"] += len(a)
            out["events_float"] += len(b)
            out["events_not_in_both"] += len({json.dumps(x) for x in a} ^ {json.dumps(x) for x in b})
    return out


def wsl(args):
    import contextlib
    import bliss_curves
    res = {}
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(null), tempfile.TemporaryDirectory() as tmp:
        paths = [bliss_curves.padded(Path(f), Path(tmp) / f"{j}.h5")[0] for j, f in enumerate(args[2:8])]
        for c in (float(x) for x in args[1].split(",")):
            looks = [bliss_curves.look_hits(p, c)[:3] for p in paths]
            res[str(c)] = dict(compare(looks), hits=[len(x[2]) for x in looks])
        res["provenance"] = bliss_curves.provenance()
    Path(args[0]).write_text(json.dumps(res), encoding="utf-8")


def run(blocks, cuts):
    sys.path.insert(0, str(ROOT))
    import subprocess
    import matched
    import seti
    import store
    import yoke
    db = store.connect_readonly()
    session, urls = store.cadence_files(db, "KIC8462852")
    db.close()
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    work, out = yoke.DATA / "analysis" / "bliss_event_precision_work", {}
    python, ld = matched.bliss_where()
    for b in blocks:
        cad = matched._cadence(seti.read_looks(urls, *block_list[b]), urls)
        try:
            paths = [seti.save(c["s"], work / f"{j}.h5") for j, c in enumerate(cad)]
            done = subprocess.run(["wsl", "-d", matched.BLISS_DISTRO, "--", "env", f"LD_LIBRARY_PATH={ld}", python,
                                   matched._wsl_path(Path(__file__).resolve()), "wsl",
                                   matched._wsl_path(work / "out.json"), cuts, *map(matched._wsl_path, paths)],
                                  capture_output=True, text=True, timeout=4 * 3600)
            if done.returncode:
                raise yoke.Refusal("INTERNAL_ERROR", done.stderr.strip()[-400:])
            out[str(b)] = json.loads((work / "out.json").read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(work, ignore_errors=True)
        matched._check_pins(out[str(b)]["provenance"])
        print(b, {c: v for c, v in out[str(b)].items() if c != "provenance"}, flush=True)
    yoke.write(yoke.DATA / "analysis" / "bliss_event_precision.json",
               {"target": "KIC8462852", "session": session, "blocks": out, "kind": "measured"}, indent=1, stamp=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "wsl":
        sys.path.insert(0, str(ROOT / "tools"))
        wsl(a[1:])
    else:
        run([int(x) for x in (a[a.index("--blocks") + 1] if "--blocks" in a else "35,129,49,139").split(",")],
            a[a.index("--cuts") + 1] if "--cuts" in a else "10,30")
