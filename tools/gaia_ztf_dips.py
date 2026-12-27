"""Dips in ZTF's light of the listed stars, found and scored as Tzanidakis et al. (2025) found and scored theirs: a second opinion from the ground.

    python tools/gaia_ztf_dips.py                 the 529 graded stars and S19's 81, with the planted check: fades/ztf_dips.json
    python tools/gaia_ztf_dips.py --plants 500    fewer planted dips (the default is PLANTS)
    python tools/gaia_ztf_dips.py --dwarfs        a random draw of fainter northern dwarfs, scored the same way: fades/ztf_dips_dwarfs.json

Tzanidakis et al. (2025, arXiv:2508.03964, sections III.2, III.3, III.5 and III.6; benchmarks/outside/dippers.md, recommendation 5) searched
ZTF for main-sequence dippers. Their steps, as reimplemented here (their public code has no licence and differs from the paper; it was read,
not copied, and the paper is followed where they differ):

- **Light.** ZTF's sound measurements as gaia_rare.ztf keeps them (`gaia_rare.clean`: flags, smeared images, hazy exposures), from the files
  kept under gaia_overlap/ground (fetched from IRSA only where none is kept, with gaia_rare.ztf's retries). g and r only. Each field and
  detector's light (`oid`) is taken from its own median, as gaia_rare.ztf does, since ours are IRSA's per-field curves, not Zubercal's joined one
  (a choice). A star needs MIN_POINTS in each band (theirs: 50 in each, III.2). Times are BJD (TDB) - 2400000.5.
- **Deviation** (their eq. 1): delta_i = (m_i - R) / sqrt(sigma_i^2 + S^2), R and S the biweight location and scale of the band's whole
  light (astropy). Not a running median: theirs is one location for the whole curve.
- **Peaks** (III.2): scipy find_peaks on r's delta, height PEAK, at least APART measurements apart (theirs: 3 and 50). A peak inside an
  earlier peak's window (below) is the same dip and is not counted again (a choice).
- **g.** A g measurement within G_WINDOW days of the r peak whose own delta exceeds G_Z (theirs: "within two days", and a z-score between g
  and r above 1 sigma at the dip's median time, which they leave undefined; here g's own deviation above 1 is taken as that z-score).
- **Window** (III.3): from the peak outward to the nearest measurement on each side back within half a scale of the location (m - R < S/2).
  The r measurements between are the dip's, N_det; its **span** runs from the first to the last of them, its **length** is the span, at
  least a day (a choice: the returns can sit across a season's gap).
- **Gaussian** (III.2, III.3): R + A exp(-(t - mu)^2 / 2 s^2) fitted to the r measurements of the window and a length either side, errors as in
  delta; FWHM = 2.355 s, chi^2 per degree of freedom (n - 3, at least 1; they say only "chi-square"; per degree is chosen so that a dip's
  chi^2 does not grow with its points). s is held under the width of the light fitted.
- **Score** (their eq. 2): S = [1 / ln(N+1)^N] sum_i (delta_i / 2 * FWHM_i * N_det,i / chi^2_i), over the star's N kept dips, read as
  (ln(N+1))^N. They lower or cancel narrow (FWHM < 1.5 d), shallow and "suspiciously perfect" fits with no numbers given; here a dip under
  NARROW days adds nothing, delta under PEAK never starts one, and chi^2 is floored at CHI_FLOOR so that a perfect fit earns no more than an
  honest one (choices). A dip is **kept** where g bears it out, N_det >= MIN_DET (theirs: 3, III.6) and its FWHM is at least NARROW. Each
  dip's own score is what S would be were it the star's only dip.
- **Cuts** (III.6): log10 S > LOG_SCORE (3) and skewness > SKEW (0.6). The paper does not say skewness of what; their code takes
  scipy.stats.skew of the star's magnitudes, so the star's r light is used here, fainter being larger. A dip's own asymmetry is given as
  the shape alpha of a skew-normal fitted as the Gaussian is (at least SKEW_POINTS measurements in its window), for reading only.
- **Gaia.** A dip **coincides** with Gaia where one of the star's faint G visits (gaia_guard.sound_visits, gaia_fades.told's bar) falls
  between its first and last measurement widened by half its length each side; the nearest faint visit's distance is given in any case.
  Gaia DR4's light ends in January 2020 and ZTF's starts in March 2018, so only dips of 2018 and 2019 can coincide.
- **Shared nights** (their III.4, cut down): for each kept dip, how many other stars here have an r peak within 0.5 d of its peak. Their
  bogus nights held 10^4 of 63 million stars; with 610 stars no number is a verdict, so it is given, not cut on.

The planted check (their III.5): PLANTS skew-normal dips, depth 0.05 to 0.3 mag, FWHM 1 to 30 days, shape -0.5 to 0.5, the same depth in g
and r, centred on a real r time, added to the real light (real times, real errors, real scatter: no noise is made up) of explained stars
(gaia_triage.REGULAR), in two sets: **paper's rule**, none of whose r measurements reaches delta PEAK, their control's rule, which among
ours leaves mostly thinly measured light; and **no kept dip**, those in which the search keeps no dip, closer to our usual cadence. **Peak**:
an r peak at delta PEAK within reach of the planted centre (its FWHM, at least a day); **found**: and g bears it out; **kept**: a kept dip
there; **paper**: kept with the star's log10 S > 3 and N_det >= 3, their criterion; **with skew**: and the star's skewness over SKEW, which
their check left out.

Words (docs/stellar-workflow.md): a ZTF dip at a Gaia fade is consistent with the fade being the star's; a dip's score is not a probability,
and no dip found where ZTF's light is thin says nothing.
"""
import argparse
import collections
import io
import json
import math
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_ground import OUT

FADES = OUT / "fades"
S19 = OUT.parent.parent.parent / ".jobs" / "s19_81.txt"
WRITE = FADES / "ztf_dips.json"
MIN_POINTS = 50         # measurements in each of g and r (their III.2)
PEAK = 3.0              # r deviation of a peak (III.2)
APART = 50              # measurements between peaks (III.2)
G_WINDOW = 2.0          # days from the r peak to a g measurement (III.2)
G_Z = 1.0               # g's deviation there (their "1 sigma", III.2)
RETURN = 0.5            # scales from the location at which the light is back (III.3)
MIN_DET = 3             # r measurements in a dip (III.6)
NARROW = 1.5            # days of FWHM under which a dip adds nothing (III.3)
CHI_FLOOR = 1.0         # least chi^2 per degree counted (a choice)
LOG_SCORE = 3.0         # log10 S (III.6)
SKEW = 0.6              # the star's r skewness (III.6)
SKEW_POINTS = 4         # measurements in a window for a skew-normal fit
SHARED_DAYS = 0.5       # their nights' half width (III.4)
FWHM = 2.0 * math.sqrt(2.0 * math.log(2.0))
PLANTS, SEED = 3000, 1
DEPTHS, LENGTHS, SHAPES = (0.05, 0.3), (1.0, 30.0), (-0.5, 0.5)
DEPTH_BINS, LENGTH_BINS = (0.05, 0.1, 0.2, 0.3), (1.0, 3.0, 10.0, 30.0)


def read(star, ra, dec):
    """{band: (times, magnitudes from each oid's median, errors)} of ZTF's sound g and r light, sorted by time."""
    import pandas as pd
    import gaia_rare
    path = OUT / "ground" / f"ztf-{star}.csv"
    if not path.exists():
        gaia_rare.ztf(star, at=(ra, dec))
    d = gaia_rare.clean(pd.read_csv(io.StringIO(path.read_text(encoding="utf-8"))))
    out = {}
    for band, code in (("g", "zg"), ("r", "zr")):
        b = d[d.filtercode == code]
        if not len(b):
            out[band] = (np.empty(0), np.empty(0), np.empty(0))
            continue
        t = gaia_rare.at_the_sun(b.mjd.to_numpy() + b.exptime.to_numpy() / 2 / 86400, ra, dec)
        m = (b.mag - b.groupby("oid").mag.transform("median")).to_numpy()
        k = np.argsort(t)
        out[band] = (t[k], m[k], b.magerr.to_numpy()[k])
    return out


def deviation(m, e):
    """(delta, R, S) of their eq. 1."""
    from astropy.stats import biweight_location, biweight_scale
    R, S = float(biweight_location(m)), float(biweight_scale(m))
    return (m - R) / np.sqrt(e ** 2 + S ** 2), R, S


def gaussian(t, R, A, mu, s):
    return R + A * np.exp(-0.5 * ((t - mu) / s) ** 2)


def skewed(t, R, A, xi, w, alpha):
    """A skew-normal dip of depth A (its highest point A above R)."""
    from scipy.stats import skewnorm
    grid = np.linspace(-4, 4, 801)
    top = skewnorm.pdf(grid, alpha).max()
    return R + A * skewnorm.pdf((t - xi) / w, alpha) / top


def fit(model, t, m, err, p0, lower, upper):
    from scipy.optimize import curve_fit
    try:
        p, _ = curve_fit(model, t, m, p0=p0, sigma=err, bounds=(lower, upper), maxfev=4000)
    except (RuntimeError, ValueError):
        return None
    return p


def dips(light, faint=()):
    """(the star's summary, its dips) by the steps above. `light`: read's dict; `faint`: days of Gaia's faint G visits."""
    from scipy.signal import find_peaks
    from scipy.stats import skew
    tr, mr, er = light["r"]
    tg, mg, eg = light["g"]
    star = {"r points": int(len(tr)), "g points": int(len(tg))}
    if len(tr) < MIN_POINTS or len(tg) < MIN_POINTS:
        return {**star, "enough": False}, []
    dr, R, S = deviation(mr, er)
    dg, _, _ = deviation(mg, eg)
    err = np.sqrt(er ** 2 + S ** 2)
    star.update({"enough": True, "R": round(R, 4), "S": round(S, 4), "skewness": round(float(skew(mr)), 3),
                 "highest r deviation": round(float(dr.max()), 2)})
    peaks, _ = find_peaks(dr, height=PEAK, distance=APART)
    faint = np.asarray(faint, float)
    out = []
    for p in peaks:
        if out and tr[p] <= out[-1]["last"]:
            continue
        lo = p
        while lo > 0 and mr[lo - 1] - R >= RETURN * S:
            lo -= 1
        hi = p
        while hi < len(tr) - 1 and mr[hi + 1] - R >= RETURN * S:
            hi += 1
        n = hi - lo + 1
        span = float(tr[hi] - tr[lo])
        length = max(span, 1.0)
        near = np.abs(tg - tr[p]) <= G_WINDOW
        gz = float(dg[near].max()) if near.any() else None
        k = (tr >= tr[lo] - length) & (tr <= tr[hi] + length)
        width = float(tr[k].max() - tr[k].min()) + 1.0
        depth = float(mr[lo:hi + 1].max() - R)
        g = fit(lambda t, A, mu, s: gaussian(t, R, A, mu, s), tr[k], mr[k], err[k], (max(depth, 1e-3), tr[p], max(span / FWHM, 0.3)),
                (0, tr[lo] - length, 0.02), (5, tr[hi] + length, width))
        if g is None:
            fwhm, chi = None, None
        else:
            resid = (mr[k] - gaussian(tr[k], R, *g)) / err[k]
            fwhm, chi = float(FWHM * g[2]), float(np.sum(resid ** 2) / max(k.sum() - 3, 1))
        alpha = None
        if n >= SKEW_POINTS:
            q = fit(lambda t, A, xi, w, a: skewed(t, R, A, xi, w, a), tr[k], mr[k], err[k],
                    (max(depth, 1e-3), tr[p], max(span / FWHM, 0.3), 0.0), (0, tr[lo] - length, 0.02, -10), (5, tr[hi] + length, width, 10))
            alpha = None if q is None else round(float(q[3]), 2)
        kept = gz is not None and gz > G_Z and n >= MIN_DET and fwhm is not None and fwhm >= NARROW
        add = float(dr[p] / 2 * fwhm * n / max(chi, CHI_FLOOR)) if kept else 0.0
        lo_t, hi_t = tr[lo] - length / 2, tr[hi] + length / 2
        hit = faint[(faint >= lo_t) & (faint <= hi_t)]
        out.append({"peak": round(float(tr[p]), 4), "deviation": round(float(dr[p]), 2), "depth": round(depth, 4), "points": int(n),
                    "first": round(float(tr[lo]), 4), "last": round(float(tr[hi]), 4), "length": round(length, 3),
                    "g deviation": None if gz is None else round(gz, 2), "g bears it out": bool(gz is not None and gz > G_Z),
                    "FWHM": None if fwhm is None else round(fwhm, 3), "chi2 per degree": None if chi is None else round(chi, 3),
                    "skew-normal alpha": alpha, "kept": bool(kept), "adds": round(add, 2),
                    "score alone": round(add / math.log(2), 2) if kept else 0.0,
                    "Gaia faint visits in it": [round(float(x), 4) for x in hit], "coincides with Gaia": bool(len(hit)),
                    "nearest Gaia faint visit, days": round(float(np.abs(faint - tr[p]).min()), 2) if len(faint) else None})
    kept = [d for d in out if d["kept"]]
    total = sum(d["adds"] for d in kept)
    score = total / math.log(len(kept) + 1) ** len(kept) if kept else 0.0
    star.update({"peaks": len(out), "kept dips": len(kept), "score": round(score, 2),
                 "log10 score": round(math.log10(score), 3) if score > 0 else None,
                 "passes": bool(score > 0 and math.log10(score) > LOG_SCORE and star["skewness"] > SKEW)})
    return star, out


def faint_visits(path, typical):
    import gaia_guard
    if not path.exists():
        return []
    day, f = gaia_guard.sound_visits(path, typical)
    return [float(x) for x in day[f]]


def one(job):
    star, ra, dec, curve, typical = job
    try:
        light = read(star, ra, dec)
    except SystemExit as e:
        return star, {"error": str(e)}, [], None
    faint = faint_visits(curve, typical) if curve else []
    summary, found = dips(light, faint)
    summary["Gaia faint visits"] = len(faint)
    return star, summary, found, light


def stars():
    """[(source_id, ra, dec, Gaia curve, typical, set)] for the 529 graded and S19's 81."""
    from gaia_triage import TARGET_FOLDERS
    listed = {x["source_id"]: x for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}
    graded = json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))
    jobs = [(s, listed[s]["ra"], listed[s]["dec"], FADES / "curves" / f"{s}.parquet", listed[s]["typical"], "graded") for s in graded]
    folders = {}
    for f in TARGET_FOLDERS:
        for x in json.loads((FADES / f / "list.json").read_text(encoding="utf-8"))["stars"]:
            if (FADES / f / "curves" / f"{x['source_id']}.parquet").exists():
                folders.setdefault(x["source_id"], (FADES / f / "curves" / f"{x['source_id']}.parquet", x["typical"]))
    for line in S19.read_text(encoding="utf-8").split():
        s, ra, dec = line.split(":")
        curve, typical = folders.get(s, (None, None))
        jobs.append((s, float(ra), float(dec), curve, typical, "S19"))
    return jobs, graded


def plant(light, depth, fwhm, alpha, centre):
    """The light with a skew-normal dip, its highest point `depth` mag down at `centre`, added to both bands."""
    from scipy.stats import skewnorm
    w = fwhm / FWHM
    grid = np.linspace(-4, 4, 801)
    mode = grid[np.argmax(skewnorm.pdf(grid, alpha))]
    xi = centre - mode * w
    return {b: (t, m + skewed(t, 0.0, depth, xi, w, alpha), e) for b, (t, m, e) in light.items()}


def recovered(light, centre, fwhm):
    summary, found = dips(light)
    reach = max(fwhm, 1.0)
    near = [d for d in found if abs(d["peak"] - centre) <= reach]
    got = {"peak": bool(near), "found": any(d["g bears it out"] for d in near), "kept": any(d["kept"] for d in near)}
    got["paper"] = got["kept"] and summary["log10 score"] is not None and summary["log10 score"] > LOG_SCORE
    got["with skew"] = got["paper"] and summary["skewness"] > SKEW
    return got


def planted_batch(job):
    lights, rows = job
    out = []
    for i, depth, fwhm, alpha, u in rows:
        light = lights[i]
        t = light["r"][0]
        centre = float(t[int(u * len(t)) % len(t)])
        out.append((depth, fwhm, alpha, recovered(plant(light, depth, fwhm, alpha, centre), centre, fwhm)))
    return out


def planted(controls, number, workers=2, seed=SEED):
    """Recovery of `number` planted dips in the `controls` (lights), by depth and FWHM."""
    rng = np.random.default_rng(seed)
    rows = [(int(rng.integers(len(controls))), float(rng.uniform(*DEPTHS)), float(rng.uniform(*LENGTHS)), float(rng.uniform(*SHAPES)),
             float(rng.uniform())) for _ in range(number)]
    chunks = [rows[k::workers * 4] for k in range(workers * 4)]
    with ProcessPoolExecutor(workers) as pool:
        done = [r for got in pool.map(planted_batch, [(controls, c) for c in chunks]) for r in got]
    return table(done)


def table(done):
    out = []
    for a, b in zip(DEPTH_BINS, DEPTH_BINS[1:]):
        for c, d in zip(LENGTH_BINS, LENGTH_BINS[1:]):
            cell = [g for depth, fwhm, _, g in done if a <= depth < b and c <= fwhm < d]
            out.append({"depth": [a, b], "FWHM days": [c, d], "planted": len(cell),
                        **{w: round(sum(g[w] for g in cell) / len(cell), 3) if cell else None for w in ("peak", "found", "kept", "paper", "with skew")}})
    total = {w: round(sum(g[w] for *_, g in done) / len(done), 3) for w in ("peak", "found", "kept", "paper", "with skew")} if done else {}
    return {"planted": len(done), "all": total, "cells": out}


def compare(rows, graded):
    """The score and its parts in not explained against explained stars."""
    from gaia_triage import REGULAR, auc
    groups = {"not explained": [], "explained": [], "other grades": []}
    for s, v in rows.items():
        if s not in graded or not v.get("enough"):
            continue
        level = graded[s]["level"]
        groups["not explained" if level == "not explained" else "explained" if level in REGULAR else "other grades"].append(v)
    out = {}
    for name, g in groups.items():
        logs = [v["log10 score"] for v in g if v["log10 score"] is not None]
        out[name] = {"stars with enough ZTF": len(g), "with an r peak": sum(v["peaks"] > 0 for v in g),
                     "with a kept dip": sum(v["kept dips"] > 0 for v in g), "log10 score > 3": sum(x > LOG_SCORE for x in logs),
                     "skewness > 0.6": sum(v["skewness"] > SKEW for v in g), "passing both cuts": sum(v["passes"] for v in g),
                     "median log10 score of the scored": round(float(np.median(logs)), 3) if logs else None,
                     "median skewness": round(float(np.median([v["skewness"] for v in g])), 3) if g else None,
                     "median r points": int(np.median([v["r points"] for v in g])) if g else None}
    a, b = groups["not explained"], groups["explained"]
    rng = np.random.default_rng(SEED)
    for what in ("score", "skewness"):
        x, y = [v[what] for v in a], [v[what] for v in b]
        real = auc(x, y)
        both = np.array(x + y)
        draws = []
        for _ in range(2000):
            p = rng.permutation(len(both))
            draws.append(auc(both[p[:len(x)]], both[p[len(x):]]))
        out[f"AUC of {what}, not explained over explained"] = None if real is None else round(real, 3)
        out[f"chance of the {what} AUC"] = None if real is None else round(float(np.mean(np.abs(np.array(draws) - 0.5) >= abs(real - 0.5))), 4)
    return out


def main():
    from gaia_triage import REGULAR
    ap = argparse.ArgumentParser()
    ap.add_argument("--plants", type=int, default=PLANTS)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    jobs, graded = stars()
    which = {s: w for s, *_, w in jobs}
    rows, found, lights = {}, {}, {}
    with ProcessPoolExecutor(args.workers) as pool:
        for star, summary, got, light in pool.map(one, [j[:5] for j in jobs], chunksize=8):
            rows[star], found[star] = summary, got
            if light is not None and which[star] == "graded":
                lights[star] = light
    peaks = [(s, d["peak"]) for s, got in found.items() for d in got]
    for s, got in found.items():
        for d in got:
            d["other stars peaking within 0.5 d"] = len({o for o, t in peaks if o != s and abs(t - d["peak"]) <= SHARED_DAYS})
    ordinary = [s for s in lights if graded[s]["level"] in REGULAR and rows[s].get("enough")]
    sets = {"paper's rule": [s for s in ordinary if rows[s]["highest r deviation"] < PEAK], "no kept dip": [s for s in ordinary if not rows[s]["kept dips"]]}
    plants = {}
    for name, chosen in sets.items():
        print(f"{name}: {len(chosen)} explained stars, median {np.median([rows[s]['r points'] for s in chosen]):.0f} r measurements")
        plants[name] = {"control stars": len(chosen), "median r points": int(np.median([rows[s]["r points"] for s in chosen])),
                        **planted([lights[s] for s in chosen], args.plants, args.workers)} if chosen else {"control stars": 0}
    coincide = [{"source_id": s, "peak": d["peak"], "depth": d["depth"], "length": d["length"], "FWHM": d["FWHM"], "points": d["points"],
                 "skew-normal alpha": d["skew-normal alpha"], "score alone": d["score alone"], "star skewness": rows[s]["skewness"],
                 "star log10 score": rows[s]["log10 score"], "star passes": rows[s]["passes"], "Gaia faint visits in it": d["Gaia faint visits in it"],
                 "other stars peaking within 0.5 d": d["other stars peaking within 0.5 d"]}
                for s, got in found.items() if which[s] == "S19" for d in got if d["kept"] and d["coincides with Gaia"]]
    out = {"method": "Tzanidakis et al. (2025) eqs. 1 and 2, sections III.2 to III.6, as tools/gaia_ztf_dips.py's docstring says",
           "parameters": {"MIN_POINTS": MIN_POINTS, "PEAK": PEAK, "APART": APART, "G_WINDOW": G_WINDOW, "G_Z": G_Z, "RETURN": RETURN,
                          "MIN_DET": MIN_DET, "NARROW": NARROW, "CHI_FLOOR": CHI_FLOOR, "LOG_SCORE": LOG_SCORE, "SKEW": SKEW},
           "counts": {w: collections.Counter("enough" if rows[s].get("enough") else "error" if "error" in rows[s] else "too few"
                                              for s in rows if which[s] == w) for w in ("graded", "S19")},
           "grades": compare({s: v for s, v in rows.items() if which[s] == "graded"}, graded),
           "planted": plants,
           "S19 kept dips at a Gaia faint visit": coincide,
           "stars": {s: {"set": which[s], **({"level": graded[s]["level"]} if s in graded else {}), **rows[s], "dips": found[s]} for s in rows}}
    WRITE.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("counts", "grades")}, indent=1))
    print(json.dumps({k: v for k, v in out["planted"].items()}, indent=1))
    print(json.dumps(coincide, indent=1))
    print(f"written {WRITE}")


DWARFS = 3000           # northern dwarfs drawn
DWARF_SAMPLE = OUT / "dwarfs_sample.json"
DWARF_WRITE = FADES / "ztf_dips_dwarfs.json"
DWARF_PIXELS = 80       # HEALPix level-5 pixels drawn (about half lie north of -5 degrees)
DWARF_WAITS = (60, 300, 900, 1800, 3600, 3600)   # seconds between rounds of every Gaia route, the archive being often down
DWARF_QUERY = ("SELECT TOP 50000 source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag - phot_rp_mean_mag AS bp_rp, parallax FROM {table} "
               "WHERE source_id BETWEEN {lo} AND {hi} AND dec > -5 AND phot_g_mean_mag >= 14 AND phot_g_mean_mag < 17 "
               "AND parallax > 5 * parallax_error AND ruwe < 1.4 AND phot_bp_mean_mag - phot_rp_mean_mag BETWEEN 0.5 AND 2.2 "
               "AND phot_g_mean_mag + 5 * LOG10(parallax / 100) BETWEEN 3 AND 8")   # in the columns every copy holds, GAVO's DR3 lite too


ZTF_HATS = "s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats"   # IRSA's ZTF DR24 light curves in HATS, read anonymously
HATS_BATCH = 150        # stars a crossmatch


def hats_lights(stars):
    """{source_id: read()'s dict} for [(source_id, ra, dec)], from ZTF DR24's light curves in HATS (lsdb), in one crossmatch: each ZTF
    object (field, filter, detector) within 1.5 arcseconds, its catflags-0 measurements, objects of 15 or more kept, each taken from its own
    median as read() does. The release's files carry no sharp, chi or limitmag, so gaia_rare.clean's smeared and hazy cuts are not made;
    hmjd is heliocentric, within seconds of read()'s barycentric times."""
    import dask
    import lsdb
    import pandas as pd
    cat = lsdb.open_catalog(ZTF_HATS, storage_options={"anon": True})
    order = sorted(stars, key=lambda x: int(x[0]))         # a source_id holds its sky pixel, so neighbours share a batch
    rows = []
    for k in range(0, len(order), HATS_BATCH):            # in batches, one partition at a time: the whole crossmatch at once took 55 GB
        batch = order[k:k + HATS_BATCH]
        left = lsdb.from_dataframe(pd.DataFrame([{"source_id": s, "ra": ra, "dec": dec} for s, ra, dec in batch]), ra_column="ra", dec_column="dec")
        with dask.config.set(scheduler="synchronous"):
            m = left.crossmatch(cat, radius_arcsec=1.5, n_neighbors=20, suffixes=("", "_z")).compute()
        rows += list(zip(m["source_id"], m["filterid_z"], m["lightcurve_z"]))
        print(f"ZTF light read for {min(k + HATS_BATCH, len(order))} of {len(order)} stars", flush=True)
    parts = {}
    for sid, fid, lc in rows:
        band = {1: "g", 2: "r"}.get(int(fid))
        if band is None or lc is None or not len(lc):
            continue
        t, mag, err, flag = (np.asarray(lc[c], float) for c in ("hmjd", "mag", "magerr", "catflags"))
        ok = (flag == 0) & np.isfinite(t + mag + err)
        if ok.sum() < 15:
            continue
        parts.setdefault(str(sid), {}).setdefault(band, []).append((t[ok], mag[ok] - np.median(mag[ok]), err[ok]))
    out = {}
    for sid, bands in parts.items():
        out[sid] = {}
        for band in ("g", "r"):
            got = bands.get(band, [])
            if not got:
                out[sid][band] = (np.empty(0), np.empty(0), np.empty(0))
                continue
            t, mag, err = (np.concatenate(x) for x in zip(*got))
            k = np.argsort(t)
            out[sid][band] = (t[k], mag[k], err[k])
    return out


def hats_one(job):
    star, light = job
    summary, found = dips(light, ())
    summary["Gaia faint visits"] = 0
    return star, summary, found, None


def dwarfs():
    """The search the review left for fainter stars (S19): Tzanidakis and others looked for dippers among main-sequence stars fainter than
    the search's G 14. Fixed before any light is read: DWARF_PIXELS HEALPix level-5 pixels drawn at random (seed SEED), read by source_id range
    (a whole-sky scan timed out at the archive), and DWARFS stars drawn at random (the same seed) from those found there north of -5
    degrees, G 14 to 17, parallax over error above 5, RUWE under 1.4, BP-RP 0.5 to 2.2 and absolute G (from the parallax, not
    dereddened) 3 to 8, the main sequence of their sample; the draw is kept (gaia_overlap/dwarfs_sample.json) so a rerun reads the same
    stars. Each is scored as the listed stars were (no Gaia faint visits), its light read in one crossmatch from ZTF DR24's HATS files
    (hats_lights; IRSA's per-star service took one to two minutes a star). Tzanidakis and others' own 81 candidates (inputs/tz2025_dippers.csv)
    are scored beside them as stars that must come back: the share of them passing both cuts (log10 S > 3, skewness > 0.6) is how much the
    reimplementation finds of what they found. A dwarf passing both is a star to look at, not a dipper: each goes through gaia_known and the
    usual checks after; kept dips on the same night as other stars' (SHARED_DAYS) are counted as the night's, as they did. Writes
    fades/ztf_dips_dwarfs.json."""
    import csv
    import catalogues
    if DWARF_SAMPLE.exists():
        sample = json.loads(DWARF_SAMPLE.read_text(encoding="utf-8"))
    else:
        rng = np.random.default_rng(SEED)
        pixels = sorted(int(p) for p in rng.choice(12 * 4 ** 5, DWARF_PIXELS, replace=False))
        step = 4 ** 7 * 2 ** 35
        found, routes = [], set()
        for n, p in enumerate(pixels, 1):
            q = DWARF_QUERY.format(table="{gaia_source}", lo=p * step, hi=(p + 1) * step - 1)
            rows, route = catalogues.gaia(q, dr3=q, timeout=300, waits=DWARF_WAITS)
            routes.add(route)
            found += [{k: (str(r[k]) if k == "source_id" else float(r[k])) for k in ("source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax")}
                      for r in rows]
            print(f"pixel {n} of {len(pixels)}: {len(rows)} dwarfs", flush=True)
        pick = sorted(rng.choice(len(found), min(DWARFS, len(found)), replace=False))
        sample = {"query": DWARF_QUERY, "pixels": pixels, "route": ", ".join(sorted(routes)), "found in the pixels": len(found),
                  "stars": [found[k] for k in pick]}
        DWARF_SAMPLE.write_text(json.dumps(sample, indent=1) + "\n", encoding="utf-8")
    print(f"{len(sample['stars'])} dwarfs drawn ({sample['route']})", flush=True)
    jobs = [(x["source_id"], x["ra"], x["dec"], None, None, "dwarf") for x in sample["stars"]]
    with open(OUT / "inputs" / "tz2025_dippers.csv", encoding="utf-8") as f:
        jobs += [(r["source_id"].strip(), float(r["ra"]), float(r["dec"]), None, None, "their candidate") for r in csv.DictReader(f)]
    which = {j[0]: j[5] for j in jobs}
    rows, found = {}, {}
    print(f"reading {len(jobs)} stars' ZTF light from {ZTF_HATS}", flush=True)
    lights = hats_lights([j[:3] for j in jobs])
    print(f"{len(lights)} of {len(jobs)} have ZTF light there", flush=True)
    for s in which:
        if s not in lights:
            rows[s], found[s] = {"r points": 0, "g points": 0, "enough": False, "no ZTF object within 1.5 arcsec": True}, []
    with ProcessPoolExecutor(4) as pool:
        for k, (star, summary, got, _) in enumerate(pool.map(hats_one, list(lights.items()), chunksize=8), 1):
            rows[star], found[star] = summary, got
            if k % 500 == 0:
                print(f"{k} of {len(lights)} scored", flush=True)
    peaks = [(s, d["peak"]) for s, got in found.items() for d in got if d["kept"]]
    for s, got in found.items():
        for d in got:
            d["other stars peaking within 0.5 d"] = len({o for o, t in peaks if o != s and abs(t - d["peak"]) <= SHARED_DAYS})
    out = {"method": "as fades/ztf_dips.json, on the stars dwarfs() draws, their light from ZTF DR24 in HATS (hats_lights: no smeared or hazy cut)", "query": sample["query"], "route": sample["route"], "sets": {}}
    for w in ("dwarf", "their candidate"):
        mine = [s for s in rows if which[s] == w]
        ok = [s for s in mine if rows[s].get("enough")]
        logs = [rows[s]["log10 score"] for s in ok if rows[s]["log10 score"] is not None]
        passing = [s for s in ok if rows[s]["passes"]]
        out["sets"][w] = {"stars": len(mine), "with enough ZTF": len(ok), "errors": sum("error" in rows[s] for s in mine),
                          "with a kept dip": sum(rows[s]["kept dips"] > 0 for s in ok), "log10 score > 3": sum(x > LOG_SCORE for x in logs),
                          "passing both cuts": len(passing), "share passing of those with enough": round(len(passing) / len(ok), 4) if ok else None,
                          "passing, every kept dip shared with another star's night": sum(
                              all(d["other stars peaking within 0.5 d"] for d in found[s] if d["kept"]) for s in passing)}
        print(w, out["sets"][w], flush=True)
    out["passing dwarfs"] = [{"source_id": s, **{k: rows[s][k] for k in ("log10 score", "skewness", "kept dips", "r points")},
                              "dips": [d for d in found[s] if d["kept"]]} for s in rows if which[s] == "dwarf" and rows[s].get("passes")]
    out["stars"] = {s: {"set": which[s], **rows[s]} for s in rows}
    DWARF_WRITE.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"written {DWARF_WRITE}")


if __name__ == "__main__":
    import sys
    dwarfs() if "--dwarfs" in sys.argv[1:] else main()
