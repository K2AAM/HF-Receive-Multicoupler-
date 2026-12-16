"""Replace every footprint on the board with the current KiCad 9 library copy (run inside the KiCad 9 chroot: python3 refresh_fp9.py in out).
Keeps position, orientation, side, reference / value text placement, fields and every pad's net (matched by pad number and position).
Then reports any pad whose number or position differs between the old and the new copy, so a library change cannot silently move a pad."""
import sys, os, pcbnew
LIBDIR = "/usr/share/kicad/footprints"; HERE = os.path.dirname(os.path.abspath(sys.argv[1]))
src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src); changed = 0; diffs = []
for old in list(b.GetFootprints()):
    lib, name = old.GetFPID().GetLibNickname().wx_str(), old.GetFPID().GetLibItemName().wx_str()
    path = os.path.join(HERE, "amc21.pretty") if lib == "amc21" else os.path.join(LIBDIR, lib + ".pretty")
    new = pcbnew.FootprintLoad(path, name)
    if new is None: diffs.append((old.GetReference(), "library footprint not found", lib, name)); continue
    new.SetFPID(old.GetFPID()); b.Add(new)
    if old.IsFlipped(): new.Flip(new.GetPosition(), False)
    new.SetOrientation(old.GetOrientation()); new.SetPosition(old.GetPosition())
    new.SetReference(old.GetReference()); new.SetValue(old.GetValue())
    for attr in ("Reference", "Value"):
        o, n = (old.Reference(), new.Reference()) if attr == "Reference" else (old.Value(), new.Value())
        n.SetPosition(o.GetPosition()); n.SetTextAngle(o.GetTextAngle()); n.SetLayer(o.GetLayer()); n.SetVisible(o.IsVisible())
        n.SetTextSize(o.GetTextSize()); n.SetTextThickness(o.GetTextThickness())
    for f in old.GetFields():
        if f.GetName() not in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
            new.SetField(f.GetName(), f.GetText())
    olds = {}
    for p in old.Pads(): olds.setdefault(p.GetNumber(), []).append(p)
    for p in new.Pads():
        cands = olds.get(p.GetNumber(), [])
        if not cands:
            if p.GetNumber(): diffs.append((old.GetReference(), "new pad", p.GetNumber()))
            continue
        q = min(cands, key=lambda c: (c.GetPosition() - p.GetPosition()).EuclideanNorm())
        if (q.GetPosition() - p.GetPosition()).EuclideanNorm() > pcbnew.FromMM(0.01): diffs.append((old.GetReference(), "pad moved", p.GetNumber()))
        p.SetNet(q.GetNet()); p.SetLocalZoneConnection(q.GetLocalZoneConnection())
    # silk on edge connectors was moved to F.Fab in the KiCad 7 build: repeat that
    if any(g.GetLayer() == pcbnew.F_Fab for g in old.GraphicalItems()) and old.GetReference() in ("J1", "J8") or old.GetReference().startswith(("J1", "J2", "J3", "J4")) and "BNC" in name:
        for g in new.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS: g.SetLayer(pcbnew.F_Fab)
    b.Remove(old); changed += 1
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
b.Save(dst)
print("footprints refreshed:", changed); [print("DIFF", *d) for d in diffs]
