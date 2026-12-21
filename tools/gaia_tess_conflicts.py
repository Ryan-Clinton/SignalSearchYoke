"""The stars whose own eclipses in TESS leave Gaia's fade out ("conflicted" in confidence.json), looked at two more ways.

    python tools/gaia_tess_conflicts.py      data/analysis/gaia_overlap/fades/conflicts.json

1. Gaia's own eclipses. TESS's timetable is carried back hundreds of turns to Gaia's years, and its period, from a season or two, can be off by more
   than its stated error. Gaia's other measurements, the fade held out, are fitted with the eclipse's shape as TESS sees it, and give the period
   over Gaia's years. If every faint time of the fade then falls in an eclipse that TESS's shape makes about as deep as Gaia saw, the eclipse
   explains it, timed without the fade.
2. Gaia's orbit, fitted to the star's motion with no use of its light. Where TESS's period rests on the fade, the period may be another whole
   share of the time between TESS's eclipses. If the orbit has such a period, TESS's eclipses at one of its two line-ups and the fade at the
   other, the fade is the second eclipse of an eccentric orbit: an explanation resting on the orbit, as weak as one by the orbit alone.
Neither: the fade is outside the pair's eclipses, timed by Gaia's own, and is not explained. TESS's light, the eclipses taken away, is searched
for other dips.
"""
import json

import numpy as np

from gaia_fades_period import HERE, gaia, tdb
from gaia_tess import sectored

BINS = 800                      # of a turn, for the eclipse's shape
SPAN = 3e-4                     # of the period, either side of TESS's, for Gaia's own timing
FLOOR = 0.01                    # mag, Gaia's error taken for each measurement
NEAR = 0.01                     # days: a Gaia measurement this close to a faint time is one of the fade's
LIKE = (0.3, 0.03)              # a fade point is as deep as the eclipse makes it within this share of it, or this many mag
SIGMAS = 2.0                    # the orbit's line-ups, against the eclipses
PERIOD_SIGMAS = 3.0


def shape(t, flat, middle, period):
    """(phase, depth) of the eclipse as TESS sees it, median of each bin, phase from -0.5 to 0.5."""
    phase = ((t - middle) / period + 0.5) % 1 - 0.5
    k = np.minimum(((phase + 0.5) * BINS).astype(int), BINS - 1)
    depth = np.array([np.median(flat[k == i]) if np.any(k == i) else np.nan for i in range(BINS)])
    mid = (np.arange(BINS) + 0.5) / BINS - 0.5
    ok = np.isfinite(depth)
    return mid[ok], depth[ok]


def retimed(t, m, fade, middle, period, phases, depths):
    """Gaia's own timing: the period within SPAN of TESS's that best fits its measurements away from the fade, the range within chi-squared + 4,
    and the depth that period foretells at each faint time."""
    held = np.min(np.abs(t[:, None] - fade[None, :]), axis=1) < NEAR
    tried = []
    for p in period * (1 + np.linspace(-SPAN, SPAN, 1201)):
        foretold = np.interp(((t - middle) / p + 0.5) % 1 - 0.5, phases, depths, period=1)
        tried.append((float(np.sum(((m - foretold)[~held] / FLOOR) ** 2)), float(p)))
    best = min(tried)
    near = [p for c, p in tried if c < best[0] + 4]
    foretold = np.interp(((fade - middle) / best[1] + 0.5) % 1 - 0.5, phases, depths, period=1)
    return {"period": best[1], "range": [min(near), max(near)], "chi squared": round(best[0], 1), "measurements": int(np.sum(~held)),
            "at an edge": bool(min(near) <= period * (1 - SPAN * 0.99) or max(near) >= period * (1 + SPAN * 0.99)), "foretold": [round(float(f), 3) for f in foretold]}


def deep_enough(foretold, seen):
    return all(f > LIKE[1] and abs(s - f) <= max(LIKE[0] * f, LIKE[1]) for f, s in zip(foretold, seen))


def other_line_up(row, fade, eclipses):
    """Whether Gaia's orbit has a period that is a whole share of the time between TESS's eclipses, the eclipses at one line-up and the fade at the other."""
    from gaia_fades_orbits import drawn
    from gaia_orbit import crossing
    period, closest, e, argument = (float(row[n]) for n in ("period", "t_periastron", "eccentricity", "arg_periastron"))
    error = float(row.get("period_error") or 0)
    gap = eclipses[-1] - eclipses[0]
    shares = [n for n in range(1, 400) if error and abs(gap / n - period) <= PERIOD_SIGMAS * error]
    x = drawn(row)
    out = {"period": period, "its error": error, "eccentricity": e, "shares": shares}
    for one, other in ((90, 270), (270, 90)):
        at_fade = crossing(period, closest, e, argument, one, fade)
        at_tess = [crossing(period, closest, e, argument, other, t) for t in eclipses]
        spread = [float(np.std(crossing(x["period"], x["t_periastron"], x["eccentricity"], x["arg_periastron"], d, a) - a)) for d, a in ((one, at_fade), (other, at_tess[0]))]
        off = [float(fade - at_fade)] + [float(t - a) for t, a in zip(eclipses, at_tess)]
        if abs(off[0]) <= SIGMAS * spread[0] and all(abs(o) <= SIGMAS * spread[1] for o in off[1:]):
            return {**out, "fade at": one, "off, days": [round(o, 2) for o in off], "errors, days": [round(s, 2) for s in spread], "both": bool(shares)}
    return {**out, "both": False}


def extra_dips(star, v, middle, period):
    """Hours of TESS's light, the eclipses taken away by their shape, more than five times the hourly noise faint, away from the eclipses."""
    cs = sectored(star, v)
    t, flat = np.concatenate([c[1] for c in cs]), np.concatenate([c[3] for c in cs])
    phases, depths = shape(t, flat, middle, period)
    left = flat - np.interp(((t - middle) / period + 0.5) % 1 - 0.5, phases, depths, period=1)
    hour = np.floor(t * 24)
    at, first = np.unique(hour, return_index=True)
    m = np.array([np.median(x) for x in np.split(left, first[1:])])
    noise = 1.4826 * float(np.median(np.abs(np.diff(m)))) / np.sqrt(2)
    phase = (((at + 0.5) / 24 - middle) / period + 0.5) % 1 - 0.5
    inside = np.interp(phase, phases, depths, period=1) > 0.1 * np.max(depths)
    return {"hours": int(len(at)), "hourly noise": round(noise, 4), "away from the eclipses": [round(float(a + 0.5) / 24, 3) for a in at[(m > 5 * noise) & ~inside]]}


def one(star, kept, periods, timed, tess, rows):
    got, v = timed[star], tess[star]
    cs = sectored(star, v)
    t, flat = np.concatenate([c[1] for c in cs]), np.concatenate([c[3] for c in cs])
    phases, depths = shape(t, flat, got["middle"], got["period"])
    gt, gm = gaia(star)
    fade = tdb(np.asarray(periods[star]["fade"]["mjd"], float))
    seen = [float(gm[np.argmin(np.abs(gt - f))]) for f in fade]
    own = retimed(gt, gm, fade, got["middle"], got["period"], phases, depths)
    out = {"TESS's period": got["period"], "Gaia's own eclipses": own, "seen": [round(s, 3) for s in seen]}
    if not own["at an edge"] and deep_enough(own["foretold"], seen):
        return {**out, "level": "eclipses in TESS, timed by Gaia's own"}
    row = rows.get(star)
    if row and not got.get("period found without the fade", True):
        lined = other_line_up(row, float(fade[0]), [e["at"] for e in got["eclipses"]])
        out["Gaia's orbit"] = lined
        if lined["both"]:
            return {**out, "level": "orbit"}
    return {**out, "level": "not explained", "TESS without the eclipses": extra_dips(star, v, got["middle"], got["period"])}


def main():
    load = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("confidence", "periods", "tess_times", "tess", "orbit_rows")}
    rows = {str(r["source_id"]): r for r in load["orbit_rows"]["rows"]}
    stars = [s for s, v in load["confidence"].items() if v["level"] == "conflicted" or "looked at again" in v]
    out = {s: one(s, load["confidence"], load["periods"], load["tess_times"], load["tess"], rows) for s in stars}
    (HERE / "conflicts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for s, x in out.items():
        own = x["Gaia's own eclipses"]
        tess = x["TESS's period"]
        print(f"{s}: {x['level']}; Gaia's own period {own['period']:.6f} against TESS's {tess:.6f}, the fade foretold {own['foretold']}, seen {x['seen']}")


if __name__ == "__main__":
    main()
