"""Placement for the single 8-port board. Board coordinates in mm, origin at the top-left corner, x right, y down.

Top-left: the front-end circuit, placed as on the separate front-end board (input top left, filters folded beside
their switches, low-pass along the top, T1, then the two followers running down to the board centre).
Top-right: 13.8 V input and the 12 V regulator. Bottom: eight identical port strips at 25 mm pitch.

Straight, pre-routed rails serve the ports so that all eight see the same thing:
  BUS A (ports 1-4) and BUS B (ports 5-8) at y = 79.5, each fed at the board centre through its own 2.2 ohm resistor;
  VCC at y = 82.0, fed from the regulator down the right-hand edge;
  VREF at y = 119.7, fed from the reference LED on the left edge; the driver sink's base resistor R9 reaches it
  by bridging the VCC rail in the gap between ports 4 and 5."""
import place_fe, place_card
BOARD_W, BOARD_H = 212.0, 132.0
OYP = 70.0                                    # port block offset: card coordinates + OYP
Y_BUS, Y_VCC, Y_VREF = place_card.Y_BUS + OYP, place_card.Y_VCC + OYP, place_card.Y_VREF + OYP
SX0, SY, PITCH = place_card.SX0, place_card.SY + OYP, place_card.PITCH
MOVED = {"Q3", "R8", "R9", "C16", "R10", "R11", "R12", "D9", "C17", "J6", "F1", "D10", "C18", "C19", "U1", "C20", "C21", "TP1", "TP2", "TP5",
         "J2", "J3", "J4", "J5", "MH1", "MH2", "MH3", "MH4"}
PL = {r: v for r, v in place_fe.PL.items() if r not in MOVED}
PL.update({
 "MH1": (5, 5, 0), "MH2": (207, 5, 0), "MH3": (5, 126.5, 0), "MH4": (207, 126.5, 0), "MH5": (160, 55, 0), "MH6": (20, 66, 0),
 # bus feed at the board centre, just above the rails
 "C16": (95, 62, 270), "R10": (90, Y_BUS - 7.62, 270), "R11": (100, Y_BUS - 7.62, 270),
 # driver current sink; R9 bridges the VCC rail down to the VREF feed between ports 4 and 5
 "Q3": (109.0, 70.5, 180), "R8": (112.5, 71.5, 0), "R9": (104.9, 76.5, 270),
 # 13.8 V input and regulator, top right
 "J6": (150, 12, 0), "F1": (159.5, 12, 0), "D10": (179.5, 12, 180), "C18": (184.5, 12, 0), "C19": (184.5, 19.5, 0),
 "U1": (193, 22, 0), "C20": (198, 29, 0), "C21": (191, 29, 0), "TP1": (205, 30, 0), "TP5": (205, 22, 0),
 "C22": (208.4, 94, 270), "C23": (208.5, 101, 270),
 # sink reference on the left edge, R12 with one pad on the VCC rail
 "R12": (2.5, Y_VCC, 270), "D9": (3.4, 96.5, 90), "C17": (3.4, 101, 270), "TP2": (3.4, 108.5, 0),
})
def X(k, lx): return SX0 + PITCH * k + lx
for k in range(8):
    for key, (x, y, r) in place_card.STRIP.items():
        PL[f"{key[0]}{100 + (k + 1) * 10 + int(key[1])}"] = (X(k, x), place_card.SY + OYP + y, r)
PREROUTE = [("BUSA", 1.2, [(X(0, 3.0), Y_BUS), (90, Y_BUS)]), ("BUSB", 1.2, [(100, Y_BUS), (X(7, 3.0), Y_BUS)]),
            ("VCC", 0.8, [(2.5, Y_VCC), (208.5, Y_VCC), (208.5, 33.5), (205, 30)]),
            ("VREF", 0.6, [(3.4, 108.5), (3.4, Y_VREF), (X(7, 15.0), Y_VREF)]),
            ("VREF", 0.6, [(104.9, 76.5 + 7.62), (104.9, Y_VREF)])]
for k in range(8):
    PREROUTE.append(("VREF", 0.6, [(X(k, 15.0), SY + 30.62), (X(k, 15.0), Y_VREF)]))

# Every port's own nets are laid down from one template (port_template.json: the autorouter's result for one port,
# coordinates relative to the strip origin), so all eight ports are copper-identical. Regenerate the template only
# if the strip placement changes.
import json, os
_tpl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "port_template.json")))
for k in range(8):
    for net, w, x1, y1, x2, y2 in _tpl:
        PREROUTE.append((f"{net}{k + 1}", w, [(X(k, x1), SY + y1), (X(k, x2), SY + y2)]))
