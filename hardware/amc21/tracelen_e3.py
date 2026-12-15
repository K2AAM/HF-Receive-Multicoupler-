"""Track lengths of the revision E.3 driver and of port 1, from the routed board, in the form sim/amc21/reve3.py reads (tracelen_revE3.json).
Usage: /usr/bin/python3 tracelen_e3.py board.kicad_pcb tracelen_revE3.json
PXT2222A pins: 1 emitter, 2 collector, 3 base. Lengths are shortest copper paths between pad centres, in mm (tracelen.analyse)."""
import sys, json, tracelen
P = {"E1Q": [("Q1 emitter to R6 (Q2 base stopper, far pad)", ("Q1", "1"), ("R6", "1")), ("R6 to R5", ("R6", "1"), ("R5", "1")), ("Q1 emitter to D26 anode", ("Q1", "1"), ("D26", "2")), ("D27 cathode to R6 far pad", ("D27", "1"), ("R6", "1")), ("D26 anode to test point TP4", ("D26", "2"), ("TP4", "1"))],
     "B1C": [("D26 cathode to R4 far pad", ("D26", "1"), ("R4", "1")), ("R4 far pad to C14 (coupling capacitor from T1)", ("R4", "1"), ("C14", "2"))],
     "B1Q": [("R4 to Q1 base", ("R4", "2"), ("Q1", "3"))], "B2Q": [("R6 to Q2 base", ("R6", "2"), ("Q2", "3"))],
     "E2Q": [("Q2 emitter to D27 anode", ("Q2", "1"), ("D27", "2")), ("D27 anode to Q3 collector (current sink)", ("D27", "2"), ("Q3", "3")), ("Q2 emitter to C16 (bus coupling capacitor)", ("Q2", "1"), ("C16", "1")), ("D27 anode to D28 cathode (sink clamp)", ("D27", "2"), ("D28", "1")), ("D28 cathode to test point TP3", ("D28", "1"), ("TP3", "1"))],
     "SBD": [("Q3 base to D28 anode", ("Q3", "2"), ("D28", "2")), ("Q3 base to R9", ("Q3", "2"), ("R9", "1"))],
     "VCD": [("Q1 collector to C15", ("Q1", "2"), ("C15", "1")), ("Q2 collector to C24", ("Q2", "2"), ("C24", "1")), ("Q1 collector to Q2 collector", ("Q1", "2"), ("Q2", "2"))],
     "CFD": [("C7 to R56 (damper)", ("C7", "2"), ("R56", "1"))],
     "B1": [("R110 (port 1 base stopper) to Q110 base", ("R110", "2"), ("Q110", "3"))],
     "E1": [("Q110 emitter to R118 (47 ohm output)", ("Q110", "1"), ("R118", "1")), ("Q110 emitter to Q111 collector (sink)", ("Q110", "1"), ("Q111", "3"))],
     "VC1": [("Q110 collector to R114 (link)", ("Q110", "2"), ("R114", "2"))], "VR1": [("R114 (link) to C111 (decoupler)", ("R114", "1"), ("C111", "1"))],
     "B8": [("R180 (port 8 base stopper) to Q180 base", ("R180", "2"), ("Q180", "3"))], "E8": [("Q180 emitter to R188 (47 ohm output)", ("Q180", "1"), ("R188", "1")), ("Q180 emitter to Q181 collector (sink)", ("Q180", "1"), ("Q181", "3"))]}
tracelen.PAIRS = P
r = tracelen.analyse(sys.argv[1]); g = lambda net, k: r[net]["paths_mm"][k]
drv = dict(topo='E3', b1c_feed=g("B1C", "R4 far pad to C14 (coupling capacitor from T1)"), r4_b1=g("B1Q", "R4 to Q1 base"), d26_k=g("B1C", "D26 cathode to R4 far pad"), d26_a=g("E1Q", "Q1 emitter to D26 anode"),
           e1_r6=g("E1Q", "Q1 emitter to R6 (Q2 base stopper, far pad)"), e1_r5=g("E1Q", "R6 to R5"), e1_tp=g("E1Q", "D26 anode to test point TP4"), r6_b2=g("B2Q", "R6 to Q2 base"), d27_k=g("E1Q", "D27 cathode to R6 far pad"),
           d27_a=g("E2Q", "Q2 emitter to D27 anode"), e2_q3=g("E2Q", "D27 anode to Q3 collector (current sink)"), e2_c16=g("E2Q", "Q2 emitter to C16 (bus coupling capacitor)"), e2_d28=g("E2Q", "D27 anode to D28 cathode (sink clamp)"),
           e2_tp=g("E2Q", "D28 cathode to test point TP3"), sbd_q3=g("SBD", "Q3 base to D28 anode"))
drv['d28_mm'] = drv['e2_d28'] + drv['sbd_q3']
par2 = dict(port_b=g("B1", "R110 (port 1 base stopper) to Q110 base"), port_e_ro=g("E1", "Q110 emitter to R118 (47 ohm output)"), port_e_sink=g("E1", "Q110 emitter to Q111 collector (sink)"),
            port_c=g("VC1", "Q110 collector to R114 (link)") + g("VR1", "R114 (link) to C111 (decoupler)") + 7.62, drv_c1=g("VCD", "Q1 collector to C15"), drv_c2=g("VCD", "Q2 collector to C24"))
assert abs(par2['port_b'] - g("B8", "R180 (port 8 base stopper) to Q180 base")) < 0.01 and abs(par2['port_e_ro'] - g("E8", "Q180 emitter to R188 (47 ohm output)")) < 0.01, "ports 1 and 8 differ"
r["driver"] = {k: (v if isinstance(v, str) else round(v, 2)) for k, v in drv.items()}; r["par2"] = {k: round(v, 2) for k, v in par2.items()}
r["note"] = "port_c counts the wire link R114 (7.62 mm) as track; the model adds one lead inductance for it as well"
json.dump(r, open(sys.argv[2], "w"), indent=1)
print("driver:", r["driver"]); print("ports:", r["par2"])
