+++
title = "174 candidate corrections to Gaia DR4 eclipsing-binary periods from TESS photometry"
summary = "174 eclipsing binaries not in VSX whose TESS light keeps the period of Gaia DR4's own velocity orbit, or twice it, and not Gaia's eclipse period: candidate corrections, with the evidence for each."
version = "1.0"
date = 2026-12-23
commit = "55a1f419c319"
pdf = "release-v1.0.pdf"
doi = "10.5281/zenodo.25573238"
based_on = ["https://gea.esac.esa.int/archive/", "https://archive.stsci.edu/hlsp/qlp", "https://vizier.cfa.harvard.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-23
note = "First version."
pdf = "release-v1.0.pdf"
doi = "10.5281/zenodo.25573238"
+++
## What this is

A table of 174 candidate corrections to the eclipse period in Gaia Data Release 4's catalogue of eclipsing binaries
(vari_eclipsing_binary): stars whose TESS light keeps the period of Gaia's own orbit from velocities, or twice it, and not Gaia's eclipse period,
with that period: 87 in the northern sky and 87 in the
southern. For each, Gaia also fitted an orbit from the star's own velocities, or from its velocities and motion on the sky together (nss_two_body_orbit),
made without its light. TESS's eclipses keep that orbit's period, or twice it, and not Gaia's eclipse period. None of the 174 is in VSX, the
International Variable Star Index.

The 174 are a selected sample, and their number says nothing of how often Gaia's eclipse periods are wrong at large. They come from a search
of Gaia's whole sky (G 10.5 to 14; the north and south split at declination −5°, searched alike) for eclipsing binaries single in Gaia's images, with a
good eclipse fit (global ranking 0.5 or more) and eclipses 0.1 mag deep or more, not in VSX, whose velocity orbit's period is not within 2% of 1/3, 1/2,
1, 2 or 3 times the eclipse period. TESS was asked of each such star whose orbit came from velocities.

## How TESS decided

Two tests, each committed to the project's repository before any TESS light was read for it, and run unchanged on both skies:

1. **Which period TESS's dips keep** (`tools/gaia_pairs_periods.py`, commit 77eafe2). Dips found in hourly medians of MIT's Quick-Look Pipeline
   light (QLP) are folded at the orbit's period and at the eclipse period; a period keeps the dips if they fall at one or two phases of it. The
   orbit's period keeps them and the eclipse period does not for 68 northern stars and 77 southern.
2. **Eclipses timed at each period** (`tools/gaia_pairs_timed.py`, commit 95dc035), for those the first test left unsettled. The eclipses are fitted
   in QLP's light at the orbit's period and twice it, and at the eclipse period and twice it; a period times them if the fit holds 3 eclipses or
   more, ends within 0.1% of where it started, and its times scatter about it within 3 times their errors. The orbit's period or twice it times
   them and neither of the eclipse period's does for 19 more in the north and 10 in the south.

For those of the first test, tess_period_d is Gaia's orbit period P or twice it, whichever keeps TESS's dips; it is not measured afresh. For those
of the second, it is the period the eclipse fit found at P or 2P. Where both P and 2P keep the dips, or both fits time the eclipses, the column
tess_period_status says so and tess_period_other_d gives the other: 55 of the 174. TESS's light alone does not tell
those apart (two like eclipses a turn at 2P look like one at P).

**How sure.** Each row is a candidate correction supported by TESS, not a definitive period. The first test's rows are *period supported*: the dips
fall on the orbit's period, which came from Gaia's velocities, independently of the light. The second test's are *period fitted*: the eclipses are
timed at it. How specific the dips are to the period is given for the first test's rows (tess_other_periods_keeping: the share of periods from
0.5 to 2.5 times the orbit's, P and 2P aside, that keep the dips too; worked out after the review, not part of the test as fixed). For most it is 0;
for 6 it is over 5%, so their dips, mostly 4 or few sectors, single the period out only weakly: 1115360233194195840, 1977861959129559936, 2695544118037203328, 5440106736481235328, 6651830599680172160, 6786929934144691328.
For none has it been checked in TESS's pixels that the dips are this star's and not a neighbour's (TESS's pixels are 21″ wide), nor that
every eclipse due was seen; a neighbour's eclipses, or a period that is a harmonic of the true one, would pass these tests. The dip times, the sectors
and each test's answer at every period tried are in the release, so any row can be looked at again without reading TESS afresh.

## Simple ratios

Gaia's eclipse period is within 3% of p/q times the orbit's (p and q 1 to 3, p/q not 1) for 14 of the 174 (8 northern,
6 southern): 1 at 1:2, 1 at 1:3, 4 at 2:3, 2 at 3:1, 6 at 3:2. Those may be aliases of a true period in Gaia's fit. The other 160 are at no simple ratio.

## Other catalogues

Each star was asked of nine catalogues within 3″ of Gaia's position through VizieR's mirror at the Center for Astrophysics (23 December
2026), by a rule committed before any answer was read (commit ce646e4): VSX (VizieR B/vsx/vsx); GCVS (VizieR B/gcvs/gcvs_cat); ASAS-SN (VizieR II/366/catv2021); ZTF (Chen et al. 2020) (VizieR J/ApJS/249/18/table2); TESS EBs (Prsa et al. 2022) (VizieR J/ApJS/258/16/tess-ebs); ATLAS (Heinze et al. 2018) (VizieR J/AJ/156/241/table4); WISE (Chen et al. 2018) (VizieR J/ApJS/237/28/table2); ASAS-3 (VizieR II/264/asas3); CRTS (Drake et al. 2014) (VizieR J/ApJS/213/9/table3). A catalogue's period agrees with TESS's if it is within 1% of
TESS's period, half it or twice it (a broad screen: the table marks which). A reply counts only if it says every catalogue was examined without error.

- 142 of the 174 are in none of the nine.
- 6 are listed with TESS's period already, so for them only Gaia's fit is put right: 406134925009140864 (ASAS-SN 3.4089 days); 1731075023781510912 (ASAS-SN 6.1132 days); 1782701080434952704 (ASAS-SN 2.5449 days); 4822911449189918208 (TESS EBs (Prsa et al. 2022) 10.1909 days); 6642072953677215104 (TESS EBs (Prsa et al. 2022) 5.89918 days); 6732236751149097088 (TESS EBs (Prsa et al. 2022) 2.04869 days).
- 26 more are listed only with other periods, in ATLAS (Heinze et al. 2018).
- 0 are listed with no period given; 0 had a reply that did not say every catalogue was examined.

So for 168 of the 174 no catalogue read held the period TESS keeps. SIMBAD did not answer at the time, and catalogues
not read here may list some.

## What it does not say

- It does not say the stars are odd. A wrong period in Gaia's fit is a fault of the fit; the stars are, as far as is known, ordinary eclipsing
  binaries.
- It does not give Gaia's error rate: the stars were chosen because two of Gaia's periods disagreed.
- That each period is the star's own and unique: see "How sure". The eclipses' shapes are not fitted here.

## The table

`period_release.csv`, one row a star: sky ("north" or "south" of declination −5°); gaia_dr4_source_id; ra_deg, dec_deg (Gaia's, epoch 2016.0);
g_mag; bp_rp; gaia_eclipse_period_d (from vari_eclipsing_binary's frequency); gaia_orbit_solution and gaia_orbit_period_d (nss_two_body_orbit);
tess_test (which test decided); tess_evidence ("period supported by dips" or "period fitted from eclipse timings"); tess_period_d;
tess_period_other_d (the other of P and 2P where both pass, else empty); tess_period_status; tess_dips_or_eclipses (the dips or eclipses it rests on);
tess_sectors (TESS sectors read); tess_other_periods_keeping (first test only, see "How sure"); eclipse_to_orbit_ratio; near_simple_ratio (p:q, or empty); catalogue_verdict ("listed with TESS's period",
"listed, other period", "listed, period unavailable", "not found" or "query failed or incomplete"); catalogues_listing; catalogues_with_tess_period
(each catalogue with its period, marked "(half)" or "(twice)" where it agrees at half or twice TESS's).

## Files

- `period_release.csv`: the table. `results.json`: its counts.
- `gaia.json`: Gaia DR4's rows for the 174 stars, by sky, as the table was made from them.
- `tess_periods.json`, `tess_timed.json`: the two tests' records for these stars, by sky: the dips' times (MJD) and the sectors read, each
  period's answer, and for the second test each fit's period, its error and the eclipses' times with their errors.
- `catalogues.json`: each star's answer from the nine catalogues, as VizieR gave it, by sky.
- `SignalSearchYoke-source-55a1f41.zip`: the code at commit 55a1f419c319. `python tools/gaia_period_release.py check FOLDER` makes the table and
  every count again from this folder's files alone.
- `SHA256SUMS.txt`: a checksum of each file. `LICENCES.txt`: whose each file is, and its terms.

Gaia data: ESA/Gaia/DPAC (CC BY-NC 3.0 IGO). TESS light: MIT's Quick-Look Pipeline (Huang and others 2020; Kunimoto and others 2021), served by
MAST. Catalogues: as named, through VizieR (Ochsenbein and others 2000).
