"""Do the passes the multibeam test leaves come back at the same frequency on other days? Development of a rule, on scans already read.

    python tools/multibeam_recur.py      data/analysis/gaia_overlap/multibeam/recur.json

Every scan read so far was searched in the same three blocks (11, 22 and 33 of each half of the band), so the same frequencies were looked at on
every day. For each pass the test leaves (drifting, tied to nothing, in no beam in trouble; and those the two rules of 21 December still leave, from
`multibeam/again/`), this asks whether any hit, in any beam, of a scan on another day lies within DELTA of its frequency, for each DELTA. Its cost is
the same asked of frequencies drawn at random in the blocks: the share of real signals such a rule would throw away. The planted signals are among the
hits, at random frequencies, and are counted with them. Nothing here is a rule: one is chosen from this, written down, and measured on scans not read.
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "multibeam"
DELTAS = (10, 30, 100, 300, 1000, 3000, 10000, 30000)        # Hz
DRAWS = 20000


def scans():
    """[(mjd, half, block number, (low, high) MHz, hit frequencies in MHz, passes left)] of every scan read."""
    out = []
    for path in sorted((HERE / "multibeam-validation").glob("*.json")) + sorted((HERE / "lines").glob("*.json")):
        x = json.loads(path.read_text(encoding="utf-8"))
        if "mjd" not in x:
            x["mjd"] = int(x["scan"].split("_")[0])
        for b in x["blocks"]:
            if not b.get("every_hit"):
                continue
            hits = np.array(sorted(h[0] for h in b["every_hit"]))
            left = [p for p in b.get("passing", []) if p.get("drifts") and not p.get("family") and p["beam"] not in x.get("troubled_beams", [])]
            out.append((x["mjd"], x["mhz"], b["block"], tuple(b["mhz"]), hits, left, path.parent.name))
    return out


def near(f, hits, delta):
    i = np.searchsorted(hits, f)
    return any(abs(hits[j] - f) * 1e6 <= delta for j in (i - 1, i) if 0 <= j < len(hits))


def main():
    every = scans()
    again = {}
    for path in sorted((HERE / "again").glob("*.json")):
        x = json.loads(path.read_text(encoding="utf-8"))
        again[(x["mjd"], x["mhz"], x["block"]["block"])] = [p for p in x["block"]["passing"] if p["drifts"] and not p["family"] and p["in_other_beams_added"] is False]
    rng = np.random.default_rng(20261222)
    result = {"scans": len({(s[0], s[1], s[6]) for s in every}), "blocks": len(every), "by delta": []}
    for delta in DELTAS:
        found = {"old rules": [0, 0], "both rules of 21 December": [0, 0]}
        chance = []
        for k, (mjd, half, number, span, hits, left, _) in enumerate(every):
            others = [s[4] for s in every if s[1] == half and s[2] == number and s[0] != mjd]
            if not others:
                continue
            pool = np.sort(np.concatenate(others))
            for p in left:
                found["old rules"][0] += 1
                found["old rules"][1] += near(p["frequency_mhz"], pool, delta)
            for p in again.get((mjd, half, number), []):
                found["both rules of 21 December"][0] += 1
                found["both rules of 21 December"][1] += near(p["frequency_mhz"], pool, delta)
            draws = rng.uniform(*span, DRAWS // len(every) + 1)
            chance += [near(f, pool, delta) for f in draws]
        result["by delta"].append({"Hz": delta, **{f"{k}: passes, back on another day": v for k, v in found.items()},
                                   "random frequencies with a hit on another day": round(float(np.mean(chance)), 4)})
        print(json.dumps(result["by delta"][-1]), flush=True)
    (HERE / "recur.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
