"""Placement for the single 8-port board, revision C.1. Board coordinates in mm, origin top-left, x right, y down.
(x, y, rot): footprint origin and KiCad rotation (2-pin parts: rot 0 pad 2 to the right, 90 up, 180 left, 270 down).

Left edge: ANT A, ANT B and 13.8 V jacks. Bottom (rear) edge: eight output BNCs at 25 mm pitch.
Signal flow along the top: K1 antenna select -> K2 attenuator -> clamp diodes -> K3 with the band-stop folded below it
-> K4 with the high-pass folded below it -> low-pass -> T1 -> followers running back to the board centre -> bus feed.

Straight pre-routed rails serve the ports:
  BUS A (ports 1-4) and BUS B (ports 5-8) at y = 79.5, each fed at the centre through R10 / R11;
  VCC at y = 82.0, fed from the regulator round the left end of the bus; R7 bridges the bus rail to supply the followers;
  VREF at y = 119.7, fed from the reference LED on the left edge; R9 bridges the rails between ports 4 and 5."""
import json, os
BOARD_W = 212.0
Y_BUS, Y_VCC, Y_VREF = 79.5, 82.0, 119.7
SX0, SY, PITCH = 6.0, 84.0, 25.0
Y_FORK = SY + 52.58                           # fork row of the output BNCs
BOARD_H = round(Y_FORK + 5.0, 1)              # rear edge 5 mm beyond the fork row (panel face is 7.37 mm beyond it)
OVERHANG = ("J1", "J8", "J6") + tuple(f"J{100 + 10 * i}" for i in range(1, 9))   # connectors that project past the edge
PL = {
 "MH1": (5, 4.2, 0), "MH2": (207, 5, 0), "MH3": (5, BOARD_H - 5.5, 0), "MH4": (207, BOARD_H - 5.5, 0), "MH5": (185, 55, 0), "MH6": (38, 8, 0),
 # antenna inputs, select relay, protection
 "J1": (10.08, 17, 90), "J8": (10.08, 39, 90), "GDT1": (16.4, 12, 270), "GDT2": (16.4, 31, 270),
 "K1": (24, 17, 0), "R14": (33, 26, 0), "D12": (22.7, 11.5, 0),
 # attenuator, then the clamp diodes on the K2-to-K3 link
 "K2": (46, 20, 0), "D13": (44.7, 14.5, 0), "R23": (44.7, 36.2, 0), "R16": (44.7, 39.2, 0), "R15": (44.7, 43.2, 270), "R17": (52.3, 43.2, 270), "R18": (41.7, 43.2, 270),
 # each string snakes up one column and down the next, so both FA ends and both ground ends finish on the K2-K3 line
 "D1": (56.5, 15, 270), "D2": (56.5, 4.5, 270), "D3": (59.5, 12.12, 90), "D4": (59.5, 22.62, 90),
 "D8": (65.5, 22.62, 90), "D7": (65.5, 12.12, 90), "D6": (62.5, 4.5, 270), "D5": (62.5, 15, 270),
 # band-stop, folded below K3
 "K3": (72, 20, 0), "D14": (70.7, 14.5, 0), "L4": (64, 40, 0), "C8": (62.7, 50, 0), "L6": (85, 45.6, 180), "C10": (83.7, 50, 0),
 "L5": (74.5, 58, 0), "C9": (73.2, 68, 0),
 # high-pass, folded below K4
 "K4": (108, 20, 0), "D15": (106.7, 14.5, 0), "C11": (104, 37, 270), "L7": (104, 45, 0), "C12": (109.5, 41, 0), "L8": (122, 45, 0), "C13": (118, 39, 90),
 # fixed low-pass (middle inductor at right angles to the other two)
 "C4": (120, 14, 90), "L1": (123, 14, 0), "C5": (136.5, 14, 90), "L2": (140.5, 14, 270), "C6": (144.5, 19.5, 0), "L3": (145, 24.2, 0), "C7": (158, 24.2, 270),
 # transformer (pads at the top, core area below) and followers running down to the centre
 "T1": (153, 45.5, 180), "R1": (135, 30, 270), "C14": (131, 30, 270), "R2": (131, 38.5, 270), "R3": (134.5, 40.5, 270), "R4": (131, 49.5, 270),
 "Q1": (136, 61, 0), "R5": (129.5, 62.5, 180), "R6": (129.5, 66.5, 180), "Q2": (116, 67, 180), "C15": (136, 66, 270), "C24": (110.9, 63.2, 270),
 "R7": (124, Y_VCC, 90), "Q3": (109.0, 70.5, 180), "R8": (112.5, 71.5, 0), "R9": (104.9, 76.5, 270),
 "C16": (112.5, 57, 180), "R10": (90, Y_BUS - 7.62, 270), "R11": (100, Y_BUS - 7.62, 270),
 # supply input, filter, regulator. Jack face 2.3 mm beyond the board edge, level with the BNC panel plane
 "J6": (11.4, 61, 0), "F1": (19.5, 60, 0), "D11": (42.5, 56, 270), "L9": (47.5, 58, 0), "L10": (47.5, 69.5, 0),
 "C18": (59.5, 58, 0), "C19": (57.5, 65.5, 0), "U1": (58, 71, 0), "R24": (67.7, 66.4, 270), "C20": (71.3, 74.5, 0), "C21": (76.8, 73.5, 0),
 "C22": (208.4, 94, 270), "C23": (208.5, 101, 270),
 # panel header (2x5 shrouded) and the five LED feed resistors, top edge
 "J7": (95.2, 6.5, 270), "R13": (102.5, 1.9, 270), "R19": (105.6, 1.9, 270), "R20": (108.7, 1.9, 270), "R21": (111.8, 1.9, 270), "R22": (114.9, 1.9, 270),
 # sink reference on the left edge, R12 with one pad on the VCC rail
 "R12": (2.5, Y_VCC, 270), "D9": (3.4, 96.5, 90), "C17": (3.4, 101, 270), "TP2": (3.4, 108.5, 0),
 "TP1": (25, 76.6, 0), "TP3": (100, 64, 0), "TP4": (140, 68, 0), "TP5": (200, 70, 0),
 "FN1": (94.5, 36, 0), "FN2": (56.0, 36.5, 0),
}
STRIP = {  # local to each port strip
    "C0": (3.0, Y_BUS - SY, 270),  # Cx0  bus coupling, pad 1 on the bus rail
    "R0": (3.0, 10.5, 0),          # Rx0  base stopper, ends 3 mm from the base pad
    "R1": (7.5, 5.62, 90),         # Rx1  B - VCC, pad 2 on the VCC rail
    "R2": (8.5, 13.6, 270),        # Rx2  B - GND
    "R3": (10.6, Y_VCC - SY, 270), # Rx3  VCC - VR, pad 1 on the VCC rail
    "C1": (15.5, 2.5, 0),          # Cx1  VR bypass
    "R4": (21.0, 7.6, 180),        # Rx4  VR - VC link
    "Q0": (16.0, 12.0, 0),         # Qx0  BFQ19S
    "Q1": (14.0, 19.5, 0),         # Qx1  2N4401 sink
    "R5": (11.6, 23.0, 270),       # Rx5  sink emitter
    "R6": (15.0, 23.0, 270),       # Rx6  sink base - VREF
    "C2": (22.0, 10.4, 270),       # Cx2  push-pull option
    "R7": (22.0, 15.8, 270),       # Rx7  push-pull option
    "R8": (18.2, 23.0, 270),       # Rx8  47 ohm output
    "C3": (18.5, 33.2, 270),       # Cx3  output coupling, straddles the VREF rail
    "R9": (10.0, 41.0, 180),       # Rx9  10k bleed
    "J0": (12.5, 47.5, 180),       # Jx0  output BNC, pointing off the rear edge
}
SOLID_GND = ("C20", "C21", "U1")     # regulator output loop: ground pads joined to the pours without thermal spokes
def X(k, lx): return SX0 + PITCH * k + lx
for k in range(8):
    for key, (x, y, r) in STRIP.items():
        PL[f"{key[0]}{100 + (k + 1) * 10 + int(key[1])}"] = (X(k, x), SY + y, r)
PREROUTE = [("BUSA", 1.2, [(X(0, 3.0), Y_BUS), (90, Y_BUS)]), ("BUSB", 1.2, [(100, Y_BUS), (X(7, 3.0), Y_BUS)]),
            ("VCC", 0.8, [(63.08, 71), (63.08, 76.6), (5.5, 76.6), (5.5, Y_VCC)]), ("VCC", 0.8, [(2.5, Y_VCC), (208.4, Y_VCC), (208.4, 94.0)]),
            ("VREF", 0.6, [(3.4, 108.5), (3.4, Y_VREF), (X(7, 15.0), Y_VREF)]),
            ("VREF", 0.6, [(104.9, 76.5 + 7.62), (104.9, Y_VREF)]),
            # relay-coil lines for K1 and K2 along the top edge, on the top layer, so they do not cut the ground plane under the input chain
            ("KC1", 0.4, [(30.32, 11.5), (30.32, 1.4), (92.66, 1.4), (92.66, 6.5)]),
            ("KC2", 0.4, [(52.32, 14.5), (52.32, 2.3), (90.12, 2.3), (90.12, 6.5)]),
            # K2-to-K3 link with the clamp strings hanging off it: straight, on the top layer
            ("FA", 0.4, [(51.08, 27.62), (72.0, 27.62)]), ("FA", 0.4, [(56.5, 22.62), (56.5, 27.62)]), ("FA", 0.4, [(65.5, 22.62), (65.5, 27.62)])]
for k in range(8):
    PREROUTE.append(("VREF", 0.6, [(X(k, 15.0), SY + 30.62), (X(k, 15.0), Y_VREF)]))
# Every port's own nets come from one copper template (port_template.json, coordinates relative to the strip origin),
# so all eight ports are identical. Regenerate it only if the strip placement changes.
_tpl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "port_template.json")))
for k in range(8):
    for net, w, x1, y1, x2, y2 in _tpl:
        PREROUTE.append((f"{net}{k + 1}", w, [(X(k, x1), SY + y1), (X(k, x2), SY + y2)]))
