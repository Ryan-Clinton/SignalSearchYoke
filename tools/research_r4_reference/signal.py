"""The project's one-beam planting for R4, the engine's REFERENCE (docs/research/r4-domain-plan.md): what a rule must
find before anything counts. Signals from the sky, each in one beam at a random place within half power of it (or at
its half-power edge), with what every other beam picks up of it (multibeam_rule.shares: its main lobe there, or a
sidelobe up to the published coma lobe), of the validation's kinds (docs/multibeam.md): plain, level, curved, sent
half the time, at the beam's edge, and five in a row from one source. Constant power: `strength` is what the signal
would have standing still, so a fast one is spread thinner (multibeam_rule.plant, steady)."""
import numpy as np

import multibeam_rule as rule

KINDS = ("plain", "level", "curved", "half the time", "at the beam's edge")
OF_EACH = 2


def plant(view, rng, strength):
    beams = view["beams"]
    n_t, per = beams[1].shape
    foff, tsamp = view["foff"], view["tsamp"]
    step = tsamp / (foff * 1e6)                 # channels a spectrum, per Hz a second
    out = []

    def one(kind, beam, channel, drift, place, on=None, bend=0.0):
        for b, share in rule.shares(beam, place, rng).items():
            rule.plant(beams[b], channel, drift * step, strength * share, bend * tsamp * step, on, steady=True)
        t = np.arange(n_t + 1)
        track = channel + drift * step * t + bend * tsamp * step * t * t / 2
        f = view["fch1"] + foff * np.array([track.min(), track.max()])
        out.append({"beam": beam, "band": [float(f.min()), float(f.max())]})

    def where(edge=False):
        beam = int(rng.integers(1, 14))
        far = 1.0 if edge else np.sqrt(rng.uniform())
        return beam, rule.FWHM / 2 * far * np.exp(2j * np.pi * rng.uniform())

    for kind in KINDS:
        for _ in range(OF_EACH):
            beam, place = where(kind == "at the beam's edge")
            channel = int(rng.integers(per // 20, per - per // 4))
            drift = 0.0 if kind == "level" else float(rng.uniform(-rule.PLANT_DRIFT, rule.PLANT_DRIFT))
            bend = float(rng.uniform(0.0005, 0.003) * rng.choice([-1, 1])) if kind == "curved" else 0.0
            on = None
            if kind == "half the time":
                a = int(rng.integers(0, n_t - n_t // 2 + 1))
                on = range(a, a + n_t // 2)
            one(kind, beam, channel, drift, place, on, bend)
    beam, place = where()
    channel, gap = int(rng.integers(per // 20, per - per // 4)), int(rng.integers(300, per // 25))
    drift = float(rng.uniform(-rule.PLANT_DRIFT, rule.PLANT_DRIFT))
    for k in range(5):
        one("five in a row", beam, channel + k * gap, drift, place)
    return out
