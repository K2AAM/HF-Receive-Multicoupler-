"""Pad-to-pad copper path lengths on the finished E.4 board, for the RF layout review (run in the KiCad 9 chroot after post_e4.sh:
python3 leads_e4.py amc21_e4.kicad_pcb > leads_e4.json). Builds a graph per net from track segments and vias, attaches pads by
geometric contact, and reports the shortest routed length between named pads. Zone (plane) copper is not counted: GND returns are via the planes."""
import sys, json, heapq, math, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
def key(p): return (round(p.x / 1e4), round(p.y / 1e4))   # 10 um buckets
def graph(net):
    G = {}
    def add(u, v, w): G.setdefault(u, []).append((v, w)); G.setdefault(v, []).append((u, w))
    segs = []
    for t in b.GetTracks():
        if t.GetNetname().lstrip("/") != net: continue
        if t.GetClass() == "PCB_VIA": segs.append(("v", t.GetPosition(), t.GetPosition(), t.GetWidth() / 2))
        else: segs.append(("t", t.GetStart(), t.GetEnd(), t.GetWidth() / 2)); add(key(t.GetStart()), key(t.GetEnd()), t.GetLength() / 1e6)
    pts = {}
    for s in segs:
        for p in (s[1], s[2]): pts[key(p)] = (p, s[3])
    ks = list(pts)
    for i in range(len(ks)):   # endpoints touching another segment's endpoint (tolerance: the larger half-width)
        for j in range(i + 1, len(ks)):
            (p, r1), (q, r2) = pts[ks[i]], pts[ks[j]]
            if (p - q).EuclideanNorm() <= max(r1, r2): add(ks[i], ks[j], (p - q).EuclideanNorm() / 1e6)
    return G, pts
def pad_nodes(pad, pts):
    return [k for k, (p, r) in pts.items() if pad.HitTest(p) or (p - pad.GetPosition()).EuclideanNorm() < pcbnew.FromMM(0.05)]
def dist(net, a, b_):
    G, pts = graph(net); fa = b.FindFootprintByReference(a[0]); fb = b.FindFootprintByReference(b_[0])
    pa = next(p for p in fa.Pads() if p.GetNumber() == a[1]); pb = next(p for p in fb.Pads() if p.GetNumber() == b_[1])
    src = pad_nodes(pa, pts); dst = set(pad_nodes(pb, pts))
    if not src or not dst: return None
    D = {s: 0.0 for s in src}; h = [(0.0, s) for s in src]
    while h:
        d, u = heapq.heappop(h)
        if u in dst: return round(d + (pts[u][0] - pb.GetPosition()).EuclideanNorm() / 1e6 + 0 * 0, 2)
        if d > D.get(u, 1e18): continue
        for v, w in G.get(u, []):
            if d + w < D.get(v, 1e18): D[v] = d + w; heapq.heappush(h, (d + w, v))
    return None
def net_total(net): return round(sum(t.GetLength() / 1e6 for t in b.GetTracks() if t.GetNetname().lstrip("/") == net and t.GetClass() != "PCB_VIA"), 2)
out = {}
for n in range(1, 5):
    h = 100 * (n + 1)
    for j, (q, outn) in enumerate(((3, 2 * n - 1), (4, 2 * n))):
        rs, re_, ro, le = (4, 10, 12, 3) if j == 0 else (5, 11, 13, 4)
        Q = f"Q{h+q}"
        out[f"OUT{outn}"] = {
            "base stopper (R%d pin 2) to base link L%d" % (h + rs, h + 10 + rs): dist(f"FBI{outn}", (f"R{h+rs}", "2"), (f"L{h+10+rs}", "1")),
            "base link to %s base" % Q: dist(f"BO{outn}", (f"L{h+10+rs}", "2"), (Q, "2")),
            "%s emitter to output R%d" % (Q, h + ro): dist(f"EO{outn}", (Q, "1"), (f"R{h+ro}", "1")),
            "%s emitter to emitter resistor R%d" % (Q, h + re_): dist(f"EO{outn}", (Q, "1"), (f"R{h+re_}", "1")),
            "BO total copper": net_total(f"BO{outn}"), "EO total copper": net_total(f"EO{outn}"),
            "OC (R%d to coupling C) total" % (h + ro): net_total(f"OC{outn}"), "P (coupling C to BNC) total": net_total(f"P{outn}") if outn != 1 else net_total("PJ1")}
out["preamp"] = {"Q102 emitter E2 total": net_total("E2"), "Q103 emitter E3 total": net_total("E3"), "O total": net_total("O"), "BQ2": net_total("BQ2"), "BQ3": net_total("BQ3"), "BQ1": net_total("BQ1"), "E1": net_total("E1"),
                 "BUSA": net_total("BUSA"), "BUSB": net_total("BUSB"), "BUS1..4": [net_total(f"BUS{k}") for k in range(1, 5)], "DIST": net_total("DIST")}
json.dump(out, sys.stdout, indent=1)
