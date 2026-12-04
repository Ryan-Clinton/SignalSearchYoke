# What in the method is new

What in the production search ([method.md](method.md)) is already published,
what is a different arrangement of published techniques, and what has no
published equivalent found so far. Checked against the code at `55eec96`
(search version 4, checks version 6), turboSETI 2.3.2 and BLISS `2b98afe` as
in [method-turboseti.md](method-turboseti.md) and
[method-bliss.md](method-bliss.md), and against the published work listed
below. M04 of [method-audits.md](method-audits.md).

Two claims are kept apart:

- **against turboSETI and BLISS**, as run here: what this search does that
  they do not. That is settled from the three sources.
- **against published SETI work as a whole**: whether anyone has done it
  before. That needs a search of the literature that has not been made in
  full (M09). Where nothing was found, this says "none found", not "new".

Finding more planted signals than another pipeline does not by itself make a
technique new, and a technique's being known does not make the comparison
less useful.

## The answer

| Of the five descriptions M04 asks about | Supported? |
|---|---|
| A new detection algorithm | **no.** The detector is incoherent de-Doppler summation with a box over the smear, both published |
| An improvement to an existing algorithm | **not shown.** No single change has been shown to cause a difference in recovery (M05) |
| A new combination of established techniques | **supported against the two pipelines compared; not checked against all published work** |
| A more effective implementation of established ones | **supported for the conditions measured only**: more planted signals found at matched false rates in 2017; not in 2016, where both failed the false rate |
| A different trade-off between recovery and interference rejection | **supported**: measured in both directions (below) |

The part with no published equivalent found is the **cadence test**: how hits
in six looks are joined, and how a look without a hit is measured along the
event's track instead of being required to hold one. Most of 2016's false
candidates are of that kind (one ON hit, two ON looks measured along the
track); that they are caused by it is not shown (M05).

## Component by component

| Technique | Where | Standing |
|---|---|---|
| Summing power along straight drift lines (incoherent de-Doppler) | `searching.py` | **published**: Siemion et al. 2013; Price et al. 2020; turboSETI and BLISS |
| Every drift summed directly, not by a tree | `searching.py` | **published**: Margot, Choza (M02-01); BLISS, hyperseti |
| A box over the smear's width for each drift | `searching.Plane._width` | **published**: hyperseti ("different boxcar filters depending on the drift rate trial"), BLISS. Rounding the width up rather than to nearest is a choice, not a technique (M07-01) |
| Median and MAD normalisation of each spectrum | `searching.flatten` | **established statistics** |
| Noise measured on the summed lines, by box width, one drift standing for every drift of that width | `searching.Plane._measure` | **an arrangement not found in turboSETI or BLISS**; its benefit not measured. Known limit: the two signs differed by up to 10 times in crowded 2016 pieces (method.md) |
| Spectral kurtosis, as a recorded sign | `searching.kurtosis` | **published**: hyperseti flags by kurtosis and keeps flagged channels out of the S/N only; BLISS; Painter et al. 2025's screen (`pickles`) |
| Strongest hit taken, its track blanked, the area summed again | `searching.search` | **published**: hyperseti blanks hits and searches again. Re-summing only around the hit is an approximation, with measured costs (method.md, "Picking hits") |
| Shadow hits: 5 to 10 kept as evidence, unable to start a candidate | `searching.SHADOW_MIN`, `onoff.py` | **the principle is published**: looking below the threshold in the OFF looks is step 2 of Sheikh et al. 2021's blc1 framework, which `vetting.py` already follows; Tao et al. 2022 (FAST) note weak interference found below the threshold in reference beams. Keeping such hits inside the automatic event stage is this search's arrangement |
| Events seeded from every ON look | `onoff._events` | **unlike turboSETI**, which seeds from the first ON look (M02-05) |
| Projected frequency, drift-scaled tolerances, closest pair first, one hit a look, every member matching every other | `onoff._events`, `_tolerance` | **none found.** Greedy matching and complete linkage are standard methods; this use of them across a cadence was not found in turboSETI, BLISS or the papers read |
| A look without a hit measured along the event's track, at the best start and drift within the tolerances | `onoff.best_track`, `measure_event` | **none found.** Related: forced photometry; follow-up at a known position; blc1's check of OFF looks below the threshold. Its S/N is a maximum over many tries, not a single-trial S/N (method.md) |
| Each OFF look measured both along the drift and at a fixed frequency | `onoff.measure_event` | **an arrangement not found in the two pipelines** |
| Straightened cuts of ON and OFF looks compared by normalised dot product (the stamps) | `onoff.py` | **established** (template matching), adapted |
| The ten checks after blc1 | `vetting.py` | **published**: Sheikh et al. 2021's framework, automated here with chance rates. SETI@home's final analysis (Anderson et al. 2025) ranked candidates and grouped detections over 14 years |
| Interference measured from the hits of other files | `occupancy.py` | **published principle** (SETI@home); measured here per file |
| The ranking, $R=\sum_i \min(4,-\log_{10}p_i)$ | `ranking.py` | **a heuristic of its own**, its terms not independent (as `ranking.py` says); not a probability. Ranking candidates by score is SETI@home's practice |
| Planted signals at matched false-candidate rates | `matched.py` | **a published kind of test** (Margot et al. 2023: injection and recovery; SETI@home: birdies); what is new is the comparison made with it |
| An independent planting by setigen | `tools/setigen_plant.py` | **established experimental practice** |
| Curved tracks | `curved.py`, `curved_pass.py` | **experimental**, not part of the production method or any result here |

## What the distinct part costs

The same feature that has no published equivalent found is where most of
2016's false candidates are measured. At S/N 30 in 2016, this search raised 39.1 false candidates a block
and turboSETI 1.27, against a limit of 0.1 that both failed. Of this search's
3,938, **3,409 (86.6%) are one ON hit with the other two ON looks measured
along the track** (audits.md A5-02). Counted exactly by the event that
recovers each signal, requiring two ON hits would remove 86% of 2016's false
candidates at 30 for 11% of the planted signals found there (A5-02, second
entry). That is a measured trade-off, not yet a cause: which of the cadence
test's rules makes the difference in 2017's recovery is M05's question.

In 2017, with interference light, the search found more planted signals
than turboSETI and than BLISS's hits through this search's test at matched
false rates: 4,520 against 4,069 at 30, of 13,310 planted ([method-bliss.md](method-bliss.md)).

## What this does not claim

- That any single technique of the detector is new.
- That the cadence test has no precedent anywhere: the published work has not
  been searched in full. SonATA, seticore, UCLA's pipeline, the ATA's beam
  analysis and the FAST multibeam searches are still to be read (M09).
- That the cadence test causes the recovery found in 2017 (M05).
- That the search is better in general: one session each way, two
  comparators, one configuration each.

## For the paper

> This search combines established incoherent de-Doppler summation with a box
> over the smear, noise measured on the summed lines, and the blc1 checks
> automated. What distinguishes it from turboSETI and BLISS is the cadence
> test: hits joined across the ON looks one to a look, every member matching
> every other, and a look without a hit measured along the event's track
> rather than required to hold one, with weak hits kept as evidence against
> a candidate but never to start one. No published pipeline doing this was
> found, though the literature has not been searched in full. It finds more
> planted signals in a session of light interference and fails the false
> rate in a crowded one, mostly through candidates of one hit and two
> measured tracks. The techniques are not claimed to be new individually,
> and no general advantage is claimed.

## References and what was checked

| Reference | For | Checked |
|---|---|---|
| Siemion et al. 2013, ApJ 767, 94, doi:10.1088/0004-637X/767/1/94 | de-Doppler search | title and authors |
| Price et al. 2020, AJ 159, 86, doi:10.3847/1538-3881/ab65f1 | turboSETI's search and cadence | title and authors |
| hyperseti documentation, hyperseti.readthedocs.io (pipeline: dedoppler, hitsearch, preprocessing) | box by drift, blanking and searching again, kurtosis kept out of the S/N | the pages, quoted above |
| Sheikh et al. 2021, Nat. Astron., doi:10.1038/s41550-021-01508-8 | the blc1 framework, OFF looks below the threshold | already followed by `vetting.py`; the page was not reachable here |
| Smith et al. 2021, Nat. Astron., doi:10.1038/s41550-021-01479-w | blc1's detection | not reachable here |
| Tao et al. 2022, AJ 164, 160, doi:10.3847/1538-3881/ac8bd5 | weak interference below the threshold in FAST's reference beams | title and authors; the passage from a summary only |
| Margot et al. 2023, AJ 166, 206, arXiv:2308.02712 | injection and recovery of whole pipelines | the abstract |
| Painter et al. 2025, AJ 169, 222, doi:10.3847/1538-3881/adbc5e | kurtosis screen (`pickles`) | title and authors; its code already read (comparable.md) |
| Anderson et al. 2025, AJ 170, 111, arXiv:2506.14737 | SETI@home: ranking, grouping over years, birdies | the abstract |
| Houston 2023 and 2025, Acta Astronautica (sciencedirect S0094576523004083, S0094576525005259) | de-Doppler algorithms; normalisation | **not checked**: the pages refused access. For M09 |
