"""Placement for the single 8-port board, revision E.3. Board coordinates in mm, origin top-left, x right, y down.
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
 "K1": (24, 17, 0), "R14": (31.65, 26, 0), "R38": (31.65, 22.9, 0), "D12": (22.7, 11.5, 0),
 # attenuator, then the clamp diodes on the K2-to-K3 link
 "K2": (46, 20, 0), "D13": (44.7, 15.7, 0), "R23": (43.6, 35.7, 0), "R16": (43.6, 38.8, 0), "R15": (44.7, 41.6, 270), "R17": (52.3, 41.6, 270), "R39": (48.5, 41.6, 270), "R18": (41.7, 41.6, 270),
 # each string snakes up one column and down the next, so both FA ends and both ground ends finish on the K2-K3 line
 # The two FA ends are on the inner columns; string A (D1-D4) ends at the outer right column so its ground end can reach sense resistor R27.
 "D1": (62.5, 15, 270), "D2": (62.5, 4.5, 270), "D3": (65.5, 12.12, 90), "D4": (65.5, 22.62, 90),
 "D8": (59.5, 22.62, 90), "D7": (59.5, 12.12, 90), "D6": (56.5, 4.5, 270), "D5": (56.5, 15, 270),
 "R27": (68.4, 16.9, 270), "R28": (68.7, 11.02, 90), "C30": (71.4, 3.74, 0), "D20": (76.2, 4.2, 270),
 # power-off bypass relay K5 and overload relay K7 between K1 and K2; K6 beside OUT 1 (the output nearest the antenna jacks, so the bypass line is a short run down the left edge)
 "K5": (27.58, 45.2, 180), "D16": (21.2, 49.3, 0), "JP2": (13.5, 47.4, 0), "K7": (32.5, 30.0, 0), "D17": (31.2, 46.4, 0), "D21": (31.2, 49.2, 0),
 "K6": (5.2, 109.4, 0), "D18": (2.3, 109.4, 270), "R55": (2.2, 120.6, 270),
 # K7 driver beside the relay; its gate parts in the pocket above K2, where the drive line arrives along the top edge
 "Q5": (43.05, 30.3, 180), "C35": (45.0, 3.1, 270), "R53": (48.3, 3.1, 270),
 # protection logic, top right corner (DC only). U2 pin 1 top left. Detector parts to its left, timer below them, combiner / undervoltage to its right
 "U2": (184.0, 8.6, 0), "D23": (184.0, 2.9, 0), "D24": (184.0, 5.5, 0),
 "R29": (168.0, 3.3, 270), "R33": (171.1, 3.3, 270), "R30": (174.2, 3.3, 270), "R34": (177.3, 3.3, 270), "R35": (180.4, 3.3, 270), "C32": (164.6, 13.5, 90),
 "R31": (168.0, 17.0, 270), "R32": (171.1, 17.0, 270), "R36": (174.2, 17.0, 270), "R43": (177.3, 17.0, 270), "D22": (180.4, 17.0, 270),
 "R52": (194.7, 10.92, 90), "R47": (197.8, 3.3, 270), "R46": (200.9, 3.3, 270),
 "R48": (194.7, 17.0, 270), "R49": (197.8, 17.0, 270), "R42": (200.9, 17.0, 270), "R50": (204.0, 17.0, 270), "R37": (207.1, 17.0, 270),
 "C31": (168.0, 32.0, 0), "JP1": (178.0, 31.0, 0), "J11": (182.0, 31.0, 0), "R51": (168.0, 39.5, 0), "C39": (183.0, 27.5, 180), "C37": (187.0, 27.5, 0),
 "U3": (188.0, 32.6, 0), "C36": (194.5, 31.0, 0), "R44": (184.0, 37.0, 0), "R45": (194.16, 40.0, 180),
 "J9": (200.2, 31.0, 0), "J10": (204.6, 31.5, 0), "C34": (208.0, 31.5, 270), "R41": (207.0, 38.0, 180), "C33": (197.0, 41.5, 0), "D25": (197.0, 44.5, 0), "D19": (197.0, 47.3, 0),
 "R40": (209.6, 75.0, 90), "TP13": (191.0, 44.0, 0), "TP14": (205.5, 12.8, 0), "TP15": (164.6, 5.0, 0), "TP16": (178.5, 43.5, 0),
 # band-stop, folded below K3
 "K3": (72, 20, 0), "D14": (70.95, 16.0, 0), "L4": (64, 40, 0), "C8": (62.7, 50, 0), "L6": (85, 45.6, 180), "C10": (83.7, 50, 0),
 "L5": (74.5, 58, 0), "C9": (73.2, 68, 0),
 # high-pass, folded below K4
 "K4": (108, 20, 0), "D15": (106.7, 15.7, 0), "C11": (104, 37, 270), "L7": (104, 45, 0), "C12": (109.5, 41, 0), "L8": (122, 45, 0), "C13": (118, 39, 90),
 # fixed low-pass (middle inductor at right angles to the other two)
 "C4": (120, 14, 90), "L1": (123, 14, 0), "C5": (136.5, 14, 90), "L2": (140.5, 14, 270), "C6": (144.5, 19.5, 0), "L3": (145, 24.2, 0), "C7": (158, 24.2, 270),
 # transformer (pads at the top, core area below) and followers running down to the centre
 "T1": (153, 45.5, 180), "R1": (135, 30, 270), "C14": (131, 30, 270), "R2": (131, 38.5, 270), "R3": (134.5, 40.5, 270),
 # rev E.3 driver, in a line from right to left along y = 64.0 (the pin row of both SOT-89s, which lie with their pins down: emitter left, base right):
 # R4 (on end) - Q1 - R6 (on end) - Q2 - C16. Each protection diode lies 3 mm below its transistor, anode under the emitter pad, cathode under the far pad of the stopper.
 "R4": (133.29, 64.0, 180), "R56": (161.8, 25.6, 0),
 "D26": (132.82, 67.0, 180), "D27": (121.82, 67.0, 180), "Q1": (126.5, 61.55, 90), "R5": (122.2, 60.9, 90), "R6": (122.25, 64.0, 180), "Q2": (115.46, 61.55, 90), "C15": (126.5, 56.3, 0), "C24": (115.46, 56.3, 0),
 "R7": (124, Y_VCC, 90), "Q3": (117.14, 70.5, 180), "R8": (120.2, 69.9, 270), "R9": (104.9, 76.5, 270),
 "C16": (110.5, 64.0, 180), "R10": (90, Y_BUS - 7.62, 270), "R11": (100, Y_BUS - 7.62, 270),
 # supply. Row below the filters, left to right: jack, L9, heatsink HS1 with U1 in its channel. Row below that: F1, D11, common-mode
 # choke L10, reservoir C26 (right under U1's input pin), then the output network R24, C20, C21 and the relay feed R25, C25.
 "J6": (11.4, 61, 0), "C27": (15.3, 59.5, 90), "L9": (20.0, 58.5, 0), "F1": (15.5, 69.9, 0), "D11": (14.5, 75.6, 0),
 "HS1": (49.5, 59.6, 0), "U1": (46.96, 63.6, 0), "L10": (32.5, 68.9, 0), "C26": (53.0, 72.0, 0), "C19": (62.6, 76.6, 90),
 "R24": (67.0, 67.6, 270), "C20": (70.5, 74.6, 0), "C21": (77.0, 74.5, 0), "R25": (85.0, 63.6, 270), "C25": (86.0, 58.5, 0), "C28": (117.0, 20.0, 90), "C29": (20.0, 8.0, 0),
 "R26": (208.6, 86.0, 270), "C22": (208.6, 96.8, 270), "C23": (205.3, 86.5, 270),
 # panel header (2x5 shrouded) and the five LED feed resistors, top edge
 "J7": (95.2, 6.5, 270), "R13": (102.5, 3.1, 270), "R19": (105.6, 3.1, 270), "R20": (108.7, 3.1, 270), "R21": (111.8, 3.1, 270), "R22": (114.9, 3.1, 270),
 # sink reference on the left edge, R12 with one pad on the VCC rail
 "R12": (3.6, Y_VCC, 270), "D9": (4.4, 96.5, 90), "C17": (4.4, 100.3, 270), "TP2": (4.4, 106.1, 0),
 "TP1": (4.6, 76.6, 0), "TP3": (107.5, 70.0, 0), "D28": (111.7, 69.4, 270), "TP4": (123.6, 69.8, 0), "TP5": (200, 70, 0),
 "TP6": (26.0, 70.2, 0), "TP7": (62.6, 70.0, 0), "TP8": (206.5, 77.4, 0), "TP9": (90.5, 66.0, 0), "TP10": (160, 70, 0), "TP11": (3.4, 128, 0), "TP12": (172, 46, 0),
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
    "Q0": (15.05, 12.95, 270),     # Qx0  PXT2222A, pins up: base left (on the pad the BFQ19S base used), collector centre, emitter right
    "Q1": (14.0, 19.5, 0),         # Qx1  2N4401 sink
    "R5": (11.6, 23.0, 270),       # Rx5  sink emitter
    "T0": (8.0, 26.0, 0),          # TPx0 bias test point on the sink emitter
    "R6": (15.0, 23.0, 270),       # Rx6  sink base - VREF
    "C2": (22.0, 10.4, 270),       # Cx2  push-pull option
    "R7": (22.0, 15.8, 270),       # Rx7  push-pull option
    "R8": (18.2, 23.0, 270),       # Rx8  47 ohm output
    "C3": (18.5, 33.2, 270),       # Cx3  output coupling, straddles the VREF rail
    "R9": (10.0, 41.0, 180),       # Rx9  10k bleed
    "J0": (12.5, 47.5, 180),       # Jx0  output BNC, pointing off the rear edge
}
SOLID_GND = ("C20", "C21", "U1", "C26", "C19", "HS1", "U2")     # regulator output loop: ground pads joined to the pours without thermal spokes
def X(k, lx): return SX0 + PITCH * k + lx
for k in range(8):
    for key, (x, y, r) in STRIP.items():
        PL[f"{'TP' if key[0] == 'T' else key[0]}{100 + (k + 1) * 10 + int(key[1])}"] = (X(k, x), SY + y, r)
PREROUTE = [("BUSA", 1.2, [(X(0, 3.0), Y_BUS), (90, Y_BUS)]), ("BUSB", 1.2, [(100, Y_BUS), (X(7, 3.0), Y_BUS)]),
            # 12 V rail, 1.5 mm. The feed from the regulator is left to the router (it has to cross the bus rail).
            ("VCC", 1.5, [(2.5, Y_VCC), (208.6, Y_VCC), (208.6, 86.0)]), ("VCC", 1.0, [(205.3, Y_VCC), (205.3, 86.5)]),
            ("VCC", 1.0, [(206.5, Y_VCC), (206.5, 77.4)]), ("VCC", 1.0, [(4.6, Y_VCC), (4.6, 76.6)]),
            ("VREF", 0.6, [(4.4, 106.1), (4.4, 107.7), (12.2, 107.7), (12.2, Y_VREF), (X(7, 15.0), Y_VREF)]),
            # K1 needs each antenna on two diagonally opposite contacts, so one diagonal has to cross the other: 7 mm on the bottom between two relay pins,
            # instead of a loop of top-layer track right round the ANT A input
            ("ANTB", 0.4, [(24.0, 27.16), (29.08, 22.08)], "B"),
            # rev E.3 driver copper, all fixed so the router cannot lengthen it. Stopper to base: 2.75 mm. Emitter to diode anode: 3 mm. Diode cathode to the stopper's far pad: 3 mm.
            ("B1Q", 0.4, [(130.75, 64.0), (128.0, 64.0)]), ("B2Q", 0.4, [(119.71, 64.0), (116.96, 64.0)]),
            ("E1Q", 0.4, [(125.0, 64.0), (122.25, 64.0)]), ("E1Q", 0.4, [(125.0, 64.0), (125.0, 65.7), (125.2, 67.0)]), ("E1Q", 0.4, [(121.82, 67.0), (122.25, 64.0)]),
            ("E1Q", 0.4, [(122.25, 64.0), (122.2, 60.9)]), ("E1Q", 0.4, [(125.2, 67.0), (123.6, 69.8)]),
            ("B1C", 0.4, [(132.82, 67.0), (133.29, 64.0)]),
            ("E2Q", 0.4, [(113.96, 64.0), (110.5, 64.0)]), ("E2Q", 0.4, [(113.96, 64.0), (113.96, 65.7), (114.2, 67.0)]), ("E2Q", 0.4, [(114.2, 67.0), (114.6, 70.5)]),
            ("E2Q", 0.4, [(114.2, 67.0), (111.7, 69.4)]), ("E2Q", 0.4, [(111.7, 69.4), (107.5, 70.0)]),
            ("CFD", 0.4, [(158.0, 26.7), (161.8, 25.6)]),      # C7 to its damper R56
            # collector decouplers straight above the two collector strips
            ("VCD", 0.8, [(126.5, 56.3), (126.5, 58.8)]), ("VCD", 0.8, [(115.46, 56.3), (115.46, 58.8)]),
            # sink: emitter resistor R8, and D28 (anode) to Q3's base and on to R9
            ("SED", 0.4, [(117.14, 70.5), (120.2, 69.9)]),
            ("SBD", 0.4, [(111.7, 77.02), (113.0, 75.7), (115.87, 72.83), (115.87, 70.5)]), ("SBD", 0.4, [(111.7, 77.02), (105.6, 77.02), (104.9, 76.5)]),
            # power-off bypass line: from the enable jumper JP2 down the left edge on the top layer to K6 at OUT 1, with K6's coil feed inside it
            ("BYPL", 0.4, [(13.5, 49.94), (0.8, 49.94), (0.8, 114.48), (10.28, 114.48)]), ("BYPL", 0.4, [(5.2, 114.48), (5.2, 117.02)]),
            ("VCC", 0.5, [(2.5, Y_VCC), (1.9, Y_VCC + 0.8), (1.9, 109.4), (5.2, 109.4)]),
            # OUT 1 changeover at K6: amplifier output to the normally-open contact, jack to the common
            ("P1", 0.4, [(10.28, 119.56), (10.28, 121.5), (13.78, 125.0), (16.0, 125.0)]),
            ("PJ1", 0.4, [(10.28, 117.02), (7.74, 117.02), (7.74, 121.4), (6.6, 122.54), (6.6, 126.9), (18.5, 126.9), (18.5, 131.5)]),
            # two DC lines between the input and the protection logic, on the BOTTOM layer hard against the top board edge, where they cut no return path:
            # the filtered overload sense (R28/C30 to R29) and the K7 gate line (R52 to C35/R53/Q5)
            ("OVS", 0.4, [(68.7, 3.4), (68.7, 1.5), (168.0, 1.5), (168.0, 3.3)], "B"),
            ("GQ5", 0.4, [(194.7, 3.3), (194.7, 0.7), (45.0, 0.7), (45.0, 3.1)], "B"),
            ("GQ5", 0.4, [(45.0, 3.1), (48.3, 3.1)]), ("GQ5", 0.4, [(45.0, 3.1), (43.25, 4.85), (43.25, 27.6), (44.5, 28.85), (44.5, 32.2), (41.78, 32.2), (41.78, 30.3)]),
            # logic supply: from the far end of the 12 V rail up the right edge
            ("VCC", 0.5, [(206.5, 77.4), (208.2, 75.0), (209.6, 75.0)]), ("VLOG", 0.5, [(209.6, 67.38), (209.6, 30.0)]),
            ("VREF", 0.6, [(104.9, 76.5 + 7.62), (104.9, Y_VREF)]),
            # relay-coil lines for K1 and K2 along the top edge, on the top layer, so they do not cut the ground plane under the input chain
            ("KC1", 0.4, [(30.32, 11.5), (30.32, 1.4), (92.66, 1.4), (92.66, 6.5)]),
            ("KC2", 0.4, [(52.32, 15.7), (52.32, 2.15), (90.12, 2.15), (90.12, 6.5)]),
            # K2-to-K3 link with the clamp strings hanging off it: straight, on the top layer
            ("FA", 0.4, [(51.08, 27.62), (72.0, 27.62)]), ("FA", 0.4, [(59.5, 22.62), (59.5, 27.62)]), ("FA", 0.4, [(62.5, 22.62), (62.5, 27.62)]),
            # K3-to-K4 link: straight, on the top layer (the router otherwise sometimes drops it to the bottom and cuts the ground plane)
            ("FC", 0.4, [(77.08, 27.62), (108.0, 27.62)])]
for k in range(8):
    PREROUTE.append(("VREF", 0.6, [(X(k, 15.0), SY + 30.62), (X(k, 15.0), Y_VREF)]))
# Every port's own nets come from one copper template (port_template.json, coordinates relative to the strip origin),
# so all eight ports are identical. Regenerate it only if the strip placement changes.
_tpl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "port_template.json")))
for k in range(8):
    for net, w, x1, y1, x2, y2 in _tpl:
        if k == 0 and net == "P" and (x1, y1, x2, y2) == (12.5, 41.0, 12.5, 47.5): continue      # port 1: the jack is reached through K6, not directly
        PREROUTE.append((f"{net}{k + 1}", w, [(X(k, x1), SY + y1), (X(k, x2), SY + y2)]))
