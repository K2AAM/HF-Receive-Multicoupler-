#!/usr/bin/python3
"""Route the E.4 RF nets FIRST, with RF rules, before the autorouter touches the board (run with KiCad 7 pcbnew python).

This is a scripted, deterministic router for a fixed list of RF nets, not hand routing in the GUI. Rules:
  - nets routed one at a time in signal order (front end, preamplifier, distribution line, output pairs);
  - track width 0.6 mm, clearance 0.25 mm (DRC minimum 0.2 mm), 45-degree geometry on a 0.2 mm grid;
  - F.Cu preferred (B.Cu costs 1.5x), a layer change only at a through-hole pad of the net or a via (cost 6 mm);
  - In1.Cu is never used (continuous GND plane), In2.Cu is left to the power / slow nets;
  - no F.Cu copper inside the T101 core outline (the ferrite sits there);
  - routed tracks are LOCKED, so Freerouting treats them as fixed and only adds the DC, bias, logic and supply wiring.
Every route is a shortest path inside its own window under these rules; the result still needs a human review in KiCad (docs section 22).
Usage: rfroute.py in.kicad_pcb out.kicad_pcb"""
import sys, heapq, math, numpy as np, pcbnew, shapely
from shapely.geometry import Point, box, LineString
from shapely import affinity
import layout as L, place_e4 as P
G = 0.2; W = 0.6; CLR = 0.25; VIA_D, VIA_DR = 0.8, 0.4; VIA_COST = 6.0 / G; BCOST = 1.5
NX, NY = int(P.BOARD_W / G) + 1, int(P.BOARD_H / G) + 1
FE = ["ANTA", "ANTB", "TERM", "INA", "BYPA", "INB", "INM", "IN", "BYP0", "AT_IN", "AT_OUT", "FA", "PA1", "PA2", "PA3", "CLS", "PB1", "PB2", "PB3",
      "BYP1", "BS_IN", "S1", "SX3", "BS_OUT", "FC", "BYP2", "HP_IN", "H1", "H2", "HP_OUT", "FB", "F2", "F3", "FEOUT", "CFD"]
PRE = ["PIN", "TP1", "SEC", "B1", "BS1", "BQ1", "DQ", "DQ2", "E1", "SN", "B2", "B3", "BQ2", "BQ3", "E2", "E3", "O", "O7", "POUT", "DIST", "BUSA", "BUSB"]
PAIRS = [f"BUS{n}" for n in range(1, 5)] + [f"DL{n}" for n in range(1, 5)]
for o in range(1, 9): PAIRS += [f"RI{o}", f"FBI{o}", f"BO{o}", f"EO{o}", f"OC{o}", f"P{o}"]
RFNETS = FE + PRE + PAIRS + ["BYPL", "BT6", "PJ1"] + [f"K{o}" for o in range(1, 9)] + [f"VMO{n}" for n in range(1, 5)]
def mm(v): return pcbnew.ToMM(v)
def bxy(p): return mm(p.x) - L.OX, mm(p.y) - L.OY
def pad_shape(pad):
    x, y = bxy(pad.GetPosition()); sx, sy = mm(pad.GetSize().x), mm(pad.GetSize().y); sh = pad.GetShape()
    if sh == pcbnew.PAD_SHAPE_CIRCLE: g = Point(x, y).buffer(sx / 2, 16)
    elif sh == pcbnew.PAD_SHAPE_OVAL:
        r = min(sx, sy) / 2; d = (max(sx, sy) - min(sx, sy)) / 2
        g = (LineString([(x - d, y), (x + d, y)]) if sx >= sy else LineString([(x, y - d), (x, y + d)])).buffer(r, 16)
    else: g = box(x - sx / 2, y - sy / 2, x + sx / 2, y + sy / 2)
    ang = pad.GetOrientationDegrees()
    if ang % 180: g = affinity.rotate(g, -ang, origin=(x, y))
    if pad.GetDrillSize().x > 0 and pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: g = Point(x, y).buffer(mm(pad.GetDrillSize().x) / 2 + 0.25, 16)
    return g
def raster(grid, geom, val=True):
    x0, y0, x1, y1 = geom.bounds; i0, j0 = max(int(x0 / G) - 1, 0), max(int(y0 / G) - 1, 0); i1, j1 = min(int(x1 / G) + 2, NX), min(int(y1 / G) + 2, NY)
    if i1 <= i0 or j1 <= j0: return
    xs, ys = np.meshgrid(np.arange(i0, i1) * G, np.arange(j0, j1) * G, indexing="ij")
    m = shapely.contains_xy(geom, xs, ys); grid[i0:i1, j0:j1] |= m if val else False
def route(board_in, board_out):
    b = pcbnew.LoadBoard(board_in)
    pads = [(pd, pd.GetNetname()) for fp in b.GetFootprints() for pd in fp.Pads()]
    shapes = [(pad_shape(pd), net, pd) for pd, net in pads]
    # static obstacles per net: everything not on the net, inflated; built lazily per net from a base grid that excludes nothing
    base = {}                                                    # net -> list of shapes on that net
    for g, net, pd in shapes: base.setdefault(net, []).append(g)
    infl = CLR + W / 2
    allgrid = np.zeros((NX, NY), bool)                           # union of all pads (inflated): cleared per net for its own pads
    pergrid = {}
    for net, gs in base.items():
        gg = np.zeros((NX, NY), bool)
        for g in gs: raster(gg, g.buffer(infl, 8))
        pergrid[net] = gg; allgrid |= gg
    edge = np.zeros((NX, NY), bool); edge[: int(1.0 / G)] = edge[-int(1.0 / G):] = True; edge[:, : int(1.0 / G)] = edge[:, -int(1.0 / G):] = True
    tcore = np.zeros((NX, NY), bool)
    t1 = b.FindFootprintByReference("T101"); cx, cy = bxy(t1.GetPosition()); raster(tcore, box(cx - 7.2, cy - 7.6, cx + 7.2, cy + 7.6).buffer(infl))
    tracks_grid = {0: np.zeros((NX, NY), bool), 1: np.zeros((NX, NY), bool)}   # inflated copper of routed RF nets, per layer
    track_owner = {}                                             # net -> (grid F, grid B) of its own routed copper (to exclude when routing that net again)
    viagrid = np.zeros((NX, NY), bool)
    results = {}; added = []
    for net in RFNETS:
        nps = [pd for pd, n in pads if n == net]
        if len(nps) < 2: continue
        own = pergrid[net]
        block = {0: (allgrid & ~own) | edge | tcore | tracks_grid[0], 1: (allgrid & ~own) | edge | tracks_grid[1]}
        # cells of the net's pads (free and reachable on both layers)
        pts = [bxy(pd.GetPosition()) for pd in nps]
        cells = [(int(round(x / G)), int(round(y / G))) for x, y in pts]
        tree = {(cells[0][0], cells[0][1], 0), (cells[0][0], cells[0][1], 1)}
        todo = list(range(1, len(cells))); segs_all = []; ok = True; vias = []
        while todo:
            k = min(todo, key=lambda i: min(abs(cells[i][0] - t[0]) + abs(cells[i][1] - t[1]) for t in tree)); todo.remove(k)
            path = astar(cells[k], tree, block, cells)
            if path is None: ok = False; continue
            for (i, j, l) in path: tree.add((i, j, l))
            tree.add((cells[k][0], cells[k][1], 0)); tree.add((cells[k][0], cells[k][1], 1))
            segs_all.append(path)
        results[net] = ok
        # commit: tracks + vias, inflate into the track grids
        nets = b.GetNetsByName(); ni = nets[net]
        flat = [sc for path in segs_all for sc in simplify(path)]
        flat = split_t(flat)
        for (a, c) in flat:
                (i1, j1, l1), (i2, j2, l2) = a, c
                if l1 != l2:
                    x, y = i1 * G, j1 * G
                    if not any(abs(x - px) < 0.15 and abs(y - py) < 0.15 for px, py in pts):
                        v = pcbnew.PCB_VIA(b); v.SetPosition(L.V(x, y)); v.SetWidth(pcbnew.FromMM(VIA_D)); v.SetDrill(pcbnew.FromMM(VIA_DR)); v.SetNet(ni); v.SetLocked(True); b.Add(v)
                        g = Point(x, y).buffer(VIA_D / 2 + CLR + W / 2, 12); raster(tracks_grid[0], g); raster(tracks_grid[1], g)
                    continue
                t = pcbnew.PCB_TRACK(b); t.SetStart(L.V(i1 * G, j1 * G)); t.SetEnd(L.V(i2 * G, j2 * G)); t.SetLayer(pcbnew.F_Cu if l1 == 0 else pcbnew.B_Cu)
                t.SetWidth(pcbnew.FromMM(W)); t.SetNet(ni); t.SetLocked(True); b.Add(t)
                raster(tracks_grid[l1], LineString([(i1 * G, j1 * G), (i2 * G, j2 * G)]).buffer(W / 2 + CLR + W / 2, 8))
        # the net's own pads must stay free for later nets? no: own pads are already in allgrid for other nets
    b.Save(board_out)
    bad = [n for n, ok in results.items() if not ok]
    print(f"RF nets routed: {sum(results.values())}/{len(results)}; incomplete: {bad}")
    return bad
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
def astar(start, tree, block, padcells):
    """Shortest 45-degree path from a pad cell to any cell of the tree. Layer change allowed at the net's pad cells (free) or as a via (cost)."""
    si, sj = start; tset = tree
    ti = [t for t in tree]; tx = np.array([t[0] for t in ti]); ty = np.array([t[1] for t in ti])
    i0 = max(min(si, tx.min()) - 60, 0); i1 = min(max(si, tx.max()) + 60, NX - 1); j0 = max(min(sj, ty.min()) - 60, 0); j1 = min(max(sj, ty.max()) + 60, NY - 1)
    def h(i, j): d = np.min(np.maximum(np.abs(tx - i), np.abs(ty - j)) + 0.4142 * np.minimum(np.abs(tx - i), np.abs(ty - j))); return d
    hcache = {}
    def H(i, j):
        k = (i // 4, j // 4)
        if k not in hcache: hcache[k] = h(i, j) - 6
        return max(hcache[k], 0)
    padset = set(padcells); openl = []; g = {}; came = {}
    for l in (0, 1):
        s = (si, sj, l); g[s] = 0.0 if l == 0 else 0.5; heapq.heappush(openl, (g[s] + H(si, sj), s, None))
    while openl:
        f, cur, d0 = heapq.heappop(openl)
        if cur in tset and cur[:2] != (si, sj):
            path = [cur]
            while path[-1] in came: path.append(came[path[-1]])
            return path[::-1]
        i, j, l = cur; gc = g[cur]
        if gc > g.get(cur, 1e18): continue
        for di, dj, c in DIRS:
            ni, nj = i + di, j + dj
            if not (i0 <= ni <= i1 and j0 <= nj <= j1): continue
            if block[l][ni, nj] and (ni, nj) not in padset: continue
            if di and dj and ((block[l][i + di, j] and (i + di, j) not in padset) or (block[l][i, j + dj] and (i, j + dj) not in padset)): continue
            cost = c * (BCOST if l == 1 else 1.0)
            if (di, dj) != (d0 if d0 else (di, dj)): cost += 0.6
            nxt = (ni, nj, l); ng = gc + cost
            if ng < g.get(nxt, 1e18): g[nxt] = ng; came[nxt] = cur; heapq.heappush(openl, (ng + H(ni, nj), nxt, (di, dj)))
        # layer change
        o = 1 - l; nxt = (i, j, o)
        if (i, j) in padset: vc = 0.0
        else:
            if block[o][i, j]: continue
            vc = VIA_COST
            r = int(math.ceil((VIA_D / 2) / G))
            if block[0][max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1].any() or block[1][max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1].any(): continue
        ng = gc + vc
        if ng < g.get(nxt, 1e18): g[nxt] = ng; came[nxt] = cur; heapq.heappush(openl, (ng + H(i, j), nxt, d0))
    return None
def split_t(segs):
    """Split every straight segment at the end points of other segments that land on its interior (T-junctions), so that every copper
    junction is a track end KiCad recognises (no 'dangling' ends)."""
    pts = {}
    for a, c in segs:
        if a[2] == c[2]:
            for p in (a, c): pts[p] = 1
    out = []
    for a, c in segs:
        if a[2] != c[2]: out.append((a, c)); continue
        di, dj = c[0] - a[0], c[1] - a[1]; n = max(abs(di), abs(dj))
        if n == 0: continue
        si, sj = di // n, dj // n
        cuts = [k for k in range(1, n) if (a[0] + si * k, a[1] + sj * k, a[2]) in pts]
        prev = a
        for k in cuts:
            q = (a[0] + si * k, a[1] + sj * k, a[2]); out.append((prev, q)); prev = q
        out.append((prev, c))
    return out
def simplify(path):
    """Merge collinear steps; emit ((i,j,l),(i,j,l)) segments and layer changes."""
    out = []; a = path[0]; d = None
    for p, q in zip(path, path[1:]):
        if p[2] != q[2]:
            if a != p: out.append((a, p))
            out.append((p, q)); a = q; d = None; continue
        dd = (q[0] - p[0], q[1] - p[1])
        if d is None: d = dd
        elif dd != d: out.append((a, p)); a = p; d = dd
    if a != path[-1]: out.append((a, path[-1]))
    return out
if __name__ == "__main__":
    bad = route(sys.argv[1], sys.argv[2])
