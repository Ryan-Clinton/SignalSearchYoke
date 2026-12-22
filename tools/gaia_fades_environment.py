"""Did Gaia find hidden neighbours round the stars of the short fades? Its own search of the images about each star (DR4 GaiaSourceEnvironment).

    python tools/gaia_fades_environment.py      data/analysis/gaia_overlap/fades/environment.json

DR4 fits each star out of its images and searches what is left for sources the catalogue lacked; each found is listed with the star it was
found about (`parent_source_id`), how far from it and how bright. A neighbour near enough to share a star's window can make a fade that is
not the star's, the more so the brighter it is. For each star in bands.json: the neighbours Gaia found about it, the nearest and the brightest
within NEAR arcseconds, with their magnitudes beside the star's, and the parent's environment flag. The row Gaia marks matched_to_parent is
the star itself found again (its magnitude the star's, within a few of the distance's units of it), and is left out; the distances are read
as milliarcseconds, which is what makes the star's own row fall within a few of it, and are given here in arcseconds. Said by the colours' verdict and, for the
inconclusive fades, by whether Gaia's variability processing set their detectors aside (flags.json), so that the groups can be set side by side.
A star Gaia did not search has no entry, which is not the same as no neighbour.
Gaia searched few stars so; for every star it gives, in AllSourceAstrometry, how many of its passes it matched, how many of them it judged blended
with another source and how many had more than one peak in the image: shares that can be set side by side for every group.
"""
import collections
import json
from concurrent.futures import ThreadPoolExecutor

import fsspec
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from gaia_curves import address, blocks, bulk_folders
from gaia_fades_period import HERE

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Source_environment/GaiaSourceEnvironment/"
ASTROMETRY = "https://cdn.gea.esac.esa.int/Gaia/gdr4/All-source/AllSourceAstrometry/"
COUNTS = ["matched_transits", "blended_transits", "matched_multi_peak_transits", "blended", "astrometric_excess_noise"]
COLUMNS = ["source_id", "parent_source_id", "distance_to_parent_source", "phot_g_mean_mag", "matched", "parent_env_flag", "matched_to_parent"]
NEAR = 2.0                      # arcseconds: within a G window's narrow side, about 0.35 by 2.1 arcseconds, either way


def found(stars):
    """{star: [rows of neighbours found about it]} for the stars given, each region's files read once."""
    folders = bulk_folders(BASE)
    regions = collections.defaultdict(set)
    for s in stars:
        regions[max((r for r in folders if address(int(s)).startswith(r)), key=len)].add(int(s))
    out = collections.defaultdict(list)
    for n, (region, wanted) in enumerate(sorted(regions.items()), 1):
        for path in folders[region]:
            with fsspec.open(BASE + path, block_size=2 ** 22).open() as f:
                t = pq.read_table(f, columns=COLUMNS)
            t = t.filter(pc.is_in(t["parent_source_id"], value_set=pa.array(sorted(wanted), type="int64")))
            for row in t.to_pylist():
                out[str(row["parent_source_id"])].append(row)
        print(f"{n} of {len(regions)} regions", flush=True)
    return out


def counts(stars):
    """{star: Gaia's own counts of its passes, and how many it judged blended or with more than one peak (AllSourceAstrometry)}."""
    folders = bulk_folders(ASTROMETRY)

    def one(s):
        for b in blocks(int(s), folders, COUNTS, ASTROMETRY):
            b = b.filter(pc.equal(b["source_id"], int(s)))
            if b.num_rows:
                return s, {c: b[c][0].as_py() for c in COUNTS}
        return s, None
    with ThreadPoolExecutor(8) as pool:
        return dict(pool.map(one, stars))


def main():
    bands = json.loads((HERE / "bands.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    flags = json.loads((HERE / "flags.json").read_text(encoding="utf-8")) if (HERE / "flags.json").exists() else {}
    near = found([s for s in bands if s in stars])
    passes = counts([s for s in bands if s in stars])
    out = {}
    for s in (s for s in bands if s in stars):
        rows = [{**r, "distance_to_parent_source": r["distance_to_parent_source"] / 1000 if r["distance_to_parent_source"] is not None else None}
                for r in near.get(s, []) if r["source_id"] != int(s) and not r["matched_to_parent"]]
        close = [r for r in rows if r["distance_to_parent_source"] is not None and r["distance_to_parent_source"] <= NEAR]
        g = stars[s].get("g") or stars[s].get("phot_g_mean_mag")
        out[s] = {"colours": bands[s]["verdict"], "star G": g, "searched": s in near, "neighbours": len(rows), f"within {NEAR}\"": len(close),
                  "nearest": min(([round(r["distance_to_parent_source"], 4), r["phot_g_mean_mag"]] for r in rows if r["distance_to_parent_source"] is not None), default=None),
                  "brightest within": min(([r["phot_g_mean_mag"], round(r["distance_to_parent_source"], 4)] for r in close if r["phot_g_mean_mag"] is not None), default=None),
                  "env flag": sorted({r["parent_env_flag"] for r in near.get(s, []) if r["parent_env_flag"] is not None})}
        if passes.get(s):
            out[s]["passes"] = passes[s]
        f = flags.get(s, {})
        if f.get("fade passes") and f.get("other passes"):
            drop = f["fade passes"]["G detectors kept"] - f["other passes"]["G detectors kept"]
            out[s]["detectors"] = "set aside" if drop < -0.15 or f["fade passes"]["few G kept"] >= 0.5 else "kept"
    (HERE / "environment.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    groups = collections.defaultdict(list)
    for v in out.values():
        groups[v["colours"] + (f", detectors {v['detectors']}" if v["colours"] == "inconclusive" and "detectors" in v else "")].append(v)
    for g, vs in sorted(groups.items()):
        share = [v["passes"]["blended_transits"] / v["passes"]["matched_transits"] for v in vs if v.get("passes") and v["passes"]["matched_transits"]]
        peaks = [v["passes"]["matched_multi_peak_transits"] / v["passes"]["matched_transits"] for v in vs if v.get("passes") and v["passes"]["matched_transits"]]
        if share:
            print(f"{g}: passes Gaia judged blended, median share {np.median(share):.3f}, stars over a tenth {np.mean(np.array(share) > 0.1):.3f}; "
                  f"with more than one peak, median {np.median(peaks):.3f}, over a tenth {np.mean(np.array(peaks) > 0.1):.3f}")
        searched = [v for v in vs if v["searched"]]
        print(f"{g}: {len(vs)} stars, {len(searched)} searched by Gaia; a neighbour found {sum(v['neighbours'] > 0 for v in searched)}, "
              f"within {NEAR}\" {sum(v[f'within {NEAR}' + chr(34)] > 0 for v in searched)}" + (f" ({np.mean([v[f'within {NEAR}' + chr(34)] > 0 for v in searched]):.3f})" if searched else ""))


if __name__ == "__main__":
    main()
