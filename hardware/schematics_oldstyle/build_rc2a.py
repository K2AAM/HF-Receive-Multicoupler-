"""Bear's old-style E.4 schematic set, rc2a values, one 4-sheet PDF per assembly:
   AMC21_E4_rc2a_REF_schematic_oldstyle.pdf, AMC21_E4_rc2a_OPT_schematic_oldstyle.pdf.  Drafting only: no circuit change."""
import importlib, os
from pypdf import PdfWriter, PdfReader
import circuits, e4_sheets
for A in ("REF", "OPT"):
    circuits.ASSY = A; e4_sheets.ASSY = A
    e4_sheets.NOTES[3] = f"4. *  = OPTION POSITION, NOT FITTED IN THIS ({A}) ASSEMBLY.  VALUES SHOWN ARE THE {A} VALUES (rc2a BOM)."
    files = []
    for i, fn in enumerate((e4_sheets.sheet1, e4_sheets.sheet2, e4_sheets.sheet3, e4_sheets.sheet4), 1):
        p = f"/tmp/rc2a_{A}_{i}.pdf"; fn(p); files.append(p)
    w = PdfWriter()
    for p in files:
        for pg in PdfReader(p).pages: w.add_page(pg)
    out = f"AMC21_E4_rc2a_{A}_schematic_oldstyle.pdf"; w.write(out); print("wrote", out)
