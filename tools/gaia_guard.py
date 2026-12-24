"""Northern stars the guard against close doubles set to 0 although G fell far: judged again from their measurements (S19).

    python tools/gaia_guard.py list       the stars: single, not blended, no kind from Gaia, not in VSX, G down DEEP or more, fading score 0
    python tools/gaia_guard.py curves     every Gaia measurement of them (as gaia_fades.py curves)
    python tools/gaia_guard.py rank       what each did, as gaia_fades.py rank: a fade counts only where BP and RP were faint at the same visit

gaia_everyone.light_measures scores a fade 0 when BP or RP moved by less than COLOURS of what G did, read from the summaries of each band
(their brightest, faintest and spread). Those summaries can leave out a band's deepest points: Tzanidakis and others' dipper
2082534881979041280 was 3.5 to 4.2 mag faint in G, BP and RP on six passes in 2018 and scored 0 (docs/gaia-fades.md). Here the same stars
are read visit by visit, with gaia_fades.py's own rules, so a fade is kept only where all three bands were faint together; the close-double
checks of gaia_fades.py (two levels following the scan angle) still apply. Records go to fades/guard/.
"""
import json
import sys
import time

import numpy as np

import gaia_everyone as every
import gaia_fades as fades

DEEP = 0.3          # magnitudes in G: far beyond any close double's usual jump of a few hundredths, and what the dipper search counted
fades.HERE = every.OUT / "fades" / "guard"


def choose():
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x is True for x in light[c].tolist()]) for c in light], axis=0)
    k = np.flatnonzero((score == 0) & (depth >= DEEP) & alone & ~kind)
    listed = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
    count = {"scored 0, G down 0.3 mag or more, single, no kind from Gaia": len(k), "not in VSX": sum(int(i) not in listed for i in s["source_id"][k])}
    k = [x for x in k if int(s["source_id"][x]) not in listed]
    print(count, flush=True)
    fades.HERE.mkdir(parents=True, exist_ok=True)
    (fades.HERE / "list.json").write_text(json.dumps({"count": count, "stars": [
        {"source_id": str(s["source_id"][x]), **{c: None if not np.isfinite(t[c][x]) else float(t[c][x]) for c in ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "ruwe")},
         "score": 0.0, "depth": round(float(depth[x]), 4), "typical": float(s["light_mad_mag_g_fov"][x]),
         "taken": {b: [float(s[f"light_{side}_mag_{b}"][x]) for side in ("min", "max")] for b in ("g_fov", "bp", "rp")}} for x in k]}, indent=1), encoding="utf-8")


def curves():
    """gaia_fades.py's curves, begun again where it stopped when ESA's file server drops the line (each star's answer is kept)."""
    for wait in (60, 120, 300, 600, 900, 1800):
        try:
            return fades.curves()
        except OSError as e:                # requests' ConnectionError is one
            print(f"  the file server dropped the line ({type(e).__name__}); begun again in {wait} s", flush=True)
            time.sleep(wait)
    fades.curves()


ASKED = fades.swings


def swings(star):
    """gaia_fades.py's scan-angle lookup, asked again while the archive refuses, each answer kept."""
    path = fades.HERE / "swings.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if str(star) not in kept:
        for wait in (30, 60, 120, 300, 600, 900, 1800, None):
            try:
                kept[str(star)] = ASKED(star)
                break
            except RuntimeError as e:
                if wait is None:
                    raise
                print(f"  the archive refused ({str(e)[:40]}); asked again in {wait} s", flush=True)
                time.sleep(wait)
        path.write_text(json.dumps(kept), encoding="utf-8")
    return kept[str(star)]


fades.swings = swings

if __name__ == "__main__":
    {"list": choose, "curves": curves, "rank": fades.rank}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
