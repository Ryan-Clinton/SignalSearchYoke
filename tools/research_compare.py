"""The small comparison (common's MIGRATING.md step 3): the old engine's stored stages (data/explore) against common's
engine's (data/explore_common_small, or the folder given), block by block, for every seed and class both have.

For each block: the detector's scores on the plain looks and on each control arrangement; the pipeline's
candidates on each control at each old cut, against the baseline's control scores cut there; and for each
strength, each planted signal's detector score, and whether the pipeline found it at each cut against the
baseline's score. Prints every difference, then a count of what agreed.

    python tools/research_compare.py [NEW_OUT]
"""
import glob
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "data" / "explore" / "hypotheses"
CUTS = ("10.0", "9.0", "8.0", "7.0", "6.0")


def close(a, b):
    if a is None or b is None:
        return a is b
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def same_list(a, b):
    return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))


def compare(new_out):
    counts, diffs = {}, []

    def tally(what, ok, detail):
        counts.setdefault(what, [0, 0])[0 if ok else 1] += 1
        if not ok:
            diffs.append(f"{what}: {detail}")

    for hdir in sorted(Path(new_out, "hypotheses").iterdir()):
        hid = hdir.name
        for cdir in sorted((hdir / "stages").iterdir()):
            cls = cdir.name
            old_path = OLD / hid / "stages" / f"{cls}.json"
            if not old_path.exists():
                continue
            old = {f"{b['target']}-{b['block']:03d}": b for b in json.loads(old_path.read_text(encoding="utf-8"))["result"]}
            for f in sorted(glob.glob(str(cdir / "*.json"))):
                n = json.loads(Path(f).read_text(encoding="utf-8"))["result"]
                name = Path(n["block"]).name
                o = old.get(name)
                where = f"{hid} {cls} {name}"
                if o is None:
                    tally("block in both", False, f"{where} not in the old stage")
                    continue
                tally("detector on controls", same_list(o["controls"], n["controls"]), f"{where} {o['controls']} vs {n['controls']}")
                tally("detector's control scores", all(same_list(a, b) for a, b in zip(o["control_scores"], n["control_scores"]))
                      and len(o["control_scores"]) == len(n["control_scores"]), where)
                tally("detector on plain looks", same_list([x["score"] for x in o["plain"]], [x["score"] for x in n["plain"]]),
                      f"{where} {len(o['plain'])} vs {len(n['plain'])} places")
                # the pipeline on each control at each cut: candidates there, against baseline scores >= the cut
                for i, (pc, bs) in enumerate(zip(o["pipeline_controls"], n["baseline_control_scores"])):
                    for c in CUTS:
                        got = sum(1 for s in bs if s >= float(c))
                        tally("pipeline candidates on a control at a cut", pc[c] == got,
                              f"{where} control {i} cut {c}: old {pc[c]}, new {got}")
                for c in CUTS:
                    got = sum(1 for s in n["baseline_plain"] if s >= float(c))
                    tally("pipeline candidates on the plain looks at a cut", o["pipeline_plain"][c] == got,
                          f"{where} cut {c}: old {o['pipeline_plain'][c]}, new {got}")
                for i, (key, nt) in enumerate(sorted(n["trials_by"].items(), key=lambda kv: int(kv[0].split(":")[0]))):
                    ot = o["trials"][i]
                    strength = key.split(":")[1]
                    w = f"{where} strength {strength}"
                    tally("looks changed by the planting", ot["changed"] == nt["changed"], f"{w} {ot['changed']} vs {nt['changed']}")
                    tally("signals planted", ot["signals"] == len(nt["items"]), f"{w} {ot['signals']} vs {len(nt['items'])}")
                    for j, it in enumerate(nt["items"]):
                        if j >= len(ot["detector_best"]):
                            break
                        tally("detector on a planted signal", close(ot["detector_best"][j], it["detector"]),
                              f"{w} signal {j}: old {ot['detector_best'][j]}, new {it['detector']}")
                        for c in CUTS:       # found: a candidate there, and none there on the plain looks (as both engines count it)
                            plain = it.get("baseline_plain")
                            mine = (it["baseline"] is not None and it["baseline"] >= float(c)
                                    and not (plain is not None and plain >= float(c)))
                            tally("pipeline finds a planted signal at a cut", bool(ot["conventional_at"][c][j]) == mine,
                                  f"{w} signal {j} cut {c}: old {ot['conventional_at'][c][j]}, new baseline {it['baseline']}")
    return counts, diffs


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "explore_common_small")
    counts, diffs = compare(out)
    for d in diffs[:80]:
        print("DIFF", d)
    if len(diffs) > 80:
        print(f"... {len(diffs) - 80} more")
    for what, (ok, bad) in counts.items():
        print(f"{what}: {ok} same, {bad} different")
