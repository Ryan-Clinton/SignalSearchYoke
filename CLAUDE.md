# Working on SignalSearchYoke

For an agent starting work here. This repository is public: nothing private goes in it (no skyline, no home
paths, no accounts).

## Read first, in this order

1. [docs/architecture.md](docs/architecture.md): the parts, who owns what, and which document is the authority for what.
2. [docs/status.md](docs/status.md): where things stand, written from the records. Run `python tools/status.py`
   (with `--observing` or `SSY_OBSERVING` set to the shared observing folder) to bring it up to date before relying on it;
   it ends with each record's checksum and date, and `tests/test_status_current.py` fails where a record has changed since. A
   star's nights at the telescope are TelescopeYoke's to count; where its verdict is not in the results, the page says "at most".
3. [docs/next-work.md](docs/next-work.md): the register of work. The next step comes from it; keep it current when
   work starts, stops or ends.
4. [docs/stellar-workflow.md](docs/stellar-workflow.md) for any Gaia or TESS work: the steps in order, the
   environments, and the words for how sure a result is.

A record (gaia-fades.md, seti.md, the protocols, the reports) says what was found when; do not take its running counts
as current, and do not rewrite it. Add a dated correction beside what it corrects.

## Rules of the work

- **Evidence.** Every number in a doc or report is read from a record, not typed from memory. Use the words of
  stellar-workflow.md: "consistent with", not "proof"; "not explained" is the end of the searches, not a discovery;
  a joint fit is not an independent test; a star not in the lists searched is not thereby new.
- **Protocols fixed first.** A radio experiment's protocol is committed before its data are read; a failed criterion
  is the result. Step 10's verdict is final. CONTRIBUTING.md says what a change must not move without saying so, for
  the radio search and for the stellar tools.
- **The telescope.** A request in the shared folder (`observing/requests` in the private repository `common`) is a
  suggestion. TelescopeYoke weighs it with its own programmes, and Ryan agrees each night's plan at the start of the
  night. Nothing here schedules anything. When a star's dates change, its request file changes in the same piece of
  work. A good measurement is not a night of usual brightness: status.md counts those by the rule in the folder's README.
- **Publishing.** Reports go on ryanclinton.uk first, then Zenodo; each posting and deposit needs Ryan's go. A correction
  to a published report is prepared without asking, as a new version with a note of what changed, and is reviewed before
  it goes anywhere. Where each version stands is in docs/publishing.md; a DOI counts only when it resolves.
- **Checks.** `ruff check .` and the tests (`python -m unittest discover -s tests`), with `requirements-stellar.txt`
  installed for Gaia and TESS work, or its tests skip. `tests/test_docs_consistency.py` holds the README, CITATION.cff,
  publishing.md and the docs' links to each other; when it fails, fix the docs, not the test.
- **Long runs** go through the job runner (`cj`), not a bare background shell.
