# The SignalSearch section of ryanclinton.uk: its overview

The wording of the section's front page (<https://ryanclinton.uk/astro/signalsearch/>), live since 22 December 2026 on
Ryan's go (the site's commit 92ebdea). Until then the page described only the radio search, though since 21 December it
also held the eclipsing-binary report. The site's code is the ryanclinton.uk project's; the wording is this project's,
and a change to it is sent to that project. Every number is read from [status.md](status.md) as `tools/status.py` wrote
it on 22 December 2026, 08:55 UTC, dated on the page, and changed only by sending new wording, never typed anew there.

## Page title and search description

- Title: **SignalSearchYoke: stellar anomalies, eclipsing binaries and radio SETI · Astronomy**
- Description (the site takes 160 characters at most): *Open-source research on Gaia DR4, TESS and ground-survey light
  curves (fading stars, eclipsing binaries) and a radio SETI search of Breakthrough Listen data.*

## Introduction

SignalSearchYoke is an open-source research project, done with AI tools under my direction, that searches public
astronomical data for things that don't fit. It has two halves:

- **Stars that fade.** Gaia DR4's epoch photometry, checked against TESS, ASAS-SN and ZTF: stars that dimmed, graded by
  what explains each fade (an eclipsing binary, a nearby star, a known variable), and the few that nothing explains
  yet. Not explained means the searches so far have run out, not a discovery.
- **Radio SETI.** A search for narrowband signals in Breakthrough Listen's open recordings, with the drift a
  transmitter on a planet would show, and a measured comparison with the standard pipelines turboSETI and BLISS.

The code, the records behind every number, and how to work each published result out again are public:
[the repository](https://github.com/Ryan-Clinton/SignalSearchYoke), [its documentation](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/README.md),
and [how to reproduce the results](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md).
How closely a result comes out again on another computer is said with it: the eclipsing-binary report's versions 1.0
and 1.1 come out exactly only on the computer that made them, and a correction that holds on any computer is being
prepared.

## Published reports

Each with its version, its Zenodo record (data and code at the commit it was made from) and how to cite it, as the site
lists them now. Older versions fold under each report, none removed.

| Report | Latest version | DOI |
|---|---|---|
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period | 1.1, 21 December 2026 | 10.5281/zenodo.25485507 |
| Comparing radio-signal searches on Breakthrough Listen data | 1.13, 1 December 2026 | 10.5281/zenodo.24709150 |

## Where the star search stands

As of 22 December 2026, from the project's records:

- **529 stars** with a fade Gaia saw on more than one measurement have been graded. 262 are firmly explained by
  eclipses seen to repeat, 42 by eclipses in TESS, and the rest provisionally or not at all; **149 are not explained**
  by the searches so far.
- **351 more stars** dimmed on a single Gaia measurement. One measurement can be a fault, so they are kept apart and
  checked against the other surveys first.

A grade says what explains a fade, not whether the star is new to science. The full table, and what each word means,
are in [the status page](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/status.md).

## Follow-up with a telescope

Some of these stars are suggested to [TelescopeYoke](https://github.com/Ryan-Clinton/telescopeyoke), a small telescope
in Northern Ireland run as a separate project, which weighs them with its own programmes. Two eclipses are coming:

- **January 2027**: a very red giant eclipsed every 904.6 days (Gaia DR4 469659419765261312).
- **March 2027**: the giant eclipsed every 4.3 years from the eclipsing-binary report (Gaia DR4 1983808186729549696).

Measurements by other observers of either eclipse would be welcome: the dates, positions and what each observation
needs are in [the telescope targets](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/telescope-targets.md).
What the observations show will be reported here as they come.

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
