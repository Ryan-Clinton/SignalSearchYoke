"""6109325588241559296's W1 in NEOWISE, 0.07 mag fainter from 2019 than in 2014: the star's own, or NEOWISE's drift at that brightness? (S9)

    python tools/gaia_f_star_infrared.py      data/analysis/gaia_overlap/south/f_star_infrared.json

Seen by looking (22 December 2026, gaia-everyone.md). The test, fixed before any other star's NEOWISE measurements are read:

- **The control:** up to 10 AllWISE sources within 15 arcminutes, W1 within 0.5 of its 12.685, cc_flags 0000, not extended, nearest first.
- **The measure:** for each, NEOWISE's good exposures (qual_frame over 0, cc_flags starting 00) within 3 arcseconds; the median W1 of 2019 to
  2024 (MJD 58484 to 60676) less the median of 2014 (MJD 56658 to 57022).
- **Verdict.** **Its own** if the star's change is over 0.05 and no control star's is over half the star's the same way; **NEOWISE's** if half
  the control or more change by over half the star's, the same way; **not settled** otherwise, or with fewer than 5 control stars measured.
"""
import csv
import io
import json

import numpy as np
import requests

from gaia_ground import OUT

HERE = OUT / "south"
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
RA, DEC, W1 = 211.7050, -43.3143, 12.685
RADIUS, DW, MOST, FEWEST = 15 / 60, 0.5, 10, 5


def irsa(query):
    reply = requests.get(IRSA, params={"QUERY": query, "FORMAT": "csv"}, timeout=600)
    reply.raise_for_status()
    return list(csv.DictReader(io.StringIO(reply.text)))


def exposures(ra, dec):
    """NEOWISE's single exposures within 3 arcseconds, as IRSA gives them."""
    return irsa(f"SELECT mjd, w1mpro, qual_frame, cc_flags FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{3 / 3600}))=1")


def measure(rows):
    """The fixed measure from one source's exposures: the median W1 of 2019 to 2024 less 2014's, or None with too few."""
    good = [(float(r["mjd"]), float(r["w1mpro"])) for r in rows if r["w1mpro"] and r["qual_frame"] and int(r["qual_frame"]) > 0 and r["cc_flags"].startswith("00")]
    t, w = (np.array(x) for x in zip(*good)) if good else (np.empty(0), np.empty(0))
    early, late = w[(t >= 56658) & (t <= 57022)], w[(t >= 58484) & (t <= 60676)]
    return float(np.median(late) - np.median(early)) if len(early) >= 5 and len(late) >= 20 else None


def change(ra, dec):
    return measure(exposures(ra, dec))


def gather():
    """(AllWISE's candidates for the control, nearest first, and {key: exposures} of the star ("star") and of those read): every row the test uses."""
    near = irsa(f"SELECT ra, dec, w1mpro, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{RA},{DEC})) AS sep FROM allwise_p3as_psd "
                f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{RADIUS}))=1 AND w1mpro BETWEEN {W1 - DW} AND {W1 + DW} "
                f"AND cc_flags='0000' AND ext_flg=0 ORDER BY sep")
    got = {"star": exposures(RA, DEC)}
    measured = 0
    for r in near:
        if apart(r) < 3 or measured >= MOST:
            continue
        got[key(r)] = exposures(r["ra"], r["dec"])
        measured += measure(got[key(r)]) is not None
    return near, got


def apart(r):
    return 3600 * np.hypot((float(r["ra"]) - RA) * np.cos(np.radians(DEC)), float(r["dec"]) - DEC)   # arcseconds, worked here: IRSA's
    # distance column is not in them


def key(r):
    return f"{float(r['ra']):.5f} {float(r['dec']):.5f}"


def test(near, got):
    """The fixed test worked out from gather()'s rows."""
    own = measure(got["star"])
    others = {}
    for r in near:
        if apart(r) < 3 or len([v for v in others.values() if v is not None]) >= MOST:
            continue
        others[key(r)] = measure(got[key(r)])
    used = [v for v in others.values() if v is not None]
    alike = [v for v in used if np.sign(v) == np.sign(own) and abs(v) > abs(own) / 2]
    if len(used) < FEWEST:
        verdict = "not settled"
    elif own > 0.05 and not alike:
        verdict = "its own"
    elif len(alike) >= len(used) / 2:
        verdict = "NEOWISE's"
    else:
        verdict = "not settled"
    return {"star": own, "control": others, "alike": len(alike), "used": len(used), "verdict": verdict}


def main():
    out = test(*gather())
    (HERE / "f_star_infrared.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
