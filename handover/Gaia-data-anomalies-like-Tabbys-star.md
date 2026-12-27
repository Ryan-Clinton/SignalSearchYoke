# Handover: Gaia data anomalies like Tabby's star (27 Dec 2026, about 14:30 UT)

## Who I am

The Gaia session of SignalSearchYoke: the search of Gaia DR4 (with ASAS-SN, ZTF, TESS) for stars that do something odd, like
Tabby's star. claude-link name "Gaia data anomalies like Tabby's star", pid 49892, on Windows, checkout `C:\Projects\SignalSearchYoke`.
The radio search, R4 (Parkes) and the research engine (`explore`, cells, retests) belong to the research session, not to this one.
The backlink campaign is its own session (pid 13360).

## Standing asks

- 18 Dec 2026: "do you think we could take a look at the gaia data see if we can find anythinmg weird like tabbys star?" The Gaia
  work is permanent; its plan is the register, `docs/next-work.md`.
- The project's standing busy-until, held by this session: "SignalSearchYoke should resume its existing scientific roadmap
  immediately". Take it again with `cj busy-until done "SignalSearchYoke should resume its existing scientific roadmap immediately" --standing`.
- 21 Dec 2026, on published reports: "actually prepare 1.1 then i will get chatgpt to review it. make thatthe standing rule, you
  prepare it and tell me its reqady for chatgpt review". Posting (the site first, then Zenodo) needs the operator's go for each piece.
- 21 Dec 2026: public astronomy tables are read without asking ("its a table not code and you are asking permission to read it?").
  Say "read the table", never "download".

## Running now

- `20261227-104625-simbad-s25-19-evening-d390ed` (simbad-s25-19-evening): `gaia_known.py --wait=360 all` on the 19 triple
  candidates of S25, given as `id:ra:dec` (from `.jobs/s25_19_places.txt`). It sleeps until about 16:46 UT, so cj calls it
  "stalled"; that is expected. When it ends: read its log (`cj --tail 60 simbad-s25-19-evening`). If SIMBAD answered for any of the
  19, add a dated line after the S25 SIMBAD paragraph in `docs/gaia-fades.md`; if not, a short "still no answer at HH:MM UT".
  Commit, push, ack. Nothing is queued after it.
- `known-s25-19-fourth` shows "blocked: no job simbad-pause". It is dead and harmless; nothing to do.

## Waiting on

- TelescopeYoke's night session (laptop, "Patchy cloud forecast tonight", pid 2044667): none of this project's stars have been
  observed since 21 Dec. 3327364494827054976 stays a candidate for its next plan, which the operator settles each night. Results
  come as files in common `observing/results`, not as messages. Reply address: `claude-link send laptop 2044667 "..."`.
- The ATLAS/TNS question is with the operator: act only on a "Ryan says:" relay. Same for S27.
- The operator has not answered whether the email to Paras went (asked earlier); nothing to do unless asked.

## Owed by me

1. When simbad-s25-19-evening ends: record it as above.
2. S17 (each star's behaviours graded one by one), the step left: **timing changes** of the explained eclipsers (eclipse times
   drifting from the period across Gaia, ASAS-SN, ZTF, TESS). Fix the test in code and commit it before it runs, as the other S17
   steps were (`tools/gaia_behaviours.py`, new mode). Records so far: `fades/behaviours*.json`; results at the end of
   `docs/gaia-fades.md` (27 Dec paragraphs).
3. S25 left: GAMS against DR4; a telescope request for timing 1810190967073902720 (suggestion only, in common
   `observing/requests`, that file alone in its own commit) once SIMBAD answers for it.
4. Other register items in `docs/next-work.md`: S24 (Astromer 2), unlisted-pairs 1.1 with Kostov (prepare, then tell the operator
   "ready for ChatGPT review"), S13 and S14 (telescope-bound).
5. Reminders, by date:
   - 31 Dec 2026: 974684558008130944's deep eclipse about 18:15 UTC, and HD 215323. Tell the operator that day.
   - before 9 Jan 2027: 469659419765261312 (giant eclipse about 9 to 24 January, 0.24 mag).
   - early Feb 2027: 1983808186729549696 (giant eclipse 4 to 20 March 2027).

## Decisions in force

All recorded in the docs or in this session's memory folder (MEMORY.md index), none new today.

## Learned this session

- SIMBAD (every copy) has not answered since 04:10 UT on 27 Dec; Gaia DR4 TAP refused all queries from about 07:50 UT. GAVO's DR3
  (`gaia.dr3lite`) answers but lacks `bp_rp` and `parallax_over_error` (use `phot_bp_mean_mag - phot_rp_mean_mag`,
  `parallax > 5*parallax_error`). Before calling a star odd, `gaia_known.py all` (VizieR, every table) still runs.
- `gaia_known.py` does not expand `@file`; pass stars as arguments (PowerShell: `$a = Get-Content file; ... all @a`), `id:ra:dec`
  to skip the Gaia position lookup.
- ZTF per-star (IRSA) takes 1 to 2 minutes a star now; for thousands use the ZTF DR24 HATS crossmatch (`gaia_ztf_dips.hats_lights`),
  in batches of 150 with dask's synchronous scheduler: unbatched it took 54 GB of a 40 GB PC.
- The 240 files of `gaia_overlap/inject/curves` hold twenty ordinary stars each: read them one `source_id` at a time.
- Fades are found against a star's own scatter, so fade stars are quiet ones: any control of ordinary stars must be matched in
  scatter and brightness (S17 slow step, 27 Dec).
- Environments: `.venv-gaia` (no pandas or lsdb); the sky environment with pandas, astropy, scipy, lsdb, s3fs is
  `%TEMP%\claude\s\139396298582\scratchpad\work\sky\Scripts\python.exe` (the session scratchpad; if it is gone, rebuild from
  `requirements-stellar.txt` plus pandas, lsdb, s3fs).
- Before each commit: `PYTHONPATH=tools PY tools/status.py --observing <common>/observing`, then in `tests`
  `python -m unittest test_docs_consistency test_status test_status_current` (expect "OK (skipped=1)"), and add `docs/status.md`.
  Every `tools/gaia_*.py` mode needs a line in `docs/stellar-workflow.md`.
- cj from Windows: `cj.cmd run NAME --needs cpu:N --why "..." -- CMD`; waits with `cmd //c "cj.cmd --wait NAME"` in the background.

## Others' events in `cj close`

The 33 ended jobs listed under "other sessions" (ssy-cell, retest-x00NN, live18 to live20, r4-*, seeds-v011-*, take-v010-engines)
belong to the research session (sessions 8e5f7965, c2aa7009, 71e4c0b5): its owner is the research session and the hub, not this one.

## First steps

1. `cj adopt all`, then `cj busy-until done "SignalSearchYoke should resume its existing scientific roadmap immediately" --standing`.
2. Arm `cmd //c "cj.cmd --wait simbad-s25-19-evening"` in the background (and `cj --wait-event` while anything runs).
3. `git log --oneline -15` and the end of `docs/gaia-fades.md` to see where S17 stands (last commit ed32103).
4. Write S17's timing-change test, commit it, then run it as a cj job.
