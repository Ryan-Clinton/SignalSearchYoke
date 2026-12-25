"""Stars already in VSX that do something more: the fade left in Gaia's light once VSX's own period is taken out (S18, its first part).

    .venv-gaia\\Scripts\\python tools/gaia_known_more.py        fades/known_more/known_more.json; light kept in fades/known_more/curves/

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
    main() if len(sys.argv) < 2 else print(__doc__)
