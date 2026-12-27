+++
title = "3,592 Gaia DR4 eclipsing-binary candidates absent from VSX: catalogue cross-matches and TESS photometric assessments"
summary = "3,592 eclipsing binaries from Gaia DR4 that VSX does not list, with Gaia's periods and each star's word from ten catalogues."
version = "1.1"
date = 2026-12-27
commit = "dac54937c339"
pdf = "release-v1.1.pdf"
based_on = ["https://gea.esac.esa.int/archive/", "https://vizier.cfa.harvard.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-23
note = "First version."
pdf = "release-v1.0.pdf"
doi = "10.5281/zenodo.25573242"

[[revisions]]
version = "1.1"
date = 2026-12-27
note = "Kostov and others' TESS quadruple candidates (2022) added as a tenth catalogue, matched by Gaia id; nothing else changed."
pdf = "release-v1.1.pdf"
+++
**DRAFT, not for citing: for review only.**

## What this is

A table of 3,592 eclipsing binary stars from Gaia Data Release 4's catalogue of eclipsing binaries (vari_eclipsing_binary) that VSX, the
International Variable Star Index, does not list: 1,694 in the northern sky and 1,898 in the southern (split at declination −5°),
with Gaia's eclipse periods, the marks the project gave them, and each star's word from ten catalogues of variable and eclipsing stars.

They come from a search of Gaia's whole sky for stars of G 10.5 to 14 that Gaia sees as single in its images, whose eclipse fit Gaia ranks 0.5 or
better (global_ranking) and whose deeper eclipse is 0.1 mag or more, and that are not in VSX. That is a selection: their number says nothing of how
many eclipsing binaries VSX lacks at large. The stars and their periods are Gaia's; what this release adds is the cross-matches and TESS's word
on each, not new discoveries: thousands of Gaia's candidates are not thereby newly found stars.

## Other catalogues

Each star was asked of nine catalogues within 3″ of Gaia's position through VizieR's mirror at the Center for Astrophysics (23 December
2026), by a rule committed before any answer was read (the project's commit 282e957): VSX (VizieR B/vsx/vsx); GCVS (VizieR B/gcvs/gcvs_cat); ASAS-SN (VizieR II/366/catv2021); ZTF (Chen et al. 2020) (VizieR J/ApJS/249/18/table2); TESS EBs (Prsa et al. 2022) (VizieR J/ApJS/258/16/tess-ebs); ATLAS (Heinze et al. 2018) (VizieR J/AJ/156/241/table4); WISE (Chen et al. 2018) (VizieR J/ApJS/237/28/table2); ASAS-3 (VizieR II/264/asas3); CRTS (Drake et al. 2014) (VizieR J/ApJS/213/9/table3). A catalogue's period agrees if it is within 1% of
Gaia's eclipse period, half it or twice it, as an eclipsing binary's period is often given at one or the other.

Version 1.1 adds a tenth: Kostov and others' TESS quadruple candidates (2022, VizieR J/ApJS/259/66/table1), two eclipsing pairs seen in one TESS light
curve, missed in 1.0. It is matched by the Gaia source id its table gives, not by position, and each of its two pairs' periods is judged by
the same rule. It lists 2 of the northern stars and 0 of the southern; nothing else in the release is changed.

| | North | South |
|---|---|---|
| Listed with Gaia's period | 152 | 116 |
| Listed, with another period only | 452 | 195 |
| Listed, with no period given | 6 | 6 |
| In none of the ten | 1,084 | 1,581 |
| Reply not complete | 0 | 0 |

In the north: ASAS-SN 130 (93 with Gaia's period), TESS EBs (Prsa et al. 2022) 6 (2 with Gaia's period), ATLAS (Heinze et al. 2018) 571 (99 with Gaia's period), TESS quadruples (Kostov et al. 2022) 2 (1 with Gaia's period). In the south: ASAS-SN 101 (74 with Gaia's period), TESS EBs (Prsa et al. 2022) 10 (2 with Gaia's period), ATLAS (Heinze et al. 2018) 269 (76 with Gaia's period). VSX, GCVS, ZTF (Chen et al. 2020), WISE (Chen et al. 2018), ASAS-3, CRTS (Drake et al. 2014) list none of them. Each of these catalogues' queries was checked at a star of
its own and found it, so these are absences: stars of G 10.5 to 14 are mostly too bright for ZTF and CRTS, and those bright enough for GCVS and
ASAS-3 are mostly in VSX already, which these were chosen not to be.

So 2,665 of the 3,592 have no entry in any of the ten, and 3,324 none with Gaia's period.
That a star is not in these lists does not make it new: SIMBAD did not answer at the time, and catalogues not read here may hold some. Where ATLAS's
period does not agree, it is given as ATLAS gives it; this release does not say which is right.

## TESS

Each star's Gaia eclipse period was put to TESS by a test committed before any of this light was read (the project's commit 1c00536,
`tools/gaia_unlisted_tess.py`). Dips were found in MIT's quick-look light curves of every TESS sector (hourly medians; a dip is 2 hours or more in a
row, more than 5 times the hour-to-hour scatter and 0.02 mag below the usual), and a period keeps them when every dip falls within 0.02 of two phases.
Gaia's period P is **borne out** when P or 2P keeps the dips and none of 0.97P, 1.03P, 1.94P or 2.06P does; **not borne out** when neither P nor
2P keeps them; **not settled** when a period 3% off keeps them too; **not testable** with fewer than 4 dips or no light.

| | North | South |
|---|---|---|
| Borne out | 477 | 540 |
| Not borne out | 855 | 947 |
| Not settled | 6 | 2 |
| Not testable | 355 | 408 |
| Not read | 1 | 1 |

So of the 2,827 testable, Gaia's period is borne out for 1,017. "Not borne out" is strict: one
stray dip, a neighbour's eclipses in TESS's large pixels, or a period off by a small part of a per cent over TESS's years fails it. It says TESS's
dips do not keep Gaia's period exactly, not that the period is wrong, and gives no period of its own. A TESS sector that MAST lists twice would
have its dips counted twice: asked again on 23 December 2026 (`tools/gaia_tess_duplicates.py`), MAST listed a sector twice for 0 of the
3,590 stars it answered for (2 not answered), and the TESS loader now keeps one product a sector.

### A candidate period from TESS's dips, exploratory

For the stars not borne out with 8 dips or more, the longest period from 0.2 to 50 days that keeps every dip was searched for blind
(`tools/gaia_unlisted_tess_own.py`, fixed before it ran at the project's commit 5d7f9e6), against the same search on the star's dips scrambled
once, each dip moved to a time drawn evenly within its own run of TESS light. That test failed as fixed: the scrambled dips found a period too
often (10% to 64% by number of dips, against the 5% allowed), so no period was taken from it. A second test was fixed after that failure, and
after the false rate by number of dips had been seen, before any of its scrambles was run (commit c8162d5): each star a period was found for has
its dips scrambled 19 more times, and the test is **passed** only if no scramble finds one (p 0.05). This is not blind to the data, as the first was.

| | North | South |
|---|---|---|
| Passed | 280 | 324 |
| Failed | 173 | 208 |

These are candidate periods of the dips' recurrence, given as exploratory evidence, not established periods. p 0.05 is each star's own: across this
many stars it is not a 5% rate of false ones among those passed, and up to 5% of all those searched may pass by chance. The scrambles move each dip
evenly between the first and last dips of its run of TESS light, gaps included, not only to times TESS was watching, so the test's chance is not
exactly that of TESS's real coverage. The longest period that keeps every dip need not be the star's: it may be a multiple, or a neighbour's in TESS's
21″ pixels. And the second run checked that the light read again gave the same number of dips, not the same times. The columns give the candidate
period for every star the search found one for, its p, how many of the 19 scrambles found a period, and whether it passed.

## The marks

Six marks were looked for (`tools/gaia_pairs_strange.py`): Gaia's orbit from velocities or motion on the sky at a period no simple ratio of the
eclipses' ("orbit disagrees"); a path on the sky that bends ("path bent"); a companion at least as heavy as the star and too faint to see ("heavy
dark companion"); infrared that no star of that colour has ("infrared excess"); light that does more than eclipse ("light does more"); and eclipses
more than 50 days apart ("long period", not strange by itself, marked so the strange among them are seen). Counts over both skies: infrared excess 4, light does more 51, long period 266, orbit disagrees 834, path bent 382; none has the heavy dark companion. 1,371 stars have one or more. A mark is a reason to look, not a finding: of the stars whose disagreeing
orbit came from velocities, TESS showed Gaia's eclipse period wrong for 174 of the 346 tested and the eclipses' period right for 10 (the project's release
of those 174).

## The table

`unlisted_pairs.csv`, one row a star: sky; gaia_dr4_source_id; ra_deg, dec_deg (epoch 2016.0); g_mag; bp_rp; parallax_mas; gaia_eclipse_period_d
(1 / vari_eclipsing_binary's frequency); gaia_eclipse_reference_time (Gaia's, in BJD − 2455197.5); primary_depth_mag, secondary_depth_mag,
secondary_phase, global_ranking and model_type (Gaia's); marks (separated by "; "); gaia_orbit_solution and gaia_orbit_period_d (nss_two_body_orbit,
for the marked); catalogue_verdict ("listed with Gaia's period", "listed, other period", "listed, period unavailable", "not found" or "query failed or
incomplete"); catalogues_listing; catalogues_with_gaia_period
(each catalogue with the period it gives); tess_dips (the dips found, empty where no light was read); tess_verdict; tess_candidate_period_d (the longest
period that keeps every dip, exploratory); tess_period_test_p; tess_period_test_scrambles_with_a_period (of 19); tess_period_test_status ("passed" or
"failed"; empty where the second test did not reach the star).

## Files

- `unlisted_pairs.csv`: the table. `results.json`: its counts.
- `pairs.json`: Gaia DR4's rows for the stars, by sky, as the table was made from them. `marks.json`: the marked stars' marks and orbits.
- `catalogues.json`: each star's answer from the nine catalogues of 1.0, as VizieR gave it, by sky. `kostov.json`: Kostov and others' table,
  the tenth, as VizieR gave it on 2026-12-27.
- `tess.json`: each star's TESS verdict and dips, as `tools/gaia_unlisted_tess.py` gave them, and its own period and verdict where
  `tools/gaia_unlisted_tess_own.py scrambles` reached it, by sky.
- `LICENCES.txt`: whose each file is.
- `SignalSearchYoke-source-dac5493.zip`: the code at commit dac54937c339 of <https://github.com/Ryan-Clinton/SignalSearchYoke>.
  `python tools/gaia_unlisted_release.py check FOLDER` makes the table and every count again from this folder's files alone.
