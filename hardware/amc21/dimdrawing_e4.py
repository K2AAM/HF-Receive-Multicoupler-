#!/usr/bin/env python3
"""Dimensioned board drawing (rc2c; rc2b layout plus the tall power parts): outline, mounting / clamp-bar holes, BNC centre lines, TO-220 row, T101, heat-sunk TO-39s, with
coordinates from the lower-left board corner (X right, Y up). Positions from dump9.json (released board; KiCad Y is inverted here).
Writes amc21_e4_dimensioned.pdf. Drafting aid for review and mechanical planning; the Gerber / drill data are authoritative."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
J = json.load(open("dump9.json")); E = J["edge"]; F = J["fps"]
W, H = E[2] - E[0], E[3] - E[1]
X = lambda x: x - E[0]; Y = lambda y: E[3] - y
fig, ax = plt.subplots(figsize=(16.5, 11.7)); ax.set_aspect("equal")
ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.4))
def dim(x0, y0, x1, y1, t, off, horiz=True):
    if horiz: ax.annotate("", (x0, y0 + off), (x1, y1 + off), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text((x0 + x1) / 2, y0 + off + 1, t, ha="center", fontsize=8)
    else: ax.annotate("", (x0 + off, y0), (x1 + off, y1), arrowprops=dict(arrowstyle="<->", lw=0.6)); ax.text(x0 + off - 1.5, (y0 + y1) / 2, t, rotation=90, va="center", ha="right", fontsize=8)
dim(0, 0, W, 0, f"{W:.1f}", -12); dim(0, 0, 0, H, f"{H:.1f}", -12, horiz=False)
rows = []
for r in sorted(F):
    x, y = X(F[r][0] + E[0]) if False else F[r][0], F[r][1]
for r in sorted(F, key=lambda k: (k[:2], k)):
    x, y = F[r][0], Y(F[r][1] + E[1]) if False else H - F[r][1]
    if r.startswith(("MH", "HB")):
        ax.add_patch(Circle((x, y), 1.6, fill=False, lw=1.0, ec="tab:blue")); ax.add_patch(Circle((x, y), 3.2, fill=False, lw=0.4, ls=":", ec="tab:blue"))
        ax.text(x + 3.6, y + 1.5, f"{r}  ({x:.1f}, {y:.1f})\nØ3.2 PTH, GND", fontsize=7, color="tab:blue"); rows.append((r, x, y, "3.2 mm plated, GND pad, M3"))
    elif r.startswith("J") and r[1:].isdigit() and r not in ("J601",) and F[r][2] == 180.0:
        ax.plot([x, x], [y - 3, y + 3], color="tab:red", lw=0.8); ax.plot([x], [y], "x", color="tab:red", ms=4); ax.text(x, y - 6, f"{r}\nx {x:.1f}", fontsize=6.5, ha="center", color="tab:red")
        ax.add_patch(Rectangle((x - 7.25, -25.4), 14.5, 25.4, fill=False, ec="tab:red", lw=0.4, ls="--"))
    elif r in ("Q101", "Q102", "Q103"):
        ax.add_patch(Circle((x, y), 4.76, fill=False, ec="tab:purple", lw=0.8)); ax.text(x, y + (6 if r != "Q103" else -7.5), f"{r} sleeve Ø9.52\n({x:.1f}, {y:.1f})", fontsize=6, color="tab:purple", ha="center")
    elif r in ("Q601", "U601", "U602", "Q602"):
        ax.add_patch(Rectangle((x - 5, y - 2.5), 10, 5, fill=False, ec="k", lw=0.6)); ax.text(x - 6, y, f"{r} ({x:.1f}, {y:.1f})", fontsize=6.5, ha="right", va="center")
    elif r == "T101":
        ax.add_patch(Rectangle((x - 7, y - 7), 14, 14, fill=False, ec="tab:green", lw=0.8)); ax.text(x, y + 8, f"T101 ({x:.1f}, {y:.1f})", fontsize=7, ha="center", color="tab:green")
    elif r in ("F601", "L601", "C601", "C602"):      # rc2c: tall power parts (published maximum heights)
        hgt = {"F601": "RXEF250 disc 20.8 x 3.0, h 25.4 max", "L601": "5800-330-RC vertical, Ø7.0, h about 21", "C601": "ECA-1JHG222 Ø18, h 37.5 max", "C602": "ECA-1JHG222 Ø18, h 37.5 max"}[r]
        ax.plot([x], [y], "D", color="tab:orange", ms=3); ax.text(x - 1, y - 3.5, f"{r} ({x:.1f}, {y:.1f})\n{hgt}", fontsize=5.5, color="tab:orange", ha="right", va="top")
    elif r == "J601":
        ax.plot([x], [y], "s", color="k", ms=5); ax.text(x + 2, y, f"J601 DC / AC input ({x:.1f}, {y:.1f})", fontsize=7, va="center")
ax.plot([0, W], [H - 178.0 - 6, H - 178.0 - 6], color="0.5", lw=0.5, ls="--"); ax.plot([0, W], [H - 178.0 + 6, H - 178.0 + 6], color="0.5", lw=0.5, ls="--")
ax.text(W + 2, H - 178.0, "clamp bar\nkeep-out\n(12 mm)", fontsize=7, va="center", color="0.4")
ax.text(0, -40, "Origin: lower-left corner of the board outline. All coordinates in mm (X right, Y up). Board 1.6 mm, 4 layers. BNC jacks (dashed) overhang the BNC edge of the board by 25.4 mm.\n"
        "Mounting holes: 3.2 mm plated pads with stitching, all GND; M3 standoffs 10 mm under MH1–MH6; clamp bar to HB1 / HB2. Heat-sunk TO-39s: Boyd 311505B sleeves (Ø9.52, 10.16 tall).\n"
        "Drafting aid. The Gerber, Excellon and IPC-D-356 files are authoritative. REVIEW ONLY — NOT RELEASED FOR FABRICATION.", fontsize=8, va="top")
ax.set_xlim(-25, W + 25); ax.set_ylim(-50, H + 12); ax.axis("off")
ax.set_title("AMC-21 rev E.4 rc2c — dimensioned board drawing (outline, holes, connectors, heat-sunk parts)", fontsize=11)
fig.savefig("amc21_e4_dimensioned.pdf"); print("wrote amc21_e4_dimensioned.pdf", W, H)
