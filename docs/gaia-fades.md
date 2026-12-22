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

**What would settle it:** one spectrum sharper than Gaia's, at a date when the two velocities differ, shows one set of lines or two. A second fade would give the period, and no date can be given for one.

An earlier version of this page said that a body of 0.3 Suns or more is unlikely. That is withdrawn: it took the velocities as the giant's own whatever the body was, and gave the giant all the light even where the body shone.

The [ASAS-SN search for such stars](https://arxiv.org/abs/2507.19594) took only those between g 13 and 14, and this one is brighter.

### 1105208987794187392: an eclipsing pair of about six years

Gaia has 92 good velocities of it, and one it rejects, which changes nothing below. The two eclipses are 1,554 days apart, but that is not the period: with it the velocities miss by 161 (chi squared). If each star
hides the other in turn, they miss by 80, as chance alone would. The orbit is then **2,172 +- 30 days**, with an eccentricity of 0.47. Most periods in that range would put an eclipse on a night seen normal.
One near 2,195 days does not, and it agrees with one faint night, 12 January 2025. The next eclipse of the kind seen in April 2023 is then due about April 2029.

## The short fades: 259 of 485 are seen to repeat, and eleven more in TESS

*The counts as they stand now are in [status.md](status.md), written from `confidence.json` by `tools/status.py`; on 21 December 2026, evening, of the 485: 300 firm (259 seen to repeat, 41 eclipsing in TESS with the fade in an eclipse), 3 joint fits, 65 provisional (17 one survey, 25 Gaia's orbit, 23 possible), none in conflict, 117 not explained. What each word means is in [stellar-workflow.md](stellar-workflow.md#how-sure-the-words). The paragraphs below give the counts as each step left them, in order, and are kept as they were.*

`tools/gaia_fades_period.py` times each of the 485 from the middle of its fade in Gaia, and asks whether the star is faint whenever a period says so, in Gaia, ASAS-SN and ZTF. It tries periods of up to 200 days for eclipses of hours,
and of 20 to 2,000 days for eclipses of days. All 485 are searched (the last 29 on 21 December 2026, when ASAS-SN would answer again): **266 have a period, so they are most likely eclipsing pairs**, and 219 have none.

29 of the periods are over 200 days. Folded, nearly all show a clean eclipse seen on several passes; 513567110946268544, 3059247549300502784 and 4514458610373185280 are the weakest. The longest are 1983808186729549696 (1,556 days,
published), 3095633417018320256 (1,469), 2060571037709464064 (1,075, below), 514491868948367872 (817) and 278437064743662976 (679). By the choice of the list, none is in VSX or classed by Gaia.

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
Timed (`BY_HAND` and `OTHER_KIND` in `tools/gaia_tess_times.py`), it is HD 215323, G 9.1: the deep kind every 20.497504 ± 0.000009 days, middle MJD 59735.49593 ± 0.4 minutes, 7.6 hours long, 6 eclipses; the shallow kind 0.4810 of the way round, 12.4 hours long, 7 eclipses. Gaia's fade is 4.3 and 2.5 hours before the middle of a shallow one, foretold to under a minute, so TESS explains it. The pixels say the dimming is the star's own, each kind of eclipse put to them by itself (the deep in sectors 17, 57, 83 and 84; the shallow, which holds Gaia's fade, in 57, 77, 83 and 84). Eclipses of unlike lengths, not half way round, mean an orbit that is not round. The two kinds' periods differ by 0.000050 ± 0.000011 days, but the deep eclipses scatter about the time foretold three times more than their errors (chi squared 32 from 6); with that allowed for it is 1.8 errors, so no turning of the orbit is shown. SIMBAD has it as a spectroscopic pair and IJspeert and others (2024) among their candidates; VSX does not list it. *Its orbit, from Gaia's velocities* (`tools/gaia_sb2_orbit.py`, 21 December 2026): Gaia DR4 gives a two-star orbit of 41.2173 ± 0.0033 days, which is not twice the eclipses' period (40.9950). Its 23 dated velocities of both stars say otherwise: their difference fits 20.4975 days with chi squared 120 and 41.2173 with 2,466, and a free search from 5 to 120 days is best at 20.4962. At the eclipses' period, with nothing else taken from them, the orbit has eccentricity 0.402 ± 0.007, its nearest point at 93.3 ± 1.0°, speeds 76.8 ± 0.5 and 73.8 ± 4.8 km/s, masses 2.73 and 2.84 Suns (times the cube of the tilt's sine, near 1 as it eclipses); the stars are in line 0.0007 of the way round from the deep eclipse and 0.4847 from it, where the shallow kind is seen at 0.4810, 0.60 and 1.40 of their mean distance apart, so the deep eclipse is the short one, as it is (7.6 hours against 12.4). One pair, and Gaia's own period a false one. Chi squared 223 from 46 velocities: Gaia's errors are about half the scatter.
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
- **1861222084858776576: not explained.** Eclipses of 0.06 mag every 3.267 days; the fade, 0.124 mag, falls 15 hours from one, where TESS (269 hours) and Gaia (24 measurements) saw the star normal on other turns. TESS's light, the eclipses taken away, has a stretch of about a day and a half, 24 to 26 July 2021, fainter than five times its hourly noise (which is very low, 0.0002 mag): it is in the light as measured only (0.066 mag), not in the light with slow changes taken out (0.002), and starts the sector, where TESS's scattered light is worst, so it is most likely not the star's.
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
- **1972169512563266560: open.** Eclipses of 0.20 mag and 40 hours, G 9.4; TESS's two (2019, 2024) are 14 turns of 132.1652 days apart, and ASAS-SN's four faint measurements, the latest 2 December 2026, fall in eclipses that period foretells. Gaia's fade of 2015, 0.195 then 0.145 mag, the full depth then coming back, is 1.1 to 1.3 days after one: a day late. Gaia's times are good to seconds, so the eclipses come early or late by about a day, as a third star pulling on a pair of 132 days can make them. The search finds no period, for none that is steady has all three; it stays "possible".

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

Gaia's orbit alone made this one of the strongest cases for a dark companion. An eclipse of each star by the other means both shine, so it is not one. Its velocities run from 40 to 200 km/s, where their errors are about 6, and follow no orbit of three years. (Two more that Gaia rejects are left out, 20 December 2026.)
That is not explained; a close pair within the wide one would do it, and so would faulty velocities.

**The velocities are faulty, not an inner pair** (21 December 2026). Three times Gaia measured it twice within hours, and the velocity moved 80 km/s in 2 hours (MJD 58469.11 and 58469.19: 58 and 138 km/s), 46 in 4 hours and 26 in 1.7 hours; the best round orbit at any period from a day to 800 still leaves chi squared 420 for 23 velocities. Eclipses of 9 to 10 days in a 1,075-day orbit need the two stars to be some 45 Suns across together, so the red star whose lines Gaia measures is a giant, and a giant's lines cannot move that fast. Gaia gives several of these passes a high chance of being outliers (0.6 to 0.86), and none is flagged as double-lined. A likely cause: Gaia DR3 has a star 5.4 arcseconds away, 2.4 mag fainter in red light (about a tenth of the light), and another at 9.9; when Gaia scans along the line between them, the neighbour falls in the spectrograph's window, its spectrum moved in wavelength by the distance, on those passes alone. Each pass's flux is measured only to about 10%, so it cannot show a tenth more light, and the flux does not follow the velocities (rank correlation -0.30, p 0.17). The orbit stands on the eclipses and Gaia's path on the sky; its velocities say nothing either way.

It is not in VSX, nor in Gaia's or ZTF's lists of eclipsing pairs. SIMBAD has nothing within 5 arcseconds of it. ASAS-SN also has single faint nights outside the eclipses, up to 0.25 mag. ZTF measured it within two days of ten of them and saw nothing, so those are ASAS-SN's faults. The seven since December 2025 have no ZTF measurement beside them.

## Next

- ~~The 29 short fades not searched yet wait for ASAS-SN, which gives 500 answers a day.~~ *Done 21 December 2026: all 485 are searched.*
- The 65 short fades with no explanation that all bands support are looked at one by one, the 23 of 0.08 mag or more first. What could settle each is asked in this order: TESS, the images round it (a neighbour's light), NEOWISE, Gaia's velocities and spectra by date, and old plates.
  How interesting a star is and how easy it is to watch are noted apart.
- **The 351 stars whose every fade Gaia measured only once** (`tools/gaia_fades_single.py`). 291 of them have two such fades or more. Each is looked for in ZTF and ASAS-SN at the same moment, and what is seen makes the queue. What is nearest the moment decides: a measurement within two hours that is faint, with none then normal, is "seen"; one then that is normal is "not seen", whatever comes later; faint ones within a day but none within two hours are "faint within a day": the star varies then, but it is not shown to be the same fade. (Until 21 December two faint ones within a day were taken as seen, even against a normal one an hour from Gaia's.) *Done 21 December 2026:* **14 were seen faint by another survey at the same moment**, the deepest 397774517766512896 (0.25 mag), 2046896544722595712 (0.17) and 3118192234525408896 (0.16); 15 were faint in another survey within a day but not at the moment; 11 were watched and not seen; 41 are likely faults; for 270 no other survey measured the star then, 229 of those supported by all of Gaia's bands. The 14, timed from the fade the other survey saw (`python tools/gaia_fades_period.py single`, `periods_single.json`): **10 have a period** from the search, among them 397774517766512896 (36.79 days), 2046896544722595712 (8.468) and 3326170214741239808 (72.8), and **4 have none**: 3118192234525408896 (0.16 mag), 2081538690082997504 (0.08), 493395333185154048 (0.07) and 1134033479686324480 (0.06). *Graded 21 December 2026, evening* (`python tools/gaia_fades_confidence.py single`, `confidence_single.json`: the test the 485 have, every survey's measurements within 0.3 days of the fade left out, the other survey's at the same moment among them): of the 10 with a period, **7 repeat**, each in two surveys or three alone: 2046896544722595712 (8.468 days), 2006440602803792512 (5.414), 671116819282372608 (4.413), 3326170214741239808 (72.80), 411985739923034240 (6.383), 3336971408951378048 (3.302) and 397774517766512896, at 73.58 days, twice the search's 36.79 (every other eclipse was missing); 2012485099249239680 rests on one survey (33.31) and 465549514020990848 and 375815208974020992 are only possible. The search had also timed 16 stars under the earlier rule for "seen", now faint within a day (15) or not seen (1): their periods are timed from Gaia's own fade all the same, and 7 repeat (420649925908218112, 41.11 days; 518711760212746880, 14.66; 1762859675854228480, 15.67; 1983511833986382592, 1.484; 2052963585465907968, 274.6; 3343665441901915264, 3.258; 3384028994792018688, 28.51), 1958545463968392320 rests on one survey (151.9), two are possible and six have no period. The ten with no period were then searched for dips at any phase (`python tools/gaia_fades_dips.py single`, `dips_single.json`) and graded again: 493395333185154048, seen at the moment, **repeats** at 4.5113 days (ZTF finds half of it, 2.2556, ASAS-SN the whole); 1543190962161171200 eclipses every 33.077 days in both surveys, but 73 of the 105 good measurements at the fade's place round it are normal, so the pair's eclipses miss Gaia's fade and it stays only possible; 1997080116708890752 has 25.86 days in ASAS-SN alone, possible. So of Gaia's once-measured fades, **15 are eclipses of pairs** (8 of the 14 seen at the moment). Seven have no period from any search: 3118192234525408896 (0.16 mag), 2081538690082997504 and 1134033479686324480 among those seen at the moment, and they join the short fades looked at one by one. **The 229 that no other survey measured at the time,** all of Gaia's bands supporting the fade, were searched for dips at any phase in ASAS-SN and ZTF (`python tools/gaia_fades_dips.py alone`, `dips_alone.json`) and graded with the deepest of Gaia's fades as the time (`python tools/gaia_fades_confidence.py alone`, `confidence_alone.json`): 124 have a period; at it **88 repeat**, the fade in an eclipse that two or three surveys each see, 10 rest on one survey, 26 are only possible, and 105 have none. The control (`alone moved`, `confidence_alone_moved.json`) puts each fade 3 to 50 days from where it was: then 4 repeat and 2 rest on one survey, so about 84 of the 88 are eclipsing pairs whose eclipse Gaia caught, and some 4 are luck, which ones not known. Gaia's own fade stays in its series in the control, which can only help a moved fade, so the luck is if anything overcounted. **TESS bears the 88 out** (steps 9 to 11 for them by name, 21 December 2026): TESS watched 81 and saw dips in all 81; its own search, with Gaia's fade, settled a period for 65 and timed 66. Every one of the 66 agrees with the ground's period: 60 the same (to a few parts in ten thousand), 4 half or double it (two eclipses alike, or not), and 2 a third of it (42.23 and 12.22 days, TESS 14.08 and 4.07). So these 66 once-measured fades are eclipses of pairs, as the grades said, and the few the control puts down to luck are among the 22 TESS did not time. *Light from TESS's images for the last 9 stars it watched with no light curve, 22 December 2026* (`python tools/gaia_tess_images.py`, then `gaia_tess_period.py`, `gaia_tess_times.py` and `gaia_tess_pixels.py` for those with dips): 7 show dips and 5 have a settled period, all five among the 88 above. Four agree with the ground's period (2013194559134931712, 5.79451 days; 2073419690078393728, 6.9152; 2039353177705422336, 3.8107; 323671419782282240, 11.7074) and 3425407323900266112 is a third of it (TESS 15.0352, the ground 45.103, which missed two eclipses of three). The pixels put the eclipses on the star itself for four; for 2013194559134931712 two sectors of four do and two do not (the missing light 0.37 to 0.42 pixels off, no neighbour fitting), so its eclipses may be partly a neighbour's. 1826842250349382784 (the companion star) and 1765870516646579968 have dips but no settled period, 3681631951653852672 and 4493000339578196736 none. So of the 88, 71 are now timed by TESS, every one agreeing with the ground. *Which of the 88 are already listed, 22 December 2026* (`python tools/gaia_known.py all`, `known.json`): 28 are in a list of eclipsing pairs that was checked (Kostov and others 2025, checked, 8; IJspeert and others 2024, OBAF pairs, 20); 1933605413513902208 is a detached pair in ATLAS (Heinze 2018); 51 are only in Kostov's unchecked list of 900,000 stars a program thought might eclipse; 2 only in ATLAS, as 'dubious' (3681631951653852672, 4493000339578196736); and 6 are in none of these lists: 1821669559232536832, 2015657121578279168 (a member of NGC 7654), 1758643972178692096, 1981451383563421312, 3104794032506396672 and 1891377741734339200. None is in VSX, ZTF's periodic catalogue or the catalogue of cataclysmic stars. 426760186902969472 is named an RR Lyrae star of 0.3597 days in Gaia's match with known variables (Gavras 2023, from Pan-STARRS), and is in Kostov's unchecked list. SIMBAD did not answer for any of them, and VizieR's list of every table holding the star was cut short for 27. Not being in these lists does not make a pair new: they are eclipsing pairs whose eclipse Gaia caught, 59 of them with no checked label in the lists searched.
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
  - 1861222084858776576 is in Prša and others' TESS eclipsing pairs (2022): 6.5346855 days, eclipses of 0.051 and 0.042, so the 3.267 days found here is half the period, its two eclipses near equal. The eclipses were known; the fade of 0.124 mag 15 hours from one is not in that list.
  - 461846461935073024 is a member of an open cluster (Theia 1713, CWNU 1131 and OC-0262 in three lists) and in two LAMOST lists of H-alpha emission-line stars, so it may be young, and its fade dust of the same kind; that is to be read, not assumed.
  - 'Dubious' in ATLAS's variables, with ATLAS's periods and no class: 1235529638563490304 (0.50 days), 3146212188845908864 (237.9), 3444661735304090752 (379.9) and 4477377172719613312 (1.08), besides 2068318948239115008. In Kostov's unchecked list: 1235529638563490304, 1809185330553440896, 1826842250349382784, 187005388627725952, 2167162161669967360, 2213662810498997120, 4410637297932362496, 4477377172719613312, 4533195770280160768 and 461846461935073024.
  None of the 48 is in VSX, and no other table found names a kind for any of the rest; that does not make them new (18 replies were cut short, and papers are not tables).
- The papers are to be gone through for the four above before any is called new: lists of long-period eclipsing pairs and of stars with discs, and that of 2021 for the fourth.
