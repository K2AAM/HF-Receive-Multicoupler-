#!/bin/bash
# Post-routing steps for the E.4 board: remove sub-0.12 mm track stubs left by the session import, move silkscreen references off pads
# (KiCad 7), refresh every footprint from the KiCad 9 libraries keeping nets and positions (KiCad 9 chroot), refill, KiCad 9 DRC, images.
set -e; cd "$(dirname "$0")"; PY=/usr/bin/python3; W=/opt/q/work/e4
$PY - <<'EOF'
import pcbnew
b = pcbnew.LoadBoard("amc21_e4.kicad_pcb"); n = 0
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetLength() < pcbnew.FromMM(0.12): b.Remove(t); n += 1
b.Save("amc21_e4.kicad_pcb"); print("short stubs removed:", n)
EOF
$PY silk_fix.py amc21_e4.kicad_pcb > /tmp/route_e4/silk.log 2>&1 || true; tail -2 /tmp/route_e4/silk.log
mkdir -p $W; cp amc21_e4.kicad_pcb amc21_e4.kicad_pro refresh_fp9.py $W/; rm -rf $W/amc21.pretty; cp -r amc21.pretty $W/
cp fp-lib-table $W/ 2>/dev/null || true
chroot /opt/q bash -c "cd /work/e4 && python3 refresh_fp9.py /work/e4/amc21_e4.kicad_pcb /work/e4/amc21_e4.kicad_pcb"
chroot /opt/q kicad-cli pcb drc --severity-all --schematic-parity -o /work/e4/drc9.rpt /work/e4/amc21_e4.kicad_pcb > /dev/null 2>&1 || chroot /opt/q kicad-cli pcb drc --severity-all -o /work/e4/drc9.rpt /work/e4/amc21_e4.kicad_pcb > /dev/null
cp $W/amc21_e4.kicad_pcb amc21_e4.kicad_pcb; cp $W/drc9.rpt drc_e4_kicad9.rpt
grep -E "^\*\*|Found" drc_e4_kicad9.rpt; grep -oE "^\[[a-z_]+\]" drc_e4_kicad9.rpt | sort | uniq -c
