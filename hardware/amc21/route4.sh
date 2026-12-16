#!/bin/bash
# E.4 four-layer board: placement -> RF nets first with RF rules (rfroute.py, locked) -> DSN (In1.Cu declared a plane) -> Freerouting pass 1 on F.Cu / In2.Cu / B.Cu -> lock -> pass 2 for what is left
# -> GND pours on all four layers -> DRC.   Needs KiCad 7 python, Java, xvfb-run, FREEROUTING jar.
set -e; cd "$(dirname "$0")"; T=/tmp/route_e4; mkdir -p $T; PY=/usr/bin/python3; FR=${FREEROUTING:-/home/claude/tools/freerouting.jar}
export KICAD7_FOOTPRINT_DIR=/usr/share/kicad/footprints
prep() { $PY layout.py single fixdsn $1 $T/x.dsn; sed -i "s/Via\[0-1\]_800:400_um/Via[0-3]_800:400_um/g" $T/x.dsn; $PY layout4.py inner $T/x.dsn $2; }
$PY layout4.py check
$PY layout4.py build $T/built.kicad_pcb
$PY rfroute.py $T/built.kicad_pcb $T/placed.kicad_pcb
$PY layout4.py dsn $T/placed.kicad_pcb $T/a.dsn
prep $T/a.dsn $T/p1.dsn
rm -f $T/p1.ses $T/final.ses
xvfb-run -a java -jar $FR -de $T/p1.dsn -do $T/p1.ses -mp ${PASSES:-40} -inc gnd > $T/fr.log 2>&1 || true
test -f $T/p1.ses
$PY layout.py single lock $T/placed.kicad_pcb $T/p1.ses $T/p1.kicad_pcb $T/p2.dsn
prep $T/p2.dsn $T/p2r.dsn
xvfb-run -a java -jar $FR -de $T/p2r.dsn -do $T/final.ses -mp 60 -inc gnd >> $T/fr.log 2>&1 || true
test -f $T/final.ses
$PY layout4.py finish $T/p1.kicad_pcb $T/final.ses amc21_e4.kicad_pcb
$PY layout4.py drc amc21_e4.kicad_pcb amc21_e4.drc.rpt
