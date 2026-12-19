"""A closer look at the drifting passes of a validation that nothing explained
(docs/multibeam.md): what each looks like in all 13 beams.

    python tools/multibeam_look.py docs/multibeam-validation.json --part 1/3

Reads again each block that had one, and keeps beside the results, for every such
pass, the spectra around it in each beam (`cuts`, flattened as the search has them)
and for every beam how its noise behaves. It decides nothing.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from multibeam import BEAMS, CHANNELS, OUT, reading, searching

AROUND = 400                    # channels kept on each side


def unexplained(result, block):
    return [p for p in block.get("passing", []) if p["drifts"] and not p["family"] and p["beam"] not in result["troubled_beams"]]


def look(files, number, passes):
    """{array name: values} for one block."""
    index = reading.chunk_index(files[1])
    data, _ = reading.read_many({u: (number * CHANNELS, (number + 1) * CHANNELS) for u in files.values()})
    n_t = min(x.shape[0] for x in data.values())
    foff, tsamp = index["attrs"]["foff"], index["attrs"]["tsamp"]
    fch1 = index["attrs"]["fch1"] + number * CHANNELS * foff

    def one(beam):
        details = {}
        hits = searching.search(data[files[beam]][:n_t], foff, tsamp, fch1, sk=False, details=details)
        return hits, details["flat"]
    with ThreadPoolExecutor(3) as pool:
        got = dict(zip(BEAMS, pool.map(one, BEAMS)))
    cuts = np.full((len(passes), 13, n_t, 2 * AROUND + 1), np.nan, np.float32)
    for k, p in enumerate(passes):
        middle = round((p["frequency_mhz"] - fch1) / foff)
        a, z = max(0, middle - AROUND), min(CHANNELS, middle + AROUND + 1)
        for b in BEAMS:
            cuts[k, b - 1, :, a - middle + AROUND:z - middle + AROUND] = got[b][1][:, a:z]
    noise = np.zeros((13, 3))
    for b in BEAMS:
        flat = got[b][1]
        spread = 1.4826 * np.median(np.abs(flat - np.median(flat)))
        z = (flat - np.median(flat)) / spread
        noise[b - 1] = spread, (z > 8).mean(), (z > 12).mean()
    hits = [(b, h["frequency_mhz"], h["drift_hz_s"], h["snr"]) for b in BEAMS for h in got[b][0]]
    return {"cuts": cuts, "noise": noise, "hits": np.array(hits), "header": np.array([fch1, foff, tsamp])}


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("sample", type=Path)
    ask.add_argument("--part", default="1/1")
    args = ask.parse_args()
    part, parts = map(int, args.part.split("/"))
    import quick_search
    quick_search.switch_on()
    results = OUT / "multibeam" / args.sample.stem
    jobs = []
    for x in json.loads(args.sample.read_text(encoding="utf-8"))["scans"]:
        name = f"{x['target']}-{x['scan']}-{x['mhz']}"
        result = json.loads((results / f"{name}.json").read_text(encoding="utf-8"))
        jobs += [(x, name, b["block"], unexplained(result, b)) for b in result["blocks"] if unexplained(result, b)]
    for n, (x, name, number, passes) in enumerate(jobs):
        kept = results / "look" / f"{name}-{number}.npz"
        if n % parts != part - 1 or kept.exists():
            continue
        got = look({int(b): f["url"] for b, f in x["files"].items()}, number, passes)
        kept.parent.mkdir(parents=True, exist_ok=True)
        with open(kept.with_suffix(".part"), "wb") as f:
            np.savez_compressed(f, passes=json.dumps(passes), **got)
        kept.with_suffix(".part").replace(kept)
        print(f"{n + 1} of {len(jobs)}: {name} block {number}, {len(passes)} passes", flush=True)


if __name__ == "__main__":
    sys.exit(main())
