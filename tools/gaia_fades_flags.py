"""Did Gaia's own variability processing keep the passes of each short fade? Its flags for the fades whose colours were inconclusive, against
the fades its colours support and those they call artefacts.

    python tools/gaia_fades_flags.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/flags.json

DR4 publishes no measurement detector by detector. It does publish, for every pass of every star it studied for variability (VariEpochFlags),
which of the nine G detectors and whether the blue and red measurements its variability processing kept, and, for stars whose light may
follow the way Gaia scanned them (SpuriousSignal), how strongly it does. A fade made by a fault should more often have detectors, or its blue
and red, set aside on its own passes than on the star's other passes; a real fade is kept like any other pass. For each star in bands.json:
the passes of its fades (ranked.json) matched to the photometry's own times by transit, the share of G detectors kept there and on its other
passes, whether blue and red were kept, and its SpuriousSignal row if it has one. Said by group, the colours' verdict.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from gaia_curves import GAIA_MJD, blocks, bulk_folders
from gaia_fades_period import HERE

DR4 = "https://cdn.gea.esac.esa.int/Gaia/gdr4/"
FLAGS = DR4 + "Variability/VariEpochFlags/"
SPURIOUS = DR4 + "SpuriousSignal/"
PHOTOMETRY = DR4 + "Photometry/EpochPhotometry/"
SCAN = ("phot_g_scanangle_ampl24_over_error", "phot_g_scanangle_red_chi2", "phot_g_corr_ipd", "phot_g_corr_exf", "phot_g_freq_fap")
FEW = 0.6                       # a pass with fewer of its G detectors kept than this is one the processing largely set aside
EDGE = 0.01                     # days either side of a fade's first and last faint measurement


def rows(star, folders, columns, base):
    got = [b.filter(np.asarray(b["source_id"]) == star) for b in blocks(star, folders, columns, base)]
    got = [b for b in got if b.num_rows]
    return {c: [x for b in got for x in b[c].to_pylist()] for c in columns} if got else None


def one(job):
    star, fades, folders = job
    s = int(star)
    when = rows(s, folders["photometry"], ["transit_id", "g_obs_time"], PHOTOMETRY)
    kept = rows(s, folders["flags"], ["transit_id", "g_ccd_used", "bp_used", "rp_used"], FLAGS)
    scan = rows(s, folders["spurious"], list(SCAN), SPURIOUS)
    if not when or not kept:
        return star, {"why none": "no photometry" if not when else "not in VariEpochFlags"}
    mjd = {t: m + GAIA_MJD for t, m in zip(when["transit_id"], when["g_obs_time"]) if m is not None}
    flag = {t: (sum(bool(c) for c in (g or [])) / max(len(g or []), 1), b, r) for t, g, b, r in zip(kept["transit_id"], kept["g_ccd_used"], kept["bp_used"], kept["rp_used"])}
    inside = {t for t, m in mjd.items() if any(f["mjd"][0] - EDGE <= m <= f["mjd"][-1] + EDGE for f in fades)}
    def said(ts):
        ts = [t for t in ts if t in flag]
        if not ts:
            return None
        return {"passes": len(ts), "G detectors kept": round(float(np.mean([flag[t][0] for t in ts])), 3),
                "few G kept": round(float(np.mean([flag[t][0] < FEW for t in ts])), 3),
                "blue kept": round(float(np.mean([bool(flag[t][1]) for t in ts])), 3), "red kept": round(float(np.mean([bool(flag[t][2]) for t in ts])), 3)}
    out = {"fade passes": said(inside), "other passes": said(set(mjd) - inside), "fade passes not flagged at all": len(inside - set(flag))}
    if scan:
        out["scan"] = {c: (round(float(scan[c][0]), 4) if scan[c][0] is not None else None) for c in SCAN}
    return star, out


def main(names):
    bands = json.loads((HERE / "bands.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    path = HERE / "flags.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    folders = {"photometry": bulk_folders(PHOTOMETRY), "flags": bulk_folders(FLAGS), "spurious": bulk_folders(SPURIOUS)}
    left = [s for s in (names or bands) if s in stars and s not in out]
    with ThreadPoolExecutor(8) as pool:
        for n, (s, v) in enumerate(pool.map(one, [(s, stars[s]["fades"], folders) for s in left]), 1):
            out[s] = {"colours": bands[s]["verdict"], **v}
            if n % 20 == 0 or n == len(left):
                path.write_text(json.dumps(out, indent=1), encoding="utf-8")
                print(f"{n} of {len(left)}", flush=True)
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for group in sorted({v["colours"] for v in out.values()}):
        some = [v for v in out.values() if v["colours"] == group and v.get("fade passes") and v.get("other passes")]
        if not some:
            continue
        fade, other = ([v[k][m] for v in some] for k, m in (("fade passes", "G detectors kept"), ("other passes", "G detectors kept")))
        few = [v["fade passes"]["few G kept"] for v in some]
        blue, red = ([v["fade passes"][k] for v in some] for k in ("blue kept", "red kept"))
        scanned = [v["scan"]["phot_g_scanangle_ampl24_over_error"] for v in some if v.get("scan") and v["scan"]["phot_g_scanangle_ampl24_over_error"] is not None]
        print(f"{group}: {len(some)} stars; G detectors kept on fade passes {np.mean(fade):.3f} (other passes {np.mean(other):.3f}); fade passes with "
              f"under {FEW:.0%} kept {np.mean(few):.3f}; blue kept {np.mean(blue):.3f}, red {np.mean(red):.3f}; in SpuriousSignal {len(scanned)}"
              + (f", scan-angle signal over 5 errors in {sum(x > 5 for x in scanned)}" if scanned else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
