"""BLISS with the three fixes of tools/bliss/bliss_*.patch, on flag_counts.py's
synthetic lines and on the same lines made strong (docs/method-bliss.md). Run in BLISS's environment,
BLISS_PYTHON_DIR the patched build's module:

    python tools/bliss/flag_patch_check.py OUT.json

Refused (exit status 1, nothing written) unless the module is a build of
BLISS 2b98afe with exactly those patches and no other change, made after its
sources were last changed. Then on the GPU and the CPU, on SLICES: the
lines as flag_counts.py makes them, flagged as the comparison flags them; and
the same lines 1,000 over the mean, strong enough to be flagged for high
kurtosis, with the low kurtosis threshold at 0 (at 0.25 the low and high
flags together cover the whole mask, and BLISS's noise estimate refuses it):

- every hit's count of each flag (low and high kurtosis, sigma clip) must be
  the whole count of its line on the mask, counted again here;
- filter_hits under each of FILTERS must keep exactly the hits that the same
  rule keeps on the whole counts. FILTERS hold minimums and a maximum under
  and over 255 samples: the 26-channel lines have 416 samples, so a minimum of
  80% asks for 333.

Fails (exit status 1, the result written) if anything differs, or if no hit,
on either backend, has a count over 255 for a flag that a filter tests (the
recount is in hit_search, the same for every backend).
"""
import contextlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flag_counts  # noqa: E402

bliss_curves, bliss = flag_counts.bliss_curves, flag_counts.bliss
PINNED = "2b98afe"
PATCHES = sorted(HERE.glob("bliss_*.patch"))
FLAGS = ("low_spectral_kurtosis", "high_spectral_kurtosis", "sigma_clip")
# (name, filter_options fields): each run on the same hits
FILTERS = (
    ("defaults", {}),
    ("sigma clip at least 80%", {"minimum_percent_sigmaclip": 0.8}),
    ("high kurtosis at least 10%", {"filter_sigmaclip": False, "filter_high_sk": True}),
    ("high kurtosis at least 80%", {"filter_sigmaclip": False, "filter_high_sk": True, "minimum_percent_high_sk": 0.8}),
    ("low kurtosis at most 10%", {"filter_sigmaclip": False, "filter_low_sk": True}),
    ("low kurtosis at most 80%", {"filter_sigmaclip": False, "filter_low_sk": True, "maximum_percent_low_sk": 0.8}),
    ("all three, 50%", {"minimum_percent_sigmaclip": 0.5, "filter_high_sk": True, "minimum_percent_high_sk": 0.5,
                        "filter_low_sk": True, "maximum_percent_low_sk": 0.5}),
)
EPS = 1e-6
# (name, line height, kurtosis thresholds low and high)
SLICES = (("as compared", 20.0, 0.25, 50.0), ("strong lines", 1000.0, 0.0, 50.0))


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout


def module_problems():
    """Why the module is not 2b98afe with exactly the patches, built after them ([] if it is)."""
    module = Path(bliss.__file__).resolve()
    repo = next((q for q in module.parents if (q / ".git").exists()), None)
    if repo is None:
        return [f"{module} is not inside a checkout"]
    bad = []
    if not _git(repo, "rev-parse", "HEAD").startswith(PINNED):
        bad.append(f"{repo} is not at {PINNED}")
    named = set()
    for p in PATCHES:
        text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        files = [ln[6:] for ln in text.splitlines() if ln.startswith("+++ b/")]
        named |= set(files)
        if _git(repo, "diff", "--", *files) != text:
            bad.append(f"{p.name} is not the checkout's change to {files}")
    changed = set(_git(repo, "diff", "--name-only").split())
    if changed != named:
        bad.append(f"other changes: {sorted(changed - named)}, missing: {sorted(named - changed)}")
    newest = max(((repo / f).stat().st_mtime for f in changed if (repo / f).exists()), default=0)
    if module.stat().st_mtime < newest:
        bad.append(f"{module.name} is older than its changed sources")
    if not PATCHES:
        bad.append("no patches found")
    return bad


def _options(fields):
    o = bliss.drift_search.filter_options()
    for k, v in fields.items():
        setattr(o, k, v)
    return o


def keeps(h, counts, fields):
    """filter_hits.cpp's rule on whole counts (its products are doubles:
    fabs of a whole number, times a float)."""
    o = {"filter_zero_drift": True, "filter_sigmaclip": True, "minimum_percent_sigmaclip": 0.1,
         "filter_high_sk": False, "minimum_percent_high_sk": 0.1, "filter_low_sk": False,
         "maximum_percent_low_sk": 0.1, **fields}
    n = abs(h["integrated_channels"])
    share = {k: float(np.float32(o[k]))
             for k in ("minimum_percent_sigmaclip", "minimum_percent_high_sk", "maximum_percent_low_sk")}
    if o["filter_zero_drift"] and abs(h["drift_hz_s"]) < EPS:
        return False
    if o["filter_sigmaclip"] and counts["sigma_clip"] < n * share["minimum_percent_sigmaclip"]:
        return False
    if o["filter_high_sk"] and counts["high_spectral_kurtosis"] < n * share["minimum_percent_high_sk"]:
        return False
    if o["filter_low_sk"] and counts["low_spectral_kurtosis"] > n * share["maximum_percent_low_sk"]:
        return False
    return True


def one_device(path, device, cases, low, high):
    sc = bliss.scan(str(path), bliss_curves.PER_COARSE)
    sc.set_device(device)
    p = bliss.flaggers.flag_spectral_kurtosis(sc, low, high, 2)
    p = bliss.flaggers.flag_sigmaclip(p, 5, 3, 4)
    found, _ = flag_counts._hits(p, 10.0)
    cc = p.read_coarse_channel(0)
    cc.set_device("cpu")
    m = np.from_dlpack(cc.mask)
    m = m.reshape(m.shape[0], -1)
    fv = bliss.flaggers.flag_values
    foff, tsamp = float(sc.foff), float(sc.tsamp)
    hits, wrong_count = [], []
    for h in found:
        r = {"channel": int(h.start_freq_index), "rate": int(h.rate_index),
             "drift_hz_s": float(h.drift_rate_Hz_per_sec)}
        # integrated_channels (not bound in Python): the line's box times its spectra
        r["integrated_channels"] = flag_counts.recount(m != 0, r, foff, tsamp)[2]
        r["counted"] = {f: int(h.rfi_counts[getattr(fv, f)]) for f in FLAGS}
        r["whole"] = {f: flag_counts.recount((m & int(getattr(fv, f))) != 0, r, foff, tsamp)[0] for f in FLAGS}
        if r["counted"] != r["whole"]:
            wrong_count.append(r)
        hits.append(r)
    filters = {}
    for name, fields in FILTERS:
        kept = {(k.start_freq_index, k.rate_index) for k in bliss.drift_search.filter_hits(found, _options(fields))}
        want = {(r["channel"], r["rate"]) for r in hits if keeps(r, r["whole"], fields)}
        wrapped = {(r["channel"], r["rate"]) for r in hits
                   if keeps(r, {f: c % 256 for f, c in r["whole"].items()}, fields)}
        filters[name] = {"kept": len(kept), "kept_otherwise_than_by_the_whole_count": len(kept ^ want),
                         "kept_otherwise_if_wrapped": len(wrapped ^ want)}
    lines = [r for r in hits if any(r["channel"] == c["channel"] for c in cases)]
    return {"hits": len(hits), "lines_found": len(lines), "lines": len(cases),
            "over_255": {f: sum(r["whole"][f] > 255 for r in hits) for f in FLAGS},
            "counts_not_whole": len(wrong_count), "first_not_whole": wrong_count[:3], "filters": filters}


def main():
    bad = module_problems()
    if bad:
        print("refused: " + "; ".join(bad), file=sys.stderr)
        sys.exit(1)
    res = {"patches": [p.name for p in PATCHES]}
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(null), tempfile.TemporaryDirectory() as tmp:
        for name, height, low, high in SLICES:
            path = Path(tmp) / f"{height}.h5"
            cases = flag_counts.synthetic_slice(path, height=height)
            for device in (bliss_curves.DEVICE, "cpu"):
                res.setdefault(device, {})[name] = one_device(path, device, cases, low, high)
    res["provenance"] = bliss_curves.provenance()
    tested = {"sigma_clip", "high_spectral_kurtosis", "low_spectral_kurtosis"}
    failures = []
    for device in (bliss_curves.DEVICE, "cpu"):
        for name, d in res[device].items():
            where = f"{device}, {name}"
            if d["counts_not_whole"]:
                failures.append(f"{where}: {d['counts_not_whole']} hits' counts are not whole")
            failures += [f"{where}, {n}: {f['kept_otherwise_than_by_the_whole_count']} hits kept otherwise"
                         for n, f in d["filters"].items() if f["kept_otherwise_than_by_the_whole_count"]]
            if d["lines_found"] == 0:
                failures.append(f"{where}: no line found")
    failures += [f"no count over 255 for {f}" for f in sorted(tested)
                 if not any(d["over_255"][f] for dev in (bliss_curves.DEVICE, "cpu") for d in res[dev].values())]
    res["failures"] = failures
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1), encoding="utf-8")
    if failures:
        print("FAILED: " + "; ".join(failures), file=sys.stderr)
        sys.exit(1)
    print("passed")


if __name__ == "__main__":
    main()
