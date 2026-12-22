"""Stars whose TESS dips settle no period: do they fall in two sets, each keeping a period of its own, as 1999901841509457536's did? (S10)

    python tools/gaia_two_sets_search.py        data/analysis/gaia_overlap/fades/two_sets_search.json
    python tools/gaia_two_sets_search.py fit    two_sets_fit.json: the one-set periods put to TESS's eclipse fit and to Gaia's fade
    python tools/gaia_two_sets_search.py pixels two_sets_pixels.json: whose pixels the eclipses of those with a fade come from

The test, fixed before it is run on any star but 1999901841509457536, where the way was found (22 December 2026):

- **The stars:** every one in tess_periods.json with no settled period and 8 dips or more there.
- **First set.** The phase coherence R = |mean of exp(2 pi i t / P)| of the dips' times over periods 0.5 to 30 days, steps of 0.00005 in frequency's
  inverse; at the best P the dips within 0.05 of a turn of the mean phase are the first set.
- **Second set.** The same over the dips left, if 4 or more.
- **Chance.** For each set, its best R against the best R of 200 sets of the same count, drawn at random within the sectors TESS watched (tess.json),
  each sector given as many as the star's dips there. A set **keeps a period** if its R beats 199 of the 200 and it holds 4 dips or more.
- **Verdict.** **Two sets** if both keep a period and neither period is within 1% of 1, 2 or 3 times or a half or a third of the other;
  **one set** if only the first does; **none** otherwise. 1999901841509457536 is run too, as a check that the way finds what it found by hand.

`fit`, fixed after the search and before any fit (22 December 2026): each star but 1999901841509457536 whose first set has R over 0.95 is timed in
TESS's light by `gaia_tess_times.fit`, started at the set's first dip and period, its length the median of its dips' hours. Gaia's fade (each of its
faint times, put on TDB as `gaia_tess_times` does) then lies **in an eclipse** if within half the fitted length and 3 errors of a foretold middle, at
the period or, for an eclipse of the other kind, half a turn on; **outside** otherwise. **Not timed** if the fit holds fewer than 3 eclipses; **no fade to place** where periods.json has none (found when the run reached one). A period
that times the dips and holds the fade is the star's eclipse only once its pixels say so, which is the step after.

`pixels`, fixed after the fit and before any pixel is read (22 December 2026): each star of two_sets_fit.json with a fade is fitted again as there
and its eclipses put to TESS's pixels by `gaia_tess_pixels.whose_kind`; the verdict is the pixel tool's: the star itself, the star or others, or not
the star.
"""
import json

import numpy as np

from gaia_fades_period import HERE

FEWEST, LEFT, NEAR, DRAWS = 8, 4, 0.05, 200
P = np.arange(0.5, 30, 0.00005)
F = 1 / P


def best(t):
    r = np.zeros(len(F))
    for k in range(0, len(F), 20000):
        r[k:k + 20000] = np.abs(np.exp(2j * np.pi * np.outer(F[k:k + 20000], t)).mean(1))
    i = int(np.argmax(r))
    return float(P[i]), float(r[i])


def chance(times, windows, rng):
    counts = [sum(a <= x <= b for x in times) for a, b in windows]
    return [best(np.sort(np.concatenate([rng.uniform(a, b, n) for (a, b), n in zip(windows, counts) if n])))[1] for _ in range(DRAWS)]


def kept(t, windows, rng):
    period, r = best(t)
    c = np.angle(np.exp(2j * np.pi * t / period).mean()) / (2 * np.pi)
    phase = (t / period - c + 0.5) % 1 - 0.5
    inside = np.abs(phase) < NEAR
    beaten = sum(r > x for x in chance(t, windows, rng))
    return {"period": period, "R": r, "dips": int(inside.sum()), "beats": beaten, "keeps": bool(beaten >= DRAWS - 1 and inside.sum() >= LEFT)}, t[~inside]


def related(a, b):
    return any(abs(a / (b * k) - 1) < 0.01 for k in (1, 2, 3, 1 / 2, 1 / 3))


def main():
    periods = json.loads((HERE / "tess_periods.json").read_text(encoding="utf-8"))
    periods = periods.get("stars", periods)
    tess = json.loads((HERE / "tess.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(1)
    out = {}
    for s, v in periods.items():
        if not isinstance(v, dict) or v.get("settled") or len(v.get("dips", [])) < FEWEST:
            continue
        t = np.sort(np.array([d[0] for d in v["dips"]]))
        windows = [tuple(w["mjd"]) for w in tess[s]["watched"]]
        first, rest = kept(t, windows, rng)
        got = {"dips": len(t), "first": first}
        if first["keeps"] and len(rest) >= LEFT:
            got["second"], _ = kept(rest, windows, rng)
        two = first["keeps"] and got.get("second", {}).get("keeps") and not related(first["period"], got["second"]["period"])
        got["verdict"] = "two sets" if two else "one set" if first["keeps"] else "none"
        out[s] = got
        print(s, got["verdict"], first["period"], got.get("second", {}).get("period"), flush=True)
    (HERE / "two_sets_search.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def fit_all():
    from gaia_fades_period import tdb
    from gaia_tess_times import due, fit, lights
    searched = json.loads((HERE / "two_sets_search.json").read_text(encoding="utf-8"))
    periods = json.loads((HERE / "tess_periods.json").read_text(encoding="utf-8"))
    periods = periods.get("stars", periods)
    faded = json.loads((HERE / "periods.json").read_text(encoding="utf-8"))
    tess = json.loads((HERE / "tess.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    out = {}
    for s, g in searched.items():
        if s == "1999901841509457536" or g["first"]["R"] <= 0.95:
            continue
        period = g["first"]["period"]
        dips = sorted(periods[s]["dips"])
        c = np.angle(np.mean([np.exp(2j * np.pi * d[0] / period) for d in dips])) / (2 * np.pi)
        inside = [d for d in dips if abs((d[0] / period - c + 0.5) % 1 - 0.5) < NEAR]
        got = fit(lights(s, tess[s], stars[s]), inside[0][0], period, float(np.median([d[2] for d in inside])))
        if got is None or len(got["eclipses"]) < 3:
            out[s] = {"verdict": "not timed"}
            print(s, "not timed", flush=True)
            continue
        error = float(np.sqrt(got["covariance"][1][1]))
        misses = [] if s in faded else [np.nan]
        for at in tdb(np.asarray(faded[s]["fade"]["mjd"], float)) if s in faded else []:
            n = (at - got["middle"]) / got["period"]
            best = min((abs(at - due(got, k)[0]) - got["length"] / 2 - 3 * due(got, k)[1], k) for k in (np.floor(n), np.ceil(n)))
            half = abs(((at - got["middle"]) / got["period"]) % 1 - 0.5) * got["period"] - got["length"] / 2
            misses.append(min(best[0], half))
        out[s] = {"period": got["period"], "its error": error, "middle": got["middle"], "length, hours": got["length"] * 24, "eclipses": len(got["eclipses"]),
                  "depths": [round(e["depth"], 3) for e in got["eclipses"]], "days outside": round(max(misses), 3),
                  "verdict": "no fade to place" if s not in faded else "in an eclipse" if max(misses) <= 0 else "outside"}
        print(s, out[s]["verdict"], round(got["period"], 6), flush=True)
    (HERE / "two_sets_fit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def pixels():
    import gaia_tess_pixels as px
    from gaia_ground import around
    from gaia_tess_times import fit, lights
    timed = json.loads((HERE / "two_sets_fit.json").read_text(encoding="utf-8"))
    searched = json.loads((HERE / "two_sets_search.json").read_text(encoding="utf-8"))
    periods = json.loads((HERE / "tess_periods.json").read_text(encoding="utf-8"))
    periods = periods.get("stars", periods)
    kept = {"tess": json.loads((HERE / "tess.json").read_text(encoding="utf-8"))}
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    out = {}
    for s, g in timed.items():
        if g["verdict"] not in ("in an eclipse", "outside"):
            continue
        period = searched[s]["first"]["period"]
        dips = sorted(periods[s]["dips"])
        c = np.angle(np.mean([np.exp(2j * np.pi * d[0] / period) for d in dips])) / (2 * np.pi)
        inside = [d for d in dips if abs((d[0] / period - c + 0.5) % 1 - 0.5) < NEAR]
        x = stars[s]
        got = fit(lights(s, kept["tess"][s], x), inside[0][0], period, float(np.median([d[2] for d in inside])))
        near = [r for r in around(x, 1.6 * px.SIZE * px.PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
        places = {r["source_id"]: r for r in px.ask_places([r["source_id"] for r in near])}
        order = sorted(near, key=lambda r: r["source_id"] != s)
        whose = {}
        px.whose_kind(s, got, "", x, places, order, kept, whose, HERE / "two_sets_pixels_work.json")
        left = whose.get(s, {}).get("could be it")
        out[s] = {"fade": g["verdict"], "could be it": left,
                  "verdict": "no sector" if left is None else "the star itself" if left == [s] else "the star or others" if s in left else "not the star"}
        (HERE / "two_sets_pixels.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    {"fit": fit_all, "pixels": pixels}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
