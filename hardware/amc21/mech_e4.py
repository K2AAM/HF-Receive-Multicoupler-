#!/usr/bin/env python3
"""E.4 mechanical drawings (hardware/amc21/mech_e4.py -> amc21_e4_mechanical.pdf). Dimensions in mm, derived from place_e4.py so that the
drawings and the PCB stay in step. DRAFT for a controlled engineering prototype: not checked against a physical enclosure or a test fit.
Sheet 1: split TO-39 clamp bar (two 6061 halves). Sheet 2: TO-39 mounting section and the regulator angle bracket. Sheet 3: enclosure, panels and
board position (330 x 310 x 100 mm box, as in the thermal model)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, Arc
import place_e4 as P
CANS = sorted(x + s * 11.0 for x in P.XC for s in (-1, 1))          # can centres along the bar (board x)
HB = (62.5, 296.0); BAR_X0, BAR_X1 = HB[0] - 5.0, min(HB[1] + 3.5, P.BOARD_W - 0.5); BW, BH = 6.0, 6.0
SCREWS = sorted([x for x in P.XC] + [(P.XC[k] + P.XC[k + 1]) / 2 for k in range(3)])
def dim(ax, x1, y1, x2, y2, txt, off=0.0, vert=False, fs=6):
    if vert:
        ax.annotate("", (x1 + off, y1), (x1 + off, y2), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text(x1 + off + 0.8, (y1 + y2) / 2, txt, fontsize=fs, rotation=90, va="center")
    else:
        ax.annotate("", (x1, y1 + off), (x2, y1 + off), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text((x1 + x2) / 2, y1 + off + 0.6, txt, fontsize=fs, ha="center")
def title(fig, t, sub):
    fig.text(0.02, 0.97, t, fontsize=11, weight="bold", va="top"); fig.text(0.02, 0.935, sub, fontsize=7, va="top")
    fig.text(0.98, 0.02, "AMC-21 rev E.4 - DRAFT, not test-fitted - NOT FOR FABRICATION - 2026-12-16", fontsize=6, ha="right")
with PdfPages("amc21_e4_mechanical.pdf") as pdf:
    # ---------- sheet 1: clamp bar ----------
    fig = plt.figure(figsize=(16.5, 11.7)); title(fig, "Sheet 1 - Split TO-39 clamp bar (grounded; eight 2N3866, cases = collectors = GND)",
        "Material 6061-T6 flat 6 x 6 mm, two halves A (rear) and B (front). Make: clamp the two flats together, drill the eight bores 9.0 mm ON THE JOINT LINE, then separate -> matched half-bores.\n"
        "TO-39 cap diameter 8.51-8.94 mm (JEDEC TO-205AD): the halves close on the cap with thermal compound. Joint gap before tightening about 0.3 mm. Screws M2.5 x 12 through A, tapped M2.5 in B, at the seven marked points.\n"
        "Ends: M3 clearance holes 3.4 mm to standoffs at HB1 / HB2 (board pads, GND) and on to the chassis. Deburr every edge; no anodize on the bores or the end faces (ground path).")
    ax = fig.add_axes([0.03, 0.42, 0.94, 0.42]); ax.set_aspect("equal"); ax.axis("off")
    L = BAR_X1 - BAR_X0
    for y0, lab in ((0, "half B (front, tapped M2.5)"), (BW, "half A (rear, 2.7 mm clearance)")):
        ax.add_patch(Rectangle((BAR_X0, y0), L, BW, fill=False, lw=0.8)); ax.text(BAR_X0 + 2, y0 + BW / 2, lab, fontsize=6, va="center")
    for x in CANS: ax.add_patch(Circle((x, BW), 4.5, fill=False, lw=0.8)); ax.plot([x], [BW], "k+", ms=4)
    for x in SCREWS: ax.add_patch(Circle((x, BW), 1.35, fill=False, lw=0.6, ls="--")); ax.plot([x, x], [0.4, 2 * BW - 0.4], lw=0.4, ls=":", color="k")
    for x in HB: ax.add_patch(Circle((x, BW), 1.7, fill=False, lw=0.8))
    dim(ax, BAR_X0, 0, BAR_X1, 0, f"{L:.1f}", off=-4)
    xs = [BAR_X0] + CANS + [BAR_X1]
    for a, b in zip(CANS, CANS[1:]): dim(ax, a, 2 * BW, b, 2 * BW, f"{b - a:.1f}", off=2.5)
    dim(ax, BAR_X0, 2 * BW, CANS[0], 2 * BW, f"{CANS[0] - BAR_X0:.1f}", off=2.5)
    dim(ax, BAR_X0, 2 * BW, HB[0], 2 * BW, f"{HB[0] - BAR_X0:.1f}", off=6.5); dim(ax, BAR_X0, 2 * BW, HB[1], 2 * BW, f"{HB[1] - BAR_X0:.1f} (HB2)", off=10)
    for x in SCREWS: ax.text(x, -1.6, f"{x - BAR_X0:.1f}", fontsize=5, ha="center")
    ax.text(BAR_X0, -7.5, "Screw positions from the left end (between cans, centre of each pair and between pairs). Bore centres = PCB can centres (board x - %.1f)." % BAR_X0, fontsize=6)
    ax.set_xlim(BAR_X0 - 5, BAR_X1 + 5); ax.set_ylim(-10, 2 * BW + 14)
    ax2 = fig.add_axes([0.05, 0.05, 0.4, 0.32]); ax2.set_aspect("equal"); ax2.axis("off"); ax2.set_title("Section through a bore (looking along the bar), scale 5:1", fontsize=8)
    ax2.add_patch(Rectangle((-6, 4.2), 5.85, 6.0, fill=False, lw=1)); ax2.add_patch(Rectangle((0.15, 4.2), 5.85, 6.0, fill=False, lw=1))
    ax2.add_patch(Rectangle((-4.4, 3.2), 8.8, 6.4, fill=False, lw=0.8, ls="--")); ax2.add_patch(Rectangle((-4.7, 2.7), 9.4, 0.5, fill=False, lw=0.8, ls="--"))
    ax2.plot([-8, 8], [0, 0], lw=1.2, color="g"); ax2.text(8.3, 0, "PCB top", fontsize=6, va="center", color="g")
    for x in (-2.54, 0, 2.54): ax2.plot([x, x], [-1.6, 2.7], lw=0.6)
    ax2.add_patch(Rectangle((-4.5, 0), 9.0, 2.7, fill=False, lw=0.5, hatch="///")); ax2.text(5.2, 1.3, "spacer 2.7 mm (TO-5 pad, nylon)", fontsize=6)
    dim(ax2, -6, 4.2, -6, 10.2, "6.0", off=-1.2, vert=True); dim(ax2, -6, 10.2, 6, 10.2, "12.0 (two 6.0 halves)", off=1.0)
    dim(ax2, -4.45, 9.6, 4.45, 9.6, "cap 8.51-8.94", off=-3.2); ax2.text(-3.8, 6.8, "TO-39 cap", fontsize=6)
    dim(ax2, 9.5, 0, 9.5, 4.2, "4.2 (bar underside)", off=0.0, vert=True)
    ax2.set_xlim(-12, 20); ax2.set_ylim(-3, 14)
    fig.text(0.5, 0.33, "Notes\n"
        "1. The bar is board ground: it bonds to HB1 / HB2 (PCB GND pads) and through the standoffs to the chassis. Do not anodize the contact faces.\n"
        "2. Fit order: solder all eight 2N3866 on 2.7 mm spacers, offer the two halves up with compound on the caps, insert the seven M2.5 screws finger-tight,\n"
        "    then tighten from the centre outward to about 0.3 N m. The caps must not be loaded sideways: leads should stay straight.\n"
        "3. Keep-out on the PCB under the bar: y = Y_BAR +/- 6.0 mm (drawn on F.Fab / Dwgs.User). Tall parts must stay outside it.\n"
        "4. Optional pair shields (FN1-FN3) stand between pairs and end about 1 mm short of the bar; they are not bonded to it except through ground.\n"
        "5. Thermal estimate (sim/tmc/thermal_e4.py): about 5.9 W (REF) / 3.8 W (OPT) into the bar; can-to-bar resistance assumed 5 C/W per can - measure it\n"
        "    (commissioning step 9) before relying on the junction estimates.", fontsize=7, va="top")
    pdf.savefig(fig); plt.close(fig)
    # ---------- sheet 2: regulator bracket and Q101-Q103 heatsinks ----------
    fig = plt.figure(figsize=(16.5, 11.7)); title(fig, "Sheet 2 - Regulator angle bracket (Q601, U601, U602) and driver-stage heatsinks",
        "The three TO-220 devices stand at the right board edge with their tabs facing the side wall (PCB rot 270 at x = 295.5). All three tabs are at DIFFERENT negative potentials (Q601 = RNF, U601 = PRE, U602 = VLIN):\n"
        "each needs its own insulating pad (Bergquist SP400-0.007 or equivalent) and shoulder washer. Bracket 3 mm 6061 angle 25 x 25 mm, bolted to the floor AND the side wall; check isolation with an ohmmeter after assembly.")
    ax = fig.add_axes([0.05, 0.38, 0.55, 0.48]); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Bracket, view from inside the box (looking at the wall)", fontsize=8)
    ax.add_patch(Rectangle((0, 0), 80, 25, fill=False, lw=1)); ax.add_patch(Rectangle((0, 0), 80, 3, fill=False, lw=0.6, hatch="..."))
    for y, n in ((20, "Q601"), (40, "U601"), (60, "U602")):
        cx = y; ax.add_patch(Rectangle((cx - 5.1, 3.5), 10.2, 15.0, fill=False, lw=0.6, ls="--")); ax.add_patch(Circle((cx, 3.5 + 12.2), 1.7, fill=False)); ax.text(cx, 1.0, n, fontsize=6, ha="center")
    for x in (8, 72): ax.add_patch(Circle((x, 1.5), 1.7, fill=False))
    for x in (5, 75): ax.add_patch(Circle((x, 18), 1.7, fill=False))
    dim(ax, 0, 25, 80, 25, "80 (board y 0-80 at the right edge)", off=2); dim(ax, 20, 25, 40, 25, "20.0", off=6); dim(ax, 40, 25, 60, 25, "20.0", off=6)
    ax.text(0, -6, "Tab hole centres 12.2 mm above the PCB top (TO-220 vertical footprint, standard lead bend). M3 x 10 screws, nylon shoulder washers.\n"
            "Floor flange: two M3 to the chassis floor. Wall flange: two M3 to the side wall. Bracket at board ground (chassis).", fontsize=6)
    ax.set_xlim(-5, 90); ax.set_ylim(-12, 36)
    fig.text(0.63, 0.84, "Driver-stage heatsinks (TMC Fig 7.3 style)\n\n"
        "Q101 2N5160: push-on star heatsink, about 45 C/W class. Case = collector = VP (-27 V):\n"
        "   the fins must not touch ground, the fence FN4 or the T101 core.\n"
        "Q102 2N5160, Q103 2N3866: push-on disc heatsinks, about 60 C/W class.\n"
        "   Q102 case = VP, Q103 case = GND: keep the two discs at least 1 mm apart.\n"
        "D101 1N456A stands between the two cans touching both (thermal tracking),\n"
        "   with a sleeve of thin heat-shrink so it cannot short either case.\n\n"
        "Estimated junctions (thermal_e4.py, sealed box, 40 C room, high mains):\n"
        "   Q101 about 90 C, Q102 / Q103 about 107 C (REF); 200 C rating.\n"
        "   These use assumed heatsink figures: confirm the chosen parts.", fontsize=8, va="top")
    pdf.savefig(fig); plt.close(fig)
    # ---------- sheet 3: enclosure ----------
    fig = plt.figure(figsize=(16.5, 11.7)); title(fig, "Sheet 3 - Enclosure, panels and board position (330 x 310 x 100 mm aluminium box)",
        "Board 300 x 218 mm on six M3 standoffs (MH1-MH6, 10 mm), rear edge 2.5 mm inside the rear panel so the BNCs pass through it. The 89.5 mm strip at the front holds the transformer (front right) and the panel controls.\n"
        "Ventilation: about 50 cm2 of slots low on both sides and 50 cm2 high (thermal_e4.py assumes this; sealed, the internal air runs about 10 K hotter). Slots no wider than 3 mm.")
    ax = fig.add_axes([0.04, 0.1, 0.58, 0.78]); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Top view, lid off (front panel at the top, as the PCB is drawn)", fontsize=8)
    ax.add_patch(Rectangle((0, 0), 330, 310, fill=False, lw=1.2))
    bx, by = 15.0, 89.5; ax.add_patch(Rectangle((bx, by), P.BOARD_W, P.BOARD_H, fill=False, lw=0.8, color="g"))
    for k, (x, y, r) in P.MECH.items():
        if k.startswith("MH"): ax.add_patch(Circle((bx + x, by + y), 1.7, fill=False, color="g"))
    for ref, x in (("ANT A", 14.0), ("ANT B", 40.0)) + tuple((f"OUT {i+1}", c) for i, c in enumerate(CANS)):
        ax.add_patch(Rectangle((bx + x - 5, 310 - 0.5), 10, 3, color="k")); ax.text(bx + x, 315.5, ref, fontsize=5, ha="center")
    ax.add_patch(Rectangle((215, 15), 94, 46, fill=False, lw=0.8, ls="--")); ax.text(218, 38, "transformer 186E28\n93.5 x 46 x 49 mm", fontsize=6)
    ax.add_patch(Rectangle((bx + P.XC[0] - 28.5, by + P.Y_BAR - 6), P.XC[3] - P.XC[0] + 56.5, 12, fill=False, lw=0.8, color="b")); ax.text(bx + P.XC[0] - 28, by + P.Y_BAR - 8, "clamp bar", fontsize=6, color="b")
    ax.add_patch(Rectangle((bx + P.BOARD_W + 0.5, by + 3), 3, 80, color="0.5")); ax.text(bx + P.BOARD_W + 5, by + 40, "regulator\nbracket", fontsize=5)
    dim(ax, 0, 0, 330, 0, "330", off=-6); dim(ax, 0, 0, 0, 310, "310", off=-6, vert=True)
    dim(ax, 0, by + P.BOARD_H, bx, by + P.BOARD_H, f"{bx:.0f}", off=4); dim(ax, 0, 0, 0, by, f"{by:.0f}", off=6, vert=True)
    ax.set_xlim(-15, 345); ax.set_ylim(325, -15)
    fig.text(0.65, 0.86, "Front panel (left to right)\n"
        "   POWER switch (double-pole, mains) and POWER LED (D607 / panel LED via J7)\n"
        "   ANT A / B toggle, 10 dB PAD, AM REJECT, 2 MHz HPF toggles with LEDs (J7, 2 x 5)\n"
        "   OVERLOAD LED (J9), RESET push-button (J811), AUTO / LATCH (JP801 or a panel switch)\n"
        "   Wiring: J7 pin 1 is the -12 V relay rail, NOT ground (E.4 polarity).\n\n"
        "Rear panel\n"
        "   ANT A, ANT B and OUT 1-8 BNC (board edge, 4.5 mm through the panel)\n"
        "   IEC mains inlet with fuse holder (primary fuse T315 mA for 120 V, sized to the\n"
        "   transformer's datasheet), MUTE / PTT phono or BNC to J10 (MUTE, MRET)\n"
        "   Chassis bonding stud next to the antenna jacks.\n\n"
        "Transformer\n"
        "   REF Hammond 186E28 (28 V CT, 2 A, 56 VA) or OPT 24 V equivalent, on the floor at\n"
        "   the front right, primary wiring routed along the right wall, secondary twisted\n"
        "   to J601. Keep it at least 80 mm from T101 and the front-end relays (hum field).\n\n"
        "Not yet done: a test fit in a real box; a check of the panel cut-outs against the\n"
        "chosen switches and jacks; an earthing / safety review of the mains wiring.", fontsize=8, va="top")
    pdf.savefig(fig); plt.close(fig)
print("wrote amc21_e4_mechanical.pdf; cans at", CANS, "screws at", SCREWS)
