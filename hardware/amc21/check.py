"""Checks on the KiCad-exported netlists:
 1. rule check (duplicate refs, missing footprints, single-pin nets, undriven power pins);
 2. connectivity and values against the simulation netlist (sim/amc21/mc2.py).
Usage: python3 check.py   (after make_sch.py and kicad-cli netlist export for both boards)"""
import re, sys, os, collections, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../sim/amc21"))
import mc2, copy
SI = dict(p=1e-12, n=1e-9, u=1e-6, m=1e-3, k=1e3, M=1e6)
def num(s):
    m = re.match(r"\s*([0-9.]+(?:e[-+]?\d+)?)\s*(Meg|[pnumkM])?", s)
    if not m: return None
    return float(m.group(1)) * (1e6 if m.group(2) == "Meg" else SI.get(m.group(2), 1))
def kicad_nets(name):
    txt = open(f"{name}.net").read()
    comps = re.findall(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "([^"]*)"\)', txt)
    nets = {}
    for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\(net \(code|\Z)', txt, re.S):
        nets[m.group(1).lstrip("/")] = re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "[^"]*"\))? \(pintype "([^"]+)"\)', m.group(2))
    return comps, nets
class UF:
    def __init__(s): s.p = {}
    def f(s, x):
        s.p.setdefault(x, x)
        while s.p[x] != x: s.p[x] = s.p[s.p[x]]; x = s.p[x]
        return x
    def u(s, a, b): s.p[s.f(a)] = s.f(b)
def sim_elements(pushpull=True):
    P = copy.deepcopy(mc2.BASE); P.update(FE=dict(bsf=1, hpf=1))
    if pushpull: P.update(RCW=33, RWS=68)
    net = mc2.build(P); net = net[net.index("VCC vcc"):]      # skip model/subckt definitions
    el = {}
    for ln in net.splitlines():
        t = ln.split()
        if not t or t[0][0] in "*.": continue
        n = t[0]
        if n[0] in "RCLDIV": el[n] = (t[1:3], t[3] if len(t) > 3 else "")
        elif n[0] in "QX": el[n] = (t[1:4], t[4])
    return el
# simulation-only elements: series-loss resistors and parasitic inductors are shorts; the rest are ignored
SIM_SHORT = r"^(RS[123]x|RH[12]|RF[123]|LBS\d+|LCA|LCB|LO\d+|RLINK)$"
SIM_IGNORE = r"^(CGDT|CT[12]|CBS\d+|CPC\d+|CADJ\d+|CES\d+|RBLD|RZ.*|VCC|VREFS|RVR|KT)$"
def check(modname, merges, sim_filter, fails):
    D = importlib.import_module(modname).D
    comps, nets = kicad_nets(D.name)
    print(f"== {D.name}: {len(comps)} components, {len(nets)} nets, {sum(len(v) for v in nets.values())} pin connections")
    # ---- 1. rule check
    for r, n in collections.Counter(c[0] for c in comps).items():
        if n > 1: fails.append(f"{D.name}: duplicate reference {r}")
    for r, v, fp in comps:
        if not fp: fails.append(f"{D.name}: {r} has no footprint")
    for n, nodes in nets.items():
        types = [t for _, _, t in nodes]
        if len(nodes) < 2: fails.append(f"{D.name}: net {n} has a single pin {nodes}")
        if types.count("power_out") > 1: fails.append(f"{D.name}: net {n} has multiple drivers")
        if "power_in" in types and "power_out" not in types and n not in D.flags: fails.append(f"{D.name}: net {n} power input not driven")
    pin_net = {(r, p): n for n, nodes in nets.items() for r, p, _ in nodes}
    for p in D.P:      # schematic file agrees with the design table, pin by pin
        for pn, net in p["pins"].items():
            if pin_net.get((p["ref"], pn)) != net: fails.append(f"{D.name}: {p['ref']} pin {pn} is on {pin_net.get((p['ref'], pn))}, table says {net}")
    # ---- 2. against the simulation
    el = sim_elements(); plain = sim_elements(False); su = UF(); du = UF()   # connectivity vs the push-pull netlist (has every part); values vs the plain one
    for n, (nodes, v) in el.items():
        if re.match(SIM_SHORT, n): su.u(nodes[0], nodes[1])
    for a_, b_ in merges: du.u(a_, b_)
    s2d, d2s = {su.f("0"): du.f("GND")}, {du.f("GND"): su.f("0")}
    def bind(s, d):
        s, d = su.f(s), du.f(d)
        if s2d.get(s, d) != d or d2s.get(d, s) != s: return False
        s2d[s] = d; d2s[d] = s; return True
    def ok(s, d):
        s, d = su.f(s), du.f(d); return s2d.get(s, d) == d and d2s.get(d, s) == s
    todo = []; used = set()
    for p in D.P:
        g = p.get("gen")
        if not g: continue
        if g == "LP+LSEC":
            used |= {"LP", "LSEC"}
            # T1 is a 1:2 autotransformer on the board (winding A = pins 1-2 input to ground, winding B = pins 4-3 input to S);
            # the simulation models the same 1:2 ratio as two windings to ground. Check input, ground and S, and the tap.
            todo.append((p["ref"], [(el["LP"][0][0], p["pins"]["1"]), (el["LP"][0][1], p["pins"]["2"])], None))
            todo.append((p["ref"], [(el["LSEC"][0][0], p["pins"]["3"]), (el["LSEC"][0][1], p["pins"]["2"])], None))
            if p["pins"]["4"] != p["pins"]["1"]: fails.append(f"{D.name}: T1 pin 4 must join pin 1 (autotransformer tap)")
            continue
        if g not in el: fails.append(f"{D.name}: {p['ref']} names simulation element {g}, which does not exist"); continue
        used.add(g); nodes, val = el[g]
        if g[0] in "QX":
            order = {("Device", "Q_NPN_BCE"): ["2", "1", "3"], ("Transistor_BJT", "2N3904"): ["3", "2", "1"]}[p["sym"]]   # c b e
            todo.append((p["ref"], list(zip(nodes, [p["pins"][k] for k in order])), None))
        elif g[0] == "D":
            todo.append((p["ref"], [(nodes[0], p["pins"]["2"]), (nodes[1], p["pins"]["1"])], None))      # anode, cathode
        else:
            a1, a2 = p["pins"]["1"], p["pins"]["2"]
            todo.append((p["ref"], [(nodes[0], a1), (nodes[1], a2)], [(nodes[0], a2), (nodes[1], a1)]))
            sv, dv = num(plain[g][1] if g in plain else val), num(p["value"])
            if sv and dv and abs(sv - dv) / sv > 0.03 and not p["dnp"] and "link" not in p["mpn"]:
                fails.append(f"{D.name}: {p['ref']} value {p['value']} differs from simulation {g} = {val}")
    progress = True
    while todo and progress:
        progress = False; rest = []
        for ref, A, B in todo:
            ca = all(ok(s, d) for s, d in A); cb = B is not None and all(ok(s, d) for s, d in B)
            known = lambda X: sum(su.f(s) in s2d or du.f(d) in d2s for s, d in X)
            if ca and not cb: [bind(s, d) for s, d in A]; progress = True
            elif cb and not ca: [bind(s, d) for s, d in B]; progress = True
            elif not ca and not cb: fails.append(f"{D.name}: {ref} connections do not match the simulation ({A})"); progress = True
            elif B is None: [bind(s, d) for s, d in A]; progress = True
            elif su.f(A[0][0]) == su.f(A[1][0]) or du.f(A[0][1]) == du.f(A[1][1]):
                (su.f(A[0][0]) == su.f(A[1][0])) == (du.f(A[0][1]) == du.f(A[1][1])) or fails.append(f"{D.name}: {ref} shorted in one netlist only"); [bind(s, d) for s, d in A]; progress = True
            else: rest.append((ref, A, B))
        todo = rest
    for ref, A, B in todo: fails.append(f"{D.name}: {ref} could not be resolved against the simulation")
    missing = [n for n in el if re.match(sim_filter, n) and n not in used and not re.match(SIM_SHORT, n) and not re.match(SIM_IGNORE, n)]
    if missing: fails.append(f"{D.name}: simulation elements with no part on the board: {missing}")
    print(f"   matched {len(used)} simulation elements to parts; {len([p for p in D.P if not p.get('gen')])} parts are board-only (connectors, supply, test points)")
fails = []
# both filters switched in: SW1/SW2 position A
check("design_fe", [("IN", "BS_IN"), ("BS_OUT", "FA"), ("FA", "HP_IN"), ("HP_OUT", "FB")],
      r"^(D|LS|CS|CH|LH|CF|LF|LP|LSEC|RT|CC1|RQ1|RS[12]$|XQ[12]$|RE1Q|RVD|CVD|QSD|RSED|RSBD|C7|RB[12]$|CVR)", fails)
check("design_card", [], r"^(CI|RI|RBA|RBB|RV|CV|RCW|XQP|QSP|RSEP|RSBP|CWP|RWSP|RO|CO)[1-4]$", fails)
check("design_single", [("IN", "BS_IN"), ("BS_OUT", "FA"), ("FA", "HP_IN"), ("HP_OUT", "FB")],
      r"^(D|LS|CS|CH|LH|CF|LF|LP|LSEC|RT|CC1|RQ1|RS[12]$|XQ[12]$|RE1Q|RVD|CVD|QSD|RSED|RSBD|C7|RB[12]$|CVR|((CI|RI|RBA|RBB|RV|CV|RCW|XQP|QSP|RSEP|RSBP|CWP|RWSP|RO|CO)[1-8]$))", fails)
for f in fails: print("FAIL", f)
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
