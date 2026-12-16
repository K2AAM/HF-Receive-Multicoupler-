"""Placement for the E.4 eight-output board (amc21_e4), 4 layers. Board coordinates in mm, origin top-left, x right, y down.
Front (panel) edge = top, rear edge = bottom (all BNCs, as the TMC rear panel).

Floorplan (TMC symmetry kept):
  - Four output pairs along the rear edge, pair n centred at XC[n]. Pairs 1-2 hang on line half A, 3-4 on half B; the preamplifier sits on the
    centre line X0 = mean(XC) so R190 / R191 feed the two halves symmetrically (TMC section 4.3.1).
  - The eight 2N3866 sit in one row (Y_BAR) for the grounded clamp bar; each pair is laid out in the TMC module order (Fig. 7.5): jack, R12/C5,
    transistor, R10, bias network, L1/C1, supply link.
  - Preamplifier above the line, centred on X0. Supply and regulators top right (chassis wall). Stage-2 front end down the left side:
    ANT A/B at the rear-left, the RF chain running up the left edge and across the top-left to LK1 at the preamplifier input. Logic beside it.
Parts not placed explicitly are shelf-packed into their section's region."""
import os, sys
BOARD_W, BOARD_H = 300.0, 218.0
XC = [91.0, 150.0, 209.0, 268.0]; X0 = sum(XC) / 4                  # 179.5
Y_BAR, Y_BNC = 178.0, BOARD_H - 8.0          # BNC fork pads 2.9 mm inside the rear edge; the body projects 4.5 mm through the panel
OVERHANG = ("J1", "J8", "J11", "J12", "J21", "J22", "J31", "J32", "J41", "J42")
PL = {}
BOTTOM = set()   # footprints mounted on the bottom side (flipped, then rotated)
def bnc(ref, x): PL[ref] = (x, Y_BNC, 180)
bnc("J1", 14.0); bnc("J8", 40.0)
for n in range(4):
    x = XC[n]; h = 100 * (n + 2)
    bnc(f"J{10*(n+1)+1}", x - 11.0); bnc(f"J{10*(n+1)+2}", x + 11.0)
    for j in (0, 1):
        sg = -1 if j == 0 else 1; xq = x + sg * 11.0                  # can centre; 'outward' = sg
        q, rs, rba, rbb, re_, le, ro, co, cb = (3, 4, 6, 7, 10, 3, 12, 5, 3) if j == 0 else (4, 5, 8, 9, 11, 4, 13, 6, 4)
        Y = Y_BAR
        PL[f"Q{h+q}"] = (xq + 2.54, Y, 180)                          # rot 180: base pad up at (xq, Y-2.54), emitter (xq+2.54, Y), collector (xq-2.54, Y)
        PL[f"L{h+10+rs}"] = (xq, Y - 15.62, 270)                     # ferrite position: pad 2 (base) at Y-8
        PL[f"R{h+rs}"] = (xq, Y - 26.5, 270)                         # 100 ohm stopper: pad 2 at Y-18.9
        PL[f"C{h+cb}"] = (xq, Y - 35.0, 270)                         # 0.047 uF input coupling (bus at Y-35)
        PL[f"C{h+20+j}"] = (xq + sg * 6.0, Y - 35.0, 270)            # LF-extension film option
        PL[f"R{h+rba}"] = (xq + sg * 2.6, Y - 10.0, 0 if sg > 0 else 180)   # base divider, outward from the base
        PL[f"R{h+rbb}"] = (xq + sg * 2.6, Y - 14.0, 0 if sg > 0 else 180)
        PL[f"R{h+ro}"] = (xq + 2.54, Y + 8.0, 270)                   # emitter -> 47 ohm -> coupling -> jack, straight down
        PL[f"C{h+co}"] = (xq + 2.54, Y + 18.5, 270)
        PL[f"C{h+co+2}"] = (xq + 2.54 - sg * 6.5, Y + 18.5, 270)
        PL[f"C{h+co+4}"] = (xq + 2.54 - sg * 5.5, Y + 12.5, 0 if sg < 0 else 180)
        xr = xq + 2.54 + sg * 4.0                                     # standing 2 W emitter resistor, pin 1 beside the emitter pad
        PL[f"R{h+re_}"] = (xr, Y + 8.0, 0 if sg > 0 else 180)
        PL[f"L{h+le}"] = (xr + sg * 5.08, Y + 14.0, 270)             # standing emitter choke, pin 1 (K) under the resistor's top lead
        PL[f"D{h+1+j}"] = (xq + 2.54, Y - 2.54, 315); BOTTOM.add(f"D{h+1+j}")   # SOD-123 on B.Cu at the fourth corner of the B-C-E square: K pad 1.8 mm from the base, A pad 1.8 mm from the emitter
# ---------------- hand placement of the RF path (E.4 review, docs section 22) ----------------
# Two-pad parts are placed by pad 1 and the direction of pad 2 (R, L, U, D); axial parts have pad 2 at +x at rotation 0, pin headers and
# vertical toroids at +y. Relays (EC2) are turned 90 degrees so that the signal enters at pin 4 and leaves at pin 9 directly above it,
# with the switched network on pins 5 / 8 to the right and the coil on the left (logic side).
ROT_AX = {"R": 0, "L": 180, "U": 90, "D": 270}; ROT_Y = {"D": 0, "R": 90, "U": 180, "L": 270}
def two(ref, x, y, d): PL[ref] = (x, y, ROT_AX[d])
def ydir(ref, x, y, d): PL[ref] = (x, y, ROT_Y[d])
def relay(ref, ox, oy): PL[ref] = (ox, oy, 90)           # pins: 4 (ox+7.62, oy) in, 9 (ox+7.62, oy-5.08) out, 5 / 8 at ox+10.16, coil at ox
# Regulators at the right board edge, tabs facing the side wall (rot 270): they bolt to a 3 mm aluminium angle on the chassis (docs section 25)
PL["Q601"] = (295.5, 20.0, 270); PL["U601"] = (295.5, 40.0, 270); PL["U602"] = (295.5, 60.0, 270)
for k in range(5): PL[f"TP{k+1}"] = (294.5, 72.0 + 5.0 * k, 0)      # supply test points in a column under the regulators
# RF-node test points and the Q101 emitter R-C option beside their nodes (RF layout review, docs section 33): placed in the packing
# regions they sat 35-70 mm away and hung that much copper on E1, E2, E3 and O
PL["TP7"] = (199.25, 43.0, 0); PL["TP9"] = (196.5, 85.5, 0); PL["TP10"] = (217.0, 85.5, 0); PL["TP8"] = (208.7, 93.5, 0)
PL["R114"] = (202.06, 48.0, 0); PL["C114"] = (210.02, 44.8, 180)
pass
# Front end, a column up the left edge in signal order (ANT -> K701 -> K705 -> K707 -> K702 pad/clamp -> K703 AM -> K704 HPF -> LPF -> LK1)
two("GDT701", 24.0, 203.0, "R"); two("GDT702", 25.0, 194.0, "R")
relay("K701", 8.0, 192.0); relay("K705", 8.0, 174.0); relay("K707", 8.0, 156.0); relay("K702", 8.0, 138.0)
relay("K703", 8.0, 104.0); relay("K704", 8.0, 76.0)
PL["K706"] = (44.0, 200.0, 90)                             # OUT 1 bypass changeover, beside OUT 1
for k, x in enumerate((20.0, 30.0, 40.0, 50.0)): two(f"D70{k+1}", x, 122.0, "R")            # string A: FA -> PA1 -> PA2 -> PA3 -> CLS
for k, x in enumerate((27.62, 37.62, 47.62, 57.62)): two(f"D70{k+5}", x, 117.5, "L")       # string B: pad 2 toward FA
# fixed low-pass / FM reject along y = 50 into LK1; shunt capacitors hang below the line
two("C704", 20.0, 53.0, "D"); two("L701", 24.0, 50.0, "R"); two("C705", 36.5, 53.0, "D"); two("L702", 39.0, 50.0, "R")
two("C706", 51.5, 53.0, "D"); two("L703", 54.0, 50.0, "R"); two("C707", 67.0, 53.0, "D"); two("R756", 70.3, 55.5, "R")
# Preamplifier: input row y = 50, T1 above it, Q1 at the end of the row, drivers below
ydir("LK1", 131.0, 50.0, "R"); PL["J2"] = (133.54, 58.0, 0)
two("C120", 137.2, 50.0, "D"); two("C121", 140.4, 50.0, "D"); two("C102", 143.6, 50.0, "D"); two("L102", 146.8, 50.0, "R")
PL["T101"] = (162.0, 34.5, 0)                               # pads at y 44: TP1 158.19, GND 160.73 / 163.27, SEC 165.81
two("R101", 165.81, 53.0, "D"); two("R111", 162.5, 54.0, "D")
two("C103", 167.0, 50.0, "R"); two("C123", 169.0, 56.0, "R")
two("R112", 172.0, 50.0, "R"); two("L112", 182.0, 50.0, "R")
PL["Q101"] = (196.0, 47.46, 270)                           # rot 270: E (196, 47.46), B (193.46, 50), C (196, 52.54)
two("D102", 192.0, 43.0, "L")                               # optional reverse B-E clamp: E1 (192, 43) -> BQ1 (184.38, 43)
two("R113", 176.0, 46.5, "U"); two("L113", 179.0, 38.0, "R"); two("C113", 192.0, 36.5, "D")
two("R104", 196.0, 43.0, "U"); two("C109", 196.5, 57.0, "L")
two("C104", 202.5, 51.0, "D"); two("C124", 207.0, 51.0, "D"); two("C105", 211.5, 51.0, "D"); two("C125", 216.0, 51.0, "D")
two("R115", 202.5, 59.0, "D"); two("R116", 214.0, 59.0, "D")
PL["Q102"] = (198.0, 74.0, 0); PL["Q103"] = (211.0, 74.0, 0)   # E at origin, B (+2.54, +2.54), C (+5.08, 0)
two("D101", 207.0, 66.0, "D"); two("D103", 193.5, 70.0, "D"); two("D104", 220.5, 70.0, "D")                               # 1N456A standing between the two driver cans (thermal tracking)
two("R108", 196.5, 82.0, "R"); two("R109", 214.5, 82.0, "L")
two("C107", 205.5, 85.0, "D"); two("C117", 211.5, 85.5, "D"); two("L106", 203.5, 92.0, "L")
PL["J3"] = (186.0, 87.5, 0)
# Distribution line (TMC R1 / R2): LK3 on the centre line, the two 12 ohm halves, line at y = 101, a feed link dropping to each pair
ydir("LK3", X0, 92.0, "D"); two("R190", X0 - 2.5, 98.0, "L"); two("R191", X0 + 2.5, 98.0, "R"); two("R192", X0, 100.6, "D")
PL["J4"] = (166.0, 92.0, 0)
for n in range(4): two(f"L{100 * (n + 2) + 9}", XC[n], 103.5, "D")
REGIONS = {   # section-title prefix -> region (x0, y0, x1, y1) or a list of regions filled in order
    "SUPPLY": [(227.0, 3.0, 291.5, 98.0), (271.0, 98.0, 299.0, 115.5), (241.0, 104.0, 265.5, 114.0)],
    "ANT A AND": (128.0, 62.0, 145.0, 86.0),
    "PREAMPLIFIER": [(128.0, 63.0, 191.5, 86.0), (172.0, 3.0, 223.0, 34.0), (128.0, 3.0, 149.0, 46.0)],
    "DISTRIBUTION": (156.0, 104.0, 176.0, 114.0),
    "STAGE 2 - ANTENNA": [(24.0, 150.0, 58.0, 188.0), (64.0, 168.0, 78.0, 194.0)],
    "STAGE 2 - 10 dB": (24.0, 125.0, 61.0, 148.0),
    "STAGE 2 - AM": [(23.5, 92.0, 61.0, 113.0), (23.5, 61.0, 61.0, 90.0)],
    "STAGE 2 - FIXED": (72.0, 52.0, 126.0, 58.0),
    "STAGE 2 - PROTECTION": (24.0, 3.0, 126.0, 46.0),
    "STAGE 2 - TRANSMITTER": (62.0, 61.0, 92.0, 98.0),
    "STAGE 2 - FRONT-PANEL": [(94.0, 61.0, 126.0, 98.0), (94.0, 104.0, 126.0, 114.0)],
    "STAGE 2 - TEST": [(128.0, 104.0, 146.0, 114.0), (154.0, 104.0, 176.0, 114.0)],
    "TEST POINTS": (227.0, 104.0, 240.0, 114.0),
    "MECHANICAL": None,
}
for n in range(4): REGIONS[f"OUTPUT PAIR {n+1}"] = (XC[n] - 27.5, 116.5, XC[n] + 27.5, Y_BAR - 39.0)
MECH = {"HB1": (62.5, Y_BAR + 2.5, 0), "HB2": (296.0, Y_BAR + 2.5, 0), "FN1": ((XC[0] + XC[1]) / 2, Y_BAR - 14.0, 0), "FN2": ((XC[1] + XC[2]) / 2, Y_BAR - 14.0, 0),
        "FN3": ((XC[2] + XC[3]) / 2, Y_BAR - 14.0, 0), "FN4": (224.5, 50.0, 0),
        "MH1": (5.0, 5.0, 0), "MH2": (295.0, 5.0, 0), "MH3": (5.0, 200.0, 0), "MH4": (295.0, 206.0, 0), "MH5": (X0, 208.0, 0), "MH6": (56.0, 206.0, 0)}
PL.update(MECH)
def tp_place(net):
    """Bias test points beside their follower: EO at the emitter side, K beside the emitter choke."""
    for n in range(1, 9):
        pair = (n - 1) // 2; sg = -1 if n % 2 else 1; xq = XC[pair] + sg * 11.0
        if net == f"EO{n}": return (xq + 2.54 - sg * 4.0, Y_BAR + 8.5, 0)
        if net == f"K{n}": return (xq + 2.54 + sg * 13.0, Y_BAR + 14.0, 0)
    return None
def tp_region(net):
    if net in ("VP", "E1", "O", "E2", "E3"): return "PREAMPLIFIER"
    if net in ("RNEG", "PRE", "VREG", "VM", "VLOG"): return "SUPPLY"
    return None
def pack(get_bbox, sections):
    """Shelf-pack every unplaced part of each section into its region (rot 0, 1.6 mm gaps). get_bbox(fp_id, rot) -> (xmin, xmax, ymin, ymax) relative to origin."""
    import design_e4 as d
    parts = {p["ref"]: p for p in d.D.P}; queue = {}
    for title, ncol, refs in sections:
        key = next((k for k in REGIONS if title.startswith(k)), None)
        for r in refs:
            if r in PL: continue
            k = key
            if title.startswith("TEST POINTS"):
                tp = tp_place(parts[r]["pins"]["1"])
                if tp: PL[r] = tp; continue
                k = tp_region(parts[r]["pins"]["1"]) or "TEST POINTS"
            queue.setdefault(k, []).append(r)
    over = []
    GAP = {"STAGE 2 - PROTECTION": 2.5, "STAGE 2 - TRANSMITTER": 2.6, "STAGE 2 - FRONT-PANEL": 2.6}
    for k, refs in queue.items():
        gp = GAP.get(k, 1.6)
        regs = REGIONS[k] if isinstance(REGIONS[k], list) else [REGIONS[k]]; ri = 0
        x0, y0, x1, y1 = regs[0]; cx, cy, shelf = x0, y0, 0.0
        for r in refs:
            bx0, bx1, by0, by1 = get_bbox(parts[r]["fp"], 0); w, h = bx1 - bx0, by1 - by0
            while True:
                if cx + w > x1: cx, cy, shelf = x0, cy + shelf + gp, 0.0
                if cy + h <= y1 or ri == len(regs) - 1: break
                ri += 1; x0, y0, x1, y1 = regs[ri]; cx, cy, shelf = x0, y0, 0.0
            PL[r] = (round(cx - bx0, 2), round(cy - by0, 2), 0); cx += w + gp; shelf = max(shelf, h)
            if cy + h > y1: over.append((k, r))
    return over
