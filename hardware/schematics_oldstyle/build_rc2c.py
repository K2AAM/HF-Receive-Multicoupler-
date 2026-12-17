"""Bear's old-style E.4 schematic set, rc2c values, one 4-sheet PDF per assembly:
   AMC21_E4_rc2c_REF_schematic_oldstyle.pdf, AMC21_E4_rc2c_OPT_schematic_oldstyle.pdf.  Drafting only.
   rc2c differences from rc2a: OPT R115 / R116 = 47 ohm (22 ohm characterisation option); OPT R602 = 2.0k (REF 2.2k); L601 33 uH 1 A.
   F601 / C601 / C602 part numbers and footprints changed in the BOM only (symbols unchanged)."""
from pypdf import PdfWriter, PdfReader
import circuits, e4_sheets
circuits.REV = e4_sheets.REV = "rc2c"
e4_sheets.BANNER["OPT"] = "OPT ASSEMBLY  —  INITIAL PROTOTYPE, −24 V, 45 mA PER FOLLOWER.  R112 = 220 Ω;  R115 / R116 = 47 Ω;  R602 = 2.0 kΩ."
for A in ("REF", "OPT"):
    circuits.ASSY = A; e4_sheets.ASSY = A
    e4_sheets.NOTES[3] = f"4. *  = OPTION POSITION, NOT FITTED IN THIS ({A}) ASSEMBLY.  VALUES SHOWN ARE THE {A} VALUES (rc2c BOM)."
    files = []
    for i, fn in enumerate((e4_sheets.sheet1, e4_sheets.sheet2, e4_sheets.sheet3, e4_sheets.sheet4), 1):
        p = f"/tmp/rc2c_{A}_{i}.pdf"; fn(p); files.append(p)
    w = PdfWriter()
    for p in files:
        for pg in PdfReader(p).pages: w.add_page(pg)
    out = f"AMC21_E4_rc2c_{A}_schematic_oldstyle.pdf"; w.write(out); print("wrote", out)
