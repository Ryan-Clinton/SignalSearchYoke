"""After the TESS period search and timing are run again: the pixels for the stars newly or differently timed, then the grades, the stars in
conflict looked at again, and the grades once more.

    python tools/gaia_tess_after.py [EARLIER_TESS_TIMES.json]

A star is put to its pixels again where tess_times.json has it and tess_pixels.json has not, or it has a second kind the pixels lack, or its
period differs from EARLIER_TESS_TIMES.json's (a copy kept before the run).
"""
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


def main(earlier):
    load = lambda p: json.loads(p.read_text(encoding="utf-8")) if p and p.exists() else {}
    stars = again(load(HERE / "tess_times.json"), load(HERE / "tess_pixels.json"), load(earlier))
    print(f"to the pixels again: {len(stars)} {stars}", flush=True)
    for step in ([["gaia_tess_pixels.py", *stars]] if stars else []) + [["gaia_fades_confidence.py", "tess"], ["gaia_tess_conflicts.py"], ["gaia_fades_confidence.py", "tess"]]:
        print("step:", *step, flush=True)
        subprocess.run([sys.executable, str(TOOLS / step[0]), *step[1:]], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
