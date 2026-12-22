"""974684558008130944: its period from ASAS-SN's and ZTF's measurements in its eclipses, to settle 31.9746 against 31.9735 days (S12).

    .venv-gaia\\Scripts\\python tools/gaia_s12_timing.py      data/analysis/gaia_overlap/fades/s12_timing.json

TESS's two deep eclipses, 23 turns apart, give 31.9746 days; the period fitted with Gaia's fade gives 31.9735, which puts the 2027 eclipses about
1.5 hours earlier (telescope-targets.md, 16). The ground's measurements span 2014 to 2025, a hundred turns and more from TESS's, where the two
periods part by over 3 hours. The test, fixed before any ground measurement is set against an eclipse (22 December 2026):

- **The measurements** kept on disk (ASAS-SN's of 20 December 2026, ZTF's), each camera, filter and field less its median; ZTF's cleaned as
  `gaia_rare.clean` does. Errors with 0.02 mag added in quadrature.
- **The eclipses' shape** from TESS: the deep one 0.35 mag and the shallow 0.13 at 0.467 of a turn, each a V, 0.33 and 0.15 days from edge to edge.
  Times from TESS's deepest hour of the first deep dip.
- **The fit.** Chi-squared of every measurement against that shape, over periods 31.970 to 31.980 days by 0.00002 and a shift of the first
  eclipse within ±0.05 days by 0.002, the shift then taken at its best for each period. The period's range is where chi-squared is within 1 of its
  least. At least 3 measurements must fall inside an eclipse at the best fit, or **not testable**.
- **Verdict.** **31.9746** if its range holds 31.9746 and not 31.9735; **31.9735** the other way; **neither** if it holds neither, the best
  period then given; **not settled** if both.
"""
import json

import numpy as np


from gaia_rare import OUT, ztf

STAR = "974684558008130944"
DEEP, SHALLOW = (0.35, 0.33), (0.13, 0.15)
AT = 0.467
FLOOR = 0.02
PERIODS = np.arange(31.970, 31.980 + 1e-9, 0.00002)
SHIFTS = np.arange(-0.05, 0.05 + 1e-9, 0.002)
FEWEST = 3


def shape(phase_days, period):
    """Magnitudes below the usual at days from the deep eclipse's middle, folded at period."""
    d = (phase_days + period / 2) % period - period / 2
    s = (phase_days - AT * period + period / 2) % period - period / 2
    return (DEEP[0] * np.clip(1 - np.abs(d) / (DEEP[1] / 2), 0, None) + SHALLOW[0] * np.clip(1 - np.abs(s) / (SHALLOW[1] / 2), 0, None))


def main():
    import pandas as pd
    tess = json.loads((OUT / "fades" / "tess.json").read_text(encoding="utf-8"))[STAR]
    deep = sorted(d["mjd"] for w in tess["watched"] for d in w["dips"] if d["depth"] > 0.25)
    t0 = deep[0]
    a = pd.read_csv(OUT / "ground" / f"{STAR}.csv")
    a = a[(a.mag_err < 0.1) & (a.mag < a.limit)]
    a_mag = (a.mag - a.groupby(["camera", "band", "field"]).mag.transform("median")).to_numpy()
    zt, zm, ze = ztf(STAR)
    t = np.r_[a.bjd.to_numpy() - 2400000.5, zt]
    m = np.r_[a_mag, zm]
    w = 1 / (np.r_[a.mag_err.to_numpy(), ze] ** 2 + FLOOR ** 2)
    best = []
    for p in PERIODS:
        chi = [float(np.sum(w * (m - shape(t - t0 - s, p)) ** 2)) for s in SHIFTS]
        k = int(np.argmin(chi))
        best.append((chi[k], SHIFTS[k]))
    chi = np.array([b[0] for b in best])
    i = int(np.argmin(chi))
    p, shift = float(PERIODS[i]), float(best[i][1])
    inside = PERIODS[chi <= chi[i] + 1]
    model = shape(t - t0 - shift, p)
    n_in = int(np.sum(model > 0.05))
    lo, hi = float(inside.min()), float(inside.max())
    holds = {q: lo <= q <= hi for q in (31.9746, 31.9735)}
    if n_in < FEWEST:
        verdict = "not testable"
    elif holds[31.9746] and holds[31.9735]:
        verdict = "not settled"
    elif holds[31.9746] or holds[31.9735]:
        verdict = "31.9746" if holds[31.9746] else "31.9735"
    else:
        verdict = "neither"
    out = {"TESS deep eclipses": deep, "measurements": {"ASAS-SN": len(a), "ZTF": len(zt)}, "best period": p, "range": [lo, hi], "shift, days": shift,
           "in an eclipse at the best": n_in, "chi-squared at 31.9746": float(chi[np.argmin(abs(PERIODS - 31.9746))] - chi[i]),
           "chi-squared at 31.9735": float(chi[np.argmin(abs(PERIODS - 31.9735))] - chi[i]), "verdict": verdict,
           "next deep eclipses": [round(t0 + shift + p * n, 3) for n in range(int((61400 - t0) / p) + 1, int((61400 - t0) / p) + 4)]}
    (OUT / "fades" / "s12_timing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
