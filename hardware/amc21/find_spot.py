"""Find the nearest legal position for footprints on a routed board (KiCad 7 python): courtyard clear of every other courtyard, and
pads clear (0.3 mm) of other-net copper on every layer they occupy. Usage: find_spot.py board REF:x:y[:rot,rot] ...  (board mm)."""
import sys, math, pcbnew
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from layout import OX, OY
b = pcbnew.LoadBoard(sys.argv[1]); mm = lambda v: v / 1e6
def cy(f):
    c = f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)
    if not c.OutlineCount(): bb = f.GetBoundingBox(False, False); return box(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
    o = c.Outline(0); return Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
def padg(p): o = p.GetEffectivePolygon().Outline(0); return Polygon([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
edge = b.GetBoardEdgesBoundingBox(); EDGE = box(mm(edge.GetLeft()) + 1, mm(edge.GetTop()) + 1, mm(edge.GetRight()) - 1, mm(edge.GetBottom()) - 1)
for spec in sys.argv[2:]:
    ref, x, y, *rr = spec.split(":"); x, y = float(x) + OX, float(y) + OY; rots = [float(r) for r in rr[0].split(",")] if rr else [0.0]
    f = b.FindFootprintByReference(ref)
    others = unary_union([cy(g) for g in b.GetFootprints() if g.GetReference() != ref and g.IsFlipped() == f.IsFlipped()])
    cu = {}
    for t in b.GetTracks():
        g = Point(mm(t.GetPosition().x), mm(t.GetPosition().y)).buffer(mm(t.GetWidth()) / 2) if t.GetClass() == "PCB_VIA" else LineString([(mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))]).buffer(mm(t.GetWidth()) / 2)
        cu.setdefault(t.GetNetname(), []).append((None if t.GetClass() == "PCB_VIA" else t.GetLayer(), g))
    for g in b.GetFootprints():
        if g.GetReference() == ref: continue
        for p in g.Pads(): cu.setdefault(p.GetNetname(), []).append(("pad", padg(p), p))
    best = None
    for r in range(0, 61):
        for k in range(max(1, 8 * r)):
            a = 2 * math.pi * k / max(1, 8 * r); px, py = x + 0.25 * r * math.cos(a), y + 0.25 * r * math.sin(a)
            for rot in rots:
                f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py))); f.SetOrientationDegrees(rot)
                c = cy(f)
                if not EDGE.contains(c) or c.intersects(others): continue
                ok = True
                for p in f.Pads():
                    pg = padg(p).buffer(0.3); pth = p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                    for net, items in cu.items():
                        if net == p.GetNetname(): continue
                        for it in items:
                            lay, g = it[0], it[1]
                            if lay == "pad":
                                if not (pth or it[2].GetAttribute() == pcbnew.PAD_ATTRIB_PTH or any(p.IsOnLayer(l) and it[2].IsOnLayer(l) for l in (pcbnew.F_Cu, pcbnew.B_Cu))): continue
                            elif lay is not None and not (pth or p.IsOnLayer(lay)): continue
                            if pg.intersects(g): ok = False; break
                        if not ok: break
                    if not ok: break
                if ok: best = (round(px - OX, 2), round(py - OY, 2), rot, round(0.25 * r, 2)); break
            if best: break
        if best: break
    print(ref, "->", best)
