#!/bin/bash
# usage: research_until.sh LAST_START END COMMAND...      (times as `date -d` reads them, e.g. "2026-12-13 10:00 UTC")
# Refuses to start COMMAND at or after LAST_START, and ends it at END if it is still going. It runs inside WSL, so it
# ends the engine itself (whose workers die with it), whatever happens to the session or to cj's wsl.exe. The weekly
# stop in common's models.py does not do this: once the week resets it lets the new week's first call through.
last=$(date -d "$1" +%s) || exit 2
end=$(date -d "$2" +%s) || exit 2
shift 2
now=$(date +%s)
if [ "$now" -ge "$last" ] || [ "$now" -ge "$end" ]; then
  echo "$(date -u +%H:%M:%S) not started: past the last start, $(date -u -d "@$last" '+%d %b %H:%M') UTC"
  exit 3
fi
echo "$(date -u +%H:%M:%S) starting; ends by $(date -u -d "@$end" '+%d %b %H:%M') UTC"
exec timeout --kill-after=60 "$((end - now))" "$@"
