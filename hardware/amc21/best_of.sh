#!/bin/bash
# Freerouting is not deterministic: route N times and keep the board with the lowest score.py figure among runs with no real DRC items and nothing unrouted.
cd "$(dirname "$0")"; N=${1:-3}; best=999999; rm -rf /tmp/cand; mkdir -p /tmp/cand
for i in $(seq 1 $N); do
  ./route.sh single > /tmp/cand/route_$i.log 2>&1 || { echo "run $i failed"; continue; }
  real=$(grep -oE "excluding library-compare notices: [0-9]+" /tmp/cand/route_$i.log | grep -oE "[0-9]+$")
  un=$(grep -oE "Found [0-9]+ unconnected" amc21_single.drc.rpt | grep -oE "[0-9]+")
  sc=$(/usr/bin/python3 score.py | head -1)
  echo "run $i: score $sc, DRC items other than library notices $real, unconnected $un"
  if [ "$real" = "0" ] && [ "$un" = "0" ] && [ "$sc" -lt "$best" ]; then best=$sc; cp amc21_single.kicad_pcb /tmp/cand/best.kicad_pcb; cp amc21_single.drc.rpt /tmp/cand/best.rpt; fi
done
test -f /tmp/cand/best.kicad_pcb && cp /tmp/cand/best.kicad_pcb amc21_single.kicad_pcb && cp /tmp/cand/best.rpt amc21_single.drc.rpt && echo "kept score $best"
