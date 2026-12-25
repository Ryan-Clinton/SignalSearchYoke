"""A second set of eclipses beneath the first (S22): can a search of TESS's light find both pairs of a known quadruple?

    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py           data/analysis/gaia_overlap/quadruples.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py control   the same search on CONTROL single pairs: quadruples_control.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py judge     the quadruples counted again against the control's bar: quadruples_judged.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py pairs     the unlisted pairs searched for a second period (SSY_SKY=south for the south): HERE/second_periods.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py screen    the leads of both skies screened, the screen tried on the control and the quadruples: second_periods_screened.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py snr       every power made a signal-to-noise ratio, all judged again: second_periods_snr.json
    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py halves    the kept leads (by snr), their second dips in each half of their light: second_periods_halves.json

Kostov and others' 97 quadruple candidates (2022, ApJS 259, 66; VizieR J/ApJS/259/66, read from VizieR's mirror at Harvard while CDS was
down) each give two eclipse periods, pair A's and pair B's, from TESS. Gaia gives one pair of such a star and never the second (19 among
our pairs, 23 Dec 2026). Before the search is run on our own pairs, it is run on these, where the answer is known. The rule, fixed before
any of their light is read (25 December 2026):

- **The light.** MIT's quick-look light (QLP) of the star's TESS number, every sector, with slow changes out (gaia_tess.curve), each sector
  less its median, in half-hour medians; of those sectors, only the longest run of consecutive ones (the most days; the later on a tie),
  so that the search's grid stays within reach (a fix of how it runs, 25 December 2026, before any result: over years of sectors the
  grid took more than ten minutes and 4 GB for one star).
- **First period.** Box least squares (astropy, signal to noise as its power) over periods LEAST to MOST days, in RANGES each with its own
  durations (the search needs every duration shorter than every period); the period of the highest power, P1. (Crash fix, 25 December
  2026, before any result: one grid of durations to 0.4 days over periods from 0.3 failed on every star.)
- **Taken out.** Every half hour within 1.5 durations of P1's eclipse, or of the point half a turn later (a secondary eclipse), but
  never more than WIDEST of a turn either side of each (a crash fix, 25 December 2026: where P1 is short and its eclipses long, the two
  windows took every measurement and the second search had nothing; 10 stars, which are run again).
- **Second period.** The same search on what is left. The highest of its TOP peaks that is not within NEAR of P1 times k/m (k, m = 1 to
  6, so that P1's own harmonics and aliases are not taken for a second pair) is P2.
- **The verdict.** A pair is *found* when P1 or P2 is within NEAR of its period, of twice it or of half it (box searches often find half
  or twice an eclipse period). A quadruple is *both found* when pair A and pair B are found, one by P1 and the other by P2; *one found*
  otherwise if either is; *neither*. A star with no QLP light, or less than MEASURED days of it, is *not testable*.

How many of the testable are both found is the method's reach on known quadruples; only if it is high is the search worth running on the
3,592 unlisted pairs (S22). Looked at after: which kinds of quadruple are missed (depths, periods, sectors).

**The control, fixed after the quadruples' first count (64 of 91 both found) and before any control star's light is read (25 December
2026).** The search always names a P2, so a P2 means something only where it stands above what pairs with no second period give.
CONTROL pairs drawn at random (seed 1) from Prsa and others' TESS eclipsing binaries (2022, ApJS 258, 16; VizieR J/ApJS/258/16, from the
Harvard mirror): one ephemeris only (no second signal_id), morphology under 0.5 (detached, as most of Kostov's), TESS magnitude 13 or
brighter, period 0.3 to 30 days, not among Kostov's. The same light and search, each P2's power kept. **The bar** is the 95th percentile
of the control's P2 powers. **Judged:** a quadruple's pair is found by P2 only where P2 matches it and its power is over the bar (by P1
as before); both found, one found and neither counted again so; and the control's own share over the bar is 5 per cent by construction,
the false rate a second period would carry in the 3,592. Some control pairs may be quadruples no one has found; that makes the bar
cautious, not wrong.

**The unlisted pairs, fixed after the control (bar 0.198; 42 of 91 known quadruples found, 1 single pair in 20 over the bar) and before
any of their light is searched for a second period (25 December 2026)** (`pairs`): every pair of `gaia_unlisted_catalogues.pairs()` (1,694
north, 1,898 south), its QLP light as `gaia_triples.light` reads and keeps it, in half-hour medians, the longest run of consecutive sectors,
the same search. **A lead**: P1 within NEAR of Gaia's eclipse period, half it or twice it (the search found the pair Gaia did), and P2's
power over BAR, P2 no simple ratio of P1 or of Gaia's period. **No lead**: P1 is Gaia's and P2 is not over the bar. **First not Gaia's**:
P1 is not Gaia's period (no second period is judged). **Not testable**: under MEASURED days of light. One lead in twenty is chance, and
most second pairs are missed (the control); a lead is a star to look at, not a quadruple found.

**The screen, fixed after the north's 93 leads were seen and before the south's were screened (a few seen in its log; 25 December 2026), so not a test fixed
first** (`screen`): many leads had P2 just outside NEAR of P1 (20.86 and 20.64 days), the same eclipses found again a little off. A lead is
**set aside** where P2 is within SCREEN of P1 or of Gaia's period times k/m (k, m 1 to 6). Of what is left, a lead **seen once** is one
whose P2 is more than half the light's span (at most two of its eclipses can be in it). The same screen is put on the control's P2s over
the bar and on the known quadruples' P2s that found their second pair, so that the false rate and the reach after the screen are both
known, not guessed. Every lead is looked up in Kostov's table by Gaia number, with Kostov's periods where it is there.

**Halves, fixed after the screen (46 kept: 3.3 per cent against the control's 2.1, no excess) and before any lead's light is looked at
again (25 December 2026)** (`halves`): each kept lead's light as `pair` reads it, the first pair's eclipses taken out as there. The second
period's box (its duration from its range's, and its middle) is fitted to all the light left; the light is cut at its middle time, and the
box's depth is measured in each half with that period, duration and middle (astropy's compute_stats; a half with no point in any box
shows no dip). **Stands**: the depth is over 3 times
its error in both halves, and the two depths differ by under 3 times their combined error. **Fails**: either half shows no dip over 3
errors, or they differ. TESS's orbit (13.7 days) times k/m, k and m 1 to 3, within SCREEN, is noted, not judged.

**A correction, found as halves first ran (25 December 2026): the power is not a signal-to-noise ratio.** The box search was given no
errors, and astropy then takes every point's as 1, so "snr" was each peak's depth over an error of 1: it grows with a star's own scatter,
and the unlisted pairs (median G 13.2) are fainter than the control (median T 10.5). Every point of a star has the same error, so the
periods, durations and middles the search picked do not change, only the power's scale: **SNR = power / scatter**, the scatter the star's
flux's point-to-point spread (1.4826 times the median absolute difference of successive half-hour points, over the square root of 2), from
the same light. `snr` measures it for every star and judges all again as before: the bar the control's 95th percentile of SNR, the
quadruples counted against it, the unlisted pairs' leads (Gaia's period first, SNR over the bar), the same screen, the same comparison.
The first judging (quadruples_judged.json, second_periods_screened.json) is kept and reported beside it. `halves` gives each point that
scatter as its error and takes its leads from `snr`.
"""
import json

import numpy as np
import requests

import gaia_tess as tess
from gaia_north import HERE

MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
LEAST, MOST = 0.3, 60.0                          # days
RANGES = (((0.3, 2.0), (0.03, 0.05, 0.08, 0.12, 0.18, 0.25)), ((2.0, 60.0), (0.06, 0.1, 0.15, 0.25, 0.4, 0.6)))   # (periods, durations), days
TOP, NEAR = 5, 0.01
WIDEST = 0.15                                    # of a turn, either side of each eclipse taken out
MEASURED = 20.0                                  # days of light
BIN = 1 / 48                                     # days
OUT = HERE.parent / "quadruples.json"
CONTROL, SEED = 100, 1
BAR = 0.198                                      # the control's 95th percentile of P2's power (quadruples_judged.json)
WORKERS = 8
SCREEN = 0.03


def table():
    """{TIC: {"tgv", "gaia", "A", "B"}} from Kostov and others' table 1: each pair's period."""
    text = requests.get(MIRROR, params={"-source": "J/ApJS/259/66/table1", "-out.max": 1000, "-out": "TIC,m_TIC,TGV,Gaia,Tmag,Per,DepP"}, timeout=180).text
    out = {}
    for line in text.splitlines():
        p = line.split("\t")
        if len(p) < 7 or not p[0].strip().isdigit():
            continue
        tic, part = p[0].strip(), p[1].strip()
        row = out.setdefault(tic, {"tgv": p[2].strip(), "gaia": p[3].strip(), "Tmag": float(p[4])})
        row[part] = float(p[5])
        row[f"depth {part} (ppt)"] = int(p[6]) if p[6].strip() else None
    return {k: v for k, v in out.items() if "A" in v and "B" in v}


def light(tic):
    """(times, magnitudes from each sector's median), in half-hour medians, from every QLP sector of the star; and the sectors."""
    rows = tess.mast("Mast.Caom.Filtered", params={"columns": "provenance_name,sequence_number,dataURL", "filters": [
        {"paramName": "obs_collection", "values": ["HLSP"]}, {"paramName": "provenance_name", "values": ["QLP"]}, {"paramName": "target_name", "values": [tic]}]})
    ts, ms, sectors = [], [], []
    for row in sorted(rows, key=lambda r: r["sequence_number"]):
        if not row["dataURL"]:
            continue
        t, _, flat = tess.curve(row["dataURL"], tess.HERE / "tess" / row["dataURL"].split("/")[-1])
        if len(t) < 50:
            continue
        b = np.floor(t / BIN)
        at, first = np.unique(b, return_index=True)
        m = np.array([np.median(x) for x in np.split(flat, first[1:])])
        ts.append((at + 0.5) * BIN)
        ms.append(m - np.median(m))
        sectors.append(int(row["sequence_number"]))
    if sectors:
        runs, start = [], 0
        for i in range(1, len(sectors) + 1):
            if i == len(sectors) or sectors[i] != sectors[i - 1] + 1:
                runs.append((sum(len(x) for x in ts[start:i]), start, i))
                start = i
        _, a, z = max(runs)
        ts, ms, sectors = ts[a:z], ms[a:z], sectors[a:z]
    return (np.concatenate(ts), np.concatenate(ms), sectors) if ts else (np.array([]), np.array([]), [])


def search(t, m, keep=None):
    """[(period, duration, mid-time, power)] of the box search's highest peaks, highest first, apart from `keep`'s exclusions."""
    from astropy.timeseries import BoxLeastSquares
    flux = 10 ** (-0.4 * m)
    bls = BoxLeastSquares(t, flux)
    found = []
    for (lo, hi), durations in RANGES:
        periods = bls.autoperiod(durations, minimum_period=lo, maximum_period=hi, frequency_factor=2.0)
        r = bls.power(periods, durations, objective="snr")
        found += zip(r.period, r.duration, r.transit_time, r.power)
    found.sort(key=lambda x: -x[3])
    out = []
    for period, duration, mid, power in found:
        p = float(period)
        if any(abs(p - q) / q < NEAR for q, *_ in out):
            continue
        if keep is not None and not keep(p):
            continue
        out.append((p, float(duration), float(mid), float(power)))
        if len(out) == TOP:
            break
    return out


def related(p, q):
    """p within NEAR of q times k/m, k and m 1 to 6."""
    return any(abs(p - q * k / n) / (q * k / n) < NEAR for k in range(1, 7) for n in range(1, 7))


def matches(p, true):
    return true > 0 and any(abs(p - true * f) / (true * f) < NEAR for f in (0.5, 1.0, 2.0))


def one(tic, row):
    t, m, sectors = light(tic)
    days = float(len(t) * BIN)
    if days < MEASURED:
        return {**row, "sectors": sectors, "days": round(days, 1), "verdict": "not testable"}
    first = search(t, m)[0]
    p1, dur, mid, _ = first
    phase = ((t - mid) / p1) % 1
    width = min(1.5 * dur / p1, WIDEST)
    out = (np.minimum(phase, 1 - phase) < width) | (np.abs(phase - 0.5) < width)
    second = search(t[~out], m[~out], keep=lambda p: not related(p, p1))
    p2 = second[0][0] if second else None
    power2 = second[0][3] if second else None
    a1, b1 = matches(p1, row["A"]), matches(p1, row["B"])
    a2, b2 = (matches(p2, row["A"]), matches(p2, row["B"])) if p2 else (False, False)
    both = (a1 and b2) or (b1 and a2)
    return {**row, "sectors": sectors, "days": round(days, 1), "P1": round(p1, 6), "P2": p2 and round(p2, 6), "P2 power": power2 and round(power2, 3),
            "second's peaks": [round(x[0], 5) for x in second],
            "A found": a1 or a2, "B found": b1 or b2,
            "verdict": "both found" if both else "one found" if (a1 or a2 or b1 or b2) else "neither"}


def binned(x):
    """(times, magnitudes, sectors, days) of an unlisted pair's QLP light, as `pair` searches it."""
    import gaia_triples
    sectors = gaia_triples.light(x)
    ts, ms, numbers = [], [], []
    for n, t, flat in sorted(sectors, key=lambda a: a[0]):
        if len(t) < 50:
            continue
        b = np.floor(t / BIN)
        at, first = np.unique(b, return_index=True)
        m = np.array([np.median(v) for v in np.split(flat, first[1:])])
        ts.append((at + 0.5) * BIN)
        ms.append(m - np.median(m))
        numbers.append(n)
    if numbers:
        runs, start = [], 0
        for i in range(1, len(numbers) + 1):
            if i == len(numbers) or numbers[i] != numbers[i - 1] + 1:
                runs.append((sum(len(v) for v in ts[start:i]), start, i))
                start = i
        _, a, z = max(runs)
        ts, ms, numbers = ts[a:z], ms[a:z], numbers[a:z]
    days = float(sum(len(v) for v in ts) * BIN)
    return (np.concatenate(ts), np.concatenate(ms), numbers, days) if ts else (np.array([]), np.array([]), numbers, days)


def pair(x):
    """One unlisted pair: its light as gaia_triples keeps it, then the same search, judged as a lead or not."""
    gaia = 1 / x["eclipse"]["frequency"]
    t, m, numbers, days = binned(x)
    out = {"gaia period": round(gaia, 6), "sectors": numbers, "days": round(days, 1)}
    if days < MEASURED:
        return x["source_id"], out | {"verdict": "not testable"}
    p1, dur, mid, _ = search(t, m)[0]
    if not matches(p1, gaia):
        return x["source_id"], out | {"P1": round(p1, 6), "verdict": "first not Gaia's"}
    phase = ((t - mid) / p1) % 1
    width = min(1.5 * dur / p1, WIDEST)
    cut = (np.minimum(phase, 1 - phase) < width) | (np.abs(phase - 0.5) < width)
    second = search(t[~cut], m[~cut], keep=lambda p: not related(p, p1) and not related(p, gaia))
    p2, power2 = (second[0][0], second[0][3]) if second else (None, None)
    lead = power2 is not None and power2 > BAR
    return x["source_id"], out | {"P1": round(p1, 6), "P2": p2 and round(p2, 6), "P2 power": power2 and round(power2, 3),
                                  "verdict": "lead" if lead else "no lead"}


def pairs():
    import os
    from concurrent.futures import ProcessPoolExecutor

    import gaia_triples
    import gaia_unlisted_catalogues as guc
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    gaia_triples.HERE = HERE
    path = HERE / "second_periods.json"
    done = json.loads(path.read_text(encoding="utf-8"))["stars"] if path.exists() else {}
    todo = [x for x in guc.pairs() if x["source_id"] not in done]
    print(f"{len(todo)} pairs to search, {len(done)} done before", flush=True)

    def save():
        count = {}
        for v in done.values():
            k = v["verdict"] if not v["verdict"].startswith("not read") else "not read"
            count[k] = count.get(k, 0) + 1
        path.write_text(json.dumps({"rule": "tools/gaia_quadruples.py pairs", "bar": BAR, "count": count, "stars": done}, indent=1) + "\n", encoding="utf-8")
        return count
    with ProcessPoolExecutor(WORKERS) as pool:
        for n, (x, got) in enumerate(zip(todo, pool.map(safe, todo, chunksize=1)), 1):
            done[x["source_id"]] = got
            if got["verdict"] == "lead":
                print("lead", x["source_id"], json.dumps(got), flush=True)
            if n % 25 == 0:
                print(f"{n} of {len(todo)}: {json.dumps(save())}", flush=True)
    print(json.dumps(save()))


def safe(x):
    try:
        return pair(x)[1]
    except Exception as e:                       # noqa: BLE001 (a star MAST will not give is said, and the rest go on)
        return {"verdict": f"not read: {e}"[:120]}


def near(p, q, tol=None):
    """p within tol (SCREEN) of q times k/m, k and m 1 to 6."""
    tol = SCREEN if tol is None else tol
    return any(abs(p - q * k / n) / (q * k / n) < tol for k in range(1, 7) for n in range(1, 7))


def screen():
    import gaia_north
    text = requests.get(MIRROR, params={"-source": "J/ApJS/259/66/table1", "-out.max": 1000, "-out": "TIC,m_TIC,Gaia,Per"}, timeout=180).text
    kostov = {}
    for line in text.splitlines():
        q = line.split("\t")
        if len(q) >= 4 and q[2].strip().isdigit():
            kostov.setdefault(q[2].strip(), {})[q[1].strip()] = float(q[3])
    ctrl = json.loads((HERE.parent / "quadruples_control.json").read_text(encoding="utf-8"))["stars"]
    false = [v for v in ctrl.values() if v.get("P2 power") is not None and v["P2 power"] > BAR]
    false_kept = [v for v in false if not near(v["P2"], v["P1"]) and not near(v["P2"], v["A"])]
    quads = json.loads(OUT.read_text(encoding="utf-8"))["stars"]
    found = [v for v in quads.values() if v.get("P2") is not None and v["P2 power"] > BAR
             and ((matches(v["P1"], v["A"]) and matches(v["P2"], v["B"])) or (matches(v["P1"], v["B"]) and matches(v["P2"], v["A"])))]
    found_kept = [v for v in found if not near(v["P2"], v["P1"])]
    out = {"rule": "tools/gaia_quadruples.py screen", "screen": SCREEN,
           "control over the bar": len(false), "control kept by the screen": len(false_kept), "control with a P2": sum(v.get("P2 power") is not None for v in ctrl.values()),
           "quadruples' second pairs found over the bar": len(found), "second pairs kept by the screen": len(found_kept), "skies": {}, "leads": {}}
    for sky in ("north", "south"):
        got = json.loads((gaia_north.HERE.parent / sky / "second_periods.json").read_text(encoding="utf-8"))["stars"]
        count = {}
        for sid, v in got.items():
            if v["verdict"] != "lead":
                continue
            if near(v["P2"], v["P1"]) or near(v["P2"], v["gaia period"]):
                kind = "set aside"
            else:
                kind = "seen once" if v["P2"] > v["days"] / 2 else "kept"
                out["leads"][sid] = v | {"sky": sky, "screen": kind, "Kostov": kostov.get(sid)}
            count[kind] = count.get(kind, 0) + 1
        count["P1 Gaia's"] = sum(v["verdict"] in ("lead", "no lead") for v in got.values())
        count["in Kostov"] = sum(sid in kostov for sid in got)
        out["skies"][sky] = count
    (HERE.parent / "second_periods_screened.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "leads"}))


TESS_ORBIT = 13.7


def scatter(m):
    """A star's flux's point-to-point spread: 1.4826 times the median absolute difference of successive points, over the root of 2."""
    d = np.diff(10 ** (-0.4 * np.asarray(m)))
    return float(1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2)) if len(d) > 2 else float("nan")


def scatter_of(job):
    """(key, scatter) of one star: a quadruple or control pair by its TIC, or an unlisted pair from its sky."""
    from pathlib import Path

    import gaia_triples
    try:
        if job["kind"] == "tic":
            return job["key"], scatter(light(job["tic"])[1])
        gaia_triples.HERE = Path(job["here"])
        return job["key"], scatter(binned(job["star"])[1])
    except Exception as e:                       # noqa: BLE001 (said, and the rest go on)
        return job["key"], f"not read: {e}"[:120]


def snr():
    import os
    from concurrent.futures import ProcessPoolExecutor

    import gaia_north
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    quads = json.loads(OUT.read_text(encoding="utf-8"))["stars"]
    ctrl = json.loads((HERE.parent / "quadruples_control.json").read_text(encoding="utf-8"))["stars"]
    jobs = [{"kind": "tic", "key": f"q{tic}", "tic": tic} for tic, v in quads.items() if v.get("P2 power") is not None]
    jobs += [{"kind": "tic", "key": f"c{tic}", "tic": tic} for tic, v in ctrl.items() if v.get("P2 power") is not None]
    skies = {}
    for sky in ("north", "south"):
        here = gaia_north.HERE.parent / sky
        skies[sky] = json.loads((here / "second_periods.json").read_text(encoding="utf-8"))["stars"]
        picked = {x["source_id"]: x for x in json.loads((here / "picked.json").read_text(encoding="utf-8"))["stars"]}
        jobs += [{"kind": "pair", "key": f"{sky[0]}{sid}", "star": picked[sid], "here": str(here)}
                 for sid, v in skies[sky].items() if v.get("P2 power") is not None]
    print(len(jobs), "stars to measure", flush=True)
    sigma = {}
    with ProcessPoolExecutor(WORKERS) as pool:
        for n, (key, got) in enumerate(pool.map(scatter_of, jobs, chunksize=4), 1):
            sigma[key] = got
            if n % 200 == 0:
                print(f"{n} of {len(jobs)}", flush=True)
    ok = lambda key: isinstance(sigma.get(key), float) and sigma[key] > 0          # noqa: E731
    ratio = lambda v, key: v["P2 power"] / sigma[key]                              # noqa: E731
    cs = np.array([ratio(v, f"c{tic}") for tic, v in ctrl.items() if v.get("P2 power") is not None and ok(f"c{tic}")])
    bar = float(np.percentile(cs, 95))
    count = {}
    for tic, v in quads.items():
        if "P1" not in v:
            continue
        a1, b1 = matches(v["P1"], v["A"]), matches(v["P1"], v["B"])
        real = v.get("P2") is not None and ok(f"q{tic}") and ratio(v, f"q{tic}") > bar
        a2, b2 = (matches(v["P2"], v["A"]), matches(v["P2"], v["B"])) if real else (False, False)
        verdict = "both found" if (a1 and b2) or (b1 and a2) else "one found" if (a1 or a2 or b1 or b2) else "neither"
        count[verdict] = count.get(verdict, 0) + 1
    false = [v for tic, v in ctrl.items() if v.get("P2 power") is not None and ok(f"c{tic}") and ratio(v, f"c{tic}") > bar]
    found = [v for tic, v in quads.items() if v.get("P2") is not None and ok(f"q{tic}") and ratio(v, f"q{tic}") > bar
             and ((matches(v["P1"], v["A"]) and matches(v["P2"], v["B"])) or (matches(v["P1"], v["B"]) and matches(v["P2"], v["A"])))]
    out = {"rule": "tools/gaia_quadruples.py snr", "bar (SNR)": round(bar, 2), "control with an SNR": len(cs), "control over the bar": len(false),
           "control kept by the screen": sum(not near(v["P2"], v["P1"]) and not near(v["P2"], v["A"]) for v in false),
           "quadruples, judged": count, "quadruples' second pairs found over the bar": len(found),
           "second pairs kept by the screen": sum(not near(v["P2"], v["P1"]) for v in found), "skies": {}, "leads": {},
           "not read": sorted(k for k, v in sigma.items() if not isinstance(v, float))}
    for sky, got in skies.items():
        c = {"P1 Gaia's": 0}
        for sid, v in got.items():
            if v["verdict"] not in ("lead", "no lead") or not ok(f"{sky[0]}{sid}"):
                continue
            c["P1 Gaia's"] += 1
            z = ratio(v, f"{sky[0]}{sid}")
            if z <= bar:
                continue
            kind = "set aside" if near(v["P2"], v["P1"]) or near(v["P2"], v["gaia period"]) else "seen once" if v["P2"] > v["days"] / 2 else "kept"
            c[kind] = c.get(kind, 0) + 1
            if kind != "set aside":
                out["leads"][sid] = v | {"sky": sky, "SNR": round(z, 2), "scatter": sigma[f"{sky[0]}{sid}"], "screen": kind}
        out["skies"][sky] = c
    (HERE.parent / "second_periods_snr.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "leads"}))


def half(x):
    """One kept lead: its second period's box depth in each half of its light, P1's eclipses taken out."""
    from astropy.timeseries import BoxLeastSquares
    t, m, _, _ = binned(x["star"])
    p1, dur, mid, _ = search(t, m)[0]
    phase = ((t - mid) / p1) % 1
    width = min(1.5 * dur / p1, WIDEST)
    cut = (np.minimum(phase, 1 - phase) < width) | (np.abs(phase - 0.5) < width)
    t, flux = t[~cut], 10 ** (-0.4 * m[~cut])
    p2 = x["P2"]
    durations = next(d for (lo, hi), d in RANGES if lo <= p2 <= hi or (lo, hi) == RANGES[-1][0])
    durations = [d for d in durations if d < p2] or [min(durations)]
    dy = np.full(len(t), x["scatter"])
    r = BoxLeastSquares(t, flux, dy).power([p2], durations, objective="snr")
    d2, t0 = float(r.duration[0]), float(r.transit_time[0])
    middle = float(np.median(t))
    depths, inside = [], []
    boxed = np.abs((t - t0 + 0.5 * p2) % p2 - 0.5 * p2) < 0.5 * d2
    for side in (t < middle, t >= middle):
        inside.append(int((boxed & side).sum()))
        if not inside[-1]:
            depths.append((float("nan"), float("nan")))           # no point in any box: this half shows no dip
            continue
        stats = BoxLeastSquares(t[side], flux[side], dy[side]).compute_stats(p2, d2, t0)
        depths.append((float(stats["depth"][0]), float(stats["depth"][1])))
    (a, ea), (b, eb) = depths
    shows = all(d > 3 * e for d, e in depths)
    agree = abs(a - b) < 3 * np.hypot(ea, eb)
    return {"P1": round(float(p1), 6), "P2": p2, "duration": d2, "points in a box (each half)": inside, "depths (flux, error)": [[round(a, 6), round(ea, 6)], [round(b, 6), round(eb, 6)]],
            "near TESS's orbit": any(abs(p2 - TESS_ORBIT * k / n) / (TESS_ORBIT * k / n) < SCREEN for k in range(1, 4) for n in range(1, 4)),
            "verdict": "stands" if shows and agree else "fails"}


def half_safe(x):
    try:
        return half(x)
    except Exception as e:                       # noqa: BLE001 (said, and the rest go on)
        return {"verdict": f"not read: {e}"[:120]}


def halves():
    import os
    from concurrent.futures import ProcessPoolExecutor

    import gaia_north
    import gaia_triples
    import gaia_unlisted_catalogues as guc
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    leads = json.loads((HERE.parent / "second_periods_snr.json").read_text(encoding="utf-8"))["leads"]
    jobs = []
    for sky in ("north", "south"):
        guc.HERE = gaia_triples.HERE = gaia_north.HERE.parent / sky
        stars = {x["source_id"]: x for x in json.loads((guc.HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
        jobs += [{"sid": sid, "sky": sky, "P2": v["P2"], "scatter": v["scatter"], "star": stars[sid], "here": str(guc.HERE)}
                 for sid, v in leads.items() if v["sky"] == sky and v["screen"] == "kept"]
    print(len(jobs), "kept leads", flush=True)
    done = {}
    with ProcessPoolExecutor(WORKERS) as pool:
        for x, got in zip(jobs, pool.map(half_in, jobs, chunksize=1)):
            done[x["sid"]] = got | {"sky": x["sky"]}
            print(x["sid"], json.dumps(got), flush=True)
    count = {}
    for v in done.values():
        k = v["verdict"] if not v["verdict"].startswith("not read") else "not read"
        count[k] = count.get(k, 0) + 1
    (HERE.parent / "second_periods_halves.json").write_text(json.dumps({"rule": "tools/gaia_quadruples.py halves", "count": count, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


def half_in(x):
    """half_safe in a worker, with gaia_triples reading from the lead's own sky."""
    from pathlib import Path

    import gaia_triples
    gaia_triples.HERE = Path(x["here"])
    return half_safe(x)


def singles():
    """{TIC: {"A", "B"}} of CONTROL single detached pairs from Prsa and others' catalogue; B, absent, set to 0 (matches nothing)."""
    text = requests.get(MIRROR, params={"-source": "J/ApJS/258/16/tess-ebs", "-out.max": 10000, "-out": "TIC,m_TIC,Tmag,Per,Morph"}, timeout=300).text
    rows, two = {}, set()
    for line in text.splitlines():
        p = line.split("\t")
        if len(p) < 5 or not p[0].strip().isdigit():
            continue
        tic = str(int(p[0]))
        if p[1].strip() == "2":
            two.add(tic)
        try:
            tmag, per, morph = float(p[2]), float(p[3]), float(p[4])
        except ValueError:
            continue
        if tmag <= 13 and 0.3 <= per <= 30 and morph < 0.5:
            rows[tic] = {"tgv": "", "gaia": "", "Tmag": tmag, "A": per, "B": 0.0}
    kostov = set(table())
    keep = sorted(t for t in rows if t not in two and t not in kostov)
    chosen = np.random.default_rng(SEED).choice(keep, CONTROL, replace=False)
    print(f"{len(keep)} single detached pairs to choose from; {CONTROL} chosen", flush=True)
    return {str(t): rows[str(t)] for t in chosen}


def judge():
    quads = json.loads(OUT.read_text(encoding="utf-8"))["stars"]
    ctrl = json.loads((HERE.parent / "quadruples_control.json").read_text(encoding="utf-8"))["stars"]
    powers = np.array([v["P2 power"] for v in ctrl.values() if v.get("P2 power") is not None])
    bar = float(np.percentile(powers, 95))
    count = {}
    for v in quads.values():
        if "P1" not in v:
            continue
        a1, b1 = matches(v["P1"], v["A"]), matches(v["P1"], v["B"])
        real = v.get("P2") is not None and v["P2 power"] > bar
        a2, b2 = (matches(v["P2"], v["A"]), matches(v["P2"], v["B"])) if real else (False, False)
        verdict = "both found" if (a1 and b2) or (b1 and a2) else "one found" if (a1 or a2 or b1 or b2) else "neither"
        count[verdict] = count.get(verdict, 0) + 1
    out = {"control P2 powers": len(powers), "bar": round(bar, 3), "control over the bar": int((powers > bar).sum()), "quadruples, judged": count}
    (HERE.parent / "quadruples_judged.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out))


def main(control=False):
    global OUT
    if control:
        OUT = HERE.parent / "quadruples_control.json"
    rows = singles() if control else table()
    kind = "single pairs" if control else "quadruples with both pairs' periods"
    print(f"{len(rows)} {kind}", flush=True)
    done = json.loads(OUT.read_text(encoding="utf-8"))["stars"] if OUT.exists() else {}
    for n, (tic, row) in enumerate(rows.items(), 1):
        if tic in done:
            continue
        try:
            done[tic] = one(tic, row)
        except Exception as e:                   # noqa: BLE001 (a star MAST will not give is said, and the rest go on)
            done[tic] = {**row, "verdict": f"not read: {e}"[:120]}
        print(n, tic, json.dumps({k: done[tic].get(k) for k in ("A", "B", "P1", "P2", "verdict")}), flush=True)
        count = {}
        for v in done.values():
            count[v["verdict"] if not v["verdict"].startswith("not read") else "not read"] = count.get(v["verdict"] if not v["verdict"].startswith("not read") else "not read", 0) + 1
        OUT.write_text(json.dumps({"rule": "tools/gaia_quadruples.py", "count": count, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


if __name__ == "__main__":
    import sys
    {"control": lambda: main(True), "judge": judge, "pairs": pairs, "screen": screen, "snr": snr, "halves": halves}.get((sys.argv[1:] or [""])[0], main)()
