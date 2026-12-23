"""Faint things beside a star: do the eclipsing pairs not in VSX that carry a mark more often have a neighbour Gaia found hidden beside them than pairs in VSX? (S9)

    .venv-gaia\\Scripts\\python tools/gaia_pairs_environment.py           data/analysis/gaia_overlap/north/pairs_environment.json
    .venv-gaia\\Scripts\\python tools/gaia_pairs_environment.py blended   pairs_blended.json: Gaia's counts of blended passes, every star
    .venv-gaia\\Scripts\\python tools/gaia_pairs_environment.py blended all     pairs_blended_all.json: the same for every unlisted pair, marked or not

DR4's search of its images about each star (GaiaSourceEnvironment, read as `gaia_fades_environment.found` reads it) lists sources the catalogue
lacked. A neighbour within a window's reach can put eclipses on a star that are not its own; a list built from the star's own surveys may have
missed such a pair, or caught it. The test, fixed before any of these stars' environments are read (22 December 2026):

- **The groups:** the unlisted pairs strange_pairs.json keeps, the 666 of the 1,694 with a mark or more (said here as "the 1,694" until 22
  December 2026, wrongly), and 2,000 of the northern pairs in VSX drawn at random (seed 1) from picked.json.
- **For each star:** whether Gaia searched it (any row about it), and a neighbour within NEAR (2 arcseconds) not the star itself.
- **The test:** of those Gaia searched in each group, the share with such a neighbour, compared by Fisher's exact test. **More in the unlisted**
  if their share is higher with p under 0.01; **fewer** the other way; **alike** otherwise. Which stars have a neighbour is listed whatever the
  verdict: each is a pair whose eclipses may be the neighbour's.

`blended`, fixed after the first run (Gaia searched 2 of the unlisted, so it said nothing) and before these counts are read (22 December 2026): for
the same two groups, Gaia's counts for every star in AllSourceAstrometry (`gaia_fades_environment.counts`): the share of its matched passes it judged
blended with another source, and the share with more than one peak. Each share compared between the groups by the Mann-Whitney test: **more in the
unlisted** if higher there with p under 0.01, **fewer** the other way, **alike** otherwise. The unlisted with half their passes or more blended are
listed whatever the verdict. Stars whose counts came back empty are asked again up to three times. (The first run seemed to lose 1,028 stars; it did
not: strange_pairs.json holds 666, and every one was counted. The retries change nothing.)

`blended all`, fixed 23 December 2026 before the unmarked stars' counts are read: the same test and verdicts with the unlisted group widened to every
unlisted pair (`gaia_unlisted_catalogues.pairs`: 1,694 north, 1,898 south with SSY_SKY=south), the same control drawn the same way, and the test
given again for the unmarked alone. Its south is new: blended was not run there.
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


def blended(every=False):
    from scipy.stats import mannwhitneyu

    from gaia_fades_environment import counts
    marked = [r["source_id"] for r in json.loads((HERE / "strange_pairs.json").read_text(encoding="utf-8"))["stars"]]
    if every:
        import gaia_unlisted_catalogues as guc
        unlisted = [x["source_id"] for x in guc.pairs()]
    else:
        unlisted = marked
    listed = sorted(x["source_id"] for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"] if x["vsx"])
    control = random.Random(1).sample(listed, CONTROL)
    got = counts(unlisted + control)
    for _ in range(3):                          # a read that failed gives None; ask again
        again = [s for s, v in got.items() if v is None]
        if not again:
            break
        got.update(counts(again))
    print(sum(v is None for v in got.values()), "without counts after asking again", flush=True)
    out = {}
    groups = {"": unlisted} if not every else {"": unlisted, "unmarked ": [s for s in unlisted if s not in set(marked)]}
    for label, group_ in groups.items():
        for what, field in (("blended", "blended_transits"), ("more than one peak", "matched_multi_peak_transits")):
            shares = {name: {s: got[s][field] / got[s]["matched_transits"] for s in group if got.get(s) and got[s]["matched_transits"]}
                      for name, group in (("unlisted", group_), ("in VSX", control))}
            a, b = list(shares["unlisted"].values()), list(shares["in VSX"].values())
            p_more = mannwhitneyu(a, b, alternative="greater").pvalue
            p_less = mannwhitneyu(a, b, alternative="less").pvalue
            out[label + what] = {"stars": [len(a), len(b)], "mean share": [sum(a) / len(a), sum(b) / len(b)], "p more": p_more, "p fewer": p_less,
                                 "verdict": "more in the unlisted" if p_more < 0.01 else "fewer in the unlisted" if p_less < 0.01 else "alike",
                                 "half or more": sorted(s for s, v in shares["unlisted"].items() if v >= 0.5)}
            print(label + what, {k: v for k, v in out[label + what].items() if k != "half or more"}, len(out[label + what]["half or more"]), flush=True)
    name = "pairs_blended_all.json" if every else "pairs_blended.json"
    (HERE / name).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    blended(sys.argv[2:3] == ["all"]) if sys.argv[1:2] == ["blended"] else main()
