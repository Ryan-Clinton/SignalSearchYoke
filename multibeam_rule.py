"""The one-beam rule of docs/multibeam.md, apart from fetching: numpy, searching and onoff only, so that the research
engine's worker can load it (docs/research/r4-domain-plan.md). tools/multibeam.py imports everything here and is
unchanged in what it does. RECEIVER and PARKES_JY are gaia_census's and gaia_rank's, copied so as not to load those
modules (which fetch with requests); tests/test_multibeam.py holds the copies to them.
"""
import numpy as np

import onoff
import searching

RECEIVER = {1: (0.0, 0), **{b: (29.09, (60 * (2 - b)) % 360) for b in range(2, 8)},
            **{b: (50.76, (30 - 60 * (b - 8)) % 360) for b in range(8, 14)}}
PARKES_JY = {1: 29.0, **dict.fromkeys(range(2, 8), 30.0), **dict.fromkeys(range(8, 14), 36.0)}     # system noise by beam, ATNF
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


def passes(looks, width, span):
    """(strong, said, alone) of a block's searched beams ({beam: onoff.Look}): every hit at SNR_MIN or more as
    (beam, hit), each with its verdict, and the hits in one beam with what the rule says of each (drift, the beams
    added, another line meeting it, and its family among the same beam's passes)."""
    strong = [(b, h) for b, look in looks.items() for h in look.hits if h["snr"] >= searching.SNR_MIN]
    said = [(b, h, verdict(h, b, looks)) for b, h in strong]
    alone = [{"beam": b, **{k: h[k] for k in ("frequency_mhz", "drift_hz_s", "snr")}, "drifts": drifts(h, span, width),
              "channels_moved": channels_moved(h, span, width), "in_other_beams_added": in_other_beams_added(h, b, looks),
              "met_by_another_line": met(h, {o: x.hits for o, x in looks.items() if o != b}, width, span)}
             for b, h, v in said if v == "one beam"]
    for x in alone:
        x["family"] = family(x, [y for y in alone if y is not x and y["beam"] == x["beam"]])
    return strong, said, alone
