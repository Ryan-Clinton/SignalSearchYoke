"""The project's one-beam rule, as the baseline runs it: each beam searched, a hit's verdict along its line in every
other beam, and the passes in one beam not in the other 12 added and tied to no family, scored by SNR."""
import numpy as np

import multibeam_rule as rule
import onoff
import searching

KEEP = ("added", "untied")


def detect(view):
    beams = view["beams"]
    looks, whole = {}, True
    for b, s in beams.items():
        details = {}
        got = searching.search(np.asarray(s, dtype=np.float64), view["foff"], view["tsamp"], view["fch1"], sk=False,
                               details=details)
        looks[b] = onoff.Look(got, view["tstart"], view["fch1"], view["foff"], view["tsamp"], details["flat"], 0)
        whole = whole and details["complete"]
    if not whole:
        return []
    n_t = beams[1].shape[0]
    _, _, alone = rule.passes(looks, abs(view["foff"]) * 1e6, view["tsamp"] * (n_t - 1))
    keep = [x for x in alone
            if ("added" not in KEEP or x["in_other_beams_added"] is False) and ("untied" not in KEEP or not x["family"])]
    return [{"beam": x["beam"], "frequency_mhz": x["frequency_mhz"], "score": x["snr"]}
            for x in sorted(keep, key=lambda x: -x["snr"])[:1000]]
