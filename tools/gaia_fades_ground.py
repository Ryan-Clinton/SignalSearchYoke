"""What ASAS-SN and ZTF saw of the stars that stayed faint for days in Gaia with no
known reason (docs/gaia-fades.md): whether they were faint then too, and whether
the light comes and goes with a period.

    python tools/gaia_fades_ground.py [LIST]     LIST: data/analysis/gaia_overlap/fades/ranked.json unless given

Needs requirements.txt, scipy, astropy and asassnV3. ASAS-SN is asked for one star at
a time, since it refuses many at once. What it and ZTF answer is kept.
"""
import json
import sys
from pathlib import Path

import numpy as np

from gaia_eclipse import by_night, measurements
from gaia_rare import ztf

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "fades"
LASTS = 1.0                     # days, as gaia_fades.py has it
SLACK = 2.0                     # days either side of Gaia's fade in which a ground measurement is of the same one
LEAST = 10                      # nights, for anything to be said of a survey's scatter
SHORTEST, LONGEST = 1.2, 1500.0


def then(t, off, fade):
    """(nights, their middle change in magnitudes) of a survey while Gaia saw the star faint."""
    k = (t >= fade["mjd"][0] - SLACK) & (t <= fade["mjd"][1] + SLACK)
    return int(k.sum()), round(float(np.median(off[k])), 3) if k.any() else None


def period(t, off):
    """(days, share of the scatter it accounts for) of the best sine in the nights. A day's and a year's own periods are left out."""
    from astropy.timeseries import LombScargle
    spins = np.arange(1 / LONGEST, 1 / SHORTEST, 0.1 / np.ptp(t))
    power = LombScargle(t, off).power(spins)
    for year in (365.25, 182.6):
        power[np.abs(1 / spins / year - 1) < 0.07] = 0
    best = int(np.argmax(power))
    return round(float(1 / spins[best]), 3), round(float(power[best]), 3)


def told(t, off, fades):
    """What one survey says of a star."""
    if len(t) < LEAST:
        return {"nights": len(t)}
    off = off - np.median(off)
    days, share = period(t, off)
    return {"nights": len(t), "scatter": round(float(1.4826 * np.median(np.abs(off))), 4), "faintest 1%": round(float(np.percentile(off, 99)), 3),
            "period": days, "share": share, "during Gaia's fades": [then(t, off, f) for f in fades]}


def nightly(t, off):
    n = np.floor(t)
    days = np.unique(n)
    return np.array([t[n == d].mean() for d in days]), np.array([np.median(off[n == d]) for d in days])


def main(path):
    stars = [x for x in json.loads(Path(path).read_text(encoding="utf-8"))["stars"] if x["longest"] > LASTS]
    kept = HERE / "ground.json"
    done = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    (HERE.parent / "ground").mkdir(exist_ok=True)
    for n, x in enumerate(stars, 1):
        star, out = x["source_id"], done.get(x["source_id"], {})
        for name, ask in (("ASAS-SN", lambda: by_night(*measurements(int(star)))[:2]), ("ZTF", lambda: nightly(*ztf(star, at=(x["ra"], x["dec"]))[:2]))):
            if name in out:
                continue
            try:
                out[name] = told(*ask(), x["fades"])
            except (Exception, SystemExit) as e:         # one survey without the star, or not answering, is said and the rest goes on; asked again next time
                print(f"  {star}: {name}: {type(e).__name__} {e}"[:200], flush=True)
        done[star] = out
        kept.write_text(json.dumps(done, indent=1), encoding="utf-8")
        print(f"{n} of {len(stars)}: {star} G {x['phot_g_mean_mag']:.1f}, Gaia's fades {[(f['mjd'], f['depth']) for f in x['fades']]}", flush=True)
        for name, v in out.items():
            print(f"    {name}: {v}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "ranked.json")
