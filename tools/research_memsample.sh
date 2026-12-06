#!/bin/bash
# usage: research_memsample.sh [OUT_TSV] [PATTERN]  (PATTERN: the pinned engine's path, default common-b8ec42f/research)
# Samples every 5 s the summed resident memory of the pinned engine's processes (engine, workers, forked
# children), and the largest single process, until no such process is left. One line a sample.
out=${1:-/mnt/c/Projects/SignalSearchYoke/data/explore_common_small/memory.tsv}
echo -e "utc\tprocesses\ttotal_rss_mb\tlargest_rss_mb" > "$out"
seen=0
while :; do
  pids=$(pgrep -f "${2:-common-b8ec42f/research}/(engine|worker)" || true)   # never this script, whose arguments hold the pattern
  if [ -z "$pids" ]; then
    [ "$seen" = 1 ] && break
    sleep 5; continue
  fi
  seen=1
  # each matching pid and its descendants
  all=$(for p in $pids; do echo $p; pgrep -P $p; for c in $(pgrep -P $p); do pgrep -P $c; done; done | sort -u)
  stats=$(for p in $all; do awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null; done | awk '{s+=$1; if($1>m)m=$1; n++} END{printf "%d\t%.0f\t%.0f", n, s/1024, m/1024}')
  echo -e "$(date -u +%H:%M:%S)\t$stats" >> "$out"
  sleep 5
done
