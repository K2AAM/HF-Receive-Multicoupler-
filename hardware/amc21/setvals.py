"""Apply schematic values and MPN fields to the board footprints without touching copper (KiCad 9)."""
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); P = json.load(open(sys.argv[2])); n = 0
for ref, p in P.items():
    f = b.FindFootprintByReference(ref)
    if f is None: continue
    if f.GetValue() != p["value"]: f.SetValue(p["value"]); n += 1; print("value", ref, p["value"])
    if f.HasFieldByName("MPN") and f.GetFieldText("MPN") != p["mpn"]: f.SetField("MPN", p["mpn"]); print("mpn", ref)
b.Save(sys.argv[1]); print("changed values:", n)
