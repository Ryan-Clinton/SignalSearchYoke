"""Both pipelines through the same checks at Parkes (docs/parkes-comparison.md, fixed before either validation cadence
was read), by tools/end_to_end.py under protocol 2, beside its Green Bank sessions and without changing them.

    python tools/parkes_comparison.py draw                    the blocks of each cadence, written before any is run
    python tools/parkes_comparison.py run [--star S] [--from-end]   each drawn block (resumes; lanes claim)
    python tools/parkes_comparison.py tables                  the readings, by cadence, never pooled

The cadences: the two of data/analysis/parkes_selection/draw.json, whose sweep (tools/parkes_sweep.py val) shares
the store data/parkes_val; everything here reads that store and writes under data/parkes_val/analysis/
parkes_comparison/. The draw needs each cadence searched whole.

- draw: each cadence's blocks classed as matched.choose_blocks classes them (crowded: more than matched.CROWDED_HITS
  hits at the cut, six looks together, the blocks table's `hits`), then 32 crowded and 32 clean drawn by class alone
  with numpy's default_rng(20261207), made afresh for each cadence, crowded first. A class with fewer than 32 is taken
  whole and the other fills the 64. draw.json.
- run: for each drawn block, its 110 signals (matched.tones, default_rng([20261207, block])) and its looks' start
  times kept first (signals/STAR/block_NNN.json), then end_to_end.one_block under protocol 2 with the cadence's
  session, target and hits from the store. STAR_NNN.json holds its result and each pipeline's computing time
  ("seconds", end_to_end._seconds) and what ran beside it ("beside").
- tables: as "How it is read": kept and left at every cut, each pipeline's matched cut, this search's share kept
  less turboSETI's at the matched cuts paired by block with a 95% interval over blocks resampled (4,000 draws, seed
  20261207), the reading; beside it, deciding nothing, the exact 95% Poisson interval of "left" a block at each
  matched cut and its interval over blocks resampled; kept by drift range and strength at every cut; time a block.
  tables.json.
"""
import argparse
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAL_DATA = ROOT / "data" / "parkes_val"
os.environ.setdefault("SSY_WAIT_FOR_NETWORK", "1")   # a long run waits out the archive's outages
os.environ.setdefault("SSY_DATA", str(VAL_DATA))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import numpy as np  # noqa: E402

import end_to_end as e2e  # noqa: E402
import records  # noqa: E402
import yoke  # noqa: E402

SEED = 20261207
PER_CLASS = 32
BLOCKS = 2 * PER_CLASS
PROTOCOL = e2e.LATER
SELECTION = ROOT / "data" / "analysis" / "parkes_selection" / "draw.json"
OUT = yoke.DATA / "analysis" / "parkes_comparison"
OWN = e2e.OWN + ("tools/parkes_comparison.py",)
CLASSES = ("crowded", "clean")


# ----------------------------------------------------------------------------- the draw

def cadences(selection=SELECTION):
    """[(star, session, urls, blocks)] of the two validation cadences, in the selection's order."""
    import seti
    got = json.loads(Path(selection).read_text(encoding="utf-8"))
    return [(c["star"], seti.parkes_session(c["looks"]), list(c["looks"]), int(c["blocks"])) for c in got["chosen"]]


def classes_of(rows):
    """{block: class} from the blocks table's (block_idx, hits) rows, as matched.choose_blocks classes them."""
    import matched
    return {int(b): ("crowded" if h > matched.CROWDED_HITS else "clean") for b, h in rows}


def draw(classes, seed=SEED, per_class=PER_CLASS):
    """per_class crowded and per_class clean blocks by class alone ({block: class}), by default_rng(seed), crowded
    drawn first. A class with fewer than per_class is taken whole and the other fills the 2 * per_class, as far as
    it has blocks."""
    pools = {c: sorted(b for b, k in classes.items() if k == c) for c in CLASSES}
    first = {c: min(per_class, len(pools[c])) for c in CLASSES}
    want = {c: min(len(pools[c]), first[c] + per_class - first[other]) for c, other in zip(CLASSES, CLASSES[::-1])}
    rng = np.random.default_rng(seed)
    out = {}
    for c in CLASSES:
        out |= {int(b): c for b in rng.choice(pools[c], want[c], replace=False)} if want[c] else {}
    return dict(sorted(out.items()))


def store_classes(db, session, blocks):
    """The cadence's blocks classed, refused unless its sweep is whole: every one of its `blocks` done."""
    rows = db.execute("SELECT block_idx, hits, status FROM blocks WHERE session = ? ORDER BY block_idx",
                      (session,)).fetchall()
    done = [(r[0], r[1]) for r in rows if r[2] == "done"]
    if sorted(b for b, _ in done) != list(range(blocks)):
        raise yoke.Refusal("INVALID_REQUEST", f"{session}: {len(done)} of {blocks} blocks searched; the draw needs "
                                              "the cadence searched whole (tools/parkes_sweep.py val)")
    return classes_of(done)


def chosen(say=print):
    """{star: {"session", "classes" (counts), "blocks" {block: class}}}, from the store."""
    import store
    db = store.connect_readonly()
    try:
        out = {}
        for star, session, _, n in cadences():
            cl = store_classes(db, session, n)
            out[star] = {"session": session, "of": {c: sum(v == c for v in cl.values()) for c in CLASSES},
                         "blocks": draw(cl)}
            say(f"{star}: {out[star]['of']}; drawn {out[star]['blocks']}")
        return out
    finally:
        db.close()


def choose(say=print):
    path = OUT / "draw.json"
    if path.exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{path} exists: the blocks are drawn once")
    got = chosen(say)
    yoke.write(path, {"protocol": "docs/parkes-comparison.md", "seed": SEED, "per_class": PER_CLASS,
                      "cadences": {s: dict(v, blocks={str(b): c for b, c in v["blocks"].items()})
                                   for s, v in got.items()}, "kind": "measured"}, indent=1, stamp=True)


def drawn():
    """The draw as written, checked against the draw made again from the store: {star: {block: class}}."""
    path = OUT / "draw.json"
    if not path.exists():
        raise yoke.Refusal("NOT_FOUND", "No draw.json: run `draw` first.")
    saved = json.loads(path.read_text(encoding="utf-8"))
    again = chosen(say=lambda *a, **k: None)
    out = {}
    for star, v in again.items():
        if {int(b): c for b, c in saved["cadences"][star]["blocks"].items()} != v["blocks"]:
            raise yoke.Refusal("INVALID_REQUEST", f"{star}: the recorded draw is not the protocol's draw")
        out[star] = v["blocks"]
    return out


# ----------------------------------------------------------------------------- the blocks

def signals_folder(star):
    return OUT / "signals" / star


def block_signals(cad, b):
    """A block's signals and its looks' start times, as one_block reads them (its `base` record)."""
    import matched
    return {"block": b, "seed": [SEED, b], "tstarts": [c["s"]["tstart"] for c in cad],
            "tones": matched.tones(cad, np.random.default_rng([SEED, b]))}


@contextmanager
def read_once(slices):
    """seti.read_looks answering once from `slices` ({(urls, low, high): what it gave}), so a block read to place
    its signals is not fetched again by one_block; any other read goes to the archive."""
    import seti
    real = seti.read_looks

    def read(urls, low, high):
        got = slices.pop((tuple(urls), low, high), None)
        return got if got is not None else real(urls, low, high)
    seti.read_looks = read
    try:
        yield
    finally:
        seti.read_looks = real


def record_problems(rec, star, b, cls, signals):
    out = e2e.record_problems(rec, star, b, cls, signals, protocol=PROTOCOL,
                              code=lambda prov, own: records.code_problems(prov, own=OWN))
    sec = (rec or {}).get("seconds") if isinstance(rec, dict) else None
    if not isinstance(sec, dict) or any(not isinstance(sec.get(p), dict) or set(sec[p]) != {
            "search", "candidates_and_checks", "checks"} for p in e2e.PIPELINES):
        out.append(f"{star} block {b}: no computing time for each pipeline")
    return out


def _whole(star, b, cls, signals):
    return lambda r: not record_problems(r, star, b, cls, signals)


def _signals(star, b):
    return json.loads((signals_folder(star) / f"block_{b:03d}.json").read_text(encoding="utf-8"))


def _refuse_if_not_whole(path, star, b, cls, signals):
    """Refused, with why, when a record is there and is not this block's whole result (it is left in place)."""
    try:
        rec = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rec = None
    got = record_problems(rec, star, b, cls, signals)
    if got:
        raise yoke.Refusal("INVALID_REQUEST", f"{Path(path).name} is not this run's whole result ({'; '.join(got)}): "
                                              "move it aside")


def _lanes(folder):
    return sum(1 for _ in folder.glob("*.json.claim"))


def run_cadence(star, session, urls, todo, say=print):
    import matched
    import seti
    import vetting
    if vetting.VERSION != vetting.VERSION_6:
        raise yoke.Refusal("INVALID_REQUEST", "the protocol fixes the checks at version 6")
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    db, tgt, hits = e2e._ctx(star, session)
    ctx = (db, session, tgt, hits)
    base = signals_folder(star)
    try:
        for b, cls in todo:
            out = OUT / f"{star}_{b:03d}.json"
            sig_path = base / f"block_{b:03d}.json"
            if out.exists() and sig_path.exists():
                _refuse_if_not_whole(out, star, b, cls, _signals(star, b))
            with records.claim(out) as mine:
                if not mine or (sig_path.exists() and yoke.whole(out, _whole(star, b, cls, _signals(star, b)))):
                    continue
                beside = {"lanes": _lanes(OUT), "cpus": os.cpu_count()}    # claims held at its start, its own too
                slices = {}
                if not sig_path.exists():
                    key = (tuple(urls), *block_list[b])
                    slices[key] = seti.read_looks(urls, *block_list[b])
                    yoke.write(sig_path, block_signals(matched._cadence(slices[key], urls), b), indent=1, stamp=True)
                with read_once(slices):
                    got = e2e.one_block(star, session, urls, base, b, cls, block_list, ctx, say, protocol=PROTOCOL)
                slices.clear()
                yoke.write(out, dict(got, beside=beside), indent=None, stamp=True)
    finally:
        db.close()


def run(only=None, from_end=False, say=print):
    blocks = drawn()
    for star, session, urls, _ in cadences():
        if only and star != only:
            continue
        todo = list(blocks[star].items())
        run_cadence(star, session, urls, todo[::-1] if from_end else todo, say)


# ----------------------------------------------------------------------------- tables

def poisson_per_block(left, n_blocks):
    """The exact (Garwood) two-sided 95% interval of a rate a block, from `left` candidates in n_blocks."""
    import measure
    lo, hi = measure.poisson_interval(int(left))
    return [round(lo / n_blocks, 3), round(hi / n_blocks, 3)]


def by_signal(blocks, p, k):
    """Planted signals found and kept by pipeline p at cut k, by drift range and by strength."""
    from injection_checks import _drift_bin
    out = {}
    for name, of in (("by_drift", lambda s: _drift_bin(s["drift"])), ("by_strength", lambda s: str(s["s_in"]))):
        tab = {}
        for b in blocks:
            for s in b["signals"]:
                t = tab.setdefault(of(s), {"signals": 0, "found": 0, "kept": 0})
                t["signals"] += 1
                t["found"] += bool(s["at"][k][p]["found"])
                t["kept"] += bool(s["at"][k][p]["kept"])
        out[name] = dict(sorted(tab.items()))
    return out


def seconds_table(blocks):
    """Computing time a block, each pipeline apart: mean, median and total of each stage over the blocks."""
    def stat(xs):
        xs = np.asarray(xs, float)
        return {"mean": round(float(xs.mean()), 1), "median": round(float(np.median(xs)), 1),
                "total": round(float(xs.sum()), 1)}
    out = {p: {k: stat([b["seconds"][p][k] for b in blocks]) for k in ("search", "candidates_and_checks", "checks")}
           for p in e2e.PIPELINES}
    for k in ("read_and_plant", "block"):
        out[k] = stat([b["seconds"][k] for b in blocks])
    out["lanes_beside"] = sorted({b.get("beside", {}).get("lanes") for b in blocks}, key=lambda x: (x is None, x))
    return out


def cadence_tables(blocks, seed=SEED):
    """One cadence's readings from its block records (protocol 2), by "How it is read"."""
    out = e2e.session_tables(blocks, seed=seed)
    out["turbo_without_twinless"] = e2e.twinless_tables(blocks)
    n = len(blocks)
    ks = [str(c) for c in e2e.cuts()]
    for p in e2e.PIPELINES:
        q = out["pipelines"][p]
        c = q["matched_cut"]
        if c is not None:
            left = sum(b["left"][p][c] for b in blocks)
            q["left_at_matched_cut"] = {"left": left, "blocks": n, "per_block": round(left / n, 4),
                                        "poisson_interval": poisson_per_block(left, n),
                                        "resampled_interval": q["left_curve"][c]["interval"],
                                        "decides": False}
        q["signals_at_every_cut"] = {k: by_signal(blocks, p, k) for k in ks}
    if all("seconds" in b for b in blocks):
        out["seconds_a_block"] = seconds_table(blocks)
    return out


def tables(say=print):
    blocks = drawn()
    out = {"protocol": "docs/parkes-comparison.md", "protocol_version": PROTOCOL, "seed": SEED, "boot": e2e.BOOT,
           "evidence": e2e.evidence_of(PROTOCOL), "cadences": {}}
    for star, _, _, _ in cadences():
        recs = []
        for b, cls in blocks[star].items():
            p = OUT / f"{star}_{b:03d}.json"
            if not p.exists():
                raise yoke.Refusal("INVALID_REQUEST", f"{star} block {b} not done")
            sig = _signals(star, b) if (signals_folder(star) / f"block_{b:03d}.json").exists() else {}
            _refuse_if_not_whole(p, star, b, cls, sig)
            recs.append(json.loads(p.read_text(encoding="utf-8")))
        out["cadences"][star] = cadence_tables(recs)
        s = out["cadences"][star]
        say(f"{star}: matched cuts ours {s['pipelines']['ours']['matched_cut']}, turbo "
            f"{s['pipelines']['turbo']['matched_cut']}; {s['reading']}")
    yoke.write(OUT / "tables.json", dict(out, kind="measured"), indent=1, stamp=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("draw", "run", "tables"))
    ap.add_argument("--star", choices=[c[0] for c in cadences()])
    ap.add_argument("--from-end", action="store_true")
    args = ap.parse_args(argv)
    if yoke.DATA.resolve() != VAL_DATA.resolve():
        ap.error(f"the comparison reads and writes {VAL_DATA} only (SSY_DATA is {yoke.DATA})")
    if args.what == "draw":
        choose()
    elif args.what == "run":
        run(only=args.star, from_end=args.from_end)
    else:
        tables()


if __name__ == "__main__":
    main()
