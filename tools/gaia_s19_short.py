"""The 0.05 to 0.1 mag band's 100 stars not shared: does a short, regular variation seen in TESS account for Gaia's fades?

    python tools/gaia_s19_short.py      data/analysis/gaia_overlap/fades/s19_100_short.json

Fixed 29 December 2026, after TESS's dips of nine of them were counted (several dip about every 0.5 to 1.7 days, and gaia_tess_period.py,
which starts at 0.5 days and asks for eclipses, fitted none) and before any star's light was folded. It is asked of every star of the 100
with TESS light, not only the nine.

The stars: the 100 of fades/s19_shallowest_100.txt, their fades as fades/guard_lowered_shallowest/supported/ranked.json gives them, their
TESS light as tess.json there names it (`gaia_tess.curves`: QLP's light as measured, before slow changes are taken out, each sector from its
own median).

**A short variation**: the Lomb-Scargle periodogram of all TESS's light (hour bins), from SHORTEST to LONGEST days, has its highest peak
with a false-alarm chance under FALSE; the light folded on that period and on twice it (an ellipsoidal or contact pair shows two minima
an orbit, which the periodogram reads as half), in BINS phase bins, each bin the median, the one with the smaller scatter about its bins
kept; its depth (the faintest bin less the median of the bins) is at least HALF of the star's deepest Gaia fade. A star without one is
**no short variation** (or **no TESS light**).

**The fade against it**: Gaia's sound G visits (`gaia_guard.sound_visits`) less their median. The visits that are faint by the guard's
bar are left out of everything that follows except their own judgement, so no period or model is chosen with them. Gaia's normal visits are
folded on every period within WITHIN (a share) of TESS's kept period, in steps that move the phase by STEP of a cycle over Gaia's span, and
the period whose BINS-bin median model leaves the least median absolute residual is kept. Each fade's deepest visit (the faint visit
nearest its days, deepest of those) is set against the model's bin at its phase (bins with fewer than FEWEST normal visits take the
nearest bin that has them). The fade is **accounted for** where it is less than HALF its depth below the model there; **not** otherwise.

A star's word: **accounted for** where every fade is; **not accounted for** where none is; **partly** between. Accounted for means
consistent with a known kind of short variation the star has, seen at its faint phase; it is not shown that this is what Gaia saw.
"""
import collections
import json

import numpy as np
from astropy.timeseries import LombScargle

from gaia_fades_period import OUT
from gaia_tess import BIN, curves

FADES = OUT / "fades"
IDS = FADES / "s19_shallowest_100.txt"
FOLDER = FADES / "guard_lowered_shallowest"
SHORTEST, LONGEST, FALSE = 0.1, 5.0, 1e-3
BINS, HALF, FEWEST = 20, 0.5, 2
WITHIN, STEP = 0.003, 0.02


def binned(t, m):
    """Hour bins: (times, median magnitudes)."""
    k = np.floor(t / BIN).astype(np.int64)
    u, inv = np.unique(k, return_inverse=True)
    return np.array([t[inv == j].mean() for j in range(len(u))]), np.array([np.median(m[inv == j]) for j in range(len(u))])


def model(phase, m):
    """Each of BINS bins' median (NaN where fewer than FEWEST), and the bins' indices of the measurements."""
    b = np.minimum((phase * BINS).astype(int), BINS - 1)
    med = np.array([np.median(m[b == j]) if (b == j).sum() >= FEWEST else np.nan for j in range(BINS)])
    return med, b


def filled(med):
    """A bin with too few takes its nearest filled bin's median, round the cycle."""
    ok = np.flatnonzero(np.isfinite(med))
    if not len(ok):
        return med
    out = med.copy()
    for j in np.flatnonzero(~np.isfinite(med)):
        d = np.minimum(np.abs(ok - j), BINS - np.abs(ok - j))
        out[j] = med[ok[np.argmin(d)]]
    return out


def tess_variation(light):
    """(period, depth, false-alarm) of the strongest short variation, or None."""
    t = np.concatenate([c[0] for c in light])
    m = np.concatenate([c[1] for c in light])
    if len(t) < 200:
        return None
    t, m = binned(t, m)
    ls = LombScargle(t, m)
    f = np.linspace(1 / LONGEST, 1 / SHORTEST, 200_000)
    p = ls.power(f)
    best = f[np.argmax(p)]
    fap = float(ls.false_alarm_probability(p.max(), minimum_frequency=f[0], maximum_frequency=f[-1]))
    kept = None
    for period in (1 / best, 2 / best):
        med, b = model((t / period) % 1, m)
        med = filled(med)
        scatter = np.median(np.abs(m - med[b]))
        if kept is None or scatter < kept[2]:
            kept = (period, float(np.nanmax(med) - np.nanmedian(med)), scatter)
    return {"period": round(kept[0], 6), "depth": round(kept[1], 4), "false alarm": fap}


def against(x, period):
    from gaia_guard import sound_visits
    day, faint = sound_visits(FOLDER / "curves" / f"{x['source_id']}.parquet", x["typical"])
    if len(day) < 2 * BINS:
        return None
    g = _g(x, day)
    calm_t, calm_g = day[~faint], g[~faint]
    span = day.max() - day.min()
    step = STEP * period ** 2 / span
    trials = np.arange(period * (1 - WITHIN), period * (1 + WITHIN), step)
    best = None
    for p in trials:
        med, b = model((calm_t / p) % 1, calm_g)
        med = filled(med)
        r = np.median(np.abs(calm_g - med[b]))
        if best is None or r < best[1]:
            best = (p, r, med)
    p, _, med = best
    out = []
    for f in x["fades"]:
        near = np.flatnonzero(faint & (day >= f["mjd"][0] - 0.5) & (day <= f["mjd"][-1] + 0.5))
        if not len(near):
            out.append({"mjd": f["mjd"], "depth": f["depth"], "word": "no faint visit found"})
            continue
        k = near[np.argmax(g[near])]
        j = min(int(((day[k] / p) % 1) * BINS), BINS - 1)
        below = float(g[k] - med[j])
        out.append({"mjd": round(float(day[k]), 3), "depth": f["depth"], "below the model": round(below, 4),
                    "model there": round(float(med[j]), 4), "word": "accounted for" if below < HALF * f["depth"] else "not"})
    return {"Gaia period": round(float(p), 6), "fades": out}


def _g(x, day):
    """G less its median at the sound visits' days, read as sound_visits reads them."""
    import pyarrow.parquet as pq
    from gaia_curves import BAD_DAYS, MIN_CCDS, sound
    import gaia_fades as fades
    t = pq.read_table(FOLDER / "curves" / f"{x['source_id']}.parquet")
    d, g, ccds, over = (t[c].to_numpy(zero_copy_only=False).astype(float) for c in fades.COLUMNS[:4])
    k = np.flatnonzero(np.isfinite(d + g + over) & ~((d >= BAD_DAYS[0]) & (d <= BAD_DAYS[1])) & (ccds >= MIN_CCDS))
    k = k[sound(g[k], ccds[k], over[k])] if len(k) else k
    d, g = d[k] + fades.GAIA_MJD, g[k]
    assert len(d) == len(day) and np.allclose(d, day)
    return g - np.nanmedian(g)


def main():
    ids = IDS.read_text(encoding="utf-8").split()
    stars = {x["source_id"]: x for x in json.loads((FOLDER / "supported" / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    tess = json.loads((FOLDER / "supported" / "tess.json").read_text(encoding="utf-8"))
    out = {}
    for n, s in enumerate(ids, 1):
        x, v = stars[s], tess.get(s, {})
        light = curves(s, v) if v.get("TESS number") else []
        light = [(c[0], c[1]) for c in light if len(c[0])]
        if not light:
            out[s] = {"word": "no TESS light"}
            continue
        var = tess_variation(light)
        deepest = max(f["depth"] for f in x["fades"])
        if not var or var["false alarm"] >= FALSE or var["depth"] < HALF * deepest:
            out[s] = {"word": "no short variation", "TESS": var}
            continue
        got = against(x, var["period"])
        if not got:
            out[s] = {"word": "too few Gaia visits", "TESS": var}
            continue
        words = [f["word"] for f in got["fades"] if f["word"] in ("accounted for", "not")]
        word = ("accounted for" if words and all(w == "accounted for" for w in words) else "not accounted for" if not any(w == "accounted for" for w in words)
                else "partly")
        out[s] = {"word": word, "TESS": var, **got}
        print(s, word, var, flush=True)
        if n % 10 == 0:
            print(f"{n} of {len(ids)}", flush=True)
    result = {"what": __doc__.split("\n")[0], "stars": dict(collections.Counter(v["word"] for v in out.values())), "each": out}
    (FADES / "s19_100_short.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result["stars"], indent=1))


if __name__ == "__main__":
    main()
