"""tools/quick_search.py against searching.py on real, crowded recordings: every hit, and the flattened spectra.

    python tests/integration_quick_search.py        reads about 200 MB of the archive; by hand, in docs/environments/quick-windows.txt

A block with over 2,000 hits a beam (Parkes, 14 May 2018, in a satellite band), in three of the 13 beams.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import quick_search  # noqa: E402
import reading  # noqa: E402
import searching  # noqa: E402

TARGET, BLOCK, CHANNELS, BEAMS = "G313.48-5.86", 22, 1048576, (1, 6, 12)


def main():
    scan = next(x for x in json.loads((ROOT / "docs" / "multibeam-validation.json").read_text(encoding="utf-8"))["scans"] if x["target"] == TARGET)
    first, own, same = BLOCK * CHANNELS, searching.Plane, True
    for beam in BEAMS:
        url = scan["files"][str(beam)]["url"]
        a = reading.chunk_index(url)["attrs"]
        spectra = reading.read_many({url: (first, first + CHANNELS)})[0][url]
        out = []
        for plane in (quick_search.Plane, own):
            searching.Plane, details = plane, {}
            hits = searching.search(spectra.copy(), a["foff"], a["tsamp"], a["fch1"] + first * a["foff"], sk=False, details=details)
            out.append((hits, {**details, "flat": details["flat"].tobytes()}))
        alike = out[0] == out[1]
        same &= alike
        print(f"beam {beam}: {len(out[1][0])} hits, {out[1][1]['unpicked']} line starts over the limit; {'identical' if alike else 'DIFFERENT'}", flush=True)
    sys.exit(0 if same else 1)


if __name__ == "__main__":
    main()
