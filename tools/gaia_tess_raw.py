"""Marks the dips in tess.json seen in TESS's light as measured only, and not in the flattened light, by whether the light is steady around them.

    python tools/gaia_tess_raw.py           data/analysis/gaia_overlap/fades/tess.json, in place, from the light curves kept

Taking slow changes out takes out eclipses of ten hours and more as well, so such a dip was never counted. `gaia_tess.steady` keeps one where the light
as measured is level and quiet either side of it; gaia_tess.py now marks the dips so as it finds them, and this marks those found before.
"""
import json

from gaia_fades_period import HERE
from gaia_tess import sectored, steady


def main():
    path = HERE / "tess.json"
    tess = json.loads(path.read_text(encoding="utf-8"))
    marked = kept = 0
    for star, v in tess.items():
        if not v.get("TESS number") and not v.get("from images"):
            continue
        light = {sector: (t, raw) for sector, t, raw, _ in sectored(star, v)} if any(not d["in both"] for w in v["watched"] for d in w["dips"]) else {}
        for w in v["watched"]:
            for d in w["dips"]:
                if d["in both"] or w["sector"] not in light:
                    d["steady in raw"] = False
                    continue
                d["steady in raw"] = steady(*light[w["sector"]], d["mjd"], d["hours"])
                marked, kept = marked + 1, kept + d["steady in raw"]
    path.write_text(json.dumps(tess, indent=1), encoding="utf-8")
    print(f"{marked} dips in the light as measured only; {kept} steady around, now counted")


if __name__ == "__main__":
    main()
