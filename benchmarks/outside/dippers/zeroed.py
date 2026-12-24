"""How many northern stars does the all-three-bands guard zero although G fell far? (score 0, G max-median >= X, measured >= 20)"""
import numpy as np, gaia_everyone as every, gaia_inject
s, cell = gaia_inject.population()
t = every.table("source")
sc = every.light_measures(s, cell)["fades"]
depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
alone = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
kind = np.array([bool(c) for c in t["phot_variable_best_class"]])
for X in (0.1, 0.3, 1.0):
    z = (sc == 0) & (depth >= X) & alone
    p = (sc >= 10) & (depth >= X) & alone
    print(f"depth>={X}: zeroed {int(z.sum())} (no Gaia class {int((z & ~kind).sum())}); passing score>=10 {int(p.sum())} (no class {int((p & ~kind).sum())})")
fin = np.isfinite(sc) & alone
print("judged single", int(fin.sum()), "classed", int((fin & kind).sum()))
