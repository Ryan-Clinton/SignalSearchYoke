"""R4 as a research-engine domain, step 1: development blocks fetched once to disk (docs/research/r4-domain-plan.md).

A block is one scan's 3.5 MHz block (multibeam.CHANNELS fine channels) in all 13 beams, saved as beamNN.npy (float32,
time x channel) with block.json (day, target, scan, half of the band, the files' addresses, sizes and server tags,
start, channels, spectra, each beam's recording machine). Only development days are drawn from: the 13 rule days and
the 17 measurement days not held out. The held-out days are fixed in the plan and refused here. No field a ranked
star is in is drawn, as in multibeam.draw.

Each block is searched once as recorded, beam by beam, to say whether it is usable (rule 1 of docs/multibeam.md: all
13 beams there, together, live, and none at the search's 2,000-hit limit). A block that is not usable is kept in the
list with its reason and its arrays are not kept. Times of fetch, save and search are recorded for the plan's step 1.

    python tools/r4_fetch.py --per-class 3                 three blocks a half of the band
    python tools/r4_fetch.py --per-class 40 --out D:/x     more, elsewhere
    python tools/r4_fetch.py --per-class 40 --only lower   more of one half (each class's draw keeps its first scans)
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multibeam  # noqa: E402
import reading  # noqa: E402
import searching  # noqa: E402
from r4_split import HELD_OUT_DAYS  # noqa: E402,F401  (never fetched here)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "multibeam_blocks"
CLASSES = {"upper": 1440, "lower": 1280}


def seed_of(text):
    return int(hashlib.sha256(text.encode()).hexdigest(), 16) % 2**63


def development_scans(mhz):
    """{(target, scan): (day, {beam: url})} of whole 13-beam scans on development days."""
    return {k: v for k, v in multibeam.whole_scans(mhz).items() if v[0] not in HELD_OUT_DAYS and len(v[1]) == 13}


def plan(cls, many):
    """[(target, scan, day, block, {beam: {url, bytes, etag}})]: `many` scans of the class, each on a different day in a
    random order fixed by the class's name, the first of each day's scans whose beams recorded together, and a block
    drawn from all of its band. When every day has given one and `many` asks for more, the days give a second scan in
    the same order, the next in each day's order whose beams recorded together (docs/research/r4-domain-plan.md:
    development may fetch any unread scan of a development day). The first round is the same whatever `many` is."""
    scans = development_scans(CLASSES[cls])
    days = multibeam.draw(scans, 10_000, seed_of(f"r4-dev-{cls}"))
    rng = np.random.default_rng(seed_of(f"r4-dev-blocks-{cls}"))
    days = [days[i] for i in rng.permutation(len(days))]     # draw() gives every day in date order
    out, used = [], {}
    for round_ in (1, 2):
        for at, choices in enumerate(days):
            if round_ == 2:
                if at not in used:
                    continue
                choices = choices[choices.index(used[at]) + 1:]
            got = multibeam.first_together([(*k, *scans[k]) for k in choices])
            if got:
                target, scan, day, blocks, files = got
                used[at] = (target, scan)
                out.append((target, scan, day, int(rng.integers(0, blocks)), files))
                print(f"  {cls}: {len(out)} of {many} scans drawn (headers read, round {round_})", flush=True)
            if len(out) == many:
                return out
    return out


def machine(url):
    """The recording machine in a file's address (blcNN)."""
    return next((p for p in url.split("/") if p.startswith("blc")), None)


def fetch(cls, target, scan, day, number, files, out):
    """Saves one block; returns its record."""
    name = f"{target}-{scan}-{number:03d}"
    where = out / cls / name
    rec = {"class": cls, "name": name, "target": target, "scan": scan, "mjd": day, "block": number,
           "mhz_half": CLASSES[cls], "files": files, "machines": {b: machine(f["url"]) for b, f in files.items()}}
    urls = {int(b): f["url"] for b, f in files.items()}
    index = {b: reading.chunk_index(u) for b, u in urls.items()}
    odd = multibeam.at_once(index)
    if odd:
        return {**rec, "usable": False, "why": {"not_together": odd}}
    changed = [b for b, f in files.items() if index[int(b)]["etag"] != f["etag"]]
    if changed:
        return {**rec, "usable": False, "why": {"files_changed": changed}}
    per = multibeam.CHANNELS
    t0 = time.time()
    data, moved = reading.read_many({u: (number * per, (number + 1) * per) for u in urls.values()})
    rec["fetch_s"], rec["bytes_moved"] = round(time.time() - t0, 1), int(sum(moved.values()))
    n_t = min(x.shape[0] for x in data.values())
    spectra = {b: np.ascontiguousarray(data[u][:n_t], dtype=np.float32) for b, u in urls.items()}
    dead = [b for b, x in spectra.items() if not np.isfinite(x).all() or np.median(np.abs(x - np.median(x))) == 0]
    if dead:
        return {**rec, "usable": False, "why": {"dead_beams": dead}}
    attrs = index[1]["attrs"]
    foff, tsamp = attrs["foff"], attrs["tsamp"]
    fch1 = attrs["fch1"] + number * per * foff
    rec.update({"spectra": n_t, "channels": per, "fch1_mhz": fch1, "foff_mhz": foff, "tsamp_s": tsamp,
                "tstart_mjd": attrs["tstart"]})
    t0 = time.time()
    counts, cut = {}, []
    for b in multibeam.BEAMS:
        details = {}
        got = searching.search(spectra[b], foff, tsamp, fch1, sk=False, details=details)
        counts[b] = sum(h["snr"] >= searching.SNR_MIN for h in got)
        if not details["complete"]:
            cut.append(b)
    rec["search_s"], rec["hits_snr10"] = round(time.time() - t0, 1), counts
    if cut:
        return {**rec, "usable": False, "why": {"beams_with_too_many_hits": cut}}
    where.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    shas = {}
    for b, x in spectra.items():
        path = where / f"beam{b:02d}.npy"
        np.save(path, x)
        shas[f"beam{b:02d}.npy"] = hashlib.sha256(path.read_bytes()).hexdigest()
    rec["save_s"], rec["sha256"], rec["usable"] = round(time.time() - t0, 1), shas, True
    (where / "block.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--per-class", type=int, default=3)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--only", choices=sorted(CLASSES), help="one half of the band (a class's draw is its own: more of one "
                    "half leaves the other's blocks as they are)")
    ap.add_argument("--quick", action="store_true", help="the same search, compiled (tools/quick_search.py)")
    args = ap.parse_args()
    if args.quick:
        import quick_search
        quick_search.switch_on()
    listing = args.out / "blocks.json"
    kept = json.loads(listing.read_text(encoding="utf-8")) if listing.exists() else []
    done = {(r["class"], r["name"]) for r in kept}
    for cls in ([args.only] if args.only else CLASSES):
        for target, scan, day, number, files in plan(cls, args.per_class):
            assert day not in HELD_OUT_DAYS
            if (cls, f"{target}-{scan}-{number:03d}") in done:
                continue
            rec = fetch(cls, target, scan, day, number, files, args.out)
            kept.append(rec)
            args.out.mkdir(parents=True, exist_ok=True)
            listing.write_text(json.dumps(kept, indent=1) + "\n", encoding="utf-8")
            print(cls, rec["name"], "usable" if rec["usable"] else f"not usable {rec['why']}",
                  {k: rec.get(k) for k in ("fetch_s", "search_s", "save_s", "spectra")}, flush=True)


if __name__ == "__main__":
    main()
