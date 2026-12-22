"""1999901841509457536: whose pixels each of its two sets of TESS dips comes from (S10).

    python tools/gaia_two_sets.py           data/analysis/gaia_overlap/fades/two_sets.json
    python tools/gaia_two_sets.py timed     two_sets_timed.json: each set timed in TESS's light

Its 18 TESS dips of Gaia's depth fall in two sets, every 3.385818 and every 3.571426 days, Gaia's fade on the second (gaia-fades.md; found by
looking, 22 December 2026). The test, fixed before the pixels are read: each set is put to TESS's pixels by itself, as `gaia_tess_pixels.whose_kind`
puts a kind of eclipse, its middles the set's own dips, 5 hours long. Each set's verdict is the pixel tool's: the star itself, the star or others,
or not the star. **Two pairs in one system** if both are the star itself; **one a neighbour's** if either is not the star; otherwise **not settled**.

`timed`, fixed after the pixels said both are the star's and before the light is fitted (22 December 2026): each set is timed in TESS's own light
by `gaia_tess_times.fit`, the fit every TESS period here comes from, started at the set's first dip and period, 5 hours long. A set is **timed** if
the fit holds 3 eclipses or more; the two are **two periods** if both are timed and their periods differ by more than 5 times their errors together,
and **one period** otherwise; **not timed** if either fit fails.
"""
import json

import gaia_tess_pixels as px
from gaia_fades_period import HERE
from gaia_ground import around

STAR = "1999901841509457536"
SETS = {"3.3858": (3.385818, [59832.896, 59843.042, 60371.271, 60381.354, 60401.75, 60422.062, 60564.271, 60574.25, 60604.917]),
        "3.5714": (3.571426, [58741.979, 58752.688, 58756.062, 59834.792, 60370.521, 60391.75, 60402.646, 60563.375, 60606.229])}
LENGTH = 5 / 24


def main():
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess",)}
    x = next(r for r in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if r["source_id"] == STAR)
    near = [r for r in around(x, 1.6 * px.SIZE * px.PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
    places = {r["source_id"]: r for r in px.ask_places([r["source_id"] for r in near])}
    order = sorted(near, key=lambda r: r["source_id"] != STAR)
    path = HERE / "two_sets.json"
    out = {}
    for name, (period, dips) in SETS.items():
        got = {"middle": dips[0], "period": period, "length": LENGTH, "eclipses": [{"turn": round((d - dips[0]) / period)} for d in dips]}
        print("set", name, flush=True)
        whose = {}
        px.whose_kind(STAR, got, "", x, places, order, kept, whose, HERE / "two_sets_work.json")
        left = whose.get(STAR, {}).get("could be it")
        out[name] = {"could be it": left, "verdict": None if left is None else "the star itself" if left == [STAR] else "the star or others" if STAR in left else "not the star",
                     "sectors": whose.get(STAR, {}).get("sectors")}
    v = [o["verdict"] for o in out.values()]
    out["verdict"] = "two pairs in one system" if all(w == "the star itself" for w in v) else "one a neighbour's" if "not the star" in v else "not settled"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(out["verdict"], {k: o["could be it"] for k, o in out.items() if isinstance(o, dict)})


def timed():
    import numpy as np

    from gaia_tess_times import fit, lights
    v = json.loads((HERE / "tess.json").read_text(encoding="utf-8"))[STAR]
    x = next(r for r in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if r["source_id"] == STAR)
    curves = lights(STAR, v, x)
    out = {}
    for name, (period, dips) in SETS.items():
        got = fit(curves, dips[0], period, LENGTH)
        if got is None or len(got["eclipses"]) < 3:
            out[name] = {"verdict": "not timed", "eclipses": 0 if got is None else len(got["eclipses"])}
            continue
        error = float(np.sqrt(got["covariance"][1][1]))
        out[name] = {"verdict": "timed", "period": got["period"], "its error": error, "middle": got["middle"], "length, hours": got["length"] * 24,
                     "eclipses": len(got["eclipses"]), "depths": [round(e["depth"], 3) for e in got["eclipses"]], "chi squared": got["chi squared"]}
        print(name, out[name], flush=True)
    a, b = (out[k] for k in SETS)
    if a["verdict"] == b["verdict"] == "timed":
        apart = abs(a["period"] - b["period"]) / np.hypot(a["its error"], b["its error"])
        out["verdict"], out["apart, errors"] = ("two periods" if apart > 5 else "one period"), float(apart)
    else:
        out["verdict"] = "not timed"
    (HERE / "two_sets_timed.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(out["verdict"])


if __name__ == "__main__":
    import sys
    timed() if sys.argv[1:2] == ["timed"] else main()
