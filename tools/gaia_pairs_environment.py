"""Faint things beside a star: do the 1,694 eclipsing pairs not in VSX more often have a neighbour Gaia found hidden beside them than pairs in VSX? (S9)

    .venv-gaia\\Scripts\\python tools/gaia_pairs_environment.py      data/analysis/gaia_overlap/north/pairs_environment.json

DR4's search of its images about each star (GaiaSourceEnvironment, read as `gaia_fades_environment.found` reads it) lists sources the catalogue
lacked. A neighbour within a window's reach can put eclipses on a star that are not its own; a list built from the star's own surveys may have
missed such a pair, or caught it. The test, fixed before any of these stars' environments are read (22 December 2026):

- **The groups:** the 1,694 unlisted pairs (strange_pairs.json), and 2,000 of the northern pairs in VSX drawn at random (seed 1) from picked.json.
- **For each star:** whether Gaia searched it (any row about it), and a neighbour within NEAR (2 arcseconds) not the star itself.
- **The test:** of those Gaia searched in each group, the share with such a neighbour, compared by Fisher's exact test. **More in the unlisted**
  if their share is higher with p under 0.01; **fewer** the other way; **alike** otherwise. Which stars have a neighbour is listed whatever the
  verdict: each is a pair whose eclipses may be the neighbour's.
"""
import json
import random

from gaia_fades_environment import NEAR, found
import gaia_north

HERE = gaia_north.HERE
CONTROL = 2000


def main():
    from scipy.stats import fisher_exact
    unlisted = [r["source_id"] for r in json.loads((HERE / "strange_pairs.json").read_text(encoding="utf-8"))["stars"]]
    listed = sorted(x["source_id"] for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"] if x["vsx"])
    control = random.Random(1).sample(listed, CONTROL)
    near = found(unlisted + control)
    out = {}
    for name, group in (("unlisted", unlisted), ("in VSX", control)):
        each = {}
        for s in group:
            if s not in near:
                continue
            rows = [r for r in near[s] if r["source_id"] != int(s) and not r["matched_to_parent"] and r["distance_to_parent_source"] is not None
                    and r["distance_to_parent_source"] / 1000 <= NEAR]
            each[s] = [{"source_id": str(r["source_id"]), "arcsec": round(r["distance_to_parent_source"] / 1000, 2), "G": r["phot_g_mean_mag"]} for r in rows]
        out[name] = {"stars": len(group), "searched": len(each), "with a neighbour": sum(bool(v) for v in each.values()),
                     "neighbours": {s: v for s, v in each.items() if v}}
    a, b = out["unlisted"], out["in VSX"]
    table = [[a["with a neighbour"], a["searched"] - a["with a neighbour"]], [b["with a neighbour"], b["searched"] - b["with a neighbour"]]]
    odds, p = fisher_exact(table) if a["searched"] and b["searched"] else (None, 1.0)
    share = [g["with a neighbour"] / g["searched"] if g["searched"] else None for g in (a, b)]
    verdict = ("more in the unlisted" if p < 0.01 and share[0] > share[1] else "fewer in the unlisted" if p < 0.01 else "alike")
    out["test"] = {"shares": share, "p": p, "verdict": verdict}
    (HERE / "pairs_environment.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out["test"]), {k: (v["searched"], v["with a neighbour"]) for k, v in out.items() if k != "test"})


if __name__ == "__main__":
    main()
