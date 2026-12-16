#!/usr/bin/python3
"""Complete the connections the autorouter left open (KiCad 7 pcbnew python). For every 'unconnected_items' pair in a DRC report, take the
two copper clusters it names (pads, tracks and vias already joined to each item) and route the shortest 45-degree path between them on
F.Cu / B.Cu with the board's clearance (0.25 mm), avoiding every other net's copper. Layer changes at the net's own through-hole pads,
or by a via when both layers are free. Widths: 0.8 mm for supply nets, 0.3 mm otherwise. Tracks are left unlocked so they can be edited.
Usage: fixroute.py board.kicad_pcb drc.rpt out.kicad_pcb"""
import sys, re, heapq, math, numpy as np, pcbnew
from shapely.geometry import Polygon, Point, LineString, box
import layout as L, place_e4 as P
from rfroute import pad_shape, raster, simplify, split_t, G, NX, NY, mm, bxy
CLR = 0.25; VIA_D, VIA_DR = 0.8, 0.4
POWER = {"RNEG", "RNF", "PRE", "QE", "VREG", "VM", "VLIN", "VLOG", "URLY", "VP", "AC1", "AC2", "ACF", "VF", "VIN"} | {f"VML{n}" for n in range(1, 5)} | {f"VMO{n}" for n in range(1, 5)}
def width(net): return 0.8 if net.lstrip("/") in POWER else 0.3
def pairs_from_report(rep):
    out = []
    for blk in open(rep).read().split("\n["):
        if not blk.startswith("unconnected_items"): continue
        items = re.findall(r"@\(([\d.]+) mm, ([\d.]+) mm\): (.*)", blk)
        if len(items) == 2: out.append(items)
    return out
def find_item(b, x, y, desc):
    p = pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    m = re.search(r"pad (\S+) \[[^]]*\] of (\S+)", desc, re.I)
    if m:
        fp = b.FindFootprintByReference(m.group(2))
        for pd in fp.Pads():
            if pd.GetNumber() == m.group(1) and (pd.GetPosition() - p).EuclideanNorm() < pcbnew.FromMM(0.05): return pd
        for pd in fp.Pads():
            if pd.GetNumber() == m.group(1): return pd
    best = None; bd = 1e18
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            d = pcbnew.SEG(t.GetStart(), t.GetEnd()).Distance(p)
        elif t.GetClass() == "PCB_VIA": d = (t.GetPosition() - p).EuclideanNorm()
        else: continue
        if d < bd: bd, best = d, t
    return best if bd < pcbnew.FromMM(0.05) else None
def net_items(b, net):
    """Copper items of a net with shapely geometry per layer (0 = F, 1 = B, 2 = inner)."""
    its = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() != net: continue
            g = pad_shape(pd); ls = set()
            if pd.IsOnLayer(pcbnew.F_Cu): ls.add(0)
            if pd.IsOnLayer(pcbnew.B_Cu): ls.add(1)
            if pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: ls.add(2)
            its.append((pd, g, ls))
    for t in b.GetTracks():
        if t.GetNetname() != net: continue
        if t.GetClass() == "PCB_VIA":
            x, y = bxy(t.GetPosition()); its.append((t, Point(x, y).buffer(mm(t.GetWidth()) / 2, 8), {0, 1, 2}))
        elif t.GetClass() == "PCB_TRACK":
            l = {pcbnew.F_Cu: 0, pcbnew.B_Cu: 1, pcbnew.In2_Cu: 2}.get(t.GetLayer(), 3)
            its.append((t, LineString([bxy(t.GetStart()), bxy(t.GetEnd())]).buffer(mm(t.GetWidth()) / 2, 4), {l}))
    return its
def cluster(its, item):
    """Indices of the items joined (directly or through others) to item, by copper overlap on a shared layer."""
    k0 = next(k for k, it in enumerate(its) if it[0] == item or (hasattr(it[0], "m_Uuid") and it[0].m_Uuid == item.m_Uuid))
    seen = {k0}; stack = [k0]
    while stack:
        k = stack.pop()
        for m, it in enumerate(its):
            if m in seen or not (its[k][2] & it[2]): continue
            if its[k][1].buffer(0.01).intersects(it[1]): seen.add(m); stack.append(m)
    return seen
def anchors(its, idx):
    """Grid anchors (cell, layer) of the clustered items."""
    out = set()
    for k in idx:
        it, g, ls = its[k]; c = it.GetClass()
        if c in ("PAD", "PCB_VIA"):
            x, y = bxy(it.GetPosition()); i, j = int(round(x / G)), int(round(y / G))
            for l in ls & {0, 1, 2}: out.add((i, j, l))
        elif c == "PCB_TRACK" and ls & {0, 1, 2}:
            l = next(iter(ls)); (x1, y1), (x2, y2) = bxy(it.GetStart()), bxy(it.GetEnd()); n = max(1, int(math.hypot(x2 - x1, y2 - y1) / G))
            for k2 in range(n + 1): out.add((int(round((x1 + (x2 - x1) * k2 / n) / G)), int(round((y1 + (y2 - y1) * k2 / n) / G)), l))
    return out
LYR = {0: pcbnew.F_Cu, 1: pcbnew.B_Cu, 2: pcbnew.In2_Cu}
def obstacles(b, net, w):
    """Blocked cells per routing layer (0 F.Cu, 1 B.Cu, 2 In2.Cu) plus 3: cells where a via may not be centred (In1.Cu tracks)."""
    infl = CLR + w / 2; M = {k: np.zeros((NX, NY), bool) for k in (0, 1, 2, 3)}; thru = set()
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            g = pad_shape(pd); pth = pd.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            if pd.GetNetname() == net:
                if pd.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                    x, y = bxy(pd.GetPosition()); thru.add((int(round(x / G)), int(round(y / G))))
                continue
            gg = g.buffer(infl, 8)
            for k, l in LYR.items():
                if pth or pd.IsOnLayer(l): raster(M[k], gg)
    for t in b.GetTracks():
        if t.GetNetname() == net: continue
        if t.GetClass() == "PCB_VIA":
            x, y = bxy(t.GetPosition()); g = Point(x, y).buffer(mm(t.GetWidth()) / 2 + infl, 8)
            for k in (0, 1, 2): raster(M[k], g)
        elif t.GetClass() == "PCB_TRACK":
            g = LineString([bxy(t.GetStart()), bxy(t.GetEnd())]).buffer(mm(t.GetWidth()) / 2 + infl, 6)
            k = {pcbnew.F_Cu: 0, pcbnew.B_Cu: 1, pcbnew.In2_Cu: 2}.get(t.GetLayer(), 3)
            if k == 3: g = LineString([bxy(t.GetStart()), bxy(t.GetEnd())]).buffer(mm(t.GetWidth()) / 2 + CLR + VIA_D / 2 + 0.02, 6)
            raster(M[k], g)
    e = int(0.8 / G)
    for k in (0, 1, 2): M[k][:e] = M[k][-e:] = True; M[k][:, :e] = M[k][:, -e:] = True
    t1 = b.FindFootprintByReference("T101"); cx, cy = bxy(t1.GetPosition()); raster(M[0], box(cx - 7.2, cy - 7.6, cx + 7.2, cy + 7.6).buffer(infl))
    return M, thru
D8 = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
LCOST = {0: 1.0, 1: 1.3, 2: 1.6}
def via_ok(block, i, j, r, w):
    """A via centred here clears other copper on every layer (the masks are inflated for a track of width w, so widen by the difference)."""
    rr = r
    return not any(block[k][max(i - rr, 0):i + rr + 1, max(j - rr, 0):j + rr + 1].any() for k in (0, 1, 2)) and not block[3][i, j]
def astar(src, dst, block, thru, w):
    dset = dst; tx = np.array([d[0] for d in dst]); ty = np.array([d[1] for d in dst])
    sx = [s[0] for s in src]; sy = [s[1] for s in src]
    i0 = max(min(min(sx), tx.min()) - 80, 0); i1 = min(max(max(sx), tx.max()) + 80, NX - 1); j0 = max(min(min(sy), ty.min()) - 80, 0); j1 = min(max(max(sy), ty.max()) + 80, NY - 1)
    def H(i, j): return float(np.min(np.maximum(np.abs(tx - i), np.abs(ty - j)) + 0.4142 * np.minimum(np.abs(tx - i), np.abs(ty - j))))
    free_src = {(s[0], s[1]) for s in src} | {(d[0], d[1]) for d in dst}
    r = int(math.ceil((VIA_D / 2 + CLR - w / 2 - CLR) / G)) + 1; g = {}; came = {}; openl = []
    for s in src: g[s] = 0.0; heapq.heappush(openl, (H(s[0], s[1]), s, None))
    seen = 0
    while openl:
        f, cur, d0 = heapq.heappop(openl); seen += 1
        if seen > 3_000_000: return None
        if cur in dset:
            path = [cur]
            while path[-1] in came: path.append(came[path[-1]])
            return path[::-1]
        i, j, l = cur; gc = g[cur]
        if gc > g.get(cur, 1e18): continue
        for di, dj, c in D8:
            ni, nj = i + di, j + dj
            if not (i0 <= ni <= i1 and j0 <= nj <= j1): continue
            if block[l][ni, nj] and (ni, nj) not in free_src: continue
            if di and dj and ((block[l][i + di, j] and (i + di, j) not in free_src) or (block[l][i, j + dj] and (i, j + dj) not in free_src)): continue
            ng = gc + c * LCOST[l] + (0.5 if d0 and (di, dj) != d0 else 0)
            nxt = (ni, nj, l)
            if ng < g.get(nxt, 1e18): g[nxt] = ng; came[nxt] = cur; heapq.heappush(openl, (ng + H(ni, nj), nxt, (di, dj)))
        if (i, j) in thru: vc = 0.0
        elif via_ok(block, i, j, r, w): vc = 25.0
        else: continue
        for o in (0, 1, 2):
            if o == l: continue
            nxt = (i, j, o)
            if gc + vc < g.get(nxt, 1e18): g[nxt] = gc + vc; came[nxt] = cur; heapq.heappush(openl, (gc + vc + H(i, j), nxt, d0))
    return None
def via_to_plane(b, pd):
    """Join a pad that its own-net zone cannot reach to the inner-layer plane of that net with a short track and one via."""
    net = pd.GetNetname(); w = 0.3; its = net_items(b, net); block, thru = obstacles(b, net, w)
    k = next(k for k, it in enumerate(its) if it[0].m_Uuid.AsString() == pd.m_Uuid.AsString()); sa = anchors(its, {k})
    for it, g, ls in [its[k]]:
        for l in ls & {0, 1}:
            m = np.zeros_like(block[l]); raster(m, g.buffer(-w / 2) if not g.buffer(-w / 2).is_empty else g); block[l] &= ~m
    r = int(math.ceil((VIA_D / 2 - w / 2) / G)) + 1; i0, j0, l0 = next(iter(sa)); dst = set()
    for i in range(i0 - 40, i0 + 41):
        for j in range(j0 - 40, j0 + 41):
            if not via_ok(block, i, j, r, w): continue
            dst.add((i, j, l0))
    if not dst: return False
    path = astar(sa, dst, block, thru, w)
    if path is None: return False
    ni = b.GetNetsByName()[net]
    for (p, q) in split_t(simplify(path)):
        (i1, j1, l1), (i2, j2, l2) = p, q
        t = pcbnew.PCB_TRACK(b); t.SetStart(L.V(i1 * G, j1 * G)); t.SetEnd(L.V(i2 * G, j2 * G)); t.SetLayer(LYR[l1]); t.SetWidth(pcbnew.FromMM(w)); t.SetNet(ni); b.Add(t)
    i, j, _ = path[-1]; v = pcbnew.PCB_VIA(b); v.SetPosition(L.V(i * G, j * G)); v.SetWidth(pcbnew.FromMM(VIA_D)); v.SetDrill(pcbnew.FromMM(VIA_DR)); v.SetNet(ni); b.Add(v)
    return True
def main(fin, rep, fout):
    b = pcbnew.LoadBoard(fin); done = fail = 0; failed = []
    import os
    for spec in filter(None, os.environ.get("PLANEVIA", "").split(",")):   # pads to tie to their inner plane before anything else is routed
        ref, num = spec.split(":"); pd = next(p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == num)
        print("plane via", spec, via_to_plane(b, pd))
    first = [n for n in os.environ.get("FIRST", "").split(",") if n]
    prs = pairs_from_report(rep)
    def rank(pr):   # zone (plane) joins first, then short signal joins, logic supply last so it cannot wall in fine-pitch pins
        d = pr[0][2] + pr[1][2]
        pri = next((k for k, n in enumerate(first) if f"[{n}]" in d), len(first))
        return (0 if "Zone [" in d else 2 if "[VLGF]" in d or "[VLOG]" in d else 1, pri, math.hypot(float(pr[0][0]) - float(pr[1][0]), float(pr[0][1]) - float(pr[1][1])))
    prs.sort(key=rank)
    for (x1, y1, d1), (x2, y2, d2) in prs:
        if "Zone [" in d1 or "Zone [" in d2:
            pd = find_item(b, float(x2), float(y2), d2) if "Zone [" in d1 else find_item(b, float(x1), float(y1), d1)
            if pd is None: fail += 1; failed.append((d1[:30], d2[:30], "pad not found")); continue
            if via_to_plane(b, pd): done += 1
            else: fail += 1; failed.append((pd.GetNetname(), "no via site near pad"))
            continue
        a = find_item(b, float(x1), float(y1), d1); c = find_item(b, float(x2), float(y2), d2)
        if a is None or c is None: fail += 1; failed.append((d1[:40], d2[:40], "item not found")); continue
        net = a.GetNetname(); w = width(net)
        its = net_items(b, net); ca = cluster(its, a); cc = cluster(its, c)
        if ca & cc: continue
        sa, sc = anchors(its, ca), anchors(its, cc)
        if not sa or not sc: fail += 1; failed.append((net, 'no anchor on F/B')); continue
        fine = any(it[0].GetClass() == "PAD" and it[0].GetAttribute() == pcbnew.PAD_ATTRIB_SMD and min(mm(it[0].GetSize().x), mm(it[0].GetSize().y)) < 0.5 for it in its)
        if fine: w = 0.2   # fine-pitch (MSOP) pad on this net: 0.2 mm track so it can leave along the pad's own centre line
        block, thru = obstacles(b, net, w)
        for it, g, ls in its:   # copper of this net is never an obstacle to itself: clear the cells under its own pads
            if it.GetClass() != "PAD": continue
            core = g.buffer(-w / 2) if fine else g
            if core.is_empty: continue
            for l in ls & {0, 1, 2}:
                m = np.zeros_like(block[l]); raster(m, core); block[l] &= ~m
        path = astar(sa, sc, block, thru, w)
        if path is None: fail += 1; failed.append((net, d1[:30], d2[:30])); continue
        ni = b.GetNetsByName()[net]
        for (p, q) in split_t(simplify(path)):
            (i1, j1, l1), (i2, j2, l2) = p, q
            if l1 != l2:
                if (i1, j1) in thru: continue
                v = pcbnew.PCB_VIA(b); v.SetPosition(L.V(i1 * G, j1 * G)); v.SetWidth(pcbnew.FromMM(VIA_D)); v.SetDrill(pcbnew.FromMM(VIA_DR)); v.SetNet(ni); b.Add(v); continue
            t = pcbnew.PCB_TRACK(b); t.SetStart(L.V(i1 * G, j1 * G)); t.SetEnd(L.V(i2 * G, j2 * G)); t.SetLayer(LYR[l1])
            t.SetWidth(pcbnew.FromMM(w)); t.SetNet(ni); b.Add(t)
        done += 1
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(fout)
    print(f"completed {done}, failed {fail}"); [print("FAILED", *f) for f in failed]
if __name__ == "__main__": main(*sys.argv[1:4])
