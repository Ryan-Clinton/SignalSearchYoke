"""The south's two unlisted eclipsing pairs with rare infrared: is the excess the star's, or the sky's? (S9)

    python tools/gaia_south_infrared.py           data/analysis/gaia_overlap/south/infrared_two.json; the rows read kept beside it

5854509885880148096 (l 312.9, b -0.5) and 5959127558309056128 (l 347.1, b -4.4) have W1-W3 rarer than all but 7 in 10,000 stars of their colour
(`gaia_pairs_strange.py`, which already asks AllWISE for quality A or B, no contamination flag, no extended flag and no second Gaia source matched). Both lie
low in the Milky Way, where W3 (12 microns, a 6.5-arcsecond beam) takes in glowing dust and gas. The test, fixed 23 December 2026 before either star's
rows were read:

- **W3 point-like?** AllWISE's w3rchi2 (chi2W3 in VizieR), the reduced chi-square of W3's fit to a point: under 2 is point-like; 2 or more is the sky's structure, and the
  excess is **not borne out**.
- **Spitzer at 2 arcseconds**, where GLIMPSE I covers the star (|b| under 1 degree): its [3.6] - [8.0] within 1 arcsecond. A star's photosphere gives
  about 0; 0.4 mag or more bears the excess out; under 0.2 does **not bear it out**; between, or no match, **not settled** by Spitzer.
- **Verdict**: not borne out if either says so; **borne out** if W3 is point-like and Spitzer bears it out; **point-like, Spitzer silent** if W3 is
  point-like where Spitzer does not cover the star or has no match.
"""
import json
import urllib.parse
import urllib.request

import numpy as np

import gaia_north

HERE = gaia_north.HERE.parent / "south"
STARS = {"5854509885880148096": (214.33495, -61.69423, True), "5959127558309056128": (262.48252, -42.18875, False)}
MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def rows(table, ra, dec, radius, columns):
    query = urllib.parse.urlencode({"-source": table, "-c": f"{ra} {dec}", "-c.rs": radius, "-out": columns, "-out.add": "_r", "-sort": "_r"})
    text = urllib.request.urlopen(f"{MIRROR}?{query}", timeout=120).read().decode("utf-8", "replace")
    lines = [x for x in text.splitlines() if x and not x.startswith("#")]
    if len(lines) < 3:
        return [], text
    head = lines[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in lines[3:]], text


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def judge(wise, glimpse, covered):
    chi = number(wise[0].get("chi2W3")) if wise else np.nan
    point = None if not np.isfinite(chi) else chi < 2
    colour = None
    if covered and glimpse:
        colour = number(glimpse[0].get("3.6mag")) - number(glimpse[0].get("8.0mag"))
        colour = colour if np.isfinite(colour) else None
    spitzer = None if colour is None else ("bears it out" if colour >= 0.4 else "does not" if colour < 0.2 else "not settled")
    if point is False or spitzer == "does not":
        verdict = "not borne out"
    elif point and spitzer == "bears it out":
        verdict = "borne out"
    elif point and spitzer is None:
        verdict = "point-like, Spitzer silent"
    else:
        verdict = "not settled"
    return {"w3rchi2": chi, "point_like": point, "spitzer_3.6_less_8.0": colour, "spitzer": spitzer, "verdict": verdict}


def main():
    out = {}
    for star, (ra, dec, covered) in STARS.items():
        wise, raw_w = rows("II/328/allwise", ra, dec, 3, "AllWISE W1mag W2mag W3mag W4mag e_W3mag snr3 chi2W3 nb na ccf ex qph")
        glimpse, raw_g = rows("II/293/glimpse", ra, dec, 1, "GLIMPSE 3.6mag 4.5mag 5.8mag 8.0mag") if covered else ([], "")
        (HERE / f"infrared_{star}.tsv").write_text(raw_w + "\n" + raw_g, encoding="utf-8")
        out[star] = {"allwise": wise[:1], "glimpse": glimpse[:1], "glimpse_covers": covered, **judge(wise, glimpse, covered)}
    (HERE / "infrared_two.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
