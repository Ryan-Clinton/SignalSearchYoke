# Contributing

Issues and pull requests are welcome. This is one person's research
project, so replies may be slow.

## Before a pull request

```
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m unittest discover -s tests -v
```

The tests are offline and take about ten seconds; GitHub runs the same on
every pull request, once a day when something has been pushed since the day before, and by hand from the Actions
tab (Linux on Python 3.11, 3.12 and 3.13, Windows and macOS on 3.12). An ordinary push does not start them.
In that environment the Gaia, TESS and ground-survey tests skip, since their packages are not installed. To run
them, `python -m pip install -r requirements-stellar.txt` first; they take about six minutes on Windows. GitHub's `stellar`
job does, and fails if any of them is skipped. `tests/integration_quickstart.py` runs the README's
quick start against the archive (about 100 MB), and `tests/integration_eclipse_reproduce.py` the stellar one (the
eclipse report worked out again from its Zenodo record, about 20 MB); they are run by hand, or from
the Actions tab (`quick start`) only. `docs/README.md` lists every document in `docs/` by subject: a new document is
added there (`tests/test_docs_consistency.py` checks it). They need no archive access, no turboSETI or BLISS, and nothing in
`data/`.

## Two tiers of checks

| Tier | What | When |
|---|---|---|
| Fast | the offline tests: the search on synthetic looks, the cadence test, records and the store, step 10's freeze, the BLISS port, imports, the evidence package's checks on deliberately broken packages and outputs, provenance noticing a changed config; and `tests/reference_hits.json`, every hit the search gives on one seeded synthetic look with three planted signals | every pull request, and daily when something changed (`offline` job) |
| Stellar | the Gaia, TESS and ground-survey tools on made-up stars and the eclipse report's checks on broken packages, with `requirements-stellar.txt`, none allowed to skip | the same (`stellar` job) |
| Scientific | the measurements on real blocks: planted signals through every pipeline, false candidates under the 19 wrong choices, the matched comparison (docs/reproducing-results.md, level 3); and the tables made again from the evidence package (`tools/evidence.py reproduce`, level 2) | before a change to the search, the cadence test, the checks or the planting is released, and before each version of the report |

The reference hits only say that the search's output moved; the measured
records are the standard. A change meant to move them raises the search's
version and writes the reference again (`python tests/test_reference.py
--write`) in the same commit.

## What a change must not move without saying so

The published results rest on the search, the cadence test, the checks,
the planting and the thresholds. A change to any of them changes what was
measured, so it comes with:

- a new search or checks version (`SEARCH_VERSION` in `seti.py`, `VERSION` in
  `vetting.py`), so older
  results are marked superseded and searched again rather than mixed in;
- the measurement it affects run again, and the result pages regenerated
  from the records, not edited by hand;
- a note in docs/seti.md or docs/comparable.md of what changed and what it
  moved.

Step 10's verdict (config/step10.json) is final; it is not re-run to a
different end.

Tidying, error messages, documentation and new tests need none of this.

## The stellar work: what a change must not move without saying so

The Gaia findings rest on the thresholds and rules of the tools in [docs/stellar-workflow.md](docs/stellar-workflow.md):
what counts as a fade (`gaia_fades.py`), how a period is searched for and accepted (`gaia_fades_period.py` and the
other searches), the grades (`gaia_fades_confidence.py`), what TESS's timing and pixels accept
(`gaia_tess_times.py`, `gaia_tess_pixels.py`), how a star is matched across catalogues and lists (`gaia_known.py`,
`gaia_tess.py`), which measurements are set aside as poor, and how times are put on one scale (BJD in TDB). A change to
any of these comes with:

- the steps below it in the pipeline run again, ending with the grades, the stars it touched forgotten first where
  those steps keep answers (`gaia_forget.py`; [stellar-workflow.md](docs/stellar-workflow.md#running-steps-again)), and
  `python tools/status.py` run, so that [docs/status.md](docs/status.md) and the docs agree with the records
  (`tests/test_status_current.py` fails, where the records are, when the page is older than them);
- a dated note where the finding is (gaia-fades.md, gaia-everyone.md or telescope-targets.md) of what changed, what it
  moved, and which stars changed grade; earlier counts are kept, marked as earlier, not rewritten;
- the validation the step has (made-up fades, shuffled measurements, eclipses put into neighbours) run again where
  the change touches what it validates;
- when a star asked of the telescope moves (a date, a period, an error), its request file in the shared folder
  changed in the same piece of work;
- when a published report's number moves, a new version prepared as [docs/publishing.md](docs/publishing.md) says,
  with the earlier versions kept.

## The long checks

The experiments in docs/reproducing-results.md (sweeps, matched runs,
BLISS) take hours and read gigabytes from Breakthrough Listen's archive.
They are not part of a pull request's checks. Keep requests to the archive
modest: `reading.py` holds at most 8 at a time.
