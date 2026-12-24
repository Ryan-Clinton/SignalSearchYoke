"""Each dipper through gaia_fades.choose()'s steps, on the local tables of one sky (SSY_SKY=south for the south)."""
import csv, json, os, sys
import numpy as np
import gaia_everyone as every, gaia_inject, gaia_north, gaia_fades
dip = {int(r["source_id"]): r for r in csv.DictReader(open(sys.argv[1]))}
s, cell = gaia_inject.population()
t = every.table("source")
names = every.table("names")
assert (t["source_id"] == s["source_id"]).all()
before = every.numbers_before(s["source_id"], names)
same_number = np.isin(s["source_id"], list(dip))
by_name = np.isin(before, list(dip))
hit = np.flatnonzero(same_number | by_name)
print("population", len(s["source_id"]), "dippers found", len(hit), file=sys.stderr)
score = every.light_measures(s, cell)["fades"]
depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
alone = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x is True for x in light[c].tolist()]) for c in light], axis=0)
listed = gaia_north.in_vsx(s["source_id"][hit], t["ra"][hit], t["dec"][hit]) if len(hit) else {}
out = []
for k in hit:
    f = lambda v: None if v is None or (isinstance(v, float) and not np.isfinite(v)) else (float(v) if not isinstance(v, (str, bool)) else v)
    out.append({"dr4": str(s["source_id"][k]), "dr3": str(before[k]), "G": f(float(s["phot_g_mean_mag"][k])), "bp_rp": f(float(s["bp_rp"][k])),
                "n_selected": f(float(s["light_num_selected_g_fov"][k])), "cell": int(cell[k]), "score": f(float(score[k])), "depth": f(float(depth[k])),
                "median": f(float(s["light_median_mag_g_fov"][k])), "max": f(float(s["light_max_mag_g_fov"][k])), "mad": f(float(s["light_mad_mag_g_fov"][k])),
                "single": bool(alone[k]), "ipd_multi": f(float(t["ipd_frac_multi_peak"][k])), "harm": f(float(t["ipd_gof_harmonic_amplitude"][k])), "blended": str(t["blended"][k]),
                "gaia_kind": str(t["phot_variable_best_class"][k]), "eb_or_lpv": bool(np.any([light[c][k] is True for c in light])), "vsx": str(listed.get(int(s["source_id"][k])))})
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=0)[:3000])
