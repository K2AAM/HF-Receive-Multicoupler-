"""Checks on the KiCad-exported netlist of the single board:
 1. rule check (duplicate refs, missing footprints, single-pin nets, undriven power pins, PWR_FLAG on a net that a power output already drives);
 2. connectivity and values against the simulation netlist (sim/amc21/mc2.py);
 3. relay contacts and defaults for all 16 switch combinations, coil / flyback / indicator wiring and the J7 pinout.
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
    P = copy.deepcopy(mc2.BASE); P.update(FE=dict(att=1, bsf=1, hpf=1))
    if pushpull: P.update(RCW=33, RWS=68)
    net = mc2.build(P); net = net[net.index("\nVCC "):]      # skip model/subckt definitions
    el = {}
    for ln in net.splitlines():
        t = ln.split()
        if not t or t[0][0] in "*.": continue
        n = t[0]
        if n[0] in "RCLDIV": el[n] = (t[1:3], t[3] if len(t) > 3 else "")
        elif n[0] in "QX": el[n] = (t[1:4], t[4])
    return el
# simulation-only elements: series-loss resistors and parasitic inductors are shorts; the rest are ignored
SIM_SHORT = r"^(RS[123]x|RH[12]|RF[123]|LBS\d+|LCA|LCB|LO\d+|RLINK|RK\w+|LK\w+|RRL\w+|LRL\w+)$"      # relay contacts and rail trace included
SIM_IGNORE = r"^(CGDT|CT[12]|CBS\d+|CPC\d+|CADJ\d+|CES\d+|RBLD|RZ.*|CZ\d+|LZ\d+|CK\w+|VCC|VREFS|RVR|KT)$"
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
        if "power_out" in types and n in D.flags: fails.append(f"{D.name}: net {n} has a PWR_FLAG and a power-output pin (ERC pin conflict)")
    # ERC-equivalent pin rules on the exported netlist (KiCad 7 has no command-line ERC): KiCad's default error pairs are
    # output-output, output-power output and power output-power output; a pin left on a net of its own is reported as unconnected.
    for n, nodes in nets.items():
        drivers = [f"{r}.{p}" for r, p, t in nodes if t in ("output", "power_out")]
        if len(drivers) > 1: fails.append(f"{D.name}: net {n} has conflicting drivers {drivers}")
        if n.startswith("unconnected-"): fails.append(f"{D.name}: unconnected pin {nodes}")
    ptypes = collections.Counter(t for nodes in nets.values() for _, _, t in nodes)
    print("   pin types:", dict(ptypes), "| nets with a power input:", sorted(n for n, nodes in nets.items() if any(t == "power_in" for _, _, t in nodes)))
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
def switching(modname, fails):
    """Section 3: every relay state, from the design table (which section 1 has just proved equal to the exported netlist)."""
    import itertools
    D = importlib.import_module(modname).D; P = {p["ref"]: p for p in D.P}
    def nets(state, powered=1, tripped=0):
        """state = K1..K4. K5 and K6 are energized whenever the unit is powered; K7 is energized when powered and neither tripped nor muted."""
        u = UF()
        for name, on in [(f"K{k+1}", state[k]) for k in range(4)] + [("K5", powered), ("K6", powered), ("K7", powered and not tripped)]:
            pins = P[name]["pins"]
            for com, nc, no in (("4", "3", "5"), ("9", "10", "8")): u.u(pins[com], pins[no] if on else pins[nc])
        return u
    n = 0
    for st in itertools.product((0, 1), repeat=4):
        u = nets(st); j = lambda a, b: u.f(a) == u.f(b); ant, att, bs, hp = st; want = []
        sel, oth = ("ANTB", "ANTA") if ant else ("ANTA", "ANTB")
        want += [(sel, "IN", True), (oth, "TERM", True), (oth, "IN", False), (sel, "TERM", False)]
        for on, a, b, i, o in ((att, "IN", "FA", "AT_IN", "AT_OUT"), (bs, "FA", "FC", "BS_IN", "BS_OUT"), (hp, "FC", "FB", "HP_IN", "HP_OUT")):
            want += [(a, i, bool(on)), (o, b, bool(on)), (a, b, not on)]         # network in the path, or both of its ends lifted and the bypass closed
            if not on: want += [(i, a, False), (i, b, False), (o, a, False), (o, b, False)]
        want += [("IN", "GND", False), ("FA", "GND", False), ("FB", "GND", False), ("ANTA", "ANTB", False)]
        for a, b, exp in want:
            n += 1
            if j(a, b) != exp: fails.append(f"{D.name}: relays {st} (ANT B, ATT, AM REJECT, HPF): {a} and {b} {'should' if exp else 'should not'} be joined")
    def two(net):   # parts with a pin on this net
        return sorted((p["ref"], pn) for p in D.P for pn, nn in p["pins"].items() if nn == net)
    def need(u, a, b, exp, what):
        nonlocal n; n += 1
        if (u.f(a) == u.f(b)) != exp: fails.append(f"{D.name}: {what}: {a} and {b} {'should' if exp else 'should not'} be joined")
    for st in itertools.product((0, 1), repeat=4):
        sel = "ANTB" if st[0] else "ANTA"
        u = nets(st)                                   # powered, not tripped
        for a_, b_, e in ((sel, "IN", True), ("BYPL", "GND", True), ("P1", "BYPL", False), ("P1", "GND", False)): need(u, a_, b_, e, f"powered {st}")
        u = nets(st, tripped=1)                        # overload trip holding
        for a_, b_, e in ((sel, "IN", False), ("IN", "GND", True), (sel, "GND", False), (sel, "INB", True)): need(u, a_, b_, e, f"tripped {st}")
    u = nets((0, 0, 0, 0), powered=0)                  # power off: every relay released
    for a_, b_, e in (("ANTA", "P1", True), ("ANTA", "IN", False), ("ANTA", "GND", False), ("P1", "GND", False), ("ANTB", "TERM", True), ("BYPL", "IN", False)): need(u, a_, b_, e, "power off")
    for kk, plus, ret in (("K5", "URLY", "GND"), ("K6", "VCC", "GND"), ("K7", "URLY", "KC7")):
        c = P[kk]["pins"]
        if (c["1"], c["12"]) != (plus, ret): fails.append(f"{D.name}: {kk} coil is on {c['1']}, {c['12']}")
    for dd, plus, ret in (("D16", "URLY", "GND"), ("D18", "VCC", "GND"), ("D17", "URLY", "KC7")):
        if P[dd]["pins"] != {"1": plus, "2": ret}: fails.append(f"{D.name}: flyback diode {dd} is wired {P[dd]['pins']}")
    if P["D4"]["pins"]["1"] != "CLS" or P["R27"]["pins"] != {"1": "CLS", "2": "GND"} or P["D20"]["pins"] != {"2": "CLS", "1": "GND"}: fails.append(f"{D.name}: clamp string A must return to ground through R27 and D20 only")
    if two("CLS") != sorted([("D4", "1"), ("R27", "1"), ("D20", "2"), ("R28", "1")]): fails.append(f"{D.name}: unexpected parts on the sense node: {two('CLS')}")
    if P["Q4"]["pins"] != {"3": "HOLD", "2": "QB4", "1": "GND"} or P["Q5"]["pins"] != {"1": "GND", "2": "GQ5", "3": "KC7"} or P["Q6"]["pins"] != {"1": "GND", "2": "KC7", "3": "LK7"}: fails.append(f"{D.name}: trip transistor wiring changed")
    if P["J9"]["pins"] != {"1": "LA7", "2": "LK7"} or P["R37"]["pins"] != {"1": "URLY", "2": "LA7"}: fails.append(f"{D.name}: overload LED wiring")
    if P["J10"]["pins"] != {"1": "MUTE", "2": "GND"} or P["D19"]["pins"] != {"2": "GQ5", "1": "MUTE"} or two("MUTE") != sorted([("J10", "1"), ("D19", "1"), ("C33", "1")]): fails.append(f"{D.name}: mute input must reach the gate only through D19")
    j7 = P["J7"]["pins"]
    exp = {"1": "GND", "2": "LEDA", "3": "KC1", "4": "LA1", "5": "KC2", "6": "LA2", "7": "KC3", "8": "LA3", "9": "KC4", "10": "LA4"}
    if j7 != exp: fails.append(f"{D.name}: J7 pinout {j7} differs from the documented one")
    for k in range(1, 5):
        c = P[f"K{k}"]["pins"]
        if (c["1"], c["12"]) != ("URLY", f"KC{k}"): fails.append(f"{D.name}: K{k} coil is on {c['1']}, {c['12']}")
        if two(f"KC{k}") != sorted([(f"K{k}", "12"), (f"D{11+k}", "2"), ("J7", str(1 + 2 * k))]): fails.append(f"{D.name}: KC{k} carries {two(f'KC{k}')}")
        if P[f"D{11+k}"]["pins"] != {"1": "URLY", "2": f"KC{k}"}: fails.append(f"{D.name}: flyback diode D{11+k} must have its cathode on URLY and anode on KC{k}")
        if two(f"LA{k}") != sorted([(f"R{18+k}", "2"), ("J7", str(2 + 2 * k))]): fails.append(f"{D.name}: LA{k} carries {two(f'LA{k}')} (each LED needs its own resistor and nothing else)")
        if P[f"R{18+k}"]["pins"]["1"] != "URLY": fails.append(f"{D.name}: R{18+k} must feed from URLY")
    if P["R25"]["pins"] != {"1": "VCC", "2": "URLY"} or P["C25"]["pins"]["1"] != "URLY": fails.append(f"{D.name}: the relay rail URLY must come from VCC through R25, with C25 on it")
    if [r for r, _ in two("URLY") if r[0] == "J" and r not in ()]: fails.append(f"{D.name}: URLY must not reach a connector unlimited")
    if not {"C28", "C29"} <= {r for r, _ in two("URLY")}: fails.append(f"{D.name}: the relay rail needs its RF bypasses C28 and C29")
    if [r for r, _ in two("UIN") if r not in ("L10", "C26", "C19", "U1", "TP7")]: fails.append(f"{D.name}: unexpected parts on the raw regulator input: {two('UIN')}")
    if two("LEDA") != sorted([("R13", "2"), ("J7", "2")]): fails.append(f"{D.name}: LEDA carries {two('LEDA')}")
    if any(nn == "VREF" for nn in j7.values()) or [r for r, _ in two("VREF") if r.startswith("J")]: fails.append(f"{D.name}: VREF must not reach a connector")
    print(f"   switching: {n} contact assertions over 16 relay states; coil, flyback, indicator-feed and J7 pinout checks done")
fails = []
# The earlier front-end and card variants are frozen and no longer checked: the simulation netlist has moved on (R2 now biases from VCD).
check("design_single", [("ANTA", "INA"), ("INA", "INB"), ("INB", "IN"), ("IN", "AT_IN"), ("AT_OUT", "FA"), ("FA", "BS_IN"), ("BS_OUT", "FC"), ("FC", "HP_IN"), ("HP_OUT", "FB")],   # antenna A, attenuator and both filters in
      r"^(D|RP[ISO]|RREF|RD20|RD22|RCS|LS|CS|CH|LH|CF|LF|LP|LSEC|RT|CC1|RQ1|RS[12]$|XQ[12]$|RE1Q|RVD|CVD|QSD|RSED|RSBD|C7|RB[12]$|CVR|((CI|RI|RBA|RBB|RV|CV|RCW|XQP|QSP|RSEP|RSBP|CWP|RWSP|RO|CO)[1-8]$))", fails)
switching("design_single", fails)
for f in fails: print("FAIL", f)
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
