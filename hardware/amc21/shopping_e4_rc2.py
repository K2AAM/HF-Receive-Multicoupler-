#!/usr/bin/env python3
"""Consolidated shopping list for the E.4 prototype (rc2). Generated from the schematic source (design_e4.py) and the OPT population rules
in make_bom_e4.py, so it cannot drift from the BOMs.  NOTHING IS ORDERED BY THIS FILE; part numbers are candidates, stock and price unchecked.

Categories
  A  MANDATORY for the initial OPT prototype: preamplifier, supply, logic and relays, pairs 1 and 3 (the staged 2- and 4-output builds),
     the dummy loads that stand in for absent pairs 2 and 4, T1 materials, transistor heatsinks and insulators.
  B  OPTIONAL EXPERIMENTAL: stability-matrix values, damping options, alternative T1 cores, isolated mute, and the REF control assembly
     (a second board) - none needed for the first power-up.
  C  EIGHT-OUTPUT INSTRUMENT ONLY: pairs 2 and 4, their jacks and power links, and the off-board items needed only for mains operation in an
     enclosure (mains operation is NOT authorised).
  D  BENCH ACCESSORIES (not components): items the procedures need that are not in the owner's equipment list.
Writes SHOPPING_amc21_e4_prototype.csv."""
import csv, re, collections
import design_e4 as d
from make_bom_e4 import opt_changes, natural
P = d.D.P
EIGHT_ONLY = re.compile(r"^[A-Z]+[35]\d\d$")          # pair 2 = 3xx, pair 4 = 5xx
DUMMY = re.compile(r"^(C|R)[345]1[56]$")                # dummy loads at absent pairs: pair 3 in the 2-output stage, pairs 2 and 4 up to the 4-output stage
rows = collections.OrderedDict()
def add(cat, refs, value, mpn, note):
    k = (cat, value, mpn, note); rows.setdefault(k, []).extend(refs)
for p in sorted(P, key=lambda p: natural(p["ref"])):
    r = p["ref"]
    if r.startswith(("TP", "MH", "HB", "FN")): continue
    if DUMMY.match(r):
        add("A", [r], p["value"], p["mpn"], "Dummy load at an absent pair: pair 3 for the 2-output stage (parts reusable), pairs 2 and 4 for the 4-output stage; removed when that pair is fitted"); continue
    fit, v, mpn, note = opt_changes(p)
    if not fit: continue
    if EIGHT_ONLY.match(r) or r in ("J21", "J22", "J41", "J42", "LK5", "LK7"):
        add("C", [r], v, mpn, "Pair 2 or pair 4 (OUT 3, 4, 7, 8)" + (f"; {note}" if note else "")); continue
    add("A", [r], v, mpn, note)
TP = [p["ref"] for p in P if p["ref"].startswith("TP")]
add("A", [f"{len(TP)} test points"], "test point", "Keystone 5001 (black, GND) / 5000 (red)", "")
A_OFF = [("A", ["T101 materials"], "2 x Fair-Rite 2873000202 + AWG 30 and AWG 32 heavy-build enamelled wire", "Fair-Rite 2873000202", "T1 candidates C and F (OPT), plus a spare core for the AL test (T1 worksheet)"),
         ("A", ["Q101 heatsink"], "star push-on TO-39 heatsink, insulated", "Aavid/Boyd (candidate)", "Case at rail: must not touch the chassis"),
         ("A", ["Q102 Q103 heatsinks"], "2 x push-on TO-39 heatsink", "Aavid/Boyd (candidate)", "Thermal estimate is marginal with 60 C/W R_thJC (package section 12): prefer the lowest-R_th part that fits"),
         ("A", ["Q601 U601 U602 insulators"], "3 x TO-220 insulating pad + shoulder bush + M3 hardware", "Bergquist SP400-0.007 or equivalent", "Each tab is at a different negative potential"),
         ("A", ["regulator bracket"], "aluminium angle for Q601 / U601 / U602 on the bench", "owner-made (amc21_e4_mechanical.pdf)", "Bench operation needs the bracket even without an enclosure"),
         ("A", ["follower clamp bar"], "6061 aluminium bar, drilled 9.2 mm, slit and clamped", "owner-made (amc21_e4_mechanical.pdf)", "Followers' case = collector = GND; needed for any follower that runs"),
         ("A", ["2-pin shunts"], "8 x 2.54 mm jumper shunts", "any", "LK1-LK4, LK6, JP702, JP801 (+1 spare)")]
B = [("B", ["R112 matrix values"], "150, 100, 47 (one each)", "Yageo MFR-25FBF52-150R / -100R / -47R", "Stability matrix; R112 stays 220 until the matrix passes"),
     ("B", ["R115 R116 matrix values"], "2 x 47 ohm, 2 x 0 ohm link", "Yageo MFR-25FBF52-47R; Yageo ZOR-25-B-52-0R", "Stability matrix (22 ohm parts are in category A)"),
     ("B", ["R113 C113 L113"], "47 ohm, 22 pF C0G, 0R link (RLC absorber per design record section 14)", "Yageo MFR-25FBF52-47R; KEMET C315C220J1G5TA; Yageo ZOR-25-B-52-0R", "Q1 absorber option"),
     ("B", ["R114 C114"], "47 ohm, 47 pF C0G", "Yageo MFR-25FBF52-47R; KEMET C315C470J1G5TA", "Q1 emitter snubber option"),
     ("B", ["C120 C121"], "2 x 22 pF mica", "Cornell Dubilier CD15ED220JO3F (candidate)", "TMC C1A / C1B options"),
     ("B", ["L106"], "1.5 uH axial (MICC size)", "Fastron MICC series 1.5 uH (candidate; confirm part number and SRF)", "Optional; fitted as a 0 ohm link in A"),
     ("B", ["C219 C419"], "10 nF X7R (pairs 1 and 3)", "KEMET C320C103K5R5TA", "Module-rail bypass option (DNP to stay faithful)"),
     ("B", ["U803 R864"], "PC817 + 1.5 k", "Sharp/Everlight PC817; Yageo MFR-25FBF52-1K5", "Isolated mute option (remove R865)"),
     ("B", ["T1 alternative cores"], "Fair-Rite 2873000302 and 2843000202 (one each)", "Fair-Rite", "T1 candidates (short 73, and 43 material)"),
     ("B", ["spare transistors"], "2N3866 x 4, 2N5160 x 2 beyond the fitted count", "as category A", "Incoming inspection rejects; matching the push-pull pair"),
     ("B", ["REF control assembly (second board only)"], "R104 330 ohm 1/2 W; 8 x 4.7 k; 8 x 3.3 k; 8 x 220 ohm 2 W; 28 VAC transformer only if ever mains-powered", "see BOM_amc21_e4_REF.csv", "Only if a REF board is built; REF omits the OPT film capacitors, D102-D104 and D201-D502")]
C_OFF = [("C", ["mains transformer"], "OPT: 24 VAC >= 2 A, floating secondary, fused primary", "Hammond 186E24 or equivalent (candidate)", "Mains operation NOT authorised: needs the mains safety review (readiness item 15)"),
         ("C", ["enclosure"], "enclosure, panel hardware, BNC bulkheads as drawn", "amc21_e4_mechanical.pdf (draft)", "Not needed for the bench prototype"),
         ("C", ["mains entry"], "IEC inlet with fuse, switch, earth bond", "to be chosen in the mains safety review", "")]
D_ = [("D", ["bench supply"], "Floating 0-40 V (or 0-60 V), >= 1.5 A, adjustable current limit", "e.g. Korad KA6003P class (candidate)", "B&K 1652 series mode stops at 0.5 A: needed for step 2.6 and the 8-output stage"),
      ("D", ["DC blocks"], "2 x inner/outer DC block >= 50 V, 50 kHz-300 MHz; or build two (4.7 uF 63 V film x 2 in parallel, small box)", "Mini-Circuits BLK-89-S+ class covers 0.1 MHz up (candidate)", "Every VNA / analyser connection"),
      ("D", ["terminations"], "8 x 50 ohm BNC terminations >= 1 W", "any", "All outputs terminated"),
      ("D", ["supply-test load"], "100 ohm >= 25 W housed resistor (on a heatsink)", "Arcol HS25 100R class", "Commissioning step 2.5 within 0.5 A"),
      ("D", ["thermocouple reader"], "K-type thermometer, 2 channels, + fine-wire bead probes and Kapton tape", "any", "Thermal worksheet W7 (34401A has no thermocouple function)"),
      ("D", ["low-frequency generator"], "function / audio generator 10 Hz-1 MHz, >= 5 V p-p", "any", "OPT 10 kHz response, T1 Lp and saturation at 10-30 kHz (SMG starts at 100 kHz, SV4401A at 50 kHz)"),
      ("D", ["noise source"], "calibrated noise source with ENR table (or have one calibrated)", "any", "Without it NF is reported as an estimate (+/- 2-3 dB)"),
      ("D", ["RG-58 stubs"], "1 m and 3 m open-ended RG-58 with BNC", "any", "Stability matrix reactive loads")]
with open("SHOPPING_amc21_e4_prototype.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Category", "Qty", "References", "Value / description", "Manufacturer part (candidate unless stated)", "Note"])
    for cat in "ABCD":
        for (c, v, mpn, note), refs in rows.items():
            if c != cat: continue
            refs = sorted(refs, key=natural); q = len(refs) if not refs[0][0].isdigit() else int(refs[0].split()[0])
            w.writerow([c, q, " ".join(refs), v, mpn, note])
        for c, refs, v, mpn, note in {"A": A_OFF, "B": B, "C": C_OFF, "D": D_}[cat]: w.writerow([c, "", " ".join(refs), v, mpn, note])
n = collections.Counter(k[0] for k in rows); print("board lines per category", dict(n))
