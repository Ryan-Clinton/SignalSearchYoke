import json, sys
from pathlib import Path
import pandas as pd, lsdb
from mocpy import MOC
import astropy.units as u
F = Path(sys.argv[1]) / "data/analysis/gaia_overlap/fades"
keys = set(json.load(open(F / "confidence.json")))
s = pd.DataFrame([x for x in json.load(open(F / "ranked.json"))["stars"] if x["source_id"] in keys])
moc = MOC.from_cones(lon=s.ra.values * u.deg, lat=s.dec.values * u.deg, radius=10 * u.arcsec, max_depth=14, union_strategy="large_cones")
for c in ["gaia_dr4", "ztf_dr22", "gaia_dr4_epoch_photometry", "gaia_dr4_vari_summary", "vsx", "wise/allwise"]:
    try:
        full = lsdb.open_catalog(f"https://data.lsdb.io/hats/{c}")
        sub = lsdb.open_catalog(f"https://data.lsdb.io/hats/{c}", search_filter=lsdb.MOCSearch(moc))
        est = full.hc_structure.catalog_info.hats_estsize
        n, k = len(full.get_healpix_pixels()), len(sub.get_healpix_pixels())
        print(c, "rows", full.hc_structure.catalog_info.total_rows, "parts", n, "est_GiB", round((est or 0)/2**20, 1), "parts_for_529", k, "est_GB_for_529", round((est or 0)*1024/n*k/1e9, 1), flush=True)
    except Exception as e:
        print(c, "ERR", repr(e)[:200])
