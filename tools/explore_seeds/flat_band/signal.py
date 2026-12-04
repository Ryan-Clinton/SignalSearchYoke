"""A flat-topped band of excess power, 2000-8000 channels wide, in the three ON looks, drifting slowly."""
import numpy as np


def _sigma(spectra):
    return float(np.median(np.std(spectra[:, ::64], axis=0)))


def plant(looks, rng, strength):
    n_t, n_f = looks[0]["spectra"].shape
    width = abs(looks[0]["foff"]) * 1e6
    w = int(rng.integers(2000, 8001))
    c0 = rng.uniform(5000, n_f - 5000 - w)
    if c0 - 3000 < n_f / 2 < c0 + w + 3000:
        c0 = n_f / 2 + 4000 if c0 < n_f / 2 - w / 2 else n_f / 2 - 4000 - w
    drift = rng.uniform(-0.5, 0.5)          # Hz/s
    t0 = looks[0]["tstart"]
    lo, hi = n_f, 0
    for lk in looks:
        if not lk["on"]:
            continue
        s = lk["spectra"]
        amp = strength * _sigma(s) / np.sqrt(n_t * w)
        for t in range(n_t):
            i = int(round(c0 + drift * ((lk["tstart"] - t0) * 86400 + t * lk["tsamp"]) / width))
            s[t, i:i + w] += amp
            lo, hi = min(lo, i), max(hi, i + w)
    f = [looks[0]["fch1"] + c * looks[0]["foff"] for c in (lo, hi)]
    return [{"band": [min(f), max(f)]}]
