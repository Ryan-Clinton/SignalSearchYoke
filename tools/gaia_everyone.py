"""Every Gaia star in a recorded radio beam, listed by anyone or not: how many
there are, and which of the bright ones are odd, each measure apart
(docs/gaia-everyone.md).

    python tools/gaia_everyone.py fetch     Gaia's tables for the sky the beams cover; keeps every answer
    python tools/gaia_everyone.py light     the same stars' light-curve summaries
    python tools/gaia_everyone.py infrared  AllWISE beside them
    python tools/gaia_everyone.py score     the count, the scores and the list
    python tools/gaia_everyone.py fetch north     any of them with `north`: every star north of -5 degrees brighter than G 14, recorded or not

Both need the packages of docs/environments/gaia-windows.txt, and
`gaia_census.py count` to have been run.

The sky is taken in HEALPix pixels (level 8, 14 arcminutes), since the first
digits of a Gaia number are its pixel. Every source is counted, by pixels of
1.7 arcminutes. Stars brighter than G_LIMIT are kept one by one, with Gaia's
summary of their light curves and its findings from their motion.
"""
import csv
import gzip
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import fsspec
import numpy as np
import pyarrow as pa
import pyarrow.csv
import pyarrow.parquet
import requests
from astropy import units
from astropy_healpix import HEALPix
from scipy.spatial import cKDTree

import catalogues
from gaia_census import OTHERS, OUT, half_width, run_list
from gaia_overlap import unit
from gaia_rank import COLOURS, known

HERE = OUT / "everyone"
NORTH = False                   # the sky taken: the beams, or all of the north (`northern`)
G_LIMIT = 15.0
FULL = 50000                    # rows, where the archive cuts an answer short without saying so
BATCH = 100                     # pixels a query
INFRARED_BATCH = 100            # the same for AllWISE, whose match is slow
THREADS = 3
BULK = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariSummary/"
BULK_THREADS = 6
MEASURED = 20                   # measurements a light curve must have
FLOOR = 0.002                   # mag, the least scatter assumed
WISE = ("w1mpro", "w2mpro", "w3mpro", "cc_flags", "ext_flag", "ph_qual")
WISE_LIMIT = 14                 # W1; a star of G_LIMIT is brighter there unless it is blue
BIAS = 0.058                    # mas to add to every parallax: the mean of Gaia's own correction (`tentative_parallax_bias`) over 1.1 million stars to G 15, which scatters by 0.005
LIMIT = 0.001                   # the rarest share of like stars that counts as odd in a channel
LONGEST = 400                   # stars listed
EACH = 50                       # stars listed for each measure by itself
LEAD = 5888663397135458688
BY_MOTION = ("Orbital", "AstroSpectroSB1", "AstroSpectroSB2", "OrbitalAlternative")          # orbits of the light's centre
PEAKS, LOPSIDED = 2, 0.2        # over these Gaia's own images show a second star, which gives false companions
PIXEL = {8: 2 ** 35 * 4 ** 4, 11: 2 ** 35 * 4}         # Gaia numbers in a pixel of each level
SOURCE = ("source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "pmra", "pmdec", "ruwe", "ipd_frac_multi_peak",
          "ipd_gof_harmonic_amplitude", "visibility_periods_used", "phot_g_n_obs", "phot_g_mean_flux_over_error", "rv_nb_transits", "radial_velocity",
          "rv_renormalised_gof", "rvs_spec_sig_to_noise", "fraction_emission_lines", "fraction_double_lined", "phot_variable_flag",
          "phot_variable_best_class", "blended", "teff", "logg", "ag", "ebpminrp")
LIGHT = ("source_id", "num_selected_g_fov", "median_mag_g_fov", "min_mag_g_fov", "max_mag_g_fov", "mad_mag_g_fov", "abbe_mag_g_fov", "skewness_mag_g_fov",
         "std_dev_over_rms_err_mag_g_fov", "median_mag_bp", "max_mag_bp", "min_mag_bp", "mad_mag_bp", "median_mag_rp", "max_mag_rp", "min_mag_rp",
         "mad_mag_rp", "pearson_mag_bp_rp", "in_vari_eclipsing_binary", "in_vari_long_period_variable")
ORBIT = ("source_id", "solution_type", "subtype", "period", "period_error", "eccentricity", "inclination", "inclination_error", "semi_major_axis",
         "semi_major_axis_error", "significance", "gof", "flags")
BENT = ("source_id", "solution_type", "acceleration_ra", "acceleration_dec", "significance", "gof", "flags")
MASSES = ("source_id", "combination_method", "m1", "m2", "m2_lower", "m2_upper", "fluxratio")
NAMES = ("source_id", "dr3_source_id", "angular_distance", "magnitude_difference", "probable_match")
TABLES = {"source": (SOURCE, "gaia_source", " AND phot_g_mean_mag<{limit}"), "orbit": (ORBIT, "nss_two_body_orbit", ""), "bent": (BENT, "nss_acceleration_astro", ""), "masses": (MASSES, "nss_masses", "")}


def northern():
    """Take the whole northern sky in place of the beams: `gaia_north.py`'s, whose light curves are used."""
    global HERE, NORTH, G_LIMIT, BATCH, INFRARED_BATCH
    import gaia_north
    HERE, NORTH, G_LIMIT, BATCH, INFRARED_BATCH = gaia_north.HERE, True, gaia_north.G_LIMIT, 1000, 300


def beams(fine=False):
    """(ra, dec, half-power radius) in degrees of each place the telescopes recorded, the widest beam it had there. `fine`:
    only of recordings with a file of channels of about 3 Hz, which is what a search needs."""
    places = {}
    for r in json.loads(gzip.decompress((OUT / "recordings.json.gz").read_bytes())):
        key = round(r["ra"], 2), round(r["dec"], 2)
        for b in r["bands"]:
            if b["fine"] or not fine:
                places[key] = max(places.get(key, 0), half_width(r["telescope"], b["mhz"]))
    return np.array([(ra, dec, w) for (ra, dec), w in sorted(places.items())])


def covered(places, level):
    """The pixels of a level that any of the beams touches, in order."""
    sky = HEALPix(nside=2 ** level, order="nested")
    got = set()
    for ra, dec, w in places:
        got.update(sky.cone_search_lonlat(ra * units.deg, dec * units.deg, w * units.deg).tolist())
    return sorted(got)


def ranges(pixels, level=8):
    """The Gaia numbers of some pixels as [first, last] runs, neighbours joined."""
    runs = []
    for p in pixels:
        if runs and runs[-1][1] + 1 == p * PIXEL[level]:
            runs[-1][1] += PIXEL[level]
        else:
            runs.append([p * PIXEL[level], (p + 1) * PIXEL[level] - 1])
    return runs


class TooLong(Exception):
    """The archive stopped the query: it allows a minute."""


def ask(query):
    """A DR4 query's table, from ESA's archive or Potsdam's copy (catalogues.GAIA_DR4, each in turn), asked again after a pause."""
    why = []
    for k in range(6):
        for name, url, _ in catalogues.GAIA_DR4:
            try:
                reply = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=600)
                if reply.ok and not reply.text.lstrip().startswith("<"):
                    catalogues.ANSWERED["Gaia DR4"] = name
                    return pyarrow.csv.read_csv(io.BytesIO(reply.content))
                if reply.status_code == 408:
                    raise TooLong(query[:200])
                why.append(f"{name} {reply.status_code}")
            except requests.RequestException as e:
                why.append(f"{name} {type(e).__name__}")
        time.sleep(5 * 2 ** k)
    raise catalogues.Unanswered("Gaia DR4", [w.split(" ", 1) for w in why])


def whole(select, pixels, ask=ask):
    """The answer for some pixels, in halves when it is full or takes too long. `select` makes the query from the condition on source_id."""
    try:
        got = ask(select("(" + " OR ".join(f"source_id BETWEEN {a} AND {z}" for a, z in ranges(pixels)) + ")"))
        if got.num_rows < FULL:
            return [got] if got.num_rows else []
    except TooLong:
        if len(pixels) == 1:
            raise
    if len(pixels) == 1:
        raise RuntimeError(f"pixel {pixels[0]} alone fills an answer")
    half = len(pixels) // 2
    return whole(select, pixels[:half], ask) + whole(select, pixels[half:], ask)


def touches(region, pixels):
    """Whether a bulk file's region, a HEALPix address as a face and a digit a level, holds any of the level 8 pixels (in order)."""
    digits = region[1:]
    first = (int(region[0], 16) * 4 ** len(digits) + int(digits or "0", 4)) * 4 ** (8 - len(digits))
    return np.searchsorted(pixels, first) < np.searchsorted(pixels, first + 4 ** (8 - len(digits)))


def light_files(pixels):
    """The bulk files of light-curve summaries that hold any of the level 8 pixels."""
    files = [line.split("\t")[0].removeprefix("./") for line in requests.get(BULK + "_data_file_sizes.txt", timeout=120).text.splitlines()]
    return [f for f in files if "region=" in f and touches(f.split("region=")[1].split("/")[0], pixels)]


def light(pixels=None, folder=None, limit=None):
    """The summaries of the light curves, from ESA's bulk files, which are far quicker than its archive for this table:
    of the stars in some level 8 pixels (those of the sky taken), brighter than a limit."""
    pixels = wanted() if pixels is None else pixels
    folder, limit = folder or HERE / "light", limit or G_LIMIT + (0 if NORTH else 0.3)
    files = light_files(pixels)

    def one(name):
        path = folder / name.rsplit("/", 1)[1]
        for k in range(4):
            if path.exists():
                return
            try:
                with fsspec.open(BULK + name, block_size=2 ** 20).open() as f:
                    got = pa.parquet.read_table(f, columns=list(LIGHT))
            except Exception:
                if k == 3:
                    raise
                time.sleep(5 * 2 ** k)
                continue
            keep = (got["median_mag_g_fov"].to_numpy() < limit) & np.isin(got["source_id"].to_numpy() // PIXEL[8], pixels)
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(".part")
            pa.parquet.write_table(got.filter(pa.array(keep)), part)
            part.replace(path)
    with ThreadPoolExecutor(BULK_THREADS) as pool:
        for n, _ in enumerate(pool.map(one, files), 1):
            if n % 50 == 0 or n == len(files):
                print(f"{n} of {len(files)} bulk files", flush=True)


def wanted():
    """The level 8 pixels of the sky taken, in order."""
    import gaia_north
    return gaia_north.pixels() if NORTH else np.array(covered(beams(), 8))


def batches(size=None):
    pixels, size = wanted().tolist(), size or BATCH
    return [pixels[i:i + size] for i in range(0, len(pixels), size)]


def every_batch(jobs, select_of):
    """Asks for each (kind, pixels) not there yet, and keeps each answer whole."""
    def make(kind, batch):
        path = HERE / kind / f"{batch[0]}_{batch[-1]}_{len(batch)}.parquet"
        if path.exists():
            return
        parts = whole(select_of(kind), batch)
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        pa.parquet.write_table(pa.concat_tables(parts, promote_options="permissive") if parts else pa.table({"source_id": pa.array([], pa.int64())}), part)
        part.replace(path)

    def one(job):
        try:
            return make(*job)
        except Exception as e:
            return f"{job[0]} from pixel {job[1][0]}: {e!r}"[:300]
    failed = 0
    with ThreadPoolExecutor(THREADS) as pool:
        for n, why in enumerate(pool.map(one, jobs), 1):
            failed += bool(why)
            if why or n % 60 == 0 or n == len(jobs):
                print(why or f"{n} of {len(jobs)} answers", flush=True)
    if failed:
        raise SystemExit(f"{failed} answers missing: run again")


def fetch():
    def select_of(kind):
        if kind == "count":
            return lambda where: f"SELECT source_id/{PIXEL[11]} AS pixel, COUNT(*) AS n FROM gaiadr4.gaia_source WHERE {where} GROUP BY pixel"
        if kind == "names":                 # which DR3 source each one is: the same number need not be the same star
            return lambda where: (f"SELECT d.{', d.'.join(NAMES)} FROM gaiadr4.dr3_neighbourhood AS d JOIN gaiadr4.gaia_source AS g ON g.source_id=d.source_id "
                                  f"WHERE {where.replace('source_id', 'g.source_id')} AND g.phot_g_mean_mag<{G_LIMIT}")
        columns, name, more = TABLES[kind]
        return lambda where: f"SELECT {', '.join(columns)} FROM gaiadr4.{name} WHERE {where}{more.format(limit=G_LIMIT)}"
    every_batch([(kind, b) for b in batches() for kind in (*(() if NORTH else ("count",)), *TABLES, "names")], select_of)


def table(kind):
    """{column: values} of every answer of one kind, each Gaia number once."""
    parts = [pa.parquet.read_table(f) for f in sorted((HERE / kind).glob("*.parquet"))]
    got = pa.concat_tables([t for t in parts if t.num_rows], promote_options="permissive")
    if kind == "orbit":                     # a star with several solutions keeps one made from its motion
        got = got.take(np.argsort(~np.isin(got["solution_type"].to_numpy(zero_copy_only=False).astype(str), BY_MOTION), kind="stable"))
    if kind == "names":                     # Gaia's own judgement that the two are one object, by place, motion and brightness
        got = got.filter(pa.array([str(x).lower() == "true" for x in got["probable_match"].to_pylist()]))
    key = got["pixel" if kind == "count" else "source_id"].to_numpy()
    _, first = np.unique(key, return_index=True)
    return {c: got[c].to_numpy(zero_copy_only=False)[first] for c in got.column_names}


def held(ra, dec, places):
    """Whether each place in the sky is inside a beam."""
    out = np.zeros(len(ra), bool)
    tree, middles, reach = cKDTree(unit(ra, dec)), unit(places[:, 0], places[:, 1]), 2 * np.sin(np.radians(places[:, 2]) / 2)
    for i in range(0, len(places), 2000):
        for inside in tree.query_ball_point(middles[i:i + 2000], reach[i:i + 2000], workers=4):
            out[inside] = True
    return out


def cells(*by, parts=(8, 4, 2, 4)):
    """A cell for each star: equal parts by the first quantity, each cut into equal parts by the second, and so on. -1 where one is missing."""
    ok = np.all([np.isfinite(b) for b in by], axis=0)
    cell = np.where(ok, 0, -1)
    for b, n in zip(by, parts):
        new = np.full(len(cell), -1)
        for c in np.unique(cell[ok]):
            k = np.flatnonzero(cell == c)
            new[k[np.argsort(b[k], kind="stable")]] = c * n + np.arange(len(k)) * n // len(k)
        cell = new
    return cell


def rarity(value, cell, seed=1):
    """For each star the share of its cell with a value as high or higher: ties share theirs. NaN where either is missing."""
    out = np.full(len(value), np.nan)
    ok = np.isfinite(value) & (cell >= 0)
    for c in np.unique(cell[ok]):
        k = np.flatnonzero(ok & (cell == c))
        v = np.sort(value[k])
        out[k] = (len(k) - np.searchsorted(v, value[k], "left")) / len(k)
    return out


def together(rare, cell, limit, seed=1, tries=200):
    """For each pair of channels: the stars odd in both, beside the number when one channel is dealt out again among the
    stars of the same cell that have both, which keeps brightness, colour and crowding and breaks any other tie."""
    rng, names, out = np.random.default_rng(seed), list(rare), {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = np.isfinite(rare[a]) & np.isfinite(rare[b]) & (cell >= 0)
            odd_a, odd_b, c = rare[a][both] <= limit, rare[b][both] <= limit, cell[both]
            size = np.bincount(c)
            na, nb = np.bincount(c, odd_a, len(size)).astype(int), np.bincount(c, odd_b, len(size)).astype(int)
            chance = np.array([rng.hypergeometric(na, size - na, nb).sum() for _ in range(tries)])
            out[f"{a} and {b}"] = {"stars": int(both.sum()), "odd_in_both": int((odd_a & odd_b).sum()), "by_chance": round(float(chance.mean()), 2),
                                   "by_chance_at_most": int(np.percentile(chance, 97.5))}
    return out


def alike(cases, pool, traits, each=5, seed=1):
    """For each case, `each` stars of the pool nearest it in the traits (each scaled by its spread): the matched controls.
    A control is used once."""
    rng = np.random.default_rng(seed)
    x = np.stack([(t - np.nanmedian(t)) / (1.4826 * np.nanmedian(np.abs(t - np.nanmedian(t))) or 1) for t in traits], 1)
    cases, pool = cases[np.isfinite(x[cases]).all(1)], pool[np.isfinite(x[pool]).all(1)]
    _, near = cKDTree(x[pool]).query(x[cases], k=min(each * 10, len(pool)))
    used, out = np.zeros(len(pool), bool), []
    for k in rng.permutation(len(cases)):
        free = near[k][~used[near[k]]][:each]
        used[free] = True
        out.append((cases[k], pool[free]))
    return out


def joined(ids, kind, columns):
    """Columns of another table beside the stars, NaN (or None, for words) where a star is not in it."""
    got, out = table(kind), {}
    at = np.minimum(np.searchsorted(got["source_id"], ids), len(got["source_id"]) - 1)
    there = got["source_id"][at] == ids
    for c in columns:
        v = got[c]
        out[c] = np.where(there, v[at], None) if v.dtype == object else np.where(there, v[at].astype(float), np.nan)
    return out, there


def numbers_before(ids, names):
    """The DR3 number of each star, by Gaia's own table of which are probably one object. -1 where there is none, or where two stars claim the same one."""
    at = np.minimum(np.searchsorted(names["source_id"], ids), len(names["source_id"]) - 1)
    claimed, times = np.unique(names["dr3_source_id"], return_counts=True)
    before = names["dr3_source_id"][at]
    return np.where((names["source_id"][at] == ids) & ~np.isin(before, claimed[times > 1]), before, -1)


def left_out(light, ids, limit):
    """The stars with a light curve that Gaia's main table does not have, for it holds only those whose place and brightness are both sound. Nothing here scores them."""
    bright = light["median_mag_g_fov"] < limit - 0.2                 # its mean, by which the main table was cut, may differ from the median
    return light["source_id"][bright & ~np.isin(light["source_id"], ids)]


def gather():
    """{column: values} for every star brighter than G_LIMIT in a beam, and the count of all of Gaia's sources there. Of the whole north the
    faint sources are not counted: a star's crowd is then its bright neighbours, in a pixel of 14 arcminutes."""
    places = beams()
    for kind in ("source", "orbit", "bent", "masses", "names", "light"):              # nothing is scored from part of the sky
        there = {f.name for f in (HERE / kind).glob("*.parquet")}
        due = {f.rsplit("/", 1)[1] for f in light_files(wanted())} if kind == "light" else {f"{b[0]}_{b[-1]}_{len(b)}.parquet" for b in batches()}
        if due - there:
            raise SystemExit(f"{len(due - there)} of {len(due)} files of {kind} are missing")
    s = table("source")
    without = len(left_out(table("light"), s["source_id"], G_LIMIT))
    inside = np.ones(len(s["ra"]), bool) if NORTH else held(s["ra"], s["dec"], places)
    s = {c: v[inside] if v.dtype == object or v.dtype == bool else v[inside].astype(np.int64 if c == "source_id" else float) for c, v in s.items()}
    s["recorded_finely"] = held(s["ra"], s["dec"], beams(fine=True))
    if NORTH:
        _, near, many = np.unique(s["source_id"] // PIXEL[8], return_inverse=True, return_counts=True)
        s["crowd"], total = many[near].astype(float), {"sky": "north of -5 degrees"}
    else:
        count = table("count")
        lon, lat = HEALPix(nside=2 ** 11, order="nested").healpix_to_lonlat(count["pixel"])
        kept = held(lon.deg, lat.deg, places)
        near = np.minimum(np.searchsorted(count["pixel"], s["source_id"] // PIXEL[11]), len(count["pixel"]) - 1)
        s["crowd"] = np.where(count["pixel"][near] == s["source_id"] // PIXEL[11], count["n"][near], np.nan).astype(float)
        total = {"sources_in_beams": int(count["n"][kept].sum()), "square_degrees": round(int(kept.sum()) * 41252.96 / (12 * 4 ** 11))}
    for kind, columns in (("light", LIGHT[1:]), ("orbit", ORBIT[1:]), ("bent", ("significance", "acceleration_ra", "acceleration_dec")), ("masses", MASSES[1:])):
        more, there = joined(s["source_id"], kind, columns)
        s.update({f"{kind}_{c}": v for c, v in more.items()}, **{f"in_{kind}": there})
    s["w1_w2"] = s["w1_w3"] = np.full(len(s["ra"]), np.nan)
    if len(list((HERE / "infrared").glob("*.parquet"))) == len(batches(INFRARED_BATCH)):              # all of it or none
        s["dr3_source_id"] = before = numbers_before(s["source_id"], table("names"))
        ir, _ = joined(before, "infrared", ("number_of_mates", *WISE))
        good = [np.array([q is not None and str(q)[k:k + 1] in tuple("AB") and str(c).zfill(4)[k] == "0" for q, c in zip(ir["ph_qual"], ir["cc_flags"])]) for k in range(3)]
        sharp = (ir["ext_flag"] == 0) & (ir["number_of_mates"] == 0) & (ir["w1mpro"] > 8)             # brighter ones saturate
        s["w1_w2"] = np.where(good[0] & good[1] & sharp, ir["w1mpro"] - ir["w2mpro"], np.nan)
        s["w1_w3"] = np.where(good[0] & good[2] & sharp, ir["w1mpro"] - ir["w3mpro"], np.nan)
    return s, {**total, "light curves in these pixels of stars not in Gaia's main table, not scored": without, "brighter_than": G_LIMIT, "stars": int(inside.sum())}


def infrared():
    """AllWISE beside DR3's stars, by the match that Gaia's archive holds. `gather` finds which DR4 star each is."""
    def select(where):
        return (f"SELECT n.source_id, n.number_of_mates, {', '.join('w.' + c for c in WISE)} FROM gaiadr3.allwise_best_neighbour AS n "
                f"JOIN gaiadr1.allwise_original_valid AS w ON w.allwise_oid=n.allwise_oid WHERE {where.replace('source_id', 'n.source_id')} AND w.w1mpro<{WISE_LIMIT}")
    every_batch([("infrared", b) for b in batches(INFRARED_BATCH)], lambda kind: select)


def single(s):
    """Whether Gaia's own images show no second star. It leaves the second figure blank for nearly every star it has an
    orbit for, so a blank is no sign of one."""
    return (s["ipd_frac_multi_peak"] <= PEAKS) & ~(s["ipd_gof_harmonic_amplitude"] > LOPSIDED)


def swung(s):
    """Whether Gaia has a sound orbit of the light's centre."""
    return np.isin(s["orbit_solution_type"].astype(str), BY_MOTION) & (s["orbit_significance"] >= 5) & (s["orbit_gof"] < 3) & single(s)


def usual(value, cell):
    """The median of a quantity in each star's cell."""
    out = np.full(len(value), np.nan)
    ok = np.isfinite(value) & (cell >= 0)
    for c in np.unique(cell[ok]):
        k = ok & (cell == c)
        out[k] = np.median(value[k])
    return out


def light_measures(s, cell, typical=None):
    """{measure: value} of the light curves, higher for odder. Each is compared only with stars of like brightness, colour and crowding.
    `typical` is the usual scatter of each star's group, worked out from these stars unless given."""
    many = s["light_num_selected_g_fov"] >= MEASURED
    mad = s["light_mad_mag_g_fov"]
    typical = usual(mad, cell) if typical is None else typical
    floor = np.maximum(mad, np.maximum(FLOOR, typical))
    middle = s["light_median_mag_g_fov"]

    def band(b, way):
        """How far the same way the blue or red light went, in its own scatter."""
        far = s[f"light_max_mag_{b}"] - s[f"light_median_mag_{b}"] if way > 0 else s[f"light_median_mag_{b}"] - s[f"light_min_mag_{b}"]
        return far / np.maximum(s[f"light_mad_mag_{b}"], FLOOR)

    def all_three(g, way):
        """The least of the three. 0 when a band moved by less than COLOURS of the magnitudes G did: Gaia sees a close double
        now as one star and now as two, which jumps in G alone."""
        colours = np.minimum(*(band(b, way) * np.maximum(s[f"light_mad_mag_{b}"], FLOOR) for b in ("bp", "rp")))
        return np.where(many & np.isfinite(colours + g), np.where(colours >= COLOURS * g, np.minimum(g / floor, np.minimum(band("bp", way), band("rp", way))), 0.0), np.nan)
    unrest = np.minimum(mad, np.minimum(s["light_mad_mag_bp"], s["light_mad_mag_rp"]))
    return {"fades": all_three(s["light_max_mag_g_fov"] - middle, 1), "brightens": all_three(middle - s["light_min_mag_g_fov"], -1),
            "restless": np.where(many, unrest, np.nan), "slow": np.where(many & np.isfinite(unrest + s["light_abbe_mag_g_fov"]), np.where((mad > 2 * typical) & (unrest >= COLOURS * mad), 1 - s["light_abbe_mag_g_fov"], 0.0), np.nan)}


def measures(s, cell):
    """{channel: {measure: value}}, higher for odder: the light curves' measures, and those of Gaia's other findings. NaN is not known: too
    little measured, or a finding that fails its checks. 0 is judged and usual; in motion, that Gaia published no orbit or bend for a star whose
    images are single and whose distance is sound."""
    parallax = s["parallax"] + BIAS
    years, size = s["orbit_period"] / 365.25, s["orbit_semi_major_axis"] / parallax
    sure = swung(s) & (parallax > 5 * s["parallax_error"])
    judged = single(s) & (parallax > 5 * s["parallax_error"])
    function = np.where(sure & (size > 0), size ** 3 / years ** 2, np.where(judged & ~s["in_orbit"], 0.0, np.nan))           # Suns: what a dark companion would need at the least
    bend = np.where(judged & (s["bent_significance"] >= 5), np.hypot(s["bent_acceleration_ra"], s["bent_acceleration_dec"]) / parallax, np.where(judged & ~s["in_bent"], 0.0, np.nan))
    absolute = s["phot_g_mean_mag"] + 5 * np.log10(np.maximum(parallax, 1e-3) / 100) - np.nan_to_num(s["ag"])
    colour = s["bp_rp"] - np.nan_to_num(s["ebpminrp"])
    placed = (parallax > 10 * s["parallax_error"]) & np.isfinite(absolute + colour) & np.isfinite(s["ag"])
    lonely = np.full(len(colour), np.nan)
    lonely[placed] = np.log10(cKDTree(np.stack([colour[placed] / 0.1, absolute[placed] / 0.5], 1)).query(
        np.stack([colour[placed] / 0.1, absolute[placed] / 0.5], 1), k=21)[0][:, -1].clip(1e-6))
    return {"light": light_measures(s, cell),
            "motion": {"dark companion": function, "bent path": bend},
            "emission": {"emission lines": np.where(s["rvs_spec_sig_to_noise"] >= 10, s["fraction_emission_lines"], np.nan)},
            "place": {"alone in brightness and colour": lonely},
            "infrared": {"excess at 4.6 micrometres": s["w1_w2"], "excess at 12 micrometres": s["w1_w3"]}}


def share(stars, odd):
    n = len(stars)
    return {"stars": n, "odd": int(odd[stars].sum()), "share": round(float(odd[stars].mean()), 5) if n else None}


def in_pairs(s, fades, runs):
    """How often a fading and an unseen companion come together, beside like stars that have only the one."""
    eclipsing = np.array([c == "ECL" for c in s["phot_variable_best_class"]]) | (s["light_in_vari_eclipsing_binary"] == True)         # noqa: E712 (None too)
    alone, orbit = single(s), swung(s) & np.isfinite(s["orbit_inclination"])
    neither = ~s["in_orbit"] & ~s["in_bent"] & alone
    traits = [s["phot_g_mean_mag"], s["bp_rp"], s["parallax"], s["light_num_selected_g_fov"], s["crowd"]]
    ok, out = np.isfinite(fades) & ~eclipsing, {}
    lead = np.flatnonzero(s["source_id"] == LEAD)
    if len(lead):
        depth = float(fades[lead[0]])
        for name, cases in (("orbit", orbit), ("orbit seen within 10 degrees of edge-on", orbit & (np.abs(s["orbit_inclination"] - 90) <= 10)),
                            ("orbit of over 1,000 days", orbit & (s["orbit_period"] > 1000))):
            pairs = alike(np.flatnonzero(cases & ok), np.flatnonzero(neither & ok), traits)
            out[f"as deep a fading as {LEAD} ({depth:.1f}), {name}"] = {
                "with": share(np.array([a for a, _ in pairs], int), fades >= depth), "like stars without": share(np.concatenate([b for _, b in pairs] or [[]]).astype(int), fades >= depth)}
        a = lead[0]
        like = orbit & ok & (np.abs(s["phot_g_mean_mag"] - s["phot_g_mean_mag"][a]) < 0.5) & (np.abs(s["bp_rp"] - s["bp_rp"][a]) < 0.2)
        edge = like & (np.abs(s["orbit_inclination"] - 90) <= 10)
        out[f"like {LEAD}"] = {"of like brightness and colour": int(((np.abs(s["phot_g_mean_mag"] - s["phot_g_mean_mag"][a]) < 0.5) & (np.abs(s["bp_rp"] - s["bp_rp"][a]) < 0.2) & ok).sum()),
                               "and an orbit": int(like.sum()), "and edge-on": int(edge.sum()), "and as deep a fading": int((edge & (fades >= depth)).sum()),
                               "orbit at any angle and as deep a fading": int((like & (fades >= depth)).sum())}
    listed = np.isin(s["source_id"], runs) & alone & ~eclipsing
    companion = (orbit | (s["bent_significance"] >= 5)) & alone
    pairs = alike(np.flatnonzero(listed), np.flatnonzero(~np.isin(s["source_id"], runs) & alone & ~eclipsing & np.isfinite(fades)), traits)
    out["an unseen companion, among the dip catalogue's stars"] = {"with": share(np.array([a for a, _ in pairs], int), companion),
                                                                   "like stars without": share(np.concatenate([b for _, b in pairs] or [[]]).astype(int), companion)}
    return out


def published():
    """The Gaia numbers on the lists of strange stars this project holds: the dip catalogue's, and gaia-dr4-anomalies'."""
    ids = {int(r["source_id"]) for r in run_list()}
    for name in OTHERS:
        with open(OUT / "inputs" / name, encoding="utf-8", newline="") as f:
            ids |= {int(r["source_id"]) for r in csv.DictReader(f)}
    return np.array(sorted(ids))


def catalogued(picked, s):
    """{index: names} of the picked stars VSX, the list of variable stars, has within 3 arcseconds. Answers are kept."""
    path = HERE / "vsx.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def one(k):
        name = str(s["source_id"][k])
        if name not in kept:
            kept[name] = known(s["ra"][k], s["dec"][k])
    with ThreadPoolExecutor(6) as pool:
        for n, _ in enumerate(pool.map(one, picked)):
            if n % 500 == 499:
                path.write_text(json.dumps(dict(kept)), encoding="utf-8")
    path.write_text(json.dumps(kept), encoding="utf-8")
    return {int(k): "; ".join(kept[str(s["source_id"][k])]) for k in picked if kept[str(s["source_id"][k])]}


def coverage(some, rare):
    """How many stars a channel could judge, how many of those are odd, and for how many it can say nothing; and for each measure, how many it judged and how many of those showed nothing at all."""
    known = np.isfinite(rare)
    return {"judged": int(known.sum()), "odd": int((rare[known] <= LIMIT).sum()), "not known": int((~known).sum()),
            "measures": {m: {"judged": int(np.isfinite(v).sum()), "nothing found": int((v == 0).sum())} for m, v in some.items()}}


def looked_at(s):
    """How often Gaia measured each star. The more often, the further its extremes lie, and the finer an orbit it can have: so stars are compared
    with others seen as often. Where there is no light curve it is the count of readings, nine to a passage."""
    n = s["light_num_selected_g_fov"]
    return np.where(np.isfinite(n), n, s["phot_g_n_obs"] / 9)


def score():
    s, total = gather()
    cell = cells(s["phot_g_mean_mag"], s["bp_rp"], s["crowd"], looked_at(s))
    values = measures(s, cell)
    rare, best, by_measure = {}, {}, {}
    for channel, some in values.items():
        each = by_measure[channel] = {m: rarity(v, cell) for m, v in some.items()}
        stack = np.stack(list(each.values()))
        seen = np.isfinite(stack).any(0)
        low = np.where(np.isfinite(stack), stack, np.inf)
        rare[channel] = np.where(seen, np.minimum(1, low.min(0) * np.isfinite(stack).sum(0)), np.nan)
        best[channel] = np.array(list(each))[low.argmin(0)]
    sharp = single(s) & np.array([not x for x in s["blended"].tolist()])    # DR4 gives 0, 1 or 2 (None too); before 30 December 2026 this let 2 through, never among single stars
    out = {**total, "coverage": {c: coverage(values[c], rare[c]) for c in rare}, "stars_with_each_channel": {c: int(np.isfinite(v).sum()) for c, v in rare.items()}, "limit": LIMIT,
           "odd_in_each": {c: int((v <= LIMIT).sum()) for c, v in rare.items()},
           "pairs": together(rare, cell, LIMIT), "pairs_single_images": together({c: np.where(sharp, v, np.nan) for c, v in rare.items()}, cell, LIMIT)}
    runs = np.array([int(r["source_id"]) for r in run_list()])
    listed = np.isin(s["source_id"], published())
    out["companions_and_fadings"] = in_pairs(s, values["light"]["fades"], runs)
    stack = np.stack(list(rare.values()))
    odd = (stack <= LIMIT).sum(0)
    order = np.lexsort((np.nansum(np.log10(np.maximum(stack, 1e-7)), 0), -odd))
    picked = [k for k in order if sharp[k] and odd[k] >= 2][:LONGEST]
    two, named = (odd >= 2) & sharp, np.array([bool(c) for c in s["phot_variable_best_class"]])
    stars = np.flatnonzero(two)
    # a star may be odd in one way only and still be the oddest there is: the rarest by each measure, whatever the others say
    firsts = {f"{c}: {m}": (lambda k: k[np.lexsort((-values[c][m][k], v[k]))][:EACH])(np.flatnonzero(sharp & (v <= LIMIT))) for c, some in by_measure.items() for m, v in some.items()}
    vsx = catalogued(np.unique(np.concatenate([stars, *firsts.values()])), s)
    new = np.array([k for k in stars if not listed[k] and k not in vsx and not named[k]], int)
    out["breakdown"] = {"all of Gaia's sources in beams": total.get("sources_in_beams"), f"brighter than G {G_LIMIT:.0f}": len(odd),
                        "with a light curve of enough measurements": int((s["light_num_selected_g_fov"] >= MEASURED).sum()),
                        "with a recording of fine channels": int(s["recorded_finely"].sum()),
                        "with an orbit or a bent path found by Gaia": int((s["in_orbit"] | s["in_bent"]).sum()),
                        **{f"odd in {c}": int((v <= LIMIT).sum()) for c, v in rare.items()}, "odd in two or more": int((odd >= 2).sum()),
                        "and with a single image": len(stars), "and on none of the published lists held here": int((~listed[stars]).sum()),
                        "and not in VSX, nor given a variable class by Gaia": len(new), "and recorded in fine channels": int(s["recorded_finely"][new].sum())}
    keep = ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "ruwe", "phot_variable_best_class", "orbit_solution_type", "orbit_period", "orbit_inclination",
            "orbit_significance", "bent_significance", "masses_m1", "masses_m2", "fraction_emission_lines", "w1_w2", "w1_w3")

    def plain(v):
        return None if v is None or (isinstance(v, float) and not np.isfinite(v)) else round(float(v), 5) if isinstance(v, (float, np.floating)) else v
    def row(k):
        return {"source_id": str(s["source_id"][k]), "odd_in": {c: [best[c][k].item(), plain(float(rare[c][k]))] for c in rare if rare[c][k] <= LIMIT},
                "not_known": [c for c in rare if not np.isfinite(rare[c][k])],
                    "on_a_published_list": bool(listed[k]), "vsx": vsx.get(int(k)), "recorded_finely": bool(s["recorded_finely"][k]), **{c: plain(s[c][k]) for c in keep}}
    out["list"] = [row(k) for k in picked]
    out["by_measure"] = {name: [{"share": plain(float(by_measure[name.split(": ")[0]][name.split(": ")[1]][k])), "value": plain(float(values[name.split(": ")[0]][name.split(": ")[1]][k])), **row(k)} for k in ks]
                         for name, ks in firsts.items()}
    (OUT / f"{HERE.name}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("list", "by_measure")}, indent=1))


if __name__ == "__main__":
    if "north" in sys.argv[2:]:
        northern()
    {"fetch": fetch, "light": light, "infrared": infrared, "score": score}[sys.argv[1]]()
