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
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.1 | [reports/four-eclipsing-pairs-1.1.md](reports/four-eclipsing-pairs-1.1.md) | replaced by 1.2 at the same address | published, doi:10.5281/zenodo.25485507 (21 December 2026) |
| Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN | 1.2 | [reports/four-eclipsing-pairs-1.2.md](reports/four-eclipsing-pairs-1.2.md) (made by `tools/eclipse_report.py make --from` 1.1's deposit, at 5e52912) | live since 22 December 2026, [four-eclipsing-pairs](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/) | published, doi:10.5281/zenodo.25539040 (22 December 2026) |
| A red giant's 15-day eclipse foretold for January 2027: Gaia DR4 469659419765261312 | 1.0 | [reports/giant-january-2027-1.0.md](reports/giant-january-2027-1.0.md) (made by `tools/forecast_note.py make --doi` at 1569ac7; the same as the reviewed draft of 36efc43 but for the commit and DOI) | live since 23 December 2026, [giant-january-2027](https://ryanclinton.uk/astro/signalsearch/giant-january-2027/), its PDF there the same byte for byte | published, doi:10.5281/zenodo.25548218 (23 December 2026) |
| An F star that faded and brightened by a quarter of a magnitude over six years: Gaia DR4 6109325588241559296 | 1.0 | [reports/f-star-swing-1.0.md](reports/f-star-swing-1.0.md) (made by `tools/fstar_note.py make --doi --from` the reviewed draft's frozen files at 3a3b3fa, IRSA not answering; the same as the reviewed draft of 36efc43 but for the commit and DOI) | replaced by 1.1 at the same address, its PDF kept there | published, doi:10.5281/zenodo.25548220 (23 December 2026) |
| An F star that faded and brightened by a quarter of a magnitude over six years: Gaia DR4 6109325588241559296 | 1.1 | [reports/f-star-swing-1.1.md](reports/f-star-swing-1.1.md) (made by `tools/fstar_note.py make --doi --from` 1.0's frozen files at fe89f19, its `check` passing, after the release review's corrections: no plain repeat in the yearly medians rather than none with the orbit, no periodic TESS change of its own rather than no spots, the TESS test's record said to be kept and not worked again, distance from face-on as min(i, 180 − i), Gaia's masses said to rest on models) | live since 23 December 2026, [f-star-swing](https://ryanclinton.uk/astro/signalsearch/f-star-swing/), its PDF there the same byte for byte | published, doi:10.5281/zenodo.25573205 (23 December 2026), a new version of 1.0's record |
| An eclipse every 550 days foretold for June 2027: Gaia DR4 370895959591587712 | 1.0 | [reports/pair-550-days-1.0.md](reports/pair-550-days-1.0.md) (made by `tools/pair550_note.py make --doi` at fe89f19, its `check` passing, after the release review's corrections: Gaia DR3's variability row credited, the chance bound 1.2%, each measurement's survey kept and tabled, the left-out night and the 0.15-mag rule given) | live since 23 December 2026, [pair-550-days](https://ryanclinton.uk/astro/signalsearch/pair-550-days/), its PDF there the same byte for byte | published, doi:10.5281/zenodo.25573236 (23 December 2026) |
| 174 candidate corrections to Gaia DR4 eclipsing-binary periods from TESS photometry | 1.0 | [reports/gaia-periods-1.0.md](reports/gaia-periods-1.0.md) (made by `tools/gaia_period_release.py make --doi` at 55a1f41, its `check` passing, after the release review's corrections: which of P and 2P kept the dips or timed the eclipses, both given for the 55 where both do, one where only 2P does; evidence levels and the pixels not checked said; the dip and eclipse times and sectors in its records; how specific each row's dips are, 6 weak named; catalogue replies checked and periods unavailable apart; licence wording) | live since 23 December 2026, [gaia-periods](https://ryanclinton.uk/astro/signalsearch/gaia-periods/), its PDF there the same byte for byte | published, doi:10.5281/zenodo.25573238 (23 December 2026) |
| 3,592 Gaia DR4 eclipsing-binary candidates absent from VSX: catalogue cross-matches and TESS photometric assessments | 1.0 | [reports/unlisted-pairs-1.0.md](reports/unlisted-pairs-1.0.md) (made by `tools/gaia_unlisted_release.py make --doi` at e6d7f5f, its `check` passing, after the release review's corrections: titled as Gaia's candidates; every catalogue reply checked, all complete; 12 listed with no period kept apart; TESS's own period a candidate dip-recurrence period, exploratory, with its p and scrambles; MAST's sectors checked for doubles, none) | live since 23 December 2026, [unlisted-pairs](https://ryanclinton.uk/astro/signalsearch/unlisted-pairs/), its PDF there the same byte for byte | published, doi:10.5281/zenodo.25573242 (23 December 2026) |
| 3,592 Gaia DR4 eclipsing-binary candidates absent from VSX: catalogue cross-matches and TESS photometric assessments | 1.1 | [reports/unlisted-pairs-1.1.md](reports/unlisted-pairs-1.1.md) (made by `tools/gaia_unlisted_release.py make --draft --from` 1.0's frozen files, at dac5493, its `check` passing: Kostov and others' TESS quadruples (VizieR J/ApJS/259/66) as a tenth catalogue, matched by Gaia id; 2 northern stars listed in it, 2228101077501418240 with Gaia's period; no verdict count changed) | draft, ready for review | none |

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

## What is to be published next

Written 22 December 2026. Results are reported as they become sound, each as small as it can be: a **note** (one star, event or prediction, a few
pages and its data), a **data release** (a table with a short account of how it was made), or a **report** (a full investigation, as the eclipse
report). Each is prepared without asking, made from a clean commit with its data and checksums as the eclipse report is, reviewed, and posted
(the site first, then Zenodo) only on Ryan's go for that piece. A note says what was observed and tested; where nothing explains it, it says so,
and calls nothing a discovery. "Others first" is what was found in the lists searched; a star missing from them is not thereby new.

| Order | Piece | Kind | What is shown | Others first | What this project adds | Left before a draft | Stands |
|---|---|---|---|---|---|---|---|
| 1 | 469659419765261312: a giant's eclipse foretold for 9 to 24 January 2027 | note | eclipses every 904.6 days, about 15 days long and 0.24 mag deep, from Gaia's and ASAS-SN's fades ([telescope-targets.md](telescope-targets.md#8-and-9-two-eclipses-due-in-january-2027)) | not in SIMBAD (20 Dec 2026) or VSX; ATLAS's variables (Heinze and others 2018) list it as "dubious", with no period near this one (read 22 Dec 2026) | the period, the eclipse's shape and the dates, foretold before the eclipse | none: drafted 22 Dec 2026 by `tools/forecast_note.py make --draft`, redrafted after review at 36efc43 (counts split, the two left-out nights kept and refitted, rival periods tried, Gaia's orbits compared), its `check` passed; text in [reports/giant-january-2027-1.0.md](reports/giant-january-2027-1.0.md) | published 23 December 2026, before the eclipse, after the review's "publish promptly after the corrections", on Ryan's go; its DOI is in the table at the top |
| 2 | 6109325588241559296: an F star that swung 0.23 mag over six years | note | faint by 0.11 to 0.15 mag in 2020 and bright by 0.09 to 0.12 in 2026 in all six ASAS-SN g cameras, by a test fixed first its own against 8 like neighbours; no infrared excess; nothing near enough in Gaia ([gaia-everyone.md](gaia-everyone.md#the-southern-sky-the-same-way)) | not in VSX; Maíz Apellániz and others (2023) flag it as variable in Gaia DR3's G, BP and RP from the scatter of its measurements (read 22 Dec 2026; SIMBAD down) | the swing's course over 12 years, tested against its neighbours and the instruments, and its colour | none for a note: drafted 22 Dec 2026 by `tools/fstar_note.py make --draft`, redrafted after review at f618f6c (Gaia's visits through the project's filter, the colour ratio with a resampled range, the neighbours listed, the infrared test worked out again from its frozen exposures, the catalogue row kept), its `check` passed; text in [reports/f-star-swing-1.0.md](reports/f-star-swing-1.0.md). TESS has no quick-look light of it, and no spectrum is known: said as not known | published 23 December 2026, after the review's "publish after these targeted corrections", on Ryan's go; its DOI is in the table at the top; 1.1, with Gaia's orbit and TESS, published the same day after its review's corrections, on Ryan's go |
| 3 | Gaia eclipse periods that TESS corrects | data release | of 175 unlisted pairs whose orbit Gaia fitted from velocities, TESS's dips keep the orbit's period and not the eclipses' for 87 (68 and a further 19 timed); 5 of the 68 near a simple ratio | the stars are not in VSX; of nine catalogues read, only ASAS-SN's has TESS's period, for 3 | a table of each star's Gaia periods, TESS's period and verdict | the table made from the records (23 Dec 2026, `gaia_period_release.py`: the 19 checked for ratios, 3 near one, so 8 of the 87; nine catalogues read, 64 in none, 3 in ASAS-SN's with TESS's period, 20 in ATLAS's with other periods); the release drafted 23 Dec 2026 and widened the same day to both skies, 174 pairs (87 north, 87 south; 168 with TESS's period in no catalogue read; `gaia_period_release.py make --draft`, at 78fe392, its `check` passing), awaiting review, then Ryan's go for the site and Zenodo; SIMBAD when it answers; said as a selected sample, not Gaia's rate | published 23 December 2026 after the release review's corrections, on Ryan's go; its DOI is in the table at the top |
| 4 | 1999901841509457536 | not a note | two pairs in one system, seen at a third of each pair's period | **Kostov and others (2024): TGV-192, pairs of 10.1586 and 10.7140 days**, the reading found first | Gaia's 2016 fade placed in an eclipse; both sets in the star's own pixels | a line in a later report at most | dropped 22 Dec 2026 |
| 5 | 1861222084858776576: a fade outside an eclipsing pair's eclipses | note | its own eclipses every 3.267355 days, 0.06 mag; one fade of 0.12 mag in 2016, deeper in blue, outside them, seen by ASAS-SN in two cameras on the same night, the only one in 11 years | the eclipses: Prša and others (2022), 6.5346855 days, so 3.267 is half; a triple in Tokovinin's catalogue (HD 334191) | the fade placed outside the eclipses and tested against other stars that night | none: the fade is the giant's eclipse of the pair, every 604.2 days, seen again in TESS (2021) and ASAS-SN (2026); found first by Rappaport, Borkovits and others (2023, nine compact triply eclipsing triples), read 23 Dec 2026 ([gaia-fades.md](gaia-fades.md)) | dropped 23 Dec 2026: known; July 2026's eclipse and March 2028's date a line in a later report at most |
| 6 | NGC 957 167: a hot cluster star fading again | note | faint in 2015 to 2016, fading since about August 2026; a B star of about 18,100 K by Gaia DR3; a member of NGC 957 ([telescope-targets.md](telescope-targets.md#10-458026719880692096-a-hot-star-in-ngc-957-fading-now)) | its cluster membership (Hunt and Reffert 2023) | the fades and the tests of them | the fade now: the telescope's measurements once judged good; a spectrum would decide a disc | queued |
| 7 | 370895959591587712: eclipses every 550.07 days | note | five fades in ASAS-SN, Gaia and ZTF on one period ([telescope-targets.md](telescope-targets.md#the-search-of-the-northern-sky)) | in Gaia DR3's list of variables, with no class (read 22 Dec 2026) | the period | the next eclipse's dates (worked out 23 Dec 2026: 20 June 2027, 01:02 UTC ± 5 h; [telescope-targets.md](telescope-targets.md#the-search-of-the-northern-sky)); the note drafted 23 Dec 2026 (`pair550_note.py make --draft`, at 80d6ac3, its `check` passing), awaiting review, then Ryan's go for the site and Zenodo | published 23 December 2026 after the release review's corrections, on Ryan's go; its DOI is in the table at the top |
| 8 | The unlisted eclipsing pairs of the northern and southern skies | data release | 1,694 good eclipsing pairs in the north and 1,898 in the south that VSX does not list ([gaia-everyone.md](gaia-everyone.md)) | read in nine catalogues 23 December 2026 (`gaia_unlisted_catalogues.py`): north 1,694 (152 listed with Gaia's period, 458 with another, 1,084 in none), south 1,898 (116, 201, 1,581) | the list with Gaia's periods, the marks, each star's catalogue verdict and its TESS verdict | drafted 23 December 2026 in publish/drafts/unlisted-pairs by `tools/gaia_unlisted_release.py make --draft`, remade at fa29278 with each star's TESS verdict (`gaia_unlisted_tess.py`, fixed at 1c00536: of 2,827 testable, 1,017 borne out, 1,802 not, 8 not settled), its `check` passing | published 23 December 2026 after the release review's corrections, on Ryan's go; its DOI is in the table at the top; for a 1.1 (23 Dec 2026): Kostov and others' TESS quadruples (J/ApJS/259/66) as a tenth catalogue, 2 of the 3,592 being in it (204904785092921216, 2228101077501418240); drafted 27 Dec 2026, ready for review |

Not yet: 2228172687493835392 (a close pair of ordinary stars as its companion is not ruled out, so no claim of a massive one); 1972169512563266560
(its timing is "possible"); the unexplained short fades as a catalogue (S1 still sorting them).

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

**Version 1.2 (22 December 2026), doi:10.5281/zenodo.25539040:** on Ryan's go after its release review, on the site at the same address on 22 December, its PDF there the same byte for byte; on Zenodo as a new version of 1.1's record (38 files, linked to 1.1, the site page, QLP's DOI and the source at 5e52912), published the same evening; the DOI resolves to the record. Made by `tools/eclipse_report.py make --from data/reproduce/eclipse-1.1/package --doi 10.5281/zenodo.25539040` at commit 5e52912, whose `tools/` is that of b8248fb, which GitHub's run 51133864835 passed on Windows and Linux (the quick start's draft check, at 5e52912 itself); passed by its own `check`, its numbers the same as the draft's. For a later version: add 1.2 to `BEFORE` in `tools/eclipse_report.py` and raise `VERSION`.

- *The 1.2 draft rebuilt from one clean commit (22 December 2026):* the earlier draft named 9c894d4 but was made with code first committed in 4ec5f5b, which `make --draft` allowed. It is now made only from committed `tools/`, and was rebuilt at b8248fbc9b03 with the same numbers (none differs). The quick start's draft check now refuses unless the results name the checked-out `tools/` and record version 1.1's files, each held first to Zenodo's checksum and to 1.1's published `SHA256SUMS.txt`; `check` refuses a package with a file missing, changed or not listed, a source zip of another commit, or tables that are not `results.json`'s; `eclipses.csv` gives the depth's range; the methods give the limits the check holds to. Its run on Windows and Linux: GitHub's run 51133864835, passed.
- *Done in the 1.2 draft:* its limitations say "The author has not observed these stars". Since 20 December 2026 TelescopeYoke has measured one of them, the giant 1983808186729549696, once, outside eclipse; that measurement is not used in the report. The line should say that the report's measurements are all from surveys (Gaia, ASAS-SN, TESS), and that the telescope's own measurements are not used yet.

*Done in 1.1:* it said 47 stars that looked single were not in VSX. It is 46: one, 4269296555707511936,
is there under its DR3 number (found 20 December 2026). The four pairs were looked up in VSX itself again that day and are not in it, so no result changes.
