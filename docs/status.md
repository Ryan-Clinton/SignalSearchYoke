# Where things stand: stellar anomaly grades and follow-up observations

Written by `tools/status.py` on 30 December 2026, 15:28 UTC from the records named at the end, each with when it last changed; do not edit by hand. What each number means, and the words for how sure each is, are in [stellar-workflow.md](stellar-workflow.md). The radio results are in the [report](report/report.md) and [docs/results/](results/); the plan is [next-work.md](next-work.md); the reports and where each is published are in [publishing.md](publishing.md).

## Gaia stars with a confirmed fade and no known reason

From `confidence.json` (529 stars) as `tools/gaia_fades_confidence.py` last graded them. A short fade is one Gaia saw within a day; a long one was faint again on a visit over a day later. These grades say what explains a fade, not whether the star is new: that is asked separately (`tools/gaia_known.py`).

| Grade | Short fades | Long fades |
|---|---|---|
| firm: seen to repeat | 254 | 3 |
| firm: eclipses in TESS, the fade in one | 40 | 1 |
| joint fit: eclipses in TESS at a period that needed the fade | 4 | 0 |
| provisional: one survey | 19 | 0 |
| provisional: Gaia's orbit | 25 | 0 |
| provisional: possible | 26 | 5 |
| a companion in Gaia's window | 2 | 0 |
| not explained | 115 | 35 |
| **all** | **485** | **44** |

## Gaia stars whose every fade was measured once

From `single.json` (351 stars, none in the group above): one measurement may be a fault, so these are kept apart. What another survey (ASAS-SN, ZTF) saw at the moment of the fade, by `tools/gaia_fades_single.py`:

| Another survey at the moment | Stars |
|---|---|
| no other measurement, all bands | 229 |
| no other measurement | 41 |
| likely artefact | 41 |
| faint within a day in another survey | 15 |
| seen by another survey | 14 |
| not seen by another survey | 11 |

**Seen, or faint within a day, in another survey** (`confidence_single.json`, 30 stars with a period search): graded as the group above is. Faint within a day says the star varies then, not that the fade was the same.

| Grade | seen by another survey | not seen by another survey | faint within a day in another survey |
|---|---|---|---|
| firm: seen to repeat | 8 | 0 | 7 |
| provisional: one survey | 1 | 0 | 1 |
| provisional: possible | 2 | 1 | 3 |
| no period found | 3 | 0 | 4 |
| **all** | **14** | **1** | **15** |

**No other survey measured them, and all of Gaia's bands support the fade** (`dips_alone.json`, 229 stars; graded in `confidence_alone.json` by the periods of the dips search, each timed from its deepest fade). Nothing else saw the fade, so a grade says the star eclipses then, not that another survey saw it; the control says how many of each grade luck earns.

| Grade | The fades as measured | Control: each fade moved 3 to 50 days |
|---|---|---|
| firm: seen to repeat | 84 | 4 |
| provisional: one survey | 11 | 2 |
| provisional: possible | 29 | 118 |
| no period found | 105 | 105 |
| **all** | **229** | **229** |

## Stars asked of the telescope

From the shared folder's `requests/` and `results/`. A request is a suggestion: TelescopeYoke weighs it with its own programmes, and Ryan agrees each night's plan at the start of the night. Nothing here schedules anything.

*Nights of usual brightness* are TelescopeYoke's to count: outside the events as the request now stands, judged good, in the filter wanted (L where none is named), at least 60% of the minutes asked for as good exposure, and taken as the star's other nights are (camera, exposure, gain, comparison stars). Where a result carries TelescopeYoke's verdict it is used ("by TelescopeYoke"). Where it does not, every part but the last is applied here ("by here"), and the count is "at most". A good measurement that is too short is still a measurement; it is not a night of usual brightness.

| Star (Gaia DR4) | Request | Next event | Events listed ahead | Nights of usual brightness | Runs measured |
|---|---|---|---|---|---|
| 1345818076534104192 | open | 2027-04-18 13:22: eclipse | 2 | 0 of 2 | none |
| 1827796970057388416 | open | 2027-01-07 11:26: shallower eclipse, 0.32 mag | 37 | 0 of 3 | none |
| 1854638896424423680 | open | 2027-01-18 18:08: eclipse, 0.12 mag | 9 | 0 of 3 | none |
| 1924613916658248448 | open | 2027-02-20 07:05: eclipse, 0.15 mag | 6 | at most 1 of 3 | 20 Dec 2026: good, counts (19.5 good minutes of 18 needed; comparability not judged here; by here) |
| 1972169512563266560 | open | 2027-03-22 17:00: eclipse, night of 2027-03-22 | 14 | 0 of 3 | none |
| 1983808186729549696 | open | 2027-03-04 17:00: shallow eclipse, night of 2027-03-04 | 17 | 0 of 6 | 20 Dec 2026: good, does not count (5.9 of the 18 good minutes needed; by here) |
| 2001993868526631680 | open | 2026-12-31 09:25: shallow eclipse | 19 | 0 of 2 | none |
| 2179905157832275200 | open | 2027-01-02 19:19: eclipse, 0.14 mag | 8 | 0 of 3 | none |
| 237913154949424640 | open | 2026-12-31 21:44: shallower eclipse, 0.62 mag | 56 | 0 of 3 | none |
| 3327364494827054976 | open | 2026-12-28 17:00: monitoring, week from 2026-12-28: one short set on any clear night | 16 | 0 of 1 | none |
| 370895959591587712 | open | 2027-06-19 02:38: eclipse, 2027-06-19 to 2027-06-20 (middle 2027-06-20 01:02Z +- 5 h) | 2 | 0 of 3 | none |
| 3741328389295644288 | open | 2027-01-13 12:56: eclipse | 10 | 0 of 2 | none |
| 458026719880692096 | open | 2026-12-28 17:00: monitoring, week from 2026-12-28: one short set on any clear night | 16 | 0 of 1 | none |
| 469659419765261312 | open | 2027-01-08 17:00: eclipse, night of 2027-01-08 | 18 | 0 of 5 | 20 Dec 2026: good, does not count (13.3 of the 18 good minutes needed; by here) |
| 541445365706540288 | open | 2027-01-10 23:08: eclipse, 0.50 mag, if the period is 87.53 d | 7 | 0 of 2 | none |
| 974684558008130944 | open | 2026-12-31 14:15: deep eclipse | 11 | 0 of 2 | none |
| 2011040856365236736 | withdrawn | - | - | - | none |
| 2198402757348761344 | withdrawn | - | - | - | none |
| 2273739850960152832 | withdrawn | - | - | - | none |
| 519576350012736640 | withdrawn | - | - | - | none |
| 523649593913651072 | withdrawn | - | - | - | none |

## What this page was made from

This repository's code at 22ae902 2026-12-30; the search rules in force (`fades/rules.json`): periods 3, dips 3, events 4, periods_single 3, dips_single 3, dips_alone 3.

| Record | Checksum (SHA-256, first 16) | Last changed (UTC) |
|---|---|---|
| `fades/confidence.json` | 6ecd4506f689d292 | 2026-12-23 19:24 |
| `fades/ranked.json` | 4171f78f794f13f5 | 2026-12-20 12:27 |
| `fades/single.json` | 4fac974e0e46a5a2 | 2026-12-21 08:53 |
| `fades/confidence_single.json` | 95c8d8d722b93aec | 2026-12-23 19:24 |
| `fades/dips_alone.json` | bd1a1d51b3a51125 | 2026-12-21 19:13 |
| `fades/confidence_alone.json` | f3075a512ca79b5d | 2026-12-23 19:27 |
| `fades/confidence_alone_moved.json` | 5b3aa2d1341325ed | 2026-12-23 19:31 |
| `fades/rules.json` | a2cfbfdad814f53c | 2026-12-21 18:36 |
| shared `observing/` (24 files, at commit ec43141 2026-12-30) | e8cd2481a7f4454a | 2026-12-26 21:11 |

<!-- sources: {"confidence.json": "6ecd4506f689d292", "confidence_alone.json": "f3075a512ca79b5d", "confidence_alone_moved.json": "5b3aa2d1341325ed", "confidence_single.json": "95c8d8d722b93aec", "dips_alone.json": "bd1a1d51b3a51125", "observing": "e8cd2481a7f4454a", "ranked.json": "4171f78f794f13f5", "rules.json": "a2cfbfdad814f53c", "single.json": "4fac974e0e46a5a2"} -->
