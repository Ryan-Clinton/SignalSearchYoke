import sys, numpy as np
from astropy.io.votable import parse
for s in sys.argv[2:]:
    t = parse(f"{sys.argv[1]}/{s}_EA.vot").get_first_table().to_table()
    rows = []; ccd = []
    for r in t:
        k = np.asarray(np.ma.filled(r["used_by_agis_al"], False), bool); k[0] = False
        if k.sum() < 3: continue
        at, e = np.asarray(r["centroid_pos_al"], float)[k], np.asarray(r["centroid_pos_error_al"], float)[k]
        tt = (np.asarray(r["obs_time_tcb"], float)[k].mean() + float(r["obs_time_bary_corr"])) / 86400e9 + 55197.0
        psi = np.radians(np.mean(np.asarray(r["scan_pos_angle"], float)[k]))
        rows.append((tt, np.average(at, weights=e**-2), np.sum(e**-2)**-0.5, psi, float(r["parallax_factor_al"]), np.std(at), np.median(e)))
    d, y, e, psi, pf, sd, me = np.array(rows).T
    yr = (d - 57936.375) / 365.25
    X = np.c_[np.sin(psi), np.cos(psi), pf, yr*np.sin(psi), yr*np.cos(psi)]
    b = np.linalg.lstsq(X / e[:, None], y / e, rcond=None)[0]
    res = (y - X @ b) / e
    print(s, "transits", len(y), "plx %.3f" % b[2], "chi2/dof %.1f" % (res @ res / (len(y) - 5)), "median CCD err %.3f, median within-transit scatter %.3f mas, rms resid %.3f mas" % (np.median(me), np.median(sd), np.sqrt(np.mean(((y - X@b))**2))))
