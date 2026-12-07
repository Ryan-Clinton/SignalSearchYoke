"""Step 12's compatibility gate on the Parkes development cadence's layout
(docs/next-work.md, section 3, step 1): the geometry from the first look's
header alone (no spectra), then step12_select.gate as step 12 ran it. The
layout differs from Green Bank's only in the sign of the channel width, so
the gate measures the upward band afresh against Green Bank's record.

    python tools/parkes_gate.py          data/analysis/parkes_gate.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import step12_select  # noqa: E402
import yoke  # noqa: E402

DEV = yoke.DATA / "analysis" / "parkes_development.json"
OUT = yoke.DATA / "analysis" / "parkes_gate.json"


def main():
    dev = json.loads(DEV.read_text(encoding="utf-8"))
    first = dev["looks"][0]["url"]
    geo, why = step12_select.header(first)
    if geo is None or why:
        raise yoke.Refusal("INVALID_REQUEST", f"the development cadence's header: {why}")
    mjds = [x["mjd"] for x in dev["looks"]]
    geo["look_s"] = round(min(b - a for a, b in zip(mjds, mjds[1:])) * 86400, 1)
    print(f"Parkes geometry: {geo}", flush=True)
    result = step12_select.gate(geo)
    out = {"cadence": {"star": dev["star"], "first_look": first}, "geometry": geo, "gate": result,
           "rule": "share recovered in all three ON looks at S/N 30 >= 0.9 of Green Bank's (comparable.md step 12)"}
    yoke.write(OUT, out, indent=1, stamp=True)
    print(f"{'passed' if result['passed'] else 'FAILED'}: {result.get('share')} against {result.get('needed')} "
          f"needed (Green Bank {result.get('green_bank')})", flush=True)


if __name__ == "__main__":
    main()
