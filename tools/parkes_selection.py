"""The two Parkes validation cadences (docs/next-work.md, section 3, step 2), from step 12's saved listing and the
chosen files' HDF5 index alone; no spectra are read.

    python tools/parkes_selection.py list    data/analysis/parkes_selection/list.json: the runs it draws from, in
                                             order, with the list's SHA-256 (committed before the draw)
    python tools/parkes_selection.py draw    data/analysis/parkes_selection/draw.json: the two cadences

The list: every whole run of parkes_listing.runs except the development star's and Proxima Centauri's, sorted by
the first look's MJD, then its URL. The draw: the list permuted by numpy's default_rng(SEED); walking the
permutation, a run is taken if its first look's header opens and gives 121 blocks or more, and (for the second)
its star differs from the first's and the two are more than 30 days apart. A run whose header can't be read, or
that fails a condition, is passed over and written down with why.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import parkes_listing  # noqa: E402
import yoke  # noqa: E402

OUT = yoke.DATA / "analysis" / "parkes_selection"
SEED = 20261207
# The list as committed before the draw (`list`): the draw refuses any other.
LIST_SHA256 = "54560fcd6bdabcb539b692ed27232a6a063d2d8c74314da97d280b083f8b6b46"
MIN_BLOCKS = 121
MIN_DAYS = 30.0
PROXIMA = {"PROXIMA", "PROXIMACEN", "GJ551", "HIP70890"}
DEVELOPMENT = yoke.DATA / "analysis" / "parkes_development.json"


def eligible(found, development_star):
    out = []
    for star, rows in found:
        if star == development_star or star.upper().replace("_", "").replace(" ", "") in PROXIMA:
            continue
        out.append({"star": star, "mjd": rows[0]["mjd"], "centre_mhz": rows[0]["center_freq"],
                    "looks": [r["url"] for r in rows]})
    out.sort(key=lambda r: (r["mjd"], r["looks"][0]))
    return out


def list_sha256(runs):
    return hashlib.sha256(json.dumps(runs, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def blocks_of(url):
    """(blocks, None) from the file's HDF5 index, or (None, why)."""
    import reading
    try:
        ix = reading.chunk_index(url)
    except Exception as e:      # any refusal of the reader passes the run over
        return None, f"the reader refused the header: {type(e).__name__}: {e}"
    return int(math.ceil(ix["shape"][-1] / ix["chunk_shape"][-1])), None


def draw(runs, seed=SEED, blocks=blocks_of, say=print):
    order = [int(i) for i in np.random.default_rng(seed).permutation(len(runs))]
    chosen, passed = [], []
    for i in order:
        r = runs[i]
        why = None
        if chosen and r["star"] == chosen[0]["star"]:
            why = "the first's star"
        elif chosen and abs(r["mjd"] - chosen[0]["mjd"]) <= MIN_DAYS:
            why = f"within {MIN_DAYS:g} days of the first"
        else:
            n, why = blocks(r["looks"][0])
            if why is None and n < MIN_BLOCKS:
                why = f"{n} blocks, fewer than {MIN_BLOCKS}"
        if why:
            passed.append({"index": i, "star": r["star"], "why": why})
            say(f"  passed over {i} {r['star']}: {why}", flush=True)
            continue
        chosen.append(dict(r, index=i, blocks=n))
        say(f"  chosen {i} {r['star']} MJD {r['mjd']:.3f}, {n} blocks", flush=True)
        if len(chosen) == 2:
            break
    return chosen, passed


def main():
    cmd = sys.argv[1:2]
    dev = json.loads(DEVELOPMENT.read_text(encoding="utf-8"))
    runs = eligible(parkes_listing.runs(parkes_listing.saved().values()), dev["star"])
    sha = list_sha256(runs)
    if cmd == ["list"]:
        rec = {"rule": __doc__.split("\n\n")[1], "seed": SEED, "runs": len(runs), "list_sha256": sha,
               "development_star": dev["star"], "list": runs}
        yoke.write(OUT / "list.json", rec, indent=1, stamp=True)
        print(f"{len(runs)} runs, list SHA-256 {sha}, seed {SEED}")
    elif cmd == ["draw"]:
        kept = json.loads((OUT / "list.json").read_text(encoding="utf-8"))
        if sha != LIST_SHA256 or kept["list_sha256"] != sha or kept["seed"] != SEED:
            raise yoke.Refusal("INVALID_REQUEST", "the list or seed differs from the committed list.json")
        chosen, passed = draw(runs)
        if len(chosen) < 2:
            raise yoke.Refusal("INTERNAL_ERROR", "fewer than two runs qualify")
        yoke.write(OUT / "draw.json", {"seed": SEED, "list_sha256": sha, "chosen": chosen, "passed_over": passed},
                   indent=1, stamp=True)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
