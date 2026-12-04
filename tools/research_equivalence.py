"""Whether the research adapter's baseline is the old engine's pipeline: on a few cached blocks, the plain looks
in the true arrangement and in each control arrangement, and a few planted trials, the adapter's scored
candidates cut at each of the old cuts (10, 9, 8, 7, 6) against what the old engine's worker
(tools/explore_worker.py) gets from the search and cadence test at that cut. Its code is copied here (that
file is not imported: it runs as a script), so the two are computed apart.

Two scores are tried:

- "level" (the adapter's): a candidate scored by the highest cut at which the cadence test gives it;
- "top_snr": the candidates at the lowest cut, 6, scored by their strongest hit's S/N (would a single run at
  the lowest cut, cut again later, do?).

For each case and cut, two things are compared: the candidates themselves (their frequencies), and for a
planted trial each planted signal's verdict as the old engine counted it (a candidate in its band at that
cut, none there on the plain looks at that cut) against the engine's rule on the scored candidates (the best
score in the band at or over the cut, and no plain one).

    python tools/research_equivalence.py [--blocks TARGET-NNN ...] [--out FILE]

Runs in process, unsandboxed: only the project's own code and its hand-made seeds run. About 5-15 minutes a
block.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT), str(HERE)]

import onoff  # noqa: E402
import research_adapter as ad  # noqa: E402
import research_domain as dom  # noqa: E402
import searching  # noqa: E402

BLOCKS = ("KIC8462852-017", "KIC8462852-032", "HIP17147-003", "HIP17147-012")
# (seed, strength index); "near_cut" is the check's own: 20 textbook tones at S/N 5 to 14, where the cuts differ
TRIALS = (("textbook_tone", 3), ("textbook_tone", 4), ("flat_band", 5), ("edge_tone", 4), ("near_cut", 2))
NEAR_CUT = """import numpy as np


def _sigma(spectra):
    return float(np.median(np.std(spectra[:, ::64], axis=0)))


def plant(looks, rng, strength):
    n_t, n_f = looks[0]["spectra"].shape
    width = abs(looks[0]["foff"]) * 1e6
    t0 = looks[0]["tstart"]
    out = []
    for c0 in np.sort(rng.choice(np.arange(8000, n_f - 8000, 20000), 20, replace=False)) + rng.uniform(0, 1, 20):
        drift = rng.uniform(-1.0, 1.0)
        snr = rng.uniform(5.0, 14.0) * strength / 4.8
        lo, hi = np.inf, -np.inf
        for lk in looks:
            if not lk["on"]:
                continue
            s = lk["spectra"]
            amp = snr * _sigma(s) / np.sqrt(n_t)
            for t in range(n_t):
                c = c0 + drift * ((lk["tstart"] - t0) * 86400 + t * lk["tsamp"]) / width
                i, frac = int(np.floor(c)), c - np.floor(c)
                s[t, i] += amp * (1 - frac)
                s[t, i + 1] += amp * frac
                lo, hi = min(lo, i), max(hi, i + 1)
        f = [looks[0]["fch1"] + c * looks[0]["foff"] for c in (lo, hi)]
        out.append({"band": [min(f), max(f)]})
    return out
"""
CUTS = (10.0, 9.0, 8.0, 7.0, 6.0)
TOL_MHZ, MAX_BAND_MHZ = 6e-6, 0.1


# --- the old worker's pipeline, copied from tools/explore_worker.py ------------------------------------

def old_judged(heads, hits_by_look, flats_by_look, order, tstarts, cut):
    return [e for e in onoff.judge(
        [onoff.Look([dict(x, shadow=x["snr"] < cut) for x in hits_by_look[j]], t, heads[j]["fch1"],
                    heads[j]["foff"], heads[j]["tsamp"], flats_by_look[j], pos)
         for pos, (j, t) in enumerate(zip(order, tstarts))]) if e["label"] == "candidate"]


def old_bands(truth):
    out_ = []
    for t in truth:
        band = t.get("band")
        if isinstance(band, (list, tuple)) and len(band) == 2:
            lo, hi = sorted((float(band[0]), float(band[1])))
        else:
            lo = hi = float(t["frequency_mhz"])
        out_.append((lo - TOL_MHZ, hi + TOL_MHZ))
    return out_


def old_conventional(heads, plain_hits, flats, arrays, changed, true_ts):
    hits, fl = list(plain_hits), list(flats)
    for j in changed:
        h, details = heads[j], {}
        hits[j] = searching.search(arrays[j].astype(np.float64), h["foff"], h["tsamp"], h["fch1"], details=details)
        fl[j] = details["flat"]
    return {c: old_judged(heads, hits, fl, range(6), true_ts, c) for c in CUTS}


# --- the comparison ---------------------------------------------------------------------------------------

def seed_of(hid, block, i):
    """The engine's planting seed (engine.Engine._seed_of) with the domain's block_key."""
    return int(hashlib.sha256(f"{hid}:{dom.block_key(block)}:{i}".encode()).hexdigest()[:12], 16)


def plant(state, name, strength, seed):
    """The seed's plant() on copies of the looks in the true arrangement, as the worker runs it (unsandboxed: the
    project's own seeds)."""
    ns = {"__name__": "signal"}
    src = NEAR_CUT if name == "near_cut" else (dom.SEEDS / name / "signal.py").read_text(encoding="utf-8")
    exec(compile(src, "signal.py", "exec"), ns)
    arrays = [a.copy() for a in state["raws"]]
    obj = ad.view(state, arrays, None)
    truth = ns["plant"](obj, np.random.default_rng(seed), strength)
    after = ad.planted(obj)
    changed = [j for j, (a, p) in enumerate(zip(after, state["raws"])) if not np.array_equal(a, p)]
    out = list(state["raws"])
    for j in changed:
        out[j] = after[j]
    return out, changed, truth


def _freqs(events):
    return sorted({float(e["frequency_mhz"]) for e in events})


def scores_of(per_cut):
    """{score name: scored candidates} from the cadence test's candidates at every cut."""
    return {"level": ad.scored(per_cut),
            "top_snr": [{"frequency_mhz": float(e["frequency_mhz"]), "score": float(e["snr"])}
                        for e in per_cut[min(CUTS)]]}


def compare_sets(ref_per_cut, scored):
    """{cut: (equal, only in the reference, only in the scored)} of candidate frequencies."""
    out = {}
    for c in CUTS:
        ref = set(_freqs(ref_per_cut[c]))
        got = {d["frequency_mhz"] for d in scored if d["score"] >= c}
        out[c] = (ref == got, sorted(ref - got), sorted(got - ref))
    return out


def run_block(name, say=print):
    block = str(dom.BLOCKS / name)
    if dom.held_out(block):
        raise SystemExit(f"{name} is held out")
    t0 = time.monotonic()
    state = ad.load(block)
    heads, flats, plain_hits = state["heads"], state["flats"], state["hits"]
    true_ts = [h["tstart"] for h in heads]          # the old worker's true-order times (the files' own)
    sorted_ts = sorted(true_ts)                     # its control times (explore._tstarts)
    cases = []

    def record(kind, ref, scored_by, extra=None):
        row = {"case": kind, "reference_candidates": {str(c): len(ref[c]) for c in CUTS}, "scores": {}}
        for sname, sc in scored_by.items():
            cmp_ = compare_sets(ref, sc)
            row["scores"][sname] = {"candidates_equal": {str(c): v[0] for c, v in cmp_.items()},
                                    "differences": {str(c): {"only_pipeline": v[1], "only_scored": v[2]}
                                                    for c, v in cmp_.items() if not v[0]}}
        if extra:
            row.update(extra)
        cases.append(row)
        return row

    # the plain looks, true arrangement
    ref_plain = {c: old_judged(heads, plain_hits, flats, range(6), true_ts, c) for c in CUTS}
    plain_scored = scores_of(ad.pipeline_at_cuts(state, state["raws"], None, []))
    record("plain", ref_plain, plain_scored)
    say(f"  {name} plain: {[len(ref_plain[c]) for c in CUTS]} candidates at cuts {CUTS}", flush=True)
    # each control arrangement, plain looks
    for i, key in enumerate(ad.controls(state)):
        ref = {c: old_judged(heads, plain_hits, flats, key, sorted_ts, c) for c in CUTS}
        per_cut = ad.pipeline_at_cuts(state, state["raws"], key, [])
        record(f"control {i} {key}", ref, scores_of(per_cut))
        say(f"  {name} control {i}: {[len(ref[c]) for c in CUTS]}", flush=True)
    # planted trials, true arrangement
    for seed_name, si in TRIALS:
        strength = dom.STRENGTHS[si]
        arrays, changed, truth = plant(state, seed_name, strength, seed_of(f"seed_{seed_name}", block, si))
        items = ad.truth(truth)
        assert not isinstance(items, str), items
        bands = old_bands(truth)
        ref = old_conventional(heads, plain_hits, flats, arrays, changed, true_ts)
        per_cut = ad.pipeline_at_cuts(state, arrays, None, changed)
        sc = scores_of(per_cut)
        old_at = {c: [any(lo <= e["frequency_mhz"] <= hi for e in ref[c])
                      and not any(lo <= e["frequency_mhz"] <= hi for e in ref_plain[c]) for lo, hi in bands]
                  for c in CUTS}
        verdicts = {}
        for sname, scored in sc.items():
            pscored = plain_scored[sname]
            new_at = {}
            for c in CUTS:
                row = []
                for it in items:
                    best = max((d["score"] for d in scored if ad.hit(it, d)), default=None)
                    pbest = max((d["score"] for d in pscored if ad.hit(it, d)), default=None)
                    row.append(best is not None and best >= c and not (pbest is not None and pbest >= c))
                new_at[c] = row
            verdicts[sname] = {"items_equal": {str(c): new_at[c] == old_at[c] for c in CUTS},
                               "found_new": {str(c): sum(new_at[c]) for c in CUTS}}
        record(f"trial {seed_name} strength {strength}", ref, sc,
               {"changed": changed, "signals": len(items), "found_old": {str(c): sum(old_at[c]) for c in CUTS},
                "items": verdicts})
        say(f"  {name} {seed_name} {strength}: found by the old pipeline {[sum(old_at[c]) for c in CUTS]} of "
            f"{len(items)}", flush=True)
    return {"block": name, "tstarts_in_order": true_ts == sorted_ts, "cases": cases,
            "seconds": round(time.monotonic() - t0, 1)}


def summary(results):
    out = {}
    for sname in ("level", "top_snr"):
        n = eq = items = items_eq = 0
        for r in results:
            for case in r["cases"]:
                for v in case["scores"][sname]["candidates_equal"].values():
                    n += 1
                    eq += v
                for v in case.get("items", {}).get(sname, {}).get("items_equal", {}).values():
                    items += 1
                    items_eq += v
        out[sname] = {"case_cuts": n, "candidates_equal": eq, "trial_cuts": items, "verdicts_equal": items_eq}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", nargs="*", default=list(BLOCKS))
    ap.add_argument("--out", default=str(dom.OUT / "equivalence.json"))
    a = ap.parse_args(argv)
    results = []
    for name in a.blocks:
        print(name, flush=True)
        results.append(run_block(name))
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "cuts": CUTS, "trials": TRIALS,
           "summary": summary(results), "blocks": results}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps(rec["summary"], indent=1))


if __name__ == "__main__":
    main()
