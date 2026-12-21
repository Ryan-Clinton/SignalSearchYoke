"""Light curves from TESS's own images, for the stars it watched that MIT's quick-look light curves leave out.

    python tools/gaia_tess_images.py [WORKERS] [SOURCE_ID ...]      adds to data/analysis/gaia_overlap/fades/tess.json
    python tools/gaia_tess_images.py check                          the same on stars that do have a light curve: are the dips it shows found, and others not?
    python tools/gaia_tess_images.py planted                        dips put into the images themselves, in sectors not used to choose LEAST: how many are found

The light of the 3 by 3 pixels round the star (63 arcseconds) less the sky, the sky being the middle of the faintest fifth of the pixels 5 to 11 across. Moments when the sky is
bright or changing fast are left out: light scattered from the Earth makes false dips. What still goes with the sky is taken out by a straight line. Slow changes are taken out by the middle of two days.
So much sky is in it that a dip here is a lead, to be looked at in the pixels (tools/gaia_tess_pixels.py), and its depth is the depth of all the light in those pixels.
"""
import json
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_fades_period import HERE
from gaia_tess import EDGE, trusted, watch
from gaia_tess_pixels import cutout

BRIGHT = 6.0                    # times the sky's usual scatter above its middle: left out
SLOW = 1.0                      # days either side, for the slow changes
CHECKED = 12                    # stars with a light curve, half with dips
LEAST = 0.04                    # magnitudes: shallower dips from the images are not used (gaia_tess_period.IMAGES), chosen on the CHECKED stars
PLANTED = 60                    # sectors, of stars not among the CHECKED, three dips in each


def light(t, images, where, x):
    """(times, magnitudes from the usual, the same with slow changes out) of the star in the images."""
    px, py = (int(round(float(v))) for v in where.all_world2pix(x["ra"], x["dec"], 0))
    n = images.shape[1]
    if not (1 <= px < n - 1 and 1 <= py < n - 1):
        return None
    flat = images.reshape(len(t), -1)
    far = np.ones((n, n), bool)
    far[max(py - 2, 0):py + 3, max(px - 2, 0):px + 3] = False
    far = far.ravel() & (np.median(flat, 0) <= np.quantile(np.median(flat, 0)[far.ravel()], 0.2))
    sky = np.median(flat[:, far], 1)
    star = images[:, py - 1:py + 2, px - 1:px + 2].sum((1, 2)) - 9 * sky
    middle = np.median(sky)
    usual = 1.4826 * np.median(np.abs(sky - middle))
    jump = np.abs(np.gradient(sky)) / np.gradient(t)
    k = (sky < middle + BRIGHT * usual) & (jump < 10 * np.median(jump)) & (star > 0)
    if k.sum() < 100:
        return None
    t, star, sky = t[k], star[k], sky[k]
    off = -2.5 * np.log10(star / np.median(star))
    a = np.column_stack([np.ones(len(t)), (sky - sky.mean()) / (sky.std() or 1)])
    near = np.abs(off - np.median(off)) < 3 * 1.4826 * np.median(np.abs(off - np.median(off))) + 1e-6          # a dip has no say in the line
    off = off - a[:, 1] * np.linalg.lstsq(a[near], off[near], rcond=None)[0][1]
    off -= np.median(off)
    low, high = np.searchsorted(t, t - SLOW), np.searchsorted(t, t + SLOW)
    return t, off, off - np.array([np.median(off[i:j]) for i, j in zip(low, high)])


def one(job):
    """(star, what each sector shows or None where it has nothing to show, the sectors that did not answer)."""
    x, sectors = job
    out, failed = {}, []
    for sector in sectors:
        for _ in range(4):
            try:
                t, images, where = cutout(x["source_id"], sector, x)
                got = light(t, images, where, x)
                if got:
                    np.savez_compressed(HERE / "tess" / "images" / f"{x['source_id']}-{sector:04d}.npz", t=got[0], raw=got[1], flat=got[2])
                    out[sector] = watch(sector, got)
                else:
                    out[sector] = None
                break
            except (requests.RequestException, OSError, zipfile.BadZipFile, ValueError) as e:
                wrong = e
        else:
            print(f"  {x['source_id']} sector {sector}: {type(wrong).__name__} {wrong}"[:150], flush=True)
            failed.append(sector)
    return x["source_id"], out, failed


def plant(t, images, where, x, dips):
    """The images with dips of (middle, magnitudes, days long) put into the star's 3 by 3 pixels, in the shape the star's light has there."""
    px, py = (int(round(float(v))) for v in where.all_world2pix(x["ra"], x["dec"], 0))
    sky = np.median(np.sort(images.reshape(len(t), -1), 1)[:, :images[0].size // 5], 1)
    own = np.clip(np.median(images[:, py - 1:py + 2, px - 1:px + 2] - sky[:, None, None], 0), 0, None)
    lost = np.zeros(len(t))
    for middle, depth, long in dips:
        lost = np.maximum(lost, (1 - 10 ** (-0.4 * depth)) * (np.abs(t - middle) < long / 2))
    out = images.copy()
    out[:, py - 1:py + 2, px - 1:px + 2] -= lost[:, None, None] * own
    return out


def planted(stars, checked, seed=3):
    """Of dips put into the images: how many are found, by depth and length, and how many dips the same sectors show without them."""
    r = np.random.default_rng(seed)
    have = sorted((p.stem.split("-")[0], int(p.stem.split("-")[1])) for p in (HERE / "tess" / "pixels").glob("*-*.fits"))
    have = [h for h in have if h[0] in stars and h[0] not in checked]
    rows, before, days = [], [], 0.0
    for i in r.permutation(len(have))[:PLANTED]:
        s, sector = have[i]
        try:
            t, images, where = cutout(s, sector, stars[s])
            base = light(t, images, where, stars[s])
        except (OSError, ValueError):
            continue
        if not base:
            continue
        old = [d for d in sure(watch(sector, base) or {"dips": []}) if d["depth"] >= LEAST]
        before += old
        days += float(np.ptp(t))
        spots = np.linspace(t[0] + 2, t[-1] - 2, 3) + r.uniform(-1, 1, 3)
        dips = [(m, float(r.choice([0.02, 0.04, 0.06, 0.1, 0.2])), float(r.choice([3, 6, 12, 24])) / 24) for m in spots
                if not any(abs(m - d["mjd"]) < 1 for d in old)]
        got = light(t, plant(t, images, where, stars[s], dips), where, stars[s])
        found = sure(watch(sector, got) or {"dips": []}) if got else []
        kept = base[0]
        for m, depth, long in dips:
            near = [d for d in found if abs(d["mjd"] - m) < max(long / 2, 0.15) and d["depth"] >= LEAST]
            hours = np.arange(m - long / 2, m + long / 2, 1 / 24) + 1 / 48
            watched = np.mean([np.any(np.abs(kept - h) < 1 / 48) for h in hours]) >= 0.8 and \
                np.all([np.any(np.abs(kept - e) < 0.1) for e in np.arange(m - long / 2 - EDGE, m + long / 2 + EDGE, 0.1)])
            rows.append((depth, long, bool(near), near[0]["depth"] if near else None, bool(watched)))
    print(f"{len(rows)} dips put into {days:.0f} days of images; without them, {len(before)} dips of {LEAST} or more were seen "
          f"({len(before) / max(days, 1) * 100:.1f} a hundred days)")
    print(f"{sum(x[4] for x in rows)} of them were watched whole, with no gap within {EDGE} days (a dip beside a gap is not used); of those:")
    for depth in sorted({x[0] for x in rows}):
        some = [x for x in rows if x[0] == depth and x[4]]
        print(f"  {depth:.2f} mag: found {sum(x[2] for x in some)} of {len(some)}; " + ", ".join(
            f"{long * 24:.0f} h {sum(x[2] for x in some if x[1] == long)}/{sum(x[1] == long for x in some)}" for long in sorted({x[1] for x in some}))
            + (f"; depth found {np.median([x[3] for x in some if x[2]]):.3f}" if any(x[2] for x in some) else ""))
    return rows


def sure(w):
    return [d for d in w["dips"] if trusted(d) and not d["beside a gap"]]


def main(args):
    workers = next((int(a) for a in args if len(a) < 3 and a.isdigit()), 4)
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    path = HERE / "tess.json"
    seen = json.loads(path.read_text(encoding="utf-8"))
    (HERE / "tess" / "images").mkdir(parents=True, exist_ok=True)
    names = [a for a in args if len(a) > 9]
    have = [s for s, v in sorted(seen.items()) if v["watched"] and not v.get("from images")]
    some = [s for s in have if any(sure(w) for w in seen[s]["watched"])][:CHECKED // 2] + [s for s in have if not any(sure(w) for w in seen[s]["watched"])][:CHECKED // 2]
    if "planted" in args:
        return planted(stars, set(some))
    if "check" in args:
        jobs = [(stars[s], sorted(w["sector"] for w in seen[s]["watched"] if w)[:4]) for s in some]
    else:
        jobs = [(stars[s], v["sectors that covered it"]) for s, v in seen.items()                 # a sector that did not answer is asked again
                if s in names or not names and v["sectors that covered it"] and (not v["watched"] or v.get("sectors that did not answer"))]
    found = missed = extra = 0
    with ThreadPoolExecutor(workers) as pool:
        for s, got, failed in pool.map(one, jobs):
            shown = [w for w in got.values() if w]
            if "check" in args:
                for w in shown:
                    true = [d for v in seen[s]["watched"] if v["sector"] == w["sector"] for d in sure(v)]
                    here = [d for d in true if any(abs(d["mjd"] - e["mjd"]) < 0.3 for e in w["dips"])]
                    new = [d for d in sure(w) if not any(abs(d["mjd"] - e["mjd"]) < 0.5 for v in seen[s]["watched"] for e in v["dips"])]
                    found, missed, extra = found + len(here), missed + len(true) - len(here), extra + len(new)
                    print(f"{s} sector {w['sector']}: {len(here)} of {len(true)} dips; others {[(d['mjd'], d['depth'], d['hours']) for d in new][:5]}; could see {w['least depth seen']}", flush=True)
                continue
            seen[s]["watched"], seen[s]["from images"], seen[s]["sectors that did not answer"] = sorted(shown, key=lambda w: w["sector"]), True, failed
            path.write_text(json.dumps(seen, indent=1), encoding="utf-8")
            days = sum(w["days measured"] for w in shown)
            print(f"{s}: {len(shown)} of {len(seen[s]['sectors that covered it'])} sectors, {days:.0f} days; " + ("; ".join(f"MJD {d['mjd']} {d['depth']:.3f} mag {d['hours']} h" for w in shown for d in sure(w)) or "no dip"), flush=True)
    if "check" in args:
        print(f"{found} dips found, {missed} missed, {extra} that the light curves do not show")


if __name__ == "__main__":
    main(sys.argv[1:])
