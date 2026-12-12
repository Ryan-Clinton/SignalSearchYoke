#!/bin/bash
# usage: research_when_memory.sh GB[:WORKERS][,GB:WORKERS...] COMMAND...
# Waits until WSL has GB of memory available (other projects share it), then runs COMMAND in its place. With several
# sizes, largest first ("11:3,7:2"), it starts at the first that fits and sets SSY_RESEARCH_WORKERS to its workers.
# Checks every 30 s, and says so every 2 minutes. Just before starting it withholds any lessons written from a cut-off
# result (research_withhold_cut_lessons.py); the run goes ahead if that fails.
sizes=$1; shift; polls=0
while :; do
  avail=$(awk '/MemAvailable/{printf "%d", $2/1048576}' /proc/meminfo)
  for size in ${sizes//,/ }; do
    need=${size%%:*}
    if [ "$avail" -ge "$need" ]; then
      [ "$size" != "$need" ] && export SSY_RESEARCH_WORKERS=${size#*:}
      echo "$(date -u +%H:%M:%S) starting: ${avail} GB available${SSY_RESEARCH_WORKERS:+, $SSY_RESEARCH_WORKERS workers}"
      if [ -n "$SSY_RESEARCH_OUT" ]; then
        ~/.venvs/ssy-judge/bin/python "$(dirname "$0")/research_withhold_cut_lessons.py" "$SSY_RESEARCH_OUT" \
          ~/common-d33376b/research || echo "lessons from cut-off results NOT withheld"
      fi
      exec "$@"
    fi
  done
  [ $((polls++ % 4)) -eq 0 ] && echo "$(date -u +%H:%M:%S) waiting: ${avail} GB available, ${need} needed"
  sleep 30
done
