"""BLISS's 8-bit counts of flagged samples along a drift line, counted again
(docs/method-bliss.md). Run in BLISS's environment (WSL).

    python tools/bliss/flag_counts.py synthetic OUT.json
    python tools/bliss/flag_counts.py looks OUT.json CUTS all|true F0.h5 ... F5.h5

Its drift integration counts the samples of a line its sigma clip flagged in
an unsigned 8-bit integer (drift_integration_cuda.cu), which wraps at 256. Its
hit filter drops a hit whose count is under 10% of the line's samples. A line
over w channels has 16 w samples here, so a count can pass 255 from w = 16.

`recount` counts the same samples of BLISS's own mask again, in whole numbers:
the line as compute_drifts and the kernel lay it out (the slope in 32-bit
floats, offsets rounded half away from zero, the box on the side the line
drifts to, samples off the band left out). On the GPU every hit's count must be
BLISS's modulo 256 (with FLAG_COUNTS_WHOLE=1, for a module with the counter
widened, equal), and the filter applied again here to BLISS's own count must
keep what BLISS's filter keeps; a run where either fails is refused.

**synthetic**: noise, and lines of known width with a known number of their
samples lit well over the clip, around 255 and 256. On the GPU, and on the CPU
backend (whose kernel counts another flag under the same name). The lit
samples, the flagged ones, BLISS's count, and whether its filter kept the hit.

**looks**: six looks of a block as bliss_curves.py takes them, through its
pipeline and at each cut. Each look's hits before the filter, and for each
whether the module's filter keeps it and whether it would with the whole count;
and BLISS's events from each set.
"""
import contextlib
import itertools
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bliss_curves  # noqa: E402

bliss = bliss_curves.bliss
WHOLE = os.environ.get("FLAG_COUNTS_WHOLE") == "1"
MIN_SHARE = np.float32(0.1)          # filter_options.minimum_percent_sigmaclip, a float
SIGMA_CLIP = 1 << 5                  # flag_values::sigma_clip
EPS = 1e-6                           # filter_hits.cpp


def _away(x):
    """Rounded half away from zero, as std::round and lroundf."""
    return np.sign(x) * np.floor(np.abs(x) + 0.5)


def line(drift_hz_s, foff_mhz, tsamp, n_t):
    """(channel offset of each spectrum, box width, its side) of BLISS's line
    at this drift."""
    span = int(_away(drift_hz_s * ((n_t - 1) * tsamp) / (foff_mhz * 1e6)))
    m = np.float32(span) / np.float32(n_t - 1)
    offsets = _away(m * np.arange(n_t, dtype=np.float32)).astype(int)
    return offsets, max(1, int(_away(abs(m)))), (1 if m >= 0 else -1)


def recount(mask, hit, foff_mhz, tsamp):
    """(flagged, all in the band, nominal) samples of a hit's line on `mask`
    (spectra, channels; nonzero where the sigma clip flagged)."""
    n_t, n_f = mask.shape
    offsets, w, side = line(hit["drift_hz_s"], foff_mhz, tsamp, n_t)
    ch = hit["channel"] + offsets[:, None] + side * np.arange(w)[None, :]
    inside = (ch >= 0) & (ch < n_f)
    rows = np.broadcast_to(np.arange(n_t)[:, None], ch.shape)
    return int(np.count_nonzero(mask[rows[inside], ch[inside]])), int(inside.sum()), n_t * w


def keeps(hit, count):
    """filter_hits's defaults: not zero drift, and at least 10% flagged. (Its
    product is a double: fabs of a whole number, times a float.)"""
    return bool(abs(hit["drift_hz_s"]) >= EPS and not (count < hit["samples"] * float(MIN_SHARE)))


def _mask(p):
    cc = p.read_coarse_channel(0)
    cc.set_device("cpu")
    m = np.from_dlpack(cc.mask)
    return (m.reshape(m.shape[0], -1) & SIGMA_CLIP) != 0


def _hits(p, cut):
    """(hits before BLISS's filter, the keys of those its filter keeps): the
    filter run on the same hits, so the search runs once."""
    o = bliss.estimators.noise_power_estimate_options()
    o.masked_estimate, o.estimator_method = True, bliss.estimators.noise_power_estimator.stddev
    p = bliss.estimators.estimate_noise_power(p, o)
    io = bliss.integrate_drifts_options()
    io.desmear, io.low_rate_Hz_per_sec, io.high_rate_Hz_per_sec = True, -bliss_curves.MAX_DRIFT, bliss_curves.MAX_DRIFT
    p = bliss.drift_search.integrate_drifts(p, io)
    ho = bliss.drift_search.hit_search_options()
    ho.snr_threshold, ho.neighbor_l1_dist = float(cut), 7
    found = list(bliss.drift_search.hit_search(p, ho).hits())
    kept = bliss.drift_search.filter_hits(found, bliss.drift_search.filter_options())
    return found, {(h.start_freq_index, h.rate_index) for h in kept}


def checked(path, sc, p, cut, gpu=True, mask=None):
    """One look's hits, each with BLISS's count and the whole count, and what
    each keeps; refused as the docstring says."""
    found, kept = _hits(p, cut)
    mask = _mask(p) if mask is None else mask
    foff, tsamp = float(sc.foff), float(sc.tsamp)
    out = []
    for h in found:
        r = {"channel": int(h.start_freq_index), "rate": int(h.rate_index), "freq_mhz": float(h.start_freq_MHz),
             "drift_hz_s": float(h.drift_rate_Hz_per_sec), "snr": float(h.snr),
             "bandwidth_hz": float(h.bandwidth), "binwidth": int(h.binwidth)}
        r["raw"] = {k: getattr(h, k) for k in bliss_curves.FIELDS}
        r["flagged"], r["inside"], r["samples"] = recount(mask, r, foff, tsamp)
        r["counted"] = int(h.rfi_counts[bliss.flaggers.flag_values.sigma_clip])
        r["kept"] = (h.start_freq_index, h.rate_index) in kept
        r["kept_whole"] = keeps(r, r["flagged"])
        if keeps(r, r["counted"]) != r["kept"]:
            raise SystemExit(f"{path}: the filter is not repeated for {r}")
        if gpu and (r["flagged"] if WHOLE else r["flagged"] % 256) != r["counted"]:
            raise SystemExit(f"{path}: BLISS counted {r['counted']}, its mask has {r['flagged']} for {r}")
        out.append(r)
    out.sort(key=lambda r: (r["channel"], r["rate"]))
    return out


# --- synthetic --------------------------------------------------------------

FCH1, FOFF, TSAMP, N_T = 1426.0, -2.7939677238464355e-06, 18.253611008, 16
# (box width, samples lit); None: every sample
CASES = [(15, None), (16, 254), (16, 255), (16, None), (17, 255), (17, 256), (17, None), (18, 255), (18, 256),
         (18, 284), (18, 285), (18, None), (20, 255), (20, 256), (20, 287), (20, 288), (20, None), (24, 255),
         (24, 256), (24, 294), (24, 295), (24, None), (26, 255), (26, 256), (26, 297), (26, 298), (26, None)]


def synthetic_slice(path, seed=5, height=20.0):
    """Noise of mean 100 and spread 1 held under the clip, and one line a
    case in each direction of drift, its lit samples `height` over the mean:
    the samples lit are exactly the samples flagged."""
    rng = np.random.default_rng(seed)
    x = np.clip(rng.normal(100.0, 1.0, (N_T, bliss_curves.PER_COARSE)), 97.5, 102.5).astype(np.float32)
    cases, at = [], 20000
    for w, lit in CASES:
        for sign in (1, -1):
            drift = sign * w * FOFF * 1e6 / TSAMP             # w channels a spectrum
            offsets, width, side = line(drift, FOFF, TSAMP, N_T)
            assert width == w, (w, width)
            ch = at + offsets[:, None] + side * np.arange(w)[None, :]
            rows = np.broadcast_to(np.arange(N_T)[:, None], ch.shape)
            n = ch.size if lit is None else lit
            order = rng.permutation(ch.size)[:n]
            x[rows.ravel()[order], ch.ravel()[order]] = 100.0 + height
            cases.append({"channel": at, "drift_hz_s": drift, "width": w, "samples": int(ch.size), "lit": int(n)})
            at += 18000
    assert at < x.shape[1]
    with h5py.File(path, "w") as f:
        d = f.create_dataset("data", data=x[:, None, :])
        for k, v in dict(fch1=FCH1, foff=FOFF, tsamp=TSAMP, tstart=57884.0, nchans=x.shape[1], nifs=1, nbits=32,
                         source_name="synthetic", telescope_id=6, machine_id=20, data_type=1, az_start=0.0,
                         za_start=0.0, src_raj=0.0, src_dej=0.0, barycentric=0, pulsarcentric=0,
                         nfpc=x.shape[1], rawdatafile="none").items():
            d.attrs[k] = v
        d.attrs["DIMENSION_LABELS"] = np.array([b"time", b"feed_id", b"frequency"], dtype=object)
        f.attrs["CLASS"], f.attrs["VERSION"] = "FILTERBANK", "1.0"
    return cases


def synthetic(out):
    res = {"provenance": bliss_curves.provenance(), "height": 20.0, "spectra": N_T}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "s.h5"
        cases = synthetic_slice(path)
        for device in (bliss_curves.DEVICE, "cpu"):
            sc = bliss.scan(str(path), bliss_curves.PER_COARSE)
            sc.set_device(device)
            p = bliss.flaggers.flag_sigmaclip(sc, 5, 3, 4)
            found = checked(path, sc, p, 10.0, gpu=device != "cpu")
            rows = []
            for c in cases:
                near = [h for h in found if abs(h["channel"] - c["channel"]) <= 60]
                best = max(near, key=lambda h: h["snr"]) if near else None
                rows.append(dict(c, hits_near=len(near),
                                 hit=None if best is None else
                                 {k: best[k] for k in ("channel", "drift_hz_s", "snr", "samples", "flagged", "counted",
                                                       "kept", "kept_whole")}))
            res[device] = {"hits": len(found), "kept": sum(h["kept"] for h in found),
                           "kept_whole": sum(h["kept_whole"] for h in found), "cases": rows}
    res["provenance"]["tool_sha"]["flag_counts.py"] = bliss_curves._sha(__file__)
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")


def looks(out, cuts, which, files):
    """Each look's hits at each cut, and BLISS's event stage (the port, the
    hits by channel then drift) on those kept and on those the whole counts
    keep: every choice of ON looks ("all") or the true one ("true")."""
    started = time.monotonic()
    cuts = sorted(float(c) for c in cuts.split(","))
    choices = list(itertools.combinations(range(6), 3)) if which == "all" else [(0, 2, 4)]
    res = {"cuts": cuts, "hits": {str(c): [] for c in cuts}, "events": []}
    ready = {v: {c: [] for c in cuts} for v in ("kept", "kept_whole")}
    with tempfile.TemporaryDirectory() as tmp:
        for j, f in enumerate(files):
            path, _ = bliss_curves.padded(Path(f), Path(tmp) / f"{j}.h5")
            with h5py.File(path) as g:
                n_t = int(g["data"].shape[0])
            sc, p = bliss_curves._flagged(path)
            mask = _mask(p)                                    # the flags do not depend on the cut
            for c in cuts:
                sc, p = bliss_curves._flagged(path)
                hits = checked(path, sc, p, c, mask=mask)
                res["hits"][str(c)].append([dict({k: v for k, v in h.items() if k != "raw"}, look=j) for h in hits])
                for v in ready:
                    ready[v][c].append((float(sc.tstart), float(sc.tsamp) * n_t,
                                        [dict(h["raw"]) for h in hits if h[v]], None))
            path.unlink()
    res["search_s"] = round(time.monotonic() - started, 1)
    for v in ready:
        for ons in choices:
            for c in cuts:
                res["events"].append({"which": v, "as_on": list(ons), "cut": c,
                                      "rows": bliss_curves._rows(bliss_curves._events(ready[v], c, ons))})
    res["provenance"] = bliss_curves.provenance()
    res["provenance"]["tool_sha"]["flag_counts.py"] = bliss_curves._sha(__file__)
    res["block_s"] = round(time.monotonic() - started, 1)
    Path(out).write_text(json.dumps(res), encoding="utf-8")


def main():
    a = sys.argv[1:]
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(null):
        if a[0] == "synthetic":
            return synthetic(a[1])
        return looks(a[1], a[2], a[3], a[4:])


if __name__ == "__main__":
    main()
