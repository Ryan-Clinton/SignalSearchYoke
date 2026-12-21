# Where things stand

Written by `tools/status.py` on 21 December 2026, 18:47 UTC from the records named below; do not edit by hand. What each number means, and the words for how sure each is, are in [stellar-workflow.md](stellar-workflow.md). The radio results are in the [report](report/report.md) and [docs/results/](results/); the plan is [next-work.md](next-work.md); the reports and where each is published are in [publishing.md](publishing.md).

## Gaia stars that faded with no known reason

From `confidence.json` (529 stars) as `tools/gaia_fades_confidence.py` last graded them. A short fade is one Gaia saw within a day; a long one was faint again on a visit over a day later. These grades say what explains a fade, not whether the star is new: that is asked separately (`tools/gaia_known.py`).

| Grade | Short fades | Long fades |
|---|---|---|
| firm: seen to repeat | 259 | 3 |
| firm: eclipses in TESS, the fade in one | 41 | 1 |
| joint fit: eclipses in TESS at a period that needed the fade | 3 | 0 |
| provisional: one survey | 17 | 0 |
| provisional: Gaia's orbit | 25 | 0 |
| provisional: possible | 23 | 5 |
| in conflict with TESS | 0 | 0 |
| not explained | 117 | 35 |
| **all** | **485** | **44** |

## Stars asked of the telescope

From the shared folder's `requests/` and `results/`. A request is a suggestion: TelescopeYoke weighs it with its own programmes, and Ryan agrees each night's plan at the start of the night. Nothing here schedules anything.

*Nights of usual brightness* counts a measured run only if it was judged good, outside the events, in the filter asked for, and has at least 60% of the minutes asked for as good exposure (frames judged good times their exposure). TelescopeYoke also requires it to match the star's other nights in camera, exposure, gain and comparison stars, which is not checked here. A good measurement that is too short is still a measurement; it is not a night of usual brightness.

| Star (Gaia DR4) | Request | Next event | Events listed ahead | Nights of usual brightness | Runs measured |
|---|---|---|---|---|---|
| 1827796970057388416 | open | 2026-12-26 03:12: deeper eclipse, 0.58 mag | 38 | 0 of 3 | none |
| 1854638896424423680 | open | 2027-01-18 18:08: eclipse, 0.12 mag | 9 | 0 of 3 | none |
| 1924613916658248448 | open | 2026-12-29 14:54: eclipse, 0.15 mag | 7 | 1 of 3 | 20 Dec 2026: good, counts (19.5 good minutes of 18 needed) |
| 1983808186729549696 | open | 2027-03-04 17:00: shallow eclipse, night of 2027-03-04 | 17 | 0 of 6 | 20 Dec 2026: good, does not count (5.9 of the 18 good minutes needed) |
| 2179905157832275200 | open | 2027-01-02 19:19: eclipse, 0.14 mag | 8 | 0 of 3 | none |
| 237913154949424640 | open | 2026-12-23 20:52: deeper eclipse, 0.64 mag | 59 | 0 of 3 | none |
| 458026719880692096 | open | 2026-12-21 17:00: monitoring, week from 2026-12-21: one short set on any clear night | 17 | 0 of 1 | none |
| 469659419765261312 | open | 2027-01-08 17:00: eclipse, night of 2027-01-08 | 18 | 0 of 5 | 20 Dec 2026: good, does not count (13.3 of the 18 good minutes needed) |
| 541445365706540288 | open | 2026-12-24 10:59: eclipse, 0.50 mag, if the period is 105.04 d | 8 | 0 of 2 | none |
| 2011040856365236736 | withdrawn | - | - | - | none |
| 2198402757348761344 | withdrawn | - | - | - | none |
| 2273739850960152832 | withdrawn | - | - | - | none |
| 519576350012736640 | withdrawn | - | - | - | none |
| 523649593913651072 | withdrawn | - | - | - | none |
