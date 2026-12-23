"""Nothing planted: a band named in a random beam, the beams left as they are."""


def plant(view, rng, strength):
    per = view["beams"][1].shape[1]
    c = int(rng.integers(per // 20, per - per // 20))
    f = view["fch1"] + c * view["foff"]
    return [{"beam": int(rng.integers(1, 14)), "band": [f - 1e-4, f + 1e-4]}]
