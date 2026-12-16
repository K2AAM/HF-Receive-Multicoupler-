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
REGIONS = {   # section-title prefix -> (x0, y0, x1, y1)
    "SUPPLY": (226.0, 3.0, 297.0, 96.0),
    "ANT A AND": (126.0, 24.0, 148.0, 44.0),
    "PREAMPLIFIER": (128.0, 3.0, 223.0, 86.0),
    "DISTRIBUTION": (156.0, 88.0, 203.0, 103.0),
    "STAGE 2 - ANTENNA": (3.0, 118.0, 59.0, 200.0),
    "STAGE 2 - 10 dB": (3.0, 62.0, 59.0, 116.0),
    "STAGE 2 - AM": (3.0, 10.0, 59.0, 60.0),
    "STAGE 2 - FIXED": (61.0, 3.0, 125.0, 30.0),
    "STAGE 2 - PROTECTION": (61.0, 30.0, 125.0, 84.0),
    "STAGE 2 - TRANSMITTER": (61.0, 86.0, 88.0, 126.0),
    "STAGE 2 - FRONT-PANEL": (89.5, 86.0, 121.0, 126.0),
    "STAGE 2 - TEST": (128.0, 88.0, 154.0, 104.0),
    "TEST POINTS": (205.0, 98.0, 297.0, 110.0),
    "MECHANICAL": None,
}
for n in range(4): REGIONS[f"OUTPUT PAIR {n+1}"] = (XC[n] - 27.5, 127.8 if n == 0 else 116.5, XC[n] + 27.5, Y_BAR - 39.0)
MECH = {"HB1": (62.5, Y_BAR + 2.5, 0), "HB2": (296.0, Y_BAR + 2.5, 0), "FN1": ((XC[0] + XC[1]) / 2, Y_BAR - 14.0, 0), "FN2": ((XC[1] + XC[2]) / 2, Y_BAR - 14.0, 0),
        "FN3": ((XC[2] + XC[3]) / 2, Y_BAR - 14.0, 0), "FN4": (X0 + 17.5, 105.5, 90),
        "MH1": (5.0, 5.0, 0), "MH2": (295.0, 5.0, 0), "MH3": (27.0, 204.0, 0), "MH4": (295.0, 206.0, 0), "MH5": (X0, 208.0, 0), "MH6": (54.5, 204.0, 0)}
PL.update(MECH)
PL["R813"] = (130.0, 108.0, 0)          # panel POWER LED feed: does not fit its region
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
    for k, refs in queue.items():
        x0, y0, x1, y1 = REGIONS[k]; cx, cy, shelf = x0, y0, 0.0
        for r in refs:
            bx0, bx1, by0, by1 = get_bbox(parts[r]["fp"], 0); w, h = bx1 - bx0, by1 - by0
            if cx + w > x1: cx, cy, shelf = x0, cy + shelf + 1.6, 0.0
            PL[r] = (round(cx - bx0, 2), round(cy - by0, 2), 0); cx += w + 1.6; shelf = max(shelf, h)
            if cy + h > y1: over.append((k, r))
    return over
