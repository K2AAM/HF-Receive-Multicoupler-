#!/bin/sh
# Package the E.4 prototype release candidate (design files, sources, reports, documents). NOT a fabrication package: no Gerber or drill
# files. Usage: sh release_e4.sh NAME   -> ../../NAME.zip (refuses to overwrite an existing archive).
set -e; cd "$(dirname "$0")"; R=$(cd ../.. && pwd); N=${1:-amc21-revE4-prototype-rc1}; Z="$R/../$N.zip"
[ -e "$Z" ] && { echo "$Z exists: not overwriting"; exit 1; }
S=$(mktemp -d); D="$S/$N"; mkdir -p "$D/hardware/amc21/img" "$D/sim" "$D/docs"
cp amc21_e4.kicad_pcb amc21_e4.kicad_pro amc21_e4.kicad_sch amc21_e4.kicad_sym amc21_e4.net sym-lib-table fp-lib-table \
   BOM_amc21_e4_REF.csv BOM_amc21_e4_OPT.csv BOM_amc21_e4_options.csv SHOPPING_amc21_e4_prototype.csv \
   amc21_e4_placement.csv amc21_e4_placement_REF.csv amc21_e4_placement_OPT.csv amc21_e4_population.pdf verify_pop_e4.txt \
   amc21_e4_schematic.pdf amc21_e4_assembly_top.pdf amc21_e4_assembly_bottom.pdf amc21_e4_copper.pdf amc21_e4_mechanical.pdf amc21_e4_rf_review.pdf \
   erc_e4_kicad9.rpt drc_e4_kicad9.rpt drc_e4_kicad9_alltests.rpt amc21_e4.drc.rpt leads_e4.json dump9.json review9.json \
   *.py *.sh "$D/hardware/amc21/"
cp -r amc21.pretty amc21_e4_fp.pretty "$D/hardware/amc21/"; cp img/review_e4_*.png "$D/hardware/amc21/img/"
for f in COST_amc21_e4_estimate.csv amc21_e4_dimensioned.pdf amc21_e4_leadform_clampbar.pdf amc21_e4_bench_grounding.pdf audit_fab_e4.json hv_clearance_e4.txt; do [ -e "$f" ] && cp "$f" "$D/hardware/amc21/"; done
RV=review_rc2b; [ -d review_rc2c ] && RV=review_rc2c; [ -d review_rc2d ] && RV=review_rc2d; [ -d $RV ] && cp -r $RV "$D/hardware/amc21/"
for f in pcb_rc2c.py rfgeo_e4.py review_export_e4.sh hv_clearance_e4.txt stackup_rc2d.py fix_gbrjob_e4.py STACKUP_AND_LAYER_ORDER.txt procurement_e4.py PROCUREMENT_amc21_e4_staged.csv; do [ -e "$f" ] && cp "$f" "$D/hardware/amc21/"; done
[ -d ../schematics_oldstyle ] && { mkdir -p "$D/hardware/schematics_oldstyle"; cp ../schematics_oldstyle/*.py ../schematics_oldstyle/*.pdf "$D/hardware/schematics_oldstyle/"; }
cp -r ../../sim/tmc "$D/sim/"; cp ../../docs/amc21-revE4-*.md "$D/docs/"
GIT=$(git -C "$R" rev-parse HEAD 2>/dev/null || echo unknown)
{ echo "AMC-21 rev E.4 - controlled engineering prototype RELEASE CANDIDATE ($N)"
  echo "Source commit: $GIT"; echo "Packaged: $(date -u +%Y-%m-%dT%H:%MZ)"; echo
  echo "STATUS: fabrication NOT authorised. Nothing in this package has been built or measured; every performance figure is a simulation."
  if [ -d $RV ]; then echo "Review-only Gerber / Excellon / IPC-D-356 files are in hardware/amc21/$RV/gerbers_REVIEW_ONLY_NOT_RELEASED: NOT RELEASED, for inspection and quotation only."; else echo "No Gerber or drill files are included."; fi
  echo "Open items: docs/amc21-revE4-readiness.md."; echo
  echo "Start with: docs/amc21-revE4-rc2d.md (final pre-fabrication audit and staged procurement), docs/amc21-revE4-rc2c.md (rc2c change record and fabrication blockers), docs/amc21-revE4-rc2b-final-prep.md (rc2b readiness report), docs/amc21-revE4-prototype-rc2.md (package index, changes from rc1, procedures, shopping list), docs/amc21-revE4-as-built.md (build), docs/amc21-revE4-commissioning.md, docs/amc21-revE4-readiness.md,"
  echo "docs/amc21-revE4-reproduce.md (tools, versions, steps). KiCad 9.0.3 opens hardware/amc21/amc21_e4.kicad_pro;"
  echo "every footprint used is in hardware/amc21/amc21_e4_fp.pretty (copied from the KiCad 9.0.3 library) or amc21.pretty."; echo
  echo "SHA-256:"; cd "$D" && find . -type f ! -name MANIFEST.txt | sort | xargs sha256sum; } > "$D/MANIFEST.txt"
(cd "$S" && zip -qr "$Z" "$N"); rm -rf "$S"; ls -la "$Z"
