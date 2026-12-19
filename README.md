# SignalSearchYoke

![SignalSearchYoke: a row of radio dishes at sunset](docs/logo/SignalSearchYoke%20Sunset%20Array.png)

> *Do not optimise the system to find the alien signals we imagine.
> Optimise its ability to discover what we have not yet imagined.*
>
> We're building the capacity to investigate scientific possibilities continuously.
>
> Whenever we propose a change, we should ask:
> - Does it expand or restrict our scientific imagination?
> - Does it increase our capacity to investigate new possibilities?
> - Does it help us accumulate genuine scientific knowledge?
> - Does it preserve the freedom to discover something unexpected?

A search for narrowband radio signals in Breakthrough Listen's open data,
with an ON-OFF cadence test that asks whether a signal comes from the target
or is local interference (its false rate failed in a crowded 2016 session),
and a measured comparison against two published pipelines, turboSETI and
BLISS.

It is experimental scientific software with measured, documented results
and stated limits. It uses no telescope of its own: it reads Breakthrough
Listen's published recordings over the web.

## How this was made

I am an experienced IT infrastructure engineer and independent software
developer specialising in AI-assisted software engineering and research. I
have conceived and directed the development of multiple complex software
projects spanning automated astronomical imaging, radio-signal detection,
astronomical discovery, cybersecurity and data analysis.

My expertise lies in directing and coordinating AI systems to undertake
complex technical work, establishing development and quality assurance
frameworks, challenging outputs, conducting cross-model technical reviews
and translating ambitious concepts into functioning software.

Most of the work, including the code, analysis and report, was undertaken
by AI tools (Claude and ChatGPT) under my direction. I retain
responsibility for the project's objectives, strategic direction,
development standards, quality assurance and publication decisions.

Whilst I have extensive practical expertise in AI-assisted development, I
am not a professionally trained astrophysicist and do not have the
specialist expertise to independently assess the scientific methodology.
This work has undergone extensive AI-assisted technical review and
reproducibility testing but has not been formally peer reviewed.

## What has been found

A second report, [Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year
period](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/) (doi:10.5281/zenodo.25430223), predicts an eclipse of a giant star for
3 to 20 March 2027.

The report, [Comparing radio-signal searches on Breakthrough Listen
data](docs/report/report.md) (version 1.14; a draft, not yet posted.
Version 1.13 is on
[ryanclinton.uk](https://ryanclinton.uk/astro/signalsearch/comparing-searches/)
with a PDF, and archived with its evidence on Zenodo,
[doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)), has the method, tables and
limits. In short:

- **2017 session (KIC 8462852, AGBT17A_999_68), 121 blocks, 13,310 planted
  signals.** At the cut where each pipeline's measured false-candidate
  rate is at most 0.1 a block, this search found 4,520 in all three ON
  looks, turboSETI 442. BLISS run as its own pipeline reached that rate at no cut
  tested; BLISS's own hits put through this search's ON/OFF test found
  4,048. The rates are point estimates whose 95% intervals reach above 0.1,
  and these cuts were chosen on the same blocks they were judged on.
- **Both pipelines through the same checks** (a new draw of 16 blocks a
  session, after a first run set aside for faults in its tool): in the 2017
  session this search keeps more at matched cuts, by 0.285 of the planted
  signals (0.230 to 0.335). In the 2016 session it has no matched cut: its
  false candidates left never fall to 0.1 a block.
- **The same comparison at Parkes** (in the 1.14 draft; two cadences of
  2017 at 2.7 to 3.4 GHz drawn by a seed fixed first, 64 blocks each, by a
  protocol committed before their spectra were read,
  [docs/parkes-comparison.md](docs/parkes-comparison.md)): this search's
  lead survives the same checks in both, by 0.305 (0.290 to 0.319) and
  0.392 (0.356 to 0.423) of the planted signals, mostly at drifts of
  0.5 Hz/s and over. Neither real cadence leaves a candidate unexplained
  in its 239 blocks. Two cadences in one band say nothing of Parkes' other
  bands.
- **2016 session (HIP 17147, AGBT16A_999_192, L band), every choice fixed in
  advance** ([config/step10.json](config/step10.json), with a fingerprint
  of the code; one change after the freeze, a fix to how a stage read the
  store, is logged at each stage it touched). Recovery held (4,337 against turboSETI's 417), but **both
  pipelines failed the false-candidate limit set beforehand**: this search
  39.1 a block, turboSETI 1.27, against 0.1. Nearly all of this search's
  lie in blocks touching known satellite bands. No band has been masked
  afterwards, because that would be choosing the rule after seeing the
  result. [The verdict](docs/results/HIP17147-AGBT16A_999_192-step10.md).
- **2019 session (NGC 6946, AGBT19B_999_104, C band), chosen and fixed in
  advance** ([config/step12.json](config/step12.json); the session chosen
  from the archive's metadata by a rule written down first, one logged
  change after the freeze, a memory fix to how turboSETI loads files).
  Every criterion fixed beforehand was met at its point estimate: no false
  candidate from either pipeline in 64 blocks (95% interval 0 to 0.115, so
  above 0.1 at its top), and 2,404 of 7,040 planted signals found against
  turboSETI's 247. The band was quiet (3 crowded blocks of 64), so this
  does not show the false-candidate test holding where 2016 failed.
  [The verdict](docs/results/NGC6946-AGBT19B_999_104-step12.md).
- **Four real cadences of other targets** (control B, chosen by a rule
  fixed first and searched whole): 0.029 to 0.31 false candidates a block
  at SNR 30, 158 over 1,267 blocks, bunched in 18 blocks and nearly all
  where a look reached the hit limit. The checks left none unexplained.
  Signals planted in the same cadences, by a protocol fixed first
  ([docs/control-injection.md](docs/control-injection.md)), show what
  that zero is worth: in complete blocks the checks leave about three in
  four planted candidates unexplained, in blocks at the hit limit one in
  five, mostly because those blocks lie in listed interference bands. Four
  cadences are too few for a general false-alarm rate.
- **How big the difference is depends on the cut.** At SNR 30 each, this
  search finds about ten times as many of the planted signals; at the
  lowest cuts whose false rate is at most 0.1 in 2019 (8 against 5) about
  three times as many, though the gap in share is then wider (+0.47 of the
  signals against +0.31). No single ratio describes it; the report gives
  every tested cut.
- **Not shown that the planting favours this search.** The same signals
  were planted by setigen, an injector this project did not write, by a
  protocol fixed first ([docs/independent-injection.md](docs/independent-injection.md)),
  in three draws of 16 blocks: two of the 2017 session and one of the 2016
  session, each fixed before it ran. In every draw this search's lead over
  turboSETI in share found was wider under setigen's planting, though as a
  ratio it fell (at SNR 30, about 7 times as many against 11 in the first
  draw). A first run planted setigen's fast signals half a spectrum early;
  that run, and why it was replaced, is in the report.
- **Scoring at the middle of the look widens the gap.** Rescored on all
  306 matched blocks, each reproducing its published result, this search
  gains 12% and turboSETI 3%: about 5.2 times as many signals found as
  published, 5.6 with tolerances that grow with drift.
- **No signal from another world.** The 2017 sweep's 11 candidates were
  all marked interference or likely interference by the checks
  ([docs/leads/](docs/leads/)); "unexplained" there would mean the end of
  the automatic checks, not a discovery.

Three sessions at Green Bank and two cadences at Parkes do not show better
sensitivity in general.

## What it does, and how far each part has got

| Part | Status |
|---|---|
| Reading the archive: only the blocks of a slice, by HTTP range requests (`reading.py`) | in use |
| The search: drift sums to ±4 Hz/s over the width a signal smears across, hits at SNR 10, shadow hits from 5 (`searching.py`) | in use, search version 4; measured on planted and real signals ([docs/seti.md](docs/seti.md)) |
| The ON-OFF cadence test (`onoff.py`) | in use; its false rate failed the 2016 test above |
| The ten checks on a candidate, after blc1 (`check.py`, `vetting.py`) | in use, checks version 6 since 27 Nov 2026 (a listed band is context, not a sign; adopted by control C's rule, docs/control-c.md); version 5 kept for its records |
| Planted signals through everything (`injection.py`, `measure.py`) | in use |
| Comparison with turboSETI, pickles and BLISS at matched false rates (`pipelines.py`, `matched.py`) | done: turboSETI on all three sessions, pickles and BLISS on the 2017 session |
| A second pass for curved tracks (`curved.py`, `curved_pass.py`) | **experimental**, apart from the search |
| A third session before any broad claim (step 12 of [docs/comparable.md](docs/comparable.md)) | done: every criterion met at its point estimate, in a quiet band |
| Parallel runs ([docs/parallel.md](docs/parallel.md)), many people's computers ([docs/multiuser.md](docs/multiuser.md)) | plans, not built |

It does not search for pulsed or broadband signals or drifts beyond ±4 Hz/s.
Of other telescopes' data it reads only Breakthrough Listen's Parkes files of
2016 to 2018, given by their URLs ([docs/parkes-comparison.md](docs/parkes-comparison.md)).

## Quick start

Python 3.11 or later. The core needs only numpy, requests, h5py and
hdf5plugin; turboSETI, BLISS and CUDA are needed only to repeat the
comparisons. The offline tests run once a day, when something has changed, on Linux (Python 3.11,
3.12, 3.13), Windows (3.12) and macOS (3.12); the published results were
made on Windows with Python 3.12 (docs/reproducing-results.md).

Linux or macOS:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python seti.py --help
.venv/bin/python seti.py find KIC8462852
```

Windows (PowerShell, Python from python.org):

```
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

To install exactly the versions the published results were made with (every package, not only
the four named), add the recorded environment as constraints:
`-c docs/environments/core-windows.txt` (requirements-tested.txt pins only the four).

```
.venv\Scripts\python seti.py --help
.venv\Scripts\python seti.py find KIC8462852
```

Below, `python` is the environment's: activate it first
(`source .venv/bin/activate`, or `.venv\Scripts\Activate.ps1` in
PowerShell), or write its path as above.

`find` lists the target's looks by session, from the archive's listing
(`--json` gives each look's URL). One small search, on 3 MHz of the 2017
session's first ON look (it reads only that slice, about 100 MB; under a
minute here, 10 hits, the strongest at 2250.146695 MHz;
`tests/integration_quickstart.py` checks exactly this):

```
python seti.py search https://bldata.berkeley.edu/pipeline/AGBT17A_999_68/holding/spliced_blc2021222324252627_guppi_57898_22410_DIAG_KIC8462852_0031.gpuspec.0000.h5 --from 2250 --to 2253
```

`sweep KIC8462852
--blocks 3` searches the first three blocks of the target's whole cadence
and runs the cadence test on them. What it keeps goes into `data/`
(created on first use; `SSY_DATA` moves it): every hit of a sweep in
`data/ssy.sqlite` (`store.py` has the tables), a readable record in
`data/sweeps/`, each file's chunk index in `data/index/`. Every command
takes `--json`.

The tests, offline and in about ten seconds:

```
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

## Where to read more

| Document | What it is |
|---|---|
| [docs/telescope-targets.md](docs/telescope-targets.md) | stars found here to measure with a small telescope, with dates and results |
| [docs/gaia-everyone.md](docs/gaia-everyone.md) | Unusual stars in Gaia's data: the other half of the project |
| [docs/report/report.md](docs/report/report.md) | the report: question, method, results, limits |
| [docs/reproducing-results.md](docs/reproducing-results.md) | the environments, the evidence package and the commands behind each published number |
| [docs/seti.md](docs/seti.md) | how the search works, and everything measured on it |
| [docs/next-work.md](docs/next-work.md) | a plan, not run: reproduction elsewhere, interference, a second telescope |
| [docs/method.md](docs/method.md) | the method: the detector, the cadence test, the checks and the ranking, with equations and limits |
| [docs/method-originality.md](docs/method-originality.md) | what in the method is published, what is a different arrangement, and what has no published equivalent found |
| [docs/method-turboseti.md](docs/method-turboseti.md) | the method beside turboSETI's: the differences, what they cost or gain, what the evidence supports |
| [docs/method-bliss.md](docs/method-bliss.md) | the method beside BLISS's: the differences, a fault found in BLISS's flag counts and its effect, what the evidence supports |
| [docs/method-audits.md](docs/method-audits.md) | a plan under way: what the method is, how it differs from turboSETI and BLISS, what in it is new |
| [docs/comparable.md](docs/comparable.md) | the plan for standing beside the published searches, steps 1 to 12, with what each found |
| [docs/results/](docs/results/) | the result pages, written by the code from the records |
| [docs/research/](docs/research/) | research notes behind the plan, some written with AI assistants; a claim is taken from the cited paper, not the note |
| [CONTRIBUTING.md](CONTRIBUTING.md) | tests, and what a change must not move |
| [docs/releasing.md](docs/releasing.md) | what is checked before a release and before the evidence is deposited |
| [HANDOVER.md](HANDOVER.md) | historical: the project's state on 9 November 2026 |

## Data and credit

The data are Breakthrough Listen's, read from their archive at
`bldata.berkeley.edu` a few requests at a time (6 by default, never more
than 8): Lebofsky et al. 2019, "The Breakthrough Listen search for
intelligent life: public data, formats, reduction and archiving", PASP
131, 124505 (arXiv:1906.07391). Breakthrough Listen is managed by the
Breakthrough Initiatives; nothing here is endorsed by them.

turboSETI, BLISS, pickles, blimpy and setigen are their authors' and are
installed separately, not included. Three files are derived from BLISS's
source under its BSD 3-Clause licence:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

The code is under the MIT licence ([LICENSE](LICENSE)), apart from the three
BLISS-derived files above. To cite this software: [CITATION.cff](CITATION.cff).
