#!/bin/bash
# Full pipeline for one board: placement -> DSN -> Freerouting (two passes) -> pours -> DRC.   Usage: ./route.sh fe|card|single
# Needs KiCad 7 python (/usr/bin/python3 with pcbnew), Java, xvfb-run and FREEROUTING=/path/to/freerouting-1.9.0.jar
set -e
cd "$(dirname "$0")"; W=$1; case $W in fe) N=amc21_frontend;; card) N=amc21_card;; single) N=amc21_single;; charb) N=amc21_charb;; esac; T=/tmp/route_$W; mkdir -p $T
export KICAD7_FOOTPRINT_DIR=/usr/share/kicad/footprints
PY=/usr/bin/python3; FR=${FREEROUTING:-/home/claude/tools/freerouting.jar}
$PY layout.py $W check
$PY layout.py $W build $T/placed.kicad_pcb
$PY layout.py $W dsn $T/placed.kicad_pcb $T/a.dsn
$PY layout.py $W fixdsn $T/a.dsn $T/b.dsn
# pass 1: B.Cu declared a plane, so signals go on F.Cu and the bottom ground plane stays whole
$PY layout.py $W planeB $T/b.dsn $T/p1.dsn
rm -f $T/p1.ses $T/final.ses
xvfb-run -a java -jar $FR -de $T/p1.dsn -do $T/p1.ses -mp 30 -inc gnd > $T/fr.log 2>&1 || true
test -f $T/p1.ses
# pass 2: pass-1 wiring locked; B.Cu allowed only for what F.Cu could not complete
$PY layout.py $W lock $T/placed.kicad_pcb $T/p1.ses $T/p1.kicad_pcb $T/p2.dsn
$PY layout.py $W fixdsn $T/p2.dsn $T/p2r.dsn
xvfb-run -a java -jar $FR -de $T/p2r.dsn -do $T/final.ses -mp 10 -inc gnd >> $T/fr.log 2>&1 || true
test -f $T/final.ses
$PY layout.py $W finish $T/p1.kicad_pcb $T/final.ses $N.kicad_pcb
$PY stitch.py $W $N.kicad_pcb | tail -1
$PY silk_fix.py $N.kicad_pcb | tail -3
$PY layout.py $W drc $N.kicad_pcb $N.drc.rpt
