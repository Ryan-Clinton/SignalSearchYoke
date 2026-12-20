"""Do a star's spectral lines grow or shrink, as two stars' lines in one spectrum would as they part and close?

    .venv-gaia\\Scripts\\python tools/gaia_widths.py SOURCE_ID      a table, and the epoch spectra kept in data/analysis/gaia_overlap/widths/

Gaia measures the width of the lines at each passage and takes its own instrument's blur out. The star's trend is set against those of stars as bright in the
same part of the sky, measured by the same instrument on like dates. Then the epoch spectra themselves are asked: the early ones are fitted with the late
ones moved, moved and blurred, or doubled. Those spectra still hold the instrument's blur, which changed over the years, so the same is asked of giants
alike, and only a star that stands out from them says anything.
"""
import io
import json
import sys
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import fsspec
import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize

from gaia_curves import GAIA_MJD, address
from gaia_orbit import ask
from gaia_velocity import BULK

KEPT = Path("data/analysis/gaia_overlap/widths")
WANTED = ["source_id", "transit_id", "obs_time_rv", "rv_validity_flag", "radial_velocity", "radial_velocity_error", "vbroad", "vbroad_validity_flag", "grvs_mag"]
EARLY, LATE = 57750, 58100      # MJD
LIKE = 0.6                      # magnitudes in the RVS band
WARM, CONTROLS = 250, 24        # kelvin, and how many giants
C = 299792.458
GRID = np.linspace(np.log(846.6), np.log(869.4), 1400)
STEP = (GRID[1] - GRID[0]) * C
REPEATED = 0.025 / (858 * STEP / C)     # a pixel of Gaia's is so many of the grid's


def neighbours(star, groups=40):
    """{column: values} of the passages of the star and of those nearest to it by number, so by place."""
    import pyarrow as pa
    files = [line.split("\t")[0].removeprefix("./") for line in requests.get(BULK + "_data_file_sizes.txt", timeout=60).text.splitlines()]
    region = {f: f.split("region=")[1].split("/")[0] for f in files if "region=" in f}
    mine, got = max((r for r in set(region.values()) if address(star).startswith(r)), key=len), []
    for name in (f for f, r in region.items() if r == mine):
        with fsspec.open(BULK + name, block_size=2**22).open() as handle:
            whole = pq.ParquetFile(handle)
            column = whole.schema_arrow.names.index("source_id")
            for g in sorted(range(whole.num_row_groups), key=lambda g: abs(whole.metadata.row_group(g).column(column).statistics.min - star))[:groups]:
                t = whole.read_row_group(g, WANTED)
                own = t.filter(pc.equal(t["source_id"], star))
                bright = pc.and_(pc.greater(t["grvs_mag"], 9.0), pc.less(t["grvs_mag"], 12.5))
                got += [own, t.filter(pc.and_(bright, pc.not_equal(t["source_id"], star)))]
    t = pa.concat_tables(got)
    return {c: t[c].to_numpy(zero_copy_only=False) for c in WANTED}


def trend(t, width):
    """(change of the width a year, in km/s, and the same in its errors, taken from the scatter)."""
    a = np.c_[np.ones(len(t)), (t - t.mean()) / 365.25]
    p, *_ = np.linalg.lstsq(a, width, rcond=None)
    left = np.sqrt(((width - a @ p) ** 2).sum() / (len(t) - 2))
    return float(p[1]), float(p[1] / (left * np.sqrt(np.linalg.inv(a.T @ a)[1, 1])))


def spectra(star):
    """{passage: (flux, error)} on GRID."""
    from astropy.io.votable import parse
    path = KEPT / f"{star}.zip"
    if not path.exists():
        reply = requests.get("https://gea.esac.esa.int/data-server/data", params={"ID": f"Gaia DR4 {star}", "RETRIEVAL_TYPE": "EPOCH_SPECTRUM_RVS", "LINKING_PARAMETER": "SOURCE_ID", "FORMAT": "votable"}, timeout=300)
        reply.raise_for_status()
        path.write_bytes(reply.content)
    out = {}
    with zipfile.ZipFile(path) as z, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for name in z.namelist():
            t = parse(io.BytesIO(z.read(name))).get_first_table()
            x, f, e = (np.ma.filled(t.array[c].astype(float), np.nan) for c in ("wavelength", "flux", "flux_error"))
            k = np.isfinite(f + e) & (e > 0)
            if k.sum() > 800:
                passage = next(int(p.value) for p in t.params if p.name == "transit_id")
                out[passage] = np.interp(GRID, np.log(x[k]), f[k]), np.interp(GRID, np.log(x[k]), e[k])
    return out


def compared(flux, error, late):
    """What turns the mean of the late spectra into that of the others: {way: (chi squared, km/s)}; blurred by so much, or doubled so far apart."""
    def mean(k):
        w = error[k] ** -2
        return (flux[k] * w).sum(0) / w.sum(0), w.sum(0) ** -0.5
    (model, _), (seen, e) = mean(late), mean(~late)

    def chi(q, way):
        f = np.interp(GRID, GRID + q[0] / C, model)
        if way == "blurred":
            f = gaussian_filter1d(f, max(abs(q[1]) / STEP, 1e-3))
        if way == "doubled":
            f = (np.interp(GRID, GRID + q[1] / 2 / C, f) + np.interp(GRID, GRID - q[1] / 2 / C, f)) / 2
        a = np.c_[f, np.ones_like(f), f * np.linspace(-1, 1, len(f))] / e[:, None]
        p, *_ = np.linalg.lstsq(a, seen / e, rcond=None)
        return float(((a @ p - seen / e)[40:-40] ** 2).sum() / REPEATED)
    out = {}
    for way, starts in (("moved", [[0.0]]), ("blurred", [[0.0, 5.0], [0.0, 12.0]]), ("doubled", [[0.0, 10.0], [0.0, 22.0]])):
        best = min((minimize(chi, s, (way,), method="Nelder-Mead") for s in starts), key=lambda r: r.fun)
        out[way] = round(best.fun), round(abs(float(best.x[-1])), 1)
    return out


def one(job):
    star, when = job
    try:
        got = {k: v for k, v in spectra(star).items() if k in when}
    except (requests.RequestException, OSError, ValueError, zipfile.BadZipFile) as e:
        return star, f"{type(e).__name__}"
    t = np.array([when[k] for k in got])
    k = (t < EARLY) | (t > LATE)
    if (t < EARLY).sum() < 3 or (t > LATE).sum() < 3:
        return star, "too few"
    flux, error = (np.array([v[i] for v in got.values()])[k] for i in (0, 1))
    return star, compared(flux, error, t[k] > LATE)


def main(star):
    KEPT.mkdir(parents=True, exist_ok=True)
    d = neighbours(star)
    mjd = d["obs_time_rv"] + GAIA_MJD
    bright = float(np.nanmedian(d["grvs_mag"][d["source_id"] == star]))
    each = {int(s): np.flatnonzero(d["source_id"] == s) for s in np.unique(d["source_id"])}
    trends, steady = {}, []
    for s, k in each.items():
        if s != star and not abs(np.nanmedian(d["grvs_mag"][k].astype(float)) - bright) < LIKE:
            continue
        w = k[d["vbroad_validity_flag"][k].astype(bool) & np.isfinite(d["vbroad"][k].astype(float))]
        if len(w) >= 15 and (mjd[w] < EARLY).sum() >= 4 and (mjd[w] > LATE).sum() >= 4:
            trends[s] = trend(mjd[w], d["vbroad"][w].astype(float))
        v = k[d["rv_validity_flag"][k].astype(bool) & (d["radial_velocity_error"][k].astype(float) > 0)]
        if s != star and (mjd[v] < EARLY).sum() >= 5 and (mjd[v] > LATE).sum() >= 7 and np.std(d["radial_velocity"][v].astype(float)) < 2:
            steady.append(s)
    if star in trends:
        own, rest = trends.pop(star), np.array(list(trends.values()))
        print(f"width of the lines: {own[0]:+.2f} km/s a year, {own[1]:+.1f} errors. Of {len(rest)} stars as bright, {(np.abs(rest[:, 1]) >= abs(own[1])).sum()} have so sure a change; the surest fall of theirs is {rest[:, 1].min():.1f} errors, the surest rise {rest[:, 1].max():.1f}")
    row = ask(f"SELECT teff FROM gaiadr4.gaia_source WHERE source_id={star}")[0]
    like = ask(f"SELECT source_id, teff, logg FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str, steady))})") if steady else []
    like = [int(r["source_id"]) for r in like if r["teff"] and r["logg"] and abs(float(r["teff"]) - float(row["teff"])) < WARM and float(r["logg"]) < 3][:CONTROLS]
    jobs = [(s, {int(i): float(m) for i, m in zip(d["transit_id"][each[s]], mjd[each[s]])}) for s in (star, *like)]
    with ThreadPoolExecutor(8) as pool:                        # the downloads first, for the workers below read the files
        list(pool.map(lambda j: one_kept(j[0]), jobs))
    with ProcessPoolExecutor(8) as pool:
        found = dict(pool.map(one, jobs))
    (KEPT / f"{star}.json").write_text(json.dumps({str(s): v for s, v in found.items()}, indent=1), encoding="utf-8")
    print("the early spectra from the late ones, (chi squared, km/s):")
    for s, v in found.items():
        print(f"  {s}{' <- the star' if s == star else ''}: {v}")


def one_kept(star):
    try:
        spectra(star)
    except Exception as e:                                     # said again, and counted, by `one`
        print(f"  {star}: {type(e).__name__}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
