"""Known-answer test of the gaiamock refit route (gm_fit.py) on Gaia BH3, Gaia DR3/DR4 4318465066420528000.

Three steps, each caching what it fetched or made in DIR:
  python bh3_check.py fetch DIR              (Windows or WSL) DR4 gaia_source row and nss_two_body_orbit row by TAP (tools/catalogues.py
                                             routes, ESA then Potsdam), EPOCH_ASTROMETRY by DataLink (get_epochs.py), OpenOrbit row by
                                             range request (openorbit_rows.py)
  <wsl venv>/python bh3_check.py fit DIR     gaiamock 1.1.0, exactly as gm_fit.py (OpenOrbit recipe, jackknife, scan test, runner-up,
                                             long_period sampler above 1000 d); the keep list adds the lp_* fields for a0 and fM
  python bh3_check.py compare DIR OUT.json   side by side with the published BH3 solution, DR4's own solution and OpenOrbit's row

Published values: Gaia Collaboration, Panuzzo et al. 2024, A&A 686, L2 (arXiv:2404.10486v2), Table 2 (astrometric and combined columns),
Table 3 (M1) and Eq. 5 (M_BH). Read from the arXiv HTML on 26 Dec 2026.
"""
import json
import math
import pathlib
import subprocess
import sys

S = "4318465066420528000"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]

PUBLISHED = {
    "source": "Gaia Collaboration, Panuzzo et al. 2024, A&A 686, L2 (arXiv:2404.10486v2), Table 2; M1 Table 3; M_BH Eq. 5",
    "astrometric": dict(period_days=(4194.7, 112.3), eccentricity=(0.7262, 0.0056), a0_mas=(27.07, 0.56), parallax_mas=(1.6747, 0.0094),
                        inclination_deg=(110.659, 0.107), mass_function_msun=(32.03, 0.64)),
    "combined": dict(period_days=(4253.1, 98.5), eccentricity=(0.7291, 0.0048), a0_mas=(27.39, 0.49), parallax_mas=(1.6933, 0.0164),
                     inclination_deg=(110.580, 0.095), mass_function_msun=(31.23, 0.81)),
    "m1_msun": (0.76, 0.05), "m_bh_msun": (32.70, 0.82),
}
GS_COLS = ("source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, tentative_parallax_bias, pmra, pmdec, radial_velocity, "
           "radial_velocity_error, rv_used_in_astrometry, ruwe, ipd_frac_multi_peak, ipd_frac_odd_win, ipd_gof_harmonic_amplitude, "
           "visibility_periods_used")
NSS_COLS = ("solution_id, source_id, solution_type, original_solution_types, significance, gof, flags, parallax, parallax_error, period, "
            "period_error, eccentricity, eccentricity_error, inclination, inclination_error, semi_major_axis, semi_major_axis_error, "
            "arg_periastron, pos_ascending_node, t_periastron, center_of_mass_velocity, rv_n_good_obs_primary")


def fetch(d):
    d.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT))
    from tools import catalogues as C
    log = {}
    for name, q in (("gs", f"SELECT {GS_COLS} FROM {{gaia_source}} WHERE source_id = {S}"),
                    ("nss", f"SELECT {NSS_COLS} FROM gaiadr4.nss_two_body_orbit WHERE source_id = {S}")):
        p = d / f"{name}.json"
        if not p.exists():
            rows, route = C.gaia(q)
            p.write_text(json.dumps(rows, indent=1))
            log[name] = route
    if not (d / f"{S}_EA.vot").exists():
        subprocess.run([sys.executable, str(HERE / "get_epochs.py"), str(d), S], check=True)
    if not (d / "openorbit_row.json").exists():
        (d / "ids.txt").write_text(S + "\n")
        subprocess.run([sys.executable, str(HERE / "openorbit_rows.py"), str(d / "ids.txt"), str(d / "openorbit_row.json")], check=True)
    log["catalogues"] = C.tried()
    (d / "fetch_log.json").write_text(json.dumps(log, indent=1, default=str))


def fit(d):
    import time
    import numpy as np
    from astropy.io.votable import parse
    import gaiamock
    import gaiamock.dr4 as D4
    t0 = time.time()
    tab = parse(str(d / f"{S}_EA.vot")).get_first_table().to_table()
    g = {k: (float(v) if v not in ("", None) else np.nan) for k, v in json.loads((d / "gs.json").read_text())[0].items()}
    gate4 = g["phot_g_mean_mag"] < D4.GATE4_G_MAX
    ep = D4.reduce_epoch_astrometry(tab, gate4=gate4)
    r = D4.fit_catalog_solution(ep["t_ast_yr"], ep["psi"], ep["plx_factor"], ep["ast_obs"], ep["ast_err"], g["phot_g_mean_mag"], g["bp_rp"],
                                g["tentative_parallax_bias"], source_id=int(S), ipd_frac_multi_peak=g["ipd_frac_multi_peak"],
                                run_jackknife=True, perspective=D4.perspective_inputs(g), transit_id=ep["transit_id"])
    keep = ["status", "in_catalog", "first_pass", "rule_A", "rule_B", "flag_bits", "n_epochs", "n_clipped", "visibility_periods", "p_min_days", "k",
            "template_z", "template_used", "triage_chi2_dof", "chi2_5", "chi2_orbit", "reduced_chi2_orbit", "period_days", "sigma_period_days",
            "eccentricity", "sigma_eccentricity", "a0_mas", "sigma_a0_mas", "inclination_deg", "sigma_inclination_deg", "parallax_fitted_mas",
            "sigma_parallax_mas", "parallax_corrected_mas", "mass_function_msun", "mass_function_uncorrected_msun", "scan_angle_delta_bic",
            "scan_angle_delta_bic_h3", "scan_angle_pass", "gap", "runner_up_period", "ru_P", "ru_chi2", "ru_P2", "ru_chi2_2", "jack_frac",
            "jack_n_visits", "perspective_corrected", "lp_P_16", "lp_P_50", "lp_P_84", "lp_a0_16", "lp_a0_50", "lp_a0_84", "lp_fm_16", "lp_fm_50",
            "lp_fm_84", "lp_a0_over_error", "lp_prob_P_gt_1p3", "long_period_flag", "period_class", "error"]
    o = {k: (r[k].item() if hasattr(r.get(k), "item") else r.get(k)) for k in keep if k in r}
    o["reasons"] = {str(k): v for k, v in dict(ep["reasons"]).items()}
    o["gaiamock_version"] = getattr(gaiamock, "__version__", None)
    o["seconds"] = round(time.time() - t0, 1)
    (d / "gaiamock_fit.json").write_text(json.dumps(o, indent=1, default=str))
    print(json.dumps(o, default=str))


def m2_dark(fm, m1):
    """Companion mass from the astrometric mass function M2^3/(M1+M2)^2 = fM for a dark companion (photocentre = primary)."""
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if m ** 3 / (m1 + m) ** 2 < fm else (lo, m)
    return (lo + hi) / 2


def compare(d, out):
    gm = json.loads((d / "gaiamock_fit.json").read_text())
    oo = json.loads((d / "openorbit_row.json").read_text())[S]
    nss = json.loads((d / "nss.json").read_text())
    gs = json.loads((d / "gs.json").read_text())[0]
    m1 = PUBLISHED["m1_msun"][0]
    rows = {}
    rows["published_astrometric"] = {k: v[0] for k, v in PUBLISHED["astrometric"].items()} | {k + "_err": v[1] for k, v in PUBLISHED["astrometric"].items()}
    rows["published_combined"] = {k: v[0] for k, v in PUBLISHED["combined"].items()} | {k + "_err": v[1] for k, v in PUBLISHED["combined"].items()}
    rows["published_combined"]["m2_msun"] = PUBLISHED["m_bh_msun"][0]
    if nss:
        n = nss[0]
        P, a0, plx = float(n["period"]), float(n["semi_major_axis"]), float(n["parallax"])
        plxc = plx - float(gs["tentative_parallax_bias"] or 0)
        fm_raw = (a0 / plx) ** 3 / (P / 365.25) ** 2
        fm_c = (a0 / plxc) ** 3 / (P / 365.25) ** 2
        rows["dr4_nss"] = dict(solution_type=n["solution_type"], significance=float(n["significance"]), period_days=P,
                               period_days_err=float(n["period_error"]), eccentricity=float(n["eccentricity"]),
                               eccentricity_err=float(n["eccentricity_error"]), a0_mas=a0, a0_mas_err=float(n["semi_major_axis_error"]),
                               inclination_deg=float(n["inclination"]), inclination_deg_err=float(n["inclination_error"]), parallax_mas=plx,
                               mass_function_msun=fm_c, mass_function_uncorrected_msun=fm_raw,
                               note="fM computed here as (a0/parallax)^3/P_yr^2 with parallax minus tentative_parallax_bias, as OpenOrbit does")
    for key, r in (("openorbit_row", oo), ("our_gaiamock_refit", gm)):
        rows[key] = dict(period_days=r["period_days"], period_days_err=r["sigma_period_days"], eccentricity=r["eccentricity"],
                         eccentricity_err=r["sigma_eccentricity"], a0_mas=r["a0_mas"], a0_mas_err=r["sigma_a0_mas"],
                         inclination_deg=r["inclination_deg"], inclination_deg_err=r["sigma_inclination_deg"],
                         parallax_mas=r["parallax_corrected_mas"], mass_function_msun=r["mass_function_msun"],
                         lp_P_16_50_84=[r.get("lp_P_16"), r.get("lp_P_50"), r.get("lp_P_84")],
                         lp_a0_16_50_84=[r.get("lp_a0_16"), r.get("lp_a0_50"), r.get("lp_a0_84")],
                         lp_fm_16_50_84=[r.get("lp_fm_16"), r.get("lp_fm_50"), r.get("lp_fm_84")])
    for r in rows.values():
        if "m2_msun" not in r and r.get("mass_function_msun"):
            r["m2_msun"] = m2_dark(r["mass_function_msun"], m1)
    pub = PUBLISHED["combined"]
    z = {k: (rows["our_gaiamock_refit"][k] - v) / math.hypot(e, rows["our_gaiamock_refit"][k + "_err"])
         for k, (v, e) in pub.items() if k + "_err" in rows["our_gaiamock_refit"]}
    flags = dict(status=gm["status"], in_catalog=gm["in_catalog"], flag_bits=gm["flag_bits"], jack_frac=gm["jack_frac"],
                 jack_n_visits=gm["jack_n_visits"], scan_angle_delta_bic=gm["scan_angle_delta_bic"], scan_angle_pass=gm.get("scan_angle_pass"),
                 runner_up_period=gm["runner_up_period"], gap=gm["gap"], rule_A=gm.get("rule_A"), rule_B=gm.get("rule_B"),
                 long_period_flag=gm.get("long_period_flag"), reduced_chi2_orbit=gm["reduced_chi2_orbit"])
    same = {k: (gm[k], oo.get(k)) for k in ("period_days", "eccentricity", "a0_mas", "mass_function_msun", "jack_frac", "scan_angle_delta_bic", "gap")}
    res = dict(source_id=S, published=PUBLISHED, rows=rows, our_refit_minus_published_combined_sigma=z, flags=flags,
               our_refit_vs_openorbit_row=same, m1_assumed_msun=m1, gaiamock_version=gm.get("gaiamock_version"),
               fetch_log=json.loads((d / "fetch_log.json").read_text()) if (d / "fetch_log.json").exists() else None)
    pathlib.Path(out).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    step, d = sys.argv[1], pathlib.Path(sys.argv[2])
    {"fetch": lambda: fetch(d), "fit": lambda: fit(d), "compare": lambda: compare(d, sys.argv[3])}[step]()
