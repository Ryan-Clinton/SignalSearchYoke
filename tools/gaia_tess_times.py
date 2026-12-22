"""When the eclipses TESS saw were, to the minute, from the light curves as measured: the period, its error, and when the next ones come.

    python tools/gaia_tess_times.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_times.json, for the stars whose period is settled, or BY_HAND

gaia_tess_period.py finds a period from hourly medians; this times it. All of a star's eclipses are fitted together on every measurement: one middle, period,
length and slope, each eclipse with its own depth (the neighbours' light in it differs from sector to sector) and its own straight line of light on either side,
the shape blurred by the length of an exposure. An eclipse is used only where it is seen by itself, SURE errors deep, so that one watched but missing cannot
be timed; which are watched is asked again with the period found, until it holds. Each is then timed by itself with that shape, which says whether they keep
time. Errors are enlarged where the light left over is not random from one measurement to the next. A date's error grows with the turns since: it comes from
both errors and how they go together. A star with two kinds of eclipse (OTHER_KIND, or the period search's "other kind") has the second timed by itself, as "other kind". Times are at the Sun's centre of mass for the star itself, in MJD of TDB: MIT's light curves come so, and the images, which TESS times for the middle of
the chip, are put right (from the Earth's centre: the craft is under 1.3 light seconds from it, below any error given here).

    python tools/gaia_tess_times.py compare [SOURCE_ID ...]     the same eclipses timed from MIT's light curves and from the images, for stars that have both
"""
import json
import sys

import numpy as np

from gaia_fades_period import HERE
from gaia_tess import sectored
from gaia_tess_period import eclipses
from gaia_tess_pixels import barycentric

AROUND = 1.1                    # lengths either side of the middle that are fitted
LONGER = 1.6                    # the eclipse taken this much longer where its dips' length leaves fewer than two to time
WHOLE = 0.6                     # of the measurements there should be, or an eclipse is not used for timing
BLUR = 7                        # points an exposure is taken as
SURE = 5                        # errors deep, for an eclipse to be timed
BY_HAND = {"2001993868526631680": 20.4965, "2163449213987812480": 3.093, "2056352761339940608": 169.1206}   # periods the search could not settle or did not try, found by hand (docs/gaia-fades.md)
OTHER_KIND = {"2001993868526631680": (0.48, 0.5)}   # the second kind of eclipse: how far round, and its length in days, roughly; timed by itself
SECOND = 5                      # the noise of the folded light, for a second kind of eclipse found there to be timed


def shape(x, long, slope):
    """How far down, 0 to 1, at x days from the middle: flat for the middle part, straight sides each `slope` of the length."""
    return np.clip((long / 2 - np.abs(x)) / (slope * long), 0, 1)


def blurred(x, long, slope, exposure):
    return np.mean([shape(x + d * exposure, long, slope) for d in (np.arange(BLUR) + 0.5) / BLUR - 0.5], 0)


def line(x, light, model, error=False):
    """(light left over, depth) with the best straight line and depth for one eclipse; with `error`, the depth's error too, from the scatter left."""
    a = np.column_stack([np.ones(len(x)), x, -model])
    c = np.linalg.lstsq(a, light, rcond=None)[0]
    if not error:
        return light - a @ c, c[2] / c[0]
    left = light - a @ c
    spread = np.sum(left ** 2) / max(len(x) - 3, 1)
    return left, c[2] / c[0], float(np.sqrt(np.linalg.pinv(a.T @ a)[2, 2] * spread) / c[0])


def seen(piece, start, period, long, slope=0.3):
    """Whether one eclipse shows by itself: fainter in it by SURE errors, the errors enlarged as the light left over is not random."""
    n, t, y, step = piece
    x = t - start - n * period
    left, depth, error = line(x, y, blurred(x, long, slope, step), True)
    return depth > SURE * error * noisy(left, step, long)


def pieces(curves, start, period, long):
    """[(turn, times, light, exposure)] of each eclipse foretold that was watched well enough."""
    out = []
    for t, light in curves:
        step = float(np.median(np.diff(t)))
        for n in range(int(np.ceil((t[0] - start) / period)), int(np.floor((t[-1] - start) / period)) + 1):
            x = t - start - n * period
            k = np.abs(x) < AROUND * long
            if k.sum() > WHOLE * 2 * AROUND * long / step and min((k & (x < -0.6 * long)).sum(), (k & (x > 0.6 * long)).sum()) * step > 0.15 * long:
                out.append((n, t[k], light[k], step))
    return out


def noisy(left, step, long):
    """How many times larger errors are than random scatter would give, from averages over a quarter of the eclipse."""
    size = max(int(round(long / 4 / step)), 1)
    if size < 2 or len(left) < 3 * size:
        return 1.0
    means = [np.mean(left[i:i + size]) for i in range(0, len(left) - size + 1, size)]
    return max(1.0, float(np.std(means) * np.sqrt(size) / np.std(left)))


def fit(curves, start, period, long, keep=False):
    """{middle, period, errors, how they go together, length, slope, each eclipse} or None where fewer than two eclipses show by themselves.
    With `keep`, the eclipses are chosen by at least the length first given, however short the fit makes it."""
    from scipy.optimize import least_squares
    first, used, guess = (start, period, long), None, (start, period, long, 0.3)
    for _ in range(4):
        some = [q for q in pieces(curves, guess[0], guess[1], max(guess[2], first[2]) if keep else guess[2]) if seen(q, *guess)]
        turns = [q[0] for q in some]
        if len(set(turns)) < 2:
            return None
        if turns == used:
            break
        used, start, period, long = turns, *guess[:3]
        scatter = [np.std(line(t - start - n * period, y, blurred(t - start - n * period, long, guess[3], step))[0]) for n, t, y, step in some]
        zero = round(np.mean(turns))                           # counted from the middle of them, where the two errors hardly go together
        moved = [(n - zero, *rest) for n, *rest in some]

        def off(p, moved=moved, scatter=scatter):
            return np.concatenate([line(t - p[0] - n * p[1], y, blurred(t - p[0] - n * p[1], p[2], p[3], step))[0] / s
                                   for (n, t, y, step), s in zip(moved, scatter)])
        got = least_squares(off, [start + zero * period, period, long, guess[3]], x_scale=[0.01, 1e-4, 0.01, 0.05], diff_step=1e-9, method="trf",
                            bounds=([-np.inf, 0.9 * first[1], 0.3 * first[2], 0.02], [np.inf, 1.1 * first[1], 3 * first[2], 0.5]))
        p = got.x
        guess = (p[0] - zero * p[1], p[1], p[2], p[3])
    some = moved
    each = []
    for n, t, y, step in some:
        def alone(d):
            return line(t - p[0] - n * p[1] - d[0], y, blurred(t - p[0] - n * p[1] - d[0], p[2], p[3], step))[0]
        one = least_squares(alone, [0.0], x_scale=[0.01], diff_step=1e-3)
        steps = np.linspace(-0.1, 0.1, 81) * p[2]
        cost = np.array([np.sum(alone([one.x[0] + d]) ** 2) for d in steps])
        curve_ = np.polyfit(steps, cost, 2)[0]                 # the sum of squares about its least gives the error
        left = alone(one.x)
        error = float(np.std(left) / np.sqrt(max(curve_, 1e-12)) * noisy(left, step, p[2]))
        depth = line(t - p[0] - n * p[1], y, blurred(t - p[0] - n * p[1], p[2], p[3], step))[1]
        each.append({"turn": int(n), "late": float(one.x[0]), "error": error, "depth": float(-2.5 * np.log10(1 - depth)), "exposure": step,
                     "at": float(p[0] + n * p[1] + one.x[0])})
    turn, late, error = (np.array([e[k] for e in each]) for k in ("turn", "late", "error"))
    a = np.column_stack([np.ones(len(turn)), turn]) / error[:, None]
    cov = np.linalg.inv(a.T @ a)
    shift = cov @ a.T @ (late / error)
    chi = float(np.sum(((late - shift[0] - turn * shift[1]) / error) ** 2))
    cov = cov * max(1.0, chi / max(len(turn) - 2, 1))
    return {"middle": p[0] + shift[0], "period": p[1] + shift[1], "covariance": cov.tolist(), "length": float(p[2]), "slope": float(p[3]),
            "chi squared": chi, "eclipses": each}


def pinned(curves, got):
    """Whether TESS's light by itself fixes the period: two of the eclipses at turns next to each other, so it is no longer, and TESS watched where a
    half or a third of it would put more eclipses and saw none half as deep, so it is no shorter."""
    turns = sorted(e["turn"] for e in got["eclipses"])
    if not any(b - a == 1 for a, b in zip(turns, turns[1:])):
        return False
    deep = 1 - 10 ** (-0.4 * float(np.median([e["depth"] for e in got["eclipses"]])))
    for k, d in ((1, 2), (1, 3), (2, 3)):
        drops = []
        for t, y in curves:
            at = (t - got["middle"]) / got["period"] - k / d
            inside = np.abs(at - np.round(at)) * got["period"] < got["length"] / 2
            if inside.sum() >= 5:
                drops.append(1 - np.median(y[inside]) / np.median(y))
        if not drops or max(drops) > deep / 2:
            return False
    return True


def second_kind(s, v, got):
    """(share of the way round, length) of a second kind of eclipse in TESS's light folded on the period, or None: the faintest stretch of an
    eclipse's length away from the first kind, SECOND times the scatter of such stretches fainter than their usual, and faint on two turns or
    more. However shallow: the period search takes only dips a quarter as deep as the deepest (3105999475209153408's second, 0.03 against 0.35)."""
    from gaia_tess import sectored
    cs = sectored(s, v)
    t, m = np.concatenate([c[1] for c in cs]), np.concatenate([c[3] for c in cs])
    period, width = got["period"], max(got["length"] / got["period"], 1e-3)
    phase = ((t - got["middle"]) / period) % 1
    centres = np.arange(0, 1, width / 4)
    near = [np.abs((phase - c + 0.5) % 1 - 0.5) < width / 2 for c in centres]
    level = np.array([np.median(m[k]) if k.any() else np.nan for k in near])
    ok = (np.abs((centres + 0.5) % 1 - 0.5) > 1.5 * width) & np.isfinite(level)
    if ok.sum() < 8:
        return None
    usual = float(np.median(level[ok]))
    scatter = 1.4826 * float(np.median(np.abs(level[ok] - usual)))
    k = np.flatnonzero(ok)[int(np.argmax(level[ok]))]
    if level[k] - usual < SECOND * max(scatter, 1e-5):
        return None
    turns = np.floor((t - got["middle"]) / period - centres[k] + 0.5)
    faint = sum(np.median(m[near[k] & (turns == n)]) - usual > 0.5 * (level[k] - usual) for n in np.unique(turns[near[k]]) if (near[k] & (turns == n)).sum() >= 3)
    return (round(float(centres[k]), 4), float(got["length"])) if faint >= 2 else None


def due(got, turn):
    """(when, its error) in days."""
    c = got["covariance"]
    return got["middle"] + turn * got["period"], float(np.sqrt(c[0][0] + 2 * turn * c[0][1] + turn ** 2 * c[1][1]))


def lights(s, v, x, images=None):
    """[(times at the Sun's centre of mass for the star, light)] of a star's light curves. MIT's (QLP) are there already: it puts each star right from
    TESS's own path (tess.mit.edu/qlp; its faulty sectors 74 to 79 were replaced by version 2, the one held). The images are timed for the middle of
    the chip, and are put right here."""
    own = v.get("from images") if images is None else images
    return [(t + barycentric(s, sector, x)(t) if own else t, 10 ** (-0.4 * raw)) for sector, t, raw, _ in sectored(s, v, images)]


def compare(names):
    """The same star timed from MIT's light curves and from the images, in the sectors both have: a check on each way of measuring."""
    from gaia_tess_images import one
    tess, timed = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "tess_times"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    for s, got in timed.items():
        if tess[s].get("from images") or (names and s not in names):
            continue
        mit = lights(s, tess[s], stars[s], False)
        sectors = sorted({int(p.name.split("_s")[1][:4]) for p in (HERE / "tess").glob(f"*{int(tess[s]['TESS number']):016d}*")})
        one((stars[s], sectors))                               # the image light curves, kept beside MIT's
        made = lights(s, tess[s], stars[s], True)
        both = [fit(c, got["middle"], got["period"], got["length"]) for c in (mit, made)]
        if not all(both):
            print(f"{s}: not timed both ways ({'MIT' if both[0] else 'no MIT'}, {'images' if both[1] else 'no images'})")
            continue
        a, b = both
        when, its = due(b, round((a["middle"] - b["middle"]) / b["period"]))          # the images' eclipse nearest MIT's middle
        apart, error = (when - a["middle"]) * 1440, np.hypot(a["covariance"][0][0] ** 0.5, its) * 1440
        print(f"{s}: middle from the images {apart:+.2f} +- {error:.2f} minutes from MIT's; period {(b['period'] - a['period']) * 86400:+.1f} +- "
              f"{np.hypot(a['covariance'][1][1] ** 0.5, b['covariance'][1][1] ** 0.5) * 86400:.1f} s; eclipses {len(a['eclipses'])} and {len(b['eclipses'])}", flush=True)


def main(names):
    if "compare" in names:
        return compare([n for n in names if n != "compare"])
    tess, periods = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "tess_periods"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    out = {}
    for s, v in {**{k: {"settled": None} for k in BY_HAND}, **periods}.items():
        deep = eclipses(tess[s]["watched"]) if s in tess else []
        # the period found with the fade; else one found without it, which tess_says then holds the fade against (a period that leaves it out is a conflict)
        settled = v["settled"] or v.get("settled without the fade") or (s in BY_HAND and deep and {"start": deep[0][0], "period": BY_HAND[s]})
        if not settled or (names and s not in names):
            continue
        long = max(float(settled.get("length") or np.median([d[2] for d in deep])), 0.1)        # the kind the period was found from, where two
        light = lights(s, tess[s], stars[s])
        got = fit(light, settled["start"], settled["period"], long)
        if not got:                                    # the hours a dip was 5 errors down undercount a deep eclipse's length, and so the hours it must
            got = fit(light, settled["start"], settled["period"], LONGER * long, True)   # be watched round it, and a pause just before one
                                                       # leaves it no light before when the fit makes it shorter (1918111370531708544)
        if not got:
            print(f"{s}: fewer than two eclipses that show by themselves, watched well enough to time")
            continue
        # by hand, found with the period (two_kinds in tools/gaia_tess_period.py), or seen in the folded light
        second = OTHER_KIND.get(s) or settled.get("other kind") or second_kind(s, tess[s], got)
        if second:
            other = fit(lights(s, tess[s], stars[s]), got["middle"] + second[0] * got["period"], got["period"], second[1])
            got["other kind"] = other
            if other:
                print(f"{s}, the other kind: {other['period']:.6f} +- {other['covariance'][1][1] ** 0.5:.6f} days, "
                      f"{(other['middle'] - got['middle']) / got['period'] % 1:.4f} of the way round, {other['length'] * 24:.2f} h long; chi squared {other['chi squared']:.1f} from {len(other['eclipses'])}")
        alone = v.get("settled without the fade")
        # without Gaia's fade: the search finds it from TESS and the ground with the fade held back, or TESS's light alone fixes it. A period picked
        # by hand is neither, by itself
        got["period pinned by TESS alone"] = pinned(light, got)
        got["period found without the fade"] = bool(alone and abs(alone["period"] / settled["period"] - 1) < 1e-3) or got["period pinned by TESS alone"]
        out[s] = got
        e = got["eclipses"]
        print(f"{s}: {got['period']:.6f} +- {got['covariance'][1][1] ** 0.5:.6f} days, middle MJD {got['middle']:.5f} +- {got['covariance'][0][0] ** 0.5 * 1440:.1f} minutes, "
              f"{got['length'] * 24:.2f} h long, sides {got['slope'] * got['length'] * 24:.2f} h; chi squared {got['chi squared']:.1f} from {len(e)}; a year on +- "
              f"{due(got, round((61700 - got['middle']) / got['period']))[1] * 1440:.0f} minutes; " + ", ".join(
                  f"{x['turn']}: {x['late'] * 1440:+.1f}+-{x['error'] * 1440:.1f} min {x['depth']:.3f}" for x in e[:14]))
    path = HERE / "tess_times.json"
    if names:                                    # stars named are added to what the record holds, the rest kept as they were
        out = {**{s: v for s, v in json.loads(path.read_text(encoding="utf-8")).items() if s not in names}, **out}
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
