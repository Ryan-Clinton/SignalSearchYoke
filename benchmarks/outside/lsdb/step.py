"""One timed LSDB step on the first N of the 529 stars.
usage: step.py REPO OUT KIND N   KIND in gaia_x, gaia_id, ztf_x, epoch_id
Records wall time and bytes received by the machine (psutil, whole machine, so an upper bound)."""
import json, sys, time
from pathlib import Path
import pandas as pd, psutil, dask, lsdb
from mocpy import MOC
import astropy.units as u

def main():
    repo, out, kind, n = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    dask.config.set(scheduler="threads", num_workers=4)
    F = repo / "data/analysis/gaia_overlap/fades"
    keys = set(json.load(open(F / "confidence.json")))
    stars = pd.DataFrame([s for s in json.load(open(F / "ranked.json"))["stars"] if s["source_id"] in keys])[["source_id", "ra", "dec"]]
    stars["source_id"] = stars.source_id.astype("int64")
    stars = stars.iloc[:n].reset_index(drop=True)
    moc = MOC.from_cones(lon=stars.ra.values * u.deg, lat=stars.dec.values * u.deg, radius=10 * u.arcsec, max_depth=14, union_strategy="large_cones")
    filt = lsdb.MOCSearch(moc)
    t0, b0 = time.time(), psutil.net_io_counters().bytes_recv
    r = {"kind": kind, "n": n}
    if kind in ("gaia_x", "gaia_id"):
        g = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4", columns=["source_id", "ra", "dec", "phot_g_mean_mag", "ruwe"],
                              search_filter=filt if kind == "gaia_x" else None)
        r["right_partitions"] = len(g.get_healpix_pixels())
        if kind == "gaia_x":
            left = lsdb.from_dataframe(stars, ra_column="ra", dec_column="dec")
            d = left.crossmatch(g, radius_arcsec=1.0, n_neighbors=1, suffixes=("", "_g")).compute()
            r.update(matched=len(d), same_id=int((d["source_id"] == d["source_id_g"]).sum()))
        else:
            d = g.id_search(values={"source_id": stars.source_id.tolist()}).compute()
            r.update(found=len(d))
    elif kind == "ztf_x":
        z = lsdb.open_catalog("https://data.lsdb.io/hats/ztf_dr22", search_filter=filt,
                              columns=["objectid", "filterid", "fieldid", "rcid", "objra", "objdec", "nepochs", "hmjd", "mag", "magerr", "catflags"])
        r["right_partitions"] = len(z.get_healpix_pixels())
        left = lsdb.from_dataframe(stars, ra_column="ra", dec_column="dec")
        d = left.crossmatch(z, radius_arcsec=2.0, n_neighbors=20, suffixes=("", "_z")).compute()
        r.update(rows=len(d), stars_with_lc=int(d["source_id"].nunique()), epochs=int(d["nepochs_z"].sum()))
        d.to_parquet(out / f"ztf_{n}.parquet")
    elif kind == "epoch_id":
        e = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4_epoch_photometry", search_filter=filt)
        r["right_partitions"] = len(e.get_healpix_pixels())
        d = e.id_search(values={"source_id": stars.source_id.tolist()}).compute()
        r.update(found=len(d))
        d.to_parquet(out / f"epoch_{n}.parquet")
    r.update(seconds=round(time.time() - t0, 1), mb_received=round((psutil.net_io_counters().bytes_recv - b0) / 1e6, 1))
    print(json.dumps(r), flush=True)
    with open(out / "steps.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")

if __name__ == "__main__":
    main()
