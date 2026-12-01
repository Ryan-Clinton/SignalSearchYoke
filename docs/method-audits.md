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
| M03 | BLISS comparison | 1 | critical | not started |
| M04 | Originality and novelty | 1 | critical | not started |
| M05 | Performance attribution | 1 | critical | not started |
| M06 | Scientific paper structure | 2 | critical | not started |
| M07 | Technical feature comparison | 2 | critical | not started |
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

Left empty on purpose: no entry is filled before it is verified.

| Feature | SignalSearchYoke | turboSETI | BLISS |
|---|---|---|---|
| Detection algorithm | | | |
| Noise estimation | | | |
| Doppler-drift resolution | | | |
| Drift-rate coverage | | | |
| Smearing within an integration | | | |
| Signal-width handling | | | |
| Weak-signal handling | | | |
| Frequency refinement | | | |
| ON/OFF association | | | |
| Interference rejection | | | |
| CPU parallelisation | | | |
| GPU acceleration | | | |
| Memory requirements | | | |
| Supported data formats | | | |
| Supported telescopes | | | |
| Computational complexity | | | |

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
