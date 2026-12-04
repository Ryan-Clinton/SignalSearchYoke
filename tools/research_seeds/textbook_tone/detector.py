"""A simple detector for a tone: each look's flattened spectra summed over time, the strongest place in each
512-channel bin, there in every ON look and in no OFF look. Weaker than a de-drifting search, on purpose."""
import numpy as np
from searching import flatten

B = 512


def detect(looks):
    zs = [flatten(lk["spectra"].astype(np.float64)).sum(axis=0) / 4.0 for lk in looks]
    nb = len(zs[0]) // B
    pooled = [z[:nb * B].reshape(nb, B).max(axis=1) for z in zs]
    on = np.min([pooled[j] for j in range(6) if looks[j]["on"]], axis=0)
    off = np.max([pooled[j] for j in range(6) if not looks[j]["on"]], axis=0)
    score = on - off
    first = next(j for j in range(6) if looks[j]["on"])
    out = []
    for b in np.argsort(score)[::-1][:50]:
        c = b * B + int(np.argmax(zs[first][b * B:(b + 1) * B]))
        out.append({"frequency_mhz": looks[first]["fch1"] + c * looks[first]["foff"], "score": float(score[b])})
    return out
