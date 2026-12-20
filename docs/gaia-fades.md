# Stars that faded with no known reason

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

## The 44 that stayed faint for over a day

All 892 are ranked. 529 have a fade that a second Gaia measurement confirms, and in 44 it lasted over a day. ASAS-SN or ZTF has three nights or more inside a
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

None is in VSX. SIMBAD has nothing within 10 arcseconds of the first three. It has the fourth as a plain star with one paper, on
158,000 oscillating giants in TESS (2021ApJ...919..131H), whose title says nothing of fades.

**Faults of Gaia's.** The stars beside each one were asked whether they dimmed at the same moments. Of 659 confirmed fades with 5 such neighbours or more, in none did a fifth of them dim. But a fault can be
one star's own. Three (671856859327738240, 846753150300401920, 916056536430585216) jump between two levels, always by the same amount and with nothing between. The first two are known close doubles,
0.2 to 0.4 arcseconds apart, which Gaia measures now as one star and now as two. `rank` sets such stars aside, and the counts here leave them out.

### 4474736351929729024: something large crossed a giant

| Date | MJD | Light lost | Seen by |
|---|---|---|---|
| 12 April 2017 | 57855.5 | 2% | ASAS-SN |
| 16 April | 57859.5 | 17% | Gaia |
| 25 April | 57868.6 | **40%** | ASAS-SN, three exposures in a row |
| 2 May | 57875.5 | 12% | Gaia |
| 3 May | 57876.4 | 9% | ASAS-SN |
| 7 May | 57880.6 | none | ASAS-SN |

Blue and red fade alike. An ordinary star would cross in days, so what crossed is likely large: another giant, or a companion with a disc about it. Gaia's velocities drift by 0.6 +- 0.1 km/s
a year, which hints at a companion on a long orbit. No repeat is seen in 1,127 nights. A repeat in under 2,032 days is ruled out, but for one near 1,382. The deepest light is known from one night.

Harvard's photographic plates ([DASCH](https://dasch.cfa.harvard.edu/)) measured it 1,358 times from 1890 to 1989, and show no sure earlier fade. Two plates in May 1987 have it
0.36 and 0.85 mag faint nine days apart, like 2017's, but with the plates shuffled chance does as well 84 times in 100. There was a plate near enough to show such a fade only a fifth of the time,
so one could have been missed.

The [ASAS-SN search for such stars](https://arxiv.org/abs/2507.19594) took only those between g 13 and 14, and this one is brighter.

### 1105208987794187392: an eclipsing pair of about six years

Gaia has 93 velocities of it. The two eclipses are 1,554 days apart, but that is not the period: with it the velocities miss by 161 (chi squared). If each star
hides the other in turn, they miss by 80, as chance alone would. The orbit is then **2,172 +- 30 days**, with an eccentricity of 0.47. Most periods in that range would put an eclipse on a night seen normal.
One near 2,195 days does not, and it agrees with one faint night, 12 January 2025. The next eclipse of the kind seen in April 2023 is then due about April 2029.

## The short fades: 254 of 456 are seen to repeat

`tools/gaia_fades_period.py` times each of the 485 from the middle of its fade in Gaia, and asks whether the star is faint whenever a period says so, in Gaia, ASAS-SN and ZTF. It tries periods of up to 200 days for eclipses of hours,
and of 20 to 2,000 days for eclipses of days. 456 are searched (20 December 2026): **257 have a period, so they are most likely eclipsing pairs**, and 199 have none.

30 of the periods are over 200 days. Folded, nearly all show a clean eclipse seen on several passes; 513567110946268544, 3059247549300502784 and 4514458610373185280 are the weakest. The longest are 1983808186729549696 (1,556 days,
published), 3095633417018320256 (1,469), 2060571037709464064 (1,075, below), 514491868948367872 (817) and 278437064743662976 (679). By the choice of the list, none is in VSX or classed by Gaia.

The other 199 were tried in more ways. 346 of the 456 have an explanation of some kind, and 110 have none:

| Search | Explained by it, and by none above it | Seen to repeat | One survey | Orbit | Possible |
|---|---|---|---|---|---|
| A period from Gaia's one fade (`tools/gaia_fades_period.py`) | 257 | 224 | 29 | 0 | 4 |
| Dips at any phase up to 40 days, in ASAS-SN and ZTF apart (`tools/gaia_fades_dips.py`). The Moon's month, a false period, is left out | 40 | 17 | 5 | 4 | 14 |
| Every fade of a star at once (`tools/gaia_fades_events.py`), against 200 sets of made-up fades at the same times of year | 17 | 6 | 3 | 3 | 5 |
| By hand: 469659419765261312 and 2005242100771710080, below | 2 | 1 | 0 | 0 | 1 |
| Two or three fades repeat at the period of Gaia's orbit (`tools/gaia_fades_repeats.py`) | 5 | 3 | 0 | 2 | 0 |
| Gaia's own orbit puts the stars in line at the fade (`tools/gaia_fades_orbits.py`) | 25 | 3 | 0 | 19 | 3 |
| **All** | **346** | **254** | **37** | **28** | **27** |

**How sure each is.** The searches have bars of their own, some of them low, so one test is put to every explanation (`tools/gaia_fades_confidence.py`). Each survey is asked by itself: timed from the fade in Gaia, and with that fade left out,
is the star fainter in the eclipse than at 199 in 200 other periods taken at random nearby?

- **Seen to repeat (254):** two surveys say yes, each alone and so at one period and one phase, with three eclipses or more between them; or one does, and Gaia's orbit, found without the star's light, has the same period.
- **One survey (37):** only one says yes. This rests on the bar of the search that found the period.
- **Orbit (28):** Gaia's orbit has the stars in line at the fade, or two or three fades repeat at its period, and no survey is able to say more. No second eclipse has been confirmed.
- **Possible (27):** the rest. Either good measurements in mid-eclipse are too often normal, or too few were made, or the orbit's tilt is not known.

As a control, the nights of 80 stars were shuffled and put through the first search and then this test (`chance`). None passed the search, and none came out as seen to repeat, so fewer than about 4 in 100 would by chance.
But 37 of the 80 came out as "one survey", so that word adds nothing to the search's own bar. In the same way none in 200 made-up sets means under about 1.5 in 100 for a star, not certainty.

**Where Gaia has an orbit, it mostly agrees.** It has the period (or twice, half or a third of it) for 61 of 64 stars timed by the search for eclipses of days, and 61 of 74 by that for eclipses of hours. For the dips it is only 4 of 10, the weakest of the searches.

**Of the 110 with no explanation, 66 fades are supported by all three bands, 9 are likely artefacts and 35 are inconclusive.** A real fade should fall in blue and red light as well as in G, which Gaia measures with different detectors (`tools/gaia_fades_bands.py`). In the explained stars
the colours fall by 1.00 of the fall in G; in the rest by 0.76. In 9 they hardly move: 4266047150892631552 and 305188625024057344, say, drop in G by one fixed step (0.08 and 0.06 mag) on 10 and 11 measurements, with almost nothing
between. The line was drawn after looking, below every explained star, so something else was asked that had no part in it: Gaia's own table of stars whose G goes with the direction of the scan (`spurious_signal`). 3 of the 9 are marked there, and 6 of the 329 explained
stars that all bands support. In the 35, dust or two stars of different colours would give such shares too, and a neighbour's light in the wider blue and red windows could as well. "Supported" does not prove a fade is the star's own: a fault in all three bands would pass.
Of the 66, 24 are of 0.08 mag or more. Short periods were
also sought in Gaia's light alone (`tools/gaia_fades_alone.py`) for those with five faint points or more. One came out, 3.02 days for 1820912034431143552, and is not believed, since that star's colours do not fade.

**Fades in doubt are kept.** A fade is marked as disputed when another measurement of the same visit, within 14 minutes, shows less than half of it. 3 of 755 are. Every star is searched with them, and only if that fails without them. A short fade, or one of a
single colour, is therefore never thrown away. Each survey's results are kept with the number of the rules that made them, and results of older rules are set aside.

Three found from all their fades, with both kinds of eclipse seen several times:

| Star | G | Period | What was seen |
|---|---|---|---|
| 469659419765261312 | 13.5, very red | **904.6 ± 0.4 days** | Eclipses of 15 and 10 days, 0.24 mag each, four passes of each |
| 2054562103578195456 | 13.7 | 35.80 days | 23 eclipses of the two kinds |
| 1965025641912948608 | 10.9 | 23.73 days | 20 eclipses of the two kinds |

**469659419765261312 is the best of them: a giant eclipsed every two and a half years, on a long oval orbit.** Gaia has its orbit twice over, and neither solution used the eclipses: from its wobble on the sky, 933 ± 13 days and seen
within 5 ± 4 degrees of edge-on; and from its velocities, 883 ± 5 days, which is 3.9 of its errors short of the eclipses' period. The eclipses come 0.227 of an orbit apart rather than half, and the oval orbits expect that: 0.18 ± 0.02 from the
velocities, 0.25 ± 0.08 from the sky. Gaia gives the stars 2.3 and 2.0 Suns; at that and this period the giant should move at 20.2 km/s, and Gaia has 20.1 ± 2.2. It is a red giant of about 4,700 K, some 3,900 parsecs away.
**The next 15-day eclipse is centred on 17 January 2027, 04:30 UTC ± 18 hours: about 9 to 24 January.** The one after is in July 2029.

    python tools/gaia_rare.py next 469659419765261312 904.745 --longest 16 --without 58718.64 58768.26

The two left out are single faint nights of ASAS-SN's, outside both eclipses.

**Gaia's orbits say why many faded once.** Gaia has fitted orbits to 180 of the 456 from their wobble or their velocities, with no use of their light. In an edge-on orbit the stars line up twice a turn. Among the stars with no period, 37 have an orbit that is
edge-on to within 8 degrees or of unknown tilt, and in 25 of those the fade is within 2% of an orbit of lining up; chance would give 3, so about three of the 25 may be accidents. Of 11 tilted orbits, 2 do. So most are likely pairs on long orbits whose one
eclipse Gaia happened to catch. **That is agreement with an orbit, not a confirmed eclipse:** in 19 of the 25 no second eclipse has been seen, in 3 the tilt is not known, and only 3 are seen to repeat. A second one at the date due would settle each.
The measurements already held mostly can't: after years of turns the error on Gaia's period moves the date by more than the eclipse lasts. The best dated, north of +10 degrees, counted on from the fade by Gaia's period:

| Star | G | Fade, mag | Orbit, days | Same eclipse next |
|---|---|---|---|---|
| 1479894551649504000 | 8.6 | 0.11 | 82.29 | 26 December 2026 ± 1 day |
| 1754405702747817344 | 9.1 | 0.28 | 419.0 | 25 January 2027 ± 2 |
| 4520459508635754496 | 11.2 | 0.20 | 99.28 | 8 February ± 3 |
| 1942136386795126144 | 12.4 | 0.53 | 135.40 | 2 March ± 2 |
| 1897660896633989888 | 9.6 | 0.05 | 205.20 | 5 March ± 4 |
| 1972169512563266560 | 9.4 | 0.20 | 132.07 | 22 March ± 2 |
| 1680707809157461376 | 12.6 | 0.06 | 192.17 | 5 April ± 4 |
| 1981386409302525440 | 11.2 | 0.05 | 635.6 | 19 November ± 2 |

All eight fade in blue and red too. The length of these eclipses is not known, and no place in the sky has been checked. (1680707809157461376 has several fades, and the search of every fade gives it the same period.)

Of the 17 periods found from every fade at once, 10 belong to stars with an orbit in Gaia, which that search did not use. Six match it, among them 1762790922017483136 (758 days; Gaia 754 ± 10) and 4311822981064844032 (443.4 to 443.8; 442.7 ± 0.6).
470222885112526336 is twice it, 1999294601848951424 half (223.9 days, or 447.8 with two eclipses in each orbit; Gaia 447.7) and 509835437212193024 a third (177.5; Gaia 533.3). 1958267047008277248 (61.1 days) does not match its orbit of 1,907.

**Five more repeat at their orbit's period.** With the period given by Gaia, two or three fades are enough to ask. At a period within 3 errors of Gaia's every fade falls in one eclipse and no measurement contradicts it; none of 200 sets of made-up fades did as well
for any of the five. 2011040856365236736 (G 11.7) is the surest: three fades of about 0.2 mag, 1,319.1 and 1,319.0 days apart, each 26 turns of 50.73 days (Gaia 50.77 ± 0.06 and 50.70 ± 0.03). The other four have two fades each:
1924613916658248448 (52.67 days; Gaia 52.54 ± 0.14), 3454163607415385216 (254.93; 254.9 ± 1.0) 439298708264506240 (44.665; 44.659 ± 0.017) and 2023476195457529984 (4.782; 4.787).
Two fades say less than three. The orbit's period does most of the work, and for 1924613916658248448 and 2023476195457529984 no survey alone shows the eclipse repeating.

**2005242100771710080: two eclipses 1,137.3 ± 0.1 days apart, and so only a possible period.** A red star of G 14.0. In October 2019 Gaia, ZTF and ASAS-SN all saw it fall evenly by 0.32 mag and recover within 4.6 days, and ZTF caught a second fall of the same shape in November 2022. One shape fits both.
Of the 158 shorter periods that would put both in place, every one is contradicted: 568.6 days by three measurements, the rest by eleven or more. So the orbit is 1,137.3 days, or longer if the two eclipses are the two kinds of one orbit. At 1,137.3 the next is about
7 February 2029. The passes of 2016 and 2026 were not measured near their middles. Gaia has no orbit for it.

**ZTF's own faults.** On five nights (MJD 59302, 59449, 60141, 60156 and 60295) 12 to 17 of the 422 stars "faded" together, by up to 2 mag, in images that were smeared and that ZTF does not flag; on two more the sky was hazy. `gaia_rare.py` now leaves such
images out: 93 of the 103 false fades go, with 0.14% of all measurements. No dated eclipse or published figure rested on them.

## Two that fade without a period

329 of the 456 have enough measurements in both ASAS-SN and ZTF to ask whether the two see the same slow changes. In four they do, by more than 0.04 mag. Two are cool and change little (518535803993772288, 3146212188845908864). The others:

**2068318948239115008: clumps of dust round a young star.** G 12.6, 7,800 K, in Cygnus. It wanders by about 0.1 mag, and now and then dips for days to weeks: to 0.56 mag in August 2018, 0.3 in October and November 2018, 0.34 in August 2021 and 0.35 in
May 2023, in ASAS-SN and ZTF alike. No period fits. In the dips blue falls 1.6 times as far as red in Gaia (0.40 against 0.20 mag at the deepest), as dust makes it. It is far too bright at 12 micrometres (W1 − W3 = 3.8), so there is
warm dust about it, and a search for young stars (J/A+A/638/A21) gives it 89%. Stars that do this are known as UX Orionis stars. It is not in VSX, so the dips may be unrecorded; SIMBAD has not answered for it.
Of all the stars here it behaves most like Tabby's, for a reason that is understood.

**2056352761339940608: one slow fade of two to three years.** G 13.6. From autumn 2019 to the middle of 2020 it lost 0.10 to 0.15 mag, and was back by about 2022, in Gaia, ASAS-SN and ZTF. Green and red light fell nearly alike (0.13 and 0.11).
Gaia makes it a hot star, 12,700 K, so an edge-on disc of gas is the likeliest cause, as for the hot stars above. It also has single short dips of about 0.15 mag, in August 2017 in Gaia and July 2024 in both others, which may be eclipses.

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

Gaia's orbit alone made this one of the strongest cases for a dark companion. An eclipse of each star by the other means both shine, so it is not one. Its velocities jump by up to 100 km/s and follow no orbit of three years.
That is not explained; a close pair within the wide one would do it, and so would faulty velocities.

It is not in VSX, nor in Gaia's or ZTF's lists of eclipsing pairs. SIMBAD has nothing within 5 arcseconds of it. ASAS-SN also has single faint nights outside the eclipses, up to 0.25 mag. ZTF measured it within two days of ten of them and saw nothing, so those are ASAS-SN's faults. The seven since December 2025 have no ZTF measurement beside them.

## Next

- The 29 short fades not searched yet wait for ASAS-SN, which gives 500 answers a day.
- The 66 short fades with no explanation that all bands support are looked at one by one, the 24 of 0.08 mag or more first. What could settle each is asked in this order: TESS, the images round it (a neighbour's light), NEOWISE, Gaia's velocities and spectra by date, and old plates.
  How interesting a star is and how easy it is to watch are noted apart.
- The 35 inconclusive ones need Gaia's measurements detector by detector, to tell dust from a fault.
- SIMBAD and VizieR were down on 20 December 2026, and one mirror gave empty answers for stars it lists. What is said here of stars missing from them is to be checked again, with a listed star asked for first.
- The papers are to be gone through for the four above before any is called new: lists of long-period eclipsing pairs and of stars with discs, and that of 2021 for the fourth.
