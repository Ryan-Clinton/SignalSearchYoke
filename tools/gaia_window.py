"""Is a star's Gaia period one its scanning makes? The window of the times Gaia measured its velocity, and the periods noise finds at those times.

    python tools/gaia_window.py SOURCE_ID [SOURCE_ID ...]      data/analysis/gaia_overlap/everyone/window.json

The window: how strongly the times themselves repeat at each period from SHORTEST to LONGEST days (1 if every visit fell at the same phase). Then
NOISE sets of velocities with no orbit at all, each the star's middle velocity plus its own errors drawn afresh, at the same times and through the
same search for round orbits (`gaia_velocity.any_period`): how often does noise alone find a period within NEAR of the one given? A period the
scanning makes shows as a high window there, and noise lands on it often; a real orbit's does not need either.
"""
import json
import sys

import numpy as np

from gaia_fades_period import HERE
from gaia_velocity import any_period, passages

SHORTEST, LONGEST = 20.0, 400.0
NOISE = 300
NEAR = 0.03
SEED = 20261221


def window(t):
    period = np.linspace(SHORTEST, LONGEST, 40000)
    power = np.abs(np.exp(2j * np.pi * np.outer(1 / period, t)).sum(1)) / len(t)
    peaks = []
    for i in np.argsort(-power):
        if all(abs(period[i] / p - 1) > NEAR for p, _ in peaks):
            peaks.append((round(float(period[i]), 1), round(float(power[i]), 3)))
        if len(peaks) == 6:
            return period, power, peaks
    return period, power, peaks


def main(stars):
    path = HERE.parent / "everyone" / "window.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    rng = np.random.default_rng(SEED)
    for star in stars:
        got = passages(int(star))
        good = got["rv_validity_flag"].astype(bool)
        t, v, e = got["mjd"][good], got["radial_velocity"][good], got["radial_velocity_error"][good]
        period, power, peaks = window(t)
        found = any_period(t, v, e, SHORTEST, LONGEST)[0][0]
        around = (period > found * (1 - NEAR)) & (period < found * (1 + NEAR))
        noise = np.array([any_period(t, np.median(v) + rng.normal(0, e), e, SHORTEST, LONGEST)[0][0] for _ in range(NOISE)])
        out[star] = {"valid velocities": int(good.sum()), "of": int(len(t)), "period found": round(found, 2), "window there": round(float(power[around].max()), 3),
                     "window's peaks": peaks, "noise near it": int((np.abs(noise / found - 1) < NEAR).sum()), "noise tries": NOISE,
                     "noise's commonest": [[round(float(p), 1), int(n)] for p, n in zip(*np.unique(np.round(noise, -1), return_counts=True)) if n >= NOISE // 30]}
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(star, out[star], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
