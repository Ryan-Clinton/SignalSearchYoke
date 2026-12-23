# How the project fits together, and where to read

The map of SignalSearchYoke as it is now: its parts, what each reads and writes, who owns what, which parts are
established and which are experimental, and which document is the authority for each. Start here.
[HANDOVER.md](../HANDOVER.md) is the state of 9 November 2026, kept as history.

## The aim

> *Do not optimise the system to find the alien signals we imagine.
> Optimise its ability to discover what we have not yet imagined.*

It began as a search of Breakthrough Listen's radio recordings and is now two lines of work side by side, with the
same rules for evidence: a radio search for narrowband signals, and a search of the sky's stars for behaviour that is
hard to explain, which has produced eclipsing pairs worth reporting and stars for a small telescope to watch.

## The parts

```
 Radio archives (Breakthrough Listen: Green Bank, Parkes)      Surveys (Gaia DR4, TESS, ZTF, ASAS-SN, NEOWISE; VizieR, SIMBAD, VSX)
        |                                                              |
 reading.py -> searching.py -> onoff.py -> check.py/vetting.py   tools/gaia_*.py: fades, periods, grades, TESS timing and pixels
        |   (hits in data/ssy.sqlite; measurements in data/)          |   (records in data/analysis/gaia_overlap/)
        |                                                              |
 matched.py, pipelines.py: comparison with turboSETI, BLISS     requests to the telescope (common: observing/requests)
        |                                                              |            ^ results come back (observing/results)
 report.py, tools/report.py, tools/evidence.py                  tools/eclipse_report.py              TelescopeYoke (its own project)
        |                                                              |
        +----------- reports: ryanclinton.uk first, then Zenodo (docs/publishing.md) -----------+

 Beside both: the research engine (models propose ideas, the machine tests them on radio blocks; common's engine,
 this project's domain in tools/research_*.py), and tools/status.py, which writes docs/status.md from the records.
```

| Part | Code | Records | State |
|---|---|---|---|
| Reading the archive | `reading.py`, `seti.py find` | `data/index/` | established |
| The radio search and cadence test | `searching.py`, `onoff.py`, `seti.py` | `data/ssy.sqlite`, `data/sweeps/` | established, search version 4; its false rate failed the 2016 test ([report](report/report.md)) |
| The checks on a candidate | `check.py`, `vetting.py` | the store's check rows, `docs/leads/` | established, checks version 6 |
| Planted signals and the comparison | `injection.py`, `measure.py`, `matched.py`, `pipelines.py` | `data/measurements/`, `data/matched/` | established, frozen for the published runs |
| Curved tracks | `curved.py`, `curved_pass.py` | `data/curved_pass/` | experimental |
| Parkes' multibeam rule | `tools/multibeam*.py` | `data/analysis/` | experimental; failed its measurement ([multibeam.md](multibeam.md)) |
| Gaia's strange stars, the fades, TESS | `tools/gaia_*.py` ([stellar-workflow.md](stellar-workflow.md)) | `data/analysis/gaia_overlap/` | in use; grades and their validation in [stellar-workflow.md](stellar-workflow.md) |
| Requests to the telescope | the request files, written by hand with [telescope-targets.md](telescope-targets.md) | `observing/` in the private repository `common` | in use since 20 December 2026 |
| The radio report and its evidence | `report.py`, `tools/report.py`, `tools/evidence.py` | `docs/report/`, `docs/zenodo/`, the evidence zip | established |
| The eclipse report | `tools/eclipse_report.py` | `publish/` (not in git), the Zenodo record | established for its first two versions |
| The research engine | `tools/research_domain.py`, `tools/research_adapter.py`, on common's engine; `tools/explore.py` is the earlier local engine, being retired | `data/explore_common*/` | experimental ([research/](research/)) |
| Where things stand | `tools/status.py` | writes `docs/status.md` | in use |

`data/` and `publish/` are not in git. What is published with each report is in its evidence package; what can be
reproduced, and how, is in [reproducing-results.md](reproducing-results.md).

## Who owns what

- **SignalSearchYoke** proposes, measures and reports. It owns its code, its records, its requests to the telescope
  and the text of its reports.
- **TelescopeYoke** (a separate project) owns the telescope. A request from here is a suggestion: TelescopeYoke weighs
  it with its own programmes, Ryan agrees each night's plan at the start of the night, and TelescopeYoke judges what
  each measurement is worth. Nothing here schedules, starts or moves anything.
- **common** (a shared private repository) holds the observing folder and the research engine; this project supplies
  only its own domain and adapter.
- **ryanclinton.uk** owns how a report is posted; this project hands it the report.
- **Ryan** decides what is published, posted or deposited, and anything spent. A correction to a published report is
  prepared without asking and reviewed before it goes anywhere ([publishing.md](publishing.md)).

## Which document says what

Four kinds, kept apart: **now** (what is true now, kept current), **how** (how a part is used, changed with the
code), **record** (what was tested and found, kept as it was, corrections added with their dates) and **next** (what is
to be done, kept as a register).

| Document | Kind | Says |
|---|---|---|
| [README.md](../README.md) | now | the public overview |
| [CLAUDE.md](../CLAUDE.md) | now | where an agent starting work here begins |
| [status.md](status.md) | now | the counts and the observing progress, written from the records by `tools/status.py` |
| [publishing.md](publishing.md) | now | each report, its versions, and where each is published |
| [website-overview.md](website-overview.md) | now | the wording of the site section's front page, live since 22 December 2026 |
| [website-plan.md](website-plan.md) | now | the site section's structure and its pages, in order, with the rules each keeps |
| [next-work.md](next-work.md) | next | the register of work, then the plans in full |
| [stellar-workflow.md](stellar-workflow.md) | how | the Gaia and TESS pipeline, the environments, and the words for how sure |
| [telescope-targets.md](telescope-targets.md) | how, record | the stars asked of the telescope, why, and what came of it |
| [reproducing-results.md](reproducing-results.md) | how | the environments, the evidence packages, the levels of reproduction |
| [CONTRIBUTING.md](../CONTRIBUTING.md), [releasing.md](releasing.md) | how | tests, CI, what a change must not move, releases |
| [method.md](method.md), [seti.md](seti.md) | how, record | the radio method, and everything measured on it |
| [method-comparison.md](method-comparison.md), [method-turboseti.md](method-turboseti.md), [method-bliss.md](method-bliss.md), [method-originality.md](method-originality.md) | record | the method beside turboSETI's and BLISS's, and what in it is new |
| [report/report.md](report/report.md), [results/](results/) | record | the radio report and the result pages written from the records |
| [comparable.md](comparable.md), [end-to-end.md](end-to-end.md), [leftover-diagnosis.md](leftover-diagnosis.md), [control-c.md](control-c.md), [control-injection.md](control-injection.md), [independent-injection.md](independent-injection.md), [parkes-comparison.md](parkes-comparison.md), [multibeam.md](multibeam.md) | record | the radio experiments, each with its protocol fixed first |
| [gaia-fades.md](gaia-fades.md), [gaia-everyone.md](gaia-everyone.md), [gaia-census.md](gaia-census.md), [gaia-dr4-proposal.md](gaia-dr4-proposal.md), [gaia-dr4-solutions.md](gaia-dr4-solutions.md), [outside-tools.md](outside-tools.md) | record | the stellar findings, in the order they were made |
| [research/](research/), [chatgptresearch.md](chatgptresearch.md) | record | research notes (some written with AI assistants: a claim is taken from the cited paper, not the note) and the research engine's plans |
| [audits.md](audits.md), [method-audits.md](method-audits.md) | record | the reviews of the results and of the method, each with where it stands |
| [overhaul.md](overhaul.md), [parallel.md](parallel.md), [multiuser.md](multiuser.md) | record | plans of November 2026: the first overhaul, parallel runs and many people's computers (not built) |
| [HANDOVER.md](../HANDOVER.md) | record | the state on 9 November 2026 |

A record is not rewritten to match what is known later: a correction is added beside what it corrects, with its date.
Current counts are read from [status.md](status.md), not from the running text of a record.
