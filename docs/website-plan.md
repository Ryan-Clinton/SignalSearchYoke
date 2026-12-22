# The SignalSearch section of ryanclinton.uk: structure and pages

Ryan, 22 December 2026: "i want to push this further, the purpose of this is SEO gold for ryanclinton site". The
section (<https://ryanclinton.uk/astro/signalsearch/>) grows from a front page and two reports into a research
section of its own: substantial pages that people searching these subjects land on, cite and link to, each leading
into the repository. This is the plan. Each page's source is written in this repository under `docs/site/`, and the
ryanclinton.uk project's session puts it on the site as sent, as the front page is ([website-overview.md](website-overview.md)).

## What each place is for

| Place | Holds |
|---|---|
| ryanclinton.uk | The research explained: articles, star pages, benchmarks, campaigns. Where people arrive from a search |
| GitHub | The code, the working documents and records, and how to run and check everything |
| Zenodo | Each report version's permanent record, its data and its DOI. Formal citations use these |
| TelescopeYoke | New observations of the stars, night by night |

Each links to the others where it helps the reader: a star page to its records on GitHub, its report's DOI and its
nights at the telescope.

## Structure

The front page stays the hub. Pages sit at `/astro/signalsearch/SLUG/`, beside the two reports, whose addresses do not
change. A flat list, grouped on the front page under its existing sections, rather than eleven folders: a folder
with a single page in it would be a thin page of its own, and the address does not decide how a page is found. A
group gets its own index page once it holds enough pages to need one (the star pages first).

**Five subjects, each with a page that leads it.** No new pages for it: five of the planned pages take the role,
opening with what the subject is and ending with a list of its other pages.

| Subject | Its leading page | Its other pages |
|---|---|---|
| Gaia DR4 and stars that fade | `gaia-dr4-fading-stars` | the three ongoing stars (5, 6, 7), `radio-archive-stars` |
| Eclipsing binaries | `eclipsing-binaries-gaia-dr4` | `tyc-3625-1772-1`, `tess-eclipse-checks`, the published report |
| Radio SETI | `doppler-drift-search` (how the search works) | `turboseti-bliss-comparison`, `injecting-signals`, `radio-interference`, the published report |
| Observing | `observing-2027` | the star pages it names; TelescopeYoke's nights as they come |
| Data and publications | `reproducing-the-research` | both reports, their Zenodo records |

## The rules every page keeps

- A clear purpose: what someone searching for it wants to know, answered from this project's own measurements.
- Every number read from a published report or a dated record, with the record linked; unpublished work called
  ongoing, in the words of [stellar-workflow.md](stellar-workflow.md#how-sure-the-words) ("consistent with", "not
  explained" as the end of the searches so far, a joint fit not an independent test).
- Its own figures where the project has them; never stock pictures.
- Its limits and negative results beside its findings.
- Citations to the published work it rests on, others' as well as this project's, and the DOI of each report it
  draws on.
- Links into the specific GitHub documents and tools behind it, and to the related pages of the section.
- A title and description that say what it is in the words someone would search with (a star's Gaia DR4 number and
  other names, a pipeline's name).
- No page made by a template from a list: a star gets a page when there is a reviewed finding to say about it.
- Citable by itself: its author (Ryan Clinton, independent researcher), the date first published and the date of its
  last change, a stable address, the identifiers and report versions it rests on, "How to cite this page" with the
  address, and the DOIs of those reports. Formal citations of a result still use the report's DOI.
- Data people can use, where the published records hold it: the prediction tables, cross-identifiers, the
  benchmark's counts, each linked to the file in its Zenodo record, with the figures captioned. Nothing unpublished is
  offered as a download.
- A change of substance (a number that moves, a claim withdrawn) is listed at the page's foot with its date, what
  changed and a link to the report version it came from, so whoever cited the old number can see why it moved.

## The pages, in order

| # | Page (working slug) | What it is | Drawn from | State of the research |
|---|---|---|---|---|
| 1 | `tyc-3625-1772-1` | Gaia DR4 1983808186729549696 (TYC 3625-1772-1): a giant eclipsed every 1,556.1 days, next in March 2027; its light curves, orbit, eclipse predictions, what was known, what the telescope sees | the eclipse report 1.1, telescope-targets.md | published |
| 2 | `turboseti-bliss-comparison` | Narrowband search pipelines compared on Breakthrough Listen data: this search, turboSETI and BLISS at matched false-candidate rates, the failed 2016 session and the 2019 one | radio report 1.13, method-comparison.md, method-turboseti.md, method-bliss.md | published |
| 3 | `gaia-dr4-fading-stars` | Finding stars that fade in Gaia DR4's epoch photometry: the funnel, the rules tested by planting fades, the grades, what is and is not explained | gaia-fades.md, stellar-workflow.md, status.md | ongoing |
| 4 | `observing-2027` | The eclipses to watch in 2027: dates, positions, depths, what each observation settles, how other observers can help | telescope-targets.md | predictions from published and ongoing work |
| 5 | `gaia-469659419765261312` | A very red giant eclipsed every 904.6 days: its next eclipse 9 to 24 January 2027, the middle on 17 January | gaia-fades.md, telescope-targets.md | ongoing |
| 6 | `ngc-957-167` | Gaia DR4 458026719880692096 (NGC 957 167): a hot star in NGC 957 faint in 2015 and 2016 and fading again now | gaia-fades.md, telescope-targets.md | ongoing |
| 7 | `gaia-4474736351929729024` | A giant that lost 40% of its light for three weeks in 2017, and Harvard's plates since 1890 | gaia-fades.md | ongoing |
| 8 | `eclipsing-binaries-gaia-dr4` | The eclipsing binaries found from Gaia DR4 fades: the four of the report and those TESS settled since, with how each was confirmed | the eclipse report, gaia-fades.md, telescope-targets.md | published and ongoing |
| 9 | `injecting-signals` | Synthetic signal injection for testing SETI pipelines: planting signals in real recordings, checked against an independent injector (setigen) | radio report 1.13, independent-injection.md, control-injection.md, end-to-end.md | published |
| 10 | `radio-interference` | Radio frequency interference and false candidates: how the ON-OFF test and the checks reject them, the wrong-cadence and real-cadence controls, where they fail | radio report 1.13, control-c.md, leftover-diagnosis.md, method.md | published |
| 11 | `doppler-drift-search` | Searching for Doppler-drifting narrowband signals: the drift sums, shadow hits, the ON-OFF test, and how this differs from turboSETI's tree | method.md, method-originality.md | published method |
| 12 | `tess-eclipse-checks` | Using TESS to check eclipsing binaries found from Gaia fades: timing eclipses, and locating the eclipsed star in TESS's pixels | stellar-workflow.md, gaia-fades.md, the eclipse report | published and ongoing |
| 13 | `radio-archive-stars` | Unusual Gaia stars inside Breakthrough Listen's beams: the census, and the one-beam test for Parkes' 13-beam recordings | gaia-census.md, multibeam.md | ongoing, no star's recording searched yet |
| 14 | `reproducing-the-research` | The evidence behind each report and how to check it: Zenodo packages, source commits and tags, the quick starts | reproducing-results.md, publishing.md, the README | published |

All fourteen are written together. They go live in this order, each when it passes the checks below: first pages
1 to 4 (the giant, the benchmark, the Gaia DR4 search, the 2027 campaign, which January's eclipse makes timely), then
the other stars and the eclipsing binaries, then the method pages, then the radio archive and reproducing pages.
Ongoing research goes on the pages as ongoing, under Ryan's go for this section (22 December 2026: "my go covers
everything", "i want to push this further"). Each is posted through this project's own inbox to the site
(`findings/pages/SLUG/page.md`, its figures as files beside it), and listed on the front page.

## When a page goes live

Checked by this project's session on the live page, with the site's existing tools (no new ones):

- in the sitemap, with its canonical address, and not kept from search engines;
- its title, heading and description the planned ones;
- its structured metadata (author, dates, its subjects, its data sources);
- every figure loads, with alt text and a caption;
- every link resolves, to the section's pages and to GitHub;
- its dates of first publication and last change shown;
- readable at desktop and phone widths, with no sideways scroll.

## Whether it works

The aim is people arriving from searches and going on to the repository, and the work being cited, not a count of
pages. With the site's existing tools (`gsc.py` for Search Console, `ga4.py` for visits; common's scripts), after
30, 60 and 90 days (21 January, 20 February and 22 March 2027): search impressions and visits by page, which star
identifiers people search for, the sites linking in, clicks from the pages to GitHub, and Zenodo's views of the
records. What it shows decides which pages to deepen and which subjects to add.

## As the research goes on

When a piece of work ends, its publishing decision ([publishing.md](publishing.md)) also asks:

- whether a star now has a reviewed finding that earns it a page, or adds to its page;
- which existing page it changes (a benchmark, a method, the campaigns, the counts on the front page);
- whether it gives a dataset worth offering for download;
- which pages and GitHub documents should link to it.

A page is updated with its date of change shown, and a report's numbers on it follow the report's latest version.
