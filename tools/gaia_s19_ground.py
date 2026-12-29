"""The 0.05 to 0.1 mag band's 100 stars not shared, with all bands behind the fade: does the ground see Gaia's faint visits at the same moment?

    python tools/gaia_s19_ground.py      data/analysis/gaia_overlap/fades/s19_100_ground.json

Fixed 29 December 2026, before any of these stars' ground light was read for this question (the copies were fetched by the guard's
period step, which asked only for periods).

The stars: the 100 ids of fades/s19_shallowest_100.txt, their fades as fades/guard_lowered_shallowest/supported/ranked.json gives them
(all 100 are among the stars the guard lowered for a blend). Their ASAS-SN and ZTF light as kept under ground/ (`gaia_eclipse.measurements`,
`gaia_rare.ztf`: each camera, field, band or detector on its own usual).

Each fade is judged by `gaia_fades_single.looked_for`, unchanged: "seen" where a measurement within two hours of the fade's middle is down
by half its depth and three errors and none then is normal, "not seen" where one then is normal, "faint within a day" where two or more
within a day are down and none within two hours, else "no measurement".

The control, the same rule at moments the star was not faint: for each star, as many of its sound G visits (`gaia_guard.sound_visits`) that
are not faint and are more than a day from every faint one as it has fades, drawn at random (seed SEED, without replacement), each given
the star's deepest fade's depth.

The test: of the judged moments (seen or not seen in a survey, fades and control each counted once a survey), the share seen at the fades
against the share seen at the control moments, one-sided Fisher's exact test. **Borne out as a group** where p < SURE; **not borne out**
otherwise, the shares given either way. With too few judged moments (fewer than FEWEST at the fades) the answer is **too few**.

Each star's word, as `gaia_fades_single.standing` gives it from its fades alone (colours not used here): seen by another survey, surveys
disagree, faint within a day, not seen, no other measurement. A star seen at a fade is a star to look at, not an explanation: the ground
seeing a fade says the light is the star's or a close neighbour's, as the two surveys' apertures are wider than Gaia's.
"""
import collections
import json
import random

import numpy as np
from scipy.stats import fisher_exact

from gaia_eclipse import measurements
from gaia_fades_period import OUT
from gaia_fades_single import looked_for
from gaia_rare import ztf

FADES = OUT / "fades"
IDS = FADES / "s19_shallowest_100.txt"
FOLDER = FADES / "guard_lowered_shallowest"
SEED, SURE, FEWEST = 19, 0.05, 10
SURVEYS = ("ASAS-SN", "ZTF")


def series(x):
    """{survey: (times, magnitudes from the usual, errors)} from the kept copies; a survey that gives nothing is left out."""
    out = {}
    for name, call in (("ASAS-SN", lambda: measurements(int(x["source_id"]), errors=True)), ("ZTF", lambda: ztf(x["source_id"], at=(x["ra"], x["dec"])))):
        try:
            got = [np.asarray(c, float) for c in call()[:3]]
        except (Exception, SystemExit) as e:
            print(f"{x['source_id']}: {name} gave nothing ({e})", flush=True)
            continue
        if len(got[0]):
            out[name] = got
    return out


def control(x, rng):
    """The control moments: [{"mjd": [t, t], "depth": deepest}] at visits not faint and a day from every faint one."""
    from gaia_guard import sound_visits
    day, faint = sound_visits(FOLDER / "curves" / f"{x['source_id']}.parquet", x["typical"])
    if not len(day):
        return []
    bad = np.concatenate([day[faint], [t for f in x["fades"] for t in f["mjd"]]])
    calm = [float(t) for t in day[~faint] if not (np.abs(bad - t) <= 1.0).any()]
    deepest = max(f["depth"] for f in x["fades"])
    return [{"mjd": [t, t], "depth": deepest} for t in rng.sample(calm, min(len(x["fades"]), len(calm)))]


def standing(words):
    said = [w for f in words for w in f.values()]
    if "seen" in said and "not seen" in said:
        return "surveys disagree"
    return ("seen by another survey" if "seen" in said else "not seen by another survey" if "not seen" in said
            else "faint within a day in another survey" if "faint within a day" in said else "no other measurement")


def main():
    ids = IDS.read_text(encoding="utf-8").split()
    stars = {x["source_id"]: x for x in json.loads((FOLDER / "supported" / "ranked.json").read_text(encoding="utf-8"))["stars"] if x["source_id"] in set(ids)}
    rng, out, tally = random.Random(SEED), {}, {"fades": collections.Counter(), "control": collections.Counter()}
    for n, s in enumerate(ids, 1):
        x = stars[s]
        light = series(x)
        fades = [{"mjd": f["mjd"], "depth": f["depth"], **looked_for(f, light)} for f in x["fades"]]
        calm = [{"mjd": c["mjd"][0], "depth": c["depth"], **looked_for(c, light)} for c in control(x, rng)]
        for kind, rows in (("fades", fades), ("control", calm)):
            for r in rows:
                for v in SURVEYS:
                    if v in r:
                        tally[kind][r[v]] += 1
        out[s] = {"surveys": sorted(light), "fades": fades, "control": calm, "standing": standing([{v: f[v] for v in SURVEYS if v in f} for f in fades])}
        if n % 10 == 0:
            print(f"{n} of {len(ids)}", flush=True)
    a, b = tally["fades"], tally["control"]
    judged = a["seen"] + a["not seen"]
    if judged < FEWEST:
        verdict, p = "too few", None
    else:
        p = float(fisher_exact([[a["seen"], a["not seen"]], [b["seen"], b["not seen"]]], alternative="greater")[1])
        verdict = "borne out as a group" if p < SURE else "not borne out"
    result = {"what": __doc__.split("\n")[0], "seed": SEED, "verdict": verdict, "p": p,
              "fades": dict(a), "control": dict(b),
              "share seen": {"fades": round(a["seen"] / judged, 3) if judged else None,
                             "control": round(b["seen"] / (b["seen"] + b["not seen"]), 3) if b["seen"] + b["not seen"] else None},
              "stars": dict(collections.Counter(v["standing"] for v in out.values())), "each": out}
    (FADES / "s19_100_ground.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "each"}, indent=1))


if __name__ == "__main__":
    main()
