"""Stars a small telescope in Britain can measure, all over its sky: which of them
have eclipses that can be predicted, or a light that changes with no known cause
(docs/telescope-targets.md).

    python tools/gaia_north.py light    ESA's summaries of the light curves; keeps every file's part
    python tools/gaia_north.py vsx      VSX, the list of known variable stars, for the same sky
    python tools/gaia_north.py pick     the stars, with what Gaia has on each
    python tools/gaia_north.py study    every Gaia measurement of those that faded, or change slowly, with no known cause

With SSY_SKY=south the same is done for the sky south of SOUTHERNMOST, kept in south/ (the plan's southern sky, section 6, item 7):
not a telescope's sky from Britain, but the same search where the north's has been made.

Needs the packages of docs/environments/gaia-windows.txt. Nothing here depends on
where a radio telescope has pointed.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pyarrow as pa
import pyarrow.parquet
import requests
from astropy_healpix import HEALPix
from scipy.spatial import cKDTree

from gaia_everyone import LIGHT, MEASURED, PIXEL, PEAKS, LOPSIDED, SOURCE, ask, cells, light, light_measures, rarity
from gaia_overlap import OUT, unit
from gaia_rank import VIZIER

SOUTH = os.environ.get("SSY_SKY") == "south"
HERE = OUT / ("south" if SOUTH else "north")
SOUTHERNMOST = -5.0             # degrees: 30 up at its highest from 55 north; the south is all below it
G_LIMIT = 14.0                  # TelescopeYoke measures 10.5 to 16, to about 2% where a star is bright
BRIGHTEST = 10.5
RARE = 1e-4                     # the rarest share of like stars that counts as odd here
DEEP, GOOD = 0.1, 0.5           # magnitudes an eclipse must have; Gaia's own ranking of the fit, 0 to 1
SAME = 15.0                     # arcseconds: old surveys' places in VSX are that rough
ECLIPSE = ("source_id", "frequency", "frequency_error", "reference_time", "global_ranking", "derived_primary_ecl_phase", "derived_primary_ecl_depth",
           "derived_primary_ecl_duration", "derived_secondary_ecl_phase", "derived_secondary_ecl_depth", "derived_secondary_ecl_duration", "g_num_obs", "model_type")
HELD = 1000                     # stars a query


def pixels():
    """The level 8 pixels whose middles are far enough north, in order."""
    _, dec = HEALPix(nside=2 ** 8, order="nested").healpix_to_lonlat(np.arange(12 * 4 ** 8))
    return np.flatnonzero(dec.deg <= SOUTHERNMOST if SOUTH else dec.deg > SOUTHERNMOST)


def vsx():
    """VSX's stars of the same sky, an hour of right ascension at a time, kept as (ra, dec, name, type, period, brightest). All of them, however
    faint: VSX gives some red stars in blue light, where one of G 13 can be 19 (FASTT 308)."""
    def one(hour):
        path = HERE / "vsx_whole" / f"{hour:02d}.json"
        if path.exists():
            return
        reply = requests.get(VIZIER, params={"-source": "B/vsx/vsx", "RAJ2000": f"{hour * 15}..{hour * 15 + 15}", "DEJ2000": f"<{SOUTHERNMOST + 0.5}" if SOUTH else f">{SOUTHERNMOST - 0.5}",
                                             "-out": "RAJ2000,DEJ2000,Name,Type,Period,max", "-out.max": "unlimited"}, timeout=900)
        reply.raise_for_status()
        rows = [line.split("\t") for line in reply.text.splitlines() if line and line[0] != "#"]
        if not reply.text.endswith("\n\n"):                                              # VizieR ends a whole answer with a blank line
            raise RuntimeError(f"hour {hour}: the answer was cut short")
        rows = [[x.strip() for x in r] for r in rows[3:]]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([[float(r[0]), float(r[1]), *r[2:]] for r in rows]), encoding="utf-8")
        print(f"hour {hour}: {len(rows)}", flush=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, range(24)))


def rows_of(table, columns, ids):
    """{column: values} for some stars of one of Gaia's tables. Each answer is kept."""
    folder = HERE / table
    folder.mkdir(parents=True, exist_ok=True)

    def one(some):
        path = folder / f"{some[0]}_{some[-1]}_{len(some)}.parquet"
        if not path.exists():
            got = ask(f"SELECT {', '.join(columns)} FROM gaiadr4.{table} WHERE source_id IN ({', '.join(map(str, some))})")
            pa.parquet.write_table(got, path.with_suffix(".part"))
            path.with_suffix(".part").replace(path)
        return pa.parquet.read_table(path)
    ids = np.sort(ids)
    with ThreadPoolExecutor(3) as pool:
        got = pa.concat_tables(pool.map(one, [ids[i:i + HELD] for i in range(0, len(ids), HELD)]), promote_options="permissive")
    return {c: got[c].to_numpy(zero_copy_only=False) for c in got.column_names}


def in_vsx(ids, ra, dec, within=SAME):
    """{Gaia number: (name, type, period, brightest)} of the stars that VSX has within some arcseconds, its nearest. All 24 hours must be there."""
    files = sorted((HERE / "vsx_whole").glob("*.json"))
    if len(files) != 24:
        raise SystemExit(f"{len(files)} of VSX's 24 hours are here: run `vsx`")
    known = [r for f in files for r in json.loads(f.read_text(encoding="utf-8"))]
    far, which = cKDTree(unit(*np.array([r[:2] for r in known]).T)).query(unit(np.asarray(ra, float), np.asarray(dec, float)))
    return {int(i): known[w][2:] for i, d, w in zip(ids, far, which) if d < np.radians(within / 3600)}


def relist():
    """Looks the stars already picked up in the whole of VSX again, and says how many were wrongly called unlisted."""
    path = HERE / "picked.json"
    kept = json.loads(path.read_text(encoding="utf-8"))
    stars = kept["stars"]
    now = in_vsx([int(x["source_id"]) for x in stars], [x["ra"] for x in stars], [x["dec"] for x in stars])
    kinds = {"good pairs": lambda x: "eclipse" in x and (x["eclipse"]["derived_primary_ecl_depth"] or 0) >= DEEP and (x["eclipse"]["global_ranking"] or 0) >= GOOD,
             "odd light, no eclipses": lambda x: bool(x["odd"]) and "eclipse" not in x, "all": lambda x: True}
    for name, of in kinds.items():
        some = [x for x in stars if of(x)]
        before = [x for x in some if not x["vsx"]]
        print(f"{name}: {len(some)}, called unlisted {len(before)}, of them in VSX {sum(int(x['source_id']) in now for x in before)}, unlisted now {sum(int(x['source_id']) not in now for x in some)}")
    print("found now:", [(x["source_id"], *now[int(x["source_id"])][:2]) for x in stars if not x["vsx"] and int(x["source_id"]) in now][:40])
    for x in stars:
        x["vsx"] = now.get(int(x["source_id"]))
    kept["vsx"] = "the whole of it"
    path.write_text(json.dumps(kept), encoding="utf-8")


def pick():
    files = sorted((HERE / "light").glob("*.parquet"))
    got = pa.concat_tables([pa.parquet.read_table(f) for f in files], promote_options="permissive")
    s = {"source_id": got["source_id"].to_numpy(), **{f"light_{c}": got[c].to_numpy(zero_copy_only=False) for c in LIGHT[1:]}}
    _, first = np.unique(s["source_id"], return_index=True)
    s = {c: v[first] for c, v in s.items()}
    g = s["light_median_mag_g_fov"]
    _, place, near = np.unique(s["source_id"] // PIXEL[8], return_inverse=True, return_counts=True)
    cell = cells(g, s["light_median_mag_bp"] - s["light_median_mag_rp"], near[place].astype(float), parts=(12, 6, 3))             # not by how often each was measured, as gaia_everyone.py now does
    seen = (g >= BRIGHTEST) & (s["light_num_selected_g_fov"] >= MEASURED)
    odd = {m: rarity(v, cell) for m, v in light_measures(s, cell).items()}
    strange = seen & np.any([v <= RARE for v in odd.values()], 0)
    eclipsing = seen & (s["light_in_vari_eclipsing_binary"] == True)                  # noqa: E712 (None too)
    count = {"with a light curve": len(g), "of 10.5 and fainter, measured often enough": int(seen.sum()), "eclipsing, to Gaia": int(eclipsing.sum()),
             "odd light": int(strange.sum()), "odd in each": {m: int((seen & (v <= RARE)).sum()) for m, v in odd.items()}}
    print(count, flush=True)
    wanted = s["source_id"][strange | eclipsing]
    star, fit = rows_of("gaia_source", SOURCE, wanted), rows_of("vari_eclipsing_binary", ECLIPSE, s["source_id"][eclipsing])
    listed = in_vsx(star["source_id"], star["ra"], star["dec"])
    fits = {int(i): k for k, i in enumerate(fit["source_id"])}
    at = {int(i): k for k, i in enumerate(s["source_id"])}
    out = []
    for k, i in enumerate(map(int, star["source_id"])):
        if star["ipd_frac_multi_peak"][k] > PEAKS or star["ipd_gof_harmonic_amplitude"][k] > LOPSIDED or star["blended"][k] == True:                  # noqa: E712
            continue
        j = at[i]
        x = {"source_id": str(i), **{c: star[c][k] for c in ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "ruwe", "phot_variable_best_class")},
             "vsx": listed.get(i), "odd": {m: float(v[j]) for m, v in odd.items() if strange[j] and v[j] <= RARE},
             "range": float(s["light_max_mag_g_fov"][j] - s["light_min_mag_g_fov"][j]), "scatter": float(s["light_mad_mag_g_fov"][j]), "measured": int(s["light_num_selected_g_fov"][j])}
        if i in fits:
            f = fits[i]
            x["eclipse"] = {c: fit[c][f] for c in ECLIPSE[1:]}
        out.append(x)
    plain = json.loads(json.dumps(out, default=lambda v: v.item() if hasattr(v, "item") else str(v)).replace("NaN", "null"))
    deep = [x for x in plain if "eclipse" in x and (x["eclipse"]["derived_primary_ecl_depth"] or 0) >= DEEP and (x["eclipse"]["global_ranking"] or 0) >= GOOD]
    count |= {"single images among them": len(plain), "with a good fit and eclipses of 0.1 mag or more": len(deep), "and not in VSX": sum(not x["vsx"] for x in deep),
              "odd light, not eclipsing to Gaia, not in VSX": sum(bool(x["odd"]) and "eclipse" not in x and not x["vsx"] for x in plain)}
    (HERE / "picked.json").write_text(json.dumps({"count": count, "stars": plain}), encoding="utf-8")
    print(json.dumps(count, indent=1))


def faded(x):
    """A star not in VSX whose light fell in all three of Gaia's bands as it does for 1 in 10,000 like stars, or that changes slowly by as much."""
    return not x["vsx"] and ("fades" in x["odd"] or ("slow" in x["odd"] and x["range"] >= 0.1))


def study():
    from gaia_curves import bulk_folders, curve
    from gaia_rank import study as closely
    folders, path = bulk_folders(), HERE / "studied.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    stars = [x["source_id"] for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"] if faded(x)]

    def one(i):
        if i not in done:
            done[i] = {**closely(i, folders), "curve": curve(int(i), folders)}
    with ThreadPoolExecutor(4) as pool:
        for n, _ in enumerate(pool.map(one, stars), 1):
            if n % 10 == 0 or n == len(stars):
                path.write_text(json.dumps(dict(done)), encoding="utf-8")
                print(f"{n} of {len(stars)}", flush=True)


if __name__ == "__main__":
    {"light": lambda: light(pixels(), HERE / "light", G_LIMIT), "vsx": vsx, "pick": pick, "relist": relist, "study": study}[sys.argv[1]]()
