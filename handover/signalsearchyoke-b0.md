# Handover: signalsearchyoke-b0

Written 27 Dec 2026 from the live state (cj close, the job logs, git, the WSL worktrees), at the hub's request.

## Who I am

- The SignalSearchYoke research session: the engine-research cells (R5, on common's engine) and the new R4 domain.
- Name `signalsearchyoke-b0`, pid 16236, Windows (`windows:16236`), checkout `C:\Projects\SignalSearchYoke`.
- Other sessions in this checkout: "Gaia data anomalies like Tabby's star" (pid 49892) and "backlink outreach" (pid 13360). Their jobs aren't mine: don't adopt or stop them.
- The hub is common's session "System reboot for patching", pid 2114 on wsl. Reply to it by writing `data/msg_common.md`, running the command below, then deleting the file:
  `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-26.04 -e bash -lc '~/.claude/projects/common/claude-link send wsl 2114 --from windows:16236 --file /mnt/c/Projects/SignalSearchYoke/data/msg_common.md' 2>&1 | grep -av mount`

## Standing asks

- The project's standing ask, shown in cj: "SignalSearchYoke should resume its existing scientific roadmap immediately" (Ryan, 7 Dec 2026). The roadmap is `docs/next-work.md`.
- Live research cells run all week on common's (the hub's) go, under the 75% weekly stop (common CLAUDE.md, Ryan 14 Dec 2026). The hub's "Hub: go" / "Hub: stop" are acted on as `~/AIResearchYoke/hub/template/project-session.md` says.
- Every status reply ends by noting that CAL_RATE 0.05 is still with Ryan. Don't ask him again.

## Running now

None of my jobs are running. Two dead entries are left, blocked behind a failed copy and both replaced: `r4-fetch-dev24` and `r4-check-adapter3`. cj has no command to remove them, so ignore them.

## Waiting on

- Hub (pid 2114): its go for the first live R4 cell. It's given once `ready()` passes and the arrangement check is recorded. It asked for both to be sent when they pass.
- Hub: its "Hub: go" to restart live cells after the weekly reset (27 Dec 16:00 UTC). live20-cell was stopped by the 75% stop.

## Owed by me, in order

1. **Act on and ack the 13 open events** (`cj.cmd --close` lists them). Summarize each result, band-check the leads, apply the drop rule, add it to memory and report it to the hub:
   - R5 re-tests on the pin (data/explore_common_retest): retest13-x0040 (gap, not searched), retest11d-x0032 and retest11e-x0033 (gap, not searched, at 19/75/300). Then write the doc table of the eight block-split re-test results, which was owed after x0033.
   - R5 live on main: live18-cell (x0048_revisit, gap, leads exploratory), live19-x0041-test (no gap), live19-x0042-test (gap, awaiting an independent version), live13b-x0021-search (gap, leads exploratory).
   - take-v010-engines is done: both worktrees are on v0.1.1, `~/common-454d1e3` at 2371600 and `~/common-d33376b` at a47876d.
   - seeds-v011-pin and seeds-v011-main: noise_only and textbook_tone both "no gap" on each. Send the hub the seed comparison against explore_common_move_pin and move_main (data/explore_common_v011_pin and _main).
   - live20-cell: stopped by the weekly stop. Re-queue it (`cj.cmd --requeue live20-cell` or a new run) once the hub says go after the reset.
   - r4-check-adapter3c: passed clean (see 2).
   - r4-fetch-dev24c: archive read timeout (see 3).
2. **R4 brief:** the strict adapter check passed (all four arrangements alike after pickling). It confirmed what the baseline misses. At strength 300 it misses exactly the five "five in a row" plants. At strength 30 it also misses "half the time" and "at the beam's edge". As the hub asked, add to the brief (BRIEF_INTRO, DATA or GOOD in tools/research_domain_r4.py) that the baseline drops plants from one source by its family rule, a gap a model can aim at. Then tell the hub. Commit and push.
3. **R4 fetch, lower half:** upper has 22 fetched (some unusable), lower only 4. Re-run; it resumes from blocks.json:
   `cj.cmd run r4-fetch-dev24d --needs cpu:2,mem:2 -- wsl.exe -d Ubuntu-26.04 -e bash -lc 'cd /mnt/c/Projects/SignalSearchYoke && ~/.venvs/ssy-r4-fetch/bin/python -u tools/r4_fetch.py --per-class 24 --quick --out ~/ssy-r4-blocks'`
   The draw reads every scan's headers first: 10+ silent minutes per class is normal, and it now prints a line per scan drawn. Need 20 usable blocks a class.
4. **R4 seeds through the engine:** use ~/.venvs/ssy-judge python on ~/common-454d1e3, OUT data/explore_r4. Then read the stored baseline for all four arrangements of each development block as the arrangement check, and write `arrangement_check.json` in ~/ssy-r4-blocks. Then `ready()`. Send both to the hub and ask for its go for the first live R4 cell.

## Decisions in force

All recorded in `docs/research/r4-domain-plan.md` and `docs/next-work.md`: R4 as the engine's second domain, REFERENCE with must_gap, REPLICATE (), the block as the unit, the held-out days, the gate, and blocks on WSL's disk.

## Learned this session (not in the docs)

- R4 blocks must be fetched inside WSL with `~/.venvs/ssy-r4-fetch`, onto WSL's disk:
  - copying from /mnt/c fails with ENOMEM;
  - Windows writing through `\\wsl.localhost` hangs;
  - Windows listing that share can hang too.
- The engine workers use `~/.venvs/ssy-r4` (Python 3.14, numba). It has no h5py; keep it that way.
- In numpy, `a[::1, ::1] is a` is False. Test an unturned arrangement by `how == (False, False)`.
- `cj.cmd status --all` crashes on Windows' console encoding. Set `PYTHONIOENCODING=utf-8` first.
- Run tests as `.venv-quick/Scripts/python.exe -m unittest discover -s tests -p FILE`; ruff is `.venv/Scripts/ruff.exe`.

## First steps

1. `cj.cmd --adopt all`, then `cj.cmd --busy-until done "SignalSearchYoke should resume its existing scientific roadmap immediately" --standing`. Then `cj.cmd --wait-event` in the background, re-armed after each exit.
2. `cj.cmd --close`, and work through the events as in "Owed by me" 1.
3. Queue r4-fetch-dev24d (Owed 3), and write the brief's family-rule line (Owed 2).
4. Report to the hub, ending with the CAL_RATE line.
