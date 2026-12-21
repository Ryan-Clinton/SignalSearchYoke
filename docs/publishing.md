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
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.1 | [drafts/four-eclipsing-pairs-1.1.md](drafts/four-eclipsing-pairs-1.1.md) | live since 21 December 2026, [four-eclipsing-pairs](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/) | **uploaded, not published:** doi:10.5281/zenodo.25485507 is reserved and does not resolve yet, though the site page already cites it. Ryan presses Publish |

A correction to a published report is prepared without asking, as a new version beside the old with a note of what
changed and whether the conclusions hold, and is reviewed before anything goes on the site or Zenodo. Each deposit
on Zenodo and each posting needs Ryan's go.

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

**Version 1.1 (21 December 2026), doi:10.5281/zenodo.25485507:** release review passed (timings worded as within nominal combined errors, as it asked); on Ryan's go, on the site at the same address on 21 December, its PDF there the same byte for byte; on Zenodo as a new version of 1.0's record (38 files, linked to 1.0, the site page and QLP's DOI), uploaded and waiting for Ryan to press Publish (still so on 21 December 2026, evening: the DOI does not resolve). Made by `tools/eclipse_report.py make --doi 10.5281/zenodo.25485507` at commit 79a13a0 and passed by its `check` (checksums, the source zip among them, and every number worked out again) and by `against` the 1.0 package as deposited (every table the same, file for file; results.json the same but for the commit and TESS). For a later version: add 1.1 to `BEFORE` in `tools/eclipse_report.py`. Since the first draft: 46 stars, not 47; each of the 72 eclipses in TESS compared with ASAS-SN's ephemeris by itself (all within 2 errors, the furthest 1.9), apart from the six fitted middles (within 0.6); periods to six places, with each one's gain in precision (2 to 8 times); TESS depths with errors, 519576350012736640's second eclipse the deeper in TESS's band in 4 of the 4 sectors that saw both; TIC numbers; Kostov's and IJspeert's rows frozen in `earlier_catalogues.tsv`; one QLP file a sector, the latest; QLP's DOI and MAST's CC BY 4.0; the source zip made with the package. Its text is in [drafts/four-eclipsing-pairs-1.1.md](drafts/four-eclipsing-pairs-1.1.md) (figures and data in `publish/drafts/four-eclipsing-pairs/`, not in git). What it changed:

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

**For the next version of the four-eclipsing-pairs report (1.2):**

- Its limitations say "The author has not observed these stars". Since 20 December 2026 TelescopeYoke has measured one of them, the giant 1983808186729549696, once, outside eclipse; that measurement is not used in the report. The line should say that the report's measurements are all from surveys (Gaia, ASAS-SN, TESS), and that the telescope's own measurements are not used yet.

*Done in 1.1:* it said 47 stars that looked single were not in VSX. It is 46: one, 4269296555707511936,
is there under its DR3 number (found 20 December 2026). The four pairs were looked up in VSX itself again that day and are not in it, so no result changes.
