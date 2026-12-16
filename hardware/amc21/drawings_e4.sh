#!/bin/sh
# Schematic PDF and assembly drawings for E.4 (KiCad 9 in the /opt/q chroot; run after post_e4.sh). Outputs next to this script:
#   amc21_e4_schematic.pdf, amc21_e4_assembly_top.pdf (F.Fab + F.SilkS + outline), amc21_e4_assembly_bottom.pdf (B.Fab + B.SilkS,
#   mirrored = as seen from the bottom), amc21_e4_copper.pdf (one page per copper layer).
set -e; cd "$(dirname "$0")"; W=/opt/q/work/e4
cp amc21_e4.kicad_sch amc21_e4.kicad_sym amc21_e4.kicad_pro sym-lib-table $W/
K="chroot /opt/q kicad-cli"
$K sch export pdf -o /work/e4/amc21_e4_schematic.pdf /work/e4/amc21_e4.kicad_sch
$K pcb export pdf --layers F.Fab,F.SilkS,Edge.Cuts -o /work/e4/amc21_e4_assembly_top.pdf /work/e4/amc21_e4.kicad_pcb
$K pcb export pdf --layers B.Fab,B.SilkS,Edge.Cuts --mirror -o /work/e4/amc21_e4_assembly_bottom.pdf /work/e4/amc21_e4.kicad_pcb
for l in F.Cu In1.Cu In2.Cu B.Cu; do $K pcb export pdf --layers $l,Edge.Cuts -o /work/e4/cu_$l.pdf /work/e4/amc21_e4.kicad_pcb; done
cp $W/amc21_e4_schematic.pdf $W/amc21_e4_assembly_top.pdf $W/amc21_e4_assembly_bottom.pdf .
python3 - <<'P'
from pypdf import PdfWriter, PdfReader
w = PdfWriter()
for l in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"):
    for p in PdfReader(f"/opt/q/work/e4/cu_{l}.pdf").pages: w.add_page(p)
w.write("amc21_e4_copper.pdf")
P
# No Gerber or drill files are produced: fabrication is not authorised (docs/amc21-revE4-readiness.md).
