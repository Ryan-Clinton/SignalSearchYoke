"""How often would the pixel check name a star whose neighbour did the eclipsing? Eclipses put into the real TESS cutouts, and the check run again.

    python tools/gaia_tess_inject.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_inject.json, for stars tess_pixels.json calls "the star itself"

`gaia_tess_pixels.py` takes a star's image in TESS as round. Here the eclipses are drawn with TESS's measured image of a star at that place on the chip
(the published models, as the TESS_PRF package reads them from MAST), which is not round, so the test does not share the check's own assumption. For each
star and each sector the check used, its real eclipses are moved a part of the way round the orbit, to where none is; the same light the real eclipses lose
is then taken from each neighbour within NEAR pixels in turn (no more than SHARE of its own), and from the star itself as the control. The check is run on
the cutout so changed, with the same list of Gaia's stars, and its answer kept: whether the star is still among those that could be it, whether it alone is,
and whether the neighbour is. A star the check names wrongly in the cutouts it was judged from says by how much its "the star itself" can be trusted.
"""
import json
import sys
import time

import numpy as np

from gaia_fades_period import HERE
from gaia_ground import around
from gaia_tess_pixels import PIXEL, SIZE, ask_places, barycentric, cutout, missing, possible, whose

NEAR = 3.0                      # pixels from the star: farther neighbours are told apart by the check easily
NEIGHBOURS = 6                  # the nearest, of those that could give the light
SHARE = 0.9                     # of a neighbour's light it may lose
AWAY = (0.25, 0.35, 0.65, 0.75, 0.15, 0.85)      # of the way round: the first leaving no real eclipse within CLEAR lengths is used
CLEAR = 2.0


def shape(path, x, y, sector):
    """TESS's measured image of a star at (x, y) in the cutout: the share of its light in each pixel."""
    import PRF
    from astropy.io import fits
    with fits.open(path) as f:
        cam, ccd, col, row = f[0].header["CAMERA"], f[0].header["CCD"], f[1].header["1CRV4P"], f[1].header["2CRV4P"]
    key = (cam, ccd, sector < 4, round(col + x, -1), round(row + y, -1))
    for wait in (0, 10, 60):                      # MAST's file list now and then comes back short, and the model cannot be put together
        if key in shape.kept:
            break
        time.sleep(wait)
        try:
            shape.kept[key] = PRF.TESS_PRF(cam, ccd, sector, col + x, row + y)
        except (ValueError, IndexError, OSError):
            if wait == 60:
                raise
    return shape.kept[key].locate(x, y, (SIZE, SIZE))


shape.kept = {}


def taken(t, light, middles, long, counts, at):
    """The cutout with `counts` of light taken, in the image `at`, through eclipses of `long` days centred on `middles` (box-shaped)."""
    inside = np.zeros(len(t), bool)
    for m in middles:
        inside |= np.abs(t - m) < long / 2
    return light - inside[:, None, None] * counts * at[None]


def one(s, got, sectors, x, order, places):
    period, long = got["period"], got["length"]
    real = [got["middle"] + e["turn"] * period for e in got["eclipses"]]
    out = {}
    for sector in sectors:
        try:
            t, light, where = cutout(s, int(sector), x)
        except Exception as e:                                         # a cutout not kept and not to be had: that sector is left out, and said
            print(f"  {s} sector {sector}: {type(e).__name__} {e}"[:160], flush=True)
            continue
        t = t + barycentric(s, int(sector), x)(t)
        mine = [m for m in real if t[0] < m < t[-1]]
        lost = missing(t, light, mine, long)
        if not lost:
            continue
        stars = []
        for r in order:
            p = places[r["source_id"]]
            px, py = where.all_world2pix(float(p["ra"]), float(p["dec"]), 0)
            red = float(p["phot_rp_mean_mag"] or p["phot_g_mean_mag"])
            stars.append((r["source_id"], float(px), float(py), 10 ** (-0.4 * (red - 10))))
        before = whose(*lost[:3], stars)
        # counts lost through the whole of the star's image: the missing light in the cutout, over the share of the image inside it; and TESS's counts
        # for a star of light 1, from the share of its light the check found lost
        amount = float(lost[0].sum()) / max(float(np.sum(shape(HERE / "tess" / "pixels" / f"{s}-{int(sector):04d}.fits", *stars[0][1:3], int(sector)))), 1e-6)
        share = before["each"][s]["share of its light lost"]
        if share <= 0:
            continue
        scale = amount / (share * stars[0][3])
        shift = next((a for a in AWAY if all(np.abs(((m + a * period) - np.array(real) + period / 2) % period - period / 2).min() > CLEAR * long for m in mine)), None)
        if shift is None:
            continue
        fake = [m + shift * period for m in mine]
        fake = [m for m in fake if t[0] + long < m < t[-1] - long] or [m - period for m in fake if t[0] + long < m - period < t[-1] - long]
        if not fake:
            continue
        near = sorted((np.hypot(px - stars[0][1], py - stars[0][2]), name, px, py, f) for name, px, py, f in stars[1:])
        near = [n for n in near if n[0] < NEAR and 0 <= n[2] < SIZE and 0 <= n[3] < SIZE][:NEIGHBOURS]
        tries = {}
        for d, name, px, py, f in [(0.0, s, *stars[0][1:])] + near:
            counts = min(amount, SHARE * scale * f) if name != s else amount
            path = HERE / "tess" / "pixels" / f"{s}-{int(sector):04d}.fits"
            changed = taken(t, light, fake, long, counts, shape(path, px, py, int(sector)))
            again = missing(t, changed, fake, long)
            if not again:
                continue
            said = whose(*again[:3], stars)
            could = possible(said["each"])
            tries[name] = {"pixels from the star": round(float(d), 2), "share of its light taken": round(counts / (scale * f), 3), "could be it": could,
                           "the star among them": s in could, "the star alone": could == [s], "the one dimmed among them": name in could}
        out[sector] = {"moved round by": shift, "eclipses": len(fake), "tries": tries}
    return out


def main(names):
    pixels = json.loads((HERE / "tess_pixels.json").read_text(encoding="utf-8"))
    timed = json.loads((HERE / "tess_times.json").read_text(encoding="utf-8"))
    known = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    path = HERE / "tess_inject.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() and names else {}
    for s, v in pixels.items():
        if v.get("could be it") != [s] or (names and s not in names) or s not in timed:
            continue
        x = known[s]
        near = [r for r in around(x, 1.6 * SIZE * PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
        places = {r["source_id"]: r for r in ask_places([r["source_id"] for r in near])}
        order = sorted(near, key=lambda r: r["source_id"] != s)
        out[s] = one(s, timed[s], list(v["sectors"])[-2:], x, order, places)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        for sector, w in out[s].items():
            for name, r in w["tries"].items():
                print(f"{s} sector {sector}: {'itself' if name == s else name}, {r['pixels from the star']} px, {r['share of its light taken']} of its light: "
                      f"could be {r['could be it']}{'  WRONGLY THE STAR ALONE' if name != s and r['the star alone'] else ''}", flush=True)
    tries = [(s, n, r) for s, w in out.items() for v in w.values() for n, r in v["tries"].items()]
    mine, theirs = [r for s, n, r in tries if n == s], [r for s, n, r in tries if n != s]
    print(f"the star dimmed: {len(mine)} tries, named among those that could be it in {sum(r['the star among them'] for r in mine)}, alone in {sum(r['the star alone'] for r in mine)}")
    print(f"a neighbour within {NEAR} pixels dimmed: {len(theirs)} tries, the star still among them in {sum(r['the star among them'] for r in theirs)}, "
          f"the star alone (wrong) in {sum(r['the star alone'] for r in theirs)}, the neighbour among them in {sum(r['the one dimmed among them'] for r in theirs)}")


if __name__ == "__main__":
    main(sys.argv[1:])
