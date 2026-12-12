#!/bin/bash
# usage: research_when_memory.sh GB[:WORKERS][,GB:WORKERS...] COMMAND...
# Waits until WSL has GB of memory available (other projects share it), then runs COMMAND in its place. With several
# sizes, largest first ("11:3,7:2"), it starts at the first that fits and sets SSY_RESEARCH_WORKERS to its workers.
# Checks every 30 s, and says so every 2 minutes.
sizes=$1; shift; polls=0
while :; do
  avail=$(awk '/MemAvailable/{printf "%d", $2/1048576}' /proc/meminfo)
  for size in ${sizes//,/ }; do
    need=${size%%:*}
    if [ "$avail" -ge "$need" ]; then
      [ "$size" != "$need" ] && export SSY_RESEARCH_WORKERS=${size#*:}
      echo "$(date -u +%H:%M:%S) starting: ${avail} GB available${SSY_RESEARCH_WORKERS:+, $SSY_RESEARCH_WORKERS workers}"
      exec "$@"
    fi
  done
  [ $((polls++ % 4)) -eq 0 ] && echo "$(date -u +%H:%M:%S) waiting: ${avail} GB available, ${need} needed"
  sleep 30
done
