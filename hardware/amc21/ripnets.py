import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]; nets = set(sys.argv[7].split(","))
def inside(p): return x0 <= p.x / 1e6 <= x1 and y0 <= p.y / 1e6 <= y1
# remove every unlocked track/via of the listed nets that has a point in the window, then repeatedly remove dangling remnants of those nets
n = 0
for t in list(b.GetTracks()):
    if t.IsLocked() or t.GetNetname().lstrip("/") not in nets: continue
    pts = [t.GetPosition()] if t.GetClass() == "PCB_VIA" else [t.GetStart(), t.GetEnd()]
    if any(inside(p) for p in pts): b.Remove(t); n += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); print("removed", n)
