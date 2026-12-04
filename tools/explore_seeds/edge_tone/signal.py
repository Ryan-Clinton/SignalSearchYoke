"""A slowly drifting tone within 300 channels of either end of the slice, in the three ON looks."""
import numpy as np


def _sigma(spectra):
    return float(np.median(np.std(spectra[:, ::64], axis=0)))


def plant(looks, rng, strength):
    n_t, n_f = looks[0]["spectra"].shape
    width = abs(looks[0]["foff"]) * 1e6
    c0 = rng.uniform(80, 220)
    if rng.random() < 0.5:
        c0 = n_f - 1 - c0
    drift = rng.uniform(-0.1, 0.1)          # Hz/s: at most about 60 channels over the cadence
    t0 = looks[0]["tstart"]
    lo, hi = n_f, 0
    for lk in looks:
        if not lk["on"]:
            continue
        s = lk["spectra"]
        amp = strength * _sigma(s) / np.sqrt(n_t)
        for t in range(n_t):
            c = c0 + drift * ((lk["tstart"] - t0) * 86400 + t * lk["tsamp"]) / width
            i, frac = int(np.floor(c)), c - np.floor(c)
            s[t, i] += amp * (1 - frac)
            s[t, i + 1] += amp * frac
            lo, hi = min(lo, i), max(hi, i + 1)
    f = [looks[0]["fch1"] + c * looks[0]["foff"] for c in (lo, hi)]
    return [{"band": [min(f), max(f)]}]
