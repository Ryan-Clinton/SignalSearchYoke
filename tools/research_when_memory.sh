#!/bin/bash
# usage: research_when_memory.sh GB COMMAND...
# Waits until WSL has GB of memory available (other projects share it), then runs COMMAND in its place.
need=$1; shift
while :; do
  avail=$(awk '/MemAvailable/{printf "%d", $2/1048576}' /proc/meminfo)
  [ "$avail" -ge "$need" ] && break
  echo "$(date -u +%H:%M:%S) waiting: ${avail} GB available, ${need} needed"
  sleep 120
done
echo "$(date -u +%H:%M:%S) starting: ${avail} GB available"
exec "$@"
