"""SignalSearchYoke's adapter for common's research engine (~/common/research; its worker.py's docstring says
what an adapter defines). It runs inside the engine's sandboxed worker and reproduces what
tools/explore_worker.py does for the local exploration engine:

- a block is one cached six-look ON/OFF block of one coarse channel (data/discovery/blocks/TARGET-NNN): the six
  looks' raw spectra (float32, the receiver's spike blanked as seti.blank_dc does), their headers and the
  production search's hits on them, kept in block.json;
- the arrays planting may change are the six looks' spectra, in file order;
- the controls are wrong choices of three ON looks shaped like a real search (control_choices: four of the
  seven where each ON look sits next to its OFF look, chosen on 12 December 2026 so that no two are each other
  with ON and OFF swapped, in two halves that calibrate and test by turns from block to block; explore.py spread
  its four over all 19), each arranged ON, OFF, ON, OFF, ON, OFF. Every arrangement, the true one too, is shown with the cadence's start times in
  order (chronological), as explore.py does, so nothing in a view says which arrangement is the true one;
- a planting that changes a channel in the search's blind ends is refused (verify);
- the view is the list of six look dicts the old engine gave a hypothesis ("spectra", "fch1", "foff", "tsamp",
  "tstart", "position", "on"), so its seeds run unchanged;
- a planted signal is a band of at most 100 kHz (a single frequency is given 6 Hz either side), and a hit is a
  detection whose frequency lies in it;
- the baseline is the production search (searching.search) on every changed look and the production cadence
  test (onoff.judge) on the six, at each of the old engine's cuts (CUTS). Each candidate is scored by the
  highest cut at which the cadence test gives it, so the candidates with a score of c or more are the cadence
  test's own candidates at cut c (tools/research_equivalence.py checks that on real blocks).

Nothing here reads data/discovery/secret.json or a block's planting files: only block.json and look0-5.npy.
"""
import json
import os

import numpy as np

import onoff
import searching

IMPORTS = ()                # the domain's IMPORTS name what hypotheses may use; this file imports its own
MAX_TRUTH = 50
MAX_BAND_MHZ = 0.1          # a planted signal's band is at most 100 kHz: wider says nothing about where it is
TOL_MHZ = 6e-6              # matched's frequency tolerance, for a signal given as one frequency
CUTS = (10.0, 9.0, 8.0, 7.0, 6.0)   # the old engine's cadence-test cuts, the production cut (10) first
N_CONTROLS = 4              # wrong choices of ON looks a block, as explore.CONTROLS


def search_shaped(ons):
    """A choice of ON looks shaped like a real search: arranged ON, OFF, ON, OFF, ON, OFF, each ON look sits next
    to its OFF look in time, as in the true cadence (0, 2, 4). A half-split such as (0, 1, 2) against (3, 4, 5)
    is not: it sets the session's first half against its second, which no search in the true cadence does, and
    a block that changes between its halves scores far over everything else there (HIP 17147 blocks 53, 54)."""
    offs = [j for j in range(6) if j not in ons]
    return all(abs(a - b) == 1 for a, b in zip(ons, offs))


# Two halves of two wrong arrangements each, all shaped like a real search (Ryan, 5 December 2026: the half-splits
# out), chosen on 12 December 2026 from how they are built, before any score under them
# (docs/research/research-engine-migration.md, "The control arrangements, corrected"). No two are each other with
# ON and OFF swapped; (1, 3, 5) is the true cadence's own swap; each half has one arrangement with neighbouring
# looks both ON and one with neighbouring looks both OFF. The arrangements chosen until then, (0, 2, 5), (0, 3, 4),
# (1, 2, 4) and (1, 3, 4), had the first and fourth each other's swap, and only the held-out pair put looks 3 and 4
# together in ON.
HALVES = (((0, 2, 5), (1, 2, 4)), ((0, 3, 4), (1, 3, 5)))


def control_choices(number=0):
    """N_CONTROLS wrong choices of ON looks for the block numbered `number`, in the order the engine uses: its even
    control runs set the threshold and its odd ones test it (CONTROL_SPLIT "arrangement"). In an even-numbered block
    the first half calibrates and the second is tested, in an odd-numbered one the other way round, so no
    arrangement only ever calibrates or only ever tests."""
    cal, held = HALVES if number % 2 == 0 else HALVES[::-1]
    return [x for pair in zip(cal, held) for x in pair]


def arranged(ons):
    """Look indices in cadence order for a choice of ON looks: ON, OFF, ON, OFF, ON, OFF (explore._arranged)."""
    offs = [j for j in range(6) if j not in ons]
    return [x for pair in zip(ons, offs) for x in pair]


def load(block):
    """The block's six looks (the receiver's spike blanked, as explore_worker does), their flattened spectra,
    headers, the production search's hits, and the cadence's start times in order."""
    with open(os.path.join(block, "block.json"), encoding="utf-8") as f:
        rec = json.load(f)
    heads = rec["headers"]
    raws, flats = [], []
    for j in range(6):
        a = np.load(os.path.join(block, f"look{j}.npy")).astype(np.float32)
        h = heads[j]
        n_f, first, per = a.shape[1], int(h.get("first_channel") or 0), int(h.get("coarse_channel") or 0)
        centre = per // 2 - first if per else -1
        if 0 < centre < n_f - 1:
            a[:, centre] = (a[:, centre - 1] + a[:, centre + 1]) / 2
        a.setflags(write=False)
        raws.append(a)
        fl = searching.flatten(a.astype(np.float64)).astype(np.float32)
        fl.setflags(write=False)
        flats.append(fl)
    return {"heads": heads, "raws": raws, "flats": flats, "hits": rec["hits"],
            "tstarts": sorted(float(h["tstart"]) for h in heads), "number": block_number(block)}


def block_number(block):
    """The NNN of a block folder TARGET-NNN."""
    return int(os.path.basename(os.path.normpath(str(block))).rsplit("-", 1)[1])


def arrays(state):
    return list(state["raws"])


def controls(state):
    return [arranged(c) for c in control_choices((state or {}).get("number", 0))]


def _order(key):
    return list(range(6)) if key is None else [int(j) for j in key]


def view(state, arrays_, key):
    """The six looks as the old engine gave them, look order[pos] at position pos, with the pos-th start time."""
    heads = state["heads"]
    return [{"spectra": arrays_[j], "fch1": heads[j]["fch1"], "foff": heads[j]["foff"], "tsamp": heads[j]["tsamp"],
             "tstart": t, "position": pos, "on": pos % 2 == 0}
            for pos, (j, t) in enumerate(zip(_order(key), state["tstarts"]))]


def planted(obj):
    return [np.asarray(lk["spectra"], dtype=np.float32) for lk in obj]


def _number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float("inf") else None


def truth(value):
    """Each planted signal as a band {"lo", "hi"} in MHz, widened by TOL_MHZ (explore_worker's bands())."""
    why = (f"plant must return a list of 1-{MAX_TRUTH} items, each a frequency_mhz or a band of at most "
           f"{MAX_BAND_MHZ * 1e3:g} kHz")
    if not isinstance(value, list) or not value or len(value) > MAX_TRUTH:
        return why
    out = []
    for t in value:
        if not isinstance(t, dict):
            return why
        band = t.get("band")
        if isinstance(band, (list, tuple)) and len(band) == 2:
            lo, hi = _number(band[0]), _number(band[1])
            if lo is None or hi is None:
                return why
            lo, hi = min(lo, hi), max(lo, hi)
        else:
            f = _number(t.get("frequency_mhz"))
            if f is None:
                return why
            lo, hi = f, f
        if hi - lo > MAX_BAND_MHZ:
            return why
        out.append({"lo": lo - TOL_MHZ, "hi": hi + TOL_MHZ})
    return out


def blind_ends(head, n_t):
    """Channels at each end of a look's slice that the production search never looks at: searching.search blanks
    its best scores there (most + wmax + WINDOW_CHANNELS), since a line starting there runs off the slice."""
    p = searching.Plane(np.zeros((n_t, 8), np.float32), head["tsamp"], head["foff"])
    return p.most + p.wmax + searching.WINDOW_CHANNELS


def verify(state, plain, planted, items):
    """A planting is refused if it changes any channel the production search never looks at (the slice's blind
    ends). A signal there is missed by any search, so the detector beating the pipeline on it measures where the
    search does not look, not what it cannot see. The rule is about place, not kind: a signal of a shape the search
    was not built for (broad, fast drifting, pulsed) is planted anywhere else and counts. (The edge tone seed, 4
    December, measured this blind spot on purpose; common's lesson from SungrazerYoke, 5 December.)"""
    for j, (a, b) in enumerate(zip(plain, planted)):
        a, b = np.asarray(a), np.asarray(b)
        if a.shape != b.shape or a.ndim != 2:
            continue
        cols = np.flatnonzero((a != b).any(axis=0))
        if not cols.size:
            continue
        n_t, n_f = a.shape
        edge = blind_ends(state["heads"][j], n_t)
        if cols[0] < edge or cols[-1] >= n_f - edge:
            return (f"look {j} was changed within {edge} channels of an end of the slice (channels "
                    f"{int(cols[0])}-{int(cols[-1])} of {n_f}), where the production search never looks; plant "
                    "signals where it does look")
    return None


def hit(item, d):
    f = d.get("frequency_mhz")
    return f is not None and item["lo"] <= f <= item["hi"]


def judged(state, hits_by_look, flats_by_look, order, cut):
    """The cadence test's candidates at `cut`: look order[pos] at position pos with the pos-th start time, its
    hits under the cut made shadow hits (explore_worker's judged())."""
    heads = state["heads"]
    return [e for e in onoff.judge(
        [onoff.Look([dict(x, shadow=x["snr"] < cut) for x in hits_by_look[j]], t, heads[j]["fch1"], heads[j]["foff"],
                    heads[j]["tsamp"], flats_by_look[j], pos)
         for pos, (j, t) in enumerate(zip(order, state["tstarts"]))]) if e["label"] == "candidate"]


def pipeline_at_cuts(state, arrays_, key, changed):
    """The production search on each changed look (the others keep their cached hits) and the cadence test on the
    six in the given arrangement, at every cut: {cut: [candidate events]}."""
    hits, fl = list(state["hits"]), list(state["flats"])
    heads = state["heads"]
    for j in changed:
        details = {}
        hits[j] = searching.search(np.asarray(arrays_[j]).astype(np.float64), heads[j]["foff"], heads[j]["tsamp"],
                                   heads[j]["fch1"], details=details)
        fl[j] = details["flat"]
    order = _order(key)
    return {c: judged(state, hits, fl, order, c) for c in CUTS}


def scored(per_cut):
    """One entry a distinct candidate (its frequency and drift), scored by the highest cut at which the cadence test
    gives it, strongest first."""
    best = {}
    for c, events in per_cut.items():
        for e in events:
            k = (float(e["frequency_mhz"]), float(e["drift_hz_s"]))
            best[k] = max(best.get(k, -np.inf), float(c))
    return [{"frequency_mhz": f, "drift_hz_s": d, "score": s}
            for (f, d), s in sorted(best.items(), key=lambda x: (-x[1], x[0]))]


def baseline(state, arrays_, key, changed):
    """This project's search and cadence test, as the old engine ran them, as scored candidates."""
    return scored(pipeline_at_cuts(state, arrays_, key, changed))
