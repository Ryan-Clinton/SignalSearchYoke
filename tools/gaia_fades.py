"""Northern stars that faded with no known reason: single in Gaia's images, not in
VSX, given no kind of variation by Gaia, and fainter at least once in all three of
its colours (docs/gaia-fades.md).

    python tools/gaia_fades.py list       the stars, from the tables gaia_everyone.py and gaia_north.py keep
    python tools/gaia_fades.py curves     every Gaia measurement of them; keeps every answer
    python tools/gaia_fades.py rank       what each did: how many fades, how long, seen how often, how red
    python tools/gaia_fades.py neighbours     whether the stars beside each confirmed one dimmed at the same moments

Ranking every star by how rarely its like fades that far does not find these: the
rarest places are taken by eclipsing pairs (451 of 489). Here the known kinds are
set aside first and the bar is fixed. `gaia_inject.py run` says what it finds.

Needs the packages of docs/environments/gaia-windows.txt.
"""
import collections
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyarrow as pa
import pyarrow.parquet

import gaia_everyone as every
from gaia_curves import BAD_DAYS, MIN_CCDS, blocks, bulk_folders
from gaia_overlap import GAIA_MJD

HERE = every.OUT / "fades"
SCORE, DEEP = 10.0, 0.05        # the least fading score (gaia_everyone.light_measures), and magnitudes in G
APART = 30.0                    # days without a faint measurement that part two fades, as one does in which the star was seen back within BACK of the bar
BACK = 0.4
LASTS = 1.0                     # days: longer than most eclipses
SWINGS = 20                     # errors by which G follows the angle of Gaia's scan (its table spurious_signal). The stars that jump between two levels have 49 to 90, the 456 short fades at most 13
AGAIN = 1.0                     # days within which a second faint measurement confirms a first: Gaia's two telescopes pass 2 hours apart
NEAR, MOST, MOMENT = 0.5, 40, 0.02      # degrees, neighbours, and days: stars that close cross Gaia's field within minutes of one another
COLUMNS = ("g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error", "bp_mag", "rp_mag")


def fading(score, depth):
    """The rule, the same for real stars and for made-up fades."""
    return (score >= SCORE) & (depth >= DEEP)


def choose():
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x is True for x in light[c].tolist()]) for c in light], axis=0)
    k = np.flatnonzero(fading(np.nan_to_num(score, nan=-1), depth) & alone)
    listed = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
    count = {"judged": int(np.isfinite(score).sum()), "of them single": int((np.isfinite(score) & alone).sum()), "faded": len(k), "not in VSX": sum(int(i) not in listed for i in s["source_id"][k])}
    k = [x for x in k if int(s["source_id"][x]) not in listed and not kind[x]]
    count["nor of a kind Gaia names"] = len(k)
    print(count)
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "list.json").write_text(json.dumps({"count": count, "stars": [
        {"source_id": str(s["source_id"][x]), **{c: None if not np.isfinite(t[c][x]) else float(t[c][x]) for c in ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "ruwe")},
         "score": round(float(score[x]), 2), "depth": round(float(depth[x]), 4), "typical": float(s["light_mad_mag_g_fov"][x]),
         "taken": {b: [float(s[f"light_{side}_mag_{b}"][x]) for side in ("min", "max")] for b in ("g_fov", "bp", "rp")}} for x in k]}, indent=1), encoding="utf-8")


def stars():
    return json.loads((HERE / "list.json").read_text(encoding="utf-8"))["stars"]


def curves():
    folders, kept = bulk_folders(), HERE / "curves"
    kept.mkdir(parents=True, exist_ok=True)

    def one(star):
        path = kept / f"{star}.parquet"
        if not path.exists():
            got = pa.concat_tables(list(blocks(int(star), folders, COLUMNS)))
            pa.parquet.write_table(got.filter(pa.array(got["source_id"].to_numpy() == int(star))), path.with_suffix(".part"))
            path.with_suffix(".part").replace(path)
    every_star = [x["source_id"] for x in stars()]
    with ThreadPoolExecutor(6) as pool:
        for n, _ in enumerate(pool.map(one, every_star), 1):
            if n % 20 == 0 or n == len(every_star):
                print(f"{n} of {len(every_star)} stars", flush=True)


def told(t, g, bp, rp, usual):
    """What a star did, from its measurements by time: each fade's first and last faint day, the stretches in it with no gap of over AGAIN (first, last,
    measurements, depth) and its longest gap, for what happened in a gap is not known, faint measurements, whether a second one confirms
    it, its depth, and how much deeper it was in blue than in red (0 for grey)."""
    off = {b: m - np.nanmedian(m) for b, m in (("g", g), ("bp", bp), ("rp", rp))}
    bar = max(5 * max(usual, every.FLOOR), 0.02)
    with np.errstate(invalid="ignore"):
        faint = np.flatnonzero((off["g"] >= bar) & (off["bp"] > 0) & (off["rp"] > 0))
    parted = [k + 1 for k, (a, z) in enumerate(zip(faint[:-1], faint[1:])) if t[z] - t[a] > APART or (off["g"][a:z] < BACK * bar).any()]
    out = []
    for some in np.split(faint, parted) if len(faint) else []:
        when = t[some]
        deepest = some[np.argmax(off["g"][some])]
        near = np.split(some, np.flatnonzero(np.diff(when) > AGAIN) + 1)
        out.append({"mjd": [round(float(when[0] + GAIA_MJD), 3), round(float(when[-1] + GAIA_MJD), 3)], "faint measurements": len(some),
                    "confirmed": bool(len(when) > 1 and np.diff(when).min() <= AGAIN), "depth": round(float(off["g"][deepest]), 3),
                    "stretches": [[round(float(t[k[0]] + GAIA_MJD), 3), round(float(t[k[-1]] + GAIA_MJD), 3), len(k), round(float(off["g"][k].max()), 3)] for k in near],
                    "longest gap": round(float(np.diff(when).max()), 3) if len(when) > 1 else 0.0, "blue less red": round(float(off["bp"][deepest] - off["rp"][deepest]), 3)})
    return out


def two_levels(g, fades):
    """Whether the light jumps between two levels with nothing between, as when Gaia measures now one star of a close double, now both. An eclipse with a long flat
    floor could do the same, so `rank` also asks whether G follows the angle of the scan.
    An eclipse is caught on its way down or up now and then, and is not there for a quarter of the visits at one depth to a hundredth."""
    if len(fades) < 5:
        return False
    depth = np.array([f["depth"] for f in fades])
    off = (g - np.nanmedian(g)) / np.median(depth)
    return bool(depth.std() < 0.02 * depth.mean() and (off > 0.6).mean() > 0.25 and not ((off > 0.2) & (off <= 0.6)).any())


def swings(star):
    """By how many errors a star's G follows the angle of Gaia's scan."""
    got = every.ask(f"SELECT phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal WHERE source_id={int(star)}")
    return float(got.to_pylist()[0]["phot_g_scanangle_sig24"] or 0) if len(got) else 0.0


def rank():
    kinds, rows = collections.Counter(), []
    for x in stars():
        path = HERE / "curves" / f"{x['source_id']}.parquet"
        if not path.exists():
            raise SystemExit("not every star's measurements are here: run `curves`")
        t = pa.parquet.read_table(path)
        day, g, ccds, _, bp, rp = (t[c].to_numpy(zero_copy_only=False).astype(float) for c in COLUMNS)
        low, high = x["taken"]["g_fov"]
        k = np.isfinite(day + g) & (ccds >= MIN_CCDS) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1])) & (g >= low - 1e-4) & (g <= high + 1e-4)
        k = np.flatnonzero(k)[np.argsort(day[k])]
        fades = told(day[k], g[k], bp[k], rp[k], x["typical"])
        jumps = two_levels(g[k], fades)
        x["two levels"] = jumps
        jumps = jumps and swings(x["source_id"]) > SWINGS
        if jumps:
            fades = [{**f, "confirmed": False} for f in fades]
        sure = [f for f in fades if f["confirmed"]]
        longest = round(max((f["mjd"][1] - f["mjd"][0] for f in sure), default=0), 2)
        kind = "jumps between two levels with the angle of Gaia's scan, as a close double does" if jumps else "a confirmed fade on visits over a day apart" if longest > LASTS else "several fades, one or more confirmed" if sure and len(fades) > 1 else "one fade, confirmed" if sure else "fades seen once each, unconfirmed" if fades else "none left after the checks"
        kinds[kind] += 1
        rows.append({**{c: v for c, v in x.items() if c != "taken"}, "kind": kind, "measurements": len(k), "longest": longest, "fades": fades})
    rows.sort(key=lambda r: (r["longest"] <= LASTS, -any(f["confirmed"] for f in r["fades"]), -max((f["depth"] for f in r["fades"] if f["confirmed"]), default=0)))
    (HERE / "ranked.json").write_text(json.dumps({"kinds": dict(kinds), "stars": rows}, indent=1), encoding="utf-8")
    print(dict(kinds))
    for r in rows[:40]:
        print(r["source_id"], f"G {r['phot_g_mean_mag']:.1f}", r["kind"], "longest", r["longest"], [(f["mjd"][0], f["depth"], f["blue less red"], f["faint measurements"]) for f in r["fades"]][:6])


def beside(fade, curves_near):
    """What the neighbours did while a star was faint: [(times, magnitudes), ...]. A fault of Gaia's at that moment dims them too."""
    first, last = (x - GAIA_MJD for x in fade["mjd"])
    change = []
    for t, g in curves_near:
        then = (t >= first - MOMENT) & (t <= last + MOMENT)
        if then.any():
            change.append(np.median(g[then]) - np.median(g))
    return {"neighbours measured then": len(change), "their middle change": round(float(np.median(change)), 4) if change else None,
            "share half as faint": round(float(np.mean(np.array(change) >= fade["depth"] / 2)), 3) if change else None}


def neighbours():
    from gaia_overlap import unit
    every.northern()
    s = every.table("source")
    folders, path = bulk_folders(), HERE / "neighbours.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    listed = {x["source_id"] for x in stars()}

    def one(x):
        if x["source_id"] in done:
            return
        near = np.flatnonzero(np.abs(s["dec"] - x["dec"]) < NEAR)
        far = np.degrees(np.linalg.norm(unit(s["ra"][near], s["dec"][near]) - unit(np.array([x["ra"]]), np.array([x["dec"]])), axis=1))
        ids = {int(i) for i in s["source_id"][near[far < NEAR]]}
        found = []
        for got in blocks(int(x["source_id"]), folders, COLUMNS):
            own = got["source_id"].to_numpy()
            for i in [i for i in np.unique(own).tolist() if i in ids and str(i) not in listed][:MOST]:
                k = own == i
                day, g, ccds = (got[c].to_numpy(zero_copy_only=False)[k].astype(float) for c in COLUMNS[:3])
                ok = np.isfinite(day + g) & (ccds >= MIN_CCDS)
                if ok.sum() >= every.MEASURED:
                    found.append((day[ok], g[ok]))
        done[x["source_id"]] = [{**f, **beside(f, found)} for f in x["fades"]]
    ranked = [x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if any(f["confirmed"] for f in x["fades"])]
    with ThreadPoolExecutor(6) as pool:
        for n, _ in enumerate(pool.map(one, ranked), 1):
            if n % 20 == 0 or n == len(ranked):
                path.write_text(json.dumps(dict(done)), encoding="utf-8")
                print(f"{n} of {len(ranked)} stars", flush=True)
    sure = [(x, f) for x in ranked for f in done[x["source_id"]] if f["confirmed"] and f["neighbours measured then"] >= 5]
    print(f"confirmed fades with 5 neighbours or more measured then: {len(sure)}; with a fifth of them or more half as faint: {sum(f['share half as faint'] >= 0.2 for _, f in sure)}")


if __name__ == "__main__":
    {"list": choose, "curves": curves, "rank": rank, "neighbours": neighbours}[sys.argv[1]]()
