# Telescope targets: eclipsing binaries and fading stars for follow-up photometry

Stars found here that a 150 mm telescope in Northern Ireland can measure: what to look for, when, and
what came of it. Observing is done with TelescopeYoke. TelescopeYoke reads the requests, with every date and the error on it, from a folder the two projects share (`observing/requests` in
the private repository `common`), checks each against its own view of the sky, and puts what it measures in `observing/results`. No place or view is kept here. How star 1 was found is in [gaia-everyone.md](gaia-everyone.md), and the others below.

**A request is a suggestion, never an order.** SignalSearchYoke writes what it would like watched and why. It does not schedule, start or move anything. TelescopeYoke weighs the requests alongside its own programmes and shows them apart from its own plan, and Ryan agrees what is observed at the start of each night. A request listed here may never be observed.

**What the telescope has shown so far** (three stars on 20 December 2026, G 11.5 to 13.6): its photometry gives usable measurements, the check stars' scatter is close to what their own noise predicts, and frames dimmed by thick, patchy cloud are found and set aside. It has not yet shown how well one night repeats the next, so no night-to-night precision is claimed. Each result's own `shallowest_fade` and the check stars' scatter say what that run could have seen. All three results so far say `inconclusive` about a fade, rightly, since the star's usual brightness is not yet known.

**How deep a fade it finds** (TelescopeYoke's measure on its 8 kept runs, five of Tabby's star and these three, told here 21 December 2026; its `cache/fadestudy.json`, method `fadestudy.py`). Fades planted in the runs: none was called where none was put. 0.30 mag and more is always found; 0.10 every time in clear runs of bright stars, so 1983808186729549696's 0.10 eclipse is within reach; but only 0 to 20% of the time for 1924613916658248448 and 469659419765261312 in 16-second frames, whose own scatter is about 0.03. 0.03 is found only in the clearest runs. The check stars catch a drift common to the field from 0.05 mag in clear runs, not at 0.10 in the two faint ones. For 469659419765261312 (0.24 mag for 15 days) the nights' means, not one run, are what count. For 1924613916658248448 (0.15 mag in TESS's red light for 4.8 hours) it depends on whether its frames may be averaged over the eclipse's length; asked of TelescopeYoke.

**A good measurement is not a night of usual brightness.** A night counts towards the nights of usual brightness asked for only if it was judged good, was outside the events as the request now stands (a date moved later can put an earlier night inside one), was in the filter asked for (L where none is named), had at least 60% of the minutes asked for as good exposure, and matches the star's other nights. That is the rule in the shared folder's README and TelescopeYoke's `askedfor.baseline_nights()`. TelescopeYoke judges each night; [status.md](status.md) gives its verdict where the results carry it, and otherwise an upper bound ("at most"), since whether a night matches the others needs TelescopeYoke's own records. `python tools/status.py` writes it again.

| # | Star (Gaia DR4) | Place (RA, Dec; J2017.5) | G | What a night here would add | Next good date (UTC) | Status (measurements: [status.md](status.md)) |
|---|---|---|---|---|---|---|
| **8** | 469659419765261312 | 03h 59m 37.6s, +56° 54′ 43″ | 13.5 | **First choice.** The first close cover of a giant's eclipse: 15 days, 0.24 mag, every 904.6 days | **9 to 24 January 2027**; nights of usual brightness from now | Asked for. Measured 20 December 2026, judged good: 13.796, steady to 0.09 over 30 minutes, 50 of 66 frames (right flat; check stars wandered 0.027 mag against 0.030 expected from their own noise, judged so since 21 December). **Not a night of usual brightness:** 13.3 minutes of good exposure against the 18 needed. All five are still wanted |
| **10** | 458026719880692096 (NGC 957 167) | 02h 33m 01.9s, +57° 36′ 06″ | 12.2 | **Fading now** by 0.13 to 0.17 mag: when it is lowest, and when it returns | One short set a week | Asked for |
| **7** | 1983808186729549696 (TYC 3625-1772-1) | 22h 41m 31.4s, +47° 38′ 02″ | 11.5 | The whole shape of an eclipse seen well once: 16 days, 0.10 mag | **4 to 20 March 2027** | Asked for. Measured 20 December 2026, judged good: 11.592, steady to 0.03 over 40 minutes, 89 of 364 frames (right flat; check stars 0.0125 mag against 0.0107 expected; frames losing over 0.3 mag to thick, patchy cloud set aside, where the check stars wandered up to 0.055). **Not a night of usual brightness:** 5.9 minutes of good exposure against the 18 needed. All six are still wanted |
| 1 | 1827796970057388416 | 19h 48m 45.8s, +22° 33′ 11″ | 13.5 | A timing, to test whether its orbit is turning | 6 September 2027 (the best of 2027, checked by hand against the view; the request lists every eclipse from 26 December 2026, and TelescopeYoke works out which can be seen) | Asked for |
| 15 | 1972169512563266560 | 21h 28m 12.3s, +46° 14′ 54″ | 9.4 | A timing: do its eclipses (0.20 mag, 40 h, every 132.17 days) come a day early or late? | About 22 to 25 March 2027 (then 1 to 5 August, 11 to 15 December) | Asked for |
| 16 | 974684558008130944 | 07h 22m 27.5s, +46° 26′ 53″ | 12.5 | Little: one eclipse timed settles its period (two kinds, every 31.975 days) | 31 December 2026, about 18:15 by the request's fixed forecast (deep, 0.35 mag, 8 h, give or take 5 h); ASAS-SN's and ZTF's times, looked at after, give a period of about 31.9722 days and so about 15:15, inside that error (next-work S12), so an eclipse may be ending by dark; then every 32 days | Asked for, if a night is free |
| 17 | HD 215323 (2001993868526631680) | 22h 43m 21.3s, +52° 13′ 27″ | 9.1 | Timings of both kinds of eclipse, to tell whether their periods differ (an orbit turning) | Shallow 31 December 2026 15:36; deep 11 January 2027 07:00, 31 January 18:56; every 20.5 days | Asked for |
| 14 | 541445365706540288 | 03h 13m 19.8s, +69° 56′ 15″ | 13.8 | Its period, which nothing measured can settle: 87.53, 105.04 or 175.06 days. An eclipse of 0.50 mag, 9.4 h, or none, on a night only one period foretells | **24 December 2026 (tomorrow, as of 23 December)**, the end of one at 20:23 if 105.04, the one night that tells 105.04 from the others; **11 January 2027**, 23:08 (10 January) to 08:33, if 87.53. A night rules a period out only if it was watched through, widened by the error, and measured well; cloud or a short run leaves all three open | Asked for |
| 11 | 1924613916658248448 | 23h 22m 38.0s, +42° 21′ 39″ | 13.6 | A test of a date foretold; its depth in one more colour | 29 December 2026, 14:54 to 19:44 | Asked for, if a night is free. Measured 20 December 2026, judged good: 13.776, steady to 0.13 over 42 minutes, 73 of 113 frames (right flat; check stars 0.033 mag against 0.041 expected). A night of usual brightness by its length (19.5 minutes of good exposure against 18), the first of three, if TelescopeYoke finds it comparable |
| 12 | 2179905157832275200 | 20h 35m 45.3s, +49° 15′ 53″ | 13.2 | Little: a test of a date foretold | 2 January 2027, 19:19 to 01:15 | Asked for, if a night is free |
| 13 | 1854638896424423680 | 21h 13m 57.6s, +32° 07′ 11″ | 13.8 | Little: the same | 18 January 2027, 18:08 to 02:51 | Asked for, if a night is free |
| **20** | 3327364494827054976 | 06h 27m 05.2s, +09° 33′ 59″ | 13.2 | **Fading now** by 0.12 mag since mid-2025: how deep it goes, when it returns, and its colour while faint (a Be star's disc, or dust) | One short set a week | Asked for |
| 18 | 3741328389295644288 | 13h 45m 20.7s, +15° 17′ 56″ | 14.0 | A timing of either eclipse (0.19 or 0.13 mag, 4 h), testing its period of 34.700 days and the second eclipse's phase | 7 March 2027, about 21:15 to 01:15 (every 34.7 days, two kinds; the request lists them to June) | Asked for |
| 19 | 1345818076534104192 | 17h 39m 54.1s, +41° 53′ 08″ | 13.1 | One eclipse seen, which settles its period at 146.592 days (a fifth of 732.96, and OpenOrbit's astrometric 146.15 ± 0.45) | 18 April 2027, about 13:20 to 02:20; then 12 September 2027 | Asked for |
| 4 | 237913154949424640 | 03h 26m 34.4s, +42° 00′ 14″ | 13.4 | Nothing for science: a first trial with a known answer, 0.62 mag, 7.2 h | 31 December 2026, 21:44 to 04:54 | Asked for, as a trial |
| 2 | 2273739850960152832 | 21h 14m 45.6s, +73° 27′ 43″ | 13.4 | Nothing: TESS has 81 of its eclipses | | Dropped |
| 3 | 523649593913651072 | 00h 53m 34.7s, +62° 45′ 40″ | 12.2 | Nothing: TESS has seven of each kind | | Dropped |
| 5 | 2198402757348761344 | 22h 11m 47.1s, +56° 41′ 05″ | 13.8 | Nothing: TESS has twenty of each kind | | Dropped |
| 6 | 519576350012736640 | 01h 37m 19.9s, +67° 32′ 09″ | 12.3 | Nothing: TESS has six and eleven, and which is deeper is settled | | Dropped |
| 9 | 2011040856365236736 (TYC 4012-1304-1) | 23h 39m 46.3s, +58° 46′ 53″ | 11.7 | Nothing: the question was whether an eclipse comes, and TESS has seen it come | | Dropped |

**Looked at again on 20 December 2026.** TESS had been asked about none of stars 1 to 10 before they were put here. It had watched seven of them in eclipse, so five are dropped and the rest set in order of what a night would add.

**Status** is one of: *Asked for* (an open request; "if a night is free" and "as a trial" say how much it is wanted), *Dropped* (the request withdrawn, kept for the record), or *Not asked* (worked out here, no request written). What has been measured, and how many nights of usual brightness each has, is in [status.md](status.md), made from the shared results; the **Next good date** is the best night judged here, while the request lists every event and TelescopeYoke judges what can be seen.

## What is known of each, and by whom

Every table VizieR holds was asked for each star (20 December 2026; for stars 4, 8, 10, 11 and 12 the reply was cut short), and then lists of eclipsing and varying stars by name, ExoFOP, recent Zenodo files and papers. **No list searched has everything,** so "nobody found" is as far as it goes.
Colours, temperatures and distances are Gaia's. `tools/gaia_known.py` keeps each lookup with its table, server, date and control.

Two searches of TESS's images by program had picked out many of these before: **Kostov and others (2025)** give 900,000 stars that might eclipse, unchecked and with no periods, and **IJspeert and others (2024)** 69,057 candidates. Being in either is not a report that a star eclipses, but it is an earlier sign of it.

| # | What it is | What others had | What was added here | Still open |
|---|---|---|---|---|
| 8 | Orange giant, about 4,900 K, 20 Suns across, 2,300 parsecs or more | Gaia DR4: two orbits that disagree, 883 ± 5 and 933 ± 13 days, masses near 2.3 and 2.0 Suns. ATLAS: "dubious". Nobody found with the eclipses | Both eclipses, 904.6 days | The eclipse's shape, and so the two sizes; which orbit is right |
| 10 | Hot star, about 18,000 K, in the cluster NGC 957 (2.2 to 2.6 kiloparsecs) | ATLAS: "dubious", long changes. Not among the cluster's two known Be stars | The fades of 2015 to 2016 and 2026; the infrared rise | What dims it (below) |
| 7 | Orange giant, 4,400 to 4,900 K, about 29 Suns across, about 4,000 parsecs | Gaia DR4: orbit of 1,578 ± 11 days, masses 1.80 and 1.73 Suns. One fade, unconfirmed (Juenemann). Its one paper in SIMBAD finds it not a member of the cluster ASCC 124 | That it eclipses, the period, the second eclipse | The shallow eclipse's shape; why Gaia's dates differ |
| 14 | Reddish star (BP−RP 1.7), about 1,500 parsecs | Nobody found, in any list asked | Two eclipses in TESS, 525.18 days apart, and a shallow one in Gaia | Which period: a night with an eclipse, or with none, settles it |
| 1 | Cool pair, 890 parsecs | Gaia DR4: eclipsing, two eclipses, 39.15 days (twice ours). Kostov's unchecked list | The right period; two unlike eclipses at uneven times | Whether the orbit turns |
| 11 | Orange star, 5,100 K (LAMOST), 430 parsecs | Gaia DR4: orbit of 52.54 ± 0.14 days. Kostov's unchecked list | That it eclipses; 52.6712 days | What the companion is |
| 20 | Star of G 13.2, BP−RP 0.8 | Gaia-HELIX: H-alpha emission, "Be?"; ATLAS long-period fit 1,087 days | Faded 0.05 to 0.11 mag in Gaia 2014 to 2016, less in ASAS-SN V; steady 2018 to mid-2025; fading again since | Its depth and colour now |
| 18 | Star of G 14.0 | Kostov's unchecked list of stars that might eclipse; no period anywhere | Eclipses timed across Gaia, ZTF, TESS and ASAS-SN: 34.700 days, two kinds at phases 0 and 0.4625 | The second eclipse's phase over more orbits |
| 19 | Star of G 13.1 | Kostov's unchecked list only; OpenOrbit: an orbit of 146.15 ± 0.45 days, inclination 97.5° | Two TESS eclipses 732.96 days apart and Gaia's three cycles before, all at the astrometric orbit's conjunction | An eclipse seen at 146.59 days |
| 12 | Hot star, about 9,700 K, 2,100 parsecs | IJspeert: candidate, with wrong periods (24.47 and 374 days) | 46.7505 days | Little |
| 13 | Yellow star, 5,300 K, 1,500 parsecs | Kostov's unchecked list | That it eclipses; 41.2809 days | Little |
| 4 | Yellow-white star, 6,325 K (LAMOST), 1,300 parsecs | **Known:** ASAS-SN, ASASSN-V J032634.44+420014.3, 5.3556 days; Gaia DR4 5.3569 | Nothing. The half period first given here was wrong | Nothing |
| 2 | Yellow-white star, 960 parsecs | Gaia DR4: eclipsing, 4.0248 days. Kostov's unchecked list | Nothing but better timing | Nothing |
| 3 | Hot star, 1,300 parsecs | Gaia DR4: eclipsing, 64.40 days. Kostov's unchecked list | The right period, 12.35408 days; both eclipses | Nothing a night would settle |
| 5 | Hot star, about 10,000 K, 2,200 parsecs | IJspeert: candidate (no period in VizieR's part of the catalogue). Gaia DR4: eclipsing, no period | The right period, 7.758334 days; both eclipses | The same |
| 6 | Yellow-white star, 6,200 K, 630 parsecs | ASAS-SN: a rotating star, uncertain. One fade, unconfirmed (Juenemann). Kostov's unchecked list | That it eclipses; 20.56433 days; both eclipses | The same |
| 9 | White star, spectral type A0, 510 parsecs; masses near 1.7 and 0.7 Suns | Gaia DR3 and DR4: orbit of 50.70 ± 0.03 days. IJspeert: candidate, with a wrong period (4.174) | That it eclipses; 50.73298 days; both eclipses | Sizes and masses, from data that exist |

**A mistake worth keeping.** Earlier versions of this page said of several of these stars that TESS's lists did not have them, when neither list above had been asked, and TESS's own light curves had not been looked at.

**Star 9 eclipses.** TESS saw it fall by 0.19 mag for 10.8 hours at MJD 58784.07 and 59900.19, 22 turns of 50.7330 days apart, and by 0.015 mag for 8.9 hours three times, 0.456 of the way round. That is Gaia's period, and the one its three fades gave.

**Star 1 has a second eclipse,** about 0.32 mag deep and 10.3 hours long, 0.628 of the way round. TESS's deeper eclipses come every 19.57351 ± 0.00008 days and the shallower every 19.57313 ± 0.00004. An orbit that turns would make them differ so, but that rests on three and four eclipses, and the errors may be too small.

**Star 4 has two kinds of eclipse.** Of 13 pairs next to each other in TESS, the even ones are 0.0135 ± 0.0019 mag shallower, so the two stars go round in 5.3569 days, and 2.678 is half the period.

## 1. 1827796970057388416

*Written before the second eclipse was found (above).* An eclipsing pair, not in VSX. One eclipse every 19.5732 days, 13.5 hours long with 2.5 at the
floor. Middles fall at BJD (TDB) 2458719.3611 + 19.57324 n, good to about 6 minutes in early 2027.

**What an observation adds:** a timing of our own, and whether alternate eclipses differ in
depth (0.60 against 0.55 mag in ASAS-SN, from 13 measurements). If they do, the two stars
go round in 39.146 days.

| Evening | Middle (UTC) | To watch (UTC) | Seen | Use |
|---|---|---|---|---|
| 9 July 2027 | 10 July 02:56 | 23:50 to 01:10 | Fading, 0.39 to 0.53 mag down | Good but short |
| 18 August 2027 | 18 August 06:27 | 00:30 to 03:00 | The start of the fading | Fair |
| **6 September 2027** | 20:13 | 20:37 to 01:47 | From the floor nearly back to normal | **Best** |
| **15 October 2027** | 23:48 | 18:48 to 23:18 | Fading to the floor | **Best** |
| 4 November 2027 | 13:35 | 18:13 to 19:53 | The last of the brightening | Poor |

6 September is an even eclipse, and so is 15 October. The odd ones are 9 July and 18 August, so comparing
depths needs at least one of those, or later years.

Also needed: a few nights outside eclipse, for its usual brightness.
The long runs have gaps of under an hour. To do in spring 2027: check the view again, and work the times out again with `tools/gaia_eclipse.py`.

**Observations:** none yet.

## 2 to 6. Five eclipsing pairs not in VSX

From `tools/gaia_north.py` (next section). Times are UTC as seen from Earth, for the star 30 degrees up or more with the Sun 12 degrees down.
Each is timed from ASAS-SN's nights since 2014 with `tools/gaia_eclipse.py`, and **every dip Gaia
saw falls in the predicted eclipses** (for star 5, five of six), though Gaia's measurements were not used in the timing. Errors are 5 to 13 minutes unless given.

*Stars 2, 3, 5 and 6 are dropped, and star 4 is now a trial only (above). What follows is as it was found.* **Star 4 was the one to watch first.** The view was checked with TelescopeYoke on 19 December 2026 for this winter's
eclipses of all five.

| Star | Middle of eclipse | To watch | Seen |
|---|---|---|---|
| 4 | 24 December 2026, 00:25 | 21:07 to 02:37 | The way in and the floor, beside a full Moon |
| **4** | **1 January 2027, 01:16** | 31 December, 21:58 to 02:08 | **The way in and the floor, the Moon down** |
| 3 | 13 January 2027, 19:32 | 18:01 to 20:11 | The floor; its frames must be shorter, at G 12.2 |
| **4** | **4 February 2027, 21:01** | 18:40 to 23:25 | **The floor and the way out, no Moon** |
| 4 | 27 January 2027, 20:09 | 18:19 to 23:49 | The same; the spare night |
| 4 | 11 and 19 January 2027, 18:25 and 19:17 | About 18:00 to 23:00 | The same, less well placed |

31 December and 4 February together make a whole eclipse of star 4. It also needs nights out of eclipse in the same
filter. None of the five has a neighbour within 15 arcseconds that would spoil the measurement.

**What an observation adds:** a well-covered eclipse from one telescope. ASAS-SN has only a few points in each, so
the shape, the two depths and a timing to a minute or two are new. Star 6 is the
most worth having when it can be had: it never sets from Britain, Gaia gave it no class, and which of its two eclipses is the deeper is not settled (0.61 ± 0.02 and 0.66 ± 0.05 mag).
Stars 3, 5 and 6 have their second eclipse well off the half-way point (0.27, 0.57 and 0.58 of the way round), so their orbits are not circles.

**What others have already.** None is in VSX, looked up live on 19 December 2026 (within 36 arcseconds), nor in ZTF's or WISE's lists, the first list of TESS's eclipsing pairs or Gaia DR3's of
eclipsing pairs. (Neither of the two TESS searches named above had been asked.) **ASAS-SN's own list (VizieR II/366, 2021) has two of them**, which an earlier version of this page missed by asking the wrong table: star 4 as an eclipsing pair,
ASASSN-V J032634.44+420014.3, with twice the period first found here (5.3556 days, and right), and star 6 as ASASSN-V J013719.92+673209.6, a rotating star, uncertain, with no period. Gaia DR4 itself classes all but star 6 as eclipsing. Its table of eclipsing pairs has star 2 with the period found here, star 4
with twice it, star 3 with a wrong one, and not stars 5 and 6. ATLAS's list has stars 4 and 5 as "dubious", star 4 with half the period (2.6785 days). An earlier version
of this page said ATLAS had no usable period for it, which was wrong. SIMBAD, asked through Harvard's copy on 20 December 2026, has none of stars 1 to 6.
Papers have not been searched properly either, so none is called a discovery.

**Where they would be reported:** VSX takes variable stars found in public survey data, without observations of one's own, with a
phase plot, period, epoch and range, the surveys credited ([its questions and answers](https://vsx.aavso.org/index.php?view=about.faq)). Reporting them is Ryan's to decide.
**It is closed to new accounts** since about 14 December 2026, and will stop all submissions about a month later, until VSX 2.0, hoped for by the middle of 2027
([its notice](https://aavso.org/blog/preparing-for-vsx-2-0/)). It takes none by email. So these wait for VSX 2.0, and a report with a DOI comes first.

## 7. 1983808186729549696: a giant eclipsed every 4.3 years

An orange giant, 4,400 K, about 4,000 parsecs away, not in VSX and with no class from Gaia. **Two independent kinds of
measurement agree on it:**

- **Its light.** ASAS-SN saw it fade by 0.26 mag for 13 days in October 2017, January 2022 and April 2026, and by 0.10 mag for 16 days in
  between, in August and September 2018. Each deep fading was timed by itself, at BJD 2458048.72 ± 0.54, 2459604.78 ± 0.63 and 2461160.99 ± 0.29:
  **1,556.1 ± 0.3 days** apart. The shallow one was seen well only in 2018. From that and the deep ones' period it was due again on 7 December 2022: the one night well inside it, 2 December, was
  down by 0.058 mag where 0.058 ± 0.012 was expected (report 1.2; 1.1 had 0.059 ± 0.013), with the 2022 nights kept out of the fit. (Earlier versions gave the period to ± 0.12 and then ± 0.2, which was too sure.)
- **Its motion.** Gaia, from its path and its velocity together, finds an orbit of 1,578 ± 11 days, eccentricity 0.54, seen
  at 91.4 ± 1.6 degrees, which is edge-on. Its two stars should cross at MJD 58060 ± 5 and 58349 ± 7; the fadings were at 58048.4 and
  58364.1.

**Someone else has listed one fading.** Fabian Juenemann's [Gaia DR4 dip candidate catalogue](https://doi.org/10.5281/zenodo.25384688) (first released 17 December 2026)
has this star and star 6, 519576350012736640, each as a single unconfirmed event with no eclipse period. It gives Gaia's orbit beside this star without
linking the two. Its SIMBAD check of 16 December found nothing at star 6; this star was not checked. Any report of either must cite it.

**The two do not agree within their errors.** Gaia's period is 22 ± 11 days longer, and its orbit has the stars cross 11.5 ± 3.2 days after the deep eclipse and 15.1 ± 4.6 days (report 1.2) before the
shallow one. Together that has a nominal probability of about 0.00005, taking the errors as normal with the correlations Gaia gives; errors neither side has allowed for would make it less remarkable. (Earlier versions took the errors as independent and called the two compatible.) The cause is not
known; Gaia's data cover only about one and a quarter turns. The eclipses give the better period.

So the likely answer is two stars eclipsing each other in turn, nothing stranger. It is rare all the same: the stars' sizes and masses
could be measured from it, at a period where few pairs can be. No mass is given here, since the companion's own velocity
has not been measured.

    python tools/gaia_eclipse.py 1983808186729549696 --period 1556 --middle 58048.6 --from 61393 --reach 15

and the same with `--period 1556.063 --middle 58364 --orbit 1556.14 0.28` for the shallow one: its middle comes from 2018 alone, its period and that
period's error from the deep eclipses, since two stars on one orbit repeat both at the same rate. Both errors are carried into the dates. (An earlier version also used the one night of 2022 as
an eclipse timed in its own right, and gave ± 14 hours, which was too sure.)

| Eclipse | Begins | Middle | Ends |
|---|---|---|---|
| **Shallow, 0.10 mag** | 3 March 2027, about 20:00 | 12 March, about 05:50 ± 21 hours (report 1.2) | 20 March, about 15:30 |
| Deep, 0.26 mag | 27 July 2030 | 3 August, about 13:40 ± 14 hours (report 1.2) | 10 August |

**To watch in March 2027:** one short set of frames every clear night from 4 to 20 March, before dawn, when the star is 34 to 36 degrees up
in the north-east. A missed night costs little. **First, several nights outside eclipse**, in the evenings of December and
January while it is high, with the same filter, exposure and pointing. They are needed for more than its usual brightness: a fading of 0.10 mag over 16 days
depends on one night agreeing with the next, and how well TelescopeYoke does that for so bright a star has not been measured. Within a
night 1 to 2% is realistic. Frames of 2 seconds or a lower gain, so as not to fill the camera's wells. No neighbour within 20 arcseconds matters: all are
nearly 8 magnitudes fainter or more.
It would be the first good cover of the shallow eclipse's whole shape.

**Not claimed as a discovery.** Gaia's orbit is published in DR4, and DR3 already had its velocity changing as a companion would make it. Its eclipses are marked in neither.
VizieR's lists of variable and binary stars, Zenodo, arXiv and web searches of its names gave nothing else (19 December 2026). SIMBAD has it as a plain star with one paper (20 December). A report on
this star and stars 3, 5 and 6, made by `tools/eclipse_report.py`, is at <https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/> (version 1.0, 19 December 2026, doi:10.5281/zenodo.25430223).

## The search of the northern sky

    python tools/gaia_north.py light        then vsx, pick and study

Every star north of −5 degrees between G 10.5 and 14 that has a light curve in Gaia's variability table and 20 measurements
or more: 2,368,401. It does not depend on where a radio telescope pointed.

| | |
|---|---|
| Possible eclipsing pairs, to Gaia | 37,764 |
| ...single in Gaia's images, with a good fit and eclipses of 0.1 mag or more | 19,969 |
| ...and not in VSX | 1,694 |
| Light that fades, flares, or wanders as 1 in 10,000 like stars do | 816 |
| ...single, not eclipsing to Gaia, not in VSX | 216 |

*Corrected 20 December 2026: these were 1,718 and 220. VSX had been fetched only to magnitude 17, and it gives some red stars in blue light, where they are far fainter. The whole of it is used now
(`gaia_north.py vsx`, then `relist`). The stars named in this file were looked up in VSX itself and are not in it.*

**No star like Tabby's yet.** Of the 46 that faded most oddly and are not in VSX,
most look like eclipsing pairs once ASAS-SN's nights are added, star 6 among them. Star 7 was another. Three that Gaia
does not call eclipsing had no sound period. `tools/gaia_rare.py` adds ZTF's measurements, tries every period on them, and watches them for new fades (19 December 2026):

- **370895959591587712** (G 13.6, 01h 04m 00.9s, +39° 37′ 17″): a strong candidate for a pair eclipsed every **550.07 ± 0.02 days**. Five fades in ASAS-SN, Gaia and
  ZTF fit one shape, about 1.5 days long and 0.67 ± 0.07 mag deep. A sixth, at MJD 59125, seen by ASAS-SN and ZTF on the same night, is of another kind: probably the second eclipse, seen once only.
  - *Every eclipse due.* With this period nine main eclipses were due in the years measured: five were seen, at MJD 56625, 57725, 58826, 59375 and 59926, and nobody was measuring at the other four (57175, 58275, 60476, 61026). Ten of the other
    kind were due: one seen, one too little measured, eight not measured. None is contradicted, but none was seen that had not been used to find the period.
  - *Other periods.* Of all from 1.5 to 1,500 days, no other leaves every fade explained and none contradicted. 275.0 days, the next best, has a normal measurement in the middle of an eclipse, and two fades it can't explain.
    183.3, 137.5 and 91.7 leave three or four fades unexplained.
  - *Chance, and the seasons.* 550 days is close to a year and a half (547.9), and half its eclipses fall in June, when the star is little measured. Six fades were made up on nights when it was measured and normal. Put at
    random, 0 of 250 sets had a period with no contradiction (at best 24); put at the real fades' times of year, 0 of 250 (at best 12). That leaves up to about 1% for each, at 95% confidence, not none. These sets went through the first search only, not the judging by a whole fitted shape.
  - *The next eclipses* (`gaia_rare.py next 370895959591587712 550`, 23 December 2026; the shape fitted to the five: middle BJD 2456625.953 ± 0.045, period 550.065 ± 0.019 days, 0.67 ± 0.06 mag deep, about 1.45 days long; left out one at a time, the period stays 550.04 to 550.07): **20 June 2027, 01:02 UTC ± 5 hours**, then 21 December 2028, 02:29 ± 5 hours, and 24 June 2030, 04:10 ± 6 hours, if the period is right. The 2027 one falls in a short June night; the 2028 one in a long December one. Both asked of the telescope (`observing/requests/ssy-370895959591587712.json`, 23 December 2026).
  - *The night left out.* ASAS-SN has it 0.10 mag down at MJD 61247. On the same images one of 20 neighbours was down as much, and their spread was 0.05, where it was 0.04 or less at the real fades.
    Those neighbours were 0.10 down by fault on 14 of 19,937 nights, and 0.15 down on 2, so a night must now be down by 0.15 to count. This is a reason to leave it out, not proof that the star did not fade.
  - *Colour.* In Gaia's blue and red the fade of 2016 was 0.54 to 0.66 and 0.51 to 0.62 mag deep: nearly grey, as eclipses by a star of like colour are. Fine dust would redden it; coarse or thick dust need not.
  - *Next, if the period is right:* 20 June 2027, about 01:00 UTC ± 5 hours, then 21 December 2028. In June from Britain the star is only 20 to 35 degrees up, in twilight, from about 00:00 to 02:00 UTC, so December 2028 is the better one.
  - *Known?* Not in VSX, Gaia's eclipsing pairs or orbits, ASAS-SN's, ATLAS's or TESS's lists, or Juenemann's catalogue, bar three of its files not read. SIMBAD was down.
- **4322617750005006976**: two fades of 0.4 mag, at MJD 58031 (Gaia) and 61091 (ASAS-SN). ZTF saw none. Too few to give a period.
- **1859138579047528576**: ASAS-SN's faint nights have errors of about 0.1 mag each and may be noise. Only Gaia's, 0.10 mag at MJD 57920, is sure.

Not looked at: the 1,694 pairs beyond the odd ones, the 35 slow changers fetched, and the sudden brightenings, nearly all of stars whose
place Gaia measured badly, which is the mark of a close double.

## Possible, not worked up

| Star (Gaia DR4) | Place | G | Why | Against it |
|---|---|---|---|---|
| 4170905864298002688 | 18h 06m 29.8s, −08° 09′ 39″ | 10.4 | A hot star with emission lines whose path is bent by something unseen; it varied by about 0.1 mag in Gaia's data | Never more than about 27 degrees up from Britain, and no event can be predicted |

## Adding one

A star goes in the first table when it has a brightness TelescopeYoke can measure, a change of
5% or more, a reason to measure it that existing surveys don't already meet, and a date or season
when it is up in the dark. Before that, as much as the star is worth:

1. TESS, ZTF, ASAS-SN and NEOWISE are asked whether they have already answered the question.
2. `tools/gaia_known.py all` asks every list, and the papers it leads to are read, with their tables.
3. The table above says what others had, what was added here, what is open, and what a night would add. If that is nothing, the star is not asked for.
4. The request in common's `observing/requests` carries what TelescopeYoke needs and nothing it has to find out again: the star's names (Gaia, TIC, others), its kind
   in the lists and the papers on it, its usual brightness and the light curves that show it, the question and the explanations the night can tell apart, the
   event foretold with its error, the change expected and so how precise a measurement must be, the measurements before and after that the change is judged
   against, the filters, the priority and the last useful date, and what earlier nights gave. When and how long it can be seen, exposures and the kit are TelescopeYoke's.

Something that won't wait can be asked for first and looked into after: the January giant's measurements before its eclipse are not held up for the lists. The view from the site is checked with TelescopeYoke before a date is given here.
Results go under the star, whatever they show.

## 8 and 9. Two eclipses due in January 2027

*Star 9 is dropped: TESS has seen it eclipse (above).*

Both come from [gaia-fades.md](gaia-fades.md), which has the evidence. Neither is in VSX.

| | 8. 469659419765261312 | 9. 2011040856365236736 |
|---|---|---|
| How sure the eclipse is | Sure: four passes of each eclipse, and Gaia's orbit from two kinds of measurement | Likely: three fades, each 26 turns of 50.73 days apart, the period of Gaia's orbit |
| Depth | 0.24 mag | About 0.2 mag |
| Length | 14.9 days | About 10 hours, from few measurements |
| Middle | 17 January 2027, 04:30 UTC ± 18 hours | 17 January 2027, 04:30 UTC ± 5 hours; then 8 March, about 22:00 |
| Nights of usual brightness | Five, before 8 or after 26 January | Three, any |
| What it adds | The first close cover of the eclipse's shape, and a middle to set against 904.6 ± 0.4 days | The first eclipse watched through, or a star that stays bright, which would rule the period out |

The two middles fall at the same hour by accident. For star 8, nights that agree with each other matter more than long runs: the same filter, exposure and pointing throughout.

    python tools/gaia_rare.py next 2011040856365236736 50.731

## 11 to 13. Three eclipsing stars that TESS settled

Found 20 December 2026. How is in [gaia-fades.md](gaia-fades.md): the periods, what TESS's pixels say of which star dims (consistent with the star itself in each; the check's own error rate, measured with TESS's star images, is in [stellar-workflow.md](stellar-workflow.md)), and the timing. The dates are good to 2 to 7 minutes. The first dates sent to TelescopeYoke that day were wrong by 16 minutes for star 11 and by half an hour for star 12, and star 13's
were for three periods, of which ZTF has since picked one. Whether each can be seen from here at the time is for TelescopeYoke to work out.

## 17. HD 215323: do its two kinds of eclipse keep different periods?

An eclipsing pair of G 9.1 on an orbit that is not round (eccentricity 0.40 from Gaia's velocities), every 20.4975 days: a deep eclipse of 0.29 mag lasting 7.6 hours and a shallow one of 0.07 mag lasting 12.4 hours, 0.481 of the way round. An orbit that turns makes the two kinds keep slightly different periods. TESS's timings differ by about 0.00005 days a turn, but whether that is real rests on which of its few deep eclipses are counted ([gaia-fades.md](gaia-fades.md)). Each eclipse timed here, years after TESS's, lengthens the baseline. The request lists both kinds to July 2027, each foretold to about a quarter of an hour; the deep ones matter most.

## 16. 974684558008130944: two kinds of eclipse, too few timed

*Gaia DR4 rows read 23 December 2026, after the work above; looked at, not tested:* Gaia DR4 resolves a companion, 974684558006208128, 1.98 arcseconds away (about 615 au at the star's parallax), and fits the two together (nss_resolved_pair, DiverseAcceleration; nss_multiplicity, one pair). Within TESS's 21-arcsecond pixels its light is in the star's, so it dilutes the eclipses' depths; how much is not worked out here.

An eclipsing pair of G 12.5 with a deep eclipse (0.35 mag, about 8 hours) and a shallow one (0.13 mag, about 3.5 hours) 0.467 of the way round, every 31.975 days. TESS saw two of each, and on 22 December 2026 `gaia_tess_times.py` found fewer than two that show by themselves well enough to time, so it stays "possible" ([gaia-fades.md](gaia-fades.md), "Two kinds of eclipse"). The two deep ones, 23 turns apart, give 31.9746 days; the period fitted with Gaia's fade, 31.9735, puts the 2027 eclipses about 1.5 hours earlier. One eclipse timed here settles which.  *Timed from the ground, 22 December 2026* (`tools/gaia_s12_timing.py`, `fades/s12_timing.json`; the test committed before any measurement was set against an eclipse, df648c4). ASAS-SN's 3,657 measurements and ZTF's 970, against TESS's shape of both eclipses, give **neither** period: the best is 31.97240 days (31.97238 to 31.97244), with 37 measurements in an eclipse, but the first eclipse's shift came out at the edge of the ±0.05 days the test allowed, so that fit is not sound as fixed. Looked at after the test, with the shift free to ±0.4 days: ASAS-SN alone gives 31.97222 (26 measurements in an eclipse) and ZTF alone 31.97172 (7), the shift 0.07 days. So the ground's eight years point to about 31.9722 days, shorter than either; that fits TESS's 2022 deep eclipse to 0.013 days but puts its 2019 one 0.07 days (1.6 hours) early, and a period that has changed (the orbit turning, or a third star) would do that as well as a TESS time measured off. Not settled. It moves the deep eclipse of 31 December 2026 to about 15:15 UTC from the request's 18:15, inside the request's error of 5 hours, so the request stands; one eclipse timed at the telescope settles it. The request lists the deep and shallow eclipses to June 2027, the first deep one on 31 December 2026 about 18:15 UTC, give or take 5 hours.

## 15. 1972169512563266560: eclipses that may come early or late

An eclipsing pair of G 9.4: eclipses of 0.20 mag (0.29 to 0.38 in ASAS-SN's g), 40 hours long, every 132.1652 days by TESS's two (2019 and 2024, 14 turns apart). ASAS-SN's faint measurements, read again 22 December 2026, fall within -0.41 to +0.69 days of the dates that steady period foretells, inside the eclipse. Gaia's fade of 2015, at the full depth, is 1.2 days after its date, too late to be in the eclipse ([gaia-fades.md](gaia-fades.md), "1972169512563266560: open"). So whether the timing moves rests on Gaia's one fade: a third star pulling on the pair would do it, and so would a fade that is not this eclipse.

**What an observation adds:** one eclipse timed. Foretold middles, by the steady period: 24 March 2027 about 17:00 UTC, 3 August 2027 about 21:00, 14 December 2027 about 01:00, each give or take a day; the request lists every night within two days of each. A short set on each such night gives the depth that night, and so where in the eclipse it is. Three nights of usual brightness are asked for besides.

## 10. 458026719880692096: a hot star in NGC 957, fading now

It was faint for months in 2015 and 2016, and is faint again ([gaia-fades.md](gaia-fades.md)). The likeliest cause is a disc of gas round a fast-spinning hot star, seen edge-on; that is not proved.

**While it was faint in 2015 and 2016 it was brighter in the infrared.** NEOWISE measured it on 21 visits from February 2014 to January 2024, at 3.4 and 4.6 micrometres:

| Visit | 3.4 | 4.6 |
|---|---|---|
| Usual, 19 visits | 10.87 to 10.91 | 10.90 to 10.95 |
| August 2015 | 10.73 | 10.66 |
| February 2016 | 10.68 | 10.59 |

Something warm or glowing came with the dimming, and more so at the longer wavelength. New gas round the star does that; a star passing in front does not, nor does cold dust. Hot new dust is not ruled out. One spectrum (LAMOST, January 2020, when it was bright) shows plain hydrogen absorption and no sign of a disc.
There is no infrared measurement of the fade now going on. The cluster's two known stars of this kind are others, Hoag 94 and 188. A search of the cluster for stars with hydrogen-alpha in emission, by slitless spectra in January 2004 and January 2005 (Mathew, Subramaniam and Bhatt 2008, arXiv:0804.1498, read 22 December 2026), found only Hoag 94 and 188; this star is not among them, but the paper gives no faint limit, so that is not proof it had none then (188, found, is V 12.0). Yadav and others (2008, arXiv:0810.1409), on the same two, do not name it. It is not in the 2024 list of stars that gain and lose such discs, found by their infrared light (Jian and others), though that list has others nearby.
A newer list of 3,300, over the whole sky (Jia and others, arXiv:2611.02450), picks stars that brighten at 3.4 micrometres and redden together on two visits or more, as this one did. **It is in it** (table read 21 December 2026, `bet_table.csv`): its 3.4-micrometre light ranged over 0.224 mag and its colour over 0.166, the two going together (r = −0.86), with no period or type given. So the infrared rise was found first by Jia and others, and the behaviour is of a known kind, and what is new, if anything, is the dimming that goes with it and the fade now.

**Still faint on 20 December 2026** (ASAS-SN's new service, read 22 December; its old client closed on 1 December): in each of its four cameras in g, the last nights are 0.13 to 0.16 mag below the star's usual of November 2024 to May 2026, with no sign of a return; in one camera the fall goes on from about 0.02 at the end of November to 0.16 on 20 December. ZTF's last measurement is of October 2025, so it says nothing of this fade. **Still faint on 22 December 2026** (ASAS-SN read again 23 December, the same usual): the last nights of the four g cameras, 20 to 22 December, are 0.13 to 0.16 mag below it (one camera 0.15 to 0.16, after 0.23 on 16 December), still with no sign of a return.

**What an observation adds:** when the light is lowest and when it returns, which ASAS-SN's 8 arcsecond pixels measure with the cluster's other stars mixed in. The same filter, exposure, pointing and comparison stars each week matter more than long runs.
A set in blue and one in red on one night now and then would help to tell gas from dust. There are no nights of usual brightness to be had now, so the fall is set against ASAS-SN's earlier years. A spectrum would settle the cause, and no telescope here takes one.

**A member of NGC 957** (Hunt and Reffert 2023, J/A+A/673/A114, read through VizieR's Harvard copy 22 December 2026): membership probability 1.0, inside the cluster's tidal radius; its motion (−0.33, −1.06 mas/yr) and parallax (0.415 mas) match the cluster's (−0.27, −1.11; 0.419 mas, about 2.2 kpc, 339 members). Cantat-Gaudin and others' 2020 list has no star within 2 arcseconds of it. So it is a hot star of a young cluster at about 2.2 kpc, which is where Be stars are common. **No neighbour makes the infrared rise** (Gaia DR4, read 22 December 2026): within WISE's 12 arcseconds the only other star is 458026724177354752, G 20.72, BP−RP 1.14, 8.6 arcseconds off. A rise of 0.2 mag at 3.4 micrometres from about 10.9 is a source of about 12.6 appearing; a star of G 20.7 and ordinary colour would have to brighten thousands of times in the infrared to give it. **Its kind, by Gaia's own fit** (DR3 `astrophysical_parameters`, the hot-star module; DR4's table refused the query, 22 December 2026): a B star, 18,100 ± 250 K, A_G 2.16 (E(BP−RP) 1.18), v sin i 81 ± 19 km/s; its H-alpha absorption 0.183 ± 0.015 nm against 0.221 for the model, a little filled in (about 2.5 errors), and not flagged as an emission-line star. A disc seen edge-on usually goes with a star spinning fast across our line of sight, often over 200 km/s, so 81 km/s is lower than the shell reading would lead one to expect; but Gaia's v sin i for hot stars, from its low-resolution spectra, is coarse, and it does not rule a disc out. A spectrum would settle it.

**Its hydrogen lines were deeper while it was faint in 2015 and 2016** (`tools/gaia_fade_gas.py`, `widths/fade_gas.json`; the test committed before any spectrum was read, 8f35d2e). Gaia's RVS spectrum at each of 50 passages holds the Paschen lines P13 to P16. Their mean depth was 0.007 to 0.025 at the 3 passages before the fade, 0.07 to 0.17 at the 11 in it (mean 0.119), and back to 0.04 after (39 bright passages in all); with the passages' labels moved at random, p under 0.0001. The test had expected gas to fill the lines in, and its verdict is "deeper". A disc of gas seen edge-on (a Be star's "shell" phase) does deepen the hydrogen lines while it dims the star, and the infrared brightened with the fade, so this is consistent with that. **It is the star's own:** the same measure on the 20 hot stars beside it (10,000 K or more, within 0.6 mag in the RVS band, with passages in and out of those dates), fixed before any of theirs was read (bb36abb), found none deeper (`widths/fade_gas_control.json`). So its fade of 2015 and 2016 came with deeper hydrogen lines and brighter infrared, as a gas disc seen edge-on would bring; that is consistent with a Be star's shell phase, not proof of one. Whether the fade now going on does the same needs a spectrum.

