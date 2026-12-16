"""Remove copper that leads nowhere: on each named net, build the contact graph of tracks, vias and pads (geometric overlap on a shared
copper layer) and delete, one at a time, every track or via whose removal leaves the pads exactly as connected as before (dead ends, blobs of
overlapping stubs, duplicate parallel paths). The order tries inner-layer, then bottom, then via, then top copper first, shortest first, so
the top-layer RF paths are the ones kept. Pads are never removed, so every path
between pads survives and only dead-end branches (and loops of copper hanging off a single point) go.
Usage: /usr/bin/python3 prune.py in.kicad_pcb out.kicad_pcb NET[,NET...]    (KiCad 7 python with shapely)"""
import sys, pcbnew
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
b = pcbnew.LoadBoard(sys.argv[1]); nets = set(sys.argv[3].split(",")); mm = lambda v: v / 1e6
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
def lset(it):
    if it.GetClass() == "PCB_VIA": return set(CU)
    if it.GetClass() == "PAD": return {l for l in CU if it.IsOnLayer(l)}
    return {it.GetLayer()}
def shape(it):
    if it.GetClass() == "PCB_VIA": return Point(mm(it.GetPosition().x), mm(it.GetPosition().y)).buffer(mm(it.GetWidth()) / 2)
    if it.GetClass() == "PAD":
        poly = it.GetEffectivePolygon(); o = poly.Outline(0)
        from shapely.geometry import Polygon
        return Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())]).buffer(0.001)
    return LineString([(mm(it.GetStart().x), mm(it.GetStart().y)), (mm(it.GetEnd().x), mm(it.GetEnd().y))]).buffer(mm(it.GetWidth()) / 2)
def anchors(it):   # KiCad joins items where an anchor (track end, via / pad centre) lies inside the other item's copper
    if it.GetClass() in ("PCB_VIA", "PAD"): return [Point(mm(it.GetPosition().x), mm(it.GetPosition().y))]
    return [Point(mm(it.GetStart().x), mm(it.GetStart().y)), Point(mm(it.GetEnd().x), mm(it.GetEnd().y))]
removed = 0
bynet = {}
for t in b.GetTracks():
    n = t.GetNetname().lstrip("/")
    if n in nets: bynet.setdefault(n, []).append(t)
pads = {}
for f in b.GetFootprints():
    for p in f.Pads():
        n = p.GetNetname().lstrip("/")
        if n in nets: pads.setdefault(n, []).append(p)
for n, its in bynet.items():
    items = its + pads.get(n, []); S = [shape(i) for i in items]; L = [lset(i) for i in items]; tree = STRtree(S); A = [anchors(i) for i in items]
    adj = {k: set() for k in range(len(items))}
    for k in range(len(items)):
        for m in tree.query(S[k]):
            m = int(m)
            if m != k and L[k] & L[m] and S[k].intersects(S[m]) and (any(S[m].contains(a) for a in A[k]) or any(S[k].contains(a) for a in A[m])): adj[k].add(m); adj[m].add(k)
    npad = len(its); alive = set(range(len(items)))
    def parts(al):   # number of pad groups: pads joined through alive copper count as one group
        seen = set(); groups = 0
        for p in range(npad, len(items)):
            if p in seen: continue
            groups += 1; st = [p]; seen.add(p)
            while st:
                u = st.pop()
                for v in adj[u]:
                    if v in al and v not in seen: seen.add(v); st.append(v)
        return groups
    base = parts(alive)
    pref = {pcbnew.In2_Cu: 0, pcbnew.In1_Cu: 0, pcbnew.B_Cu: 1}
    order = sorted(range(npad), key=lambda k: (2 if items[k].GetClass() == "PCB_VIA" else pref.get(items[k].GetLayer(), 3), items[k].GetLength() if items[k].GetClass() != "PCB_VIA" else 0))
    for k in order:   # drop every piece of copper whose removal does not split a pad group: dead ends, blobs, duplicate parallel paths
        alive.discard(k)
        if parts(alive) != base: alive.add(k)
    for k in range(npad):
        if k not in alive: b.Remove(items[k]); removed += 1
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2]); print("pruned", removed)
