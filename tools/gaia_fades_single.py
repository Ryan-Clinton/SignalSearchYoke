"""The stars whose fades Gaia measured only once each: did another survey see them too?

    python tools/gaia_fades_single.py      data/analysis/gaia_overlap/fades/single.json; keeps every answer

One measurement may be a fault, so `gaia_fades.py rank` calls these fades unconfirmed, and no search for a period is made from them. But that is where most real
dips are lost (`gaia_inject.py run`), and a star that fades once is no less worth a look for it. Each fade is looked for in ASAS-SN and ZTF at the same
moment: "seen" if a good measurement within a day is down by half the depth or more, "not seen" if one within two hours rules that out, "no measurement"
otherwise. The queue is by what speaks for the fade, then its depth. How easy a star is to watch has no part in it.
"""
import collections
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from gaia_eclipse import measurements
from gaia_fades_bands import ARTEFACT, SUPPORTED, colours, share, verdict, with_the_scan
from gaia_fades_period import HERE, OUT
from gaia_ground import UsedUp
from gaia_rare import ztf

DAY, MOMENT = 1.0, 1 / 12


def looked_for(fade, series):
    """{survey: "seen", "not seen" or "no measurement"} for one fade; series: {survey: (times, magnitudes from the usual, errors)}."""
    at, out = float(np.mean(fade["mjd"])), {}
    for name, (t, off, error) in series.items():
        near, then = np.abs(t - at) < DAY, np.abs(t - at) < MOMENT
        half, error = fade["depth"] / 2, np.maximum(error, 0.01)
        down = near & (off >= half) & (off > 3 * error)
        # seen only if the nights about it are not as faint by themselves: one bad image is not a fade
        out[name] = "seen" if down.sum() >= 2 or (down & then).any() else "not seen" if (then & (off + 2 * error < half)).any() else "no measurement"
    return out


def one(x, full):
    import pyarrow.parquet as pq
    star, series = x["source_id"], {}
    for name, call in (("ASAS-SN", lambda: measurements(int(star), errors=True)), ("ZTF", lambda: ztf(star, at=(x["ra"], x["dec"])))):
        if name == "ASAS-SN" and full and not (OUT / "ground" / f"{star}.csv").exists():
            return None
        try:
            got = [np.asarray(c, float) for c in call()[:3]]
        except UsedUp as e:
            full.append(str(e))
            return None
        except (Exception, SystemExit):                        # a survey that does not have the star
            continue
        if len(got[0]):
            series[name] = got
    d = pq.read_table(HERE / "curves" / f"{star}.parquet", columns=["g_mag", "g_n_obs", "bp_mag", "rp_mag"])
    g, many, blue, red = (d[c].to_numpy(zero_copy_only=False).astype(float) for c in d.column_names)
    k, deepest = np.isfinite(g) & (many >= 6), max(f["depth"] for f in x["fades"])
    light = share(g[k], (blue[k], red[k]), deepest)
    return {"G": round(x["phot_g_mean_mag"], 2), "depth": deepest, "fades": [{"mjd": f["mjd"][0], "depth": f["depth"], **looked_for(f, series)} for f in x["fades"]],
            "colours": colours(light[3]) if light else "not measured", "verdict": verdict(*light[:2], light[3]) if light else "inconclusive", "surveys": sorted(series)}


def standing(v):
    """What speaks for a star's fades, the best first."""
    said = [f.get(s) for f in v["fades"] for s in ("ASAS-SN", "ZTF")]
    if v["verdict"] == ARTEFACT or v["goes with the scan"]:
        return "likely artefact"
    return "seen by another survey" if "seen" in said else "not seen by another survey" if "not seen" in said else "no other measurement, all bands" if v["verdict"] == SUPPORTED else "no other measurement"


def main():
    stars = [x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if x["fades"] and not any(f["confirmed"] for f in x["fades"]) and "jumps" not in x["kind"]]
    path, full = HERE / "single.json", []
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    left = [x for x in stars if x["source_id"] not in done]
    with ThreadPoolExecutor(3) as pool:
        for n, (x, got) in enumerate(zip(left, pool.map(lambda x: one(x, full), left)), 1):
            if got:
                done[x["source_id"]] = got
            if n % 20 == 0 or n == len(left):
                path.write_text(json.dumps(done, indent=1), encoding="utf-8")
                print(f"{n} of {len(left)} stars, {len(done)} answered", flush=True)
    scan = with_the_scan([x["source_id"] for x in stars])
    order = ["seen by another survey", "no other measurement, all bands", "no other measurement", "not seen by another survey", "likely artefact"]
    done = {s: {**v, "goes with the scan": s in scan} for s, v in done.items()}
    done = {s: {**v, "standing": standing(v)} for s, v in done.items()}
    done = dict(sorted(done.items(), key=lambda a: (order.index(a[1]["standing"]), -a[1]["depth"])))
    path.write_text(json.dumps(done, indent=1), encoding="utf-8")
    print(f"{len(done)} of {len(stars)}: {dict(collections.Counter(v['standing'] for v in done.values()))}")
    if full:
        raise SystemExit(f"{len(stars) - len(done)} wait for ASAS-SN's next day")


if __name__ == "__main__":
    main()
