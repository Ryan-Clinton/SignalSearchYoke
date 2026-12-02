"""BLISS with flag_counters.patch, on flag_counts.py's synthetic lines
(docs/method-bliss.md). Run in BLISS's environment, BLISS_PYTHON_DIR the
patched build's module:

    python tools/bliss/flag_patch_check.py OUT.json

On the GPU and on the CPU: each hit's count must be the whole count held at
255, and the filter must keep exactly the hits the whole count keeps.
"""
import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flag_counts  # noqa: E402

bliss_curves, bliss = flag_counts.bliss_curves, flag_counts.bliss


def main():
    res = {}
    with open(os.devnull, "w") as null, contextlib.redirect_stdout(null), tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "s.h5"
        cases = flag_counts.synthetic_slice(path)
        for device in (bliss_curves.DEVICE, "cpu"):
            sc = bliss.scan(str(path), bliss_curves.PER_COARSE)
            sc.set_device(device)
            hits = flag_counts.checked(path, sc, bliss.flaggers.flag_sigmaclip(sc, 5, 3, 4), 10.0, gpu=False)
            lines = [h for h in hits if any(h["channel"] == c["channel"] for c in cases)]
            res[device] = {"hits": len(hits), "lines_found": len(lines), "lines": len(cases),
                           "lines_kept": sum(h["kept"] for h in lines),
                           "over_255": sum(h["flagged"] > 255 for h in hits),
                           "count_not_held_at_255": sum(h["counted"] != min(h["flagged"], 255) for h in hits),
                           "kept_otherwise_than_by_the_whole_count": sum(h["kept"] != h["kept_whole"] for h in hits)}
    res["provenance"] = bliss_curves.provenance()
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
