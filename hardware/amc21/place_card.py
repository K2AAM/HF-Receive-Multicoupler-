"""Placement for the 4-port output card. Board coordinates in mm, origin at the top-left corner, x right, y down.
(x, y, rot) = footprint origin and KiCad rotation (2-pin parts: rot 0 pad 2 to the right, 90 up, 180 left, 270 down).

Three straight rails run the width of the board and are pre-routed so every port sees the same thing:
  BUS  at y = 9.5  (1.2 mm): the coupling capacitors Cx0 sit with one pad on it;
  VCC  at y = 12.0 (0.8 mm): passes under the Cx0 bodies; Rx1 and Rx3 sit with one pad on it;
  VREF at y = 49.7 (0.6 mm): passes under the output capacitors Cx3."""
BOARD_W, BOARD_H = 112.0, 62.0
Y_BUS, Y_VCC, Y_VREF = 9.5, 12.0, 49.7
PL = {"MH1": (5, 5, 0), "MH2": (107, 5, 0), "MH3": (5, 56.5, 0), "MH4": (107, 56.5, 0),
      "J1": (46.5, 4, 0),                                   # bus coax, centre of the bus rail
      "J2": (108.5, Y_VCC, 270), "C1": (108.4, 24, 270), "C2": (108.5, 31, 270), "TP1": (108.5, 38.5, 0),
      "R1": (2.5, Y_VCC, 270), "D1": (3.4, 26.5, 90), "C3": (3.4, 31, 270), "TP2": (3.4, 38.5, 0), "TP3": (108.5, 44.0, 0)}
SX0, SY, PITCH = 6.0, 14.0, 25.0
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
    "J0": (12.5, 42.5, 0),         # Jx0  output coax pads
}
for k in range(4):
    for key, (x, y, r) in STRIP.items():
        PL[f"{key[0]}{(k + 1) * 10 + int(key[1])}"] = (SX0 + PITCH * k + x, SY + y, r)
def X(k, lx): return SX0 + PITCH * k + lx
PREROUTE = [("BUSIN", 1.2, [(X(0, 3.0), Y_BUS), (X(3, 3.0), Y_BUS)]), ("BUSIN", 1.2, [(46.5, 4.0), (46.5, Y_BUS)]),
            ("VCC", 0.8, [(2.5, Y_VCC), (108.5, Y_VCC)]),
            ("VREF", 0.6, [(3.4, 38.5), (3.4, Y_VREF), (X(3, 15.0), Y_VREF)])]
for k in range(4):
    PREROUTE.append(("VREF", 0.6, [(X(k, 15.0), SY + 30.62), (X(k, 15.0), Y_VREF)]))
