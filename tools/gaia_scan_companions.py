"""Does a close companion at the edge of Gaia's window make a star read faint? The companion lead tested on stars not chosen for their fades.

    python tools/gaia_scan_companions.py      data/analysis/gaia_overlap/scan_companions.json; the scan law kept in data/gaia_scanlaw/
    python tools/gaia_scan_companions.py deep      scan_companions_deep.json: the second test, on the next FILES files of the shuffle

The lead (gaia-fades.md, 22 December 2026): in five stars with a near-equal companion under an arcsecond away, the fades fell on passes whose
scan put the companion near the edge of the window along the scan, where a fit for one star handles it worst. The end was chosen after looking,
so it is a lead. Here it is set against stars picked only for having such a companion.

The stars: parents in GaiaSourceEnvironment (DR4's search of the images about each star) in FILES region files taken in order from a fixed
shuffle (seed SEED), of G 10.5 to 14.5, with exactly one neighbour within REACH arcseconds, that one SEPARATION away and DELTA magnitudes
fainter or brighter as the lead's were (0.09 to 0.99 fainter), and none of the stars of the short fades; at most MOST. For each, every pass in DR4's
epoch photometry and the scan angle then (the commanded scan law, the field of view nearer the star, as tools/gaia_fades_scan.py reads it).
The companion's distance along the scan is set against half the window's length along it: 6 samples of 59 milliarcseconds for a star of G 13 or
fainter, 9 for a brighter one.

The test, fixed before the answer was read (22 December 2026). Passes at the edge have the companion within BAND arcseconds of the half-window;
passes outside have it farther than the half-window by CLEAR or more. A star counts with MANY passes or more of each. For each, the median G of
its edge passes less that of its outside passes. If these are above nought, one-sided Wilcoxon signed-rank p under 0.05, a companion at the edge
makes a star read faint, in stars not chosen for their fades, and the five fades are put down to it. If not, the lead is not borne out, and
the five stay as they were. Said too, not part of the test: the share of edge and of outside passes 0.08 mag or more fainter than the star's
median, over all the stars, and the same difference for the five. As a check of the reading, the five's fade passes must
fall as far along the scan as tools/gaia_fades_scan.py found (scan.json).

The first test failed (22 December 2026): edge passes are not fainter at the median. Found after looking: they were more often 0.08 mag or more
faint (7.4% against 4.2%; in 173 stars against 123). The second test, `deep`, fixed before its answer was read (22 December 2026): on the
next FILES files of the same shuffle, none read before, the same choice of stars and passes; a star counts with MANY edge and MANY outside
passes, and is "more" if its share of edge passes DEEP or more fainter than its median is above its share of outside passes so, "less" if
below. If "more" outnumbers "less", one-sided sign test p under 0.05, a companion at the window's edge makes deep faint passes in stars not
chosen for them, and such single faint passes in a star with a close companion are put down to it; if not, that second lead is not borne out.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fsspec
import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests
from scipy.stats import binomtest, wilcoxon

from gaia_curves import GAIA_MJD, blocks, bulk_folders
from gaia_fades_period import HERE

DR4 = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
PHOTOMETRY = DR4 + "Photometry/EpochPhotometry/"
ENVIRONMENT = DR4 + "Source_environment/GaiaSourceEnvironment/"
SCAN = DR4 + "Auxiliary/CommandedScanLaw/"
KEEP = Path(__file__).resolve().parent.parent / "data" / "gaia_scanlaw"
OUT = HERE.parent / "scan_companions.json"
SEED, FILES, MOST = 2026, 60, 400
REACH, SEPARATION, DELTA = 1.5, (0.6, 1.2), (0.0, 1.0)
SAMPLE = 0.059                  # arcseconds, one sample along the scan
BAND, CLEAR, MANY, DEEP = 0.15, 0.25, 3, 0.08
NEAR_TIME = 30 / 86400
LEAD = ["3380101745413607936", "2135687885400255872", "417782743177346560", "2581313351062249344", "2663223874955345152"]


def chosen(skip=0):
    """{parent: (ra, dec, G, separation, position angle, companion G)} for the stars the test takes, in the fixed order."""
    fades = {x["source_id"] for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    paths = sorted(p for ps in bulk_folders(ENVIRONMENT).values() for p in ps)
    order = np.random.default_rng(SEED).permutation(len(paths))[skip:skip + FILES]
    out = {}
    columns = ["parent_source_id", "ra", "dec", "phot_g_mean_mag", "distance_to_parent_source", "matched_to_parent"]
    for i in order:
        with fsspec.open(ENVIRONMENT + paths[i], block_size=2 ** 22).open() as f:
            t = pq.read_table(f, columns=columns).to_pandas()
        for parent, rows in t.groupby("parent_source_id"):
            mine = rows["matched_to_parent"].astype(bool)
            me = rows[mine]
            others = rows[~mine & (rows["distance_to_parent_source"] / 1000 <= REACH)]
            if len(me) != 1 or len(others) != 1 or str(parent) in fades:
                continue
            m, c = me.iloc[0], others.iloc[0]
            d_ra = (c["ra"] - m["ra"]) * np.cos(np.radians(m["dec"])) * 3600
            d_dec = (c["dec"] - m["dec"]) * 3600
            sep = float(np.hypot(d_ra, d_dec))
            if None in (m["phot_g_mean_mag"], c["phot_g_mean_mag"]) or not 10.5 <= m["phot_g_mean_mag"] <= 14.5:
                continue
            if SEPARATION[0] <= sep <= SEPARATION[1] and DELTA[0] <= c["phot_g_mean_mag"] - m["phot_g_mean_mag"] <= DELTA[1]:
                out[str(parent)] = (float(m["ra"]), float(m["dec"]), float(m["phot_g_mean_mag"]), sep,
                                    float(np.degrees(np.arctan2(d_ra, d_dec)) % 360), float(c["phot_g_mean_mag"]))
        print(f"{len(out)} stars after {paths[i]}", flush=True)
        if len(out) >= MOST:
            break
    return dict(list(out.items())[:MOST])


def passes(star):
    folders = bulk_folders(PHOTOMETRY)
    got = [b.filter(pc.equal(b["source_id"], int(star))) for b in blocks(int(star), folders, ["g_obs_time", "g_mag"], PHOTOMETRY)]
    rows = [r for b in got for r in b.to_pylist() if r["g_obs_time"] is not None and r["g_mag"] is not None]
    return star, (np.array([r["g_obs_time"] for r in rows]), np.array([r["g_mag"] for r in rows]))


def scan_law():
    """The scan law's files, kept here once read."""
    KEEP.mkdir(parents=True, exist_ok=True)
    files = [line.split("\t")[0].removeprefix("./") for line in requests.get(SCAN + "_data_file_sizes.txt", timeout=60).text.splitlines() if line.strip()]
    kept = []
    for path in files:
        here = KEEP / Path(path).name
        if not here.exists():
            with fsspec.open(SCAN + path, block_size=2 ** 24).open() as src, open(str(here) + ".part", "wb") as dst:
                while chunk := src.read(2 ** 24):
                    dst.write(chunk)
            Path(str(here) + ".part").rename(here)
        kept.append(here)
    return kept


def angles(wanted):
    """{star: scan angle at each of its times}, the scan law read a block at a time, every star's times at once; NaN where it has no moment near."""
    names = list(wanted)
    times = np.concatenate([wanted[s][0] for s in names])
    ra = np.concatenate([np.full(len(wanted[s][0]), wanted[s][1]) for s in names])
    dec = np.concatenate([np.full(len(wanted[s][0]), wanted[s][2]) for s in names])
    got = np.full(len(times), np.nan)
    columns = ["jd_time", "ra_fov1", "dec_fov1", "scan_angle_fov1", "ra_fov2", "dec_fov2", "scan_angle_fov2"]
    for path in scan_law():
        whole = pq.ParquetFile(path)
        field = whole.schema_arrow.get_field_index("jd_time")
        for g in range(whole.num_row_groups):
            span = whole.metadata.row_group(g).column(field).statistics
            inside = np.where((times >= span.min - NEAR_TIME) & (times <= span.max + NEAR_TIME))[0]
            if not len(inside):
                continue
            t = whole.read_row_group(g, columns=columns)
            jd = t["jd_time"].to_numpy()
            k = np.clip(np.searchsorted(jd, times[inside]), 1, len(jd) - 1)
            j = np.where(np.abs(jd[k - 1] - times[inside]) <= np.abs(jd[k] - times[inside]), k - 1, k)
            ok = np.abs(jd[j] - times[inside]) < NEAR_TIME
            i, j = inside[ok], j[ok]
            c = {n: t[n].to_numpy()[j] for n in columns[1:]}
            gap1 = np.hypot((c["ra_fov1"] - ra[i]) * np.cos(np.radians(dec[i])), c["dec_fov1"] - dec[i])
            gap2 = np.hypot((c["ra_fov2"] - ra[i]) * np.cos(np.radians(dec[i])), c["dec_fov2"] - dec[i])
            got[i] = np.where(gap1 <= gap2, c["scan_angle_fov1"], c["scan_angle_fov2"])
        print(f"scan law {path.name} read", flush=True)
    out, at = {}, 0
    for s in names:
        out[s] = got[at:at + len(wanted[s][0])]
        at += len(wanted[s][0])
    return out


def measure(g, sep, pa, times, mag, angle):
    half = (6 if g >= 13 else 9) * SAMPLE
    along = np.abs(sep * np.cos(np.radians(pa - angle)))
    k = np.isfinite(along)
    edge = k & (np.abs(along - half) <= BAND)
    outside = k & (along >= half + CLEAR)
    middle = np.median(mag[k]) if k.any() else np.nan
    res = {"half window": round(half, 3), "passes": int(k.sum()), "edge": int(edge.sum()), "outside": int(outside.sum()),
           "edge deep": int((edge & (mag >= middle + DEEP)).sum()), "outside deep": int((outside & (mag >= middle + DEEP)).sum())}
    if edge.sum() >= MANY and outside.sum() >= MANY:
        res["edge less outside"] = round(float(np.median(mag[edge]) - np.median(mag[outside])), 4)
    return res


def main(deep=False):
    stars = chosen(FILES if deep else 0)
    print(f"{len(stars)} stars chosen", flush=True)
    lead = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if x["source_id"] in LEAD}
    scans = json.loads((HERE / "scan.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(8) as pool:
        light = dict(pool.map(passes, list(stars) + LEAD))
    place = {s: (light[s][0], stars[s][0], stars[s][1]) for s in stars}
    place.update({s: (light[s][0], scans[s]["ra"], scans[s]["dec"]) for s in LEAD})
    scan = angles(place)
    out = {"stars": {}, "lead": {}}
    for s, (ra, dec, g, sep, pa, cg) in stars.items():
        out["stars"][s] = {"G": round(g, 3), "companion G": round(cg, 3), "separation": round(sep, 3), "position angle": round(pa, 1),
                           **measure(g, sep, pa, light[s][0], light[s][1], scan[s])}
    for s in LEAD:
        c = scans[s]
        g = lead[s].get("phot_g_mean_mag") or float(np.median(light[s][1]))
        out["lead"][s] = measure(g, c["separation"], c["position angle"], light[s][0], light[s][1], scan[s])
        fade = np.array([any(f["mjd"][0] - 0.01 <= x + GAIA_MJD <= f["mjd"][-1] + 0.01 for f in lead[s]["fades"]) for x in light[s][0]])
        along = np.abs(c["separation"] * np.cos(np.radians(c["position angle"] - scan[s][fade])))
        mine, theirs = np.sort(along[np.isfinite(along)]), np.sort(c["along the scan on fade passes"])
        out["lead"][s]["agrees with scan.json"] = bool(len(mine) == len(theirs) and np.allclose(mine, theirs, atol=0.002))
    d = [v["edge less outside"] for v in out["stars"].values() if "edge less outside" in v]
    test = {"stars counted": len(d)}
    if d:
        p = float(wilcoxon(d, alternative="greater").pvalue)
        test.update({"median difference": round(float(np.median(d)), 4), "one-sided p": p, "passes": bool(p < 0.05 and np.median(d) > 0)})
    v = out["stars"].values()
    test["edge passes deep"] = [sum(x["edge deep"] for x in v), sum(x["edge"] for x in v)]
    test["outside passes deep"] = [sum(x["outside deep"] for x in v), sum(x["outside"] for x in v)]
    counted = [x for x in v if x["edge"] >= MANY and x["outside"] >= MANY]
    more = sum(x["edge deep"] / x["edge"] > x["outside deep"] / x["outside"] for x in counted)
    less = sum(x["edge deep"] / x["edge"] < x["outside deep"] / x["outside"] for x in counted)
    p = float(binomtest(more, more + less, alternative="greater").pvalue) if more + less else None
    test["deep"] = {"stars counted": len(counted), "more": more, "less": less, "one-sided sign test p": p, "passes": bool(p is not None and p < 0.05)}
    out["test"] = test
    (OUT.with_name("scan_companions_deep.json") if deep else OUT).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(test))
    for s, x in out["lead"].items():
        print(s, x)


if __name__ == "__main__":
    main(sys.argv[1:2] == ["deep"])
