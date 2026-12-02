# Method and presentation: twelve audits

Set on 1 December 2026, at commit a0993b9 (report 1.13). The table gives where each stands.
The audits in [audits.md](audits.md) ask whether the results are correct and
can be made again. These ask what the method is, how it differs from turboSETI
and BLISS, what in it is new, and whether a reader can tell.

They follow a researcher's comment on the project: the most useful thing would
be a very clear table at the top comparing the method's features with
turboSETI's and BLISS's; it is not clear that the report explains what the
method is at all; and setting it out like an actual paper, by hand, would help
the author get to grips with it.

The list is a proposal. Each finding gets its verdict when its audit is run,
as in audits.md, and every entry below is to be checked against the code, the
other pipelines' source and published work before it is stated anywhere.

## Status

| ID | Audit | Phase | Priority | Status |
|---|---|---|---|---|
| M01 | Algorithm and methodology | 1 | critical | **written** (1 December 2026), re-audited the same day: [method.md](method.md); the report's text waits for its next version; see below |
| M02 | turboSETI comparison | 1 | critical | **written** (1 December 2026): [method-turboseti.md](method-turboseti.md); the report's text waits for its next version; see below |
| M03 | BLISS comparison | 1 | critical | **written** (2 December 2026), re-audited the same day: [method-bliss.md](method-bliss.md); a fault found in BLISS's flag counts, measured; the report's numbers wait for its next version; see below |
| M04 | Originality and novelty | 1 | critical | **written** (2 December 2026): [method-originality.md](method-originality.md); no new detection algorithm; the cadence test distinct, none like it found so far; see below |
| M05 | Performance attribution | 1 | critical | not started |
| M06 | Scientific paper structure | 2 | critical | not started |
| M07 | Technical feature comparison | 2 | critical | **written** (2 December 2026), re-audited the same day: [method-comparison.md](method-comparison.md); see below |
| M08 | Mathematical methodology | 2 | high | not started |
| M09 | Scientific literature and citations | 2 | high | not started |
| M10 | Figures and visual explanations | 2 | high | not started |
| M11 | Researcher onboarding | 3 | high | not started |
| M12 | Author understanding | 3 | critical | not started |

## Order

| Step | Audits | What it gives |
|---|---|---|
| 1 | M01, M02, M03 | the whole method and the comparison, written down |
| 2 | M04, M09 | what is original; the literature |
| 3 | M05 | why the recovery differs |
| 4 | M07, M08, M10 | the feature table, the mathematics, the diagrams |
| 5 | M06 | the proposed paper structure |
| 6 | M11, M12 | a guide for other researchers; the author's learning material |

Proposed: steps 1 and 2 change no production code and run no major experiment,
so that what exists is established before deciding what more is needed.

## What each audit covers

**Phase 1: what has been built**

- **M01. Algorithm and methodology.** Exactly how the search works, traced
  through the source from raw telescope data to the final verdict. At each
  stage: what the code does, why, the mathematics it uses, what it assumes,
  and where it might fail. The stages, to be corrected against the code:
  telescope observations; reading and preprocessing; noise estimation and
  normalisation; Doppler-drift search; detection and desmearing; hit
  extraction and measurement; ON/OFF cadence association; candidate
  classification; interference vetting; final verdict.
- **M02. turboSETI comparison.** Every meaningful algorithmic difference from
  turboSETI.
- **M03. BLISS comparison.** Equivalent capabilities, architectural
  differences and limitations against BLISS.
- **M04. Originality and novelty.** Which techniques are new, which are
  already published, and which combine established ones. Which of these the
  evidence supports: a novel detection algorithm; an improvement to an
  existing one; a novel combination of existing techniques; a more effective
  implementation of established ones; a different trade-off between recovery
  and interference rejection.
- **M05. Performance attribution.** Why more planted signals are recovered
  under some conditions: the search algorithm, desmearing, drift resolution,
  detection thresholds or cadence matching. An ablation study, proposed and
  not measured: the full search as the baseline; then without advanced
  desmearing; with coarser drift resolution; without shadow hits; with
  simplified ON/OFF association; with conventional noise estimation; without
  candidate refinement.

**Phase 2: the paper and its presentation**

- **M06. Scientific paper structure.** Report 1.13 against the structure of
  established radio astronomy and SETI papers. Proposed: abstract;
  1 introduction; 2 related work; 3 methodology (algorithms, equations,
  feature comparison); 4 experimental design (datasets, injections, controls,
  acceptance criteria); 5 results (recovery, interference rejection,
  computing time); 6 discussion (interpretation, failed experiments,
  limitations, originality); 7 conclusions; 8 data and code availability;
  9 author contributions and AI disclosure; references and appendices. The
  report stays as the technical record; the paper would sit beside it and
  refer to it.
- **M07. Technical feature comparison.** A table of the three pipelines, every
  entry checked against source code and published documentation. The
  dimensions are below.
- **M08. Mathematical methodology.** The equations, assumptions and
  statistical techniques that need to be written out.
- **M09. Scientific literature and citations.** Whether existing research is
  adequately acknowledged, and whether related work has been overlooked.
- **M10. Figures and visual explanations.** Where diagrams, waterfall plots,
  illustrations of the algorithm and performance curves would explain the
  method better than text.

**Phase 3: accessibility and outside scrutiny**

- **M11. Researcher onboarding.** Whether an unfamiliar researcher can
  understand, install, evaluate and reproduce the project without help.
- **M12. Author understanding.** A structured learning guide from which the
  author can understand and independently explain each major part. Topics:
  how radio telescope data is represented; how narrowband signals are
  detected; Doppler drift and desmearing; how the search differs from
  turboSETI and BLISS; the ON/OFF cadence test; how interference is
  identified; why the experiments' recovery rates differ. For each, the
  implementation in plain English before the mathematics, short enough to
  read and talk through. The author reads and asks; no written work.

## M07's dimensions

Filled in [method-comparison.md](method-comparison.md), each row checked against
the source, with what each pipeline can do, how it was run here and what was
measured kept apart.

## What is already here to start from

Noted when this list was saved, not audited:

- [comparable.md](comparable.md) section 1 has a table against the published
  searches, brought up to date on 11 November 2026: a start for M07.
- Audits 3 and 7 of [audits.md](audits.md) cover turboSETI and BLISS, but ask
  whether the comparisons are fair: a start for M02 and M03.
- The report's BLISS comparison gives results for BLISS's own event stage and
  for this search's ON/OFF test, with and without shadow hits: part of what
  M05 asks.

## M01. Algorithm and methodology: 1 December 2026

**Verdict:** the method can be traced whole through the code, and the report
explains it in one bullet. [method.md](method.md) now sets it out, checked
against the source at `ee3d179`. No production code changed. Nothing found
bears on a published recovery figure, and none was measured again.

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M01-01: the report does not explain the detection algorithm | critical | **confirmed; built in part.** `docs/seti.md` describes the stages, spread through its history. method.md gives them in one place; the report's Method section is **planned** for its next version, as 1.13 is deposited. |
| M01-02: detector, cadence test and vetting not separated | high | **confirmed; built in part**, the same way. |
| M01-03: one noise estimate for every drift of a box width | high | **confirmed; known** (audits.md F9-02). Stated: 28 groups for 783 drifts. |
| M01-04: an OFF look that can't be measured counts as clear | high | **confirmed; known** (A11-01). Stated with its measured effect: none of 1,384 candidates on 12 blocks. |
| M01-05: the hit cap | high | **confirmed; known** (A6-01). Stated with its measured cost. |
| M01-06: the detector's S/N and the track's are different statistics | high | **confirmed; stated.** |
| M01-07: association is greedy and directional | medium | **confirmed; known** (A11-03, A11-04). Stated. |
| M01-08: block ends are not searched | medium | **confirmed; stated with its size**: 421 channels at each end, 0.08% of a block. |
| M01-09: spectral kurtosis not defined | medium | **confirmed in part.** The code defines it; the report does not name it. Before its block scaling it is a fixed multiple of the usual estimator (checked numerically). Stated. |
| M01-10: "with the smear removed" is too strong | medium | **confirmed; planned** for the report's next version (`tools/report.py`). method.md says what is done. |
| M01-11: the curved search is not production | medium | **confirmed; stated.** |
| M01-12: ranking scores are heuristic | medium | **already stated** in `ranking.py`; repeated. |
| M01-13: the ranking keeps a band term that version 6 took out of the verdict | medium | **confirmed; stated.** Whether to keep it belongs to a new ranking version, with F12-07. |
| M01-14: data sanity is not in the sorting key | medium | **by design, already stated** in `ranking.py`; repeated. |
| M01-15: the checks are not independent confirmation | medium | **already stated** (`vetting.CHECKLIST`); repeated. |
| The number of trial drifts, given as about 785 | low | **wrong: 783**, reaching ±3.99 Hz/s (the search's own `Plane`). |
| `docs/seti.md`: shadow hits never matched in the cadence test | low | **found while checking; fixed.** They are matched in OFF looks, where one vetoes. |
| Coarse frequency and drift at fast drifts (A6-08), not in the review's failure list | low | **found while checking; stated** in method.md. |
| The proposed layout of a methodology section | | **kept for M06.** method.md follows most of it. |

### M01, re-audited at 015f1e8, 1 December 2026

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M01-R01: "30 at the matched rates" | medium | **confirmed; fixed.** The cuts differ by session (30 and 30 in 2017, none in 2016, 8 and 5 in 2019). The one search made to serve every cut is now described, with F9-03's measurement. |
| M01-R02: close pairs left out | medium | **confirmed; stated**, with A6-03's conditions. |
| M01-R03: the noise of a box as the square root of its width | medium | **confirmed in part; stated.** True of independent channels; the measured ratio to it is given beside. |
| M01-R04: the matching equation's units | low | **confirmed; fixed.** |
| M01-R05: checks 7 and 9 without a measured occupancy | low | **confirmed; fixed.** |
| M01-R06: "unexplained means these checks found nothing" | low | **confirmed; fixed.** |
| M01-R07: the 2016 failure left out | medium | **confirmed; stated** from audit 5's measurements. That it comes of interference being complex or variable is not what was measured, and is not said. |
| M01-R08: check 7's two drift windows overlap, so the measured chance counts some hits twice | medium | **confirmed, narrower than described; measured.** Drifts are whole steps rounded to four decimals, so it is only a candidate at exactly two steps, and only hits of zero drift. Counting twice raises the chance, so the check is too lenient there. Of 83 such candidates (of 3,622 in the sweeps, control B and control C), every recorded chance is made again, and one would cross 5%: HIP17147's at 1,559.892547 MHz (S/N 46), 0.076 to 0.017, which version 6 leaves unexplained. None of control B's or C's candidates changes; the planted signals of version 6's adoption were not made again (versions 5 and 6 share check 7). One of the two candidates behind the 2016 session having no matched cut (1,624.997781 MHz) is at two steps: 0.264 to 0.182, still no sign. So that reading stands. **Not measured:** planted signals, and draw 2's candidates under S/N 30, so counts at lower cuts may move. Production is unchanged; the correction is **planned** for the next version of the checks. `tools/lookalike_checks.py`, `tests/test_lookalike_checks.py`. |

## M02. turboSETI comparison: 1 December 2026

**Verdict:** the differences are real and are now set out in
[method-turboseti.md](method-turboseti.md), checked against turboSETI 2.3.2's
source and measured where that was not enough. No production search code
changed. No published count changes. Two things in how the comparison is
described do: turboSETI does not reach ±4 Hz/s, and equal S/N numbers are not equal thresholds.

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M02-01, 02: direct sums over the smear against a one-channel tree | critical | **confirmed; stated.** Known before this project (Margot, Choza); also in BLISS and hyperseti. |
| M02-03: the drift step is the same | high | **confirmed; stated.** "±4 Hz/s for both" is **wrong**: see below. |
| M02-04: noise | high | **confirmed; stated**, with the scale measured here: turboSETI's 10 is about 44. |
| M02-05, 06, 07: hits, ON looks, OFF test | high | **confirmed; stated.** turboSETI's OFF window is ±1,168 Hz (2017), not its top-hit window. |
| M02-08: zero drift | medium | **confirmed; known** (audits.md F3-01). |
| M02-09: computing | high | **confirmed; stated.** No speed is claimed. |
| M02-10: the diagnostic's top-hit window over 16 spectra, not 15 | high | **confirmed; fixed** (`turbo_checks._window_hz`), and in `turbo_diag.write_ours`, where it only fills columns `find_events` does not read. 16 blocks run again: 3 signals move from "another hit in the window" to "no hit at SNR 5". |
| M02-11: the OFF losses judged by the wrong window | high | **confirmed; fixed** (`turbo_checks.stage`). All 5 OFF losses stand. |
| M02-12: "SNR 10 ≈ 3.3 σ" | high | **confirmed; fixed** in comparable.md and in research/comparable-pipelines.md, which had it too. It is 33. The other notes had it right. "true σ" for this search's noise also taken out. |
| M02-13: "with the smear removed" | high | **known** (M01-10): **planned** for the report's next version. The README's "desmeared drift sums" changed now. |
| M02-14: the crossed experiment left out of the report | medium | **confirmed; planned** for its next version, as exploratory, and only beside the result at approximately rescaled thresholds (below). |
| M02-15: searching once and cutting | medium | **confirmed; measured** on the 16 blocks. Searched at 10 and 30 (unplanted), the numbering of hits is the whole difference in event rows. Distinct false candidates over the 19 wrong choices are the same in every block at six cuts, four of them by numbering alone. The other 290 blocks not measured. |
| M02-16: an extra DC channel blanked in turboSETI | medium | **confirmed; counted.** The tracks of 8 of 33,660 planted signals pass within a channel of it; turboSETI found none of them. |
| M02-17: the comparator's version not enforced | medium | **confirmed; fixed.** `seti.need_turboseti` refuses any version but 2.3.2, and the install commands name it. The freeze already pinned it. |
| turboSETI stops at ±3.83 Hz/s (2017, 2019) and ±3.78 (2016) | high | **found while checking; measured**: whole drift blocks only. 471 of 33,660 planted signals lie past what it can be credited with. This search found 93 of them at 10 and 42 at 30. In 2017 at 30, 4,509 against 442 without them. **Planned** for the report. |
| The crossed counts compare equal numbers on different scales | high | **found while checking; stated.** This search at 50 finds 368 where turboSETI at 10 finds 220 (1.7 times), against 1,166 at 10. The relative advantage left grows with drift. **Planned** for the report. |
| turboSETI's following window, proportional to the measured drift, is a few Hz at slow drifts | low | **found while checking; measured**: it lost 9 signals there at S/N 10. |
| Margot's 5.7% is not turboSETI's recovery in general | medium | **confirmed; fixed** in comparable.md. |
| The proposed paragraph for the paper | | **reworded**: "improved recovery" without the scale and the sessions says more than was measured. Kept in method-turboseti.md for M06. |

### M02, re-audited at 6a22ccb, 1 December 2026

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M02-R01: "equal strength" claims more than the calibration gives | high | **confirmed; fixed.** "Approximately rescaled thresholds", with the calibration's limits (slow signals found by both, one session). |
| M02-R02: the gap left grows with drift only in relative terms | medium | **confirmed; fixed.** Both given by drift; the cause left to M05. |
| M02-R03: the renumbering tested directly at two cuts, on unplanted blocks, and compared in totals | medium | **confirmed; checked from the records.** No block's count differs at any cut. The directly searched cuts and the numbering-only ones are told apart. |
| M02-R04: 8 signals is not a bound | low | **confirmed; fixed.** |
| M02-R05: only the strongest first-look hit was followed | low | **confirmed; measured.** Every first-look hit followed: each of the 9 has one of its own, none is followed into each later look, and no other reaches their hits. The cause stands. |
| M02-R06: records reused whatever code made them, and only counted | medium | **confirmed; fixed** (a code fingerprint in each record; `tables` refuses anything but the 16 blocks by the current code; tested). The 16 blocks were run again: everything both records hold is equal. |
| M02-R07: four descriptions | low | **confirmed; fixed.** The block-end entry was wrong in one more way: turboSETI uses no shoulders. |

## M03. BLISS comparison: 2 December 2026

**Verdict:** the differences are real and are set out in
[method-bliss.md](method-bliss.md), checked against BLISS `2b98afe` and
measured where the source was not enough. The counter fault the audit
suspected is real and reproduced; with it taken out, the hybrid finds 4,069
at 30, not 4,048, at the same cut and false rates, and BLISS's own event
stage still reaches no matched cut. The conclusion stands. No production
search code changed; every record is as published, and report 1.13 is
deposited, so its numbers are **planned** for its next version.

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M03-01: smear compensation is shared | high | **confirmed; known** (M02-01). Stated: both sum over a box. |
| M03-02: the noise estimators differ, so equal S/N is not an equal threshold | high | **confirmed; stated.** Not measured: BLISS's S/N against this search's on the same signals (M05). |
| M03-03: drift grids and box widths differ | medium | **confirmed in part.** Worked from the files' own resolution: BLISS sums 785 drifts to ±4.00007 Hz/s in 2017 and 2019, its float count of steps 784.0000000000001 rounding up to include the top; 762 from −4.0043 to +3.9938 in 2016. This search: 783 to ±3.99 (2016: 761). Not "upper-exclusive": BLISS includes its top. Its box is rounded to the nearest, this search's up: they differ at 354 of 785 drifts, 1 to 26 channels against 1 to 27. |
| M03-04: BLISS's filters drop detectable signals | high | **confirmed; known** (step 11). Counted: 2,859 planted signals at S/N 10 lose a three-look hit to the filter; 215 under 0.15 Hz/s, 2,079 from there to 2.378, 565 above. Configuration, not capability: both filters are options. Without them: M05. |
| M03-05: BLISS's 8-bit flag counters can wrap | high | **confirmed and reproduced; measured.** On the pinned GPU module a line with 256 flagged samples counts 0 and is dropped at S/N 324; only counts from 256 to 255 plus 10% of the line are hit, which can happen from 2.378 Hz/s (2016: 2.449). All 121 blocks run again repeat their records; with counts taken whole the filter keeps 98 more hits on planted blocks at S/N 5, 3 on unplanted ones. The hybrid at 30: 4,069 (22 gained, 1 lost, all gained at the strongest level, 2.54 to 3.23 Hz/s); this search ahead by 3.39 points (2.44 to 4.43), not 3.55. BLISS's own stage finds 5,021 at 10, not 4,978, with the same false rates. A patch is prepared, since replaced (M03-R01), and **nothing was sent to BLISS's authors**. The comparison keeps the pinned module. |
| M03-06: event association differs | high | **confirmed; stated**, with BLISS's distance worked out: 5 kHz at equal drift, and at 2 Hz/s the drift hardly counts. |
| M03-07: this search's stage needs no three detections | high | **confirmed; known** (shadow hits and measurement along the track, method.md). Stated with what it costs as well: 17 of 28 signals BLISS finds at 10 are lost to OFF evidence. |
| M03-08: the hybrid is not an ablation | high | **confirmed; fixed** in comparable.md, the results page (made again from its record by `matched_tables.py`, the record untouched) and method-bliss.md. The same wording in `matched.add_bliss_judge`'s docstring is **planned**: the run above fingerprints matched.py, and an edit would refuse its records. The report's wording is **planned** for its next version. |
| M03-09: the port not shown equal to BLISS on whole blocks | high | **known** (BL-02). Stated. |
| M03-10: the port's arithmetic is not BLISS's | medium | **confirmed, narrow; measured.** BLISS returns its distance as a float: the two part only within a float's rounding of 50 (a pair 4,999.99998 Hz apart; tested). With BLISS's arithmetic beside the port, blocks 35, 129, 49 and 139 at 10 and 30, 640 cases: 57,321 events, every one the same. The cache left out changes nothing, as every pair is asked one way (tested). Unequal durations: both use the second hit's. |
| M03-11: hit order changes event membership | medium | **known** (BL-05, step 11). |
| M03-12: tables and the hybrid read BLISS records without their pins | high | **confirmed; fixed** (`matched.bliss_record_problems`, used where records are written, judged and tabled; `tools/report.py` likewise; tests in `tests/test_bliss_pad.py`). Every table is made again the same. |
| M03-13: documents lay differences to causes | medium | **confirmed; fixed** in comparable.md (two places) and the results page. |
| M03-14: one session | high | **confirmed; stated.** The 2019 run is possible since BL-04 and is in M05's list. |
| M03-15: speed not shown | medium | **confirmed; stated.** No benchmark was made and none is claimed. |
| BLISS's GPU can't hold a peak within 7 drifts of the bottom or 6 of the top | medium | **found while checking; counted.** Hits peak only from −3.93 to +3.94 Hz/s; 31 planted signals of 2017 lie past it (2016: 23, 2019: 6). |
| BLISS's CPU backend's filter drops every hit | medium | **found while checking; explained**: it counts the wrong flag, reads the count at a hit's first cell, and wraps too. It explains step 11's unexplained CPU result; neither the comparison (GPU) nor the port's check (CPU, filter off) is touched. In the patch. |
| The port's array version "checked on 600 random cadences" | low | **found while checking; fixed.** Those held 8 events, in 2 cadences; `tests/test_bliss_events.py` asks it on cadences that keep events. |
| The same-hit control | medium | **confirmed; stated**: the large difference is on the two crowded blocks; on the eight chosen beforehand, 13 against 18. |
| The proposed paragraph for the paper | | **kept**, reworded to what was measured: one session, one configuration, no advantage in general. |
| M07's table and M05's experiments | | **prepared**: the table in method-bliss.md, from the source; M05's experiments listed there, none run. |

### M03, re-audited at 6161f67, 2 December 2026

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M03-R01: the patch held counts at 255 and let them meet any larger minimum | high | **confirmed; fixed.** At 80% of a 416-sample line it would have kept 255 where 333 are needed, and a maximum over 255 could not be tested. Replaced by an exact count: `hit_search` counts each hit's flags again, whole, along its line on the mask, and a hit's counts are 32-bit; the plane's stay 8-bit, so no memory is added on the GPU. That serves every backend, `bland` included, and every filter, minimum or maximum. Split, as suggested, into three patches that each stand alone: the CPU's wrong flag (also in `bland`), the CPU's count at the first cell, and exact counts. |
| M03-R02: the patch check did not fail on what it measured | high | **confirmed; fixed** (`tools/bliss/flag_patch_check.py`). It refuses a module that is not 2b98afe with exactly the three patches, built after them; checks every flag's count against the mask on the GPU and the CPU; runs seven filters, minimums and a maximum under and over 255; adds the same lines 1,000 over the mean, which the comparison's high kurtosis threshold flags (the lines at 20 are too weak to); and exits 1 on any difference or if a counter never passes 255. Passed with the three patches: every count whole and every filter's choice the whole count's, on both backends, with counts over 255 for every flag, where a wrapped count would have chosen otherwise for 5 to 38 hits under nearly every filter. It refuses the pinned module. |
| M03-R03: float-only ties part the port from BLISS away from 50 too | medium | **confirmed; tested and reworded.** Distances of 10.0000001 and 10.0 are one float: BLISS keeps the first hit, the port the nearer (`tests/test_bliss_events.py`). The measured 640 cases are agreement on those cases, as now said; `bliss_event_precision.py` already used BLISS's own arithmetic there, ties included. |
| M03-R04: BLISS's own stage measured again at three cuts | medium | **confirmed in part.** The curve was measured again at 10, 30 and 100 only, now said wherever the correction is. That it reaches no matched cut does not need the rest: a cut is matched only if every higher one is at most 0.1 a block, and at 100, the highest, it is 4.54. |
| M03-R05: the run's records checked by code and a flag only | medium | **confirmed; fixed** (`tools/bliss_flags.py`). On loading, each block's BLISS pins are checked in both runs, the published records it was compared with are checked as the tables check them, its signals must be the block's, and its published half is compared with them again. The fingerprint is split: measuring (the measuring files, with this tool's summing functions left out) and summing (`matched_tables.py`, `independent.py`, `matched.py`, the tool), recorded beside it. The 121 records were moved to the new fingerprint by `restamp`, which first shows from git that the measuring code of 97b5fe5 is today's; no block ran again. Every table is the same. |
| M03-R06: the GPU's neighbourhood also stops peaks near the plane's frequency edges | low | **confirmed; stated**: 7 channels at the lower edge, 6 at the upper. |
| M03-R07: two descriptions | low | **confirmed; fixed.** The introduction had been changed from M04 to M03 in error: it now names both. "No limit" now says no limit can be set, and gives the GPU's buffer. |

## M04. Originality and novelty: 2 December 2026

**Verdict:** no new detection algorithm. The detector's parts are published
(de-Doppler summation, a box over the smear, kurtosis, blanking and searching
again). What distinguishes the search from turboSETI and BLISS is the
cadence test; no published equivalent of it was found, but the literature has
not been searched in full (M09). It finds more planted signals in 2017 and is
also where 2016's false candidates come from. Set out in
[method-originality.md](method-originality.md), checked against the code at
`55eec96` and the references that could be reached. No production code
changed and nothing was measured again.

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M04-01: drift summation is not new | high | **confirmed; known** (M02-01). Siemion 2013 and Price 2020 checked. |
| M04-02: smear compensation is published | high | **confirmed; known** (M02-01, M03-01, M07-01). hyperseti's page checked: a box by drift trial. |
| M04-03: noise on the summed lines, by width | high | **confirmed; known.** Its limit (one drift stands for its width and the opposite sign) is in method.md. Houston 2025 not reachable: for M09. |
| M04-04: blanking and searching again is published | medium | **confirmed.** hyperseti's page checked. |
| M04-05: looking below the threshold is published | high | **confirmed in part.** `vetting.py` already names it as blc1's step 2; Tao et al. 2022 (FAST) note it in reference beams. Sheikh and Smith 2021 were not reachable. The MNRAS reference given (495, 479) is **wrong**: it is a radio catalogue of M83. |
| M04-06: event association | high | **confirmed** from `onoff._events`. Stated as none found, not as new. |
| M04-07: measuring along the track | critical | **confirmed**; its S/N being a maximum over many tries is **known** (method.md). |
| M04-08: the checks adapt blc1 | high | **confirmed; known** (`vetting.py` says so). SETI@home's ranking, grouping over years and birdies checked from Anderson et al. 2025's abstract; occupancy not in it. |
| M04-09: the ranking is a heuristic | medium | **confirmed; known** (`ranking.py`). |
| M04-10: kurtosis is published | medium | **confirmed.** hyperseti's page checked; Painter 2025's `pickles` already read (comparable.md). |
| M04-11: the comparison is worth having | high | **confirmed.** 13,310 planted (2017) checked; 4,069 for the hybrid is M03's correction. |
| M04-12: 2016's false candidates come from the distinct part | critical | **confirmed; known** (audits.md A5-02): 3,409 of 3,938 are one hit and two tracks. Already measured there: two ON hits would remove 86% of them for 11% of the signals found at 30. Which rule causes 2017's recovery is M05's. |
| M04-13: no section on what is new | medium | **confirmed; fixed**: method-originality.md. The report's next version takes it. |
| M04-14, 15, 16: hyperseti, Houston, blc1 to be credited | high | **confirmed in part; fixed** in method-originality.md. Houston's two papers are listed as not checked. |
| M04-17: `vetting.py`'s docstring calls a known band "indicated" | medium | **confirmed**: version 6 makes it context (`IN_FORCE_BANDS_AS_CONTEXT`). **Planned**: the file's bytes are fingerprinted by the tools whose records the results rest on, so the edit waits for the next change to it that runs them again. |
| M04-18: `searching.py`'s docstring says the signal grows as N | medium | **confirmed**: a smeared tone's power is fixed; the box collects all of it where one channel takes about 1/N. method.md already says it right. **Planned**, as M04-17. |
| M04-19: the README overstates the cadence test | high | **confirmed in part; fixed**: it now says the test asks whether a signal is the target's or local interference, and that it failed the false rate in 2016. |
| M04-20: the cadence test not checked against all pipelines | high | **confirmed; stated.** SonATA, seticore, UCLA, the ATA and FAST multibeam listed for M09. |
| M04-21: curved tracks outside the claims | medium | **known** (method.md, README). |
| M04-22: no improvement yet laid to one technique | high | **confirmed; stated.** M05. |
| The proposed paragraph for the paper | | **kept, reworded**: the 2016 cost in it, and "none found" rather than "distinguishing" against all work. |
| The references | | **kept with what was checked**; the M83 paper dropped. |

## M07. Technical feature comparison: 2 December 2026

**Verdict:** the sixteen dimensions are filled in
[method-comparison.md](method-comparison.md), checked against this repository
at `a52bf8a`, turboSETI 2.3.2 as installed and BLISS `2b98afe`, with a short
table for the paper. No production code changed, no experiment was run and no
record moved. Nothing in it says one pipeline finds more, runs faster or uses
less memory.

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M07-01: smear compensation is shared with BLISS | high | **confirmed; known** (M02-01, M03-01). Stated as an implementation difference: rounded up against nearest, 354 of 785 drifts. |
| M07-02: no finer drift resolution | high | **confirmed; known** (M02-03). |
| M07-03: S/N thresholds are not equivalent; noise shared across a width | high | **confirmed; known** (M01-03, M02-04, M03-02). Stated beside the estimator. |
| M07-04: drifts summed and where a hit can peak differ | high | **confirmed; known** (M02, M03). Both given, for all three. |
| M07-05: complexity needs qualifying | high | **confirmed, with a correction.** BLISS's first pass is not like this search's: its kernels add every channel of every box for every drift, $N_f N_t \sum_d w_d$, where this search builds each box once. Hit extraction and events given in their own columns. |
| M07-06: width kept apart from the smear box | medium | **confirmed; stated.** |
| M07-07: no frequency refinement | high | **confirmed; stated.** The strong signals counted as missed for measurement error are A6-08's, cited. |
| M07-08: turboSETI's parallelism understated | medium | **confirmed in part.** Numba and Dask are there; but Dask splits coarse channels, and every comparison here passes one coarse channel a block, so it could not have split one. BLISS: no threads or OpenMP in its source, rather than "not established". |
| M07-09: GPU capability against what was run | medium | **confirmed; stated.** turboSETI's GPU off here; BLISS's on. |
| M07-10: memory not benchmarked | high | **confirmed, with two corrections.** BLISS's hit search also keeps a label plane as large as its sums (its own table), which the proposed sizes left out; and parallel.md's 2.0–2.5 GB a worker is the checks run, not the search. No memory advantage is claimed. |
| M07-11: a format read is not a telescope shown | high | **confirmed; stated.** |
| M07-12: BLISS's filters are configurable | high | **confirmed; known** (M03-04). Each filter, its flag and its default listed. |
| M07-13: BLISS's MAD estimator is not implemented | medium | **confirmed** (`noise_estimate.cpp`): unmasked it returns an empty estimate, masked it throws; it is offered to Python as `mad`. The comparison used the standard deviation, so nothing moves. |
| M07-14: BLISS reports the component's centre, not the peak | medium | **confirmed** (`hit_search.cpp`: the frequency from the peak is overwritten from `index_center`; the drift stays the peak's). The comparisons score BLISS by that frequency within 6 Hz. How far centre and peak lie apart **was not measured**: the records hold counts, not hits. Added to M05's list. |
| M07-15: comparable.md's table is stale | medium | **confirmed in part; fixed.** It is the plan's record of 11 November and stays as such, now saying so and pointing to method-comparison.md; "matched sensitivity" corrected to matched false-candidate rates in its table and noted at step 4; BLISS's distance described rather than called "made up". Its other counts are left as the dated record. |
| M07-16: no superiority from features | high | **confirmed; stated** throughout. |
| The proposed table | | **used, corrected**: BLISS's frequency, memory and complexity rows, turboSETI's Dask as run, BLISS's CPU threads. |
| "What distinguishes this search" | | **kept** as distinct in this comparison, not novel (M04), and not shown to cause any difference (M05). |

### M07, re-audited at fa73743, 2 December 2026

| Finding | Severity | Verdict and what was done |
|---|---|---|
| M07-R01: BLISS's command-line options | medium | **confirmed; fixed.** `--drift-resolution`, `--sigmaclip` and `--sk` are commented out in `bliss_find_hits.cpp`; the drift range is `--min-drift` and `--max-drift` in Hz/s (`--min-rate`, `--max-rate` deprecated, in bins); the step `--rate-step`; kurtosis `--sk-low`, `--sk-high`, `--sk-d`. The Python API, which the comparison uses, sets every flagger's parameters: said apart. |
| M07-R02: zero drift left out | high | **confirmed; fixed.** In both tables: summed in all three; turboSETI passes only drifts over `min_drift` to its hit search (find_doppler.py:486, 521); BLISS finds it and its filter, on by default, drops it; this search keeps it. |
| M07-R03: the S/N conversion too general | high | **confirmed; fixed.** Restored to M02's terms: slow signals found by both, five blocks, not shown at other drifts or in other interference. |
| M07-R04: hit-extraction work | medium | **confirmed; fixed.** This search: a whole-band `argmax` for each hit, $H N_f$, and a region summed again only for a hit over the cut or a wide one. turboSETI: a 1,568-channel window scanned for every channel whose best is over the cut. BLISS: local maxima named beside connected components. First-pass formulas unchanged. |
| M07-R05: width, bounds and suppression run together | medium | **confirmed; fixed.** Four rows: the smear box, the width measured, the frequency bounds reported (turboSETI's are its window's edges, file_writers.py:194–195) and the suppression window, turboSETI's the slice `[i − 784, i + 784)`. |
| M07-R06: BLISS's centre and the records | medium | **confirmed; fixed.** Both of BLISS's hit methods set the centre, on the GPU and the CPU. `bliss_curves.py`'s output holds peak and centre for every hit but is consumed by `matched.py`, not kept; measuring it means running BLISS again, unchanged. Left to M05. |
| M07-R07: CPU wording | low | **confirmed; reworded.** BLISS: whether its integration runs in parallel was not established. This search: NumPy's compiled operations, but no search kernel of its own. |
| M07-R08: the counter fault beside the filter | medium | **confirmed; fixed.** A note under the short table and a paragraph in §10: the rule as designed, what the pinned commit does, and M03's measurement and fix, with the comparison kept on the pinned module. |
