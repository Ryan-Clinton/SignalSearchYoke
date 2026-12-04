"""The slice's two ends only: each spectrum over a running median across 33 channels (the band's shape, which
rolls off at the ends, follows it; a tone one or two channels wide does not), over the scatter, summed over time;
then, at each channel, the strongest within 64 channels either side (a slow drift moves the tone between looks),
there in every ON look and in no OFF look."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

EDGE, REACH, K = 640, 64, 33


def _z(spectra, start):
    x = spectra[:, start:start + EDGE].astype(np.float64)
    padded = np.pad(x, ((0, 0), (K // 2, K // 2)), mode="edge")
    base = np.median(sliding_window_view(padded, K, axis=1), axis=2)
    r = x - base
    sig = 1.4826 * np.median(np.abs(r)) or 1.0
    return r.sum(axis=0) / sig / np.sqrt(x.shape[0])


def _reach(z):
    return sliding_window_view(np.pad(z, REACH, mode="edge"), 2 * REACH + 1).max(axis=1)


def detect(looks):
    n_f = looks[0]["spectra"].shape[1]
    out = []
    for start in (0, n_f - EDGE):
        zs = [_z(lk["spectra"], start) for lk in looks]
        near = [_reach(z) for z in zs]
        first = next(j for j in range(6) if looks[j]["on"])
        on = np.min([near[j] for j in range(6) if looks[j]["on"]], axis=0)
        off = np.max([near[j] for j in range(6) if not looks[j]["on"]], axis=0)
        score = np.minimum(zs[first], on) - off
        taken = np.zeros(EDGE, bool)
        for i in np.argsort(score)[::-1][:20]:
            if taken[i]:
                continue
            taken[max(0, i - REACH):i + REACH] = True
            out.append({"frequency_mhz": looks[first]["fch1"] + (start + i) * looks[first]["foff"],
                        "score": float(score[i])})
    return out
