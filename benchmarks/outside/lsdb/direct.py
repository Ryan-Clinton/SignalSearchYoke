"""(a) ZTF DR22 via LSDB for 2 stars we hold IRSA light curves for, compared; (b) a pruned direct read of Gaia DR4
(5 columns, row groups chosen by _healpix_29 statistics) for 10 stars, bytes counted."""
import json, sys, time
from pathlib import Path
import numpy as np, pandas as pd, psutil, dask, lsdb, fsspec
import pyarrow.parquet as pq
from mocpy import MOC
import astropy.units as u
from hats.pixel_math.spatial_index import compute_spatial_index

def main():
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    dask.config.set(scheduler="threads", num_workers=4)
    F = repo / "data/analysis/gaia_overlap/fades"
    keys = set(json.load(open(F / "confidence.json")))
    S = pd.DataFrame([s for s in json.load(open(F / "ranked.json"))["stars"] if s["source_id"] in keys])[["source_id", "ra", "dec"]]
    G = repo / "data/analysis/gaia_overlap/ground"
    held = S[[ (G / f"ztf-{i}.csv").exists() and (G / f"ztf-{i}.csv").stat().st_size > 20000 for i in S.source_id]]
    print("held ZTF among 529:", len(held), flush=True)
    res = {"held_ztf_among_529": len(held), "ztf_compare": []}
    # (a)
    pick = held.iloc[:2].reset_index(drop=True)
    pick["source_id"] = pick.source_id.astype("int64")
    moc = MOC.from_cones(lon=pick.ra.values * u.deg, lat=pick.dec.values * u.deg, radius=10 * u.arcsec, max_depth=14, union_strategy="large_cones")
    t0, b0 = time.time(), psutil.net_io_counters().bytes_recv
    z = lsdb.open_catalog("https://data.lsdb.io/hats/ztf_dr22", search_filter=lsdb.MOCSearch(moc),
                          columns=["objectid", "filterid", "objra", "objdec", "nepochs", "hmjd", "mag", "magerr", "catflags"])
    d = lsdb.from_dataframe(pick, ra_column="ra", dec_column="dec").crossmatch(z, radius_arcsec=2.0, n_neighbors=20, suffixes=("", "_z")).compute()
    res["ztf_lsdb"] = {"stars": 2, "partitions": len(z.get_healpix_pixels()), "seconds": round(time.time() - t0, 1), "mb": round((psutil.net_io_counters().bytes_recv - b0) / 1e6, 1)}
    print(res["ztf_lsdb"], flush=True)
    for sid in pick.source_id:
        ours = pd.read_csv(G / f"ztf-{sid}.csv")
        rows = d[d.source_id == sid]
        lc = []
        for _, r in rows.iterrows():
            lc.append(pd.DataFrame({"oid": r["objectid_z"], "hmjd": np.asarray(r["hmjd_z"]), "mag": np.asarray(r["mag_z"]), "catflags": np.asarray(r["catflags_z"])}))
        lc = pd.concat(lc) if lc else pd.DataFrame(columns=["oid", "hmjd", "mag", "catflags"])
        ours["hmjd"] = ours.hjd - 2400000.5
        m = pd.merge_asof(ours.sort_values("hmjd")[["oid", "hmjd", "mag"]], lc.sort_values("hmjd").rename(columns={"oid": "oid_h", "mag": "mag_h", "hmjd": "hmjd"}),
                          on="hmjd", tolerance=1e-4, direction="nearest")
        both = m.dropna(subset=["mag_h"])
        c = {"source_id": str(sid), "ours_rows": len(ours), "ours_oids": int(ours.oid.nunique()), "ours_last_mjd": float(ours.mjd.max()),
             "hats_rows": len(lc), "hats_oids": int(lc.oid.nunique()) if len(lc) else 0, "hats_last_mjd": float(lc.hmjd.max()) if len(lc) else None,
             "matched_epochs": len(both), "same_oid": int((both.oid == both.oid_h).sum()),
             "max_abs_mag_diff": float((both.mag - both.mag_h).abs().max()) if len(both) else None,
             "median_abs_mag_diff": float((both.mag - both.mag_h).abs().median()) if len(both) else None}
        res["ztf_compare"].append(c)
        print(c, flush=True)
    # (b)
    ten = S.iloc[:10].copy()
    ten["h29"] = compute_spatial_index(ten.ra.values, ten.dec.values)
    g = lsdb.open_catalog("https://data.lsdb.io/hats/gaia_dr4")
    pix = g.get_healpix_pixels()
    t0, b0 = time.time(), psutil.net_io_counters().bytes_recv
    found, groups_read, groups_total = 0, 0, 0
    fs = fsspec.filesystem("https", block_size=2**18, cache_type="none")
    for _, s in ten.iterrows():
        p = next(p for p in pix if p.order <= 29 and (int(s.h29) >> (2 * (29 - p.order))) == p.pixel)
        url = f"https://data.lsdb.io/hats/gaia_dr4/gaia/dataset/Norder={p.order}/Dir={p.pixel // 10000 * 10000}/Npix={p.pixel}.parquet"
        span = 4 ** (29 - 16)   # an order-16 cell (~3 arcsec) around the star
        lo, hi = (int(s.h29) // span) * span - span, (int(s.h29) // span + 2) * span
        with fs.open(url, "rb") as f:
            pf = pq.ParquetFile(f)
            names = pf.schema_arrow.names
            k = names.index("_healpix_29")
            want = [i for i in range(pf.metadata.num_row_groups)
                    if pf.metadata.row_group(i).column(k).statistics.min <= hi and pf.metadata.row_group(i).column(k).statistics.max >= lo]
            groups_read += len(want); groups_total += pf.metadata.num_row_groups
            t = pf.read_row_groups(want, columns=["_healpix_29", "source_id", "ra", "dec", "phot_g_mean_mag"]).to_pandas()
            found += int((t.source_id == int(s.source_id)).any())
    res["gaia_direct_pruned"] = {"stars": 10, "found": found, "row_groups_read": groups_read, "of": groups_total,
                                 "seconds": round(time.time() - t0, 1), "mb": round((psutil.net_io_counters().bytes_recv - b0) / 1e6, 1)}
    print(res["gaia_direct_pruned"], flush=True)
    json.dump(res, open(out / "direct.json", "w"), indent=1, default=str)

if __name__ == "__main__":
    main()
