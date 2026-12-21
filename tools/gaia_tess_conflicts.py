"""The stars whose own eclipses in TESS leave Gaia's fade out ("conflicted" in confidence.json), looked at two more ways.

    python tools/gaia_tess_conflicts.py      data/analysis/gaia_overlap/fades/conflicts.json

1. Gaia's own eclipses. TESS's timetable is carried back hundreds of turns to Gaia's years, and its period, from a season or two, can be off by more
   than its stated error. Gaia's other measurements, the fade held out, are fitted with the eclipse's shape as TESS sees it, and give the period
   over Gaia's years. If every faint time of the fade then falls in an eclipse that TESS's shape makes about as deep as Gaia saw, the eclipse
   explains it, timed without the fade.
2. Gaia's orbit, fitted to the star's motion with no use of its light. Where TESS's period rests on the fade, the period may be another whole
   share of the time between TESS's eclipses. If the orbit has such a period, TESS's eclipses at one of its two line-ups and the fade at the
   other, the fade is the second eclipse of an eccentric orbit: an explanation resting on the orbit, as weak as one by the orbit alone.
3. The fade's place round TESS's period. A second, shallower kind of eclipse TESS never caught would fall at the same place every turn. If TESS
   (hours of its light) or Gaia (its other measurements) looked there on other turns and saw the star normal, it is not one; if nothing looked,
   it may be, and the fade stays "possible".
Else: the fade is outside the pair's eclipses and not explained. TESS's light, the eclipses taken away, is searched for other dips.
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
LOOKED = (3, 2)                 # hours of TESS, or Gaia measurements, at the fade's place on other turns, to say it was looked at
NORMAL = 0.3                    # of the depth the fade would have there: the median there below this is normal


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


def place(fade, depth, own, got, t, flat, gt, gm):
    """What was seen at the fade's place round TESS's period on other turns (more than a day from it), within half an eclipse's length:
    TESS's hourly light and Gaia's measurements, and whether either looked and saw the star normal there."""
    period, half = got["period"], max(got["length"] / 2, 0.05)
    at = float(np.mean(fade))
    def there(times):
        k = np.round((times - at) / period)
        return (np.abs(times - at - k * period) < half) & (np.abs(times - at) > 1)
    hour = np.floor(t * 24)
    hours, first = np.unique(hour, return_index=True)
    light = np.array([np.median(x) for x in np.split(flat, first[1:])])
    tk, gk = there((hours + 0.5) / 24), there(gt)
    tess_ = float(np.median(light[tk])) if tk.any() else None
    gaia_ = float(np.median(gm[gk])) if gk.any() else None
    normal = [m < NORMAL * d for m, d, n, least in ((tess_, depth * own, tk.sum(), LOOKED[0]), (gaia_, depth, gk.sum(), LOOKED[1])) if m is not None and n >= least]
    return {"TESS hours": int(tk.sum()), "TESS there": None if tess_ is None else round(tess_, 4), "Gaia measurements": int(gk.sum()),
            "Gaia there": None if gaia_ is None else round(gaia_, 3), "looked at and normal": bool(normal) and all(normal)}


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
    out["the fade's place"] = place(fade, periods[star]["fade"]["depth"], v.get("own light", 1.0), got, t, flat, gt, gm)
    if not out["the fade's place"]["looked at and normal"]:
        return {**out, "level": "possible"}            # a second kind of eclipse, never caught, is not ruled out
    return {**out, "level": "not explained", "TESS without the eclipses": extra_dips(star, v, got["middle"], got["period"])}


def main():
    load = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("confidence", "periods", "tess_times", "tess", "orbit_rows")}
    rows = {str(r["source_id"]): r for r in load["orbit_rows"]["rows"]}
    # a star looked at before whose TESS eclipses are no longer timed has nothing left to conflict with
    stars = [s for s, v in load["confidence"].items() if (v["level"] == "conflicted" or "looked at again" in v) and s in load["tess_times"]]
    out = {s: one(s, load["confidence"], load["periods"], load["tess_times"], load["tess"], rows) for s in stars}
    (HERE / "conflicts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for s, x in out.items():
        own = x["Gaia's own eclipses"]
        tess = x["TESS's period"]
        print(f"{s}: {x['level']}; Gaia's own period {own['period']:.6f} against TESS's {tess:.6f}, the fade foretold {own['foretold']}, seen {x['seen']}")


if __name__ == "__main__":
    main()
