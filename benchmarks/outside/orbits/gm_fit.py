"""gaiamock 1.1.0 (OpenOrbit v2.4 recipe) on DR4 epoch astrometry already downloaded by DataLink."""
import sys, json, time, numpy as np
from astropy.io.votable import parse
import gaiamock.dr4 as D4
gsrows = {r["source_id"]: r for r in json.load(open(sys.argv[2]))}
out = {}
for s in sys.argv[4:]:
    t0 = time.time()
    tab = parse(f"{sys.argv[1]}/{s}_EA.vot").get_first_table().to_table()
    g = {k: (float(v) if v not in ("", None) else np.nan) for k, v in gsrows[s].items()}
    gate4 = g["phot_g_mean_mag"] < D4.GATE4_G_MAX
    ep = D4.reduce_epoch_astrometry(tab, gate4=gate4)
    r = D4.fit_catalog_solution(ep["t_ast_yr"], ep["psi"], ep["plx_factor"], ep["ast_obs"], ep["ast_err"], g["phot_g_mean_mag"], g["bp_rp"],
                                g["tentative_parallax_bias"], source_id=int(s), ipd_frac_multi_peak=g["ipd_frac_multi_peak"],
                                run_jackknife=True, perspective=D4.perspective_inputs(g), transit_id=ep["transit_id"])
    keep = ["status", "in_catalog", "first_pass", "rule_A", "rule_B", "flag_bits", "n_epochs", "n_clipped", "visibility_periods", "p_min_days", "k",
            "template_z", "template_used", "triage_chi2_dof", "chi2_5", "chi2_orbit", "reduced_chi2_orbit", "period_days", "sigma_period_days", "eccentricity", "sigma_eccentricity",
            "a0_mas", "sigma_a0_mas", "inclination_deg", "sigma_inclination_deg", "parallax_fitted_mas", "sigma_parallax_mas", "parallax_corrected_mas",
            "mass_function_msun", "scan_angle_delta_bic", "scan_angle_delta_bic_h3", "gap", "runner_up_period", "ru_P", "ru_chi2", "ru_P2", "ru_chi2_2",
            "jack_frac", "jack_n_visits", "perspective_corrected", "lp_P_16", "lp_P_50", "lp_P_84", "lp_a0_over_error", "long_period_flag", "period_class", "error"]
    o = {k: (r[k].item() if hasattr(r.get(k), "item") else r.get(k)) for k in keep if k in r}
    o["reasons"] = dict(ep["reasons"]); o["seconds"] = round(time.time() - t0, 1)
    out[s] = o
    print(s, json.dumps(o, default=str), flush=True)
json.dump(out, open(sys.argv[3], "w"), indent=1, default=str)
