"""Which signals in a Parkes 13-beam recording are in one beam only: a test for
recordings that have no OFF look (docs/multibeam.md).

    python tools/multibeam.py "G10.15-4.24" 58300_12345 --blocks 11 22 33

All 13 beams record at once. A transmitter on the sky is in the beam that points
at it; interference from the ground or the telescope's own electronics usually
reaches several. FAST's multibeam coincidence matching (Luan et al. 2023,
arXiv:2301.10890) accepts a signal in up to four touching beams, because FAST's
beams nearly touch. Parkes' lie 29 arcminutes apart and are 14 wide, so a source
within half power of one beam is at 0.2% or less of that strength in the next,
and what other beams see of it comes through the dish's sidelobes. So here a hit
passes only if every other beam shows nothing at its frequency above LEAK of its
strength. LEAK is an assumption, not a measurement of Parkes' sidelobes.

One beam is weaker evidence than an ON-OFF cadence: interference can arise in
one receiver chain, and a hit near the threshold may be in the others just below
theirs. A signal from one chain's electronics usually does not drift, while a
transmitter in space does unless it corrects for the Earth, so passes that do
not drift are counted apart. Even a drifting pass is not a candidate. What the test is worth is measured here in
two ways on real recordings: how many real hits it rejects, and how many planted
signals it keeps. Signals are planted in one beam at a time, at random
frequencies, drifts and beams, among the interference that is there. A beam so
crowded that the search stopped listing its hits is named: there, nothing in the
other beams proves little.
"""
import argparse
import collections
import gzip
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import reading  # noqa: E402
import searching  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
LEAK = 0.02
NEAR_CHANNELS = 5               # either way, as Luan et al.
STRENGTHS = (12, 15, 20, 30, 100, 1000)
EACH = 25
PLANT_DRIFT = 2.0               # Hz a second at most
BEAMS = range(1, 14)
CHANNELS = 1048576              # a block, 3.5 MHz


def scan_files(target, scan, mhz=1440):
    """{beam: url} of a scan's fine files in one half of the band, for the beams that lie in place."""
    recordings = json.loads(gzip.decompress((OUT / "recordings.json.gz").read_bytes()))
    urls = {r["id"]: r["url"] for r in json.loads(gzip.decompress((OUT / "archive.json.gz").read_bytes()))}
    out = {}
    for r in recordings:
        if r["field"] and r["target"] == target and r["scan"] == scan:
            for b in r["bands"]:
                fine = [urls[i] for i in b["files"] if urls[i].endswith(".0000.h5")]
                if abs(b["mhz"] - mhz) < 20 and fine:
                    out[r["beam"]] = fine[0]
    return out


def passes(hit, others, width_hz, span_s=0.0):
    """Whether a hit is in its own beam only. `others` is {beam: its hits}, weak ones too. Both the frequency at the
    start and the one at the end must agree for another beam's hit to count as the same signal."""
    near = NEAR_CHANNELS * width_hz / 1e6
    for hits in others.values():
        for h in hits:
            apart = h["frequency_mhz"] - hit["frequency_mhz"]
            turned = apart + (h["drift_hz_s"] - hit["drift_hz_s"]) * span_s / 1e6
            if min(abs(apart), abs(turned)) <= near and h["snr"] > LEAK * hit["snr"]:
                return False
    return True


def drifts(hit, span_s, width_hz):
    """Whether a hit moved by a channel or more during the recording."""
    return abs(hit["drift_hz_s"]) * span_s >= width_hz * 0.99


def plant(spectra, first_channel, drift_channels, strength):
    """Adds a steady tone that moves `drift_channels` a spectrum, with the strength a full sum along it would have."""
    n_t, n_f = spectra.shape
    for t in range(n_t):
        start = first_channel + drift_channels * t
        cells = np.unique(np.floor(np.linspace(start, start + drift_channels, 1 + 4 * int(np.ceil(abs(drift_channels)) or 1))[:-1]).astype(int))
        cells = cells[(cells >= 0) & (cells < n_f)]
        if len(cells):
            near = spectra[t, max(0, cells[0] - 512):cells[0] + 512]
            noise = 1.4826 * np.median(np.abs(near - np.median(near)))
            spectra[t, cells] += strength * noise / np.sqrt(n_t) / np.sqrt(len(cells))


def block(files, number, rng=None, say=print):
    """One block of channels in all the beams: the hits that pass, and how planted signals fare."""
    index = {b: reading.chunk_index(u) for b, u in files.items()}
    per = CHANNELS
    attrs = next(iter(index.values()))["attrs"]
    same = {(i["shape"][2], i["attrs"]["fch1"], i["attrs"]["foff"]) for i in index.values()}
    if len(same) > 1:
        raise SystemExit(f"the beams' files do not share one set of channels: {same}")
    data, moved = reading.read_many({u: (number * per, (number + 1) * per) for u in files.values()})
    spectra = {b: data[u] for b, u in files.items()}
    n_t = min(x.shape[0] for x in spectra.values())
    spectra = {b: x[:n_t] for b, x in spectra.items()}
    dead = [b for b, x in spectra.items() if not np.isfinite(x).all() or np.median(np.abs(x - np.median(x))) == 0]
    foff, tsamp = attrs["foff"], attrs["tsamp"]
    fch1 = attrs["fch1"] + number * per * foff
    width, span = abs(foff) * 1e6, tsamp * (n_t - 1)

    def hits(x):
        details = {}
        got = searching.search(x, foff, tsamp, fch1, sk=False, details=details)
        return got, details["complete"]

    def all_hits(some):
        with ThreadPoolExecutor(3) as pool:
            got = dict(zip(some, pool.map(hits, some.values())))
        return {b: h for b, (h, _) in got.items()}, [b for b, (_, whole) in got.items() if not whole]

    spectra = {b: x for b, x in spectra.items() if b not in dead}
    found, cut = all_hits(spectra)
    kept = {b: [h for h in found[b] if h["snr"] >= searching.SNR_MIN] for b in found}
    strong_ones = sorted((h["frequency_mhz"], b, h["drift_hz_s"], h["snr"]) for b, x in kept.items() for h in x)
    apart = np.diff([x[0] for x in strong_ones]) > 2 * NEAR_CHANNELS * width / 1e6
    good = [{"beam": b, **{k: h[k] for k in ("frequency_mhz", "drift_hz_s", "snr")}} for b, strong in kept.items() for h in strong
            if passes(h, {o: x for o, x in found.items() if o != b}, width, span)]
    out = {"block": number, "mhz": [round(fch1 + per * foff, 3), round(fch1, 3)], "beams": sorted(found), "dead_beams": dead, "beams_with_too_many_hits": cut,
           "gigabytes": round(sum(moved.values()) / 1e9, 2), "hits": {b: len(x) for b, x in kept.items()},
           "hits_in_all": sum(map(len, kept.values())), "distinct_frequencies": int(apart.sum()) + bool(strong_ones),
           "passed": len(good), "passed_and_drift": sum(drifts(h, span, width) for h in good),
           "passing": good, "every_hit": strong_ones}
    say(f"block {number} ({out['mhz'][0]} to {out['mhz'][1]} MHz): {out['hits_in_all']} hits at "
        f"{out['distinct_frequencies']} frequencies, {len(good)} in one beam only, {out['passed_and_drift']} of them drifting", flush=True)
    if rng is None:
        return out
    planted = []
    for strength in STRENGTHS:
        for _ in range(EACH):
            beam, channel = int(rng.choice(sorted(spectra))), int(rng.integers(per // 20, per - per // 20))
            drift = float(rng.uniform(-PLANT_DRIFT, PLANT_DRIFT))
            plant(spectra[beam], channel, drift * tsamp / (foff * 1e6), strength)
            planted.append({"beam": beam, "strength": strength, "freq_mhz": fch1 + channel * foff, "drift_hz_s": drift})
    again, _ = all_hits(spectra)
    tally = collections.defaultdict(lambda: [0, 0, 0])
    for p in planted:
        near = [h for h in again[p["beam"]] if h["snr"] >= searching.SNR_MIN and abs(h["frequency_mhz"] - p["freq_mhz"]) <= 20 * width / 1e6
                and abs(h["drift_hz_s"] - p["drift_hz_s"]) <= 0.15]
        best = max(near, key=lambda h: h["snr"], default=None)
        tally[p["strength"]][0] += 1
        tally[p["strength"]][1] += best is not None
        tally[p["strength"]][2] += best is not None and passes(best, {o: x for o, x in again.items() if o != p["beam"]}, width, span)
    out["planted_found_kept"] = {str(s): v for s, v in tally.items()}
    say(f"  planted, found, kept by strength: {out['planted_found_kept']}", flush=True)
    return out


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("target")
    ask.add_argument("scan")
    ask.add_argument("--blocks", type=int, nargs="+", default=[11, 22, 33])
    ask.add_argument("--mhz", type=int, choices=(1280, 1440), default=1440, help="the half of the band")
    ask.add_argument("--seed", type=int, default=20261219)
    args = ask.parse_args()
    files = scan_files(args.target, args.scan, args.mhz)
    missing = [b for b in BEAMS if b not in files]
    if missing:
        raise SystemExit(f"beams {missing} have no fine file in place: the test needs all 13")
    rng = np.random.default_rng(args.seed)
    out = {"target": args.target, "scan": args.scan, "mhz": args.mhz, "leak": LEAK, "files": files, "blocks": [block(files, n, rng) for n in args.blocks]}
    path = OUT / "multibeam" / f"{args.target}-{args.scan}-{args.mhz}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
