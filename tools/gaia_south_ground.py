"""The southern stars Gaia saw held faint (or bright) over more than one visit: did ASAS-SN see them so too? (S9)

    python tools/gaia_south_ground.py         data/analysis/gaia_overlap/south/ground.json
    python tools/gaia_south_ground.py tess    south/tess_check.json: 6108480750996101248's 3.7122 days in TESS's light (run with SSY_SKY=south)

`gaia_north.py study` with SSY_SKY=south found 9 of the southern odd lights with an event held over visits (gaia-everyone.md). The test, fixed
before any of their ground measurements is read (22 December 2026):

- **The measurements:** ASAS-SN's good ones (`gaia_eclipse.measurements`), each camera, field and band on its own usual, put together by night
  (the median of a night's).
- **The window:** Gaia's event, its first to its last measurement, half a day either side.
- **Verdict.** **Seen** if 2 nights or more in the window are each past half the event's depth the same way; **not seen** if 5 nights or more are
  in the window and none is; **too few** otherwise. The nights past half the depth anywhere in ASAS-SN's years are listed too, for a period later.

`tess`, fixed after ASAS-SN's 119 fades of 6108480750996101248 were seen to fold at 3.7122 days and before TESS's light is read (22 December
2026): QLP's light (`gaia_triples.light`) fitted by `gaia_tess_times.fit` at 3.7122 days, started at its first dip (`gaia_pairs_periods.dips`) and
0.7 days long (a fifth of a turn). **Eclipses at that period** if the fit holds 3 eclipses or more and ends within 0.1% of 3.7122 days; **not at that
period** if TESS has light with dips and the fit fails; **not testable** with no light or no dips.
"""
import json

import numpy as np

from gaia_eclipse import measurements
from gaia_ground import OUT

HERE = OUT / "south"
EDGE, SEEN, NOT_SEEN = 0.5, 2, 5


def main():
    studied = json.loads((HERE / "studied.json").read_text(encoding="utf-8"))
    held = {s: v["event"] for s, v in studied.items() if v.get("event") and v["event"].get("held")}
    out = {}
    for s, e in held.items():
        try:
            t, off = measurements(int(s))
        except Exception as err:                # noqa: BLE001 (a star ASAS-SN will not give is said, not dropped)
            out[s] = {"verdict": f"not read: {err}"[:80]}
            print(s, out[s]["verdict"], flush=True)
            continue
        night = np.floor(t)
        days = np.unique(night)
        each = np.array([np.median(off[night == n]) for n in days])
        sign = 1 if e["way"] == "dimming" else -1
        past = sign * each > e["depth"] / 2
        inside = (days >= np.floor(e["first_mjd"] - EDGE)) & (days <= np.floor(e["last_mjd"] + EDGE))
        n_in, n_past = int(inside.sum()), int((inside & past).sum())
        verdict = "seen" if n_past >= SEEN else "not seen" if n_in >= NOT_SEEN else "too few"
        out[s] = {"way": e["way"], "depth": e["depth"], "window": [e["first_mjd"], e["last_mjd"]], "nights": len(days), "nights in it": n_in,
                  "past half in it": n_past, "past half anywhere": [float(d) for d in days[past]], "verdict": verdict}
        print(s, verdict, n_in, n_past, int(past.sum()), flush=True)
    (HERE / "ground.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def tess():
    from gaia_pairs_periods import dips
    from gaia_tess_times import fit
    from gaia_triples import light
    star, period = "6108480750996101248", 3.7122
    x = next(r for r in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"] if r["source_id"] == star)
    sectors = light(x)
    found = dips(sectors) if sectors else []
    out = {"sectors": [s[0] for s in sectors], "dips": len(found)}
    if not found:
        out["verdict"] = "not testable"
    else:
        got = fit([(t, 10 ** (-0.4 * m)) for _, t, m in sectors], found[0], period, 0.7)
        ok = got is not None and len(got["eclipses"]) >= 3 and abs(got["period"] / period - 1) <= 0.001
        out.update({"verdict": "eclipses at that period" if ok else "not at that period"})
        if got is not None:
            out.update({"period": got["period"], "its error": float(np.sqrt(got["covariance"][1][1])), "eclipses": len(got["eclipses"]),
                        "length, days": got["length"], "depths": [round(e["depth"], 3) for e in got["eclipses"]]})
    (HERE / "tess_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    import sys
    tess() if sys.argv[1:2] == ["tess"] else main()
