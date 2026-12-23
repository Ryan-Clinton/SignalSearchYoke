"""The 7 fade stars whose period disagrees with a velocity orbit in Gaia DR4: which period do TESS's dips keep?

    .venv-gaia\\Scripts\\python tools/gaia_fade_orbit_conflicts.py      data/analysis/gaia_overlap/fades/orbit_conflicts.json; light in fades/tess/

The stars are those of `gaia_long_periods_dr4.py all` (fades/all_periods_dr4.json) for which no DR4 orbit agrees with the fades' period, at once,
half or twice, and at least one orbit is no more than three times that period. The test, fixed 23 December 2026 before any of their TESS light was
read, is `gaia_pairs_periods.py`'s, unchanged (its `dips`, `keeps` and `FEWEST`), with the fades' period where it has Gaia's eclipse period:

- The orbit's period wins if it, or twice it, keeps the dips and the fades' period and twice it do not: **the velocity orbit's period**.
- The other way: **the fades' period holds**. Both or neither: **not settled**. Fewer than 4 dips, or no light: **not testable**.

Where a star has several such orbits, each is tested and given its own verdict.
"""
import json

import gaia_north
import gaia_triples
from gaia_ground import ask
from gaia_pairs_periods import FEWEST, dips, keeps

FADES = gaia_north.HERE.parent / "fades"


def chosen():
    d = json.loads((FADES / "all_periods_dr4.json").read_text(encoding="utf-8"))
    out = {}
    for star in d["none agreeing"]:
        v = d["stars"][star]
        if any(o["agrees at"] for o in v["orbits"]):
            continue
        near = [o for o in v["orbits"] if o["period"] <= 3 * v["fade period"]]
        if near:
            out[star] = {"fade period": v["fade period"], "orbits": near}
    return out


def main():
    gaia_triples.HERE = FADES
    stars = chosen()
    gaia = {r["source_id"]: {"source_id": r["source_id"], "ra": float(r["ra"]), "dec": float(r["dec"]), "phot_g_mean_mag": float(r["phot_g_mean_mag"]),
                             "bp_rp": float(r["bp_rp"])}
            for r in ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ({', '.join(stars)})")}
    out = {}
    for star, v in stars.items():
        try:
            times = dips(gaia_triples.light(gaia[star]))
        except Exception as e:                  # noqa: BLE001 (a star MAST will not give is said, not dropped)
            out[star] = v | {"verdict": f"not read: {e}"[:80]}
            continue
        p = v["fade period"]
        row = v | {"dips": len(times), "dip times": [round(t, 4) for t in times], "tests": []}
        for o in v["orbits"]:
            if len(times) < FEWEST:
                verdict = "not testable"
            else:
                orbit = keeps(times, o["period"]) or keeps(times, 2 * o["period"])
                fades = keeps(times, p) or keeps(times, 2 * p)
                verdict = ("the velocity orbit's period" if orbit and not fades else "the fades' period holds" if fades and not orbit else "not settled")
            row["tests"].append({"orbit": o["type"], "orbit period": o["period"], "verdict": verdict})
        out[star] = row
        print(star, [(t["orbit"], round(t["orbit period"], 3), t["verdict"]) for t in row["tests"]], row["dips"], "dips", flush=True)
    (FADES / "orbit_conflicts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
