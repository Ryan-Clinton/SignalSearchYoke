"""Did gas come with NGC 957 167's fade of 2015 and 2016? Its Paschen lines in Gaia's spectra at each passage (S6; 458026719880692096).

    .venv-gaia\\Scripts\\python tools/gaia_fade_gas.py      data/analysis/gaia_overlap/widths/fade_gas.json

The star is hot (Gaia 18,100 K). Faint from April 2015 at the latest and back by June 2016, it was brighter at 3.4 and 4.6 micrometres while faint
(telescope-targets.md, section 10). A disc of gas round a fast-spinning hot star (a Be star) would do both. Such gas fills in the hydrogen lines, and
Gaia's RVS band (846 to 870 nm) holds the Paschen lines P12 to P17 of a star this hot. The test, fixed before any of its spectra is read (22 December 2026):

- **Passages.** Gaia's RVS spectrum at each passage (EPOCH_SPECTRUM_RVS), each dated by the epoch radial velocity table's time. Faint passages:
  MJD 57113 to 57540 (April 2015 to June 2016, the fade as the light curves bound it); bright: all others.
- **The measure.** Each spectrum divided by a straight line through the median flux of the windows free of Paschen and calcium lines; then the mean
  depth, 1 - flux, within 0.25 nm of each of P12 875.0 (outside the band, so not used), P13 866.5, P14 859.8, P15 854.6, P16 850.2, P17 846.7 (too near
  the edge, not used), averaged over P13 to P16. Calcium's lines at 849.8, 854.2 and 866.2 nm sit inside P16, P15 and P13 in a spectrum this hot and
  are taken with them.
- **The verdict.** The faint passages' mean depth against the bright ones', its significance by moving the labels at random among all passages
  (10,000 times, seed 1), so that the bright passages' own scatter is the measure. **Filled in**: the faint passages' lines shallower, p under 0.01,
  which is what new gas does. **Deeper**: deeper, p under 0.01. **No change shown**: otherwise, which does not rule gas out: the lines a disc fills
  may be few, and Gaia's passages in the fade may be few.
- Fewer than 2 faint or 5 bright passages: **not testable**.
"""
import json

import numpy as np

from gaia_widths import GRID, KEPT, spectra

STAR = "458026719880692096"
FAINT = (57113, 57540)
LINES = (866.5, 859.8, 854.6, 850.2)            # P13 to P16, nm
HALF = 0.25                                      # nm
FREE = ((847.6, 849.2), (851.2, 853.6), (855.6, 858.8), (860.8, 865.2), (867.6, 869.2))     # free of Paschen and calcium, nm
DRAWS = 10000
CUT = 0.01


def depth(flux):
    nm = np.exp(GRID)
    x, y = [], []
    for a, b in FREE:
        k = (nm > a) & (nm < b)
        x.append((a + b) / 2)
        y.append(np.median(flux[k]))
    line = np.polyval(np.polyfit(x, y, 1), nm)
    norm = flux / line
    return float(np.mean([1 - np.mean(norm[np.abs(nm - c) < HALF]) for c in LINES]))


def dated(star):
    """{transit_id: MJD} from Gaia's epoch radial velocities, as gaia_widths.py reads them."""
    from gaia_widths import neighbours
    from gaia_curves import GAIA_MJD
    d = neighbours(int(star))
    k = d["source_id"] == int(star)
    return {int(i): float(t) + GAIA_MJD for i, t in zip(d["transit_id"][k], d["obs_time_rv"][k])}


def main():
    got = spectra(STAR)
    when = dated(STAR)
    rows = [(when[p], depth(f)) for p, (f, _) in got.items() if p in when]
    t = np.array([r[0] for r in rows])
    d = np.array([r[1] for r in rows])
    faint = (t >= FAINT[0]) & (t <= FAINT[1])
    out = {"passages": len(rows), "faint": int(faint.sum()), "spectra without a date": len(got) - len(rows),
           "each": sorted([[round(a, 2), round(b, 4)] for a, b in rows])}
    if faint.sum() < 2 or (~faint).sum() < 5:
        out["verdict"] = "not testable"
    else:
        seen = d[faint].mean() - d[~faint].mean()
        rng = np.random.default_rng(1)
        moved = np.array([(lambda f: d[f].mean() - d[~f].mean())(rng.permutation(faint)) for _ in range(DRAWS)])
        low, high = float(np.mean(moved <= seen)), float(np.mean(moved >= seen))
        out |= {"faint depth": round(float(d[faint].mean()), 4), "bright depth": round(float(d[~faint].mean()), 4), "difference": round(float(seen), 4),
                "p shallower": low, "p deeper": high,
                "verdict": "filled in" if low < CUT else "deeper" if high < CUT else "no change shown"}
    (KEPT / "fade_gas.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "each"}, indent=1))


if __name__ == "__main__":
    main()
