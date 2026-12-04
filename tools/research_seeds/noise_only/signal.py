"""Nothing planted: a band named at random, the looks left as they are."""


def plant(looks, rng, strength):
    n_f = looks[0]["spectra"].shape[1]
    w = int(rng.integers(2000, 8001))
    c0 = rng.uniform(5000, n_f - 5000 - w)
    f = [looks[0]["fch1"] + c * looks[0]["foff"] for c in (c0, c0 + w)]
    return [{"band": [min(f), max(f)]}]
