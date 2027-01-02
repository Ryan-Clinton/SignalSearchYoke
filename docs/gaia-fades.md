# Gaia DR4 photometric dimming events: stars that faded with no known reason

    python tools/gaia_fades.py list       # then curves, and rank
    python tools/gaia_inject.py sample    # then check, and run: what the rules find

Begun 20 December 2026. [Packages](environments/gaia-windows.txt). It uses the tables of the northern sky that
`gaia_north.py` and `gaia_everyone.py` keep: stars north of −5 degrees, brighter than G 14.

## Why another search

The first ranked every star by how rarely its like fades as far. That does not find a star like Tabby's.
Of the 489 stars it calls oddest by fading, 451 are eclipsing pairs to Gaia: the rarest places are full of them.

So the known kinds are now set aside first, and the bar is fixed. A star is listed when:

- its faintest measurement is 10 times its usual scatter below its usual light or more, in G, blue and red alike,
  and 0.05 magnitudes or more in G;
- Gaia's images show a single star;
- it is not in VSX, the list of known variable stars, and Gaia gives it no kind of variation.

| | Stars |
|---|---|
| With enough measurements to judge | 2,479,160 |
| of them single | 1,598,684 |
| that faded so | 13,720 |
| and not in VSX | 3,834 |
| and of no kind Gaia names | **892** |

They are stars to look at, not discoveries. In 4,795 ordinary stars with nothing added, 0.8% pass the first rule.

## What each search finds

Made-up fades were put into the real measurements of 4,795 random northern stars, at their own times, and judged by both rules.
With nothing added, the stars' summaries come back as Gaia published them (medians and extremes to about 0.001 mag).

| Put in | A measurement falls in it | Found by the ranking, of those | Found by the new rule, of those | By the new rule, of all |
|---|---|---|---|---|
| A dip of 2 days, 0.2 mag | 4% | 2% | 74% | 4% |
| A dip of 10 days, 0.05 mag | 21% | 0% | 5% | 1% |
| A dip of 10 days, 0.1 mag | 21% | 0% | 54% | 12% |
| **A dip of 10 days, 0.2 mag** | 22% | 4% | **74%** | 20% |
| A dip of 10 days, 1 mag | 21% | 54% | 87% | 33% |
| A dip of 50 days, 0.2 mag | 74% | 4% | 76% | 61% |
| A dip of 200 days, 0.2 mag | 100% | 4% | 74% | 74% |
| 20 dips of 1 to 20 days, each up to 0.2 mag | 63% | 2% | 71% | 56% |
| A steady fade over all the years, 0.2 mag | 100% | 66% | 0% | 0% |
| A flare of 2 hours, 0.2 mag | 0.2% | 45% | 0% | 0% |

The dips are of fine dust, which dims blue more than red; grey ones are found nearly as often. "A measurement falls in it" means at half its depth or
more. "Of all" can be higher than the two before it multiplied, since a deep dip is found by its edges too.

**What is lost after the rule** (the same made-up fades, taken on through the later checks; shares of those a measurement falls in):

| Put in, 0.2 mag | Taken by the rule | and confirmed by a second measurement | and not set aside as two levels | and supported by all bands |
|---|---|---|---|---|
| A dip of 2 days | 74% | 43% | 43% | 43% |
| **A dip of 10 days** | **74%** | **40%** | 40% | 40% |
| A dip of 50 days | 76% | 58% | 58% | 57% |
| A dip of 200 days | 74% | 70% | 70% | 69% |
| Eclipses every 3 days | 79% | 15% | 15% | 15% |
| Eclipses every 30 days | 78% | 51% | 51% | 51% |

So asking for a second measurement within a day costs nearly half of the dips of days, and the other checks almost nothing. The stars it leaves aside are not thrown away: the 351 whose every fade was measured once have a queue of their own
(`tools/gaia_fades_single.py`, below). A made-up event can't be asked what VSX or Gaia's own classes would have made of it, so that loss is not in these figures, nor is the search for a period.

- **Gaia's few visits are the first limit.** It passes a star about 86 times in the years it watched, in pairs, so four in five
  10-day dips go by unseen. No rule mends that; surveys that look every few nights (ASAS-SN, ZTF) or all the time (TESS) do.
- **Dips under 0.1 mag are mostly missed,** and Tabby's star has many of those.
- **The ranking is kept for steady fades,** which the new rule cannot see.

What the test leaves out: Gaia drops some measurements as faulty, and might drop a real short dip. A star with such dips might be given a kind by Gaia, or
be in VSX, and so be set aside. And a star in a close pair is left out whatever it does. So these shares are the most to be hoped for.

## First look: three hot stars that fade for months

`tools/gaia_fades_ground.py` asks ASAS-SN and ZTF about the stars that stayed faint for over a day in Gaia. Of the first eight, taken before all 892 had
arrived, three show long fades there too (20 December 2026):

| Star | G | Gaia's temperature | Fades, and how deep |
|---|---|---|---|
| **458026719880692096** (NGC 957 167) | 12.2 | 18,100 K | Faint from April 2015 at the latest, back by June 2016, 0.15 mag. **Fading again since about August 2026**, 0.13 to 0.17 mag by 18 December |
| 430961489551802752 | 12.9 | 16,600 K | July 2019 to May 2022, 0.14 mag |
| 511561739182662400 (LS I +62 175) | 12.2 | 22,400 K | July 2019 to February 2020, 0.08 mag; again in 2025, first seen faint in June and back by October |

ASAS-SN has the first star's present fading in all four cameras that see it, in two fields.

**The likeliest cause is a known one.** A fast-spinning hot star (a Be star) throws off a disc of gas now and then. Seen edge-on, the disc
dims the star by up to about 0.2 mag for months or years ([a model](https://arxiv.org/pdf/1712.02858), [Be stars in ground surveys](https://arxiv.org/pdf/1609.08449)).
It is not proved here. Such discs shine in a red line of hydrogen, and Gaia's averaged spectra (DR3) show that line dark in all three, as in an ordinary hot star. The disc may have been absent for most of them.
A spectrum of the first star while it is faint would tell.

None is in VSX. SIMBAD has the first and third as plain stars, in papers on clusters and lists of hot stars, and not the second. None is in the Be lists looked at either, though one Be search (J/A+A/638/A21) gives the second an 11% chance. Not every list was read, so they are not called new.

## The 44 seen faint on visits over a day apart

All 892 are ranked. 529 have a fade that a second Gaia measurement confirms, and in 44 it was faint again on a visit over a day later. **Gaia alone does not show that those stayed faint between:** nearly all were seen on two or three visits, 4 to 30 days apart, and two
short eclipses would look the same. Each fade's stretches and its longest gap are now kept, and the 44 were put through the search for periods too (4 have one, below). What shows a long fade is the other surveys. ASAS-SN or ZTF has three nights or more inside a
confirmed fade of 39 of those, and sees 24 of them fade. 24 of the 44 are hotter than 10,000 K, where the disc above is the likeliest cause. The infrared agrees: gas
discs glow there, and of the 15 hot ones that WISE measured cleanly at 12 microns, 6 are brighter than a bare star. So are 11 of 589 stars whose fades were short or
unconfirmed, and 1 of 19 cooler long ones, 4268449759931040128, where the glow is a cloud's: in the images it runs on smoothly for an arcminute around.
These four are not hot:

| Star | G | What it did |
|---|---|---|
| **4474736351929729024** | 11.3, giant, 4,650 K | One fade in 12 years, of about 25 days in April and May 2017, 40% deep |
| **1105208987794187392** | 13.3, giant, 5,300 K | Two eclipses of about 5 days, 0.15 to 0.2 mag, in January 2019 and April 2023 |
| 2798390034813461760 | 13.2, 5,300 K | Slow fades of 0.08 mag late in 2018, 2019 and 2020, one perhaps late in 2014, and none since |
| 158579233476358144 | 10.6, giant, 4,700 K | A double fade, July 2017 to January 2018, 0.15 then 0.08 mag, deeper in blue |

**Three of the 44 are eclipsing pairs of short period after all,** seen to repeat: 1970571612927732224 (21.43 days), 4299112489198308096 (34.79) and 3449235115262340864 (3.365). Gaia caught two eclipses some days apart and they read as one long fade. Five more have only a possible period, two of them within
0.6% of a day, as the turning of the Earth makes. Of the other 36, 35 fade in all three bands, and in 24 of those blue falls clearly further than red. One, 509678344484707968, is a likely artefact: its colours do not fade.

None of the four in the table is in VSX. SIMBAD has nothing within 10 arcseconds of the first three. It has the fourth as a plain star with one paper, on
158,000 oscillating giants in TESS (2021ApJ...919..131H), whose title says nothing of fades.

**Faults of Gaia's.** The stars beside each one were asked whether they dimmed at the same moments. Of 659 confirmed fades with 5 such neighbours or more, in none did a fifth of them dim. But a fault can be
one star's own. Three (671856859327738240, 846753150300401920, 916056536430585216) jump between two levels, always by the same amount and with nothing between. The first two are known close doubles,
0.2 to 0.4 arcseconds apart, which Gaia measures now as one star and now as two. An eclipse with a long flat floor could jump so too, so `rank` sets a star aside only if its light also follows the angle of Gaia's scan: by 49 to 90 errors in these three, and by 13 at
most in the 456 short fades first searched. ZTF measured the third 1,993 times and never saw it faint, though Gaia did on 43% of its visits. The counts here leave the three out.

### 4474736351929729024: something large crossed a giant

| Date | MJD | Light lost | Seen by |
|---|---|---|---|
| 12 April 2017 | 57855.5 | 2% | ASAS-SN |
| 16 April | 57859.5 | 17% | Gaia |
| 25 April | 57868.6 | **40%** | ASAS-SN, three exposures in a row |
| 2 May | 57875.5 | 12% | Gaia |
| 3 May | 57876.4 | 9% | ASAS-SN |
| 7 May | 57880.6 | none | ASAS-SN |

Blue and red fade alike. No repeat is seen in 1,127 nights. A repeat in under 2,032 days is ruled out, but for one near 1,382. The deepest light is known from one night.

Harvard's photographic plates ([DASCH](https://dasch.cfa.harvard.edu/)) measured it 1,358 times from 1890 to 1989, and show no sure earlier fade. Two plates in May 1987 have it
0.36 and 0.85 mag faint nine days apart, like 2017's, but with the plates shuffled chance does as well 84 times in 100. There was a plate near enough to show such a fade only a fifth of the time,
so one could have been missed.

**Something large crossed it. What, is open** (`tools/gaia_crossing.py`). An opaque round body crossing evenly fits all 34 nights and passes of that spring. The giant's size comes from its light, distance and temperature. Where the body shines as well, the light is shared between the two:

| | A dark body | A star as bright for its size as the giant |
|---|---|---|
| The giant's radius and mass, in Suns | 17.8 and 2.3 | 12.6 (11 to 14) and 1.1 (0.9 to 1.4) |
| The body's radius | at least 11 | 11 to 14 |
| Speed across | 18 to 22 km/s | 14.5 to 15.6 km/s |
| First touch to last | 24 to 26 days | 26 to 28 days |
| A round orbit at that speed | by its mass, unknown | 8.2 to 9.5 AU, 15.5 to 19 years |

The masses rest on Gaia's gravity for the star and are good to about a factor of two.

**1. A dark body.** It would swing the giant, and with it all the light there is. Gaia's 41 velocities (all marked valid, none double-lined) and its 88 passes on the sky were fitted together, on every orbit with that speed. How much worse they fit than with no body at all (chi squared; 9 is three errors):

| Mass of the body, in Suns | 0.1 | 0.3 | 0.5 | 1 | 2.3 |
|---|---|---|---|---|---|
| The giant 2.3 Suns: round orbit | 13 | 51 | 91 | 170 | 234 |
| the best of any, to an eccentricity of 0.9 | 3 | 10 | 16 | 26 | 34 |
| The giant 4 Suns: round orbit | 4 | 14 | 25 | 49 | 87 |
| the best of any | −5 | 4 | 6 | 10 | 16 |

If the body is dark, a heavy one is disfavoured. **But this is no upper limit to its mass:** it turns on the giant's own mass, on the orbit, on nothing else pulling, and nearly wholly on the velocities, for the path on the sky adds little. A light one needs to be wide and thick: a disc or cloud of dust about a small companion, or dust by itself.

**2. A second giant.** The velocities say nothing against it. Two stars alike in one spectrum move opposite ways, so the middle of their lines stays still; nor would the middle of their light move on the sky. Two other things were asked:

- **Its own eclipse**, when the first giant hides it, would be as deep. ASAS-SN saw no other fade from 2015 to 2026, but has a gap of some three months in each year. 24% of the round orbits, and 55% of orbits of any shape, would have kept both that eclipse and a repeat out of sight.
- **The width of its lines** (`tools/gaia_widths.py`), which would shrink as the two velocities close and grow as they part. Gaia's widths, with its instrument's blur taken out, fall by 3.8 km/s a year: from about 20 to 27 km/s in 2015 and 2016 to 8 to 10 in 2018 and 2019. That is 5.2 errors, and none of 626 stars as bright in the same part of the sky has so sure a change
  (the surest fall is 3.5). The scan angle does not explain it. In the spectra themselves the early lines are broader than the late ones by a blur of 11.5 km/s, but the instrument does that too: 24 giants alike show 4.1 to 9.9. Doubled lines fit no better than blurred ones.

So the lines probably did narrow. Two stars' velocities closing would do that, and no other cause is known here; but no second set of lines is seen, and on a round orbit they should have parted again after 2017, which they did not.

**The infrared is steady.** NEOWISE measured it on 21 half-yearly visits from March 2014 to March 2024. At 3.4 and 4.6 microns every visit is within about 0.015 mag of the usual 8.69 and 8.78, and W1 − W2 is −0.09, as for a bare giant of its kind. **That does not rule dust out:** none of the visits fell in the fade (the nearest are MJD 57833 and 58001),
and cold dust would not show.

**What would settle it:** one spectrum sharper than Gaia's, at a date when the two velocities differ, shows one set of lines or two. A second fade would give the period, and no date can be given for one. *No survey's spectrum found, 23 December 2026* (looked for, not a test): Gaia DR4 has no non-single-star solution for it; LAMOST's low-resolution catalogues of DR5 and DR7 and APOGEE's DR17 have nothing within 5″ (APOGEE nothing within 30′), each query checked at a star of its own, through VizieR's Harvard mirror. RAVE and GALAH do not reach so far north. LAMOST's own cone search of DR10 (v2.0) and DR11 (v1.0), checked the same way, has nothing within 11″ either. So no spectrum but Gaia's own is known.

*TESS, 23 December 2026* (a look fixed before the light was read: a dip of 0.05 mag or more for half a day or longer). TESS watched it in one sector only, 80 (MJD 60479 to 60506, June and July 2024; QLP, TIC 302407019). Its raw light, in hourly medians, stays within 0.008 mag of the middle throughout, the flattened within 0.003: no fade and no eclipse of a second giant in those 26 days. That is coverage, not a test of a period: a repeat comes no sooner than about 1,382 days. Its oscillations would not decide between the two readings either: Gaia's gravity puts their peak near 24 to 25 µHz in both, and their spacing (about 2.7 against 3.2 µHz) needs more than one sector to tell apart.

An earlier version of this page said that a body of 0.3 Suns or more is unlikely. That is withdrawn: it took the velocities as the giant's own whatever the body was, and gave the giant all the light even where the body shone.

The [ASAS-SN search for such stars](https://arxiv.org/abs/2507.19594) took only those between g 13 and 14, and this one is brighter.

### 1105208987794187392: an eclipsing pair of about six years

Gaia has 92 good velocities of it, and one it rejects, which changes nothing below. The two eclipses are 1,554 days apart, but that is not the period: with it the velocities miss by 161 (chi squared). If each star
hides the other in turn, they miss by 80, as chance alone would. The orbit is then **2,172 +- 30 days**, with an eccentricity of 0.47. Most periods in that range would put an eclipse on a night seen normal.
One near 2,195 days does not, and it agrees with one faint night, 12 January 2025. The next eclipse of the kind seen in April 2023 is then due about April 2029. *Gaia DR4's own orbits, read 23 December 2026 after the work above ([gaia-dr4-solutions.md](gaia-dr4-solutions.md)), looked at, not tested:* DR4 fits the star's light centre with an orbit of 1,830.6 ± 112.5 days (Orbital, significance 20.1, goodness of fit 3.2), eccentricity 0.42 ± 0.06 and inclination 88.6 ± 1.7°, edge-on as eclipses need; and its velocities with one of 2,289 ± 503 days (SB1, significance 7.9, eccentricity 0.41 ± 0.15, 8.4 ± 1.1 km/s). The velocity orbit agrees with 2,172 days; the light centre's is 2.9 combined errors shorter, its eccentricity alike. nss_masses gives the seen star 1.48 Suns and the companion 0.62 to 0.90, with a flux ratio of at most 0.12. Which period is right is not settled here; the April 2029 eclipse would tell.

## The short fades: 259 of 485 are seen to repeat, and eleven more in TESS

*The counts as they stand now are in [status.md](status.md), written from `confidence.json` by `tools/status.py`; on 21 December 2026, evening, of the 485: 300 firm (259 seen to repeat, 41 eclipsing in TESS with the fade in an eclipse), 3 joint fits, 65 provisional (17 one survey, 25 Gaia's orbit, 23 possible), none in conflict, 117 not explained. What each word means is in [stellar-workflow.md](stellar-workflow.md#how-sure-the-words). The paragraphs below give the counts as each step left them, in order, and are kept as they were.*

`tools/gaia_fades_period.py` times each of the 485 from the middle of its fade in Gaia, and asks whether the star is faint whenever a period says so, in Gaia, ASAS-SN and ZTF. It tries periods of up to 200 days for eclipses of hours,
and of 20 to 2,000 days for eclipses of days. All 485 are searched (the last 29 on 21 December 2026, when ASAS-SN would answer again): **266 have a period, so they are most likely eclipsing pairs**, and 219 have none.

29 of the periods are over 200 days. Folded, nearly all show a clean eclipse seen on several passes; 513567110946268544, 3059247549300502784 and 4514458610373185280 are the weakest. The longest are 1983808186729549696 (1,556 days,
published), 3095633417018320256 (1,469), 2060571037709464064 (1,075, below), 514491868948367872 (817) and 278437064743662976 (679). By the choice of the list, none is in VSX or classed by Gaia. *Against Gaia DR4's own orbits, 23 December 2026* (`tools/gaia_long_periods_dr4.py`, `fades/long_periods_dr4.json`; looked at after both were found, not a test fixed beforehand): of the 31 periods over 200 days now found, 23 are of stars with a DR4 orbit made from motion on the sky or velocities, without the light, and for **all 23 an orbit agrees within 1.5%** (17 within 1%), from 204 days (943694754059031680, 205.1 ± 2.5) to 1,556 (1983808186729549696, 1,577.9 ± 10.7), 3095633417018320256's 1,469 among them (1,462.6 ± 9.2). Two stars have a second solution that does not: 2060571037709464064's velocities, shown faulty below, and 4585481774421353984's SB2 at half. So the long periods found from Gaia's fades and the ground's light are borne out by Gaia's orbits wherever Gaia has one. *Every found period, of any length, the same day* (`gaia_long_periods_dr4.py all`, `fades/all_periods_dr4.json`; looked at, not tested): of 270, 118 are of stars with such an orbit; for 97 an orbit agrees within 3%, for 4 at half or twice the period (2205205641938260480, 1972254518558874880, 229610914449544448 and 3325494294266261888, each orbit twice the fades' period: the fades found half the true period, or Gaia doubled it), and 17 agree at none of these. Of the 17, 10 have only orbits over three times the fades' period: the slow orbit of a third star round an eclipsing pair would look so, Gaia being unable to see a close pair's own swing; they are not tested here. 7 have a velocity orbit at a period unlike the eclipses': 1849814484218600320 (eclipses every 21.207 days, SB1 22.829, significance 7.4), **1986631693927509760 (177.785 days; SB1 8.891, significance 40.9)**, **4295283581727172224 (80.813; SB1 5.931, 17.8)**, 4299112489198308096 (34.793; AstroSpectroSB1 65.646, 7.5), 432922468533228288 (2.623; SB1 7.353, 6.5), 4480981852867655040 (9.549; SB1 2.685, 8.5) and 513583874199932288 (197.175; AstroSpectroSB1 65.843, 6.2, a third of it within 0.2%, an alias of one or the other). Either the fades' period is wrong, the velocity orbit is, or the star is two pairs in one; the two with strong velocity orbits are where TESS would tell first. *TESS asked, the same day* (`tools/gaia_fade_orbit_conflicts.py`, `fades/orbit_conflicts.json`; `gaia_pairs_periods.py`'s test unchanged, committed before their light was read, 505da1d): **432922468533228288**'s 22 dips keep the fades' 2.623 days and not the SB1's 7.353, so its eclipses' period holds and the velocity orbit is another pair's or wrong. 1986631693927509760's 10 dips keep neither 177.785 days nor 8.891 (nor twice either): not settled. The other five have too few dips (0 to 3): not testable, 4295283581727172224 among them.

The other 219 were tried in more ways. 359 of the 485 have an explanation of some kind from these searches, and 126 have none. **TESS has since shown eleven of the 126 to be eclipsing pairs with Gaia's fade in an eclipse (below), so 370 are explained and 115 are not; 369 and 116 since the three in conflict with TESS were looked at again, 370 and 115 again since the search for two kinds of eclipse, and 368 and 117 since periods found without the fade are held against it too (below); still 368 and 117 since four blind spots in TESS's search were mended (below), six lifted and one lowered.** The 368 are of unlike weight: 259 seen to repeat and 41 eclipsing in TESS are firm (one timed by Gaia's own eclipses); 3 eclipse in TESS at a period that needed Gaia's fade to settle (1924613916658248448, 512734505770449024, 445461775876071808: a joint fit, not a test of the fade, below); 65 rest on one survey (17), on Gaia's orbit (25) or are only possible (23), and are kept apart from them. None is left in conflict with TESS (below). *TESS for the provisional, 21 December 2026:* of the 100 then resting on one survey, an orbit or only possible, TESS bore out and lifted 20 (17 with a period found without the fade, 3 fitted with it), said otherwise of 6, 3 of those its own eclipses leaving Gaia's fade out: 4315553731448856064 (4.928 days), 2173692126865661056 (56.15 days, a period fitted with the fade) and 2173856572572222080 (0.952 days), now "conflicted", their grades kept beside. 4281050197511817472's and HD 215323's periods are fixed by TESS's light alone (`pinned`), so no longer joint fits. The search was given a least period, twice the dip's length, after one star's day-long dips left it 20,190 arrangements to test. (Of the 456 searched by 20 December, 352 and 104; the twelfth pair, 1854638896424423680, is one of the 44 seen faint on visits over a day apart.) Every star, whatever explains it or not, has one record in `confidence.json`, with what it rests on: `python tools/gaia_fades_confidence.py tess` brings TESS's word into it.* The table and the grades are without the TESS eleven:

| Search | Explained by it, and by none above it | Seen to repeat | One survey | Orbit | Possible |
|---|---|---|---|---|---|
| A period from Gaia's one fade (`tools/gaia_fades_period.py`) | 266 | 230 | 30 | 1 | 5 |
| Dips at any phase up to 40 days, in ASAS-SN and ZTF apart (`tools/gaia_fades_dips.py`). The Moon's month, a false period, is left out | 46 | 18 | 5 | 4 | 19 |
| Every fade of a star at once (`tools/gaia_fades_events.py`), against 200 sets of made-up fades at the same times of year | 18 | 7 | 3 | 3 | 5 |
| By hand: 469659419765261312 and 2005242100771710080, below | 2 | 1 | 0 | 0 | 1 |
| Two or three fades repeat at the period of Gaia's orbit (`tools/gaia_fades_repeats.py`) | 1 | 1 | 0 | 0 | 0 |
| Gaia's own orbit puts the stars in line at the fade (`tools/gaia_fades_orbits.py`) | 26 | 2 | 0 | 20 | 4 |
| **All** | **359** | **259** | **38** | **28** | **34** |

**How sure each is.** The searches have bars of their own, some of them low, so one test is put to every explanation (`tools/gaia_fades_confidence.py`). Each survey is asked by itself: timed from the fade in Gaia, and with that fade left out,
is the star fainter in the eclipse than at 199 in 200 other periods taken at random nearby?

- **Seen to repeat (259):** two surveys say yes, each alone and so at one period and one phase, with three eclipses or more between them, Gaia's first fade being one; or one does, and Gaia's orbit, found without the star's light, has the same period.
- **One survey (38):** only one says yes. This rests on the bar of the search that found the period.
- **Orbit (28):** Gaia's orbit has the stars in line at the fade, and no survey is able to say more. No second eclipse has been confirmed.
- **Possible (34):** the rest. Either good measurements in mid-eclipse are too often normal, or too few were made, or the orbit's tilt is not known.

**The good measurements of every survey count against an eclipse, whether or not that survey sees it.** Until this was put right only the surveys that saw one were asked, and several stars were called "seen to repeat" though another survey had watched them stay bright.
What each word rests on is kept beside it (`evidence` in `confidence.json`): how many surveys see it, how many eclipses, how many of those in two surveys, how many good measurements in mid-eclipse and how many of them normal, and whether Gaia's orbit has the period.
For the 262 seen to repeat, with the three of the next section counted, the usual number of eclipses is 16 besides Gaia's first fade. In 219 two surveys or three see them, and in 159 one same eclipse was seen by two. 43 rest on one survey and Gaia's orbit. **The thinnest are six with only one or two eclipses besides the first.**

**The control is the whole chain** (`tools/gaia_fades_control.py`): the visits of real stars are shuffled whole, and the stars are put through every search above in turn and then the grading, orbits and all. Of 200 such stars, 88 of them with an orbit
in Gaia, 194 came out with no explanation. **None came out as seen to repeat, so fewer than about 1.5 in 100 would by chance.** 3 earned "one survey", 2 "orbit" and 1 "possible". At that rate about 7 of the 37 called "one survey" and 4 or 5 of the 27 called "orbit" are chance, give or take as many again.
It shows what shuffled light does, not what a star that truly changes in some other way does. 2005242100771710080 and 469659419765261312 were found by hand, so nothing here speaks for how they were found.

**Where Gaia has an orbit, it mostly agrees.** It has the period (or twice, half or a third of it) for 61 of 64 stars timed by the search for eclipses of days, and 61 of 74 by that for eclipses of hours. For the dips it is only 4 of 10, the weakest of the searches.

**Of the 114 with no explanation here, 70 fades (60 without TESS's ten) are supported by all three bands, 9 are likely artefacts, 34 are inconclusive and 1 was seen in one colour alone.** A real fade should fall in blue and red light as well as in G, which Gaia measures with different detectors (`tools/gaia_fades_bands.py`).
In the explained stars the colours fall by 1.00 of the fall in G; in the rest by 0.76. In the 9 they hardly move: 4266047150892631552 and 305188625024057344, say, drop in G by one fixed step (0.08 and 0.06 mag) on 10 and 11 measurements, with almost nothing
between. The line was drawn after looking, below every explained star, so something else was asked that had no part in it: Gaia's own table of stars whose G goes with the direction of the scan (`spurious_signal`). 3 of the 9 are marked there.
In the 34, dust or two stars of different colours would give such shares too, and a neighbour's light in the wider blue and red windows could as well. "Supported" does not prove a fade is the star's own: a fault in all three bands would pass.
Of the 70, 27 are of 0.08 mag or more. Short periods were
also sought in Gaia's light alone (`tools/gaia_fades_alone.py`) for those with five faint points or more. One came out, 3.02 days for 1820912034431143552, and is not believed, since that star's colours do not fade.

**Blue and red are asked apart too,** for one that falls and one that doesn't can average to the right share. No supported star has a colour that stays flat. The one star where only blue falls, 417782743177346560, is set apart. In 13 of the 70 the two differ by more than a quarter of the fade, and by more than 4 errors:

| Star | Blue, as a share of the fall in G | Red |
|---|---|---|
| 1820911068012128000 | 1.55 | 0.69 |
| 439298708264506240 | 1.29 | 0.71 |
| 3085134558444539392 | 1.20 | 0.87 |
| 3122055574786963328 | 1.17 | 0.85 |
| 356394809972010624 | 1.13 | 0.51 |
| 3146212188845908864 | 1.13 | 0.84 |
| 4410637297932362496 | 1.01 | 0.58 |
| 2052226019329636224 | 0.92 | 0.63 |
| 2663223874955345152 | 1.11 | 2.02 |
| 3380101745413607936 | 1.01 | 1.50 |
| 2179905157832275200 | 0.84 | 1.24 |
| 1944876713370991232 | 0.92 | 1.23 |
| 4533195770280160768 | 0.78 | 1.13 |

Deeper in blue is what dust does, or the hiding of the hotter of two stars. Deeper in red is what hiding the cooler does. A neighbour's light in the wide colour windows could do either. So the difference is a clue to the cause, not a verdict.

**Fades in doubt are kept.** A fade is marked as disputed when another measurement of the same visit, within 14 minutes, shows less than half of it. 3 of 755 are. Every star is searched with them, and only if that fails without them. A short fade, or one of a
single colour, is therefore never thrown away. Each survey's results are kept with the number of the rules that made them, and results of older rules are set aside.

Three found from all their fades, with both kinds of eclipse seen several times:

| Star | G | Period | What was seen |
|---|---|---|---|
| 469659419765261312 | 13.5, very red | **904.6 ± 0.4 days** | Eclipses of 15 and 10 days, 0.24 mag each, four passes of each |
| 2054562103578195456 | 13.7 | 35.80 days | 23 eclipses of the two kinds |
| 1965025641912948608 | 10.9 | 23.73 days | 20 eclipses of the two kinds |

*Correction, 22 December 2026:* "four passes of each" for 469659419765261312 above is not what the fit's verdicts show. Of the eclipses due in the years measured, four main ones were seen, two second ones were seen, two second ones had too little to tell and one was not measured (the forecast note's table, `tools/forecast_note.py`, [reports/giant-january-2027-1.0.md](reports/giant-january-2027-1.0.md)).

**469659419765261312 is the best of them: a giant eclipsed every two and a half years, on a long oval orbit.** Gaia has its orbit twice over, and neither solution used the eclipses: from its wobble on the sky, 933 ± 13 days and seen
within 5 ± 4 degrees of edge-on; and from its velocities, 883 ± 5 days, which is 3.9 of its errors short of the eclipses' period. The eclipses come 0.227 of an orbit apart rather than half, and the oval orbits expect that: 0.18 ± 0.02 from the
velocities, 0.25 ± 0.08 from the sky. Gaia gives the stars 2.3 and 2.0 Suns; at that and this period the giant should move at 20.2 km/s, and Gaia has 20.1 ± 2.2. It is a red giant of about 4,700 K, some 3,900 parsecs away.
**The next 15-day eclipse is centred on 17 January 2027, 04:30 UTC ± 18 hours: about 9 to 24 January.** The one after is in July 2029.

    python tools/gaia_rare.py next 469659419765261312 904.745 --longest 16 --without 58718.64 58768.26

The two left out are single faint nights of ASAS-SN's, outside both eclipses.

**Gaia's orbits say why many faded once.** Gaia has fitted orbits to 180 of the 456 from their wobble or their velocities, with no use of their light. In an edge-on orbit the stars line up twice a turn. Among the stars with no period, 37 have an orbit that is
edge-on to within 8 degrees or of unknown tilt, and in 25 of those the fade is within 2% of an orbit of lining up; chance would give 3, so about three of the 25 may be accidents. Of 11 tilted orbits, 2 do. So most are likely pairs on long orbits whose one
eclipse Gaia happened to catch. **That is agreement with an orbit, not a confirmed eclipse:** in 19 of the 25 no second eclipse has been confirmed, in 4 the tilt is not known or good measurements speak against it, and only 2 are seen to repeat. A second one at the date due would settle each.
The measurements already held mostly can't: after years of turns the error on Gaia's period moves the date by more than the eclipse lasts. The best dated, north of +10 degrees, counted on from the fade by Gaia's period:

| Star | G | Fade, mag | Orbit, days | Same eclipse next | Periods still open |
|---|---|---|---|---|---|
| 1479894551649504000 | 8.6 | 0.11 | 82.29 | 26 December 2026 ± 1 day | 100% |
| 1754405702747817344 | 9.1 | 0.28 | 419.0 | 25 January 2027 ± 2 | 98% |
| 4520459508635754496 | 11.2 | 0.20 | 99.28 | 8 February ± 3 | **16%** |
| 1942136386795126144 | 12.4 | 0.53 | 135.40 | 2 March ± 2 | 74% |
| 1897660896633989888 | 9.6 | 0.05 | 205.20 | 5 March ± 4 | 100% |
| 1972169512563266560 | 9.4 | 0.20 | 132.07 | 22 March ± 2 | not asked: tilt unknown |
| 1680707809157461376 | 12.6 | 0.06 | 192.17 | 5 April ± 4 | timed from its fades |
| 1981386409302525440 | 11.2 | 0.05 | 635.6 | 19 November ± 2 | 100% |

Gaia's period has an error, so many are possible. The last column is the share of them that good measurements by any survey have not ruled out. None of the orbits is ruled out, but 4520459508635754496 nearly is, and so is 2167162161669967360 (134.97 days, 16%).
1972169512563266560 is only "possible": of 4 good measurements in mid-eclipse 2 are normal.

All eight fade in blue and red too. The length of these eclipses is not known, and no place in the sky has been checked. (1680707809157461376 has several fades, and the search of every fade gives it the same period.)

Of the 17 periods found from every fade at once, 10 belong to stars with an orbit in Gaia, which that search did not use. Six match it, among them 1762790922017483136 (758 days; Gaia 754 ± 10) and 4311822981064844032 (443.4 to 443.8; 442.7 ± 0.6).
470222885112526336 is twice it, 1999294601848951424 half (223.9 days, or 447.8 with two eclipses in each orbit; Gaia 447.7) and 509835437212193024 a third (177.5; Gaia 533.3). 1958267047008277248 (61.1 days) does not match its orbit of 1,907.

**One more repeats at its orbit's period: 2011040856365236736** (G 11.7), **and TESS has since seen it do so** ([telescope-targets.md](telescope-targets.md), star 9). With the period given by Gaia, two or three fades are enough to ask. It has three fades of about 0.2 mag, 1,319.1 and 1,319.0 days apart, each 26 turns of 50.73 days
(Gaia 50.77 ± 0.06 and 50.70 ± 0.03). All three fall in one eclipse at a period within 3 errors of Gaia's, no measurement contradicts it, and none of 1,000 sets of made-up fades did as well.

**Four others were named here and are withdrawn:** 1924613916658248448, 3454163607415385216, 439298708264506240 and 2023476195457529984. Each has two fades only. The made-up sets they were set against were unfair: a made-up fade was contradicted by the star's own normal measurements
minutes from it, which no real fade is. Compared fairly, 158, 82, 58 and 91 sets in 1,000 do as well as the real ones, so two fades at an orbit's period prove little. The first has since been seen by TESS to eclipse at just that period (below). The other three are again without an explanation, and no date is given for them.

**2005242100771710080: two eclipses 1,137.3 ± 0.1 days apart, and so only a possible period.** A red star of G 14.0. In October 2019 Gaia, ZTF and ASAS-SN all saw it fall evenly by 0.32 mag and recover within 4.6 days, and ZTF caught a second fall of the same shape in November 2022. One shape fits both.
Of the 158 shorter periods that would put both in place, every one is contradicted: 568.6 days by three measurements, the rest by eleven or more. So the orbit is 1,137.3 days, or longer if the two eclipses are the two kinds of one orbit. At 1,137.3 the next is about
7 February 2029. The passes of 2016 and 2026 were not measured near their middles. Gaia has no orbit for it.

**The weakly explained, timed from every survey (22 December 2026).** `tools/gaia_s10_timing.py` (`fades/s10_timing_fixed.json`; the test committed before it ran, f912891) fits each of the 70 periods of level one survey, orbit or possible to every measurement of Gaia, ASAS-SN and ZTF, the fade left out: a V-shaped eclipse of the star's half width, its depth, phase within that half width and period fitted. As fixed: 4 agree, 31 "period differs", 2 not seen, 11 not sound, 18 too few, 4 not testable. The range rule (chi-squared within 1) assumes the scatter is the measurements' error; a second rule widening it by the reduced chi-squared, fixed after the first run and before the second (7fb5dd9, `s10_timing_scaled.json`), gives 6 agree and 29 differ, so the differences are what the measurements prefer. But the fit holds the eclipse within a half width of the fade, so it cannot put the fade outside an eclipse: "differs" refines a period (most by under 0.1%), and is no conflict with the fade. The long ones move most: 2005242100771710080's 1,137.28 days to 1,137.46 (1,137.42 to 1,137.50, beyond the ± 0.1 given above), 512289444080997376's 280.69 to 281.08, 1928388368277686528's 802.76 to 803.15, 1823292614529034368's 746.77 to 747.67, 1942136386795126144's 135.40 to 135.54. **Not seen**: two of level possible show no eclipse at their period in 29 and 90 measurements in its inner half, 1999901841509457536 (3.3862 days, depth 0.007 ± 0.003) and 2798390034813461760 (0.9946 days, −0.004 ± 0.002): their explanation is not borne out by the ground, and they stand as not explained until something else explains them. *TESS's word on the two, looked at after the test:* 2798390034813461760 has no dip at all in TESS's 47 days of sectors 57 and 84 (the least depth it could see 0.008), where a 0.99-day pair with eclipses of 0.06 mag would show over forty; its fades (0.03 to 0.064 mag on three stretches over 50 days of early 2019) are not explained. 1999901841509457536 (89% of the light in its TESS pixels its own) has 18 dips of 0.07 to 0.12 mag in six sectors, as deep as Gaia's fade of 0.079, recurring about every 3.39 days, but only 9 of the 18 keep one phase (within 0.05 of a turn, at 3.38643 days); the others fall anywhere, and TESS's own period search found too many ways to split them to settle one. So it dims by Gaia's depth again and again, but not as one eclipsing pair does, and the ground's eight years show no eclipse at the period: not explained, and worth a closer look at TESS's light itself. *Looked at further, the same day (not a test fixed before):* the 9 dips off that phase keep a period of their own, 3.571426 ± 0.000137 days (all within 0.02 of a turn); 9 times drawn at random from the same sectors folded as well at no period in 100 tries (best 0.967 against 0.990). The other 9 give 3.385818 ± 0.000264. So TESS's light holds **two sets of eclipses, of 0.07 to 0.12 mag, every 3.3858 and every 3.5714 days**: two eclipsing pairs, in one system or one of them a neighbour's (11% of the light in its pixels is others'). Gaia's fade falls on the 3.5714-day set (0.10 ± 0.04 days off, inside an eclipse) and not on the 3.3858 (1.07 days off), which is why the period it was given found no eclipse. *Whose pixels, by a test fixed before they were read* (`tools/gaia_two_sets.py`, `fades/two_sets.json`, 254cea6): each set by itself, in sectors 76, 77 and 83 (84's cutout held no times), puts its missing light within 0.05 to 0.10 pixels of the star (errors 0.10 to 0.12), losing 4 to 6% of its light; the one neighbour also left in sectors 76 and 83, 1999901841509457792, is ruled out in 77, where each set has one eclipse. Verdict: **two pairs in one system**, consistent with a quadruple of two eclipsing pairs, every 3.3858 and 3.5714 days. The two periods were found by looking at the dips, so they are not yet a test themselves; whether the system is listed could not be asked (SIMBAD down), and VSX and Gaia's lists, searched before, do not have it. *Each set timed in TESS's light, by a test fixed before the light was fitted* (`gaia_two_sets.py timed`, `fades/two_sets_timed.json`, 82f59c7): **two periods**, 3.386141 ± 0.000017 days from 21 eclipses and 3.571361 ± 0.000011 days from 12, eclipses about 6 hours long, the periods thousands of errors apart. The first set's depths alternate, about 0.07 and 0.035 mag turn by turn, so that pair's own period is most likely twice it, 6.77228 days, with two unlike eclipses; the second's are alike, 0.07 to 0.08. Gaia's fade of 2016 is an eclipse of the 3.5714-day pair. *Correction, 22 December 2026 (VizieR's tables at its place, `gaia_known.py all`, known.json):* the star is TGV-192 (TIC 430745185) in Kostov and others' 101 eclipsing quadruple candidates (2024, MNRAS 527, 3995), as two pairs of **10.1586 and 10.7140 days**, each with its second eclipse 0.329 and 0.378 of a turn after its first. The periods found here are a third of theirs (3 × 3.386141 = 10.15842; 3 × 3.571361 = 10.71408): at a third, two turns of three hold one of a pair's two eclipses each, the deep one and then the shallow one 0.987 of a turn on, and the third none, which is the "alternating" depths; so 6.77228 days is wrong. Two pairs in one system was their reading first; what is this project's is Gaia's 2016 fade placed in the 10.7140-day pair's eclipses, and the two sets shown in the star's own pixels. *Others like it looked for* (`tools/gaia_two_sets_search.py`, `fades/two_sets_search.json`; the test committed before it ran, 59ab716), among the 16 stars with 8 TESS dips or more and no settled period: **the way fails its own check**. Run on 1999901841509457536 it does not find the two sets, taking first a period of 10.1719 days that holds 7 of the 18 dips; so that it finds no other star with two sets says nothing. What it does show: in the other 15 the dips nearly all keep one period, each beating 200 of 200 random sets, where TESS's period search settled none: 514357247495791616 0.52370 (11 of 11), 430494776923260160 2.03865 (49 of 50), 1861222084858776576 3.26735 (32 of 32), 2004179800744477568 3.15335 (48 of 53), 421911100105049984 5.48350 (9 of 9), 2250767823240757760 3.71505 (19 of 21), 529655096366538112 0.79650 (23 of 24), 2210543289854290048 3.18705 (50 of 51), 529151416959076608 5.40565 (24 of 24), 2015035966223438720 4.31865 (16 of 18), 506590606595551872 3.02935 (18 of 19), 513023810467082112 3.86665 (35 of 35), 3347900966849525504 2.27075 (56 of 58), 438762043508636544 5.40565 (11 of 11). Two of them, 529151416959076608 and 438762043508636544, 28 degrees apart, keep the same period to the search's step, 5.40565 days, their dips 0.43 of a turn apart in time, so not one fault of TESS's seen in both at once; why is not known. These periods are of the dips only, not yet tested as the stars' eclipses. *Put to TESS's eclipse fit and to Gaia's fade* (`gaia_two_sets_search.py fit`, `fades/two_sets_fit.json`; fixed before any fit, 82c99f4): every one of the 14 is timed, 7 to 62 eclipses each. The two of 5.4 days part: 5.405656 ± 0.000001 and 5.40608 ± 0.000031, 14 errors apart, so not one period after all. Seven have no fade in periods.json to place. Of the seven that have, the fade lies in an eclipse for five: 514357247495791616 (0.523701 days; until now not explained), 2004179800744477568 (3.153314), 421911100105049984 (5.483436), 529655096366538112 (0.796494) and 2250767823240757760 (3.715034, but its fade of 0.31 mag is over twice TESS's eclipses of 0.13). **For two it lies outside**: 1861222084858776576 (not explained; eclipses of 0.06 mag every 3.267355 days, the fade 0.12 mag and 0.61 days from any eclipse) and 430494776923260160 (level orbit; eclipses of 0.06 mag every 2.038648 days, the fade 0.30 mag and 0.38 days from any). In both, Gaia's fade is something more than the pair's eclipses, and deeper. *Their pixels, by a test fixed before they were read* (`gaia_two_sets_search.py pixels`, `fades/two_sets_pixels.json`, ff78b3b): the eclipses are the star itself for 2004179800744477568, 421911100105049984, 529655096366538112 and 2250767823240757760, each with Gaia's fade in one (2250767823240757760's fade still over twice as deep); 514357247495791616's are the star's or its neighbour 514357247495792128's. 430494776923260160's are **not the star's** but 430496185672532992's, so its fade of 0.30 mag is not explained by them. **1861222084858776576's are its own**, 0.06 mag every 3.267355 days, and Gaia's fade of 0.12 mag fell 0.61 days from any of them: an eclipsing pair whose fade is something more, not explained. *Its fade in the ground's measurements* (looked at, 22 December 2026): ASAS-SN, in two cameras, has it 0.15 to 0.16 mag faint on MJD 57607.50, a day before Gaia's faint passes (57608.29 to 57608.55, 0.12 mag, deeper in blue than in red, all three bands), normal on 57604.53 and again by 57610.50: a fade of a day or more, 1.6 days from the nearest eclipse. Its eclipses show in ASAS-SN every year from 2015 to 2026 at TESS's period, and half a turn on it is always normal. Its other faint nights outside the eclipses were put to the other stars the same cameras measured those nights, by a test fixed before they were read (`tools/gaia_faint_nights.py`, `fades/faint_nights.json`, b72419a): 2016's is the star's in both cameras (1 to 2% of 118 and 131 others faint); of the rest, six are the camera's, one not checked, and one (MJD 60136, July 2023) marked the star's is three measurements in three minutes reading 0.55, 0.02 and 1.30 mag with poor quality flags, a fault. So it has one fade in eleven years of ASAS-SN besides its eclipses, seen by Gaia and ASAS-SN both. *The third star, 23 December 2026* (`tools/gaia_third_star.py`, `fades/third_star.json`; the test committed before it ran, ffe81d2, and a crash fix that left it unchanged): Gaia DR4's orbit for the system (AstroSpectroSB1, 603.82 ± 0.22 days, eccentricity 0.47, inclination 92.8 ± 0.5 degrees) is edge-on within 3 degrees, and 2016's fade fell 0.59 ± 0.22 days from its crossing at 270 degrees, so a third star passing in front of the pair (or behind it) could make it. Asked whether it comes again at the other ten turns of 2011 to 2027, each window 2016's faint span moved by whole turns and widened by the period's error: **not tested**; no turn had enough measurements in a window narrow enough. Looked at after, not part of the test: July 2021 (turn 3, window MJD 59418.3 to 59420.7) is where TESS's faint stretch of 24 to 26 July lies, set aside before as scattered light, and ASAS-SN read the star 0.04 and 0.03 mag faint there; November 2024 (turn 5) has two cameras 0.13 to 0.15 mag faint on MJD 60628.13, but that night is at phase 0.42 of the pair's 3.267-day cycle, inside its own eclipse (0.13 mag deep in ASAS-SN, deeper than the 0.06 the test's line of 0.08 assumed, so the line was set wrongly for this star; the 2016 fade is at phases 0.93 and 0.21, outside); July 2026 (turn 6) was measured each night across its window (MJD 61229.4, 61230.4, 61231.2, 61232.3) and was normal every time, so a fade of a day or more like 2016's did not come then, unless six turns moved the crossing by more than its error of 1.3 days. So the third star's eclipse is possible and not borne out: the fade stays not explained. A grazing passage (2.8 degrees from edge-on at about 1 au is about 10 solar radii off centre) could cover the pair at one turn and miss it at another. The next crossings: at 90 degrees MJD 61524.6 ± 1.3 (29 April 2027), at 270 degrees MJD 61834.8 ± 1.5 (5 March 2028). *Looked at again, the same day (not a test fixed before; TESS and July 2026's measurements had been seen):* TESS's own light of sector 41, as measured (QLP's SAP_FLUX, quality 0), is normal for the sector's first half day (MJD 59419.5 to 59419.9), then falls 0.067 mag within a few hours, stays flat, and is back by 59421.5: 1.21 days long at half depth, its middle MJD 59420.625, at phases 0.70 to 0.08 of the pair's 3.267-day cycle, outside its eclipses, with no rise in the background. It is the only such dip in TESS's 153 days of six sectors (no six-hour stretch outside the pair's eclipses 0.03 mag faint in sectors 14, 15, 55, 81 or 82), and the only sector to cover a crossing at 270 degrees; QLP's flattened light takes it out. Its middle is 0.15 days from Gaia's crossing three turns on (59420.47). Taking 2016's middle as that of the span seen faint (57608.03; the event, 1.21 days long, must cover 57607.50 to 57608.55, so within 0.08), the two give a period of **604.20 ± 0.03 days** (Gaia's orbit: 603.82 ± 0.22, 1.7 of their combined errors apart), and July 2026's crossing at MJD 61233.22. ASAS-SN read the star 0.06 to 0.07 mag faint in both its cameras on 61233.23 (three frames each, quality 0, phase 0.61 of the pair's cycle, outside its eclipses), normal on 61232.31 and 61236.31: 0.01 days from that date. The test's window, from Gaia's period, ended at 61232.79, and so missed it. Nothing shows at the other crossing (90 degrees): ASAS-SN reads normal within 0.2 to 0.3 days of three of them. The depth differs from one to the next: 0.156 mag in ASAS-SN's g and 0.12 in Gaia's G in 2016 (deeper in blue), 0.067 in TESS's redder band in 2021, 0.06 to 0.07 in g in 2026, as a passage that grazes the pair, whose two stars move about each other every 6.53 days, would make. So the fade is **consistent with eclipses by the third star of the triple every 604.2 days, seen three times** (2016, 2021, 2026), at the crossing of Gaia's orbit, which Gaia fitted from the system's wobble and velocities with no use of its light. It was found by looking, and the 2026 date was worked out after its measurements were seen, though from the other two events alone. **The next, foretold here before it comes: MJD 61837.42, 7 March 2028, about 10:10 UTC, ± 3 hours from the period's error alone**; whether it comes, and how deep, is the test. Its confidence level is not rewritten here. **Others first** (read the same day, after the above): Tokovinin's Multiple Star Catalog (J/ApJS/235/6, through VizieR's Harvard copy; WDS 20211+2931) gives the system as a G5III giant (A, 2.37 solar masses) and the eclipsing pair (B, F stars, 6.5344 days), with the outer orbit from Rappaport, Borkovits and others (2023, MNRAS 521, 558, doi:10.1093/mnras/stad367, *A study of nine compact triply eclipsing triples*): 604.2425 days, eccentricity 0.463, inclination 92.33, both stars' velocities measured. So the giant's eclipses of the pair were found and published first by them, and this is a finding again, not a new one: the paper itself was not read here (its abstract not reached on 23 December 2026), so what it says of each eclipse is not quoted. Their period and the 604.20 ± 0.03 from the dips agree within 1.5 of its error. What this adds, if anything, is July 2026's eclipse in ASAS-SN and the date of March 2028. The fade is explained: the giant's eclipse of the pair. The levels in confidence.json are not rewritten here; these are its next run's inputs.

**ZTF's own faults.** On five nights (MJD 59302, 59449, 60141, 60156 and 60295) 12 to 17 of the 422 stars "faded" together, by up to 2 mag, in images that were smeared and that ZTF does not flag; on two more the sky was hazy. `gaia_rare.py` now leaves such
images out: 93 of the 103 false fades go, with 0.14% of all measurements. No dated eclipse or published figure rested on them.

## What TESS saw of the stars with no explanation

`tools/gaia_tess.py` asked TESS about all 150 (the 114 above and 36 of those seen faint on visits over a day apart), by place and brightness. 149 have an answer (20 December 2026). 146 were covered and 115 have a light curve, watched for 85 days each in the middle case; in 103 a dip as deep as Gaia's would have shown.
**34 show a dip that is in the light as measured and in the light with slow changes taken out, and not beside a gap.**
For the 31 that TESS covered but MIT made no light curve of, one is made from TESS's images (`tools/gaia_tess_images.py`): the 3 by 3 pixels round the star, less the sky, with moments of scattered light left out. Tried on 12 stars that have both kinds of light curve, it found 6 of their 7 dips, and every false one was 0.034 mag deep or less,
so only dips deeper than 0.04 are used from it. It gave seven stars dips that deep. Since that limit was chosen on those 12, it was tested again on others (`python tools/gaia_tess_images.py planted`):
dips of known depth and length put into the images themselves, in the star's pixels, in 60 sectors of stars not among the 12. Of the 102 that TESS watched whole, with no gap within half a day (a dip beside a gap is not used anyway), 58 of 62
of 0.06 mag or more were found, 16 of 21 of 0.04 and none of 0.02, from 3 to 24 hours long, each as deep as it went in. The same sectors without them show dips of 0.04 or more 1.4 times in 100 days, some of them real; so one dip from
the images is a lead, and a period needs several. A sector that does not answer is asked again on the next run.

Three questions follow, each with its own tool.

**Which period?** `tools/gaia_tess_period.py` asks which periods, from half a day to 2,000 days, put the dips and Gaia's fade in one eclipse. Each eclipse a period foretells is judged by itself: one well measured and absent rules the period out, however many others came. (The first version counted normal measurements over all eclipses
together, and so could pass a period with a whole eclipse missing. None of the stars below had one.) Where several periods are left, the one whose foretold eclipses the ground surveys saw is taken, if that is far beyond chance.

**Which star?** A pixel of TESS's is 21 arcseconds wide. `tools/gaia_tess_pixels.py` takes the images in eclipse from those just outside it, and puts the missing light on each star Gaia lists nearby. **For all eleven below the missing light is consistent with the star itself,** within 0.22 pixels (0.1 is the least error allowed) in every sector looked at, and with no other star Gaia lists. That rests on a star's image in TESS being taken as round, which it is not quite; eclipses put into neighbours with TESS's measured images would test it, and have not been yet ([next-work.md](next-work.md)). A star counts as explained by TESS only where the pixels name it alone and Gaia's fade falls in one of the eclipses foretold (all eleven do); an eclipsing pair whose eclipses miss Gaia's fade stays unexplained, since the fade is then something more.

**When?** `tools/gaia_tess_times.py` fits every eclipse together on the measurements themselves. The hourly search had dated each dip at the start of its hour, half an hour early; that is mended. An eclipse is timed only where it shows by itself, 5 errors deep: before, one that was watched but did not happen could be fitted with no depth and move the period (a made-up case, kept as a test). TESS gives the times of its full images for the middle of each chip, so the light curves made here from the images are put right for each star (by up to 41 seconds a sector here; from the Earth's centre, the craft being under 1.3 light seconds from it). MIT's light curves come right already: QLP puts each star there from TESS's own path, and the sectors it got wrong in 2024 (74 to 79) are held in its corrected version 2. Until 21 December the correction was added to MIT's as well, moving them by up to 40 seconds a sector; taken off, every middle moved by under 0.35 minutes and every period by less than its error. Rerun on 20 December with the rule of 5 errors, no eclipse was dropped. The times below are at the Sun's centre of mass for the star, in TDB, as Gaia's are once put from TCB (about 20 seconds); ASAS-SN's and ZTF's are put there too (`gaia_rare.py`). The same eclipses timed from MIT's light curves and from light curves made from the images (`python tools/gaia_tess_times.py compare`) agree for all seven stars with both, by 1.5 errors or less, each now put right once: the middles by 0.03 to 1.5 minutes, the periods within their errors. For HD 215323 below, MAST's own light curves from the images (TESS-SPOC) give both kinds of eclipse within half a minute of these (−0.24 ± 0.60 and +0.15 ± 0.41 minutes) and the same periods. Gaia's, ASAS-SN's and ZTF's measurements, which this fit does not use, are dimmed when it says.

| Star | G | Period, days | Middle (MJD, TDB) | Hours | Depth, mag | Eclipses timed |
|---|---|---|---|---|---|---|
| 1924613916658248448 | 13.6 | 52.67121 ± 0.00003 | 59296.8744 | 4.8 | 0.15 | 2 |
| 2179905157832275200 | 13.2 | 46.75047 ± 0.00004 | 59771.6619 | 5.9 | 0.14 | 5 |
| 1854638896424423680 | 13.8 | 41.28087 ± 0.00013 | 60185.5091 | 8.7 | 0.12 | 2 |
| 2055833345183903616 (HD 192584) | 8.9 | 23.71448 ± 0.00001 | 59793.6947 | 6.6 | 0.08 | 7 |
| 3106148836991583232 (TYC 4804-1840-1) | 11.9 | 16.57219 ± 0.00001 | 59704.0624 | 5.3 | 0.06 | 3 |
| 2164429462967689728 (TYC 3593-1280-1) | 9.6 | 14.72684 ± 0.00001 | 59976.6664 | 4.5 | 0.10 | 12 |
| 4281050197511817472 | 13.3 | 5.6587 ± 0.0003 | 60491.2369 | 4.5 | 0.09 | 3 |
| 3326962760761583360 (HD 47754) | 8.8 | 1.971084 | 59474.5232 | 3.0 | 0.11 | 28 |
| 2013159546557433344 | 12.5 | 120.8970 ± 0.0002 | 59752.0425 | 22.6 | 0.14 | 3 |
| 3331393517745132416 | 13.5 | 39.51844 ± 0.00005 | 59458.6654 | 11.3 | 0.05 | 3 |
| 2023476195457529984 | 8.9 | 4.787722 | 59901.6762 | 6.1 | 0.17 | 12 |

The last three are from the light curves made from the images, which take in all the light of 3 by 3 pixels: their depths are less than the star's own by what its neighbours give. 2013159546557433344's eclipses last nearly a day, and ASAS-SN and ZTF saw all four of those foretold that they measured.
2023476195457529984 has a second eclipse of 0.006 mag halfway between.

**2001993868526631680 has two kinds of eclipse,** which the search, taking one kind, could not find. Sorted by hand, every way the dips can be split in two: one period alone is left, 20.4965 days, with eclipses of 0.27 mag (8 hours) and 0.06 mag (12 hours) 0.48 of the way round, and Gaia's fade is a shallow one. Its 12 dips in TESS fall where that says.
Timed (`BY_HAND` and `OTHER_KIND` in `tools/gaia_tess_times.py`), it is HD 215323, G 9.1: the deep kind every 20.497504 ± 0.000009 days, middle MJD 59735.49593 ± 0.4 minutes, 7.6 hours long, 6 eclipses; the shallow kind 0.4810 of the way round, 12.4 hours long, 7 eclipses. Gaia's fade is 4.3 and 2.5 hours before the middle of a shallow one, foretold to under a minute, so TESS explains it. The pixels say the dimming is the star's own, each kind of eclipse put to them by itself (the deep in sectors 17, 57, 83 and 84; the shallow, which holds Gaia's fade, in 57, 77, 83 and 84). Eclipses of unlike lengths, not half way round, mean an orbit that is not round. The two kinds' periods differ by 0.000050 ± 0.000011 days, but the deep eclipses scatter about the time foretold three times more than their errors (chi squared 32 from 6); with that allowed for it is 1.8 errors, so no turning of the orbit is shown. *Timed again, 22 December 2026, after a fresh read of TESS (no sectors since 84):* 5 deep eclipses now pass the timing's bar, against 6 before, and fit with chi squared 0.4 at 20.497510 ± 0.000004 days; the shallow kind, 8 eclipses, 20.497456 ± 0.000006. The difference, 0.000054 ± 0.000007 days, comes from the deep eclipse that scattered dropping out of the same light, not from new eclipses, so it is not a test and still shows no turning. New eclipses are what would tell: the telescope has been asked for both kinds (telescope-targets.md). SIMBAD has it as a spectroscopic pair and IJspeert and others (2024) among their candidates; VSX does not list it. *Its orbit, from Gaia's velocities* (`tools/gaia_sb2_orbit.py`, 21 December 2026): Gaia DR4 gives a two-star orbit of 41.2173 ± 0.0033 days, which is not twice the eclipses' period (40.9950). Its 23 dated velocities of both stars say otherwise: their difference fits 20.4975 days with chi squared 120 and 41.2173 with 2,466, and a free search from 5 to 120 days is best at 20.4962. At the eclipses' period, with nothing else taken from them, the orbit has eccentricity 0.402 ± 0.007, its nearest point at 93.3 ± 1.0°, speeds 76.8 ± 0.5 and 73.8 ± 4.8 km/s, masses 2.73 and 2.84 Suns (times the cube of the tilt's sine, near 1 as it eclipses); the stars are in line 0.0007 of the way round from the deep eclipse and 0.4847 from it, where the shallow kind is seen at 0.4810, 0.60 and 1.40 of their mean distance apart, so the deep eclipse is the short one, as it is (7.6 hours against 12.4). One pair, and Gaia's own period a false one. Chi squared 223 from 46 velocities: Gaia's errors are about half the scatter.
541445365706540288 (two of 0.49 mag 525 days apart, and Gaia's fade) is down to 87.52, 105.06 or 175.04 days that way. Timed, the two eclipses are 525.1785 days apart, so 87.5297, 105.0357 or 175.0595 days. Nothing measured tells them apart: no ZTF or ASAS-SN measurement falls in a deep eclipse foretold by any of them, and Gaia's one near one (MJD 57740.297) is 9.3 hours from the middle of an eclipse 9.4 hours long. Only a night can: 11 January 2027 about 03:50 UTC has an eclipse if the period is 87.53 days and none otherwise (telescope-targets.md). 1809185330553440896, 461846461935073024 and 4265299246840911616 fit no period with two kinds either, and 4477377172719613312 fits too many.
**2163449213987812480's dips are a neighbour's.** Only 39% of the light in its TESS pixel is its own, so the search left it. Its images show dips of 0.02 to 0.05 mag in six sectors, the depth changing from one to the next; timed by hand (`BY_HAND`), 16 in sectors 55 and 56 keep 3.0964 days, and the pixels put the missing light on 2163448389354106240, 3.9 pixels (about 80 arcseconds) away, a hot star of G 10.0 that IJspeert and others (2024) have among their candidates and VSX does not list. Gaia, which sees the two apart, saw 2163449213987812480 fade by itself, so its fade is not explained. The neighbour's own light curve (QLP, TIC 329961654) bears the pixels out: folded at that period it shows the eclipses at 0.13 to 0.14 mag in every sector from 55 to 83.

Depths are in TESS's red light, from its light curves, but for 2179905157832275200: there the light curve says 0.21, taking off too much for the neighbours, and the images, like ZTF, say 0.14. The period is the time between eclipses seen; where alternate ones are alike, the stars may take twice as long.

- **1924613916658248448 and 2023476195457529984 are two of the four withdrawn above,** and come back on new evidence. Gaia's fades and orbits pointed to these periods (52.54 ± 0.14 days for the first), and the search was not told of them. Of the other two, 3454163607415385216 was not watched when an eclipse was due,
  and 439298708264506240 was watched through one due date and showed nothing, though only 37% of the light there is its own.
- **1854638896424423680** was down to 41.28, 61.92 or 123.84 days. ZTF has ten measurements more than 0.06 mag down, and nine fall within 2.5 hours of an eclipse foretold by 41.28.
- **2179905157832275200 and 1854638896424423680 are coloured opposite ways in ZTF.** The first is deeper in red than in green (about 0.09 against 0.06 at like times), the second deeper in green (0.14 to 0.18 against 0.10 to 0.14).

**What TESS must show to explain a fade** (`tess_says` in `tools/gaia_fades_confidence.py`, 21 December 2026). Every faint time of Gaia's fade falls in an eclipse, each kind with its own pixels saying the eclipse is the star's; and the fade is no deeper than twice what such an eclipse can take off the star (TESS's depth, which its neighbours' light makes shallower, put back by the star's own share; the two allowed for TESS's red light against Gaia's G). One faint time in an eclipse does not explain another a day later, and an eclipse of 0.005 mag does not explain a fade of 0.6. All twelve pass. The period search is also run with Gaia's fade, and every measurement within a day of it, held back: for nine of the eleven it finds the same period from TESS and the ground alone, so Gaia's fade is a test of it. A period is also counted as found without the fade where TESS's light alone fixes it: eclipses a turn apart, and nothing half as deep where a half or a third of the period would put more (`pinned` in `tools/gaia_tess_times.py`). A period picked by hand (`BY_HAND`) counts only by one of those two, never by being picked. For 1924613916658248448 and 4281050197511817472 it does not (two and three eclipses in TESS), and their level says "period fitted with the fade". 1924613916658248448's period has Gaia's orbit, 52.54 ± 0.14 days, found without the light, beside it. In the search each survey now judges each eclipse by itself, and one that sees it against one that saw it absent makes it "disputed", never averaged; none of the twelve has a disputed eclipse. A star a search explained, whose own eclipses in TESS leave its fade out, is "conflicted", its old grade kept beside; where the pixels are unsure, the grade stands and TESS's word is kept. Gaia's times are put from TCB into TDB (about 20 seconds).

**Two kinds of eclipse** (`kinds` and `two_kinds` in `tools/gaia_tess_period.py`, 21 December 2026). The period search took every dip at least half as deep as the deepest as one kind, so an eccentric pair whose two eclipses are alike in depth but unevenly spaced got no period at all: 74 of the provisional had TESS dips and none. Where one kind leaves no period settled, the dips at least a quarter as deep as the deepest are now split at the widest step in depth (1.3 times or more; a kind's depth changes from sector to sector with its neighbours' light, so a step, not a fixed spread), the kind with Gaia's fade is searched by itself, and a period counts only if the other kind's dips fall at one place round it (each within twice a quarter of its own length, a long dip being two run together) and none of the other kind's eclipses there is absent. Timing then times the second kind by itself. Seven stars have such a period, all found again with the fade held back, all with the pixels saying the eclipses are the star's own, and in all seven Gaia's fade is in an eclipse no deeper than it can make: 463091555772722048 (13.742 days), 1965025641912948608 (23.730), 2166919410125451392 (23.539) and 2289960052650767872 (34.938), which rested on one survey; 2006736886828139904 (32.935) and 3404700122630822784 (5.787), only possible; and 2013300352763085312 (21.890), which nothing had explained (the first search had found 21.889 days and not believed it). In six the fade is in the shallower kind. An eighth, 974684558008130944 (31.97 days), has only two eclipses of each kind, too few to time, and stays possible. `tools/gaia_tess_after.py` puts the newly timed to their pixels and grades again.

**A second kind in the folded light** (`second_kind` in `tools/gaia_tess_times.py`, 21 December 2026). Once a period is timed, TESS's light folded on it is looked at in stretches an eclipse long, away from the first kind; the faintest, if five times the scatter of the others fainter than their usual and faint on two turns or more, is timed as a second kind, however shallow, and put to the pixels by itself. Of the 48 timed, it finds 17: the 10 second kinds already known, at the same place round, and 7 new, of which only 3105999475209153408's touches a fade.

**A period found without the fade is held against it** (21 December 2026). Timing took only a period the search settled with Gaia's fade among the eclipses; a period TESS and the ground settle without it, where none is left with it, was never timed, so TESS's saying otherwise went unheard. Such a period is now timed and put to the same rule. Two stars then eclipse in TESS with the fade in an eclipse: 2198379736322859648 (33.715 days, two kinds) and 483686370632583040 (20.985). Three are their own eclipsing pairs whose eclipses leave the fade out, and go to the look below; a third check is added there for them, whether anything looked at the fade's place round the period on other turns (a second kind of eclipse TESS never caught would be there every turn).

**The stars in conflict, looked at again** (`tools/gaia_tess_conflicts.py`, `conflicts.json`, 21 December 2026; three at first, six since periods found without the fade are timed). Three checks, each without the fade, the third the fade's place described above: Gaia's other measurements, fitted with the eclipse's shape as TESS sees it, give the period over Gaia's own years; and where TESS's period rested on the fade, Gaia's orbit, fitted to the star's motion with no use of its light, may have another whole share of the time between TESS's eclipses, with TESS's eclipses at one of its two line-ups and the fade at the other. `confidence.json` takes the result, keeping the searches' grade beside as before.

- **4315553731448856064: its own eclipse.** TESS's period, 4.928183 days from two seasons, is off by 0.0001 day, far more than its stated error, and carried back 362 turns it put the fade's second point 0.1 h past the eclipse. Gaia's 67 other measurements, among them eclipses in 2015 and 2017, give 4.928087 (4.928080 to 4.928092), and at that period the eclipse foretells 0.170 and 0.065 mag at the fade's two times; Gaia saw 0.182 and 0.063. Level: eclipses in TESS, timed by Gaia's own.
- **2173692126865661056: the second eclipse of an eccentric orbit.** TESS saw two eclipses of 0.26 mag, 729.95 days apart; the 56.15 days (13 turns) came only from lining up the fade, and at it the fade fell 10 hours past the eclipse. Gaia's orbit (104.36 ± 0.15 days, eccentricity 0.41 ± 0.10, 89° to the sky) has 7 turns: one line-up falls on both of TESS's eclipses (2.4 and 3.0 days off, error 3.9) and the other on the fade (2.0 days off, error 3.4), 24.5 days later in a turn of 104.28. The fade, 0.15 mag in G, is the shallower eclipse. TESS watched no other time either eclipse was due at this period, so nothing contradicts it and nothing but the orbit confirms it: level "orbit", as weak as one by the orbit alone, until the next eclipse is seen.
- **2240677982990979328: not explained, until the light as measured was read (below).** Eclipses of 0.37 mag every 116.566 days in TESS, found without the fade; Gaia's fade of 0.155 mag, in all its colours, is 13 days from one. TESS watched the fade's place round the period for 84 hours on other turns and saw nothing (0.0007 mag) in the light with slow changes taken out, which had taken out the eclipse there too.
- **1861222084858776576: not explained.** Eclipses of 0.06 mag every 3.267 days; the fade, 0.124 mag, falls 15 hours from one, where TESS (269 hours) and Gaia (24 measurements) saw the star normal on other turns. TESS's light, the eclipses taken away, has a stretch of about a day and a half, 24 to 26 July 2021, fainter than five times its hourly noise (which is very low, 0.0002 mag): it is in the light as measured only (0.066 mag), not in the light with slow changes taken out (0.002), and starts the sector, where TESS's scattered light is worst, so it is most likely not the star's. *(Corrected 23 December 2026: it does not start the sector, which opens with half a day of normal light; it is a flat-bottomed dip of 0.067 mag and 1.21 days with no rise in the background, at the crossing of Gaia's 604-day orbit, and most likely the third star's eclipse; see the entry on this star under 22 December's fades in the ground's measurements.)*
- **3105999475209153408: possible, the fade in a second kind of eclipse whose pixels are unsure.** Eclipses of 0.32 to 0.38 mag every 10.090 days; the fade, 0.041 mag, 85 hours from one. Folded on the period, TESS's light has a second eclipse of 0.028 mag (about 0.033 put back by the star's own share), 7 hours long, 0.628 of the way round, on 7 of the 8 turns watched, and Gaia's fade, 0.639 round, is in it. The period search had passed it over, being under a quarter as deep as the first; timing now looks for a second kind in the folded light (below). Its pixels leave the star and two neighbours, so the grade stays "possible" with TESS's word beside it.
- **2173856572572222080: not explained.** A real eclipsing pair of 0.952 days that Gaia sees too, at 0.03 to 0.05 mag where it should be. On 27 March 2017 Gaia saw it 0.10 then 0.075 mag faint, in blue and red light alike, 6.2 and 4.5 hours before an eclipse, where none is due (the next measurement, in the eclipse, as deep as the eclipse makes it); its 38 neighbours measured then were steady. TESS, 4,284 hours over eight sectors with the eclipses taken away, has no other dip, and a 0.1 mag dip would show through its neighbours' light. So the pair does not explain it; it is among the not explained, with its colours supported by all bands.

**Four blind spots in TESS's search, mended** (21 December 2026, evening). The 71 provisional with TESS dips were gone through for why their dips gave no period:
- *Each dip by its own length.* The search let every dip fall a quarter of the dips' middle length from a period. Two dips run together make one long dip whose middle is less sure: 2004179800744477568's four of 9 to 35 hours among fifty of 4 ruled out its 3.1533 days, which 62 eclipses seen and one normal of 72 bear out. Each dip now has a quarter of its own length.
- *Two kinds alike in depth, parted by their place round the orbit* (`by_place`). Where the depths part no two kinds, the dips at the fade's place and those together at one other place are tried as two kinds, each kind a quarter of the dips and the fade or more (fewer lines up at some period by chance: one star had 19,134 ways). 1918111370531708544's eclipses of 0.6 mag came two in a row, 11.56 days apart, with the star normal 11.4 days either side: its period is 34.1088 days (timed, ± 0.00004), and the 11.369 a survey gave is a third of it, the two kinds being a third of the way round from each other.
- *Eclipses in the light as measured only* (`steady` in `tools/gaia_tess.py`, `tools/gaia_tess_raw.py`). A dip counted only if the light with slow changes taken out had it too, and that takes out eclipses of ten hours and more: 1972169512563266560's of 0.20 mag for 40 hours, twice, were gone from it. A dip in the light as measured only now counts where the light is level and quiet either side and is seen coming back on both sides before any pause of 4 hours or more (2173856572572222080's 0.09 mag for 9 hours, still low when TESS paused to send its data home, is set aside). 51 of 2,007 such dips count.
- *Timing a deep eclipse.* The hours a dip was five errors down undercount a deep eclipse, so timing chose eclipses by too short a length, and a pause just before one left it no light before. Where fewer than two are left, it tries 1.6 times longer, choosing by that length however short the fit makes it.

What changed, each through timing, the pixels and the grades:
- **2240677982990979328: eclipses in TESS.** A second kind, 0.16 mag and 19 hours, 13.1 days after each deep one (0.113 of the way round), five times in TESS's light as measured; Gaia's fade is in one.
- **1918111370531708544: eclipses in TESS** at 34.1088 days, the fade in the kind 11.56 days after the other; the pixels say the star's own.
- **2054562103578195456: eclipses in TESS** at 35.797 days: two kinds, 0.44 and 0.33 mag, about 14 days apart; the fade in the shallower.
- **2030984210609775616: eclipses in TESS** at 42.818 days, two kinds alike in depth; the survey's 5.353 days is an eighth of it, and TESS saw the star normal on most turns of that.
- **1980297033798257280: eclipses in TESS** at 42.998 days, from eclipses of 0.12 mag and 10 hours that only the light as measured has.
- **139313006619268608: eclipses in TESS** at 27.104 days.
- **2167162161669967360: not explained** (was "orbit"). TESS's eclipses, found without the fade, come every 134.43 days, 0.135 mag; Gaia's fade, 0.30 mag, is 57 days from one, and TESS watched that place round the period on other turns and saw nothing.
- **1972169512563266560: open.** Eclipses of 0.20 mag and 40 hours, G 9.4; TESS's two (2019, 2024) are 14 turns of 132.1652 days apart, and ASAS-SN's four faint measurements, the latest 2 December 2026, fall in eclipses that period foretells. Gaia's fade of 2015, 0.195 then 0.145 mag, the full depth then coming back, is 1.1 to 1.3 days after one: a day late. Gaia's times are good to seconds, so the eclipses come early or late by about a day, as a third star pulling on a pair of 132 days can make them. The search finds no period, for none that is steady has all three; it stays "possible". *Gaia DR4 rows read 23 December 2026, after the work above; looked at, not tested:* Gaia DR4 fits its path on the sky as accelerating, with a change of acceleration too (nss_acceleration_astro, JerkColour, significance 24.3, goodness of fit 12.2): something beyond its 132-day orbit pulls on it, as a third star that moves its eclipses by a day would. The fit is rough, so this is a lead, not a measurement of the third star.

Read again, 56 stars with sectors TESS covered but no light curve measured got none: MIT has made none yet for those sectors.

**Whose eclipse, tested** (`tools/gaia_tess_inject.py`, `tess_inject.json`, 21 December 2026). The pixel check takes a star's image in TESS as round. For the 50 stars it calls the star itself, eclipses were put into their own cutouts, in the two sectors last used, drawn with TESS's measured image of a star at that place on the chip (the published models, read with the TESS_PRF package), at times a part of the way round the orbit where no real eclipse is, losing the light the real eclipses lose; first in the star, then in each neighbour within 3 pixels (no more than 90% of its own light). Put in the star, it was named, and named alone, in all 67 tries. Put in a neighbour (396 tries), the star was named alone, wrongly, 4 times: 3 of 70 with the neighbour under half a pixel away, 1 of 141 from half a pixel to one, none of 185 farther. The neighbour itself was among those that could be it in 41 of 70, 97 of 141, 127 of 152 and 33 of 33 by distance. The four wrong calls are in two stars, 2042828557858711936 and 2060529737310337536, with the neighbour 0.08 to 0.6 pixels away and losing the most allowed, 90% of its light: there the place cannot part them, and the brightness test, which allows 110%, is within its own error. In the real eclipses those neighbours would have to lose 1.9 to 2.3 and 10 to 32 times all their light, so the two calls stand. So a star called itself is wrong in about 1% of such cases, all where a neighbour under a pixel away could give the light; beyond a pixel, never in these tries.

**Gaia's dated velocities of the unexplained** (21 December 2026). Of the 33 short fades of 0.08 mag or more left not explained, 30 have velocities from Gaia DR4 (EPOCH_PARAMETERS_RVS_SINGLE, read by DataLink into `crossing/`); 3 have none valid. Most swing by more than their errors. For 16 that swing most, a period was sought in the velocities (Lomb-Scargle, 0.5 to 1,500 days) and a round orbit fitted, whose conjunctions are where eclipses would be. Three have a period that is unlikely by chance with the deepest fade near a conjunction: 1820911068012128000 (5.015 days, false-alarm chance 5e-8, the 0.17 mag fade 0.014 of half a turn from one), 4568363684044381312 (1.269 days, 0.038) and 4517944066553704064 (21.52 days, 0.075). TESS rules all three out: folded at those periods its light dips by no more than 0.001, 0.003 and nothing in 68 days of light made from its images, where 0.1 mag or more would show. A swing that is not an eclipsing orbit (spots, a companion out of line) and a chance phase. So the velocities explain none of them.

**Infrared** (`tools/gaia_fades_infrared.py`, `infrared.json`, 21 December 2026). Dust that dims a star may shine at 3 to 22 microns. Of the same 33, AllWISE measures W3 well for 23, and 3 have W1-W3 over 0.3, against 9.5% of the 199 eclipsing pairs among the same fades (2.2 expected): the unexplained are not redder in the infrared as a group. Of the three, 2068318948239115008, the young star SIMBAD has in NGC 6910, has W1-W3 3.76 and W1-W2 0.64, a disk's colours, but AllWISE flags its W3 and W4 as touched by a bright star's diffraction spikes and W2 by a halo, so it was looked at again in NEOWISE's twice-yearly visits (IRSA's neowiser_p1bs_psd, 407 exposures, 2014 to 2024, nearly all unflagged): W1-W2 is 0.67 to 0.81 in all 21 visits, and W1 has dimmed by about 0.15 mag over the ten years. A star of its colour in Gaia gives about 0 there, and the cluster's reddening hardly changes W1-W2, so the star has hot dust or gas of its own: most likely the disk of a Be or Herbig Be star, which do fade now and then. Its fades are then an ordinary kind of thing, the disk's, though not shown to be; it stays not explained until that is shown, by a spectrum with emission lines or a disk's dips repeating. Gaia DR3's own low-resolution spectrum points the same way: its H-alpha has a width of 0.014 nm against 0.28 nm of absorption expected for the star alone (`astrophysical_parameters`, `ew_espels_halpha` and `_model`), nearly filled in, as emission would; Gaia gave it no emission-line class. 2056352761339940608 has 0.45, clean, a little for its colour (BP-RP 1.5), but in NEOWISE's 21 visits W1-W2 is -0.05 to 0.04, a bare star's, so there is no hot dust, and at 12 microns alone the excess may be the Cygnus nebula's own glow round it (it is a reddened A star, about 2 kpc away, at RA 306.9, Dec +34.8); 187005388627725952 0.33 with W1 and W2 flagged, and its fade likely a fault.

**H-alpha in Gaia's spectra** (DR3 `astrophysical_parameters`: the measured width against the model's for the star alone). Of 31 of the 33 measured, 4 are filled in more than 95% of the 298 eclipsing pairs among the same fades are (1.6 expected): 2068318948239115008 most (0.27 nm), then 1459096705094687872 (whose fade is likely a fault), 2056352761339940608 and 2213662810498997120. Alone it says little; with the infrared above it points only at 2068318948239115008.

**A century of plates** (`tools/gaia_fades_plates.py`, `plates.json`, Harvard's DASCH DR7 through its public web API, 21 December 2026). Tabby's star's fading over the last century was first claimed from these plates. Of the same 33, 30 have plates kept (a calibrated magnitude, not rejected, the plate's limit 0.75 mag or more fainter than the star), 25 of them with ten or more in at least two decades, from about 1890 to 1990; 4533195770280160768, 541445365706540288 and 2213662810498997120 have 0 to 5. None fades over the century: from the first decade to the last they change by -0.25 to +0.24 mag, within what different plate series give, save 2135687885400255872 (G 8.6), 1.1 mag brighter by the last decade than the first. That is the plate series and not the star: the 1890s rest on series i, which reads 9.85 throughout, while the two series with most plates (ac and ai, 2,583 plates, 1899 to 1958) agree within 0.15 from start to end, and series that disagree (rl 9.23, dnb 8.66) do so all the time they run; so bright a star is at the end of the plates' range. Single faint plates, 4 or more scatters below the star, are few (0 to 33 a star, the eclipsing pair 1861222084858776576 among the 8), and each is a lead only: one plate is never a fade.

**Others' light curves of the stars that rest on ours** (`tools/gaia_tess_others.py`, `tess_others.json`, 21 December 2026). Five stars timed from TESS have their light only from this project's sums of the images round them, neighbours and all. MAST has other teams' light curves of each, made other ways (TGLC fits every Gaia star's image; CDIPS, TESS-SPOC and QLP use apertures of their own; eleanor models the image), and each was folded on our timing. All four graded eclipses in TESS are borne out: 2023476195457529984 (ours 0.170 deep; QLP, CDIPS and TESS-SPOC 0.138 to 0.164 in all their sectors), 2001993868526631680, HD 215323 (ours 0.268; 0.182 to 0.228), 3331393517745132416 (ours 0.052; QLP, eleanor and TGLC 0.048 to 0.070, TGLC removing the neighbours' light) and 2013159546557433344 (ours 0.141; TESS-SPOC 0.144 and QLP 0.100 in two sectors, while one QLP sector covering an eclipse shows nothing, 0.001 ± 0.0004: a sector to look at). 2163449213987812480, not explained, has CDIPS's alone: 0.097 ± 0.031 in one sector, too noisy to settle, and one sector at 0.92, a fault.

**Chance.** With Gaia's fade put at 100 made-up times, a settled period is still found 1 to 4 times for six of the stars, so the fade agrees with TESS's dips by more than luck. For 4281050197511817472 it is 89 times and for 3326962760761583360 22: there the fade says little, and the period rests on TESS's own 3 and 28 eclipses.

In 13 others TESS caught only one dip, and up to 75 periods are left; a star with a single dip is not explained by it. 4265299246840911616, with four dips of 0.35 to 0.43 about 3.3 days apart, has two periods left, and half the light there is a neighbour's. For eight no period is left. 518535803993772288 eclipses every 15.97 days all the same, and Gaia's fade is not
one of those eclipses; 541445365706540288 dipped by 0.49 mag twice, 525 days apart, five times as deep as in Gaia. The search takes eclipses of one kind only, so an uneven orbit escapes it. Those two have been looked at again below the table.

## Two that fade without a period

329 of the 456 have enough measurements in both ASAS-SN and ZTF to ask whether the two see the same slow changes. In four they do, by more than 0.04 mag. Two are cool and change little (518535803993772288, 3146212188845908864). The others:

**2068318948239115008: clumps of dust round a young star.** G 12.6, 7,800 K, in Cygnus. It wanders by about 0.1 mag, and now and then dips for days to weeks: to 0.56 mag in August 2018, 0.3 in October and November 2018, 0.34 in August 2021 and 0.35 in
May 2023, in ASAS-SN and ZTF alike. No period fits. In the dips blue falls 1.6 times as far as red in Gaia (0.40 against 0.20 mag at the deepest), as dust makes it. It is far too bright at 12 micrometres (W1 − W3 = 3.8), so there is
warm dust about it, and a search for young stars (J/A+A/638/A21) gives it 89%. Stars that do this are known as UX Orionis stars. It is not in VSX, so the dips may be unrecorded; SIMBAD has not answered for it.
Of all the stars here it behaves most like Tabby's, for a reason that is understood.

**2056352761339940608: one slow fade of two to three years.** G 13.6. From autumn 2019 to the middle of 2020 it lost 0.10 to 0.15 mag, and was back by about 2022, in Gaia, ASAS-SN and ZTF. Green and red light fell nearly alike (0.13 and 0.11).
Gaia makes it a hot star, 12,700 K, so an edge-on disc of gas is the likeliest cause, as for the hot stars above. It also has single short dips of about 0.15 mag, in August 2017 in Gaia and July 2024 in both others, which may be eclipses. *The short dips are eclipses of a pair, 22 December 2026.* TESS saw two, of 0.156 mag lasting 19 hours (sector 75, MJD 60351.35) and 0.143 mag lasting 20 hours (sector 81, MJD 60520.5); ZTF measured the second at the same hours, 0.14 mag faint. They are 169.15 days apart, and Gaia's fade of August 2017 (MJD 57983.68) lies 14 such turns before the first, which a period of 169.12 days fits to within 20 minutes; that period was found by hand, with the fade among the three. TESS times the two at 169.1452 +- 0.0038 days, 21.4 hours long, and its pixels put both on the star itself (`gaia_tess_times.py`, `gaia_tess_pixels.py`, with the period added to BY_HAND). Graded by the one test (`gaia_fades_confidence.py`): eclipses in TESS, period fitted with the fade, a joint fit and not an independent test; from the ground, ASAS-SN alone sees it, at three times the period (507.36 days), on eclipses it measured that were not used. So the short fades are a B star's eclipses by a companion every 169 days, if the period is not a fraction of that; the slow fade of 2019 to 2022 is not explained by them and stays open. The next eclipses, by this period: about 10 May 2027 and 26 October 2027. *Gaia DR4's orbit tables, read 23 December 2026 after the work above, looked at and not tested:* DR4 fits the star's light centre with an orbit of 167.6 ± 0.8 days (nss_two_body_orbit, Orbital, significance 10.9, goodness of fit 4.0), inclination 91 ± 6° (edge-on, as eclipses need), eccentricity 0.22 ± 0.21, 0.131 mas; within two of Gaia's errors of TESS's 169.145 days, and fitted without the eclipses, so Gaia's motion and TESS's eclipses agree on the pair's orbit. nss_masses gives the star 3.6 Suns (3.3 to 3.8), as for a hot star, and the companion 0.97 Suns at least. DR4 also resolves a neighbour 2.06 arcseconds away (nss_resolved_pair, 2056352761331652224), G 20.0, 6.4 mag fainter: a third of a per cent of the light, too little to make the slow fade.

## 2060571037709464064: an eclipsing pair of three years

A red star of G 13.7 in Cygnus, with one short fade in Gaia. ASAS-SN and ZTF show more, and they fall into two eclipses in each orbit (20 December 2026):

| | First eclipse | Second eclipse |
|---|---|---|
| Middle, MJD | 58764.72 ± 0.10 | 59190.90 ± 0.10 |
| Depth | 0.18 mag | 0.21 mag |
| Length | 9.1 days | 10.3 days |
| Passes measured | 2016, 2019, 2022, 2025 | 2020, 2023, and the start of one in October 2026 |
| Next | about 7 August 2028 | about 7 October 2029 |

**The period is 1,075.17 ± 0.08 days.** The eclipses are 426 days apart and not 538, so the orbit is not round. Both have a flat floor, as when one star passes wholly in front of or behind the other.
Gaia found the same orbit from the star's movement on the sky: 1,091 ± 7 days, seen edge-on (91.4 ± 1.3 degrees). That did not go into the fit of the eclipses.

Gaia's orbit alone made this one of the strongest cases for a dark companion. An eclipse of each star by the other means both shine, so it is not one. Its velocities run from 40 to 200 km/s, where their errors are about 6, and follow no orbit of three years. (Two more that Gaia rejects are left out, 20 December 2026.)
That is not explained; a close pair within the wide one would do it, and so would faulty velocities.

**The velocities are faulty, not an inner pair** (21 December 2026). Three times Gaia measured it twice within hours, and the velocity moved 80 km/s in 2 hours (MJD 58469.11 and 58469.19: 58 and 138 km/s), 46 in 4 hours and 26 in 1.7 hours; the best round orbit at any period from a day to 800 still leaves chi squared 420 for 23 velocities. Eclipses of 9 to 10 days in a 1,075-day orbit need the two stars to be some 45 Suns across together, so the red star whose lines Gaia measures is a giant, and a giant's lines cannot move that fast. Gaia gives several of these passes a high chance of being outliers (0.6 to 0.86), and none is flagged as double-lined. A likely cause: Gaia DR3 has a star 5.4 arcseconds away, 2.4 mag fainter in red light (about a tenth of the light), and another at 9.9; when Gaia scans along the line between them, the neighbour falls in the spectrograph's window, its spectrum moved in wavelength by the distance, on those passes alone. Each pass's flux is measured only to about 10%, so it cannot show a tenth more light, and the flux does not follow the velocities (rank correlation -0.30, p 0.17). The orbit stands on the eclipses and Gaia's path on the sky; its velocities say nothing either way.

It is not in VSX, nor in Gaia's or ZTF's lists of eclipsing pairs. SIMBAD has nothing within 5 arcseconds of it. ASAS-SN also has single faint nights outside the eclipses, up to 0.25 mag. ZTF measured it within two days of ten of them and saw nothing, so those are ASAS-SN's faults. The seven since December 2025 have no ZTF measurement beside them.

*Gaia DR4's non-single-star tables for every star named here* (23 December 2026) are read into one table, [gaia-dr4-solutions.md](gaia-dr4-solutions.md): 171 of the 320 stars the docs name have an orbit, an accelerating path, a velocity trend or a resolved neighbour there. A reading, not a test; each star's row is read before it is written up.

## Next

- ~~The 29 short fades not searched yet wait for ASAS-SN, which gives 500 answers a day.~~ *Done 21 December 2026: all 485 are searched.*
- The 65 short fades with no explanation that all bands support are looked at one by one, the 23 of 0.08 mag or more first. What could settle each is asked in this order: TESS, the images round it (a neighbour's light), NEOWISE, Gaia's velocities and spectra by date, and old plates.
  How interesting a star is and how easy it is to watch are noted apart.
- **The 351 stars whose every fade Gaia measured only once** (`tools/gaia_fades_single.py`). 291 of them have two such fades or more. Each is looked for in ZTF and ASAS-SN at the same moment, and what is seen makes the queue. What is nearest the moment decides: a measurement within two hours that is faint, with none then normal, is "seen"; one then that is normal is "not seen", whatever comes later; faint ones within a day but none within two hours are "faint within a day": the star varies then, but it is not shown to be the same fade. (Until 21 December two faint ones within a day were taken as seen, even against a normal one an hour from Gaia's.) *Done 21 December 2026:* **14 were seen faint by another survey at the same moment**, the deepest 397774517766512896 (0.25 mag), 2046896544722595712 (0.17) and 3118192234525408896 (0.16); 15 were faint in another survey within a day but not at the moment; 11 were watched and not seen; 41 are likely faults; for 270 no other survey measured the star then, 229 of those supported by all of Gaia's bands. The 14, timed from the fade the other survey saw (`python tools/gaia_fades_period.py single`, `periods_single.json`): **10 have a period** from the search, among them 397774517766512896 (36.79 days), 2046896544722595712 (8.468) and 3326170214741239808 (72.8), and **4 have none**: 3118192234525408896 (0.16 mag), 2081538690082997504 (0.08), 493395333185154048 (0.07) and 1134033479686324480 (0.06). *Graded 21 December 2026, evening* (`python tools/gaia_fades_confidence.py single`, `confidence_single.json`: the test the 485 have, every survey's measurements within 0.3 days of the fade left out, the other survey's at the same moment among them): of the 10 with a period, **7 repeat**, each in two surveys or three alone: 2046896544722595712 (8.468 days), 2006440602803792512 (5.414), 671116819282372608 (4.413), 3326170214741239808 (72.80), 411985739923034240 (6.383), 3336971408951378048 (3.302) and 397774517766512896, at 73.58 days, twice the search's 36.79 (every other eclipse was missing); 2012485099249239680 rests on one survey (33.31) and 465549514020990848 and 375815208974020992 are only possible. The search had also timed 16 stars under the earlier rule for "seen", now faint within a day (15) or not seen (1): their periods are timed from Gaia's own fade all the same, and 7 repeat (420649925908218112, 41.11 days; 518711760212746880, 14.66; 1762859675854228480, 15.67; 1983511833986382592, 1.484; 2052963585465907968, 274.6; 3343665441901915264, 3.258; 3384028994792018688, 28.51), 1958545463968392320 rests on one survey (151.9), two are possible and six have no period. The ten with no period were then searched for dips at any phase (`python tools/gaia_fades_dips.py single`, `dips_single.json`) and graded again: 493395333185154048, seen at the moment, **repeats** at 4.5113 days (ZTF finds half of it, 2.2556, ASAS-SN the whole); 1543190962161171200 eclipses every 33.077 days in both surveys, but 73 of the 105 good measurements at the fade's place round it are normal, so the pair's eclipses miss Gaia's fade and it stays only possible; 1997080116708890752 has 25.86 days in ASAS-SN alone, possible. So of Gaia's once-measured fades, **15 are eclipses of pairs** (8 of the 14 seen at the moment). Seven have no period from any search: 3118192234525408896 (0.16 mag), 2081538690082997504 and 1134033479686324480 among those seen at the moment, and they join the short fades looked at one by one. **The 229 that no other survey measured at the time,** all of Gaia's bands supporting the fade, were searched for dips at any phase in ASAS-SN and ZTF (`python tools/gaia_fades_dips.py alone`, `dips_alone.json`) and graded with the deepest of Gaia's fades as the time (`python tools/gaia_fades_confidence.py alone`, `confidence_alone.json`): 124 have a period; at it **88 repeat**, the fade in an eclipse that two or three surveys each see, 10 rest on one survey, 26 are only possible, and 105 have none. The control (`alone moved`, `confidence_alone_moved.json`) puts each fade 3 to 50 days from where it was: then 4 repeat and 2 rest on one survey, so about 84 of the 88 are eclipsing pairs whose eclipse Gaia caught, and some 4 are luck, which ones not known. Gaia's own fade stays in its series in the control, which can only help a moved fade, so the luck is if anything overcounted. **TESS bears the 88 out** (steps 9 to 11 for them by name, 21 December 2026): TESS watched 81 and saw dips in all 81; its own search, with Gaia's fade, settled a period for 65 and timed 66. Every one of the 66 agrees with the ground's period: 60 the same (to a few parts in ten thousand), 4 half or double it (two eclipses alike, or not), and 2 a third of it (42.23 and 12.22 days, TESS 14.08 and 4.07). So these 66 once-measured fades are eclipses of pairs, as the grades said, and the few the control puts down to luck are among the 22 TESS did not time. *Light from TESS's images for the last 9 stars it watched with no light curve, 22 December 2026* (`python tools/gaia_tess_images.py`, then `gaia_tess_period.py`, `gaia_tess_times.py` and `gaia_tess_pixels.py` for those with dips): 7 show dips and 5 have a settled period, all five among the 88 above. Four agree with the ground's period (2013194559134931712, 5.79451 days; 2073419690078393728, 6.9152; 2039353177705422336, 3.8107; 323671419782282240, 11.7074) and 3425407323900266112 is a third of it (TESS 15.0352, the ground 45.103, which missed two eclipses of three). The pixels put the eclipses on the star itself for four; for 2013194559134931712 two sectors of four do and two do not (the missing light 0.37 to 0.42 pixels off, no neighbour fitting), so its eclipses may be partly a neighbour's. 1826842250349382784 (the companion star) and 1765870516646579968 have dips but no settled period, 3681631951653852672 and 4493000339578196736 none. So of the 88, 71 are now timed by TESS, every one agreeing with the ground. *Which of the 88 are already listed, 22 December 2026* (`python tools/gaia_known.py all`, `known.json`): 28 are in a list of eclipsing pairs that was checked (Kostov and others 2025, checked, 8; IJspeert and others 2024, OBAF pairs, 20); 1933605413513902208 is a detached pair in ATLAS (Heinze 2018); 51 are only in Kostov's unchecked list of 900,000 stars a program thought might eclipse; 2 only in ATLAS, as 'dubious' (3681631951653852672, 4493000339578196736); and 6 are in none of these lists: 1821669559232536832, 2015657121578279168 (a member of NGC 7654), 1758643972178692096, 1981451383563421312, 3104794032506396672 and 1891377741734339200. None is in VSX, ZTF's periodic catalogue or the catalogue of cataclysmic stars. 426760186902969472 is named an RR Lyrae star of 0.3597 days in Gaia's match with known variables (Gavras 2023, from Pan-STARRS), and is in Kostov's unchecked list. SIMBAD did not answer for any of them, and VizieR's list of every table holding the star was cut short for 27. Not being in these lists does not make a pair new: they are eclipsing pairs whose eclipse Gaia caught, 59 of them with no checked label in the lists searched. *The six in none of those lists, one by one, 22 December 2026* (TESS's timing `tess_times.json`, its pixels `tess_pixels.json`, run for these by name; the ground's period `confidence_alone.json`): 1821669559232536832 (G 12.0) eclipses every 5.70376 days, 0.17 to 0.19 mag deep in TESS with a second kind of 0.02, 11 eclipses timed; 1758643972178692096 (G 12.7) every 4.75188 days, 0.066 and 0.029, 7; 3104794032506396672 (G 13.8) every 10.8792 days, 0.063, 2 eclipses timed; 1891377741734339200 (G 13.6) every 33.9253 days, 0.155, 2. For these four the pixels say the star itself. 1981451383563421312 (G 13.9, 12.2903 days, 0.048, 11) could be it or 1981451383547897088 beside it, so whose eclipses they are is not settled. 2015657121578279168 (G 13.8, in NGC 7654) repeats at 12.951 days on the ground, but only 32% of the light in its TESS pixel is its own and TESS timed none. So four are eclipsing pairs, on the star itself, that none of the lists searched holds (SIMBAD could not be asked); not being listed does not make them new, and VSX takes submissions only from an account. *The other 141 of the 229, put to TESS, 23 December 2026* (`python tools/gaia_fades_alone_tess.py run`, `alone_tess.json`; the test committed before any of their TESS light was read, c9d7f2e): the 10 that rest on one survey, 26 only possible and 105 with no period on the ground, through TESS's steps 9 to 12 by name and judged by step 13's rule unchanged, Gaia's deepest fade the time. **46 are explained**: TESS's eclipses are the star's own by its pixels, the period found without the fade, and the fade falls in one and is no deeper than one can make it (30 of the 105 with no period on the ground, 13 of the 26 possible, 3 of the 10 on one survey). The control, each fade moved 3 to 50 days, has 2 explained, so about 44 of the 46 are eclipses of pairs Gaia caught, which 2 are luck not known. 4 more are joint fits (the period found only with the fade among its eclipses: not a test). 8 are not explained: for 5, TESS's eclipses may be a neighbour's by the pixels (1937334647716848512, 2180487143082696448, 3421793748870944640, 412778075488492160, 527748337044564736); for 3 the star's own eclipses do not account for the fade: 2026846232944868480's fade (0.058 mag) falls 4.3 hours outside its 1.3294-day eclipses, and 2027363583216175232's and 4280178967687009536's (0.063 and 0.058) are about five times deeper than their own eclipses, 1.1249 and 2.3952 days, can make them (0.011 and 0.012). 83 are not timed: one has no TESS light, 70 have dips but no period TESS's search settled and timed, and 12 no dip. *The 149 not explained, asked of TESS again, 23 December 2026* (`gaia_tess.py again` for each, then steps 10 to 13 by name): TESS's sectors since were read and the grades worked out again; none of the 149 is explained by them, and the count of the not explained stays 149 of 529. *The three once-measured fades whose own eclipses do not explain them, asked of every VizieR table again, 23 December 2026* (`gaia_known.py all`, `known.json`; SIMBAD gave no answer for any): 2026846232944868480 (TIC 12946101) and 4280178967687009536 (TIC 110523252) are in the TESS Ten Thousand eclipsing-binary catalogue (Kostov et al. 2025, J/ApJS/279/50/table2), with no period in its table3, and in no other variable-star table; 2027363583216175232 is in 4 tables, none of variability. So two are known eclipsing binaries, which their TESS eclipses already said; that the Gaia fade lies outside their eclipses is not explained by the listing. *Grades worked out again under corrected rules, 23 December 2026* (60d89c2, 77d5792; the records before kept as `*_before_grading_fix.json`): (1) TESS no longer explains a fade where its timing at Gaia's dates is too loose, its three errors either side widening the eclipse by more than its length (each record now gives the chance of an eclipse then, the eclipse's own share of the orbit, and the widening); (2) one survey with 3 or more good measurements in mid-eclipse, over 30% of them normal, contradicts a period by itself, where before only the surveys pooled could; (3) a colour verdict where blue and red pass only together is 'joint colour support', and each fade's own colours are kept beside the whole light curve's; (4) a survey that does not answer is named in the record and asked again on the next run. Of the 529: 6 changed. 454632085111110912, 2048658241539115776 and 571217357446200960 from repeating to possible, 3428961529595517824 and 2005356140746583424 from repeating to one survey (one survey contradicts each), and 4281050197511817472 from eclipses in TESS to not explained (timing too loose): **150 of 529 not explained**. No colour verdict changed (none rested on two weak bands alone); each fade by itself differs from its whole light curve for 30 stars, and 187005388627725952 and 1820912034431143552, not explained, are 'likely artefact' by the whole curve but supported in every band by their fade alone (shares 0.99 ± 0.02 and 0.67 ± 0.04 of G's). Of the fades Gaia measured once that no other survey measured: 4 more not repeating (426760186902969472, 529151416959076608, 1856281944758569344, 243078420061155200), so 145 put to TESS: 47 explained, against a control now of 0 (2 before), 4 joint fits, 85 not timed, 9 not explained, 4501864430523418624 newly so (two TESS eclipses timed, the timing at Gaia's date wider than the eclipse). The fades seen by another survey: none changed.
- The 34 inconclusive ones need Gaia's measurements detector by detector, to tell dust from a fault.
  *Done another way, 22 December 2026* (`tools/gaia_fades_flags.py`, `flags.json`). DR4 publishes no measurement detector by detector, but for every pass of a star it studied for variability it says which of the nine G detectors, and whether blue and red, its own processing kept (VariEpochFlags); a pass whose detectors disagree, as in a fault, loses some. Of the fades the colours support (466 stars), 0.851 of the G detectors were kept on the fade's passes and 0.855 on the star's others, and 2.3% of fade passes kept under 60%: a real fade is kept like any pass. Of the 46 the colours leave inconclusive, 0.689 against 0.860, and 22.5% of fade passes kept under 60%. The 12 of the 46 already explained (8 repeating, 1 eclipsing in TESS, 2 possible, 1 in one survey) were all kept like the star's other passes; the 34 not explained split in half. 17 had their detectors largely set aside on the fade's own passes (kept 0.15 lower than on the others, or half the fade's passes under 60%), and are most likely faults: 1866247991173963648, 1965462869580173056, 3128568944231815424, 1942587049123904384, 2076763167488406784, 1833100704917318016, 1852280688801246592, 2045230376614113408, 2228109087616819200, 4475729417088301440, 416940276750397696, 1856141761324154752, 1929179776131554304, 4580502189337402752, 1872409997937433344, 911498266163448448 and 3372862217261841792. 17 were kept like any pass, 2068318948239115008 among them, and stay inconclusive by their colours but not faulted by Gaia's own processing. A star's light following the scan angle (SpuriousSignal, over 5 errors) is rare in every group (1 of 44 inconclusive, 7 of 445 supported), so it tells nothing here; light following the image's fit (|correlation| over 0.3) is more common among the inconclusive (26%, against 10%), as blending would make. Grades are not changed by this; it is one more sign, not a test fixed before.
  *Blending, the same day* (`tools/gaia_fades_environment.py`, `environment.json`). Gaia counts, for every star, the passes whose image it found to have more than one peak (AllSourceAstrometry). Stars with over a tenth of their passes so: of the fades the colours support, 1.1% (5 of 466); of the likely artefacts, 47% (7 of 15); both of the two in one colour alone; of the inconclusive kept like any pass, 3 of 29; of the 17 set aside, none. So the colours' artefacts are mostly close double stars, and the 17 set aside are faults of another kind, with no second star in the image. Gaia searched its leftover images about only 20 of the 529 stars (GaiaSourceEnvironment; its row marked matched_to_parent is the star itself, and its distances are in milliarcseconds). Of them, six still not explained have a companion of near the star's brightness within an arcsecond: 2663223874955345152 (0.09 mag fainter, 0.87 arcseconds), 2581313351062249344 (0.31, 0.82), 1826842250349382784 (0.55, 0.35), 2135687885400255872 (0.99, 0.91), 417782743177346560 (0.66, 0.90) and 3380101745413607936 (0.51, 0.91). A companion so close falls in and out of Gaia's window with the scan, which can make a fade; of the six only 1826842250349382784's light follows the scan angle in SpuriousSignal (8.7 errors, where the stars' median is 2.3). Whether the others' fades fell on passes that cut the companion out needs each pass's scan angle, which DR4 gives only through its scan law.
  *The scan angle of every pass* (`tools/gaia_fades_scan.py`, `scan.json`, from DR4's commanded scan law, its angle the position angle of the along-scan direction, north 0, as Gaia's documentation gives it). In five of the six the fade passes put the companion nearer along the scan than most passes do: 0.28 to 0.53 arcseconds, at the edge of the window (12 samples of 59 milliarcseconds for most stars), where on most passes it lies 0.7 to 0.9, clear outside. A companion at a window's edge is what a fit for one star handles worst, and the star then reads fainter. Counted by visit (passes come in pairs with near the same angle), each star's fade visits fall so far toward that end by chance 4 to 21 times in 100 (3380101745413607936 0.04, 2135687885400255872 0.05, 417782743177346560 0.14, 2581313351062249344 0.18, 2663223874955345152 0.21), together about 1 in 90; but the end was chosen after looking at the passes, so it is a lead, not a test. The sixth, 1826842250349382784, has its companion at 0.35 arcseconds, within the window on every pass, and its light follows the scan as a whole (SpuriousSignal, above). So for these six the likeliest cause of the fades is the companion in Gaia's window, not the star; a test fixed beforehand would set the same count against the other stars Gaia found a companion about.
  *The test fixed beforehand, 22 December 2026* (`tools/gaia_scan_companions.py`, committed in 45071dd before it ran; `scan_companions.json`). 400 stars picked only for having one companion 0.6 to 1.2 arcseconds away and up to a magnitude fainter (as the lead's are), G 10.5 to 14.5, none of them a fade star, from 60 of DR4's environment files in a fixed shuffle; every pass's scan angle from the scan law, read once for all (the five lead stars' fade passes come out where `gaia_fades_scan.py` put them, a check of the reading). Passes at the edge have the companion within 0.15 arcseconds of the half-window along the scan; passes outside, 0.25 or more beyond it. 340 stars have three of each. **The test fails:** the edge passes' median G less the outside passes' has a median of -0.008 mag (edge slightly brighter), one-sided Wilcoxon p 1.0, so a companion at the edge does not make such a star read faint in the usual way, and the six fades are not put down to it. Not part of the test, and found after looking: edge passes are 0.08 mag or more faint more often, 7.4% of 11,304 against 4.2% of 15,531, and in 173 stars against 123 (sign test p 0.002); in the five lead stars, 13 of 126 against 1 of 188. So the edge may add a few deep faint passes without moving the middle; that is a second lead, put to a test fixed afresh on stars not yet read (`gaia_scan_companions.py deep`, the next 60 files of the shuffle; a star's share of deep edge passes above its share of deep outside passes, more such stars than fewer, one-sided sign test p under 0.05). **It passes** (`scan_companions_deep.json`, 22 December 2026): 400 other stars, none of the first 400; of 335 counted, 161 have more of their edge passes deep than of their outside passes, 113 fewer (p 0.002); deep edge passes 7.2% of 10,851, outside 3.2% of 15,275. So a near-equal companion at the edge of Gaia's window along the scan makes deep faint passes, in stars not chosen for them. Applied as the test said: **2135687885400255872 and 2581313351062249344**, every pass of whose fades had the companion within the edge band (4 of 4 and 3 of 3), are graded "a companion in Gaia's window" (`COMPANION` in `tools/gaia_fades_confidence.py`, rerun with `tess`; nothing else moved: the short fades not explained go from 117 to 115). 417782743177346560 (8 of its 9 fade passes in the band) and 3380101745413607936 (3 of 5) are mostly so but not wholly, and stay not explained with this said; 2663223874955345152's fade passes put the companion inside the window (0.28 arcseconds along the scan, the half-window 0.53), and 1826842250349382784's is inside on every pass, which neither test covered. The five's fades stay a lead, no more.
  *The 17 kept like any pass, one by one: infrared and plates, 22 December 2026.* 2068318948239115008 is among the 33 above; the other 16 were given the same two looks (`python tools/gaia_fades_infrared.py SOURCE_ID ...`, under "named" in `infrared.json`; `python tools/gaia_fades_plates.py SOURCE_ID ...`, `plates.json`), and every VizieR table (above). AllWISE measures W3 well for 8; one has W1-W3 over 0.3, 1826819641670543104 (0.35), against 9.5% of the control (0.8 expected), and its W1 and W2 are marked as touched by a bright star's halo (cc_flags hh00), so it is no sign of dust; 2098911622335737216 has no AllWISE source within 3 arcseconds. DASCH keeps ten or more plates for 11 (29 to 248 each, 1890 to 1990); 2050594378425843584, 2095380854276293632, 2098911622335737216, 2181948153516221952 and 3444661735304090752 have 0 to 8. Nine change from the first decade to the last by -0.12 to +0.11 mag, and two have plates in one decade only. 2000048179634769280 reads 0.48 mag brighter in the 1980s than the 1910s, but that is the plate series: each series is steady within 0.11 mag from its first half to its second (rh, mc, i, md, rl, bm, ma, ir, dnb), and they differ from each other all the time they run (in the 1930s rh reads 13.67, mc 13.87, i 13.90), while the last decades rest on dnb alone (13.37). Single faint plates: one each for 1875872016441976576 (1974.9) and 2173125225547917056 (1946.9), leads only. Gaia's orbit table, asked of all 16, has none of them (their dated velocities are not yet read). So nothing here explains or singles out any of them.
  *Light beside them in the colour windows, a test fixed before it was run, 22 December 2026* (`tools/gaia_fades_neighbours.py`, committed in 50247f5 before it ran; `neighbours.json`). Gaia's blue and red windows are 3.5 by 2.1 arcseconds, so a neighbour can fall in them on some passes and not others and make a fade seen in one band only. From Gaia DR3's catalogue (through VizieR's Harvard copy; Gaia's archive was answering 503), a star has light beside it if its catalogued neighbours within 3.5 arcseconds add a tenth or more of its G light, or its BP/RP excess corrected for colour (C*, Riello and others 2021) is over 3 of its expected scatters. The groups: fades all bands support, 6 of 461; inconclusive and kept like any pass (27, the explained among them), 1; inconclusive and set aside, 0 of 17; likely artefacts, 5 of 14; one colour alone, 2 of 2. The artefacts show what the measure catches; the kept inconclusive are no more often so than the supported (one-sided Fisher p 0.33), so **the test fails: light beside the star is not what makes the kept inconclusive fades, as a group.** Each of the 17 is clear: neighbours add at most 3% of its light (1 to 9 magnitudes fainter, 2.2 to 3.3 arcseconds off), and C* is within 0.7 of its scatter. Of the stars with light beside them, the six with a near-equal companion (above) all have it (C* 76 to 195 scatters), as the companion lead would have them; so do 1820911068012128000 (a neighbour with a fifth of its light) and 4266047150892631552 among the 33. Eight stars' DR4 numbers are not in DR3 and were not read. So the 16 stay inconclusive with no cause found: not Gaia's faults by its own processing, not a neighbour by Gaia's catalogue or its colour excess, nothing in the infrared or the plates; no measurement now named would decide them.
- The French servers of SIMBAD and VizieR were down on 20 December 2026. Harvard's copies answered for part of that evening, SIMBAD's for a short time only. `tools/gaia_known.py` asks each list with a star known to be in it, and keeps what was asked, where and when. (An early lookup had used a wrong name for ASAS-SN's table, which gives an empty answer and not an error.)
  None of the best stars asked for is in VSX, ASAS-SN's list or ZTF's list of periodic variables. ZTF has 2068318948239115008 among its suspected variables, and SIMBAD has it as a young star in NGC 6910 with seven papers, not yet read. SIMBAD has no entry for 469659419765261312, 4474736351929729024 or 2228172687493835392.
  **Programs had picked out all of them in TESS before,** the four found from the images too, which are among IJspeert and others' candidates. Of the first eight: HD 192584 was listed as an eclipsing pair in 2021 with the period found here (23.715 days; IJspeert and others, checked by eye), so only its closer timing is added. 1924613916658248448, 1854638896424423680, 2164429462967689728 and 4281050197511817472 are among 900,000 stars that might eclipse, unchecked and with no periods (Kostov and others, 2025), and 2179905157832275200 is a candidate with wrong periods in IJspeert and others (2024). So are 3106148836991583232 and HD 47754, with their periods there not looked up. Of the others, 518535803993772288 is in Kostov's checked list: 15.977928 days, eclipses of 0.06 and 0.03, 0.52 of the way round. 541445365706540288 is in the unchecked one. 4265299246840911616, 4474736351929729024 and 2228172687493835392 are in neither (the sweep was cut short for 4474736351929729024). What is known of each telescope target is in [telescope-targets.md](telescope-targets.md).
  A star a server gives no answer for is asked of the other server; the search of every table reads VizieR's own word on the query too (21 December 2026). Places are Gaia's, of 2017.5; the fastest of the 122 moves 0.8 arcseconds in 17.5 years, well inside the 5 searched.
  Asked again on 20 December 2026, now reading VizieR's own word on whether a query went through and keeping every star within 5 arcseconds, nearest first: no answer changed, and no place had two stars. SIMBAD answered this time, for all 122: 41 are in it, and 469659419765261312, 4474736351929729024 and 2228172687493835392 are not. The lists added since had not been asked of every star before. They add: 2054562103578195456 (35.80 days above) and 2273739850960152832 among Kostov's unchecked stars; 1965025641912948608 (23.73 days, BD+38 4422) and 2011040856365236736 among IJspeert's candidates, the second a double star by its spectrum in SIMBAD; and 2068318948239115008 as 'dubious' in ATLAS. None of them had a period there that this work took.
  *Every table VizieR has, for the 48 that matter most, 22 December 2026* (`python tools/gaia_known.py all`, `known.json`: the 33 deep fades not explained and the inconclusive ones Gaia kept like any pass; every table with a star within 2 arcseconds, one row a table). VizieR's reply was whole for 30 and cut short for 18, so for those a list may be missing. Most of the tables hold every star of a kind (Gaia's variability, sky surveys, LAMOST's spectra, NSVS's light curves), or are classifiers' input lists in which these stars got no class: in Vioque and others' Herbig and Be list 2056352761339940608, 2167162161669967360 and 4266047150892631552 are 0.96 to 0.99 'other', and in Green and others' ellipsoidal list every one scores 0. What names a star:
  - 2068318948239115008 is VOS 321, one of Vioque and others' 128 new Herbig stars (2022, from its spectrum), a member of Collinder 419 (0.74 in Hunt and Reffert's census, 1.00 in van Groeningen and others'), a young star in ZTF's classes (ALeRCE), in two LAMOST lists of H-alpha emission, and irregular in NEOWISE (2023). It was read here as dust round a young star; that is its published kind, so its dips are a young Herbig star's, not a new kind of thing.
  - 1861222084858776576 is in Prša and others' TESS eclipsing pairs (2022): 6.5346855 days, eclipses of 0.051 and 0.042, so the 3.267 days found here is half the period, its two eclipses near equal. The eclipses were known; the fade of 0.124 mag 15 hours from one is not in that list. *Added 22 December 2026:* it is HD 334191 (BD+29 3999, G5, V 9.92), a system of three stars in Tokovinin's Multiple Star Catalog (2018, updated December 2023), and among Bashi and others' Gaia orbital and accelerated sources (2024).
  - 461846461935073024 is a member of an open cluster (Theia 1713, CWNU 1131 and OC-0262 in three lists) and in two LAMOST lists of H-alpha emission-line stars, so it may be young, and its fade dust of the same kind; that is to be read, not assumed.
  - 'Dubious' in ATLAS's variables, with ATLAS's periods and no class: 1235529638563490304 (0.50 days), 3146212188845908864 (237.9), 3444661735304090752 (379.9) and 4477377172719613312 (1.08), besides 2068318948239115008. In Kostov's unchecked list: 1235529638563490304, 1809185330553440896, 1826842250349382784, 187005388627725952, 2167162161669967360, 2213662810498997120, 4410637297932362496, 4477377172719613312, 4533195770280160768 and 461846461935073024.
  None of the 48 is in VSX, and no other table found names a kind for any of the rest; that does not make them new (18 replies were cut short, and papers are not tables).
- The papers are to be gone through for the four above before any is called new: lists of long-period eclipsing pairs and of stars with discs, and that of 2021 for the fourth.

## How deep the unexplained fades are (23 December 2026)

The 529 graded stars split into quarters by the amplitude of their Gaia G curve (light-curve's `amplitude`, half the range; light-curve
0.14.0), against their grade in fades/confidence.json:

| Quarter (amplitude, mag) | not explained | repeating | stars |
|---|---|---|---|
| shallowest (0.026 to 0.037) | 73 | 43 | 133 |
| second (0.037 to 0.055) | 26 | 82 | 132 |
| third (0.055 to 0.088) | 28 | 65 | 132 |
| deepest (0.089 to 1.467) | 23 | 67 | 132 |

Half the 150 not explained (73) are in the shallowest quarter, where 55% of stars end not explained against 17 to 21% in the others. A
shallow fade gives the period searches and the surveys less to find, so "not explained" there says first that the searches had little to
go on; the 77 in the deeper three quarters are the firmer list. Read after, not a test fixed first. In the same comparison an isolation
forest on 44 light-curve features ranked not explained above repeating with an AUC of 0.61, and Stetson's K alone 0.80; with the stars of
each quarter compared among themselves the forest still gave 0.55 to 0.84.

## Where the fades sit in Gaia DR4's own map of behaviour (23 December 2026)

`gaiadr4.vari_unsupervised` (Huijse and others) places each variable source by its light curve and spectra in a space learnt without
classes. tools/gaia_unsupervised.py read every source of it in 120 random HEALPix level-5 pixels (776,570: 52,425 placed by the bright model,
724,145 by the faint) and measured for each of our stars the mean distance to its 10 nearest in that sample, as the share of the sample
less alone, a star of ours drawn into the sample not counted as its own neighbour (the first run did, for 10 stars; two medians moved by
under 0.01). Read after, not a test fixed first. 590 of 712 asked are in the table (map.json, local):

| Stars | in the map | median share of the sample less alone | over 0.99 |
|---|---|---|---|
| repeating | 237 | 0.974 | 67 |
| not explained | 134 | 0.940 | 34 |
| eclipses in TESS | 32 | 0.982 | 13 |
| possible | 29 | 0.973 | 8 |
| orbit | 21 | 0.985 | 8 |
| one survey | 18 | 0.975 | 3 |
| Kostov and others' quadruples | 58 | 0.948 | 15 |
| Tzanidakis and others' ZTF dippers | 52 | 0.804 | 7 |
| Tabby's star | 1 | 0.755 | 0 |

All the fading stars sit in thin parts of the map, but the not explained less so than the eclipsing pairs, and the known dippers and
Tabby's star least of all: being alone in this map does not pick out stars of Tabby's kind, and does not set our not explained apart.
Their places are uncertain by 0.15 to 0.4 of a coordinate's spread (median over the coordinates), small beside the distances measured.
Nearest Tabby's star among ours, as the share of the bright sample nearer: 4294537906682562176 (possible, 0.033), the dippers
1084506523872363008 (0.071) and 972475707866911744 (0.111), and the not explained 4537217199692809600 (0.154), 4577588105567613440 and
4596157894884840320. The sample's own 200 most alone in each model and the 100 nearest Tabby's star are written to sample_alone.csv as
stars to look at; none has been checked yet.

## Why none of the 81 ZTF dippers is among the fades (23 December 2026)

Tzanidakis and others' 81 main-sequence dippers (arXiv:2508.03964), followed through the search step by step (Gaia DR3 and DR4 read by
source_id; the search's own rules in gaia_north.py and gaia_everyone.py):

| Step | left | lost |
|---|---|---|
| the 81 | 81 | |
| bright enough (G 14 in the north, 14.3 in the south) | 2 | 79 fainter (median G 16.5; 8 brighter than 15, 22 than 16) |
| measured often enough, single images, not blended | 2 | 0 |
| a fade in all three bands, rare among like stars | 0 | 2 |

- 1864016601045841408 dipped in October 2021, after DR4's last measurement (January 2020): there was nothing for Gaia to see.
- 2082534881979041280 Gaia did see: 3.5 to 4.2 mag faint on six passes in 2018, in G, BP and RP. It was lost three ways, each enough
  alone: the summaries of its light that the search reads leave out the deep BP and RP points, so the guard against close doubles (a band
  must move by COLOURS of what G did) scored it 0; VSX lists it as "RCB:"; and DR4 calls it an eclipsing pair.
- Of the 39 dippers whose dips fell within DR4's years, Gaia measured 31 within 30 days of a dip and saw 12 of those faint (5 robust
  spreads and 0.05 mag), among them 2020120451598884864 (0.95 mag), 2202681163252960640 (1.22) and 4319330107178019200 (1.73).
- Had they been bright enough, 40 of the 78 found in DR4 carry a Gaia class (34 SOLARLIKE, 5 eclipsing, 1 S), and 11 would fail the test
  for single images.

So the search missed them mostly by being limited to G 14 and brighter, as it was built; but one real, deep, three-band fade was set to 0
by reading summaries instead of the measurements, and in the north the same guard scores 0 for 2,640 single, unclassified stars that
faded 0.3 mag or more in G, against 68 it passes (how many of those are close doubles is not known). A class from Gaia or an entry in VSX
is also not an explanation in itself.

## Emission lines and odd spectra among the fades (23 December 2026)

- **Gaia-HELIX** (Malhotra and others, J/A+A/714/A90, H-alpha from Gaia's XP spectra; 556,100 rows read from VizieR's CfA copy): three of
  the 529 are in it, all three not explained, all marked as likely Be stars with H-alpha in emission: 518227150465461760 (about 27 sigma),
  2015663168892179200 (given an F type, an odd fit for a Be star) and 2006817804011377280 (about 2 sigma). A Be star fades as its disc
  changes, so these three now have a known kind to test before they count as unexplained. Emission and an eclipse can go together, so the
  line alone does not explain any one fade.
- **NGC 957 167** (458026719880692096) is not in HELIX; XP-TEAL (xpy-teal 1.1.5, which gives the catalogue's own values back for the three
  above) measures its H-alpha at -0.38 plus or minus 0.11 nm, in absorption, in DR3's spectrum averaged over 34 months. No disc shows there;
  a short spell of emission would not.
- **Gaia's RVS spectra ranked by oddness** (Eilat Bloch, Poznanski and others; the 312,295 DR3 spectra of signal to noise over 50): nine of
  ours are among them, all ordinary (0.29 to 0.73 of the rest ranked odder).

## The stars the close-double guard set aside, judged again visit by visit (24 December 2026)

tools/gaia_guard.py took the 2,640 northern stars, single and given no kind by Gaia, whose G fell 0.3 mag or more but which the guard
scored 0, set aside the 128 in VSX, and kept Tzanidakis and others' dipper 2082534881979041280 as a benchmark it must find although VSX and
Gaia's class would drop it (2,513 stars). Their measurements were read whole, without the summaries' limits, and each visit whose G was
faint was judged in BP and in RP on that colour's own robust scatter (3 spreads and 0.02 mag):

| Colours | stars |
|---|---|
| supported: both colours faint on two visits or more | 35 |
| inconclusive | 2,014 |
| against: on most faint visits a colour brighter | 8 |
| no faint visit left once only sound measurements are kept | 456 |

The benchmark is among the 35: both colours faint on 5 of its 6 faint visits, 4.24 mag at the deepest. The 35 are not yet checked: next,
whether the stars beside each dimmed at the same moments, then the surveys and periods as for the 529. In the first pass, gaia_fades.py's
rule asked only that BP and RP be below their medians, a bar a large G fade with ordinary noise in the colours can pass.

The 35 put through the checks of the 529 (24 December 2026):

- **Neighbours:** of their 103 fades with five or more neighbours measured at the time, none had a fifth of them half as faint
  (supported/neighbours.json): no fault of Gaia's across the field.
- **Periods** (gaia_fades_period.py, Gaia with ASAS-SN and ZTF; supported/periods.json): 10 have an eclipse period that the other
  measurements bear out, so their fades are likely eclipses that come round:

| Star | period (d) |
|---|---|
| 213529251221072768 | 437.7 |
| 402583987785524480 | 14.277 and 314.0 |
| 441371665639902464 | 6.746 |
| 1790216040548161536 | 24.700 |
| 2050083036805826560 | 26.525 |
| 3056480976186076288 | 21.7 |
| 3369174008588015232 | 16.709 |
| 4245468729923874560 | 33.615 |
| 4318906829590342016 | 5.560 and 366.9 |
| 4604243565955888768 | 16.320 |

  4318906829590342016's long period, 366.9 days, is close to a year, which a survey's seasons can make. The other 25 have no period
  found: 1940408160675871616, 990355759799459712, 3740317525792559616, 454659126226032000, 1641864365451197056, 185111853507692800, 549581098917792640, 3370095158811999104, 1802030430434305920, 3695639351835358464, 2082534881979041280, 4489783890113027200, 2007192943638217728, 2872407886289075200, 359580782352684032, 426219983094728320, 522537270412909696, 937699666908899328, 1773823490410491648, 1892906578292796672, 2785935797885990912, 3132166408841348608, 3215294332619608064, 4247816221618319360, 4514056777550675840. For 8 of the 35 one survey did not answer (1892906578292796672, 1940408160675871616, 3056480976186076288, 3215294332619608064, 3370095158811999104, 4489783890113027200, 4514056777550675840, 2082534881979041280); they are asked again on the next run. Still to come
  for the 25: the grades of gaia_fades_confidence.py (TESS, and the surveys at the fade's own moment), as for the 529.

- **Graded** (gaia_guard.py grade: the dips, events, orbits, colours, repeats and grades of the 529, for the 35; supported/confidence.json):
  18 have an explanation from the searches (9 repeating, 2 one survey, 7 possible), and 17 are not explained. Of the 17, 14 are a likely
  artefact by gaia_fades_bands' whole-curve test, 13 of them with light that follows Gaia's scan angle. Three are supported in all bands:
  the benchmark dipper 2082534881979041280 (4.24 mag, its light not following the scan), 990355759799459712 (G 13.9, 0.84 mag, both colours
  faint on 8 visits, but its light follows the scan) and 426219983094728320 (G 6.9, 3.7 mag on 2 visits, following the scan; so bright a star
  is near where Gaia's detectors fill). So of the 2,513 the guard had set aside, the one fade that survives every check is the dipper that
  showed the loss, found again; the guard cost the search that star and, by these checks, few or none besides among stars like it.

  *Correction, 24 December 2026.* The stars a survey had not answered were asked again (`gaia_guard.py periods`). ASAS-SN has no star matched
  to one of them and no usable measurements of three, so they stay without it. 4514056777550675840 now shows a period of 27.88 days in the
  surveys and is repeating, not possible: 10 repeating, 2 one survey, 6 possible; the 17 not explained are unchanged.

In the first period run the surveys were not asked (the environment lacked pandas), and a fault in gaia_fades_period.py then gave the
stars asked again their search made without the surveys; put right (81ed014), the run kept as periods_without_surveys.json.

## A second way in: the oddest of a random crowd, chosen by no rule (24 December 2026)

tools/gaia_second_way.py (S24) measured the Gaia G curves of 4,793 northern stars drawn at random for gaia_inject.py, with no rule
of the search applied, by 47 of light-curve 0.14.0's measures and three of their colours, and fitted an isolation forest (coniferest
0.2.5) on them alone. Each star's score is ranked only against the crowd's stars of like brightness and number of measurements, so that
a star measured badly does not count as odd. Read after, not a test fixed first.

- **The fades, scored by a forest never shown them:** all 150 not explained rank above the crowd's median (median matched rank
  0.806), as every fading star does; but below the eclipsing pairs (0.857 for the 257 repeating;
  not explained above repeating with an AUC of 0.375). Matched for brightness and measurements, the
  forest finds the deep repeating eclipses odder than the shallow single fades: it does not find our not explained for us.
- **The crowd's own oddest 100:** most are stars of known kind, long-period variables and eclipsing pairs above all; 29 are neither in VSX
  nor given a class by Gaia, among them stars that swing by more than a magnitude:

| Star | median G | measurements | amplitude (mag) | matched rank |
|---|---|---|---|---|
| 1463167715615650304 | 11.96 | 117 | 1.435 | 0.997 |
| 1871919306516885248 | 13.54 | 90 | 0.483 | 0.9941 |
| 179106290932966400 | 10.16 | 48 | 1.517 | 0.9941 |
| 2208205521970153856 | 13.34 | 90 | 0.621 | 0.994 |
| 916056536430585088 | 13.98 | 44 | 0.668 | 0.9938 |
| 2187941316517855744 | 12.23 | 85 | 0.925 | 0.9935 |
| 1843443840834322304 | 12.7 | 101 | 0.33 | 0.9933 |
| 1752469359690131328 | 12.03 | 45 | 0.527 | 0.9911 |
| 1735146072960242048 | 14.79 | 37 | 0.599 | 0.9907 |
| 204990203403777920 | 13.16 | 44 | 0.617 | 0.9906 |
| 3968046724871047424 | 10.51 | 80 | 1.959 | 0.9898 |
| 2798376222199803008 | 10.84 | 67 | 0.902 | 0.9881 |
| 441267899229321856 | 13.96 | 120 | 0.272 | 0.9878 |
| 1718141301001261952 | 13.62 | 24 | 0.465 | 0.9877 |
| 2231557156083898752 | 12.16 | 86 | 1.043 | 0.9869 |
| 2831483479384848000 | 11.8 | 45 | 1.045 | 0.9852 |
| 353230857887972352 | 13.26 | 90 | 0.524 | 0.9849 |
| 507242410833466112 | 12.93 | 110 | 0.246 | 0.9838 |
| 2102792593443459456 | 12.79 | 89 | 0.212 | 0.9837 |
| 1981545323081938432 | 12.32 | 102 | 0.508 | 0.9832 |
| 591288010201752960 | 12.67 | 59 | 1.831 | 0.9831 |
| 514472215181395840 | 13.19 | 82 | 0.316 | 0.9819 |
| 2025089144683991552 | 13.17 | 130 | 0.635 | 0.9805 |
| 472918990707177472 | 13.89 | 94 | 0.216 | 0.9805 |
| 388639431566449280 | 12.11 | 86 | 0.279 | 0.9804 |
| 4498036343352642688 | 9.38 | 95 | 1.568 | 0.9796 |
| 1334324434811654016 | 13.41 | 91 | 0.907 | 0.9794 |
| 407798967138403072 | 12.89 | 92 | 0.439 | 0.9789 |
| 4295800004266730624 | 13.84 | 133 | 0.277 | 0.9787 |

None of these has been checked yet: they go through the usual steps (neighbours, the surveys, periods, TESS) as the first list made by a
way other than the search's rules. A random crowd of 4,793 is small; the next draw is tens of thousands.

**The larger crowd (24 December 2026, the same day).** A second random draw, made the same way (`gaia_second_way.py crowd`, 2,000 random
stars and their block neighbours), brought the crowd to 44,405 and the forest was fitted again on it. The fades read as before: all
150 not explained above the crowd's median (median matched rank 0.804), below the 257 repeating
(0.847; AUC 0.365). With nine times the crowd, its oddest 100 are a far smaller share of it, and only
10 of them are of no known kind; of the 29 from the smaller crowd, only 916056536430585088 is among them again, so the first list was
mostly the small crowd's noise. These 10 replace it as the list to check:

| Star | median G | measurements | amplitude (mag) | matched rank |
|---|---|---|---|---|
| 573923770956361728 | 13.01 | 40 | 0.866 | 0.9994 |
| 1871274060681540096 | 13.77 | 81 | 0.771 | 0.999 |
| 1960475003798272000 | 13.81 | 80 | 0.786 | 0.9986 |
| 1926486865997401600 | 12.96 | 46 | 0.882 | 0.9984 |
| 4534593387001176320 | 13.61 | 31 | 0.54 | 0.9984 |
| 391565330788700160 | 13.85 | 82 | 0.613 | 0.9983 |
| 2204756491439045120 | 12.46 | 89 | 0.568 | 0.9983 |
| 4535572845693737984 | 12.9 | 96 | 1.112 | 0.9982 |
| 1672067297030434432 | 13.07 | 54 | 0.714 | 0.9977 |
| 916056536430585088 | 13.98 | 44 | 0.668 | 0.9977 |

**The ten, in ASAS-SN and ZTF (24 December 2026, the same day): none is real.** `gaia_second_way.py look` read each in both surveys.
Gaia gives them swings of 0.54 to 1.112 mag; ZTF, with 51 to 6,194 measurements each, sees all 10 steady, from the 5th to the 95th
percentile within 0.035 to 0.062 mag (ASAS-SN has only one of them, as steady). 8 of the ten show two peaks in Gaia's own images
(ipd_frac_multi_peak 37 to 54 per cent): Gaia measures a close pair as one star and its G jumps as the scans cross the pair. So the forest,
fitted on every star, finds Gaia's own artefacts first, as the search's rules found them first before the guard. The crowd is now limited
to the stars the search itself would take (single in Gaia's images, not blended), and the forest fitted again; the runs on every star are
kept as second_way_all_stars.json and look_all_stars.json.

**On single, unblended stars only (the same day).** The crowd then holds 28,698 stars; the fades read as before (not explained above
repeating, AUC 0.358), and 19 of the crowd's oddest 100 are of no known kind. They are as the ten: Gaia's swings of 0.409 to 2.307 mag,
steady in ZTF (17 stars, within 0.035 to 0.09 mag) and in ASAS-SN (14, within 0.054 to 0.188 mag), the surveys' best periods near one
day and half a day, their own sampling. The forest was reading curves that kept every visit; the search drops the visits on too few
detectors, on the bad days and with an error far from the star's usual (gaia_curves.py's `sound`). The crowd's curves are now read the
same way and the forest fitted again; this run is kept as second_way_single_unfiltered.json and look_single_unfiltered.json.

**Visits kept as the search keeps them, and BP and RP made to bear them out (the same day).** With the crowd's visits read as gaia_curves.py
reads them, the oddest by G alone were still 17 stars at G 12.6 to 14 steady in ZTF and ASAS-SN; none had two faint visits that both colours
bore out. So the crowd's oddest are now chosen only among stars that do (840 of the 28,698), gaia_guard.py's test.
Then the forest finds what it should: of the oddest 100, 90 are in VSX, 75 of them eclipsing pairs (37 of Algol type),
6 more have a class from Gaia, and 4 are of no known kind. Two of those four are faint (G 13.6 and 13.7) and steady in ZTF and
ASAS-SN. The other two are bright, 3225408155967879296 (G 6.3) and 1867101865032322432 (G 7.9), with swings in Gaia of 1.6 and 1.9 mag:
TESS (QLP, sectors 5, 32 and 98, and 15, 55 and 82) sees both steady to about one per cent, with no dip its checks trust. Gaia's single
measurements of stars that bright are not to be read as their light.

So the second way has found no new star. What it shows is that a forest on Gaia's epochs finds Gaia's own faults first, and the true
variables only once the rules the search learned for those faults are applied; and that, so matched, it ranks the not explained
(AUC 0.351 above repeating) below the eclipsing pairs it finds. Its runs are kept as second_way.json and look.json, with
the earlier runs beside them.

**Could it find one? Made-up events in the crowd (24 December 2026, the same day).** `gaia_second_way.py plant` put gaia_inject.py's made-up
events into the real curves of 1,000 random stars of the crowd, at each one's own times, and asked whether the second way would list
them: a matched rank at least that of the last of its 100 (0.9735) and BP and RP bearing out two faint visits or more. The forest was
fitted on the crowd as it is. The share listed, by depth in G (the grey dips read as the dusty ones, within two points):

| Made-up event | 0.1 mag | 0.3 mag | 1.0 mag |
|---|---|---|---|
| one dip of 0.5 days, dust | 0% | 0% | 2% |
| one dip of 2 days, dust | 0% | 1% | 3% |
| one dip of 10 days, dust | 1% | 1% | 11% |
| one dip of 50 days, dust | 1% | 9% | 65% |
| one dip of 200 days, dust | 3% | 41% | 99% |
| 4 dips of 1 to 20 days at random, of random depth up to this, dust | 0% | 1% | 16% |
| 20 dips of 1 to 20 days at random, of random depth up to this, dust | 1% | 4% | 54% |
| eclipses every 3 days, each a thirtieth of it long | 1% | 11% | 66% |
| eclipses every 30 days, each a thirtieth of it long | 1% | 10% | 61% |
| eclipses every 300 days, each a thirtieth of it long | 2% | 10% | 58% |
| a steady fade from the first day to the last, dust | 0% | 2% | 5% |
| one flare of 2 hours | 0% | 0% | 1% |

Untouched, about one star in a hundred would be listed by chance, as the dips of half a day and two days are at every depth: Gaia
measures a star so seldom that a short dip falls on one visit or none, and one faint visit among 70 does not make a curve odd. The second way
sees long events, a dip of 50 days or more or many dips, and eclipses, at 0.3 mag and deeper: what a curve's whole shape shows. A steady fade
is put over the bar (100 per cent at 1 mag) but not listed, since BP and RP are judged against the star's own median and a steady fade has
few visits far below it. So the two ways see different things: the search's rules are made for the short single fades this cannot see, and
this sees the long and repeated ones in stars no rule chose. Its runs found none of those of no known kind.

## Known elsewhere, beyond CDS (24 December 2026)

tools/gaia_elsewhere.py (S27) asked services that do not sit with SIMBAD and VizieR about the 167 stars not explained (150 of the
search, 17 of the guard's re-check). All answered.

- **ExoFOP's TESS objects of interest:** 0 within a TESS pixel, of the 8,198 TOIs and community TOIs.
- **SkyBoT, known bodies at each fade as Gaia saw it:** 1, 3374385350103930368, with 2018 CN30 at 7.6 arcseconds; at V 22.6 it is far too
  faint to touch the star's light.
- **ALeRCE's ZTF alerts within 2 arcseconds:** 98 have at least one. Most are a few alerts that ALeRCE's stamp classifier calls a
  variable star, as any variable star raises. On 16 stars, objects with 20 alerts or more get a class from ALeRCE's light-curve
  classifiers that is periodic or of an eclipse, though our period search found none in ZTF or ASAS-SN:

| Star | from | ZTF object | alerts | ALeRCE's first class |
|---|---|---|---|---|
| 511561739182662400 | search | ZTF19achvvce | 25 | Periodic |
| 2162001328962986112 | search | ZTF19abotuqb | 61 | LPV |
| 2163591978703794048 | search | ZTF18acrsprj | 272 | DSCT |
| 2027539578110053632 | search | ZTF18aayedcm | 226 | Stochastic |
| 430961489551802752 | search | ZTF18acfmere | 348 | E |
| 430961489551802752 | search | ZTF19abzyrqc | 443 | DSCT |
| 430961489551802752 | search | ZTF19abhvecs | 284 | Periodic |
| 4296875708898106880 | search | ZTF18abmanpl | 86 | Stochastic |
| 418123797946685184 | search | ZTF19abpznph | 39 | Periodic |
| 418123797946685184 | search | ZTF18acdlygt | 100 | Periodic |
| 518227150465461760 | search | ZTF18acjshcb | 119 | EA |
| 509678344484707968 | search | ZTF19aavgjwi | 72 | E |
| 2068318948239115008 | search | ZTF18abaskeg | 314 | EA |
| 3146212188845908864 | search | ZTF18acmscjk | 29 | Periodic |
| 518535803993772288 | search | ZTF22aazuvvr | 49 | EA |
| 518535803993772288 | search | ZTF18acjslwu | 56 | EA |
| 2173856572572222080 | search | ZTF18abjpemx | 32 | EA |
| 4522539887694904320 | search | ZTF18acczxlp | 92 | EA |
| 3136918257577839104 | search | ZTF18adbpsyt | 50 | Periodic |
| 2082534881979041280 | guard | ZTF18aboksfn | 519 | EA |

A class from ALeRCE is a classifier's guess from alert photometry, which in a crowded field can be a neighbour's, not a period found. These
go to a queue of their own: each ZTF object's light curve read and folded at ALeRCE's period, and its place set against the star's. The
benchmark dipper, 2082534881979041280, is among them: ALeRCE calls its 519 alerts an Algol-type eclipse, which its dips of four magnitudes
in all bands are not shown to be. TNS was not asked: its public file needs an account's key.

**ALeRCE's classes, folded (the same day).** `gaia_elsewhere.py fold` read the 20 ZTF objects behind the 16 stars: every one is within 0.61
arcseconds of its star, so they are the stars themselves, not neighbours. ALeRCE's periods are most often near a day or of 0.05 to 0.2
days, ZTF's own sampling. 7 had enough alerts in a band to fold (the alerts brighter than ZTF's reference only, those with a
corrected magnitude); at ALeRCE's period they fold better than 95 per cent of 200 shuffles only for 2068318948239115008 (ZTF18abaskeg, r, 1.0021 d, 0.02), 2082534881979041280 (ZTF18aboksfn, g, 3.0764 d, 0.0).
The first is a period of a day, the sampling again. The second is the benchmark dipper: its whole ZTF curve (1,604 measurements) folds
at 3.076 days only 1.5 per cent better than shuffled, and its deep points are one dipping season in 2018 (MJD 58207 to 58305), down to
4.9 mag on 29 nights at every phase of the period. ALeRCE's Algol-type class is its classifier reading an irregular season, as
Tzanidakis and others list it, a dipper. So no star's grade moves on these.

**NED (the same day).** `gaia_elsewhere.py ned` asked NED, at IPAC, for its objects within 5 arcseconds of each of the 167. All answered,
and every star has one: 162 a WISE source and 26 a 2MASS one, the star's own infrared light, mostly within half an arcsecond. Two are
matched to BD stars (BD -00 2589 at 0.24 arcseconds for 3695639351835358464, BD +13 2698 at 4.2 for 3740317525792559616, G 10.4 and
9.2), which are the stars themselves under older names and places. None has a galaxy, a radio or X-ray source or a redshift within 5
arcseconds. So NED explains no fade and moves no grade.

## The second way on a crowd of 103,116 (24 December 2026)

The crowd was drawn again, 6,000 random blocks of the north (`gaia_second_way.py crowd`, seed 20261224) beside the earlier ones:
159,190 stars drawn, 103,116 of them single and unblended with 20 sound visits or more, 2,996 with faint visits both colours bear out. The
forest was fitted on the crowd alone, as before.

- The fades not explained rank below the repeating ones once matched in brightness and visits (AUC 0.343, as 0.351 to 0.375 before);
  all 150 sit above the crowd's median.
- The crowd's oddest 100 among the colour-backed are all of a known kind: 96 are in VSX (53 EA, 14 EW, 6 E, 4 EB, 6 SR, 4 M, one each
  RCB, SRA, ED, MISC), and the other 4 have Gaia's own class S. None is of no known kind, so nothing went to the surveys.

With three and a half times the crowd, the most isolated colour-backed curves are the known eclipses and long-period stars again: no new
star.

**A colour test for a steady fade (the same day).** Planted again against this crowd with the colour test as it was, a 1 mag steady fade
went over the bar (0.9916) in 99 per cent of hosts but was listed in 5: BP and RP are judged against the star's own median, which a
steady fade drags halfway down. The test now also judges each band against the median and spread of the star's first quarter of visits
(10 at least), and a star is colour-backed if either way bears out two faint visits. 6,614 crowd stars are then colour-backed, the bar
rises to 0.9953, and at 1 mag:

| made-up event, 1 mag | listed, median only | listed, median or first visits |
|---|---|---|
| one dip of 50 days | 30% | 15% |
| one dip of 200 days | 88% | 69% |
| 20 dips of 1 to 20 days | 19% | 8% |
| eclipses every 3, 30 or 300 days | 32 to 36% | 19 to 21% |
| a steady fade, first day to last | 5% | 88% |

At 0.3 mag and below almost nothing is listed either way. So the steady fade is seen now, at the cost of the long dips and eclipses,
which share the longer list with the long-period variables the first visits let in. The oddest 100 under the new test: 95 in VSX (30 EA,
22 M, 15 SR, 10 EW and others), 4 of Gaia's class S, and 1 of no known kind, 445486171290306304 (G 13.5, amplitude 0.35 mag).

That star is an artefact. Its G jumps between two levels, 12.83 and 13.48 mag, visit to visit, while BP (13.29) and RP (12.15) stay flat
to a few thousandths; its colour backing is a few stray BP and RP visits judged against its first visits' very small spread. Gaia shows
no sign of a close double (ipd_frac_multi_peak 0), and ASAS-SN (6,286 measurements) and ZTF (1,181) see it steady, swinging 0.08 and 0.06
mag with no period but the day's sampling. No new star.

## The guard's other losses: a lowered score, and no score (25 December 2026)

Of the north's 2,890 single, unblended stars of no kind from Gaia whose G fell 0.3 mag or more, the guard against close doubles set 2,640
to 0 (judged again above). Of the rest, 178 have a score above 0 and 72 none (fewer than 20 measurements in G). `gaia_guard.py` now
takes these two groups too (`lowered`, `none`), with the same steps.

- **No score:** 72 stars, 68 not in VSX. In none of the 68 do BP and RP both bear out a single faint visit (47 inconclusive, 21 with
  no faint visit), so none goes on. This loss costs nothing that the colours can see.
- **A lowered score**, above 0 but under the search's least (10): 110 stars, 98 of them in VSX (left for S18), 12 not. 5 have colours
  that bear out the fade, none of them shared with the stars beside them. Graded: 4303385608008103040 repeating (13.41 days, in ASAS-SN
  and ZTF; TESS's dips 13.40 days apart in sector 54), and 4 not explained. All four have no TESS object of interest, no known body at a
  fade and only their own WISE light in NED. TESS (`gaia_guard.py tess`) then reads them:
  - **1908927081190798592** (G 12.4) eclipses: 0.24 mag for 4 to 5 hours in sectors 16, 56 and 83, in both of QLP's measures and level
    either side. Its eclipses and Gaia's two fades (MJD 58123.111 and 58264.091) fit one period, 14.09673 days from MJD 58123.123,
    every one within 0.4 hours. So it is an eclipsing pair, its fades its eclipses: graded here eclipses in TESS, with Gaia's fade in
    an eclipse.
  - **2133724844824871296** (G 11.8): one fade, MJD 58538, before TESS watched it; TESS's 12 sectors see it steady to about 1 per cent.
    Not explained.
  - **2002985009551818624** (G 13.9): one fade, MJD 57128; TESS's deeper dips are all beside gaps. Not explained.
  - **2010162896331826944** (G 12.4): below.

**2010162896331826944, a long faint spell.** Gaia found it faint not once but for its first two years: from the start of its
measurements (late 2014) to mid-2016 the star sat about 0.31 mag faint in G (0.25 in BP, 0.32 in RP), then rose to its usual level
between MJD 57600 and 57670 and stayed there to 2019. ASAS-SN, on its own, sees the same: 0.29 mag faint through 2015 (MJD 57178 to
57609), back by the end of 2016. ZTF, from 2018, sees a slow fade of about 0.18 mag to 2025 and a return in 2025; ALeRCE calls its 483 and
255 alerts stochastic. No period: the search found none in Gaia, ASAS-SN or ZTF. TESS's large dips are all beside gaps and not in both
measures, so they are not used. The faint spell is shallower in BP than in RP: the star was bluer when faint, which is not dust's way.
Gaia DR3 (at ESA) makes it a hot star, 19,700 K, log g 4.0, 2.7 kpc away behind 2.35 mag of extinction (parallax 0.285 mas), a reddened
early B star; its H-alpha pseudo-equivalent width is -1.62, negative, which by DR3's definition means emission present, though too little
for its emission-line classifier to give a class, and averaged over both states. A B star faint and bluer for two years and more is
consistent with a Be star whose disc was lost and rebuilt, which would brighten and redden it; it is not shown to be one. The deciding
measurement is a spectrum: H-alpha in emission now, and how strong. Not in VSX; Gaia gives it no class. Not explained.

**Its lines in Gaia's spectra (the same day).** The hydrogen-line test of NGC 957 167 was fixed for this star before any of its spectra
was read (`gaia_fade_gas.py 2010162896331826944`, cba60a2): faint, every passage to MJD 57600; bright, every one after 57700. Its verdict:
no change shown (28 passages, 11 faint; mean depth -0.289 faint, -0.275 bright; p 0.37 and 0.63;
widths/fade_gas_2010162896331826944.json). Looked at after, the depths are negative: the star's light at the lines stands above the
continuum. Its median spectrum over 29 passages, divided by the same straight line through the line-free windows, is 1.18 at P14
(859.8 nm, with no calcium line in it), 1.19 at P17, 1.23 to 1.33 where the calcium triplet and P13, P15 and P16 meet, and 1.46 at
its highest, 854.5 nm; NGC 957 167's, measured the same way, is 0.92 to 0.98, in absorption, as a hot star's should be. So
2010162896331826944 is an emission-line star in Gaia's own spectra, Paschen and most likely calcium in emission, and its emission held
through the faint spell and after it. That is consistent with a Be or Herbig Be star, and it does not fit a disc lost in the faint spell.
SIMBAD (at CDS) was still not answering, so whether it is already listed as an emission-line star is not known; it is not in VSX. The control fixed with the test (`... control`, run once Gaia's archive answered again): the 20 hot stars beside it in Gaia's
velocity files, the same dates, all "no change shown", none deeper, so the test's verdict stands; and their bright passages' mean depth is
+0.06 to +0.24, every one in absorption, where this star's is -0.28. Its emission is its own, not the measure's.

*Correction, 26 December 2026:* the lists were not out of reach. Asked through every copy of VizieR and SIMBAD (`gaia_known.py all`, now
through `catalogues.py`; record `known.json`), SIMBAD gave no answer at CDS, Harvard or IDIA, but VizieR's IDIA copy answered (37 tables,
the reply cut short): 2010162896331826944 is in none of VSX, ASAS-SN's, ZTF's or Kostov's lists or IJspeert's eclipsing pairs; ATLAS's
first catalogue lists it (J346.2343+57.6475), and LAMOST took two spectra of it (low resolution, 2 December 2014; medium resolution, 18
November 2019), whose class these tables do not give. No list of emission-line or Be stars among the 37 has it; with the reply cut short,
that is not a "not listed".

## Gaia's map of behaviour: is its ranking steady? (25 December 2026)

`gaia_unsupervised.py steady` (S26) ranked the sample's 200 most alone stars in each of the map's two models again on the coordinates as
published, not put on the sample's scale. Of the 200, 164 stay in the top 200 in the bright model (52,425 sources) and 141 in the faint
(724,145). So most of the ranking holds, but a fifth to a third of any top list rests on how the coordinates are scaled, and a star's
place in it is not to be read finely. The second half of the check, moving every coordinate by its published error, could not be made: the
sample as read holds no errors (the field is empty in every row, in both models), though our own stars' rows have them. Reading the
sample again with its errors waits on Gaia's archive, which was not answering.

**Within the errors (the same day).** The sample had been read without its errors by a fault of `gaia_unsupervised.py sample` (the column
left out of the query, its heading kept), not of the archive's; read again with them (2d8b043, the same 776,570 sources), every source has
its 18. Their median is 0.22 of the sample's spread in the bright model and 0.48 in the faint. With every coordinate of every source moved
by its own error, five times, the top 200 kept 164 to 168 (bright) and 121 to 129 (faint) of their own; but in every draw 196 of the bright
200 and all of the faint 200 stayed among the sample's most alone 1 per cent. So which stars are among the most alone holds; their order
within the last per cent does not, and is not to be read. 33 bright and 126 faint stay in the most alone 0.1 per cent in every draw and on
unscaled coordinates too: these are the ones to put through the usual checks first (steady.json).

## A second set of eclipses: the search tried on known quadruples (25 December 2026)

`gaia_quadruples.py` (S22), fixed before any light was read (631c6d9; three fixes of how it runs before its counted run, each committed
first: the box search in two ranges of period, the longest run of consecutive sectors only, the eclipses taken out never wider than 0.15 of
a turn), searched TESS's quick-look light of Kostov and others' quadruple candidates (J/ApJS/259/66, read from VizieR's mirror at Harvard
while CDS was down) for both pairs: the strongest box period, its eclipses taken out, then the strongest period left that is no simple
ratio of the first. Of 96 with both pairs' periods, 5 had too little light. Of the 91 testable, **both pairs found in 64** (70 per cent),
one in 26, neither in 1 (quadruples.json). Looked at after: where one is found, the one missed is the shallower pair in 17 of 26; the
missed have shallower second pairs (median 32.5 parts per thousand against 50) and periods further apart (median ratio 2.72 against
1.66). This measures only how often the search finds a second pair that is there. Before it is run on the 3,592 unlisted pairs it needs
the other half: how often it finds a second period in pairs that have none (a control of ordinary eclipsing pairs, TESS's own single
pairs), or a second period would mean nothing.

**Against a control (the same day).** The search always names a second period, so it means something only above what pairs with none give.
The control, fixed before any of its light was read (d10c184; a crash fix after, 1d325d5): 100 single detached pairs drawn at random from
Prsa and others' TESS eclipsing binaries (J/ApJS/258/16), one ephemeris, morphology under 0.5, T 13 or brighter, period 0.3 to 30 days, none
of Kostov's. Of 96 with light, the 95th percentile of their second period's power is 0.198 (the bar; 5 over it, by construction).
Judged by it (quadruples_judged.json), **both pairs are found in 42 of the 91 testable quadruples** (46 per cent), one in 45, neither in 4.
So with a false second period in 1 single pair in 20, the search finds a known quadruple's second pair a little under half the time. The
control showed one thing more: the first search found the catalogue's own period (or half or twice it) in 79 of the 96 single pairs, not
in 17. That loss is the first period's, before any second is looked for. For the 3,592 unlisted pairs this means a second period over the
bar would be a lead, one in twenty of them chance, and most second pairs would be missed: a search worth running for its leads, not a
census.

**The 3,592 unlisted pairs searched (the same day).** Fixed before any was searched (7a73565): each pair's QLP light, the longest run of
consecutive sectors, the same search; a lead where the first period is Gaia's (or half or twice it) and the second's power is over the
control's bar (second_periods.json in north/ and south/, local). North: 1,694 pairs, 634 with Gaia's period first, 93 leads; 881 found
another period first, 178 had under 20 days of light, 1 was not read. South: 1,898 pairs, 752 with Gaia's period first, 109 leads; 964,
181 and 1. Many leads were the same eclipses again, a little off (20.86 and 20.64 days), so a screen was added **after the north's leads
were seen** (ff61384; not a test fixed first): a lead is set aside where its second period is within 3 per cent of the first's, or Gaia's,
times k/m (k, m 1 to 6), and called seen once where its second period is over half the light's span. The same screen keeps 2 of the
control's 5 pairs over the bar (2 of 96 single pairs) and 34 of the 42 quadruples' second pairs found (second_periods_screened.json). It
leaves **46 leads (13 north, 33 south), and 27 more seen once**: 46 of 1,386 (3.3 per cent) against the control's 2 of 96 (2.1), Fisher's
one-sided p 0.39; with those seen once, 73 (5.3 per cent), p 0.12. **So the unlisted pairs show no more second periods than single pairs
do**, by this search, which after the screen finds about a third of known quadruples' second pairs (34 of 91): a few true second pairs
among the 46 are not ruled out, and none is shown. One of the pairs searched is in Kostov's table, 2228101077501418240 (TIC 265274458; A
2.998, B 57.33 days): its first period was 2.998 and its second 29.22, half of B, seen once in 50 days of light. Several kept leads'
second periods are 31 to 36 days in four sectors or 17 days in two, near TESS's orbit and its multiples, and may be the spacecraft's.

**Correction (the same day): the power was not a signal-to-noise ratio.** The box search was given no errors, and astropy then takes each
point's as 1, so the "power" in the three paragraphs above is a peak's depth over an error of 1, and grows with a star's own scatter; the
control (median T 10.5) is brighter than the quadruples (11.5) and the unlisted pairs (median G 13.2), so the bar did not mean the same for
each. A star's points all have the same error, so the periods the search picked stand; only the scale changes. Each power was divided by its
star's scatter (the point-to-point spread of its half-hour light) and everything judged again as before (aa36f7a, second_periods_snr.json).
The bar becomes a signal-to-noise ratio of 318 (5 of the 96 single pairs over it, 1 kept by the screen). **Both pairs are found in 14 of the
91 testable quadruples**, not 42 (one in 72, neither in 5); 10 of the 14 second pairs pass the screen. Of the 1,386 unlisted pairs with
Gaia's period first, **4 leads are kept** (1 north, 3 south) and 5 are seen once, 0.3 per cent against the control's 1 of 96. The figures
above (42 of 91; 46 leads, 3.3 against 2.1 per cent) are kept as they were found and replaced by these.

The 4 kept leads were then tried in the two halves of their light, fixed before any was looked at again (7eda62e, with the errors and empty
halves handled as aa36f7a records; second_periods_halves.json): a lead stands where its second period's box is deeper than 3 errors in both
halves and the two agree. 3 fail, each with no point in any box in one half (2293891287756142208, 46.2 days; 2974701294175037056, 15.6;
5383847608408226944, 18.0). 1 stands, 5796719795220697600 (Gaia's period 3.9928 days), with a second period of 31.9395 days, 0.16 deep in
both halves: that is 8.000 times its first (3.99263 days), past the screen's ratios of up to 6, so it is the first pair's own eclipses left
past the mask, not a second pair. **So the search shows no second pair among the unlisted pairs, and it finds the second pair of only about
one known quadruple in seven at a false rate of one in twenty.** A better search (one that fits and removes the first pair's eclipses rather
than masking them, and uses the full-cadence light) would be needed before this question is asked again.

## What the map's steady most alone are (25 December 2026)

`gaia_unsupervised.py checks` (S26; the rule fixed before any record was read, 8d030da; steady_checked.json, local) took the 159 stars that
stay in the most alone 0.1 per cent in every draw within the errors and on unscaled coordinates (33 bright, 126 faint), and read their Gaia
DR4 record and VSX within 5 arcseconds (VizieR's Harvard mirror). **Listed in VSX: 1. Classed by Gaia but not in VSX: 80** (bright 22,
faint 58: long-period 19, eclipsing 14, short-timescale 13, solar-like 11, cataclysmic 9, AGN 7, others 7). **Neither: 78** (bright 11,
faint 67; G 14.1 to 20.7 for the middle 80 per cent, median 16.9; RUWE over 1.4 for 20). Looked at after, not a test fixed first: they are
not spread over the sample's 120 patches of sky as the sample is. The faint model's 126 crowd into a few (chi-squared p 1e-7; 11 in one
patch where 5.7 are expected), and the bright model's 33 lean the same way (8 in one patch where 0.8 are expected, near RA 260, Dec -36;
p 0.05). Stars alone because of where they are (a crowded field, a scanning pattern) rather than what they do would gather like that, so
the 78 are not yet stars of no known kind: their light comes next, with the crowded patches marked.

**Their light (the same day).** `gaia_unsupervised.py light` (fixed before any was read, 723f565; steady_light.json, local) read the 78's
Gaia DR4 light, its colours, ZTF and ASAS-SN. By the fixed verdicts: G only 34 (6 in a crowded patch), borne out 25 (4), unsettled 17 (3),
not borne out 2. **The verdict "borne out" does not mean what it was meant to**: it asked for a survey's 5th-to-95th-percentile swing to
be half Gaia's or more, and for faint stars ASAS-SN's and ZTF's own noise is larger than Gaia's whole swing (Gaia 0.01 to 0.1 mag, ASAS-SN
0.06 to 0.38); their best periods are mostly a day, the Moon's 29.5 days or a year. So the 25 are not shown to vary as Gaia says. Looked
at after: where Gaia's best period and a survey's agree (within 1 per cent, or half or twice), away from those aliases, there are two:

| Gaia DR4 | G | BP-RP | Period, Gaia (power) | Period, ASAS-SN (power) | Gaia's swing | Fixed verdict |
|---|---|---|---|---|---|---|
| 5606956011099392128 | 9.8 | 0.60 | 17.4338 d (0.94) | 17.437 d (0.36) | 0.066 mag | G only (33 faint visits, no colour test either way) |
| 4255777403058711808 | 12.5 | 0.85 | 5.2773 d (0.92) | 5.2773 d (0.03) | 0.011 mag | borne out |

Both are periodic variables in Gaia's light and from the ground, neither in VSX within 5 arcseconds nor classed by Gaia; the first's
"G only" is the colour test at a swing of 0.07 mag, where BP and RP cannot show it. Neither is thereby new (SIMBAD and other lists not
asked; CDS down). The rest of the 78 are not shown to be anything but Gaia's own noise or scanning, in a map that gathers them where it
does.

*Correction, 26 December 2026:* the lists were within reach through VizieR's Harvard copy (`gaia_known.py all`, record `known.json`;
SIMBAD itself gave no answer at CDS, Harvard or IDIA). 5606956011099392128 is a known emission-line star: Wray 15-18 in Wray's 1966 list
of H-alpha emission objects in the southern Milky Way (III/277), "em" in Skiff's catalogue of spectral types, B9e in Ge and others' 2024
OB stars, and a WISE young-star candidate (Marton and others 2016); none of the lists of variables (VSX, ASAS-SN, ZTF, ATLAS) has it or its
17.43 days. 4255777403058711808 is a known variable: ATLAS's first catalogue (Heinze and others 2018) gives 5.284266 days, 0.13 per cent
from Gaia's 5.2773, and Vioque and others' search for Herbig Ae/Be and Be stars gives it 0.11 and 0.15 (other 0.73).

**Classed stars among another kind (the same day).** `gaia_unsupervised.py mismatch` (fixed before any class was read, a58c13d, a crash
fix after, 322a4d2; mismatch.json, local) read Gaia DR4's best class for the sample's 184,371 classed sources and, within each model and
for classes of 50 or more, asked each one's 10 nearest classed sources in the map. A mismatch is a source none of whose 10 share its class:
bright model 357 of 29,308 judged, faint 3,838 of 154,826; 274 and 3,086 of them among 8 or more of one other class. The share of a class
mismatched is the map's own word on how well it keeps that class apart:

| Class | Bright: in sample, share mismatched | Faint: in sample, share mismatched |
|---|---|---|
| solar-like | 16,407, 0.001 | 90,411, 0.001 |
| long-period | 9,395, 0.002 | 6,228, 0.103 |
| eclipsing | 1,723, 0.036 | 18,507, 0.019 |
| short-timescale (S) | 1,012, 0.177 | 4,748, 0.214 |
| young stellar object | 76, 0.487 | 1,940, 0.418 |
| AGN, galaxy | | 16,933, 0.012; 8,348, 0.001 |
| RS CVn | 67, 0.313 | 105, 0.724 |

Most mismatches are rare classes among the commonest (S, YSO, long-period in the faint model, among solar-like): the map does not keep
those classes apart, which says nothing of the stars. Looked at after, not fixed first: of classes mismatched 3 per cent or less, 594 stars
live among another kind (bright 28: long-period among solar-like 14, delta Scuti among solar-like 5, solar-like among long-period 5;
faint 566: eclipsing among solar-like 235, AGN among solar-like 116, solar-like among eclipsing 53, AGN among galaxies 50, RR Lyrae among
eclipsing 27, and fewer of others). Either Gaia's class or the map's place is wrong for each; which, VSX is asked next.

**VSX on the 594 (the same day).** `gaia_unsupervised.py whose` (fixed before VSX was asked, 474c1bf; mismatch_vsx.json, local): VSX within
5 arcseconds, its type put in Gaia's classes. 484 are not in VSX (all 172 AGN among solar-like stars or galaxies among them). Of the 110
that are, 89 of VSX's entries are Gaia DR3's own classifications copied in ("Gaia DR3 ..."), which cannot judge Gaia's class, so only 21
are an outside word: **Gaia's class right 9, the map's 8, neither 4**. Where the map is right, Gaia's class was wrong: five Gaia called
RR Lyrae or solar-like are W UMa or Algol pairs in ZTF or the Siding Spring survey (4255397831024989056, 6207295918266883328, 3450335077864874368,
487598707882599424, 1420059846123821312, 4531630130136249856), one long-period is spotted (6105865528227018496), one solar-like is
semiregular (3485111531138893824). Where Gaia is right, the star is of its kind and the map put it among another: mostly RRc stars among
eclipsing pairs (6 in ZTF, Pan-STARRS or OGLE), whose near-sinusoidal light is like a W UMa pair's, and BY Draconis stars among them (2).
Among neither, 5872169863703305856 (G 15.2), which Gaia calls eclipsing and the map puts among galaxies, is an RRc in ASAS-SN. None is
shown to be more than a known kind put in the wrong place by one of the two; the 484 not in VSX are untested.

**Rare groups within the classes the map keeps apart (the same day).** `gaia_unsupervised.py groups` (fixed before any grouping, 144d031;
groups.json, local): within each class mismatched 3 per cent or less, members linked nearer than the class's median distance to a
member's 10th nearest fellow; a rare group is 10 or more joined members, under 5 per cent of the class and not its largest. Nine, each
from 4 to 15 patches of sky, so none a single field. Looked at after (VSX within 5 arcseconds, its own entries only counted when not
Gaia's copies):

| Model, class | Members | From the class's middle | BP-RP (median) | VSX |
|---|---|---|---|---|
| bright, long-period | 38 | 3.4 | 5.71 | Mira 28, other long-period 6, not listed 2: Gaia's Miras, a known kind the map keeps apart |
| bright, long-period | 78 | 3.1 | 3.47 | not listed 77, semiregular 1 |
| bright, solar-like | 11 | 1.3 | 1.59 | rotating 2 (Gaia's), not listed 9 |
| faint, eclipsing; AGN; RR Lyrae | 11; 15; 11 | 1.6; 1.9; 1.2 | 1.23; 1.24; 2.05 | little listed (G 19.6 to 20.3) |
| faint, galaxy (four groups) | 13 to 23 | 1.5 to 2.6 | 1.6 to 1.8 | not listed (G 21) |

The 78 red long-period stars far from the class's middle, almost none in VSX, are the one group not plainly a known kind; they are read
in Gaia's own long-period table next. The faint groups are at G 20 to 21, where the map's places are least sure.

**The 78 in Gaia's long-period table (the same day).** Predicted, before the table was read (5782685; a crash fix in how a list column is
read, 58167dd; groups_lpv.json, local): the 78 hold more carbon-rich stars than the rest of their class. **The prediction fails**: none of
the 78 is carbon-rich (oxygen-rich 52, no type 26), against 72 of the rest's 9,269 (Fisher's p 1.0). What sets them apart is how little
they vary: median G amplitude 0.011 mag (the rest 0.034, the Miras' group 1.11), median period 70 days (the rest 126, the Miras 319),
median_delta_wl_rp 3.9 (the rest 3.6). They are stars Gaia classes long-period that barely vary, at the quiet end of the class: whether
that is a kind (small-amplitude red giants) or Gaia's model finding a period in noise is not settled here. The Miras' group is 37
oxygen-rich and 1 without a type.

**Whose light follows the scan angle (the same day).** `gaia_unsupervised.py scan` (fixed before the table was read, a85cc1f; scan.json,
local): flagged where Gaia DR4's spurious_signal gives phot_g_scanangle_sig24 of 5 or more. Predicted: the 78 quiet long-period stars are
flagged more often than the rest of their class. **The prediction fails**: 14 of 78 (0.18) against 1,753 of 9,279 (0.19), Fisher's p 0.63;
the Miras' group 4 of 38. So the 78's small swings are not shown to be the scanning; they stay the quiet end of the class. Given beside
it: 2,000 drawn from the sample are flagged 0.28 (bright) and 0.60 (faint), so in the faint model most variable sources follow the scan
angle at this level. The 159 steady most alone: 91 flagged, 84 expected from their models' shares (binomial p 0.17, looked at after); their
78 neither: 54, 43 expected (p 0.008), the one set leaning to the scanning, as their gathering in patches of sky hinted. Of the two
periodic stars, 4255777403058711808 (5.28 days, 0.011 mag) is flagged (7.1), and its period may be the scanning's though ASAS-SN's agrees;
5606956011099392128 (17.43 days) is not (2.9).

## Stars already in VSX that do something more: a first look (25 December 2026)

`gaia_known_more.py` (S18; fixed before any light was read, d83c7f3; fades/known_more/known_more.json, local) took the 98 lowered-score
stars of the guard's losses that VSX lists, folded each one's Gaia G on VSX's period, took out the median of each of 50 phase bins, and
counted visits left 5 spreads (0.1 mag at least) below it outside the star's own minimum, borne out where BP and RP were faint as well.
By the fixed verdicts: **does more 29**, one 14, nothing more 23, no period 32 (RS CVn 10, gamma Cas 6, YSO and UX Ori 6, irregular 3,
others). **The fold is the wrong yardstick for 22 of the 29**: semiregular (13), rotating (4), RS CVn (4) and RV Tauri, irregular and
gamma Cas stars (one each) change from cycle to cycle, so what one period leaves is their known behaviour, not more. The test speaks only
for the 7 strictly periodic ones: RX Cas (a double-periodic variable with a disc) and KU Cyg (an eclipsing pair with a disc), whose
changes beyond their period are known, and 195678164548926592 (EB, 82.15 days, ZTF), 1815459831096886144 (EA, NSV 13073, 20.95 days) and
3080696650338634752 (ASAS J075236-0334.8, DCEP or miscellaneous, 49.54 days). A VSX period a little off would let the eclipses wander out
of the bins where the model has them over Gaia's ten years and read as fades; that is tried next.

**On their own periods (the same day).** `gaia_known_more.py refit` (fixed before any period was fitted, aac4e13; refit.json, local) folded
the 5 strictly periodic stars that do more on the period within 1 per cent of VSX's that fits Gaia's light best, and judged them again.
**A wrong period: 2**: 195678164548926592 (81.54 days, 0.74 per cent short of VSX's) and ASAS J075236-0334.8 (49.34 days, 0.40 per cent
short), each left with one fade. **Does more still: 3**, RX Cas and KU Cyg, whose fades fall at many phases, as their discs are known to
make them, and NSV 13073 (1815459831096886144, EA, 20.9457 days). Looked at after: NSV 13073's five fades (0.12 to 0.18 mag, on four days
over five years) all fall between phases 0.85 and 0.96, 2.3 days of the orbit, the length of an eclipse at that period, in bins too thinly
measured (114 visits) for the model to dip: they are its eclipses, missed by the model, not more. **So no star of the 98 is shown to do
more than its known kind**; the test cannot speak for the 22 that change cycle to cycle, nor for the 32 without a period.

**A random 1,000 of VSX's eclipsing pairs (the same day).** `gaia_known_more.py eclipsing` (fixed before any of their light was read,
72a1bb9; fades/known_more/eclipsing.json, local) drew 1,000 at random (seed 20261225) of the 54,187 northern single, unblended stars that VSX
lists as eclipsing (type E, not ELL) with a period, and asked of each candidate fade whether the star was normal at that phase in other
cycles (at least 2 visits on other days within 0.005 in phase, their median residual under 2 spreads): if so, the fade is "not repeated",
not its eclipse. The first run: does more 26, one 46, nothing more 926, not read 2.

*Correction (the same day).* The period fit was at fault, not the stars. The fit took the least median absolute residual, which the
light outside eclipse sets, so it let the period wander within its 1 per cent: the 26 lay a median 0.43 per cent from VSX's period, the
rest 0.22 per cent, and over Gaia's five years so wrong a period scatters the eclipses in phase, leaving them as fades not repeated. Of
the 26, judged on VSX's own period 2 still did more, and on a period fitted by least mean squared residual 1. The fit is now the least
mean squared residual (afc92c4), and both refit and the draw were run again on the same stars (refit_squared.json,
eclipsing_squared.json); the first files are kept.

- **Refit again**: the same count, different stars. Does more still 3: RX Cas, NSV 13073 (its eclipses, as above) and ZTF
  J052811.28+431447.5 (195678164548926592, VSX 82.1535 days, fitted 81.7305); a wrong period 2: KU Cyg and ASAS J075236-0334.8. So for
  these few stars the verdict turns on the period fitted. ZTF J052811's leftover fades (0.12 to 0.15 mag, MJD 57081 and 58584 on the
  squared fit; on VSX's period, 57081, 58208 and 58718) come from 80 visits over 23 orbits, too few to model an 82-day eclipse. ASAS-SN
  (803 nights, scatter 0.07 mag, too coarse to show the eclipse in its own fold) has it 0.30 mag faint on MJD 58208 and 0.21 and 0.17 on
  58584, beside two of Gaia's fades; ZTF did not answer (three timeouts). A star to look at in ZTF's light, not a finding.
  *Added 26 December 2026:* ZTF answered (asked at the place in its name, Gaia's archive answering 503; record `known_more/ztf_195678164548926592.json`): 1,532 sound measurements on 703 nights, scatter 0.112 mag. Its strongest period is 40.42 days, and its nightly medians fold best at 80.864 days (80.538 to 81.267 within 5 per cent of the least spread), not VSX's 82.1535. Folded there it shows two broad faint stretches half an orbit apart (phases about 0.25 to 0.35 and 0.80 to 0.90), not narrow eclipses, and their depth changes: the twelve faintest nights (0.34 to 0.42 mag) all fall between MJD 58207 and 58495. Gaia's fades on 57081 and 58208 fall in the faint stretch at phase 0.889 and 0.826 (ZTF itself 0.42 and 0.34 mag faint about 58208); on 58584, at phase 0.476, ZTF is 0.08 to 0.16 mag faint within three days; on 58718 (on VSX's period only), at phase 0.133, ZTF is normal. So the fades are consistent with the star's own changing variation at ZTF's period, with VSX's period off by about 1.6 per cent; what is left is the one Gaia fade at 58718, which ZTF does not see. VSX's "EB:" is not borne out by this shape, and the lead is closed.
- **The draw again**: nothing more 960, one 35, does more 3, not read 2. Looked at after, all three are their own eclipses:
  Gaia DR3 3327615969450492288 (0.2441 days) and V0367 Cas (EA/SD, 3.7092 days, 2.6 mag deep) have their fades on the steep walls of
  the eclipse, where the other cycles at the same phase lie both above and below the model (as a period that drifts, or a 50-bin model
  of a steep wall, would make them); ASASSN-V J192408.87+323753.3 (6.5729 days) has two on its eclipse's walls and one at phase 0.205,
  outside it, where another visit on another day is 0.18 mag faint too: a narrow second eclipse the model smooths away.

**So none of the 1,000 is shown to do more than eclipse.** What the draw bounds is not measured: no fade was planted in it, and its model
still smooths narrow eclipses and steep walls, so a star doing more within an eclipse would be missed. The other 53,187 are not read.

**A local model and planted fades (26 December 2026).** `gaia_known_more.py local` (fixed before it was run, 20bddd8; record
`known_more/local.json`) reads the same 1,000 on the same periods with each visit's model taken from the 7 visits on other days nearest it in
phase, a fade counting only where those 7 agree (their range under half its depth) and lie within 0.05 of an orbit. Nothing more 967, one 25,
does more 6, not read 2. Of the first three, V0367 Cas and ASASSN-V J192408 drop to nothing more and one; Gaia DR3 3327615969450492288 still
does more, its fades again on the walls of its 0.63 mag eclipse (where the 7 disagree by 0.13 to 0.15 mag, which a 0.5 mag fade still
passes). The other five, looked at after:

- Gaia DR3 1895990296093487104 (81.149 days) and Gaia DR3 4587661590583117440 (24.516 days): fades as deep as the curve's own deepest
  (0.49 to 0.51 and 0.35 mag) at single phases, the other cycles 0.008 to 0.027 of an orbit away normal: consistent with eclipses
  narrower than Gaia's visits are spaced, which no model from the other cycles can follow.
- PMAK V70 (EA+ROT, 5.556 days): two fades of 0.10 and 0.14 mag; a spotted star changes from cycle to cycle.
- ASASSN-V J212725.21+491747.2 (EA, 3.040 days): fades of 0.22 and 0.24 mag five years apart, at phases 0.804 and 0.990.
- Gaia DR3 455854398443737728 (Gaia's own eclipsing class, 10.394 days, G 14.0): six fades of 0.13 to 0.27 mag on five days at phases
  0.05 to 0.90, where the other cycles agree within 0.04 mag. Not shaped like an eclipse missed; a star to look at in TESS, ASAS-SN and
  ZTF, not a finding.

**What the draw could find.** Two fades planted in each star's G, BP and RP alike, at two random visits a day or more apart: found at
0.1 mag in 164 of 998, at 0.2 mag in 499 and at 0.3 mag in 501 (outside the star's eclipse 159 of 880, 465 of 879, 451 of 884). It stops
near half because half the stars have too few visits for the rule: with about 50 visits their 7 nearest lie more than 0.05 of an orbit
away, or disagree (at times because one is the other planted fade). Looked at after, on the misses; the rule is not changed. So the draw's
"nothing more" bounds a two-visit fade of 0.2 mag or deeper in about half these stars, and a 0.1 mag one in about a sixth.

**Gaia DR3 455854398443737728, looked at (26 December 2026; records `known_more/look_455854398443737728.json` and
`look_455854398443737728_ground.json`).** TIC 348517704, G 14.0, about 2.2 kpc, a subgiant near 6,200 K in the TESS catalogue.
- ZTF (161 sound measurements on 102 nights): 0.19 to 0.27 mag faint on six nights from MJD 58353 to 58768, in r and g, flags clean, errors
  0.011 to 0.012 mag; 0.11 to 0.14 mag in i on two nights in 2020. Its scatter in each field and filter is 0.050 to 0.065 mag, five times
  its errors: the star varies all the time, and dims further at times. None of ZTF's faint nights is one of Gaia's.
- ASAS-SN (1,284 nights, scatter 0.061 mag): folded on 10.394467 days its bin medians span 0.023 mag; no eclipse at Gaia DR3's period,
  nor at half or twice it. No period from 1 to 30 days lines up Gaia's six fades and ZTF's eight better than chance would, with the best
  showing no dip in either survey's own fold.
- TESS from the images (sectors 18, 58, 85): sector 18's one deep dip (0.17 mag) is a jump where its light begins, then a 1.5-day decay, the
  shape of the camera settling, not counted; otherwise no dip over 0.024 mag in about 70 days. A star of Tmag 15.4 lies 12.8 arcseconds
  away, inside TESS's pixels; Gaia and ZTF resolve it.

So the dimming is seen by two surveys apart, at times neither shares, and is not shaped like an eclipse: consistent with a star that dims
irregularly by up to a quarter of a magnitude, and Gaia DR3's eclipsing class doubtful. Not explained by the searches so far; not a finding.
Its blend at Gaia's resolution, its spectrum and the catalogues of irregular and young stars are not checked (SIMBAD, at CDS, not answering).

*Correction, 26 December 2026, the same day:* the above is wrong. SIMBAD did not answer (CDS and its Harvard copy), but VizieR's Harvard
copy did, every table within 2 arcseconds (`gaia_known.everywhere`, as the reports use): the ASAS-SN catalogue of variable stars (II/366)
lists the star as ASASSN-V J022144.46+543150.3, an eclipsing pair (EB) of period 3.3350 days and 0.25 mag; ATLAS's first catalogue (J/AJ/156/241)
gives 3.3355 days. Gaia DR3's 10.411 days, the period VSX carries, is wrong, and only it, half and twice it were tried here. Folded on 3.3350457
days from ASAS-SN's epoch, Gaia's six fades fall at phases 0.974 and 0.023 (one eclipse) and 0.388 to 0.435 (the other), ZTF's faint
measurements at 0.987 to 0.017 and 0.423, and ZTF's own fold shows both eclipses (0.21 and 0.25 mag), as does ASAS-SN's. **An eccentric
eclipsing pair on a period VSX has wrong; explained.** It is the third star of the local draw whose "does more" is its own eclipses, and the
catalogues of variable stars are now asked for every flagged star before any other looking.

**The other strictly periodic stars, a draw (26 December 2026).** `gaia_known_more.py periodic` (fixed before it was run, 6e288e3; record
`known_more/periodic.json`): 1,000 of the north's 21,221 single, unblended stars VSX lists as pulsing to a clock with a period (drawn: delta
Scuti 773, of them 31 high-amplitude and 13 DSCTC; RR Lyrae 180; Cepheids 24 classical, 6 type II, 2 anomalous and 6 of no subtype;
beta Cephei 9), each on its own period, judged with the local model as above. **Does more 0**, one 3, nothing more 996, not read 1. The three
with one fade each are V0517 Peg (RRAB with the Blazhko effect, whose cycles change in height), Gaia DR3 2028204542117976192 (RRC) and WISE
J202736.4+182416 (RRAB). Planted fades found: at 0.1 mag in 232 of 999, at 0.2 mag in 616 and at 0.3 mag in 609 (outside the star's own
minimum 226 of 914, 591 of 923, 574 of 922): more than among the eclipsing pairs, as a short period fills the phase with visits. So none of
these 1,000 is shown to do more than pulse; a two-visit fade of 0.2 mag or deeper is bounded in about three in five.

## The guard's shallower losses: G down 0.2 to 0.3 mag (25 December 2026)

`gaia_guard.py ... shallow` (fixed before any of their light was read, dec4970) takes the stars whose G fell 0.2 to 0.3 mag, single,
unblended, of no kind from Gaia, through the guard's steps as before (S19's fades under 0.3 mag, the deepest band first). Each group's
list counts VSX's stars before taking them out; in the lowered group's list the count is labelled "with the benchmark", but no benchmark is
added in the shallow band (records in fades/guard_shallow/ and fades/guard_lowered_shallow/, local).

- **Scored 0**: 968 stars, 893 not in VSX. Colours: supported 12, inconclusive 484, against 8, no faint visit 389. None of the 12 has its
  fades shared with the stars beside it, and none a period in Gaia, ASAS-SN or ZTF (3 a long one). Graded: one survey 1, possible 4, not
  explained 7 (4 a likely artefact by the whole-curve test, 3 supported in all bands).
- **Scored above 0, under the search's least**: 274 stars, 47 not in VSX. Colours: supported 13, inconclusive 13, no faint visit 21. None
  shared with the stars beside it, no period. Graded: repeating 1, possible 1, not explained 11 (all supported in all bands).
- **TESS** (`gaia_guard.py tess`), read after, with dips counted only where both of QLP's measures have them, steady in the raw light and
  not beside a gap. Three stars eclipse, each period fitted to TESS's dips alone and Gaia's fades then placed on it, so the fades are a
  test of it, not part of the fit:
  - **3447598698363169792** (G 12.4, not explained): four eclipses of 0.31 mag, 12 to 13 hours, in sectors 19, 43, 45 and 72, every
    one within 0.08 days of a period of 46.8695 days (or twice that, the four being alike). Gaia's fade (MJD 57793.275 and 57793.451)
    falls at phase 0.997 to 0.001: in an eclipse.
  - **1886974094585382912** (G 13.4, one survey): eclipses of 0.44 and 0.37 mag in sectors 56 and 83, one period, 21.69166 days, its
    second eclipse at phase 0.622 (an eccentric orbit), every one within 0.016 days. Gaia's two fades fall at phases 0.614 and 0.627: its
    second eclipse.
  - **2038881040553470976** (G 13.2, possible): eclipses of about 0.14 mag every 2.20698 days in sectors 14, 40, 41, 74 and 81, within
    0.028 days; Gaia's three faint visits fall at phases 0.001, 0.030 and 0.035, inside the 4 to 5 hour eclipse. TESS's light there is only
    20 per cent this star's, so whose eclipse it is TESS alone cannot say; Gaia's fades, in this star's own light and colours, at TESS's
    phase, make it this star's most likely.

  None of the three is in VSX. Of the rest, 1981061503615045888 has one such dip (0.14 mag, 13 hours, sector 57), not enough for a period.
  So of the 25 with their colours behind them, 17 are not explained: 6 scored 0 (4 of them likely artefacts) and the 11 lowered.

**Faint at the same moment as stars degrees away (the same day).** Several of the 11 lowered stars lie together in Cassiopeia (RA 12 to
31 degrees, Dec 61 to 65), and pairs of them, degrees apart, were faint on the same days (MJD 56977, 57403, 58213, 58264 and 58531), which
a fault of Gaia's own transit would do and the neighbour check (a few arcminutes) would not see. `gaia_guard.py together` (fixed after
that was seen and before it was run, 00c2230; supported/together.json, local) asks, for each graded star, whether a star within 5 degrees
whose Gaia light is held here (the 3,533 of the guard's five groups) was faint within 0.01 days of each of its fades, against 1,000 draws
of as many of the star's own normal visits, so that Gaia's scanning of that patch is in both. Shared where half its fades or more are, at
p 0.01 or less.

- **Shallow**: none shared (not shared 12, unsure 13). In the Cassiopeia patch the draws' share is 0.23 to 0.52: at a third to a half of
  any normal visit some held star near is faint, so the days seen together there are what chance gives, and the test is weak there.
- **The deep band, set aside at 0** (the 35 graded, 24 December): 3 shared, 9 unsure, 23 not shared. The three are among the 14 already
  a likely artefact by the whole-curve test, and this test is of another kind: **1940408160675871616** (G 8.9), faint on 8 of its 15 fade
  visits together with 1940365314085131648, 0.4 degrees away and so on the same crossing of Gaia's field; **1802030430434305920** (G 11.1),
  faint with 1803784391998186752 (1.6 degrees) on three transits and with 4250474497131962112 (4.3 degrees) on two; **1892906578292796672**
  (G 13.3), its one fade (two visits) with 1898361839594760704 (3.2 degrees). The benchmark dipper 2082534881979041280 is not shared (0 of
  5 fades), nor 426219983094728320; 990355759799459712 is unsure (0.25 against the draws' 0.50).
- **The deep band, lowered** (5 graded): not shared 3, unsure 2 (2010162896331826944 among them, 0.45 against 0.46).

So the shallow band adds 17 stars not explained to the search's list, all single and of no kind, none in VSX; 3 of the 25 are eclipsing
pairs found by TESS, and none is shown to share its fades with stars degrees away.

*Correction, the same day.* The period step for both shallow groups ran in an environment without pandas, so ASAS-SN and ZTF were not
asked (the run's log says so star by star): "none a period in Gaia, ASAS-SN or ZTF" above is Gaia's alone, and the grades, TESS's word and
the shared check built on it are to be read again. All four are being run again with the surveys; the first records are kept beside
(periods_without_surveys.json and the like). TESS's three eclipsing pairs above stand on TESS's light alone. Run again with them: ASAS-SN and ZTF
find, without TESS, the periods TESS gave, 21.693239 days for 1886974094585382912 and 46.868293 for 3447598698363169792, both now
repeating; 2179802490940248832 repeating still (18.0867 days); no other period. The grades: scored 0, repeating 2, possible 1
(2038881040553470976, TESS's diluted eclipses), not explained 9 (7 a likely artefact, 2 supported in all bands: 1966954666340194944 and
2005653730444983040); lowered, repeating 1, not explained 12 (all supported in all bands). Four that were possible on Gaia's light alone
(3289773978975298560, 3427711801489693312, 4034609681347010560, 1999543572504175360) are now not explained. So **21 are not explained,
14 of them with all bands behind the fade**, not 17; the shared check is unchanged (scored 0: not shared 8, unsure 4; lowered: unsure 9,
not shared 4), none shared.

*Correction, 30 December 2026.* Graded again with Gaia's own light in the events step (see "The guard's grades with Gaia's own light"
below), 1966954666340194944 and 2005653730444983040 are possible, not not explained. So **19 are not explained, 12 with all bands behind
the fade**, all 12 among the lowered stars.

## The guard's fades of 0.1 to 0.2 mag (26 December 2026)

`gaia_guard.py ... shallower` (fixed before any of their light was read, abaacfc) takes the single, unblended stars of no kind from Gaia
whose G fell 0.1 to 0.2 mag through the guard's steps, the surveys asked in the sky environment. Records under `fades/guard_shallower/` and
`fades/guard_lowered_shallower/`; the TESS periods below are looked at after, in each folder's `supported/tess_fits.json`. ("With the
benchmark" in the lists' counts is a label only: the dipper is not among these stars.)

- **Scored 0 by the guard**: 2,520, of them 2,301 not in VSX. Colours behind a faint visit: 26. Grades: not explained 10 (7 a likely
  artefact, 2 inconclusive, 1 supported in all bands), repeating 9, possible 5, one survey 2. TESS:
  - 2067466556153628928 (one survey, G 11.1): 17 dips of 0.09 to 0.10 mag keep 7.844 days, 8 of 0.03 to 0.04 mag fall at phase 0.59 to
    0.64: an eccentric eclipsing pair, Gaia's fade (MJD 58198.78 to 58198.86) at phase 0.996 to 0.005, in its eclipse.
  - 394426947239108352 (possible, G 13.1): four dips of 0.32 to 0.37 mag, too few to fix a period (the longest keeping them is 33.664
    days, where Gaia's fade at MJD 58365.46 to 58365.54 falls at phase 0.008 to 0.010; 25.246 days kept them too). An eclipsing pair,
    its period open. ATLAS lists it only as "dubious".
- **Lowered by the guard**: 2,637, of them 1,026 not in VSX. Colours behind a faint visit: 119. Grades: not explained 95 (supported in all
  bands 83, inconclusive 4, likely artefact 4, one colour alone 4), repeating 13, possible 8, one survey 2, an orbit 1. TESS:
  - 430724888399133056 (one survey, G 11.8): 25 dips of 0.13 to 0.23 mag keep 8.16835 days, the second eclipse at phase 0.686 to 0.696;
    Gaia's fades at 0.688 and 0.709, in it or at its edge.
  - 2034089776897152256 (possible, G 13.0; the star 0.49 of TESS's light there): 29 dips, most 0.07 to 0.08 mag, keep 4.18245 days;
    Gaia's four fades at phase 0.999 to 0.020, in the eclipse. Gaia's blue and red did not see its fades.
  - 4310625720283649536 (possible, G 13.5): six dips keep 7.54445 days, the second eclipse at 0.451 to 0.459; Gaia's five fades at 0.006
    to 0.035 and 0.472 to 0.496. Six dips leave the period less sure.

  None of these five is in ASAS-SN's, ATLAS's or ZTF's lists of variables or in VSX within 3 arcseconds (through VizieR's Harvard copy,
  `catalogues.py`), apart from ATLAS's "dubious"; not thereby new.
- **Shared with stars degrees away** (`together`): scored 0, not shared 14, unsure 12; lowered, not shared 55, unsure 60, shared 4
  (29136100358651136, 370280645395919104, 3119262329919739008, 3426463890152372224, all not explained, so likely artefacts). Of the 83
  lowered stars not explained with all bands behind the fade, 3 are shared, 47 unsure and 33 not shared.

So **105 are not explained in this band, 84 with all bands behind the fade, 3 of those shared with distant stars**: far more than the
deeper bands gave (21 at 0.2 to 0.3 mag). At 0.1 to 0.2 mag Gaia's own scatter, blends the guard lowered for, and small variations weigh
more, and the together check is weak where the share in its own draws is high. These are a list to sort, not leads: TESS's quick-look light
covers 63 of the 83, and their curves have not yet been looked at one by one.

**The 81 not shared, before any looking (26 December 2026).** First, the lists. Every list in `gaia_known.py`, then every table of
VizieR's copies (`gaia_known.py all`, record `known.json`, the kinds drawn out into `fades/known_s19_81.json`). SIMBAD gave no answer
for any of the 81 at CDS, Harvard or IDIA. VizieR's copies answered for 77, in full for 74; 4 had no answer (256146077099229952,
416531876905460992, 2741880600344871808, 3832682614263806720). Several tables that name a star are the samples a team searched, not the
stars it found (Green and others' ellipsoidal scores, IJspeert and others' OBAF and OBA tables, Mowlavi and others' DR2 table, Xu and
others' LAMOST-ZTF table). Each is counted only where its own flag puts the star among the found (a score above 0, a dataset flag).
Counted so, **32 of the 81 are named in a list of kinds or periods, and 49 in none**:

- 14 are in ATLAS's first catalogue of variables, with fit periods of 23 to 1,376 days; one, 4262301119113035136, is in Gaia's cross-match
  of known variables at the same 89.278 days. ATLAS's long fit periods are fits to slow changes and not shown to repeat.
- 3 are in ZTF's periodic catalogue, two of them at 0.998 and 1.001 days, the length of a day, which is the alias of nightly sampling more
  often than a period.
- 2 in ASAS-SN's catalogue (1845479865787531136, also a WISE young-star candidate; 2235677816425568256, also in ATLAS at 770 days).
- 3 are H-alpha emitters in IPHAS; two of those (426276264348003456, 2163580605629385600) are also classical Be candidates in Vioque and
  others' search and in Mei and others' Herbig and Be stars. These have a named kind that fades.
- 10 are WISE young-star candidates (Marton and others 2016), 4 young stars in Kerr and others' groups, 2 in KELT's variables, 2 with flares
  in TESS, and 3 ellipsoidal in Green and others' TESS list.

Second, an order to look at them in: `gaia_triage.py`'s PineForest, told the grades already given, puts 4512803643566213504 first (also in
ZTF's periodic list at 1.0009 days), then 1981411835509844480, 2235677816425568256, 4373309943317788288 and 1979994698143907584
(`fades/triage_s19.json`; held out, 0.71 within cells of like brightness, depth and visits, but the 81 are deeper than most of the stars it
learnt on, so the order is a suggestion). Third, the dates: `gaia_fade_times.py` finds no fade of theirs on a date when stars far apart on
the sky fade together (`fades/fade_times.json`). Being named in a list is not an explanation of the fade: the next step is each star's
light in TESS and the ground surveys, in that order, the listed kind and period held against it. Gaia-HELIX, new to the lists, is being
asked for all 81.

**The 81 looked at one by one (26 December 2026).** In the triage's order: the top 30 and two stars with dips in TESS fully (Gaia's
visits and colours, TESS's quick-look light, TESS from the images for seven stars with no quick-look light, `fades/known_more/look_*.json`,
ASAS-SN and ZTF from the copies kept under `ground/`), the other 49 from the records already held. Record `fades/s19_81_look.json`. As a
control on the ground light, 334 other stars' first ASAS-SN season against 2016 to 2019 gave a median offset of 0.000 mag, the 90th
percentile 0.011, none above 0.08, so the early fades seen on the ground are not an offset of the survey.

| Reading | Stars |
|---|---|
| eclipsing, timed across Gaia, TESS and the ground | 2 |
| consistent with a named kind | 3 |
| fade seen on the ground too | 31 (16 of them with a listed kind held against them; 4 weak) |
| artefact likely | 32 |
| nothing more found | 13 |

- **3741328389295644288 is consistent with an eccentric eclipsing pair of 34.700 days**, two eclipses an orbit: TESS's one dip (0.193 mag,
  4 hours, sector 23) and a ZTF eclipse fall at phase 0.000; Gaia's two fades (0.119 and 0.128 mag) and three ZTF eclipses at 0.461 to
  0.464 (rechecked here from the dates). ASAS-SN, not used to find it, has 13 of its 28 points within 0.06 days of either eclipse more than
  0.06 mag faint and sits flat away from them. Sector 50's predicted eclipse fell in a gap. The guard's own period search had its best at
  34.6989 days and did not pass it. It is in Kostov and others' unchecked list of stars that might eclipse; no list gives it a period.
- **1345818076534104192 is consistent with an eclipsing pair whose period is 732.96 days or a third, fifth or seventh of it**: two
  12-to-13-hour eclipses of 0.113 and 0.116 mag in TESS sectors 53 and 80, 732.959 days apart, and Gaia's 0.111 mag fade with its
  egress 0.18 days later at exactly three cycles before (2.9999). Half the period is ruled out by ZTF steady where its eclipse would be; a
  third, fifth or seventh is not tested. The four other dips TESS's step listed are 0.01 mag dips in sector 79. Also in Kostov's
  unchecked list only.
- **A named kind:** 4262301119113035136, the known 89.278 day variable, its three deepest Gaia fades within 0.01 of one phase;
  2163580605629385600, a classical Be candidate, with a 0.337 day variation of 0.02 to 0.03 mag in TESS; 512110979600661504, an IPHAS
  H-alpha emitter, dimming 0.15 to 0.2 mag on the ground in 2022.
- **Seen on the ground too:** most dim for weeks to months in ASAS-SN or ZTF as well, often less deeply. Among those with no kind listed,
  2080526417828081792 dims 0.10 to 0.16 mag in ZTF on the same nights as Gaia's fades, for 10 to 15 days about every 31 to 32 days in most
  seasons: consistent with a quasi-periodic variable (spots, or a semi-regular), named in no list. The fade on the ground says the light
  is the star's; it does not say what the star is.
- **Artefact likely:** in 30 of the 32 BP and RP fell 2 to 10 times as far as G on the fade visits, with the ground flat. A fade of the star's
  own light puts G between BP and RP. That rule is this look's, not one fixed beforehand, and the guard had read these bands as
  supporting the fade, so they are set aside, not settled. Two more drift about 0.1 mag in Gaia that ZTF and ASAS-SN do not see on the same
  dates; one has visits whose G, BP and RP disagree. All but a few of the 32 were low in the triage's order.
- **Nothing more found:** mostly one or two single visits with no ground night near them; 1003458811667651712 shows no dip in three TESS
  sectors from the images.

So of the 81, 2 are eclipsing pairs newly timed and 3 are consistent with a kind already listed. 31 are fades of the star's own light seen
again on the ground, still to be told apart by kind, 32 are likely artefacts, and 13 stand with nothing more found. In sector 18, dips
at MJD 58791.1 to 58791.3 in three far-apart stars were taken as a fault of that sector.

**Gaia-HELIX for the 81 (26 December 2026).** Asked through VizieR's copies (`gaia_known.py`, record `known.json`), HELIX answered for all
81: 13 are H-alpha emission candidates labelled "Be?", the rest not listed. They are 200851091882354688, 426276264348003456,
466562920141852416, 512110979600661504, 1978498610732122880, 2031835816744481664, 2167962155149347712, 3106347539359161344,
3327364494827054976, 3429204251084846976, 3432947847659764352, 4319240011618476544 and 4512803643566213504 (equivalent widths 1.1 to 4.3
nm; the last found only in the spectrum's second derivative, the first in the triage's order). Ten of the 13 are among the 31 seen on the
ground too. Be stars fade as their discs change, so for these a Be star's fade is a named kind to hold against the light; it is not yet
the explanation.

**The 31 seen on the ground too, told apart by kind (26 December 2026).** From the whole of each star's ASAS-SN and ZTF light, not only
the nights near Gaia's fade: trend, amplitude, scatter against the errors, a periodogram with a false-alarm level from shuffled
magnitudes and the daily, yearly and lunar aliases marked, the shape of the dimmings, ZTF's g against r while faint, and the place on
Gaia's colour-brightness diagram (record `fades/s19_31_kinds.json`; extinction not corrected, so "hot" rests on the reddening). The
readings are "consistent with", not classes proved:

| Kind | Stars |
|---|---|
| Be-like (fades of a hot emission-line star) | 9 |
| quasi-periodic, spotted | 6 |
| semi-regular or irregular giant | 4 |
| dust-like dimmer | 2 |
| single event | 4 |
| unclear | 6 |

- **2080526417828081792 is a giant varying every 31.27 days, not the Moon's month**: ZTF g and r peak at 31.27 days above all 500
  shuffled runs, ASAS-SN's separate cameras give 31.33 days with nothing at 29.53, folded on the lunar month its light is flat, and its
  faintest light keeps one phase in five of eight seasons. Consistent with a semi-regular pulsation or spots on a turning giant
  (absolute G about 0.1, about 5 kiloparsecs). The same ZTF field does hold a lunar signal, in another star.
- **Be-like:** 426276264348003456 fits best, fading and turning bluer together (g against r 0.84), as a Be star's disc going would make
  it; with it 200851091882354688, 3429204251084846976, 2167962155149347712, 1978498610732122880, 3327364494827054976, 466562920141852416
  and 3432947847659764352 (all H-alpha in Gaia-HELIX) and 2012984758571017344 (an IPHAS emitter).
- **3327364494827054976 is fading now**: steady at 13.58 in ASAS-SN g from 2018 to mid-2025 (rechecked here, quarter by quarter), 0.04
  mag down by late 2025 and 0.12 mag down by late 2026, still falling. Across 282 other stars the same late-2026 offset has a median of
  0.001 mag and 0.7 per cent exceed 0.05, so it is not the camera. Only ASAS-SN covers 2026. It is asked of the telescope, once a week
  ([telescope-targets.md](telescope-targets.md), number 20). 1981234642336522368 and 1978498610732122880 dim a little in late 2026 too.
- **Still like the kind searched for:** the two dust-like dimmers, 2071808183999059072 (a hot luminous star, dimming in 2016 and in 2022 to
  2023 with dips inside each, redder when fainter at 1.31 against dust's 1.45) and 2018380611879572480 (a slow 0.1 mag fade from 2015 to
  2021 and a return since, at dust's colour, which a reddened giant's own change would give as well); the four single events; and the six
  unclear. Of these **2031835816744481664 is the deepest and the most like Tabby's star**: irregular dimmings in 2017, 2018 to 2019 and 2020
  to 2021, and 0.18 to 0.21 mag in September and October 2025, seen by ASAS-SN and ZTF (rechecked here: ASAS-SN g 13.09 in early 2025,
  13.25 in mid-2025, 13.15 since). The 2025 dimming is grey (g and r both 0.13), which small-grained dust does not give; a Be star's
  changes, or a dipper behind large grains or thick clumps, would. It is a WISE young-star candidate with strong H-alpha in HELIX (4
  nm), so a young star's dimming is the first kind to test, not a new one.

Data notes: ASAS-SN g carries a 29.5 day signal in several stars, the camera's and used in no class; ZTF's seasons sit at their own zero
points, so a step between seasons is not taken as a colour change; colour could not be tested for 17 of the 31; ASAS-SN's change from V
to g in 2018 falls inside some slow changes; three stars of G 10 to 11 are near ASAS-SN's saturation.

**Tzanidakis and others' ZTF dip search on our own light (26 December 2026).** `gaia_ztf_dips.py`, record `fades/ztf_dips.json`; the
paper's steps (their equations 1 and 2, sections III.2 to III.6) with the choices where it is vague written in the tool. Only 367 of the
529 graded stars and 35 of the 81 have the 50 points in each of g and r it needs; most of the rest are brighter than G 12.5, where ZTF
saturates, and IRSA holds no ZTF light at all for two fainter ones (asked again). Planted skew-normal dips of 0.05 to 0.3 mag at real
times in real light are found as an r peak 87 per cent of the time, borne out in g 56 per cent, and kept by the paper's score 36 per cent:
3 to 18 per cent when shorter than 10 days, 30 to 57 per cent at 10 to 30 days. The not explained have less dip-like ZTF light than the
explained (score AUC 0.36, skewness 0.20, against shuffled grades under 1 in 2,000), as the explained are mostly eclipsing pairs; some
grades rest on ground dips already, so the two are not independent. Of the 81, five have a kept ZTF dip at a Gaia faint visit, every one
long (48 to 933 days): 2080526417828081792 closest, Gaia faint 2.7 days after ZTF's lowest, which is its 31-day cycle seen in both;
2031835816744481664, 2510135366326521728 and 3432947847659764352 18 to 78 days from Gaia's faint visits within slow dips of 0.11 to 0.20
mag; 3106347539359161344 only by a window of 933 days. The search adds a ground second opinion of slow fades here; for dips shorter than
ten days its score keeps too few to tell anything by their absence.

**The 12 that stand, looked at deeper: infrared shape, infrared change, TESS (26 December 2026).** Each star's light from optical to
22 microns against a stellar model, NEOWISE's visits and unTimely's forced photometry against field stars and against the optical, and
TESS from the images (record `fades/s19_12_deeper.json`, every route tried kept in it; read by a helper, the figures below checked
against the record). 2031835816744481664, the most Tabby-like: an excess from J to 4.6 microns (Ks +0.5, W2 +1.1 against Gaia's
21,000 K temperature); its AllWISE colours, and the young-star listings resting on them, are spoilt by a red star of G 12.3 15
arcseconds away, so cool dust is not known; in unTimely the infrared fell 0.12 to 0.28 mag in 2016 and 2017 while the optical was
still normal, and it fell before the optical's 2017 dimming, did not change through Gaia's 2019 to 2020 fade, and recovered by 2018;
TESS (the star 40 per cent of its pixel's light) shows no dip deeper than 0.02 and a 0.365 day signal growing from 2021 to 2024.
With HELIX's H-alpha emission (equivalent width 3.9 nm) and Vioque and others' classical Be probability of 0.49, it is most
consistent with a classical Be star of about B1 to B2 at 4 kpc behind A_V of 2.7, its disc changing; a Herbig Be star with dust is the
other reading. In five other hot stars (4311180733158901760, 1981234642336522368, 2235677816425568256, 2212543434643750784,
2033660696809365888) the infrared brightened while the optical dimmed; clearest in 1981234642336522368, twice, W1 against ASAS-SN V
with trends removed rho -0.92 over 9 visits, W2 0.26 to 0.34 brighter. Heated dust newly near the star and a Be disc building seen
edge-on both fit, and a spectrum taken in a dimming would tell them apart. 256146077099229952 (TYC 3348-1993-1) has a large clean
excess from H to 22 microns and a W1 that follows its slow optical trend: consistent with a young UX Ori-type disc star or a post-AGB
pair in a disc. 1981411835509844480 has a warm excess and its infrared changed by itself, not as a screen would make it. The other four
have no excess and a flat infrared; 2018380611879572480's excess is blending and its fade has interstellar dust's colour, and
344756788629091200's dimming lies at ASAS-SN's saturation. None is checked by a spectrum; all of this is "consistent with".

## Orbits beside odd light: OpenOrbit's whole catalogue against the fade lists (26 December 2026)

S25's first step, needing no archive: OpenOrbit v2.4 read whole (`gaia_open_orbits.py get`, 5,214,430,080 bytes, 4,141,690 orbits) and
every star of the fade lists held against it (`gaia_orbit_light.py`, records `fades/openorbit_ours.json` and
`fades/openorbit_conjunctions.json`). Of 7,752 stars on the lists, 346 have an OpenOrbit row and 301 pass all its tests (flag_bits 0);
23 of those are graded not explained, 66 repeating, 20 orbit. A companion passing in front with a disc or dust would dim the star near
conjunction, which the orbit foretells (true anomaly plus the argument of periastron at 90 or 270 degrees; both counted, as astrometry
cannot tell which is the companion in front; t_periastron counted from J2017.5, checked on Gaia BH3).

- **1345818076534104192 (S19's 733 day pair) has an astrometric orbit of 146.15 ± 0.45 days, inclination 97.5 degrees**, and 732.959 / 5 =
  146.592 days lies 1.0 sigma from it. All three eclipses (Gaia 2016, TESS 2022 and 2024) fall 4 to 13 days after the same conjunction,
  drifting as the 0.44 day shorter period would. So the eclipse period is most likely 146.592 days: the fifth that TESS's sectors could
  not test, now carried by an independent measurement. Its telescope request asks for the eclipse of 18 April 2027
  ([telescope-targets.md](telescope-targets.md), number 19); an eclipse that night settles it.
- **Fades at conjunction among the 15 not explained with fade times:** 3454163607415385216 (254.0 days, e 0.89, inclination 104 degrees):
  its fade of 2017 (two visits of one night) 0.6 to 0.9 days from a conjunction and its later fade 10.2 days from one; two events both
  within 10 days by chance 1 per cent. 2167162161669967360 (134.9 days, inclination 87 degrees), six fades 0.8 to 8.5 days from
  conjunction, chance 0.018; 1944876713370991232 (78.2 days, inclination 83 degrees), chance 0.032. Fifteen stars were tested, so one at
  1 per cent is what chance gives now and then; what counts for these three is that their orbits are near edge-on, as eclipses need. The
  reading to test next is eclipses on the astrometric period, each fade folded on it with the ground light. *Tested the same day:*
  within half a day of each foretold conjunction ZTF has 5 to 15 points per star in g and r, none more than 0.02 mag faint, against
  Gaia's fades of 0.1 to 0.3 mag (ASAS-SN g one point of 0.11 for 2167162161669967360, alone). An eclipse of Gaia's depth lasting hours
  would very likely have caught some of them, so the ground does not bear out eclipses at conjunction for these three; the match of
  their fades to conjunction stands as chance until a fade is seen there again.
- 1861222084858776576 (G 9.6, 604 days, wobble 100 times its error) and seven others not explained with sound orbits have no fade times in
  `events.json` to test.

**DR4 against OpenOrbit for every northern star brighter than G 14** (`gaia_orbit_light.py whole`, record `north/openorbit_vs_dr4.json`;
DR4's solutions as `gaia_everyone.py fetch north` kept them, 2,634,943 rows). Each star's DR4 astrometric orbit (Orbital, AstroSpectroSB1,
OrbitalAlternative, OrbitalPoorlyConstrained) against OpenOrbit's sound one:

| | Stars |
|---|---|
| periods agree (3 joint errors or 2 per cent) | 1,457,405 |
| a DR4 orbit, no sound OpenOrbit orbit | 522,003 |
| periods differ | 565 (26 by a ratio of 2 to 5) |
| an eclipsing solution only in DR4, and a sound OpenOrbit orbit of another period | 367 |
| the same, the periods alike or in a whole ratio | 7 |

Agreement is two fitting methods on the same measurements, not an independent check; the 565 that differ are where one of them has
gone wrong or the star holds more than one orbit. The 367 hold eclipses of a short period (a tenth of them under 250 times shorter than
the wobble, half under 1,300 times, many contact pairs of 0.2 to 0.4 days) and a wobble of years: consistent with a third star on a wide
orbit about an eclipsing pair, which the eclipse timings would show as light-travel delays. Against the whole of VSX (`gaia_orbit_light.py
vsx`, within 3 arcseconds of OpenOrbit's place; record `north/openorbit_vs_dr4_vsx.json`): 341 of the 367 are known eclipsing variables
(140 EW, 97 E, 64 EA), whose wobble VSX does not record, and 26 are not in VSX; of the 565 that differ, 112 are in VSX, 70 of them as
spotted turning stars (ROT), where light moving across the star can move its light centre and so bend or make an astrometric orbit,
the first thing to test there. The 26 eclipsing pairs with another wobble that VSX lacks, through every list and copy
(`gaia_known.py all`, record `known.json`, every list answering on 26 to 27 December): 15 are named variable somewhere (ATLAS's
variable stars 9, the TESS program-picked eclipsing lists 7, ASAS-SN's 1, SIMBAD's eclipsing or variable labels 3; a star can be in
several), and 11 are in no variable list, SIMBAD giving a plain star or nothing. None of the lists records the wobble, so each of the
26 holds an eclipsing pair whose third star, if the wobble is one, is not yet catalogued; the eclipse times on the ground, which a
third star would push early and late by its orbit, are the next test.

*The eclipse times (27 December 2026,* `gaia_triple_timing.py`*, record `north/triple_timing.json`).* Each ZTF season's eclipse time,
from that season's folded light laid on the whole curve, against the line-of-sight curve that OpenOrbit's orbit foretells for the pair
(its shape fixed by the orbit; its size, sign and a straight line fitted), with the seasons' times shuffled 2,000 times as the control.
Of the 26, 7 had too little ZTF light or fewer than five seasons, 15 have timing errors too large against any curve that fits them, 3
show no sign of the wobble, and one moves with it: **1821462614865686144**, a pair of 0.340 days with a wobble of 1,597 days (e 0.44).
Its eclipses run 18 minutes early in 2021, 12 late in 2023 and 15 early in 2025, as the orbit's curve has them, 24 minutes from
earliest to latest; 2 of 2,000 shuffles fit as well. The curve leaves more scatter than the season errors allow (chi squared 191 for 5
degrees of freedom, so the true errors are nearer 3 minutes than 0.5 to 1), which the shuffles share. Consistent with a third star
about 1.5 AU times the sine of the inclination from the pair's centre of mass in light-travel terms, on the orbit Gaia's astrometry sees;
in no variable list but ATLAS's, and no list records a third star. Two methods on Gaia's measurements gave the orbit; the ground's
eclipse times are an independent check of it, though one with eight points.

The same for the 341 that VSX lists (`gaia_triple_timing.py vsx`, record `north/triple_timing_vsx.json`): 87 too little ZTF light or
fewer than five seasons, 164 timing errors too large, 72 no sign, and 18 whose eclipses move with the wobble's orbit at a chance under 1
in 100, where 254 timed stars would give 2.5 by chance; for 10 of them no shuffle in 2,000 (or 1 or 2) fit as well. Their pairs turn in
0.28 to 2.6 days and their wobbles in 745 to 1,778 days, the eclipses moving 5 to 21 minutes from earliest to latest. These are known
eclipsing stars whose third star, as far as VSX records, is not known; the lists of triples found by eclipse timing (Kepler's, TESS's,
the OGLE fields) are the check still to make before any is called new.

*The 19 through every list (27 December 2026,* `gaia_known.py all`*, record `known.json`).* VizieR's search of all its tables answered
whole for 16 of the 19 (48 to 83 tables each): none is in a catalogue of triples, of eclipse timing changes or of orbits, and Gaia DR3's
own non-single-star tables give 5 of them an eclipsing solution and none an astrometric orbit, so the wobble first appears in DR4.
Not yet known: SIMBAD, and with it the papers on each star, answered for 1821462614865686144 only (not in it); for the other 18 no copy
answered, in two runs an hour apart and asked again by hand (Strasbourg 404, Harvard no reply in 60 seconds, IDIA's connection timing
out); and VizieR's whole search did not answer for 2052448120675414016, 4555407794936441088 and 1901461328513397760 in either run. Until
SIMBAD answers, these are eclipsing pairs whose third star no catalogue searched records, not stars shown to be new.

*Asked a third time (27 December 2026, 06:11 UT,* `gaia_known.py --wait=60 all`*, after an hour's wait; record `known.json`).* SIMBAD again gave no answer for any of the 19 from any copy, and VizieR's whole search again did not answer for 2052448120675414016, 4555407794936441088 and 1901461328513397760; for the other 16 it answered whole again (47 to 84 tables). The rows of the named lists are as before, so the paragraph above stands: SIMBAD, and the papers on each star, are still not yet known. Asked a fourth time at 10:45 UT the same day (places from `known.json`, Gaia's archive then refusing every query): SIMBAD gave no answer from any copy for any of the 19 again, so it has not answered since 04:10 UT. Asked a fifth time at 17:45 UT (after a six-hour wait, `gaia_known.py --wait=360 all`): still no answer from any copy for any of the 19.

*The 19 timed again in ASAS-SN's g (27 December 2026,* `gaia_triple_timing.py asassn`*, record `north/triple_timing_asassn.json`),* a
second survey with its own cameras and photometry. ASAS-SN has no light for 6 (not matched to its stars) and too little for 1; for the
other 12 it finds none whose eclipses move with the orbit beyond chance (its chances 0.04 to 0.85). Season by season against ZTF, its
eclipse times agree for 1810190967073902720 (Spearman rho 0.81 over 8 seasons, p 0.015) and 426921265357746944 (0.76, p 0.028), loosely
for 1984653986046332672 and 2034767630141100800 (0.64 and 0.69, p near 0.07), and not for the rest; with 12 compared, two at p under 0.03
is little more than chance gives. ASAS-SN's seasons jump by 20 to 80 minutes now and then where ZTF's do not, so it is too coarse to
undo ZTF's timings, but it does not bear them out either. **1821462614865686144 rests on ZTF alone:** ASAS-SN agrees with its early
2021 eclipses (32 minutes early) and not with its late 2023 ones (34 minutes early, not late). So the 19 stay candidates whose ZTF
eclipse times follow their wobble; across the population that excess (18 where 2.5 were expected) is the result, and no single star is
shown to hold a third star until its eclipses are timed again, by the telescope or by TESS. *TESS tried the same day*
(`gaia_triple_timing.py tess`): none of the 19 has MIT's light curves, which reach about TESS magnitude 13.5; they are G 14.4 to 17.5
(median 15.9), and 9 of them hold under half the light of their TESS pixel. TESS's images could be measured for the brightest few, but
at that brightness and crowding they would not time eclipses to minutes; a telescope timing of a few eclipses of the brightest
(1810190967073902720, G 14.6, and those agreeing in ASAS-SN) is the check within reach.

**974684558008130944 (S12) against OpenOrbit's astrometric orbit (27 December 2026).** OpenOrbit gives it an orbit that passes all
its tests: 31.977 ± 0.011 days, eccentricity 0.23 ± 0.08, omega 293 ± 15 degrees, inclination 91.0 degrees (DR4's own Orbital solution
31.9756 days, its SB1 31.9703). Its conjunctions fall at 1 January 2027 00:39 and 18 January 20:44 UTC, 6.4 hours after the deep
eclipse the request foretells (31 December 18:15) and 25 hours after the shallow one (17 January 19:18); both inside the orbit's own
1.3 day error in its periastron time. Between the two eclipses the orbit gives 0.558 of a turn, the light 0.533. So Gaia's astrometry,
a measurement apart from TESS's and the ground's light, sees an edge-on orbit at the eclipses' period: the pair's period and eclipses
are borne out, and the request's dates stand (the ground's timing, not the orbit's, sets them). Tested on the 19 of them with a period in VSX: OpenOrbit's period is 0.66 to 1.0 times
the rotation period for 11 (0.75 to 1.0 for 10), where DR4's periods lie scattered and mostly longer (0.86 to 249 times). So OpenOrbit's
orbit for these is consistent with spots moving the light centre as the star turns, a little short of the period VSX gives (as spots at
other latitudes of a star turning faster at its equator would make it), not with a companion, and it passed all of OpenOrbit's tests;
an OpenOrbit orbit near a spotted star's rotation period is not to be taken as a companion. Across the whole population
(`gaia_orbit_light.py spots`, record `north/openorbit_spots.json`): of 1,470,907 sound OpenOrbit orbits among the stars DR4 gives an
orbit, 10,593 belong to VSX's spotted or active stars with a period (ROT, BY, RS; 430,198 such stars in VSX). For 722 of them the orbit's
period is 0.5 to 1.1 times the rotation's, where the same periods shuffled among the same stars give 132 on average and 161 at most in 500
draws. So about 590 orbits that both fits agree on are consistent with spots, not companions: two fitting methods agreeing does not
remove an orbit the star's own light makes. None of either list is on the fade lists. Still to check: the lists of known triples and of eclipse
timing changes.

*The differing periods against the stars' velocities (27 December 2026,* `gaia_orbit_rv.py`*, the test fixed before any velocity was read, 1a27944; record `north/openorbit_vs_dr4_rv.json`).* A spectrograph's velocities do not share Gaia's astrometry, so they can say which period is right where the two fits cannot. APOGEE DR17's 2,578,834 good visits reach 24,260 of the 1,457,970 DR4 orbits with a sound OpenOrbit orbit, but only 4 of the 565 that differ have the 6 visits the test needs. Calibrated on the 4,157 agreeing stars with 6 visits, each against a decoy period: the shared period wins 1,071 of the 1,424 decided (75 per cent), 2,011 are undecided and 722 show no orbit, so a single star's preference is a lean, not a verdict. Of the 4: 1472073210044879104 (DR4 11.38 d, OpenOrbit 9.89 d, 6 visits over 1,783 days) follows OpenOrbit's period (chi-square 7 against 1,476, 12,069 for a constant velocity); 573937033817744512 (DR4 64.2 d, OpenOrbit 195.4 d, three times as long; 37 visits) leans the same way (1,206 against 2,435), though neither circular orbit fits it well; 3814845477644437888 (453 d against 439 d, visits over 20 days) cannot tell them apart; one shows no orbit. APOGEE settles nothing for the population: the differing orbits are mostly faint for it or outside its fields.

*The differing periods against Gaia's own velocities (27 December 2026,* `gaia_orbit_rv.py dr4`*, fixed before the run, 8860728; record `north/openorbit_vs_dr4_rv_gaia.json`).* DR4 publishes the velocity of each passage, measured by its spectrometer apart from the astrometry both fits use; they are an independent check wherever DR4's orbit did not use them (Orbital and its two variants), and no check for AstroSpectroSB1 orbits, which were fitted to them. All 565 and 600 agreeing stars of the independent kinds (drawn with the seed fixed) were read, none failing; 421 and 249 had the 6 valid passages the test needs. Calibration: the shared period beats a decoy in 57 of the 66 decided (86 per cent; 39 undecided, 144 showing no orbit). The 293 independent stars whose periods differ by no whole ratio: the velocities follow OpenOrbit's period for 209, DR4's for 7, neither for 17, and show no orbit for 60; of the 21 in a whole ratio, OpenOrbit 15, DR4 1, no orbit 5. Where the velocities follow OpenOrbit, its period is under 10 days for 191 of the 209, and DR4 put 109 of those at 10 to 13 days. DR4's Orbital solutions start at 10.003 days (none of its 1,582,198 northern ones is shorter, and its AstroSpectroSB1 ones start at 10.005); OpenOrbit has no such floor. So most of the disagreement is consistent with orbits shorter than DR4 allows its Orbital solutions, fitted by DR4 at a longer period just above its floor and borne out at OpenOrbit's by the velocities: a DR4 Orbital period of 10 to 13 days that OpenOrbit fits shorter is to be taken at OpenOrbit's. Where the 7 follow DR4, three are periods of years (DR4 1,105 to 2,531 days), long against the velocities' span, and four are of 10 to 111 days. The 107 AstroSpectroSB1 orbits that differ go 80 to DR4, 17 to OpenOrbit and 10 to neither, as orbits fitted to the same velocities must, and test nothing. This is a check of the two fits, not a finding about the stars: none of the differing orbits is a new kind of system for it.

*The DR4 orbits OpenOrbit does not bear out, against Gaia's velocities (27 December 2026,* `gaia_orbit_rv.py rejected`*, fixed before the run, 1d825ba; record `north/openorbit_rejected_rv_gaia.json`).* Of 1,855,027 northern DR4 orbits of the kinds fitted without the velocities, OpenOrbit flags 75,952 and does not hold 425,333. 600 of each, drawn with the seed fixed, set against a decoy period as the agreeing stars were: of those with 6 valid passages, 31 per cent of the flagged show an orbit in their velocities (80 of 260) and 38 per cent of those OpenOrbit lacks (89 of 236), against 42 per cent of the agreeing (105 of 249); where the test decides, DR4's period beats the decoy for 73, 79 and 86 per cent (38 of 52, 38 of 48, 57 of 66). Only the flagged differ from the agreeing beyond chance, and only in showing an orbit (Fisher's exact test p 0.010; their period's wins p 0.10; those OpenOrbit lacks p 0.35 and 0.32). So DR4 orbits that OpenOrbit does not hold are borne out by the velocities about as often as the ones it agrees with, and those it flags somewhat less: its flags pick out weaker orbits, not mostly false ones. Whether a star shows an orbit at all depends on its brightness and how far it swings, which the three groups were not matched on, so this is a comparison of shares, not a measure of how many orbits are real.

*Correction (27 December 2026) to "DR4 against OpenOrbit for every northern star brighter than G 14" above and the paragraphs after it.* `gaia_everyone.py fetch north` puts the G 14 limit on the stars it reads, not on DR4's orbit table, which it reads whole for the northern sky: the 2,634,943 rows are every DR4 two-body solution north of -5 degrees, of any magnitude (OpenOrbit's G for the 1,553,587 of them it holds runs 9.4 to 17.4, median 14.5). The comparisons and their counts stand; only the population is wider than written.

*OpenOrbit's orbits that DR4 does not give, against Gaia's velocities (27 December 2026,* `gaia_orbit_rv.py ooonly`*, fixed before the run, 79085b4; record `north/openorbit_only_rv_gaia.json`).* Of OpenOrbit's 582,850 sound orbits of stars north of -5 degrees brighter than G 14 (by its own place and magnitude), 30,751 belong to stars for which DR4 gives no two-body solution of any kind. 600 drawn with the seed fixed, each OpenOrbit period set against a decoy: 560 have 6 valid passages; 48 per cent show an orbit (270 of 560), and where the test decides OpenOrbit's period wins 90 per cent (201 of 223), against the agreeing stars' 42 and 86 per cent. These are brighter on the whole than the agreeing stars (whose sample was not cut at G 14), which helps velocities show an orbit, so the shares are not to be set against each other closely; but OpenOrbit's orbits that DR4 lacks are borne out by an independent instrument at least as often as the orbits both agree on. They are orbits DR4's pipeline left out, not new kinds of system.

*GAMS's weighing of DR4's orbits (27 December 2026,* `gaia_gams.py`*, fixed before the run, 3b7879e; its candidate rule found written the wrong way round by the first run and corrected before the second, c58f19b, the first record kept as `fades/gams_before_direction_fix.json`; record `fades/gams.json`).* GAMS copies DR4's orbits and weighs each by its astrometric mass-ratio function: an orbit above the limit a main-sequence companion can reach has a companion too faint for its mass (a triple's inner pair, or above the triple limit too, a dark body). It refits nothing, so it is no check of DR4's periods. A candidate: status ok, the three DR3 cuts passed, no fit warning, P_MS at most 0.1. Of every northern GAMS row of these solution types, 41,170 of 1,979,785 are candidates (2.1 per cent). Of the 565 orbits where DR4 and OpenOrbit fit different periods, 4 are (0.7 per cent): GAMS's candidates do not gather on the disputed orbits, so a dispute does not by itself make them. Of the 529 graded fade stars, 133 have a GAMS row and 1 is a candidate, against 2.8 expected at the population's share: 4268449759931040128 (not explained; DR4 orbit 437.6 days, P_MS 0.0, P_TR 1.0, primary 1.6 Suns, q at least 0.71), above the main-sequence limit and below the triple limit, so a companion too faint for its mass but not beyond what an inner pair of stars can be; it is the star whose infrared glow is a cloud's (above). None of the graded stars is above the triple limit.

*PineForest's order beside Gaia's map of behaviour (27 December 2026,* `gaia_triage.py beside`*, fixed before the run, d9d8afb; record `fades/triage_beside_map.json`, S26).* 429 of the 479 graded stars are in DR4's map, all in its bright model (134 not explained, 295 explained). The map's aloneness ranks the not explained below the explained: AUC 0.358, and 0.446 within matched cells of median G, depth and measurements (1,166 pairs). PineForest's held-out score on the same stars ranks them above: 0.641, matched 0.692. The two orders barely agree (Spearman 0.14, p 0.003). So the map, which sees light folded at its period and the spectra, finds the repeating and eclipsing stars the more unusual, as S20 found; for stars whose oddness is a few fades it is no guide, and not even a weak one. PineForest's held-out lead over chance within matched cells stands as before (0.706 on all 479), and remains an order to look at stars in, not a rule that chooses them.

*Dippers among fainter dwarfs (27 December 2026,* `gaia_ztf_dips.py --dwarfs`*, fixed before any light was read, 5751193; the draw's reading changed, not its stars, in a636995 to 777ce06, and the light's source in fe2b55f and abe93fe; records `fades/ztf_dips_dwarfs.json`, `gaia_overlap/dwarfs_sample.json`, `known.json`; S19).* The search the dipper review left for stars fainter than the search's G 14: Tzanidakis and others' own dip score and cuts (log10 S > 3, skewness > 0.6) on 3,000 main-sequence stars north of -5 degrees, G 14 to 17 (parallax over five times its error, RUWE under 1.4, BP-RP 0.5 to 2.2, absolute G 3 to 8 from the parallax, not dereddened), drawn at random from the 288,013 such stars in 80 HEALPix level-5 pixels drawn at random (ESA's DR4 copy answered some pixels, ESA's and GAVO's DR3 the rest while DR4 refused). Their ZTF light came from ZTF DR24's HATS files in one crossmatch per batch (IRSA's per-star service took one to two minutes a star): catflags 0 only, without the smeared and hazy cuts of the listed stars' light, which those files cannot make. Tzanidakis and others' 81 candidates, read the same way, are the stars that must come back: 35 of the 81 pass both cuts (43 per cent), 37 score over the cut and 59 have a kept dip; so the reimplementation on this light finds a little under half of what they found. Of the 3,000 dwarfs, 2,832 have enough ZTF light; 102 have a kept dip, 8 score over the cut and 2 pass both (0.07 per cent), neither with a dip on a night other stars share. Both went through every list (`gaia_known.py all`; SIMBAD gave no answer, VizieR's whole search answered): **4308008745184024704** (G 14.9, absolute G about 6.5), a single slow sag of 0.23 mag over about 300 days in 2019 to 2020, is in VSX as an RS CVn star from Gaia DR3's classes, and a spotted active star's slow change is its first explanation. **431432080532086784** (G 16.1, 1.4 kpc, in the Galactic plane at b 0.6 degrees, about 5,700 K, log g 4.25, [Fe/H] -0.49 from Gaia's spectra) dipped 0.15 mag for about a month in August 2021 and 0.16 mag in a broad dip in autumn 2022, borne out in g; it is in Chen and others' ZTF periodic variables at 1.503 days with an amplitude of 0.04 to 0.06 mag, and IPHAS lists it with H-alpha excess (r - H-alpha 0.33). Consistent with a chromospherically active star; its two dimmings are in no list searched, which does not make it new. So among fainter dwarfs drawn without regard to the search's rules, dips that pass Tzanidakis and others' cuts are rare (about 1 in 1,400) and the two found are active or spotted stars, neither like Tabby's star. Where their 46 others are lost (read from the same record): 22 have no kept dip, 21 of them with an r peak that g did not bear out within two days, had under three measurements or was under 1.5 days wide; 21 have kept dips scoring under the cut; 3 fail on skewness alone or with the score. So the light holds their dips and the losses are in the steps the paper leaves partly unnumbered (how g bears a dip out, which fits are lowered); the rate among the dwarfs is to be read against that recovery of about a half, not as a count of dippers.

*Each explained star's other fades, graded one by one (27 December 2026,* `gaia_behaviours.py`*, fixed before the run, e5c36e8, its band step added after the first pass and fixed before it ran, b8f5c2c; record `fades/behaviours.json`; S17).* A grade speaks for the fade its period was timed from; Gaia saw many of the same stars faint at other times. Of the 331 stars explained by a period (3 skipped for want of a curve or the grading's fade), 185 have other fades, 387 in all, each set against the period from the explained fade and the half width the grading used: 150 fall in an eclipse, where chance gives 13.4, so the periods hold well beyond the fade they were timed from; 17 at half phase (13.4 by chance); 220 outside both. The fades outside are shallower (median 0.044 mag against 0.066) and commoner where the period is long and the eclipse narrow against it (an outside share of 18 per cent at 1 to 5 days, 72 per cent over 30), as faint noise just over the bar would be; so each other fade was judged in blue and red light as the explained fades are: 121 of the 150 in an eclipse are supported by all bands (81 per cent), and 109 of the 220 outside (50 per cent; 37 likely artefacts, 68 with too few colours). 71 explained stars keep a fade outside their eclipses that all bands support (58 repeating, 6 eclipses in TESS, 3 orbit, 2 one survey, 2 TESS with the period fitted with the fade). Of the 26 with two or more such fades, 10 have them all at one phase within an eclipse's width, as a second eclipse on an eccentric orbit, away from half phase, would put them: 519576350012736640, the deepest outside (0.634 and 0.072 mag), has both 8.5 to 8.7 days after an eclipse of its 20.57-day period. The rest are behaviours the explanation does not cover, each still to explain: an eccentric second eclipse, a period drifting over Gaia's span, spots or a third star come first, and none is a discovery for being here. The two giant eclipsers (469659419765261312, 904.63 days; 2056352761339940608, 507.36 days) are among them, a giant's own variation being the first thing to rule out. On the ground (`gaia_behaviours.py ground`, fixed before the run, 6a903e7; record `fades/behaviours_ground.json`): of the 109 supported fades outside, 98 have no ASAS-SN or ZTF measurement within a day (most fall before ZTF began), 7 are faint within a day, 1 not seen within two hours, and 3 seen at the same moment, so the star's own: 2056352761339940608 (the 507-day giant eclipser, 0.107 mag on MJD 58821.1, ASAS-SN), 463091555772722048 (eclipses in TESS at 27.48 days, 0.132 mag on MJD 58750.5, ASAS-SN) and 2216506693025512704 (repeating at 12.44 days, 0.047 mag on MJD 57502.6, ASAS-SN). These three are the first to look at one by one. Looked at (27 December 2026, by hand from the records named): 463091555772722048's fade falls 0.06 days from the middle of TESS's other eclipse kind (`tess_times.json`, 13.742 days, 0.32 days long), so the grading's 27.48 days is twice the period and the fade is its other eclipse, explained; ASAS-SN was 0.13 to 0.18 mag faint 0.04 days after it. 2216506693025512704's two Gaia fades outside sit at phases 0.373 and 0.359 of its 12.435 days; folded there, ASAS-SN's 46 measurements have a median 0.033 mag faint, 54 per cent over 0.03 against 6 per cent elsewhere and 8 per cent at half phase: consistent with a second eclipse of an eccentric orbit, the behaviour explained by the same pair. 2056352761339940608's fade falls 7.9 days from the nearest of TESS's 169.145-day eclipses (0.89 days long), outside it; ASAS-SN shows the star about 0.08 to 0.10 mag faint over some twenty days around it (medians by ten days: 0.03, 0.10, 0.08, 0.03), a slow fade of the kind a giant's own variation makes, not an eclipse, and still its own behaviour to explain. Folded (`gaia_behaviours.py fold`, fixed before the run, e5146e8; record `fades/behaviours_fold.json`): each of the 109 put to ASAS-SN and ZTF folded on its star's period, at the fade's own phase. 82 repeat there (binomial chance at most 0.001 and the faint share over twice that elsewhere, in one survey or both), in 58 stars, 51 of them with every such fade repeating: 51 of the 82 lie away from both eclipse and half phase, as second eclipses of eccentric orbits do; 20 lie within 0.05 of half phase and 11 within 0.05 of the eclipse, so there the grading's half width was narrower than the eclipse. These are the pair's own eclipses, explained by it. 17 fades, in 16 stars, have ten or more measurements at their phase in a survey and do not repeat (the deepest: 245317403694129536, 0.208 mag at phase 0.655 of 17.27 days; 4299112489198308096, 0.157 mag at 0.356 of 34.79 days, whose other fade repeats at 0.888); 10 have too few. So 20 explained stars keep a fade that is neither in an eclipse nor shown to repeat; they are what S17 leaves to explain, one by one. Looked at one by one (27 December 2026, from `behaviours.json`, `behaviours_fold.json` and `behaviours_ground.json`): seven have too few measurements at the phase for the fold to say anything, five of them long-period giants or a bright star (469659419765261312 and 1983808186729549696, the giant eclipsers; 2056352761339940608, five fades through late 2019, its slow variation; 1479894551649504000, G 8.6; 413179740833795840's 2014 fade, its period 7.999999 days a likely alias of its sampling); five not repeated lie within 0.05 of phase 0, beside the eclipse, where a period error over the years from the timed fade moves an eclipse (3105551973975924480, 2038945052742009856, 4585481774421353984, 413179740833795840, 413850099328828928); five lie within 0.05 of a phase where the same star's fades do repeat (1946519486822618112, 413850099328828928's 0.619 beside its 0.653, 410877187378586752 near half phase, 461274990766672384's 0.650 beside its 0.698, 2059160295583681152 apart), shallow (0.032 to 0.045 mag) and read as the same eclipse's edge. That leaves single fades none of this covers: 245317403694129536 (0.208 mag on MJD 57681.6, phase 0.655 of 17.27 days; 2 of 18 ASAS-SN measurements faint there, too few to rule a repeat out), 4299112489198308096 (0.157 mag on MJD 58437.4, 22 days before its explained fade, at phase 0.356 of 34.79 days, where 16 of 459 ASAS-SN measurements are faint against 2.2 per cent elsewhere, so not a repeating eclipse), and five shallower (1863069023879535744, 427810632824252928, 3380139678566246400, 1961649488372870656, 2033807138011135488, 0.032 to 0.054 mag). No ground survey measured either of the two deeper ones within a day. Each is supported by all of Gaia's bands; neither is shown to be more than a single event, and an event once, unmatched, cannot be told from a fault Gaia's bands share or a passing third body without more light. *Slow fades and colour changes (27 December 2026,* `gaia_behaviours.py slow`*, fixed before the run, 7640116; two reading fixes, the test unchanged; the matched control added after the first result and fixed before it ran; record `fades/behaviours_slow.json`).* Each graded star's sound visits by year, faint visits and, for a star explained by a period, its eclipses and half phase left out; a change is a range of the yearly medians of 0.05 mag or more and 5 errors or more, in G or in BP - RP. Of 529 graded stars, one has a change: 1957291299160501760 (repeating, 13.72 days), 0.053 mag in G (7.2 errors), its colour steady. Ordinary northern stars (4,794, from `gaia_inject.py sample`) change more often, 131 in G (2.7 per cent) and 67 in colour, but a fade is found against a star's own scatter, so the graded stars are quiet ones: matched five to each in scatter and brightness, 1,548 ordinary stars give 4 in G (0.26 per cent) and 6 in colour (0.39), against the graded 1 in 529 and none. The graded stars change slowly no more than ordinary quiet stars do; no slow fade or colour change sets any of them apart. *Timing changes (27 December 2026,* `gaia_behaviours.py timing`*, fixed before the run, 8f29b0c; record `fades/behaviours_timing.json`).* Each of the 331 explained stars' eclipses timed season by season in ASAS-SN's g and ZTF's light, folded on its period, a straight line (the period's error) taken out, and the times fitted by a parabola against a line, each star's seasons shuffled 5,000 times as its control. 165 have periods over 30 days, too few eclipses in a season to time; 27 had too few seasons with measurements in an eclipse; 139 were timed, 135 in ASAS-SN (median error 12 minutes a season) and 47 in ZTF (9 minutes), 43 in both. None has a timing change: the smallest shuffle chances are 0.0074 (1844957357245349632, ASAS-SN) and 0.0072 (3352868319867147520, ZTF), against 0.001 for one survey, and no star reaches 0.01 in both; 1 of 135 ASAS-SN tests and 1 of 47 ZTF tests fall at 0.01 or under and 7 and 3 at 0.05, as chance gives (1.4 and 0.5; 6.8 and 2.4). Among the eclipsers with periods up to 30 days, no period is shown to change by more than some tens of minutes over the surveys' eight years; the long-period ones are not tested by this step. *The long periods, each eclipse timed by itself (27 December 2026,* `gaia_behaviours.py timing long`*, fixed before the run, 16bd9a3; record `fades/behaviours_timing_long.json`).* Of the 165 with periods over 30 days, 117 have fewer than five eclipses with three measurements inside them in either survey (their eclipses last 0.1 to a few days and the surveys see a star about once a night), so they are not timed; 48 are, 47 in ASAS-SN (median error 139 minutes an eclipse) and 7 in ZTF (103 minutes), 6 in both. None has a timing change: no test reaches 0.01, the smallest 0.011 (4316459385387746816, 31.29 days, ZTF; 0.066 in ASAS-SN), and 2 of 47 ASAS-SN and 1 of 7 ZTF tests fall at 0.05, as chance gives. With errors of about two hours an eclipse, only changes of several hours over the surveys would show. S17's behaviours are now each graded for the stars the light allows: extra fades, slow fades and colour changes, timing; the 117 long-period eclipsers not timed need TESS's eclipses or a telescope's.

*The second way held out (S24, 27 December 2026,* `gaia_second_way.py held`*, fixed before the run, 3358a2b; record `second_way/held_top100.json`).* The crowd of 103,116 split at random in halves of 51,824 and 51,292, a forest fitted on each. Scored by the other half's forest and by its own, the held half's matched ranks agree (Spearman 0.999), and 94 of its 100 colour-backed oddest are the same under both: the ranking does not hang on which stars the forest was fitted on. The planted part failed as fixed: made-up events in stars of the held half were listed more often than in `plant.json` (by up to 0.24 at 1.0 mag, against the 0.05 allowed). Its bar was the 100th colour-backed star of a half crowd, further down the list than the whole crowd's (matched rank 0.991 against 0.9953), so more passed; the shares were higher, not lower. Run again with `plant.json`'s own bar (`gaia_second_way.py bar`, added after that failure and fixed before this run, 1aaf066; record `second_way/held_bar.json`): every kind's listed share at 0.3 and 1.0 mag within 0.045 of `plant.json`'s (the largest a steady 1 mag fade, 0.838 against 0.883; a 200-day dip 0.68 against 0.68, eclipses every 30 days 0.23 against 0.21). At the same depth of its list, the second way finds made-up events in stars it was not fitted on as often as in those it was. The first run's failure stands as its result; the second is a comparison chosen after it.

*Astromer 2 on the surveys' light (S24, 27 December 2026,* `gaia_astromer.py`*, fixed before the run, 20ad80a; record `second_way/astromer.json`).* Tried before only on Gaia's sparse visits, it read here the graded stars' held ZTF curves (409 stars, 117 not explained, 223 repeating) and ASAS-SN curves (520; 147, 256), against plain light-curve measures of the same curves. An isolation forest on its embeddings ranks not explained above repeating at chance (AUC 0.493 in ZTF, 0.489 in ASAS-SN), below the plain measures' forest (0.557, 0.635); told the classes, a five-fold fit does about as well from either (ZTF 0.819 against 0.854, ASAS-SN 0.787 against 0.774). Brightness alone and the number of measurements alone give 0.47 to 0.54. By the rule fixed first (both AUCs 0.05 over the plain measures'), Astromer 2 does not add to them on either survey and is set aside for this use: what tells the not explained from the repeating is held as well by the plain measures.

*The variables that change cycle to cycle, against their own ground level (S18, 27 December 2026,* `gaia_known_more.py irregular`*, fixed before any of their ground light was read, 81f6727; record `fades/known_more/irregular.json`).* The 90 stars of `known_more.json` whose VSX type is not strictly periodic and which were read. 71 have no Gaia fade borne out in BP and RP by the rule. The other 19 have 52 fades between them. 35 of those fades have a ground level from ZTF or ASAS-SN over the 15 days around them, and 8 lie within it (the star was that faint for weeks). Of the 44 left, none is seen at its moment in either survey and none is not seen there: 35 have no measurement within hours, and 9 are faint twice or more within a day but not at the moment, which the rule does not count as seen. Verdicts: its own swing 4 (NY Cam, TW Del, ZTF J064848.00+153243.9, ASASSN-V J190016.94+171438.0), unmeasured 15, no fade 71; none does more and none is not seen. So no star of these types is shown to do more than its own changing light, and the 15 unmeasured cannot be judged from the surveys' cadence. ZTF did not answer for 29 stars (timeouts, and 6 where Gaia's archive gave no position); 8 of them are among the 19 with fades. Their ZTF light is read again by the same rule when it answers. The first record is kept as `irregular_first.json`.

*The share each pathway finds that the other does not (S24, 27 December 2026,* `gaia_second_way.py compare`*, fixed before the run, 4cdc742; record `second_way/compare.json`).* A measurement, with no criterion to pass. The search's own rule here is gaia_fades.py's rule on a star's summary, then a second measurement, not two levels, and both colours (gaia_inject.py's stages); VSX, close doubles and Gaia's classes are not asked, so this compares the rules, not the lists. **Real stars**: of 103,161 stars of both draws read both ways, the search's rule takes 631 and the second way lists 100; 23 are taken by both, 608 by the search only and 77 by the second way only. Of the 46 that are in the search's own list, the rule as recomputed here takes 27 and the second way lists none. **Made-up events** in 1,000 stars neither pathway takes as they are (seed 20261228): the second way finds almost nothing the search's rule misses, except two kinds. A steady fade over the whole span at 1 mag is listed by the second way only in 869 of 1,000 (the search's fade rule takes 1), though any of gaia_everyone.py's measures takes 818 of those 1,000, so the whole search would not lose it. Eclipses every 3 days at 1 mag are found by the second way only in 146 (search only 110, both 75). Everything else the second way finds by itself stays under 6 per cent: a 200-day dip at 1 mag 58 (both 638, search only 259), and 50-day dips, eclipses every 30 or 300 days and many short dips 0.5 to 2.4 per cent at 1 mag. The search's rule alone finds most dips at 0.1 and 0.3 mag, where the second way lists almost none: for example a 200-day dip at 0.3 mag 791 search only and 3 second way only, eclipses every 30 days 447 and 3. Neither finds a 2-hour flare. So the second way's own share is a steady fade, which the search's other measures also catch, and short-period eclipses, which the search sets aside as known kinds where VSX or Gaia lists them. Its 100 real stars listed alone were already looked at (all of a known kind, 24 December 2026).

*The 100 sample stars nearest Tabby's star in Gaia's map of behaviour (S20, 27 December 2026,* `gaia_unsupervised.py near`*, fixed before any of their records or light was read, 8c4133d; records `unsupervised/near_checked.json`, `near_light.json`).* These were checked by the rules the steady most alone had.
- **31 are listed in VSX**: 26 as spotted stars (ROT), 1 as a pulsating star (DSCT|GDOR|SXPHE), and 4 whose entry gives no type.
- **52 are classed by Gaia**: all as solar-like.
- **17 are neither.** All 17 are "borne out" by the rule fixed first (3 of them in a crowded patch), but read plainly that word is empty here. Their Gaia swing, from the 5th to the 95th percentile, is 0.009 to 0.028 mag. The surveys' "swings" (ZTF 0.04 to 0.08, ASAS-SN 0.05 to 0.27) are their own noise at G 11 to 15, and the periods they find are their sampling: 1 day, half a day, or about a year. The rule judged a survey's swing against half of Gaia's, which suits a star that swings by tenths of a magnitude, not one this quiet.

So Tabby's star's nearest neighbours in the map are quiet, spotted or solar-like stars; none shows dips. This agrees with what S20 found before: the map places Tabby's star by its summary, not by its dips.

*The same, ZTF read again (S18, 27 December 2026, the same rule and commit, 81f6727; record `fades/known_more/irregular.json`, the first kept as `irregular_first.json`).* ZTF answered for 6 of the 29 stars it had not answered; 23 are still without it. One verdict changed. ZTF J014939.38+640332.2 (SRD, 236 days) went from unmeasured to **not seen**: of its nine Gaia fades of 0.37 to 0.69 mag, one (0.69 mag) has ZTF normal at its moment, measured against the star's own level then, and none is seen. Counts: no fade 71, its own swing 4, unmeasured 14, not seen 1. None does more.

## The guard's fades of 0.05 to 0.1 mag (29 December 2026)

`gaia_guard.py ... shallowest` (fixed before any of their light was read, ac173bd) takes the single, unblended stars of no kind from Gaia
whose G fell 0.05 to 0.1 mag through the guard's steps, the same steps as for 0.1 to 0.2 mag. Records under `fades/guard_shallowest/` and
`fades/guard_lowered_shallowest/`. The periods step crashed once on the lowered stars, on a deepest fade with no stretch that a second
measurement confirms. It was fixed (f16a761, a case no earlier run reached) and run again. ZTF timed out and ASAS-SN gave nothing for some
stars, which went on without that survey, as the tool does.

- **Scored 0 by the guard**: 6,607, of them 5,884 not in VSX. Colours behind a faint visit: 12 (inconclusive 3,844, no faint visit
  1,915, against 113). Grades: not explained 5 (3 a likely artefact, 1 inconclusive, 1 supported in all bands, 2035443932867735552),
  orbit 2, one survey 2, possible 2, repeating 1. No eclipse in TESS with Gaia's fade in it. Together: not shared 5, unsure 7.
  2035443932867735552's TESS dips (eight sectors) are 0.02 to 0.05 mag, about its noise floor there (0.016 to 0.022; 0.10 in sector 14), none
  in both of TESS's light curves, at no period seen. That was looked at after, not tested.
- **Lowered by the guard**: 8,777, of them 4,928 not in VSX. Colours behind a faint visit: 482 (inconclusive 2,701, no faint visit 1,706,
  against 39). Grades: not explained 327 (supported in all bands 250, inconclusive 47, likely artefact 23, one colour alone 6, joint colour
  support 1), repeating 93, possible 33, one survey 27, orbit 2. No eclipse in TESS with Gaia's fade in it. Together: not shared 196, unsure
  278, shared with stars degrees away 8. Seven of the 8 are not explained with all bands behind the fade (182894928830301312,
  200986125656513920, 3425542430687393024, 4173908596183022976, 4285192710675551360, 4287364658460654080, 4358305664047802624), so likely
  artefacts; the eighth, 3217267371876556160, is possible.

So **332 are not explained in this band, 251 with all bands behind the fade, 7 of those shared with distant stars, 100 not shared, 144
unsure**. That is three times the 0.1 to 0.2 mag band's 84. The lowered stars give almost all of them: colours stood behind a faint visit
for 9.8% of them against 0.2% of the stars scored 0, as at 0.1 to 0.2 mag (11.6% against 1.1%). The guard lowered those stars' score
for signs of a blend, and a faint neighbour's light can make a fade of this size in all bands alike, so all bands behind the fade is a
weak test here. TESS's quick-look light covers 244 of the 251, 99 of the 100 not shared. Their curves have not been looked at one by
one, and the lists have not been asked of them. These are a list to sort, not leads.

**The 100 not shared, asked of the lists (29 December 2026).** The 100 not shared with all bands behind the fade were asked of every list in
`gaia_known.py`, then of every table of VizieR's copies (`gaia_known.py all`, record `known.json`, the kinds drawn out into
`fades/known_s19_100.json`). SIMBAD gave no answer for any of them. Every named list answered for all 100. VizieR's whole search
answered for 89, in full for 82, and gave no answer for 11. As with the 81, tables that list the stars a team searched are counted only
where their own flag puts the star among those found. That leaves out Vioque and others' sample (each star's chance of being something
other than a young or Be star 0.89 to 0.99), KELT's scatter for every TIC star, Green and others' stars with a score of 0, a Mowlavi
row that is a neighbour 1.3 arcseconds away with no class, Zhang and others' LAMOST binary probabilities, and the all-sky surveys
(NSVS, MDW H-alpha, Maíz Apellániz's Gaia variability). Counted so, **27 of the 100 are named in a list of kinds or periods, and 73 in
none**:

- 18 are in ATLAS's first catalogue of variables: 13 "dubious", 2 irregular, 2 long-period, 1 near-sinusoidal. The fit periods run from
  8.9 to 1,453 days, and several of the periodograms' best periods sit near 1 or 2 days, the nightly alias. ATLAS's long fit periods are
  fits to slow changes, not shown to repeat.
- 2 are in ASAS-SN's catalogue, both as rotating variables of 0.07 to 0.09 mag: 1205625224391403136 at 64.7 days and
  2102219228189973120 at 143.7 days, both also in ATLAS. 4591346363282924288, also in ATLAS, is in a second table of ZTF's periodic
  catalogue at 32.129 days, 0.11 mag in g.
- 5 are ellipsoidal in Green and others' TESS list with a score above 0 (0.233 to 5.28 days). One of them, 526554160039292928, is
  also an emission-line star (VES 700) and a WISE young-star candidate.
- 1, 2064237973394297216, is an eclipsing candidate in IJspeert and others' list (score 1, from a 392.9 day period in TESS's quick-look
  light). The rest are 1 further WISE young-star candidate, 1 LAMOST H-alpha emitter, 1 variable from TESS's images (TEQUILA), and
  2079720196628224512 (ATLAS long-period) is also an X-ray source.

Three more are in Kostov and others' unchecked list of stars that might eclipse, which gives no period, and one star is a member of
an open cluster. Two have a neighbour under an arcsecond away: 1204976409453131392 is a visual double at 0.9 arcseconds (WDS
16112+2111), and 1818131674411384704 has a Gaia companion 0.88 arcseconds away, 0.8 mag fainter. Gaia's light of either could be a
blend, which a fade in all bands alike does not rule out. Being named in a list is not an explanation of the fade. As at 0.1 to
0.2 mag, the next step is each star's light in TESS and the ground surveys, with the listed kind and period held against it.

**The 100: an order, the dates, and the ground at the moment (29 December 2026).** *An order.* `gaia_triage.py order` (record
`fades/triage_s19_100.json`) first read only the 0.1 to 0.2 mag band's folders and ordered none of them. It was made to read this band's too
(eaef0e3), then ran again. Its held-out check is as before (AUC 0.64, 0.706 within matched cells). It puts 359092186875394432 first, then
526614053363751040, 136227639552436864, 4521441303790865152 and 559497731725158656. That is a suggestion only. *The dates.* In
`gaia_fade_times.py` (`fades/fade_times.json`), the lowered folder these 100 come from has no bin of a day or of Gaia's six-hour spin
where stars far apart fade together. The folder of stars scored 0 has two flagged spin bins, holding 13 stars, 5 of them resting on those
bins; none of the 100 is from that folder.

*The ground at the moment* (`tools/gaia_s19_ground.py`, fixed before it ran, 2289848; record `fades/s19_100_ground.json`). At each
of Gaia's faint visits, ASAS-SN and ZTF are asked, by `gaia_fades_single`'s rule, whether the star was faint within two hours. The control
is the same rule at as many calm visits of each star, drawn at random. ASAS-SN gave light for 98 stars and ZTF for 80. Almost every
moment has no measurement within two hours: 373 survey answers of 403 at the fades, 393 of 403 at the control. Of those judged, 6 were
seen and 6 not seen at the fades, against 0 seen and 6 not seen at the control. As fixed, that is **borne out as a group** (one-sided
Fisher p = 0.0498, under 0.05 by a hair, on 12 judged moments at the fades and 6 at the control). The test counts each moment on its
own, though one star gives two of them. So the ground leans toward the faint visits being real light, on very few measurements.
By star: seen by another survey 4, surveys disagree 1, not seen 5, faint within a day 11, no measurement within two hours 79.

- Seen: 526554160039292928 (ASAS-SN; the emission-line star VES 700, also in Green's ellipsoidal list), 625620471232345088, 4590780527111148032
  and 4591346363282924288 (ZTF; the last is in ZTF's periodic table at 32.129 days). 3960844751909555328 is seen in ZTF at two fades,
  and ASAS-SN measured it normal at one of them.
- Not seen: 1042740269021809792, 1946194443694846208, 2128088816945242112, 3441580418390307456 (ZTF) and 2669708412283533440 (ASAS-SN), each
  normal within two hours of a fade.

The ground's apertures are wider than Gaia's, so a fade it sees may be a neighbour's as much as the star's. Seeing a fade on the ground
is not an explanation of it. What is left is TESS's quick-look light for the 99 it covers, in the triage's order, with the listed kinds
and periods held against it.

**The 100 in TESS (29 December 2026).** TESS's quick-look light is held for 99 of the 100, from the guard's step (`supported/tess.json`).
For 94 it would show a dip half as deep as Gaia's fade. *Looked at after, as a count, not a test fixed first:* 9 stars have dips in both
of TESS's light curves, half the fade deep or more, not beside a gap, leaving out sector 18's known fault at MJD 58791.1 to 58791.3.

- 430796528451041792 (Green's ellipsoidal list at 1.666 days, a member of an open cluster) dips 0.05 to 0.10 mag about every 1.67 days in
  sector 85. 526554160039292928 (VES 700) dips 0.03 to 0.05 mag about every 0.47 days, half Green's 0.922. 2006930813189600768 and
  1996988960323787008 dip about every 0.5 and 0.6 days.
- 1962847612453125120 (in Kostov's unchecked list) dips 0.04 mag about every 3.3 to 3.5 days in four sectors. In most of those dips
  TESS's raw light stays steady, a sign of the light's processing.
- 185311247368470400 (also in Kostov's unchecked list) has dips of up to 0.41 mag in seven sectors, most of them steady in the raw light
  too. 2058667061531147392 (Kostov's unchecked list) has two 8 to 10 hour dips of 0.15 and 0.17 mag, in sectors 41 and 75.
- 136227639552436864 and 1912234957619626752 each have one dip.

`gaia_tess_period.py` was run on the nine through a new guard step, `gaia_guard.py tess_periods` (2df19b6; record
`guard_lowered_shallowest/supported/tess_periods.json`). For seven of them, no period from 0.5 to 2,000 days puts every TESS dip and
Gaia's fade in eclipses that nothing saw normal. For the two with a single dip, 9 and 30 periods are left and none is settled. So no
eclipse of one period explains these fades. Several of these stars vary regularly on periods of a day or two or less, and a single
Gaia visit can fall at such a star's faint phase; the tool's search starts at 0.5 days, so that reading has not been tested. These stay
not explained. 2058667061531147392's two deep dips look like a pair's eclipses, but its period is not found.

**The 100's short variations in TESS (29 December 2026).** `tools/gaia_s19_short.py` (fixed before any light was folded, 626b996; record
`fades/s19_100_short.json`) asks every one of the 100 with TESS light whether a regular variation of 0.1 to 5 days, at least half as deep
as the star's deepest Gaia fade, is there. Where one is, Gaia's fades are set against Gaia's normal light folded on its period. The verdicts
as fixed: **no short variation 98, not accounted for 1, no TESS light 1.** The periodogram's highest peak passes its false-alarm bar for
94 of the 99, but folded it is shallow: a median of 0.0025 mag, at most 0.036 mag. The stars seen above to dip regularly have the periods
the dips suggested: 430796528451041792 at 1.6664 days (Green's 1.666), 526554160039292928 at 0.4605 days (half Green's 0.922),
2006930813189600768 at 0.518, 1996988960323787008 at 0.640, 1962847612453125120 at 3.416. Each is only 0.003 to 0.006 mag deep (0.022
for the last), a tenth or less of Gaia's fades. The single dips counted above are deeper than the variation they sit in, so that
variation does not account for them. The one star with a variation deep enough, 4295305400162484096 (0.3286 days, 0.036 mag), sits 0.061 mag
below its folded model at its fade of 0.059: not accounted for. For 37 stars the strongest peak sits at 8 to 10 days, near the long end
searched, which is the slow drift of TESS's light as measured more than any variation of the star. That does not change the answer, since
those peaks are shallow too. So none of the 100's fades is explained by a short variation TESS sees; they stay not explained.

## The guard's grades with Gaia's own light (30 December 2026)

Every guard folder had gone without Gaia's own measurements in two steps. `gaia_rare.seen()`, used by the events and repeats steps, and
`gaia_rare.gaia()`, used by the alone step, read Gaia's curves only from `fades/curves`. The guard keeps each folder's curves in that
folder's own `curves/`. So in those steps the guard's stars had the ground surveys' light and not Gaia's, and three of the classed queue's
stars crashed there with no survey light at all. The folders were first looked up from the guard's main process only (b6ceeca). The
events step works in separate worker processes, which on Windows load the module afresh, so that first fix never reached them, and a
first regrade gave the same counts as before. The folder now goes to the workers too (`SSY_GAIA_CURVES`, 82df2b1). Every one of the nine
folders was graded again from the events step on, then TESS's word and the shared check. The first records are kept beside
(`*_before_gaia_curves_fix.json` in each folder's `supported/`).

Stars whose events record holds Gaia's fades, before and after, and those with a period that fits them (found):

| Folder | Stars graded | With Gaia's fades | Found | Levels changed |
|---|---|---|---|---|
| deep, scored 0 | 35 | 3 → 16 | 2 → 2 | 0 |
| deep, lowered | 5 | 4 → 4 | 0 → 0 | 0 |
| 0.2 to 0.3 mag, scored 0 | 12 | 6 → 9 | 1 → 3 | 2 |
| 0.2 to 0.3 mag, lowered | 13 | 7 → 11 | 0 → 0 | 0 |
| 0.1 to 0.2 mag, scored 0 | 26 | 3 → 10 | 0 → 0 | 0 |
| 0.1 to 0.2 mag, lowered | 119 | 28 → 80 | 0 → 1 | 0 |
| 0.05 to 0.1 mag, scored 0 | 12 | 2 → 5 | 0 → 0 | 0 |
| 0.05 to 0.1 mag, lowered | 482 | 100 → 261 | 1 → 2 | 1 |
| classed, deep (below) | 653 | 59 → 82 | 28 → 34 | 6 |

So **9 of 1,357 stars changed level**, all upward, toward an explanation:

- 0.2 to 0.3 mag, scored 0: 1966954666340194944 (63.5507 days) and 2005653730444983040 (754.1541 days), not explained to possible. Both
  rest on Gaia's own fades fitting one period. No survey sees them, and the good measurements in mid-eclipse were normal (13 of 14, and
  5 of 5). So that band now has 19 not explained, 12 with all bands behind the fade (the correction beside its section).
- 0.05 to 0.1 mag, lowered: 474863580096172160, possible to repeating (41.6755 days). That band's not explained are unchanged (327 among the
  lowered).
- Classed: 1923138784370513408 orbit to repeating; 4515341007127810432 possible to repeating; and four of the not explained with all bands
  behind the fade, all classed eclipsing by Gaia: 466710392138156800 to repeating (83.8783 days), and 2054625119339407872 (13.2986),
  2200319511043627264 (29.5884) and 2208965868627810304 (79.8827) to possible.

No other folder's counts recorded above change. The shared check is unchanged in every folder but the classed one. There, 1827796970057388416
went from shared to unsure, and 3086232249003771392 and 3314905481891113088 from unsure to shared, all three explained (repeating or
possible).

## Classed stars not in VSX, deep band (29 to 30 December 2026)

`gaia_guard.py STEP classed` (fixed before any of their light was read) takes the single, unblended stars that Gaia gives a kind (a best
class, or a place in its eclipsing or long-period tables), whose G fell 0.3 mag or more, at any score, and that VSX does not list. They went
through the guard's steps as before. Records under `fades/guard_classed/`. Gaia's archive copies refused for hours on 29 and 30 December,
so the steps now wait for one (`catalogues.py wait-gaia`, and up to about three hours inside a step). The scan-angle lookup asks 400 stars
at a time (82218c1). ASAS-SN's daily allowance ran out during the periods step, which was finished after its next day. The list says
"with the benchmark", but none is added in this queue: the colours step logged that 2082534881979041280 was not read.

- **The list**: 23,771 classed, single; 3,466 not in VSX.
- **Ranked**: several fades with one or more confirmed 1,011; fades seen once each, unconfirmed 1,052; none left after the checks 944;
  jumps between two levels with the angle of Gaia's scan, as a close double does, 245; a confirmed fade on visits over a day apart 141;
  one fade, confirmed 73.
- **Colours behind a faint visit**: 653 (inconclusive 1,974, no faint visit 820, against 19). Of the 653 by Gaia's best class: eclipsing
  591, short-timescale 41, solar-like 12, young 4, long-period 2, and one each of L, CP and BE|GCAS. No fade of the 2,097 confirmed with
  five or more neighbours measured is shared with them. 405 of the 653 have a period (35 a long one).
- **Grades** (with Gaia's own light, above): repeating 363, possible 179, one survey 57, orbit 3, not explained 51 (supported by all bands
  31, likely artefact 15, inconclusive 5). No eclipse in TESS with Gaia's fade in it adds to the grades. Together: unsure 381, not shared
  261, shared with stars degrees away 11. Of those 11, ten are explained, and the eleventh, 3865814958353503360, is a not explained likely
  artefact.

So **51 are not explained, 31 with all bands behind the fade**: unsure 19, not shared 12, none shared. By Gaia's class they are eclipsing
22, short-timescale 4, young 3, long-period 1, BE|GCAS 1. TESS's quick-look light covers all 31. For 22 it holds dips in both of its light
curves (21 not beside a gap); that was counted after, not tested. Gaia already calls 22 of them eclipsing. So the question for most is
whether their fades are eclipses of a period no search here has found, not whether they are odd. One is deep: 1975526630794081536, G 10.5,
fades of 1.65 mag, with dips the TESS step measures at 1.4 to 2.1 mag about every two days in TESS's sector 56, where TESS gives the star only 0.05 of the light
in its aperture. The 31: 161141744109087872, 208955553429324800, 223834423952712960, 246453817680192512, 447406438287043584,
448859820863017472, 512834217736215936, 532171912841842048, 1345750246115251840, 1493793375056918016, 1599145211975773824,
1752482480815065600, 1867330254210305536, 1957028962554746240, 1975526630794081536, 1993407885310813440, 1999979597600471680,
2019847497884130048, 2026652650184188416, 2026993430070770048, 2058191591457776512, 2058950628143309312, 2065048901884327424,
2208413638910404608, 3114403867209995648, 3135961098344500736, 3138753960957201792, 3364067155030454016, 3399707446488135552,
4290607766759581312, 4319874743375796224. A list to sort, not leads.

**The 31 in TESS: one period through TESS's dips and Gaia's fade (30 December 2026).** `gaia_guard.py tess_periods classed` was run on the
31 (record `guard_classed/supported/tess_periods.json`). It takes the 16 whose TESS light holds a dip at least half as deep as Gaia's fade.
This was chosen after the grades were read, so it is a look, not a fixed test.

- **One period fits every TESS dip and Gaia's fade, with no measurement normal in an eclipse: 3.**
  - 1999979597600471680: 36.5492 days, 7 dips.
  - 2208413638910404608: 40.7328 days, 5 dips.
  - 3138753960957201792: 27.0962 days, 3 dips. Five of its foretold eclipses were seen from the ground.

  All three are classed eclipsing by Gaia, so these are consistent with eclipses of a period the grades' surveys had not found.
- **A period fits TESS's dips but not Gaia's fade: 2.** 1752482480815065600 (12.8549 days) and 1993407885310813440 (18.8355 days).
- **Too many dips to part by place: 4.** 448859820863017472, 512834217736215936, 1345750246115251840 and 2058950628143309312 (8 to 86
  dips). Several of these dips are shallow beside the fade, and for 1345750246115251840 TESS gives the star only 0.66 of the light.
- **One or two dips, several periods left, none settled: 7.** 223834423952712960, 447406438287043584, 1493793375056918016,
  1867330254210305536, 2026652650184188416, 3135961098344500736 and 3399707446488135552 (2 to 26 periods left).

The three with a period that fits stay not explained by the grades as fixed. Read after, they are likely eclipsing pairs of 27 to 41
days. The other 28 stand as before.

## VSX's stars of no kind from Gaia, deep band (30 December 2026)

`gaia_guard.py STEP listed` (fixed before any of their light was read through these steps, 9f813b9) takes the single, unblended stars that
VSX lists, of no kind from Gaia, whose G fell 0.3 mag or more and that the guard scored 0 or lowered. They went through the guard's steps.
Records under `fades/guard_listed/`. First, `gaia_guard.py listed` counted the deep band's single, unblended stars in VSX: 20,575, of them
20,305 classed by Gaia too and 270 not. Of the 270, 128 were scored 0, 98 lowered (S18's) and 44 passed. The rule's text said the benchmark
2082534881979041280 would be among them. It is not, because Gaia classes it eclipsing, so this queue has no benchmark. The rule's text
carries that correction.

- **The list**: 2,750 scored 0 or lowered, of no kind from Gaia; 226 in VSX.
- **Ranked**: none left after the checks 98; several fades with one or more confirmed 53; fades seen once each, unconfirmed 32; jumps
  between two levels with the angle of Gaia's scan, as a close double does, 24; a confirmed fade on visits over a day apart 13; one fade,
  confirmed 6.
- **Colours behind a faint visit**: 41 (inconclusive 86, no faint visit 99, against 0). No fade of the 109 confirmed with five or more
  neighbours measured is shared with them. 13 of the 41 have a period (7 a long one).
- **Grades**: repeating 15, possible 6, one survey 6, not explained 14 (supported by all bands 11, likely artefact 2, inconclusive 1).
  No eclipse in TESS with Gaia's fade in it adds to the grades. Together: not shared 17, unsure 23, shared with stars degrees away 1
  (2027905337552738560, possible).

So **14 are not explained, 11 with all bands behind the fade**: unsure 6, not shared 5, none shared. TESS's quick-look light covers all 11,
and 7 have dips in both of its light curves (counted after, not tested). VSX's types for the 11:
- E: 507995885539626368 (47.12 days) and 1837559739930933120 (5.1423 days).
- SR: 1200529950069885312 (61.128 days) and 3059302219946477440 (157.70 days).
- SRD: 512196909009229440 (236.21 days).
- RS: 1755449616022646400 and 3132797322356038272.
- ROT: 4311341330585982464 (20.57 days).
- GCAS: 2014921685733241600 (G 9.1).
- ACV: 2073377943000644608.
- L: 2068359187792090752.

Most are types that change from cycle to cycle, so a fade beyond a period may be their known behaviour (as S18 found). The match to VSX is
by position. For 2068359187792090752 (G 13.9) VSX's star is 18.7 at brightest, and for the two likely artefacts it is 16.0 and 17.8 against
G 13.7 and 12.6. So for those three, VSX's entry is likely a faint neighbour's, and the star itself may be unlisted. A list to sort, not leads.

## "Unblended" and Gaia's table flags: two tests that never fired (30 December 2026)

The fade search and the guard (`gaia_fades.py`, `gaia_guard.py`, `gaia_known_more.py`, `gaia_second_way.py`) took "unblended" stars with
`x is not True` on DR4's `blended` field. That field holds 0, 1 or 2 as integers, not True or False. So the test kept every star, and
nothing was ever left out as blended. DR4's astrometry paper calls 0 the high-confidence case and 2 a mixed solution. In the same way,
"no kind from Gaia" read Gaia's eclipsing and long-period table flags with `x is True`. Those flags are 1.0 or 0.0, so only the best class
counted. Neither changed any result:

- Of the 7,493,153 stars in the population, 50,179 are flagged 1 and 630 flagged 2. Of the 5,423,161 single stars (no second star in
  Gaia's images), only 7 are flagged, all 1.
- In every guard folder, list, graded and not explained alike, no star is flagged (record `fades/blended_in_queues.json`).
- Every star in either of Gaia's two tables has a best class too, so "no kind from Gaia" was right as it stood. The one such star in any of
  the no-kind folders is the benchmark, added by name.

The tests now read the flags as numbers (`not x`, `x == 1`), as do `gaia_everyone.py`'s and `gaia_north.py`'s, which had let only the
value 2 through, and never for a single star. So "blended stars", S19's next queue, are in practice the stars whose Gaia images show a
second star, which the queues left out through `gaia_everyone.single`. DR4's flag adds 7 to them. `gaia_guard.py blends` counts them
before a queue is fixed. The first form of that count read the flag the old way and found none.

## Blended stars of no kind from Gaia, deep band (30 to 31 December 2026)

`gaia_guard.py STEP blends` (fixed before any of their light was read, 97c0bd5) takes the stars every other queue left out as blends: a
second star in Gaia's images (not `gaia_everyone.single`) or DR4's blended flag, of no kind from Gaia, not in VSX, whose G fell 0.3 mag or
more, whatever their fading score. The fade search took single stars only, so none of them had been searched. Records under
`fades/guard_blends/`. The grading step failed once on 31 December when both of Gaia's archive routes answered 503 for some hours, and was
run again unchanged.

- **The list**: 11,199 blends of no kind from Gaia; 10,422 not in VSX. No benchmark.
- **Ranked**: fades seen once each, unconfirmed 5,327; none left after the checks 2,785; several fades with one or more confirmed 1,508;
  jumps between two levels with the angle of Gaia's scan, as a close double does, 515; a confirmed fade on visits over a day apart 161;
  one fade, confirmed 126.
- **Colours behind a faint visit**: 401 (inconclusive 8,626, no faint visit 1,340, against 39). No fade of the 973 confirmed with five or
  more neighbours measured is shared with them. 26 of the 401 have a period (9 a long one).
- **Grades**: not explained 352, possible 20, repeating 20, one survey 9. Of the 352, likely artefact 325, inconclusive 17, supported by
  all bands 9, one colour alone 1; 300 of the 352 have fades that go with Gaia's scan angle. No eclipse in TESS with Gaia's fade in it
  adds to the grades. Together: not shared 211, unsure 167, shared with stars degrees away 23 (22 of them not explained, 1 possible).

So, as the rule expected, a neighbour in Gaia's window accounts for most: **352 not explained, but 325 of them likely artefacts**, and
**9 with all bands behind the fade** (unsure 5, not shared 4, none shared). TESS's quick-look light covers all 9, and 4 have dips in it
(counted after, not tested). The 9, with G, the fade's depth and the fading score (none where too few measurements):
329689111344911104 (11.7, 0.42, 7.07), 521057293389614848 (13.6, 0.79, none), 1358069797162015872 (13.5, 0.95, none),
1971441017392158720 (13.6, 0.45, 4.46), 2008168176090012544 (13.9, 0.39, 3.36), 2061709547648955904 (10.9, 0.70, 0),
2755469086595632000 (9.5, 1.76, 76.5), 3357948441539079936 (13.8, 0.71, none; RUWE 154, its astrometry a poor single-star fit),
4551776863947341056 (13.2, 0.89, 0). Two of them, 2755469086595632000 and 329689111344911104, scored above the search's least and were
left out only as blends. For a blend, "all bands behind the fade" is a weak test, since a neighbour's light moving in and out of the window
dims all bands alike. A list to sort, not leads.

## The guard in the southern sky, deep band (31 December 2026)

`SSY_SKY=south gaia_guard.py STEP LOSS` (the south's queue fixed before any of its measurements were read, d2eaec1) takes the southern
stars as the north's three deep folders were made: single, unblended, of no kind from Gaia, not in VSX, G down 0.3 mag or more, scored 0,
lowered or with no score. The two skies are split by `gaia_north`'s level 8 pixels, so no star is in both. No benchmark. Records under
`fades/south_guard/`, `south_guard_lowered/` and `south_guard_none/`. The grading of the scored-0 folder failed once on Gaia's archive
answering 503 for longer than its worker processes waited (they had kept the short waits; they now take the guard's long ones through
`SSY_GAIA_WAITS`), and was run again unchanged.

| | scored 0 | lowered | no score |
|---|---|---|---|
| the list (before VSX is taken out) | 2,440 (2,639) | 16 (144) | 70 (89) |
| colours behind a faint visit | 30 | 4 | 2 |
| inconclusive, no faint visit, against | 1,962, 434, 14 | 4, 8, 0 | 46, 22, 0 |
| confirmed fades with 5 or more neighbours measured, shared with them | 63, none | 37, none | 3, none |
| with a period (a long one) | 7 (5) | 2 (1) | 0 |
| repeating, possible, one survey | 4, 10, 5 | 1, 1, 0 | 0, 0, 0 |
| not explained | 11: likely artefact 9, all bands 2 | 2: all bands 2 | 2: inconclusive 1, likely artefact 1 |
| together | not shared 30 | not shared 4 | not shared 2 |

Ranked, the scored-0 folder: fades seen once each, unconfirmed 708; several fades with one or more confirmed 592; none left after the
checks 517; jumps between two levels with the angle of Gaia's scan 483; a confirmed fade on visits over a day apart 117; one fade,
confirmed 23. No eclipse in TESS with Gaia's fade in it adds to the grades.

So the south's deep band leaves **15 not explained, 4 with all bands behind the fade**, none shared with stars degrees away (the north's
same three folders, read from their records now: 21 not explained, 7 with all bands behind the fade; its no-score folder had none
with colours behind a faint visit). The 4, with G, the fade's depth and TESS's sectors (dips in them
counted after, not tested): 3045358797597655552 (9.7, 0.55, 5 sectors, dips), 5936809327694003840 (13.9, 0.82, 6 sectors, dips),
4660245678931054464 (14.0, 0.34, 41 sectors, none; near the south ecliptic pole), 6760884737087645568 (13.7, 0.30, 2 sectors, dips). Not
yet asked of the lists of kinds and periods. A list to sort, not leads.

## The guard in the southern sky, fades of 0.2 to 0.3 mag (31 December 2026)

`SSY_SKY=south gaia_guard.py STEP LOSS shallow` (fixed after the deep band's results were read and before any of this band's measurements
were, aace29a). Records under `fades/south_guard_shallow/` and `south_guard_lowered_shallow/`.

| | scored 0 | lowered |
|---|---|---|
| the list (before VSX is taken out) | 893 (984) | 91 (430) |
| colours behind a faint visit | 19 | 17 |
| inconclusive, no faint visit, against | 496, 368, 10 | 28, 46, 0 |
| confirmed fades with 5 or more neighbours measured, shared with them | 41, none | 64, none |
| with a period (a long one) | 7 (1) | 1 (0) |
| repeating, possible, one survey | 4, 4, 4 | 1, 0, 2 |
| not explained | 7: likely artefact 7 | 14: all bands 14 |
| together | not shared 18, unsure 1 | not shared 17 |

No eclipse in TESS with Gaia's fade in it adds to the grades. So the band leaves **21 not explained, 14 with all bands behind the fade**,
all 14 among the lowered and none shared with stars degrees away. TESS covers all 14, and 10 have dips in it (counted after, not tested).
As in the north's shallowest band, a fade in all bands among the lowered is a weak test, since a blend's light makes such fades. The
north's same band, after the 30 December regrade: 19 not explained, 12 with all bands behind the fade. A list to sort, not leads.

## The guard in the southern sky, fades of 0.1 to 0.2 mag (1 January 2027)

`SSY_SKY=south gaia_guard.py STEP LOSS shallower` (fixed after the 0.2 to 0.3 mag band's results were read and before any of this band's
measurements were, 0de8cde). Records under `fades/south_guard_shallower/` and `south_guard_lowered_shallower/`. ASAS-SN's daily allowance
ran out in the lowered folder's periods step after 17 of its 119 stars; the step now asks again every hour until it answers (f97c9d5),
and the rest were searched after its next day.

| | scored 0 | lowered |
|---|---|---|
| the list (before VSX is taken out) | 3,433 (4,075) | 1,280 (3,634) |
| colours behind a faint visit | 41 | 119 |
| inconclusive, no faint visit, against | 2,275, 1,059, 58 | 792, 363, 6 |
| confirmed fades with 5 or more neighbours measured, shared with them | 71, none | 361, none |
| with a period (a long one) | 17 (0) | 15 (5) |
| repeating, possible, one survey, an orbit | 5, 7, 13, 2 | 9, 11, 14, 2 |
| not explained | 14: all bands 6, inconclusive 5, likely artefact 3 | 83: all bands 67, inconclusive 10, one colour alone 3, likely artefact 3 |
| of the not explained, going with the scan | 6 | 1 |
| together | not shared 41 | not shared 118, unsure 1 |

No eclipse in TESS with Gaia's fade in it adds to the grades. So the band leaves **97 not explained, 73 with all bands behind the fade**,
67 of them among the lowered, none shared with stars degrees away. TESS covers all 73, and 58 have dips in it (counted after, not tested).
The north's same band: 105 not explained, 84 with all bands behind the fade (unchanged by the 30 December regrade). As there, a fade in all
bands among the lowered is a weak test, since a blend's light makes such fades. A list to sort, not leads.

## The guard in the southern sky, fades of 0.05 to 0.1 mag (2 January 2027)

`SSY_SKY=south gaia_guard.py STEP LOSS shallowest` (fixed after `list ... shallowest` counted it and before any of this band's
measurements were read, bc83964). Records under `fades/south_guard_shallowest/` and `south_guard_lowered_shallowest/`. ESA's file server
cut two replies short in the scored-0 folder's curves step; the step now begins again on that as when it drops the line (b7a3073), and
each star's answer already kept was kept.

| | scored 0 | lowered |
|---|---|---|
| the list (before VSX is taken out) | 10,179 (12,032) | 7,164 (13,493) |
| colours behind a faint visit | 21 | 657 |
| inconclusive, no faint visit, against | 7,410, 2,562, 186 | 3,990, 2,445, 72 |
| confirmed fades with 5 or more neighbours measured, shared with them | 34, none | 1,436, none |
| with a period (a long one) | 7 (3) | 80 (55) |
| repeating, possible, one survey, an orbit | 2, 3, 6, 1 | 52, 38, 76, 4 |
| not explained | 9: all bands 7, inconclusive 1, one colour alone 1 | 487: all bands 352, inconclusive 85, likely artefact 41, one colour alone 9 |
| of the not explained, going with the scan | 2 | 17 |
| together | not shared 21 | not shared 652, unsure 4, shared 1 (4204002298221586816, repeating) |

No eclipse in TESS with Gaia's fade in it adds to the grades. So the band leaves **496 not explained, 359 with all bands behind the fade**,
352 of them among the lowered, none of the not explained shared with stars degrees away. TESS covers 357 of the 359, and 300 have dips in
it (counted after, not tested). The north's same band: 332 not explained, 251 with all bands behind the fade. Here too almost all are
among the lowered, where a fade in all bands is a weak test, since a blend's light makes such fades; and at a few hundredths of a
magnitude a close double's jump is near. A list to sort, not leads.
