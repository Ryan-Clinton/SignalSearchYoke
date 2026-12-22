+++
title = "Reproducing the SignalSearchYoke research: Zenodo evidence packages, source commits, tags and checksums"
description = "How to check every published SignalSearchYoke result: the Zenodo evidence packages and DOIs, the source at each commit, git tags, checksums and quick starts."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "open-science"
+++
**Status:** About the published reports and their deposits; how they come out on other computers as of 22 December 2026. Independent research, not peer reviewed.

## What this page is

Every number in SignalSearchYoke's published reports is read from a record, never typed, and each published version is
deposited with the records it was made from and the code that made it. This page says what evidence stands behind each
report, how to check it yourself, and, plainly, how closely the results come out on a computer other than the one that
made them.

Two reports are published so far:

| report | versions | on this site | DOI of the latest |
|---|---|---|---|
| Comparing radio-signal searches on Breakthrough Listen data | 1.12, 1.13 | [comparing-searches](../comparing-searches/) | [10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150) (1.13) |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.0, 1.1, 1.2 | [four-eclipsing-pairs](../four-eclipsing-pairs/) | [10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040) (1.2) |

The radio report's 1.12 is doi:[10.5281/zenodo.24577702](https://doi.org/10.5281/zenodo.24577702); the eclipse report's
1.0 is doi:[10.5281/zenodo.25430223](https://doi.org/10.5281/zenodo.25430223) and its 1.1
doi:[10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507). A 1.14 of the radio report is a draft, not
published: nothing on this page rests on it. Where each version stands is kept in
[publishing.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/publishing.md). The full guide is
[reproducing-results.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md).

## Where each piece lives

- **This site** explains the research and carries each report's text, figures and PDFs.
- **Zenodo** holds each published version's permanent record: the report, its data or how to fetch it, the code at the
  commit it was made from, and checksums. A DOI counts only once it resolves. Formal citations use these.
- **GitHub** ([Ryan-Clinton/SignalSearchYoke](https://github.com/Ryan-Clinton/SignalSearchYoke)) holds the code, the
  working documents and records, and the commands to run and check everything.

## The commit and tag behind each version

Each published version was made from one commit, and its Zenodo deposit holds the code at that commit as
`SignalSearchYoke-source-COMMIT.zip`. Each of those commits carries an annotated git tag naming its version and DOI,
added on 22 December 2026. A version is tagged when it is published, never as a draft.

| version | commit | tag | DOI |
|---|---|---|---|
| radio 1.12 (27 November 2026) | 5a3de68 | [`radio-v1.12`](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/radio-v1.12) | 10.5281/zenodo.24577702 |
| radio 1.13 (1 December 2026) | f988bf9 | [`radio-v1.13`](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/radio-v1.13) | 10.5281/zenodo.24709150 |
| eclipse 1.0 (19 December 2026) | 0965197 | [`eclipse-v1.0`](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/eclipse-v1.0) | 10.5281/zenodo.25430223 |
| eclipse 1.1 (21 December 2026) | 79a13a0 | [`eclipse-v1.1`](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/eclipse-v1.1) | 10.5281/zenodo.25485507 |
| eclipse 1.2 (22 December 2026) | 5e52912 | [`eclipse-v1.2`](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/eclipse-v1.2) | 10.5281/zenodo.25539040 |

To work from exactly the code a report was made from:

```
git clone https://github.com/Ryan-Clinton/SignalSearchYoke
cd SignalSearchYoke
git checkout radio-v1.13
```

## Three levels of checking

The radio report's guide sets out three levels, from cheapest to dearest:

1. **Check a number against its record.** Every number in the report and on its result pages is read from a JSON
   record. The records are in the evidence package.
2. **Make the tables again from the records,** without reading a spectrum: minutes, with only the core environment.
3. **Run the search and the comparisons again** from Breakthrough Listen's archive: hours to days, with turboSETI's own
   environment and, for BLISS, a CUDA build on Linux.

## The radio report in ten minutes

With Python 3.11.4 or later, git and about 2 GB of disk:

```
git clone https://github.com/Ryan-Clinton/SignalSearchYoke
cd SignalSearchYoke
python -m pip install -r requirements.txt
curl -L -o ssy-evidence-f988bf9.zip "https://zenodo.org/records/24709150/files/ssy-evidence-f988bf9.zip?download=1"
python tools/evidence.py check ssy-evidence-f988bf9.zip
python tools/evidence.py reproduce ssy-evidence-f988bf9.zip
```

The download is report 1.13's evidence package, 262 MB. Its SHA-256 is in
[`docs/zenodo/1.13/SHA256SUMS.txt`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/zenodo/1.13/SHA256SUMS.txt).

- **`check`** takes a few seconds. It refuses a copy with any record missing or changed, an entry its manifest does not
  list, or a hit store that differs.
- **`reproduce`** takes about 7 minutes. It takes the code of the commit the package was built at, unpacks the package as
  its only data, runs every table command, and compares each page and record with what was published. A pass ends with
  "1219 page(s) and record(s) the same (apart from when and by which commit), 0 different, 0 missing, 0 new".

### What the evidence package holds

One zip of everything the published numbers are made from, with a manifest giving each file's SHA-256 and size and the
commit (`tools/evidence.py build`):

- the summary records (the matched comparison, BLISS's run, the frozen verdicts and the deviations logged after a
  freeze);
- the per-block records they are built from: each block's planted signals, every pipeline's outcome on each, and the
  wrong-choice candidates;
- a consistent copy of the hit store, with every hit, event, check and run.

The raw spectra are left out, about 15 GB a look; they stay in Breakthrough Listen's archive, and the records name each
file's address. Unpacked, the package is about 1.3 GB. In the packaged copies the names of the machine that made them are
replaced (every home folder written `~`, every computer name `COMPUTER`), and nothing else is changed; the manifest keeps
each changed file's original SHA-256.

### Running it again from the archive

Level 3 reads Breakthrough Listen's archive and takes hours. Each command resumes where it stopped and records a block
only when it is whole. A whole cadence's sweep, 308 blocks of the 2017 session, took about 5 hours here; BLISS about 20
minutes a block on a GTX 1080. The commands for each step are in
[reproducing-results.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md#running-it-again-level-3).

The sessions fixed in advance cannot be quietly re-run to a different end. Step 10, the 2016 session, refuses to run if
the code it rests on has changed since its protocol was frozen with a fingerprint of the code, unless a stage is given a
reason, which is logged and printed in the verdict. Its verdict, a failure of both false-rate criteria, is the published
result.

A container is provided too (`docker/Dockerfile`), with the core environment and turboSETI 2.3.2's; its `check` command
downloads report 1.13's package, checks its SHA-256 and runs `evidence.py check`, about a minute with the download.

## The eclipse report, worked out again

Each version of the eclipse report is deposited as one folder, its measurements frozen in it. Its quick start downloads
the Zenodo record of version 1.2 (38 files, about 20 MB), unpacks the source at the report's commit, and runs that
source's `tools/eclipse_report.py check` on the files: their checksums first, then every number worked out again and
compared with `results.json`.

```
python -m pip install -r requirements-stellar.txt -c docs/environments/gaia-ground-windows.txt
python tests/integration_eclipse_reproduce.py
```

It needs the package versions the report was made with (the deposit's `environment.txt`): newer ones differ, among them
`astropy-iers-data`, whose Earth-rotation tables move the times a little and fail the check. It ends "checksums right,
and every number came out the same", then exit 0: 308 seconds of checking (22 December 2026), after the download.
`--version 1.1` and `--version 1.0` check the earlier versions with their own code.

`check` reads nothing from the internet. `make`, which builds a new package, reads ASAS-SN, Gaia and TESS afresh, so
its measurements differ where the surveys have added nights; `against` then says which tables moved.

## How closely results come out elsewhere

This is said with each result, because it differs between them.

**The radio report 1.13.** Its package has passed `check` and `reproduce` on the Windows PC that made it and on GitHub's
Linux machine: on 7 December 2026 (run 47766135167), 1,219 pages and records the same, 0 different, 0 missing, 0 new,
with Python 3.12.16 against 3.12.10 on the PC. The workflow
([`reproduce.yml`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/.github/workflows/reproduce.yml)) is
started by hand from the repository's Actions tab: it downloads a deposited package from Zenodo, checks its SHA-256, and
runs `check` and `reproduce`. That shows the tables do not rest on one PC.

**The eclipse report 1.0 and 1.1** come out exactly only on the computer that made them. On GitHub's machines, with the
same package versions, some numbers come out a little differently: on Linux the giant's first eclipse 0.17 days later,
inside its 0.54-day error. So the check fails there, and the script lists each number that differs. The cause is ties:
some fits have a stretch of answers that fit exactly as well, and rounding picks which. The giant's numbers all move by
under half their errors. One eclipse's depth, which the measurements leave open over a range, was given as a single
value (0.61 ± 0.02 in both versions). A correction that settles every fit the same way on any computer, and gives that
depth as a range, is version 1.2.

**The eclipse report 1.2** (22 December 2026) settles each such fit by fixed steps, and gives that depth as 0.58 to
0.65 mag. Its `check --elsewhere` holds each number to what another computer can move it by, limits fixed before: counts
exactly, a number given with an error to a twentieth of that error, and a fifth for the two fits that rest on least
(the giant's shallow eclipse, from one eclipse, and 519576350012736640, with no measurement in either eclipse's bottom).
It passed on GitHub's Windows and Linux machines (run 51133864835), and on the PC that made it every number comes out
the same.

**Neither is an independent reproduction.** Every pass so far is this project's own code agreeing with its own records.
Someone else's code reaching the same numbers from the same data would be a stronger test, and has not been done.

**The stellar findings not yet in a report**, in [gaia-fades.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-fades.md)
and the documents beside it, are not deposited. They are made only from public archives and can be made again by running
the tools in the order of [the stellar workflow](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md),
but a rerun will not match to the digit: the surveys keep adding nights, and ASAS-SN answers 500 stars a day. They are
reproducible in method, not byte for byte, until a finding goes into a report.

## The recorded environments

Every record carries the commit, whether the working tree had changes (with a SHA-256 of the difference where it did),
and the Python and library versions. The versions that made the published records are kept as files you can install from:

| environment | for | file |
|---|---|---|
| core | the radio search, the cadence test, the checks, planting, the tables | [core-windows.txt](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/environments/core-windows.txt) |
| turboSETI | turboSETI 2.3.2, which does not run on numpy 2, and setigen | [turboseti-windows.txt](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/environments/turboseti-windows.txt) |
| BLISS | BLISS at commit 2b98afe, built from source with CUDA | [bliss-wsl.txt](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/environments/bliss-wsl.txt) |
| stellar | the eclipse report | [gaia-ground-windows.txt](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/environments/gaia-ground-windows.txt) |

The published radio records were made on one Windows 11 PC (Ryzen 9 3950X, 40 GB, GTX 1080) with Python 3.12.10, and
BLISS in Ubuntu 24.04 under WSL. To install the core with exactly the published versions:

```
python -m pip install -r requirements.txt -c docs/environments/core-windows.txt
```

The offline tests run on Linux (Python 3.11, 3.12, 3.13), Windows (3.12) and macOS (3.12):

```
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

## Data you can use

Each Zenodo record can be downloaded whole, and each file's checksum is in its `SHA256SUMS.txt`. The eclipse records' `LICENCES.txt` says whose each file is, and its terms; the radio report's data are Breakthrough Listen's, credited as its data release asks.

**Comparing radio-signal searches, version 1.13** — doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)

- the report as a PDF;
- the evidence package `ssy-evidence-f988bf9.zip` (262 MB) and its manifest: the summary and per-block records behind
  every number, and the hit store with every hit, event, check and run of the experiments;
- the source code at commit f988bf9;
- the guide to reproducing the results, and `SHA256SUMS.txt`.

**Comparing radio-signal searches, version 1.12** — doi:[10.5281/zenodo.24577702](https://doi.org/10.5281/zenodo.24577702)

- the same kinds of file for the earlier version: the report, the evidence package built at commit 5a3de68 and its
  manifest, the source at that commit, the guide and checksums. Superseded by 1.13, kept as published.

**Four eclipsing binary stars, version 1.2** — doi:[10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040)

- `measurements.csv`: every ASAS-SN measurement used in the fits; `gaia.json`: the rows of Gaia DR4 used;
- `results.json`: every number in the report; `eclipses.csv`, `giant_eclipses_timed_alone.csv` and `predicted.csv`: the
  same as tables, with predicted eclipse dates;
- MIT's TESS light curves (QLP) of the three shorter pairs, as MAST serves them;
- `earlier_catalogues.tsv`: the rows of Kostov and others' and IJspeert and others' catalogues for three of the stars;
- every table and figure, `environment.txt`, `SHA256SUMS.txt`, `LICENCES.txt` (whose each file is), and the source at
  commit 5e52912.

**Four eclipsing binary stars, version 1.1** — doi:[10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507)

- the same kinds of file, with the source at commit 79a13a0. Its tables are 1.0's, file for file; 1.2 gives one depth
  as a range, and moves dates, periods and predictions by under a fifth of their errors and the other depths and floors
  by less than theirs. Superseded by 1.2, kept as published.

**Four eclipsing binary stars, version 1.0** — doi:[10.5281/zenodo.25430223](https://doi.org/10.5281/zenodo.25430223)

- the first version's report, PDF and measurements, with the source at commit 0965197. Its periods and tables are the
  same, file for file, in 1.1.

The radio observations themselves are Breakthrough Listen's, in its [Open Data Archive](https://seti.berkeley.edu/opendata);
the stellar measurements are ESA's Gaia DR4, ASAS-SN Sky Patrol and TESS through MAST, credited in the report.

The Zenodo records are under the Creative Commons Attribution 4.0 licence (CC BY 4.0): reuse them with credit to the record.

## Found something wrong?

Corrections to a published report are prepared as a new version beside the old, with a note of what changed and whether
the conclusions hold, and are reviewed before they go anywhere. The reviews made so far are kept in
[audits.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/audits.md).

Related pages: [the Doppler drift search](../doppler-drift-search/), [radio interference and false
candidates](../radio-interference/), [the radio report](../comparing-searches/), [the eclipse
report](../four-eclipsing-pairs/), and [the SignalSearch front page](../).

## How to cite this page

Clinton, R. (2026). Reproducing the SignalSearchYoke research: Zenodo evidence packages, source commits, tags and
checksums. SignalSearchYoke, ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/reproducing-the-research/ (first
published 22 December 2026)

Cite a result by the report it comes from:

- Clinton, R. (2026). Comparing radio-signal searches on Breakthrough Listen data (Version 1.13). Zenodo.
  doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150); version 1.12,
  doi:[10.5281/zenodo.24577702](https://doi.org/10.5281/zenodo.24577702)
- Clinton, R. (2026). Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period
  (Version 1.2). Zenodo. doi:[10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040); version 1.1,
  doi:[10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507); version 1.0,
  doi:[10.5281/zenodo.25430223](https://doi.org/10.5281/zenodo.25430223)

For the software itself, [CITATION.cff](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/CITATION.cff).


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/reproducing-the-research.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data,
  formats, reduction and archiving.
- Gaia Collaboration, Gaia Data Release 4 (2026); Data Release 3: Vallenari and others 2023, A&A 674, A1.
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023,
  arXiv:2304.03791.
- TESS: Ricker and others 2015, JATIS 1, 014003. Quick-Look Pipeline: Huang and others 2020, RNAAS 4, 204 and 206;
  Kunimoto and others 2021, RNAAS 5, 234; light curves doi:10.17909/t9-r086-e880.
- Kostov, V. B. and others 2025, ApJS 279, 50; IJspeert, L. W. and others 2024, A&A 691, A242.
- turboSETI, version 2.3.2: <https://github.com/UCBerkeleySETI/turbo_seti>; BLISS, commit 2b98afe:
  <https://github.com/UCBerkeleySETI/bliss>; setigen 2.7.0.
