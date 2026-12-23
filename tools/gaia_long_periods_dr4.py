"""The fade periods over 200 days against Gaia DR4's own orbits, made without the eclipses.

    .venv-gaia\\Scripts\\python tools/gaia_long_periods_dr4.py      data/analysis/gaia_overlap/fades/long_periods_dr4.json

The periods are `gaia_fades_period.py`'s found ones (periods.json, the hours or the days search) over 200 days. For each star, Gaia DR4's
nss_two_body_orbit rows other than EclipsingBinary: an orbit from the star's motion on the sky or its velocities, made without its light. A period
**agrees** if an orbit is within 3% of it (or of half or twice it, said so). A comparison looked at after both were found, not a test fixed beforehand.
"""
import json

import gaia_north
from gaia_ground import ask

FADES = gaia_north.HERE.parent / "fades"
WITHIN = 0.03


def main():
    periods = json.loads((FADES / "periods.json").read_text(encoding="utf-8"))
    long = {}
    for star, v in periods.items():
        for part in (v, v.get("days") or {}):
            if part.get("found") and part.get("period", 0) > 200:
                long[star] = part["period"]
    rows = [r for r in ask(f"SELECT source_id, solution_type, period, period_error, significance FROM gaiadr4.nss_two_body_orbit "
                           f"WHERE source_id IN ({', '.join(long)})") if r["solution_type"] != "EclipsingBinary"]
    out = {}
    for r in rows:
        p, q = long[r["source_id"]], float(r["period"])
        fit = next((f for f in (1, 0.5, 2) if abs(q - f * p) <= WITHIN * f * p), None)
        out.setdefault(r["source_id"], {"fade period": p, "orbits": []})["orbits"].append(
            {"type": r["solution_type"], "period": q, "error": float(r["period_error"]) if r["period_error"] else None,
             "significance": float(r["significance"]), "ratio": round(q / p, 4), "agrees at": fit})
    agree = sorted(s for s, v in out.items() if any(o["agrees at"] == 1 for o in v["orbits"]))
    summary = {"long periods": len(long), "with a DR4 orbit not from eclipses": len(out), "an orbit agreeing": len(agree),
               "none agreeing": sorted(set(out) - set(agree)), "stars": dict(sorted(out.items(), key=lambda kv: kv[1]["fade period"]))}
    (FADES / "long_periods_dr4.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "stars"}, indent=1))


if __name__ == "__main__":
    main()
