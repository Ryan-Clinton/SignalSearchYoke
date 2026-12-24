"""pyGaiafits' Binary-mode initialiser (xo_utils.scan_orbit_init, numpy only) on DR4 per-CCD epoch astrometry.
The data frame is built as xo_utils.load_epoch_astrometry builds it (per CCD, used_by_agis_al only), from a DataLink VOTable."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, sys.argv[1])
import xo_utils as X
from astropy.io.votable import parse
out = {}
for s in sys.argv[3:]:
    t = parse(f"{sys.argv[2]}/{s}_EA.vot").get_first_table().to_table()
    rec = []
    for r in t:
        tn = np.asarray(r["obs_time_tcb"], float); n = len(tn)
        jd = 2455197.5 + tn * 1e-9 / 86400.0
        jy = 2000.0 + (jd - 2451545.0) / 365.25
        rec.append(pd.DataFrame(dict(dt=jy - 2017.5, Theta=np.deg2rad(np.asarray(r["scan_pos_angle"], float)),
            ParallaxFactorAl=np.full(n, float(r["parallax_factor_al"])), w=np.asarray(r["centroid_pos_al"], float),
            w_err=np.asarray(r["centroid_pos_error_al"], float), used=np.asarray(np.ma.filled(r["used_by_agis_al"], False), bool) & ((np.asarray(np.ma.filled(r["ccd_proc_flags"], 0), int) & 0x50) == 0) & (np.arange(n) > 0) & (not bool(r["blended"])) & (not bool(r["multipeak"])))))
    d = pd.concat(rec, ignore_index=True)
    good = np.isfinite(d[["w", "w_err", "Theta", "ParallaxFactorAl"]].values).all(1) & (d.w_err > 0) & d.used
    d = d[good].sort_values("dt").reset_index(drop=True)
    init, _ = X.scan_orbit_init(data=d, map_soln=None, P_min=None, P_max=None, oversample=10.0, top_k=5, MakePlot=False)
    out[s] = {k: float(v) for k, v in init.items()}; out[s]["n_ccd"] = int(len(d))
    print(s, json.dumps(out[s]), flush=True)
json.dump(out, open("dl/pygaiafits_init_filtered.json", "w"), indent=1)
