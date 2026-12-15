#!/bin/bash
# Everything that follows a routed board: schematic PDF and netlist, rule and connectivity reports, mutation test, track lengths, routing summary,
# BOMs, order files, drawings, fabrication files and images. Usage: ./release.sh E3     (route first with ./best_of.sh 3)
set -e; cd "$(dirname "$0")"; REV=${1:-E3}; export KICAD7_FOOTPRINT_DIR=/usr/share/kicad/footprints; PY=/usr/bin/python3; N=amc21_single
python3 make_sch.py design_single | tail -1
kicad-cli sch export netlist -o $N.net $N.kicad_sch > /dev/null
kicad-cli sch export pdf -o $N.pdf $N.kicad_sch > /dev/null
python3 check.py > check.txt; tail -1 check.txt
python3 mutate.py | tail -1
$PY check_pcb.py > check_pcb.txt; tail -1 check_pcb.txt
$PY layout.py single drc $N.kicad_pcb $N.drc.rpt | tail -4
$PY score.py > routing_summary.txt; head -1 routing_summary.txt
$PY tracelen_e3.py $N.kicad_pcb tracelen_rev$REV.json | tail -2
python3 make_bom.py | tail -1; python3 make_order.py | tail -1; python3 make_costed_bom.py | tail -2; python3 mech.py | tail -1; python3 make_panel.py | tail -1; python3 make_flow.py
$PY fab_out.py $REV | tail -2
