# The plan: radio and stars

The register below is the project's work, kept current: each line of work with its status (proposed, active,
blocked, completed or superseded), the next action, what it waits for, what would count as done, and where its
record is. It is changed when work starts, stops or ends. The sections after it are the plans in full as they were
written, from 1 December 2026, with what each step found added in place and dated; they are records, so a step marked
done there stays as it was written. Current counts are in [status.md](status.md), not here.

## Register

Updated 21 December 2026.

| # | Question | Why it matters | Status | Next action | Waits for | Done when | Record |
|---|---|---|---|---|---|---|---|
| R1 | Can someone else reproduce the radio report? | a result only this project has checked is weaker | blocked | none here: the package, guide and a Linux pass exist | someone outside the project | an outside reproduction is reported | section 1, [reproducing-results.md](reproducing-results.md) |
| R2 | Is there anything in the candidates the checks leave that the checks do not use? | a new check must earn its price in lost signals | waiting (steps 1 to 3 done 7 Dec 2026; step 4 not now, by the recommendation in section 2) | none until a control or a new telescope shows unexplained candidates near the limit; then a version 7 on a control D | unexplained candidates near the limit | each rule measured, adopted or not by a rule fixed first | section 2, [leftover-diagnosis.md](leftover-diagnosis.md) |
| R3 | Does the lead over turboSETI hold at Parkes? | one telescope says nothing of another | completed 8 Dec 2026 | report 1.14 carries it | Ryan's go to post 1.14 | posted | section 3, [parkes-comparison.md](parkes-comparison.md) |
| R4 | Can Parkes' 13 beams tell a sky signal from interference? | the one-beam test is the multibeam equivalent of ON/OFF | active; the first rule failed its measurement, and the other beams added with a two-channel drift fail on the same blocks (13 scans of 21) | why beam 12 has most passes, and the slow two-channel drifters (0.0243 Hz/s), a kind of interference in four scans (22 Dec 2026: beam 12's six are all on one recording machine, blc27, two at the same frequency on days 9 apart; the drifters recur at 1321.366 MHz on three days: a rule by recurring frequency and machine to be made on some days and measured on unread ones; tried on the scans read: within 100 Hz takes half the passes left at a cost of 3%, but 6 scans keep a pass where the limit is 2, so it is not enough and no unread day is spent; 23 Dec 2026: the rule to become the research engine's second domain here, models proposing rules and the engine testing them against the current rule, the limit of 2 kept as the gate on held-out scans: plan written, [research/r4-domain-plan.md](research/r4-domain-plan.md), no code or unread scan before it is agreed) | nothing | a rule passes its measurement on unread scans, or is dropped | section 6, [multibeam.md](multibeam.md) |
| R5 | Do models' ideas, tested on the blocks, find what the search does not? | the project's aim | active | the re-test with corrected controls, one cell at a time, then the verdicts compared | the research engine's weekly allowance | the re-test's verdicts compared with the first | [research/](research/) |
| R6 | Ideas the engine cannot test on the blocks it reads | the engine's reach | proposed | none planned | R5 | a step chosen | section 4 |
| R7 | Parallel runs; many people's computers | speed and reach | proposed | none: nothing built | a need | built and measured | [parallel.md](parallel.md), [multiuser.md](multiuser.md) |
| S1 | Of the 529 short Gaia fades, which have no ordinary explanation? | the aim of the Gaia work: stars hard to explain | active; 150 of 529 not explained by the grades after the corrected rules of 23 Dec 2026 (149 before; [gaia-fades.md](gaia-fades.md), 'Grades worked out again') (`fades/confidence.json`, 23 Dec 2026; 114 of 485 before the south and the later fades were added) (23 Dec 2026: the 149 the grades now leave not explained asked of TESS's newest sectors, none explained by them; 2056352761339940608's short fades eclipses every 169 days, 22 Dec, a joint fit; two put down to a companion in Gaia's window, 22 Dec, by a test fixed beforehand) | the 33 of 0.08 mag or more (the count has grown with regrading) one by one: done 21 Dec for all, Gaia's dated velocities (none explains), AllWISE and NEOWISE (no excess as a group; 2068318948239115008 has a disk's colours), Gaia's H-alpha, a century of DASCH plates (none fades), and every VizieR table (22 Dec: 2068318948239115008 is a published Herbig star, VOS 321; 1861222084858776576's eclipses are listed, its fade not; 461846461935073024 is an emission-line star in a cluster; none in VSX); the images round each covered as far as Gaia allows (its passes with more than one peak, 21 Dec, and the colour-window test, 22 Dec; its search of the leftover images reached only 5 of the 52 deep fades now not explained, and ground images see less than Gaia); 2068318948239115008 needs no spectrum from here: its kind, a Herbig star, was published from spectra (Vioque and others 2022, and two LAMOST lists of H-alpha emission); 23 Dec 2026: LAMOST DR10's low-resolution cone search has none within 5″ (it answers there: one star within 6′), so those are from its other surveys | nothing | each graded, or a measurement named that would decide it | [gaia-fades.md](gaia-fades.md), [status.md](status.md) |
| S2 | Does TESS's pixel check name the right star? | "the star itself" rests on it | completed 21 Dec 2026 | none: with TESS's measured star images the star was always named when it dims, and a neighbour was wrongly named the star in 4 of 396 tries, all under a pixel away | - | done | section 6, item 5; `tools/gaia_tess_inject.py` |
| S3 | Light curves others have made of the stars that rest on ours | others' reductions take the neighbours' light out | completed 21 Dec 2026 | none: all four eclipsing stars borne out by QLP, CDIPS, TESS-SPOC, TGLC or eleanor (`gaia_tess_others.py`); one QLP sector of 2013159546557433344 to look at | nothing | each star checked against them | section 6, item 5 |
| S4 | Are four stars in SIMBAD? | "not listed" needs an answer from the server | completed 22 Dec 2026 | none: answered through VizieR's every table instead (SIMBAD's servers still down): a known variable in M52, a Be star, a 0.5-arcsecond double and a G dwarf with a close companion | nothing | each answered | section 6, item 5 |
| S5 | NGC 957 167 (458026719880692096), fading now | a star fading as we watch | active | a spectrum (Gaia DR3 22 Dec 2026: a B star, 18,100 K, v sin i 81 ± 19, H-alpha a little filled in; the spin lower than an edge-on shell would lead one to expect, though Gaia's estimate is coarse and does not rule a disc out) and the infrared visit by visit (no neighbour within 12" can make the rise, 22 Dec 2026; membership done 22 Dec 2026: Hunt and Reffert's list, probability 1.0; not in Cantat-Gaudin's within 2"); one short set a week at the telescope | clear nights; Ryan's night plan | the fade's end measured, or its cause named | section 6, item 5; [telescope-targets.md](telescope-targets.md) |
| S6 | A few stars worked through properly, rival explanations and the deciding measurement | depth on the best, not counts | active | next, as the three strongest (22 Dec 2026): 6109325588241559296, the southern F star (its swing's colour in Gaia's BP and RP and in SkyMapper's six bands (tested 23 Dec 2026: fainter in all, more in blue, but too few images to tell dust from spots), rotation or activity in TESS (tested 23 Dec 2026 from the images: none shown, the neighbours' strongest periods TESS's own; a 0.362-day signal of 0.0027 mag not taken as found), an unresolved companion (23 Dec 2026: Gaia DR4 has an orbit of its light centre, 1,555 days, significance 22, which note 1.0 missed; 1.1 drafted), extinction by matter round it, and the surveys' calibration over the years), NGC 957 167 (S5) and 1861222084858776576 (S10; worked through 23 Dec 2026: its fade is the giant's eclipse of the pair in a triply eclipsing triple, every 604.2 days, found first by Rappaport and others 2023, [gaia-fades.md](gaia-fades.md)), each with what is securely measured, the ordinary explanations left, the evidence for and against each, the archives not yet read, and the measurement that would decide; before them: 4474736351929729024 first (23 Dec 2026: no survey spectrum; TESS's one sector, 80, shows no fade or eclipse in 26 days of 2024, coverage only), then 2228172687493835392 (22 Dec 2026: a close pair of ordinary stars as its companion tested, by its swing and by eclipses round its edge-on orbit, and not ruled out: an inner orbit of 2 to 5 days tilted over 5° from edge on stays open; its deciding measurement is velocities from the ground and a sharp spectrum); 2060571037709464064's velocities were settled 21 Dec (faulty); 2056352761339940608 (22 Dec): its short dips are eclipses every 169.145 days (TESS, ZTF and Gaia); 23 Dec: Gaia DR4's light-centre orbit, 167.6 ± 0.8 days and edge-on, agrees), its slow fade of 2019 to 2022 still open, a spectrum to decide it; 458026719880692096 (22 Dec 2026: its hydrogen lines in Gaia's spectra were deeper through its 2015 to 2016 fade, 0.119 against 0.041, and none of 20 like stars on those dates was, so it is the star's own: with the infrared's rise, consistent with a gas disc seen edge-on; a spectrum of the fade now would test it) | nothing | each written up with its deciding measurement | section 6, item 5 |
| S7 | Stars already classified that do something more | a named kind is not an understood star | active | 23 Dec 2026: every unlisted pair of both skies put to TESS (`gaia_unlisted_tess.py`, fixed at 1c00536): Gaia's eclipse period borne out for 1,017 of 2,827 testable, not borne out for 1,802, 8 not settled; which of the 1,802 are near misses, read after (`gaia_unlisted_tess_near.py`, looked at after, not a fixed test): for 206 (97 north, 109 south) a period within 0.3% of P or 2P keeps every dip, though for 47 of them a control's near period does too, so 159 are candidate near-period matches, not confirmed near misses (Gaia's period slightly off, or another period that happens to fit the dips); the published catalogue is not reclassified on it; TESS's own period, searched blind for the 1,471 with 8 dips or more, failed as fixed (scrambles found periods too often); a second test fixed after that failure (19 scramblings each, c8162d5) takes TESS's own period for 604 of 985 (at most 49.3 false), 199 at a simple ratio to Gaia's, given in the unlisted-pairs release; the 1,694 unlisted pairs marked from the tables held (22 Dec 2026, [gaia-everyone.md](gaia-everyone.md)): 34 with two marks, nearly all an orbit that disagrees with a bent path; next, whether the light-centre orbits are false wobbles made by the eclipses (test fixed 22 Dec: among all the 19,969 pairs whose light-centre orbit is over three times the eclipses' period, if the orbit's size in milliarcseconds per parsec of distance rises with the eclipses' depth, Spearman p under 0.01, the wobbles are taken as made by the light, and none is called a third star from them; if not, the 214 unlisted are worked up, those that can be timed from the ground first; run 22 Dec: not false wobbles by the rule, but a sound outer orbit is common in DR4 (21% of the north), and 154 unlisted pairs have one: likely ordinary triples, each to be tested by whether its eclipses come early and late as the outer orbit says; tested 22 Dec by TESS's times: 15 borne out, 3 contradicted, 132 not testable; 1866912508511597056 (G 10.8) moves under half what its outer orbit demands, and that orbit is nearly edge-on: its eclipses in 2027 differ between the two readings by at most 2.5 minutes (5.8 if the swing's sign is the other), so a ground timing must be sharp to the minute; TESS's next sectors, and a search of its 858-day orbit for an eclipse of the third star, come first) (searched 22 Dec: none in TESS's 97 days, a ninth of the orbit; 23 Dec 2026: no such eclipse is expected at all, by DR4's orbits: it needs an inclination of 88.44° or more, 3.7 errors from DR4's 87.49, `gaia_third_reach.py`). Mark 1 tested by TESS (22 Dec): for orbits from velocities, 68 are Gaia's eclipse period wrong, 5 hold the eclipses' period; 1980070465679633920 and 3365334101665268736: their velocity periods not seen in TESS's light between eclipses, and both velocity orbits doubtful, so neither is shown to be two pairs; each has a strong signal between eclipses (0.812 and 0.332 days), and these are the 8th and 12th harmonics of their orbits (6.498/0.8122 = 8.0004, 3.9864/0.3322 = 12.0001; the search between eclipses left out only the first six), so they are the pairs' own light, not a neighbour's (23 Dec 2026: the 0.812-day one is the eclipses' edges left in, its power falling from 128 to 28 times the median when the cut round each eclipse widens from 0.08 to 0.12 of a turn; the 0.332-day one is not, it holds at 50 to 81 times as the cut widens to 0.20, and in sectors 45, 71 and 72 keeps one amplitude, 1.0 to 1.2 mmag, and one phase, 76 to 82°, against the eclipses: light locked to the orbit outside eclipse, consistent with a tidally excited oscillation, not shown; its place in TESS's pixels not known, since the pixel method fails its planted-signal check at this strength; put to them 23 Dec 2026, `gaia_signal_pixels.py`: not told apart for either, first run and corrected run; a planted signal of 0.5% of a star's light is found on the right star alone in 1 of 16 tries, so the method cannot place signals this small and neither is placed); the 56 not settled timed in TESS (22 Dec): 19 more Gaia's eclipse period wrong (87 of 175), 36 time at neither | nothing | the first pass done | section 6, item 5 |
| S8 | The 34 inconclusive short fades | dust or a fault | active | 22 Dec 2026: DR4 has no per-detector measurements, so Gaia's own variability flags were read (`gaia_fades_flags.py`): 17 have their detectors largely set aside on the fade's passes (likely faults), 17 kept like any pass; the 16 kept not among S1's 33 given infrared, plates and every VizieR table (22 Dec: none explained or singled out; 2000048179634769280's century brightening is the plate series); light beside them in Gaia's colour windows, a test fixed before (`gaia_fades_neighbours.py`): fails, p 0.33, none of the 17 has any; they stay inconclusive with no cause found and no measurement named that would decide | nothing | each told apart | [gaia-fades.md](gaia-fades.md) |
| S9 | Faint things beside a star; the southern sky | two more ways to find the odd | active | 23 Dec 2026: the south's two with rare infrared tested (`gaia_south_infrared.py`): both W3 point-like, Spitzer not deciding, faint Gaia neighbours within W3's beam, so neither excess shown to be the pair's; 22 Dec 2026: Gaia's environment search covers 2 of the 666 marked unlisted pairs and 43 of 2,000 in VSX, nearly all with a neighbour, so it says nothing of the groups ([gaia-everyone.md](gaia-everyone.md)); Gaia's counts of blended passes (22 Dec): none blended in the 666 marked unlisted pairs, all of which have counts (fewer than in VSX, p 0.002); the 1,028 unmarked asked 23 Dec 2026 (`blended all`, both skies): fewer blended among all the unlisted, north and south (p 0.006 each), the unmarked alike; the southern sky searched the same way (22 Dec: 23,453 good eclipsing pairs, 1,898 not in VSX; 174 odd lights not eclipsing and not in VSX), its odd lights' measurements read (44 of 71 with an event; 9 held over visits: ASAS-SN bears out 6, two deep dippers faint on many other nights; 6108480750996101248 is an eccentric eclipsing pair of about 7.4244 days by TESS's dips (the fixed fit at 3.7122 failed), unlisted; 4146153658536872320 an eclipsing pair of 4.3954 or 8.79 days by ASAS-SN and TESS, unlisted too); 6109325588241559296, an F star of 6,300 K, swung 0.23 mag over 2020 to 2026 in all six ASAS-SN g cameras while 8 like neighbours moved under 0.03 (fixed test: its own), not explained; no infrared excess, no neighbour near enough; NEOWISE's W1 drift against its neighbours not settled, mostly the instrument's; 4167210543143519744 folds at 6.1596 days, 6831512038272661632 at 9.0624 but no dip in TESS sector 92); the south's 1,898 unlisted pairs marked as the north's were (23 Dec 2026): the same picture share for share, 33 with two marks, nothing the north lacks; the north's false-wobble test passed there too (rho -0.071, p 0.0002), and of 160 likely triples TESS could time 21: 13 borne out, 6 contradicted (5609723138263632256 and 5342518173244698112 with fits that hold; the first's outer orbit edge-on, 1,586 days; 23 Dec 2026, `gaia_third_reach.py`: an eclipse by or of its third star is not ruled out, 1.5 to 2.3 errors from DR4's inclination, the next conjunctions about MJD 61348 ± 26 and 61524 ± 28; the four past ones in ASAS-SN, a fixed test, `gaia_third_ground.py`: not seen, in only 27 nights; every likely triple reckoned the same way (`gaia_third_reach.py screen`): 6 north and 10 south with DR4's inclination sharp to under 1° are within 2 errors of a possible eclipse, 999329630107395200 (north, 2.51-day pair) and 4734404577084153728 (south, next conjunction about MJD 61427 ± 5) among those possible at DR4's own inclination; possible, not expected; the 16 at their past conjunctions in ASAS-SN, a fixed test: 7 seen as fixed, but six of them only because no faint night fell outside their windows; tested again 23 Dec 2026 by events, given the faint events (`gaia_third_ground.py all`, 60d89c2; the rate outside of zero gave a chance of zero): none of the 16 seen, the 7 at p 0.007 to 1.0, 5828427167959562752 lowest (3 of 3 events in windows holding 19% of its nights, p 0.0069, over the 0.01/16 a star the test asks); looked at after, 5828427167959562752 (south, G 12.8) has three events of 0.2 to 0.44 mag, a day or two long, 1,017 days apart at one conjunction of its 1,018.5-day outer orbit and no faint night besides: consistent with an eclipse once an outer orbit, Gaia's 3.87-day eclipse period not borne out by TESS; Gaia's own two faint passes are in the 2019 event, its only faint ones, so that period rests on them; next about MJD 61828, 26 Feb 2028; whether other likely triples' single eclipses fall at conjunctions, a fixed test (`gaia_one_eclipse.py`): 104 of 314 one event, 59 of 80 at a conjunction against 52.54 expected, p 0.024322: not shown, the windows too wide for most), 2 neither, none of the first run's 21 in MSC, WDS, VSX or TESS's EB list (both skies' triples run again 23 Dec with DR4's periastron epoch J2017.5, not 2016.0: the north's 1866912508511597056 is now borne out, not contradicted); TESS's periods for the south's 171 velocity orbits (23 Dec): Gaia's eclipse period wrong for 87, as in the north, 6 near a simple ratio; the eclipses' period holds for 5 | S1 | a first pass | section 6, items 6 and 7 |
| S10 | The 65 short fades explained only provisionally (one survey 17, Gaia's orbit 25, possible 23) | a weak explanation is not an explanation; some may be unexplained | active | TESS has been asked of all of them (20 lifted, 21 Dec); left: the 56 below, and ZTF or ASAS-SN timing where a period is foretold (22 Dec 2026, `gaia_s10_timing.py`: the 70 fitted to every survey, the fade left out; most periods refined by under 0.1%, the long ones more; 1999901841509457536 and 2798390034813461760 show no eclipse at their period, so their "possible" is not borne out; TESS has no dip of 2798390034813461760 in 47 days, and 1999901841509457536's 18 dips of Gaia's depth keep no one phase: both not explained; 1999901841509457536's TESS dips, looked at further, fall in two sets, every 3.3858 and 3.5714 days, Gaia's fade on the second; both sets in the star's own pixels (fixed test, 22 Dec): consistent with two eclipsing pairs in one system, timed in TESS's light (fixed test, 22 Dec): 3.386141 and 3.571361 days, two periods; 22 Dec: Kostov and others had it first, TGV-192 (2024), as pairs of 10.1586 and 10.7140 days, three times these, so 6.77228 was wrong); a search for more like it failed its own check on this star, but found 15 stars whose TESS dips keep one period TESS's search left unsettled, two of them 5.40565 days, 28° apart: all 14 timed in TESS (22 Dec): Gaia's fade in an eclipse for 5, outside for 1861222084858776576 and 430494776923260160; by their pixels (fixed test) four are the star's own with the fade in an eclipse, 430494776923260160's are a neighbour's, and 1861222084858776576's are its own with its 0.12-mag fade 0.61 days from any eclipse: not explained; its 2016 fade, a day or more of 0.12 to 0.16 mag and deeper in blue, seen by ASAS-SN in two cameras as well as Gaia, is its only one in eleven years besides the eclipses (control fixed before, 22 Dec) | S11 for those without TESS | each firm, in conflict, or not explained | [gaia-fades.md](gaia-fades.md), [status.md](status.md) |
| S11 | 56 stars with TESS sectors but no light curve | TESS is the firm test, and these have none yet | completed 22 Dec 2026 | none: the light made from the images for all of them (the last 9 on 22 Dec, `gaia_tess_images.py`); five more of the 88 once-measured pairs timed, all agreeing with the ground | nothing | each has a light curve, or is known to have none | [gaia-fades.md](gaia-fades.md) ("Read again, 56 stars") |
| S12 | 974684558008130944: two kinds of eclipse at 31.97 days, two of each in TESS | too few eclipses to time it, so it stays "possible" | active | time its eclipses in ASAS-SN and ZTF at the TESS period, or ask TelescopeYoke for one (22 Dec 2026: TESS's own eclipses too few to time; ; ASAS-SN and ZTF timed 22 Dec: neither 31.9746 nor 31.9735, the fixed fit's shift at its edge; looked at after, the ground gives about 31.9722, so the 31 December eclipse may come about 15:15 UTC, inside the request's error; 27 Dec 2026: OpenOrbit's astrometric orbit, 31.977 ± 0.011 d at inclination 91.0°, puts conjunction 6 and 25 h after the foretold deep and shallow eclipses, inside its 1.3 d error: the period borne out by a separate measurement) | ground measurements at a foretold eclipse | timed, and graded again | [gaia-fades.md](gaia-fades.md) ("Two kinds of eclipse") |
| S13 | 1972169512563266560: eclipses that come a day early or late | a third star pulling on a 132-day pair would do it; or the period is wrong | active | foretell its next eclipses at 132.1652 days and see where ASAS-SN's measurements fall; (23 Dec 2026: Gaia DR4 fits its path as accelerating, JerkColour, significance 24, a lead for the third star); ask the telescope for one if it is in reach (22 Dec 2026: ASAS-SN's faint measurements all fall within a day of the steady period's dates, Gaia's alone 1.2 days late; the telescope asked for the 2027 eclipses, about 24 March first) | an eclipse to fall when it can be measured | the timing changes measured, or a steady period found | [gaia-fades.md](gaia-fades.md) ("1972169512563266560: open") |
| S14 | HD 215323 (2001993868526631680): do its two kinds of eclipse keep different periods? | the shapes say an orbit that is not round; periods that differ would mean it turns | proposed | more eclipses of both kinds timed (TESS's later sectors, the ground); 22 Dec 2026: TESS read again, no sectors since 84, its timing's 7-error difference comes from one deep eclipse dropping out and is not a test; the telescope asked for both kinds | new eclipses | the two periods told apart, or found the same | [gaia-fades.md](gaia-fades.md), section 6, item 5 |
| S15 | The 351 stars whose every fade Gaia measured once | where the search loses most real dips | active | of the 229 no other survey measured, 88 repeat at a dips period (4 by luck in the control), and TESS times 66 of them, every one at the same period (or a half, double or third); in the lists (22 Dec 2026), 28 in a checked list of eclipsing pairs and one an ATLAS pair, 53 only in unchecked or 'dubious' lists, 6 in none, of which 4 are timed in TESS with the eclipses on the star itself (1821669559232536832, 1758643972178692096, 3104794032506396672, 1891377741734339200; 22 Dec 2026); the 30 seen or faint in another survey, graded; 671116819282372608 timed again from the fade now said seen (21 Dec 2026): repeating, 4.413233 days, 53 eclipses besides Gaia's; the other 141 of the 229 (10 one survey, 26 possible, 105 no period on the ground) put to TESS by a test fixed before its light is read (23 Dec 2026, `gaia_fades_alone_tess.py`: step 13's rule, against the fades moved): 46 explained as eclipses of pairs (control 2), 4 joint fits, 83 not timed, 8 not explained (5 whose TESS eclipses may be a neighbour's; 2026846232944868480, 2027363583216175232 and 4280178967687009536 whose own eclipses miss or are too shallow for the fade; every VizieR table asked 23 Dec 2026: the first and third in the TESS Ten Thousand eclipsing-binary catalogue, the second in no variability table); graded again under the corrected rules (23 Dec 2026): 145 put to TESS, 47 explained (control 0), 9 not explained, 4501864430523418624 added | nothing | each group graded, the best looked at one by one | [gaia-fades.md](gaia-fades.md), [status.md](status.md) |
| S16 | The eclipse report worked out on other computers | its numbers come out the same from its Zenodo record on the PC that made it (1.0 and 1.1, 22 December 2026), but not on GitHub's machines with the same package versions: on Windows 210 differ (the giant's first eclipse 0.018 days later), on Linux 302 (0.17 days later, its error 0.54; the period 1,556.05 days against 1,556.14; the random-draw counts by one or two). Every random draw has a fixed seed, so the likely cause is rounding that differs between processors or libraries' arithmetic, which the fits then carry into a different answer | completed 22 Dec 2026: 1.2 posted with it, passed on GitHub's Windows and Linux (run 51133864835) and worked out again from its Zenodo record | ties, not rounding drift. (1) Each eclipse of the giant is timed on a grid by the smallest sum of absolute misfits, which is flat while no night crosses an eclipse's edge: the first one's is flat for 0.20 days (58048.22 to 58048.42), and this PC took one end, Linux the other. `gaia_eclipse.least` now takes the middle of a tie, and the eclipse times then come out the same on Linux (numpy 2.5.5, scipy 1.18.1, in WSL). (2) The shape fits start from many places and keep the least misfit; for 519576350012736640 no measurement falls in either eclipse's bottom, so the fit slides along a shelf of equal misfit (first eclipse: flat part 0 to 9% of it, depth 0.651 to 0.593; second: about 0.66 to 0.73) and stops where rounding leaves it: GitHub's Windows machine stopped at 0.648 against the published 0.606 ± 0.023. Stepping the flat part's share and refitting the rest finds one narrow notch just off the shelf (share 0.10, depth 0.587) lower by 0.00016, about a third of one in chi-square: the data hold the depth to about 0.59 to 0.65, not to ±0.023. The other three stars' fits are single (within 0.001). Against their errors, on GitHub's Linux machine the giant's numbers move by at most 0.35 of them (March 2027 eclipse 0.10 days, error 0.51). Done in the version 1.2 draft (`publish/drafts/four-eclipsing-pairs`, made with `make --from` 1.1's deposited files): each eclipse's shape profiled over its flat part's share on a fixed grid (`gaia_eclipse.profiled`), the first depth of 519576350012736640 given as 0.59 to 0.65 (0.58 to 0.65 after the review's changes), every other number within a fifth of its 1.1 error but that star's (within nine tenths); `check` exact on this PC, and `check --elsewhere` (spreads of refits to a quarter of themselves, dates and periods of over 1,000 days to 0.01 days, counts to 2 in 100, the rest to 1 in 1,000) passing on Linux with the same versions. Reviewed 22 Dec 2026, five points taken: each number's tolerance tied to its own error (1/20 of it), counts exact, the depth range set by the fit's own misfit (the shares whose robust cost is within cost/(n-k) of the least: the depths the data hardly tell apart, not a confidence interval), and every random draw settled the same way as the fit (ec8b48c). Windows against Linux then differed in 23 numbers, all the giant's: its shallow eclipse rests on 2018 alone, whose period the fit left free, so rounding moved it and took some draws to another shape; the period is now held where a fit holds one eclipse. On GitHub's machines 519576350012736640 (no measurement in either eclipse's bottom) then landed in another near-equal floor, its numbers 0.094 of their errors away at most: the floor's share is now kept on its grid, not freed, and that star's numbers are allowed a fifth of their errors, as are the giant's shallow eclipse's spreads; every such allowance is named in `eclipse_report.py` with what it was measured at, and tested. Run 51047319381 (22 Dec 2026): the draft passes on GitHub's Windows and Linux. 1.2 stays a draft; nothing posted | the 1.2 draft reviewed, then on the site and Zenodo on Ryan's go | the cause named, and the check passing on another computer or the spread stated | `tests/integration_eclipse_reproduce.py` (it lists each number that differs); the `quick start` workflow |
| S17 | Each star's behaviours graded one by one | an ordinary star can still do something odd: an eclipse explained must not retire an extra dip, a long fade or a colour change of the same star | started 27 Dec 2026 (`gaia_behaviours.py`): of 331 explained stars' 387 other fades, 150 in an eclipse (13.4 by chance), 220 outside, 109 of those supported by all bands, in 71 stars; 10 of the 26 with two or more at one phase, as an eccentric second eclipse; on the ground 3 of the 109 seen at the same moment (2056352761339940608, 463091555772722048, 2216506693025512704), 98 unmeasured; next, those 71 one by one (second eclipses, drifting periods, spots), the three seen looked at: one the other eclipse at half the graded period, one an eccentric second eclipse, the 507-day giant a slow twenty-day fade of its own; folded, 82 of the 109 repeat at their phase (second eclipses), 17 do not and 10 have too few, so 20 stars keep a fade to explain; looked at: 7 too few, 10 beside an eclipse or a repeating phase, 7 single events unmatched (deepest 245317403694129536, 0.208 mag, and 4299112489198308096, 0.157 mag); slow fades and colour changes: 1 of 529 (1957291299160501760, 0.053 mag in G), matched quiet ordinary stars 4 of 1,548, no excess; timing changes (27 Dec 2026, `gaia_behaviours.py timing`): of 139 eclipsers of periods up to 30 days timed season by season in ASAS-SN and ZTF, none curved beyond its shuffled seasons (smallest chance 0.007), the 165 longer timed eclipse by eclipse (`timing long`): 48 timed (errors about two hours), none changed, 117 too few eclipses measured; left: those 117, from TESS's eclipses or a telescope's | a record of each star's phenomena (eclipses of each kind, extra dips, slow fades, colour changes, timing changes), each with its own grade; first from the records held (`confidence.json`, `bands.json` with each fade's own colours, the timing records); 23 Dec 2026: 187005388627725952 and 1820912034431143552, not explained, were 'likely artefact' by their whole light curves, but each one's fade by itself is supported in every band | nothing | every explained star's other behaviour graded | [gaia-fades.md](gaia-fades.md) |
| S18 | Stars already in VSX that do something more | the search for the odd set known variables aside (`gaia_north.faded` asks for stars not in VSX); a known star may hold an unstudied behaviour | started 25 Dec 2026 (`gaia_known_more.py`): the guard's 98 lowered-score VSX stars, 29 left with fades after VSX's period, 22 of them types that change cycle to cycle; of the 7 strictly periodic, 2 had VSX periods a little off, 2 are known disc systems, and NSV 13073's leftovers are its own eclipses: none shown to do more; a random 1,000 of VSX's 54,187 northern eclipsing pairs, a fade counted only where other cycles were normal at its phase: after the period fit was corrected (its first form let the period wander, 26 flagged, 25 of them that), 3 flagged, all their own eclipses: none shown to do more; ZTF J052811.28+431447.5 read in ZTF (26 Dec 2026: two broad faint stretches an orbit at 80.86 days, not VSX's 82.15, of changing depth; Gaia's fades fit them, closed); a local model and planted fades (26 Dec 2026: does more 6, 3 consistent with narrow eclipses or a spotted star; planted 0.2 mag found in 499 of 998, 0.1 mag in 164); Gaia DR3 455854398443737728 read (first called irregular dimming; corrected the same day: ASAS-SN's and ATLAS's catalogues, through VizieR's Harvard copy, give an eclipsing pair of 3.335 days, and every fade in Gaia and ZTF falls in its two eclipses; VSX's 10.41 days is wrong; explained); the strictly periodic types, a draw of 1,000 (26 Dec 2026: does more 0, one 3; planted 0.2 mag found in 616 of 999); then the variables that change from cycle to cycle (spotted, semiregular, long-period): a model from Gaia's neighbours in time is not possible (26 Dec 2026, 40 of the drawn pairs: the median visit has no visit on another day within 5 days, one in ten has 3 or more), so their level comes from ZTF's or ASAS-SN's light (27 Dec 2026, `gaia_known_more.py irregular`, 90 stars: no fade 71, its own swing 4, unmeasured 15; none shown to do more; ZTF read again by the same rule: unmeasured 14, not seen 1, ZTF still unanswered for 23) ([gaia-fades.md](gaia-fades.md)) | the short-fade search run on Gaia's eclipsing pairs and variables that are in VSX, the fade left after the known period is taken out; blended images as a second, less sure group, not dropped | S17's record to put them in | the residual search done for the known | [gaia-everyone.md](gaia-everyone.md) |
| S19 | What would the search miss? | proving the finds are not chance says nothing of what is lost | proposed | planted behaviours in real Gaia light curves, at Gaia's own times and noise: Tabby-like dips, rare long-period eclipses, dust fades of each colour, slow dimming, eclipses that change or stop, two eclipse periods, an extra event on a real variable; run through the same selection, ranking, ground checks and grades, counting found and left unexplained; first a few hundred; Tzanidakis and others' ZTF dippers (81 candidates) as stars of known kind to recover; accounted for 23 Dec 2026; 26 Dec 2026: the 81 not explained of 0.1-0.2 mag ordered by `gaia_triage.py` and checked for fades on the same dates across the sky by `gaia_fade_times.py` (none on a flagged date); looked at one by one: 2 eclipsing pairs timed (3741328389295644288 at 34.700 d; 1345818076534104192 at 732.96 d or an odd fraction), 3 a listed kind, 31 seen on the ground too and still to tell apart by kind, 32 likely artefacts, 13 nothing more found; from the dipper review: the g-r slope and dip symmetry done (`s19_31_kinds.json`, `ztf_dips.json`); fainter dwarfs searched 27 Dec 2026 (`gaia_ztf_dips.py --dwarfs`: 3,000 northern dwarfs of G 14 to 17, 2 pass the cuts, an RS CVn star and an active H-alpha star of 1.503 d; their 81 candidates 35 back) ([outside-tools.md](outside-tools.md)) ([gaia-fades.md](gaia-fades.md)): 79 fainter than G 14, 1 dipped after DR4, 1 seen by Gaia 3.5 to 4.2 mag faint but scored 0 by the close-double guard reading summaries, and listed in VSX; next, the guard judged from the measurements for the 2,640 it zeroes in the north (gaia_guard.py: 2,512 not in VSX, read 24 Dec 2026; colours judged each on its own scatter; the dipper kept as a benchmark that must come back), then the losses it leaves (25 Dec 2026: no score, 68 stars, none with colours behind a faint visit; lowered scores, 12 not in VSX, 3 not explained, 1 an eclipse in TESS at 14.097 days, 1 repeating; 2010162896331826944 faint two years to 2016 in Gaia and ASAS-SN, a hot star, its Paschen lines in emission in Gaia's RVS spectra through the faint spell and after (no change shown), an emission-line star; in no list of emission-line stars VizieR's copies answered for (26 Dec 2026; the reply cut short), in ATLAS's variables; LAMOST holds two spectra); fades of 0.2 to 0.3 mag (25 Dec 2026: 893 scored 0 and 47 lowered not in VSX, 25 with their colours behind them, 3 eclipsing pairs in TESS with Gaia's fades in their eclipses, 2 of them timed by ASAS-SN and ZTF too, 21 not explained, 14 with all bands behind the fade); a check for fades shared with stars degrees away at the same transit (none of the shallow; 3 of the deep band's, already likely artefacts); fades of 0.1 to 0.2 mag (26 Dec 2026: 2,301 scored 0 and 1,026 lowered not in VSX; 5 eclipsing pairs in TESS with Gaia's fades in their eclipses, none in the variable lists; 105 not explained, 84 with all bands behind the fade, 3 of them shared with distant stars; next, the 81 others looked at in TESS one by one); fades of 0.05 to 0.1 mag (29 Dec 2026, `gaia_guard.py ... shallowest`: 5,884 scored 0 and 4,928 lowered not in VSX; no eclipse in TESS with Gaia's fade in it; 332 not explained, 251 with all bands behind the fade, almost all among the lowered (a blend's light makes such fades in all bands, so a weak test there), 7 of them shared with distant stars, 100 not shared; a list to sort, not leads); then classed and VSX stars, blended stars and the south; the 81 kept as a standing benchmark with a reason for each found and each lost, classed and VSX stars graded in a queue of their own, G 14 to 16 dwarfs with the 39 dippers inside DR4's years as the stars to recover; first, since none of the 81 is among the 529, each dipper accounted for step by step: its DR4 source found, inside the search's population or not (brightness, colour, Gaia's counts), whether Gaia measured it in a known dip, whether the ranking chose it, whether a quality cut dropped it, whether a grade explained it away | nothing | a table of what is found and what is lost, kind by kind | [gaia-fades.md](gaia-fades.md) |
| S20 | Gaia DR4's own map of behaviour | `gaiadr4.vari_unsupervised` (checked 23 Dec 2026: latent coordinates and a two-dimensional view, each source) places stars by how their light and spectra behave, with no class assumed | started 23 Dec 2026: 776,570 random sources as the crowd; ours sit in thin parts, the not explained no more than the eclipsing pairs, the ZTF dippers and Tabby's star least ([gaia-fades.md](gaia-fades.md)); sample_alone.csv's most alone were checked under S26; its 100 nearest Tabby's star (27 Dec 2026, `gaia_unsupervised.py near`): 31 in VSX (26 spotted), 52 classed solar-like by Gaia, 17 neither, all quiet (Gaia swing 0.009 to 0.028 mag; 'borne out' only by the surveys' noise); none dips: the planned steps are done | where the 529, the 149 and the stars of S6 sit in it; the stars far from every crowd of it, and those nearest Tabby's star's kind, put through the usual checks | nothing | a ranked list from the map, checked like the rest | [gaia-dr4-proposal.md](gaia-dr4-proposal.md) |
| S21 | Are the strongest Gaia orbits sound, star by star? | a test across many orbits cannot clear one; a light-centre orbit can be an alias of the scanning, or another star's light | started 23 Dec 2026 ([gaia-everyone.md](gaia-everyone.md)): gaiamock and OpenOrbit hold 6109325588241559296's orbit; 2228172687493835392's sits on a pile of 98 to 100 day orbits near the north ecliptic pole and is doubtful; 4254464831022874240 refuted here but OpenOrbit's BH 28, to settle; 27 named stars with an OpenOrbit orbit and none from DR4; the ecliptic-pole check (27 Dec 2026, `gaia_orbit_rv.py pole`): 47 per cent of the 89 to 100 day orbits at latitude 60 or more show an orbit in Gaia's velocities, against 65 low in the sky and 71 at other periods (verdict as fixed: mostly not orbits; plainly about a third not shown, most at 90 to 93 days); 2228172687493835392's velocities follow its orbit; OpenOrbit and GAMS for the named stars are read by `gaia_open_orbits.py` (open_orbits.json, 24 Dec 2026) beside named_nss.json, so nothing is left to read into gaia_named_nss.py | for 2228172687493835392, 6109325588241559296 (does its light follow the 1,555-day orbit's phase, not assumed to) and 1972169512563266560: Gaia's scan-angle and alias diagnostics, the period against the scanning's own, velocity agreement, a fit of the sky path and velocities together; tools of others before any of our own: gaiamock's DR4 fit (`gaiamock.dr4.fit_source`) and the astrometric spectral window of Ramirez Delgado and others (arXiv:2612.27324) for aliases; pyGaiafits where Gaia's own epoch velocities are good enough to fit with the sky path, its inputs checked first | nothing | each orbit called sound, doubtful or an alias, with why | [gaia-everyone.md](gaia-everyone.md) |
| S22 | A second set of eclipses beneath the first | Gaia gives one pair of a quadruple and never the second (Kostov's 19 among our pairs, 23 Dec 2026); a second period left in the light is a second pair, a third star, or something more | searched 25 Dec 2026, nothing shown; open again only with a search that fits out the first pair (`gaia_quadruples.py`, Kostov's table from VizieR's Harvard mirror): both pairs found in 64 of 91 testable known quadruples, 42 when judged against a control of 100 single pairs (a false second period in 1 in 20); corrected (the power was not a signal-to-noise ratio): 14 of 91 at the control's bar, the 3,592 searched, 4 leads kept, 3 fail in halves of their light and the 1 that stands is 8 times its first period: no second pair shown; the search is too weak to ask again until it fits out the first pair's eclipses ([gaia-fades.md](gaia-fades.md)) | a residual search worked out on the 19 known quadruples first: the strongest eclipse period found, its eclipses fitted and taken out, the rest searched for another period, harmonics of the first told apart (S7's 8th and 12th), each set of eclipses placed in TESS's pixels (once the pixel method passes planted signals); then, as it recovers Kostov's second periods, on the 3,592 unlisted pairs | nothing | the 19 recovered or the method's limits measured; then the 3,592 searched | [gaia-everyone.md](gaia-everyone.md) |
| S23 | What other teams' tools add | five groups of outside tools read from their code and run on our stars (23 Dec 2026) | done, its results feeding S17 to S22 | [outside-tools.md](outside-tools.md) | nothing | each tool taken up or set aside, with its reason | [outside-tools.md](outside-tools.md) |
| S24 | A second way to find stars, beside the search's own rules | the search's rules choose its stars, and every tool tried so far ranked only those (outside-tools.md); a pathway with other blind spots finds what the rules never choose | started 24 Dec 2026 (gaia_second_way.py, [gaia-fades.md](gaia-fades.md)): 4,793 random stars, a forest fitted on them alone, scores matched for brightness and measurements; the not explained rank below the eclipsing pairs there; with a second draw the crowd is 44,405 and 10 of its oddest 100 are of no known kind (only one of the first 29 again), by G alone the oddest were Gaia's faults (close pairs, then noise at G 13 to 14), steady in ZTF and ASAS-SN; with visits kept as the search keeps them and BP and RP made to bear them out, the oddest are known eclipsing pairs, and its four of no known kind are steady in the surveys or TESS: no new star; made-up events show it lists dips of 50 days or more, many dips and eclipses at 0.3 mag and deeper, and almost no dip of two days or less at any depth; a crowd of 103,116 (24 Dec 2026): the oddest 100 colour-backed all of a known kind (96 VSX, 4 Gaia class S), no new star; a colour test against the first visits too (steady 1 mag fade listed 88%, was 5%, long dips and eclipses less) finds one more of no known kind, a G-only artefact; held out (27 Dec 2026, `held`): fitted on half the crowd, the other half ranked the same (Spearman 0.999, 94 of 100 oddest shared); the planted part failed as fixed (its bar a half crowd's 100th star, lower), and at plant.json's bar every kind within 0.045 of in-sample; Astromer 2 on the held ZTF and ASAS-SN curves (27 Dec 2026, `gaia_astromer.py`): its forest at chance (AUC 0.49), supervised no better than plain measures, set aside; the share each pathway finds that the other does not (27 Dec 2026, `compare`): real stars 23 both, 608 the search's rule only, 77 the second way only (its oddest, already looked at, all a known kind); made-up events: the second way alone finds a steady 1 mag fade (869 of 1,000, which gaia_everyone's other measures also take) and 3-day eclipses at 1 mag (146), under 6 per cent of anything else; the search alone finds most 0.1 to 0.3 mag events; the register's ask met | light-curve's measures and coniferest's forests over tens of thousands of stars drawn without regard to the rules (a random sample of the north, measured as the 892 were), their most isolated put through the usual checks into the same register; held-out tests matched in brightness, depth, visits and precision, and planted unusual behaviour, before any ranking is believed; Astromer 2 tried on ZTF, ASAS-SN and TESS curves | nothing | a second list, with the share each pathway finds that the other does not | [outside-tools.md](outside-tools.md) |
| S25 | Orbits across the whole population, not only the named stars | OpenOrbit and GAMS fitted every DR4 orbit afresh (S21): where they and DR4 disagree, or an orbit sits beside odd light, is a question to ask | started 26 Dec 2026: OpenOrbit read whole; the fade lists against it (`gaia_orbit_light.py`): 301 sound orbits, 23 not explained; 1345818076534104192's eclipses at its 146.15 d astrometric orbit's conjunction (period 146.592 d); three edge-on orbits with fades near conjunction, to fold; DR4 against OpenOrbit for every northern DR4 orbit (north of -5 degrees, any magnitude; first written as G < 14): 1,457,405 agree, 565 differ, 367 eclipsing pairs with a wobble of another period (triple candidates): 341 in VSX, 26 not; their ZTF eclipse times: 1821462614865686144's move with its 1,597 d wobble (2 of 2,000 shuffles), the others too few or too noisy; of the 341 in VSX, 18 move with their wobble (2.5 expected by chance), in no catalogue of triples VizieR holds, SIMBAD not answering; ASAS-SN's timings too coarse to confirm any (two agree season by season), so TESS's eclipse times are the next check; DR4 orbits at spotted stars' rotation (about 590) are spots; the 565 that differ against velocities (`gaia_orbit_rv.py`): APOGEE reaches 4; Gaia's own epoch velocities follow OpenOrbit for 209 of the independent ones and DR4 for 7 (calibration 86 per cent), most where OpenOrbit's period is under DR4's 10-day floor; DR4 orbits OpenOrbit lacks show an orbit in the velocities about as often as agreeing ones (38 against 42 per cent), those it flags less (31, p 0.010); OpenOrbit's 30,751 sound orbits of G < 14 northern stars that DR4 gives no solution show an orbit in the velocities as often as agreeing ones or more (48 per cent, its period winning 90); GAMS's weighing (27 Dec 2026, `gaia_gams.py`): 2.1 per cent of northern DR4 orbits have a companion too faint for its mass, 0.7 per cent of the 565 disputed, so a dispute does not make them; of 133 graded stars with a row, 1 (4268449759931040128, not explained, an inner pair's mass, not a dark body's) against 2.8 by chance; 28 Dec 2026: BH 28 (4254464831022874240) read in OpenOrbit's paper: its joint fit uses the same Gaia velocities (K1 7.4 ± 0.9 km/s) and reads them as a nearly face-on orbit (4.7°, 0.4% of random orientations), so the two do not disagree on the velocities, only on the inclination; no ground velocity found ([gaia-everyone.md](gaia-everyone.md)); 6109325588241559296's ASAS-SN light against its 1,555.5 d orbit (`gaia_f_star_orbit.py`, fixed first): no repeat shown between the turns from MJD 58,459 and 60,015 (rho 0.09, p 0.55), the rule's floor p 0.09 with 11 bins a fault not affecting it | OpenOrbit and GAMS against DR4's solutions for every northern star of the search's population (LSDB for the sky-wide reads); the disagreements, the OpenOrbit-only orbits and those with a fading or swinging light curve, each ranked; the 27 named stars with an OpenOrbit orbit only first; 4254464831022874240 and 6109325588241559296 done 28 Dec 2026 (see status) | nothing | a ranked list of orbital disagreements | [gaia-everyone.md](gaia-everyone.md) |
| S26 | Gaia's map of behaviour used other ways | being alone in the map does not pick out Tabby's kind (S20); other uses of it may | started 25 Dec 2026: the top 200 alone kept 164 (bright) and 141 (faint) on unscaled coordinates; read again with its errors, the top 200 stay in the most alone 1% in every draw, their order within it not steady; 159 (33 bright, 126 faint) steady in the top 0.1%: 1 in VSX, 80 classed by Gaia, 78 neither, gathered in a few patches of sky; their light: 2 periodic in Gaia and ASAS-SN alike (17.43 and 5.28 days), the rest not shown to be more than noise or scanning; class mismatches: most are rare classes the map does not keep apart, 594 from classes it does (eclipsing, AGN, solar-like, RR Lyrae, long-period) live among another kind; VSX has 110, only 21 from outside Gaia (Gaia right 9, the map 8, neither 4: known kinds misplaced by one of the two); rare groups: 9, one Gaia's Miras, one of 78 red long-period stars almost none in VSX, predicted carbon-rich and not (none is): they are the class's quietest, 0.011 mag at 70 days, and no more scan-angle-flagged than the class (predicted, failed); the 78 unclassed steady stars lean to the scanning (54 flagged, 43 expected); 5606956011099392128 (17.43 d) the one clean periodic star left (26 Dec 2026: a known emission-line star, Wray 15-18, B9e; its period in no list of variables). The planned uses of the map are done ([gaia-fades.md](gaia-fades.md)); PineForest's held-out order beside it (27 Dec 2026, `gaia_triage.py beside`): the map ranks the not explained below the explained (matched AUC 0.446), PineForest above (0.692), the two barely agreeing (Spearman 0.14) | stars whose Gaia class differs from their nearest neighbours' in the map; rare groups within ordinary kinds; the sample's ranking checked for steadiness under the coordinates' published errors and on unscaled coordinates; stars whose light follows the scan angle flagged; PineForest's order (`gaia_triage.py`) set beside the map's | nothing | lists of class mismatches and rare groups, checked | [gaia-fades.md](gaia-fades.md) |
| S27 | Known before it is called new, beyond CDS | SIMBAD, VizieR's VSX and Gaia all sit at CDS and fail together; AstroMCP (read 24 Dec 2026, [outside-tools.md](outside-tools.md)) showed the checks that do not | started 24 Dec 2026 (gaia_elsewhere.py, [gaia-fades.md](gaia-fades.md): no TOI, no body that matters; 16 stars with an ALeRCE periodic or eclipse class, folded: none bears it out, no grade moves; NED: only each star's own WISE and 2MASS light, no galaxy, radio or X-ray source; TNS needs an account's key, ATLAS forced photometry as CacaSN uses it still to add) | TNS (known transients), ExoFOP's TESS TOIs and CTOIs, ALeRCE's ZTF alert classes, and SkyBoT at each one-visit fade's own Gaia time near the ecliptic, asked from their own servers for every star before it is called not explained | nothing | a known-elsewhere field per star in confidence.json | [outside-tools.md](outside-tools.md) |
| T1 | The January giant's eclipse (469659419765261312), 9 to 24 January 2027 | the first close cover of a giant's eclipse | active | five nights of usual brightness before 9 January: none counts yet (20 December's run was 13.3 of the 18 good minutes needed); TelescopeYoke asked to plan a visit's length by the good minutes it yields, and to write its own verdict into each result | clear nights; Ryan's night plan | the eclipse covered with its usual brightness known | [telescope-targets.md](telescope-targets.md), [status.md](status.md) |
| T2 | The March giant's eclipse (1983808186729549696), 4 to 20 March 2027 | the whole shape of a 16-day eclipse | active | six nights of usual brightness first: none counts yet (5.9 of 18) | the same | the same | the same |
| T3 | The other stars asked of the telescope | timings and a period to settle | active | as each request says | the same | each request measured or withdrawn | the same |
| P2 | Four eclipsing pairs, 1.2 posted | the depth's range, fits settled by fixed steps, the package checked whole | completed 22 Dec 2026 | none: on the site and Zenodo on Ryan's go, doi:10.5281/zenodo.25539040 resolves | - | the DOI resolves | [publishing.md](publishing.md) |
| P1 | Four eclipsing pairs, 1.1 on Zenodo | the site cites its DOI, which did not resolve until it was published | completed 21 Dec 2026 | none: published, doi:10.5281/zenodo.25485507 resolves | - | the DOI resolves | [publishing.md](publishing.md) |
| P3 | Four eclipsing pairs, a version after 1.2 | 1.1 says the stars were never observed; the telescope has measured one | proposed | prepared when there is more to correct, or with the eclipse | a reason for a new version | reviewed and posted | [publishing.md](publishing.md) |

## 1. Reproduction by somebody else

What exists already ([reproducing-results.md](reproducing-results.md)), timed
on this PC on 1 December 2026 with report 1.13's package:

| Level | Command | Time here | Needs |
|---|---|---|---|
| Integrity | `python tools/evidence.py check ZIP` | 5 seconds | Python and the four packages of `requirements.txt` |
| Every table and the report, from the package alone | `python tools/evidence.py reproduce ZIP` | 6 min 46 s: 1,219 outputs the same, 0 different, missing or new | the same, and the repository |
| The searches again | the commands of level 3 | hours to days | turboSETI's environment; BLISS's for step 11 |

So the first two levels are already one command each, with a pass or a fail.
What is missing:

1. **A run on another machine.** Both timings are from the Windows PC that
   made the records, and no reproduction of the package is recorded on any
   other. The offline tests run on Linux, Windows and macOS once a day; a
   reproduction does not (F16-03 of [audits.md](audits.md), planned, not
   built). To build: a workflow, started by hand, that downloads the deposited
   package from Zenodo on GitHub's Linux machine, checks its SHA-256 against
   `docs/zenodo/`, and runs the two commands. A pass shows that the tables do
   not rest on this PC. It is not an independent reproduction, since the code
   and the records are the same.
   *Built and run 7 December 2026 (`.github/workflows/reproduce.yml`): report
   1.13's package passed on Linux, 1,219 outputs the same, 0 different,
   missing or new ([reproducing-results.md](reproducing-results.md)).*
2. **A container, for level 3.** For the first two levels a container replaces
   four packages and adds Docker as a requirement. The hard setup is
   turboSETI's: numpy 1, old pinned packages, and a freeze that does not
   resolve. So the image would hold the core and turboSETI environments, with
   one command that measures published blocks again and compares them field by
   field with their records. `tools/fresh_replay.py` and
   `tools/regress_step10.py` already do this for two blocks outside a
   container. BLISS stays out: it needs a particular GPU toolkit.
   *Built 7 December 2026 (`docker/Dockerfile`, `docker/entry.sh`;
   [reproducing-results.md](reproducing-results.md), "In a container"). Run
   in WSL's Docker: the image builds, both environments install, turboSETI
   2.3.2 imports in its own and meets `seti.py`'s pins, and report 1.13's
   package, downloaded from Zenodo inside the container, matched its SHA-256
   and passed `evidence.py check`. The `blocks` regression then ran in it
   (commit 8b2139c): two of step 10's blocks read again from the archive and
   measured, both the same as their records, field by field. Its first run
   failed on block 72, and so would have anywhere: the regression judged with
   the checks in force, version 6, and step 10's records were made by
   version 5. It now judges with version 5.*
3. **The guide in the order a stranger needs it:** the two commands first, how
   long they take, how much to download (262 MB), and what a pass prints.
   *Done 7 December 2026: [reproducing-results.md](reproducing-results.md)
   opens with them.*

Linux and Windows may differ in a sum's last figure. If they do, that is
reported, and `reproduce` is not loosened to hide it.

## 2. Interference

### What the checks do already

| Method | Where | What it lacks |
|---|---|---|
| Persistent interference across observations | check 6: the project's own store, 100 Hz and the drift's travel, with a measured chance rate | only looks this project has searched |
| Harmonics, intermodulation, clock spacings | check 8, after blc1's analysis, with chance rates | its tolerance is 1 kHz, so it can't see a comb spaced at 100 Hz |
| The same drift over frequency elsewhere | check 7, with the occupancy measured from the session's other blocks | counts look-alikes; does not ask whether they are evenly spaced |
| The OFF looks below the threshold | check 2 and the cadence test (S/N 6 along the track) | one fixed limit |
| Known bands | check 3, context only since version 6 | - |
| Crowding | check 9 | - |
| Satellite positions | none | needs each satellite's orbit for the night |
| A catalogue of recurring patterns | none | the hit store holds the hits it would be made from |
| Evenly spaced lines (combs) | none | - |

### What there is for a new check to catch

This comes first, because it decides how much a new check could show.

- **HIP 194's block 42** (from 1,921.0 MHz): 86 candidates of zero drift, most
  spaced at multiples of about 100 Hz. The checks already call all 86 likely
  interference. A comb check would name the cause better but change no verdict.
- **Control B at S/N 30:** none of 158 is left unexplained, by version 5 or 6.
  At S/N 10, version 6 leaves 9 of 1,187 and version 5 none.
- **Control C at S/N 30:** version 6 leaves 1, in 1,267 blocks.
- **The 2016 session's draw 2:** three, at 1,212.252815, 1,624.997781 and
  1,595.883351 MHz, drifting at -0.2312, -0.0210 and -0.2417 Hz/s. The first
  two are above S/N 100 and are why this search has no matched cut there.

At S/N 30 that is four candidates. A check tuned until it catches them proves
nothing, and one that catches none has no case. So the diagnosis comes first,
and a check only if the diagnosis finds something:

1. **Diagnosis of the four, and of control B's nine,** by a committed script, on
   looks already searched. For each: every hit of the six looks within 50 kHz
   at its drift within tolerance, their spacings, what the OFF looks show along
   the track, and the same place in every other session of the store. What it
   answers: is there anything there that the ten checks do not use?
   *Done 7 December 2026: [leftover-diagnosis.md](leftover-diagnosis.md). Twelve of the thirteen were found
   by the search in one ON look only, kept by the track measured in the others, mostly just over S/N 5; most
   sit beside brighter emission at other drifts. Neither is used by the checks. Their price on planted
   signals is next (step 3), before any change. The first is measured: needing the search's hit in two ON
   looks would remove twelve of the thirteen and cost 2 to 6.5% of the planted signals the checks keep. A
   neighbour at another drift of S/N 100+ within 50 kHz: 8 of the 13 (all among those twelve) against 1.7 to
   3.9%. Either is a version 7 to judge on a control D, not on these.*
2. **The comb as a measurement, not a check.** For each candidate, the largest
   evenly spaced set it belongs to in a look, against the same count with the
   block's other hits moved at random (the chance rate). HIP 194's block 42 is
   the known case it must find.
   *Built 7 December 2026 (`tools/comb_measure.py`, [leftover-diagnosis.md](leftover-diagnosis.md)): it
   finds HIP 194's block 42 untuned (median 11.5 lines, chance share 0.0), and of the thirteen only control
   B's block 137 (13 lines at 500 Hz), which the two-ON-look lead removes already.*
3. **Its price.** A real signal in a crowded block will sometimes fall on a
   comb by chance. The share of control B's and C's planted candidates it would
   cost is reported before any threshold is chosen.
4. **Only then a version 7:** one change, adopted or not by a rule fixed
   beforehand, on cadences not read before (a control D by control B's
   selection rule).
   *Recommendation, 7 December 2026: not now. Version 6, in force since control
   C, left 1 real candidate unexplained in 1,267 blocks at S/N 30 (0.0008 a
   block against a limit of 0.02), and control B none. The best lead (the
   search's hit in two ON looks) would cost 2 to 6.5% of the real-looking
   signals the checks keep. Four new cadences could not show a gain that
   small, so a control D for it would spend days of sweeps on a result decided
   in advance. Kept for when a control or a new telescope shows unexplained
   candidates near the limit; until then the two leads are reported beside
   each leftover, as context.*

Not in it:

- **A list of frequencies to reject.** Control C measured what that costs:
  version 5, with the band as a sign of interference, kept 23% of planted
  candidates in capped blocks. Version 6, where it is only context, kept 66%.
- **Satellite positions,** until there is a source of past orbits that can be
  cited and kept with the evidence.
- **A machine-learned classifier,** for the reason in
  [comparable.md](comparable.md), section 3.

## 3. Another telescope

### What the archive lists

**Step 12 passed over the Parkes files because of their names, and its account
said otherwise.** Its rule named the product by file name (`.0000.h5` or
`.0000.fil`). Breakthrough Listen's Parkes files of November 2016 to January
2018 are named `Parkes_MJD_SECONDS_STAR_S_fine.h5` for the source and
`..._R_fine.h5` for its reference. So two folders were passed over as having
"no finest-frequency product" while the files were in replies the selection
had asked for and saved.

This was found from those replies and three files' headers, with no spectra
read (`tools/parkes_listing.py`, `data/analysis/parkes_listing.json`). The
rule was applied as written, so the choice, the frozen config and step 12's
verdict stand. Report 1.13's "No Parkes session qualified" is true of the rule
and misleading without this. The next version of the report is to say so.
*7 December 2026: `tools/report.py` says so; it appears in the next version
when that is made. Report 1.13 as deposited is unchanged.*

| In step 12's saved replies | |
|---|---|
| Parkes files of the fine product | 7,928, of 196 stars |
| Whole runs S, R, S, R, S, R (one star, within 0.06 days, one frequency and size, sharing no file) | 1,129, of 184 stars |
| Listed centre frequencies of the runs | 3,009 to 3,197 MHz |
| Headers of three files, one a server | 16 spectra of 18.253611 s; channels of 2.7939677 Hz; HDF5 in pieces of 2^20 channels |

The reader's index opened all three. Their channels and spectra are those of
Green Bank's 2017 and 2019 files. What differs:

- `foff` is positive: the band runs upward. Whether the search, the cadence
  test and the planting treat that the same has to be shown.
  *Shown 7 December 2026 (`tests/test_ascending_band.py`): every sign was
  right, but the search measured its noise on lines that rise in frequency
  where `foff` > 0, so S/N differed by a few per cent. Fixed in 278a6b4
  (unchanged for Green Bank); a band and its mirror now give the same hits,
  events, labels and recovery. The DC spike was checked on the development
  cadence's first look (`tools/parkes_dc.py`, four coarse channels from the
  middle, 200 MB read): it is at channel `per // 2` of each coarse channel in
  file order, 900 to 1,600 times its neighbours, exactly where
  `seti.blank_dc` blanks it, and nothing at the mirror channel.*
- **`telescope_id` can't be relied on.** Two headers say 6, which the code
  takes as Green Bank, and one says 4. The telescope must come from the
  listing.
- The OFF look is a reference 0.5 degrees away in declination, always the same
  one (Price et al. 2020), not another star.
- Files differ in size: two have 297 blocks and one 128.

BLC1's observations (29 April 2019, ultra-wideband receiver) are listed as
filterbank files by recording node, which the reader does not open. The
3I/ATLAS sessions at Parkes (2025) are in many nodes' files whose format was
not confirmed. Both are further off than the cadences above. Both are known
cases, for compatibility or diagnosis and never as blind validation.

### What in the code is Green Bank's

| Where | What | Effect at Parkes |
|---|---|---|
| `vetting.py`: `GBT_LAT`, `GBT_LON`, `expected_drift` | the observatory's place | check 5's expected drift is wrong |
| `instrument.py`: elevation | the same place | elevations are wrong |
| `vetting.py`: `BANDS`, `KNOWN_RFI` | Green Bank's L and S band, to 2,500 MHz | check 3 has nothing to say at 2.6 to 3.4 GHz |
| `check.py`: check 6's recurrence | every file in the store, whatever its telescope | a Green Bank look could count as a recurrence of Parkes' interference |
| `seti.py`: `coarse_width`, `GBT_COARSE_MHZ` | taken by `telescope_id` 6 | right for these files only because 2^20 is the width either way |
| `seti.py`: `FINE`, `_LOOK`, `folder`, `find` | `.gpuspec.0000.h5` names; the session from the folder after `pipeline/` | finds none of them |
| `instrument.py`: the channel response and SEFD | measured at Green Bank | no flux density can be given |
| `tools/bliss_curves.py` | Green Bank's channel response | BLISS would need Parkes' own |

*7 December 2026 (ac92a65): the rows above are dealt with for Parkes files,
known by their names, with Green Bank's path unchanged. Check 5 and the
elevation take Parkes' place; check 6 counts only the cadence's own telescope;
a Parkes coarse channel is its chunk width. Files are found by passing a
cadence's six URLs to `seti.sweep`, under the session key
`seti.parkes_session`. Check 3 has no bands above 2.5 GHz, and no Parkes SEFD
or channel response is known, so no flux in Jy is given and the session
report is refused for Parkes. `tools/bliss_curves.py` is untouched.*

### A selection and evaluation, proposed

Not frozen. No Parkes spectra have been read.

1. **One cadence for development, set aside for good:** the earliest whole run
   in the listing by MJD. The points above are settled on it and on synthetic
   data, and step 12's compatibility gate (at least 0.9 of Green Bank's share
   of planted signals) is passed on its layout.
   *Fixed 7 December 2026 from the saved listing, no spectra read
   (`tools/parkes_listing.py develop`, `data/analysis/parkes_development.json`):
   HIP 27072, MJD 57708.781 to 57708.801 (15 November 2016), centred at
   3,137 MHz, six looks of 6.43 GB on blpd8. It is development data from now
   on, and never a validation cadence.*
   *Searched whole the same day (868cc11, `tools/parkes_sweep.py`, its own
   store in `data/parkes_dev`): 128 blocks, 38.6 GB read, about 108 s a block
   beside another job. 18,742 interference events, 17,016 of them at S/N 30
   or more, almost all in blocks 64 to 69 (3,137 to 3,155 MHz). No candidate
   at S/N 30. The 12 below it (S/N 10 to 16, all at zero drift, all in
   block 69) are all called interference by version 6: ten likely (zero
   drift, look-alikes, crowding), two shown by recurrence in the cadence's
   reference looks.*
   *Step 12's compatibility gate passed on its layout (2f7c148,
   `tools/parkes_gate.py`, `data/analysis/parkes_gate.json`): the layout is
   Green Bank's but for the channel width's sign, so the upward band was
   measured afresh. 383 of 1,100 planted signals recovered in all three ON
   looks at S/N 30 (0.348), against 0.314 needed (Green Bank 0.349).*
   *turboSETI tried on two of its blocks by the Green Bank comparison's
   block runner (`tools/parkes_turbo_trial.py`, before any checks): it takes
   the upward band, with drifts and frequencies right (shown on synthetic
   files first). Of 110 planted signals at S/N 30 in all three ON looks,
   block 10 (quiet): this search 37, turboSETI 4; block 66 (at the hit cap):
   26 and 6. Green Bank's blocks by the same runner gave 23 to 40 and 2 to 5.
   The 19 wrong choices left at S/N 30: 0 and 0 in block 10, 0 for this
   search and 6 for turboSETI in block 66. Block 66 took about two hours
   beside other jobs, most of it before turboSETI started.*
   *The comparison's runner (`tools/parkes_comparison.py`, protocol 2) then
   ran whole on the same two blocks (`tools/parkes_comparison_trial.py`,
   records in `data/parkes_dev/analysis/parkes_comparison/`), with no
   fault. Planted signals found in all three ON looks, and kept by the
   checks, at S/N 10: block 10, this search 73 (69), turboSETI 15 (15);
   block 66, 21 (17) and 10 (9). No wrong-choice candidate left by either at
   any cut. Judged without its member hits that have no twin in this
   search's, turboSETI keeps 11 and 7: in block 10, 10 of its 34 planted
   candidates have no twin at all. Time a block, this search then
   turboSETI: block 10, search 124 s and 289 s, candidates and checks 409 s
   and 9 s; block 66, 3,924 s and 985 s, 937 s and 26 s.*
2. **Two cadences for validation,** drawn by a fixed seed from the other runs,
   in the listing's sorted order: different stars, more than 30 days apart,
   121 blocks or more, neither of Proxima Centauri nor of the development
   star. The order, the seed and the list's hash are committed first. If a
   file can't be read, the next of the draw is taken and that is written down.
   *Committed 7 December 2026 before the draw (`tools/parkes_selection.py
   list`): 1,109 runs (the listing's 1,129 less the development star's 20;
   no Proxima Centauri run is listed), sorted by the first look's MJD then
   URL, SHA-256 `54560fcd6bdabcb5...b083f8b6b46` (in the tool as
   `LIST_SHA256`), seed 20261207, numpy's `default_rng` permutation. Blocks
   are counted from the first look's HDF5 index only.*
   *Drawn the same day (`tools/parkes_selection.py draw`,
   `data/analysis/parkes_selection/draw.json`), the first two of the
   permutation taken, none passed over: **HIP 23452**, MJD 57859.227
   (20 April 2017), and **HIP 1599**, MJD 57936.837 (6 July 2017), 78 days
   apart. Both are centred at 3,094 MHz, with 239 blocks from 2,744 MHz
   upward, and have the development cadence's layout (channel width, spectrum
   time, 16 spectra, 2^20 channels a block), so its compatibility gate
   holds for them. Only their first looks' HDF5 indexes have been read.*
3. **At least 64 blocks of each,** half crowded and half clean where there are
   that many. Sixteen were too few: with no candidate left in 16 blocks, the
   exact 95% Poisson interval still reaches 0.23 a block. It reaches 0.1 with
   none left in 37 blocks, or one left in 56. Candidates bunch, so even that is
   optimistic, and the block bootstrap is given beside it.
4. **Both pipelines through the same checks,** by
   [end-to-end.md](end-to-end.md)'s protocol, with the five points of its "For
   a later comparison" built in first, and the checks' version in force when
   the protocol is committed.
   *The protocol for Parkes is [parkes-comparison.md](parkes-comparison.md),
   committed 7 December 2026 before the validation cadences are read.*
   *Its step 1 is done (both cadences searched whole: no candidate left
   unexplained in 478 blocks), its 128 blocks are drawn, and both pipelines
   are running on them in four lanes from 7 December 2026, 17:53 UT.*
   *Done 8 December 2026, 03:18 UT, with no fault (result in
   [parkes-comparison.md](parkes-comparison.md#the-result-8-december-2026)):
   in both cadences this search's lead survives the same checks. Paired
   difference in share kept, each pipeline at its matched cut: HIP 23452
   +0.305 (0.290 to 0.319), cuts 12 and 5; HIP 1599 +0.392 (0.356 to 0.423),
   cuts 6 and 5. Left a block at this search's cut: 0.0625 and 0.031;
   turboSETI's 0 and 0. Most of the lead is above 0.5 Hz/s.*
   *Written into report 1.14 the same day (9a97e55), built from the records,
   which the evidence package now carries; a draft, not posted. It goes on
   ryanclinton.uk first and to Zenodo after, each on Ryan's go.*
   *The five points are built (201ae44, protocol 2). The comparison's
   sessions and draws are still Green Bank's two; Parkes' are added with the
   selection.*
5. **Reported whatever comes out:** planted signals recovered and kept, by
   drift and strength; false candidates before and after the checks, with
   intervals; each matched cut, or that there is none; computing time a block
   for each pipeline on one machine; and every fault, deviation and failed run.
6. **What it could say:** whether the method carries to a second telescope's
   sky and band, in two cadences, with this project's own planting.

Cost: the fine files of a cadence total up to about 90 GB in the archive, read
a block at a time. Computing time is not estimated, as the existing
comparison's records keep no time a block. The development cadence is where it
would be measured.

## 4. What the research engine cannot reach yet

Added 13 December 2026. Six ideas the engine's proposers might pursue cannot be
tested with the blocks it reads: a message across several stars, or across more
than one coarse channel; timing finer than 18.25 s; a noise-like waveform found
by a matched filter, or content in phase; information in polarisation. Each,
with what it would need (blocks of several targets or channels, the 1.07 s or
349 µs products, voltages, full Stokes), is in
[research/viewpoints-library.md](research/viewpoints-library.md). They are
candidates for a later step, none planned yet; the step in hand is to let the
engine run with its widened brief and see whether the new viewpoints give
hypotheses that differ, and test differently, from the old.

## 5. What holds for all of it

- Report versions, records, configs and verdicts already made stay as they
  are. A change is a new version beside the old, with its reason.
- Development data and validation data are named before either is read. Steps
  4, 10 and 12, controls B and C, and both draws of the end-to-end comparison
  have been looked at, so they are development data from here on.
- Recovery and false candidates are always given together, before and after
  the checks.
- A failed criterion is the result, and is published as measured.

## 6. Gaia DR4 and the radio archive

Begun 18 December 2026. A standing part of the project beside the radio search, with
no end date: unusual stars are followed up whether or not a radio recording
of them exists. The census of stars in recorded beams and a first ranked list are made
([gaia-census.md](gaia-census.md)); the first plan is
[gaia-dr4-proposal.md](gaia-dr4-proposal.md). Find which stars inside the radio
archive's beams are strange in Gaia's new data, in any way, search their
recordings, and look for any recorded while Gaia saw the star changing. An all-sky search of
Gaia alone is not proposed, since several are already under way.

Every Gaia star in a usable beam is counted (584 million), and the 6.2 million
brighter than G 15 are scored by light, motion, spectrum, place and infrared
([gaia-everyone.md](gaia-everyone.md)). 21 are odd in two ways and on no list
checked. Most are known kinds of star; none suggests anything artificial.

Next, in this order:

1. The one-beam test for Parkes' 13-beam recordings
   ([multibeam.md](multibeam.md)) **failed its measurement**: 21 of 62 scans had a drifting
   pass nothing explained, against a limit of 2. Most are weak interference in all the beams, which a
   rule looking at one other beam at a time misses. Next: a check of the other beams added together, its cost in
   real signals, and what the seven left are. No unread day remains, so it can be measured only on unread
   scans of days already used. No star's recording is searched with it before it passes. *21 December 2026:* the other beams added and a two-channel drift, re-measured on the failed blocks themselves, leave 13 scans of 21, and lose no real signals (multibeam.md). Next: how often a steady tone shows two channels' drift (5 of the 17 passes left), and why beam 12 has most.
2. If it passes, the recordings of the ranked stars and of the 21.
3. The ranked stars. 5888663397135458688's companion was not in front when it
   faded, so its two oddities look unrelated. ASAS-SN shows 5699333095409343488's
   two fadings too, and that 5986431283857170688 is a slow variable star. What is
   left: SIMBAD for all when it is back, OGLE's images and ATLAS (needs an
   account) for the second.
4. 5313528758879725952: whether its heavy, shining companion is already known. *21 December 2026:* not in the nine OB + black-hole pairs of arXiv:2612.13669 nor the 67 candidates of arXiv:2612.10109 (gaia-everyone.md). *22 December 2026, through VizieR's Harvard copy:* typed "Be:" by Skiff in Monsalves and others (2025), not in ALS II; ALS III is not in VizieR to read. Next: allow for a Be disc's light in its fit.
5. Odd stars that can be checked from here, recorded or not, first those a 150 mm
   telescope in Northern Ireland can see (north of about −15 degrees, brighter than G 15):
   22 of the 72 single stars odd in two ways are. The clearest is
   1827796970057388416 ([gaia-everyone.md](gaia-everyone.md)), whose eclipses are timed
   to 6 minutes; the best of 2027 from Britain are on the evenings of 6 September and 15 October. TelescopeYoke
   already measures stars of magnitude 10.5 to 16, so nothing is built for it here. Targets are tracked in
   [telescope-targets.md](telescope-targets.md). The whole
   northern sky to G 14 has been searched for eclipses and odd light (`tools/gaia_north.py`): five eclipsing pairs not in VSX
   are timed, and one can be watched on 31 December. 1983808186729549696, a giant, is eclipsed every
   1,556.1 ± 0.3 days, and Gaia's own orbit is edge-on and nearly matches; its next eclipse is in March 2027. A report on it and three others is published ([publishing.md](publishing.md)). Of the three that faded with no period, one is a strong candidate for eclipses every 550 days (19 December 2026). Left: whether the giant is in SIMBAD.

The search for odd stars is wider than eclipsing pairs, and these go on side by side:

- **Odd in more than one way, over the whole northern sky.** `gaia_everyone.py` scores light, motion, spectrum, place and infrared, but only for stars in a recorded radio beam; `gaia_north.py` covers the north but scores light
  alone. `gaia_everyone.py` now takes `north` after any of its commands, for the same five scores over the north to G 14. Done 20 December 2026: 33 stars are odd in two ways and on no list, and most have an ordinary explanation ([gaia-everyone.md](gaia-everyone.md)). Those odd in two ways or more are
  looked at first. The north comes first because its stars can be watched from Britain; the south follows.
- **The 1,694 pairs not in VSX, ranked by what is strange about them**, from tables already held where they can be. First: eclipses that change in depth or length, a period that changes, fading outside the eclipses, and an orbit or
  path that disagrees with the eclipses. Then: very long periods, infrared no star of that colour has, and a heavy or unseen companion. Ordinary steady pairs last, and not worked up one by one. Changes
  in eclipses need ASAS-SN's nights for each star, which it limits, so the tables narrow them first.
- **The watched stars.** `python tools/gaia_rare.py watch` asks for new measurements of the stars with too few fades to explain. Run it at the start of each spell of work on Gaia.
- **The radio rule** (1 above), which does not wait for any of these. Its failures have several causes: interference in all the beams at once, steady tones counted as drifting by one channel, beams 12 and 13 with three times their share,
  and seven passes not explained. Faintness is not one, so a higher threshold is no cure.

### What is looked for, and how

The aim of the Gaia work is stars whose behaviour is hard to explain, as Tabby's star is: fading that does not repeat, a companion that does not fit the light, light in the infrared that should not be there, a
system that changes. Eclipsing pairs turn up on the way and are useful, but are not the aim. Being odd in two ways is a way to choose, not a measure of strangeness, since one ordinary cause (dust, a close
double, an active star) makes a star odd in several. So each star looked at closely gets four separate answers, never one score: how rare it is, whether the measurements can be trusted, what another survey
shows, and which ordinary explanations have been tried and fail.

In this order, each a step on tools already here:

1. **The northern scores** as corrected, with how many stars each measure could judge and how many it could not.
   Then the 28,656 northern stars brighter than 13.8 that have a light curve and are not in `gaia_source`, by their light alone. Gaia keeps there only stars whose place and brightness are both sound, and
   gives the rest in its `all_source` tables: of 300 tried, 285 are marked as left out, and all 300 as variable or possibly so. Many will be faults of measurement, but a strange star could be among them.
   *Done 20 December 2026, against all the northern stars measured as often: 22,681 could be judged. None is among the rarest 1 in 1,000 for fading, one for brightening, 3 for slow drifting, and 66 for
   restlessness (23 expected), nearly all known pulsating giants. The 41 oddest, the rarest 1 in 2,000, are all in VSX. Nothing new.*
2. **Gaia's own signs of a false signal** (`gaiadr4.spurious_signal`: brightness or place that follows the angle of the scan) beside every star listed. A sign is shown, and is not a rejection: a real close double gives one too.
3. **What the search can find.** Made-up dips, long fades, eclipses and slow changes put into real stars' measuring times, and run through the same scores: what share is found, by depth and length, and what is
   missed. Until then nothing is said about how common such stars are.
   *Done for light, 20 December 2026 ([gaia-fades.md](gaia-fades.md)): the ranking finds 4% of the 10-day dips of 0.2 mag that Gaia measured, for eclipsing pairs fill its rarest places. With the known kinds set aside first,
   74%. That gives 892 northern stars that faded with no known reason. All 485 with short fades are searched (21 December 2026). 259 are seen to repeat, as eclipsing pairs do; 100 have a weaker explanation; 11 more eclipse in TESS with Gaia's fade in an eclipse; of the other 115 (116 since the conflicted were looked at again, below), 14 are likely faults in Gaia's G, 34 can't be told, 2 were seen in one colour alone, and 65 are left to go through. `confidence.json` holds one record for each.*
4. **Gaia's learned picture of each star's variation** (`gaiadr4.vari_unsupervised`, 102 million stars): which lie far from all others. The columns are there; whether it finds what the five scores miss is to be tested.
5. **The other surveys for every star listed:** ZTF and ASAS-SN as now, then TESS for short dips and NEOWISE for the infrared before and after a fade. TESS is asked by place and brightness, not by Gaia number (`tools/gaia_tess.py`), and says how long it watched and what it could have seen.
   - **The light curves others have made, before more of our own.** MAST holds several reductions of TESS's images besides MIT's: TESS-SPOC (for HD 215323 and the neighbour of 2163449213987812480), CDIPS, TICA, TASOC, TEQUILA and TGLC, whose light curves are fitted with the neighbours' light taken out. For each star that rests on our own light curves from the images, read what is there first and compare. *21 December 2026: TGLC has none for HD 215323, 2163449213987812480 or its neighbour; TESS-SPOC times HD 215323 within half a minute of ours, and the neighbour's QLP light curve shows its 3.0964-day eclipses.*
   - **HD 215323 (2001993868526631680), the whole orbit:** read the spectroscopic orbit SIMBAD's listing as a binary rests on, and fit the velocities with both kinds of eclipse: the orbit's shape, and whether the two kinds keep different periods (now 1.8 errors apart). *Done 21 December 2026 with Gaia's own dated velocities (SIMBAD was down; the orbit is not in SB9): one pair of 20.4975 days, eccentricity 0.402, whose conjunctions fall on both kinds of eclipse; Gaia's 41.2-day orbit is a false period (gaia-fades.md). Left: the two kinds' periods, which need more eclipses.*
   - **Whose eclipse, tested.** The pixel check takes a star's image in TESS as round. Put eclipses into neighbours in real cutouts, with TESS's measured star images (the published models, as the `TESS-PRF` package reads them), crowded fields and close pairs first, and count how often the target is named. Until then a dip is called consistent with the star, not proved its own. *Done 21 December 2026* (`tools/gaia_tess_inject.py`, gaia-fades.md): the star itself always named; a neighbour wrongly named the star in 4 of 396 tries, all under a pixel away and losing 90% of its light, where the real eclipses would need it to lose more than all of it.
   - **TESS before anything is called unexplained or put on the telescope list**, with the lists of `tools/gaia_known.py` and the papers they lead to. *Done 20 December 2026 for the best of the short fades and for every telescope target: eight of the stars are eclipsing pairs, and five targets were dropped.*
   - **458026719880692096 in NGC 957:** look it up in the table of Jia and others (arXiv:2611.02450, at nadc.china-vo.org/res/r101801), which picks stars by the same infrared rise, and read the star's two papers in SIMBAD before saying anything about it is new. *Table read 21 December 2026: the star is in it (W1 range 0.224 mag, colour range 0.166, r = −0.86, no period or type), so the infrared rise is theirs first; the two papers are still to read.* *22 December 2026, SIMBAD's server and its Harvard copy both down: the two papers on the cluster's emission-line stars were read from arXiv (0804.1498, 0810.1409); neither names it, and the 2004 to 2005 search for emission found only Hoag 94 and 188 (telescope-targets.md).* *Older brightness, from VizieR's tables (21 December 2026; SIMBAD was down, so the papers are still unread):* V 12.45 (B−V 0.59, U−B −0.57) in the UBV photoelectric measures of 1953 to 1985 (Mermilliod's compilation, its reference 49), 12.52 ± 0.15 in TASS, 12.25 ± 0.06 in APASS (2010s), against about 12.35 from Gaia's G at its colour: changes of a few tenths over decades, no earlier deep fade on record. Tycho-2's 11.68 is near its faint limit, where it reads bright. LAMOST's two spectra (2018) are too faint to use (signal 0.5 to 0.6).
     Then: its kind of spectrum and whether it belongs to the cluster (Gaia's motion and distance); whether a neighbour within WISE's 6 to 12 arcseconds could make the infrared rise, visit by visit; the optical and infrared on one time line; whether the rise is beyond the errors in both of WISE's bands; any public spectrum, above all one taken faint (LAMOST, Gaia's own). The infrared rise fits gas or dust round the star, and proves neither. Whether TelescopeYoke's filters can measure hydrogen's red line is a question for it, and a narrow filter would only hint at emission.
   - **TESS for the provisional:** the 100 explained only weakly (one survey, Gaia's orbit, possible) and any conflicted are now TESS's second queue, after the unexplained (`waiting` in `tools/gaia_tess.py`). *Done 21 December 2026:* 20 lifted, 3 conflicted (gaia-fades.md). *The three conflicted looked at again, 21 December 2026* (`tools/gaia_tess_conflicts.py`): one is its own eclipse timed by Gaia's other eclipses, one the second eclipse of Gaia's eccentric 104-day orbit (level "orbit"), and 2173856572572222080 is not explained: 0.1 mag faint outside its 0.95-day pair's eclipses, never again in 4,284 hours of TESS. *Two kinds of eclipse, 21 December 2026:* the period search now splits dips by depth into two kinds where one kind settles nothing; 7 more eclipse in TESS (6 provisional, 1 unexplained). *Periods found without the fade timed too, 21 December 2026:* 2 more eclipse in TESS with the fade in one; 2240677982990979328 and 1861222084858776576 are not explained (their own eclipses leave the fade out, and its place was watched); 3105999475209153408 stays possible (TESS 0.014 mag faint at the fade's place: a shallow second eclipse?). Looked at: 3105999475209153408's fade is in a second eclipse of 0.028 mag in TESS (timing now finds second kinds in the folded light), its pixels unsure; 1861222084858776576's faint stretch is in the light as measured only, at a sector's start, most likely not the star. *The 71 gone through, 21 December 2026, evening:* four blind spots in TESS's search mended (each dip by its own length, two kinds alike in depth parted by place, eclipses in the light as measured only, timing a deep eclipse; gaia-fades.md): six lifted to eclipses in TESS, 2240677982990979328 among them (no longer unexplained), and 2167162161669967360 lowered to not explained, so still 368 and 117; 65 provisional. 1972169512563266560's eclipses come about a day late in 2015 against 2019 to 2026: to be looked into (a third star?), with its spectra and Gaia's velocities. *Gaia's velocities, 21 December 2026:* its 16 dated velocities (2014 to 2019) fit an orbit of 132.073 days (chi squared 14.4) better than TESS's 132.165 (20.7); at TESS's period the orbit puts the stars in line 0.39 ± 0.25 days from the 2019 eclipse, so they are the eclipsing pair. From Gaia's 2015 fade to the 2019 eclipse is 12 turns of 132.063 days, as the velocities have it; 2019 to 2024 is 132.165. So the period itself was shorter then, not one eclipse late: a third star's pull, or the orbit turning (eccentricity 0.11, nearest point at 256°, which moves the eclipses as it turns). No drift in the pair's own velocity is shown (-0.45 ± 0.23 km/s a thousand days). ASAS-SN cannot tell a steady turn from a curve: it has one point at most in any eclipse (147 visits in all), its faint ones at +0.41, +0.70, +0.92 and -0.41 days from TESS's two eclipses' timing, within the 40-hour eclipse but not timing it. More TESS sectors would (none is foretold yet; the next eclipse is due about 24 March 2027, MJD 61488.7); the telescope cannot take a G 9.4 star. Read again, the 56 stars with sectors covered but not measured have no new light curves: ask again when MIT's come out, or make them from the images (`gaia_tess_images.py`, which takes whole stars, not sectors). Next: the 65 still provisional, 974684558008130944's eclipses (*21 December 2026:* not timeable from TESS: of the deep kind, 0.35 mag and 7 hours every 31.974 days, only one eclipse is watched on both sides, sector 20's starting at a pause, and the fade's kind, 0.13 mag, is too faint to time; tess-point has no sector for it beyond 20, 47 and 60. The ground does it: ASAS-SN's and ZTF's faint measurements of 2015 to 2025 fall within 0.2 days of the deep eclipses 31.97353 days foretells, the shallow kind shows at 0.05 to 0.06 mag (ZTF 59216.5; ASAS-SN 59696.1, 60591.4, 61294.5), and Gaia's fade, 0.105 mag, is 0.05 days from a shallow one's middle. It stays "possible" only because timing takes TESS alone: next, time eclipses with the ground surveys too where TESS has fewer than two, and grade by that), and 2173692126865661056's next eclipses at 104.28 days, to see the second. *Worked out 21 December 2026:* at G 8.6 it is too bright for the telescope and fills ASAS-SN's pixels, so TESS alone can see them. TESS's two eclipses fix 104.2789 days (7 turns; 6 or 8 fall outside Gaia's orbit). The deeper is due 27 August 2027 at 22:32 (TDB), in Sector 121 (23 August to 19 September 2027, TESS's Year 9 table); the shallower, the kind Gaia's fade was, about 21 September 2027 (18 to 24 September, from the orbit's line-up), when tess-point has Sector 122 on it too, though its dates are not yet published. Look at both when the light curves come out.
   - **The groups left besides the 65:** the 100 with a weak explanation (one survey, Gaia's orbit, possible), the 229 stars whose fades Gaia measured once that no other survey could check and all bands support (*the 229 no other survey measured, 21 December 2026:* 88 repeat at a dips period, 4 by luck in the control, gaia-fades.md), the 10 periods from fades another survey saw at the same moment, put to `gaia_fades_confidence.py` before any is called explained (*done 21 December 2026:* 8 repeat, with 493395333185154048 from the dips search, 1 one survey, 2 possible, 3 no period; 7 more repeat among the stars timed under the earlier rule, gaia-fades.md), and the 15 faint in another survey within a day, which say the star varies then but not that the fade was the same. A Gaia measurement no other survey checked is not false for that.
   - **SIMBAD for four stars** (2663223874955345152, 2015663168892179200, 3320506119245458048, 2219632093486630144): both servers gave no answer on 21 December, so they stand as unknown, not unlisted. Ask again. *Asked again 21 December 2026, afternoon:* SIMBAD at Strasbourg answered 404 to everything, Algol and its TAP service included, and Harvard's mirror did not connect: still unknown. The seven VizieR lists answered, and none has any of the four. *Answered through VizieR instead, 22 December 2026* (`gaia_known.py all` through Harvard's copy: every table within 5 arcseconds, 70 to 110 a star). 2015663168892179200 is a member of NGC 7654 (M52; membership 1.0 in Cantat-Gaudin's and Hunt's lists), an emission-line star in Skiff's types (1976ApJ...204..493S), a known variable there (SIMBAD's entry, quoted by GLIMPSE360's table: Cl* NGC 7654 CKK V11, a pulsating variable, also HBHA 6207), H-alpha in emission in Gaia's spectra (XP-TEAL, 2026), and an eclipsing candidate in IJspeert and others (2024). 3320506119245458048 is an emission-line B star: LAMOST B4 IV-V, v sin i 255 km/s, among OB stars with an infrared excess (Deng and others 2022) and H-alpha emission stars (Tan and others 2025), emission in Skiff's types (1982), a double at 1.9 arcseconds in WDS: a Be star. 2219632093486630144 is a B7 star in a visual double 0.5 arcseconds apart of near-equal light (WDS TDT 3280, 10.97 and 11.21), the case of the six above whose companions are in Gaia's window. 2663223874955345152 is an ordinary G dwarf (LAMOST, 5,980 K), one of those six. None is new; SIMBAD itself is still unread.
   - **A few stars worked through properly**, each with the rival explanations, what limits them, and the measurement that would decide: the 40%-dimmed giant 4474736351929729024 first (its lines narrowed: one star or two?), then 2228172687493835392 (a companion of two Suns or more that does not show; [gaia-everyone.md](gaia-everyone.md); one fit of the sky path, the velocities and the light together, whether Gaia's ~98 days is its scanning, the kind Gaia gives each passage's spectrum against the star's, and lesser stars in a close pair before anything dark), 2060571037709464064 (its velocities), 2056352761339940608 and 458026719880692096.
   - **The fades Gaia measured only once** (`tools/gaia_fades_single.py`), where the search loses nearly half of the dips of days. One fade is no less interesting than many.
   - **Stars already classified that do something more.** The lists leave out every star in VSX or with a kind from Gaia. Take out the ordinary change (the eclipses, the pulsation) and look at what is left, the 1,694 listed pairs first. A star with a name for its kind is not a star understood.
   - **Gaia's dated spectra and path** of the best few: the spectrum in a fade against the usual one.
6. **Faint things beside a star** (`gaiadr4.gaia_source_environment`), for stars that fade or have too much infrared.
7. **The southern sky**, the same way.

Beside these, the radio rule: measure a pass's own track in all the other beams together, against tracks beside it, on blocks drawn from all of the band, and count what is lost at every step, unsearchable blocks
among it. And for each star listed, which recordings cover it, when, and whether the star was changing then: one recording may serve many stars.
