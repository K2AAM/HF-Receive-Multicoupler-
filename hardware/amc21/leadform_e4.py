#!/usr/bin/env python3
"""Dimensioned dry-fit drawing: output-follower clamp bar (owner: original dimensions retained) and the outward lead forming of the vertical
2 W emitter resistors R2x0 / R2x1 ... R5x0 / R5x1 (Vishay PR02: body D 3.9 mm max, L 10.0 mm max, Cu lead 0.78 mm; published data sheet).
Board positions from dump9.json (released board). Writes amc21_e4_leadform_clampbar.pdf. Drafting aid; verify on the bench with real parts."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
J = json.load(open("dump9.json"))["fps"]
YB, BW, BH, Z0 = 178.0, 6.0, 6.0, 4.2          # bar joint line (board y), half width, height, underside height above board
BORE, D_PR02, L_PR02, OFF = 9.0, 3.9, 10.0, 1.5  # bore, PR02 body, outward body offset by lead forming
def dim(ax, x0, y0, x1, y1, txt, off=0.0, horiz=True, fs=6):
    if horiz:
        ax.annotate("", (x0, y0 + off), (x1, y1 + off), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text((x0 + x1) / 2, y0 + off + 0.3, txt, ha="center", va="bottom", fontsize=fs)
    else:
        ax.annotate("", (x0 + off, y0), (x1 + off, y1), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text(x0 + off + 0.3, (y0 + y1) / 2, txt, ha="left", va="center", fontsize=fs, rotation=90)
fig = plt.figure(figsize=(16.5, 11.7))
fig.suptitle("AMC-21 rev E.4 rc2b — clamp bar dry-fit and emitter-resistor lead forming (pair 1 shown; pairs 2–4 identical by translation)\n"
             "Drafting aid, not a fabrication drawing. Dimensions in mm. Board coordinates from the released board file. Verify with real parts before soldering.", fontsize=10)
# ---- plan view
ax = fig.add_axes([0.04, 0.42, 0.62, 0.48]); ax.set_aspect("equal"); ax.set_title("PLAN (top view), pair 1: Q203 / Q204, R210 / R211", fontsize=9)
x0, x1 = 66, 116
ax.add_patch(Rectangle((x0, YB - BW), x1 - x0, BW, fc="0.85", ec="k", lw=0.8)); ax.add_patch(Rectangle((x0, YB), x1 - x0, BW, fc="0.92", ec="k", lw=0.8))
ax.text(x0 + 1, YB - BW / 2, "bar half B (front) 6 x 6", fontsize=6, va="center"); ax.text(x0 + 1, YB + BW / 2, "bar half A (rear) 6 x 6", fontsize=6, va="center")
for q in ("Q203", "Q204"):
    x, y = J[q][:2]; ax.add_patch(Circle((x, y), BORE / 2, fill=False, lw=0.8)); ax.add_patch(Circle((x, y), 4.25, fill=False, lw=0.4, ls="--")); ax.text(x, y, q, ha="center", va="center", fontsize=6)
for r in ("R210", "R211"):
    x, y = J[r][:2]
    ax.add_patch(Circle((x, y), D_PR02 / 2, fill=False, ec="red", lw=0.8, ls="--"))
    ax.add_patch(Circle((x, y + OFF), D_PR02 / 2, fill=False, ec="tab:blue", lw=1.2))
    ax.plot([x], [y], "k+", ms=5); ax.text(x + 2.4, y + OFF + 1.2, f"{r} formed", fontsize=6, color="tab:blue")
    p2x = x - 5.08 if J[r][2] == 180.0 else x + 5.08; ax.add_patch(Circle((p2x, y), 0.6, fill=False, lw=0.6)); ax.text(p2x, y + 1.1, "pad 2", fontsize=5, ha="center")
xr, yr = J["R210"][:2]
dim(ax, xr - 4, YB + BW, xr - 4, yr - D_PR02 / 2, f"{yr - D_PR02 / 2 - (YB + BW):.2f} as placed (red)", horiz=False, off=-0.5)
dim(ax, xr + 3, YB + BW, xr + 3, yr + OFF - D_PR02 / 2, f"{yr + OFF - D_PR02 / 2 - (YB + BW):.2f} formed (blue)", horiz=False, off=0.5)
dim(ax, J["Q203"][0], YB - BW - 1.5, J["Q204"][0], YB - BW - 1.5, f"{J['Q204'][0] - J['Q203'][0]:.2f} can pitch in a pair")
dim(ax, xr, yr + 4.5, xr + OFF * 0, yr + 4.5, "")
ax.text(x0, YB - BW - 5.5, f"Bar joint line y = {YB:.1f} (board), bar spans y {YB - BW:.1f} … {YB + BW:.1f}. Bores {BORE:.1f} mm on the joint line at the can centres.\n"
        f"PR02 body (D {D_PR02} max) stands over pad 1. As placed its edge is {yr - D_PR02 / 2 - (YB + BW):.2f} mm from the bar: no working clearance.\n"
        f"Form pad-1 lead with a {OFF:.1f} mm outward (away from the bar, +y) joggle 2 mm above the board -> {yr + OFF - D_PR02 / 2 - (YB + BW):.2f} mm clearance.", fontsize=6.5, va="top")
ax.set_xlim(x0 - 2, x1 + 2); ax.set_ylim(YB + 14, YB - BW - 12); ax.set_xlabel("board x (mm)"); ax.set_ylabel("board y (mm)")
# ---- section through R210 / bar (looking along the bar, -x)
bx = fig.add_axes([0.70, 0.42, 0.28, 0.48]); bx.set_aspect("equal"); bx.set_title("SECTION A–A through R210 (y–z plane)", fontsize=9)
bx.add_patch(Rectangle((YB - BW - 4, -1.6), 2 * BW + 16, 1.6, fc="0.7", ec="k", lw=0.6)); bx.text(YB - BW - 3.5, -0.8, "PCB 1.6", fontsize=6, va="center")
bx.add_patch(Rectangle((YB - BW, Z0), BW, BH, fc="0.85", ec="k")); bx.add_patch(Rectangle((YB, Z0), BW, BH, fc="0.92", ec="k"))
dim(bx, YB + BW + 0.5, 0, YB + BW + 0.5, Z0, f"{Z0}", horiz=False, off=-0.2); dim(bx, YB - BW - 1.5, Z0, YB - BW - 1.5, Z0 + BH, f"{BH}", horiz=False)
yb = yr + OFF; zb = 2.0
bx.add_patch(Rectangle((yb - D_PR02 / 2, zb), D_PR02, L_PR02, fill=False, ec="tab:blue", lw=1.2)); bx.text(yb + D_PR02 / 2 + 0.3, zb + L_PR02 / 2, "PR02 body\nD 3.9 x L 10.0 max", fontsize=6, color="tab:blue")
bx.add_patch(Rectangle((yr - D_PR02 / 2, zb), D_PR02, L_PR02, fill=False, ec="red", lw=0.6, ls="--"))
bx.plot([yr, yr, yb, yb], [0, 1.0, 1.6, zb], color="k", lw=1.2); bx.text(yr - 0.4, 0.6, "pad 1", fontsize=5, ha="right")
dim(bx, YB + BW, Z0 + BH + 1.5, yb - D_PR02 / 2, Z0 + BH + 1.5, f"{yb - D_PR02 / 2 - (YB + BW):.2f}")
dim(bx, yr, -2.8, yb, -2.8, f"{OFF:.1f} joggle")
bx.set_xlim(YB - BW - 5, YB + BW + 12); bx.set_ylim(-4, 16); bx.set_xlabel("board y (mm)"); bx.set_ylabel("height above board z (mm)")
# ---- notes
nx = fig.add_axes([0.04, 0.03, 0.92, 0.34]); nx.axis("off")
notes = [
 "1. Clamp bar: original dimensions retained (owner decision 2026-12-17): two 6061-T6 halves 6 x 6 mm, bores 9.0 mm on the joint line, underside 4.2 mm above the board, M3 at HB1 / HB2 (mech drawing sheet 1).",
 "2. PR02 published dimensions (Vishay doc 28729): body D 3.9 max, L1 10.0 max, Cu lead 0.78 +/- 0.05 mm. Board hole 1.2 mm (DIN0414 footprint), so the lead joggle does not stress the pad.",
 "3. Forming (each of the 16 emitter resistors R2x0, R2x1 … R5x0, R5x1): bend pad-1 lead with round-nose pliers: 1.0 mm straight from the body cap, 45-degree joggle of 1.5 mm toward +y (away from the bar),",
 "   then straight down into pad 1. Seat the body 2.0 mm above the board (spacer: a 2 mm drill shank, removed after soldering). The return lead runs over the top of the body down to pad 2 (5.08 mm pitch).",
 "4. Result: about 1.6 mm air gap between the body (up to about 115 C hot spot, REF) and the bar; nothing touches the bar except the cans. The formed body keeps >= 0.3 mm from every other part's fab outline (scripted check).",
 "5. Dry-fit order: fit the bar halves on the empty board with two M3 screws; offer up one formed PR02 per pair; check with a 1.5 mm feeler or drill shank between body and bar; then solder.",
 "6. Keep bends at least 1 mm from the end cap (good practice; no Vishay figure was checked). Keep the body vertical (no lean) so it cannot drift back toward the bar when hot.",
 "7. NOT VERIFIED PHYSICALLY. The bar-to-can fit, bore diameter against the actual can diameter (TO-39 can 8.5 mm nominal) and the resistor body height all need the real parts."]
for i, t in enumerate(notes): nx.text(0, 1 - i * 0.12, t, fontsize=7.5, va="top")
fig.savefig("amc21_e4_leadform_clampbar.pdf"); print("wrote amc21_e4_leadform_clampbar.pdf")
