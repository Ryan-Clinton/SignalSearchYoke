"""Two pairs in one system? The velocity period of 1980070465679633920 and 3365334101665268736 looked for in TESS's light between eclipses (S7).

    .venv-gaia\\Scripts\\python tools/gaia_pairs_second.py      data/analysis/gaia_overlap/north/pairs_second.json

For both, TESS's eclipses keep Gaia's eclipse period (6.498 and 3.986 days) and not its one-lined velocity orbit's (1.596 and 0.883 days), at no simple
ratio (gaia-everyone.md). A second pair at the velocity period would show in the light as eclipses, or as a swing at half its period from stars drawn out
of round, unless it is faint. The test, fixed before any of the light between eclipses is looked at (22 December 2026):

- **The light.** MIT's quick-look light (QLP), as measured, each sector less its median; every measurement within 0.08 of a turn of either eclipse's
  middle (the eclipses as TESS's dips place them, at the eclipse period) left out.
- **The periodogram.** Lomb-Scargle power on a grid of frequencies from 1/5 to 1/0.2 per day, 20 points per 1/span; peaks within 2% of the eclipse
  period or any of its halves to sixths left out.
- **The verdict.** *Seen*: the velocity period or half of it within 1% of one of the 3 highest peaks, with power over 10 times the grid's median. *Not
  seen*: otherwise, which does not rule out a second pair too faint to show.
"""
import json

import numpy as np

import gaia_north
from gaia_pairs_periods import dips
from gaia_triples import light

HERE = gaia_north.HERE
STARS = {"1980070465679633920": 1.5958, "3365334101665268736": 0.8834}
EDGE = 0.08
TOP, STRONG, NEAR, AWAY = 3, 10, 0.01, 0.02


def main():
    from astropy.timeseries import LombScargle
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    out = {}
    for s, velocity in STARS.items():
        x = picked[s]
        period = 1 / x["eclipse"]["frequency"]
        sectors = light(x)
        times = dips(sectors)
        t = np.concatenate([q[1] for q in sectors])
        m = np.concatenate([q[2] - np.median(q[2]) for q in sectors])
        phase = ((t - times[0]) / period) % 1
        others = ((np.array(times) - times[0]) / period) % 1
        second = np.median(others[np.minimum(others, 1 - others) > 0.05]) if np.any(np.minimum(others, 1 - others) > 0.05) else None
        keep = np.minimum(phase, 1 - phase) > EDGE
        if second is not None:
            keep &= np.abs(phase - second) > EDGE
        f = np.arange(1 / 5, 1 / 0.2, 1 / np.ptp(t) / 20)
        power = LombScargle(t[keep], m[keep]).power(f)
        bad = np.zeros(len(f), bool)
        for k in range(1, 7):
            bad |= np.abs(f * period / k - 1) < AWAY
        is_peak = np.r_[False, (power[1:-1] > power[:-2]) & (power[1:-1] > power[2:]), False] & ~bad
        order = np.flatnonzero(is_peak)[np.argsort(-power[is_peak])][:TOP]
        tops = [(float(1 / f[i]), float(power[i] / np.median(power))) for i in order]
        hit = [p for p, strength in tops if strength > STRONG and any(abs(p / w - 1) < NEAR for w in (velocity, velocity / 2))]
        out[s] = {"eclipse period": period, "velocity period": velocity, "kept": int(keep.sum()), "of": len(t), "second eclipse at": second,
                  "top peaks (period, power over median)": tops, "verdict": "seen" if hit else "not seen"}
        print(s, out[s], flush=True)
    (HERE / "pairs_second.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
