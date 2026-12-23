"""TESS for the once-measured fades that no other survey saw and that do not repeat on the ground (S15)

    .venv-gaia\\Scripts\\python tools/gaia_fades_alone_tess.py names      the stars, one per line, for the TESS steps (9 to 12) by name
    .venv-gaia\\Scripts\\python tools/gaia_fades_alone_tess.py verdict    fades/alone_tess.json
    .venv-gaia\\Scripts\\python tools/gaia_fades_alone_tess.py run        the TESS steps by name for them (images for those MIT's light curves leave
                                                                          out), then the verdict

Of the 229 stars whose fades Gaia measured once, that no other survey measured at the time and that all of Gaia's bands support
(`gaia_fades_confidence.py alone`), 88 repeat on the ground and TESS bore them out. This is for the other 141: 10 that rest on one survey,
26 only possible and 105 with no period from the ground.

The test, fixed before any TESS light of these stars is read. The stars go through the TESS steps by name, unchanged (`gaia_tess.py`,
`gaia_tess_period.py`, `gaia_tess_times.py`, `gaia_tess_pixels.py`), Gaia's fade being the deepest of the star's, as the ground grading used. Then
`gaia_fades_confidence.tess_says`, unchanged, says of each: **explained** ("eclipses in TESS": every faint time of the fade in an eclipse that the
pixels say is the star's own, the fade no deeper than such an eclipse can make it, the period found without the fade); **a joint fit** (the same,
but the period found only with the fade among its eclipses: not a test, said so); **not explained** (TESS's eclipses are not the star's, or leave the
fade out, or are too shallow); or **not timed** (no light, no dips, or no period settled and timed).

The control: each fade moved 3 to 50 days from where it was, at random (seed 20261223), and judged by the same rule against the same timings.
How many the moved fades call explained is how many the real ones would by luck. The result is the count explained, beside the control's; a star
explained says its fade is likely an eclipse of a pair, and which stars are luck's is not known.
"""
import json
import subprocess
import sys
from collections import Counter

import numpy as np

from gaia_fades_confidence import tess_says
from gaia_fades_period import HERE


SEED = 20261223


def stars():
    graded = json.loads((HERE / "confidence_alone.json").read_text(encoding="utf-8"))
    return sorted(s for s, v in graded.items() if v["level"] != "repeating")


def judged(star, fade, timed, pixels, tess):
    said = tess_says(star, fade, timed, pixels, tess.get(star, {}).get("own light", 1.0))
    if said is None:
        light = tess.get(star)
        why = "no light" if not light or not light["watched"] else "no eclipses timed"
        return "not timed", {"why": why}
    level, rests = said
    if level == "eclipses in TESS":
        return "explained", rests
    if level.startswith("eclipses in TESS"):
        return "a joint fit", rests
    return "not explained", rests


def verdict():
    ranked = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    timed, pixels, tess = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess_times", "tess_pixels", "tess"))
    graded = json.loads((HERE / "confidence_alone.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(SEED)
    out, moved = {}, {}
    for s in stars():
        fade = max(ranked[s]["fades"], key=lambda f: f["depth"])
        level, rests = judged(s, fade, timed, pixels, tess)
        out[s] = {"ground": graded[s]["level"], "verdict": level, **rests}
        shift = float(rng.uniform(3, 50) * rng.choice([-1, 1]))
        moved[s] = judged(s, {**fade, "mjd": [m + shift for m in fade["mjd"]]}, timed, pixels, tess)[0]
    tally = {"stars": len(out), "verdicts": dict(Counter(v["verdict"] for v in out.values())),
             "by the ground's grade": {g: dict(Counter(v["verdict"] for v in out.values() if v["ground"] == g)) for g in sorted({v["ground"] for v in out.values()})},
             "control, the fades moved": dict(Counter(moved.values()))}
    (HERE / "alone_tess.json").write_text(json.dumps({"tally": tally, "stars": out, "control": moved}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally, indent=1))
    for s, v in out.items():
        if v["verdict"] in ("explained", "a joint fit") or v.get("why", "").startswith("an eclipsing pair"):
            print(f"  {s} ({v['ground']}): {v['verdict']}, {v.get('why', '')} {v.get('period', '')}")


def run():
    def step(*args):
        print(">>", *args[:2], flush=True)
        subprocess.run([sys.executable, *args], check=True)
    names = stars()
    step("tools/gaia_tess.py", *names)
    tess = json.loads((HERE / "tess.json").read_text(encoding="utf-8"))
    bare = [s for s in names if s in tess and tess[s]["sectors that covered it"] and not tess[s]["watched"]]
    print(len(bare), "covered with no light curve: from the images", flush=True)
    if bare:
        step("tools/gaia_tess_images.py", *bare)
    for tool in ("gaia_tess_period.py", "gaia_tess_times.py", "gaia_tess_pixels.py"):
        step(f"tools/{tool}", *names)
    verdict()


if __name__ == "__main__":
    if sys.argv[1:] == ["names"]:
        print(*stars(), sep="\n")
    elif sys.argv[1:] == ["run"]:
        run()
    elif sys.argv[1:] == ["verdict"]:
        verdict()
    else:
        raise SystemExit(__doc__)
