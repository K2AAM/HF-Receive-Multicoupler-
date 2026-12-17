"""rc2c board edit (KiCad 9 python), the only copper change since rc1, made on the owner's instruction (2026-12-17 review):
  F601: RXEF250 footprint corrected (published 20.8 mm disc, 10.15 mm lead spacing; the rc1-rc2b footprint had 5.1 mm pitch) and the part
        moved into the free strip between J601 and D603 (plan-view clear of every courtyard); AC1 / ACF re-joined on In2.Cu (1.5 mm).
  L601: Bourns 5800-330-RC (7.0 x 17.8 mm axial, vertical, P7.62) replaces the 0.5 A SMCC; pad 1 stays where it was, pad 2 moves 5.08 mm
        towards pad 1; the VM In2.Cu track start follows pad 2.
Zones are refilled.  Nothing else is touched.   Usage: chroot /opt/q python3 /work/e4c/pcb_rc2c.py /work/e4c/amc21_e4.kicad_pcb /work/e4c/amc21.pretty"""
import pcbnew, sys
B, LIB = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(B); mm = pcbnew.FromMM
OLD = {f.GetReference(): f for f in b.GetFootprints() if f.GetReference() in ("F601", "L601")}   # KiCad 9 swig: take references before loading library footprints
FP = {n: pcbnew.FootprintLoad(LIB, n) for n in ("Fuse_Littelfuse_RXEF250_D20.8mm_W3.0mm_P10.16mm", "L_Axial_L17.8mm_D7.0mm_P7.62mm_Vertical_Bourns_5800")}   # and load them before the board is edited
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
def swap(ref, name, pos, rot=0.0):
    old = OLD[ref]; new = FP[name]
    new.SetFPIDAsString("amc21:" + name)
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    new.SetReference(old.GetReference()); new.SetValue(old.GetValue())
    for f in old.GetFields():
        if f.GetName() not in ("Reference", "Value", "Footprint"):
            new.SetField(f.GetName(), f.GetText()); g = new.GetFieldByName(f.GetName())
            g.SetVisible(f.IsVisible()); g.SetLayer(f.GetLayer())            # keep the board's convention (MPN etc. hidden), not SetField's visible-on-silk default
    new.SetAttributes(old.GetAttributes()); new.SetDNP(old.IsDNP()) if hasattr(new, "SetDNP") else None
    b.Remove(old); b.Add(new); new.SetPosition(V(*pos)); new.SetOrientationDegrees(rot)
    for p in new.Pads(): p.SetNet(nets[p.GetNumber()])
    return new
def near(a, x, y, tol=0.05): return abs(a.x - mm(x)) < mm(tol) and abs(a.y - mm(y)) < mm(tol)
def seg(net, x1, y1, x2, y2, w, layer):
    t = pcbnew.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(mm(w)); t.SetLayer(layer)
    t.SetNet(b.FindNet(net)); b.Add(t)
# --- F601 ---
rm = []
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_VIA": continue
    n = t.GetNetname()
    if n == "/AC1" and t.GetLayer() == pcbnew.In2_Cu and min(t.GetStart().x, t.GetEnd().x) >= mm(268.0) and max(t.GetStart().x, t.GetEnd().x) <= mm(278.3): rm.append(t)
    if n == "/ACF" and t.GetLayer() == pcbnew.In2_Cu and (near(t.GetStart(), 283.28, 44.75) or near(t.GetEnd(), 283.28, 44.75)): rm.append(t)
for t in rm: b.Remove(t)
print("removed", len(rm), "AC1/ACF segments")
f601 = swap("F601", "Fuse_Littelfuse_RXEF250_D20.8mm_W3.0mm_P10.16mm", (267.52, 48.2))
f601.Reference().SetPosition(V(272.6, 48.2))      # inside the body outline, clear of the J601 pads' mask
seg("/AC1", 268.55, 44.55, 267.52, 48.2, 1.5, pcbnew.In2_Cu)          # J601 pin 1 -> F601 pin 1
seg("/ACF", 277.68, 48.2, 284.09, 48.2, 1.5, pcbnew.In2_Cu)           # F601 pin 2 -> existing ACF run (D603 pin 2 / D601 pin 1)
# --- L601 ---
swap("L601", "L_Axial_L17.8mm_D7.0mm_P7.62mm_Vertical_Bourns_5800", (285.77, 126.07))
n = 0
for t in b.GetTracks():
    if t.GetClass() != "PCB_VIA" and t.GetNetname() == "/VM" and t.GetLayer() == pcbnew.In2_Cu:
        if near(t.GetStart(), 298.47, 126.07): t.SetStart(V(293.39, 126.07)); n += 1
        elif near(t.GetEnd(), 298.47, 126.07): t.SetEnd(V(293.39, 126.07)); n += 1
print("VM segments moved", n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(B); print("saved", B)
