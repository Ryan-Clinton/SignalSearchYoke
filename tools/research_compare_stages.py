"""The small comparison's stage level: the old engine's own rules (explore.threshold, pipeline_cut, shares, gap)
applied to its stored blocks for exactly the blocks common's engine ran, beside common's stage record.

    python tools/research_compare_stages.py [NEW_OUT]
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import explore  # noqa: E402


def main():
    new_out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "explore_common_small")
    for r in (json.loads(l) for l in (new_out / "register.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()):
        hid = r["id"]
        for cls, ns in r["stages"].items():
            old_path = ROOT / "data" / "explore" / "hypotheses" / hid / "stages" / f"{cls}.json"
            if not old_path.exists() or "blocks" not in ns:
                continue
            names = [Path(b).name for b in ns["blocks"]]
            done = [b for b in json.loads(old_path.read_text(encoding="utf-8"))["result"]
                    if f"{b['target']}-{b['block']:03d}" in names]
            controls = [x for b in done for x in b["controls"]]
            t = explore.threshold(controls, len(done))
            cut, matched_ = explore.pipeline_cut(done)
            sh = explore.shares(done, t, cut)
            print(f"== {hid} {cls} ({len(done)} blocks)")
            print(f"  threshold: old rule {t:.6g}, common {ns['threshold']:.6g}")
            print(f"  pipeline cut: old rule {cut} (matched {matched_}); common baseline_cut {ns.get('baseline_cut')}")
            print(f"  gap: old rule {explore.gap(sh)}; common {ns['gap']}")
            for s, (c, d, n) in sh.items():
                nb = ns["by_strength"][str(s)]
                flag = "" if math.isclose(c, nb["baseline"], abs_tol=1e-3) and math.isclose(d, nb["detector"], abs_tol=1e-3) else "   <- differs"
                print(f"    strength {s}: old rule pipeline {c:.3f} detector {d:.3f} | common baseline {nb['baseline']:.3f} "
                      f"detector {nb['detector']:.3f}{flag}")


if __name__ == "__main__":
    main()
