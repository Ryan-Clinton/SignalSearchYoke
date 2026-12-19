"""Do the ranked Gaia stars fade from the ground too? ASAS-SN's light curves of
each, against neighbours of like brightness and colour (docs/gaia-census.md).

    python tools/gaia_ground.py         needs asassnV3 and pandas besides numpy and requests

ASAS-SN measures a star every night or two through 8 arcsecond pixels, so a
faint star is measured with its neighbours' light, which makes a fading look
shallower by the share of the light that is not the star's. `share` gives that
from Gaia's own list, within 8 and 16 arcseconds. Each night is one value, after
every camera, field and band has been set to its own median; the neighbours'
median is taken off, and the star's spread over stretches as long as the fading
says how far to trust it.
"""
import csv
import io
import json
from pathlib import Path

import numpy as np
import requests

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
PEERS = 12
ERROR = 0.15
LEAST = 60                      # good measurements of one camera, field and band
PERIODS = np.arange(1 / 1500, 0.9, 1 / 12000)


def ask(query):
    reply = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=120)
    reply.raise_for_status()
    return list(csv.DictReader(io.StringIO(reply.text)))


def around(star, degrees, more=""):
    here = f"POINT('ICRS',{star['ra']},{star['dec']})"
    return ask(f"SELECT TOP 500 source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',ra,dec),{here}) AS sep FROM gaiadr4.gaia_source "
               f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{star['ra']},{star['dec']},{degrees}))=1 {more} ORDER BY sep")


def share(star, arcsec):
    light = {r["source_id"]: 10 ** (-0.4 * float(r["phot_g_mean_mag"])) for r in around(star, arcsec / 3600) if r["phot_g_mean_mag"]}
    return round(light[star["source_id"]] / sum(light.values()), 2)


def nights(source_id, client):
    """(nights, magnitudes from the usual) of one star, or None where ASAS-SN hasn't enough."""
    import pandas as pd
    path = OUT / "ground" / f"{source_id}.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            got = client.star_lc(f"gaia:{source_id}")
        except Exception as e:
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
            fine = off.abs() < 5 * 1.4826 * off.abs().median()
            parts.append(pd.DataFrame({"night": np.floor(x.bjd[fine] - 2400000.5), "off": off[fine]}))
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
    """(depth, the usual spread over stretches as long) from a to z; the depth is None where there are too few nights."""
    long = max(z - a, 10)
    usual = [beside(star, peers, t, t + long) for t in np.arange(star[0].min(), star[0].max(), long)]
    usual = np.array([u for u in usual if u is not None])
    there = beside(star, peers, a - 2, z + 2)
    spread = 1.4826 * float(np.median(np.abs(usual - np.median(usual))))
    return (None if there is None else round(there - float(np.median(usual)), 3)), round(spread, 3)


def rhythm(curve):
    """(days, share of the spread) of the strongest repeat."""
    t, y = curve[0], curve[1] - np.median(curve[1])
    power = np.array([abs(np.sum(y * np.exp(-2j * np.pi * f * t))) ** 2 for f in PERIODS]) * 2 / len(y) / np.sum(y * y)
    return round(1 / PERIODS[power.argmax()], 2), round(float(power.max()), 3)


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
            there, spread = fading(star, peers, a, z)
            row["fadings"].append({"first_mjd": a, "last_mjd": z, "gaia_depth": depth, "ground_depth": there, "usual_spread": spread})
        out.append(row)
        print(json.dumps(row), flush=True)
    (OUT / "ground.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
