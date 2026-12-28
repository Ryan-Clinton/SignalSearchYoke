# A Gaia DR4 census of stellar anomalies: every Gaia star in the recorded beams, and our own list of odd ones

Made 19 December 2026. The [first census](gaia-census.md) asked which stars
*others* had listed as strange lie in a recorded radio beam. This one counts
every Gaia DR4 source there, listed or not, and scores the bright ones here. No
radio data were read.

    python tools/gaia_everyone.py fetch       # Gaia's tables for the sky the beams cover
    python tools/gaia_everyone.py light       # light-curve summaries, from ESA's bulk files
    python tools/gaia_everyone.py infrared    # AllWISE, by the match Gaia's archive holds
    python tools/gaia_everyone.py score       # the counts, the scores and the list
    python tools/gaia_velocity.py 5313528758879725952     # an orbit against the star's own velocities

[Packages](environments/gaia-windows.txt). The result is
`data/analysis/gaia_overlap/everyone.json`, which is not in the repository.

**The figures below are from the second scoring (20 December 2026).** Six faults were found in the first, of the day before, all now
put right in `gaia_everyone.py`:

- A star with no blue or red measurements was scored as steady. It is now *not known*, as are stars whose distance or images are not sound enough to judge a motion.
- A star measured more often looked odder, since more measurements reach further out. In made-up stars of pure noise the fifth seen most often was called
  fading five times as often as the fifth seen least; in the real northern ones 1.3 times, and slowly drifting twice. Stars are now compared with others seen as often.
- AllWISE was matched by Gaia's DR3 numbers as if they were DR4's. Of 44,862 northern stars tried, 1,401 (3%) have another number in DR4, and 162 kept a number that Gaia
  does not think is the same star. Gaia's own table of which is which (`dr3_neighbourhood`) is now used.
- Only stars odd in two ways were listed. The rarest 50 by each measure alone are now listed too.
- The heavy companion below was weighed without its velocities' own errors.
- Gaia publishes the velocities it rejects beside the good ones, marked, and `tools/gaia_velocity.py` used them all. Put right 20 December 2026, and all 33 stars with a sky orbit asked before were asked again. For 20 nothing changes, since Gaia rejects none of theirs. What did change is said at each star below; the most is 2228172687493835392, whose orbit the bad ones had hidden.
- Gaia's own correction to every distance (about 0.058 mas more parallax) was left out, so far companions came out too heavy. Put right 20 December 2026.

## How many

| | Stars |
|---|---|
| Every Gaia source in a beam, over 1,963 square degrees | 583,730,743 |
| Brighter than G 15: the ones scored | 6,182,543 |
| of these, with 20 or more brightness measurements | 2,631,278 |
| with an orbit, or a path that bends, found by Gaia | 572,840 |
| with clean infrared colours from AllWISE | 1,954,021 |
| with a recording of fine channels (about 3 Hz) | 6,151,067 |
| **Odd in light** | 2,103 |
| **Odd in motion** | 3,416 |
| **Odd in spectrum** | 1,078 |
| **Odd in place**: its brightness and colour are like no other star's | 4,981 |
| **Odd in infrared** | 1,181 |
| **Odd in two or more** | 109 |
| and Gaia's images show a single star | 66 |
| and on none of the published anomaly lists held here | 65 |
| and not in VSX, nor given a variable class by Gaia | **21** |
| and recorded in fine channels | 20 |

The other 577 million are too faint to be scored this way, and have only been
counted. "The published lists held here" are the dip catalogue's run list and
the four others of the first census. That is not all of the literature.

## How a star is called odd

Each star is compared only with stars of like brightness, colour and crowding
(256 groups, which also part stars by how often they were measured). *Odd* means among the rarest 1 in 1,000 of its group in one of the
five, so about that many are odd by design, and the counts above are not discoveries.

- **Light:** fades, brightens, restless or drifting slowly. The blue and red light must
  move by at least a third of what G does. Without that rule the list
  filled with close doubles, which Gaia sees now as one star and now as two.
- **Motion:** a sound orbit that needs a heavy dark companion, or a path bent by
  something unseen. A star that Gaia's images show to be two is left out.
- **Emission** ("spectrum" in the tables here)**:** the share of visits with emission lines, and nothing else. Odd absorption, or two
  stars' light in one spectrum, is not looked for.
- **Place:** how far it is from any other star in colour and true brightness.
- **Infrared:** too bright at 4.6 or 12 micrometres for its 3.4.

## Do oddities go together?

Single stars only. *By chance* shuffles each oddity within its group of like stars; *at
most* is the largest number the shuffles gave.

| Odd in both | Found | By chance | At most |
|---|---|---|---|
| light and infrared | 10 | 0.4 | 2 |
| place and infrared | 10 | 0.2 | 2 |
| motion and place | 10 | 2.1 | 5 |
| spectrum and infrared | 9 | 0.02 | 0 |
| light and place | 9 | 1.6 | 4 |
| light and spectrum | 7 | 0.2 | 1 |
| spectrum and place | 7 | 0.4 | 2 |
| motion and spectrum | 3 | 0.4 | 2 |
| light and motion | 2 | 0.8 | 3 |
| motion and infrared | 1 | 0.5 | 2 |

Light, spectrum and infrared go together because young stars and hot stars with
discs change, glow in lines and have warm dust or gas. That is known physics.
**Light and motion**, the pair that 5888663397135458688 shows, **turn up together no more
often than chance.**

### Is that star's combination rare?

Stars with an orbit, beside five like them without (of like brightness, colour,
distance, number of measurements and crowding), asking how many show a fading as
deep for their scatter as that star's:

| Stars with | Number | Share with such a fading | Like stars without |
|---|---|---|---|
| any orbit | 64,830 | 1.63% | 1.53% |
| an orbit of over 1,000 days | 31,720 | 1.46% | 1.57% |
| an orbit within 10 degrees of edge-on | 11,346 | 3.17% | 1.49% |

So a long orbit does not make a fading likelier. An edge-on one does,
most likely because some of those pairs eclipse. Among 262,790 stars of its brightness and
colour, 7,474 have an orbit, 1,289 of those are edge-on, and **32 of those have as deep a
fading**. It is one of a few dozen, not one of a kind.

Asked the other way round: of 1,219 single stars on the dip catalogue's run list, 11.9%
have an unseen companion, against 8.2% of 6,095 like stars. Eclipsing pairs on
that list would do this, and have not been taken out.

## The 21

Every one was looked up in SIMBAD, catalogues of spectral types, 2MASS, AllWISE and Gaia's table of false signals. Only three were in the first scoring's 21. None of them is a sign of anything artificial.

| What it looks like | Stars |
|---|---|
| Pairs: a star and a companion that Gaia's orbit shows | 7 |
| Hot stars with discs of gas (Be stars), four of them already listed for their emission lines. One, 5541793213959987968 (SS 188), is a known X-ray binary | 5 |
| Dim, cool stars nearby, below the usual line, as old stars poor in metals are | 5 |
| Thick with warm dust, and not explained here: 4204109530603055232, not in SIMBAD, and 4516619051963628800 (IRAS 19149+1946), there as a plain star | 2 |
| Dusty, and listed as a likely young star: 5235954708871254144 | 1 |
| Scattered bright readings, most likely a blend, which Gaia's table of false signals bears out: 4062570330838445056 | 1 |

Of the pairs, four have velocities that agree with the sky orbit, and their stars are giants or bright enough to hide an ordinary companion: 4061400381769067392 (HD 159254), 5860493050226182016 (HD 107027),
5860753359622059136 (HD 311104) and 5864832479081358592 (HD 116420). None of the 50 strongest cases for a dark companion is in Gaia's table of black-hole candidates.

The stars below are those that stood out in the first scoring. Of them only 5313528758879725952 and 5317163916129198976 are still among the 21; what was found of the others stands.

### 5313528758879725952: a heavy companion, and it shines

G 10.0, 1.8 kpc away, listed as an emission-line star (SS 201, "Be:"). Gaia's
orbit of 88.45 days asks for a companion of about 5.5 Suns, which Gaia's own table
weighs as if it gave no light. A dark companion of that weight would be a black hole.

**The star's own velocities say it is probably not one.** Gaia's 25 velocities, fitted
without the orbit from the sky, give 88.369 ± 0.010 days against 88.450 ± 0.066,
a nearly round orbit (eccentricity 0.01), and 0.8 km/s of scatter left from 38. Searched from 2 to 2,000 days
with no hint, they give the same period, far ahead of any other. Gaia did not use them in its orbit (`rv_used` is 0), so the
orbit is real. But the star swings by 62.3 ± 0.3 km/s, where a dark companion would
give 47 ± 3 (with Gaia's own correction to the distance, which earlier versions left out). The light's centre moves less than the star does, so the companion
gives light of its own: 9 to 24% of it, for a star of 4 Suns. No draw of 200,000
allows a dark one, if Gaia's errors are normal and go together as it says. That rests on Gaia's orbit from the sky having
no fault of its own; spectra from the ground showing the companion's lines would settle it.

A round orbit, emission lines and a heavy companion are what is left when one star has
passed much of its mass to the other. The companion weighs 5 to 9 Suns, depending on
whether the star is the stripped remnant of one (about 1 Sun) or an ordinary giant (about 4). Which,
needs a spectrum. Gaia's list of black-hole candidates does not have it, nor do six of
the seven papers on such pairs of December 2026 that were searched for its number; the
seventh (arXiv:2612.13669) could not be read. *Read 21 December 2026* (its first version; the authors withdrew it on arXiv): it is not among its nine. Nor is it among the 67 candidates of the catalogue those come from (Janssens and others, arXiv:2612.10109), which fitted Gaia's orbits of every star in the Alma Luminous Star catalogue (ALS III) and set aside those whose light's centre moves too little for a dark companion, as this one's does. Whether it is in ALS III, so set aside by that test as here, is not known: VizieR at Strasbourg was down, and Harvard's copy could not be searched for it. **Gaia rejects all 25 of these velocities, because the star has emission lines,** so all said here of the
companion's light waits on velocities from elsewhere. That they repeat in the sky's own period to 0.8 km/s says they follow the orbit; whether their swing is the star's true one is not known
(`tools/gaia_velocity.py 5313528758879725952 rejected`).

**Its type is known: an uncertain Be star** (read 22 December 2026, through VizieR's Harvard copy, every table within 3 arcseconds). Monsalves and others (2025, J/A+A/704/A155, table `candms`) list it among their candidate massive stars, with Skiff's compiled type "Be:" and a chance of 0.74 that it is B2 or hotter; it has no type from ALS II (Pantaleoni González and others 2021, J/MNRAS/504/2968), and no ALS table in VizieR holds it, so whether ALS III has it is still unread. A Be star's disc adds light and can dim it, both of which a companion's light was so far read from here: the "shining" companion may be the disc's, and this is the first thing a fit of its light must allow for.

### 5849475698846179968: a long eclipsing pair

A red giant, G 12.2, about 110 times the Sun's width. It faded twice, by 0.20 mag at
MJD 58212 and 0.05 at 58564, each for less than three months. It has an edge-on orbit of 2,781 ±
134 days (88.6 ± 0.8 degrees) and a companion of about 3 Suns. Its velocities put the
companion behind the giant at about 58224 and in front at about 58552. **Both
fadings fall within 12 days of a crossing**, and an eclipse by a giant this size lasts 40 to 60
days. So it is an eclipsing pair, not in VSX and not classed by Gaia, and nothing
strange.

It is also a check on the method: the same question, asked of 5888663397135458688,
found its companion nowhere near the front when it faded.

### 1827796970057388416: an eclipsing pair that can be watched from Britain

*Gaia DR4 rows read 23 December 2026, after the work above; looked at, not tested:* Gaia DR4 resolves a companion, 1827796970038319744, 3.35 arcseconds away (about 3,150 au), and fits the two together (nss_resolved_pair, DiverseJerk, fractional mass from the acceleration 0.51), and fits the star's own path as accelerating (nss_acceleration_astro, JerkColour, significance 53.4). A wide companion, then; its light lies within TESS's pixels and ASAS-SN's.

G 13.5, at +22.6 degrees, not in VSX. Gaia classes it as an eclipsing pair of 39.15 days, so
the pair is not a discovery, and also finds its path bent, as a third body farther out would bend it.

    python tools/gaia_eclipse.py 1827796970057388416 --period 19.5737 --middle 58718.9 --from 61393

ASAS-SN has 3,595 good measurements of it from 2015 to 9 December 2026 ([packages](environments/gaia-ground-windows.txt)). They show:

- **An eclipse every 19.573 days**, 0.58 ± 0.02 mag deep, about 40% of the light, lasting 13.5 hours with 2.5 at
  the floor.
- **Probably two stars of nearly the same size, going round in 39.146 days** and eclipsing each other in turn: every
  second eclipse is a little deeper (0.60 against 0.55 in ASAS-SN, and the same way round in
  Gaia). That rests on 13 measurements at the floor.
- **No sign of the third body in the timing.** Five stretches from 2017 to 2026 are each on time to within
  their errors, 0.005 to 0.03 days. That limits how far it can carry the pair towards
  us and away over those years, and does not rule it out.

**Next eclipses, middle, UTC (± 6 minutes):** 26 December 2026 09:32, 14 January 2027 23:18, 3 February 13:03,
23 February 02:48, 14 March 16:32, 3 April 06:17 (as seen from Earth; earlier versions gave times at the Sun's centre, 2 to 5 minutes out). **An earlier version of this page said 26 December at 18:00, give or take most
of a day, from Gaia alone. That evening the eclipse is already over.** From Britain the
star is low in the dark until summer: 23 February and 3 April, before dawn, need a clear eastern horizon. The best of
2027 are the evenings of 6 September (from the floor back to normal) and 15 October (fading to the floor). Any clear evening before then gives the star's usual brightness to compare with.

### 5542697665352197376, 5317163916129198976 and 2929976219182449792: discs coming and going

Each changed by 0.2 mag over months and settled or went on changing. Gaia's
spectra class all three as Be stars, whose discs do this. Not in VSX.

## The northern sky, by the corrected scores

Every star north of −5 degrees and brighter than G 14, in a beam or not (`north` after a command), scored 20 December 2026: 7,493,153 stars. Distances have Gaia's correction.

| | Could be judged | Odd |
|---|---|---|
| Light | 2,470,104 | 1,952 |
| Motion | 4,950,251 | 4,727 |
| Emission lines | 7,021,302 | 2,436 |
| Place in colour and brightness | 6,843,024 | 6,720 |
| Infrared | 4,884,863 | 4,220 |

249 are odd in two or more, 160 of those are single in Gaia's images, and **33** of those are on none of the lists held here, not in VSX and given no kind of variation by Gaia.

Most pairs of oddities turn up together more often than chance, as in the beams: place with infrared 36 times (0.9 by chance), emission with infrared 34 (0.2), light with emission 27 (0.7). Motion with place does so less (9; 2.8 by chance, 6 at most),
and three do not: motion with emission (none), motion with infrared (4; 2.5) and light with motion (2; 1.1).

### The 33

A provisional reading, from catalogues on VizieR and SIMBAD, which has answered for 32 of them. In Gaia's table of false signals one stands out, 1828006358322340224: its light follows the angle of the scan strongly, so
its changes may be Gaia's own.

- **14 are hot or emission-line stars already listed as such** (spectral types Be, B7e, B8, B9 or "em", or a likely Be star by J/A+A/638/A21). Known physics, as above.
- **6 are odd in motion and place:** stars with an orbit that asks for a heavy companion. One is listed as a subdwarf (432999228188074624, FBS 0300+439). All are tested below.
- **1923682286712356992 is a known white dwarf, WD 2329+407**, 36 parsecs away and 16,600 K, far too bright at 4.6 and 12 micrometres. That is known too: it was listed as having a
  [disc of dust](https://arxiv.org/abs/1304.7801) in 2013, and its infrared [changes](https://arxiv.org/abs/1901.09468). The search found it unprompted, which is a check on the infrared score.
- **1826385849976147840 is a known spectroscopic binary** (UCAC4 553-103463). [A search of 2023](https://arxiv.org/abs/2207.05086) for hidden compact companions lists it from its velocities in DR3, and found no strong candidate among its stars.
  DR4's orbit on the sky is what adds the companion's light, below.
- **Nine are not in SIMBAD at all:** 524552194182708992, 1828006358322340224, 2164169119225403776, 2034396888562290688, 2124298044443869056, 2203595853840534656, 517937016834895616, 184683323148148224 and 3369987166154163200.
  The first and sixth are likely Be stars by J/A+A/638/A21. Eight of the nine are there for their infrared, which a cloud or a neighbour can fake, so the WISE images were looked at
  (with 4578454898686682624, for which SIMBAD gave no answer). At 12 micrometres the glow is a cloud's in 524552194182708992, 1828006358322340224 and 517937016834895616, and a neighbour's, 11 arcseconds off, in 2124298044443869056. 2034396888562290688 is faint in a
  crowded field beside a bright star. 3369987166154163200 is a red dwarf, whose colours are near what such stars have. In 184683323148148224 and 4578454898686682624 the excess is slight. Only 2203595853840534656 glows strongly and by itself, as a Be star does.

### Dark companions

The distance correction changed 19 of the 50 strongest cases for a heavy dark companion, and left the stars named here in. All 50 were held against Gaia's own table of 126 black-hole candidates (`gaiadr4.bh_two_body_orbit`). Six are in it: Gaia BH1, three that Gaia calls uncertain, and two it has refuted.
Four were tested against their own velocities, and none is a dark companion that can be believed:

| Star | What the velocities say |
|---|---|
| 4254464831022874240 | Gaia-BHOI-079, which Gaia has refuted. They do repeat in 83.3 days, as the sky orbit does (83.6), but swing by 6.9 ± 0.8 km/s where a dark companion of about 10 Suns needs 50, and a quarter of a turn out of step |
| 1635836292952239104 | Gaia rejects 18 of its 44, and those made nearly all the scatter. The 26 good ones swing by 9 ± 7 km/s on the sky's orbit, where a dark companion needs 65 |
| 2254761318192990592 | The same: 36 of 58 rejected, and the 22 good ones swing by 2 ± 6 km/s, where a dark companion needs 36 |
| 2060571037709464064 | No orbit of that period, with the 2 of 25 that Gaia rejects left out or in. Its companion is seen to shine: it is [eclipsed](gaia-fades.md) |

So this score finds candidates, and the velocities and Gaia's own table are to be asked before anything is said of one.

### 2228172687493835392: a companion of two Suns or more that does not show

A star of G 14.0 in Cepheus, 4,900 K, 1,900 parsecs away and a little evolved. Gaia has an orbit for it from its path on the sky, and weighs the two at 1.7 and 3.5 Suns (2.6 to 4.5). It was passed over here because its velocities ran from −892 to +894 km/s.
Gaia rejects 10 of the 37, the wildest among them. **The 27 good ones follow an orbit** (20 December 2026):

| | From the velocities alone | From the sky |
|---|---|---|
| Period, days | 98.58 ± 0.09 | 97.77 ± 0.19 |
| Eccentricity | 0.47 | 0.61 ± 0.12 |
| Swing of the star | 52 ± 6 km/s | 68 (55 to 83) if the companion is dark |

They fit to within their errors (chi squared 18.7 for 21). Each velocity left out in turn is foretold to 6.8 km/s, where the errors are about 6, and none of 200 shuffled sets comes near (194 at the least). Of the ten rejected, five lie within two errors of the same orbit, and five do not.

**The companion weighs at least 2.1 Suns if the star is 1 Sun, and 2.6 (2.1 to 3.2) if it is 1.7.** A single ordinary star so heavy would outshine the one seen, and the two swings allow a dark one. So it is a neutron star or black hole, a close pair of lesser stars, or a fault not found yet. What speaks against haste:

- The two periods differ by 3.8 errors. Gaia used the velocities in its own work on the orbit (`rv_used` is 1), perhaps the bad ones too.
- A close pair of two stars of 1.2 Suns would give about a third of the light. The swings make that unlikely, not impossible. Its lines would also hold back the swing seen, and the companion would then be heavier.
- Other stars here with sky orbits near 98 days (1635836292952239104 at 97.5, 2254761318192990592 at 99.6) turned out to be no such thing, so that period may be one Gaia makes by itself. The velocities are what sets this star apart.
  **The velocities' period is not Gaia's sampling** (`tools/gaia_window.py`, `everyone/window.json`, 21 December 2026). The times of the 27 good velocities repeat only weakly near 98 days (a window of 0.22, where it peaks at 0.43 to 0.57 at 23, 34, 40 and 86 days), and velocities of pure noise at those times, through the same search for round orbits, found a period within 3% of 98.2 days in 4 of 300 tries. The two stars above, the same test: their velocities give 39.5 and 22.4 days, not their sky's 98, so in them the sky's period stands alone, while in this star the sky and the velocities find it apart. Gaia's sky orbit may still have been helped by the velocities (`rv_used`), so the two are not wholly independent.

ZTF has 1,406 measurements, steady to 0.0135 mag, with no swing over 0.002 at that period. No other star as bright as G 20 lies within 7 arcseconds. It is not in Gaia's table of black-hole candidates, and no abstract on arXiv gives its number; the lists inside papers have not been gone through, and SIMBAD has no entry for it (asked 20 December 2026).
**No second set of lines in Gaia's own spectra** (`tools/gaia_second_lines.py`, `everyone/second_lines.json`, 21 December 2026). Gaia has 36 epoch spectra of it, each too noisy alone (a signal about 1.6 times its noise at each point); the 27 with good velocities were moved to the seen star's frame and averaged, that star was taken out of each, and what was left was averaged again in the frame of a companion swinging opposite, 0.3 to 4 times as far. Nothing like the seen star's lines is there: the strongest, 0.037 (at 1.95 times the swing), is under what the same leftovers in shuffled order give (median 0.071, 99% 0.110). A made-up companion with 15% of the light, put in at 1.6 times the swing, came out at 0.145 against the 0.176 expected, at 1.65. So a companion with lines like this star's gives under about a tenth of the light. That speaks against one ordinary star of 1.2 Suns or more, and against a close pair of two such stars only if their own lines move together; a pair close enough to whirl in days smears or splits its lines and would hide better here, as would a hot star with few lines in this range.

**Two ordinary stars in a close pair are not ruled out** (`tools/gaia_hidden_pair.py`, `everyone/hidden_pair.json`, two tests fixed before the light was read, 22 December 2026). Each pair is two main-sequence stars of half the companion's mass, 1.30 Suns if the seen star is 1.7 and 1.05 if it is 1.0 (Mamajek's table of dwarfs). They would give 35% or 18% of the light in G, and 30% or 16% in TESS's band; the seen star, by Gaia's reddening and corrected parallax, is 5.1 Suns across at 1,882 parsecs. To last round the 98-day orbit, the pair's own orbit must be under about 5.1 days (Mardling and Aarseth), and over 0.5 days (0.4) for its stars not to touch.

- *Their own light.* So close a pair pulls itself out of round, and its light swings. TESS (11 sectors, 60,948 measurements, the star 68% of the light in its pixel) shows no swing as large as such a pair would make, seen edge on, at inner periods up to about 1.7 days (1.30 Suns) or 1.1 days (1.05 Suns); at the shortest, 97 to 99% of tilts are ruled out. Beyond about 2 days (1.4) TESS's own wander, up to 0.0015 mag, is larger than the 0.0002 to 0.0009 mag such a pair would make. So the test fails as fixed: at the worst period no tilt is ruled out.
- *Eclipses round the 98-day orbit.* Gaia sees that orbit at 91.25 ± 5.63°, and the companion passes the star 78 Suns from it near periastron (70 if the star is 1 Sun). A pair in line with the orbit would pass behind the seen star there if the orbit is within about 5° of edge on, each of its stars taking away about 0.17 mag. ZTF (1,406 measurements) and TESS together leave no dip deeper than 0.011 mag that could hide at 99% of the periods from 97.5 to 98.8 days and the moments in the orbit, so no such eclipse happens. That rules the pair out for 58% of Gaia's tilts (60% for a star of 1 Sun): by the rule fixed beforehand, "partly tested".

A close pair therefore stays possible: an inner orbit of about 2 to 5 days (1.4 to 5 for a star of 1 Sun) in an outer orbit more than about 5° from edge on, or a pair whose orbit is not in line with the outer one. A dark companion is still not shown.

**What would settle it:** velocities from the ground at the two ends of the orbit, and a spectrum sharp enough to show a second set of lines.

The 6 of the 33 with a heavy companion were tested the same way, with 13 others high on the list. In four the velocities and the sky give one orbit; in the rest the velocities are too few or too scattered to settle it, but for 2228172687493835392, above, once the bad ones are left out:

| Star | Orbit | Companion | Its share of the light |
|---|---|---|---|
| 1826385849976147840, G 12.4, 7,850 K | 164.4 days, nearly round | 2.5 Suns if the star is 0.5; 5.3 if it is 4 | 7 to 10%, and 0.5% at the least |
| 3431894343721892352 (LS V +25 30), G 9.5, A2 II | 2,056 ± 89 days | 2.1 to 4.7 Suns | 2%, and none is allowed |
| 445064684677614848, G 12.8, 4,100 K | 1,452.8 ± 2.5 days | 2.6 to 5.4 Suns | 9 to 13%, and 2% at the least |
| 2061037471150838144, G 12.8, a very red giant | 763.5 ± 1.7 days | 1.7 to 4.0 Suns | 2 to 3%, and none is allowed |

The first is the odd one. Gaia's own table weighs the two at 3.9 and 5.3 Suns. An ordinary star of 5.3 Suns would give nearly half of the light, and this companion gives under a fifth. But if the bright star is the stripped core
of a larger one, at about half a Sun, the companion is an ordinary star of about 2.5 Suns, which gives about the light seen. The round orbit fits that too. A spectrum would tell; nothing here needs a dark companion.
The other three are giants bright enough to drown an ordinary companion.

### The 1,694 eclipsing pairs not in VSX, marked (22 December 2026)

`tools/gaia_pairs_strange.py` (`north/strange_pairs.json`), its marks committed before the tables were joined to them (9b5144e). The pairs are `gaia_north.py pick`'s: single in Gaia's images, a good eclipse fit, eclipses of 0.1 mag or more. The 18,275 such pairs in VSX are the comparison.

| Mark | Not in VSX | In VSX |
|---|---|---|
| An orbit from Gaia whose period is not 1/3 to 3 times the eclipses' | 410 of 1,694 (24%) | 2,628 of 18,275 (14%) |
| A bent path, significance 5 or more | 185 (11%) | 1,418 (7.8%) |
| A heavy dark companion | 0 | 0 |
| Infrared beyond all but 1 in 500 of like colour | 2 (0.12%) | 22 (0.12%) |
| Light that does more than eclipse | 26 (1.5%) | 137 (0.75%) |
| Eclipses more than 50 days apart | 123 (7.3%) | 97 (0.53%) |

What it says, and does not:

- **Two marks or more: 34 stars.** 30 have both an orbit that disagrees (nearly all one-lined spectroscopic, SB1) and a bent path; that pairing is what a third star would give, but it is also how both of Gaia's fits go wrong for the same star, so it is a reason to look, not a third star found.
- **The orbits that disagree** are 210 from the motion of the light's centre ("Orbital"), 117 SB1, 51 from both, 22 poorly constrained, 6 SB2 and 4 others. Of the 264 made from the light's motion, 214 are more than three times the eclipses' period: an outer orbit if real. A star whose light varies can also make a false wobble in the light's centre, so these wait on a test of that before any is called a triple.
- **The heavy dark companion** mark found none in either group. Gaia gives a flux ratio for 245,332 of its 2,015,600 mass solutions, and the mark asked for one under 0.1, so it could only find those. It is left as fixed.
- **Infrared**: as common among the unlisted as the listed. The two are 2062383028561022848 (G 12.7, eclipses every 15.74 days, an SB1 orbit of 14.07 days, W1-W3 rare as 0.0011) and 2075577893959407744 (G 13.5, 2.19 days, 0.0010). *2062383028561022848 looked at, 22 December 2026:* Gaia's SB1 orbit is sound (14.0654 ± 0.0015 days, eccentricity 0.16, 45 km/s, significance 38, 41 passages), and TESS's 22 dips in 8 sectors all fall on it: the deeper (0.15 mag) at phase 0.000 to 0.003, the shallower (0.06) at 0.389 to 0.398, off half-way as the eccentric orbit puts them. So Gaia's eclipse period of 15.74 days is wrong, and its "orbit that disagrees" is that fault, not a third star. **Some of the 410 orbits that disagree will be the same fault**, an eclipse period Gaia fitted wrongly; until TESS has been asked of them, mark 1 is a reason to look and no more. *TESS asked, the same day* (`tools/gaia_pairs_periods.py`, `north/pairs_periods.json`; the test committed before any light was read, 77eafe2). Of the 175 whose orbit comes from velocities, TESS's dips keep the orbit's period and not the eclipses' for **68**: Gaia's eclipse period is wrong for them. For 5 the eclipses' period holds and the orbit's does not; 56 are not settled, 46 not testable. *Not harmonics* (22 December 2026, from `north/pairs_periods.json`): of the 68, Gaia's eclipse period is within 3% of a simple ratio to the orbit's for 5 (3:2 for 3, 1:3 and 2:3 for one each) and at none of 1:2 or 2:1; the other 63 are at no simple ratio. The 175 are those whose orbit Gaia fitted from velocities, among the unlisted pairs marked here, so the share says nothing of Gaia's eclipsing pairs at large. So mark 1, for orbits from velocities, mostly finds faults in Gaia's eclipse fits. The 5: two are the long outer orbits of likely triples (1997722575099306240, 990 days; 3127778464092036224, 1,251 days, its eclipse times bearing the orbit out). 388215191875108480's velocity period is 1.5 times its eclipses' (14.16 against 9.448), an alias of the velocity fit most likely. **1980070465679633920** (G 11.2, eclipses every 6.498 days, velocities every 1.596) and **3365334101665268736** (G 13.0, 3.986 days, velocities every 0.883) are at no simple ratio: either two pairs in one system (a quadruple of two pairs) or a faulty velocity orbit. *Looked for, the same day* (`tools/gaia_pairs_second.py`, `north/pairs_second.json`; the test committed before that light was looked at, 1b7ee52): **not seen** in either. Between eclipses, 1980070465679633920's strongest signal is at 0.8122 days (130 times the periodogram's median), twice which is 1.624 days, 1.8% from the velocity period, which Gaia gives to 0.00007 days, so it is not that orbit; 3365334101665268736's is at 0.3322 days (50 times). Neither is explained here. *Kostov and others' 97 TESS quadruples (J/ApJS/259/66), matched by Gaia source_id, 23 December 2026:* 19 are among the 58,846 Gaia eclipsing pairs held; Gaia's one eclipse period is one of the two pairs' (or twice one) for 16, and neither for 3 (3095184060360074368, 653620084592824960, 204904785092921216): Gaia's catalogue gives one pair of a quadruple and never the second. Two are among the 3,592 unlisted pairs of the published release: 204904785092921216 ('listed, other period' there; Gaia's 8.152 days matches neither of Kostov's 3.381 and 6.474) and 2228101077501418240 (Kostov's 2.998 and 57.33 days; Gaia has the first). The release's nine catalogues did not include this one; a version 1.1 adds it as a tenth (docs/publishing.md queue). None of the 529 short fades, the 16 triples, S12 to S14 or the once-measured fades is among the 97. Of Tzanidakis and others' 81 ZTF dippers (`inputs/tz2025_dippers.csv`), none is among the 529 short fades, and one, 2082534881979041280, is among the Gaia eclipsing pairs held. *Correction, 23 December 2026:* both are harmonics of their own orbits, the 8th (6.4980/0.81221 = 8.0004) and the 12th (3.98644/0.33220 = 12.0001); the search between eclipses (`gaia_pairs_second.py`) left out only the first six. So they are the pairs' own light, and the neighbours below are not needed for either. Looked at after: 1980070465679633920's is the eclipses' edges left in (its power falls from 128 to 28 times the median when the cut round each eclipse widens from 0.08 to 0.12 of a turn; the light is 3 mmag low just outside the 0.08 cut). 3365334101665268736's is not (50 to 81 times as the cut widens to 0.20), and in each of sectors 45, 71 and 72 it has one amplitude, 1.0 to 1.2 mmag, and one phase, 76 to 82° against the eclipses: light locked to the orbit outside eclipse, consistent with a tidally excited oscillation, which is known in eclipsing pairs, and not shown to be one. *Their neighbours, 23 December 2026* (VSX, Gaia DR3's variability classes, ZTF's and ATLAS's lists, within 2′): 3365334101665268736 has a Gaia DR3 δ Scuti, γ Doradus or SX Phoenicis variable 43″ off (3365334067305537536, G 14.26 to the star's 13.03), two TESS pixels away; a γ Doradus pulsation at 0.33 days would be consistent with its signal, so the neighbour is the likelier source, not shown. 1980070465679633920 has no listed variable near 0.81 days within 2′: the nearest are two Gaia DR3 rotators with no period, 78″ and 87″ off and 3 and 5 magnitudes fainter, and a BY Draconis star of 3.78 days, 98″ off and 5.5 fainter, none able to make a signal this strong in the star's light. Its signal stays unexplained; where in TESS's pixels it sits is the test that would decide. *Put to TESS's pixels, 23 December 2026* (`gaia_signal_pixels.py`, its rule fixed at 3cbb33e before these pixels were read; `signal_pixels.json`): **not told apart** for either by the rule, which asks that only the star fit in every sector read. 1980070465679633920's 0.8122-day signal sits 0.09 to 0.13 pixels from the star in all four sectors, and in sectors 77, 83 and 84 the star alone fits (errors 0.1 to 0.18 pixels, 0.4 to 0.6% of its light); sector 76's image was too weak to tell any of the stars near apart. So it is consistent with the star's own, short of the rule. 3365334101665268736's 0.3322-day signal is not placed: errors of 0.4 to 4 pixels, the star fitting in three sectors and not in the fourth, and the variable neighbour (3365334067305537536) not singled out in any. A fault in the tool as run: TESScut's list held a sector numbered 1751, not one of TESS's, and it was taken among the last four; the result is given as it came out. *Run again corrected, and the method checked, 23 December 2026* (c20ff55: TESS's own sectors, the eclipses left out by their times at 0.12 of a turn, the error from the whole covariance; the first run kept in `signal_pixels_first.json`): **not told apart** for either again, and the 0.812-day signal is gone from the pixels once the eclipses' edges are out (its share 0.0000 to 0.0001), as the harmonic says. A sine of 0.005 of a star's light planted in the real pixels at 0.73 of the period (`inject`, `signal_pixels_inject.json`), on the star and on its brightest neighbour within 2 pixels, in every sector read: found on the right star alone in 1 of 16 tries. So at this strength the method cannot place a signal, and the first run's "consistent with the star's own" is withdrawn: neither signal's place in the pixels is known. Gaia's velocity orbits for both are doubtful: 3365334101665268736's has an eccentricity of 0.59 at 0.88 days, from 14 passages (bootstrap 0.71), where tides make so close an orbit round, and 1980070465679633920's a significance of 7, just over the cut. So neither is shown to be two pairs. *1866912508511597056's third star, looked for the same day* (`tools/gaia_third_eclipse.py`, `north/third_eclipse.json`; the test committed before the light was looked at, d0056a4): of 53 dips in TESS's 4 sectors, every one falls on the inner pair's eclipses (3.2932 days, the second at phase 0.495), so no eclipse by the third star is **seen**. TESS watched 97 days of the 858-day outer orbit, about a ninth, so one is not ruled out. Of the 34 with two marks, 14 have the orbit that disagrees because Gaia's eclipse period is wrong, 11 are not settled, 6 not testable, and 3 have orbits of the light's centre, which the test did not ask; so the double mark mostly comes from the same fault, and the bent paths beside it stand alone. *The 56 not settled, timed in TESS's light* (`tools/gaia_pairs_timed.py`, `north/pairs_timed.json`; the test committed before it ran, 95dc035): the eclipse fit times them at the orbit's period, or twice it, and not at the eclipses' for **19 more**, so Gaia's eclipse period is wrong for 87 of the 175 in all; 36 time at neither, 1 at both, none at the eclipses' alone. So the 5 of before stay the only ones whose eclipses keep Gaia's eclipse period against its velocity orbit. *The 19, checked for ratios as the 68 were* (23 December 2026, from `north/pairs_periods.json` and `north/pairs_timed.json`; the same rule, Gaia's eclipse period within 3% of p:q of the orbit's with p and q up to 3, which run again on the 68 gives the same 5): 3 of the 19 are near one. 2284917275712565760 (eclipses 17.884 days, orbit 26.306) and 4310537755039639296 (5.6665 against 8.4995) are at 2:3, both timed by TESS at the orbit's period, so Gaia's eclipse period is two thirds of theirs; 3987433932366544256 (2.8928 against 5.9366) is 2.5% from 1:2, timed at the orbit's period and twice it, so Gaia's is about half, as two like eclipses a turn would make. The other 16 are at no simple ratio. So of the 87 whose eclipse period Gaia has wrong, 8 are near a simple ratio and 79 at none. *The 87 as a table, and in other catalogues* (`tools/gaia_period_release.py`, `north/period_release.csv`, made from the records, which give the 68, the 19 and the 8 again; the catalogues read on 23 December 2026 by a rule committed before any was read, ce646e4): asked of nine variable-star catalogues within 3″ through VizieR's Harvard mirror (VSX, GCVS, ASAS-SN's, ZTF's of Chen and others 2020, TESS's eclipsing pairs of Prša and others 2022, ATLAS's of Heinze and others 2018, WISE's of Chen and others 2018, ASAS-3 and Catalina's), 64 are in none. 3 are in ASAS-SN's catalogue with TESS's period already (406134925009140864 at 3.4089 days, 1731075023781510912 at 6.1132, 1782701080434952704 at 2.5449), so for them only Gaia's fit is put right. 20 more are in ATLAS's list alone, whose periods agree with neither TESS's nor, but for one at half (4239611700214875904), Gaia's. So for 84 of the 87 no catalogue read held the period TESS keeps. SIMBAD did not answer, and other catalogues may list some. *Hidden neighbours* (S9, `tools/gaia_pairs_environment.py`, `north/pairs_environment.json`; the test committed before it ran, 64f09e8): Gaia's search of its images for sources beside a star covers almost none of these: 2 of the 666 unlisted pairs with a mark (strange_pairs.json keeps no others) and 43 of 2,000 pairs in VSX drawn at random, and nearly every one it searched has a neighbour within 2 arcseconds (2 of 2; 42 of 43), so Gaia searched where it already suspected one. The verdict, alike (p 1.0), says nothing. The two: 2020602136458608384 (G 15.2 at 1.69") and 4413983592847260672 (G 16.7 at 1.26"), whose eclipses may be the neighbour's. Gaia's environment search is no way to look for faint things beside these stars; its counts of blended passes (AllSourceAstrometry), given for every star, are the next try. *Tried, the same day* (`gaia_pairs_environment.py blended`, `north/pairs_blended.json`; fixed before they were read, 550cfa2): Gaia's counts came back for all 666 marked unlisted pairs and all 2,000 of the control. *(Corrected the same day: this said only 666 of the 1,694 had counts and the rest were missing; strange_pairs.json keeps only the 666 with a mark, so none was missing. Asked again with retries, 807896f, the same.)* Of the 666, **none has a pass judged blended** (mean share 0, against 0.26% for pairs in VSX: fewer in the unlisted, p 0.002), and passes with more than one peak are alike (0.06% against 0.74%, p 0.16). So, as far as Gaia's own counts go, the marked unlisted pairs are no more crowded than the listed, and their eclipses are not more often a neighbour's. The 1,028 unmarked were not asked. *Asked, 23 December 2026* (`gaia_pairs_environment.py blended all`, `north/pairs_blended_all.json`; the rule unchanged, fixed before the unmarked were read, 8a78897): every one of the 1,694 has counts. Over all of them, passes judged blended are **fewer in the unlisted** (mean share 0.07% against 0.26%, p 0.006), passes with more than one peak alike (0.47% against 0.74%, p 0.17); the 1,028 unmarked alone are alike on both (0.11%, p 0.12; 0.73%, p 0.72). None of the 1,694 has half its passes or more blended; 6 have half or more with more than one peak. The south, asked the same way for the first time (`south/pairs_blended_all.json`, 2,000 of its VSX pairs the control): all 1,898 have counts; blended passes **fewer in the unlisted** again (0.06% against 0.34%, p 0.006), more than one peak alike (0.37% against 0.70%, p 0.22), the 1,193 unmarked alike on both (p 0.11 and 0.63); none half blended, 5 with half or more of more than one peak. So in both skies Gaia's own counts give no sign that the unlisted pairs' eclipses are more often a neighbour's; if anything less. Its infrared at 12 micrometres stays unexplained (Gaia gives it 7,950 K).
- **Light that does more**: all 26 are among the stars studied in the hunt for fades (`gaia_north.py study`), so nothing new.
- **False wobbles, tested as fixed beforehand** (7f0300c). Among all 2,331 pairs whose light-centre orbit is over three times the eclipses' period, the orbit's size in au falls a little with the eclipses' depth (Spearman rho -0.07, p 0.0005); it does not rise, so by the rule the wobbles are not taken as made by the light. The share of pairs with such an orbit falls with depth too (15%, 12%, 9% for depths 0.1 to 0.2, 0.2 to 0.4 and deeper).
- **But an orbit is common.** DR4 gives a sound light-centre orbit (significance 5 or more, fit under 3) to 1,539,710 of the 7,493,153 northern stars to G 14, 21%. Of the eclipsing pairs, 7.8% have a sound one longer than three times the eclipses' period: 154 of the unlisted (9.1%) and 7.7% of the listed. So these are most likely ordinary triple stars, a pair with a third star round it (`north/outer_orbits.json`). Each says how early and late its eclipses must come as the pair goes round the third, which TESS's eclipse times can test.

- **The outer orbits tested by TESS's eclipse times** (`tools/gaia_triples.py`, `north/triples.json`; the test committed before any light was read, 6ba7488). Of the 154, TESS's quick-look light was found for 150; 132 are not testable (fewer than three sectors timed, or too coarse). Of the 22 left: 15 borne out, 3 contradicted, 4 neither. Two cautions weaken most of them. Eleven of the 15 have exactly three sector times, which the line and the delay's size fit exactly, so they show the size and not the shape. And a third star much brighter than its share of the mass moves the light centre further than the pair goes, so A_min is then no lower bound.
  - *Borne out with times to spare and a fit that holds:* 1824600827223581184 (G 13.9, eclipses every 3.64 days, outer orbit 1,220 days; 827 ± 96 s against at least 466; chi-square 1.4 from 4) and 1105154016509495680 (G 13.9, 8.27 days, 1,301 days; 462 ± 24 s against 290; 3.4 from 5). Third stars, as Gaia found them.
  - *Contradicted, with a fit that holds:* **1866912508511597056** (G 10.8, 278 pc; eclipses every 1.6466 days; Gaia's outer orbit 858 days, eccentricity 0.19, seen 87.5 degrees from face-on, significance 179). Its eclipses move 85 ± 31 s against at least 218 (chi-square 10.0 from 4 sectors: 15, 55, 56 and 82). Either the third star is bright, and the light centre's swing overstates the pair's, or Gaia's orbit is not the pair's. Its outer orbit is nearly edge-on, so the third star may itself eclipse or be eclipsed every 858 days. Its eclipses in 2027 fall at most 2.5 minutes apart under the two readings (5.8 with the swing's sign reversed), so timing from the ground decides it only if sharp to the minute. Its four TESS sectors (about 100 days of the 858) hold no dip but the pair's own: what is left after its folded light is taken out recurs every 3.29 days, so its two eclipses differ a little in depth and its period is likely 3.2932 days, twice Gaia's; both kinds move alike with the light's travel time, so the test stands.
  - *Contradicted, weakly:* 2215761980055098112 (its 11 times fit badly, chi-square 1,518, so the times are rougher than their errors) and 2216148187819113088 (an outer orbit of 2,622 days, longer than Gaia's own years of measurements).
  - *Correction, 23 December 2026: the test was run with the wrong epoch.* `gaia_triples.py` counted Gaia DR4's time of periastron from 2016.0 (MJD 57389); DR4 counts it from J2017.5 (MJD 57936.375), as `gaia_orbit.py` and every other tool here do. So the delay's phase in the fit was off by 547 days, and the verdicts above were reached on a wrongly shaped curve. Fixed (8e2991d) and run again unchanged otherwise (`north/triples.json`; the first run kept as `north/triples_epoch2016.json`). With the right epoch most fits are better (546116606496433408's chi-square falls from 18,496 to 574, 3454887227803331200's from 1,021 to 18, 552417289159668992's from 185 to 40), which bears the fix out. Of 23 now testable: **18 borne out, 4 contradicted, 1 neither** (was 15, 3 and 4 of 22). Twelve of the 18 have exactly three sector times.
    - *Gaia DR4 rows read 23 December 2026, after the work above; looked at, not tested:* **Gaia DR4 has its own triple solution for 1866912508511597056** (nss_multiple_orbits, SB2SB1, significance 28.0): an inner pair seen in both stars' lines, 3.293367 ± 0.000107 days, eccentricity 0.07, semi-amplitudes 81.9 ± 2.9 and 85.8 ± 3.4 km/s (two stars of nearly equal mass), so TESS's 3.2932 days, twice Gaia's eclipse period, is borne out by Gaia's velocities; and the pair going round a third every 854.3 ± 6.5 days (eccentricity 0.13, 11.6 ± 2.4 km/s), beside the 858-day orbit of the light centre. That semi-amplitude makes the pair go 0.90 au round, so its eclipses should come early and late by 450 ± 93 s; TESS's times give 133 ± 42 s, about three combined errors less. Gaia's velocities and TESS's eclipse times are in tension; the TESS fit is rough (chi-square 7.6 from 4 sectors) and the velocities' error large, and nothing here was fixed beforehand. Of all the likely triples, north and south, 4 have such a solution in Gaia DR4: this one; 1983051825806467840 (SB1SB1, 6.595 and 123.1 days) and 2228101077501418240 (2.998 and 57.5 days) in the north; 6735931629927120128 (SB1TrendSB1, 5.817 days) in the south; the last three not testable by TESS's times.
    - **1866912508511597056 is now borne out, not contradicted:** its eclipses move 133 ± 42 s against at least 218 (chi-square 7.6 from 4), within three errors of the least the orbit demands. What is said above of it as a contradicted orbit (the bright third star, or an orbit not the pair's) no longer follows from this test; the eclipses' 2027 times "at most 2.5 minutes apart" were worked from the same delay and are withdrawn. Its search for a third-star eclipse in TESS (below) used the wrong epoch only for the outer phase of candidates, and found none, so it stands.
    - *Whether the third star can eclipse at all, worked out 23 December 2026* (`tools/gaia_third_reach.py`, `north/third_reach.json`; arithmetic on DR4's rows, not a test): DR4's velocities make the inner pair 0.82 and 0.78 Suns (edge-on, as it eclipses), 10.9 Suns' radii apart, and the third star 0.96 Suns; the outer orbit is then 519 Suns' radii across (2.4 au), 421 at its nearest. At the light centre's inclination, 87.49 ± 0.26°, the third star passes 18.5 to 27.1 Suns' radii from the pair's centre at conjunction, while the pair reaches at most 11.4 (half its separation, and 3 Suns' radii for each star, more than such stars have). An eclipse needs 88.44° or more, 3.7 errors from DR4's. So no eclipse by or of the third star is expected, unless DR4's inclination is wrong by that much; the search of TESS for one (none seen) and its next sectors are not owed.
    - *Borne out with a fit that holds* (chi-square no more than the sectors less 3): 1824600827223581184 alone now (478 ± 47 s against at least 466; chi-square 0.1 from 4). 1105154016509495680 is borne out still (379 ± 21 s against 290) with chi-square 3.9 from 5.
    - *Contradicted:* 2216148187819113088 still (151 ± 54 s against at least 456; chi-square 8.2 from 8, so its fit holds; but its outer orbit of 2,622 days is longer than Gaia's own years of measurements), and three with exactly three sector times, which show the size and not the shape: 42605770635686656 (62 ± 46 s against 207), 237317597606896256 (188 ± 8 s against 223) and 3325846344146741888 (102 ± 14 s against 159). 2215761980055098112 is now not testable (its error 119 s, over a third of 312).

- **Long periods** are fourteen times commoner among the unlisted. That is what lists that grew from surveys of short-period stars would leave, so by itself it says nothing about the stars.

## The southern sky, the same way

The search of the northern sky (`tools/gaia_north.py`), run unchanged on the sky south of −5° with `SSY_SKY=south` (S9, 22 December 2026; kept in
`south/`), beside the north's own counts (`north/picked.json`, `south/picked.json`):

| | North | South |
|---|---|---|
| With a light curve in Gaia, G 10.5 to 14 | 2,533,401 | 3,470,643 |
| Measured often enough | 2,368,401 | 3,295,591 |
| Eclipsing, to Gaia | 37,764 | 44,804 |
| With a good fit and eclipses of 0.1 mag or more | 19,969 | 23,453 |
| Of those, not in VSX | 1,718 (8.6%) | 1,898 (8.1%) |
| Odd light (the rarest 1 in 10,000 of like stars, each of four kinds) | 816 | 819 |
| Odd light, not eclipsing to Gaia, not in VSX | 220 | 174 |

Every Gaia measurement of the 71 southern stars of odd light that fade or change slowly (`gaia_north.py study`, `south/studied.json`): 44 have an event, as 57 of the north's 86 do. Most are one visit down and back. Those held over more than one visit:

| Gaia DR4 | G | Way | Mag | Visits | MJD | Normal again |
|---|---|---|---|---|---|---|
| 3049453585056688896 | 13.75 | brightening | 0.14 | 9 | 58526 to 58815 | none in Gaia |
| 4146153658536872320 | 13.41 | dimming | 0.70 | 2 | 58069 to 58157 | 58158 |
| 4167210543143519744 | 13.42 | dimming | 0.65 | 2 | 58577 to 58711 | 58738 |
| 5312208829545280256 | 13.03 | brightening | 0.19 | 16 | 58361 to 58856 | none in Gaia |
| 5334458306358315520 | 13.86 | brightening | 0.25 | 21 | 58215 to 58855 | none in Gaia |
| 5884212196116008448 | 13.22 | dimming | 0.19 | 10 | 58333 to 58772 | none in Gaia |
| 6108480750996101248 | 13.05 | dimming | 0.69 | 2 | 58330 to 58367 | 58367 |
| 6109325588241559296 | 13.99 | dimming | 0.17 | 5 | 58653 to 58856 | none in Gaia |
| 6831512038272661632 | 13.97 | dimming | 0.46 | 2 | 57330 to 57363 | 57363 |

The two slow fades of under 0.2 mag that Gaia never saw end, and the deep dips held over two visits weeks apart, are the south's first to put to the ground surveys and TESS, as the north's were; nothing is said of them yet. *Put to ASAS-SN* (`tools/gaia_south_ground.py`, `south/ground.json`; the test committed before any ground measurement was read, 65d9c03): 3049453585056688896 seen (66 of 104 nights in Gaia's window past half its depth; 240 in all of ASAS-SN's), 4146153658536872320 too few (0 of 0 nights in Gaia's window past half its depth; 18 in all of ASAS-SN's), 4167210543143519744 seen (2 of 82 nights in Gaia's window past half its depth; 17 in all of ASAS-SN's), 5312208829545280256 not seen (1 of 233 nights in Gaia's window past half its depth; 3 in all of ASAS-SN's), 5334458306358315520 seen (80 of 213 nights in Gaia's window past half its depth; 243 in all of ASAS-SN's), 5884212196116008448 seen (20 of 179 nights in Gaia's window past half its depth; 109 in all of ASAS-SN's), 6108480750996101248 not seen (0 of 27 nights in Gaia's window past half its depth; 73 in all of ASAS-SN's), 6109325588241559296 seen (49 of 61 nights in Gaia's window past half its depth; 175 in all of ASAS-SN's), 6831512038272661632 seen (2 of 7 nights in Gaia's window past half its depth; 49 in all of ASAS-SN's). So ASAS-SN bears out six of the nine, the slow changes among them; 6108480750996101248 and 4146153658536872320, deep dips not seen or too little watched in Gaia's window, are faint on 73 and 18 other nights, which a period search takes next. *6108480750996101248's period* (`gaia_rare.py period`, 22 December 2026; it reads Gaia's curves only from the north's file, so here from ASAS-SN alone): 119 fades of 0.15 to 0.76 mag from 2014 to 2026, and no period without contradictions under its rule (best 7.43 days, 189 against; 3.71, 297). *Looked at after, not a test:* folded, all 119 fall within a fifth of a turn of one another at 3.7122 days (coherence 0.956): most likely an eclipsing pair whose eclipses are longer than the rule allows, which Gaia did not class as eclipsing and VSX does not list. TESS's light is the test. *TESS, by a test fixed before its light was read* (`gaia_south_ground.py tess`, `south/tess_check.json`, da21d72): 31 dips in sectors 11, 38, 64, 101 and 102, and the eclipse fit at 3.7122 days fails: **not at that period**, as fixed. *Looked at after:* TESS's dips keep 3.7122 days as one phase (coherence 0.972) but come at gaps of 3.98 and 3.44 days by turns, which sum to 7.42: the pair's orbit is twice it, about 7.4244 days, eccentric, its two eclipses (0.6 to 0.7 mag) not half a turn apart, which a fit of one kind of eclipse at 3.71 days cannot take. So 6108480750996101248 is an eccentric eclipsing pair of about 7.42 days that Gaia did not class as eclipsing and VSX does not list, not a dipper. 4146153658536872320's (`gaia_rare.py period`, ZTF left out when it did not answer, 6b0cf8e): 41 fades of 0.15 to 0.75 mag in ASAS-SN, best 8.79 days with 34 against, every eclipse due then fitted: 35 observed, 2 contradicted, 6 fades left unexplained. *Looked at after:* TESS's 13 dips in sectors 80, 91 and 92 all keep 4.3954 days (coherence 1.0), half of it. So both of the south's deep dippers held over visits are eclipsing pairs neither Gaia's classes nor VSX has.

**6109325588241559296: an F star that has swung a quarter of a magnitude over six years.** Of the slow changes ASAS-SN bore out, two are Be stars by Gaia's own class (BE|GCAS: 5334458306358315520 and 3049453585056688896, 13,000 to 14,000 K), whose slow brightenings are their kind's. The third is not. 6109325588241559296 (G 13.99, BP−RP 0.75, 6,300 K and log g 4.0 by Gaia DR4, an F star by DR3's hot-star module; parallax 0.780 ± 0.014 mas, about 1.3 kpc; Gaia's class "solar-like"; not in VSX) was faint by 0.19 mag in Gaia from 2019 on, and in ASAS-SN's six g cameras, each on its own usual, it was 0.11 to 0.15 mag faint in 2020, back by 2024, and is 0.09 to 0.12 mag bright in 2026; the older V cameras (2014 to 2018) have it steady to 0.02. *Against its neighbours, by a test fixed before they were read* (`tools/gaia_f_star_control.py`, `south/f_star_control.json`, c223074): its 2020 median less its 2026 one is 0.233 mag; the 8 stars of like brightness and colour within 10 arcminutes move −0.028 to +0.002. Verdict: **its own**. An F star of the main sequence changing by a quarter of a magnitude over years, slowly and both ways, is what makes Tabby's star (KIC 8462852, also an F star) odd; this is consistent with that kind of behaviour and is not explained here. *Looked at after, not a test (22 December 2026):* AllWISE has W1−W2 0.04 and W3 not measured (SNR 1.2), so no warm dust to see. NEOWISE's 22 visits (2014 to 2024, 298 good exposures within 3") have W1 at 12.63 in 2014, slipping to 12.70 to 12.73 by 2019 and staying there through 2024, while its optical light came back by 2024: the infrared does not follow the optical, and a drift of 0.07 in NEOWISE's W1 has not been checked against its neighbours. Gaia DR4 has nothing within 13" and nothing brighter than G 17.7 within 30" (that star 27" off and 3.7 mag fainter), so a neighbour in ASAS-SN's pixels would have to change its own light sevenfold, both ways, over years. *NEOWISE's drift, by a test fixed before the neighbours were read* (`tools/gaia_f_star_infrared.py`, `south/f_star_infrared.json`, aafda91; its first run took in the star itself as a control, fixed in 2746862 with the rule unchanged): the star's W1 is 0.060 fainter in 2019 to 2024 than in 2014; 10 AllWISE sources of like W1 within 15 arcminutes are 0.003 to 0.095 fainter (median 0.028), 3 of them by over half the star's. Verdict: **not settled**. NEOWISE's W1 drifts faint by a few hundredths across that field, so most of the star's 0.06 may be the instrument's and at most about 0.03 its own. Still not checked: the lists SIMBAD would give (down). *Its colour in Gaia (looked at, not a test; DR4's epoch photometry, 85 visits, by year against its median):* steady to 0.03 in G, BP and RP from 2015 to 2018; in 2019 (11 visits) G +0.124, BP +0.138, RP +0.098, and in 2020 (2) G +0.162, BP +0.187, RP +0.136. So it fades more in blue, BP−RP 0.75 to 0.81, about 0.36 of colour for each magnitude of G: BP fades about 1.4 times as much as RP, between dust like the interstellar kind (about 1.7) and grey (1). Cooler spots over more of its face would redden it too; the colour alone does not choose.

*Correction, 23 December 2026: Gaia DR4 has an orbit for it.* What is said of it above, and its published note 1.0, took Gaia DR4's missing RUWE as no word on a companion. DR4 gives no RUWE because it fits the star's motion as an orbit of its light centre (nss_two_body_orbit, Orbital): 1,555 ± 37 days, eccentricity 0.35, 147° inclination (33° from face-on), 0.483 mas, significance 22.0, goodness of fit 0.95; nss_masses puts the companion at 0.24 Suns at least. So it most likely has a companion on an orbit of about four years. Gaia's own light was already swinging within its measurements (2019 and 2020), and a star varying beside an unresolved neighbour can move its light centre, so the orbit is not tested here; nor is the swing set against its phase. Nor does the swing repeat with the orbit, looked at after it was found: one period after 2020's faintness (+0.114 to +0.147 in ASAS-SN's g cameras), in 2024, the cameras are at −0.010 to +0.004, and one period before, in 2016, the V cameras at +0.021 to +0.023. Note 1.1 is drafted with this (publishing.md).

*A spin or spots in TESS? Tested 23 December 2026* (`tools/gaia_f_star_tess.py`, `south/f_star_tess.json`; the test committed before the light was read, b4468bb). QLP has no light curve of it, so its light was made from TESS's full images (3 by 3 pixels less the sky, a straight line in time taken out each sector) in sectors 11, 38, 65 and 102, with its 8 control neighbours alike. Verdict: **none shown**. Its strongest period from 0.2 to 13 days is 0.362 days, a semi-amplitude of 0.0027 mag against a scatter of 0.010, formally significant, but smaller than the strongest of every neighbour; the neighbours' strongest are all at 12.7 to 13.0 days, near TESS's orbit of 13.7 days, so most likely the instrument's, and the test, as fixed, was weighed against them. *Looked at after, not a test:* the 0.362-day signal is the star's own best and not a neighbour's best, but at 2.7 thousandths of a magnitude in pixels holding much sky it is not taken as found; a pulsation of a star of 6,300 K, or a blend, are both possible. TESS leaves spots or a spin of days, and the swing's cause, open. *Its fade's colour in SkyMapper, tested 23 December 2026* (`tools/gaia_f_star_skymapper.py`, `south/f_star_skymapper.json`; the test committed before any magnitude was read, 9bfb29e). SkyMapper DR4 imaged it in six bands from 2014 to 2021; each image's magnitude was taken against the 8 control neighbours in the same image, 2019 to 2021 against 2014 to 2018. It is fainter in every band: u 0.19, v 0.18, g 0.16, r 0.09, i 0.05, z 0.10 mag, with errors from the neighbours of 0.07, 0.03, 0.09, 0.06, 0.07 and 0.09, from 3 or 4 images in the fade. Only v is over 3 errors; g and i are not, so the colour test, g's change over i's against dust (1.88), grey (1.00) and cool spots of 5,000 K (1.26), is **not testable**. *Looked at after:* the blue bands lose more than the red, as Gaia's BP and RP had it, but SkyMapper's few images do not tell dust from spots. A spectrum in the fade, or many images in several bands through the next one, would.

*The two deep single events ASAS-SN bore out* (`gaia_rare.py period`, ZTF left out when it did not answer; looked at after, not tests): 4167210543143519744's 26 fades of 0.16 to 0.61 mag find no period within the rule (best 12.32 days, 96 against), but fold at 6.1596 days (coherence 0.94), and TESS has no light of it: most likely an eclipsing pair, untested. 6831512038272661632's 10 fades of 0.38 to 0.48 mag find none either (best 8.01 days, 135 against) and fold at 9.0624 days (0.84), but TESS's sector 92 shows no dip in its 27 days, which sits ill with eclipses every 9.06 days: not explained, and with only 10 fades in twelve years the fold is weak.

**The south's 1,898 unlisted pairs, marked as the north's were** (`tools/gaia_pairs_strange.py` with `SSY_SKY=south`, unchanged; `south/strange_pairs.json`, 23 December 2026). The 21,555 southern pairs in VSX are the comparison:

| Mark | North: not in VSX | North: in VSX | South: not in VSX | South: in VSX |
|---|---|---|---|---|
| An orbit from Gaia whose period is not 1/3 to 3 times the eclipses' | 410 of 1,694 (24%) | 2,628 of 18,275 (14%) | 424 of 1,898 (22%) | 2,947 of 21,555 (14%) |
| A bent path, significance 5 or more | 185 (11%) | 1,418 (7.8%) | 197 (10%) | 1,659 (7.7%) |
| A heavy dark companion | 0 | 0 | 0 | 1 |
| Infrared beyond all but 1 in 500 of like colour | 2 (0.12%) | 22 (0.12%) | 2 (0.11%) | 21 (0.10%) |
| Light that does more than eclipse | 26 (1.5%) | 137 (0.75%) | 25 (1.3%) | 97 (0.45%) |
| Eclipses more than 50 days apart | 123 (7.3%) | 97 (0.53%) | 143 (7.5%) | 175 (0.81%) |
| Two marks or more | 34 | | 33 | |

The south, a sky not chosen for the search, gives the north's picture again, share for share: orbits that disagree and bent paths a little commoner among the unlisted, infrared no commoner, long periods far commoner, as lists grown from short-period surveys would leave. Of the south's 33 with two marks, 25 have an orbit that disagrees and a bent path (the north's 30), 7 an orbit that disagrees and light that does more, 1 a bent path and light that does more. The orbits that disagree are 218 from the light's centre ("Orbital"), 117 SB1, 47 from both, 29 poorly constrained, 6 SB2 and 7 others, near the north's mix. 24 of the 25 whose light does more are among the stars studied for fades (`south/studied.json`), so nothing new there. The two with rare infrared are 5854509885880148096 (G 13.56, eclipses every 11.23 days, W1−W3 rare as 0.0007) and 5959127558309056128 (G 13.76, 17.06 days, 0.0007), neither with an orbit from Gaia; looked at below. The one heavy dark companion is in VSX. So the marks find nothing the south has that the north lacks.

*Every unlisted pair of both skies read in nine catalogues, 23 December 2026* (`tools/gaia_unlisted_catalogues.py`, `north/` and `south/unlisted_catalogues.json`; the rule committed before any answer was read, 282e957: `gaia_period_release.py`'s, with Gaia's eclipse period, each star asked of VSX, GCVS, ASAS-SN, ZTF (Chen and others 2020), TESS's eclipsing binaries (Prša and others 2022), ATLAS (Heinze and others 2018), WISE (Chen and others 2018), ASAS-3 and CRTS within 3 arcseconds, a period agreeing within 1% at a half, once or twice Gaia's). Of the north's 1,694 (the count as the selection gives it; 1,718 above was the search's table), **152 are listed with Gaia's period, 458 listed with another and 1,084 found in none**; of the south's 1,898, **116, 201 and 1,581**. The listings are ASAS-SN's and ATLAS's nearly alone (north: ASAS-SN 130, 93 with Gaia's period; ATLAS 571, 99; TESS's list 6, 2; south: 101 and 74, 269 and 76, 10 and 2); ATLAS's period agrees for few, and 418 of the north's and 167 of the south's "other period" are ATLAS's alone. ZTF, WISE, CRTS, GCVS and ASAS-3 list none: each query was checked at a star of that catalogue's own and found it, so these are absences, as stars of G 10.5 to 14 are mostly too bright for ZTF and CRTS, and those bright enough for GCVS and ASAS-3 mostly in VSX already. So **2,665 of the 3,592 have no catalogue entry** of these nine, and 3,324 none with Gaia's period. Not in these lists is not new: the lists searched are named, and SIMBAD did not answer.

*Gaia's eclipse period for every unlisted pair, put to TESS* (`tools/gaia_unlisted_tess.py`, `north/` and `south/unlisted_tess.json`; the test committed before any of this light was read, 1c00536: `gaia_pairs_periods.py`'s dips, a period kept when every dip falls within 0.02 of two phases, borne out when Gaia's period P or 2P keeps them and none of 0.97P, 1.03P, 1.94P or 2.06P does). Of the north's 1,694, **477 borne out, 855 not borne out, 6 not settled**, 355 not testable (fewer than 4 dips, or no light) and 1 not read; of the south's 1,898, **540, 947 and 2**, 408 and 1. So of the 2,827 testable, Gaia's period is borne out for 1,017 and not for 1,802. "Not borne out" is strict: one stray dip, or a period off by a small part of a per cent over TESS's years, fails it, so it says TESS does not keep Gaia's period exactly, not that the period is wrong. *Near misses or wrong? Looked at after, not a test* (`tools/gaia_unlisted_tess_near.py`, `north/` and `south/unlisted_tess_near.json`, the same day). For each of the 1,802 the dips were read again and asked two things, beside the same at the four controls. A period within 0.3% of P or 2P keeps every dip for 97 of the north's 855 and 109 of the south's 947, but for 24 and 23 of these a period within 0.3% of a control keeps them too, so about 160 are near misses, Gaia's period close but not exact. At P or 2P, 90% of the dips or more fall on two phases for 145 and 148 (at a control, 9 and 5). The median star has 43% of its dips on two phases of Gaia's period against 32% at the controls'. So for most of the 1,802 TESS's dips do not follow Gaia's period even loosely: either Gaia's eclipse period is wrong, or the dips TESS sees in its 21″ pixels are not all this star's. *TESS's own period, searched blind* (`tools/gaia_unlisted_tess_own.py`, `north/` and `south/unlisted_tess_own.json`; fixed before it ran, 5d7f9e6): for the 1,471 with 8 dips or more, the longest period from 0.2 to 50 days that keeps every dip, against the same search on the dips scrambled once within their runs. **The test fails as fixed:** the scrambled dips found a period for 61% and 64% (8 to 11 dips, north and south), 38% and 39% (12 to 19) and 10% and 12% (20 or more), every group over the 5% allowed, so no star's period is taken as TESS's. A period keeping every dip within 0.02 of two phases is too easy to find by chance among so many trials when the dips are few. *Looked at after:* the false rate falls with the dips, 71 of 276 scrambles at 20 to 29 dips, 20 of 311 at 30 to 49, 5 of 176 at 50 to 99, 2 of 105 at 100 or more, while the stars' own dips found a period for 193, 201, 91 and 29; so for stars with many dips most found periods are likely real. Bins drawn from these numbers would be fitted to them, so none is taken from this run. *A second test, fixed after the first failed* (`gaia_unlisted_tess_own.py scrambles`, `north/` and `south/unlisted_tess_own_scrambles.json`; fixed at c8162d5, after the false rate by dips above had been seen, so not blind to this data, and before any of its scrambles ran): each of the 985 stars the first run found a period for had its dips scrambled 19 more times, and its period is taken as TESS's only if no scramble found one (p 0.05). **Taken for 280 of the north's 453 and 324 of the south's 532**, 604 in all, of which at most 49.3 (5% of those searched) are expected false; 199 of the 604 are at a simple ratio to Gaia's period (1:1, 1:2, 2:1, 2:3, 3:1 or 1:3), the rest not. By dips: 26 and 21 at 8 to 11, 63 and 66 at 12 to 19, 191 and 237 at 20 or more. 19 south stars MAST did not answer on the first run were read again the same day, each giving the first run's dips. A period taken is the dips' own in TESS's 21″ pixels: it may be a neighbour's, or a multiple of the star's. *Checked before release, 23 December 2026:* MAST lists no TESS sector twice for any unlisted pair (`gaia_tess_duplicates.py`, `north/` and `south/tess_duplicates.json`: 0 of 1,693 and 0 of 1,897 answered, 1 not answered in each), so no dip was counted twice; `gaia_triples.light` now keeps one product a sector all the same. Reading the dips-period test's records apart (`gaia_pairs_periods.py` now keeps each period's answer, the dip times and sectors; run again, no verdict or dip count changed): of the 145 whose dips keep the orbit's period, 103 are kept by P alone, 41 by P and 2P, and one, 2695544118037203328, by 2P alone; of the 29 timed, 15 by P alone and 14 by both. How specific the dips are, looked at after (the share of periods from 0.5 to 2.5 P, P and 2P aside, that keep them too): 0 for most, over 5% for 6, of which 2695544118037203328 (orbit 627 days, 9 dips in two sectors) is 30%: its period is barely singled out. Every catalogue reply held says all nine catalogues were examined without error; 12 stars are listed with no period, now apart from those listed with another. These are in the two data releases (publishing.md).

*The south's two with rare infrared, tested 23 December 2026* (`tools/gaia_south_infrared.py`, `south/infrared_two.json`; the test committed before either star's rows were read, 716885a). Both lie low in the Milky Way, where W3's 6.5-arcsecond beam takes in glowing dust. The test asks whether W3's fit is point-like (AllWISE's chi-square under 2) and, where Spitzer's GLIMPSE covers the star, whether its [3.6] − [8.0] at 2 arcseconds shows the excess. Both come out **"point-like, Spitzer silent"**: W3 point-like, Spitzer not deciding. 5854509885880148096 (b −0.5): W1 12.00, W2 12.15, W3 8.67 ± 0.20 (signal to noise 5.4, quality B), W4 6.18, chi-square 0.56; GLIMPSE matches it at 0.3 arcseconds with [3.6] 12.10, [4.5] 12.10, [5.8] 11.93 and no [8.0], so the test does not decide. 5959127558309056128 (b −4.4, outside GLIMPSE): W1 12.42, W2 12.54, W3 10.38 ± 0.10 (signal to noise 11.2), W4 7.97, chi-square 1.18. In both, W1 − W2 is about 0 and the excess begins past 5 microns and grows to 22: no hot dust, but cool dust or nebular light. *Looked at after the test, not part of it:* Gaia DR4 has sources within W3's beam of both, G 17.4 to 19.6 at 6.4 to 7.8 arcseconds from the first, and G 19.4 to 20.6 at 2.9 to 4.4 arcseconds from the second; a faint, very red young star among them could give W3's light. Spitzer's colours up to 5.8 microns for the first are a photosphere's. So neither excess is shown to be the pair's own; the second, brighter in W3 and away from the plane, is the better case. Telling them apart needs a sharper image at 10 to 20 microns than WISE's.

*False wobbles, the north's fixed test run unchanged on the south* (`tools/gaia_outer_orbits.py`, which gives the north's numbers again from the same tables; `south/wobble_test.json`, 23 December 2026). Among the 2,644 southern pairs whose light-centre orbit is over three times the eclipses' period, the orbit's size in au falls a little with the eclipses' depth (Spearman rho −0.071, p 0.0002), as in the north (−0.072, p 0.0005); it does not rise, so by the rule the wobbles are not taken as made by the light. The share with such an orbit falls with depth again (14%, 11%, 10%). A sound outer orbit (significance 5 or more, fit under 3) is given to 7.4% of the southern pairs: 160 of the 1,898 unlisted (8.4%) and 7.3% of the listed, near the north's 9.1% and 7.7%. These 160 (`south/outer_orbits.json`) are most likely ordinary triple stars.

*The 160 put to TESS's eclipse times, the north's test unchanged* (`gaia_triples.py` with `SSY_SKY=south`, its rules committed at 6ba7488; `south/triples.json`, 23 December 2026). TESS's quick-look light was found for 158; 139 are not testable (fewer than three sectors timed, or too coarse). Of the 21 left: 14 borne out, 6 contradicted, 1 neither, near the north's 15, 3 and 4 of 22. The north's cautions hold: three of the 14 have exactly three sector times, which the line and the delay fit exactly (chi-square 0), so they show the size and not the shape; and several fit badly (chi-square over 20 from 5 to 9 sectors), so their times are rougher than their errors. None of the 21 is in Tokovinin's Multiple Star Catalogue, the WDS, VSX or the TESS eclipsing-binary catalogue within 5″ (read through VizieR's Harvard mirror the same day; SIMBAD did not answer).
  - *Borne out, with a fit that holds* (chi-square no more than the sectors less 3, looked at after): 5820178081970832768 (G 11.7, eclipses every 8.651 days, outer orbit 1,025 days; 1,488 ± 68 s against at least 243; chi-square 1.3 from 4), 5832986155518064384 (G 13.0, 3.793 days, an outer orbit of only 142 days; 101 ± 11 s against 96; 0.3 from 5) and 5260094143049697792 (G 13.8, 6.482 days, 1,584 days; 439 ± 35 s against 386; 5.3 from 7). Third stars, as Gaia found them.
  - *Contradicted, with a fit that holds:* **5609723138263632256** (G 13.8, eclipses every 4.3094 days; Gaia's outer orbit 1,586 days, eccentricity 0.66, 92.5° from face-on, significance 66.5): its eclipses move 43 ± 20 s against at least 398 (chi-square 3.4 from 6 sectors). As with the north's 1866912508511597056, either the third star is bright and the light centre's swing overstates the pair's, or the orbit is not the pair's; its outer orbit is edge-on too, so the third star may eclipse every 1,586 days. Also 5526921322757930880 (G 13.2, 13.80 days, outer 534 days at 88.5°; 8 ± 45 s against 334; chi-square 10.9 from 6, so a little rough).
  - *Contradicted, weakly:* 5309717473624607744 (chi-square 20.3 from 6), 6059472391036321280 (151.8 from 6), 5859944733169703680 (435 from 7) and 5422599934392181376 (424 from 7, significance 7.3, an outer orbit of 2,727 days, longer than Gaia's own years).
  - *Correction, the same day: run with the wrong epoch, as the north's was* (above; fixed at 8e2991d, run again as `south/triples.json`, the first run kept as `south/triples_epoch2016.json`). TESS's light found for 158 still, 139 not testable. Of 21 testable now: **13 borne out, 6 contradicted, 2 neither**. Three of the 13 have exactly three sector times.
    - *Borne out with a fit that holds:* 3036917808171383680 (G 12.6, eclipses every 4.165 days, outer orbit 928 days; 579 ± 32 s against at least 158; chi-square 0.6 from 4), 5336155402560563200 (G 12.4, 6.535 days, 1,779 days; 678 ± 40 s against 558; 1.2 from 6) and 5958687032109621120 (G 11.8, 3.997 days, 652 days; 512 ± 26 s against 147; 0.4 from 5). Of those named above, 5832986155518064384 and 2954103799260207232 are now not testable and 5820178081970832768 is borne out with chi-square 2.0 from 4; 5260094143049697792 is borne out with 16.9 from 7.
    - *Contradicted, with a fit that holds:* **5609723138263632256** still, and better fitted: 55 ± 22 s against at least 398 (chi-square 2.2 from 6); its outer orbit edge-on (92.5°), so a third-star eclipse every 1,586 days stays possible. And **5342518173244698112** (G 13.0, eclipses every 2.1669 days; outer orbit 2,223 days, eccentricity 0.51, 32.7° from face-on, significance 8.4): 106 ± 17 s against at least 288 (chi-square 2.4 from 5); its orbit is longer than Gaia's own years of measurements, which weakens it. 5526921322757930880 stays contradicted with chi-square 10.5 from 6.
    - *Contradicted, weakly:* 6059472391036321280 (132.6 from 6), 5586867040301630976 (951 from 4) and 4146383761391018368 (three sector times). 5309717473624607744, 5859944733169703680 and 5422599934392181376 are now not testable.
    - *5609723138263632256's third star, looked for the same day* (`tools/gaia_third_eclipse.py 5609723138263632256 4.3094`, its rules those of the north's 1866912508511597056, the star committed before its light was looked at; `south/third_eclipse_5609723138263632256.json`): of 33 dips in TESS's 6 sectors (7, 33, 34, 61, 87 and 88; 148 days), every one falls on the inner pair's eclipses (4.3094 days, the second at phase 0.497), so no eclipse by the third star is **seen**. TESS watched about a tenth of the 1,586-day outer orbit, so one is not ruled out.
    - *Whether its third star can eclipse, worked out 23 December 2026* (`tools/gaia_third_reach.py 5609723138263632256 4.3094`, `south/third_reach_5609723138263632256.json`; arithmetic, not a test): DR4 has no velocities for it, so its masses were taken as a total of 2, 3 or 4 Suns, the pair two thirds. Unlike the north's 1866912508511597056 (3.7 errors short), **an eclipse is not ruled out**: at DR4's inclination, 92.46 ± 0.42°, the third star passes 16.5 to 22.9 Suns' radii from the pair's centre at a conjunction, while the pair reaches 12.1 to 13.7 (with 3 Suns' radii a star, generous for stars of this colour), so one needs the orbit 1.5 to 2.3 errors nearer edge-on than DR4 has it. The orbit is eccentric (0.66), and both conjunctions fall near periastron. Their dates, from DR4's periastron with its period's, periastron's and argument's errors: MJD 58175.7 ± 6.0 and 58352.0 ± 6.5 (2018), 59761.6 ± 13.7 and 59937.8 ± 15.2 (2022), and next 61347.5 ± 26.0 (about early November 2026) and 61523.7 ± 27.5 (about late April 2027). TESS watched none of those dates within an error; its sector 61 (about MJD 59962 to 59987) began 1.6 errors after the December 2022 one, and its dips there all fall on the inner pair.
    - *Its past conjunctions in ASAS-SN, 23 December 2026* (`tools/gaia_third_ground.py`, the test fixed and committed before the star's ASAS-SN light was read; `south/third_ground.json`): the inner pair's eclipses set aside by an ephemeris fitted to TESS's dips (4.309410 days, 32 of 33 dips within 0.02 days of it), each night's median of the points left; a faint night is 0.1 mag or more down and over 4 times the scatter (0.029). **Not seen:** no faint night within 3 errors of any of the four past conjunctions, but those windows held only 27 nights (6 and none in 2018, 3 and 18 in 2022), and the rest of the light 1 faint night in 457. So an eclipse of a day or so at a conjunction is neither seen nor ruled out; the next fall about MJD 61348 ± 26 and 61524 ± 28.

**Can a third star eclipse, across every likely triple? Worked out 23 December 2026** (`tools/gaia_third_reach.py screen`, `third_reach_screen.json`; arithmetic, not a test). For each pair with a sound outer orbit (`outer_orbits.json`, both skies), as for 1866912508511597056 and 5609723138263632256 above: the masses taken as a total of 2, 3 or 4 Suns, the pair two thirds, its reach half its separation (at Gaia's eclipse period) and 3 Suns' radii a star, and how much nearer edge-on than DR4's inclination an eclipse at either conjunction needs, in DR4's errors. North: 125 orbits reckoned (29 have no inclination), 58 within 2 errors in the most favourable case; south: 138 (21 without, 1 missing an error), 75 within. Most are within because DR4's inclination is loose (errors of 2° to 12°). Those whose inclination is measured to under 1°, 6 north and 10 south:

| Sky | Star | G | Inner period, days | Outer, days | Inclination | Errors short, best case | Next conjunctions, MJD (date) |
|---|---|---|---|---|---|---|---|
| north | 959866920838036096 | 11.9 | 77.396 | 459.6 | 91.38 ± 0.593 | -14.1 | 61631 ± 16 (14 Aug 2027); 61786 ± 17 (16 Jan 2028) |
| north | 2072557329368463616 | 12.71 | 101.4419 | 851.1 | 93.65 ± 0.766 | -5.6 | 61551 ± 15 (26 May 2027); 62148 ± 16 (12 Jan 2029) |
| north | 999329630107395200 | 13.24 | 2.5086 | 812.6 | 90.32 ± 0.921 | -1.6 | 61562 ± 19 (6 Jun 2027); 61767 ± 20 (28 Dec 2027) |
| north | 54679537883033984 | 12.07 | 2.3749 | 2077.1 | 91.03 ± 0.683 | 0.5 | 61744 ± 210 (5 Dec 2027); 62854 ± 245 (19 Dec 2030) |
| north | 2181616341523879296 | 13.17 | 9.7759 | 1267.6 | 87.66 ± 0.863 | 0.8 | 61562 ± 69 (6 Jun 2027); 62227 ± 70 (1 Apr 2029) |
| north | 1981275049389921280 | 12.28 | 10.8859 | 1468.3 | 92.55 ± 0.533 | 0.9 | 61782 ± 64 (12 Jan 2028); 62047 ± 68 (3 Oct 2028) |
| south | 5846023026176434176 | 12.61 | 93.512 | 506.6 | 90.58 ± 0.392 | -29.3 | 61518 ± 5 (23 Apr 2027); 61804 ± 6 (3 Feb 2028) |
| south | 5613548442298911616 | 12.52 | 12.7566 | 1156.5 | 89.25 ± 0.563 | -12.1 | 62181 ± 11 (14 Feb 2029); 62229 ± 11 (3 Apr 2029) |
| south | 4734404577084153728 | 12.14 | 5.7235 | 276.7 | 90.53 ± 0.809 | -5.5 | 61427 ± 5 (22 Jan 2027); 61485 ± 5 (21 Mar 2027) |
| south | 5828427167959562752 | 12.78 | 3.8745 | 1018.5 | 89.5 ± 0.635 | -3.0 | 61476 ± 14 (12 Mar 2027); 61854 ± 16 (24 Mar 2028) |
| south | 5343011166763101824 | 12.69 | 64.1869 | 2226.1 | 91.36 ± 0.735 | -2.6 | 62497 ± 480 (27 Dec 2029); 63190 ± 561 (20 Nov 2031) |
| south | 5714116987015726464 | 12.18 | 1.3481 | 1175.0 | 89.48 ± 0.954 | -1.4 | 61697 ± 18 (19 Oct 2027); 61855 ± 18 (25 Mar 2028) |
| south | 5692905453520018816 | 13.37 | 13.2153 | 998.6 | 89.01 ± 0.857 | -1.4 | 61473 ± 114 (9 Mar 2027); 61968 ± 115 (16 Jul 2028) |
| south | 5341827164546291328 | 12.33 | 5.4298 | 2795.3 | 90.49 ± 0.945 | -0.7 | 63085 ± 763 (7 Aug 2031); 63574 ± 832 (8 Dec 2032) |
| south | 5609723138263632256 | 13.84 | 4.3094 | 1585.9 | 92.46 ± 0.42 | 1.5 | 61524 ± 27 (29 Apr 2027); 62934 ± 39 (9 Mar 2031) |
| south | 5310112679343233792 | 13.79 | 3.2173 | 1364.8 | 92.43 ± 0.785 | 1.6 | 62103 ± 128 (28 Nov 2028); 62719 ± 146 (6 Aug 2030) |

A negative number means an eclipse is possible at DR4's own inclination. **Possible is not expected:** the reach assumes the pair spread across the sky along the third star's path, its widest; the pair's own orientation, the third star's size and the masses are not known. Where the inner period is long (64 to 101 days here), the reach is large and the arithmetic says little; and Gaia's eclipse period may be wrong by a factor (S7). The dates leave out the error of the argument of periastron.

**The 16 sharp ones at their past conjunctions in ASAS-SN, 23 December 2026** (`tools/gaia_third_ground.py windows` and `all`, the test fixed and committed before their light was read; `third_ground_all.json`): each night's median, a faint night 0.1 mag or more down and over 4 times the scatter, the windows every conjunction from MJD 57000 to 61390, 3 errors either side. **As fixed: 7 seen, 9 not seen.** Looked at after, that verdict is unsound for six of the seven: the share of faint nights outside the windows, which the binomial takes as the chance of one, was zero for all seven (no faint night outside), so any faint night inside gave p 0; for some the windows held nearly every night (5692905453520018816 all 1,416). Taking that share as (faint outside + 1) / (nights outside + 1) instead, only one is under 0.01 / 16: **5828427167959562752** (G 12.8, south; Gaia's eclipse period 3.8745 days, its light centre's outer orbit 1,018.5 days, eccentricity 0.49, 89.50 ± 0.64° from face-on), p 5 × 10⁻⁶; the other six from 0.09 up.

- **5828427167959562752, a lead found after the test:** its 5 faint nights in the windows are three events, each in one camera's two or three exposures a night and normal on the nights round them: MJD 58775 and 58776 (19 October 2019; 0.18 to 0.29 mag, camera bF), 59793 (2 August 2022; 0.42 to 0.44, bF; normal 1.2 days before and 1.0 after), and 60809 and 60810 (14 and 15 May 2025; 0.29 to 0.38 then 0.11 to 0.16, bn). Their middles are 1,017.6 and 1,017.2 days apart, Gaia's outer period within its error, and each comes 1.3 to 1.4 errors before one of the conjunctions DR4's orbit dates (58798.9 ± 17.5, 59817.4 ± 18.3, 60835.9 ± 19.9). In the other 862 nights outside the windows and 198 inside, ASAS-SN has no faint night. TESS (7 sectors, 2019 to 2026) never watched those dates; it found 2 dips in about 180 days, not the 40 or so a pair eclipsing every 3.8745 days would give, so Gaia's eclipse period is not borne out (the two, 0.24 to 0.26 mag and 3 days long in sector 102, are in QLP's raw light only, and ASAS-SN measured the star normal on those days: not the star's). So the light is **consistent with an eclipse once every 1,017 days, at a conjunction of Gaia's outer orbit**: either that orbit is itself an eclipsing pair's, Gaia's 3.87-day period an alias of its few faint passes (the 2019 event is inside DR4's time), or a third star crossing a pair whose own eclipses are too shallow for ASAS-SN. Which, is open. No eclipse is seen at the other conjunction: within 3 errors of its three dates since ASAS-SN began on the star (MJD 58420, 59439 and 60457) it has 54 nights, none down by more than 0.043 mag, so a second eclipse as deep is unlikely, a shallower one or none (an eccentric orbit can give one only) open. The eclipse before 2019's, about MJD 57758 (January 2017), fell where ASAS-SN has no nights. The next would come about MJD 61828 (26 February 2028), a little before DR4's date. Not in VSX (S9's unlisted pairs).
  - *Gaia's own passes, read the same day* (DR4 epoch photometry, `gaia_fades_scan.passes`): of its 108 passes from MJD 57033 to 58775, the only faint ones are two on 19 October 2019, MJD 58775.15 and 58775.23, 0.33 and 0.39 mag down, between ASAS-SN's 0.19 at 58775.01 and 0.29 at 58776.01. So the 2019 event was seen by two instruments and is the star's, an eclipse over a day long and about 0.4 mag deep; and Gaia's eclipse period of 3.8745 days rests on that one eclipse's two passes, so it is no measured period.
  - *In the lists, and the size of it, 23 December 2026* (`tools/gaia_known.py all`; arithmetic, not a test): in 72 of VizieR's tables, none of them a list of variables that has it as one: VSX, ASAS-SN's, TESS's eclipsing pairs and the Gaia DR3 eclipsing pairs do not; IJspeert and others' TESS OBAF eclipsing pairs (2024) list it with a score of 0, not eclipsing; Maíz Apellániz and others' Gaia DR3 variability (2023) mark it not variable. SIMBAD did not answer. Gaia DR3 makes it an F star (6,100 to 6,800 K by the tables, 1.78 Suns' radii and 1.26 Suns by FLAME, about 720 to 780 pc). If Gaia's 1,018.5-day orbit is the eclipsing one, with a companion of about 1.2 Suns, the two are 2.7 au apart and go round at 29 km/s on average, and a companion of 1 Sun's radius would take about 1.6 days to cross: the length of the events seen, so the light is consistent with an eclipse on that orbit itself. Its velocities and a timing of the next eclipse would tell it from a third star crossing a closer pair. It is far south (−63°), out of reach of the telescope here.

**Do other likely triples' eclipses come once an outer orbit? A test fixed 23 December 2026** (`tools/gaia_one_eclipse.py`, before any of their Gaia passes was read for it; `one_eclipse.json`): of the 314 likely triples of both skies, Gaia's sound passes show **one event** (every pass 0.1 mag or more down and over 4 times the scatter within 3 days) for 104, **several** for 141, **none** for 69. Of the 80 one-event stars whose outer orbit DR4 dates fully, 59 have the event within 3 errors of a conjunction, against 52.54 expected were its time unrelated to the orbit: p 0.024322, and 0.044129 without 5828427167959562752. **Not shown** (the bar was 0.01). The test was weak: for 31 of the 80 the windows' errors are so wide they cover the whole orbit, so they could not count either way. And one event says less than the tool's own words did: only that Gaia caught no more than one eclipse deeper than 0.1 mag, not that its eclipse period rests on one eclipse, for shallower passes can carry it.

*Which period TESS's eclipses keep, the north's two tests run unchanged on the south* (`gaia_pairs_periods.py` and `gaia_pairs_timed.py` with `SSY_SKY=south`, their rules committed at 77eafe2 and 95dc035; `south/pairs_periods.json`, `south/pairs_timed.json`, 23 December 2026). Of the 171 southern unlisted pairs whose orbit Gaia fitted from velocities, TESS's dips keep the orbit's period and not the eclipses' for 77; the eclipses' period holds for 3 (4165804542654003712, 2966142798743567616 and 5911726512462356096); 62 are not settled and 29 not testable. Timing the 62 in TESS's light, the orbit's period or twice it times the eclipses and the eclipses' period does not for 10 more, and the other way for 2 (5001561232341115520 and 5470537571908691328); 50 stay not settled. So Gaia's eclipse period is wrong for 87 of the 171, as for 87 of the north's 175. By the north's rule (`gaia_period_release.py`, `south/period_release.csv`), 6 of the 87 are near a simple ratio (3 at 3:2, 2 at 3:1, 1 at 2:3) and 81 at none. As in the north, mark 1 for orbits from velocities mostly finds faults in Gaia's eclipse fits. Like the north's, these are a selected sample. *In other catalogues* (the north's rule, ce646e4; the same nine, the same day): 78 of the south's 87 are in none; 3 are in TESS's eclipsing-binary catalogue (Prša and others 2022) with TESS's period already (4822911449189918208 at 10.1909 days, 6642072953677215104 at 5.8992, 6732236751149097088 at 2.0487); 6 are in ATLAS's list alone with other periods. So for 84 of the 87, as in the north, no catalogue read held the period TESS keeps.

The south is not a telescope's sky from Britain; it is searched so that the north's findings can be set against a sky not chosen for them.

## What this cannot say

- **It finds few dips.** Of made-up 10-day dips of 0.2 mag that Gaia measured, the light score finds 4%, since eclipsing pairs fill its rarest
  places. [gaia-fades.md](gaia-fades.md) has the search made for those.
- Only G brighter than 15, and only stars with enough measurements in each kind.
  Faint stars, where most of the 584 million are, are counted and no more.
- Gaia's summaries were scored, not each light curve. A short fading in a star that varies anyway is
  missed. 5888663397135458688 is itself not in the rarest 1 in 1,000 by light.
- The infrared match is through DR3. A star DR3 did not have, or that two DR4 stars could be, has none.
- Orbits' errors are taken as normal.
- No star's recording has been searched. The one-beam test it needs is
  [still being measured](multibeam.md).

## The orbits held against two independent analyses of DR4 (23 December 2026)

Two teams have fitted DR4's epoch astrometry afresh: OpenOrbit (arXiv:2612.30798, 4.14 million solutions, made with gaiamock's DR4 module)
and GAMS (arXiv:2612.15890, 4,237,595 systems, with a public TAP service). Read for the stars named in these docs, by source_id:

- Of the 110 named stars with a DR4 orbit, 95 are in OpenOrbit and all 95 agree in period; 15 are not in it, 1754405702747817344 (sig 216)
  among them. 27 named stars have an OpenOrbit orbit and no DR4 solution at all, among them 4516619051963628800 (405.8 d, mass function
  1.34 Suns) and the faders 2026846232944868480, 4280178967687009536, 1937334647716848512 and 2180487143082696448. These are leads, not
  yet worked through.
- **4254464831022874240** is OpenOrbit's black-hole candidate BH 28, from a joint fit of the sky path and the velocities (83.66 d, a
  companion of 8.77 plus or minus 0.9 Suns). The table above calls it refuted: Gaia's own table marks it so, and its Gaia velocities swing by
  6.9 plus or minus 0.8 km/s where such a companion needs about 50. The two disagree and this record does not yet say which holds; OpenOrbit's
  follow-up of BH 28 has to be read against the velocities used here.
  *Read, 28 December 2026* (OpenOrbit's paper, arXiv:2612.30798, section 7.2): OpenOrbit fits the same Gaia DR4 epoch velocities
  jointly with the sky path, assuming a dark companion. Gaia's team set the star aside because the velocities swing at the orbit's
  period by about 7 km/s against the 42 km/s that the astrometric orbit alone foretells. OpenOrbit's joint fit puts the orbit nearly
  face-on, inclination 4.7 ± 0.6 degrees, with K1 = 7.4 ± 0.9 km/s, which agrees with the 6.9 ± 0.8 measured here. The paper itself
  calls this uncertain, since only 0.4% of randomly turned orbits lie within 5 degrees of face-on, and keeps BH 28 as a
  lower-confidence candidate. So the two readings do not disagree about the velocities: both see a small swing at the orbit's period.
  They differ on the inclination, which the sky path barely fixes. The companion is massive only if the orbit is that close to
  face-on, and the "about 50 km/s" above assumed the astrometric inclination. Neither reading is shown here. Gaia's independent
  reassessment with ground velocities (arXiv:2612.09953) does not take this star among its targets, so no ground velocity of it was
  found.
- **2228172687493835392** (S6's companion of two Suns or more): gaiamock refits Gaia's orbit, 97.85 plus or minus 0.19 d, mass function 1.19
  Suns, every flag clear, the jackknife 50 of 50, and none of 80 trials on its own times with the orbit taken out passed. But within 30
  degrees of the north ecliptic pole DR4's orbits pile up at 98 to 100 days with almost none at 93 to 97, and 11% of those at 99 days look
  dark against about 1% either side. This star (ecliptic latitude 64 to 85 degrees, as for 1635836292952239104 and 2254761318192990592 at
  97.5 to 99.6 days, both shown above to swing far less than a dark companion needs) sits on that pile. Its orbit is doubtful until a ground
  velocity measures the swing a dark companion needs (about 57 km/s).
- **6109325588241559296**: gaiamock gives 1548.5 plus or minus 34.7 d against DR4's 1555.5 plus or minus 37, every flag clear, jackknife 32 of
  32: reproduced by the same pipeline OpenOrbit uses, so a check of the fit, not an independent one.
  *Its light against the orbit, 28 December 2026* (`gaia_f_star_orbit.py`, record `south/f_star_orbit.json`; the test fixed before the
  light was laid on the orbit, 67c83c3, and its code put right to the rule after the first run, 3db9fec). ASAS-SN's light, in 20 bins of
  place round DR4's 1,555.5 day orbit, compared between the turn from periastron MJD 58,459 and the turn from 60,015 (to MJD 61,275,
  place 0.81), against the 8 like neighbours of the S9 test. **No repeat shown**: 11 bins have 10 measurements or more in both turns,
  and the star's two turns agree no better than chance (Spearman rho 0.09, p 0.55). Plainly, the first turn holds 2020's fading
  (+0.09 to +0.14 mag at place 0.10 to 0.30), and the second is level and then bright (+0.03 to -0.10) at the same places. No
  neighbour reaches p 0.05 either; three of them have rho 0.47 to 0.75 at p 0.09. A fault in the rule as fixed: with 11 bins the
  shifts cannot give a p under 1/11 = 0.09, so it could not have said "repeats" whatever the light did. Here the rho is low, so that
  limit does not change the answer. The first run, kept as `f_star_orbit_first.json`, compared the turn before (from MJD 56,904, mostly
  ASAS-SN's V cameras) with the turn from 58,459 by mistake. It gave rho 0.92 over 13 bins, at the floor p of 0.077, the turn before
  being a little faint (+0.03) where 2020 was very faint. That is looked at after and was not the fixed test. So the swing does not
  repeat with the orbit across the two turns ASAS-SN's g cameras cover. Whether the companion has to do with it stays unknown.
- **1972169512563266560**: no orbit within DR4's years, as DR4's acceleration solution says.

### The named stars against OpenOrbit and GAMS, all of them (24 December 2026)

tools/gaia_open_orbits.py read OpenOrbit's and GAMS's rows for the 381 stars these docs name (open_orbits.json): 122 in OpenOrbit, 138 in
GAMS. Of the 110 with a DR4 orbit, 95 are in OpenOrbit and all 95 agree within three of their joint errors (a flat 2% bar had called 15 long
orbits, beyond DR4's span, different); 15 DR4 orbits are not in OpenOrbit. Three stars have a DR4 orbit of 89 to 100 days beyond 60 degrees
of ecliptic latitude, on the pile Gaia's scanning may make: 1635836292952239104, 2228172687493835392 and 2254761318192990592. Among the named
stars OpenOrbit calls only 4254464831022874240 a solid black-hole candidate (83.68 d, mass function 7.13 Suns, the jackknife and the
scan-angle test passed).

27 named stars have an OpenOrbit orbit and no DR4 orbit at all, by the light centre's swing over its error:

| Star | OpenOrbit period (d) | a0 over its error | mass function (Suns) | OpenOrbit's flag | grade among the 529 |
|---|---|---|---|---|---|
| 5846023026176434176 | 506.5 | 147.2 | 0.281 | ok |  |
| 2695544118037203328 | 627.8 | 86.2 | 0.199 | ok |  |
| 1856281944758569344 | 962.9 | 85.0 | 0.024 | ok |  |
| 2072557329368463616 | 852.0 | 78.6 | 0.026 | ok |  |
| 999329630107395200 | 813.8 | 77.8 | 0.092 | ok |  |
| 2181616341523879296 | 1274.3 | 65.1 | 0.016 | ok |  |
| 959866920838036096 | 460.8 | 63.1 | 0.065 | ok |  |
| 5828427167959562752 | 1018.2 | 61.4 | 0.018 | ok |  |
| 5692905453520018816 | 1002.1 | 54.3 | 0.023 | ok |  |
| 4734404577084153728 | 276.8 | 54.2 | 0.071 | ok |  |
| 1981275049389921280 | 1455.1 | 51.5 | 0.017 | ok |  |
| 5310112679343233792 | 1343.7 | 51.3 | 0.025 | ok |  |
| 4585481774421353984 | 591.2 | 43.5 | 0.046 | ok | repeating |
| 5714116987015726464 | 1175.1 | 42.9 | 0.014 | ok |  |
| 5613548442298911616 | 1155.6 | 30.7 | 0.038 | ok |  |
| 2026846232944868480 | 148.8 | 29.4 | 0.423 | ok |  |
| 54679537883033984 | 2070.7 | 24.3 | 0.025 | ok |  |
| 5341827164546291328 | 2612.7 | 22.3 | 0.027 | ok |  |
| 4516619051963628800 | 405.8 | 18.3 | 1.338 | ok |  |
| 1849814484218600320 | 448.5 | 15.7 | 0.078 | ok | repeating |
| 4280178967687009536 | 959.5 | 12.5 | 0.000 | ok |  |
| 511561739182662400 | 1756.0 | 12.1 | 0.001 | suspicious | not explained |
| 432922468533228288 | 630.2 | 11.4 | 0.240 | ok | repeating |
| 2180487143082696448 | 2864.7 | 8.5 | 0.008 | ok |  |
| 1937334647716848512 | 2977.5 | 7.3 | 0.463 | ok |  |
| 1972254518558874880 | 82.9 | 7.2 | 0.090 | ok | repeating |
| 204904785092921216 | 1675.0 | 6.0 | 0.013 | suspicious |  |

Some are among the strongest astrometric signals here (5846023026176434176 at 147 errors, 2695544118037203328 at 86, which gaia-periods
1.0 lists for its TESS period, and 5828427167959562752 at 61, the triple of S6), so DR4 setting them aside is itself to be understood
before either catalogue's orbit is used: a refit by the same pipeline would only give OpenOrbit's answer back.

### The orbits near the north ecliptic pole at 89 to 100 days, against Gaia's velocities (S21, 27 December 2026)

`tools/gaia_orbit_rv.py pole`, fixed before any velocity was read for it (f28b0a8); record `north/pole_pile_rv_gaia.json`. These are the northern DR4 orbits of the kinds fitted without the velocities, for stars of G < 14 with 6 velocity passages or more. Each DR4 period is set against a decoy, as in the `dr4` test.

- **The pile** (ecliptic latitude 60 degrees or more, 89 to 100 days): 401 read, and 47 per cent show an orbit (190).
- **The same periods low in the sky** (latitude under 30): 65 per cent (387 of 596).
- **Other periods (70 to 89 and 100 to 125 days) at the same latitude**: 71 per cent (422 of 598).

The pile is lower than both (Fisher's exact test p 5 x 10^-8 and 2 x 10^-13), so by the rule fixed first the verdict is **mostly not orbits**. Read plainly, the word overstates it. If the controls' share is what real orbits give, about a third of the pile's orbits (27 to 33 per cent) are orbits the velocities do not show. Where an orbit is shown, the DR4 period beats the decoy as often in the pile as in the controls (94 against 95 per cent).

The shortfall is not even across the pile. From 90 to 93 days, 63 of 184 show an orbit (34 per cent); from 93 to 102 days, 103 of 175 (59 per cent). OpenOrbit, which refits the same astrometry and so is no independent check, holds 25 per cent of the pile, against 48 per cent of the low-latitude group and 83 per cent of the other periods.

The counts by period do not show a pile at 98 to 100 days for these stars of G < 14. At latitude 60 or more they show a hole at 94 to 97 days: 29 orbits, against 129 to 188 in each 3-day bin from 88 to 130 days. Low in the sky the dip is at 91 to 94 days (217, against 265 to 430). So the earlier description, a pile at 98 to 100 days with almost none at 93 to 97 (above), holds for the hole and not for a pile at this magnitude.

The groups were not matched in brightness, so the shares are comparisons, not measures of how many orbits are false. Of the named stars on it:
- **2228172687493835392**: the velocities show the orbit at DR4's 97.77 days (chi-square 89 against 672 for a constant, and 474 at the decoy), as found above (20 December 2026).
- **1635836292952239104 and 2254761318192990592**: no orbit seen, as before.
