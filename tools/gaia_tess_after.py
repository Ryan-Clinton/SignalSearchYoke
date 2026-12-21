"""After the TESS period search and timing are run again: the pixels for the stars newly or differently timed, then the grades, the stars in
conflict looked at again, and the grades once more.

    python tools/gaia_tess_after.py [EARLIER_TESS_TIMES.json]

A star is put to its pixels again where tess_times.json has it and tess_pixels.json has not, or it has a second kind the pixels lack, or its
period differs from the one its pixels were last asked about. That is EARLIER_TESS_TIMES.json if given (a copy kept before the run), else
tess_times_pixelled.json, the copy of tess_times.json this tool keeps once every step has run. With neither, a changed period cannot be
seen: the tool says so, and the pixels of any star whose period may have changed must be asked by hand (gaia_tess_pixels.py STAR ...).
"""
import shutil
import json
import subprocess
import sys
from pathlib import Path

from gaia_fades_period import HERE

TOOLS = Path(__file__).resolve().parent


def again(new, pixels, old):
    """The stars whose eclipses the pixels must be asked about again."""
    return [s for s, v in new.items() if s not in pixels or (v.get("other kind") and "other kind" not in pixels[s])
            or (s in old and abs(old[s]["period"] - v["period"]) > 1e-6 * v["period"])]


KEPT = HERE / "tess_times_pixelled.json"      # tess_times.json as it stood when the pixels were last brought up to date


def main(earlier):
    load = lambda p: json.loads(p.read_text(encoding="utf-8")) if p and p.exists() else {}
    earlier = earlier or KEPT
    if not earlier.exists():
        print(f"no earlier timing ({earlier.name}): stars whose period changed will not be put to their pixels again", flush=True)
    stars = again(load(HERE / "tess_times.json"), load(HERE / "tess_pixels.json"), load(earlier))
    print(f"to the pixels again: {len(stars)} {stars}", flush=True)
    for step in ([["gaia_tess_pixels.py", *stars]] if stars else []) + [["gaia_fades_confidence.py", "tess"], ["gaia_tess_conflicts.py"], ["gaia_fades_confidence.py", "tess"]]:
        print("step:", *step, flush=True)
        subprocess.run([sys.executable, str(TOOLS / step[0]), *step[1:]], check=True)
    shutil.copyfile(HERE / "tess_times.json", KEPT)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
