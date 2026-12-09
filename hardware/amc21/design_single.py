"""Single 8-port board: the front-end circuit plus eight output ports on one PCB.
Built from the front-end table (design_fe.py) with the card links removed, then eight ports added.
Net names follow sim/amc21/mc2.py; ports 1-4 hang on bus half A, ports 5-8 on half B."""
import copy
from common import *
import design_fe
D = Design("amc21_single", "HF receive multicoupler - single 8-port board", "AMC-21 architecture, 12 V, eight outputs on one board")
DROP = {"J2", "J3", "J4", "J5", "MH1", "MH2", "MH3", "MH4"}
RENAME = {"JA": "BUSA", "JB": "BUSB"}
by_ref = {p["ref"]: p for p in design_fe.D.P}
for title, ncol, refs in design_fe.D.sections:
    keep = [r for r in refs if r not in DROP]
    if not keep: continue
    D.section(title.replace("BUS OUTPUTS TO CARDS", "BUS FEED (2.2 ohm to each half of the bus)"), ncol)
    for r in keep:
        p = copy.deepcopy(by_ref[r]); p["pins"] = {k: RENAME.get(v, v) for k, v in p["pins"].items()}
        D.P.append(p); D.sections[-1][2].append(r)
a = D.add
D.section("PORT SUPPLY DECOUPLING AND MOUNTING", 9)
a("C22", CPOL, "47u 25V", FP["E5"], {"1": "VCC", "2": "GND"}, "Panasonic ECA-1EM470", "On the port VCC rail")
a("C23", CAP, "100n X7R", FP["CK"], {"1": "VCC", "2": "GND"}, "KEMET C320C104K5R5TA", "On the port VCC rail")
for i in range(6):
    a(f"MH{i+1}", MHS, "M3", FP["MH"], {"1": "GND"}, "-")
for i in range(1, 9):
    b = 100 + i * 10; bus = "BUSA" if i <= 4 else "BUSB"
    D.section(f"PORT {i}", 8)
    a(f"C{b}", CAP, "220n film", FP["CF"], {"1": bus, "2": f"PI{i}"}, "WIMA MKS2 0.22 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CI{i}")
    a(f"R{b}", RES, "100", FP["R"], {"1": f"PI{i}", "2": f"B{i}"}, mfr25("100R"), "Base stopper: mount at the transistor", gen=f"RI{i}")
    a(f"R{b+1}", RES, "3.3k", FP["R"], {"1": f"B{i}", "2": "VCC"}, mfr25("3K3"), gen=f"RBA{i}")
    a(f"R{b+2}", RES, "4.7k", FP["R"], {"1": f"B{i}", "2": "GND"}, mfr25("4K7"), gen=f"RBB{i}")
    a(f"R{b+3}", RES, "4.7", FP["R"], {"1": "VCC", "2": f"VR{i}"}, mfr25("4R7"), gen=f"RV{i}")
    a(f"C{b+1}", CAP, "100n X7R", FP["CK"], {"1": f"VR{i}", "2": "GND"}, "KEMET C320C104K5R5TA", gen=f"CV{i}")
    a(f"R{b+4}", RES, "0R link", FP["R"], {"1": f"VR{i}", "2": f"VC{i}"}, "wire link / " + mfr25("33R"), "Fit a wire link for the plain stage; 33 ohm for push-pull", gen=f"RCW{i}")
    a(f"Q{b}", QRF, "BFQ19S", FP["QRF"], {"2": f"VC{i}", "1": f"B{i}", "3": f"E{i}"}, BFQ, "31 mA", gen=f"XQP{i}")
    a(f"Q{b+1}", Q92, "2N4401", FP["Q92"], {"3": f"E{i}", "2": f"SBP{i}", "1": f"SEP{i}"}, N4401, "Current sink", gen=f"QSP{i}")
    a(f"R{b+5}", RES, "33", FP["R"], {"1": f"SEP{i}", "2": "GND"}, mfr25("33R"), gen=f"RSEP{i}")
    a(f"R{b+6}", RES, "100", FP["R"], {"1": f"SBP{i}", "2": "VREF"}, mfr25("100R"), "1k for push-pull", gen=f"RSBP{i}")
    a(f"C{b+2}", CAP, "10n", FP["CK"], {"1": f"VC{i}", "2": f"SWP{i}"}, "KEMET Goldmax 10 nF X7R (candidate)", "Push-pull option only: do not fit for the plain stage", gen=f"CWP{i}", dnp=True)
    a(f"R{b+7}", RES, "68", FP["R"], {"1": f"SWP{i}", "2": f"SBP{i}"}, mfr25("68R"), "Push-pull option only: do not fit for the plain stage", gen=f"RWSP{i}", dnp=True)
    a(f"R{b+8}", RES, "47", FP["R"], {"1": f"E{i}", "2": f"OC{i}"}, mfr25("47R"), "Sets the 50 ohm output match", gen=f"RO{i}")
    a(f"C{b+3}", CAP, "1u film", FP["CF"], {"1": f"OC{i}", "2": f"P{i}"}, "WIMA MKS2 1.0 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CO{i}")
    a(f"J{b}", CONN2, f"OUT {i} (coax to panel BNC)", FP["COAX"], {"1": f"P{i}", "2": "GND"}, "RG-316 pigtail to panel BNC")
D.flags = ["GND", "VCC", "UIN", "J6A"]
D.paper = ("A1", 841.0, 594.0)
D.notes = ("Single 8-port board. Net names = sim/amc21/mc2.py node names; SimName field = simulation element.\\n"
           "Plain port stage: wire link at Rx4, 100 ohm at Rx6, leave Cx2 and Rx7 out. Push-pull option: Rx4 = 33, Rx6 = 1k, Cx2 = 10n, Rx7 = 68.\\n"
           "Simulated design, hardware unbuilt. BFQ19S pinout confirmed against the Infineon datasheet (1 = B, 2 = C, 3 = E).")
