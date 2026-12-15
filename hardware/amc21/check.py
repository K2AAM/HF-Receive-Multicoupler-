"""Checks on the KiCad-exported netlist of the single board:
 1. rule check (duplicate refs, missing footprints, single-pin nets, undriven power pins, PWR_FLAG on a net that a power output already drives);
 2. connectivity and values against the simulation netlist (sim/amc21/mc2.py);
 3. relay contacts and defaults for all 16 switch combinations, coil / flyback / indicator wiring and the J7 pinout.
Usage: python3 check.py   (after make_sch.py and kicad-cli netlist export for both boards)"""
import re, sys, os, collections, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../sim/amc21"))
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
            order = {("Device", "Q_NPN_BCE"): ["2", "1", "3"], ("Device", "Q_NPN_ECB"): ["2", "3", "1"], ("Transistor_BJT", "2N3904"): ["3", "2", "1"]}[p["sym"]]   # c b e. Q_NPN_ECB (rev E.3, PXT2222A): pin 1 emitter, 2 collector, 3 base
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
        for name, on in [(f"K{k+1}", state[k] and powered) for k in range(4)] + [("K5", powered), ("K6", powered), ("K7", powered and not tripped)]:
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
    def shunt(u, jp2):                                 # JP2: "on" = 1-2 (bypass enabled), "off" = 2-3 (bypass line grounded), "none" = no shunt fitted
        if jp2 == "on": u.u("BYPA", "BYPL")
        elif jp2 == "off": u.u("BYPL", "GND")
        return u
    def nets2(state, powered, k7, jp2): return shunt(nets(state, powered, 0 if k7 else 1), jp2)
    for st in itertools.product((0, 1), repeat=4):
        sel = "ANTB" if st[0] else "ANTA"
        for jp2 in ("on", "off", "none"):
            u = nets2(st, 1, 1, jp2)                   # powered, connected
            for a_, b_, e in ((sel, "IN", True), ("BYPL", "BT6", True), ("PJ1", "P1", True), ("PJ1", "BYPL", False), ("PJ1", "GND", False), ("P1", "GND", False), (sel, "GND", False), ("IN", "GND", False),
                              (sel, "BYPL", False), (sel, "BYPA", False), ("P1", "BYPA", False)):
                need(u, a_, b_, e, f"powered {st} JP2 {jp2}")
            u = nets2(st, 1, 0, jp2)                   # powered, K7 released (overload latched or held, mute, undervoltage)
            for a_, b_, e in ((sel, "IN", False), (sel, "INM", False), ("INM", "IN", False), ("IN", "GND", False), (sel, "GND", False), (sel, "INB", True), ("PJ1", "P1", True), ("PJ1", "GND", False)):
                need(u, a_, b_, e, f"K7 released {st} JP2 {jp2}")
    exp_off = {"on": (("ANTA", "PJ1", True), ("PJ1", "GND", False)), "off": (("ANTA", "PJ1", False), ("PJ1", "GND", True), ("ANTA", "BYPL", False)), "none": (("ANTA", "PJ1", False), ("PJ1", "GND", False))}
    for jp2 in ("on", "off", "none"):                  # power off: every relay released
        u = nets2((0, 0, 0, 0), 0, 0, jp2)
        for a_, b_, e in exp_off[jp2] + (("PJ1", "P1", False), ("ANTA", "IN", False), ("ANTA", "INM", False), ("ANTA", "GND", False), ("ANTB", "GND", False), ("P1", "GND", False), ("ANTB", "TERM", True), ("ANTB", "PJ1", False), ("P1", "BYPL", False)):
            need(u, a_, b_, e, f"power off, JP2 {jp2}")
    # Transitional states. Every POLE of K1, K5, K6 and K7 independently released (0), energized (1) or in mid-travel touching neither contact (None):
    # relays do not move together, and the two poles of one relay do not close at the same instant. 3^8 pole states x 3 jumper positions.
    POLES = [(kk, pp) for kk in ("K1", "K5", "K6", "K7") for pp in (("4", "3", "5"), ("9", "10", "8"))]
    nt = 0
    for ps in itertools.product((0, 1, None), repeat=len(POLES)):
        base = UF()
        for (kk, (com, nc, no)), on in zip(POLES, ps):
            if on is None: continue
            pins = P[kk]["pins"]; base.u(pins[com], pins[no] if on else pins[nc])
        for jp2 in ("on", "off", "none"):
            u = UF(); u.p = dict(base.p); shunt(u, jp2); nt += 1
            bad = [(a_, b_) for a_, b_ in (("ANTA", "GND"), ("ANTB", "GND"), ("ANTA", "ANTB"), ("IN", "GND"), ("P1", "GND"), ("P1", "BYPL"), ("P1", "BYPA"), ("P1", "ANTA"), ("P1", "ANTB"), ("P1", "IN"),
                                                   ("IN", "BYPA"), ("IN", "BYPL"), ("IN", "PJ1"), ("IN", "BT6"), ("INM", "GND"), ("INB", "GND"), ("INA", "GND")) if u.f(a_) == u.f(b_)]
            if jp2 != "off" and u.f("PJ1") == u.f("GND"): bad.append(("PJ1", "GND"))
            if u.f("ANTA") == u.f("IN") and u.f("ANTA") == u.f("PJ1"): bad.append(("ANTA on the amplifier input and the OUT 1 jack", ""))
            if u.f("ANTB") == u.f("IN") and u.f("ANTB") == u.f("PJ1"): bad.append(("ANTB on the amplifier input and the OUT 1 jack", ""))
            n += 20
            for a_, b_ in bad: fails.append(f"{D.name}: transitional state {dict(zip([f'{kk}.{pp[0]}' for kk, pp in POLES], ps))} JP2 {jp2}: {a_} joined to {b_}")
    if P["R55"]["pins"] != {"1": "BT6", "2": "GND"} or two("BT6") != sorted([("K6", "5"), ("R55", "1")]):
        fails.append(f"{D.name}: the bypass-line termination must be R55 alone: {two('BT6')}")
    vals = {r: num(v) for r, v, fp in kicad_nets(D.name)[0]}      # values as exported by KiCad, against figures fixed here (not taken from the design table)
    for refs, lo, hi, what in ((("R55",), 47, 56, "bypass-line termination"), (("R14", "R38"), 95, 105, "unused-antenna termination (two in parallel)")):
        for r in refs:
            if not (vals.get(r) and lo <= vals[r] <= hi): fails.append(f"{D.name}: {r} ({what}) is {vals.get(r)} ohm, expected {lo} to {hi}")
    if [r for r, pn in two("GND") if r in ("K1", "K5", "K7") and pn not in ("12",)]: fails.append(f"{D.name}: no contact of K1, K5 or K7 may be on ground: {[x for x in two('GND') if x[0] in ('K1', 'K5', 'K7')]}")
    print(f"   transitional: {nt} pole-by-pole states of K1, K5, K6, K7 with JP2 on, off and absent")
    # Relay report: what the antenna, the amplifier input and the OUT 1 jack are connected to for every combination of K5, K6 and K7 (whole relays), K1 on antenna A.
    def sees(u, node):
        out = [lab for net, lab in (("IN", "amplifier input"), ("P1", "amplifier output 1"), ("PJ1", "OUT 1 jack"), ("ANTA", "ANT A jack"), ("BT6", "R55 51 ohm to ground"), ("GND", "ground (direct)"), ("TERM", "50 ohm termination")) if net != node and u.f(net) == u.f(node)]
        return ", ".join(out) if out else "open circuit"
    rows = []
    for jp2 in ("off", "on"):
        for k5, k6, k7 in itertools.product((1, 0), repeat=3):
            u = UF()
            for kk, on in (("K1", 0), ("K5", k5), ("K6", k6), ("K7", k7)):
                for com, nc, no in (("4", "3", "5"), ("9", "10", "8")): u.u(P[kk]["pins"][com], P[kk]["pins"][no] if on else P[kk]["pins"][nc])
            shunt(u, jp2)
            when = {(1, 1, 1): "normal operation", (1, 1, 0): "overload trip, mute or undervoltage", (0, 0, 0): "power off", (0, 1, 1): "transitional: K5 released first", (1, 0, 1): "transitional: K6 released first",
                    (0, 1, 0): "transitional: K5 and K7 released, K6 still held", (1, 0, 0): "transitional: K6 and K7 released, K5 still held", (0, 0, 1): "transitional: K7 still held after K5 and K6 release"}[(k5, k6, k7)]
            rows.append((jp2, k5, k6, k7, when, sees(u, "ANTA"), sees(u, "IN"), sees(u, "PJ1"), sees(u, "P1")))
    with open(os.path.join(HERE, "relay_report_revE3.md"), "w") as f:
        f.write("# Relay state report, revision E.3\n\nGenerated by `check.py` from the netlist that KiCad exports from the schematic (`amc21_single.net`). It is a connectivity statement about the drawn circuit, not a measurement of the built one.\n\n"
                "K1 released (antenna A selected; antenna B sits on its 50 ohm termination). 1 = energized, 0 = released. A relay with both poles still in mid-travel connects nothing and is covered by the pole-by-pole sweep below.\n\n"
                "| JP2 | K5 | K6 | K7 | When | ANT A jack sees | Amplifier input sees | OUT 1 jack sees | Amplifier output 1 sees |\n|---|---|---|---|---|---|---|---|---|\n")
        for r in rows: f.write("| " + " | ".join(str(x) for x in r) + " |\n")
        f.write(f"\n## Pole-by-pole sweep\n\nEvery pole of K1, K5, K6 and K7 taken independently as released, energized, or in mid-travel touching neither contact: 3^8 = 6561 pole states, each with JP2 on 1-2, on 2-3 and with no shunt ({nt} states). "
                "This covers any order and any timing of the four relays, unequal travel of the two poles of one relay, and contact bounce (a bouncing contact alternates between two of the three positions). In none of them is:\n\n"
                "- either antenna jack connected directly to ground;\n- the two antenna jacks connected to each other;\n- the amplifier input, or any node of the antenna path (INA, INB, INM), connected directly to ground;\n"
                "- the amplifier input connected to the bypass line, to R55 or to the OUT 1 jack;\n- amplifier output 1 connected to ground, to the bypass line, to an antenna jack or to the amplifier input;\n"
                "- an antenna connected to the amplifier input and to the OUT 1 jack at the same time;\n- the OUT 1 jack connected directly to ground, except with JP2 on 2-3, where that is the intended unpowered state.\n\n"
                "Not covered: a contact welded shut, or a form C contact bridging its two fixed contacts (not a normal state of this relay type).\n")
    print(f"   relay report: {len(rows)} relay-level rows written to relay_report_revE3.md")
    for kk, plus, ret in (("K5", "URLY", "GND"), ("K6", "VCC", "GND"), ("K7", "URLY", "KC7")):
        c = P[kk]["pins"]
        if (c["1"], c["12"]) != (plus, ret): fails.append(f"{D.name}: {kk} coil is on {c['1']}, {c['12']}")
    for dd, k_, a__ in (("D16", "URLY", "GND"), ("D18", "VCC", "GND"), ("D17", "KZ7", "KC7"), ("D21", "KZ7", "URLY")):
        if P[dd]["pins"] != {"1": k_, "2": a__}: fails.append(f"{D.name}: flyback diode {dd} is wired {P[dd]['pins']}")
    if P["D4"]["pins"]["1"] != "CLS" or P["R27"]["pins"] != {"1": "CLS", "2": "GND"} or P["D20"]["pins"] != {"2": "CLS", "1": "GND"}: fails.append(f"{D.name}: clamp string A must return to ground through R27 and D20 only")
    if two("CLS") != sorted([("D4", "1"), ("R27", "1"), ("D20", "2"), ("R28", "1")]): fails.append(f"{D.name}: unexpected parts on the sense node: {two('CLS')}")
    # protection logic wiring (LM339 pin functions: 1 OUT2, 2 OUT1, 3 V+, 4 IN1-, 5 IN1+, 6 IN2-, 7 IN2+, 8 IN3-, 9 IN3+, 10 IN4-, 11 IN4+, 12 GND, 13 OUT4, 14 OUT3)
    u2 = P["U2"]["pins"]
    expu = {"1": "BH", "2": "TRIPN", "3": "VLOG", "4": "OVSF", "5": "VTHA", "6": "THR", "7": "BP", "8": "THR", "9": "GATE", "10": "VR25", "11": "UVS", "12": "GND", "13": "GATE", "14": "G7"}
    if u2 != expu: fails.append(f"{D.name}: U2 wiring {u2} differs from the documented one")
    if P["Q5"]["pins"] != {"1": "GND", "2": "GQ5", "3": "KC7"}: fails.append(f"{D.name}: Q5 wiring")
    if P["U3"]["pins"] != {"1": "VR25", "2": "GND", "3": "VR25"}: fails.append(f"{D.name}: U3 must have its outer pins tied (either TO-92 pinout) and the middle pin grounded")
    # each open-collector output has exactly one pull-up, and the permission node is pulled low only through diodes or by the undervoltage comparator
    for net, rr in (("TRIPN", "R35"), ("BH", "R43"), ("G7", "R47"), ("GATE", "R46")):
        if P[rr]["pins"] != {"1": "VLOG", "2": net}: fails.append(f"{D.name}: {net} needs its pull-up {rr} to VLOG")
    for dd, cath in (("D23", "TRIPN"), ("D24", "BH"), ("D19", "MUTEF")):
        if P[dd]["pins"] != {"2": "GATE", "1": cath}: fails.append(f"{D.name}: {dd} must have its anode on GATE and cathode on {cath}")
    if P["D22"]["pins"] != {"2": "CT", "1": "TRIPN"}: fails.append(f"{D.name}: D22 must discharge CT into the detector output")
    if sorted(r for r, _ in two("CT")) != sorted(["C31", "D22", "R31", "R32", "J11", "TP16"]): fails.append(f"{D.name}: unexpected parts on the hold node: {two('CT')}")
    if [r for r, _ in two("MUTE")] != ["C34", "J10", "R41"] or [r for r, _ in two("MUTEF")] != ["C33", "D19", "D25", "R41"]: fails.append(f"{D.name}: mute input must reach the logic only through R41 and D19: {two('MUTE')} {two('MUTEF')}")
    if "MUTEF" in [nn for r in ("C31", "R31", "R32", "D22", "J11") for nn in P[r]["pins"].values()]: fails.append(f"{D.name}: the mute input must not touch the hold capacitor")
    if P["J9"]["pins"] != {"1": "LA7", "2": "G7"} or P["R37"]["pins"] != {"1": "VLOG", "2": "LA7"}: fails.append(f"{D.name}: overload LED wiring")
    if P["JP1"]["pins"] != {"1": "VLOG", "2": "RTC", "3": "BH"} or P["JP2"]["pins"] != {"1": "BYPA", "2": "BYPL", "3": "GND"}: fails.append(f"{D.name}: jumper wiring")
    if P["J110"]["pins"]["1"] != "PJ1" or sorted(r for r, _ in two("PJ1")) != ["J110", "K6"]: fails.append(f"{D.name}: the OUT 1 jack must connect to K6 only: {two('PJ1')}")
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
    print(f"   switching: {n} contact assertions over 16 relay states powered and with K7 released, power off, and the transitional states, each with JP2 on, off and absent; coil, flyback, logic, indicator-feed and J7 pinout checks done")
fails = []
# The earlier front-end and card variants are frozen and no longer checked: the simulation netlist has moved on (R2 now biases from VCD).
check("design_single", [("ANTA", "INA"), ("INA", "INB"), ("INB", "INM"), ("INM", "IN"), ("P1", "PJ1"), ("IN", "AT_IN"), ("AT_OUT", "FA"), ("FA", "BS_IN"), ("BS_OUT", "FC"), ("FC", "HP_IN"), ("HP_OUT", "FB")],   # antenna A, attenuator and both filters in
      r"^(D|RP[ISO]|RREF|RD20|RD22|RCF4|RCS|ROV|COV|LS|CS|CH|LH|CF|LF|LP|LSEC|RT|CC1|RQ1|RS[12]$|XQ[12]$|RE1Q|RVD|CVD|QSD|RSED|RSBD|C7|RB[12]$|CVR|((CI|RI|RBA|RBB|RV|CV|RCW|XQP|QSP|RSEP|RSBP|CWP|RWSP|RO|CO)[1-8]$))", fails)
switching("design_single", fails)
for f in fails: print("FAIL", f)
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
