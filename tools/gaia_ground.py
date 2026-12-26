"""Do the ranked Gaia stars fade from the ground too? ASAS-SN's light curves of
each, against neighbours of like brightness and colour (docs/gaia-census.md).

    python tools/gaia_ground.py         needs asassnV3 and pandas besides numpy and requests

ASAS-SN measures a star every night or two through 8 arcsecond pixels, so a
faint star is measured with its neighbours' light, which makes a fading look
shallower by the share of the light that is not the star's. `share` gives that
from Gaia's own list, within 8 and 16 arcseconds. Each night is one value, the
median of its exposures after every camera, field and band has been set to its
own median. No measurement is left out for being far from the usual, since that
would leave out fadings. The neighbours' median is taken off. How far to trust a
fading is said by like stretches: as long, at the same time of year in every
other year, with half as many nights or more, for the star and for each of the
neighbours against the rest of them. They say how often such a depth comes by
itself here; they are too few, and too alike, for a significance.

A repeat is looked for by Lomb and Scargle's method (astropy), beside the
strongest the nights' own spacing would make out of nothing.
"""
import json
from pathlib import Path

import numpy as np

import catalogues

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
PEERS = 12
ERROR = 0.15
LEAST = 60                      # good measurements of one camera, field and band
RATES = np.arange(1 / 1500, 0.9, 1 / 40000)            # turns a day
YEAR = 365.25
SEASON = 20                     # days either way that still count as the same time of year


def ask(query, waits=(20, 60, 180, 600)):
    """Rows of an ADQL query of Gaia DR4, from ESA's archive or Potsdam's copy (`catalogues.gaia`), every route asked again after each wait."""
    return catalogues.gaia(query.replace("gaiadr4.gaia_source", "{gaia_source}"), waits=waits)[0]


def around(star, degrees, more="", dr3=False):
    """Gaia's stars within `degrees`, nearest first. `dr3`: a caller needing only their G may have them from DR3 (ESA, Potsdam, GAVO) when
    no copy of DR4 answers; the rows then carry route "... (DR3)" and DR3's numbers."""
    here = f"POINT('ICRS',{star['ra']},{star['dec']})"
    query = (f"SELECT TOP 500 source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',ra,dec),{here}) AS sep FROM {{gaia_source}} "
             f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{star['ra']},{star['dec']},{degrees}))=1 {more} ORDER BY sep")
    rows, route = catalogues.gaia(query, dr3=query if dr3 else None)
    return [r | {"route": route} for r in rows]


def share(star, arcsec):
    """The star's share of the G light within `arcsec`; from DR3 where DR4 did not answer, the star then the nearest within 1 arcsecond."""
    rows = [r for r in around(star, arcsec / 3600, dr3=True) if r["phot_g_mean_mag"]]
    light = {r["source_id"]: 10 ** (-0.4 * float(r["phot_g_mean_mag"])) for r in rows}
    own = star["source_id"] if str(star["source_id"]) in light else rows[0]["source_id"] if rows and float(rows[0]["sep"]) * 3600 < 1 else None
    if own is None:
        raise KeyError(f"{star['source_id']} not among Gaia's stars at its place")
    return round(light[str(own)] / sum(light.values()), 2)


class UsedUp(SystemExit):
    """ASAS-SN gives no more today. A star not asked for is not a star it lacks."""


def nights(source_id, client):
    """(nights, magnitudes from the usual) of one star, or None where ASAS-SN hasn't enough."""
    import pandas as pd
    path = OUT / "ground" / f"{source_id}.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            got = client.star_lc(f"gaia:{source_id}")
        except Exception as e:
            if "daily_quota" in str(e):
                raise UsedUp("ASAS-SN's allowance for today is used up (500 requests without an account); run it again tomorrow") from None
            print(f"  {source_id}: {str(e)[:80]}")
            return None
        got = getattr(got, "data", got)
        (got.to_pandas() if hasattr(got, "to_pandas") else got).to_csv(path, index=False)
    d = pd.read_csv(path)
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
    parts = []
    for _, x in d.groupby(["camera", "field", "band"]):
        if len(x) >= LEAST:
            off = -2.5 * np.log10(x.flux / x.flux.median())
            parts.append(pd.DataFrame({"night": np.floor(x.bjd - 2400000.5), "off": off}))
    if not parts:
        return None
    whole = pd.concat(parts).groupby("night").off.median()
    return whole.index.to_numpy(), whole.to_numpy()


def middle(curve, a, z):
    """The median over the nights from a to z, or None of fewer than three."""
    some = curve[1][(curve[0] >= a) & (curve[0] <= z)]
    return float(np.median(some)) if len(some) >= 3 else None


def beside(star, peers, a, z):
    """How much fainter than its neighbours the star was from a to z, or None."""
    own = middle(star, a, z)
    others = [m for m in (middle(p, a, z) for p in peers) if m is not None]
    return own - float(np.median(others)) if own is not None and others else None


def fading(star, peers, a, z):
    """What was seen from a to z, and in the like stretches: the same time of year, in every other year there is."""
    a, z = a - 2, max(z, a + 10) + 2
    nights_then = int(((star[0] >= a) & (star[0] <= z)).sum())
    others = [k * YEAR + shift for k in range(-12, 13) if k for shift in (-SEASON, 0, SEASON)]

    def like(one, rest):
        need = max(3, ((one[0] >= a) & (one[0] <= z)).sum() / 2)
        return [beside(one, rest, a + d, z + d) for d in others if ((one[0] >= a + d) & (one[0] <= z + d)).sum() >= need]
    own = [x for x in like(star, peers) if x is not None]
    there = beside(star, peers, a, z)
    if there is None or len(own) < 3:
        return {"nights": nights_then, "ground_depth": None, "like_stretches": len(own)}
    usual = float(np.median(own))
    depth = there - usual
    theirs = []
    for k, p in enumerate(peers):
        rest = peers[:k] + peers[k + 1:]
        got = [x for x in like(p, rest) if x is not None]
        then = beside(p, rest, a, z)
        if len(got) >= 3:
            theirs += list(np.array(got + ([] if then is None else [then])) - np.median(got))
    return {"nights": nights_then, "ground_depth": round(depth, 3), "usual_spread": round(1.4826 * float(np.median(np.abs(np.array(own) - usual))), 3),
            "like_stretches": len(own), "as_deep": sum(bool(x - usual >= depth) for x in own),
            "neighbours_stretches": len(theirs), "neighbours_as_deep": sum(bool(x >= depth) for x in theirs)}


def rhythm(curve):
    """The strongest repeat: its days, its share of the spread, how far it swings, how much of that each half of the
    nights shows apart, and the days at which the nights' own spacing repeats most."""
    from astropy.timeseries import LombScargle
    t, y = curve[0], curve[1] - np.median(curve[1])
    power = LombScargle(t, y).power(RATES, method="fast")
    best = float(RATES[power.argmax()])

    def swing(t, y):
        wave = np.linalg.lstsq(np.stack([np.ones(len(t)), np.sin(2 * np.pi * best * t), np.cos(2 * np.pi * best * t)], 1), y, rcond=None)[0]
        return round(float(np.hypot(wave[1], wave[2])), 4), round(float(np.degrees(np.arctan2(wave[1], wave[2])) % 360))
    spacing = LombScargle(t, np.ones(len(t)), fit_mean=False, center_data=False).power(RATES, method="fast")
    half = len(t) // 2
    return {"days": round(1 / best, 2), "share": round(float(power.max()), 3), "half_swing": swing(t, y)[0],
            "each_half_swing_and_phase": [swing(t[:half], y[:half]), swing(t[half:], y[half:])],
            "spacing_days": round(1 / float(RATES[spacing.argmax()]), 1), "spacing_share_there": round(float(spacing[power.argmax()]), 3)}


def main():
    from asassnV3 import Client
    client = Client()
    ranked = json.loads((OUT / "ranked.json").read_text(encoding="utf-8"))
    out = []
    for s in [s for s in ranked if s["group"] == "recorded while dim" and not (s["vsx"] or s["ogle"])]:
        g, colour = float(s["phot_g_mean_mag"]), float(s["phot_bp_mean_mag"]) - float(s["phot_rp_mean_mag"])
        like = around(s, 0.4, f"AND phot_g_mean_mag BETWEEN {g - 0.3} AND {g + 0.3} AND bp_rp BETWEEN {colour - 0.3} AND {colour + 0.3} "
                              "AND phot_variable_flag <> 'VARIABLE'")
        star = nights(s["source_id"], client)
        peers = [p for p in (nights(r["source_id"], client) for r in like[:PEERS + 1] if r["source_id"] != s["source_id"]) if p is not None]
        row = {"source_id": s["source_id"], "nights": len(star[0]), "peers": len(peers), "share_8_16_arcsec": [share(s, 8), share(s, 16)], "fadings": [],
               "repeat": rhythm(star), "peers_repeat": [rhythm(p) for p in peers]}
        for a, z, depth in s["event"]["runs_like_it"]:
            row["fadings"].append({"first_mjd": a, "last_mjd": z, "gaia_depth": depth, **fading(star, peers, a, z)})
        out.append(row)
        print(json.dumps(row), flush=True)
    (OUT / "ground.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
