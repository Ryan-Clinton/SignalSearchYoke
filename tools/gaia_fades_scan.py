"""Did a close companion fall out of Gaia's window on the passes that faded? Each pass's scan direction, from DR4's commanded scan law.

    python tools/gaia_fades_scan.py SOURCE_ID ...      data/analysis/gaia_overlap/fades/scan.json

A companion within an arcsecond shares the star's window on some passes and not on others, by the way Gaia scanned: the window is narrow along
the scan (12 samples of 59 milliarcseconds for most stars of G 13 or fainter, 18 for brighter ones), wide across it. If a star's fades are its
companion's light left out, they fall on passes whose scan put the companion far along it from the star, and the star is fainter the farther.
For each star: the companion Gaia found about it (GaiaSourceEnvironment; the row marked matched_to_parent is the star itself, left out; its
place gives the position angle), every pass of the star in the epoch photometry, and the scan angle at each (the commanded scan law at the
nearest moment, from whichever field of view pointed nearer the star). Said: the companion's distance along the scan at each pass, the passes
of the fades (ranked.json) beside the others, and the rank correlation between that distance and the star's magnitude. The scan law's angle
is read as the scan's direction east of north; a companion is then |separation x cos(position angle - scan angle)| along it. The distance
across the scan is said too, in case the angle is reckoned the other way.
"""
import json
import sys

import fsspec
import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests
from scipy.stats import spearmanr

from gaia_curves import GAIA_MJD, blocks, bulk_folders
from gaia_fades_period import HERE

DR4 = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
PHOTOMETRY = DR4 + "Photometry/EpochPhotometry/"
ENVIRONMENT = DR4 + "Source_environment/GaiaSourceEnvironment/"
SCAN = DR4 + "Auxiliary/CommandedScanLaw/"
EDGE = 0.01                     # days either side of a fade's first and last faint measurement
NEAR_TIME = 30 / 86400          # days: the scan law is given every few seconds


def companion(star):
    folders = bulk_folders(ENVIRONMENT)
    rows = [r for b in blocks(star, folders, ["parent_source_id", "ra", "dec", "phot_g_mean_mag", "distance_to_parent_source", "matched_to_parent"], ENVIRONMENT)
            for r in b.to_pylist()]
    mine = [r for r in rows if r["parent_source_id"] == star]
    me = next((r for r in mine if r["matched_to_parent"]), None)
    others = [r for r in mine if not r["matched_to_parent"]]
    if not me or not others:
        return None
    c = min(others, key=lambda r: r["distance_to_parent_source"])
    d_ra = (c["ra"] - me["ra"]) * np.cos(np.radians(me["dec"])) * 3600
    d_dec = (c["dec"] - me["dec"]) * 3600
    return {"ra": me["ra"], "dec": me["dec"], "separation": float(np.hypot(d_ra, d_dec)), "position angle": float(np.degrees(np.arctan2(d_ra, d_dec)) % 360),
            "companion G": c["phot_g_mean_mag"]}


def passes(star):
    folders = bulk_folders(PHOTOMETRY)
    got = [b.filter(pc.equal(b["source_id"], star)) for b in blocks(star, folders, ["transit_id", "g_obs_time", "g_mag", "g_n_obs"], PHOTOMETRY)]
    rows = [r for b in got for r in b.to_pylist() if r["g_obs_time"] is not None and r["g_mag"] is not None]
    return np.array([r["g_obs_time"] for r in rows]), np.array([r["g_mag"] for r in rows])


def scan_angles(times, ra, dec):
    """The scan angle at each time, from the field of view nearer the star; NaN where the scan law has no moment near."""
    files = [line.split("\t")[0].removeprefix("./") for line in requests.get(SCAN + "_data_file_sizes.txt", timeout=60).text.splitlines() if line.strip()]
    out = np.full(len(times), np.nan)
    columns = ["jd_time", "ra_fov1", "dec_fov1", "scan_angle_fov1", "ra_fov2", "dec_fov2", "scan_angle_fov2"]
    for path in files:
        with fsspec.open(SCAN + path, block_size=2 ** 22).open() as handle:
            whole = pq.ParquetFile(handle)
            field = whole.schema_arrow.get_field_index("jd_time")
            for g in range(whole.num_row_groups):
                span = whole.metadata.row_group(g).column(field).statistics
                inside = np.where((times >= span.min - NEAR_TIME) & (times <= span.max + NEAR_TIME))[0]
                if not len(inside):
                    continue
                t = whole.read_row_group(g, columns=columns)
                jd = t["jd_time"].to_numpy()
                for i in inside:
                    k = np.searchsorted(jd, times[i])
                    near = [j for j in (k - 1, k) if 0 <= j < len(jd) and abs(jd[j] - times[i]) < NEAR_TIME]
                    if not near:
                        continue
                    j = min(near, key=lambda j: abs(jd[j] - times[i]))
                    gaps = [np.hypot((t[f"ra_fov{f}"][j].as_py() - ra) * np.cos(np.radians(dec)), t[f"dec_fov{f}"][j].as_py() - dec) for f in (1, 2)]
                    f = 1 + int(np.argmin(gaps))
                    out[i] = t[f"scan_angle_fov{f}"][j].as_py()
    return out


def main(stars):
    ranked = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    path = HERE / "scan.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for s in stars:
        c = companion(int(s))
        if c is None:
            out[s] = {"why none": "no companion found by Gaia"}
            continue
        t, mag = passes(int(s))
        angle = scan_angles(t, c["ra"], c["dec"])
        along = np.abs(c["separation"] * np.cos(np.radians(c["position angle"] - angle)))
        fade = np.array([any(f["mjd"][0] - EDGE <= x + GAIA_MJD <= f["mjd"][-1] + EDGE for f in ranked[s]["fades"]) for x in t])
        across = np.abs(c["separation"] * np.sin(np.radians(c["position angle"] - angle)))
        k = np.isfinite(along)
        rho, p = spearmanr(along[k], mag[k])
        rho2, p2 = spearmanr(across[k], mag[k])
        out[s] = {**c, "passes": int(k.sum()), "of": len(t), "fade passes": int((fade & k).sum()),
                  "along the scan on fade passes": [round(float(x), 3) for x in along[fade & k]],
                  "along the scan on the others": {"median": round(float(np.median(along[~fade & k])), 3), "90%": round(float(np.quantile(along[~fade & k], 0.9)), 3)},
                  "share of other passes farther along than the fades' least": round(float(np.mean(along[~fade & k] >= along[fade & k].min())), 3) if (fade & k).any() else None,
                  "magnitude against distance along": {"rank correlation": round(float(rho), 3), "p": float(p)},
                  "across the scan on fade passes": [round(float(x), 3) for x in across[fade & k]],
                  "magnitude against distance across": {"rank correlation": round(float(rho2), 3), "p": float(p2)}}
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(s, {k2: v for k2, v in out[s].items() if k2 not in ("ra", "dec")}, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
