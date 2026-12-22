"""The southern stars Gaia saw held faint (or bright) over more than one visit: did ASAS-SN see them so too? (S9)

    python tools/gaia_south_ground.py      data/analysis/gaia_overlap/south/ground.json

`gaia_north.py study` with SSY_SKY=south found 9 of the southern odd lights with an event held over visits (gaia-everyone.md). The test, fixed
before any of their ground measurements is read (22 December 2026):

- **The measurements:** ASAS-SN's good ones (`gaia_eclipse.measurements`), each camera, field and band on its own usual, put together by night
  (the median of a night's).
- **The window:** Gaia's event, its first to its last measurement, half a day either side.
- **Verdict.** **Seen** if 2 nights or more in the window are each past half the event's depth the same way; **not seen** if 5 nights or more are
  in the window and none is; **too few** otherwise. The nights past half the depth anywhere in ASAS-SN's years are listed too, for a period later.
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


if __name__ == "__main__":
    main()
