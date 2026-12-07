"""The comb as a measurement, not a check (docs/next-work.md, section 2, step 2): for a candidate, the largest evenly
spaced set of hits it belongs to in each of its block's six looks, against the same count with the look's other
hits moved at random (the chance rate). Nothing is read from the archive and no verdict, check or threshold is
changed: this measures, it decides nothing.

In each look:
- the hits are those of the look (superseded_run IS NULL) at the candidate's drift (within DRIFT_TOL) within
  WINDOW_MHZ of the candidate's frequency in that look;
- the anchor is the candidate's frequency in that look: its frequency moved along its drift to the look's start
  (the seed look's own frequency for the seed look), snapped to the look's own hit if one at its drift lies within
  SNAP_CHANNELS; the anchor always counts as a member, whether or not the look has a hit there;
- the others are the look's hits at its drift more than one channel from the anchor (hits at the anchor are the
  candidate's own, not neighbours);
- a set is the anchor and others at anchor + k x spacing for consecutive integers k (no missing step), each
  within TOL_CHANNELS (one channel) of its place; the spacing is re-estimated from the set's two farthest members
  as it grows, so a spacing that is not a whole number of channels is followed; spacings from MIN_SPACING_CHANNELS
  up to WINDOW_MHZ;
- the chance rate: the others moved uniformly at random within the window (rounded to whole channels from the
  anchor, as real hits lie), DRAWS draws from a fixed seed; the share of draws whose largest set holding the
  anchor is at least as large as the real one, and the median size under chance.

For the candidate as a whole the six looks are taken together: the largest set over the six looks, against the
largest over the six in each draw (so picking the best look is paid for in the share).

    python tools/comb_measure.py        data/analysis/comb_measure.json
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import yoke  # noqa: E402

OUT = yoke.DATA / "analysis" / "comb_measure.json"
WINDOW_MHZ = 0.5
DRIFT_TOL = 0.0306          # Hz/s, as tools/leftover_diagnosis.py
TOL_CHANNELS = 1.0
MIN_SPACING_CHANNELS = 3.0
SNAP_CHANNELS = 2.0
DRAWS = 200
SEED = 20261207
KNOWN = {"store": "controls", "session": "AGBT16B_999_61", "block": 42, "what": "HIP 194's block 42 (from 1,921.0 MHz)"}
STORES = {"control B": "controls", "control C": "controls_c"}


def _db(path):
    return sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)


def largest_set(others, min_spacing=MIN_SPACING_CHANNELS, max_spacing=None, tol=TOL_CHANNELS):
    """The largest evenly spaced set holding the anchor (at 0) among `others` (offsets from the anchor, in
    channels): members at k x spacing for consecutive integers k, each within `tol`. Returns (size, spacing in
    channels); (1, None) when no other hit is at a usable spacing. Every set of two or more holds a member at
    k = +1 or -1, so the spacings tried are the others' own distances from the anchor, all at once."""
    x = np.unique(np.asarray(others, dtype=float))
    if x.size == 0:
        return 1, None
    dist = np.abs(x)
    keep = dist >= min_spacing
    if max_spacing is not None:
        keep &= dist <= max_spacing
    first = x[keep]
    if first.size == 0:
        return 1, None

    def near(pred):
        i = np.clip(np.searchsorted(x, pred), 1, x.size - 1)
        lo, hi = x[i - 1], x[i]
        pick = np.where(np.abs(pred - lo) <= np.abs(hi - pred), lo, hi)
        return pick, np.abs(pick - pred) <= tol

    # the set grows from the anchor (k = 0) and its first member (k = 1, in the first member's direction)
    step = first.copy()            # the spacing, signed: its estimate from the farthest members found
    k_hi = np.ones(first.size)     # the farthest k found on the first member's side
    f_hi = first.copy()            # its offset
    k_lo = np.zeros(first.size)    # the farthest k on the other side (0: the anchor only)
    f_lo = np.zeros(first.size)
    alive = np.ones(first.size, dtype=bool)
    while alive.any():
        idx = np.flatnonzero(alive)
        pred = (k_hi[idx] + 1) * step[idx]
        got, ok = near(pred)
        alive[idx[~ok]] = False
        j = idx[ok]
        k_hi[j] += 1
        f_hi[j] = got[ok]
        step[j] = (f_hi[j] - f_lo[j]) / (k_hi[j] - k_lo[j])
    alive[:] = True
    while alive.any():
        idx = np.flatnonzero(alive)
        pred = (k_lo[idx] - 1) * step[idx]
        got, ok = near(pred)
        alive[idx[~ok]] = False
        j = idx[ok]
        k_lo[j] -= 1
        f_lo[j] = got[ok]
        step[j] = (f_hi[j] - f_lo[j]) / (k_hi[j] - k_lo[j])
    size = (k_hi - k_lo + 1).astype(int)
    best = int(np.argmax(size))
    return int(size[best]), float(abs(step[best]))


def chance(n_others, window, rng, draws=DRAWS, max_spacing=None):
    """The largest set holding the anchor with `n_others` hits placed uniformly at random within +-window channels
    (rounded to whole channels, never within one channel of the anchor), for each of `draws` draws."""
    out = np.empty(draws, dtype=int)
    for d in range(draws):
        x = np.round(rng.uniform(-window, window, size=n_others))
        x = x[np.abs(x) > TOL_CHANNELS]
        out[d] = largest_set(x, max_spacing=max_spacing)[0]
    return out


def _looks(db, session):
    rows = db.execute("SELECT cadence_position, tstart_mjd, foff_mhz FROM files WHERE session=? "
                      "AND cadence_position IS NOT NULL", (session,)).fetchall()
    return {int(p): (t, abs(f)) for p, t, f in rows}


def _hits(db, session, block, pos, lo, hi):
    return db.execute("SELECT h.f_start_mhz, h.drift_hz_s FROM hits h JOIN files f ON f.file_id = h.file_id "
                      "WHERE h.session=? AND h.block_idx=? AND f.cadence_position=? AND h.superseded_run IS NULL "
                      "AND h.f_start_mhz BETWEEN ? AND ?", (session, block, pos, lo, hi)).fetchall()


def seed_look(db, session, block, f_mhz, drift, looks):
    """The look whose hit at the candidate's drift is at its frequency (nearest), for events with no seed
    look recorded."""
    best = None
    for pos, (_, foff) in looks.items():
        for hf, hd in _hits(db, session, block, pos, f_mhz - 3 * foff, f_mhz + 3 * foff):
            if abs(hd - drift) <= DRIFT_TOL:
                d = abs(hf - f_mhz)
                if best is None or d < best[0]:
                    best = (d, pos)
    return None if best is None else best[1]


def measure(db, session, block, f_mhz, drift, seed_pos, rng, draws=DRAWS):
    looks = _looks(db, session)
    if seed_pos is None:
        seed_pos = seed_look(db, session, block, f_mhz, drift, looks)
    t0 = looks[seed_pos][0] if seed_pos is not None else None
    by_look, real, sims = {}, [], []
    for pos in sorted(looks):
        t, foff = looks[pos]
        moved = 0.0 if t0 is None else drift * (t - t0) * 86400.0 / 1e6
        anchor = f_mhz + moved
        hits = [hf for hf, hd in _hits(db, session, block, pos, anchor - WINDOW_MHZ, anchor + WINDOW_MHZ)
                if abs(hd - drift) <= DRIFT_TOL]
        off = (np.asarray(hits, dtype=float) - anchor) / foff
        own = off[np.abs(off) <= SNAP_CHANNELS]
        snapped = own.size > 0
        if snapped:
            off = off - own[np.argmin(np.abs(own))]
        others = off[np.abs(off) > TOL_CHANNELS]
        window = WINDOW_MHZ / foff
        size, spacing = largest_set(others, max_spacing=window)
        sim = chance(others.size, window, rng, draws, max_spacing=window)
        real.append(size)
        sims.append(sim)
        by_look[str(pos)] = {"hits_at_its_drift": len(hits), "own_hit": bool(snapped), "set_size": size,
                             "spacing_hz": None if spacing is None else round(spacing * foff * 1e6, 2),
                             "chance_share": round(float(np.mean(sim >= size)), 4),
                             "chance_median": float(np.median(sim))}
    best = int(np.argmax(real))
    over = np.max(np.vstack(sims), axis=0)
    return {"seed_look": seed_pos, "by_look": by_look, "set_size": real[best], "look": sorted(looks)[best],
            "spacing_hz": by_look[str(sorted(looks)[best])]["spacing_hz"],
            "chance_share": round(float(np.mean(over >= real[best])), 4), "chance_median": float(np.median(over))}


def known_case(rng, say=print):
    db = _db(yoke.DATA / KNOWN["store"] / "ssy.sqlite")
    try:
        rows = db.execute("SELECT event_id, f_start_mhz, drift_hz_s, snr, seed_position FROM events WHERE session=? "
                          "AND block_idx=? AND label='candidate' AND superseded_run IS NULL ORDER BY f_start_mhz",
                          (KNOWN["session"], KNOWN["block"])).fetchall()
        out = []
        for i, (eid, f, d, snr, seed) in enumerate(rows):
            m = measure(db, KNOWN["session"], KNOWN["block"], f, d, seed, rng)
            out.append({"event_id": eid, "frequency_mhz": f, "drift_hz_s": d, "snr": snr, **m})
            if (i + 1) % 20 == 0:
                say(f"  known case: {i + 1} of {len(rows)}")
    finally:
        db.close()
    return out


def _summary(rows):
    if not rows:
        return {}
    sizes = np.array([r["set_size"] for r in rows])
    shares = np.array([r["chance_share"] for r in rows])
    spac = [r["spacing_hz"] for r in rows if r["spacing_hz"] is not None]
    return {"candidates": len(rows), "set_size_median": float(np.median(sizes)), "set_size_max": int(sizes.max()),
            "chance_share_median": float(np.median(shares)),
            "chance_share_at_or_under_0.01": int(np.sum(shares <= 0.01)),
            "chance_share_at_or_under_0.05": int(np.sum(shares <= 0.05)),
            "spacing_hz_median": float(np.median(spac)) if spac else None}


def leftovers(rng, say=print):
    rec = json.loads((yoke.DATA / "analysis" / "leftover_diagnosis.json").read_text(encoding="utf-8"))
    out = []
    for c in rec["candidates"]:
        store = STORES.get(c["source"])
        path = yoke.DATA / store / "ssy.sqlite" if store else yoke.DATA / "ssy.sqlite"
        db = _db(path)
        try:
            m = measure(db, c["session"], c["block"], c["frequency_mhz"], c["drift_hz_s"],
                        c["event"].get("seed_position"), rng)
        finally:
            db.close()
        out.append({"source": c["source"], "session": c["session"], "block": c["block"],
                    "frequency_mhz": c["frequency_mhz"], "drift_hz_s": c["drift_hz_s"], "snr": c["snr"], **m})
    return out


def run(say=print):
    rng = np.random.default_rng(SEED)
    known = known_case(rng, say)
    left = leftovers(rng, say)
    rec = {"kind": "measured", "window_mhz": WINDOW_MHZ, "drift_tol_hz_s": DRIFT_TOL, "tol_channels": TOL_CHANNELS,
           "min_spacing_channels": MIN_SPACING_CHANNELS, "snap_channels": SNAP_CHANNELS, "draws": DRAWS,
           "seed": SEED,
           "known_case": {**KNOWN, "all": _summary(known),
                          "snr_30_and_over": _summary([r for r in known if r["snr"] >= 30]), "candidates": known},
           "leftovers": left}
    yoke.write(OUT, rec, indent=1, stamp=True)
    k = rec["known_case"]
    for name in ("all", "snr_30_and_over"):
        s = k[name]
        say(f"{KNOWN['what']}, {name}: {s['candidates']} candidates, set size median {s['set_size_median']} "
            f"(max {s['set_size_max']}), spacing median {s['spacing_hz_median']} Hz, chance share median "
            f"{s['chance_share_median']}, at or under 0.01: {s['chance_share_at_or_under_0.01']}, "
            f"0.05: {s['chance_share_at_or_under_0.05']}")
    for c in left:
        say(f"{c['source']}: {c['session']} block {c['block']} {c['frequency_mhz']:.6f} MHz {c['drift_hz_s']:+.4f}: "
            f"set {c['set_size']} in look {c['look']} at {c['spacing_hz']} Hz, chance share {c['chance_share']} "
            f"(median {c['chance_median']})")
    return rec


if __name__ == "__main__":
    run()
