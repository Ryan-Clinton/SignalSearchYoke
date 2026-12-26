"""What TESS saw of the short fades with no explanation: how long it watched each, how small a dip it could have seen, and the dips.

    python tools/gaia_tess.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess.json; keeps every light curve
    python tools/gaia_tess.py again SOURCE_ID ...  the same for stars already asked, for sectors since (a star MAST does not answer keeps what it had)

TESS watches a star for about 27 days at a time. MIT's quick-look light curves (QLP, from MAST) are read both ways: as measured, and with slow changes taken out,
since that can take out a slow fade as well as a fault. A star is found by its place and brightness in the TESS catalogue and not by its Gaia number, for a number in
DR3 or DR2 need not be the same star in DR4. One pixel of TESS is 21 arcseconds wide, so a dip may be a neighbour's: `own light` is the star's share of it.
A star watched without a dip is not explained by that; it was watched for so many days.
"""
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_fades_period import HERE
from gaia_ground import share

MAST = "https://mast.stsci.edu/api/v0"
NEAR, LIKE = 3.0, 1.0           # arcseconds, and magnitudes, between Gaia's star and TESS's
PASSES = 6
TRIES = 4                       # times MAST is asked before a step gives up
BIN = 1 / 24                    # days
ERRORS, LEAST, RUN = 5, 0.003, 2          # a dip: so many errors and magnitudes down, in so many hours in a row
EDGE = 0.5                      # days: beside a gap TESS's light is often false
TESS_MJD = 56999.5              # BTJD to BJD - 2400000.5
AROUND, SIDE = (0.25, 1.5), 12  # days either side of a dip, and hours there at least, where the light as measured must be steady
STEADY = 0.1                    # of the dip's depth: how far the two sides may differ, and scatter, for a dip in the light as measured only to count
BREAK, BACK = 4, 0.25           # hours, and share of the depth: such a dip counts only if the light is measured coming back to within BACK of the depth
                                # on both sides of its deepest hour before any pause this long (2173856572572222080: 0.09 mag for 9 hours, still low when
                                # TESS paused 9 hours to send its data home, flat either side)
UNDER_WAY = 0.6                 # of the depth: the light may go on coming back across a pause if it was already this near before it, and nearer after
                                # (1972169512563266560's second eclipse: 0.111 of 0.205 mag when TESS paused 4 hours, 0.054 after, then normal)


def mast(service, **more):
    """MAST's answer, asked up to TRIES times (26 December 2026: one read timeout ended a whole TESS step twice)."""
    for k in range(TRIES):
        try:
            reply = requests.post(f"{MAST}/invoke", data={"request": json.dumps({"service": service, "format": "json", "pagesize": 2000, **more})}, timeout=300)
            reply.raise_for_status()
            return reply.json().get("data", [])
        except requests.RequestException as e:
            if k == TRIES - 1:
                raise
            print(f"  MAST: {type(e).__name__}; asked again in {60 * 2 ** k} s", flush=True)
            time.sleep(60 * 2 ** k)


def number(x):
    """(the star's number in the TESS catalogue, arcseconds from Gaia's place) or None. What it is like there goes by its brightness in TESS's red light."""
    red = x["phot_g_mean_mag"] - 0.00522555 * x["bp_rp"] ** 3 + 0.0891337 * x["bp_rp"] ** 2 - 0.633923 * x["bp_rp"] + 0.0324473      # Stassun and others, 2019
    near = [r for r in mast("Mast.Catalogs.Tic.Cone", params={"ra": x["ra"], "dec": x["dec"], "radius": 3 * NEAR / 3600}) if r.get("Tmag")]
    near = [(r["dstArcSec"], str(r["ID"])) for r in near if abs(r["Tmag"] - red) < LIKE and r.get("disposition") not in ("ARTIFACT", "DUPLICATE")]
    return min(near)[::-1] if near and min(near)[0] < NEAR else None


def curve(url, path):
    """(sector-long times, as measured, with slow changes out) in magnitudes from the usual, good measurements only."""
    from astropy.io import fits
    if not path.exists():
        reply = requests.get(f"{MAST}.1/Download/file", params={"uri": url}, timeout=300)
        reply.raise_for_status()
        path.write_bytes(reply.content)
    with fits.open(io.BytesIO(path.read_bytes())) as f:
        d = f[1].data
        slow = next(c for c in ("KSPSAP_FLUX", "DET_FLUX") if c in d.names)
        t, raw, flat, bad = (np.asarray(d[c], float) for c in ("TIME", "SAP_FLUX", slow, "QUALITY"))
    k = np.isfinite(t + raw + flat) & (bad == 0) & (raw > 0) & (flat > 0)
    return t[k] + TESS_MJD, *(-2.5 * np.log10(x[k] / np.median(x[k])) for x in (raw, flat))


def curves(star, v):
    """Every light curve kept for a star, as `curve` gives them: MIT's, or those made from the images (tools/gaia_tess_images.py)."""
    return [c[1:] for c in sectored(star, v)]


def sectored(star, v, images=None):
    """[(sector, times, as measured, flat)] of a star: `images` True or False for those from the images or MIT's, whichever tess.json says when None."""
    if v.get("from images") if images is None else images:
        return [(int(p.stem.split("-")[1]), *(f[n] for n in ("t", "raw", "flat"))) for p in sorted((HERE / "tess" / "images").glob(f"{star}-*.npz")) for f in [np.load(p)]]
    return [(int(p.name.split("_s")[1][:4]), *curve("", p)) for p in sorted((HERE / "tess").glob(f"*{int(v['TESS number']):016d}*"))]


def dips(t, off, noise=None):
    """[(middle, depth, hours, beside a gap)] of the dips in the hourly medians, the usual scatter of those, and the hours measured."""
    hour = np.floor(t / BIN)
    at, first = np.unique(hour, return_index=True)
    m = np.array([np.median(x) for x in np.split(off, first[1:])])
    step = np.diff(m)[np.diff(at) == 1]
    noise = 1.4826 * float(np.median(np.abs(step))) / np.sqrt(2) if len(step) else np.nan          # from hour to hour, so that a slow change is not noise
    usual = np.array([np.median(m[np.abs(at - a) * BIN < 3]) for a in at])                         # what it was for three days either side
    low = m - usual > max(ERRORS * noise, LEAST)
    out = []
    for some in np.split(np.flatnonzero(low), np.flatnonzero(np.diff(at[low]) > 1) + 1) if low.any() else []:
        if len(some) >= RUN:
            a, z = some[0], some[-1]
            gap = min(np.min(np.abs(edges - at[k])) for k in (a, z) for edges in [np.r_[at[0], at[-1], at[np.flatnonzero(np.diff(at) * BIN > EDGE)], at[np.flatnonzero(np.diff(at) * BIN > EDGE) + 1]]]) * BIN
            out.append((round(float((at[some].mean() + 0.5) * BIN), 3), round(float((m - usual)[some].max()), 4), len(some), bool(gap < EDGE)))
    return out, noise, len(at)


def one(x):
    star = x["source_id"]
    sectors = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/sector", params={"ra": x["ra"], "dec": x["dec"], "radius": "0m"}, timeout=180).json().get("results", [])
    sectors = sorted({int(s["sector"]) for s in sectors if int(s["sector"]) < 1000})
    found = number(x)
    out = {"sectors that covered it": sectors, "TESS number": found and found[0], "own light": share(x, 21), "watched": []}
    if not found:
        return star, out
    rows = mast("Mast.Caom.Filtered", params={"columns": "provenance_name,sequence_number,dataURL", "filters": [
        {"paramName": "obs_collection", "values": ["HLSP"]}, {"paramName": "provenance_name", "values": ["QLP"]}, {"paramName": "target_name", "values": [found[0]]}]})
    for row in sorted(rows, key=lambda r: r["sequence_number"]):
        if not row["dataURL"]:
            continue
        got = watch(row["sequence_number"], curve(row["dataURL"], HERE / "tess" / row["dataURL"].split("/")[-1]))
        if got:
            out["watched"].append(got)
    return star, out


def steady(t, raw, middle, hours):
    """Whether the light as measured is level and quiet either side of a dip (AROUND, SIDE hours or more each side, STEADY of its depth). Taking slow
    changes out took out eclipses of ten hours and more as well (1972169512563266560: 0.20 mag for 40 hours, twice, gone from the flattened light), so
    a dip in the light as measured only is kept where nothing around it drifts, as a fault's would."""
    hour = np.floor(t / BIN)
    at, first = np.unique(hour, return_index=True)
    m, h = np.array([np.median(x) for x in np.split(raw, first[1:])]), (at + 0.5) * BIN
    half = hours * BIN / 2
    sides = [m[(d > AROUND[0]) & (d < AROUND[1])] for d in (middle - half - h, h - middle - half)]
    if min(len(x) for x in sides) < SIDE:
        return False
    deep = float(np.max(m[np.abs(h - middle) <= half])) - float(np.median(np.r_[sides[0], sides[1]])) if np.any(np.abs(h - middle) <= half) else 0
    both = np.r_[sides[0], sides[1]]
    inside = np.flatnonzero(np.abs(h - middle) <= half)
    j, base = inside[np.argmax(m[inside])], float(np.median(both))
    for way in (-1, 1):                                 # out from the deepest hour, each way: back before a pause
        i = j
        while 0 <= i + way < len(m) and m[i] - base > BACK * deep and (abs(at[i + way] - at[i]) < BREAK or m[i] - base <= UNDER_WAY * deep and m[i + way] < m[i]):
            i += way
        if m[i] - base > BACK * deep:
            return False
    return bool(deep > 0 and abs(np.median(sides[0]) - np.median(sides[1])) < STEADY * deep and 1.4826 * np.median(np.abs(both - np.median(both))) < STEADY * deep)


def trusted(d):
    """A dip in both light curves, or in the light as measured only with it steady around (`steady`)."""
    return d["in both"] or d.get("steady in raw", False)


def watch(sector, light):
    t, raw, flat = light
    if len(t) < 100:
        return None
    (a, noise, hours), (b, *_) = dips(t, raw), dips(t, flat)
    return {"sector": sector, "mjd": [round(float(t[0]), 1), round(float(t[-1]), 1)], "days measured": round(hours * BIN, 1),
            "least depth seen": round(max(ERRORS * noise, LEAST), 4), "dips": [{"mjd": d[0], "depth": d[1], "hours": d[2], "beside a gap": d[3],
            "in both": any(abs(d[0] - e[0]) < 0.3 for e in b), "steady in raw": steady(t, raw, d[0], d[2])} for d in a], "slow change": round(float(np.ptp(np.percentile(raw, [5, 95]))), 4)}


PROVISIONAL = ("one survey", "orbit", "possible", "conflicted")      # explained only weakly, or contradicted: TESS may settle them


def waiting(searched, explained, provisional=True):
    """The stars searched that nothing explains yet, then those explained only provisionally or in conflict: confidence.json holds every star, with
    its level."""
    level = {s: explained.get(s, {}).get("level", "not explained") for s in searched}
    return [s for s in searched if level[s] == "not explained"] + ([s for s in searched if level[s] in PROVISIONAL] if provisional else [])


def main(names):
    fresh, names = "again" in names, [n for n in names if n != "again"]
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    explained, searched = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("confidence", "periods"))
    some, path = names or waiting(searched, explained), HERE / "tess.json"
    (HERE / "tess").mkdir(exist_ok=True)
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    before = {s: out.pop(s) for s in some if s in out} if fresh else {}

    def tried(s):
        try:
            return one(stars[s])
        except (requests.RequestException, OSError, ValueError, StopIteration, KeyError) as e:
            print(f"  {s}: {type(e).__name__} {e}"[:200], flush=True)
            return s, None
    for _ in range(PASSES):                                    # MAST is often too busy to answer: what failed is asked for again
        left = [s for s in some if s not in out]
        with ThreadPoolExecutor(4) as pool:
            for n, (star, got) in enumerate(pool.map(tried, left), 1):
                if got:
                    out[star] = got
                    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
                if n % 10 == 0 or n == len(left):
                    print(f"{n} of {len(left)} stars asked, {len(out)} answered", flush=True)
    for s, v in before.items():
        if s not in out:
            out[s] = v
        elif len(out[s]["watched"]) != len(v["watched"]):
            print(f"  {s}: {len(v['watched'])} light curves before, {len(out[s]['watched'])} now", flush=True)
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    seen = {s: [d for w in v["watched"] for d in w["dips"] if trusted(d) and not d["beside a gap"]] for s, v in out.items()}
    print(f"{sum(s not in out for s in some)} not answered")
    print(f"{len(out)} stars: {sum(bool(v['sectors that covered it']) for v in out.values())} covered, {sum(bool(v['watched']) for v in out.values())} with a light curve, "
          f"{sum(len(d) > 0 for d in seen.values())} with a dip that is in both and not beside a gap")
    for s, d in sorted(seen.items(), key=lambda x: -max((y["depth"] for y in x[1]), default=0)):
        if d:
            print(f"  {s}: own light {out[s]['own light']:.2f}; " + ", ".join(f"MJD {y['mjd']} {y['depth']:.3f} mag {y['hours']} h" for y in d[:8]))


if __name__ == "__main__":
    main(sys.argv[1:])
