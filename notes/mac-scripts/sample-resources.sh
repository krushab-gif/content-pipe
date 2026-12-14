#!/bin/bash
# Samples the lab container's CPU and memory every 10 s into output/resources.csv.
# Started before a run so "what was the maximum CPU" has an answer afterwards.
# Side effect: appends to one CSV file on this Mac. Nothing leaves the machine, nothing else is touched.
export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"
OUT="$HOME/Desktop/irys-pipeline-lab/output/resources.csv"
[ -f "$OUT" ] || echo "at,cpu_pct,mem_used,mem_limit,mem_pct,pids" > "$OUT"
while true; do
  docker stats --no-stream --format '{{.CPUPerc}},{{.MemUsage}},{{.MemPerc}},{{.PIDs}}' irys-pipeline-lab-pipeline-1 2>/dev/null \
    | sed "s|^|$(date -u +%Y-%m-%dT%H:%M:%SZ),|; s|%||g; s| / |,|" >> "$OUT"
  sleep 10
done
