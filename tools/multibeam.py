"""Which signals in a Parkes 13-beam recording are in one beam only: a test for
recordings that have no OFF look (docs/multibeam.md).

    python tools/multibeam.py "G9.92-3.44" 58270_66189 --blocks 11 22 33
    python tools/multibeam.py --days 12 --part 1/4          a fixed random draw of scans, one a day
    python tools/multibeam.py --sample docs/multibeam-validation.json --part 1/4     the scans of a list fixed beforehand
    python tools/multibeam.py --draw docs/multibeam-validation.json                  makes that list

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
Even a drifting pass is not a candidate. `family` names what ties a pass to
others in its beam (below), as one unsteady clock in a receiver does. The kinds
of tie are those used to settle BLC1 (Sheikh et al. 2021, arXiv:2111.06350):
lines that drift alike in proportion to their frequency, that mirror each other,
that stand a clock's multiples apart. They looked by eye, so the limits here are
this project's own. A transmitter could send such a family too: a tied pass is
held back and counted, not called interference. What the test is worth is measured on
real recordings: the real hits that pass, and the planted signals it keeps. A
planted signal is put at a random place within half power of a random beam, and
in all 13 beams as strongly as each would show it.
"""
import argparse
import collections
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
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
ALIKE_HZ_S = 0.1                # how near two drifts are, at 1,400 MHz, that count as alike
APART_HZ, CLOCK_HZ, CLOCK_SLACK_HZ = 500.0, 1000.0, 25.0
OTHERS = 2                      # passes of the beam a pass must be tied to
FEW_BEAMS = 4                   # at most this many beams over full: the beams' own trouble, not the band's
KINDS = ("plain", "level", "curved", "half the time", "at the beam's edge", "five in a row", "on interference")
STILL = (30, 300)               # strengths of those, as a tone that stays in its channel would have
OF_EACH = 10
DEVELOPED_ON = (58264, 58268, 58270, 58275, 58326, 58338, 58345, 58355, 58410, 58574, 58663, 58664, 58665)     # days (MJD) the rules were made from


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


def family(hit, others):
    """What ties a pass to OTHERS or more of `others`, the same beam's other passes in the block: some of `drift alike`
    (either way, in proportion to frequency), `whole kilohertz apart` and `one wandering line`."""
    def hz(h):
        return (h["frequency_mhz"] - hit["frequency_mhz"]) * 1e6
    away = [h for h in others if abs(hz(h)) > APART_HZ]
    rate = hit["drift_hz_s"] / hit["frequency_mhz"] * 1400
    out = []
    if hit["drifts"] and sum(abs(abs(h["drift_hz_s"] / h["frequency_mhz"] * 1400) - abs(rate)) <= ALIKE_HZ_S for h in away if h["drifts"]) >= OTHERS:
        out.append("drift alike")
    if sum(abs((hz(h) + CLOCK_HZ / 2) % CLOCK_HZ - CLOCK_HZ / 2) <= CLOCK_SLACK_HZ for h in away) >= OTHERS:
        out.append("whole kilohertz apart")
    if sum(NEAR_CHANNELS * 3.338 < abs(hz(h)) <= APART_HZ for h in others) >= OTHERS:
        out.append("one wandering line")
    return out


def credited(planted, found, before, width_hz):
    """The hit each planted signal is given, or None: its strongest of `found` (a list a signal) that no other has taken and that was not there `before` it was planted
    ({beam: hits}) at 0.7 of the strength or more. The strongest signals choose first."""
    def old(h, beam):
        return any(abs(b["frequency_mhz"] - h["frequency_mhz"]) * 1e6 <= NEAR_CHANNELS * width_hz and abs(b["drift_hz_s"] - h["drift_hz_s"]) <= 0.05
                   and b["snr"] >= 0.7 * h["snr"] for b in before[beam])
    out, taken = [None] * len(planted), set()
    for k in sorted(range(len(planted)), key=lambda k: -planted[k]["strength"]):
        beam = planted[k]["beam"]
        for h in sorted(found[k], key=lambda h: -h["snr"]):
            key = beam, h["frequency_mhz"], h["drift_hz_s"]
            if key not in taken and not old(h, beam):
                taken.add(key)
                out[k] = h
                break
    return out


def troubled(blocks):
    """The beams that were over full in some block of a scan where most beams were not."""
    cut = [b["inconclusive"].get("beams_with_too_many_hits", []) for b in blocks if "inconclusive" in b]
    return sorted({b for some in cut if len(some) <= FEW_BEAMS for b in some})


def shares(beam, place, rng):
    """{beam: strength beside the source's own beam's}, for a source `place` arcminutes from that beam's centre: each
    beam's main lobe there, or a sidelobe of any strength up to its coma lobe, over its noise."""
    def centre(b):
        return RECEIVER[b][0] * np.exp(1j * np.radians(RECEIVER[b][1]))

    def main(b):
        return 0.5 ** ((2 * abs(centre(beam) + place - centre(b)) / FWHM) ** 2)
    return {b: 1.0 if b == beam else max(main(b), rng.uniform(0, LOBE[b])) / main(beam) * PARKES_JY[beam] / PARKES_JY[b] for b in BEAMS}


def drifts(hit, span_s, width_hz):
    """Whether a hit moved by two channels or more during the recording. A steady tone between two channels is said to move by one in about half of
    tries at any strength (docs/multibeam.md), so one channel is not a drift."""
    return abs(hit["drift_hz_s"]) * span_s >= width_hz * 1.99


def channels_moved(hit, span_s, width_hz):
    return round(abs(hit["drift_hz_s"]) * span_s / width_hz, 2)


def added(looks, beam):
    """A look whose spectra are those of the other 12 beams added together, as the search flattened them."""
    key = (id(looks), beam)
    if added.kept.get("key") != key:
        total = added.kept["total"] if added.kept.get("of") == id(looks) else sum(look.flat for look in looks.values())
        one = looks[beam]
        added.kept = {"key": key, "of": id(looks), "total": total,
                      "look": onoff.Look([], one.tstart, one.fch1, one.foff, one.tsamp, total - one.flat, 0)}
    return added.kept["look"]


added.kept = {}


def in_other_beams_added(hit, beam, looks):
    """Whether the hit's own line shows in the other 12 beams added together, more than noise and the coma lobes' leakage would give.
    Interference that reaches every beam at 3 or 4 times the noise passes the one-beam check, which looks at one other beam at a time;
    added, 12 beams give it 3.5 times the strength over the noise. A source in one beam leaks into each other at most its coma lobe, so the
    added leakage is the sum of those over the 12, against noise grown by the square root of 12."""
    look = added(looks, beam)
    there = look.best_track(look.channel(hit["frequency_mhz"]), hit["drift_hz_s"], NEAR_CHANNELS, 2 + 0.05 * abs(hit["drift_hz_s"]) / look.step)[0]
    if there is None:
        return None
    own = max(hit["snr"], looks[beam].best_track(looks[beam].channel(hit["frequency_mhz"]), hit["drift_hz_s"], NEAR_CHANNELS,
                                                  2 + 0.05 * abs(hit["drift_hz_s"]) / looks[beam].step)[0] or 0)
    leak = sum(own * LOBE[o] / EDGE * PARKES_JY[beam] / PARKES_JY[o] for o in BEAMS if o != beam) / np.sqrt(len(BEAMS) - 1)
    return bool(there > NOISE + leak)


def plant(spectra, first_channel, drift_channels, strength, bend=0.0, on=None, steady=False):
    """Adds a tone that moves `drift_channels` a spectrum, with the strength a full sum along it would have. `steady`:
    the strength is what it would have standing still, so its power stays the same however many channels it crosses.
    `bend` is channels a spectrum, a spectrum; `on` the spectra it is sent in."""
    n_t, n_f = spectra.shape
    for t in range(n_t) if on is None else on:
        start, pace = first_channel + drift_channels * t + bend * t * t / 2, drift_channels + bend * (t + 0.5)
        cells = np.unique(np.floor(np.linspace(start, start + pace, 1 + 4 * int(np.ceil(abs(pace)) or 1))[:-1]).astype(int))
        cells = cells[(cells >= 0) & (cells < n_f)]
        if len(cells):
            near = spectra[t, max(0, cells[0] - 512):cells[0] + 512]
            noise = 1.4826 * np.median(np.abs(near - np.median(near)))
            spectra[t, cells] += strength * noise / np.sqrt(n_t) / (len(cells) if steady else np.sqrt(len(cells)))


def kinds_planted(spectra, real, first_mhz, foff, tsamp, rng):
    """Plants OF_EACH of every kind at every strength of STILL, in all 13 beams, and says what was planted where."""
    per, n_t, out = spectra[1].shape[1], spectra[1].shape[0], []
    for kind in KINDS:
        for strength in STILL:
            group = None
            for k in range(OF_EACH):
                if group is None or kind != "five in a row" or k % 5 == 0:
                    beam, channel = int(rng.integers(1, 14)), int(rng.integers(per // 20, per - per // 4))
                    drift, gap = float(rng.uniform(-PLANT_DRIFT, PLANT_DRIFT)), int(rng.integers(300, per // 25))
                    far = 1.0 if kind == "at the beam's edge" else np.sqrt(rng.uniform())
                    place, group = FWHM / 2 * far * np.exp(2j * np.pi * rng.uniform()), len(out)
                elif kind == "five in a row":
                    channel += gap
                if kind == "level":
                    drift = 0.0
                if kind == "on interference" and real:
                    channel = round((real[int(rng.integers(len(real)))] - first_mhz) / foff) + int(rng.integers(-3, 4))
                bend = float(rng.uniform(0.0005, 0.003) * rng.choice([-1, 1])) if kind == "curved" else 0.0         # Hz a second, a second
                on = range(*(lambda a: (a, a + n_t // 2))(int(rng.integers(0, n_t - n_t // 2 + 1)))) if kind == "half the time" else None
                step = tsamp / (foff * 1e6)
                for b, share in shares(beam, place, rng).items():
                    plant(spectra[b], channel, drift * step, strength * share, bend * tsamp * step, on, steady=True)
                out.append({"kind": kind, "strength": strength, "beam": beam, "group": group, "freq_mhz": first_mhz + channel * foff,
                            "drift_hz_s": drift, "bend": bend})
    return out


def block(files, number, rng=None, say=print, kinds=False):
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
              "channels_moved": channels_moved(h, span, width), "in_other_beams_added": in_other_beams_added(h, b, looks),
              "met_by_another_line": met(h, {o: x.hits for o, x in looks.items() if o != b}, width, span)}
             for b, h, v in said if v == "one beam"]
    for x in alone:
        x["family"] = family(x, [y for y in alone if y is not x and y["beam"] == x["beam"]])
    tally = {"drifting": sum(x["drifts"] and not x["met_by_another_line"] for x in alone),
             "level": sum(not x["drifts"] and not x["met_by_another_line"] for x in alone),
             "drifting_met": sum(x["drifts"] and x["met_by_another_line"] for x in alone),
             "level_met": sum(not x["drifts"] and x["met_by_another_line"] for x in alone)}
    out = {"block": number, "mhz": mhz, "spectra": n_t, "gigabytes": round(sum(moved.values()) / 1e9, 2), "hits_in_all": len(strong),
           "distinct_frequencies": int(apart.sum()) + bool(every), "unknown": sum(v == "unknown" for _, _, v in said),
           "one_beam": tally, "passing": alone, "every_hit": every}
    say(f"block {number} ({mhz[0]} to {mhz[1]} MHz): {len(strong)} hits at {out['distinct_frequencies']} frequencies, "
        f"{out['unknown']} unknown, in one beam: {tally}, {sum(bool(x['family']) for x in alone)} of them tied to others", flush=True)
    if rng is None:
        return out
    if kinds:
        planted = kinds_planted(spectra, [x[0] for x in every], fch1, foff, tsamp, rng)
        before = {b: look.hits for b, look in looks.items()}
        looks, cut = all_beams()
        if cut:
            out["planting_inconclusive"] = cut
            say(f"  planting inconclusive: too many hits in beams {cut}", flush=True)
            return out
        kept, found = [], []
        for p in planted:
            middle = p["drift_hz_s"] + p["bend"] * span / 2
            slack = 0.15 + abs(p["bend"]) * span / 2
            found.append([h for h in looks[p["beam"]].hits if h["snr"] >= searching.SNR_MIN and abs(h["drift_hz_s"] - middle) <= slack
                          and abs(h["frequency_mhz"] - p["freq_mhz"]) * 1e6 <= 20 * width + abs(p["bend"]) * span ** 2 / 2])
        for p, best in zip(planted, credited(planted, found, before, width)):
            kept.append(None if best is None or verdict(best, p["beam"], looks) != "one beam" else
                        {**best, "drifts": drifts(best, span, width), "in_other_beams_added": in_other_beams_added(best, p["beam"], looks)})
            p["found"] = best is not None
        count = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
        for k, (p, h) in enumerate(zip(planted, kept)):
            beside = [x for x in alone if x["beam"] == p["beam"]]
            beside += [x for j, x in enumerate(kept) if x is not None and j != k and planted[j]["group"] == p["group"] and p["kind"] == "five in a row"]
            untied = h is not None and not family(h, beside)
            for m, true in enumerate((True, p["found"], h is not None, untied, untied and h["in_other_beams_added"] is False)):
                count[f"{p['kind']}, {p['strength']}"][m] += bool(true)
        out["planted_found_one_beam_untied"] = dict(count)
        say(f"  planted, found, in one beam, tied to nothing, and not in the other beams added: {dict(count)}", flush=True)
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
    before = {b: look.hits for b, look in looks.items()}
    looks, cut = all_beams()
    if cut:
        out["planting_inconclusive"] = cut
        say(f"  planting inconclusive: too many hits in beams {cut}", flush=True)
        return out
    count = collections.defaultdict(lambda: [0, 0, 0, 0])
    found = [[h for h in looks[p["beam"]].hits if h["snr"] >= searching.SNR_MIN and abs(h["frequency_mhz"] - p["freq_mhz"]) <= 20 * width / 1e6
              and abs(h["drift_hz_s"] - p["drift_hz_s"]) <= 0.15] for p in planted]
    for p, best in zip(planted, credited(planted, found, before, width)):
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


def first_together(job):
    """(target, scan, day, blocks in its band, {beam: file}) of the first of a day's scans whose beams recorded together, or None."""
    for target, scan, day, files in job[:TRIES]:
        index = {b: reading.chunk_index(u) for b, u in files.items()}
        if not at_once(index):
            return target, scan, day, index[1]["shape"][2] // CHANNELS, {b: {"url": u, "bytes": index[b]["size"], "etag": index[b]["etag"]} for b, u in sorted(files.items())}
    return None


def spread(blocks, rng, parts=3):
    """A random block from each of `parts` equal parts of a band, so that a sample covers all of it and not the same places every time."""
    edges = np.linspace(0, blocks, parts + 1).astype(int)
    return [int(rng.integers(a, z)) for a, z in zip(edges[:-1], edges[1:])]


def manifest(path, seed=20261221):
    """Fixes, before any is read, a scan of each half of the band on every day the rules were not made from: the first in a
    random order whose beams recorded together, by the files' headers alone, and a random block in each third of its band.
    (docs/multibeam-validation.json was made before this with seed 20261220, and blocks 11, 22 and 33 of every scan.)"""
    rng = np.random.default_rng([seed, 1])
    out = []
    with ProcessPoolExecutor(8) as pool:
        for mhz in (1440, 1280):
            scans = {k: v for k, v in whole_scans(mhz).items() if v[0] not in DEVELOPED_ON}
            jobs = [[(*k, *scans[k]) for k in choices] for choices in draw(scans, 1000, seed + mhz)]
            for got in pool.map(first_together, jobs):
                if got:
                    target, scan, day, many, files = got
                    out.append({"target": target, "scan": scan, "mjd": day, "mhz": mhz, "blocks": spread(many, rng), "files": files})
                print(len(out), "scans", flush=True)
    out.sort(key=lambda x: (x["mjd"], x["mhz"]))
    path.write_text(json.dumps({"seed": seed, "days_left_out": DEVELOPED_ON, "scans": out}, indent=1) + "\n", encoding="utf-8")


def validate(path, part, parts):
    """Searches the scans of a list that manifest() made, and keeps each one's result."""
    fixed = json.loads(path.read_text(encoding="utf-8"))
    for n, x in enumerate(fixed["scans"]):
        kept = OUT / "multibeam" / path.stem / f"{x['target']}-{x['scan']}-{x['mhz']}.json"
        if n % parts != part - 1 or kept.exists():
            continue
        print(x["target"], x["scan"], x["mhz"], flush=True)
        changed = [b for b, f in x["files"].items() if reading.chunk_index(f["url"])["etag"] != f["etag"]]
        if changed:
            raise SystemExit(f"the files of beams {changed} are not the ones that were fixed")
        rng = np.random.default_rng([fixed["seed"], n])
        blocks = [block({int(b): f["url"] for b, f in x["files"].items()}, k, rng, kinds=True) for k in x["blocks"]]
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps({**{k: x[k] for k in ("target", "scan", "mjd", "mhz")}, "troubled_beams": troubled(blocks), "blocks": blocks},
                                   indent=1) + "\n", encoding="utf-8")


def again(path, part, parts):
    """Reads again, with signals planted, the blocks of a list's scans that had a drifting pass nothing tied, and keeps each answer
    in multibeam/again/: the rules since added measured where the old ones failed. Development data: what passes here says nothing
    of scans not read, and only one that fails here is settled."""
    fixed = json.loads(path.read_text(encoding="utf-8"))
    jobs = []
    for n, x in enumerate(fixed["scans"]):
        result = json.loads((OUT / "multibeam" / path.stem / f"{x['target']}-{x['scan']}-{x['mhz']}.json").read_text(encoding="utf-8"))
        jobs += [(n, x, b["block"]) for b in result["blocks"]
                 if any(p["drifts"] and not p["family"] and p["beam"] not in result["troubled_beams"] for p in b.get("passing", []))]
    for k, (n, x, number) in enumerate(jobs):
        kept = OUT / "multibeam" / "again" / f"{x['target']}-{x['scan']}-{x['mhz']}-{number}.json"
        if k % parts != part - 1 or kept.exists():
            continue
        print(k + 1, "of", len(jobs), x["target"], x["scan"], x["mhz"], number, flush=True)
        got = block({int(b): f["url"] for b, f in x["files"].items()}, number, np.random.default_rng([fixed["seed"], n, number, 2]), kinds=True)
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps({**{k: x[k] for k in ("target", "scan", "mjd", "mhz")}, "block": got}, indent=1) + "\n", encoding="utf-8")


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("target", nargs="?")
    ask.add_argument("scan", nargs="?")
    ask.add_argument("--days", type=int, help="instead of a target and scan: this many random days, a scan each")
    ask.add_argument("--part", default="1/1", help="with --days: which share of them, as 2/4")
    ask.add_argument("--blocks", type=int, nargs="+", default=[11, 22, 33])
    ask.add_argument("--mhz", type=int, choices=(1280, 1440), default=1440, help="the half of the band")
    ask.add_argument("--seed", type=int, default=20261219)
    ask.add_argument("--draw", type=Path, help="make a list of scans to validate on, and stop")
    ask.add_argument("--sample", type=Path, help="search the scans of such a list")
    ask.add_argument("--again", type=Path, help="read again the blocks of such a list that had a drifting pass nothing tied")
    ask.add_argument("--quick", action="store_true", help="the same search, compiled (tools/quick_search.py)")
    args = ask.parse_args()
    if args.quick:
        import quick_search
        quick_search.switch_on()
    if args.draw:
        return manifest(args.draw)
    part, parts = map(int, args.part.split("/"))
    if args.sample:
        return validate(args.sample, part, parts)
    if args.again:
        return again(args.again, part, parts)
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
