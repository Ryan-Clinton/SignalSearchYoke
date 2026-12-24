"""Null test for one star: its real DR4 epochs (times, scan angles, parallax factors, errors), the orbit replaced by a 5-parameter path plus
(a) Gaussian noise at the k-scaled formal errors or (b) its own 5-parameter residuals permuted; refit with the OpenOrbit recipe."""
import sys, json, numpy as np
from multiprocessing import Pool
from astropy.io.votable import parse
import gaiamock.dr4 as D4
S, MODE, N = sys.argv[3], sys.argv[4], int(sys.argv[5])
g = {k: (float(v) if v not in ("", None) else np.nan) for k, v in {r["source_id"]: r for r in json.load(open(sys.argv[2]))}[S].items()}
ep = D4.reduce_epoch_astrometry(parse(f"{sys.argv[1]}/{S}_EA.vot").get_first_table().to_table())
t, psi, pf, y, e = (ep[k] for k in ("t_ast_yr", "psi", "plx_factor", "ast_obs", "ast_err"))
k, _ = D4.k_for_fit(g["phot_g_mean_mag"], g["bp_rp"])
X = np.c_[np.sin(psi), np.cos(psi), pf, t * np.sin(psi), t * np.cos(psi)]
b = np.linalg.lstsq(X / (e * k)[:, None], y / (e * k), rcond=None)[0]; model = X @ b; res = y - model
def one(i):
    rng = np.random.default_rng(1000 + i)
    yy = model + (rng.normal(0, e * k) if MODE == "gauss" else rng.permutation(res))
    r = D4.fit_catalog_solution(t, psi, pf, yy, e, g["phot_g_mean_mag"], g["bp_rp"], g["tentative_parallax_bias"], source_id=int(S), ipd_frac_multi_peak=g["ipd_frac_multi_peak"], run_jackknife=False, transit_id=ep["transit_id"])
    return dict(status=r["status"], in_catalog=bool(r["in_catalog"]), first_pass=bool(r.get("first_pass", False)), P=float(r.get("period_days", np.nan)), a0=float(r.get("a0_mas", np.nan)), sa0=float(r.get("sigma_a0_mas", np.nan)))
if __name__ == "__main__":
    with Pool(4) as p: out = p.map(one, range(N))
    json.dump(out, open(f"dl/null_{S}_{MODE}.json", "w"))
    inc = [o for o in out if o["in_catalog"]]
    print(S, MODE, N, "trials;", sum(o["status"] == "orbital" for o in out), "orbit fitted;", sum(o["first_pass"] for o in out), "pass basic cuts;", len(inc), "in catalog; periods of those:", sorted(round(o["P"], 1) for o in inc))
