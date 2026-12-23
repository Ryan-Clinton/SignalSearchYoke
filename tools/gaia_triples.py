"""Do the eclipses of the unlisted pairs with an outer orbit come early and late as that orbit says? A test of the third star by light's travel time (S7).

    python tools/gaia_triples.py            data/analysis/gaia_overlap/north/triples.json; TESS's light kept in north/tess/

The stars are the 154 of `north/outer_orbits.json` (gaia-everyone.md): eclipsing pairs not in VSX whose light centre Gaia found going round in a sound orbit
(significance 5 or more, fit under 3) over three times the eclipses' period. If that orbit is real, the pair goes round the centre of mass of the three, nearer
to us and further, and its eclipses come early and late by the light's travel time across it. The test, fixed before any of TESS's light is read (22 December 2026):

- **The orbit's own prediction.** Gaia's elements (period, eccentricity, time of periastron, argument of periastron, inclination, the light centre's
  semi-major axis a0 in milliarcseconds) give the shape of the delay through time, z(t) = (1 - e^2) / (1 + e cos v) sin(v + w), and a least size,
  A_min = a0 / parallax * sin i * 499.005 s: the pair goes round at least as far as its light centre does, unless the third star is the brighter, which
  the sign then shows. A dark third star gives the full size; a third that adds light makes the light centre's orbit smaller than the pair's.
- **The times.** MIT's quick-look light curves (QLP) of each TESS sector, found by place and brightness as `gaia_tess.py` finds them. The deeper eclipse's
  shape is folded at Gaia's eclipse period from all sectors; each sector's eclipses are timed together by shifting that shape, with the error from the
  curvature of the misfit, scaled up where the misfit per point is over 1.
- **The fit.** The sector times against a straight line in turns (middle, period) plus A * z(t), with A free in size and sign; z's own sign is unsettled
  between conventions, so the sign is recorded and not tested.
- **The verdicts, per star.** *Not testable*: fewer than 3 sectors timed, or the error of A over A_min / 3. *Borne out*: A is 3 errors from 0 and A_min lies
  within 3 errors of |A| or below it (|A| + 3 errors >= A_min). *Contradicted*: |A| + 3 errors < A_min: the eclipses move less than the orbit demands.
  *Neither*: the rest (A under 3 errors, yet not enough to contradict).

Borne out says the third star is there as Gaia found it; it does not make the star odd. Contradicted says Gaia's outer orbit, or the photocentre's reading of
it, is wrong for that star, which is the strange case wanted. Not testable says nothing.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gaia_north
from gaia_ground import ask
from gaia_orbit import EPOCH
from gaia_tess import curve, mast, number

HERE = gaia_north.HERE
LIGHT_SECONDS = 499.005                 # per au
GAIA_EPOCH = EPOCH                      # MJD of J2017.5, from which DR4 counts t_periastron (2016.0 here until 23 December 2026: the delay's phase was wrong)
GAIA_TIME = 55197.0                     # MJD at Gaia's time 0 for eclipse reference times (BJD 2455197.5)
BINS = 200
ERRORS = 3
FEWEST = 3
THREADS = 4


def stars():
    rows = json.loads((HERE / "outer_orbits.json").read_text(encoding="utf-8"))
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    return [picked[r[0]] for r in rows]


def elements(ids):
    got = {}
    for i in range(0, len(ids), 50):
        for r in ask("SELECT source_id, solution_type, period, t_periastron, eccentricity, arg_periastron, inclination, semi_major_axis, parallax "
                     f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({', '.join(ids[i:i + 50])})"):
            if r["solution_type"] in ("Orbital", "AstroSpectroSB1", "OrbitalAlternative") and r["arg_periastron"]:
                got[r["source_id"]] = {k: float(v) for k, v in r.items() if k not in ("source_id", "solution_type")}
    return got


def z(t, o):
    """The delay's shape at MJD t, between -1 and 1 times its size (Kepler's equation by Newton's method)."""
    m = 2 * np.pi * ((t - GAIA_EPOCH - o["t_periastron"]) / o["period"] % 1)
    e = o["eccentricity"]
    big = m.copy()
    for _ in range(30):
        big = big - (big - e * np.sin(big) - m) / (1 - e * np.cos(big))
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(big / 2), np.sqrt(1 - e) * np.cos(big / 2))
    return (1 - e ** 2) / (1 + e * np.cos(v)) * np.sin(v + np.radians(o["arg_periastron"]))


def one_per_sector(rows):
    """MAST's QLP products, one a sector: a sector listed twice (the same file, or two versions of it) would count its eclipses twice. The
    latest version is kept, by the file's name."""
    best = {}
    for row in rows:
        if row["dataURL"]:
            s = int(row["sequence_number"])
            if s not in best or row["dataURL"].split("/")[-1] > best[s]["dataURL"].split("/")[-1]:
                best[s] = row
    return [best[s] for s in sorted(best)]


def light(x):
    """[(sector, times in MJD, as measured)] of QLP's light curves of a star, kept on disk."""
    found = number(x)
    if not found:
        return []
    rows = mast("Mast.Caom.Filtered", params={"columns": "provenance_name,sequence_number,dataURL", "filters": [
        {"paramName": "obs_collection", "values": ["HLSP"]}, {"paramName": "provenance_name", "values": ["QLP"]}, {"paramName": "target_name", "values": [found[0]]}]})
    (HERE / "tess").mkdir(exist_ok=True)
    out = []
    for row in one_per_sector(rows):
            t, raw, flat = curve(row["dataURL"], HERE / "tess" / row["dataURL"].split("/")[-1])
            out.append((int(row["sequence_number"]), t, flat))
    return out


def timed(sectors, start, period, length):
    """[(sector, middle MJD of its eclipses, error)]: each sector's eclipses shifted together against the shape folded from all."""
    phase = lambda t, shift=0: ((t - start - shift) / period + 0.5) % 1 - 0.5            # noqa: E731
    t = np.concatenate([s[1] for s in sectors])
    m = np.concatenate([s[2] for s in sectors])
    window = max(1.5 * length / period, 3 * 30 / 1440 / period)
    near = np.abs(phase(t)) < window
    edges = np.linspace(-window, window, BINS + 1)
    which = np.digitize(phase(t[near]), edges) - 1
    shape = np.array([np.median(m[near][which == k]) if np.any(which == k) else np.nan for k in range(BINS)])
    middles = (edges[1:] + edges[:-1]) / 2
    ok = np.isfinite(shape)
    out = []
    for sector, ts, ms in sectors:
        k = np.abs(phase(ts)) < window
        if k.sum() < 20 or np.ptp(phase(ts[k])) < window:
            continue
        steps = np.linspace(-0.3, 0.3, 121) * length
        misfit = []
        for d in steps:
            model = np.interp(phase(ts[k], d), middles[ok], shape[ok])
            off = ms[k] - model
            misfit.append(np.sum((off - np.median(off)) ** 2))
        misfit = np.array(misfit)
        j = int(np.argmin(misfit))
        if j in (0, len(steps) - 1):
            continue
        a, b, c = np.polyfit(steps[j - 1:j + 2], misfit[j - 1:j + 2], 2)
        best = -b / (2 * a)
        noise = misfit[j] / max(k.sum() - 1, 1)
        error = np.sqrt(noise / a) if a > 0 else np.nan
        out.append((sector, float(start + best + period * np.round((np.median(ts[k]) - start) / period)), float(error)))
    return out


def judge(times, o, period, a_min):
    t = np.array([x[1] for x in times])
    err = np.array([x[2] for x in times])
    n = np.round((t - t[0]) / period)
    design = np.column_stack([np.ones_like(t), n, z(t, o) / 86400])
    w = 1 / err
    coef, *_ = np.linalg.lstsq(design * w[:, None], t * w, rcond=None)
    cov = np.linalg.inv((design * w[:, None]).T @ (design * w[:, None]))
    chi = float(np.sum(((t - design @ coef) * w) ** 2))
    scale = max(1.0, np.sqrt(chi / max(len(t) - 3, 1)))
    a, sigma = float(coef[2]), float(np.sqrt(cov[2, 2]) * scale)
    if len(t) < FEWEST or not np.isfinite(sigma) or sigma > a_min / ERRORS:
        verdict = "not testable"
    elif abs(a) + ERRORS * sigma < a_min:
        verdict = "contradicted"
    elif abs(a) >= ERRORS * sigma:
        verdict = "borne out"
    else:
        verdict = "neither"
    return {"A seconds": round(a, 1), "error": round(sigma, 1), "A_min seconds": round(a_min, 1), "chi squared": round(chi, 1), "sectors": len(t), "verdict": verdict}


def one(x, o):
    e = x["eclipse"]
    period = 1 / e["frequency"]
    start = GAIA_TIME + e["reference_time"] + e["derived_primary_ecl_phase"] * period
    length = max(e["derived_primary_ecl_duration"] * period, 30 / 1440)
    a_min = o["semi_major_axis"] / o["parallax"] * abs(np.sin(np.radians(o["inclination"]))) * LIGHT_SECONDS
    sectors = light(x)
    times = timed(sectors, start, period, length) if sectors else []
    out = {"G": x["phot_g_mean_mag"], "period": period, "outer": o, "sectors read": len(sectors), "times": times}
    try:                                                        # fewer than FEWEST, or times that cannot part the line from the delay: not testable, as fixed
        out |= judge(times, o, period, a_min) if len(times) >= FEWEST else {"A_min seconds": round(a_min, 1), "sectors": len(times), "verdict": "not testable"}
    except np.linalg.LinAlgError:
        out |= {"A_min seconds": round(a_min, 1), "sectors": len(times), "verdict": "not testable"}
    return x["source_id"], out


def main(names):
    every = [x for x in stars() if not names or x["source_id"] in names]
    orbits = elements([x["source_id"] for x in every])
    path = HERE / "triples.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    with ThreadPoolExecutor(THREADS) as pool:
        for s, v in pool.map(lambda x: one(x, orbits[x["source_id"]]) if x["source_id"] in orbits else (x["source_id"], {"verdict": "no orbit elements"}), every):
            done[s] = v
            print(s, {k: v.get(k) for k in ("sectors", "A seconds", "error", "A_min seconds", "verdict")}, flush=True)
            path.write_text(json.dumps(done, indent=1) + "\n", encoding="utf-8")
    tally = {}
    for v in done.values():
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + 1
    print(json.dumps(tally))


if __name__ == "__main__":
    main(sys.argv[1:])
