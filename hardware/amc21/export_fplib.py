"""Copy every footprint used on the finished board into a project-local library amc21_e4_fp.pretty, so the release does not depend on
the KiCad standard library version. The .kicad_mod files are copied byte for byte from the KiCad 9.0.3 library (or amc21.pretty).
Run in the KiCad 9 environment: python3 export_fplib.py amc21_e4.kicad_pcb amc21_e4_fp.pretty"""
import os, sys, shutil, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True); here = os.path.dirname(os.path.abspath(sys.argv[1]))
ids = sorted({(f.GetFPID().GetLibNickname().wx_str(), f.GetFPID().GetLibItemName().wx_str()) for f in b.GetFootprints()})
for lib, name in ids:
    src = os.path.join(here, "amc21.pretty" if lib == "amc21" else f"/usr/share/kicad/footprints/{lib}.pretty", name + ".kicad_mod")
    if not os.path.exists(src): print("MISSING", lib, name); continue
    shutil.copy(src, os.path.join(out, name + ".kicad_mod"))
with open(os.path.join(out, "SOURCES.txt"), "w") as f:
    f.write("Footprint <tab> original library (KiCad 9.0.3 standard library unless 'amc21')\n")
    for lib, name in ids: f.write(f"{name}\t{lib}\n")
print(len(ids), "footprints copied to", out)
