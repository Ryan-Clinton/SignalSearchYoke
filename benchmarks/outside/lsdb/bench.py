"""Benchmark LSDB against SignalSearchYoke's per-star approach on its 529 fading stars."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd
import lsdb

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
F = REPO / "data/analysis/gaia_overlap/fades"
keys = set(json.load(open(F / "confidence.json")))
stars = pd.DataFrame([s for s in json.load(open(F / "ranked.json"))["stars"] if s["source_id"] in keys])[["source_id", "ra", "dec"]]
stars["source_id"] = stars.source_id.astype("int64")
print("stars", len(stars), flush=True)
res = {"n": len(stars)}

import dask
dask.config.set(scheduler="threads", num_workers=4)

left = lsdb.from_dataframe(stars, ra_column="ra", dec_column="dec", catalog_name="ours")
print("left partitions", len(left.get_healpix_pixels()), flush=True)

def timed(name, fn):
    t = time.time()
    try:
        v = fn()
        res[name] = {"seconds": round(time.time() - t, 1)}
        return v
    except Exception as e:
        res[name] = {"seconds": round(time.time() - t, 1), "error": repr(e)[:400]}
        print(name, "FAILED", repr(e)[:400], flush=True)
        return None

# 1. Gaia DR4 cross-match (1 arcsec)
g = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4", columns=["source_id", "ra", "dec", "phot_g_mean_mag", "ruwe"])
gx = timed("gaia_dr4_xmatch", lambda: left.crossmatch(g, radius_arcsec=1.0, n_neighbors=1, suffixes=("", "_g")).compute())
if gx is not None:
    same = (gx["source_id"] == gx["source_id_g"]).sum()
    res["gaia_dr4_xmatch"].update(matched=len(gx), same_source_id=int(same))
    print("gaia", res["gaia_dr4_xmatch"], flush=True)

# 1b. by source_id index instead of position
t = time.time()
gi = timed("gaia_dr4_id_search", lambda: g.id_search(values={"source_id": stars.source_id.tolist()}).compute())
if gi is not None:
    res["gaia_dr4_id_search"]["found"] = len(gi)
    print("gaia id", res["gaia_dr4_id_search"], flush=True)

# 2. ZTF DR22 light curves (2 arcsec, all neighbours)
z = lsdb.open_catalog("https://data.lsdb.io/hats/ztf_dr22", columns=["objectid", "filterid", "fieldid", "rcid", "objra", "objdec", "nepochs", "hmjd", "mag", "magerr", "catflags"])
zx = timed("ztf_dr22_xmatch", lambda: left.crossmatch(z, radius_arcsec=2.0, n_neighbors=20, suffixes=("", "_z")).compute())
if zx is not None:
    res["ztf_dr22_xmatch"].update(rows=len(zx), stars_with_lc=int(zx["source_id"].nunique()), epochs=int(zx["nepochs_z"].sum()))
    zx.to_parquet(OUT / "ztf_dr22_ours.parquet")
    print("ztf", res["ztf_dr22_xmatch"], flush=True)

# 3. Gaia DR4 epoch photometry by source_id (nested)
ep = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4_epoch_photometry")
ex = timed("gaia_dr4_epoch_id_search", lambda: ep.id_search(values={"source_id": stars.source_id.tolist()[:100]}).compute())
if ex is not None:
    res["gaia_dr4_epoch_id_search"].update(stars=len(ex), note="first 100 stars only")
    ex.to_parquet(OUT / "gaia_epoch_100.parquet")
    print("epoch", res["gaia_dr4_epoch_id_search"], flush=True)

# 4. vari_summary sample (whole-sky feasibility): one order-? pixel worth
vs = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4_vari_summary")
pix = vs.get_healpix_pixels()
res["vari_summary_partitions"] = len(pix)
one = timed("vari_summary_one_partition", lambda: vs.partitions[0].compute() if hasattr(vs, "partitions") else vs.pixel_search([pix[0]]).compute())
if one is not None:
    res["vari_summary_one_partition"]["rows"] = len(one)

json.dump(res, open(OUT / "bench.json", "w"), indent=1)
print(json.dumps(res, indent=1))
