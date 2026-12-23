"""Five plain drifting tones, each in one beam within half power of it, with every other beam's leak."""
import numpy as np

import multibeam_rule as rule


def plant(view, rng, strength):
    beams = view["beams"]
    n_t, per = beams[1].shape
    step = view["tsamp"] / (view["foff"] * 1e6)
    out = []
    for _ in range(5):
        beam = int(rng.integers(1, 14))
        place = rule.FWHM / 2 * np.sqrt(rng.uniform()) * np.exp(2j * np.pi * rng.uniform())
        channel, drift = int(rng.integers(per // 20, per - per // 4)), float(rng.uniform(-2.0, 2.0))
        for b, share in rule.shares(beam, place, rng).items():
            rule.plant(beams[b], channel, drift * step, strength * share, steady=True)
        ends = view["fch1"] + view["foff"] * np.array([channel, channel + drift * step * n_t])
        out.append({"beam": beam, "band": [float(ends.min()), float(ends.max())]})
    return out
