"""The short fades in blue and red light: a real one falls in all three of Gaia's bands, and a fault in G alone.

    python tools/gaia_fades_bands.py      data/analysis/gaia_overlap/fades/bands.json

Gaia measures G, blue (BP) and red (RP) with different detectors. `gaia_fades.py` asked only that blue and red be below their usual at a fade, which
noise does half the time. Here the fall in blue and red, each weighed by the star's own scatter in it, is given as a share of the fall in G over all
of the star's faint measurements. Under FAULT by 2 errors, the fade is a fault in G. FAULT was set after looking: no star with a period or an orbit
behind its fade is below it. From there to REAL it can't be told: dust, and two stars of different colours, make such shares too.
"""
import json

import numpy as np

from gaia_fades_alone import left
from gaia_fades_period import HERE

REAL, FAULT = 0.7, 0.4
CCDS = 6


def share(g, others, depth):
    """(the fall in the other bands as a share of G's, its error, faint measurements)."""
    g = g - np.median(g)
    faint, usual, falls = g > max(0.6 * depth, 0.03), np.abs(g) < max(0.02, 0.2 * depth), []
    for x in others:
        normal, low = x[usual & np.isfinite(x)], x[faint & np.isfinite(x)]
        if len(normal) >= 10 and len(low):
            middle = np.median(normal)
            scatter = max(0.003, 1.4826 * np.median(np.abs(normal - middle)))
            falls.append((np.median(low) - middle, scatter * (1.25 if len(low) > 2 else 1) / np.sqrt(len(low))))
    if not falls:
        return None
    fall, error = np.array(falls).T
    weight = error ** -2
    deep = np.median(g[faint])
    return float((fall * weight).sum() / weight.sum() / deep), float(weight.sum() ** -0.5 / deep), int(faint.sum())


def verdict(part, error):
    return "a fault in G" if part + 2 * error < FAULT else "real" if part - 2 * error > 0 and part + error >= REAL else "can't tell"


def main():
    import pyarrow.parquet as pq
    periods, out = json.loads((HERE / "periods.json").read_text(encoding="utf-8")), {}
    for star, x in periods.items():
        d = pq.read_table(HERE / "curves" / f"{star}.parquet", columns=["g_mag", "g_n_obs", "bp_mag", "rp_mag"])
        g, many, blue, red = (d[c].to_numpy(zero_copy_only=False).astype(float) for c in d.column_names)
        k = np.isfinite(g) & (many >= CCDS)
        got = share(g[k], (blue[k], red[k]), x["fade"]["depth"])
        if got:
            out[star] = {"share": round(got[0], 2), "error": round(got[1], 2), "faint": got[2], "verdict": verdict(*got[:2])}
    (HERE / "bands.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    rest = set(left())
    for name, some in (("explained", [v for s, v in out.items() if s not in rest]), ("not explained", [v for s, v in out.items() if s in rest])):
        print(f"{name}: {len(some)}, the other bands' usual share {np.median([v['share'] for v in some]):.2f}; "
              + ", ".join(f"{w} {sum(v['verdict'] == w for v in some)}" for w in ("real", "a fault in G", "can't tell")))


if __name__ == "__main__":
    main()
