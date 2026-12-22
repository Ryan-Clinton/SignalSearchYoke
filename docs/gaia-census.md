# Gaia stellar anomalies in Breakthrough Listen's radio beams: the census

Made 18 December 2026, corrected 19 December. Step 1 of [gaia-dr4-proposal.md](gaia-dr4-proposal.md).
It asks which stars that others have already listed as strange in Gaia DR4 lie
in a radio beam Breakthrough Listen recorded. No radio data were read.

    python tools/gaia_census.py archive     # 859,127 file records
    python tools/gaia_census.py stars       # places of the 46,337 listed stars
    python tools/gaia_census.py count       # the census
    python tools/gaia_curves.py             # light curves of the most promising
    python tools/gaia_rank.py               # the ranked list
    python tools/gaia_ground.py             # the ranked stars in ASAS-SN
    python tools/gaia_orbit.py 5888663397135458688 58363.7 58387.4 --longest 150 --dimming 0.031

`gaia_curves.py` and `gaia_rank.py` run in their own environment
([packages](environments/gaia-windows.txt)).

Results are written to `data/analysis/gaia_overlap/` (`census.json`, `recordings.json.gz`,
`curves.json`, `ranked.json`), which is not in the repository.

## What was counted

- **Recordings:** 97,690 at Green Bank and Parkes whose place can be trusted.
  67,439 of them are of Parkes' Galactic plane fields, by a receiver with 13
  beams at once, each beam of each scan counted. `recordings.json.gz` keeps
  every recording's files, sub-bands, beam and product, so a search can start
  from it. Green Bank's and Parkes' single-beam recordings are grouped by name,
  minute and place, which is an approximation. How long each lasted is only in
  the files' own headers.
- **Places.** Most southern records in the archive have a wrong declination
  ([SETI Commons' audit](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-pointing-audit)),
  so a southern record is used only with that audit's check or correction, or
  when it is a survey field whose beam is where it should be. The recorder's
  node names the beam (two nodes a beam, one for each half of the band), and the
  receiver's pattern is exact: beams 2 to 7 lie 29.1 arcminutes from beam 1 and
  beams 8 to 13 lie 50.8, in steps of 60 degrees, turned as one. A beam counts
  within 1.5 arcminutes of its place in that pattern, round the centre the field
  is named for, north or south alike. This caught 283 scans with every beam
  filed at the centre. Left out: 199,868 files of southern records nobody has
  checked, 12,753 of beams out of place, 3,070 known to be wrong and 647 with no
  place, time or frequency. So the counts are lower limits.
- **Stars.** All 46,337 of the [dip candidate
  catalogue](https://doi.org/10.5281/zenodo.25324447)'s run list, placed by
  their Gaia numbers, and four lists from
  [gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies).
- **In a beam** means within half the half-power width of its centre, at the
  frequency of at least one of the recording's sub-bands.

## Result

| List | Stars | In a beam | In a beam aimed at a named target |
|---|---|---|---|
| Dip catalogue, run list | 46,337 | 8,799 | 111 |
| of these, its best class (Tier A) | 714 | 144 | 1 |
| Tier B | 13,628 | 2,319 | 41 |
| Single event, unconfirmed | 27,032 | 5,168 | 58 |
| Classed as not a dip | 4,300 | 993 | 10 |
| Unclassified | 663 | 175 | 1 |
| Smooth one-sided dimmings | 1,807 | 398 | 5 |
| Dips over 0.15 mag | 5,229 | 1,211 | 12 |
| A third, wider selection | 9,576 | 2,134 | 33 |
| ZTF dippers (Tzanidakis et al. 2025) | 81 | 5 | 1 |

Together 12,432 different stars, 115 of them on two lists or more. Of the dip
catalogue's 8,799, 8,766 have a file of fine channels (about 3 Hz) and 2,689
were recorded on two nights or more. The classes and lists are their authors';
none of these stars has been checked here except by the light curves below. The
lists were made in different ways from the same Gaia measurements, so a star on
two is not two independent findings.

## What the recordings can be used for

Nearly all of these stars are in the Galactic plane fields. Of the 3,922 named
field centres, 2,932 were recorded once, with no OFF look. **This project's
ON-OFF cadence test cannot be used on them.** What could stand in for part
of it is the receiver itself, since all 13 beams record at once:
[multibeam.md](multibeam.md).

The stars in beams aimed at named targets can go through the existing search
where a whole cadence exists. That has still to be checked for each.

## Recorded while dim

The catalogue's first and last event times are its first and last *marked
measurements*, not a dip's beginning and end, so they can't say whether a
recording fell in a dip. The light curves can. `tools/gaia_curves.py` read 284:
every star recorded between its marks, every Tier A star in a beam, and every
run-list star in a beam that another list names too. A measurement more than 30
days from the recording says nothing about it. Measurements by fewer than five
of Gaia's nine detectors, or with an error far above the star's usual one, are
left out first: 647 of 29,510, which changed the verdict for three stars and
none of those dim on both sides. Each star by its best-placed
recording:

| What Gaia saw on either side of the recording | Stars |
|---|---|
| Dim on both sides | 8 |
| The same, but in an eclipsing pair with a period shorter than the gap | 11 |
| Dim on one side, normal on the other | 25 |
| Dim on one side, the other unknown | 20 |
| Normal on both sides | 101 |
| Normal on one side, the other unknown | 94 |
| Unknown on both | 24 |
| No recording inside the light curve | 1 |

Dim on both sides is not proof that the star stayed dim between. These stars
were picked partly for having marked measurements on both sides, so 8 in 284 is
not a rate.

## Ranked list

`tools/gaia_rank.py` ranked those 8 with 70 of the 6,250 stars the telescopes
were aimed at: the 25 highest by each of largest dimming, largest brightening
and ordinary scatter, against targets of like brightness (2,998 have Gaia's
summary of 20 measurements or more). Four are left once known variables, close
doubles and jumps missing from the colour bands are set aside. Evidence from
something other than the light curve ranks first.

| | Gaia DR4 | G | What is odd | Seen from the ground? | Distance | Weakest transmitter its recording could show |
|---|---|---|---|---|---|---|
| 1 | 5888663397135458688 | 14.8 | Odd in two ways that **do not go together**. It faded by 0.034 mag, equally in blue and red, at two visits 24 days apart, once in 5.5 years. And its motion shows an unseen companion: a 1,889 ± 231 day orbit seen nearly edge-on (86.5 ± 1.9 degrees). The companion was not in front at the fading | **Can't tell** | 1.5 kpc | 9 × 10^15 W |
| 2 | 5699333095409343488 | 15.0 | Faded by 0.08 mag for at least 166 days, and again by 0.07 from about 620 days later to the end of Gaia's data, bluer light more than redder | **Yes, both times** | 5.7 kpc | 9 × 10^16 W |
| 3 | 5875673182657899392 | 15.5 | 0.037 mag fainter at two visits 31 days apart, and 0.10 fainter four months later | Can't tell | 1.6 kpc | 9 × 10^15 W |
| 4 | 5986431283857170688 | 13.4 | Its motion is bent by something unseen, with no orbit found. Its fadings are **ordinary**: it varies all the time, every 103 days | Yes, it repeats | 1.5 kpc | 1 × 10^16 W |

**None is a discovery of ours or a confirmed anomaly.** All four come from the
dip catalogue's run list, which does not say that one of them repeats every 103 days. VSX and OGLE's lists of eclipsing and long-period
variables have none of them; SIMBAD was down on both days and has not been
asked.

**The measurements look sound.** At every faint point at least eight of Gaia's
nine detectors measured the star, with errors of 0.001 to 0.002 mag, and the
blue and red bands each show the fading by three times their own error or more,
except that the red band can't say for 5875673182657899392. Neighbours on the sky were not dim at the same
moments (at most 1 reading in 150). But the dip catalogue's own fault tests
mostly could not decide for these stars: "not testable" or "not calibrated" for
scan angle, detector agreement and colour in all three it has results for,
and for neighbours in all but 5699333095409343488.

The order is by kind of evidence, not merit. The first two are kept level:
the first has two oddities, the second has one that two instruments saw.

### Seen from the ground

`tools/gaia_ground.py` compares each star's ASAS-SN light curve, from 2016 or
later to late 2026, with 12 or 13 neighbours of like brightness and colour
([packages](environments/gaia-ground-windows.txt)). ASAS-SN's pixels are 8
arcseconds wide, so other stars' light makes a fading look shallower. No
measurement is left out for being far from the usual. *Like stretches* are as
long, at the same time of year, in other years: how often the star, and its
neighbours, were as faint by themselves.

| Gaia DR4 | Days (MJD) | Gaia's depth, mag | ASAS-SN's depth | As deep in the star's like stretches | As deep in its neighbours' | Its share of the light within 8 and 16 arcseconds |
|---|---|---|---|---|---|---|
| 5888663397135458688 | 58364 to 58387 | 0.034 | 0.008 | 8 of 19 | 78 of 260 | 82%, 40% |
| 5699333095409343488 | 58203 to 58369 | 0.084 | 0.043 | 1 of 26 | 5 of 367 | 66%, 61% |
| the same | 58821 to 58867 | 0.069 | 0.034 | 0 of 24 | 6 of 327 | 66%, 61% |
| 5986431283857170688 | 58561 to 58582 | 0.034 | 0.020 | 4 of 24 | 5 of 299 | 97%, 79% |
| 5875673182657899392 | 58331 to 58362 | 0.037 | 0.011 | 4 of 19 | 74 of 260 | 45%, 33% |

The stretches overlap and share nights, so these are descriptions and not
significances.

- **The second star's fadings are seen by both instruments**, at the same two
  times, each at a depth its neighbours reach in under 2 in 100 like stretches.
  What ASAS-SN shows is that the light *in its pixels* fell. A third or more of
  that light is other stars', so an image sharp enough to part them (OGLE,
  ATLAS) is still needed. Gaia, which does part them, saw this star fade.
- **The fourth star repeats every 102 days** (Lomb and Scargle's method): 15% of
  its spread, where the strongest repeat of any of its 12 neighbours is 5%, and
  with the same phase in both halves of the ten years. The nights' own spacing
  does not repeat at that length. Gaia's 91 measurements of it repeat at 100 to
  105 days too. It is a slow variable star that no list checked here has.
- **The first and third stars' fadings are neither confirmed nor ruled out.**
  Depths like theirs are common there.

### The first star's orbit

`tools/gaia_orbit.py` draws the orbit 200,000 times from Gaia's errors and how
they go together.

**Corrected on 19 December 2026.** An earlier version of this page read the
solution's correlations in the wrong order, which gave wrong dates and
uncertainties. It said the companion could have been in front during the fading
in 12% or 2% of draws. It also took the distance between the two at a crossing
as if the orbit were round. With the order in
[Gaia's own table](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html),
checked against the solution's type and its `bit_index`:

- **The companion was not in front of the star when it faded.** Its crossings
  came about MJD 58153 (58091 to 58227) and 59010 (58757 to 59183), 95% ranges.
  Which is the one in front is not known. The fading was at 58364 to 58387, more
  than five standard deviations from both, and 3 draws of 160,000
  come within 60 days of it. So nothing close round the companion made this
  fading: it was then 2.3 astronomical units to the side on the sky (1.5 to 2.9),
  beyond the 1.3 that its gravity could hold. That rests on Gaia's errors being normal, which
  is rough for an orbit seen about once.
- **The fading cannot have made the orbit** either. If all the lost light came
  from one of two stars, the light's centre would move by 0.08
  milliarcseconds at most. The orbit is 1.16. Gaia's fit has no warning flag and
  a fair goodness of fit (1.96, where above 3 is poor), but a significance of
  6.0, so the orbit is likely rather than certain. Whether the scan direction
  could imitate it needs the raw positions, which have not been read.

So the star has two oddities that are, on this evidence, unrelated.

| What could the companion be? | Does it fit the orbit? | Does it fit the fading? |
|---|---|---|
| One ordinary star | **Unlikely, not ruled out.** Its own light pulls the centre back: 1.1 to 1.4 au at most, where 1.63 is seen. Enough in 0.3 to 7% of draws, by the star's mass and brightness | No: an eclipse would last 2 days at most, and the star was faint at visits 24 days apart |
| Something dark: a white dwarf, or two faint stars close together | **Yes**, of 0.89 (0.77 to 1.00) Suns, 3.7 au away on average | No, for the same reason |
| A dark one with a disc or cloud round it | Yes | Not at this date. To cover the star for 24 days it would reach 0.2 to 0.4 au, which its gravity could hold, so the idea can be tested at the next crossings |

Nothing here identifies it: a white dwarf is one possibility. The mass is for a
star of 1.12 Suns, Gaia's estimate, whose own error (0.98 to 1.21) is not in the
range. The star is also brighter than an ordinary one of that mass (absolute G
3.0 where 4.1 is usual), so it is older or heavier than Gaia takes it to be, or
the light is of more than one star. The pair's light and colours have not been
fitted together. The next crossings are about MJD 60,000 (early 2023,
59576 to 60277) and 60,840 (mid-2025, 60204 to 61309), both past. A fading as shallow as this one
is below what ASAS-SN can show for this star.

- **Infrared:** AllWISE shows no excess at 3.4 and 4.6 micrometres (W1 − W2 is
  −0.13 ± 0.04), and only limits at 12 and 22. That rules out warm dust close in
  and says nothing of cold. NEOWISE looked 28 days before the fading and five
  months after, not during it, and saw no change over 0.03 mag.
- NASA's TESS watched this place in 2019, 2021 and 2023, not during the fading.
  ATLAS has not been asked: it needs an account.

**The other four of the eight are known**, and kept as checks on the method:

- 4656300596812752896 is an R Coronae Borealis star in the Large Magellanic
  Cloud (OGLE-LMC-LPV-02510): it makes its own soot clouds, fell by 5
  magnitudes, and was recorded more than 1 magnitude down.
- 4685763935041309696 is an eclipsing pair in the Small Magellanic Cloud,
  OGLE-SMC-ECL-00932. OGLE's period of 795.4 days matches the two fadings Gaia
  saw, and puts the recording 10 days before mid-eclipse. This page first listed
  it as odd, and as fading once; both were wrong.
- 4057994850625877632 is a 2.06-day eclipsing pair (OGLE-BLG-ECL-019057), whose
  period the dip catalogue has wrong.
- 5237665480231366144 is a listed variable with a period of a quarter of a day.

**The telescopes' own targets gave nothing.** Of the 70, VSX lists 37 as
variables. 21 more are known close doubles, which Gaia sees now as one star and
now as two, so that the light jumps by up to 0.75 mag and back; 5 of 100 targets
drawn at random are. Eight jumped in G but not in the blue or red band, so the
star did not change. Three are eclipsing pairs by Gaia's class, and one has no
event by this measure.

**Radio reach is a separate question.** The last column is for a steady signal
sent equally in all directions, at a signal-to-noise of 10 in one 3.3 Hz channel
over 290 seconds in two polarisations, from the receiver's published noise (29
to 36 Jy by beam). It takes in the star's place in the beam and leaves out what
the search loses, so it is a best case. For the Small Magellanic Cloud pair it
is 1.4 × 10^19 W. Arecibo's radar sent about 2 × 10^13 W, in one direction.

## Since then, and not done yet

- Every Gaia star in the beams is counted, and the 6.2 million brighter than G 15
  are scored by light, motion, spectrum, place and infrared, listed or not:
  [gaia-everyone.md](gaia-everyone.md). Stars like 5888663397135458688, with an
  edge-on orbit and as deep a fading, are a few dozen among those of its brightness and colour.
- Not done: SIMBAD, OGLE's images and ATLAS for the ranked stars; the raw positions
  behind the first star's orbit; its light and colours fitted as a pair's.
- Not done: any radio search of these stars.
