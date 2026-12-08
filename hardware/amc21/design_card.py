"""4-port output card. Nets follow sim/amc21/mc2.py (ports 1-4 on bus half A)."""
from common import *
D = Design("amc21_card", "HF receive multicoupler - 4-port output card", "AMC-21 architecture, one follower and current sink per port")
a = D.add
D.section("BUS AND POWER IN, SINK REFERENCE", 9)
a("J1", CONN2, "BUS IN (coax from front end)", FP["COAX"], {"1": "BUSIN", "2": "GND"}, "RG-316, under 50 mm")
a("J2", CONN2, "+12 V IN", FP["PWR"], {"1": "VCC", "2": "GND"}, "wire")
a("C1", CPOL, "47u 25V", FP["E5"], {"1": "VCC", "2": "GND"}, "Panasonic ECA-1EM470")
a("C2", CAP, "100n X7R", FP["CK"], {"1": "VCC", "2": "GND"}, "KEMET C320C104K5R5TA")
a("R1", RES, "2k", FP["R"], {"1": "VCC", "2": "VREF"}, mfr25("2K"), "About 5 mA through the LED")
a("D1", LED, "red LED (1.8 V)", FP["LED"], {"2": "VREF", "1": "GND"}, "standard red 3 mm LED, e.g. Kingbright WP710A10ID", "Sink reference, local to this card")
a("C3", CPOL, "10u 25V", FP["E5"], {"1": "VREF", "2": "GND"}, "Panasonic ECA-1EM100", gen="CVR")
a("TP1", TPS, "VCC", FP["TP"], {"1": "VCC"}, "Keystone 5000"); a("TP2", TPS, "VREF", FP["TP"], {"1": "VREF"}, "Keystone 5000"); a("TP3", TPS, "GND", FP["TP"], {"1": "GND"}, "Keystone 5000")
for i in range(1, 5):
    b = i*10
    D.section(f"PORT {i}", 8)
    a(f"C{b}", CAP, "220n film", FP["CF"], {"1": "BUSIN", "2": f"PI{i}"}, "WIMA MKS2 0.22 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CI{i}")
    a(f"R{b}", RES, "100", FP["R"], {"1": f"PI{i}", "2": f"B{i}"}, mfr25("100R"), "Base stopper: mount at the transistor", gen=f"RI{i}")
    a(f"R{b+1}", RES, "3.3k", FP["R"], {"1": f"B{i}", "2": "VCC"}, mfr25("3K3"), gen=f"RBA{i}")
    a(f"R{b+2}", RES, "4.7k", FP["R"], {"1": f"B{i}", "2": "GND"}, mfr25("4K7"), gen=f"RBB{i}")
    a(f"R{b+3}", RES, "4.7", FP["R"], {"1": "VCC", "2": f"VR{i}"}, mfr25("4R7"), gen=f"RV{i}")
    a(f"C{b+1}", CAP, "100n X7R", FP["CK"], {"1": f"VR{i}", "2": "GND"}, "KEMET C320C104K5R5TA", gen=f"CV{i}")
    a(f"R{b+4}", RES, "0R link", FP["R"], {"1": f"VR{i}", "2": f"VC{i}"}, "wire link / " + mfr25("33R"), "Fit a wire link for the plain stage", gen=f"RCW{i}")
    a(f"Q{b}", QRF, "BFQ19S", FP["QRF"], {"2": f"VC{i}", "1": f"B{i}", "3": f"E{i}"}, BFQ, "31 mA", gen=f"XQP{i}")
    a(f"Q{b+1}", Q92, "2N4401", FP["Q92"], {"3": f"E{i}", "2": f"SBP{i}", "1": f"SEP{i}"}, N4401, "Current sink", gen=f"QSP{i}")
    a(f"R{b+5}", RES, "33", FP["R"], {"1": f"SEP{i}", "2": "GND"}, mfr25("33R"), gen=f"RSEP{i}")
    a(f"R{b+6}", RES, "100", FP["R"], {"1": f"SBP{i}", "2": "VREF"}, mfr25("100R"), gen=f"RSBP{i}")
    a(f"C{b+2}", CAP, "10n", FP["CK"], {"1": f"VC{i}", "2": f"SWP{i}"}, "KEMET Goldmax 10 nF X7R (candidate)", "Do not fit for the plain stage", gen=f"CWP{i}", dnp=True)
    a(f"R{b+7}", RES, "68", FP["R"], {"1": f"SWP{i}", "2": f"SBP{i}"}, mfr25("68R"), "Do not fit for the plain stage", gen=f"RWSP{i}", dnp=True)
    a(f"R{b+8}", RES, "47", FP["R"], {"1": f"E{i}", "2": f"OC{i}"}, mfr25("47R"), "Sets the 50 ohm output match", gen=f"RO{i}")
    a(f"C{b+3}", CAP, "1u film", FP["CF"], {"1": f"OC{i}", "2": f"P{i}"}, "WIMA MKS2 1.0 uF 63 V, 5 mm pitch (candidate; confirm stock)", gen=f"CO{i}")
    a(f"J{b}", CONN2, f"OUT {i} (coax to panel BNC)", FP["COAX"], {"1": f"P{i}", "2": "GND"}, "RG-316 pigtail to panel BNC")
D.section("MOUNTING", 8)
for i in range(4):
    a(f"MH{i+1}", MHS, "M3", FP["MH"], {"1": "GND"}, "-")
D.flags = ["GND", "VCC"]
D.notes = ("4-port output card. Net names = sim/amc21/mc2.py node names; SimName field = simulation element.\\n"
           "Plain stage: fit a wire link at Rx4, 100 ohm at Rx6, leave Cx2 and Rx7 out.\\n"
           "Push-pull option: Rx4 = 33, Rx6 = 1k, fit Cx2 = 10n and Rx7 = 68. Bench-test for stability first.\\n"
           "Simulated design, hardware unbuilt. BFQ19S pinout confirmed against the Infineon datasheet (1 = B, 2 = C, 3 = E).")
