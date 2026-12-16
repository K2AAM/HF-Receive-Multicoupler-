#!/usr/bin/env python3
"""Component placement reference for each assembly (rc2): amc21_e4_placement.csv (KiCad 9 position export, schematic values) is
combined with the REF / OPT population rules of make_bom_e4.py -> amc21_e4_placement_REF.csv / _OPT.csv.
Columns: reference, assembly value, fitted?, footprint, X / Y mm (KiCad board coordinates, Y negative = up), rotation, side."""
import csv, design_e4 as d
from make_bom_e4 import opt_changes, ref_state, natural
P = {p["ref"]: p for p in d.D.P}
pos = list(csv.DictReader(open("amc21_e4_placement.csv")))
for name, fn in (("REF", ref_state), ("OPT", opt_changes)):
    with open(f"amc21_e4_placement_{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Ref", "Value (" + name + ")", "Fitted", "Package", "PosX_mm", "PosY_mm", "Rot_deg", "Side"])
        for r in sorted(pos, key=lambda r: natural(r["Ref"])):
            p = P.get(r["Ref"])
            fit, v = (fn(p)[0], fn(p)[1]) if p else (True, r["Val"])
            w.writerow([r["Ref"], v, "yes" if fit else "NO (leave empty)", r["Package"], r["PosX"], r["PosY"], r["Rot"], r["Side"]])
print("wrote placement for", len(pos), "footprints")
