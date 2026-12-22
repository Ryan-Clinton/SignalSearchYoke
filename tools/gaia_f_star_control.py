"""6109325588241559296, an F star whose light in ASAS-SN swung about 0.25 mag over six years: is the swing its own, or the field's? (S9)

    python tools/gaia_f_star_control.py      data/analysis/gaia_overlap/south/f_star_control.json

Each of its six g-band cameras, on its own usual, has it 0.11 to 0.15 mag faint in 2020 and 0.09 to 0.12 mag bright in 2026 (gaia-everyone.md;
found by looking, 22 December 2026). The test, fixed before any other star's measurements are read:

- **The control:** up to 8 stars of Gaia DR4 within 10 arcminutes, G within 0.7 of its 13.99 and BP-RP within 0.3 of its 0.75, nearest first,
  each with ASAS-SN's good measurements (`gaia_eclipse.measurements`), each camera, field and band on its own usual.
- **The measure:** the median of the 2020 measurements less the median of the 2026 ones, for the star and for each control star.
- **Verdict.** **Its own** if the star's difference is over 0.15 mag and no control star's is over half the star's; **the field's** if half the
  control stars or more have a difference over half the star's, the same way; **not settled** otherwise, or with fewer than 4 control stars.
"""
import json

import numpy as np

from gaia_eclipse import measurements
from gaia_ground import OUT, around

HERE = OUT / "south"
STAR = {"source_id": "6109325588241559296", "ra": 211.7050, "dec": -43.3143, "g": 13.99, "bp_rp": 0.755}
RADIUS, DG, DC, MOST, FEWEST = 10 / 60, 0.7, 0.3, 8, 4


def swing(star):
    t, off = measurements(int(star))
    year = np.floor((t - 51544.5) / 365.25 + 2000)
    a, b = off[year == 2020], off[year == 2026]
    return float(np.median(a) - np.median(b)) if len(a) >= 20 and len(b) >= 20 else None


def main():
    near = around(STAR, RADIUS, f"AND phot_g_mean_mag BETWEEN {STAR['g'] - DG} AND {STAR['g'] + DG} AND bp_rp BETWEEN {STAR['bp_rp'] - DC} AND {STAR['bp_rp'] + DC}")
    own = swing(STAR["source_id"])
    others = {}
    for r in near:
        if r["source_id"] == STAR["source_id"] or len([v for v in others.values() if v is not None]) >= MOST:
            continue
        try:
            others[r["source_id"]] = swing(r["source_id"])
        except Exception as err:                # noqa: BLE001 (a star ASAS-SN will not give is said, not dropped)
            print(r["source_id"], "not read:", str(err)[:80], flush=True)
            continue
        print(r["source_id"], others[r["source_id"]], flush=True)
    used = [v for v in others.values() if v is not None]
    half = own / 2
    alike = [v for v in used if np.sign(v) == np.sign(own) and abs(v) > abs(half)]
    if len(used) < FEWEST:
        verdict = "not settled"
    elif abs(own) > 0.15 and not alike:
        verdict = "its own"
    elif len(alike) >= len(used) / 2:
        verdict = "the field's"
    else:
        verdict = "not settled"
    out = {"star": own, "control": others, "alike": len(alike), "used": len(used), "verdict": verdict}
    (HERE / "f_star_control.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
