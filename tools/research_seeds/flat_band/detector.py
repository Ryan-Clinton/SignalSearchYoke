"""Excess power in a band: the ON looks' time-averaged spectrum over the OFF looks' (the instrument's band
shape divides out), its slow ripple taken out, then box means of 1024-8192 channels, as z against the
channel-to-channel scatter. Detections are the strongest boxes, not overlapping."""
import numpy as np

WIDTHS = (1024, 2048, 4096, 8192)
SMOOTH = 32768


def _baseline(r):
    n = len(r)
    starts = np.arange(0, n, SMOOTH)
    meds = np.array([np.median(r[a:a + SMOOTH]) for a in starts])
    return np.interp(np.arange(n), np.minimum(starts + SMOOTH / 2, n - 1), meds)


def detect(looks):
    cols = [lk["spectra"].astype(np.float64).mean(axis=0) for lk in looks]
    on = np.mean([cols[j] for j in range(6) if looks[j]["on"]], axis=0)
    off = np.mean([cols[j] for j in range(6) if not looks[j]["on"]], axis=0)
    r = np.nan_to_num(on / np.where(off > 0, off, np.nan) - 1.0)
    r = r - _baseline(r)
    sig = 1.4826 * np.median(np.abs(r - np.median(r))) or 1.0
    cs = np.concatenate([[0.0], np.cumsum(r)])
    n = len(r)
    best, wid = np.full(n, -np.inf), np.zeros(n, int)
    for w in WIDTHS:
        z = (cs[w:] - cs[:-w]) / w / (sig / np.sqrt(w))
        better = z > best[:len(z)]
        best[:len(z)][better] = z[better]
        wid[:len(z)][better] = w
    out, taken = [], np.zeros(n, bool)
    for i in np.argsort(best)[::-1]:
        if len(out) >= 20 or not np.isfinite(best[i]):
            break
        if taken[i]:
            continue
        w = int(wid[i])
        taken[max(0, i - w):i + w] = True
        c = i + w // 2
        out.append({"frequency_mhz": looks[0]["fch1"] + c * looks[0]["foff"], "score": float(best[i])})
    return out
