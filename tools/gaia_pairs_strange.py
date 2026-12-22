"""The 1,694 eclipsing pairs of the north not in VSX: what is strange about each, from the tables already held (section 6, item 5; S7).

    python tools/gaia_pairs_strange.py      data/analysis/gaia_overlap/north/strange_pairs.json

The pairs are `gaia_north.py pick`'s: single in Gaia's images, a good eclipse fit (ranking 0.5 or more) and eclipses of 0.1 mag or more, G 10.5
to 14, north of -5 degrees. The marks, fixed before the tables were joined to them (22 December 2026):

1. **An orbit that disagrees with the eclipses.** Gaia has a two-body orbit not made from the eclipses (a solution type not starting
   "Eclipsing") whose period is not within 2% of 1/3, 1/2, 1, 2 or 3 times the eclipses' period.
2. **A bent path.** Gaia fitted an accelerating path (nss_acceleration_astro) with significance 5 or more: something beyond the pair pulls it.
3. **A heavy dark companion.** Gaia's masses (nss_masses) give the companion a lower bound of at least the seen star's mass, with a flux
   ratio under 0.1.
4. **Infrared no star of that colour has.** W1-W3 (or W1-W2) with good photometry, as `gaia_everyone.py` takes it, higher than all but 1 in
   500 of the 19,969 pairs of the same BP-RP to 0.1 mag (a group of 200 or more).
5. **Light that does more than eclipse.** `gaia_north.py pick` found its light odd as 1 in 1,000 like stars are ("fades", "restless", "slow"
   or "brightens").
6. **A long period.** Eclipses more than 50 days apart: not strange by itself, listed so that the strange ones among them are seen.

Each mark is counted for the 1,694 and for the 18,275 in VSX beside them. A mark no commoner among the unlisted than the listed says
the unlisted are not the odder for it. Stars with two marks or more of 1 to 5 are listed first; they are the ones to work up, with ASAS-SN's
nights for eclipses that change. A mark is a reason to look, never an explanation found or ruled out.
"""
import json

import numpy as np

import gaia_everyone as ge
import gaia_north

HERE = gaia_north.HERE
NEAR = 0.02
RATIOS = (1 / 3, 1 / 2, 1, 2, 3)
RARE = 1 / 500
GROUP = 200
LONG = 50.0
MARKS = ("orbit disagrees", "path bent", "heavy dark companion", "infrared excess", "light does more")


def main():
    ge.northern()
    picked = json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]
    pairs = [x for x in picked if "eclipse" in x and (x["eclipse"]["derived_primary_ecl_depth"] or 0) >= gaia_north.DEEP
             and (x["eclipse"]["global_ranking"] or 0) >= gaia_north.GOOD]
    ids = np.array([int(x["source_id"]) for x in pairs])
    order = np.argsort(ids)
    pairs, ids = [pairs[k] for k in order], ids[order]
    period = np.array([1 / x["eclipse"]["frequency"] for x in pairs])
    colour = np.array([x["bp_rp"] if x["bp_rp"] is not None else np.nan for x in pairs], float)
    listed = np.array([bool(x["vsx"]) for x in pairs])

    orbit, in_orbit = ge.joined(ids, "orbit", ("solution_type", "period", "significance"))
    kind = np.array([str(t) for t in orbit["solution_type"]])
    ratio = orbit["period"] / period
    agrees = np.any([np.abs(ratio - r) <= NEAR * r for r in RATIOS], 0)
    m1 = in_orbit & ~np.char.startswith(kind, "Eclipsing") & np.isfinite(ratio) & ~agrees

    bent, in_bent = ge.joined(ids, "bent", ("significance",))
    m2 = in_bent & (bent["significance"] >= 5)

    mass, in_mass = ge.joined(ids, "masses", ("m1", "m2_lower", "fluxratio"))
    m3 = in_mass & (mass["m2_lower"] >= mass["m1"]) & (mass["fluxratio"] < 0.1)

    s = {"source_id": ids}
    names = ge.table("names")
    before = ge.numbers_before(ids, names)
    ir, _ = ge.joined(before, "infrared", ("number_of_mates", *ge.WISE))
    good = [np.array([q is not None and str(q)[k:k + 1] in tuple("AB") and str(c).zfill(4)[k] == "0" for q, c in zip(ir["ph_qual"], ir["cc_flags"])]) for k in range(3)]
    sharp = (ir["ext_flag"] == 0) & (ir["number_of_mates"] == 0) & (ir["w1mpro"] > 8)
    s["w1_w2"] = np.where(good[0] & good[1] & sharp, ir["w1mpro"] - ir["w2mpro"], np.nan)
    s["w1_w3"] = np.where(good[0] & good[2] & sharp, ir["w1mpro"] - ir["w3mpro"], np.nan)
    m4 = np.zeros(len(ids), bool)
    rarity = {c: np.full(len(ids), np.nan) for c in ("w1_w2", "w1_w3")}
    cell = np.floor(colour / 0.1)
    for c in rarity:
        v = s[c]
        for b in np.unique(cell[np.isfinite(cell)]):
            k = (cell == b) & np.isfinite(v)
            if k.sum() < GROUP:
                continue
            ranks = np.array([np.mean(v[k] >= x) for x in v[k]])
            rarity[c][k] = ranks
        m4 |= rarity[c] <= RARE

    m5 = np.array([bool(x["odd"]) for x in pairs])
    m6 = period > LONG
    marks = np.array([m1, m2, m3, m4, m5])

    def share(m):
        return {"unlisted": f"{int(m[~listed].sum())} of {int((~listed).sum())}", "in VSX": f"{int(m[listed].sum())} of {int(listed.sum())}",
                "unlisted share": round(float(m[~listed].mean()), 4), "in VSX share": round(float(m[listed].mean()), 4)}

    counted = {name: share(m) for name, m in zip(MARKS, marks)} | {"long period": share(m6),
               "with infrared measured": share(np.isfinite(s["w1_w3"]) | np.isfinite(s["w1_w2"])), "with an orbit": share(in_orbit), "with masses": share(in_mass)}
    many = marks.sum(0)
    rows = []
    for k in np.argsort(-many, kind="stable"):
        if listed[k] or (many[k] == 0 and not m6[k]):
            continue
        x = pairs[k]
        rows.append({"source_id": x["source_id"], "G": round(x["phot_g_mean_mag"], 2), "bp_rp": round(colour[k], 3), "ra": round(x["ra"], 5), "dec": round(x["dec"], 5),
                     "period": round(float(period[k]), 5), "depth": round(x["eclipse"]["derived_primary_ecl_depth"], 3),
                     "marks": [n for n, m in zip(MARKS, marks[:, k]) if m] + (["long period"] if m6[k] else []),
                     "orbit": None if not in_orbit[k] else {"type": kind[k], "period": round(float(orbit["period"][k]), 4)},
                     "bent significance": None if not in_bent[k] else round(float(bent["significance"][k]), 1),
                     "masses": None if not in_mass[k] else {c: round(float(mass[c][k]), 3) for c in mass},
                     "infrared rarity": {c: (None if np.isnan(rarity[c][k]) else round(float(rarity[c][k]), 4)) for c in rarity},
                     "light": x["odd"]})
    out = {"pairs": len(pairs), "unlisted": int((~listed).sum()), "marks": counted,
           "two marks or more": sum(len([m for m in r["marks"] if m != "long period"]) >= 2 for r in rows), "stars": rows}
    (HERE / "strange_pairs.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "stars"}, indent=1))
    for r in rows[:40]:
        print(r["source_id"], r["G"], r["period"], r["depth"], r["marks"], r["orbit"], r["bent significance"], r["infrared rarity"])


if __name__ == "__main__":
    main()
