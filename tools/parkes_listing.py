"""What the archive lists of Parkes, from step 12's own saved replies (docs/next-work.md): metadata and, with
--headers, three files' headers. No spectra are read.

    python tools/parkes_listing.py [--headers]
    python tools/parkes_listing.py develop      the development cadence (docs/next-work.md, section 3, step 1)

Step 12's rule named its product by file name (`.0000.h5` or `.0000.fil`). Breakthrough Listen's Parkes files of 2016
to 2018 are named `Parkes_MJD_SECONDS_STAR_S_fine.h5` (the source) and `..._R_fine.h5` (its reference), so the rule
never saw them. This counts, in the replies step 12 saved, the runs of six S, R, S, R, S, R of one star within
seti.CADENCE_DAYS, at one centre frequency (to 1 kHz) and size (to 1%): as step 12's rule would, but for the name.
Runs share no file, taken in time order. Writes data/analysis/parkes_listing.json.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import reading  # noqa: E402
import seti  # noqa: E402
import yoke  # noqa: E402

REPLIES = yoke.DATA / "step12" / "selection"
NAME = re.compile(r"_fine\.h5$")


def saved(folder=REPLIES):
    """Every Parkes file of the named product in the saved replies, by URL."""
    out = {}
    for p in sorted(folder.glob("query-*.txt")):
        try:
            rows = json.loads(p.read_text(encoding="utf-8")).get("data") or []
        except ValueError:
            continue
        for r in rows:
            if r.get("telescope") == "Parkes" and NAME.search(str(r.get("url", ""))):
                out[r["url"]] = r
    return out


def runs(files):
    """Whole runs of six, sharing no file, in time order within each star."""
    stars = defaultdict(list)
    for r in files:
        m = re.fullmatch(r"(.+)_([SR])", r["target"])
        if m:
            stars[m.group(1)].append((r["mjd"], m.group(2), r))
    out = []
    for star, looks in sorted(stars.items()):
        looks.sort(key=lambda x: (x[0], x[2]["url"]))
        i = 0
        while i + 6 <= len(looks):
            six = looks[i:i + 6]
            rows = [x[2] for x in six]
            freqs, sizes = [r["center_freq"] for r in rows], [r["size"] for r in rows]
            if ("".join(x[1] for x in six) == "SRSRSR" and six[-1][0] - six[0][0] <= seti.CADENCE_DAYS
                    and max(freqs) - min(freqs) <= 1e-3 and max(sizes) - min(sizes) <= 0.01 * max(sizes)):
                out.append((star, rows))
                i += 6
            else:
                i += 1
    return out


def headers(found):
    """One file's header a server: the earliest whole run's first look there."""
    first = {}
    for _, rows in sorted(found, key=lambda x: x[1][0]["mjd"]):
        first.setdefault(rows[0]["url"].split("/")[2], rows[0]["url"])
    out = []
    for url in sorted(first.values()):
        ix = reading.chunk_index(url)
        a = ix["attrs"]
        out.append({"url": url, "shape": list(ix["shape"]), "chunk": list(ix["chunk_shape"]),
                    **{k: float(a[k]) for k in ("fch1", "foff", "tsamp", "tstart")},
                    "telescope_id": int(a["telescope_id"]), "source_name": str(a["source_name"])})
    return out


def development(found):
    """The development cadence, set aside for good: the earliest whole run by MJD (its first look's), ties by URL."""
    star, rows = min(found, key=lambda x: (x[1][0]["mjd"], x[1][0]["url"]))
    return {"rule": "the earliest whole run in the listing by MJD (docs/next-work.md, section 3, step 1)",
            "star": star, "mjd": [rows[0]["mjd"], rows[-1]["mjd"]], "centre_mhz": rows[0]["center_freq"],
            "size": rows[0]["size"], "looks": [{"url": r["url"], "target": r["target"], "mjd": r["mjd"],
                                                "size": r["size"]} for r in rows]}


def main():
    files = saved()
    if sys.argv[1:2] == ["develop"]:
        rec = development(runs(files.values()))
        yoke.write(yoke.DATA / "analysis" / "parkes_development.json", rec, indent=1, stamp=True)
        print(json.dumps(rec, indent=1))
        return
    found = runs(files.values())
    rec = {"files": len(files), "stars": len({re.sub(r"_[SR]$", "", r["target"]) for r in files.values()}),
           "whole_runs": len(found), "stars_with_one": len({s for s, _ in found}),
           "mjd": [min(r["mjd"] for r in files.values()), max(r["mjd"] for r in files.values())],
           "run_centre_mhz": dict(Counter(str(round(rows[0]["center_freq"])) for _, rows in found).most_common()),
           "servers": dict(Counter(r["url"].split("/")[2] for r in files.values()))}
    if "--headers" in sys.argv:
        rec["headers"] = headers(found)
    yoke.write(yoke.DATA / "analysis" / "parkes_listing.json", rec, indent=1, stamp=True)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
