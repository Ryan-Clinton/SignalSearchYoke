# Gaia DR4: a proposal

Written 18 December 2026, revised the same day. The first plan for Gaia, now a standing
part of the project ([next-work.md](next-work.md), section 6). Of what is below,
only the [census](gaia-census.md) of step 1, with a
first ranked list, is built (`tools/gaia_census.py`, `tools/gaia_curves.py`,
`tools/gaia_rank.py`), and no protocol is frozen. The figures marked *measured* came from trial queries made
that day, not from committed code; step 1 makes them again with a committed
script.

## The question

Gaia's fourth data release (2 December 2026) gives light curves, and for many
stars spectra and positions over time, for 5.5 years of observations. Can it
show us something we would not have thought to look for?

Searching all of Gaia for strange stars is one answer, and others are already
doing it (below). This project holds something most of them do not: a measured
search of Breakthrough Listen's radio recordings. So the questions proposed
are, in order:

> 1. **Which stars inside a recorded radio beam, the intended target or not,
>    are strange in Gaia, in any way, and is there anything unexplained in
>    their recordings?**
> 2. **Was any of them recorded while Gaia saw it changing?**
> 3. **Do strange stars' recordings differ from those of ordinary stars?**

The third is secondary: it may have too few stars to say much (below). A star
found to be strange in Gaia is kept and reported whether or not a recording of
it exists.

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
| [Wlodarczyk-Sroka et al. 2020](https://arxiv.org/abs/2006.09756) | Gaia DR2 stars inside the beams of 1,327 Breakthrough Listen targets: 288,315 stars, with limits on transmitters |
| [SETI Commons, bycatch search](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-bycatch-eirp-limits) | Every reliable DR4 star within 1.5 half-power radii of every public Green Bank and Parkes pointing, with the weakest transmitter detectable. A draft plan, run on a test part on 9 December 2026. It gives limits; it does not score stars for strangeness |
| [SETI Commons, strangest light curves](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/gaia-dr4-strangest-light-curves) | Every one of the 101,836,005 sources in `vari_unsupervised` scored by its distance from its 20th nearest neighbour, with each score tested against its errors and a random control set. A draft plan of 9 December 2026, no result yet |
| [SETI Commons, pointing audit](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-pointing-audit) | The archive's 190,863 pointings listed, and those at named stars checked against the stars' true places |
| [Breakthrough Listen's Exotica catalogue](https://arxiv.org/abs/2006.11304) | 816 distinct targets, with an Anomaly sample and a Control sample. Its public recordings include the star ASASSN-V J213939.3-702817.4, which dimmed deeply |
| [Tusay et al. 2024](https://arxiv.org/abs/2409.08313) | TRAPPIST-1 recorded at the times its planets pass in front of each other: a radio search timed to predicted events |
| [Nilipour et al. 2023](https://arxiv.org/abs/2308.00066) | Gaia DR3 light curves searched for signals timed to supernovae |
| Gaia's own tables | `ap_class` holds its Outlier Analysis and unsupervised classes from spectra; `vari_unsupervised` holds clusters of variable sources |

So an all-sky search of Gaia for dips, or for anomalies in general, would
repeat work in progress. Joining Gaia to the radio beams is not new either, and
nor is pointing at anomalies. What was not found is DR4's new measurements used
to pick out strange stars in recorded beams, with the recordings then searched
by a pipeline of measured sensitivity, or a comparison of the two in time. That
is an absence from a day's looking, not a claim to be first.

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
  recorded only as OFF pointings. These are the named targets alone; the stars
  that share their beams are many times more.
- **Gaia and the radio recordings overlap in time, but rarely to the day**
  (*measured*, on 200 of the 2,315 stars drawn with a fixed seed). 192 have a
  radio recording within Gaia's 2014 to 2020 span. From such a recording to the
  nearest Gaia measurement is 9.7 days at the median: within 1 day for 12
  stars, 3 days for 33, 10 days for 100 and 30 days for 153. Gaia visited each
  star about 35 times. So a change lasting weeks or more can be matched to a
  recording, and one lasting hours or days almost never can. Times were
  compared without the correction between Gaia's barycentric time and the
  radio files' UTC, which is minutes and does not alter these figures.
- **The OFF looks are far from the ON beam** (*measured*, 320 neighbouring
  pairs at Green Bank). They are 2.0 degrees apart at the median, 17 half-power
  beam widths, and never under 4.2. A star elsewhere in the ON beam is
  therefore not in the OFF beam, and the cadence test still applies to it. Only
  a signal strong enough to enter through a sidelobe could be rejected wrongly.
  The 275 pairs with both looks in the north, where the recorded positions are
  right, give the same figures.
- **The archive's recorded positions cannot be used as they are.** The pointing
  audit above finds most southern declinations wrong by a few known sign
  mistakes (98% of Parkes records of named stars, 79% of Green Bank's), very
  likely in the record and not in where the telescope pointed. A match on the
  raw positions would look in the wrong beams.
- **Thousands of stars already listed as strange lie in recorded beams**, nearly
  all in the Galactic plane: [the census](gaia-census.md). A first count, of
  beams aimed at named stars and of the 17,929 candidates the dip catalogue
  gives places for (`tools/gaia_overlap.py`), found only 25, and an earlier
  version of this page wrongly took that to mean other people's lists could not
  supply the stars.
- **The named targets have enough Gaia data to start on** (*measured*). All
  6,250 are in DR4's main table, 3,013 have variability statistics and 804 have
  the 18 learned numbers.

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
| Unlike its neighbours in what Gaia's own model learned | `vari_unsupervised`: 18 numbers for each of 101,836,005 variable sources |
| Light around the star | residual images, the star itself removed: 7,036,695 sources, mostly brighter than G 13. The [Gaia paper](https://arxiv.org/abs/2612.03891) lists 373 checked cases |
| Infrared excess | 2MASS, AllWISE |
| Several at once | the measures above |

**Single spectra are left for later.** DR4 has nearly seven billion
([paper](https://arxiv.org/abs/2612.04042)), 49 TB, most with a signal-to-noise
ratio under 1. One claim from them, emission near 865.68 nm in TYC 5808-328-1,
shows the difficulty. [One check](https://zenodo.org/records/25144214) found
stray light from Venus adding noise to one of its two scans, and unflagged
spikes in 1 to 2% of other stars' spectra, and left the claim unproven.
[Another](https://github.com/jrobert1430-cyber/tyc-5808-328-1-gaia-anova) found
the excess to be on one detector of three, so an artefact, of unknown cause. A
search of all the spectra would first need that background measured. Until then
they are used to look closer at a star already picked out.

### Steps

0. **Prior work and reuse.** The projects above, their candidate lists and
   later papers. SETI Commons' pointing list and corrections are used (Apache
   2.0), checked on a sample, and so is its list of stars in beams once it is
   run. Its strangeness score is reused or compared with, not made again.
1. **The overlap, in place and time.** For every archived pointing: corrected
   position, time, ON or OFF, band and receiver. For every DR4 star in its
   beam: position moved to the date of the recording, the beam's response there
   at that frequency, and the weakest transmitter that could have been found at
   the star's distance. OFF pointings count as recordings of their own stars.
   Gaia times are converted to the radio files' time.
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
4. **The radio searches.** The stars, the cut and the rules are committed
   before the recordings are read. Only this step needs enough stars with whole
   cadences, by a calculation made before any radio result is looked at; steps
   2 and 3 go on without it, and what they find is reported by itself.
   - *Strange stars in recorded beams*: any signal left unexplained.
   - *Recorded during a change*: for changes that last long enough to match, the
     recordings inside the event, and those of the same star outside it as its
     own control. How many matches chance alone gives is found by keeping both
     sets of observing times as they were and exchanging events between stars
     of the same part of the sky and number of Gaia visits. Events are not
     moved at random through the mission: Gaia and the telescopes both see a
     star only in its seasons.
   - *Strange against ordinary*, secondary: matched by session, band, receiver,
     time recorded and sensitivity, and compared within a session only. False
     candidates ran from 0 to 39.1 a block between this project's own sessions,
     which would swamp any real difference between stars in different ones.
     The recording is what is counted, not the star: stars that share a
     recording share its interference.

   One dish cannot say which star in its beam sent a signal. A signal is
   therefore counted once, with every star it could have come from.

With few stars, finding nothing says little. If 23 independent stars (1% of the
2,257) are searched, each with an 80% chance of a signal being found, then
finding none still allows up to about 15% of such stars to be transmitting
(95% limit).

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
- Gaia's nearest measurement is typically days from a recording, so a signal
  tied to an event of hours or days would usually be missed.
- The radio search is for narrow signals drifting up to 4 Hz/s. Adding Gaia
  does not let it find broadband or pulsed ones.
- The stars in recorded beams are not a fair sample of the sky. Nothing found here
  carries over to Gaia's other stars.
- An unexplained star or signal is a candidate for others to observe, not a
  discovery.
