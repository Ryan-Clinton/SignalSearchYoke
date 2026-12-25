"""Stars already in VSX that do something more: the fade left in Gaia's light once VSX's own period is taken out (S18, its first part).

    .venv-gaia\\Scripts\\python tools/gaia_known_more.py        fades/known_more/known_more.json; light kept in fades/known_more/curves/
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py refit  fades/known_more/refit.json: the strictly periodic that do more, on their own period
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py eclipsing   fades/known_more/eclipsing.json: a random draw of VSX's eclipsing pairs
    (since the correction below, refit and eclipsing write refit_squared.json and eclipsing_squared.json)

The stars, fixed 25 December 2026 before any of their light was read: the north's single, unblended stars of no kind from Gaia whose G
fell 0.3 mag or more and whose search score was lowered (above 0, under the search's least) by the guard against close doubles, and which
VSX lists (`gaia_guard.py lowered` took the other 12 and left these, 98 when it ran). VSX's nearest entry as `gaia_north.in_vsx` finds
it (its local copy of VSX, the guard's own): its type and period.

The test, fixed with them. Gaia DR4's epoch light (the measurements `gaia_second_way.read` keeps). A star with a VSX period: G folded on
it, the model the median of each of BINS phase bins (a bin with fewer than 3 measurements takes its nearest such bin's), the residual G less
the model, its spread 1.4826 times the median absolute residual. **A residual fade**: a visit FAINTER times the spread below the model,
0.1 mag at least, in a bin where the model is not itself 0.1 mag or more below the star's median (not in the star's own eclipse or minimum).
It is **borne out** where BP's and RP's residuals, folded the same way, are each COLOURS times their own spread faint at that visit.
**Does more**: 2 or more borne-out residual fades on different days (DAYS apart). **Nothing more**: none. **One**: one, or fades not borne
out. A star with no VSX period is **no period** (its type given), and a star Gaia's files do not give is **not read**.

**Refit, fixed after known_more.json was read (29 do more, 22 of types that change cycle to cycle) and before any period was fitted
(25 December 2026)**: the stars that do more whose VSX type is strictly periodic (STRICT: eclipsing, Cepheid, double-periodic) are folded
again on the period within REFIT of VSX's (STEPS trials, evenly in frequency) that leaves the least median absolute residual from the phase
model, and judged again the same way. **A wrong period**: judged on its own period, the star no longer does more. **Does more still**: it
does.

**Eclipsing pairs, a random draw, fixed after refit.json was read (NSV 13073's leftovers its own eclipses) and before any of these stars'
light was read (25 December 2026)** (`eclipsing`): DRAW of the north's single, unblended stars VSX lists as eclipsing (type beginning E,
not ELL) with a period, drawn at random (seed DRAW_SEED). Each folded on its own period (as refit), candidate fades as before (borne out
in BP and RP). A candidate is **not repeated** where at least 2 visits on other days (DAYS apart) fall within PHASE_NEAR of it in phase and
their median residual is under 2 spreads (the star was normal there in other cycles: not its eclipse); **repeated** where they are
fainter; **unsure** where fewer than 2 fall near. **Does more**: 2 or more candidates not repeated, on different days. **Nothing more**:
no candidate not repeated. **One**: the rest. A star that does more is a star to look at, not a finding: no control is run with it.

**Correction, 25 December 2026, after eclipsing.json was read (26 do more)**: the period fit above was faulty. The least median absolute
residual is set by the light outside eclipse, so it let the period wander within REFIT (the 26 that did more lay a median 0.43% from VSX's,
the rest 0.22%), and over Gaia's five years a period that far off scatters the eclipses in phase, leaving them as fades not repeated. Of the
26, judged on VSX's own period 2 still did more, and on a period fitted by least mean squared residual 1. The fit is now the least mean
squared residual (`own_period`, for refit and eclipsing alike), and both are run again on the same stars (`refit_squared.json`,
`eclipsing_squared.json`); the first files are kept as they were.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gaia_everyone as every
import gaia_guard

HERE = every.OUT / "fades" / "known_more"
BINS, FAINTER, COLOURS, DAYS, LEAST = 50, 5.0, 3.0, 0.5, 0.1


def stars():
    """The lowered-score stars VSX lists, as gaia_guard.choose finds them, with their places."""
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x is True for x in light[c].tolist()]) for c in light], axis=0)
    k = np.flatnonzero((score > 0) & (score < gaia_guard.fades.SCORE) & (depth >= gaia_guard.DEEP) & alone & ~kind)
    listed = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
    out = []
    for x in k:
        sid = int(s["source_id"][x])
        if sid in listed:
            name, kind_, period = listed[sid][:3]
            out.append({"source_id": str(sid), "G": float(t["phot_g_mean_mag"][x]), "score": round(float(score[x]), 2), "depth": round(float(depth[x]), 3),
                        "VSX name": name, "VSX type": kind_, "VSX period": float(period) if period not in (None, "") and np.isfinite(float(period)) and float(period) > 0 else None})
    return out


def curve(sid):
    """(times, G, G's error, BP, RP) from Gaia's bulk files, kept on disk."""
    import pyarrow as pa
    import pyarrow.compute
    import pyarrow.parquet

    import gaia_second_way as sw
    from gaia_curves import blocks, bulk_folders
    from gaia_inject import COLUMNS
    path = HERE / "curves" / f"{sid}.parquet"
    if not path.exists():
        got = pa.concat_tables(list(blocks(int(sid), bulk_folders(), COLUMNS)))
        pa.parquet.write_table(got.filter(pa.compute.equal(got["source_id"], int(sid))), path)
    return sw.read([str(path)]).get(int(sid))


def model(phase, m):
    """Each measurement's phase model: the median of its bin, a thin bin taking its nearest full one's."""
    which = np.minimum((phase * BINS).astype(int), BINS - 1)
    med = np.array([np.nanmedian(m[which == b]) if np.sum((which == b) & np.isfinite(m)) >= 3 else np.nan for b in range(BINS)])
    full = np.flatnonzero(np.isfinite(med))
    if not len(full):
        return np.full(len(m), np.nan), med
    for b in np.flatnonzero(~np.isfinite(med)):
        med[b] = med[full[np.argmin(np.minimum(np.abs(full - b), BINS - np.abs(full - b)))]]
    return med[which], med


def judge(c, period):
    t, g, _, bp, rp = c
    phase = (t / period) % 1
    fit_g, bins = model(phase, g)
    deep = bins - np.nanmedian(g) >= LEAST
    which = np.minimum((phase * BINS).astype(int), BINS - 1)
    spread = lambda r: 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))          # noqa: E731
    r = g - fit_g
    s = spread(r)
    fades = np.flatnonzero((r >= max(FAINTER * s, LEAST)) & ~deep[which])
    rb, rr = bp - model(phase, bp)[0], rp - model(phase, rp)[0]
    borne = [i for i in fades if rb[i] >= COLOURS * spread(rb) and rr[i] >= COLOURS * spread(rr)]
    days = sorted(t[borne])
    apart = 1 + sum(1 for a, b in zip(days, days[1:]) if b - a >= DAYS) if days else 0
    verdict = "does more" if apart >= 2 else "one" if len(fades) else "nothing more"
    return {"measurements": len(t), "residual spread": round(float(s), 4), "residual fades": len(fades), "borne out": len(borne),
            "on days apart": apart, "deepest residual": round(float(np.nanmax(r)), 3), "verdict": verdict}


def one(x):
    if not x["VSX period"]:
        return x | {"verdict": "no period"}
    try:
        c = curve(x["source_id"])
    except Exception as e:                       # noqa: BLE001
        return x | {"verdict": f"not read: {type(e).__name__} {e}"[:100]}
    if c is None:
        return x | {"verdict": "not read: too few measurements"}
    return x | judge(c, x["VSX period"])


STRICT = ("E", "DCEP", "CEP", "DPV", "MISC|DCEP")
REFIT, STEPS = 0.01, 4001


def refit():
    d = json.loads((HERE / "known_more.json").read_text(encoding="utf-8"))["stars"]
    chosen = {k: v for k, v in d.items() if v["verdict"] == "does more" and v["VSX type"].rstrip(":").split("/")[0].startswith(STRICT)}
    out, count = {}, {}
    for sid, v in chosen.items():
        c = curve(sid)
        t, g = c[0], c[1]
        p0 = v["VSX period"]
        best = own_period(t, g, p0)
        again = judge(c, best)
        verdict = "a wrong period" if again["verdict"] != "does more" else "does more still"
        out[sid] = {"VSX name": v["VSX name"], "VSX type": v["VSX type"], "VSX period": p0, "own period": round(best, 6),
                    "off by": round(best / p0 - 1, 5), "judged again": again, "verdict": verdict}
        count[verdict] = count.get(verdict, 0) + 1
        print(sid, json.dumps(out[sid]), flush=True)
    (HERE / "refit_squared.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py refit (least squares, corrected)", "count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


DRAW, DRAW_SEED, PHASE_NEAR = 1000, 20261225, 0.005


def own_period(t, g, p0):
    trial = 1 / np.linspace(1 / (p0 * (1 + REFIT)), 1 / (p0 * (1 - REFIT)), STEPS)
    cost = [float(np.nanmean((g - model((t / p) % 1, g)[0]) ** 2)) for p in trial]
    return float(trial[int(np.argmin(cost))])


def repeats(c, period):
    t, g, _, bp, rp = c
    phase = (t / period) % 1
    spread = lambda r: 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))          # noqa: E731
    r = g - model(phase, g)[0]
    s = spread(r)
    rb, rr = bp - model(phase, bp)[0], rp - model(phase, rp)[0]
    cand = [i for i in np.flatnonzero(r >= max(FAINTER * s, LEAST)) if rb[i] >= COLOURS * spread(rb) and rr[i] >= COLOURS * spread(rr)]
    kinds, lone = {"not repeated": 0, "repeated": 0, "unsure": 0}, []
    for i in cand:
        d = np.abs(phase - phase[i])
        near = np.flatnonzero((np.minimum(d, 1 - d) < PHASE_NEAR) & (np.abs(t - t[i]) >= DAYS))
        kind = "unsure" if len(near) < 2 else "not repeated" if np.median(r[near]) < 2 * s else "repeated"
        kinds[kind] += 1
        if kind == "not repeated":
            lone.append(float(t[i]))
    lone.sort()
    apart = 1 + sum(1 for a, b in zip(lone, lone[1:]) if b - a >= DAYS) if lone else 0
    verdict = "does more" if apart >= 2 else "nothing more" if not lone else "one"
    return {"measurements": len(t), "residual spread": round(float(s), 4), "candidates": len(cand), **kinds,
            "not repeated, on days apart": apart, "their days": [round(x, 2) for x in lone], "verdict": verdict}


def one_eclipsing(x):
    try:
        c = curve(x["source_id"])
    except Exception as e:                       # noqa: BLE001 (said, not dropped)
        return x | {"verdict": f"not read: {type(e).__name__} {e}"[:100]}
    if c is None:
        return x | {"verdict": "not read: too few measurements"}
    p = own_period(c[0], c[1], x["VSX period"])
    return x | {"own period": round(p, 6)} | repeats(c, p)


def eclipsing():
    import gaia_inject
    import gaia_north
    (HERE / "curves").mkdir(parents=True, exist_ok=True)
    s, _ = gaia_inject.population()
    t = every.table("source")
    alone = np.flatnonzero(every.single(t) & np.array([x is not True for x in t["blended"].tolist()]))
    listed = gaia_north.in_vsx(s["source_id"][alone], t["ra"][alone], t["dec"][alone])
    at = {int(s["source_id"][x]): x for x in alone}
    pool = []
    for sid, v in sorted(listed.items()):
        kind_, period = str(v[1]), v[2]
        try:
            period = float(period)
        except (TypeError, ValueError):
            continue
        if kind_.startswith("E") and not kind_.startswith("ELL") and np.isfinite(period) and period > 0:
            pool.append({"source_id": str(sid), "G": float(t["phot_g_mean_mag"][at[sid]]), "VSX name": v[0], "VSX type": kind_, "VSX period": period})
    chosen = list(np.random.default_rng(DRAW_SEED).choice(len(pool), DRAW, replace=False))
    stars_ = [pool[i] for i in chosen]
    print(len(pool), "eclipsing pairs with a period;", len(stars_), "drawn", flush=True)
    out, count = {}, {}
    with ThreadPoolExecutor(4) as ex:
        for n, x in enumerate(ex.map(one_eclipsing, stars_), 1):
            out[x["source_id"]] = x
            key = x["verdict"].split(":")[0]
            count[key] = count.get(key, 0) + 1
            if x["verdict"] == "does more":
                print(x["source_id"], json.dumps(x), flush=True)
            if n % 50 == 0:
                print(f"{n} of {len(stars_)}: {json.dumps(count)}", flush=True)
    (HERE / "eclipsing_squared.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py eclipsing (least squares, corrected)", "pool": len(pool), "count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


def main():
    (HERE / "curves").mkdir(parents=True, exist_ok=True)
    chosen = stars()
    print(len(chosen), "stars VSX lists", flush=True)
    out, count = {}, {}
    with ThreadPoolExecutor(4) as pool:
        for x in pool.map(one, chosen):
            out[x["source_id"]] = x
            key = x["verdict"].split(":")[0]
            count[key] = count.get(key, 0) + 1
            print(x["source_id"], json.dumps(x), flush=True)
    (HERE / "known_more.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py", "count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


if __name__ == "__main__":
    {"refit": refit, "eclipsing": eclipsing}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
