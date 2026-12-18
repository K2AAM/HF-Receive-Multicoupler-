#!/usr/bin/env python3
"""Consolidated shopping list and cost estimate for the E.4 prototype (rc2c), generated from the schematic source (design_e4.py) and the
population rules of make_bom_e4.py so it cannot drift from the BOMs.  NOTHING IS ORDERED BY THIS FILE.  Part numbers are candidates;
unit prices are small-quantity USD ESTIMATES (cost_e4.PRICE; a few seen on distributor pages 2026-12-16/17), not quotes; shipping, tax,
duty and minimum-order quantities are excluded.  Every physical item appears on exactly one line (no double counting).
(The rc2 version of this script, with the earlier A-D grouping, is kept as shopping_e4_rc2.py.)

Categories (owner's brief 2026-12-17):
  A  Complete eight-output OPT board: every OPT-fitted part (fitted transistors included), the temporary dummy loads used during staged
     commissioning, the stability-matrix resistor values, T1 materials, the three TO-39 sleeve heatsinks, TO-220 insulators, bracket and
     clamp-bar stock, shunts, test points.
  B  Transistor characterisation stock and replacement spares (beyond the 2 x 2N5160 + 9 x 2N3866 fitted, which are in A).
  C  Optional REF comparison assembly (a second board): the REF population in full, its own fitted transistors and sleeves.
  D  Mandatory bench accessories.
  E  Deferred or optional instrumentation and optional circuit options.
Writes SHOPPING_amc21_e4_prototype.csv (with estimated unit and line prices) and COST_amc21_e4_estimate.csv (category totals)."""
import csv, re, collections
import design_e4 as d
from make_bom_e4 import opt_changes, ref_state, natural
from cost_e4 import unit
P = d.D.P
DUMMY = re.compile(r"^(C|R)[345]1[56]$")
SKIP = ("TP", "MH", "HB", "FN")
lines = []                                             # (cat, qty, refs, value, mpn, unit_usd, note)
def group(cat, fn, prefix=""):
    g = collections.OrderedDict()
    for p in sorted(P, key=lambda p: natural(p["ref"])):
        r = p["ref"]
        if r.startswith(SKIP): continue
        fit, v, mpn, note = fn(p)
        if DUMMY.match(r): fit, v, mpn, note = True, p["value"], p["mpn"], "Temporary dummy load at an absent pair during the 2- and 4-output stages (reusable)"
        if not fit: continue
        g.setdefault((v, mpn, (prefix + note) if note else prefix.strip(": ")), []).append(r)
    for (v, mpn, note), refs in g.items(): lines.append((cat, len(refs), " ".join(refs), v, mpn, unit(f"{v} {mpn}"), note))
group("A", opt_changes)
TP = [p["ref"] for p in P if p["ref"].startswith("TP")]
lines.append(("A", len(TP), f"{len(TP)} test points", "test point", "Keystone 5000 / 5001", 0.35, ""))
SL = "Boyd 311505B00000G (TO-5/TO-39 push-on sleeve, 8.05 ID / 9.52 OD / 10.16 tall, 90 C/W natural; DigiKey HS521-ND)"
lines += [("A", 3, "Q101 Q102 Q103 heatsinks", "push-on sleeve heatsink", SL, 2.99, "Owner decision 2026-12-17; one per transistor, never joined"),
          ("A", 1, "T101 materials", "2 x Fair-Rite 2873000202 + AWG 30 / 32 enamelled wire", "Fair-Rite 2873000202", 14.8, "T1 candidates C and F"),
          ("A", 3, "Q601 U601 U602 insulators", "TO-220 pad + shoulder bush + M3 hardware", "Bergquist SP400-0.007 or equivalent", 0.6, "Each tab at a different negative potential"),
          ("A", 1, "bracket and clamp-bar stock", "6061 flat 6 x 6 mm x 250 mm (2), 25 x 25 x 3 mm angle", "owner-made (amc21_e4_mechanical.pdf)", 20.0, "Original clamp-bar dimensions retained"),
          ("A", 8, "shunts", "2.54 mm jumper shunts", "any", 0.1, "LK1-LK7, JP702, JP801 (+1 spare)"),
          ("A", 3, "R112 matrix values", "150, 100, 47 ohm MF 1 %", "Yageo MFR-25FBF52-150R / -100R / -47R", 0.1, "Stability matrix; R112 stays 220 until the matrix passes"),
          ("A", 4, "R115 R116 matrix values", "2 x 22 ohm MF, 2 x 0 ohm link", "Yageo MFR-25FBF52-22R; ZOR-25-B-52-0R", 0.1, "Stability matrix / characterisation option (the fitted 47 ohm parts are above, rc2c)"),
          ("B", 4, "2N5160 stock", "2N5160 (one lot)", "non-franchised; keep paperwork", 20.0, "2 characterisation (Q102 selection, reference part) + 2 replacement"),
          ("B", 6, "2N3866 stock", "2N3866 / 2N3866A", "Central / Microchip", 3.0, "3 characterisation (V_BE / h_FE grouping) + 3 replacement")]
group("C", ref_state, prefix="REF board: ")
lines += [("C", 3, "REF Q101-Q103 heatsinks", "push-on sleeve heatsink", SL, 2.99, ""),
          ("C", 1, "REF T1 materials", "Fair-Rite 2873000202 + wire", "Fair-Rite", 8.0, "T1 candidate A or B (REF)"),
          ("C", 3, "REF TO-220 insulators", "TO-220 pad + bush + hardware", "as category A", 0.6, ""),
          ("C", 1, "REF bracket and bar stock", "as category A", "owner-made", 20.0, ""),
          ("C", 8, "REF shunts", "2.54 mm jumper shunts", "any", 0.1, ""),
          ("D", 1, "bench supply", "Floating 0-40 V (or 0-60 V), >= 1.5 A, adjustable current limit", "candidate class: Korad KA6003P", 130.0, "Needed for the 8-output stage and step 2.6 (B&K 1652 series mode stops at 0.5 A)"),
          ("D", 2, "DC block, RF (100 kHz upward)", "inner-conductor DC block, 50 ohm, >= 100 kHz to >= 350 MHz, DC rating >= 50 V, outer conductor continuous; SMA F-M with two SMA-BNC adapters each", "Mini-Circuits BLK-89-S+ (published: 0.1-8000 MHz, 50 V max DC, SMA F-M, inner block) + 2 x SMA(m/f)-BNC(f/m) adapters", 40.0, "VNA / analyser / RF generator connections from 100 kHz. Its 50 V rating equals the requirement: the highest DC that can reach a test port is a supply rail (<= 34.4 V PRE in a fault). Not usable below 100 kHz"),
          ("D", 1, "DC block, low-frequency (home-made)", "2 x 4.7 uF 63 V film in parallel in series with the inner conductor, BNC f-f in a small metal box (outer conductor continuous)", "owner-made (WIMA MKS4 / MKP class, 63 V)", 15.0, "10-100 kHz tests (URM-25D, VNA 50-100 kHz, T1 10-30 kHz): Xc about 0.34 ohm at 50 kHz, 1.7 ohm at 10 kHz. Measure its S21 from 50 kHz on the VNA and use it only up to the frequency where that stays within 0.1 dB"),
          ("D", 8, "terminations", "50 ohm BNC, >= 1 W", "any", 5.0, "All outputs terminated in every RF test"),
          ("D", 1, "supply-test load", "100 ohm >= 25 W housed resistor", "Arcol HS25 100R class", 12.0, "Commissioning step 2.5"),
          ("D", 1, "thermocouple reader", "K-type, 2 channels + fine-wire bead probes + Kapton tape", "any", 35.0, "Worksheet W7 (34401A has no thermocouple input)"),
          ("D", 2, "RG-58 stubs", "1 m and 3 m open-ended RG-58 with BNC", "any", 7.5, "Stability matrix reactive loads"),
          ("D", 1, "bench plate and standoffs", "aluminium plate about 350 x 260 x 3 mm, 6 x M3 x 10 mm standoffs, 25 mm angle strip", "local stock", 35.0, "Open-bench mounting"),
          ("E", 1, "low-frequency generator (contingency only)", "function / audio generator 10 Hz-1 MHz, >= 5 V p-p", "any", 60.0, "Only if the owner's AN/URM-25D (10 kHz-50 MHz per NAVSHIPS 92134(A)) fails verification of condition, output level and frequency at 10-50 kHz. Not otherwise bought"),
          ("E", 1, "calibrated noise source", "noise source with ENR table", "any", 250.0, "NF validation DEFERRED (owner 2026-12-17); not needed for construction"),
          ("E", 1, "Q1 absorber / snubber / C120 C121 / L106 / U803 options", "47 ohm + 22 pF C0G + link; 47 ohm + 47 pF C0G; 2 x 22 pF mica; 1.5 uH; PC817 + 1.5 k", "see BOM_amc21_e4_options.csv", 6.0, "Only if the stability matrix calls for them"),
          ("E", 2, "T1 alternative cores", "Fair-Rite 2873000302 and 2843000202", "Fair-Rite", 0.7, "Only if candidates C / F fail")]
order = "ABCDE"; lines.sort(key=lambda l: order.index(l[0]))
tot = collections.Counter()
with open("SHOPPING_amc21_e4_prototype.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Category", "Qty", "References / item", "Value / description", "Manufacturer part (candidate unless stated)", "Unit USD (estimate)", "Line USD (estimate)", "Note"])
    for c, q, refs, v, mpn, u, note in lines:
        tot[c] += q * u; w.writerow([c, q, refs, v, mpn, f"{u:.2f}", f"{q * u:.2f}", note])
names = {"A": "A  Complete eight-output OPT board (fitted transistors, sleeves, matrix values, mechanical stock)",
         "B": "B  Transistor characterisation stock and replacement spares", "C": "C  Optional REF comparison board (second board, full population)",
         "D": "D  Mandatory bench accessories", "E": "E  Deferred / optional instrumentation and circuit options"}
PCB = 120.0
with open("COST_amc21_e4_estimate.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Item (ESTIMATE - not a quote; nothing ordered)", "USD (estimate)", "Note"])
    w.writerow(["Bare PCBs, JLCPCB, 5 pcs, 4-layer 300 x 218 mm", f"{PCB:.0f}", "range 80-180, plus shipping 20-40 and any import duty; obtain a quote"])
    for c in order: w.writerow([names[c], f"{tot[c]:.0f}", "sum of this category's lines in SHOPPING_amc21_e4_prototype.csv"])
    w.writerow([]); w.writerow(["TOTAL for construction: PCBs + A + B + D", f"{PCB + tot['A'] + tot['B'] + tot['D']:.0f}", "shipping, tax and duty excluded"])
    w.writerow(["Plus optional REF board (C)", f"{tot['C']:.0f}", ""]); w.writerow(["Plus deferred / optional E", f"{tot['E']:.0f}", ""])
for c in order: print(f"{names[c][:62]:62s} {tot[c]:8.0f}")
print("construction total (PCB + A + B + D):", round(PCB + tot["A"] + tot["B"] + tot["D"]))
