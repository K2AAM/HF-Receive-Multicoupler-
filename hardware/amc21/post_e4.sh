#!/bin/bash
# Post-routing steps for the E.4 board (run after route4.sh): remove sub-0.12 mm stubs from the session import, move silkscreen off pads
# (KiCad 7), then in KiCad 9: refresh every footprint from the KiCad 9 libraries keeping nets and positions, apply schematic values / DNP /
# net names, give starved thermal pads a solid connection, refill, DRC with schematic parity.
set -e; cd "$(dirname "$0")"; PY=/usr/bin/python3; W=/opt/q/work/e4
$PY - <<'EOF'
import pcbnew
b = pcbnew.LoadBoard("amc21_e4.kicad_pcb"); n = 0
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetLength() < pcbnew.FromMM(0.12): b.Remove(t); n += 1
b.Save("amc21_e4.kicad_pcb"); print("short stubs removed:", n)
EOF
$PY stitch4.py amc21_e4.kicad_pcb | tail -2
$PY silk_fix.py amc21_e4.kicad_pcb > /tmp/route_e4/silk.log 2>&1 || true
$PY check_pcb.py amc21_e4 | tail -2
python3 -c "import json, design_e4 as d; json.dump({p['ref']: {'value': p['value'], 'dnp': p['dnp']} for p in d.D.P}, open('$W/parts.json', 'w'))"
mkdir -p $W; cp amc21_e4.kicad_pcb amc21_e4.kicad_pro amc21_e4.kicad_sch amc21_e4.kicad_sym amc21_e4.net sym-lib-table refresh_fp9.py refresh_fp9b.py $W/; rm -rf $W/amc21.pretty $W/starved.txt; cp -r amc21.pretty $W/
cp $W/amc21_e4.kicad_pcb $W/k7.kicad_pcb
for pass in 1 2; do
  cp $W/k7.kicad_pcb $W/amc21_e4.kicad_pcb
  chroot /opt/q bash -c "cd /work/e4 && python3 refresh_fp9.py /work/e4/amc21_e4.kicad_pcb /work/e4/amc21_e4.kicad_pcb && python3 refresh_fp9b.py /work/e4/amc21_e4.kicad_pcb /work/e4/amc21_e4.kicad_pcb" 2>&1 | grep -v "memory leak"
  chroot /opt/q kicad-cli pcb drc --severity-all --schematic-parity -o /work/e4/drc9.rpt /work/e4/amc21_e4.kicad_pcb > /dev/null 2>&1 || true
  grep -A3 "^\[starved_thermal\]" $W/drc9.rpt | grep -oE "pad [0-9A-Za-z]+ \[[^]]*\] of [A-Z0-9]+" | awk '{print $NF, $2}' | sort -u > $W/starved.new || true
  [ -s $W/starved.new ] || break
  cat $W/starved.new >> $W/starved.txt; sort -u -o $W/starved.txt $W/starved.txt
done
sed -i 's/^\t(paper "A4")/\t(paper "A3")/' $W/amc21_e4.kicad_pcb   # the 300 x 216 mm board does not fit an A4 drawing sheet
chroot /opt/q kicad-cli pcb drc --severity-all --schematic-parity -o /work/e4/drc9.rpt /work/e4/amc21_e4.kicad_pcb > /dev/null 2>&1 || true
cp $W/amc21_e4.kicad_pcb amc21_e4.kicad_pcb; cp $W/drc9.rpt drc_e4_kicad9.rpt
grep -E "Found" drc_e4_kicad9.rpt; grep -oE "^\[[a-z_]+\]" drc_e4_kicad9.rpt | sort | uniq -c
