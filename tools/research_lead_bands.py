"""Labels the research engine's leads that fall in known interference bands, and lists the rest.

Reads each hypothesis's result.json in an output folder and sorts its search leads by the band they sit in. It
changes nothing: the search, the domain and the adapter are left as they are, so no stage's cache key moves (a band
mask inside the search would change the domain's code hash and make every finished stage run again). The bands are
allocations whose transmitters are strong over the Green Bank sky; a lead inside one is interference until shown
otherwise, and one outside them is the kind worth reading first.

usage: research_lead_bands.py OUT [HYPOTHESIS_ID ...]
"""
import json
import sys
from collections import Counter
from pathlib import Path

# (low MHz, high MHz, name): ITU Radio Regulations allocations, and the navigation systems' signal specifications.
BANDS = (
    (960.0, 1164.0, "aircraft DME/TACAN and transponders (1030, 1090 MHz)"),
    (1164.0, 1215.0, "GNSS L5/E5 (GPS, Galileo, BeiDou)"),
    (1215.0, 1240.0, "GPS L2 and L-band air-route radar"),
    (1240.0, 1260.0, "GLONASS L2 and L-band air-route radar"),
    (1260.0, 1300.0, "Galileo E6 and L-band air-route radar"),
    (1300.0, 1350.0, "L-band air-route radar"),
    (1350.0, 1400.0, "L-band radar and GPS L3 (1381.05 MHz)"),
    (1427.0, 1432.0, "wireless medical telemetry (US WMTS)"),
    (1435.0, 1525.0, "aeronautical mobile telemetry (flight test)"),
    (1525.0, 1559.0, "mobile satellite downlinks (Inmarsat and others)"),
    (1559.0, 1592.0, "GPS L1, Galileo E1, BeiDou B1"),
    (1592.0, 1610.0, "GLONASS L1"),
    (1610.0, 1626.5, "Iridium"),
    (1626.5, 1660.5, "mobile satellite uplinks (Inmarsat terminals)"),
    (1695.0, 1780.0, "AWS mobile uplink and weather-satellite downlinks"),
    # US Table of Frequency Allocations (47 CFR 2.106): federal fixed and mobile, and space operation Earth-to-space
    # (military satellite control uplinks, 1761-1842 MHz).
    (1780.0, 1850.0, "US federal links and military satellite control uplinks"),
    (1850.0, 1915.0, "PCS mobile uplink"),
    (1930.0, 1995.0, "PCS mobile downlink"),
    (2110.0, 2200.0, "AWS mobile downlink"),
    (2200.0, 2300.0, "space operations and research telemetry"),
    (2320.0, 2345.0, "SiriusXM satellite radio"),
    (2400.0, 2483.5, "2.4 GHz ISM (Wi-Fi, Bluetooth, microwave ovens)"),
    (2483.5, 2496.0, "Globalstar downlink"),
    (2496.0, 2690.0, "2.5 GHz mobile broadband (BRS/EBS, LTE band 41)"),
)


def band(mhz):
    """The known band holding mhz, or None."""
    for lo, hi, name in BANDS:
        if lo <= mhz < hi:
            return name
    return None


def sort_leads(leads):
    """(Counter of leads by band, the leads outside every band, strongest first)."""
    inside, outside = Counter(), []
    for lead in leads:
        name = band(lead["frequency_mhz"])
        if name:
            inside[name] += 1
        else:
            outside.append(lead)
    return inside, sorted(outside, key=lambda x: -x["score"])


def group_by_place(leads, mhz=1.0):
    """[((block name, first frequency), its leads strongest first)]: leads of one block within mhz of each other are
    one place (a drifting or wide signal gives many). In the order of each place's strongest lead."""
    places = []
    for lead in sorted(leads, key=lambda x: -x["score"]):
        name = Path(lead["block"]).name
        for (b, f), group in places:
            if b == name and abs(lead["frequency_mhz"] - f) <= mhz:
                group.append(lead)
                break
        else:
            places.append(((name, lead["frequency_mhz"]), [lead]))
    return places


def main(out, ids):
    for path in sorted(Path(out, "hypotheses").glob("*/result.json")):
        r = json.loads(path.read_text(encoding="utf-8"))
        if ids and r["id"] not in ids:
            continue
        leads = ((r.get("stages") or {}).get("search") or {}).get("leads") or []
        if not leads:
            continue
        inside, outside = sort_leads(leads)
        print(f"{r['id']}: {len(leads)} leads, {sum(inside.values())} in known bands, {len(outside)} outside")
        for name, n in inside.most_common():
            print(f"  {n:4d}  {name}")
        for (block, mhz), group in group_by_place(outside):
            x = group[0]
            print(f"  outside: {block} {x['class']} {mhz:.3f} MHz, {len(group)} lead(s), best score "
                  f"{x['score']:.2f}{' replicated' if x.get('replicated') else ''}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], set(sys.argv[2:]))
