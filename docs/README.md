# SignalSearchYoke's documents, by subject

Every document here, grouped by research subject rather than by when it was written. The records (the protocols,
gaia-fades.md, the result pages, the reports) say what was found when, and are not rewritten; where things stand now is
[status.md](status.md), written from the records, and how the parts fit together is [architecture.md](architecture.md).

## Published reports

| Report | Version | Read it |
|---|---|---|
| Comparing radio-signal searches on Breakthrough Listen data | 1.13 | [on ryanclinton.uk](https://ryanclinton.uk/astro/signalsearch/comparing-searches/), doi:10.5281/zenodo.24709150; text and evidence manifest in [zenodo/1.13/](zenodo/1.13/); the 1.14 draft in [report/report.md](report/report.md) |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period | 1.2 | [on ryanclinton.uk](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/), doi:10.5281/zenodo.25539040; its text in [reports/four-eclipsing-pairs-1.2.md](reports/four-eclipsing-pairs-1.2.md) |

Every version, where it stands and the commit it was made from: [publishing.md](publishing.md). Working any of them out
again: [reproducing-results.md](reproducing-results.md), and the README's quick starts.
The section of ryanclinton.uk that holds them, and the wording of its front page:
[website-overview.md](website-overview.md). Its structure and the pages planned for it: [website-plan.md](website-plan.md).

## Stellar anomalies: Gaia DR4, TESS and the ground surveys

| Document | Subject |
|---|---|
| [stellar-workflow.md](stellar-workflow.md) | the pipeline in order (Gaia DR4 epoch photometry, TESS light curves, ASAS-SN and ZTF time series), the environments, and the words for how sure a result is |
| [gaia-fades.md](gaia-fades.md) | photometric dimming events: stars single in Gaia's images, in no list of variables, that faded in all three of Gaia's bands, each graded by what explains it |
| [gaia-everyone.md](gaia-everyone.md) | a census of Gaia stars odd in two ways at once (light, motion, infrared) over the northern sky, checked against the catalogues |
| [gaia-census.md](gaia-census.md) | the same for the stars in the recorded radio beams |
| [outside-tools.md](outside-tools.md) | Other teams' tools (orbit refits, anomaly scores, the dipper method, Gaia's map and H-alpha, sky-tiled catalogues) run on our stars, each taken up or set aside |
| [gaia-dr4-solutions.md](gaia-dr4-solutions.md) | Gaia DR4's orbits, accelerating paths and resolved neighbours for every star the docs name, as one table |
| [gaia-dr4-proposal.md](gaia-dr4-proposal.md) | the proposal the stellar work began from |
| [status.md](status.md) | the grades as they stand, the once-measured fades and their control, and the telescope's nights |

## Eclipsing binaries

Found by the searches above and timed with TESS, ASAS-SN and ZTF: the published report (above), the period searches
and eclipse timings in [gaia-fades.md](gaia-fades.md), and the predictions in [telescope-targets.md](telescope-targets.md).

## Radio SETI and technosignatures

| Document | Subject |
|---|---|
| [seti.md](seti.md) | the narrowband search on Breakthrough Listen's open data, and everything measured on it |
| [method.md](method.md) | the method: the Doppler drift search, the ON-OFF cadence test, the checks against radio frequency interference (RFI), the ranking |
| [method-turboseti.md](method-turboseti.md), [method-bliss.md](method-bliss.md), [method-comparison.md](method-comparison.md), [method-originality.md](method-originality.md) | the method beside turboSETI's and BLISS's, and what in it is published elsewhere |
| [comparable.md](comparable.md) | the comparison with the published pipelines, steps 1 to 12 |
| [end-to-end.md](end-to-end.md), [parkes-comparison.md](parkes-comparison.md), [control-c.md](control-c.md), [control-injection.md](control-injection.md), [independent-injection.md](independent-injection.md) | protocols, each committed before its data were read |
| [results/](results/) | the result pages for Green Bank's 2016, 2017 and 2019 sessions, written by the code from the records |
| [leads/](leads/) | the 2017 session's candidates, each with the checks that marked it interference |
| [leftover-diagnosis.md](leftover-diagnosis.md) | the candidates the checks left unexplained, looked at again |
| [multibeam.md](multibeam.md) | the one-beam test for Parkes' 13-beam recordings |

## Validation and reproducibility

| Document | Subject |
|---|---|
| [reproducing-results.md](reproducing-results.md) | the environments, the evidence packages, and the commands behind each published number, radio and stellar |
| [releasing.md](releasing.md) | what is checked before an evidence package is deposited |
| [environments/](environments/) | the exact package versions the published results were made with |

Synthetic signal injection and recovery is in [seti.md](seti.md) (radio) and in [stellar-workflow.md](stellar-workflow.md)
step 3 (made-up fades planted in real stars' measurements).

## Follow-up observations

[telescope-targets.md](telescope-targets.md): the stars suggested to [TelescopeYoke](https://github.com/Ryan-Clinton/telescopeyoke),
a small telescope in Northern Ireland run as a separate project, why, and what came back. Its nights are counted in [status.md](status.md).

## The plan and the research engine

[next-work.md](next-work.md) is the register of work; [research/](research/) holds research notes, some written with AI
assistants (a claim is taken from the cited paper, not the note), and the research engine's plans;
[parallel.md](parallel.md) and [multiuser.md](multiuser.md) are plans not built.
Reviews of the method and of these documents, kept as records: [method-audits.md](method-audits.md),
[audits.md](audits.md), [overhaul.md](overhaul.md), and a survey of what other SETI projects do,
[chatgptresearch.md](chatgptresearch.md).

## Stars by name

The stars this work has the most to say about, by their Gaia DR4 source_id, with the other names the records give
(none where the records give none). What each is called here uses the words of
[stellar-workflow.md](stellar-workflow.md#how-sure-the-words): a candidate is a candidate, and "not explained" is the
end of the searches so far, not a discovery.

| Gaia DR4 | Other names | What it is here | Where |
|---|---|---|---|
| 1983808186729549696 | TYC 3625-1772-1 | a giant eclipsed every 4.3 years; next eclipse March 2027 | [report: the giant](reports/four-eclipsing-pairs-1.2.md#the-giant-1983808186729549696), [telescope-targets.md](telescope-targets.md#7-1983808186729549696-a-giant-eclipsed-every-43-years) |
| 519576350012736640 | TIC 278856234 | an eclipsing binary of 20.56 days | [report: the shorter pairs](reports/four-eclipsing-pairs-1.2.md#the-three-shorter-pairs), [TESS's light](reports/four-eclipsing-pairs-1.2.md#tesss-own-light) |
| 523649593913651072 | TIC 283142658 | an eclipsing binary of 12.35 days | [report: the shorter pairs](reports/four-eclipsing-pairs-1.2.md#the-three-shorter-pairs), [TESS's light](reports/four-eclipsing-pairs-1.2.md#tesss-own-light) |
| 2198402757348761344 | TIC 329760374 | an eclipsing binary of 7.76 days | [report: the shorter pairs](reports/four-eclipsing-pairs-1.2.md#the-three-shorter-pairs), [TESS's light](reports/four-eclipsing-pairs-1.2.md#tesss-own-light) |
| 469659419765261312 | | a very red giant eclipsed every 904.6 days; next eclipse January 2027 | [gaia-fades.md](gaia-fades.md#the-short-fades-259-of-485-are-seen-to-repeat-and-eleven-more-in-tess), [telescope-targets.md](telescope-targets.md#8-and-9-two-eclipses-due-in-january-2027) |
| 458026719880692096 | NGC 957 167 | a hot star in NGC 957, faint in 2015 to 2016 and fading again since about August 2026 | [gaia-fades.md](gaia-fades.md#first-look-three-hot-stars-that-fade-for-months), [telescope-targets.md](telescope-targets.md#10-458026719880692096-a-hot-star-in-ngc-957-fading-now) |
| 370895959591587712 | | a candidate eclipsing pair of 550.07 days | [telescope-targets.md](telescope-targets.md#the-search-of-the-northern-sky) |
| 4474736351929729024 | | a giant with one fade in 12 years, about 25 days in 2017, 40% deep | [gaia-fades.md](gaia-fades.md#4474736351929729024-something-large-crossed-a-giant) |
| 1972169512563266560 | | possible eclipses of 0.20 mag lasting 40 hours | [gaia-fades.md](gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation), [telescope-targets.md](telescope-targets.md#15-1972169512563266560-eclipses-that-may-come-early-or-late) |
| 1999901841509457536 | TGV-192, TIC 430745185 | two eclipsing pairs of 10.1586 and 10.7140 days (Kostov and others 2024), seen here at a third of each, both in its own pixels; Gaia's 2016 fade an eclipse of the second | [gaia-fades.md](gaia-fades.md#the-short-fades-259-of-485-are-seen-to-repeat-and-eleven-more-in-tess) |
| 6109325588241559296 | | an F star, faint by 0.13 mag in 2020 and bright by 0.10 now in ASAS-SN, its neighbours steady; not explained | [gaia-everyone.md](gaia-everyone.md#the-southern-sky-the-same-way) |
| 974684558008130944 | | two kinds of eclipse at 31.97 days in TESS, still "possible" | [gaia-fades.md](gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation), [telescope-targets.md](telescope-targets.md#16-974684558008130944-two-kinds-of-eclipse-too-few-timed) |
| 671116819282372608 | | an eclipsing pair of 4.413233 days, timed from a fade Gaia measured once | [gaia-fades.md](gaia-fades.md#next), [next-work.md](next-work.md#register) |
| 1924613916658248448 | | named as unexplained, then withdrawn; an eclipsing pair of 52.67 days, asked of the telescope | [gaia-fades.md](gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation), [telescope-targets.md](telescope-targets.md#11-to-13-three-eclipsing-stars-that-tess-settled) |

HD 215323 (Gaia DR4 2001993868526631680), an eclipsing pair of 20.4975 days that TESS shows explains Gaia's fade, is in [gaia-fades.md](gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation) and [telescope-targets.md](telescope-targets.md#17-hd-215323-do-its-two-kinds-of-eclipse-keep-different-periods).
