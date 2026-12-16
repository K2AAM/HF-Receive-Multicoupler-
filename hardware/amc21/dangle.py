"""Remove track stubs that DRC reports as dangling (one free end). Usage: dangle.py in.pcb in.rpt out.pcb [keepnets]"""
import sys, re, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); keep = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
locs = []
txt = open(sys.argv[2]).read()
for blk in re.split(r"\n(?=\[)", txt):
    if not blk.startswith("[track_dangling"): continue
    m = re.search(r"@\(([\d.]+) mm, ([\d.]+) mm\): Track \[([^\]]*)\] on (\S+), length ([\d.]+) mm", blk)
    if m: locs.append((float(m.group(1)), float(m.group(2)), m.group(3), m.group(4), float(m.group(5))))
VS = []
for blk in re.split(r"\n(?=\[)", txt):
    if not blk.startswith("[via_dangling"): continue
    m = re.search(r"@\(([\d.]+) mm, ([\d.]+) mm\): Via \[([^\]]*)\]", blk)
    if m: VS.append((float(m.group(1)), float(m.group(2)), m.group(3)))
VIAS = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]; vgone = []
for x, y, net in VS:
    for v in VIAS:
        if v.GetNetname() == net and abs(v.GetPosition().x / 1e6 - x) < 0.01 and abs(v.GetPosition().y / 1e6 - y) < 0.01 and v not in vgone: vgone.append(v); break
n = 0; TR = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']; gone = set(); rm = []
for x, y, net, lay, ln in locs:
    if net in keep: continue
    best = None
    for k, t in enumerate(TR):
        if k in gone or t.GetNetname() != net or b.GetLayerName(t.GetLayer()) != lay: continue
        if abs(t.GetLength() / 1e6 - ln) > 0.002: continue
        d = min(abs(p.x / 1e6 - x) + abs(p.y / 1e6 - y) for p in (t.GetStart(), t.GetEnd(), t.GetPosition()))
        if best is None or d < best[0]: best = (d, k)
    if best and best[0] < 0.5: gone.add(best[1]); n += 1
for k in gone: b.Remove(TR[k])
for v in vgone: b.Remove(v)
n += len(vgone); locs += VS
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[3]); print("removed", n, "of", len(locs))
