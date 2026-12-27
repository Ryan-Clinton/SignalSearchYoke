"""SignalSearchYoke's second adapter for the research engine: R4, the one-beam rule for Parkes' 13 beams
(docs/research/r4-domain-plan.md, docs/multibeam.md). It runs inside the engine's sandboxed worker.

- A block is one scan's 3.5 MHz block in all 13 beams (data/multibeam_blocks/CLASS/NAME, by tools/r4_fetch.py):
  beam01-13.npy (float32, time x channel) and block.json.
- The arrays a planting may change are the 13 beams' spectra, beam 1 first.
- The arrangements are four transforms applied to all 13 beams together: as recorded, reversed in time, mirrored in
  frequency, both. Each block's true arrangement is one of the four, drawn from its name (`hidden`) and never shown.
  The control keys are relative to it ("time", "frequency", "both"), so a key means the same in every block and the
  three controls are always the other three. A view keeps the block's own frequency and time labels whatever the
  arrangement, and all four reach a detector alike (writable copies: see view()).
- The view is a dict: "beams" {1..13: spectra}, "fch1" and "foff" (MHz), "tsamp" (s), "tstart" (MJD), and the
  receiver's layout ("receiver": {beam: (arcminutes from the centre, degrees)}) and noise ("noise_jy").
- A planted signal is an item {"beam", "lo", "hi"} (MHz); a detection lies on it when it names the same beam and its
  frequency is in the band, widened by HIT_CHANNELS either way.
- The baseline is the current rule (multibeam_rule.py, as tools/multibeam.py runs it): each beam searched, its
  hits' verdicts, and the passes in one beam that are not in the other beams added and are tied to no family, scored
  by their SNR. Every beam is searched in every run.

Nothing here reads anything but block.json and the 13 beam files.
"""
import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multibeam_rule as rule  # noqa: E402
import onoff  # noqa: E402
import searching  # noqa: E402

try:                                             # the compiled search, the same hits sooner (tests/test_quick_search.py)
    import quick_search  # noqa: E402
except ImportError:
    quick_search = None
else:
    # Switched on and compiled here, at the adapter's import: the worker forks the judge (which runs detectors) right
    # after, and loads a block only later, so a switch in load() would leave detectors on the plain search.
    quick_search.switch_on()
    for _dtype in (np.float64, np.float32):      # the blocks are float32; a planting may hand back float64
        searching.search((1.0 + np.random.default_rng(0).random((19, 4096))).astype(_dtype), 3.338e-6, 15.0, 1400.0,
                         sk=False)
    # numba loads these from its disk cache (cache=True) without importing its compiler, and the worker hides the
    # files once loaded: any later signature would then compile with none of the compiler's modules there
    # (numba.core.runtime.context, the R4 seeds on 27 December 2026). One fresh compile now brings them in.
    # Then the disk cache is turned off for them: a signature first met after the hiding (one the warm-up does not
    # give) is compiled in memory, where saving it would write to a read-only /mnt/c (the seeds' second run).
    from numba.core.caching import NullCache
    for _fn in (quick_search.resum, quick_search.run_of):
        _fn._cache = NullCache()                 # first, so the fresh compile writes nothing either
        _fn.recompile()

IMPORTS = ("numba", "quick_search") if quick_search is not None else ()
BEAMS = tuple(rule.BEAMS)
MAX_TRUTH = 50
MAX_BAND_MHZ = 0.01                     # a planted signal's band is at most 10 kHz: a drifting track over 300 s
HIT_CHANNELS = 20                       # as multibeam.py credits a planted signal
TRANSFORMS = ((False, False), (True, False), (False, True), (True, True))     # (reversed in time, mirrored in frequency)
KEYS = {"time": (True, False), "frequency": (False, True), "both": (True, True)}


def hidden(name):
    """The block's true arrangement, (reversed, mirrored), from its name alone."""
    return TRANSFORMS[int(hashlib.sha256(f"r4-arrangement:{name}".encode()).hexdigest(), 16) % 4]


def load(block):
    with open(os.path.join(block, "block.json"), encoding="utf-8") as f:
        rec = json.load(f)
    beams = []
    for b in BEAMS:
        a = np.load(os.path.join(block, f"beam{b:02d}.npy"))
        a.setflags(write=False)
        beams.append(a)
    return {"rec": rec, "beams": beams, "hidden": hidden(rec["name"])}


def arrays(state):
    return list(state["beams"])


def controls(state):
    return list(KEYS)


def _turn(a, how):
    t, f = how
    return a[::-1 if t else 1, ::-1 if f else 1]


def _arrangement(state, key):
    t0, f0 = state["hidden"]
    t, f = (False, False) if key is None else KEYS[key]
    return (t0 != t, f0 != f)


def _labels(state):
    r = state["rec"]
    return {"fch1": r["fch1_mhz"], "foff": r["foff_mhz"], "tsamp": r["tsamp_s"], "tstart": r["tstart_mjd"]}


def view(state, arrays_, key):
    """The 13 beams in the arrangement `key` (None: the true one), as views of `arrays_` (so a planting writes
    through to its copies), with the block's own labels."""
    how = _arrangement(state, key)

    def one(a):
        t = _turn(a, how)
        # A turned view is not contiguous, so pickling sends it as a fresh, writable copy; an unturned view of the
        # read-only plain arrays would arrive read-only. It is copied here instead, so all four arrive alike (common,
        # 23 Dec 2026: the held-out scans are always as recorded, so a rule must not be able to tell "unturned").
        # Pickling copies the turned ones anyway, so this costs no more than they do. A planting's copies are writable
        # and are kept as views, so its changes write through.
        return np.array(t) if how == (False, False) and not a.flags.writeable else t
    return {"beams": {b: one(arrays_[i]) for i, b in enumerate(BEAMS)}, **_labels(state),
            "receiver": dict(rule.RECEIVER), "noise_jy": dict(rule.PARKES_JY)}


def planted(obj):
    """The beams in the order and orientation of arrays(). The view's arrays are turned views of the planting's
    copies, so the copies themselves are read back through each view's base. A planting must change the beams in
    place: one that put a new array in a beam's place is refused."""
    out = []
    for b in BEAMS:
        a = obj["beams"][b]
        if not isinstance(a, np.ndarray) or a.base is None or a.base.shape != a.shape:
            raise ValueError(f"beam {b}'s array was replaced: change view['beams'][b] in place")
        out.append(np.asarray(a.base))
    return out


def _number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float("inf") else None


def truth(value):
    why = (f"plant must return a list of 1-{MAX_TRUTH} items, each {{\"beam\": 1-13, \"frequency_mhz\": f}} or "
           f"{{\"beam\": 1-13, \"band\": [lo, hi]}} (MHz, at most {MAX_BAND_MHZ * 1e3:g} kHz)")
    if not isinstance(value, list) or not value or len(value) > MAX_TRUTH:
        return why
    out = []
    for t in value:
        if not isinstance(t, dict):
            return why
        beam = _number(t.get("beam"))
        if beam is None or int(beam) != beam or int(beam) not in BEAMS:
            return why
        band = t.get("band")
        if isinstance(band, (list, tuple)) and len(band) == 2:
            lo, hi = _number(band[0]), _number(band[1])
        else:
            lo = hi = _number(t.get("frequency_mhz"))
        if lo is None or hi is None:
            return why
        lo, hi = min(lo, hi), max(lo, hi)
        if hi - lo > MAX_BAND_MHZ:
            return why
        out.append({"beam": float(beam), "lo": lo, "hi": hi})
    return out


def verify(state, plain, planted_, items):
    """Nine tenths of what a planting changed, summed over every beam, lies in its items' bands (leakage into the
    other beams included); a planting that changes nothing passes."""
    foff, fch1 = state["rec"]["foff_mhz"], state["rec"]["fch1_mhz"]
    width = abs(foff)
    total = inside = 0.0
    for i, b in enumerate(BEAMS):
        a, p = np.asarray(plain[i]), np.asarray(planted_[i])
        if a.shape != p.shape:
            continue
        diff = np.abs(p.astype(np.float64) - a).sum(axis=0)
        if not diff.any():
            continue
        how = state["hidden"]
        freq = fch1 + foff * (np.arange(len(diff))[::-1] if how[1] else np.arange(len(diff)))   # labels as the view shows them
        near = np.zeros(len(diff), bool)
        for it in items:
            near |= (freq >= it["lo"] - HIT_CHANNELS * width) & (freq <= it["hi"] + HIT_CHANNELS * width)
        total += diff.sum()
        inside += diff[near].sum()
    if total == 0 or inside / total >= 0.9:
        return None
    return f"only {inside / total:.0%} of the change lies in the bands it named"


def hit(item, d):
    f, b = d.get("frequency_mhz"), d.get("beam")
    if f is None or b is None or int(b) != int(item["beam"]):
        return False
    slack = HIT_CHANNELS * 3.338e-6
    return item["lo"] - slack <= f <= item["hi"] + slack


def _searched(state, beams):
    """{beam: onoff.Look} of the view's beams, each searched as tools/multibeam.py does, and whether every beam was
    searched to the end. Nothing is kept between calls: a planting changes all 13 beams (its leakage), and a beam's
    flattened spectra are about 160 MB."""
    lab = _labels(state)
    out, whole = {}, True
    for b in BEAMS:
        details = {}
        got = searching.search(np.asarray(beams[b], dtype=np.float64), lab["foff"], lab["tsamp"], lab["fch1"],
                               sk=False, details=details)
        out[b] = onoff.Look(got, lab["tstart"], lab["fch1"], lab["foff"], lab["tsamp"], details["flat"], 0)
        whole &= bool(details["complete"])
    return out, whole


def baseline(state, arrays_, key, changed):
    """The current rule's passes in the view: in one beam, not in the other beams added, tied to no family of the same
    beam's passes, scored by SNR. A block where a beam reached the search's limit gives none (it is inconclusive)."""
    v = view(state, arrays_, key)
    looks, whole = _searched(state, v["beams"])
    if not whole:
        return []
    n_t = next(iter(v["beams"].values())).shape[0]
    width, span = abs(v["foff"]) * 1e6, v["tsamp"] * (n_t - 1)
    _, _, alone = rule.passes(looks, width, span)
    return [{"beam": float(x["beam"]), "frequency_mhz": float(x["frequency_mhz"]), "drift_hz_s": float(x["drift_hz_s"]),
             "drifts": float(bool(x["drifts"])), "score": float(x["snr"])}
            for x in sorted(alone, key=lambda x: -x["snr"])
            if x["in_other_beams_added"] is False and not x["family"]][:1000]
