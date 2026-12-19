"""A first ranked list of odd stars with radio recordings, and what makes each odd.

    python tools/gaia_rank.py           needs pyarrow and fsspec[http] besides requirements.txt

Two groups. `recorded while dim`: the stars tools/gaia_curves.py found dim on
both sides of a recording. `targets`: the stars the telescopes were aimed at
(SETI Commons' pointings), scored from Gaia's own summary of each light curve in
three ways, the EACH highest of each taken on:
  dims       its faintest measurement below its median
  brightens  its brightest measurement above its median
  restless   its ordinary scatter
each divided by the usual scatter of the targets of like brightness.

Each star taken on has its light curve read. Its event is the run of successive
measurements, all DEEP times its scatter from its median on one side, that holds
the recording or the largest departure. `held` is when the run spans two visits
(more than a day apart). One visit alone is most often a fault: light from a
bright star nearby, or one detector. `neighbours` is the share of the nearest
stars' measurements at the event's own moments that depart as far the same way,
beside their share at other times: Gaia's faults strike neighbours together.
A fault of the star's own would not, so each event also carries how many of the
nine detectors measured it, its error, its depth in the blue and red bands
apart, every other run like it, and the dip catalogue's own fault tests where it
has them. A measurement by fewer than MIN_CCDS detectors, or with an error over
LOOSE times the star's usual one, is left out and counted, unless its departure
is LOOSE times that error: a star that fades by magnitudes is measured less
well. An event seen in G with less than COLOURS of its depth in both colour
bands is not `in_colours`, so not the star's light, and ranks after the rest.

`close_double` is a pair the Washington Double Star catalogue lists within
DOUBLE arcseconds and magnitudes of each other. Gaia measures such a pair now as
one star and now as two, by the direction it scans in, so the light jumps by up
to 0.75 mag and back without changing colour. Those stars, and the variables VSX
or OGLE already lists, are kept but ranked after the rest.

`companion` is Gaia's own finding, from the star's motion, that something
unseen pulls on it. It is measured apart from the light, so a star odd in both
ranks first; then come those with the most visits in the event.

The radio side is kept apart and ranks nothing: the weakest steady transmitter,
sending equally in all directions, that the recording could show at SNR_RADIO,
from the receiver's published noise, the star's distance and its place in the
beam. The search loses some signals above that, so it is a best case.
"""
import collections
import csv
import io
import json
import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_curves import BAD_DAYS, DEEP, FLOOR, GAIA_MJD, OUT, blocks, bulk_folders, sound
from gaia_overlap import fetch, unit

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
EACH = 25
DOUBLE = 1.5
LIKE = 0.5                      # mag either side for stars of like brightness
PEERS = 150                     # neighbours each side, in the order of Gaia's numbers (by place on the sky)
MOMENT = 0.02                   # days
COLUMNS = ["g_obs_time", "g_mag", "bp_mag", "rp_mag", "g_n_obs", "g_flux_over_error"]
VERSION = 4                     # of study(): a saved one of another version is not used
COLOURS, SURE = 1 / 3, 3.0
CLOUDS_KPC = {"SMC": 62.4, "LMC": 49.6}          # for the stars OGLE or VSX names as theirs
OGLE = "https://www.astrouw.edu.pl/ogle/ogle4/OCVS/"
OGLE_LISTS = ("smc/ecl", "lmc/ecl", "gd/ecl", "gd/lpv", "blg/ecl", "blg/lpv")
PLACE = re.compile(r"(\d\d):(\d\d):(\d\d\.\d+)\s+([+-])(\d\d):(\d\d):(\d\d\.\d+)")
PARKES_JY = {1: 29.0, **dict.fromkeys(range(2, 8), 30.0), **dict.fromkeys(range(8, 14), 36.0)}     # system noise by beam, ATNF
FINE_HZ, LOOK_S, SNR_RADIO = 3.338, 290.0, 10.0     # a field's fine channel and length, from a file's header
METRES_KPC = 3.0857e19


def ask(query):
    for k in range(3):
        reply = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=120)
        if reply.ok:
            return list(csv.DictReader(io.StringIO(reply.text)))
    raise SystemExit(f"Gaia archive: {reply.status_code} {reply.text[-300:]}")


def listed(ids, table, columns):
    ids = sorted(ids, key=int)
    parts = [ids[i:i + 500] for i in range(0, len(ids), 500)]
    with ThreadPoolExecutor(3) as pool:
        got = pool.map(lambda p: ask(f"SELECT {columns} FROM gaiadr4.{table} WHERE source_id IN ({','.join(p)})"), parts)
        return {r["source_id"]: r for part in got for r in part}


def scores(rows):
    """{source_id: {way: score}} from Gaia's summaries."""
    g, mad, faint, bright = (np.array([float(r[c]) for r in rows]) for c in
                             ("median_mag_g_fov", "mad_mag_g_fov", "max_mag_g_fov", "min_mag_g_fov"))
    usual = np.array([max(FLOOR / 1.4826, np.median(mad[np.abs(g - x) <= LIKE])) for x in g])
    return {r["source_id"]: {"dims": float(d), "brightens": float(b), "restless": float(m)}
            for r, d, b, m in zip(rows, (faint - g) / usual, (g - bright) / usual, mad / usual)}


def departures(t, g):
    """Magnitudes from the median (fainter is above 0), and the scatter."""
    off = g - np.median(g)
    return off, max(FLOOR, 1.4826 * float(np.median(np.abs(off))))


def event(t, off, scatter, at=None):
    """The (first, last) index and sign of the star's event, or None."""
    if at is None:
        k = int(np.argmax(np.abs(off)))
    else:
        k = min(int(np.searchsorted(t, at)), len(t) - 1)
    sign = 1 if off[k] > 0 else -1
    far = sign * off >= DEEP * scatter
    if not far[k]:
        return None
    a = z = k
    while a > 0 and far[a - 1]:
        a -= 1
    while z < len(t) - 1 and far[z + 1]:
        z += 1
    return a, z, sign


def runs_of(t, far):
    """Every run of successive True: (first index, last index)."""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], far.astype(int), [0]])))
    return [(int(a), int(z) - 1) for a, z in zip(edge[::2], edge[1::2])]


def weakest(kpc, beam, response):
    """Watts sent equally in all directions that a field's recording shows at SNR_RADIO: two polarisations, one channel."""
    jy_hz = SNR_RADIO * PARKES_JY[beam] * (FINE_HZ / (2 * LOOK_S)) ** 0.5
    return 4 * np.pi * (kpc * METRES_KPC) ** 2 * jy_hz * 1e-26 / response


def in_colours(depth, blue, red):
    """Whether the event is in Gaia's blue and red detectors: `both bands`, `blue only`, `red only` (the other can't say),
    `one band, not the other`, `missing from one band, the other can't say`, `neither band` or `unknown`. Each band's (depth, scatter, number) must settle it by SURE
    times its error: that it has COLOURS of the G depth, or that it hasn't the whole of it."""
    def band(x):
        if not x or not x[2]:
            return None
        error = max(x[1], FLOOR) / x[2] ** 0.5
        if x[0] >= max(COLOURS * depth, SURE * error):
            return True
        return False if x[0] < COLOURS * depth and depth - x[0] >= SURE * error else None
    b, r = band(blue), band(red)
    return {(True, True): "both bands", (True, None): "blue only", (None, True): "red only", (True, False): "one band, not the other",
            (False, True): "one band, not the other", (False, False): "neither band", (None, None): "unknown"}.get((b, r), "missing from one band, the other can't say")


def study(source_id, folders, at=None):
    star, peers = [], collections.defaultdict(list)
    for table in blocks(int(source_id), folders, COLUMNS):
        ids = table["source_id"].to_numpy()
        values = np.stack([table[c].to_numpy().astype(float) for c in COLUMNS], -1)
        good = np.isfinite(values[:, :2]).all(1) & ~((values[:, 0] >= BAD_DAYS[0]) & (values[:, 0] <= BAD_DAYS[1]))
        ids, values = ids[good], values[good]
        star.append(values[ids == int(source_id)])
        near = np.unique(ids)
        k = int(np.searchsorted(near, int(source_id)))
        chosen = np.concatenate([near[max(0, k - PEERS):k], near[k + 1:k + 1 + PEERS]])
        keep = np.isin(ids, chosen)
        for i, v in zip(ids[keep], values[keep]):
            peers[int(i)].append(v[:2])
    star = np.concatenate(star)
    star = star[np.argsort(star[:, 0])]
    error = 1.0857 / star[:, 5]
    good = sound(star[:, 1], star[:, 4], star[:, 5]) if len(star) else np.zeros(0, bool)
    left_out = int((~good).sum())
    star, error = star[good], error[good]
    if len(star) < 10:
        return {"measurements": len(star), "left_out": left_out, "event": None}
    t, g = star[:, 0], star[:, 1]
    off, scatter = departures(t, g)
    out = {"measurements": len(t), "left_out": left_out, "median_g": round(float(np.median(g)), 3), "scatter": round(scatter, 4), "event": None}
    found = event(t, off, scatter, None if at is None else at - GAIA_MJD)
    if not found:
        return out
    a, z, sign = found
    visits = 1 + int((np.diff(t[a:z + 1]) > 1).sum())
    colour = star[:, 2] - star[:, 3]
    inside, outside = colour[a:z + 1], np.delete(colour, np.s_[a:z + 1])
    inside, outside = inside[np.isfinite(inside)], outside[np.isfinite(outside)]
    during = other = during_far = other_far = 0
    for v in peers.values():
        v = np.array(v)
        if len(v) < 20:
            continue
        d, s = departures(v[:, 0], v[:, 1])
        same = (np.abs(v[:, 0][:, None] - t[a:z + 1][None]) <= MOMENT).any(1)
        far = sign * d >= DEEP * s
        during, during_far = during + int(same.sum()), during_far + int(far[same].sum())
        other, other_far = other + int((~same).sum()), other_far + int(far[~same].sum())
    far = sign * off >= DEEP * scatter
    runs = [[round(float(t[i]) + GAIA_MJD, 1), round(float(t[j]) + GAIA_MJD, 1), round(float(np.max(sign * off[i:j + 1])), 3)]
            for i, j in runs_of(t, far)]

    def band(c):
        there = star[a:z + 1, c] - np.nanmedian(star[:, c])
        there = there[np.isfinite(there)]
        usual = 1.4826 * float(np.nanmedian(np.abs(star[:, c] - np.nanmedian(star[:, c]))))
        return [round(sign * float(np.median(there)), 3), round(usual, 3), len(there)] if len(there) else None

    depth = float(np.median(sign * off[a:z + 1]))
    out["event"] = {"in_colours": in_colours(depth, band(2), band(3)), "way": "dimming" if sign > 0 else "brightening", "measurements": z - a + 1, "visits": visits,
                    "held": visits > 1, "first_mjd": round(float(t[a]) + GAIA_MJD, 2), "last_mjd": round(float(t[z]) + GAIA_MJD, 2),
                    "quiet_before_mjd": round(float(t[a - 1]) + GAIA_MJD, 2) if a else None,
                    "quiet_after_mjd": round(float(t[z + 1]) + GAIA_MJD, 2) if z < len(t) - 1 else None,
                    "depth": round(float(np.max(sign * off[a:z + 1])), 3), "runs_like_it": runs,
                    "error": round(float(np.median(error[a:z + 1])), 4), "least_ccds": int(star[a:z + 1, 4].min()),
                    "blue_depth_scatter_n": band(2), "red_depth_scatter_n": band(3),
                    "redder_by": round(float(np.median(inside) - np.median(outside)), 4) if len(inside) and len(outside) else None,
                    "colour_scatter": round(1.4826 * float(np.median(np.abs(outside - np.median(outside)))), 4) if len(outside) else None,
                    "neighbours_then": [during_far, during], "neighbours_else": [other_far, other]}
    return out


def known(ra, dec, catalogue="B/vsx/vsx", columns="Name,Type,Period", within=3):
    """A catalogue's entries within some arcseconds; VSX's, the variable stars, unless told otherwise."""
    reply = requests.get(VIZIER, params={"-source": catalogue, "-c": f"{float(ra):.6f}{float(dec):+.6f}", "-c.rs": within,
                                         "-out": columns}, timeout=90)
    reply.raise_for_status()
    return [" ".join(x.split()) for x in reply.text.splitlines() if x and x[0] != "#"][3:]


def ogle_lists():
    """[(name, type, unit vectors)] of OGLE's variables near the Galactic plane and in the Magellanic Clouds."""
    lines, places = [], []
    for part in OGLE_LISTS:
        path = OUT / "inputs" / f"ogle-{part.replace('/', '-')}.dat"
        if not path.exists():
            reply = requests.get(f"{OGLE}{part}/ident.dat", timeout=600)
            reply.raise_for_status()
            path.write_bytes(reply.content)
        for x in path.read_text(encoding="utf-8", errors="replace").splitlines():
            m = PLACE.search(x)
            if m:
                h, mi, s, sign, d, dm, ds = m.groups()
                lines.append(" ".join(x[:m.start()].split()))
                places.append((15 * (int(h) + int(mi) / 60 + float(s) / 3600),
                               (-1 if sign == "-" else 1) * (int(d) + int(dm) / 60 + float(ds) / 3600)))
    return lines, unit(*np.array(places).T)


def close_double(entries):
    """The first entry (number, separation, two magnitudes) of a close pair of like brightness, or None."""
    for x in entries:
        cells = x.split()
        if len(cells) == 4 and float(cells[1]) <= DOUBLE and abs(float(cells[2]) - float(cells[3])) <= DOUBLE:
            return x
    return None


def main():
    pointings = [p for p in fetch("pointings.csv") if p["telescope"] in ("GBT", "Parkes") and p["gaia_dr4_source_id"]]
    names = {p["gaia_dr4_source_id"]: p["target"] for p in pointings}
    summary = listed(names, "vari_summary", "source_id, num_selected_g_fov, median_mag_g_fov, max_mag_g_fov, min_mag_g_fov, mad_mag_g_fov")
    rows = [r for r in summary.values() if all(r.values()) and int(r["num_selected_g_fov"]) >= 20]
    scored = scores(rows)
    chosen = {}
    for way in ("dims", "brightens", "restless"):
        for i in sorted(scored, key=lambda i: -scored[i][way])[:EACH]:
            chosen.setdefault(i, {"source_id": i, "group": "targets", "name": names[i], "ways": {}, "at": None})["ways"][way] = round(scored[i][way], 1)
    print(f"{len(names)} targets, {len(rows)} with a summary of 20 measurements or more, {len(chosen)} taken on", flush=True)
    for s in json.loads((OUT / "curves.json").read_text(encoding="utf-8")):
        seen = {r["mjd"] for r in s["curve"]["recordings"] if r["verdict"] == "bracketed"} if s["curve"] else set()
        if seen:
            best = max((x for x in s["looks"] if x["mjd"] in seen), key=lambda x: (x["fine"], x["response"]))
            chosen[s["source_id"]] = {"source_id": s["source_id"], "group": "recorded while dim", "name": s["targets"][0],
                                      "ways": {}, "at": best["mjd"], "look": best}
    place = listed(chosen, "gaia_source", "source_id, ra, dec, parallax, parallax_error, distance_gspphot, ruwe, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag")
    kind = listed(chosen, "vari_classifier_result", "source_id, classifier_best_class_name, classifier_best_class_prob")
    orbit = listed(chosen, "nss_two_body_orbit", "source_id, solution_type, period, period_error, inclination, inclination_error, significance")
    pull = listed(chosen, "nss_acceleration_astro", "source_id, solution_type, significance")
    tests = {r["source_id"]: {c: r[c] for c in r if c.endswith("_result")} for r in fetch("01_candidates_v1.csv") if r["source_id"] in chosen}
    ogle, where = ogle_lists()
    folders = bulk_folders()

    def one(s):
        i = s["source_id"]
        path = OUT / "studies" / f"{i}-{s['at'] or 'largest'}-v{VERSION}.json"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({**study(i, folders, s["at"]), "vsx": known(place[i]["ra"], place[i]["dec"])}), encoding="utf-8")
        pairs = known(place[i]["ra"], place[i]["dec"], "B/wds/wds", "WDS,sep2,mag1,mag2", 5)
        near = int(np.argmax(where @ unit(float(place[i]["ra"]), float(place[i]["dec"]))))
        apart = float(np.linalg.norm(where[near] - unit(float(place[i]["ra"]), float(place[i]["dec"])))) * 206265
        parallax, spread = float(place[i]["parallax"] or 0), float(place[i]["parallax_error"] or 1)
        kpc = 1 / parallax if parallax > 5 * spread else float(place[i]["distance_gspphot"] or "nan") / 1000
        saved = json.loads(path.read_text(encoding="utf-8"))
        named = " ".join([*saved["vsx"], ogle[near] if apart <= 1.5 else ""])
        kpc = next((d for cloud, d in CLOUDS_KPC.items() if f"OGLE-{cloud}-" in named), kpc)
        watts = weakest(kpc, s["look"]["beam"], s["look"]["response"]) if s.get("look") and s["look"]["beam"] and kpc == kpc else None
        return {**s, **place[i], "companion": orbit.get(i) or pull.get(i), "published_tests": tests.get(i),
                "ogle": ogle[near] if apart <= 1.5 else None, "kpc": round(kpc, 2) if kpc == kpc else None,
                "weakest_transmitter_w": watts, "gaia_class": kind.get(i, {}).get("classifier_best_class_name") or None,
                **saved, "close_double": close_double(pairs)}

    out = []
    with ThreadPoolExecutor(4) as pool:
        for n, s in enumerate(pool.map(one, chosen.values()), 1):
            out.append(s)
            if n % 10 == 0 or n == len(chosen):
                print(f"{n} of {len(chosen)} stars studied", flush=True)

    def explained(s):
        return bool(s["vsx"] or s["ogle"] or s["close_double"] or (s["event"] and s["event"]["in_colours"] == "neither band"))

    def held(s):
        return bool(s["event"] and s["event"]["held"])

    out.sort(key=lambda s: (not held(s), explained(s), not s["companion"], -(s["event"]["visits"] if s["event"] else 0)))
    (OUT / "ranked.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(map(held, out))} with an event held over two visits or more, "
          f"{sum(held(s) and not explained(s) for s in out)} of them seen in colour too and not a known variable or close double")


if __name__ == "__main__":
    main()
