#!/bin/sh
# rc2c / rc2d review package (REVIEW ONLY - NOT RELEASED): layer plots, drill maps, Gerber / Excellon / IPC-D-356 for inspection and quotation.
# KiCad 9 kicad-cli in the /opt/q chroot, board at /work/e4/amc21_e4.kicad_pcb.  Usage: sh review_export_e4.sh <outdir>
# Refuses to write into an existing directory (each revision gets its own folder; review_rc2b is kept).
set -e; cd "$(dirname "$0")"; OUT=${1:?outdir}; [ -e "$OUT" ] && { echo "refusing: $OUT exists"; exit 1; }
W=/work/e4/rv; Q=/opt/q$W; K="chroot /opt/q kicad-cli"; B=/work/e4/amc21_e4.kicad_pcb
rm -rf $Q; mkdir -p $Q/gerbers $Q/plots
for L in F.Cu In1.Cu In2.Cu B.Cu F.Mask B.Mask F.Silkscreen B.Silkscreen; do
  M=""; case $L in B.*) M="--mirror";; esac
  $K pcb export pdf --layers $L,Edge.Cuts $M --include-border-title -o $W/plots/plot_$(echo $L | tr . _).pdf $B >/dev/null
done
$K pcb export gerbers -o $W/gerbers/ --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $B >/dev/null
$K pcb export drill --format excellon --excellon-separate-th --generate-map --map-format pdf -o $W/gerbers/ $B >/dev/null
$K pcb export ipcd356 -o $W/gerbers/amc21_e4.d356 $B >/dev/null
python3 fix_gbrjob_e4.py $Q/gerbers        # rc2d: job-file copper numbering checked against each Gerber header; stackup marked
cp STACKUP_AND_LAYER_ORDER.txt $Q/gerbers/
mkdir -p "$OUT/plots" "$OUT/gerbers_REVIEW_ONLY_NOT_RELEASED"
cp $Q/plots/*.pdf "$OUT/plots/"; cp $Q/gerbers/*-drl_map.pdf "$OUT/plots/"; cp $Q/gerbers/* "$OUT/gerbers_REVIEW_ONLY_NOT_RELEASED/"; rm -f "$OUT/gerbers_REVIEW_ONLY_NOT_RELEASED/"*-drl_map.pdf
cp amc21_e4_dimensioned.pdf amc21_e4_leadform_clampbar.pdf amc21_e4_bench_grounding.pdf amc21_e4_assembly_top.pdf amc21_e4_assembly_bottom.pdf amc21_e4_population.pdf amc21_e4_schematic.pdf "$OUT/plots/"
cp ../schematics_oldstyle/AMC21_E4_rc2c_REF_schematic_oldstyle.pdf ../schematics_oldstyle/AMC21_E4_rc2c_OPT_schematic_oldstyle.pdf ../../docs/amc21-revE4-jlcpcb-config.md "$OUT/plots/"
cp BOM_amc21_e4_REF.csv BOM_amc21_e4_OPT.csv BOM_amc21_e4_options.csv SHOPPING_amc21_e4_prototype.csv COST_amc21_e4_estimate.csv "$OUT/"
echo "wrote $OUT"; ls "$OUT/gerbers_REVIEW_ONLY_NOT_RELEASED"
