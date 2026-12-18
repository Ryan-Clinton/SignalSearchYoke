# Strange Gaia stars in recorded radio beams: the census

Made 18 December 2026. Step 1 of [gaia-dr4-proposal.md](gaia-dr4-proposal.md).
It asks which stars that others have already listed as strange in Gaia DR4 lie
in a radio beam Breakthrough Listen recorded. No radio data were read.

    python tools/gaia_census.py archive     # 859,127 file records
    python tools/gaia_census.py stars       # places of the 46,337 listed stars
    python tools/gaia_census.py count       # the census
    python tools/gaia_curves.py             # light curves of the most promising
    python tools/gaia_rank.py               # the ranked list

The last two run in their own environment
([packages](environments/gaia-windows.txt)).

Results are written to `data/analysis/gaia_overlap/` (`census.json`,
`curves.json`, `ranked.json`), which is not in the repository.

## What was counted

- **Recordings:** 98,947 at Green Bank and Parkes whose place can be trusted.
  68,696 of them are of Parkes' Galactic plane fields, by a receiver with 13
  beams at once, each beam counted.
- **Places.** Most southern records in the archive have a wrong declination
  ([SETI Commons' audit](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-pointing-audit)),
  so a southern record is used only with that audit's check or correction, or
  when it is a field whose beam lies where the receiver puts it round the named
  centre. Left out: 199,868 files of southern records nobody has checked, 3,070
  known to be wrong, 3,839 of fields off the receiver's pattern and 647 with no
  place, time or frequency. So the counts are lower limits.
- **Stars.** All 46,337 of the [dip candidate
  catalogue](https://doi.org/10.5281/zenodo.25324447)'s run list, placed by
  their Gaia numbers, and four lists from
  [gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies).
- **In a beam** means within half the half-power width of its centre.

## Result

| List | Stars | In a beam | In a beam aimed at a named target |
|---|---|---|---|
| Dip catalogue, run list | 46,337 | 8,268 | 70 |
| of these, its best class (Tier A) | 714 | 135 | 1 |
| Tier B | 13,628 | 2,179 | 21 |
| Single event, unconfirmed | 27,032 | 4,849 | 40 |
| Classed as not a dip | 4,300 | 943 | 8 |
| Unclassified | 663 | 162 | 0 |
| Smooth one-sided dimmings | 1,807 | 375 | 2 |
| Dips over 0.15 mag | 5,229 | 1,156 | 8 |
| A third, wider selection | 9,576 | 1,992 | 20 |
| ZTF dippers (Tzanidakis et al. 2025) | 81 | 4 | 1 |

Together 11,686 different stars, 109 of them on two lists or more. The classes
and lists are their authors'; none of these stars has been checked here except
by the light curves below. The lists were made in different ways from the same
Gaia measurements, so a star on two is not two independent findings.

## What the recordings can be used for

Nearly all of these stars are in the Galactic plane fields. Of the 3,922 named
field centres, 2,932 were recorded once, with no OFF look. **This project's
ON-OFF cadence test cannot be used on them.** What could replace it is the
receiver itself: a signal from the sky should be in one beam, or neighbouring
ones, and interference in many at the same moment. That test is not built, and
would need its false rate and recovery measured as the cadence test's were.

The stars in beams aimed at named targets can go through the existing search
where a whole cadence exists. That has still to be checked for each.

## Recorded while dim

The catalogue's first and last event times are its first and last *marked
measurements*, not a dip's beginning and end, so they can't say whether a
recording fell in a dip. The light curves can. `tools/gaia_curves.py` read 269:
every star recorded between its marks, every Tier A star in a beam, and every
run-list star in a beam that another list names too. Of these:

| What Gaia saw on either side of the star's best-placed recording | Stars |
|---|---|
| Dim both before and after, within 30 days each | 8 |
| The same, but in an eclipsing pair with a period shorter than the gap | 10 |
| Dim on one side only | 45 |
| Not dim | 206 |

Dim on both sides is not proof that the star stayed dim between. These stars
were picked partly for having marked measurements on both sides, so 8 in 269 is
not a rate.

## First ranked list

`tools/gaia_rank.py` ranked those 8 with 70 of the 6,250 stars the telescopes
were aimed at: the 25 highest by each of largest dimming, largest brightening
and ordinary scatter, against targets of like brightness (2,998 have Gaia's
summary of 20 measurements or more).

| Rank | Gaia DR4 | G | What is odd | Recorded (MJD) |
|---|---|---|---|---|
| 1 | 4685763935041309696 | 15.1 | One smooth fading of 0.18 mag, dim at three visits over 71 days, quiet before and after. Blue, with no measurable parallax, and towards the Small Magellanic Cloud, so perhaps a luminous star in it. Gaia's own class is eclipsing binary (79%) | 58372.67 |
| 2 | 5699333095409343488 | 15.0 | 0.08 mag fainter for at least 166 days, seven visits, then back | 58203.56 |
| 3 | 5888663397135458688 | 14.8 | 0.034 mag fainter at two visits 24 days apart, once in the whole light curve, no colour change. No full astrometric fit | 58372.43 |
| 4 | 5986431283857170688 | 13.4 | 0.034 mag fainter at two visits 21 days apart, no colour change. No full astrometric fit | 58575.77 |
| 5 | 5875673182657899392 | 15.5 | 0.037 mag fainter at two visits 31 days apart; a deeper reading of 0.1 mag four months later | 58346.17 |

- **None of the five is a discovery of ours or a confirmed anomaly.** All come
  from the dip catalogue's run list. VSX lists none of them; SIMBAD was down and
  has not been asked. Long eclipses, dust and slow changes of the star itself
  are all still open. At the events' own moments their neighbours on the sky
  were not dim in any number (at most 1 reading in 150), so a fault of Gaia's
  that strikes a whole patch of sky is unlikely.
- **The other three are known variables.** The most spectacular is
  4656300596812752896, an R Coronae Borealis star in the Large Magellanic Cloud
  (OGLE-LMC-LPV-02510): it makes its own soot clouds, fell by 5 magnitudes, and
  was recorded while more than 1 magnitude down. One is a 2.06-day eclipsing
  pair whose period the dip catalogue has wrong, and one a listed variable with
  a period of a quarter of a day.
- **The telescopes' own targets gave nothing good yet.** Of the 70, 37 are
  variables VSX lists. Of the other 33, 21 are known close doubles, against 5 of
  100 targets drawn at random: Gaia sees such a pair now as one star, now as
  two, and the light jumps by up to 0.75 mag and back. All nine whose jump
  seemed to last over two visits were of this kind. Of the 12 left, three are
  eclipsing pairs by Gaia's class, one has no event by this measure, and eight
  rest on a single visit, which is most often a fault.

## Not done yet

- How many Gaia stars of any kind, listed or not, lie in the beams.
- Scoring by spectra and by motion, and by the shape of the light curve. This
  first list uses brightness alone.
- Scoring stars in the beams that no one has listed. Everything here starts from
  other people's lists or from the telescopes' targets.
- How strong a transmitter each recording could have shown at each star's
  distance.
- Any radio search of these stars.
