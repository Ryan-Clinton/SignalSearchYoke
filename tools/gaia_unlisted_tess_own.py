"""TESS's own period for the unlisted pairs whose Gaia period it did not bear out (S7)

    .venv-gaia\\Scripts\\python tools/gaia_unlisted_tess_own.py              HERE/unlisted_tess_own.json (HERE north/, or south/ with SSY_SKY=south)
    .venv-gaia\\Scripts\\python tools/gaia_unlisted_tess_own.py scrambles    HERE/unlisted_tess_own_scrambles.json

`gaia_unlisted_tess.py` found 1,802 pairs, north and south, whose TESS dips Gaia's eclipse period P does not keep; `gaia_unlisted_tess_near.py`
(looked at after) found most of them not near it either. The test, fixed 23 December 2026 before any search below was run:

- **Stars:** those `unlisted_tess.json` calls "not borne out", with 8 dips or more (`gaia_pairs_periods.dips`, unchanged, from the light kept).
- **The search:** every period from 0.2 to 50 days, in steps of 0.01 of a cycle over the dips' span. A period keeps the dips when, counted from
  the first dip, every dip lies within 0.02 of phase 0 or within an arc of 0.04 holding all the others (as `keeps`, which is then asked of the
  period found too). TESS's period is the longest that keeps them: every whole fraction of a true period keeps the same dips, so the shortest says
  nothing; twice a period keeps them too where there is one kind of eclipse, as Gaia's P or 2P does.
- **The control:** the same search on the star's dips scrambled once (seed: the source id): each dip moved to a time drawn evenly within its own
  run of TESS's light (dips more than 5 days apart split runs), so the count and the runs stay and any period goes.
- **Verdicts.** **Found** if a period keeps the star's dips; **none** if not. The group's false rate is the share of scrambled copies for which a
  period is found; a star's period is taken as TESS's only where the group's false rate, among stars with as many dips (8 to 11, 12 to 19, 20 or
  more), is under 5%. For each found period, its ratio to Gaia's P is given, and called **simple** if within 1% of p:q with p and q up to 3.

Run 23 December 2026, the test failed as fixed: every group's false rate was over 5% (10% to 64%), so no period was taken.

`scrambles`, a second test fixed after that failure and after the false rate by number of dips had been seen (so it is no longer blind to this
data), before any of its scrambles was run: each star the first run found a period for, its dips scrambled as before 19 more times (seeds the
source id's CRC-32 plus 1 to 19), each searched for any period that keeps them. A star's p is (1 + the scrambles that found one) / 20. **Taken** as
TESS's period if no scramble found one (p 0.05), **not taken** otherwise. Groups by dips are not used. At p 0.05 a star whose dips hold no period is
taken one time in 20, so the stars taken may hold false ones: at most 0.05 times the stars searched, given beside the count. A star whose light, read again, gives other than the first run's dips is said, not tested (a read
of MAST's light that came back empty stopped the first try on 23 December 2026).
"""
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import gaia_north
import gaia_triples
import gaia_unlisted_catalogues as guc
from gaia_pairs_periods import NEAR, dips, keeps

HERE = gaia_north.HERE
FEWEST = 8
LOW, HIGH = 0.2, 50.0
GAP = 5.0
BATCH = 50_000
BINS = ((8, 11), (12, 19), (20, 10**9))
WORKERS = 12


def periods(span):
    """Trial periods from LOW to HIGH, each a step of NEAR / 2 of a cycle over the span from the last."""
    out, p = [], LOW
    while p < HIGH:
        out.append(p)
        p += NEAR / 2 * p * p / max(span, p)
    return np.array(out)


def search(times, any_one=False):
    """The longest period that keeps the dips, or None; with `any_one`, the first found (enough to say a period exists)."""
    t = np.asarray(times) - times[0]
    trials = periods(t[-1] - t[0] if len(t) > 1 else 1.0)
    best = None
    for k in range(0, len(trials), BATCH):
        p = trials[k:k + BATCH, None]
        ph = (t[None, :] / p) % 1
        near0 = np.minimum(ph, 1 - ph) <= NEAR
        rest = np.where(near0, np.nan, ph)
        first = np.nanmax(np.where(np.isnan(rest), -1, rest), axis=1, keepdims=True)     # one of the others, as the arc's reference
        d = ((rest - first + 0.5) % 1) - 0.5
        with np.errstate(all="ignore"):
            arc = np.nanmax(d, axis=1) - np.nanmin(d, axis=1)
        ok = np.isnan(arc) | (arc <= 2 * NEAR)
        for i in np.flatnonzero(ok):
            if keeps(times, float(p[i, 0])):
                best = float(p[i, 0])
                if any_one:
                    return best
    return best


def scrambled(times, seed):
    t = np.sort(np.asarray(times))
    runs = np.split(t, np.flatnonzero(np.diff(t) > GAP) + 1)
    rng = np.random.default_rng(seed)
    return sorted(float(x) for r in runs for x in (rng.uniform(r[0], r[-1], len(r)) if len(r) > 1 else r))


def ratio(found, gaia):
    r = found / gaia
    for p in range(1, 4):
        for q in range(1, 4):
            if abs(r - p / q) <= 0.01 * p / q:
                return f"{p}:{q}"
    return None


def one(row):
    s, x, gaia = row
    try:
        times = sorted(dips(gaia_triples.light(x)))
    except Exception as e:                      # noqa: BLE001 (a star MAST will not give is said, not dropped)
        return s, {"note": f"not read: {e}"[:80]}
    if len(times) < FEWEST:
        return s, {"dips": len(times), "note": "fewer than 8 dips"}
    found = search(times)
    control = search(scrambled(times, zlib.crc32(s.encode())))
    return s, {"dips": len(times), "gaia period": gaia, "found": found, "control found": control,
               "ratio to gaia": round(found / gaia, 5) if found else None, "simple": ratio(found, gaia) if found else None}


SCRAMBLES = 19


def again(row):
    s, x, found, before = row
    try:
        times = sorted(dips(gaia_triples.light(x)))
    except Exception as e:                      # noqa: BLE001
        return s, {"note": f"not read: {e}"[:80]}
    if len(times) != before:                    # the light read again must give the dips the first run searched, or the star is said, not tested
        return s, {"dips": len(times), "note": f"{len(times)} dips read again, {before} in the first run"}
    base = zlib.crc32(s.encode())
    hits = sum(search(scrambled(times, base + k), any_one=True) is not None for k in range(1, SCRAMBLES + 1))
    return s, {"dips": len(times), "found": found, "scrambles with a period": hits, "p": (1 + hits) / (SCRAMBLES + 1),
               "verdict": "taken" if hits == 0 else "not taken"}


def scrambles():
    first = json.loads((HERE / "unlisted_tess_own.json").read_text(encoding="utf-8"))["stars"]
    rows = [(str(x["source_id"]), x, first[str(x["source_id"])]["found"], first[str(x["source_id"])]["dips"]) for x in guc.pairs() if first.get(str(x["source_id"]), {}).get("found")]
    out = HERE / "unlisted_tess_own_scrambles.json"
    done = {s: v for s, v in (json.loads(out.read_text(encoding="utf-8"))["stars"].items() if out.exists() else [])
            if not v.get("note", "").startswith("not read")}   # a run MAST stopped is taken up where it was: only the unread are read again
    rows = [r for r in rows if r[0] not in done]
    print(len(rows), "stars", flush=True)
    with ProcessPoolExecutor(WORKERS, initializer=init) as pool:
        for k, (s, v) in enumerate(pool.map(again, rows, chunksize=2)):
            v.update({kk: first[s][kk] for kk in ("found", "gaia period", "ratio to gaia", "simple")})
            done[s] = v
            if (k + 1) % 25 == 0:
                print(f"{k + 1} of {len(rows)} stars", flush=True)
    taken = [v for v in done.values() if v.get("verdict") == "taken"]
    searched = sum("verdict" in v for v in done.values())
    tally = {"searched": searched, "not read, or read otherwise": len(done) - searched, "taken": len(taken),
             "false expected at most": round(0.05 * searched, 1),
             "taken at a simple ratio to Gaia's": sum(v["simple"] is not None for v in taken),
             "taken by dips": {f"{lo} to {hi if hi < 10**9 else 'more'}": sum(lo <= v["dips"] <= hi for v in taken) for lo, hi in BINS}}
    out.write_text(json.dumps({"tally": tally, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally, indent=1))


def init():
    gaia_triples.HERE = HERE


def main(argv):
    tess = json.loads((HERE / "unlisted_tess.json").read_text(encoding="utf-8"))["stars"]
    rows = [(str(x["source_id"]), x, tess[str(x["source_id"])]["eclipse period"]) for x in guc.pairs()
            if tess.get(str(x["source_id"]), {}).get("verdict") == "not borne out" and tess[str(x["source_id"])].get("dips", 0) >= FEWEST]
    print(len(rows), "stars", flush=True)
    done = {}
    with ProcessPoolExecutor(WORKERS, initializer=init) as pool:
        for k, (s, v) in enumerate(pool.map(one, rows, chunksize=4)):
            done[s] = v
            if (k + 1) % 25 == 0:
                print(f"{k + 1} of {len(rows)} stars", flush=True)
    bins = {}
    for lo, hi in BINS:
        mine = [v for v in done.values() if "found" in v and lo <= v["dips"] <= hi]
        false = sum(v["control found"] is not None for v in mine) / len(mine) if mine else None
        taken = false is not None and false < 0.05
        for v in mine:
            v["taken as TESS's"] = bool(taken and v["found"])
        bins[f"{lo} to {hi if hi < 10**9 else 'more'} dips"] = {"stars": len(mine), "found": sum(v["found"] is not None for v in mine),
                                                                 "false rate": false, "taken": taken}
    taken = [v for v in done.values() if v.get("taken as TESS's")]
    tally = {"searched": sum("found" in v for v in done.values()), "bins": bins, "taken as TESS's": len(taken),
             "of those, at a simple ratio to Gaia's": sum(v["simple"] is not None for v in taken)}
    (HERE / "unlisted_tess_own.json").write_text(json.dumps({"tally": tally, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally, indent=1))


if __name__ == "__main__":
    init()
    scrambles() if sys.argv[1:2] == ["scrambles"] else main(sys.argv[1:])
