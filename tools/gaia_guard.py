"""Northern stars the guard against close doubles set to 0 although G fell far: judged again from their measurements (S19).

    python tools/gaia_guard.py list       the stars: single, not blended, no kind from Gaia, not in VSX, G down DEEP or more, fading score 0
    python tools/gaia_guard.py curves     every Gaia measurement of them (as gaia_fades.py curves)
    python tools/gaia_guard.py rank       what each did, as gaia_fades.py rank (its first pass: BP and RP merely below their medians)
    python tools/gaia_guard.py colours    each faint G visit judged in BP and RP on their own scatter, without the summaries' limits: guard/colours.json
    python tools/gaia_guard.py neighbours     for the stars whose colours support a fade, whether the stars beside them dimmed at the same moments
    python tools/gaia_guard.py periods    for the same stars, whether the fade is an eclipse that comes round (gaia_fades_period.py)
    python tools/gaia_guard.py grade      the rest of the 529's grading for them: dips, events, orbits, colours, repeats, then the grade
    python tools/gaia_guard.py tess       TESS's sectors and QLP light for the graded stars (gaia_tess.one): supported/tess.json
    python tools/gaia_guard.py classed    a count of the stars Gaia classes and VSX does not list, by depth band, before a queue for them is fixed
    python tools/gaia_guard.py listed     a count of the stars VSX lists, by depth band, Gaia's word and score, with VSX's types, before a queue for them is fixed
    python tools/gaia_guard.py blends     a count of the stars the queues leave out as blends (a second star in Gaia's images, or DR4's flag), before a queue for them is fixed
    python tools/gaia_guard.py tess_periods [SOURCE_ID ...]   gaia_tess_period.py for those stars (or every graded star): supported/tess_periods.json
    python tools/gaia_guard.py together   for the graded stars, whether stars degrees away were faint at the same moments: supported/together.json

    Each step takes a second word for the stars it is about (LOSSES): zero (the default) for the stars scored 0, as above, into fades/guard/;
    lowered for those scored above 0 but under the search's least (gaia_fades.SCORE), into fades/guard_lowered/; none for those with no
    score, for want of gaia_everyone.MEASURED measurements in G, into fades/guard_none/.

    A third word, shallow, takes instead the fades from SHALLOW to DEEP (G down 0.2 to 0.3 mag), into the same folder's name with _shallow
    after it (fades/guard_shallow/, fades/guard_lowered_shallow/), without the benchmark (fixed 25 December 2026, before any of their light
    was read: 968 stars scored 0 and 274 lowered, single, unblended, of no kind from Gaia, before VSX is taken out; S19's fades under 0.3 mag,
    the deepest band first, as the dipper search counted and as a close double's usual jump of a few hundredths is still far below).
    The word shallower takes the next band, SHALLOWER to SHALLOW (G down 0.1 to 0.2 mag), into _shallower folders the same way (fixed
    25 December 2026 after the shallow band's results were read and before any of this band's light was: 2,520 scored 0 and 2,637
    lowered, before VSX is taken out). The word shallowest takes the last band, SHALLOWEST to SHALLOWER (G down 0.05 to 0.1 mag), into
    _shallowest folders the same way (fixed 27 December 2026, before any of this band's light was read; at a few hundredths of a magnitude
    a close double's jump is near, so the colours' own test and the close-double checks carry more of the weight).

The word classed (fixed 29 December 2026, after `classed` counted them and before any of their light was read) takes, in place of a
score, the stars Gaia classes (a best class from its variability, or its eclipsing or long period tables), single and unblended, that
VSX does not list, whatever their fading score, into fades/guard_classed/ (3,466 in the deep band when counted: 2,255 short-timescale,
611 eclipsing, 556 solar-like, 27 long period, 8 young, 4 Be). Each goes through the same steps as the others: an eclipse or a period
that comes round explains a fade as before, so an eclipsing star's eclipses are graded as such, and what is left is the queue of its own
that S19 asks for. A class is no explanation of a fade by itself.

The word listed (fixed 30 December 2026, after `listed` counted them and before any of their light was read through these steps) takes
the stars VSX does list, single and unblended, of no kind from Gaia, scored 0 or lowered by the guard, into fades/guard_listed/ (226 in
the deep band when counted: 128 scored 0, 98 lowered; VSX's commonest types among them rotating, RS CVn, eclipsing and semiregular). It
leaves out the 20,305 VSX stars that Gaia classes too, and the 44 the search's score passed. The 98 lowered are S18's
(gaia_known_more.py folded their Gaia G on VSX's periods, 25 December 2026); here they go through the guard's steps like every other
folder. VSX's name, type and period are kept beside each star, and its type is no explanation of a fade by itself: a period that comes
round explains a fade as before. The benchmark is among them by the rule itself (VSX lists it, Gaia gives it no kind, the guard scored
it 0), and must come back. Corrected the same day, after the list was made: that was wrong. Gaia classes the benchmark
eclipsing (best class ECL, and in its eclipsing table), so it is among the 20,305 left out, and this queue has no benchmark. The rule itself
is unchanged.

The word blends (fixed 30 December 2026, after `blends` counted them and before any of their light was read) takes the stars every other
queue leaves out as blends: Gaia's images show a second star (not gaia_everyone.single) or DR4 flags them blended, of no kind from Gaia,
not in VSX, whatever their fading score, into fades/guard_blends/ (10,422 in the deep band when counted: 6,679 scored 0, 12 lowered, 22
passed, 3,709 with no score). The fade search took single stars only, so none of them was searched at any score. They go through the same
steps. A neighbour inside Gaia's window can make a fade in all bands alike, and the close-double check (two levels following the scan
angle) is where most should fall, so this queue measures what the single-star rule loses more than it looks for leads. No benchmark.

gaia_everyone.light_measures scores a fade 0 when BP or RP moved by less than COLOURS of what G did, read from the summaries of each band
(their brightest, faintest and spread). Those summaries can leave out a band's deepest points: Tzanidakis and others' dipper
2082534881979041280 was 3.5 to 4.2 mag faint in G, BP and RP on six passes in 2018 and scored 0 (docs/gaia-fades.md). Here the same stars
are read visit by visit, with gaia_fades.py's own rules, so a fade is kept only where all three bands were faint together; the close-double
checks of gaia_fades.py (two levels following the scan angle) still apply. Records go to fades/guard/.

`colours` reads the measurements without gaia_fades.py's limit to the summaries' faintest and brightest G (which would bring the summaries
back in), keeping only those on MIN_CCDS detectors or more, outside the days of Gaia's known fault, and with a flux error no worse than
LOOSE times the star's usual one unless the departure is that large itself (gaia_curves.sound; the files hold no other mark of Gaia's).
Each visit whose G is faint by the bar of gaia_fades.told is then judged in each colour on that colour's own robust scatter: support
(faint by SIGNIFICANT spreads and 0.02 mag), against (bright by as many), consistent (between), or missing. A star's colours are
"supported" with two or more visits where both colours support it, "against" where most faint visits have a colour against, and otherwise
"inconclusive".

Stars of known kind are kept too, marked: BENCHMARK (the dipper that showed the loss, which VSX and Gaia's class would drop) always, so
that the re-check shows it can find what it was built for. Stars that VSX lists or Gaia classes, fades shallower than DEEP, blended stars and the south are left for later (docs/next-work.md, S19).

With SSY_SKY=south (as gaia_north.py takes it) every step works on the sky south of gaia_north.SOUTHERNMOST, from south/'s tables and
VSX, into the same folders' names with south_ before them (fades/south_guard/, fades/south_guard_lowered/, ...). Added 31 December 2026
to count the south's losses: `list` reads only the summaries, and the south's queue is fixed here after that count and before any of its
measurements are read. The benchmark is a northern star, so no southern folder has it.

The south's queue (fixed 31 December 2026, after `list` counted it and before any of its measurements were read): the deep band's three
folders as the north's were made, by the same rules, single, unblended, of no kind from Gaia, not in VSX, G down DEEP or more; scored 0,
2,440 (of 2,639 before VSX is taken out), into fades/south_guard/; lowered, 16 (of 144), into fades/south_guard_lowered/; no score, 70 (of
89), into fades/south_guard_none/. The two skies are split by gaia_north's level 8 pixels, so no star is in both. Each goes through
every step as the north's did, the smaller folders first; the south's shallower bands, its classed, VSX and blended stars wait for these
results.

The south's shallow band (fixed 31 December 2026, after the deep band's results were read and `list ... shallow` counted it, before
any of this band's measurements were read): the fades of SHALLOW to DEEP by the same rules, scored 0, 893 (of 984 before VSX is taken
out), into fades/south_guard_shallow/; lowered, 91 (of 430), into fades/south_guard_lowered_shallow/. The lowered first.

The south's shallower band (fixed 31 December 2026, after the shallow band's results were read and `list ... shallower` counted it,
before any of this band's measurements were read): the fades of SHALLOWER to SHALLOW by the same rules, scored 0, 3,433 (of 4,075 before
VSX is taken out), into fades/south_guard_shallower/; lowered, 1,280 (of 3,634), into fades/south_guard_lowered_shallower/. The lowered first.

The south's shallowest band (fixed 31 December 2026, after `list ... shallowest` counted it and before any of this band's measurements
were read; the shallower band's were then still being read, and its results do not change this): the fades of SHALLOWEST to SHALLOWER
by the same rules, scored 0, 10,179 (of 12,032 before VSX is taken out), into fades/south_guard_shallowest/; lowered, 7,164 (of 13,493),
into fades/south_guard_lowered_shallowest/. The lowered first, each after the shallower band's folders are done.

The south's classed, listed and blended stars, deep band (fixed 2 January 2027, after `classed`, `listed` and `blends` counted them with
SSY_SKY=south and before any of their measurements were read; the shallowest band's were then still being read): the words classed,
listed and blends take them by the north's rules above, into fades/south_guard_classed/, south_guard_listed/ and south_guard_blends/.
Classed, not in VSX, any score: 3,804 (2,477 short-timescale, 634 eclipsing, 541 solar-like, 131 long period, 9 Cepheids, 12 others).
Listed in VSX, of no kind from Gaia, scored 0 or lowered: 327 (199 scored 0, 128 lowered). Blends of no kind from Gaia, not in VSX, any
score: 10,192 (6,573 scored 0, 21 lowered, 29 passed, 3,569 with no score). In that order, after the shallowest band's folders.
"""
import json
import os
import sys
import time

import numpy as np

import catalogues
import gaia_everyone as every
import gaia_fades as fades
import gaia_rare

catalogues.GAIA_WAITS = (20, 60, 180, 600, 1200, 1800, 3600, 3600, 3600)   # its steps run unattended, and the archive refuses for hours
os.environ["SSY_GAIA_WAITS"] = ",".join(map(str, catalogues.GAIA_WAITS))      # the same in the worker processes of `grade`
SIGNIFICANT = 3.0   # robust spreads of a colour for its support
BENCHMARK = ["2082534881979041280"]
DEEP = 0.3          # magnitudes in G: far beyond any close double's usual jump of a few hundredths, and what the dipper search counted
LOSSES = {"zero": "guard", "lowered": "guard_lowered", "none": "guard_none", "classed": "guard_classed", "listed": "guard_listed", "blends": "guard_blends"}
LOSS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] in LOSSES else "zero"
SHALLOW, SHALLOWER, SHALLOWEST = 0.2, 0.1, 0.05      # magnitudes in G: the shallow band's floor, the next band's, and the last's
BAND = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] in ("shallow", "shallower", "shallowest") else "deep"
SKY = "south_" if os.environ.get("SSY_SKY") == "south" else ""       # gaia_north.py reads the same variable for its sky
fades.HERE = every.OUT / "fades" / (SKY + LOSSES[LOSS] + ("" if BAND == "deep" else f"_{BAND}"))
os.environ["SSY_GAIA_CURVES"] = str(fades.HERE / "curves")       # Gaia's own measurements for gaia_rare.seen() and gaia(), in the workers too; before 30 December 2026 they read only fades/curves
gaia_rare.CURVES.insert(0, fades.HERE / "curves")


def choose():
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([not x for x in t["blended"].tolist()])
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x == 1 for x in light[c].tolist()]) for c in light], axis=0)
    lost = {"zero": score == 0, "lowered": (score > 0) & (score < fades.SCORE), "none": np.isnan(score), "classed": np.ones(len(score), bool),
            "listed": (score == 0) | ((score > 0) & (score < fades.SCORE)), "blends": np.ones(len(score), bool)}[LOSS]
    if LOSS == "blends":
        alone = ~alone                                  # the blends queue takes the stars the others leave out as blends, whatever their score
    if LOSS == "classed":
        kind = ~kind                                    # the classed queue takes the stars Gaia classes, whatever their score
    within = {"deep": depth >= DEEP, "shallow": (depth >= SHALLOW) & (depth < DEEP), "shallower": (depth >= SHALLOWER) & (depth < SHALLOW),
              "shallowest": (depth >= SHALLOWEST) & (depth < SHALLOWER)}[BAND]
    k = np.flatnonzero(lost & within & alone & ~kind)
    listed = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
    told = {"deep": f"G down {DEEP} mag or more", "shallow": f"G down {SHALLOW} to {DEEP} mag", "shallower": f"G down {SHALLOWER} to {SHALLOW} mag",
            "shallowest": f"G down {SHALLOWEST} to {SHALLOWER} mag"}[BAND]
    count = {(f"classed by Gaia, any score, {told}, single" if LOSS == "classed" else (f"blends, any score, {told}, no kind from Gaia" if LOSS == "blends" else f"score {LOSS}, {told}, single, no kind from Gaia")): len(k), "not in VSX": sum(int(i) not in listed for i in s["source_id"][k])}
    if LOSS == "listed":
        count = {f"score 0 or lowered, {told}, single, no kind from Gaia": len(k), "in VSX": sum(int(i) in listed for i in s["source_id"][k])}
        k = [x for x in k if int(s["source_id"][x]) in listed]       # the listed queue keeps VSX's stars and only those
    else:
        k = [x for x in k if int(s["source_id"][x]) not in listed]
    at = {str(i): x for x, i in enumerate(s["source_id"])}
    k += [at[b] for b in BENCHMARK if LOSS == "zero" and BAND == "deep" and b in at and at[b] not in k]
    count["with the benchmark"] = len(k)
    print(count, flush=True)
    fades.HERE.mkdir(parents=True, exist_ok=True)
    (fades.HERE / "list.json").write_text(json.dumps({"count": count, "stars": [
        {"source_id": str(s["source_id"][x]), **{c: None if not np.isfinite(t[c][x]) else float(t[c][x]) for c in ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "parallax_error", "ruwe")},
         "score": None if not np.isfinite(score[x]) else round(float(score[x]), 2), "depth": round(float(depth[x]), 4), "typical": float(s["light_mad_mag_g_fov"][x]),
         "taken": {b: [float(s[f"light_{side}_mag_{b}"][x]) for side in ("min", "max")] for b in ("g_fov", "bp", "rp")},
         **({"vsx": listed.get(int(s["source_id"][x]))} if LOSS == "listed" else {})} for x in k]}, indent=1), encoding="utf-8")


def classed():
    """A count, before any queue for them is fixed: the single, unblended stars that Gaia classes (a best class, or in its eclipsing or long
    period tables) and VSX does not list, by depth band, with their classes and the fading score's word; printed, nothing written."""
    import collections
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([not x for x in t["blended"].tolist()])
    cls = np.array([c or "" for c in t["phot_variable_best_class"].tolist()])
    eb, lpv = (np.array([x == 1 for x in light[c].tolist()]) for c in ("in_vari_eclipsing_binary", "in_vari_long_period_variable"))
    for name, w in (("deep", depth >= DEEP), ("shallow", (depth >= SHALLOW) & (depth < DEEP)), ("shallower", (depth >= SHALLOWER) & (depth < SHALLOW))):
        k = np.flatnonzero(w & alone & ((cls != "") | eb | lpv))
        listed = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
        k = np.array([x for x in k if int(s["source_id"][x]) not in listed], int)
        print(name, {"classed, single": int((w & alone & ((cls != "") | eb | lpv)).sum()), "not in VSX": len(k),
                     "eclipsing table": int(eb[k].sum()), "long period table": int(lpv[k].sum()),
                     "score 0": int((score[k] == 0).sum()), "lowered": int(((score[k] > 0) & (score[k] < fades.SCORE)).sum()),
                     "passed": int((score[k] >= fades.SCORE).sum()), "no score": int(np.isnan(score[k]).sum())}, flush=True)
        print("   classes", collections.Counter(cls[k].tolist()).most_common(15), flush=True)


def listed():
    """A count, before any queue for them is fixed: the single, unblended stars that VSX lists, by depth band, by Gaia's word on them (a
    class or none) and their fading score, with VSX's types and whether VSX gives a period; printed, nothing written."""
    import collections
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    alone = every.single(t) & np.array([not x for x in t["blended"].tolist()])
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x == 1 for x in light[c].tolist()]) for c in light], axis=0)
    for name, w in (("deep", depth >= DEEP), ("shallow", (depth >= SHALLOW) & (depth < DEEP)), ("shallower", (depth >= SHALLOWER) & (depth < SHALLOW))):
        k = np.flatnonzero(w & alone)
        vsx = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
        k = np.array([x for x in k if int(s["source_id"][x]) in vsx], int)
        types = [str(vsx[int(s["source_id"][x])][1] or "").split(":")[0].split("|")[0].split("+")[0] for x in k]
        print(name, {"single, in VSX": len(k), "classed by Gaia": int(kind[k].sum()), "no kind from Gaia": int((~kind[k]).sum()),
                     "score 0": int((score[k] == 0).sum()), "lowered": int(((score[k] > 0) & (score[k] < fades.SCORE)).sum()),
                     "passed": int((score[k] >= fades.SCORE).sum()), "no score": int(np.isnan(score[k]).sum()),
                     "VSX period": sum(bool(vsx[int(s["source_id"][x])][2]) for x in k)}, flush=True)
        for label, m in (("no kind from Gaia, score 0", ~kind[k] & (score[k] == 0)), ("no kind from Gaia, lowered", ~kind[k] & (score[k] > 0) & (score[k] < fades.SCORE))):
            print("  ", label, int(m.sum()), collections.Counter(np.array(types)[m].tolist()).most_common(12), flush=True)
        print("   all types", collections.Counter(types).most_common(15), flush=True)


def blends():
    """A count, before any queue for them is fixed, of the stars the other queues leave out as blends: those whose Gaia images show a second
    star (not every.single: more than PEAKS per cent of passes with two peaks, or a lopsided image) or that DR4 marks blended (its flag 1
    or 2, which before 30 December 2026 the queues' test let through, never among single stars). By depth band, by what shows the blend,
    Gaia's word (a class or none), VSX's (listed or not) and their fading score; printed, nothing written."""
    import gaia_inject
    import gaia_north
    s, cell = gaia_inject.population()
    t = every.table("source")
    light, _ = every.joined(s["source_id"], "light", ["in_vari_eclipsing_binary", "in_vari_long_period_variable"])
    score = every.light_measures(s, cell)["fades"]
    depth = s["light_max_mag_g_fov"] - s["light_median_mag_g_fov"]
    flagged = np.array([bool(x) for x in t["blended"].tolist()])
    peaks, lopsided = t["ipd_frac_multi_peak"] > every.PEAKS, t["ipd_gof_harmonic_amplitude"] > every.LOPSIDED
    blend = ~every.single(t) | flagged
    kind = np.array([bool(c) for c in t["phot_variable_best_class"]]) | np.any([np.array([x == 1 for x in light[c].tolist()]) for c in light], axis=0)
    for name, w in (("deep", depth >= DEEP), ("shallow", (depth >= SHALLOW) & (depth < DEEP)), ("shallower", (depth >= SHALLOWER) & (depth < SHALLOW))):
        k = np.flatnonzero(w & blend)
        print(name, {"blends": len(k), "two peaks": int(peaks[k].sum()), "lopsided": int(lopsided[k].sum()), "flagged blended": int(flagged[k].sum()),
                     "flagged and single": int((flagged[k] & every.single(t)[k]).sum())}, flush=True)
        vsx = gaia_north.in_vsx(s["source_id"][k], t["ra"][k], t["dec"][k])
        inv = np.array([int(i) in vsx for i in s["source_id"][k]], bool)
        for label, m in (("no kind, not in VSX", ~kind[k] & ~inv), ("classed, not in VSX", kind[k] & ~inv), ("in VSX", inv)):
            q = score[k][m]
            print("  ", label, {"stars": int(m.sum()), "score 0": int((q == 0).sum()), "lowered": int(((q > 0) & (q < fades.SCORE)).sum()),
                                "passed": int((q >= fades.SCORE).sum()), "no score": int(np.isnan(q).sum())}, flush=True)


def curves():
    """gaia_fades.py's curves, begun again where it stopped when ESA's file server drops the line (each star's answer is kept)."""
    for wait in (60, 120, 300, 600, 900, 1800):
        try:
            return fades.curves()
        except Exception as e:              # requests' ConnectionError is an OSError; a reply cut short reaches fsspec as aiohttp's
            if not (isinstance(e, OSError) or type(e).__module__.startswith("aiohttp")):
                raise
            print(f"  the file server dropped the line ({type(e).__name__}); begun again in {wait} s", flush=True)
            time.sleep(wait)
    fades.curves()


def colours():
    from gaia_curves import BAD_DAYS, MIN_CCDS, sound
    import pyarrow.parquet as pq
    out, tally = {}, {}
    for x in fades.stars():
        path = fades.HERE / "curves" / f"{x['source_id']}.parquet"
        if not path.exists():
            continue
        t = pq.read_table(path)
        day, g, ccds, over, bp, rp = (t[c].to_numpy(zero_copy_only=False).astype(float) for c in fades.COLUMNS)
        k = np.flatnonzero(np.isfinite(day + g + over) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1])) & (ccds >= MIN_CCDS))
        k = k[sound(g[k], ccds[k], over[k])] if len(k) else k
        k = k[np.argsort(day[k])]
        if len(k) < 5:
            continue
        day, g, bp, rp = day[k], g[k], bp[k], rp[k]
        bar = max(5 * max(x["typical"], every.FLOOR), 0.02)
        faint = np.flatnonzero(g - np.nanmedian(g) >= bar)
        verdict = {}
        for name, band in (("bp", bp), ("rp", rp)):
            off = band - np.nanmedian(band)
            spread = 1.4826 * np.nanmedian(np.abs(off - np.nanmedian(off)))
            least = max(SIGNIFICANT * max(spread, every.FLOOR), 0.02)
            verdict[name] = np.where(~np.isfinite(off), "missing", np.where(off >= least, "support", np.where(off <= -least, "against", "consistent")))
        both = [int(i) for i in faint if verdict["bp"][i] == verdict["rp"][i] == "support"]
        against = [int(i) for i in faint if "against" in (verdict["bp"][i], verdict["rp"][i])]
        level = "no faint visit" if not len(faint) else "supported" if len(both) >= 2 else "against" if len(against) > len(faint) / 2 else "inconclusive"
        tally[level] = tally.get(level, 0) + 1
        out[x["source_id"]] = {"colours": level, "faint visits": len(faint), "both colours support": len(both), "a colour against": len(against),
                               "missing a colour": sum("missing" in (verdict["bp"][i], verdict["rp"][i]) for i in faint),
                               "deepest": round(float((g - np.nanmedian(g)).max()), 3), "benchmark": x["source_id"] in BENCHMARK,
                               "both colours on": [round(float(day[i] + fades.GAIA_MJD), 3) for i in both][:20]}
    (fades.HERE / "colours.json").write_text(json.dumps({"count": tally, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(tally)
    for b in BENCHMARK:
        print("benchmark", b, out.get(b, "not read"))
    for s, v in sorted(out.items(), key=lambda a: -a[1]["both colours support"])[:30]:
        print(s, v["colours"], v["faint visits"], v["both colours support"], v["deepest"])


def neighbours():
    """gaia_fades.py's neighbour check for the stars whose colours support a fade: each run of visits with both colours faint (visits within
    AGAIN of one another) a fade, then whether the stars within NEAR dimmed at the same moments. Records go to fades/guard/supported/."""
    got = json.loads((fades.HERE / "colours.json").read_text(encoding="utf-8"))["stars"]
    listed = (fades.HERE / "list.json").read_text(encoding="utf-8")
    where = {x["source_id"]: x for x in json.loads(listed)["stars"]}
    rows = []
    for s, v in got.items():
        if v["colours"] != "supported":
            continue
        days, runs = v["both colours on"], []
        for d in days:
            if runs and d - runs[-1][-1] <= fades.AGAIN:
                runs[-1].append(d)
            else:
                runs.append([d])
        made = [{"mjd": [r[0], r[-1]], "depth": v["deepest"], "confirmed": True, "stretches": [[r[0], r[-1], len(r), v["deepest"]]]} for r in runs]
        rows.append({**where[s], "longest": round(max(r[-1] - r[0] for r in runs), 2), "fades": made})
    here = fades.HERE / "supported"
    (here / "curves").mkdir(parents=True, exist_ok=True)
    for x in rows:
        (here / "curves" / f"{x['source_id']}.parquet").write_bytes((fades.HERE / "curves" / f"{x['source_id']}.parquet").read_bytes())
    fades.HERE = here
    (here / "list.json").write_text(listed, encoding="utf-8")
    (here / "ranked.json").write_text(json.dumps({"stars": rows}, indent=1), encoding="utf-8")
    fades.neighbours()


def periods():
    """gaia_fades_period.py's search (Gaia, ASAS-SN and ZTF: is the fade an eclipse that comes round?) for the stars of `neighbours`.
    When ASAS-SN's daily allowance runs out, the stars it was not asked for are asked again every hour (up to 30 times) until it
    answers, so that a queue left running reaches grade without a hand; the stars already searched are kept between tries."""
    import os

    import gaia_fades_period as period
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    period.HERE = fades.HERE / "supported"
    for attempt in range(1, 31):
        try:
            return period.main()
        except SystemExit as e:
            if "ASAS-SN's next day" not in str(e) or attempt == 30:
                raise
            print(f"{e}; asked again in an hour (try {attempt} of 30)", flush=True)
            time.sleep(3600)


def grade():
    """The grading the 529 had, for the stars of `periods`: gaia_fades_bands, _dips, _events, _orbits, _repeats and _confidence, each pointed
    at fades/guard/supported/ (they take their folder from gaia_fades_period.HERE when imported)."""
    import importlib
    import os
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    here = fades.HERE / "supported"
    steps = ["period", "bands", "dips", "events", "orbits", "alone", "repeats", "confidence"]
    mods = {n: importlib.import_module(f"gaia_fades_{n}") for n in steps}
    for m in mods.values():
        m.HERE = here
    sys.argv = sys.argv[:1]              # gaia_fades_events.py reads its workers from the command line
    for n, run in (("dips", lambda: mods["dips"].main("")), ("events", lambda: mods["events"].main()), ("orbits", lambda: mods["orbits"].main()),
                   ("bands", lambda: mods["bands"].main()), ("repeats", lambda: mods["repeats"].main()),        # bands' summary reads the three before it
                   ("confidence", lambda: mods["confidence"].main(mods["confidence"].WORKERS))):
        print(f"== {n}", flush=True)
        run()


TOGETHER_DEG, SAME, DRAWS, TOGETHER_P = 5.0, 0.01, 1000, 0.01
HELD = ("guard", "guard_lowered", "guard_none", "guard_shallow", "guard_lowered_shallow")      # as fixed; the shallower band's not added


def sound_visits(path, typical):
    """(days of a star's sound G visits, which of them are faint by gaia_fades.told's bar), read as `colours` reads them."""
    from gaia_curves import BAD_DAYS, MIN_CCDS, sound
    import pyarrow.parquet as pq
    t = pq.read_table(path)
    day, g, ccds, over = (t[c].to_numpy(zero_copy_only=False).astype(float) for c in fades.COLUMNS[:4])
    k = np.flatnonzero(np.isfinite(day + g + over) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1])) & (ccds >= MIN_CCDS))
    k = k[sound(g[k], ccds[k], over[k])] if len(k) else k
    if len(k) < 5:
        return np.empty(0), np.empty(0, bool)
    day, g = day[k] + fades.GAIA_MJD, g[k]
    return day, g - np.nanmedian(g) >= max(5 * max(typical, every.FLOOR), 0.02)


def together():
    """Fixed 25 December 2026, after the shallow band's grades were read (several of its stars, degrees apart in Cassiopeia, faint on the
    same days) and before this was run. For each graded star (supported/confidence.json): the other stars whose Gaia light is held here
    (every folder of HELD), within TOGETHER_DEG; its **share**, the part of its fade visits (`colours`' both colours on) at which one of
    them or more had a faint G visit within SAME days (the same transit). The control: DRAWS sets, each as many of the star's own sound
    visits that were not faint, drawn at random (seed 1), their share found the same way, so that Gaia's scanning of that patch of sky is
    in both. **Shared with stars degrees away** where the share is 0.5 or more and no more than TOGETHER_P of the draws reach it; **not
    shared** where the share is 0; **unsure** otherwise. A star shared so is a fade of Gaia's, most likely, not of the star."""
    here = fades.HERE / "supported"
    graded = json.loads((here / "confidence.json").read_text(encoding="utf-8"))
    col = json.loads((fades.HERE / "colours.json").read_text(encoding="utf-8"))["stars"]
    held = []
    for f in HELD:
        d = every.OUT / "fades" / f
        if (d / "list.json").exists():
            for x in json.loads((d / "list.json").read_text(encoding="utf-8"))["stars"]:
                if (d / "curves" / f"{x['source_id']}.parquet").exists():
                    held.append((x["source_id"], np.radians(x["ra"]), np.radians(x["dec"]), d / "curves" / f"{x['source_id']}.parquet", x["typical"]))
    where = {x["source_id"]: x for x in json.loads((fades.HERE / "list.json").read_text(encoding="utf-8"))["stars"]}
    cache, out, count = {}, {}, {}
    rng = np.random.default_rng(1)
    for s in graded:
        x = where[s]
        ra, dec = np.radians(x["ra"]), np.radians(x["dec"])
        near = [h for h in held if h[0] != s and np.degrees(np.arccos(np.clip(np.sin(dec) * np.sin(h[2]) + np.cos(dec) * np.cos(h[2]) * np.cos(ra - h[1]), -1, 1))) <= TOGETHER_DEG]
        faint_days = []
        for h in near:
            if h[0] not in cache:
                d, f = sound_visits(h[3], h[4])
                cache[h[0]] = d[f]
            faint_days.append(cache[h[0]])
        others = np.sort(np.concatenate(faint_days)) if faint_days else np.empty(0)

        def share(days):
            if not len(days) or not len(others):
                return 0.0
            i = np.searchsorted(others, days)
            gap = np.minimum(np.abs(others[np.clip(i, 0, len(others) - 1)] - days), np.abs(others[np.clip(i - 1, 0, len(others) - 1)] - days))
            return float(np.mean(gap <= SAME))
        fade = np.array(col[s]["both colours on"], float)
        seen = share(fade)
        day, f = sound_visits(fades.HERE / "curves" / f"{s}.parquet", x["typical"])
        normal = day[~f]
        draws = [share(rng.choice(normal, len(fade), replace=False)) for _ in range(DRAWS)] if len(normal) >= len(fade) > 0 else []
        p = (1 + sum(d >= seen for d in draws)) / (1 + len(draws)) if draws else None
        verdict = "not shared" if seen == 0 else "shared with stars degrees away" if seen >= 0.5 and p is not None and p <= TOGETHER_P else "unsure"
        out[s] = {"grade": graded[s].get("level"), "stars held near": len(near), "fade visits": len(fade), "share": round(seen, 3),
                  "control mean share": round(float(np.mean(draws)), 3) if draws else None, "p": None if p is None else round(p, 4), "verdict": verdict}
        count[verdict] = count.get(verdict, 0) + 1
        print(s, json.dumps(out[s]), flush=True)
    (here / "together.json").write_text(json.dumps({"rule": "tools/gaia_guard.py together", "count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


def tess():
    """gaia_tess.one for every star the grade reached: which sectors covered it, its TESS number, its share of the light, QLP's dips."""
    import gaia_tess
    here = fades.HERE / "supported"
    graded = json.loads((here / "confidence.json").read_text(encoding="utf-8"))
    where = {x["source_id"]: x for x in json.loads((fades.HERE / "list.json").read_text(encoding="utf-8"))["stars"]}
    kept = here / "tess_kept.json"            # each star's answer as it comes, so a refused archive costs only the star it refused
    out = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    for s in graded:
        if s in out:
            continue
        out[s] = {"grade": graded[s].get("level"), **gaia_tess.one(where[s])[1]}
        kept.write_text(json.dumps(out), encoding="utf-8")
        print(s, json.dumps(out[s])[:300], flush=True)
    out = {s: out[s] for s in graded}
    (here / "tess.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def tess_periods():
    """gaia_tess_period for the stars named after the folder's words (all the graded with TESS dips where none is named), pointed at this
    folder's supported/: the periods TESS's dips, Gaia's fade and the surveys' normal light leave open, into supported/tess_periods.json."""
    import os
    import gaia_fades_confidence
    import gaia_fades_period as period
    import gaia_tess_period
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    here = fades.HERE / "supported"
    for m in (period, gaia_fades_confidence, gaia_tess_period):
        m.HERE = here
    gaia_tess_period.main([a for a in sys.argv[2:] if a.isdigit()])


SWINGS_AT_ONCE = 400             # stars asked of spurious_signal in one query; the same value as one at a time, far fewer questions


def asked_together(star, kept):
    """gaia_fades.py's scan-angle value for `star` and up to SWINGS_AT_ONCE - 1 more of the list not yet kept, in one query.
    A star without a row reads 0, as gaia_fades.swings reads it."""
    wanted = [int(star)] + [int(x["source_id"]) for x in fades.stars() if str(x["source_id"]) not in kept and int(x["source_id"]) != int(star)][:SWINGS_AT_ONCE - 1]
    got = every.ask(f"SELECT source_id, phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal WHERE source_id IN ({','.join(map(str, wanted))})")
    rows = {int(r["source_id"]): float(r["phot_g_scanangle_sig24"] or 0) for r in got.to_pylist()}
    return {str(w): rows.get(w, 0.0) for w in wanted}


def swings(star):
    """gaia_fades.py's scan-angle lookup, asked of many stars at once, asked again while the archive refuses, each answer kept."""
    path = fades.HERE / "swings.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if str(star) not in kept:
        for wait in (30, 60, 120, 300, 600, 900, 1800, None):
            try:
                kept.update(asked_together(star, kept))
                break
            except RuntimeError as e:
                if wait is None:
                    raise
                print(f"  the archive refused ({str(e)[:40]}); asked again in {wait} s", flush=True)
                time.sleep(wait)
        path.write_text(json.dumps(kept), encoding="utf-8")
    return kept[str(star)]


fades.swings = swings

if __name__ == "__main__":
    {"list": choose, "classed": classed, "listed": listed, "blends": blends, "curves": curves, "rank": fades.rank, "colours": colours, "neighbours": neighbours, "periods": periods, "grade": grade, "tess": tess, "tess_periods": tess_periods, "together": together}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
