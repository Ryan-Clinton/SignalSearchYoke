"""Are the light-centre orbits of the eclipsing pairs false wobbles made by the eclipses, and which are likely third stars (S7; S9 for the south).

    python tools/gaia_outer_orbits.py              writes HERE/wobble_test.json and HERE/outer_orbits.json
    python tools/gaia_outer_orbits.py --check      the same, compared with the files already there (an outer orbit list in any order), writing nothing

HERE is `gaia_north.HERE`: north/, or south/ with SSY_SKY=south. The pairs are `gaia_pairs_strange.py`'s (single in Gaia's images, a good
eclipse fit, eclipses of 0.1 mag or more). The north's test was run by hand on 22 December 2026 and recorded in gaia-everyone.md; this tool
gives the same numbers from the same tables (2,331 pairs, Spearman rho -0.072, p 0.0005; 154 unlisted outer orbits), and runs it unchanged
on the south.

The test, fixed on 22 December 2026 before it was run (7f0300c, docs/next-work.md S7): among all the pairs whose orbit from the motion of the
light's centre (`gaia_everyone.BY_MOTION`) is over three times the eclipses' period, if the orbit's size in au (Gaia's semi-major axis in
mas over the parallax) rises with the eclipses' depth, Spearman p under 0.01, the wobbles are taken as made by the light and none is called a
third star from them. If not, the outer orbits are kept: those of significance 5 or more and goodness of fit under 3, not in VSX, each a
likely third star round the pair, to be put to TESS's eclipse times (`gaia_triples.py`).
"""
import json
import sys

import numpy as np
from scipy.stats import spearmanr

import gaia_everyone as ge
import gaia_north

HERE = gaia_north.HERE
OUTER = 3.0          # the orbit over three times the eclipses' period
P_LINE = 0.01
SOUND, FIT = 5.0, 3.0


def pairs():
    picked = json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]
    got = [x for x in picked if "eclipse" in x and (x["eclipse"]["derived_primary_ecl_depth"] or 0) >= gaia_north.DEEP
           and (x["eclipse"]["global_ranking"] or 0) >= gaia_north.GOOD]
    return sorted(got, key=lambda x: int(x["source_id"]))


def run():
    ge.northern()
    stars = pairs()
    ids = np.array([int(x["source_id"]) for x in stars])
    period = np.array([1 / x["eclipse"]["frequency"] for x in stars])
    depth = np.array([x["eclipse"]["derived_primary_ecl_depth"] for x in stars])
    parallax = np.array([np.nan if x["parallax"] is None else x["parallax"] for x in stars], float)
    listed = np.array([bool(x["vsx"]) for x in stars])
    orbit, there = ge.joined(ids, "orbit", ("solution_type", "period", "significance", "gof", "semi_major_axis", "eccentricity"))
    kind = np.array([str(t) for t in orbit["solution_type"]])
    outer = there & np.isin(kind, ge.BY_MOTION) & (orbit["period"] > OUTER * period)
    with np.errstate(divide="ignore", invalid="ignore"):
        au = orbit["semi_major_axis"] / parallax
    tested = outer & np.isfinite(au) & (parallax > 0)
    rho, p = spearmanr(depth[tested], au[tested])
    false = bool(rho > 0 and p < P_LINE)
    bands = [(0.1, 0.2), (0.2, 0.4), (0.4, 99)]
    share = {f"{lo} to {hi}" if hi < 99 else f"{lo} and deeper": round(float(outer[(depth >= lo) & (depth < hi)].mean()), 4) for lo, hi in bands}
    sound = outer & (orbit["significance"] >= SOUND) & (orbit["gof"] < FIT)
    test = {"pairs": len(stars), "with an outer light-centre orbit": int(outer.sum()), "tested": int(tested.sum()),
            "spearman rho": round(float(rho), 4), "p": float(f"{p:.3g}"), "false wobbles": false,
            "share with an outer orbit by depth": share,
            "sound outer orbits": {"all": int(sound.sum()), "share": round(float(sound.mean()), 4),
                                   "not in VSX": int((sound & ~listed).sum()), "not in VSX share": round(float(sound[~listed].mean()), 4),
                                   "in VSX share": round(float(sound[listed].mean()), 4)}}
    keep = [] if false else [k for k in np.argsort(-orbit["significance"], kind="stable") if sound[k] and not listed[k]]
    rows = [[stars[k]["source_id"], round(stars[k]["phot_g_mean_mag"], 2), round(float(period[k]), 4), round(float(depth[k]), 3), kind[k],
             round(float(orbit["period"][k]), 1), round(float(orbit["significance"][k]), 1), round(float(orbit["eccentricity"][k]), 2)] for k in keep]
    return test, rows


def main(argv):
    test, rows = run()
    made = {"wobble_test.json": json.dumps(test, indent=1) + "\n", "outer_orbits.json": json.dumps(rows, indent=1) + "\n"}
    if "--check" in argv:
        for name, text in made.items():
            path = HERE / name
            held, now = (json.loads(path.read_text(encoding="utf-8")) if path.exists() else None), json.loads(text)
            same = (sorted(held) == sorted(now)) if isinstance(now, list) and isinstance(held, list) else held == now   # ties in significance may order apart
            print(name, "same" if same else "differs or missing")
    else:
        for name, text in made.items():
            (HERE / name).write_text(text, encoding="utf-8")
    print(json.dumps(test, indent=1))
    print(len(rows), "outer orbits kept")


if __name__ == "__main__":
    main(sys.argv[1:])
