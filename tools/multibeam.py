"""Which signals in a Parkes 13-beam recording are in one beam only: a test for
recordings that have no OFF look (docs/multibeam.md).

    python tools/multibeam.py "G9.92-3.44" 58270_66189 --blocks 11 22 33
    python tools/multibeam.py --days 12 --part 1/4          a fixed random draw of scans, one a day

All 13 beams record at once. A transmitter on the sky is in the beam that points
at it; interference from the ground or the telescope's own electronics usually
reaches several. The idea is FAST's multibeam coincidence matching (Luan et al.
2023, arXiv:2301.10890), but not its rule, which accepts up to four touching
beams: Parkes' lie 29 arcminutes apart and are 14 wide.

Every hit's own line (its start and its drift) is measured in the spectra of the
other 12 beams, whether or not the search listed anything there. The hit is
`one beam` when no other beam shows more along that line than noise (NOISE) and
what could leak in: the receiver's published coma lobe, for a source as far as
the half-power edge of its beam, between beams of their published noise. It is
`unknown` when a beam can't be measured there. A pass that another beam's hit
meets at its start or its end on a different line is counted apart, for
interference that wanders can do that, and so can chance.

A block is inconclusive, and nothing in it passes, unless all 13 beams are
there, in place, started together with the same spectra, hold them to within
one, and were searched to the end.

One beam is weaker evidence than an ON-OFF cadence: interference can arise in
one receiver chain. Passes that do not drift are counted apart, and kept: that
is usual of such electronics, but a transmitter can correct for the Earth.
Even a drifting pass is not a candidate. What the test is worth is measured on
real recordings: the real hits that pass, and the planted signals it keeps. A
planted signal is put at a random place within half power of a random beam, and
in all 13 beams as strongly as each would show it.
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
import onoff  # noqa: E402
import reading  # noqa: E402
import searching  # noqa: E402
from gaia_census import RECEIVER  # noqa: E402
from gaia_rank import PARKES_JY  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
LOBE = {b: 10 ** (-1.7 if b <= 7 else -1.4) for b in range(1, 14)}   # coma lobe, ATNF: -17 dB, -14 dB; none named for beam 1
EDGE = 0.5                      # the weakest response a source's own beam may have
NOISE = 5.0
FWHM = 14.0                     # arcminutes
NEAR_CHANNELS = 5               # either way, as Luan et al.
TOGETHER_S = 0.5
TRIES = 30                      # scans of a day looked at for one whose beams recorded together
STRENGTHS = (12, 15, 20, 30, 100, 1000)
EACH = 25
PLANT_DRIFT = 2.0               # Hz a second at most
BEAMS = range(1, 14)
CHANNELS = 1048576              # a block, 3.5 MHz


def whole_scans(mhz=1440):
    """{(target, scan): (day, {beam: url})} of the fields' fine .h5 files in one half of the band, for the beams in place."""
    recordings = json.loads(gzip.decompress((OUT / "recordings.json.gz").read_bytes()))
    urls = {r["id"]: r["url"] for r in json.loads(gzip.decompress((OUT / "archive.json.gz").read_bytes()))}
    out = {}
    for r in recordings:
        for b in r["bands"] if r["field"] else ():
            fine = [urls[i] for i in b["files"] if urls[i].endswith(".0000.h5")]
            if abs(b["mhz"] - mhz) < 20 and fine:
                out.setdefault((r["target"], r["scan"]), (int(r["mjd"]), {}))[1][r["beam"]] = fine[0]
    return out


def at_once(index):
    """{beam: why} of the beams that did not record the same moments, the same way, as most of them did."""
    def most(values):
        return collections.Counter(values).most_common(1)[0][0]
    at, step = (most(i["attrs"][k] for i in index.values()) for k in ("tstart", "tsamp"))
    full = max(i["shape"][0] for i in index.values())
    band = most((i["shape"][2], i["attrs"]["fch1"], i["attrs"]["foff"]) for i in index.values())
    out = {}
    for b, i in index.items():
        if abs(i["attrs"]["tstart"] - at) * 86400 > TOGETHER_S:
            out[b] = "started at another time"
        elif i["attrs"]["tsamp"] != step:
            out[b] = "spectra of another length"
        elif i["shape"][0] < full - 1:
            out[b] = f"{i['shape'][0]} spectra of {full}"
        elif (i["shape"][2], i["attrs"]["fch1"], i["attrs"]["foff"]) != band:
            out[b] = "other channels"
    return out


def allowed(snr, beam, other):
    """The most `other` may show of a source that has `snr` in `beam`: noise, and the coma lobe's share of its power."""
    return NOISE + snr * LOBE[other] / EDGE * PARKES_JY[beam] / PARKES_JY[other]


def verdict(hit, beam, looks):
    """`one beam`, `shared` or `unknown`, from the hit's own line in every beam's spectra. Its strength in its own beam
    is measured as in the others, for the search's own figure for a fast strong line can be half as much."""
    start, unsure = looks[beam].channel(hit["frequency_mhz"]), False

    def along(look):
        return look.best_track(start, hit["drift_hz_s"], NEAR_CHANNELS, 2 + 0.05 * abs(hit["drift_hz_s"]) / look.step)[0]
    own = max(hit["snr"], along(looks[beam]) or 0)
    for other, look in looks.items():
        if other == beam:
            continue
        there = along(look)
        if there is None:
            unsure = True
        elif there > allowed(own, beam, other):
            return "shared"
    return "unknown" if unsure else "one beam"


def met(hit, others, width_hz, span_s=0.0):
    """Whether another beam's hit on a different line is at this one's frequency at the start or at the end."""
    near = NEAR_CHANNELS * width_hz / 1e6
    for hits in others.values():
        for h in hits:
            apart = h["frequency_mhz"] - hit["frequency_mhz"]
            turned = apart + (h["drift_hz_s"] - hit["drift_hz_s"]) * span_s / 1e6
            if min(abs(apart), abs(turned)) <= near < max(abs(apart), abs(turned)):
                return True
    return False


def shares(beam, place, rng):
    """{beam: strength beside the source's own beam's}, for a source `place` arcminutes from that beam's centre: each
    beam's main lobe there, or a sidelobe of any strength up to its coma lobe, over its noise."""
    def centre(b):
        return RECEIVER[b][0] * np.exp(1j * np.radians(RECEIVER[b][1]))

    def main(b):
        return 0.5 ** ((2 * abs(centre(beam) + place - centre(b)) / FWHM) ** 2)
    return {b: 1.0 if b == beam else max(main(b), rng.uniform(0, LOBE[b])) / main(beam) * PARKES_JY[beam] / PARKES_JY[b] for b in BEAMS}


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
    """One block of channels in all the beams: the hits in one beam only, and how planted signals fare."""
    def stop(**why):
        say(f"block {number}: inconclusive, {why}", flush=True)
        return {"block": number, "inconclusive": why}

    missing = [b for b in BEAMS if b not in files]
    if missing:
        return stop(no_fine_file_in_place=missing)
    index = {b: reading.chunk_index(u) for b, u in files.items()}
    odd = at_once(index)
    if odd:
        return stop(not_together=odd)
    attrs, per = index[1]["attrs"], CHANNELS
    data, moved = reading.read_many({u: (number * per, (number + 1) * per) for u in files.values()})
    n_t = min(x.shape[0] for x in data.values())
    spectra = {b: data[u][:n_t] for b, u in files.items()}
    dead = [b for b, x in spectra.items() if not np.isfinite(x).all() or np.median(np.abs(x - np.median(x))) == 0]
    if dead:
        return stop(dead_beams=dead)
    foff, tsamp = attrs["foff"], attrs["tsamp"]
    fch1 = attrs["fch1"] + number * per * foff
    width, span = abs(foff) * 1e6, tsamp * (n_t - 1)

    def search(beam):
        details = {}
        got = searching.search(spectra[beam], foff, tsamp, fch1, sk=False, details=details)
        return onoff.Look(got, attrs["tstart"], fch1, foff, tsamp, details["flat"], 0), details["complete"]

    def all_beams():
        with ThreadPoolExecutor(3) as pool:
            got = dict(zip(BEAMS, pool.map(search, BEAMS)))
        return {b: look for b, (look, _) in got.items()}, [b for b, (_, whole) in got.items() if not whole]

    looks, cut = all_beams()
    mhz = [round(fch1 + per * foff, 3), round(fch1, 3)]
    if cut:
        return {**stop(beams_with_too_many_hits=cut), "mhz": mhz}
    strong = [(b, h) for b, look in looks.items() for h in look.hits if h["snr"] >= searching.SNR_MIN]
    every = sorted((h["frequency_mhz"], b, h["drift_hz_s"], h["snr"]) for b, h in strong)
    apart = np.diff([x[0] for x in every]) > 2 * NEAR_CHANNELS * width / 1e6
    said = [(b, h, verdict(h, b, looks)) for b, h in strong]
    alone = [{"beam": b, **{k: h[k] for k in ("frequency_mhz", "drift_hz_s", "snr")}, "drifts": drifts(h, span, width),
              "met_by_another_line": met(h, {o: x.hits for o, x in looks.items() if o != b}, width, span)}
             for b, h, v in said if v == "one beam"]
    tally = {"drifting": sum(x["drifts"] and not x["met_by_another_line"] for x in alone),
             "level": sum(not x["drifts"] and not x["met_by_another_line"] for x in alone),
             "drifting_met": sum(x["drifts"] and x["met_by_another_line"] for x in alone),
             "level_met": sum(not x["drifts"] and x["met_by_another_line"] for x in alone)}
    out = {"block": number, "mhz": mhz, "spectra": n_t, "gigabytes": round(sum(moved.values()) / 1e9, 2), "hits_in_all": len(strong),
           "distinct_frequencies": int(apart.sum()) + bool(every), "unknown": sum(v == "unknown" for _, _, v in said),
           "one_beam": tally, "passing": alone, "every_hit": every}
    say(f"block {number} ({mhz[0]} to {mhz[1]} MHz): {len(strong)} hits at {out['distinct_frequencies']} frequencies, "
        f"{out['unknown']} unknown, in one beam: {tally}", flush=True)
    if rng is None:
        return out
    planted = []
    for strength in STRENGTHS:
        for _ in range(EACH):
            beam, channel = int(rng.integers(1, 14)), int(rng.integers(per // 20, per - per // 20))
            drift = float(rng.uniform(-PLANT_DRIFT, PLANT_DRIFT))
            place = FWHM / 2 * np.sqrt(rng.uniform()) * np.exp(2j * np.pi * rng.uniform())
            for b, share in shares(beam, place, rng).items():
                plant(spectra[b], channel, drift * tsamp / (foff * 1e6), strength * share)
            planted.append({"beam": beam, "strength": strength, "freq_mhz": fch1 + channel * foff, "drift_hz_s": drift})
    looks, cut = all_beams()
    if cut:
        out["planting_inconclusive"] = cut
        say(f"  planting inconclusive: too many hits in beams {cut}", flush=True)
        return out
    count = collections.defaultdict(lambda: [0, 0, 0, 0])
    for p in planted:
        near = [h for h in looks[p["beam"]].hits if h["snr"] >= searching.SNR_MIN and abs(h["frequency_mhz"] - p["freq_mhz"]) <= 20 * width / 1e6
                and abs(h["drift_hz_s"] - p["drift_hz_s"]) <= 0.15]
        best = max(near, key=lambda h: h["snr"], default=None)
        one = best is not None and verdict(best, p["beam"], looks) == "one beam"
        for k, true in enumerate((True, best is not None, one,
                                  one and not met(best, {o: x.hits for o, x in looks.items() if o != p["beam"]}, width, span))):
            count[p["strength"]][k] += true
    out["planted_found_one_beam_unmet"] = {str(s): v for s, v in count.items()}
    say(f"  planted, found, in one beam, and met by no other line: {out['planted_found_one_beam_unmet']}", flush=True)
    return out


def draw(scans, days, seed):
    """[[(target, scan), ...], ...]: for each of `days` random days its scans in a random order, the first one whose beams
    recorded together to be used. None is of a field the ranked list's stars are in."""
    ranked = {s["name"].split("_")[0] for s in json.loads((OUT / "ranked.json").read_text(encoding="utf-8")) if s["group"] == "recorded while dim"}
    by_day = collections.defaultdict(list)
    for (target, scan), (day, files) in sorted(scans.items()):
        if len(files) == 13 and target.split("_")[0] not in ranked:
            by_day[day].append((target, scan))
    rng = np.random.default_rng(seed)
    some = sorted(rng.choice(sorted(by_day), size=min(days, len(by_day)), replace=False))
    return [[by_day[d][k] for k in rng.permutation(len(by_day[d]))] for d in some]


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("target", nargs="?")
    ask.add_argument("scan", nargs="?")
    ask.add_argument("--days", type=int, help="instead of a target and scan: this many random days, a scan each")
    ask.add_argument("--part", default="1/1", help="with --days: which share of them, as 2/4")
    ask.add_argument("--blocks", type=int, nargs="+", default=[11, 22, 33])
    ask.add_argument("--mhz", type=int, choices=(1280, 1440), default=1440, help="the half of the band")
    ask.add_argument("--seed", type=int, default=20261219)
    args = ask.parse_args()
    part, parts = map(int, args.part.split("/"))
    scans = whole_scans(args.mhz)
    for n, choices in enumerate(draw(scans, args.days, args.seed) if args.days else [[(args.target, args.scan)]]):
        if n % parts != part - 1:
            continue
        passed_over = []
        for target, scan in choices[:TRIES]:
            files = scans[target, scan][1]
            why = at_once({b: reading.chunk_index(u) for b, u in files.items()}) if args.days else {}
            if not why:
                break
            passed_over.append({"target": target, "scan": scan, "why": why})
        print(target, scan, "after", passed_over, flush=True)
        rng = np.random.default_rng([args.seed, n])
        out = {"target": target, "scan": scan, "mhz": args.mhz, "passed_over": passed_over, "files": files,
               "blocks": [block(files, b, rng) for b in args.blocks]}
        path = OUT / "multibeam" / "lines" / f"{target}-{scan}-{args.mhz}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
