# The SignalSearch section of ryanclinton.uk: its front page

The source of the section's front page (<https://ryanclinton.uk/astro/signalsearch/>). Its first short version went
live on 22 December 2026 (the site's commits 92ebdea, 256e5d1 and 48e787c). The fuller page below was written the same
day, on Ryan's go, to show what the project does and draw people into the repository. The site's code is the
ryanclinton.uk project's; the wording is this project's, and a change to it is sent to that project. Every number is read
from a published report (radio 1.13, eclipse 1.1) or from [status.md](status.md) as `tools/status.py` wrote it on 22
December 2026, 08:55 UTC, and is dated on the page. Unpublished work is called ongoing, in the words of
[stellar-workflow.md](stellar-workflow.md#how-sure-the-words). Everything under "Page" is the page; "Keeping the counts
current" is for this project only.

## Page title and search description

- Title: **SignalSearchYoke: stellar anomalies, eclipsing binaries and radio SETI · Astronomy**
- Description (the site takes 160 characters at most): *Open-source research on Gaia DR4, TESS and ground-survey light
  curves (fading stars, eclipsing binaries) and a radio SETI search of Breakthrough Listen data.*

## Page

### SignalSearchYoke

**Searching public astronomical data for what doesn't fit: stars that fade for no known reason, eclipsing binaries
nobody had measured, and narrowband radio signals in Breakthrough Listen's recordings.**

> *Do not optimise the system to find the alien signals we imagine.
> Optimise its ability to discover what we have not yet imagined.*

SignalSearchYoke began in November 2026 as a search of Breakthrough Listen's open radio recordings for the kind of
signal a transmitter on another world might send. It is now two lines of work side by side, held to the same rules
of evidence. One reads the radio archive; the other reads the light of millions of stars in Gaia's fourth data release,
checked against TESS, ASAS-SN and ZTF, looking for stars that behave in ways that are hard to explain. Some of what it
finds goes to a small telescope in Northern Ireland to watch.

Everything is open: the code, the records behind every number, the protocols fixed before the data were read, and the
steps to work each published result out again. **The code and its documentation are on
[GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke); this page is the tour.**

The work is done with AI tools (Claude and ChatGPT) under my direction. I am not a professionally trained
astrophysicist, and none of it has been formally peer reviewed. What it does have is a habit of writing down the test
before running it, reporting the result when the test fails, and publishing the means to check it.

### Research pages

The research in depth, by subject: radio SETI, Gaia DR4's fading stars, eclipsing binaries, the eclipses to watch in 2027, and the data and how to check it.

<!-- pages -->

### Published research

Two reports, each versioned, with its data and the code it was made from archived on Zenodo under a DOI.

*(The site's existing report cards: Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, version 1.2,
doi:10.5281/zenodo.25539040; Comparing radio-signal searches on Breakthrough Listen data, version 1.13,
doi:10.5281/zenodo.24709150; each with every earlier version folded beneath it.)*

### Where to start

| If you are | Start with |
|---|---|
| A SETI or radio researcher | [the benchmark against turboSETI and BLISS](turboseti-bliss-comparison/), [how the drift search works](doppler-drift-search/), [the report](comparing-searches/); on GitHub, [the method in full](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md) and [the code](https://github.com/Ryan-Clinton/SignalSearchYoke) |
| A variable-star researcher | [the Gaia DR4 fading-star search](gaia-dr4-fading-stars/), [the eclipsing binaries](eclipsing-binaries-gaia-dr4/), [the giant TYC 3625-1772-1](tyc-3625-1772-1/); on GitHub, [the steps and the words for how sure a result is](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md) |
| A software developer | [reproducing the research](reproducing-the-research/); on GitHub, [how the parts fit together](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/architecture.md) and [the quick start](https://github.com/Ryan-Clinton/SignalSearchYoke#quick-start) |
| An amateur observer | [the eclipses to observe in 2027](observing-2027/); on GitHub, [the telescope targets](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/telescope-targets.md) |
| A reviewer | [the limits in each report](comparing-searches/#limitations), [reproducing the research](reproducing-the-research/); on GitHub, [the review records](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/audits.md) |
| A journalist or writer | [press and pictures](/press/): the story, the checked facts, what is not claimed, and pictures to use with credit |

### Radio SETI: a search for narrowband signals

The signal this search is built for is a tone from a transmitter on a planet: very narrow in frequency, and
drifting steadily as the planet turns and moves. Breakthrough Listen, the largest search of its kind, records whole
observations at the Green Bank and Parkes telescopes and makes them public. Its recordings are in an
**ON-OFF cadence**: three looks at the target, each followed by a look somewhere else. A signal from the target is in
every ON look and in no OFF look. Radio frequency interference from Earth, which is almost everything, is usually in
both.

SignalSearchYoke's search sums the spectrum along every drift up to ±4 Hz/s with the smear removed, keeps faint hits
from a signal-to-noise of 5, and calls a candidate only when every ON look shows the signal along its track and no OFF
look does. [How it works](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md), and
[how it differs from the standard tools](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-originality.md).

#### How it compares with turboSETI and BLISS

A search is only as good as two numbers together: how many real signals it finds, and how many interference signals it
wrongly keeps. Any pipeline finds more by keeping more, so the fair test is how many signals each finds at the same
rate of false candidates. The [published comparison](comparing-searches/) planted synthetic signals in real recordings
and counted:

| 2017 Green Bank session (KIC8462852), 13,310 planted signals | Found at 0.1 false candidates a block or fewer |
|---|---|
| SignalSearchYoke | **4,520** |
| BLISS's hits through SignalSearchYoke's ON-OFF test | 4,048 |
| turboSETI | 442 |
| BLISS as its own pipeline | never reached that false-candidate rate at any cut tested |

![Share of planted signals found in all three ON looks, at each pipeline's matched cut, against signal strength, for each drift range.](comparing-searches/recovery.svg)

That is one session from one telescope, not a claim of better sensitivity in general, and the report says so. What
makes it worth reading is what happened next:

- **A second session, fixed in advance, failed.** On a 2016 session (HIP17147), with every criterion written down
  before its data were read, this search again found far more than turboSETI (4,337 against 417), but **both pipelines
  failed** the false-candidate limit set beforehand: 39.1 and 1.27 a block against 0.1, almost all of this search's in
  known satellite bands. The failure is reported as part of the result.
- **A third session, chosen by a rule, met every criterion.** A 2019 session of the galaxy NGC6946 at C band, picked
  by a rule from the archive's metadata before anything was read: 2,404 of 7,040 signals against turboSETI's 247, and
  no false candidates from either. That band was quiet, and 64 blocks leave the rates' intervals wide.
- **An injector this project did not write.** Signals planted instead by setigen, an independent tool, were found 1,355
  times by this search and 367 by turboSETI out of 1,760, so the lead is not an artefact of its own planting.
- **Real cadences, searched whole.** Four real observations of other targets, chosen by a fixed rule, gave 0.029 to
  0.31 false candidates a block, and the checks left none unexplained.

Read the [report](comparing-searches/), the [comparison method](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-comparison.md),
how [turboSETI](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-turboseti.md) and
[BLISS](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-bliss.md) were run, and
[the search's running record](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md).

### Stars that fade: Gaia DR4

Gaia measured the brightness of the whole sky many times from 2014 to 2020, and its fourth data release gives,
for the stars it released them for, each measurement one by one. Hidden in them are stars that dimmed: most for ordinary reasons (a companion
star passing in front, a known kind of variable), and a few that nothing yet explains. The search is for those few,
after setting aside everything already understood. It began on 20 December 2026 and is ongoing.

**The funnel.** Ranking stars by how rarely their like fades finds mostly eclipsing binaries: of the 489 stars an
earlier ranking called oddest, 451 were. So the known kinds are set aside first, and the bar is fixed:

| Stars of the northern sky brighter than G 14 | |
|---|---|
| with enough measurements to judge | 2,479,160 |
| of them single in Gaia's images | 1,598,684 |
| that faded 10 times their usual scatter, in every band | 13,720 |
| and not in VSX, the list of known variable stars | 3,834 |
| and of no kind of variation Gaia names | **892** |

They are stars to look at, not discoveries. The rule was tried first on ordinary stars with nothing added (0.8% pass
its first step) and on light curves with fades planted in them.

**Every fade then gets a grade** for what explains it: eclipses seen to repeat, eclipses in TESS, a period found only
by fitting the fade itself (a joint fit, not an independent test), a companion in Gaia's window, or nothing yet.
*Not explained* means the searches so far have run out, not that something new has been found.

#### Where the star search stands

As of 22 December 2026, from the project's records:

- **529 stars** with a fade Gaia saw on more than one measurement have been graded. 262 are firmly explained by
  eclipses seen to repeat, 42 by eclipses in TESS, and the rest provisionally or not at all; **149 are not explained**
  by the searches so far.
- **351 more stars** dimmed on a single Gaia measurement. One measurement can be a fault, so they are kept apart and
  checked against the other surveys first.

The full table, and what each word means, are on [the status page](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/status.md),
written from the records by a tool, never by hand.

#### Some of the stars

Ongoing work, not published findings. Each is in the repository with its evidence.

- **A giant that something large may have crossed** (Gaia DR4 4474736351929729024). In April and May 2017 the star lost up to 40% of
  its light for about three weeks, seen by both Gaia and ASAS-SN, blue and red alike. No repeat in 1,127 nights since.
  Harvard's photographic plates measured it 1,358 times from 1890 to 1989 and show no sure earlier fade; two plates in
  1987 look like one, but with the plates shuffled, chance does as well 84 times in 100.
  [Its page](gaia-4474736351929729024/); [the record](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-fades.md#4474736351929729024-something-large-crossed-a-giant).
- **A hot star in the cluster NGC 957, fading now** (458026719880692096, NGC 957 167). Faint for months in 2015 and
  2016, brighter in the infrared while it was, and faint again: 0.13 to 0.16 mag below its usual in ASAS-SN on 20
  December 2026, with no sign of a return. The likeliest cause is a disc of gas round a fast-spinning hot star; that is
  not proved, and its infrared behaviour was found first by others.
  [Its page](ngc-957-167/); [the record](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/telescope-targets.md#10-458026719880692096-a-hot-star-in-ngc-957-fading-now).
- **Named, then withdrawn** (1924613916658248448). Called unexplained, until it proved to be an eclipsing pair of 52.67
  days. The withdrawal is kept in the record beside the claim.

[Every star, by name](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/README.md#stars-by-name).

### Eclipsing binaries: four stars measured

The star search's first published result. Four eclipsing binaries, none in VSX, measured from Gaia DR4 and ASAS-SN's
years of nightly photometry, with TESS's own light curves for the three shorter ones.

**A giant eclipsed every 4.3 years.** Gaia DR4 1983808186729549696 (TYC 3625-1772-1) fades by 0.26 mag for 13 days
every 1,556.1 ± 0.3 days, and between those eclipses by 0.10 mag for 17 days. Deep eclipses were seen in October 2017,
January 2022 and April 2026. Gaia measured an edge-on orbit of nearly the same period in another way, though the two
differ by more than their errors.

![The giant's brightness over its whole orbit, and its two eclipses](four-eclipsing-pairs/1983808186729549696-1280.png)

**Three shorter pairs**, of 12.35, 20.56 and 7.76 days, both eclipses of each measured and their next eclipses
predicted.

![Brightness of 523649593913651072 over its whole orbit, and its two eclipses](four-eclipsing-pairs/523649593913651072-1280.png)

What it does not claim: each star was partly known before, among them from two searches of TESS by program (Kostov
and others 2025; IJspeert and others 2024), which the report credits. One eclipse's depth, which the measurements leave open over a
range, is given as that range since version 1.2, which also comes out the same on another computer within limits it names.
[The report](four-eclipsing-pairs/), [the tool that makes it](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/eclipse_report.py),
[working it out again from its deposit](https://github.com/Ryan-Clinton/SignalSearchYoke#quick-start-the-eclipsing-binary-report-worked-out-again).

### Where the two meet: unusual stars in the radio archive

The two halves share a question: is any star that Gaia sees behaving strangely also one that Breakthrough Listen
happened to record? A census matched 46,337 stars that others have listed as unusual in Gaia DR4 against 97,690
recordings at Green Bank and Parkes whose pointing can be trusted, 67,439 of them from Parkes' 13-beam survey of the
Galactic plane. No radio data were read for it.

Most of those Parkes recordings have no OFF look, so the ON-OFF test cannot be used on them. A one-beam test, using the
13 beams at once to tell a signal from the sky from interference, was built and measured on 62 scans with no star in
them: 21 held a drifting pass nothing explained, against a limit of 2 fixed beforehand, so the test as written failed
(19 December 2026). Changes to it are being tried on those scans; no star's recording has been searched with it.
[The census](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-census.md),
[the one-beam test](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/multibeam.md).

### Follow-up with a telescope

Archives show what happened; a telescope shows what happens next. Stars worth watching are suggested to
[TelescopeYoke](https://github.com/Ryan-Clinton/telescopeyoke), a 150 mm telescope in Northern Ireland run as a
separate open-source project, which weighs them with its own programmes and counts its own nights. A suggestion is
not a schedule. Two eclipses are coming:

- **January 2027: a very red giant** (Gaia DR4 469659419765261312), eclipsed every 904.6 days by 0.24 mag for about 15
  days, its middle on 17 January 2027 at 04:30 UTC, give or take 18 hours. Watching it would give the first close cover
  of the eclipse's shape. [Its page](gaia-469659419765261312/).
- **March 2027: the giant of the eclipsing-binary report** (1983808186729549696), its shallow eclipse from about 3 to
  20 March, its middle on 12 March 2027, give or take 21 hours. No complete cover of either of its eclipses exists.
  [Its page](tyc-3625-1772-1/).

Measurements by other observers of either eclipse would be welcome: the dates, positions and what each observation
needs are in [the eclipses to observe in 2027](observing-2027/), and on GitHub in
[the telescope targets](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/telescope-targets.md).
What the observations show will be reported here as they come.

### How the results are checked

- **Signals planted and recovered.** Every radio result is measured by planting synthetic signals in real recordings,
  and the star search's rules were run on light curves with fades planted in them, so each says what it can and
  cannot find. [The planting, checked against an independent tool](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/independent-injection.md).
- **Protocols fixed before the data are read.** A radio experiment's criteria are committed, with a fingerprint of
  the code, before its data are opened; a failed criterion is the result, as in the 2016 session.
- **Controls.** Wrong-cadence and real-cadence controls for false candidates; measurements shuffled to ask how often
  chance does as well; the same checks run on every pipeline's candidates.
- **Evidence packages.** Each published version's Zenodo record holds its results, its data or how to fetch them, and
  the code at the commit it was made from. [How to work each result out again](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md).
  How closely a result comes out again on another computer is said with it: the eclipsing-binary report's versions 1.0
  and 1.1 come out exactly only on the computer that made them, and a correction that holds on any computer is being
  prepared.
- **Outside review.** The work is reviewed by a second AI reading the repository, finding by finding, and the reviews
  are kept. [The record](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/audits.md).

### The software

Open-source Python, MIT licensed (five files derived from BLISS keep BLISS's licence). The radio side reads
Breakthrough Listen's recordings, searches them, runs the ON-OFF test and the checks, and compares pipelines; the star
side is a set of tools for Gaia DR4, TESS, ASAS-SN and ZTF, from the first fade to a finished report.
[How the parts fit together](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/architecture.md). The
offline tests run on Linux, Windows and macOS.

Try it:

```
python -m pip install -r requirements.txt
python seti.py find KIC8462852
```

searches a Breakthrough Listen observation of KIC 8462852, Tabby's star. The
[quick starts](https://github.com/Ryan-Clinton/SignalSearchYoke#quick-start) also work the eclipsing-binary report out
again from its Zenodo deposit.

### What comes next

The work is planned in the open: [the register of work](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/next-work.md)
says what is being done, what is waiting and why. Coming: the eclipsing-binary report's correction, the 2027 eclipses,
a one-beam test for Parkes' recordings that passes its measurement, and the stars the fading-star search has not yet explained.

## Keeping the counts current

The counts above are copied, dated, from status.md: the site has no copy of the records to work them out from. When the
records change (`tools/status.py` writes status.md again, and `tests/test_status_current.py` fails until it does), this
project's session:

1. runs `python tools/status.py` and reads the new counts from status.md: the stars graded (the "all" row of the first
   table, both columns), those firmly explained (seen to repeat, and eclipses in TESS), those not explained, and those
   measured once (single.json);
2. puts them, with status.md's date, in "Where the star search stands" here, and commits it;
3. sends the new section to the ryanclinton.uk project's session, which puts it on the page as sent, never typing a
   number of its own;
4. checks the live page against this document.

Nothing on the page changes between those steps, and a count on the page is always the one of the date beside it.
