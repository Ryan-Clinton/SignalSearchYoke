"""R4 domain, step 1: how long a block takes to read where the engine's workers would read it
(docs/research/r4-domain-plan.md, "Where"). Run in WSL. For each usable block in data/multibeam_blocks it times
loading the 13 beams from the project folder (through /mnt/c), then copies the first block to WSL's own disk, times the
same load there, and removes the copy. Writes data/multibeam_blocks/readtime.json.

Windows may still hold a freshly fetched block in its cache, which flatters the /mnt/c reads; so each block is read
twice, and the first read of each is reported apart.

    python tools/r4_readtime.py [--copy-to ~/ssy-r4-readtest]
"""
import argparse
import json
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
BLOCKS = ROOT / "data" / "multibeam_blocks"


def load(where):
    t0 = time.time()
    total = 0
    for f in sorted(where.glob("beam*.npy")):
        total += np.load(f).nbytes
    return round(time.time() - t0, 2), total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--copy-to", type=Path, default=Path.home() / "ssy-r4-readtest")
    ap.add_argument("--wsl-only", action="store_true", help="time only the copy on WSL's own disk")
    args = ap.parse_args()
    listing = json.loads((BLOCKS / "blocks.json").read_text(encoding="utf-8"))
    usable = [BLOCKS / r["class"] / r["name"] for r in listing if r["usable"]]
    out = {"blocks": []}
    for where in [] if args.wsl_only else usable:
        first, size = load(where)
        again, _ = load(where)
        out["blocks"].append({"block": where.name, "bytes": size, "mnt_c_first_s": first, "mnt_c_again_s": again})
        print(where.name, size, first, again, flush=True)
    if usable:
        copy = args.copy_to / usable[0].name
        t0 = time.time()
        shutil.copytree(usable[0], copy, dirs_exist_ok=True)
        out["copy_s"] = round(time.time() - t0, 1)
        try:
            first, _ = load(copy)
            again, _ = load(copy)
            out["wsl_disk"] = {"block": copy.name, "first_s": first, "again_s": again}
            print("WSL disk", first, again, flush=True)
        finally:
            shutil.rmtree(args.copy_to)
    if args.wsl_only and (BLOCKS / "readtime.json").exists():
        out = {**json.loads((BLOCKS / "readtime.json").read_text(encoding="utf-8")), **out, "blocks": None}
    (BLOCKS / "readtime.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
