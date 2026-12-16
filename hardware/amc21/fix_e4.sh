#!/bin/sh
# Post-route connection cleanup for E.4 (run after route4.sh, before post_e4.sh). Every step is a script; nothing is hand-edited.
#  1. fixroute: route the pairs the KiCad 7 DRC reports as unconnected (F.Cu, B.Cu, In2.Cu; 0.25 mm clearance; 0.2 mm tracks at MSOP pins)
#  2. ripnets:  rip up the comparator (U801/U802) area for its nets and re-route them with the GND pins tied to the plane first
#  3. dangle:   remove the track stubs DRC reports as dangling, repeating until none are left, re-checking connectivity each pass
set -e; cd "$(dirname "$0")"; PY=/usr/bin/python3; T=/tmp/route_e4; mkdir -p $T
cp amc21_e4.kicad_pcb $T/w0.kicad_pcb; cp amc21_e4.drc.rpt $T/w0.rpt
for k in 1 2 3; do
  $PY fixroute.py $T/w$((k-1)).kicad_pcb $T/w$((k-1)).rpt $T/w$k.kicad_pcb; $PY layout4.py drc $T/w$k.kicad_pcb $T/w$k.rpt; W=$k
  grep -q unconnected_items $T/w$k.rpt || break
done
$PY -I ripnets.py $T/w$W.kicad_pcb $T/x0.kicad_pcb 122 40 150 49 TRIPN,VTHA,OVSF,VLGF,BP,THR,BH,G7,GATE,VUVR,UVS,GND
$PY layout4.py drc $T/x0.kicad_pcb $T/x0.rpt
PLANEVIA="U801:8,U802:8" FIRST="UVS,VUVR,BH,THR,BP,GATE,OVSF,VTHA,TRIPN" $PY fixroute.py $T/x0.kicad_pcb $T/x0.rpt $T/d0.kicad_pcb
$PY layout4.py drc $T/d0.kicad_pcb $T/d0.rpt
for k in 1 2 3 4 5 6; do
  grep -q track_dangling $T/d$((k-1)).rpt || break
  $PY -I dangle.py $T/d$((k-1)).kicad_pcb $T/d$((k-1)).rpt $T/d$k.kicad_pcb; $PY layout4.py drc $T/d$k.kicad_pcb $T/d$k.rpt; D=$k
  if grep -q unconnected_items $T/d$k.rpt; then echo "stub removal broke a connection: stop"; exit 1; fi
done
cp $T/d$D.kicad_pcb amc21_e4.kicad_pcb; cp $T/d$D.rpt amc21_e4.drc.rpt
# 4. Follower reverse-VBE clamps (D201 ... D502) moved to bottom-side SOD-123 across each 2N3866's base and emitter pins (docs section 33):
#    swap the footprints, delete the copper that served the old DO-35 positions, route the two short joins per diode.
$PY swap_fp.py amc21_e4.kicad_pcb $T/s0.kicad_pcb D201,D202,D301,D302,D401,D402,D501,D502
$PY prune.py $T/s0.kicad_pcb $T/s1.kicad_pcb BO1,BO2,BO3,BO4,BO5,BO6,BO7,BO8,EO1,EO2,EO3,EO4,EO5,EO6,EO7,EO8
$PY layout4.py drc $T/s1.kicad_pcb $T/s1.rpt
$PY fixroute.py $T/s1.kicad_pcb $T/s1.rpt $T/s2.kicad_pcb; $PY layout4.py drc $T/s2.kicad_pcb $T/s2.rpt
if grep -qE "unconnected_items|track_dangling|via_dangling|\[clearance" $T/s2.rpt; then echo "diode re-route incomplete: stop"; exit 1; fi
cp $T/s2.kicad_pcb amc21_e4.kicad_pcb; cp $T/s2.rpt amc21_e4.drc.rpt
# 5. Remove every piece of signal-net copper that joins nothing (dead ends left by the router and by step 4, overlapping grid stubs,
#    duplicate parallel paths); GND is left alone (its pours and stitching are rebuilt by post_e4.sh).
NETS=$($PY -c "import pcbnew; b = pcbnew.LoadBoard('amc21_e4.kicad_pcb'); print(','.join(sorted({t.GetNetname().lstrip('/') for t in b.GetTracks()} - {'GND', ''})))" | tail -1)
$PY prune.py amc21_e4.kicad_pcb $T/pr.kicad_pcb "$NETS"; $PY layout4.py drc $T/pr.kicad_pcb $T/pr.rpt
if grep -qE "unconnected_items|track_dangling|via_dangling|\[clearance" $T/pr.rpt; then echo "pruning broke something: stop"; exit 1; fi
cp $T/pr.kicad_pcb amc21_e4.kicad_pcb; cp $T/pr.rpt amc21_e4.drc.rpt
# 6. RF-node test points TP7-TP10 and the Q101 emitter R-C option R114 / C114 moved beside their nodes (positions now in place_e4.py;
#    found with find_spot.py), orphaned copper pruned, new pads joined.
$PY move_fp.py amc21_e4.kicad_pcb $T/m0.kicad_pcb TP9:196.5:85.5:0 TP10:217.0:85.5:0 TP8:208.7:93.5:0 TP7:199.25:43.0:0 R114:202.06:48.0:0 C114:210.02:44.8:180
$PY prune.py $T/m0.kicad_pcb $T/m1.kicad_pcb "$NETS"; $PY layout4.py drc $T/m1.kicad_pcb $T/m1.rpt
$PY fixroute.py $T/m1.kicad_pcb $T/m1.rpt $T/m2.kicad_pcb; $PY layout4.py drc $T/m2.kicad_pcb $T/m2.rpt
if grep -qE "unconnected_items|track_dangling|via_dangling|\[clearance" $T/m2.rpt; then echo "test-point move incomplete: stop"; exit 1; fi
cp $T/m2.kicad_pcb amc21_e4.kicad_pcb; cp $T/m2.rpt amc21_e4.drc.rpt
