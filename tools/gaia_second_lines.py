"""Are a second star's lines hidden in Gaia's spectra of a star with an unseen companion?

    python tools/gaia_second_lines.py SOURCE_ID PERIOD      data/analysis/gaia_overlap/everyone/second_lines.json

Each of Gaia's epoch RVS spectra of a faint star is too noisy to show a second set of lines, but together they can. The spectra are put on one
scale, moved to the seen star's own frame by its measured velocity at each passage, and averaged: that is the seen star. It is taken out of each
spectrum, and what is left is moved into the frame of a companion that swings opposite to it, RATIOS times as far, round the middle velocity of a
round orbit at PERIOD, and averaged again. A companion with lines like the seen star's, giving a share f of the light, leaves them there with a
strength near f / (1 - f) at its own ratio. The same is done with the leftovers given to the passages in shuffled order (SHUFFLES times), which
says how strong lines come out of noise alone; and a made-up companion (SHARE of the light, ratio TRIED) is put in to show it would be found.
A hot companion, with few lines in this range, or a dark one, leaves nothing: what this limits is a companion like the seen star, such as a close
pair of lesser stars.
"""
import json
import sys

import numpy as np

import gaia_velocity
from gaia_fades_period import HERE
from gaia_widths import GRID, spectra

STEP = (GRID[1] - GRID[0]) * 299792.458            # km/s a point
RATIOS = np.round(np.arange(0.3, 4.01, 0.05), 2)
SHUFFLES = 200
SHARE, TRIED = 0.15, 1.6
SEED = 20261221


def moved(flux, v):
    """The spectrum seen from a frame moving at v km/s, on the same grid."""
    return np.interp(GRID, GRID + v / 299792.458, flux, left=np.nan, right=np.nan)


def flat(flux, width=101):
    """Divided by a running median, so that every spectrum has its continuum at 1."""
    half = width // 2
    padded = np.pad(flux, half, mode="edge")
    level = np.array([np.nanmedian(padded[i:i + width]) for i in range(len(flux))])
    return flux / level


def mean(rows, weights):
    rows, w = np.array(rows), np.array(weights)[:, None] * np.isfinite(rows)
    return np.nansum(np.nan_to_num(rows) * w, 0) / np.where(w.sum(0) > 0, w.sum(0), np.nan)


def strength(left, v2, weights, lines):
    stack = mean([moved(r, -v) for r, v in zip(left, v2)], weights)
    k = np.isfinite(stack) & np.isfinite(lines)
    return float(np.sum(stack[k] * lines[k]) / np.sum(lines[k] ** 2))


def search(flux, weights, v1, middle, rng):
    seen = mean([moved(f, -v) for f, v in zip(flux, v1)], weights)
    lines = seen - 1
    left = [f - moved(seen, v) for f, v in zip(flux, v1)]
    found = {float(a): strength(left, middle - a * (v1 - middle), weights, lines) for a in RATIOS}
    noise = []
    for _ in range(SHUFFLES):
        order = rng.permutation(len(left))
        noise.append(max(strength([left[i] for i in order], middle - a * (v1 - middle), weights, lines) for a in RATIOS[::4]))
    return found, np.array(noise), lines


def main(star, period):
    rng = np.random.default_rng(SEED)
    gaia_velocity.WANTED = (*gaia_velocity.WANTED, "transit_id")
    got = gaia_velocity.passages(star)
    good = got["rv_validity_flag"].astype(bool)
    when = {int(t): (m, v, e) for t, m, v, e, g in zip(got["transit_id"], got["mjd"], got["radial_velocity"], got["radial_velocity_error"], good) if g}
    shown = spectra(star)
    both = sorted(set(when) & set(shown))
    mjd, v1, e = (np.array([when[t][i] for t in both]) for i in range(3))
    turn = 2 * np.pi * mjd / period
    a = np.stack([np.ones_like(mjd), np.cos(turn), np.sin(turn)], 1) / e[:, None]
    middle = float(np.linalg.lstsq(a, v1 / e, rcond=None)[0][0])
    flux = [flat(shown[t][0]) for t in both]
    noise_each = [np.nanmedian(shown[t][1] / np.abs(shown[t][0])) for t in both]
    weights = 1 / np.array(noise_each) ** 2
    found, noise, lines = search(flux, weights, v1, middle, rng)
    best = max(found, key=found.get)
    v2 = middle - TRIED * (v1 - middle)
    seen = mean([moved(f, -v) for f, v in zip(flux, v1)], weights)
    planted = [(1 - SHARE) * f + SHARE * moved(seen, w) for f, w in zip(flux, v2)]
    planted_found, _, _ = search(planted, weights, v1, middle, np.random.default_rng(SEED + 1))
    out = {"spectra": len(both), "km/s a point": round(STEP, 2), "middle velocity": round(middle, 1), "line depth of the seen star": round(float(-np.nanmin(lines)), 3),
           "strongest": {"ratio": best, "strength": round(found[best], 4)},
           "noise's strongest": {"median": round(float(np.median(noise)), 4), "99%": round(float(np.quantile(noise, 0.99)), 4)},
           "share it limits to (99%)": round(float(np.quantile(noise, 0.99) / (1 + np.quantile(noise, 0.99))), 3),
           "made up": {"share": SHARE, "ratio": TRIED, "expected": round(SHARE / (1 - SHARE), 3), "found at its ratio": round(planted_found[TRIED], 4),
                       "strongest ratio": max(planted_found, key=planted_found.get)},
           "by ratio": {str(k): round(v, 4) for k, v in found.items()}}
    path = HERE.parent / "everyone" / "second_lines.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    kept[str(star)] = out
    path.write_text(json.dumps(kept, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "by ratio"}, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]), float(sys.argv[2]))
