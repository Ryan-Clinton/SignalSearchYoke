# Gaia DR4: a proposal

Written 18 December 2026. A proposal: nothing here is built, and no protocol is
frozen. The figures marked *measured* came from trial queries made that day,
not from committed code; step 1 makes them again with a committed script.

## The question

Gaia's fourth data release (2 December 2026) gives light curves, and for many
stars spectra and positions over time, for 5.5 years of observations. Can it
show us something we would not have thought to look for?

Searching all of Gaia for strange stars is one answer, and others are already
doing it (below). This project holds something they do not use: a measured
search of Breakthrough Listen's radio recordings. So the question proposed is:

> **Among the stars the radio archive has already recorded, which are strange
> in Gaia, in any way, and do their recordings differ from those of ordinary
> stars?**

It can be answered with data that exist, and either answer is a result.

## What has been done already

Found in one day's search, so there will be more. The GitHub projects are not
peer reviewed, and their results are quoted, not checked.

| Work | What it covers |
|---|---|
| [gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies) | Summary statistics of 365 million DR4 sources searched for smooth one-sided dimming, then followed up in the infrared |
| [gaia-dr4-dip-candidates](https://github.com/fabian-juenemann/gaia-dr4-dip-candidates) | All 33,470 DR4 light-curve files searched for dips: a catalogue of 46,337 stars with six artefact tests |
| [gaia-scanner](https://github.com/Voyeger12/gaia-scanner) | General anomaly detection on 3.64 million nearby stars: infrared excess, companions, velocity, place in the colour-brightness diagram, and a learned model |
| [gaia-technosignatures](https://github.com/Skitourer/gaia-technosignatures) | Pre-registered DR4 searches for partial Dyson swarms and for changes timed to SN 1987A |
| [gaia-dr4-anomaly-search](https://github.com/m-kuehne/gaia-dr4-anomaly-search) | Variable and astrometric objects that Gaia's own processing left unclassified |
| [Tzanidakis et al. 2025](https://arxiv.org/abs/2508.03964) | 63 million Sun-like stars in ZTF: 81 new dipper candidates |
| [Suazo et al. 2024](https://arxiv.org/abs/2405.02927), [Ren et al. 2024](https://arxiv.org/abs/2405.14921) | Seven Dyson-sphere candidates among 5 million stars; background galaxies proposed as the cause |
| [Nilipour et al. 2023](https://arxiv.org/abs/2308.00066) | Gaia DR3 light curves searched for signals timed to supernovae |
| Gaia's own tables | `ap_class` holds its Outlier Analysis and unsupervised classes from spectra; `vari_unsupervised` holds clusters of variable sources |

So an all-sky search of Gaia for dips, or for anomalies in general, would
repeat work in progress. No search was found that joins Gaia's oddities to the
radio recordings. That is an absence from one day's looking, not a claim to be
first; step 0 looks properly.

## What the trials showed

- **Light curves can be had without an account** (*measured*). ESA's per-star
  service returned a server error for every request, its own generated link
  included. ESA's bulk files can be read in part over the web: Tabby's star
  took 5 seconds. [Gaia@AIP](https://gaia.aip.de/cms/services/data-delivery-service/)
  serves up to 1,000 sources a request, with a token, and is the fallback.
- **Gaia alone would not have found Tabby's star** (*measured*). It has 93 G
  measurements there. The faintest is 1.7% down, in March 2018, with others
  about 1% down in mid-2017. Against about 5,000 roughly main-sequence
  variables within 3 degrees it ranks 652nd by its deepest dip over its
  usual scatter. A search that looks rarely misses dips lasting days.
- **The overlap with the radio archive is large enough** (*measured*). The
  archive's target list has 12,087 names, 6,219 of them plain Hipparcos
  numbers. 5,009 of those were matched to DR4, and 2,315 have Gaia's
  variability statistics, 2,257 with 40 or more measurements. Their median
  brightness is G 8.4, and 197 are brighter than G 6. Some of these stars were
  recorded only as OFF pointings.

## The proposal

**Strange in any way, compared with like.** No star type, variable class or
kind of event is selected or excluded. Each star is compared with Gaia stars of
similar brightness, colour, absolute brightness, sky density and number of
measurements, so that "odd" does not just mean bright or crowded. Every measure
is still a choice about what could be odd, so the list is written down and
each star's score is kept by measure, not only as one total:

| Measure | From |
|---|---|
| Dips, brightenings, slow trends, repeats | light curves in G, BP and RP |
| Colour change during an event | BP against RP |
| Motion a single star would not have | astrometric fit statistics, companion tables |
| A spectrum unlike its peers' | BP/RP spectra, Gaia's outlier and unsupervised classes |
| Infrared excess | 2MASS, AllWISE |
| Several at once | the measures above |

### Steps

0. **Prior work**, read properly: the projects above, their candidate lists and
   later papers. Stop here if the join has been done.
1. **The overlap.** A committed script lists every archived pointing with its
   position, whether it was ON or OFF, and its band, then matches Gaia DR4.
   Two lists come out: the targets themselves, and stars already reported as
   strange (the catalogues above) that fall inside a recorded beam.
   *Continue if* there are enough stars with whole cadences for step 4's test,
   by a power calculation made before any radio result is looked at.
2. **Scores, validated first.** Known anomalies to recover: published debris
   white dwarfs, the ZTF dippers and deep eclipsing binaries. Tabby's star is a
   known limit, expected to be missed on its light curve, and is reported as
   such. Planted events (dips, steps, trends and colour changes of several
   depths and lengths) go into real light curves at Gaia's real observing
   times, giving recovery by depth and length beside the false rate on
   scrambled and ordinary stars.
3. **Ordinary explanations.** Bad time intervals, the scan direction, blended
   neighbours, ESA's correction to the light-curve errors
   ([known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues)),
   saturation of bright stars, known binaries, variables and young stars. Then
   TESS, Kepler, ZTF and ASAS-SN. An explained star keeps its label and its
   explanation.
4. **The radio test.** The strange stars and, for each, ordinary stars matched
   by session, band and receiver, searched by the existing pipeline and checks.
   The number compared, the matching and the cut are committed before the
   recordings are read. Two outcomes are reported: any signal left unexplained,
   and whether the strange group leaves more than its matched group.

### What it would cost

| Step | Data | Work |
|---|---|---|
| 1 | Catalogue queries | Trial match of the Hipparcos names: under 3 minutes |
| 2 | `vari_summary` is 137 GB whole, but only the overlap and its comparison stars are needed. The light curves are 7.2 TB whole, read in part | Not estimated; the read per star is measured first |
| 3 | Per-star queries to other surveys | Only the stars left |
| 4 | Up to about 90 GB of fine files a cadence, read a block at a time | The main cost. The number of cadences is fixed after step 1, and the runs share this machine with the research engine |

### What already exists here, and what is new

Already here: reading the archive, the search, the cadence test, the checks,
planted radio signals and the record store. New: the Gaia match, the scores and
their planted events. The research engine could later propose new measures of
strangeness through its own domain; that is not part of this proposal.

## What it could not show

- A star being odd in Gaia is not known to make a radio signal more likely.
  Step 4 tests for a difference; it does not assume one.
- The recordings and Gaia's measurements were mostly not taken together, so a
  signal tied to a brief event would usually be missed.
- The radio archive's stars are mostly bright and near. Nothing found here
  carries over to Gaia's other stars.
- An unexplained star or signal is a candidate for others to observe, not a
  discovery.
