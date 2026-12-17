#!/usr/bin/env python3
"""rc2c tapped-line model.  SIMULATION ONLY.

rc2b replaced the lumped LW (30 nH per half line) and LBU (20 nH per pair feed) with uniform LC ladders, but it treated each 78 mm half line
as common to both pairs: both pairs tapped at the far end.  The routed board is different: on BUSA the pair-2 link (L309) taps about 17 mm
from R190 and the line continues to the pair-1 link (L209); BUSB likewise (L409 near, L509 far).  Each pair feed then branches to the
two outputs' coupling capacitors, with stubs to the dummy-load option pads.

This script builds the distribution network from the routed copper itself (`board_rf_geometry_e4.json`, exported from the board by
`hardware/amc21/rfgeo_e4.py`): every track segment becomes pi-sections of at most 3 mm with microstrip L' and C' for its width, joined at
the real junctions, with every pad attached where it sits.  Parts are connected at their own pads (each coupling capacitor at its own pad,
OPT film parallels at theirs).

Levels of detail (all on top of the unchanged tmc2.net device models):
  'tapped'  : DIST, BUSA/BUSB and BUS1-4 from the board; everything else as before (lumped).
  'tapped+pre', 'tapped+out', 'tapped+fe' : one of the additions below at a time (attribution)
  'full_loL': 'full' with links 2 nH and header 1 nH (short flat straps fitted at L106 / LK3 / the pair links, relay unchanged)
  'full_hiL': 'full' with the assumed lumped values raised to 10 nH (links), 9 nH (header + shunt), 12 nH (relay): sensitivity
  'full'    : 'tapped' + the preamplifier output path (O, C107/C117, O7, L106, POUT, LK3), the output paths (OC lumped C, P1-P8 trees,
              OUT 1 through the K706 bypass relay and PJ1), and, when the front end is in the model, FEOUT -> LK1 -> PIN -> L102 -> TP1 -> T101.
ASSUMED lumped values: 0 ohm wire links 5 nH, 2-pin header + shunt 3 nH, K706 contact path 8 nH (EC2 pins and internal spring),
microstrip only (the F.Cu GND pour beside the tracks is ignored, so C' is a lower bound); vias none on these nets.
Microstrip: Hammerstad-Jensen, quasi-static, zero thickness.  Stackups (JLCPCB published prepreg data; thickness from recall, confirm):
   JLC04161H-7628: 0.2104 mm, er 4.4;   JLC04161H-3313: 0.0994 mm, er 4.1.
Usage: python3 tapped_rc2c.py [flat|screen|all]  -> results_rc2c_tapped.json"""
import os, sys, re, json, math, itertools
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc2, tmc3, charb_study as C
from tmc2 import D, refine
GEO = json.load(open(os.path.join(HERE, "board_rf_geometry_e4.json")))
_ORIG = tmc2.net
STACKS = {"JLC04161H-7628": (0.2104, 4.4), "JLC04161H-3313": (0.0994, 4.1)}
SEC = 3.0; RCU = 0.49e-3;   # ohm per mm per mm width: 35 um copper (17.24 nohm m) -> sheet 0.49 mohm/sq
L0 = 4e-7 * math.pi; C0 = 299792458.0
L_LINK, L_HDR, L_RELAY = 5e-9, 3e-9, 8e-9

def microstrip(w, h, er):
    """Hammerstad-Jensen: returns (Z0, L' nH/mm, C' pF/mm)."""
    u = w / h
    a = 1 + math.log((u**4 + (u/52)**2) / (u**4 + 0.432)) / 49 + math.log(1 + (u/18.1)**3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3))**0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10/u)**(-a*b)
    f = 6 + (2*math.pi - 6) * math.exp(-(30.666/u)**0.7528)
    z01 = 60 * math.log(f/u + math.sqrt(1 + (2/u)**2)); z0 = z01 / math.sqrt(ee)
    v = C0 / math.sqrt(ee); Lp = z0 / v; Cp = 1 / (z0 * v)
    return z0, Lp * 1e6, Cp * 1e9          # H/m -> nH/mm ; F/m -> pF/mm

def pad_map():
    """(ref, pin) -> model node."""
    M = {("R190", "2"): "dA", ("R191", "2"): "dB", ("R190", "1"): "dAin", ("R191", "1"): "dBin", ("LK3", "2"): "bus0"}
    for n in range(1, 5):
        h = 100 * (n + 1); o1, o2 = 2*n - 1, 2*n
        M[(f"L{h+9}", "1")] = f"lnk{n}a"; M[(f"L{h+9}", "2")] = f"lnk{n}b"
        for out, cb, cbx, co, cox in ((o1, 3, 20, 5, 7), (o2, 4, 21, 6, 8)):
            M[(f"C{h+cb}", "1")] = f"cia{out}"; M[(f"C{h+cbx}", "1")] = f"cib{out}"
            M[(f"C{h+co}", "2")] = f"pca{out}"; M[(f"C{h+cox}", "2")] = f"pcb{out}"
            if out != 1: M[(f"J{10*n + (out - o1) + 1}", "1")] = f"p{out}"
    M.update({("K706", "8"): "k6c", ("K706", "9"): "k6n", ("J11", "1"): "p1",
              ("R108", "2"): "o", ("R109", "2"): "o", ("C107", "1"): "oca", ("C117", "1"): "ocb", ("C107", "2"): "o7a", ("C117", "2"): "o7b",
              ("L106", "1"): "l6a", ("L106", "2"): "l6b", ("LK3", "1"): "lk3a",
              ("L703", "2"): "feout", ("C707", "1"): "feoutc", ("LK1", "1"): "lk1a", ("LK1", "2"): "pin0", ("L102", "1"): "l2a", ("L102", "2"): "l2b", ("T101", "1"): "tfe"})
    return M

def tree(net, h, er, M):
    """SPICE text for one net from the routed copper: pi-sections per segment; pads joined to the copper they touch."""
    segs = [s for s in GEO["segs"] if s["net"] == net]; pads = [p for p in GEO["pads"] if p["net"] == net]
    pts = []
    def pid(x, y):
        for k, (a, b) in enumerate(pts):
            if abs(a - x) < 0.02 and abs(b - y) < 0.02: return k
        pts.append((x, y)); return len(pts) - 1
    # split segments at T-junction points lying on them
    ends = [(s["x1"], s["y1"]) for s in segs] + [(s["x2"], s["y2"]) for s in segs]
    E = []
    for s in segs:
        ax, ay, bx, by = s["x1"], s["y1"], s["x2"], s["y2"]; L = math.hypot(bx - ax, by - ay)
        if L < 1e-6: continue
        ts = [0.0, 1.0]
        for (x, y) in ends:
            t = ((x - ax)*(bx - ax) + (y - ay)*(by - ay)) / L**2
            if 0.001 < t < 0.999 and math.hypot(ax + t*(bx - ax) - x, ay + t*(by - ay) - y) < s["w"]/2: ts.append(t)
        for (x, y) in ends:      # an end of another segment that touches this one's copper away from its ends (T-junction)
            t = ((x - ax)*(bx - ax) + (y - ay)*(by - ay)) / L**2
            if 0.001 < t < 0.999 and math.hypot(ax + t*(bx - ax) - x, ay + t*(by - ay) - y) < s["w"] + 0.01: ts.append(t)
        ts = sorted(set(ts))
        for t0, t1 in zip(ts, ts[1:]):
            E.append((pid(ax + t0*(bx - ax), ay + t0*(by - ay)), pid(ax + t1*(bx - ax), ay + t1*(by - ay)), L*(t1 - t0), s["w"]))
    parent = list(range(len(pts) + len(pads)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    def union(i, j): parent[find(i)] = find(j)
    wmin = min((s["w"] for s in segs), default=0.6)
    for i in range(len(pts)):          # track ends whose copper overlaps (end-to-end within one track width) are one node
        for j in range(i + 1, len(pts)):
            if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) <= wmin + 0.01: union(i, j)
    names = {}
    for k, p in enumerate(pads):
        pk = len(pts) + k; hit = False
        for q, (x, y) in enumerate(pts):
            if math.hypot(x - p["x"], y - p["y"]) <= p["r"] + 0.05: union(q, pk); hit = True
        if not hit:      # pad on a segment's side (no track end inside it): attach to the nearest point
            best = min(range(len(pts)), key=lambda q: math.hypot(pts[q][0] - p["x"], pts[q][1] - p["y"])) if pts else None
            if best is not None: union(best, pk)
    for k, p in enumerate(pads):
        mn = M.get((p["ref"], p["pin"]))
        if mn: names.setdefault(find(len(pts) + k), []).append(mn)
    def nm(i):
        r = find(i); return names[r][0] if r in names else f"{net.lower()}_{r}"
    out = ""; cap = {}; total = 0.0
    for e, (a, b, L, w) in enumerate(E):
        z0, Lp, Cp = microstrip(w, h, er); n = max(1, math.ceil(L / SEC)); dl = L / n; total += L
        nodes = [nm(a)] + [f"{net.lower()}_s{e}_{k}" for k in range(1, n)] + [nm(b)]
        for k in range(n):
            out += f"L{net}_{e}_{k} {nodes[k]} {nodes[k]}_r{e}_{k} {Lp*dl*1e-9:.4g}\nR{net}_{e}_{k} {nodes[k]}_r{e}_{k} {nodes[k+1]} {RCU*dl/w:.4g}\n"
            for x in (nodes[k], nodes[k+1]): cap[x] = cap.get(x, 0) + Cp*dl/2
    for x, c in cap.items(): out += f"C{net}_{x} {x} 0 {c*1e-12:.4g}\n"
    for r, ns in names.items():      # several model nodes on one copper island (e.g. R108 / R109 pads): join them
        for extra in sorted(set(ns))[1:]: out += f"RJ{net}_{extra} {sorted(set(ns))[0]} {extra} 1m\n"
    return out, total, sum(cap.values())

def lumped(net, h, er):
    segs = [s for s in GEO["segs"] if s["net"] == net]
    return sum(math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"]) * microstrip(s["w"], h, er)[2] for s in segs) * 1e-12

def make_net(stack, level):
    h, er = STACKS[stack]; M = pad_map()
    hiL = level.endswith("_hiL"); loL = level.endswith("_loL"); level = level.replace("_hiL", "").replace("_loL", "")
    LL, LH, LR = (10e-9, 9e-9, 12e-9) if hiL else (2e-9, 1e-9, L_RELAY) if loL else (L_LINK, L_HDR, L_RELAY)
    def net(P):
        s = _ORIG(P); out = []
        parts = {"pre", "out", "fe"} if level == "full" else set(level.split("+")[1:]); fe = bool(P.get("FE")) and "fe" in parts; pre = "pre" in parts; outp = "out" in parts
        for line in s.splitlines():
            t = line.split()
            if not t: out.append(line); continue
            nm0 = t[0]
            if re.fullmatch(r"LWd[AB]", nm0) or re.fullmatch(r"LBU\d", nm0): continue
            if re.fullmatch(r"RDd[AB]", nm0): out.append(f"{nm0} {t[2]}in {t[2]} {t[3]}"); continue
            m = re.fullmatch(r"CI(\d)", nm0)
            if m:
                i = m.group(1); c = float(t[3]); out.append(f"CI{i} cia{i} {t[2]} 0.047u")
                if c > 0.1e-6: out.append(f"CIX{i} cib{i} {t[2]} {c - 0.047e-6:.4g}")
                if outp: out.append(f"CRI{i} {t[2]} 0 {lumped('RI' + i, h, er):.4g}")
                continue
            if outp:
                m = re.fullmatch(r"CO(\d)", nm0)
                if m:
                    i = m.group(1); c = float(t[3]); out.append(f"CO{i} {t[1]} pca{i} {min(c, 0.1e-6):.4g}")
                    if c > 0.15e-6: out.append(f"COX{i} {t[1]} pcb{i} {c - 0.1e-6:.4g}")
                    out.append(f"COC{i} {t[1]} 0 {lumped('OC' + i, h, er):.4g}"); continue
            if pre:
                if nm0 == "CP7":
                    c = float(t[3]); out.append(f"CP7 oca o7a {min(c, 0.1e-6):.4g}")
                    if c > 0.15e-6: out.append(f"CP7X ocb o7b {c - 0.1e-6:.4g}")
                    continue
            if fe:
                if nm0 == "LLK1": continue
                if nm0 == "CF4": out.append(line.replace(" feout ", " feoutc ")); continue
            out.append(line)
        extra = ""
        for n in ["DIST", "BUSA", "BUSB", "BUS1", "BUS2", "BUS3", "BUS4"]: extra += tree(n, h, er, M)[0]
        extra += "".join(f"LLNK{n} lnk{n}a lnk{n}b {LL}\n" for n in range(1, 5))
        if pre: extra += "".join(tree(n, h, er, M)[0] for n in ["O", "O7", "POUT"]) + f"LL106 l6a l6b {LL}\nLLK3 lk3a bus0 {LH}\n"
        if outp: extra += "".join(tree(n, h, er, M)[0] for n in [f"P{i}" for i in range(1, 9)] + ["PJ1"]) + f"LK706 k6c k6n {LR}\n"
        if True:
            if fe: extra += tree("FEOUT", h, er, M)[0] + tree("PIN", h, er, M)[0] + tree("TP1", h, er, M)[0] + f"LLK1 lk1a pin0 {LH}\nLL102 l2a l2b {LL}\n"
        else:      # unchanged lumped front: CP7 o bus0 stays; LK3/DIST node is bus0
            pass
        return "\n".join(out) + "\n" + extra
    return net

def install(f):
    tmc2.net = f; tmc.net = f
    for mod in (tmc3, C):
        if hasattr(mod, "net"): mod.net = f

LEVELS = ("tapped", "full")
def _flat(a):
    stack, level, asm, mn, rspp = a; install(make_net(stack, level)); base = C.PROTO_OPT if asm == "OPT" else C.PROTO_REF
    P = dict(D); P.update(base); P.update(dict(C.MODELS)[mn])
    if rspp is not None: P["RSPP"] = rspp
    r = tmc.ac(refine(P))
    return dict(stack=stack, level=level, asm=asm, model=mn, rspp=P.get("RSPP"), flat_1_30=r["flat_1_30"], g1=r["gain_dB"][1], g7=r["gain_dB"][2], g30=r["gain_dB"][4], s11=r["s11_worst"], s22=r["s22_worst"])
def _scr(a):
    stack, level, rspp, T, corner = a; install(make_net(stack, level))
    k = dict(C.PROTO_OPT, RSPP=rspp, _temp=T, **(C.LOWCORNER if corner else {}))
    r = C._proto_reg((f"{stack} | {level} | RSPP {rspp} | {'low corner' if corner else 'nominal'} | {T} C", k, dict(C.MODELS)["limits"]))
    r.update(stack=stack, level=level, rspp=rspp, T=T, corner=corner); return r

def geometry_report():
    rep = {}
    for st, (h, er) in STACKS.items():
        z, Lp, Cp = microstrip(0.6, h, er); rep[st] = dict(Z0_0p6=round(z, 1), Lp_nH_mm=round(Lp, 3), Cp_pF_mm=round(Cp, 3), nets={})
        for n in ["DIST", "BUSA", "BUSB", "BUS1", "BUS2", "BUS3", "BUS4", "O", "O7", "POUT", "P1", "PJ1", "P2", "FEOUT", "PIN", "TP1"]:
            _, L, Ct = tree(n, h, er, pad_map()); rep[st]["nets"][n] = dict(length_mm=round(L, 1), C_pF=round(Ct, 1))
    # tap positions along BUSA / BUSB (straight-line distance from the R190 / R191 pad, for orientation)
    P = {(p["ref"], p["pin"]): (p["x"], p["y"]) for p in GEO["pads"]}
    d = lambda a, b: round(math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]), 1)
    rep["taps_straight_line_mm"] = {"R190 -> L309 (pair 2, near)": d(("R190", "2"), ("L309", "1")), "R190 -> L209 (pair 1, far)": d(("R190", "2"), ("L209", "1")),
                                    "R191 -> L409 (pair 3, near)": d(("R191", "2"), ("L409", "1")), "R191 -> L509 (pair 4, far)": d(("R191", "2"), ("L509", "1"))}
    return rep

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"; out = {"doc": __doc__, "geometry": geometry_report()}
    print(json.dumps(out["geometry"], indent=1))
    path = os.path.join(HERE, "results_rc2c_tapped.json")
    if os.path.exists(path): out.update({k: v for k, v in json.load(open(path)).items() if k in ("flat", "screen")})
    with ProcessPoolExecutor(2) as ex:
        if what in ("flat", "all"):
            jobs = [(s, l, a, m, None) for s in STACKS for l in LEVELS for a in ("OPT", "REF") for m, _ in C.MODELS]
            jobs += [(s, l, "OPT", m, 47.0) for s in STACKS for l in LEVELS for m, _ in C.MODELS]
            jobs += [(s, "full_hiL", a, m, None) for s in STACKS for a in ("OPT",) for m, _ in C.MODELS]
            jobs += [(s, "full_loL", "OPT", m, 47.0) for s in STACKS for m, _ in C.MODELS] + [(s, "full_loL", "REF", m, None) for s in STACKS for m, _ in C.MODELS]
            jobs += [(s, l, "OPT", m, None) for s in STACKS for l in ("tapped+pre", "tapped+out", "tapped+fe") for m in ("typical",)]
            out["flat"] = list(ex.map(_flat, jobs))
            for r in out["flat"]: print(f"{r['stack']:16s} {r['level']:6s} {r['asm']} RSPP {r['rspp']} {r['model']:13s} flat {r['flat_1_30']:.3f} dB g1 {r['g1']:+.2f} g7 {r['g7']:+.2f} g30 {r['g30']:+.2f} S11 {r['s11']:.1f} S22 {r['s22']:.1f}", flush=True)
            json.dump(out, open(path, "w"), indent=1)
        if what in ("screen", "all"):
            jobs = [(s, l, rs, T, True) for s in STACKS for l in LEVELS for rs in (22.0, 47.0) for T in (25, 60)]
            jobs += [(s, "full_hiL", rs, 60, True) for s in STACKS for rs in (22.0, 47.0)]
            out["screen"] = list(ex.map(_scr, jobs))
            for r in out["screen"]: print(f"{r['case']:60s} screen {r['screen']:.4f} at {r['f_MHz']:.0f} MHz, >1: {r['above1']}", flush=True)
            json.dump(out, open(path, "w"), indent=1)
