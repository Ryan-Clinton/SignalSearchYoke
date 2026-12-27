"""Stars already in VSX that do something more: the fade left in Gaia's light once VSX's own period is taken out (S18, its first part).

    .venv-gaia\\Scripts\\python tools/gaia_known_more.py        fades/known_more/known_more.json; light kept in fades/known_more/curves/
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py refit  fades/known_more/refit.json: the strictly periodic that do more, on their own period
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py eclipsing   fades/known_more/eclipsing.json: a random draw of VSX's eclipsing pairs
    (since the correction below, refit and eclipsing write refit_squared.json and eclipsing_squared.json)
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py local  fades/known_more/local.json: the same draw, a local model and planted fades
    .venv-gaia\\Scripts\\python tools/gaia_known_more.py periodic  fades/known_more/periodic.json: a draw of VSX's other strictly periodic stars
    sky env: python tools/gaia_known_more.py irregular  fades/known_more/irregular.json: the stars whose type changes cycle to cycle,
    each fade set against the star's own level then in ZTF and ASAS-SN
    sky env: python tools/gaia_known_more.py look SID RA DEC SECTORS   fades/known_more/look_SID.json: a flagged star's TESS light from the
    images, sector by sector (SECTORS as 18,58,85; the dips as gaia_tess finds them, in the light with slow changes out)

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

**A local model and planted fades, fixed 26 December 2026 after eclipsing_squared.json was read (does more 3, all their own eclipses: two
on steep walls, one a narrow second eclipse the 50-bin model smooths away) and before this was run** (`local`): the same 1,000 stars on the
same own periods (eclipsing_squared.json's), their light as kept on disk. Each visit's model is the median G of the NEAR visits on other
days (DAYS apart) nearest it in phase, so a narrow eclipse or a steep wall is followed as finely as the visits allow. A candidate fade: G
FAINTER times the residual spread (as before) and LEAST at least below its model, BP and RP each COLOURS times their own spread below their
local models. It **counts** where those NEAR visits agree with each other (their G range under half the candidate's residual) and lie
within WIDE in phase; otherwise it is **on a wall** (other cycles at that phase disagree, or none lie near). **Does more**: counted fades
on 2 or more days apart; **one**: one; **nothing more**: none counted. Then **planted fades**: in each star, for each DEPTHS, two fades of
that depth in G, BP and RP alike over every visit within HALF of two visit times drawn at random (seed PLANT_SEED) at least 2 DAYS apart, the
model and test run again; **found** where the star then does more with both planted days among its counted days. The share found at each
depth, over all the stars read and over those planted outside their own eclipse (the local model within LEAST of the star's median at
both), is what the draw could have found: a star with nothing more is bounded only to that. (WIDE was 0.01 as first written; a check on two
stars' planted fades, before the run, showed their NEAR visits lie a median 0.03 of an orbit away, so no fade could count: set to 0.05,
the range of the NEAR visits doing the work against walls.)

**The other strictly periodic stars, a random draw, fixed 26 December 2026 after local.json was read and before any of these stars' light
was read** (`periodic`): DRAW of the north's single, unblended stars VSX lists with a period and a type, its first part before any ":" "/"
"+" or "|", among PERIODIC (RR Lyrae, delta Scuti, Cepheids, beta Cephei: stars that pulse to a clock; spotted, semiregular and eclipsing
stars left out), drawn at random (seed PERIODIC_SEED). Each folded on its own period (`own_period`, least squares within REFIT of VSX's),
judged with the local model and the planted fades exactly as `local`. What it finds is a star to look at, as before.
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


NEAR, WIDE, HALF, PLANT_SEED, DEPTHS = 7, 0.05, 0.5, 20261226, (0.1, 0.2, 0.3)


def local_model(t, m, phase):
    """Each visit's model, from the NEAR visits on other days nearest it in phase: (model, their range, their widest phase distance)."""
    fit, rng, far = np.full(len(m), np.nan), np.full(len(m), np.nan), np.full(len(m), np.nan)
    ok = np.isfinite(m)
    for i in range(len(m)):
        d = np.abs(phase - phase[i])
        d = np.minimum(d, 1 - d)
        k = np.flatnonzero(ok & (np.abs(t - t[i]) >= DAYS))
        if len(k) < NEAR:
            continue
        k = k[np.argsort(d[k])[:NEAR]]
        fit[i], rng[i], far[i] = np.median(m[k]), np.ptp(m[k]), d[k].max()
    return fit, rng, far


def local_judge(t, g, bp, rp, period):
    phase = (t / period) % 1
    spread = lambda r: 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))          # noqa: E731
    fg, rng, far = local_model(t, g, phase)
    r = g - fg
    s = spread(r)
    rb, rr = bp - local_model(t, bp, phase)[0], rp - local_model(t, rp, phase)[0]
    cand = [i for i in np.flatnonzero(r >= max(FAINTER * s, LEAST)) if rb[i] >= COLOURS * spread(rb) and rr[i] >= COLOURS * spread(rr)]
    counted = sorted(float(t[i]) for i in cand if rng[i] < r[i] / 2 and far[i] <= WIDE)
    apart = 1 + sum(1 for a, b in zip(counted, counted[1:]) if b - a >= DAYS) if counted else 0
    verdict = "does more" if apart >= 2 else "one" if counted else "nothing more"
    return {"residual spread": round(float(s), 4), "candidates": len(cand), "counted": len(counted), "on a wall": len(cand) - len(counted),
            "counted, on days apart": apart, "their days": [round(x, 2) for x in counted], "verdict": verdict}, fg


def one_local(x):
    sid, p = x["source_id"], x.get("own period")
    if not p:
        return {"source_id": sid, "verdict": "not read"}
    c = curve(sid)
    if c is None:
        return {"source_id": sid, "verdict": "not read"}
    t, g, _, bp, rp = (np.asarray(v, float) for v in c)
    out, fg = local_judge(t, g, bp, rp, p)
    out = {"source_id": sid, "own period": p} | out
    rng = np.random.default_rng([PLANT_SEED, int(sid) % 2**32])
    planted = {}
    for depth in DEPTHS:
        for _ in range(50):
            a, b = rng.choice(t, 2, replace=False)
            if abs(a - b) >= 2 * DAYS:
                break
        hit = (np.abs(t - a) <= HALF) | (np.abs(t - b) <= HALF)
        got, _ = local_judge(t, g + depth * hit, bp + depth * hit, rp + depth * hit, p)
        days = got["their days"]
        found = got["verdict"] == "does more" and all(any(abs(d - x0) <= HALF for d in days) for x0 in (a, b))
        outside = bool(all(abs(fg[np.argmin(np.abs(t - x0))] - np.nanmedian(g)) < LEAST for x0 in (a, b)))
        planted[str(depth)] = {"found": found, "outside eclipse": outside}
    return out | {"planted": planted}


def local():
    d = json.loads((HERE / "eclipsing_squared.json").read_text(encoding="utf-8"))["stars"]
    out, count = {}, {}
    with ThreadPoolExecutor(4) as ex:
        for n, x in enumerate(ex.map(one_local, d.values()), 1):
            out[x["source_id"]] = x
            count[x["verdict"]] = count.get(x["verdict"], 0) + 1
            if x["verdict"] == "does more":
                print(x["source_id"], json.dumps(x), flush=True)
            if n % 50 == 0:
                print(f"{n} of {len(d)}: {json.dumps(count)}", flush=True)
    read = [v for v in out.values() if "planted" in v]
    found = {}
    for depth in map(str, DEPTHS):
        alls = [v["planted"][depth] for v in read]
        outs = [p for p in alls if p["outside eclipse"]]
        found[depth] = {"found of all read": f"{sum(p['found'] for p in alls)} of {len(alls)}",
                        "found of those outside eclipse": f"{sum(p['found'] for p in outs)} of {len(outs)}"}
    (HERE / "local.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py local", "count": count, "planted": found, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count), json.dumps(found))


def look():
    """TESS's light of one flagged star from the images, each sector's dips: a look at a star, not a test."""
    import gaia_tess
    from gaia_tess_images import light
    from gaia_tess_pixels import cutout
    sid, ra, dec, sectors = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    x, out = {"source_id": sid, "ra": ra, "dec": dec}, {}
    for sector in map(int, sectors.split(",")):
        try:
            t, images, where = cutout(sid, sector, x)
            got = light(t, images, where, x)
        except Exception as e:                       # noqa: BLE001 (said, not dropped)
            out[sector] = f"not read: {type(e).__name__} {e}"[:120]
        else:
            if got is None:
                out[sector] = "too little light"
            else:
                tt, _, flat = got
                d, noise, hours = gaia_tess.dips(tt, flat)
                out[sector] = {"days": [round(float(tt.min()), 2), round(float(tt.max()), 2)], "hours": hours, "noise": round(float(noise), 4),
                               "scatter": round(float(np.std(flat)), 4), "dips": d}
        print(sector, json.dumps(out[sector]), flush=True)
    (HERE / f"look_{sid}.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py look", "ra": ra, "dec": dec, "sectors": out}, indent=1) + "\n", encoding="utf-8")


PERIODIC = ("RRAB", "RRC", "RRD", "RR", "DSCT", "DSCTC", "HADS", "DCEP", "DCEPS", "CEP", "CW", "CWA", "CWB", "ACEP", "BCEP", "BCEPS")
PERIODIC_SEED = 20261227


def one_periodic(x):
    try:
        c = curve(x["source_id"])
    except Exception as e:                       # noqa: BLE001 (said, not dropped)
        return {"source_id": x["source_id"], "verdict": f"not read: {type(e).__name__}"}
    if c is None:
        return {"source_id": x["source_id"], "verdict": "not read"}
    return x | one_local(x | {"own period": round(own_period(np.asarray(c[0], float), np.asarray(c[1], float), x["VSX period"]), 6)})


def periodic():
    import re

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
        try:
            period = float(v[2])
        except (TypeError, ValueError):
            continue
        first = re.split(r"[:/+|]", str(v[1]))[0]
        if first in PERIODIC and np.isfinite(period) and period > 0:
            pool.append({"source_id": str(sid), "G": float(t["phot_g_mean_mag"][at[sid]]), "VSX name": v[0], "VSX type": str(v[1]), "VSX period": period})
    chosen = np.random.default_rng(PERIODIC_SEED).choice(len(pool), min(DRAW, len(pool)), replace=False)
    stars_ = [pool[i] for i in chosen]
    print(len(pool), "strictly periodic stars with a period;", len(stars_), "drawn", flush=True)
    out, count = {}, {}
    with ThreadPoolExecutor(4) as ex:
        for n, x in enumerate(ex.map(one_periodic, stars_), 1):
            out[x["source_id"]] = x
            key = x["verdict"].split(":")[0]
            count[key] = count.get(key, 0) + 1
            if x["verdict"] == "does more":
                print(x["source_id"], json.dumps(x), flush=True)
            if n % 50 == 0:
                print(f"{n} of {len(stars_)}: {json.dumps(count)}", flush=True)
    read = [v for v in out.values() if "planted" in v]
    found = {}
    for depth in map(str, DEPTHS):
        alls = [v["planted"][depth] for v in read]
        outs = [p for p in alls if p["outside eclipse"]]
        found[depth] = {"found of all read": f"{sum(p['found'] for p in alls)} of {len(alls)}",
                        "found of those outside their own minimum": f"{sum(p['found'] for p in outs)} of {len(outs)}"}
    kinds = {}
    for x in stars_:
        k = re.split(r"[:/+|]", x["VSX type"])[0]
        kinds[k] = kinds.get(k, 0) + 1
    (HERE / "periodic.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py periodic", "pool": len(pool), "types drawn": kinds, "count": count,
                                                     "planted": found, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count), json.dumps(found))


LEVEL = 15.0            # days either side over which the ground's light gives the star's own level at a fade
LEVEL_LEAST = 5         # ground measurements in that span, its fade's own day left out, for a level
GAIA_ZERO = 55197.0     # MJD of Gaia's time zero (gaia_overlap.GAIA_MJD)


def irregular():
    """The variables whose light changes from cycle to cycle (S18), fixed before any ground light was read for them (27 December 2026).
    A model from Gaia's own neighbours in time cannot be made (most visits have none within 5 days), so the star's own level comes from the
    ground. The stars: those of known_more.json whose VSX type is not strictly periodic (not STRICT), with or without a period. Each star's
    candidate fades: its Gaia visits FAINTER times its own spread (1.4826 x the median absolute deviation) and LEAST at least below its
    median G, borne out by BP and RP each COLOURS times their own spread below their medians; visits within a day are one fade, its depth
    the deepest. For each fade, ZTF's and ASAS-SN's light (`gaia_rare.ztf`, `gaia_eclipse.measurements`, the light kept read first), each
    as offsets from its own median: the star's level then, the median offset within LEVEL days, the fade's own day (within a day) left out,
    from LEVEL_LEAST measurements or more. **Its own swing**: a level at least half the fade's depth (the star was that faint for weeks
    about it, in a survey). Otherwise the fade is looked for at its moment with `gaia_fades_single.looked_for`, each survey's light taken
    less its level (seen, not seen, faint within a day, no measurement). A star **does more** where a fade outside its own swing is seen;
    **its own swing** where every fade with a level is within it and none is seen; **not seen** where a fade is not seen and none seen;
    **unmeasured** otherwise. Bands differ (G against ZTF's g and r and ASAS-SN's g): a red giant's swing is deeper in blue, so a level read
    in the surveys' bluer light errs towards calling a fade its own swing. Writes fades/known_more/irregular.json."""
    from collections import Counter

    from gaia_eclipse import measurements
    from gaia_fades_single import looked_for
    from gaia_rare import place, ztf
    known = json.loads((HERE / "known_more.json").read_text(encoding="utf-8"))["stars"]
    chosen = [x for x in known.values() if not str(x.get("VSX type") or "").startswith(STRICT)
              and not str(x.get("verdict", "")).startswith("not read")]

    def fades(c):
        t, g, _, bp, rp = c
        spread = lambda v: 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v)))          # noqa: E731
        dg, db, dr = g - np.nanmedian(g), bp - np.nanmedian(bp), rp - np.nanmedian(rp)
        k = np.flatnonzero((dg >= max(FAINTER * spread(g), LEAST)) & (db >= COLOURS * spread(bp)) & (dr >= COLOURS * spread(rp)))
        if not len(k):
            return []
        groups = np.split(k, np.flatnonzero(np.diff(t[k]) > 1.0) + 1)
        return [{"mjd": float(np.mean(t[gr])) + GAIA_ZERO, "depth": round(float(dg[gr].max()), 3)} for gr in groups]

    def one_star(x):
        sid = x["source_id"]
        try:
            c = curve(sid)
        except Exception as e:                   # noqa: BLE001
            return sid, {**x, "irregular": f"not read: {type(e).__name__}"}
        if c is None:
            return sid, {**x, "irregular": "not read: too few measurements"}
        found = fades(c)
        series, gone = {}, []
        for name, call in (("ASAS-SN", lambda: measurements(int(sid), errors=True)), ("ZTF", lambda: ztf(sid, at=place(sid)))):
            try:
                got = [np.asarray(v, float) for v in call()[:3]]
            except (Exception, SystemExit) as e:  # noqa: BLE001
                gone.append(f"{name}: {str(e)[:60]}")
                continue
            if len(got[0]):
                series[name] = got
        judged = []
        for f in found:
            levels = {}
            for name, (t, off, err) in series.items():
                near = (np.abs(t - f["mjd"]) <= LEVEL) & (np.abs(t - f["mjd"]) > 1.0)
                if near.sum() >= LEVEL_LEAST:
                    levels[name] = round(float(np.median(off[near])), 3)
            own = any(v >= f["depth"] / 2 for v in levels.values())
            words = {} if own else looked_for(f, {n: (t, off - levels.get(n, 0.0), err) for n, (t, off, err) in series.items()})
            judged.append({**f, "levels": levels, "own swing": own, **words})
        seen = any(not j["own swing"] and "seen" in [j.get(n) for n in series] for j in judged)
        unseen = any(not j["own swing"] and "not seen" in [j.get(n) for n in series] for j in judged)
        with_level = [j for j in judged if j["levels"]]
        word = ("no fade" if not found else "does more" if seen else "not seen" if unseen else
                "its own swing" if with_level and all(j["own swing"] for j in with_level) else "unmeasured")
        return sid, {**x, "fades": judged, "irregular": word, **({"not answered": gone} if gone else {})}
    with ThreadPoolExecutor(4) as pool:
        out = dict(pool.map(one_star, chosen))
    count = Counter(v["irregular"].split(":")[0] for v in out.values())
    (HERE / "irregular.json").write_text(json.dumps({"rule": "tools/gaia_known_more.py irregular", "stars": len(out), "count": dict(count),
                                                     "by type": {t: dict(Counter(v["irregular"].split(":")[0] for v in out.values() if v.get("VSX type") == t))
                                                                 for t in sorted({str(v.get("VSX type")) for v in out.values()})},
                                                     "all": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(dict(count)))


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
    {"refit": refit, "eclipsing": eclipsing, "local": local, "look": look, "periodic": periodic, "irregular": irregular}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
