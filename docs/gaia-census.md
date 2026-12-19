# Strange Gaia stars in recorded radio beams: the census

Made 18 December 2026, corrected 19 December. Step 1 of [gaia-dr4-proposal.md](gaia-dr4-proposal.md).
It asks which stars that others have already listed as strange in Gaia DR4 lie
in a radio beam Breakthrough Listen recorded. No radio data were read.

    python tools/gaia_census.py archive     # 859,127 file records
    python tools/gaia_census.py stars       # places of the 46,337 listed stars
    python tools/gaia_census.py count       # the census
    python tools/gaia_curves.py             # light curves of the most promising
    python tools/gaia_rank.py               # the ranked list
    python tools/gaia_ground.py             # the ranked stars in ASAS-SN
    python tools/gaia_orbit.py 5888663397135458688 58375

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
| 1 | 5888663397135458688 | 14.8 | Odd in two ways. It faded by 0.034 mag, equally in blue and red, at two visits 24 days apart, once in 5.5 years. And its motion shows an unseen companion: a 1,889 ± 231 day orbit seen nearly edge-on (86.5 ± 1.9 degrees) | **Can't tell** | 1.5 kpc | 9 × 10^15 W |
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

### Seen from the ground

`tools/gaia_ground.py` compares each star's ASAS-SN light curve, from 2016 or
later to late 2026, with 12 or 13 neighbours of like brightness and colour
([packages](environments/gaia-ground-windows.txt)). ASAS-SN's pixels are 8
arcseconds wide, so other stars' light makes a fading look shallower.

| Gaia DR4 | Days (MJD) | Gaia's depth, mag | ASAS-SN's depth | Star's usual spread over as long | Its share of the light within 8 and 16 arcseconds |
|---|---|---|---|---|---|
| 5888663397135458688 | 58364 to 58387 | 0.034 | 0.012 | 0.014 | 82%, 40% |
| 5699333095409343488 | 58203 to 58369 | 0.084 | 0.039 | 0.008 | 66%, 61% |
| the same | 58821 to 58867 | 0.069 | 0.032 | 0.013 | 66%, 61% |
| 5986431283857170688 | 58561 to 58582 | 0.034 | 0.024 | 0.018 | 97%, 79% |
| 5875673182657899392 | 58331 to 58362 | 0.037 | 0.016 | 0.024 | 45%, 33% |

- **The second star's fadings are real.** Its first is five times its usual
  spread. The second stays at about the same depth from MJD 58850 to 58930, past
  the end of Gaia's data. Nothing as long or as deep is seen from 2020 to 2026.
- **The fourth star repeats every 102.6 days** in ASAS-SN, which none of its 12
  neighbours does. Gaia's 91 measurements of it repeat at 100 to 105 days too (no
  shuffled order of 200 did as well). Its two fadings came 198 days apart,
  nearly two turns. It is a slow variable star that no list checked here has.
- **The first star's fading is neither confirmed nor ruled out.** With the
  blending, 0.014 to 0.028 is expected, and 0.012 ± 0.014 was seen.

### The first star's orbit

`tools/gaia_orbit.py` draws the orbit 200,000 times from Gaia's errors and how
they go together.

- **The fading cannot have made the orbit.** If all the lost light came from one
  of two stars, the light's centre would move by 0.08 milliarcseconds at most.
  The orbit is 1.16. Gaia's fit has no warning flag and a fair goodness of fit
  (1.96, where above 3 is poor). But its significance is 6.0 and it has seen
  barely one turn, so the orbit is likely rather than certain. Whether the scan
  direction could imitate it needs the raw positions, which have not been read.
- **The companion:** 0.9 Suns (0.7 to 1.3) if it gives no light, about 3.8
  astronomical units away. Gaia's own range, allowing for light, is 0.7 to 3.1
  Suns, beside a star of 1.1.
- **The date says nothing.** The companion was in front within 60 days of the
  fading in 12% of the draws for one of the two possible crossings and 2% for
  the other. Any date at all would give 6%.
- **What would fit.** At a crossing the companion passes about 0.2 astronomical
  units from the star's centre, some 40 times the Sun's radius, so a plain star
  would most likely miss it. Something wide round the companion could cover it,
  as the disc in the 5.6-year pair EE Cephei does. No disc has been seen here.
- **Infrared:** NEOWISE looked 28 days before the fading and five months after,
  not during it, and saw no change over 0.03 mag then.
- **One orbit later** is late 2023, give or take eight months. ASAS-SN shows no
  clear fading from January to August 2024, and has a gap from late October to late December
  2023. NASA's TESS watched this place in 2019, 2021 and 2023, in neither window.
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

## Not done yet

- How many Gaia stars of any kind, listed or not, lie in the beams.
- Scoring by spectra, by motion and by infrared light across all the stars in
  beams. Motion has been looked at only for the 78 above, and infrared for four.
- Scoring stars in the beams that no one has listed.
- Any radio search of these stars.
