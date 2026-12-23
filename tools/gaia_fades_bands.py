"""The short fades in blue and red light: do Gaia's other two bands support the fade seen in G?

    python tools/gaia_fades_bands.py      data/analysis/gaia_overlap/fades/bands.json

Gaia measures G, blue (BP) and red (RP) with different detectors. `gaia_fades.py` asked only that blue and red be below their usual at a fade, which
noise does half the time. Here the fall in blue and red, each weighed by the star's own scatter in it, is given as a share of the fall in G over all
of the star's faint measurements. Under FAULT by 2 errors, it is likely an artefact of the photometry. FAULT was set after looking: no star with a period or an orbit
behind its fade is below it. From there to REAL it is inconclusive: dust, and two stars of different colours, make such shares too.

Gaia's own table `spurious_signal` is asked too: how far G follows faults known to go with the direction of the scan. It had no part in the line.
"""
import collections
import json

import numpy as np

from gaia_fades_alone import left
from gaia_fades_period import HERE
from gaia_ground import ask

REAL, FAULT = 0.7, 0.4
UNLIKE = 4, 0.25                  # errors, and share of the fall in G, by which blue and red must differ to be called unlike
FOLLOWS, SWINGS = 0.7, 7             # G follows the excess of blue and red light; G swings with the angle of the scan, in errors
SUPPORTED, ARTEFACT, UNSURE, ALONE = "supported by all bands", "likely artefact", "inconclusive", "one colour alone"
JOINT = "joint colour support"      # blue and red together, neither by itself (23 Dec 2026: before, this was "supported by all bands")


def share(g, others, depth, only=None):
    """(the fall in the other bands as a share of G's, its error, faint measurements, [(share, error) of blue, of red]). `only`: which measurements
    may count as faint (the fade's own, for the fade by itself); all, if not given."""
    g = g - np.median(g)
    faint, usual, falls = g > max(0.6 * depth, 0.03), np.abs(g) < max(0.02, 0.2 * depth), []
    if only is not None:
        faint &= only
    for x in others:
        normal, low = x[usual & np.isfinite(x)], x[faint & np.isfinite(x)]
        if len(normal) >= 10 and len(low):
            middle = np.median(normal)
            scatter = max(0.003, 1.4826 * np.median(np.abs(normal - middle)))
            falls.append((np.median(low) - middle, scatter * (1.25 if len(low) > 2 else 1) / np.sqrt(len(low))))
    if len(falls) < 2:                                             # one colour alone says too little
        return None
    fall, error = np.array(falls).T
    weight = error ** -2
    deep = np.median(g[faint])
    return float((fall * weight).sum() / weight.sum() / deep), float(weight.sum() ** -0.5 / deep), int(faint.sum()), [(float(a / deep), float(b / deep)) for a, b in zip(fall, error)]


def colours(each):
    """Whether blue and red fall alike. A fade of one colour alone, or deeper in one, is something to look at and no reason to set a star aside."""
    (blue, a), (red, b) = each
    seen = [x - 2 * e > 0 for x, e in each]
    if sum(seen) < 2:
        return "blue alone" if seen[0] else "red alone" if seen[1] else "neither seen"
    apart = blue - red
    return "alike" if abs(apart) < max(UNLIKE[0] * np.hypot(a, b), UNLIKE[1]) else "deeper in blue" if apart > 0 else "deeper in red"


def verdict(part, error, each):
    if sum(x - 2 * e > 0 for x, e in each) == 1 and part - 2 * error > 0 and part + 2 * error >= FAULT:
        return ALONE
    if part + 2 * error < FAULT:
        return ARTEFACT
    if part - 2 * error > 0 and part + error >= REAL:
        return SUPPORTED if all(x - 2 * e > 0 for x, e in each) else JOINT
    return UNSURE


def with_the_scan(stars):
    """The stars whose G goes with the scan by Gaia's own reckoning, kept in spurious.json."""
    path = HERE / "spurious.json"
    rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    left_to_ask = sorted(set(stars) - {str(r["source_id"]) for r in rows})
    for i in range(0, len(left_to_ask), 150):
        rows += ask("SELECT source_id, phot_g_corr_exf, phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal WHERE source_id IN (" + ",".join(left_to_ask[i:i + 150]) + ")")
    path.write_text(json.dumps(rows), encoding="utf-8")
    return {str(r["source_id"]) for r in rows if float(r["phot_g_corr_exf"] or 0) > FOLLOWS or float(r["phot_g_scanangle_sig24"] or 0) > SWINGS}


def main():
    import pyarrow.parquet as pq

    from gaia_curves import BAD_DAYS, sound
    periods, out = json.loads((HERE / "periods.json").read_text(encoding="utf-8")), {}
    for star, x in periods.items():
        d = pq.read_table(HERE / "curves" / f"{star}.parquet", columns=["g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error", "bp_mag", "rp_mag"])
        day, g, many, sure, blue, red = (d[c].to_numpy(zero_copy_only=False).astype(float) for c in d.column_names)
        k = np.isfinite(day + g + sure) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1]))
        k[k] = sound(g[k], many[k], sure[k])
        got = share(g[k], (blue[k], red[k]), x["fade"]["depth"])
        if not got:
            out[star] = {"verdict": UNSURE}
        else:
            out[star] = {"share": round(got[0], 2), "error": round(got[1], 2), "faint": got[2], "verdict": verdict(*got[:2], got[3]), "blue": [round(x, 2) for x in got[3][0]], "red": [round(x, 2) for x in got[3][1]], "colours": colours(got[3])}
        # the fade by itself (23 Dec 2026): a star's other faint measurements, an ordinary eclipse's, must not speak for an odd fade, or hide one
        when = np.asarray(x["fade"]["mjd"], float) - 55197.0          # MJD to Gaia's own days (BJD - 2455197.5), as g_obs_time is
        mine = np.array([np.any(np.abs(t - when) <= 0.5) for t in day[k]])
        own = share(g[k], (blue[k], red[k]), x["fade"]["depth"], mine) if mine.any() else None
        out[star]["this fade"] = ({"verdict": verdict(*own[:2], own[3]), "colours": colours(own[3]), "faint": own[2], "share": round(own[0], 2),
                                   "error": round(own[1], 2)} if own else {"verdict": UNSURE, "why": "too few of the fade's own measurements in blue and red"})
    scan = with_the_scan(periods)
    out = {s: {**v, "goes with the scan": s in scan} for s, v in out.items()}
    (HERE / "bands.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    rest = set(left())
    for name, some in (("explained", [v for s, v in out.items() if s not in rest]), ("not explained", [v for s, v in out.items() if s in rest])):
        print(f"{name}: {len(some)}, the other bands' usual share {np.median([v['share'] for v in some if 'share' in v]):.2f}; "
              + ", ".join(f"{w} {sum(v['verdict'] == w for v in some)} ({sum(v['verdict'] == w and v['goes with the scan'] for v in some)} go with the scan)" for w in (SUPPORTED, ARTEFACT, UNSURE, ALONE))
              + "; blue and red: " + ", ".join(f"{w} {n}" for w, n in collections.Counter(v.get('colours', 'not measured') for v in some if v["verdict"] == SUPPORTED).items()))


if __name__ == "__main__":
    main()
