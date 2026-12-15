"""Track lengths that matter for the Q1 / Q2 base-emitter protection diodes D26 and D27 (revision E.2 section 1).
Usage: /usr/bin/python3 tracelen.py board.kicad_pcb [out.json]
For each net: total copper track length, and the length ALONG THE TRACKS between named pads (shortest path through the routed segments;
a via counts 1.6 mm, the board thickness). The pad-to-pad figures are what set loop inductance; the net total also counts branches."""
import sys, json, heapq, pcbnew
mm = pcbnew.ToMM
PAIRS = {   # net: [(label, (ref, pad), (ref, pad))]
    "E1Q": [("Q1 emitter to D26 anode", ("Q1", "3"), ("D26", "2")), ("Q1 emitter to R5", ("Q1", "3"), ("R5", "1")), ("Q1 emitter to R6 (Q2 base stopper)", ("Q1", "3"), ("R6", "1")), ("Q1 emitter to D27 cathode", ("Q1", "3"), ("D27", "1")), ("Q1 emitter to test point TP4", ("Q1", "3"), ("TP4", "1"))],
    "B1C": [("D26 cathode to R4 (Q1 base stopper)", ("D26", "1"), ("R4", "1")), ("R4 to C14 (coupling capacitor from T1)", ("R4", "1"), ("C14", "2"))],
    "B1Q": [("R4 to Q1 base", ("R4", "2"), ("Q1", "1"))],
    "E2Q": [("Q2 emitter to D27 anode", ("Q2", "3"), ("D27", "2")), ("Q2 emitter to C16 (bus coupling capacitor)", ("Q2", "3"), ("C16", "1")), ("Q2 emitter to Q3 collector (current sink)", ("Q2", "3"), ("Q3", "3")), ("Q2 emitter to test point TP3", ("Q2", "3"), ("TP3", "1")), ("Q3 collector to D28 cathode (sink clamp, rev E.2)", ("Q3", "3"), ("D28", "1"))],
    "B2Q": [("R6 to Q2 base", ("R6", "2"), ("Q2", "1"))],
    "SBD": [("Q3 base to D28 anode (sink clamp, rev E.2)", ("Q3", "2"), ("D28", "2")), ("Q3 base to R9", ("Q3", "2"), ("R9", "1"))],
    "VCD": [("Q1 collector to Q2 collector", ("Q1", "2"), ("Q2", "2"))],
}
def analyse(fn):
    b = pcbnew.LoadBoard(fn); out = {}
    for net, pairs in PAIRS.items():
        segs = [t for t in b.GetTracks() if t.GetNetname() == net]
        adj = {}; total = 0.0
        def key(p, layer): return (round(mm(p.x), 3), round(mm(p.y), 3), layer)
        def link(a, c, w): adj.setdefault(a, []).append((c, w)); adj.setdefault(c, []).append((a, w))
        for t in segs:
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition(); link(key(p, pcbnew.F_Cu), key(p, pcbnew.B_Cu), 1.6)
            else:
                L = mm(t.GetLength()); total += L; link(key(t.GetStart(), t.GetLayer()), key(t.GetEnd(), t.GetLayer()), L)
        nodes = list(adj)
        # a track end that lands on another track's body (T junction) or inside a pad: join it
        def join_pad(ref, num):
            f = b.FindFootprintByReference(ref); src = ("pad", ref, num)
            for pad in f.Pads():
                if pad.GetNumber() != num or pad.GetNetname() != net: continue
                thru = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
                for n in nodes:
                    if (thru or pad.IsOnLayer(n[2])) and pad.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(n[0]), pcbnew.FromMM(n[1]))): link(src, n, 0.0)
            return src
        for t in segs:
            if t.GetClass() == "PCB_VIA": continue
            for n in nodes:
                if n[2] != t.GetLayer(): continue
                p = pcbnew.VECTOR2I(pcbnew.FromMM(n[0]), pcbnew.FromMM(n[1]))
                if t.HitTest(p, pcbnew.FromMM(0.02)) and n not in (key(t.GetStart(), t.GetLayer()), key(t.GetEnd(), t.GetLayer())):
                    for s in (key(t.GetStart(), t.GetLayer()), key(t.GetEnd(), t.GetLayer())): link(n, s, ((n[0] - s[0])**2 + (n[1] - s[1])**2)**0.5)      # a T junction joins both halves of the track it lands on
        def dist(a, c):
            d = {a: 0.0}; h = [(0.0, 0, a)]; k = 0
            while h:
                w, _, u = heapq.heappop(h)
                if u == c: return w
                if w > d.get(u, 1e9): continue
                for v, x in adj.get(u, ()):
                    if w + x < d.get(v, 1e9): d[v] = w + x; k += 1; heapq.heappush(h, (w + x, k, v))
            return None
        res = {"net_total_mm": round(total, 1), "vias": sum(1 for t in segs if t.GetClass() == "PCB_VIA"), "paths_mm": {}}
        for label, a, c in pairs:
            if not b.FindFootprintByReference(a[0]) or not b.FindFootprintByReference(c[0]): res["paths_mm"][label] = None; continue
            x = dist(join_pad(*a), join_pad(*c)); res["paths_mm"][label] = None if x is None else round(x, 1)
        out[net] = res
    return out
if __name__ == "__main__":
    r = analyse(sys.argv[1])
    if len(sys.argv) > 2: json.dump(r, open(sys.argv[2], "w"), indent=1)
    for net, v in r.items():
        print(f"{net}: total {v['net_total_mm']} mm, {v['vias']} vias")
        for k, x in v["paths_mm"].items(): print(f"   {k}: {x} mm")
