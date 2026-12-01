# Method and presentation: twelve audits, planned

Set on 1 December 2026, at commit a0993b9 (report 1.13). **None is started.**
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
| M01 | Algorithm and methodology | 1 | critical | not started |
| M02 | turboSETI comparison | 1 | critical | not started |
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
