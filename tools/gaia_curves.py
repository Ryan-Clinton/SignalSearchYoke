"""Was a star dim when it was recorded? The light curves of the census' most
promising stars (tools/gaia_census.py), read in part from ESA's bulk files, and
what Gaia saw on either side of each radio recording.

    python tools/gaia_curves.py         needs pyarrow and fsspec[http] besides requirements.txt

Taken: every star recorded between its first and last marked measurement, every
star of the dip catalogue's two best classes in a beam, and every star in a beam
that two lists name. Beside each recording, the Gaia measurement just before and the one just after
say something only within NEAR days: `dim` when fainter than the star's median
by DEEP times its usual scatter, `normal` when not. Farther off, that side is
unknown. A recording is `bracketed` when both are dim.
It may still have recovered between: an eclipsing pair is caught dim twice by two
eclipses, so a star whose period in the dip catalogue is shorter than the gap
between the two measurements is `bracketed by eclipses`. Gaia's days 1953
to 1959, when many stars read too faint, are left out, and so are measurements
of poor quality (sound), before anything is judged.
"""
import collections
import io
import json
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests

from gaia_overlap import GAIA_MJD, fetch

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
BULK = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/"
BAD_DAYS = (1953.0, 1959.0)
NEAR = 30.0
DEEP = 5.0
FLOOR = 0.002                   # mag: the least scatter assumed, so a very quiet star's noise is not an event
MIN_CCDS, LOOSE = 5, 5.0
VERDICTS = ("bracketed", "bracketed by eclipses", "changed between", "dim, other side unknown", "normal on both sides",
            "normal, other side unknown", "unknown")
BEST = ("TIER_A_COMPLETE", "TIER_A_PARTIAL")


def get(url, part=None):
    for k in range(4):
        try:
            reply = requests.get(url, headers={"Range": f"bytes={part}"} if part else {}, timeout=90)
            reply.raise_for_status()
            return reply.content
        except requests.RequestException:
            if k == 3:
                raise
            time.sleep(3 * 2 ** k)


def address(source_id):
    """The star's HEALPix address, as the bulk files' folders are named: a face, then one digit a level."""
    face, rest = divmod(source_id >> 35, 4 ** 12)
    digits = ""
    for _ in range(12):
        digits, rest = str(rest % 4) + digits, rest // 4
    return format(face, "X") + digits


def bulk_folders(base=BULK):
    """The bulk files of each region (of the epoch photometry, or of another of DR4's bulk tables at `base`)."""
    folders = collections.defaultdict(list)
    for line in get(base + "_data_file_sizes.txt").decode().splitlines():
        path = line.split("\t")[0].removeprefix("./")
        if "region=" in path:
            folders[path.split("region=")[1].split("/")[0]].append(path)
    return folders


def blocks(source_id, folders, columns, base=BULK):
    """The blocks of the bulk files that hold a star, its neighbours in them too."""
    import fsspec                       # here, so that judge needs only requirements.txt
    import pyarrow.parquet as pq
    region = max((r for r in folders if address(source_id).startswith(r)), key=len)
    for path in sorted(folders[region]):
        tail = get(base + path, "-8")
        size = struct.unpack("<i", tail[:4])[0]
        meta = pq.read_metadata(io.BytesIO(b"PAR1" + get(base + path, f"-{size + 8}")[:size] + tail))
        column = meta.schema.to_arrow_schema().get_field_index("source_id")
        spans = [meta.row_group(g).column(column).statistics for g in range(meta.num_row_groups)]
        if min(s.min for s in spans) > source_id:
            break
        for g, s in enumerate(spans):
            if s.min <= source_id <= s.max:
                with fsspec.open(base + path, block_size=2 ** 22).open() as f:
                    yield pq.ParquetFile(f).read_row_group(g, columns=["source_id", *columns])


def sound(mag, ccds, over_error):
    """Which measurements to trust: MIN_CCDS detectors or more, and an error not LOOSE times the star's usual one, unless
    the departure is that many errors itself (a star fading by magnitudes is measured less well for being faint)."""
    error = 1.0857 / over_error
    clear = np.abs(mag - np.median(mag)) >= LOOSE * error
    return (ccds >= MIN_CCDS) & ((error <= LOOSE * np.nanmedian(error)) | clear)


def curve(source_id, folders):
    """[[day, G, detectors, flux over its error], ...] for one star, by time."""
    import pyarrow.compute as pc
    names, rows = ["g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error"], []
    for table in blocks(source_id, folders, names):
        table = table.filter(pc.equal(table["source_id"], source_id))
        rows += [list(r) for r in zip(*(table[c].to_pylist() for c in names)) if None not in r and np.isfinite(r).all()]
    return sorted(rows)


def judge(rows, mjds, period=None):
    """The star's scatter, and for each recording inside its light curve how faint it was on either side."""
    rows = np.array([r for r in rows if not BAD_DAYS[0] <= r[0] <= BAD_DAYS[1]])
    if len(rows) and rows.shape[1] > 2:
        rows = rows[sound(*rows[:, 1:4].T)]
    if len(rows) < 10:
        return None
    t, dim = rows[:, 0] + GAIA_MJD, rows[:, 1] - np.median(rows[:, 1])
    scatter = max(FLOOR, 1.4826 * float(np.median(np.abs(dim))))
    seen = []
    for at in mjds:
        k = int(np.searchsorted(t, at))
        if not 0 < k < len(t):
            continue
        sides = {None if gap > NEAR else bool(d >= DEEP * scatter) for gap, d in ((at - t[k - 1], dim[k - 1]), (t[k] - at, dim[k]))}
        if sides == {True}:
            verdict = "bracketed by eclipses" if period and period < t[k] - t[k - 1] else "bracketed"
        else:
            verdict = {frozenset({True, False}): "changed between", frozenset({True, None}): "dim, other side unknown",
                       frozenset({False}): "normal on both sides", frozenset({False, None}): "normal, other side unknown",
                       frozenset({None}): "unknown"}[frozenset(sides)]
        seen.append({"mjd": at, "days_before": round(at - t[k - 1], 2), "dim_before": round(float(dim[k - 1]), 4),
                     "days_after": round(t[k] - at, 2), "dim_after": round(float(dim[k]), 4),
                     "verdict": verdict})
    return {"measurements": len(rows), "median_g": round(float(np.median(rows[:, 1])), 4), "scatter": round(scatter, 5),
            "deepest": round(float(dim.max()), 4), "dim_measurements": int((dim >= DEEP * scatter).sum()), "recordings": seen}


def main():
    census = json.loads((OUT / "census.json").read_text(encoding="utf-8"))
    lists = collections.defaultdict(list)
    for s in census["stars"]:
        lists[s["source_id"]].append("run list")
    for name, o in census["other_lists"].items():
        for s in o["in_a_beam"]:
            lists[s["source_id"]].append(name)
    by_id = {s["source_id"]: s for s in census["stars"]}
    periods = {r["source_id"]: float(r["period_d"]) for r in fetch("01_candidates_v1.csv") if r["period_d"]}
    wanted = sorted((i for i, s in by_id.items() if s["recordings_between_marks"] or s["class"] in BEST or len(lists[i]) > 1), key=int)
    folders = bulk_folders()

    def one(i):
        path = OUT / "curves" / f"{i}-quality.json"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(curve(int(i), folders)), encoding="utf-8")
        return json.loads(path.read_text(encoding="utf-8"))

    out = []
    with ThreadPoolExecutor(12) as pool:
        for n, (i, rows) in enumerate(zip(wanted, pool.map(one, wanted)), 1):
            out.append({**by_id[i], "lists": lists[i], "period_d": periods.get(i),
                        "curve": judge(rows, by_id[i]["mjds"], periods.get(i))})
            if n % 25 == 0 or n == len(wanted):
                print(f"{n} of {len(wanted)} light curves", flush=True)
    (OUT / "curves.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    verdicts = collections.Counter()
    for s in out:
        kinds = {r["verdict"] for r in s["curve"]["recordings"]} if s["curve"] else {"too few measurements"}
        verdicts[next((v for v in (*VERDICTS, "too few measurements") if v in kinds), "no recording inside")] += 1
    print("stars by their best recording:", dict(verdicts))


if __name__ == "__main__":
    main()
