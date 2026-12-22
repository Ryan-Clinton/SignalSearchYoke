# Publishing the findings

Ryan's reports: each citable, with a readable home on his site.

## Where each report stands

Checked 21 December 2026 against the site's pages and Zenodo's public records (`https://zenodo.org/api/records/ID`);
a DOI counts as published only when it resolves. An upload, a reserved DOI or a draft package is not a publication.
`tests/test_docs_consistency.py` holds the README, CITATION.cff and this table to each other.

| Report | Version | Text | On ryanclinton.uk | On Zenodo |
|---|---|---|---|---|
| Comparing radio-signal searches on Breakthrough Listen data | 1.12 | `docs/zenodo/1.12/` | superseded by 1.13 | published, doi:10.5281/zenodo.24577702 |
| Comparing radio-signal searches on Breakthrough Listen data | 1.13 | `docs/zenodo/1.13/` and its Zenodo record | live, [comparing-searches](https://ryanclinton.uk/astro/signalsearch/comparing-searches/) | published, doi:10.5281/zenodo.24709150 |
| Comparing radio-signal searches on Breakthrough Listen data | 1.14 | [report/report.md](report/report.md) | draft, not posted | none |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.0 | in its Zenodo record | replaced by 1.1 at the same address | published, doi:10.5281/zenodo.25430223 |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.1 | [reports/four-eclipsing-pairs-1.1.md](reports/four-eclipsing-pairs-1.1.md) | live since 21 December 2026, [four-eclipsing-pairs](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/) | published, doi:10.5281/zenodo.25485507 (21 December 2026) |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.2 | [reports/four-eclipsing-pairs-1.2.md](reports/four-eclipsing-pairs-1.2.md) (the package in `publish/drafts/four-eclipsing-pairs/`, made by `tools/eclipse_report.py make --from` 1.1's deposit) | draft, not posted: ready for review | no doi yet |

**The commit each published version was made from**, as its Zenodo deposit's source zip names it: radio 1.12 at
5a3de68, 1.13 at f988bf9; eclipse report 1.0 at 0965197, 1.1 at 79a13a0. Each deposit holds the code at that commit
(`SignalSearchYoke-source-COMMIT.zip`), and each commit carries an annotated tag naming its version and DOI
(`radio-v1.12`, `radio-v1.13`, `eclipse-v1.0`, `eclipse-v1.1`, 22 December 2026, on Ryan's go). A version is tagged
when it is published, never as a draft. `python tests/integration_eclipse_reproduce.py [--version 1.0]` downloads an
eclipse report's record and works every number out again with that code (both versions passed, 22 December 2026);
the radio packages, `docs/reproducing-results.md`.

**The radio report's DOIs on the site**, put right 22 December 2026 on Ryan's go: its posted header had never carried
them, so the page cited its own address, had no `citation_doi`, and listed 1.12 and 1.13 without their DOIs (the DOI was
only in the text). The header was posted again with both DOIs and `based_on` naming Breakthrough Listen's archive; the
text, PDFs and version are unchanged. Checked on the live page: "How to cite" gives doi:10.5281/zenodo.24709150,
`citation_doi` is set, and the list of versions gives 1.12's doi:10.5281/zenodo.24577702.

**The site's side**, changed by the ryanclinton.uk project on 22 December 2026 (its commit f09cbce) and checked on the
live pages: the section's front page no longer describes only the radio search, links the repository, docs/README.md and
reproducing-results.md, and folds each report's older versions; each `##` heading of a report has an anchor, and long
reports a contents list; a report's data source (schema.org `isBasedOn`) comes from its header's optional `based_on`,
where every report had been given Breakthrough Listen's archive; each report's header now carries its own (the radio
report's Breakthrough Listen's archive; the eclipse report's Gaia's archive, ASAS-SN and TESS's QLP light curves, its
1.1 header posted again for it on 22 December 2026, text and version unchanged, and checked live). Search Console has the three pages indexed. The
front-page wording in [website-overview.md](website-overview.md) is live too, on Ryan's go (the site's commit 92ebdea). The
section's fourteen research pages ([website-plan.md](website-plan.md); sources in `docs/site/`, as of 270f15a) went live
on 22 December 2026 at ryanclinton.uk/astro/signalsearch/SLUG/, on Ryan's go for the section: each answers 200, is in
the sitemap with its own canonical address and Article metadata, and its figures and links to the section's pages load.

A correction to a published report is prepared without asking, as a new version beside the old with a note of what
changed and whether the conclusions hold, and is reviewed before anything goes on the site or Zenodo. Each deposit
on Zenodo and each posting needs Ryan's go.

**A stellar report, in order** (the eclipse report's tool is `tools/eclipse_report.py`; a new kind of report gets its own
tool on the same pattern before it is written up):

1. The steps it rests on run again from the one that changed ([stellar-workflow.md](stellar-workflow.md#running-steps-again)),
   the stellar tests passing with `requirements-stellar.txt`, and `docs/status.md` written again (`tools/status.py`).
2. Its words checked against [stellar-workflow.md](stellar-workflow.md#how-sure-the-words): "consistent with", not "proof";
   a joint fit not called a test; "not in the lists searched", not "new".
3. The package made (`make`) and passed by `check` (checksums, every number worked out again) and by `against` the version
   before it; what changed listed in the new version's note.
4. Reviewed before it goes anywhere.
5. On Ryan's go, on ryanclinton.uk first; then on Zenodo, uploaded as a draft and published on his go.
6. A DOI is cited (the site, README, CITATION.cff, this table) only once it resolves: `SSY_ONLINE=1 python -m unittest
   discover -s tests -p test_docs_consistency.py` asks doi.org for every DOI this table marks published. A reserved DOI
   is written "reserved, not yet published" wherever it appears, with the page's address as the citation until then.

## The pieces

- **The report.** "Comparing radio-signal searches on Breakthrough Listen
  data". It has a plain summary at the top, then:
  - the question and the method;
  - the results, with their tables, intervals and figures;
  - what they suggest;
  - the limitations, including the 2016 session's failed false-candidate
    limit, stated plainly;
  - data and code availability;
  - references and revisions.

  Every number is read from the project's result records, and so is the
  experiment's definition (signals a block, the strength grid, the drift
  bins, the tolerances, the wrong choices, the pipelines' versions):
  `tools/report.py` refuses to write the report if the per-block records,
  the summary records and the environment as run disagree. The records are not in git (data/ is ignored):
  `tools/evidence.py build` packs the summary records (data/measurements,
  step 10's choice and deviations), the per-block records (data/matched,
  data/curved_pass) and a copy of the hit store, with a manifest of
  hashes, about 240 MB zipped; it is deposited on Zenodo with each version from 1.12
  (1.12 doi:10.5281/zenodo.24577702, 1.13 doi:10.5281/zenodo.24709150),
  so anyone can check a number against its source or make the tables again
  (docs/reproducing-results.md).
  The report is written as Markdown and a PDF. Each version has a number and
  a date, and a revision note says what changed.
- **Zenodo holds each version** from 1.12 (doi:10.5281/zenodo.24577702; 1.13 doi:10.5281/zenodo.24709150).
  The PDF of each version is deposited there with its evidence, which gives it a permanent DOI (and a concept DOI for all
  versions). This is what people cite.
- **The code.** Once the repository is public: a tagged release archived on
  Zenodo with its own DOI, and a CITATION.cff in the repository. The report
  cites both.
- **The data.** Credited as papers using it do:
  - a data availability statement pointing to the Breakthrough Listen Open
    Data Archive;
  - a citation of its data release paper (Lebofsky et al. 2019, PASP 131,
    124505);
  - a code availability statement for the tools used (turboSETI, BLISS,
    blimpy).

  No use of their logo or name as an endorsement.
- **Ryan's accounts.** Zenodo and ORCID are in Ryan's name. Each version goes
  to Zenodo only on his go, because a DOI is permanent.

## The second report: four eclipsing pairs

*Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period*, version 1.0, 19 December 2026:
<https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/>, doi:10.5281/zenodo.25430223, a Zenodo record of its own. `tools/eclipse_report.py make --doi DOI` makes
the whole package from a clean commit, and `check FOLDER` works every number in it out again.

**Version 1.1 (21 December 2026), doi:10.5281/zenodo.25485507:** release review passed (timings worded as within nominal combined errors, as it asked); on Ryan's go, on the site at the same address on 21 December, its PDF there the same byte for byte; on Zenodo as a new version of 1.0's record (38 files, linked to 1.0, the site page and QLP's DOI), uploaded, then published on Ryan's go on 21 December 2026, evening; the DOI resolves to the record. Made by `tools/eclipse_report.py make --doi 10.5281/zenodo.25485507` at commit 79a13a0 and passed by its `check` (checksums, the source zip among them, and every number worked out again) and by `against` the 1.0 package as deposited (every table the same, file for file; results.json the same but for the commit and TESS). For a later version: add 1.1 to `BEFORE` in `tools/eclipse_report.py`. Since the first draft: 46 stars, not 47; each of the 72 eclipses in TESS compared with ASAS-SN's ephemeris by itself (all within 2 errors, the furthest 1.9), apart from the six fitted middles (within 0.6); periods to six places, with each one's gain in precision (2 to 8 times); TESS depths with errors, 519576350012736640's second eclipse the deeper in TESS's band in 4 of the 4 sectors that saw both; TIC numbers; Kostov's and IJspeert's rows frozen in `earlier_catalogues.tsv`; one QLP file a sector, the latest; QLP's DOI and MAST's CC BY 4.0; the source zip made with the package. Its text is in [reports/four-eclipsing-pairs-1.1.md](reports/four-eclipsing-pairs-1.1.md) (its figures shown from the site's copies; the data in its Zenodo record, and in `publish/drafts/four-eclipsing-pairs/` where it was made, not in git). What it changed:

**For version 1.1** (found 20 December 2026; nothing in 1.0's periods is wrong). It says VizieR's lists of variable and double stars were searched at each place, but two searches of TESS by program were missed, and "Known before" should name them: 523649593913651072 and 519576350012736640 are in Kostov and others' list of 900,000 unchecked
stars (2025), and 2198402757348761344 is a candidate in IJspeert and others (2024). (A period of 15.52 days was quoted for it there; its source was not kept, and on 21 December 2026 VizieR's part of the catalogue had no period column and CDS's main server was down, so 1.1 quotes no period of theirs.) TESS's own light curves show every eclipse of the three shorter pairs at the dates foretold, with closer periods, and settle that the shorter eclipse of 519576350012736640 is the deeper one. SIMBAD, down before, has only the giant, with one paper. Kostov's unchecked list says only that a program thought a star might eclipse; it gives no period, so the report credits it as the first to pick the two out, and keeps the periods and timings as its own. TESS's times are put at the Sun's centre of mass for each star, not for the middle of TESS's chip.
 `LICENCES.txt` in it says whose each file is.

## On ryanclinton.uk

The reports appear at `https://ryanclinton.uk/astro/signalsearch/`,
one page each at `/astro/signalsearch/SLUG/`, with a list of
them at the section's front page (set up 19 November 2026; not a subdomain).

Each page carries the report's text and figures, the PDF of each version
(the same files as on Zenodo), its revisions, the commit it was built from,
a "how to cite" line (the DOI when there is one, else the page's address)
and Google Scholar's `citation_*` tags. The site checks every report before
it goes up: figures that run or load nothing, PDFs with no active content,
and no local paths in the text or metadata. How a report is posted to the
site is kept with the site, not here.

**For the next version of the four-eclipsing-pairs report (1.2):** the depth of 519576350012736640's first eclipse as the range its measurements allow (item S16 of [next-work.md](next-work.md): its fit stopped on a shelf of equal misfit where rounding left it), each fit settled the same way on any computer, and what `check --elsewhere` holds to on another.

- *The 1.2 draft rebuilt from one clean commit (22 December 2026):* the earlier draft named 9c894d4 but was made with code first committed in 4ec5f5b, which `make --draft` allowed. It is now made only from committed `tools/`, and was rebuilt at b8248fbc9b03 with the same numbers (none differs). The quick start's draft check now refuses unless the results name the checked-out `tools/` and record version 1.1's files, each held first to Zenodo's checksum and to 1.1's published `SHA256SUMS.txt`; `check` refuses a package with a file missing, changed or not listed, a source zip of another commit, or tables that are not `results.json`'s; `eclipses.csv` gives the depth's range; the methods give the limits the check holds to. Its run on Windows and Linux at that commit: recorded below when done.
- *Done in the 1.2 draft:* its limitations say "The author has not observed these stars". Since 20 December 2026 TelescopeYoke has measured one of them, the giant 1983808186729549696, once, outside eclipse; that measurement is not used in the report. The line should say that the report's measurements are all from surveys (Gaia, ASAS-SN, TESS), and that the telescope's own measurements are not used yet.

*Done in 1.1:* it said 47 stars that looked single were not in VSX. It is 46: one, 4269296555707511936,
is there under its DR3 number (found 20 December 2026). The four pairs were looked up in VSX itself again that day and are not in it, so no result changes.
