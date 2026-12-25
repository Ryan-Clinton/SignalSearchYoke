"""Did gas come with NGC 957 167's fade of 2015 and 2016? Its Paschen lines in Gaia's spectra at each passage (S6; 458026719880692096).

    .venv-gaia\\Scripts\\python tools/gaia_fade_gas.py      data/analysis/gaia_overlap/widths/fade_gas.json

The star is hot (Gaia 18,100 K). Faint from April 2015 at the latest and back by June 2016, it was brighter at 3.4 and 4.6 micrometres while faint
(telescope-targets.md, section 10). A disc of gas round a fast-spinning hot star (a Be star) would do both. Such gas fills in the hydrogen lines, and
Gaia's RVS band (846 to 870 nm) holds the Paschen lines P12 to P17 of a star this hot. The test, fixed before any of its spectra is read (22 December 2026):

- **Passages.** Gaia's RVS spectrum at each passage (EPOCH_SPECTRUM_RVS), each dated by the epoch radial velocity table's time. Faint passages:
  MJD 57113 to 57540 (April 2015 to June 2016, the fade as the light curves bound it); bright: all others.
- **The measure.** Each spectrum divided by a straight line through the median flux of the windows free of Paschen and calcium lines; then the mean
  depth, 1 - flux, within 0.25 nm of each of P12 875.0 (outside the band, so not used), P13 866.5, P14 859.8, P15 854.6, P16 850.2, P17 846.7 (too near
  the edge, not used), averaged over P13 to P16. Calcium's lines at 849.8, 854.2 and 866.2 nm sit inside P16, P15 and P13 in a spectrum this hot and
  are taken with them.
- **The verdict.** The faint passages' mean depth against the bright ones', its significance by moving the labels at random among all passages
  (10,000 times, seed 1), so that the bright passages' own scatter is the measure. **Filled in**: the faint passages' lines shallower, p under 0.01,
  which is what new gas does. **Deeper**: deeper, p under 0.01. **No change shown**: otherwise, which does not rule gas out: the lines a disc fills
  may be few, and Gaia's passages in the fade may be few.
- Fewer than 2 faint or 5 bright passages: **not testable**.

**The control, fixed after the star's result (22 December 2026: its lines came out deeper, 0.119 against 0.041), before any other star's spectrum is
read** (`python tools/gaia_fade_gas.py control`): the same measure and the same dates for the stars beside it in Gaia's epoch velocity files, within
0.6 mag of it in the RVS band, with 2 or more passages in those dates and 5 outside, hot (Gaia 10,000 K or more) first, up to 20, then any star
of like brightness to make 10 if the hot ones are fewer. If 2 or more of them, or a tenth, come out **deeper** at p under 0.01, the star's
result is taken as Gaia's, not the star's. Deeper lines in the fade were not the expectation written above; a disc of gas seen edge-on (a Be
"shell" phase) deepens the hydrogen lines while it dims the star, so the result, if the star's own, is consistent with that.

**A second star, 2010162896331826944, fixed before any of its spectra is read (25 December 2026)** (`python tools/gaia_fade_gas.py
2010162896331826944`, then `... 2010162896331826944 control`): a hot star (Gaia DR3 19,700 K) about 0.31 mag faint in G, and bluer, from the
start of Gaia's measurements to mid-2016, back to its usual level between MJD 57600 and 57670 (gaia-fades.md, "The guard's other losses").
The same measure, verdicts and control as above, with these dates: faint, every passage to MJD 57600; bright, every passage after MJD 57700;
the passages between, while it rose, left out of both and of the control's counts. Its own expectation is the same as the first star's was:
a disc of gas round a hot star fills the lines in, and a disc seen edge-on deepens them; its loss would do the opposite of either. As there,
"no change shown" does not rule gas out. Records: widths/fade_gas_2010162896331826944.json and fade_gas_2010162896331826944_control.json.
"""
import json

import numpy as np

from gaia_widths import GRID, KEPT, spectra

STAR = "458026719880692096"
FAINT = (57113, 57540)
SKIP = (0.0, 0.0)                                # MJD: passages left out of both sides
NAME = "fade_gas"
SECOND = {"STAR": "2010162896331826944", "FAINT": (0.0, 57600.0), "SKIP": (57600.0, 57700.0), "NAME": "fade_gas_2010162896331826944"}
LINES = (866.5, 859.8, 854.6, 850.2)            # P13 to P16, nm
HALF = 0.25                                      # nm
FREE = ((847.6, 849.2), (851.2, 853.6), (855.6, 858.8), (860.8, 865.2), (867.6, 869.2))     # free of Paschen and calcium, nm
DRAWS = 10000
CUT = 0.01


def depth(flux):
    nm = np.exp(GRID)
    x, y = [], []
    for a, b in FREE:
        k = (nm > a) & (nm < b)
        x.append((a + b) / 2)
        y.append(np.median(flux[k]))
    line = np.polyval(np.polyfit(x, y, 1), nm)
    norm = flux / line
    return float(np.mean([1 - np.mean(norm[np.abs(nm - c) < HALF]) for c in LINES]))


def dated(star):
    """{transit_id: MJD} from Gaia's epoch radial velocities, as gaia_widths.py reads them."""
    from gaia_widths import neighbours
    from gaia_curves import GAIA_MJD
    d = neighbours(int(star))
    k = d["source_id"] == int(star)
    return {int(i): float(t) + GAIA_MJD for i, t in zip(d["transit_id"][k], d["obs_time_rv"][k])}


def verdict(t, d):
    faint = (t >= FAINT[0]) & (t <= FAINT[1])
    if faint.sum() < 2 or (~faint).sum() < 5:
        return {"verdict": "not testable"}
    seen = d[faint].mean() - d[~faint].mean()
    rng = np.random.default_rng(1)
    moved = np.array([(lambda f: d[f].mean() - d[~f].mean())(rng.permutation(faint)) for _ in range(DRAWS)])
    low, high = float(np.mean(moved <= seen)), float(np.mean(moved >= seen))
    return {"faint": int(faint.sum()), "faint depth": round(float(d[faint].mean()), 4), "bright depth": round(float(d[~faint].mean()), 4),
            "difference": round(float(seen), 4), "p shallower": low, "p deeper": high,
            "verdict": "filled in" if low < CUT else "deeper" if high < CUT else "no change shown"}


def control():
    from gaia_curves import GAIA_MJD
    from gaia_ground import ask
    from gaia_widths import neighbours
    d = neighbours(int(STAR))
    mjd = d["obs_time_rv"].astype(float) + GAIA_MJD
    own = float(np.nanmedian(d["grvs_mag"][d["source_id"] == int(STAR)].astype(float)))
    ids = []
    for s in np.unique(d["source_id"]):
        k = d["source_id"] == s
        inside = (mjd[k] >= FAINT[0]) & (mjd[k] <= FAINT[1])
        outside = ~inside & ~((mjd[k] > SKIP[0]) & (mjd[k] < SKIP[1]))
        if s != int(STAR) and abs(np.nanmedian(d["grvs_mag"][k].astype(float)) - own) < 0.6 and inside.sum() >= 2 and outside.sum() >= 5:
            ids.append(int(s))
    teff = {}
    for i in range(0, len(ids), 200):
        for r in ask(f"SELECT source_id, teff FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str, ids[i:i + 200]))})"):
            teff[int(r["source_id"])] = float(r["teff"]) if r["teff"] else np.nan
    hot = [s for s in ids if teff.get(s, 0) >= 10000][:20]
    rest = [s for s in ids if s not in hot]
    chosen = hot + rest[:max(0, 10 - len(hot))]
    out = {}
    for s in chosen:
        k = d["source_id"] == s
        when = {int(i): float(m) for i, m in zip(d["transit_id"][k], mjd[k])}
        try:
            got = spectra(str(s))
        except Exception as e:                   # noqa: BLE001 (a star the server will not give is left out, and said)
            out[str(s)] = {"verdict": f"not read: {e}"[:80]}
            continue
        rows = [(when[p], depth(f)) for p, (f, _) in got.items() if p in when and not SKIP[0] < when[p] < SKIP[1]]
        v = verdict(np.array([r[0] for r in rows]), np.array([r[1] for r in rows])) if rows else {"verdict": "not testable"}
        out[str(s)] = {"teff": teff.get(s), "hot": s in hot, **v}
        print(s, out[str(s)], flush=True)
    tested = [v for v in out.values() if v["verdict"] in ("deeper", "filled in", "no change shown")]
    deeper = sum(v["verdict"] == "deeper" for v in tested)
    out = {"stars": out, "tested": len(tested), "deeper": deeper, "hot tested": sum(v.get("hot", False) for v in tested),
           "the star's own": not (deeper >= 2 or (tested and deeper >= len(tested) / 10))}
    (KEPT / f"{NAME}_control.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "stars"}))


def main():
    got = spectra(STAR)
    when = dated(STAR)
    rows = [(when[p], depth(f)) for p, (f, _) in got.items() if p in when and not SKIP[0] < when[p] < SKIP[1]]
    t = np.array([r[0] for r in rows])
    d = np.array([r[1] for r in rows])
    faint = (t >= FAINT[0]) & (t <= FAINT[1])
    out = {"star": STAR, "passages": len(rows), "faint": int(faint.sum()), "spectra without a date or while it rose": len(got) - len(rows),
           "each": sorted([[round(a, 2), round(b, 4)] for a, b in rows])}
    if faint.sum() < 2 or (~faint).sum() < 5:
        out["verdict"] = "not testable"
    else:
        seen = d[faint].mean() - d[~faint].mean()
        rng = np.random.default_rng(1)
        moved = np.array([(lambda f: d[f].mean() - d[~f].mean())(rng.permutation(faint)) for _ in range(DRAWS)])
        low, high = float(np.mean(moved <= seen)), float(np.mean(moved >= seen))
        out |= {"faint depth": round(float(d[faint].mean()), 4), "bright depth": round(float(d[~faint].mean()), 4), "difference": round(float(seen), 4),
                "p shallower": low, "p deeper": high,
                "verdict": "filled in" if low < CUT else "deeper" if high < CUT else "no change shown"}
    (KEPT / f"{NAME}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "each"}, indent=1))


if __name__ == "__main__":
    import sys
    words = sys.argv[1:]
    if words[:1] == [SECOND["STAR"]]:
        globals().update(SECOND)
        words = words[1:]
    control() if words == ["control"] else main()
