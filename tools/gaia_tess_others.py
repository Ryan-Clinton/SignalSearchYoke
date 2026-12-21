"""Others' TESS light curves of the stars whose eclipses rest on light made here from TESS's images: do they show the same eclipses?

    python tools/gaia_tess_others.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_others.json; the curves in fades/tess/others/

`gaia_tess_images.py` sums the 3 by 3 pixels round a star, neighbours and all. Other teams' light curves are made other ways, some with the
neighbours' light modelled out (TGLC fits every Gaia star's image; CDIPS and TESS-SPOC use apertures of their own; QLP is MIT's; GSFC-ELEANOR-LITE
fits a model of the image too). For each star graded from TESS whose light came from images (`"from images"` in tess.json), MAST is asked for every
such light curve within MATCH arcseconds, each is read, and the light in the middle half of each eclipse foretold by tess_times.json is set against
the light within a day either side of it but outside the eclipse. A team's curve bears an eclipse out when it is fainter there by 3 errors or more
(the error from the scatter outside), and says otherwise when it is not fainter by a third of our depth with an error that small.
"""
import json
import sys

import numpy as np

from gaia_fades_period import HERE

MATCH = 3.0
TEAMS = ("TGLC", "CDIPS", "QLP", "TESS-SPOC", "GSFC-ELEANOR-LITE")
TESS_MJD = 56999.5                       # BTJD 0 as MJD


def products(ra, dec):
    from astropy import units
    from astropy.coordinates import SkyCoord
    from astroquery.mast import Observations
    found = Observations.query_region(SkyCoord(ra, dec, unit="deg"), radius=MATCH * units.arcsec)
    found = found[np.isin(np.asarray(found["provenance_name"], str), TEAMS)]
    if not len(found):
        return []
    team = {str(o): str(p) for o, p in zip(found["obsid"], found["provenance_name"])}
    files = Observations.get_product_list(found)
    files = files[[str(n).endswith((".fits", ".fits.gz")) and ("llc" in str(n) or "lc" in str(n).lower()) for n in files["productFilename"]]]
    files["team"] = [team.get(str(o), "?") for o in files["parent_obsid"]]
    return files


def light(path):
    """(times as MJD, light divided by its middle) of one light curve, the team's own best column."""
    from astropy.io import fits
    with fits.open(path) as f:
        d = f[1].data
        names = d.names
        when = next((c for c in ("TIME", "TMID_BJD", "time", "BTJD") if c in names), None)      # CDIPS gives full Julian dates
        if when is None:
            return None, None, None
        t = np.asarray(d[when], float)
        for column in ("cal_aper_flux", "cal_psf_flux", "PCA_FLUX", "IRM1", "KSPSAP_FLUX", "PDCSAP_FLUX", "SAP_FLUX", "aperture_flux", "psf_flux"):
            if column in names:
                y = np.asarray(d[column], float)
                break
        else:
            return None, None, None
        if column == "IRM1":                                          # CDIPS's are magnitudes; TGLC's cal_ columns are fluxes
            y = 10 ** (-0.4 * (y - np.nanmedian(y)))
        good = np.isfinite(t) & np.isfinite(y)
        if "QUALITY" in names:
            good &= np.asarray(d["QUALITY"]) == 0
    t, y = t[good], y[good]
    return (t + TESS_MJD if np.nanmedian(t) < 10000 else t - 2400000.5 if np.nanmedian(t) > 2400000 else t), y / np.nanmedian(y), column


def against(t, y, timed):
    """(depth in the eclipses foretold, its error, eclipses covered)."""
    period, middle, long = timed["period"], timed["middle"], timed["length"]
    away = (t - middle + period / 2) % period - period / 2
    inside = np.abs(away) < long / 4
    beside = (np.abs(away) > long * 0.75) & (np.abs(away) < long * 0.75 + 1.0)
    if inside.sum() < 3 or beside.sum() < 10:
        return None
    spread = 1.4826 * np.median(np.abs(y[beside] - np.median(y[beside])))
    error = spread * np.sqrt(1 / inside.sum() + 1 / beside.sum())
    return float(np.median(y[beside]) - np.median(y[inside])), float(error), int(len(np.unique(np.round((t[inside] - middle) / period))))


def main(names):
    from astroquery.mast import Observations
    tess = json.loads((HERE / "tess.json").read_text(encoding="utf-8"))
    timed = json.loads((HERE / "tess_times.json").read_text(encoding="utf-8"))
    graded = json.loads((HERE / "confidence.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    left = names or [s for s, v in tess.items() if v.get("from images") and s in timed and s in graded]
    path, out = HERE / "tess_others.json", {}
    for s in left:
        ours = np.median([e["depth"] for e in timed[s]["eclipses"]])
        files = products(stars[s]["ra"], stars[s]["dec"])
        out[s] = {"our depth": round(float(ours), 4), "period": timed[s]["period"], "level": graded[s]["level"], "curves": []}
        for k in range(len(files)):
            row = files[k]
            got = Observations.download_products(files[k:k + 1], download_dir=str(HERE / "tess" / "others"), cache=True)
            try:
                t, y, column = light(got["Local Path"][0])
            except (OSError, KeyError, ValueError) as e:              # a file it cannot read is said and passed over
                print(f"  {s}: {row['productFilename']}: {type(e).__name__} {e}"[:160], flush=True)
                continue
            if t is None:
                continue
            said = against(t, y, timed[s])
            if said is None:
                continue
            depth, error, eclipses = said
            out[s]["curves"].append({"team": str(row["team"]), "file": str(row["productFilename"]), "column": column, "eclipses": eclipses,
                                     "depth": round(depth, 4), "error": round(error, 4),
                                     "says": "bears it out" if depth > 3 * error else "says otherwise" if depth < ours / 3 and 3 * error < ours / 3 else "cannot tell"})
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        said = [f"{c['team']} {c['depth']}+-{c['error']} ({c['says']})" for c in out[s]["curves"]]
        print(f"{s} ({graded[s]['level']}, ours {ours:.3f}): " + ("; ".join(said) or "no other light curve covers an eclipse"), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
