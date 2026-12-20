"""What can the search for odd light find? Made-up dips, fades and eclipses put into
the real Gaia measurements of ordinary northern stars, and scored as
`gaia_everyone.py score north` scores them (docs/gaia-everyone.md).

    python tools/gaia_inject.py sample     the measurements of a random sample of the stars scored; keeps every answer
    python tools/gaia_inject.py check      whether Gaia's own summaries come back from them
    python tools/gaia_inject.py run        the share of each kind of event found, by depth and length

Needs the packages of docs/environments/gaia-windows.txt, and gaia_everyone.py's
tables of the north. An event is added in magnitudes to each star's own
measurements at their own times, so the gaps, the noise and the faults are real.
A star keeps the group of like stars it is compared with. Gaia drops some measurements
as faulty; whether it would drop a real short event is not known, so the shares found are
the most that can be hoped for.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyarrow as pa
import pyarrow.parquet

import gaia_everyone as every
import gaia_fades
import gaia_fades_bands
from gaia_curves import BAD_DAYS, MIN_CCDS, blocks, bulk_folders

HERE = every.OUT / "inject"
DRAWN, EACH = 240, 20           # random stars whose blocks of a bulk file are read, and the most taken from a block, so that crowded sky counts no more than it should
COLUMNS = ("g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error", "bp_mag", "rp_mag")
STAGES = ("confirmed by a second measurement", "and not set aside as two levels", "and supported by all bands")
BANDS = ("g_fov", "bp", "rp")
DEPTHS = (0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
DUST = {"g_fov": 1.0, "bp": 1.27, "rp": 0.75}            # how much more a fine dust dims blue than red, for a star like the Sun
GREY = {"g_fov": 1.0, "bp": 1.0, "rp": 1.0}


def population():
    """The northern stars as score() compares them: their light's summaries, and each one's group."""
    every.northern()
    s = every.table("source")
    s = {c: s[c] for c in ("source_id", "phot_g_mean_mag", "bp_rp", "phot_g_n_obs")}
    more, _ = every.joined(s["source_id"], "light", [c for c in every.LIGHT[1:] if "in_vari" not in c])
    s.update({f"light_{c}": v for c, v in more.items()})
    _, near, many = np.unique(s["source_id"] // every.PIXEL[8], return_inverse=True, return_counts=True)
    return s, every.cells(s["phot_g_mean_mag"], s["bp_rp"], many[near].astype(float), every.looked_at(s))


def sample(seed=20261220):
    s, cell = population()
    good = s["source_id"][(s["light_num_selected_g_fov"] >= every.MEASURED) & (cell >= 0)]
    rng = np.random.default_rng(seed)
    folders, kept = bulk_folders(), HERE / "curves"
    kept.mkdir(parents=True, exist_ok=True)

    def one(job):
        star, own = job
        path = kept / f"{star}.parquet"
        if path.exists():
            return
        parts = list(blocks(int(star), folders, COLUMNS))
        got = pa.concat_tables(parts)
        ids = got["source_id"].to_numpy()
        here = np.intersect1d(np.unique(ids), good)
        some = np.random.default_rng(own).permutation(here[here != star])[:EACH - 1]
        pa.parquet.write_table(got.filter(pa.array(np.isin(ids, np.r_[some, star]))), path.with_suffix(".part"))
        path.with_suffix(".part").replace(path)
    stars = rng.choice(good, DRAWN, replace=False)
    with ThreadPoolExecutor(4) as pool:
        for n, _ in enumerate(pool.map(one, [(int(x), [seed, k]) for k, x in enumerate(stars)]), 1):
            if n % 20 == 0 or n == DRAWN:
                print(f"{n} of {DRAWN} blocks", flush=True)


def curves():
    """{Gaia number: {"t": days, "g_fov", "bp", "rp": magnitudes}} of the sample, by time, without the poorest and the bad days."""
    out = {}
    for path in sorted((HERE / "curves").glob("*.parquet")):
        t = pa.parquet.read_table(path)
        ids = t["source_id"].to_numpy()
        x = np.array([t[c].to_numpy(zero_copy_only=False).astype(float) for c in COLUMNS])
        order = np.lexsort((x[0], ids))
        ids, x = ids[order], x[:, order]
        for i, a, n in zip(*np.unique(ids, return_index=True, return_counts=True)):
            day, g, ccds, _, bp, rp = x[:, a:a + n]
            k = np.isfinite(day + g) & (ccds >= MIN_CCDS) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1]))
            out[int(i)] = {"t": day[k], "g_fov": g[k], "bp": bp[k], "rp": rp[k]}
    return out


def accepted(curve, least, most):
    """The measurements inside the range of Gaia's own summary in each band ({band: magnitude}): it drops faulty ones by rules it does not publish
    star by star, and a fade is scored by the extremes. One outside in G goes whole; in blue or red, only that colour's."""
    slack = 1e-4
    k = (curve["g_fov"] >= least["g_fov"] - slack) & (curve["g_fov"] <= most["g_fov"] + slack)
    out = {"t": curve["t"][k], "g_fov": curve["g_fov"][k]}
    for b in ("bp", "rp"):
        m = curve[b][k]
        with np.errstate(invalid="ignore"):
            out[b] = np.where((m >= least[b] - slack) & (m <= most[b] + slack), m, np.nan)
    return out


def trusted(s):
    """The sample's curves as Gaia's summaries took them, for the stars scored."""
    mine = curves()
    ids = np.array(sorted(mine))
    at = np.searchsorted(s["source_id"], ids)
    return {int(i): accepted(mine[i], *({b: s[f"light_{side}_mag_{b}"][k] for b in BANDS} for side in ("min", "max"))) for i, k in zip(ids, at)}


def summary(curve):
    """The figures of Gaia's `vari_summary` that the scores use."""
    out = {"light_num_selected_g_fov": len(curve["t"])}
    for b in BANDS:
        m = curve[b][np.isfinite(curve[b])]
        middle = np.median(m) if len(m) else np.nan
        out.update({f"light_median_mag_{b}": middle, f"light_min_mag_{b}": m.min() if len(m) else np.nan, f"light_max_mag_{b}": m.max() if len(m) else np.nan,
                    f"light_mad_mag_{b}": 1.4826 * np.median(np.abs(m - middle)) if len(m) else np.nan})
    g = curve["g_fov"]
    out["light_abbe_mag_g_fov"] = len(g) * np.sum(np.diff(g) ** 2) / (2 * (len(g) - 1) * np.sum((g - g.mean()) ** 2)) if len(g) > 2 and np.ptp(g) else np.nan
    return out


def check():
    s, _ = population()
    mine = trusted(s)
    ids = np.array(sorted(mine))
    at = np.searchsorted(s["source_id"], ids)
    rows = [summary(mine[i]) for i in ids]
    print(len(ids), "stars")
    for c in rows[0]:
        a, b = np.array([r[c] for r in rows], float), s[c][at].astype(float)
        ok = np.isfinite(a) & np.isfinite(b) & (b != 0)
        apart = a[ok] - b[ok]
        print(f"{c}: Gaia's median {np.median(b[ok]):.4f}; mine less Gaia's, 5, 50 and 95%: {np.percentile(apart, [5, 50, 95]).round(4).tolist()}; ratio {np.median(a[ok] / b[ok]):.3f}")


def dip(t, middle, width):
    """How much of its depth a smooth dip has at each time; `width` is the time it spends deeper than half."""
    return np.exp(-4 * np.log(2) * ((t - middle) / width) ** 2)


def eclipse(t, middle, period, width):
    return (np.abs((t - middle + period / 2) % period - period / 2) < width / 2).astype(float)


def events(rng):
    """{name: (colour, function of (times, first, last) giving the share of the depth at each time)}. Each star gets its own random times."""
    def when(first, last):
        return rng.uniform(first, last)
    out = {}
    for days in (0.5, 2, 10, 50, 200):
        for name, colour in (("dust", DUST), ("grey", GREY)):
            out[f"one dip of {days:g} days, {name}"] = colour, lambda t, a, z, d=days: dip(t, when(a, z), d)
    for many in (4, 20):
        out[f"{many} dips of 1 to 20 days at random, of random depth up to this, dust"] = DUST, lambda t, a, z, n=many: np.max(
            [rng.uniform() * dip(t, when(a, z), np.exp(rng.uniform(0, np.log(20)))) for _ in range(n)], axis=0)
    for period in (3, 30, 300):
        out[f"eclipses every {period} days, each a thirtieth of it long"] = GREY, lambda t, a, z, p=period: eclipse(t, when(a, a + p), p, p / 30)
    out["a steady fade from the first day to the last, dust"] = DUST, lambda t, a, z: (t - a) / (z - a)
    out["one flare of 2 hours"] = {b: -x for b, x in GREY.items()}, lambda t, a, z: dip(t, when(a, z), 1 / 12)
    return out


class Judge:
    """score()'s verdict on a star's light, were its summary another one: its place among the stars of its group, which stay as they are."""
    def __init__(self, s, cell):
        values = every.light_measures(s, cell)
        self.mad = every.usual(s["light_mad_mag_g_fov"], cell)
        order = np.argsort(cell, kind="stable")
        names, first = np.unique(cell[order], return_index=True)
        self.groups = {c: {m: np.sort(v[k][np.isfinite(v[k])]) for m, v in values.items()} for c, k in zip(names, np.split(order, first[1:])) if c >= 0}

    def odd(self, rows, cell, typical):
        """{measure: whether it alone makes the star odd}, whether any does, and whether gaia_fades.py's rule takes it. A channel's limit is shared
        among the measures that could be taken."""
        s = {c: np.array([r[c] for r in rows], float) for c in rows[0]}
        values = every.light_measures(s, cell, typical)
        share = {m: np.array([(len(g) - np.searchsorted(g, x, "left") + 1) / (len(g) + 1) if np.isfinite(x) else np.nan
                              for x, g in ((x, self.groups[c][m]) for x, c in zip(v, cell))]) for m, v in values.items()}
        known = np.sum([np.isfinite(v) for v in share.values()], axis=0)
        each = {m: np.nan_to_num(v, nan=9) * known <= every.LIMIT for m, v in share.items()}
        faded = gaia_fades.fading(np.nan_to_num(values["fades"], nan=-1), s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"])
        return each, np.any(list(each.values()), axis=0), faded


def after(curve, typical):
    """Whether a star taken by the rule of gaia_fades.py would get through what follows: a second measurement confirms a fade, it is not set aside for jumping between
    two levels, and both colours support it. A real star is also left out if it is in VSX, is a close double or has a kind from Gaia, which a made-up event can't be asked."""
    fades = gaia_fades.told(curve["t"], curve["g_fov"], curve["bp"], curve["rp"], typical)
    sure = [f["depth"] for f in fades if f["confirmed"]]
    jumps = gaia_fades.two_levels(curve["g_fov"], fades)
    got = gaia_fades_bands.share(curve["g_fov"], (curve["bp"], curve["rp"]), max(sure)) if sure else None
    return bool(sure), bool(sure) and not jumps, bool(sure) and not jumps and bool(got) and gaia_fades_bands.verdict(*got[:2], got[3]) == gaia_fades_bands.SUPPORTED


def run(seed=7):
    s, cell = population()
    judge, mine = Judge(s, cell), trusted(s)
    at = np.searchsorted(s["source_id"], sorted(mine))
    ids = [i for i, k in zip(sorted(mine), at) if len(mine[i]["t"]) >= every.MEASURED]
    at = np.searchsorted(s["source_id"], ids)
    own, typical = cell[at], judge.mad[at]
    _, plain, faded = judge.odd([summary(mine[i]) for i in ids], own, typical)
    out = {"stars": len(ids), "limit": every.LIMIT, "odd with nothing added": round(float(plain.mean()), 4), "faded with nothing added": round(float(faded.mean()), 4), "events": []}
    print(out, flush=True)
    ordinary = [k for k in range(len(ids)) if not plain[k] and not faded[k]]
    ids, own, typical = [ids[k] for k in ordinary], own[ordinary], typical[ordinary]
    kinds = events(np.random.default_rng(seed))
    for name, (colour, shape) in kinds.items():
        for depth in DEPTHS:
            rows, caught, held = [], [], []
            for i in ids:
                c = mine[i]
                part = shape(c["t"], c["t"][0], c["t"][-1])
                caught.append(part.max() >= 0.5)
                with_it = {"t": c["t"], **{b: c[b] + depth * colour[b] * part for b in BANDS}}
                rows.append(summary(with_it))
                held.append(after(with_it, rows[-1]["light_mad_mag_g_fov"]))
            each, found, faded = judge.odd(rows, own, typical)
            caught, held = np.array(caught), np.array(held) & np.array(faded)[:, None]
            out["events"].append({"event": name, "depth": depth, "measured at half depth or more": round(float(caught.mean()), 4), "found": round(float(found.mean()), 4),
                                  "found of those measured": round(float(found[caught].mean()), 4) if caught.any() else None, "faded": round(float(faded.mean()), 4),
                                  "faded of those measured": round(float(faded[caught].mean()), 4) if caught.any() else None,
                                  "then of those measured": {w: round(float(x), 4) for w, x in zip(STAGES, held[caught].mean(axis=0))} if caught.any() else None, "by": {m: round(float(v.mean()), 4) for m, v in each.items()}})
        print(name, [(e["depth"], e["measured at half depth or more"], e["found"], e["faded"], e["faded of those measured"], *(e["then of those measured"] or {}).values()) for e in out["events"][-len(DEPTHS):]], flush=True)
        (HERE / "found.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    {"sample": sample, "check": check, "run": run}[sys.argv[1]]()
