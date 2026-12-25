"""A second set of eclipses beneath the first (S22): can a search of TESS's light find both pairs of a known quadruple?

    .venv-gaia\\Scripts\\python tools/gaia_quadruples.py      data/analysis/gaia_overlap/quadruples.json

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
    return any(abs(p - true * f) / (true * f) < NEAR for f in (0.5, 1.0, 2.0))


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
    a1, b1 = matches(p1, row["A"]), matches(p1, row["B"])
    a2, b2 = (matches(p2, row["A"]), matches(p2, row["B"])) if p2 else (False, False)
    both = (a1 and b2) or (b1 and a2)
    return {**row, "sectors": sectors, "days": round(days, 1), "P1": round(p1, 6), "P2": p2 and round(p2, 6),
            "second's peaks": [round(x[0], 5) for x in second],
            "A found": a1 or a2, "B found": b1 or b2,
            "verdict": "both found" if both else "one found" if (a1 or a2 or b1 or b2) else "neither"}


def main():
    rows = table()
    print(f"{len(rows)} quadruples with both pairs' periods", flush=True)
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
    main()
