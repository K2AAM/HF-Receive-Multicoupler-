"""Front-panel drawing, chassis drilling drawing and panel wiring diagram for revision C.
Positions of everything that touches the board are computed from place_single.py, so the drawings follow the layout.
Enclosure: Hammond 1444-12825 chassis (305 x 203 x 64 mm outside, 1.3 mm wall) used open side up, 1434-22 plate as the lid.
Orientation: the board is drawn in KiCad with the outputs along the bottom edge and the antenna jacks on the left. In the chassis, seen from the
front panel, the outputs are at the rear and the antenna jacks and DC jack are therefore on the RIGHT-hand side wall; output 1 is at the rear right.
Chassis dimensions other than the catalogue outside size (lip width, corner tabs, bend radii) are NOT verified: measure the part before drilling."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import place_single as PS, os
os.makedirs("panel", exist_ok=True)
W, DEPTH, H, T = 304.8, 203.2, 63.5, 1.3           # chassis outside width, depth, height; wall
STAND, PCB = 6.0, 1.6                               # standoff height, board thickness
BNC_CL, JACK_CL = 8.6, 6.5                          # connector axis above the board top (Amphenol and Same Sky drawings)
FACE = 2.37                                         # BNC mounting face beyond the board edge (7.37 from the fork row, edge 5.0 from it)
PLATE = 1.5                                         # inside connector plate on the left wall
XL = T + PLATE + FACE                               # board x = 0, measured from the outside face of the connector side wall (right side seen from the front)
YR = T + FACE                                       # board rear edge, measured from the chassis rear outside face
ZB = T + STAND + PCB                                # board top above the chassis outside bottom
Z_BNC, Z_JACK = ZB + BNC_CL, ZB + JACK_CL
OUT_X = [XL + PS.X(k, 12.5) for k in range(8)]      # output BNC axes from the connector side wall's outside face
def from_rear(y): return YR + (PS.BOARD_H - y)      # board y -> distance from the rear outside face
ANT_A, ANT_B, DCJ = from_rear(PS.PL["J1"][1]), from_rear(PS.PL["J8"][1]), from_rear(PS.PL["J6"][1])
MH = [(XL + PS.PL[f"MH{i}"][0], from_rear(PS.PL[f"MH{i}"][1])) for i in range(1, 7)]
SLIDE = 20.0                                        # rearward travel needed to enter the rear holes
SW_X = [85.0, 120.0, 155.0, 190.0]; SW_Z = 28.0; LED_Z = 46.0; PWR_X = 45.0
SW_NAMES = [("ANT", "B", "A"), ("ATT 10 dB", "IN", "BYPASS"), ("AM REJECT", "IN", "BYPASS"), ("HPF 2 MHz", "IN", "BYPASS")]
def dim(ax, x1, y1, x2, y2, txt, off=0, fs=7):
    ax.annotate("", (x1, y1), (x2, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, color="0.25"))
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + off, txt, ha="center", va="center", fontsize=fs, color="0.15", bbox=dict(fc="white", ec="none", pad=0.6))
def setup(ax, title, xl, yl):
    ax.set_aspect("equal"); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.axis("off"); ax.set_title(title, fontsize=10, loc="left")
# ------------------------------------------------------------------ front panel
fig, ax = plt.subplots(figsize=(15, 5.2)); setup(ax, "FRONT PANEL: front wall of Hammond 1444-12825, seen from outside. Dimensions in mm from the left and bottom outside edges.", (-12, W + 12), (-30, H + 22))
ax.add_patch(Rectangle((0, 0), W, H, fc="#f2f2ee", ec="k", lw=1.2))
for i, x in enumerate(SW_X):
    ax.add_patch(Circle((x, SW_Z), 6.35 / 2, fc="white", ec="k")); ax.add_patch(Circle((x, LED_Z), 4.4 / 2, fc="white", ec="k"))
    n, up, dn = SW_NAMES[i]
    ax.text(x, LED_Z + 6.5, n, ha="center", fontsize=8, weight="bold"); ax.text(x, SW_Z + 8.2, up, ha="center", fontsize=7); ax.text(x, SW_Z - 10.5, dn, ha="center", fontsize=7)
    ax.plot([x, x], [-4, 0], color="0.4", lw=0.5); ax.text(x, -7, f"{x:.0f}", ha="center", fontsize=7)
ax.add_patch(Circle((PWR_X, LED_Z), 4.4 / 2, fc="white", ec="k")); ax.text(PWR_X, LED_Z + 6.5, "POWER", ha="center", fontsize=8, weight="bold")
ax.plot([PWR_X, PWR_X], [-4, 0], color="0.4", lw=0.5); ax.text(PWR_X, -7, f"{PWR_X:.0f}", ha="center", fontsize=7)
dim(ax, 0, -14, W, -14, f"{W:.1f} (12 in)"); dim(ax, -6, 0, -6, H, f"{H:.1f}", fs=7)
for z, lab in ((SW_Z, f"{SW_Z:.0f}  toggle row, 4 holes dia 6.35 (1/4 in)"), (LED_Z, f"{LED_Z:.0f}  LED row, 5 holes dia 4.4")):
    ax.plot([W, W + 4], [z, z], color="0.4", lw=0.5); ax.text(SW_X[-1] + 14, z, lab, va="center", fontsize=7)
dim(ax, SW_X[0], H + 6, SW_X[1], H + 6, "35 pitch"); dim(ax, PWR_X, H + 6, SW_X[0], H + 6, f"{SW_X[0]-PWR_X:.0f}")
ax.text(0, -22, "Lever up = relay energized = LED lit (ANT B, pad in, filter in). All levers down: antenna A, pad and both switched filters bypassed, no relay current.\n"
               "Toggle: C&K 7101SYZQE, 6.35 mm hole, optional 2 mm keyway-washer hole 4.9 mm above each toggle centre if the anti-rotation washer is used (check the washer supplied).\n"
               f"LEDs: 3 mm in Kingbright RTC-31 clips (4.4 mm hole, panel up to 3 mm). The board sits at the right-hand end, {DEPTH - T - (YR + PS.BOARD_H):.0f} mm behind this panel, so nothing on it is behind the holes.", fontsize=7, va="top")
fig.savefig("panel/front_panel.png", dpi=170, bbox_inches="tight"); fig.savefig("panel/front_panel.pdf", bbox_inches="tight"); plt.close(fig)
# ------------------------------------------------------------------ chassis drilling
fig, axs = plt.subplots(3, 1, figsize=(15, 17), gridspec_kw=dict(height_ratios=[1.0, 1.0, 3.1]))
ax = axs[0]; setup(ax, "REAR WALL, seen from outside (from behind the unit). Eight holes dia 12.9 for the 1/2-28 BNC bushings. The antenna-jack side wall is at the left of this view.", (-12, W + 12), (-22, H + 16))
ax.add_patch(Rectangle((0, 0), W, H, fc="#f2f2ee", ec="k", lw=1.2))
for k, x in enumerate(OUT_X):
    xo = x; ax.add_patch(Circle((xo, Z_BNC), 12.9 / 2, fc="white", ec="k")); ax.text(xo, Z_BNC + 10, f"OUT {k+1}", ha="center", fontsize=8, weight="bold")
    ax.text(xo, -6, f"{xo:.1f}", ha="center", fontsize=7); ax.plot([xo, xo], [-3, 0], color="0.4", lw=0.5)
dim(ax, -6, 0, -6, Z_BNC, f"{Z_BNC:.1f}"); dim(ax, OUT_X[0], H + 6, OUT_X[1], H + 6, "25.0 pitch")
ax.text(0, -12, f"Hole positions are from the left edge of this view, which is the outside face of the antenna-jack side wall. Height {Z_BNC:.1f} = wall {T} + standoff {STAND} + board {PCB} + connector axis {BNC_CL}.", fontsize=7, va="top")
ax = axs[1]; setup(ax, "ANTENNA-JACK SIDE WALL (the right-hand wall seen from the front panel), seen from outside: front panel to the left, rear to the right. Beside it, the inside connector plate (1.5 mm aluminium).", (-12, W + 12), (-26, H + 16))
ax.add_patch(Rectangle((0, 0), DEPTH, H, fc="#f2f2ee", ec="k", lw=1.2))
w0, w1 = DCJ - 9, ANT_A + 9 + SLIDE; z0, z1 = Z_JACK - 8, Z_BNC + 11
V = lambda d: DEPTH - d      # distance from the rear outside face -> position in this view
ax.add_patch(Rectangle((V(w1), z0), w1 - w0, z1 - z0, fc="white", ec="k")); ax.text(V((w0 + w1) / 2), z1 + 3, "window", ha="center", fontsize=7)
for x, z, n, dia in ((ANT_A, Z_BNC, "ANT A", 12.9), (ANT_B, Z_BNC, "ANT B", 12.9), (DCJ, Z_JACK, "13.8 V", 10.0)):
    ax.add_patch(Circle((V(x), z), dia / 2, fc="none", ec="0.5", ls="--")); ax.text(V(x), -6, f"{x:.1f}", ha="center", fontsize=7); ax.plot([V(x), V(x)], [-3, 0], color="0.4", lw=0.5); ax.text(V(x), z, n, ha="center", va="center", fontsize=6)
dim(ax, V(w1), -14, V(w0), -14, f"window {w0:.1f} to {w1:.1f} from the REAR outside face (figures under the holes are also from the rear)"); dim(ax, DEPTH + 5, z0, DEPTH + 5, z1, f"{z0:.1f} to {z1:.1f}")
px0, pz0, pw, ph = 222, 8, 70 + SLIDE * 0 + 12, 44
ax.add_patch(Rectangle((px0, pz0), pw, ph, fc="#e6e6e0", ec="k", lw=1.0)); ax.text(px0 + pw / 2, pz0 + ph + 3, f"connector plate {pw:.0f} x {ph:.0f} x 1.5", ha="center", fontsize=7)
pc = px0 + pw / 2 + (ANT_B - (ANT_A + DCJ) / 2)   # keep the three holes centred as a group
for x, z, dia in ((ANT_A, Z_BNC, 12.9), (ANT_B, Z_BNC, 12.9), (DCJ, Z_JACK, 10.0)):
    ax.add_patch(Circle((px0 + pw / 2 - (x - (ANT_A + DCJ) / 2), pz0 + ph / 2 + (z - (Z_BNC + Z_JACK) / 2), ), dia / 2, fc="white", ec="k"))
for cx, cz in ((px0 + 5, pz0 + 5), (px0 + pw - 5, pz0 + 5), (px0 + 5, pz0 + ph - 5), (px0 + pw - 5, pz0 + ph - 5)): ax.add_patch(Circle((cx, cz), 1.6, fc="white", ec="k"))
ax.text(0, -20, f"Plate holes: two dia 12.9 at {ANT_A-ANT_B:.1f} centres (BNC), one dia 10 for the DC plug {ANT_B-DCJ:.1f} from ANT B and {Z_BNC-Z_JACK:.1f} lower; four dia 3.2 for M3 screws through the wall.\n"
               "The plate is drawn as seen from outside, like the wall. It goes on the two antenna BNCs before the board goes in, slides along the inside of the wall while the board is pushed back into the rear holes, and is then screwed to the wall. Mark the four wall holes through the plate.", fontsize=7, va="top")
ax = axs[2]; setup(ax, "CHASSIS FLOOR, seen from above (open side up, front panel at the bottom of this view, antenna-jack wall on the right). Six dia 3.2 holes for M3 x 6 standoffs.", (-14, W + 14), (-16, DEPTH + 14))
ax.add_patch(Rectangle((0, 0), W, DEPTH, fc="#f7f7f3", ec="k", lw=1.2))
M = lambda x: W - x           # distance from the connector wall -> position in this view
bx, by = M(XL + PS.BOARD_W), DEPTH - YR - PS.BOARD_H
ax.add_patch(Rectangle((bx, by), PS.BOARD_W, PS.BOARD_H, fc="#dfeadf", ec="g", lw=0.8)); ax.text(bx + PS.BOARD_W / 2, by + PS.BOARD_H / 2, f"board {PS.BOARD_W:.0f} x {PS.BOARD_H:.1f}\n(final position)", ha="center", va="center", fontsize=9, color="g")
for i, (x, yr) in enumerate(MH):
    y = DEPTH - yr; ax.add_patch(Circle((M(x), y), 1.6, fc="white", ec="k")); ax.text(M(x) - 3, y + 3, f"MH{i+1}\n{x:.1f} from right\n{yr:.1f} from rear", fontsize=6.5, ha="right")
for k, x in enumerate(OUT_X): ax.add_patch(Rectangle((M(x) - 7, DEPTH - 2), 14, 14, fc="0.8", ec="0.4")); ax.text(M(x), DEPTH + 6, f"{k+1}", ha="center", fontsize=7)
for yr, n in ((ANT_A, "ANT A"), (ANT_B, "ANT B"), (DCJ, "DC")): ax.add_patch(Rectangle((W - 2, DEPTH - yr - 6), 14, 12, fc="0.8", ec="0.4")); ax.text(W + 13, DEPTH - yr, n, ha="left", va="center", fontsize=7)
for x in SW_X: ax.add_patch(Rectangle((x - 3.5, T), 7, 20, fc="0.85", ec="0.4"))
ax.text(SW_X[0] - 8, 26, "toggle bodies and lugs: about 20 mm behind the panel", fontsize=7)
dim(ax, 0, -8, W, -8, f"{W:.1f}"); dim(ax, -8, 0, -8, DEPTH, f"{DEPTH:.1f}")
dim(ax, T, by + 20, bx, by + 20, f"{bx - T:.0f} spare"); dim(ax, bx + 60, T, bx + 60, by, f"{by - T:.0f}")
ax.text(6, by + 60, "Insertion: lower the board about 25 mm\nforward and 25 mm left of its final\nposition, slide it right until the plate\nmeets the side wall, then back into\nthe rear holes.", fontsize=8)
fig.savefig("panel/chassis_drilling.png", dpi=140, bbox_inches="tight"); fig.savefig("panel/chassis_drilling.pdf", bbox_inches="tight"); plt.close(fig)
# ------------------------------------------------------------------ wiring
fig, ax = plt.subplots(figsize=(15, 8.6)); setup(ax, "FRONT-PANEL WIRING, revision C. J7 = 2x5 shrouded header on the board; 10-way ribbon, wire n = pin n. Everything right of the dashed line is on the panel.", (0, 150), (0, 86))
PIN = {1: ("GND", "0.2"), 2: ("POWER LED +  (R13 3.3k from the relay supply)", "g"), 3: ("KC1  K1 coil return", "b"), 4: ("LA1  (R19 3.3k from the relay supply)", "r"), 5: ("KC2  K2 coil return", "b"),
       6: ("LA2  (R20 3.3k)", "#c9a000"), 7: ("KC3  K3 coil return", "b"), 8: ("LA3  (R21 3.3k)", "#c9a000"), 9: ("KC4  K4 coil return", "b"), 10: ("LA4  (R22 3.3k)", "#c9a000")}
yp = {n: 80 - 7.2 * (n - 1) for n in PIN}
ax.add_patch(Rectangle((2, 10), 9, 75, fc="#eee", ec="k")); ax.text(6.5, 6, "J7", ha="center", weight="bold")
ax.plot([62, 62], [4, 86], ls="--", color="0.5", lw=0.8)
for n, (lab, c) in PIN.items():
    ax.add_patch(Circle((9, yp[n]), 0.9, fc="k")); ax.text(6.5, yp[n], str(n), ha="center", va="center", fontsize=9, weight="bold"); ax.text(13, yp[n] + 1.1, lab, fontsize=7.5)
def led(x, y, col, name):
    ax.add_patch(Polygon([(x - 1.6, y + 1.8), (x - 1.6, y - 1.8), (x + 1.6, y)], fc=col, ec="k")); ax.plot([x + 1.6, x + 1.6], [y - 1.8, y + 1.8], "k", lw=1.5)
    ax.text(x - 2.2, y + 2.6, "A (long lead)", ha="right", fontsize=6.5); ax.text(x + 2.2, y + 2.6, "K (short lead, flat)", ha="left", fontsize=6.5); ax.text(x, y - 4.2, name, ha="center", fontsize=8, weight="bold")
def sw(x, y, name):
    ax.add_patch(Rectangle((x - 4, y - 5.5), 8, 11, fc="#f3f3f3", ec="k"))
    for dy, t in ((3.6, "end lug: closed to C with lever UP*"), (0, "C centre lug"), (-3.6, "other end lug: no connection")):
        ax.add_patch(Circle((x - 4, y + dy), 0.7, fc="k")); ax.text(x + 5, y + dy, t, va="center", fontsize=6.5)
    ax.text(x, y - 8, name, ha="center", fontsize=8, weight="bold")
GX = 138; ax.plot([GX, GX], [yp[1], 6], color="0.2", lw=1.6); ax.text(GX + 1, 30, "GND bus\n(one wire looped\nlug to lug)", fontsize=7)
ax.plot([9, GX], [yp[1], yp[1]], color="0.2", lw=1.6)
xl = 72; led(xl, yp[2], "#58c458", "POWER (green)"); ax.plot([9, xl - 1.6], [yp[2], yp[2]], "g", lw=1.2); ax.plot([xl + 1.6, 132, 132, GX], [yp[2], yp[2], yp[2] - 2.5, yp[2] - 2.5], color="0.2", lw=1.2)
names = [("ANT A / B", "ANT B (red)", "#e85a5a"), ("ATT 10 dB", "ATT (yellow)", "#f0d040"), ("AM REJECT", "AM REJECT (yellow)", "#f0d040"), ("HPF 2 MHz", "HPF (yellow)", "#f0d040")]
for k, (sn, ln, col) in enumerate(names):
    kc, la = 3 + 2 * k, 4 + 2 * k; sx = 100; sy = yp[kc] - 3.6
    sw(sx, sy, f"S{k+1}  {sn}")
    ax.plot([9, sx - 4], [yp[kc], yp[kc]], "b", lw=1.2)                                   # KC to the switch end lug
    ax.plot([sx - 4, sx - 7.5, sx - 7.5, 132, 132, GX], [sy, sy, sy - 6.6, sy - 6.6, sy - 6.6, sy - 6.6], color="0.2", lw=1.2)   # centre lug to the ground bus
    led(xl, yp[la], col, ln); ax.plot([9, xl - 1.6], [yp[la], yp[la]], color=PIN[la][1], lw=1.2)
    ax.plot([xl + 1.6, 84, 84], [yp[la], yp[la], yp[kc]], "b", lw=1.2); ax.add_patch(Circle((84, yp[kc]), 0.6, fc="b", ec="b"))   # LED cathode joins the KC wire
ax.text(64, 5.5, "* Find the right end lug with a meter: on most miniature toggles the lever-up position closes the centre lug to the LOWER lug.\n"
                 "Each status LED is across its relay coil (anode through its own 3.3k to the relay supply, cathode to the switched coil return): it shows the commanded state, not contact closure.\n"
                 "Shorting any ribbon wire to the chassis is harmless: it lights an LED or energizes a relay. Not compatible with the revision B six-pin harness.", fontsize=7, va="top")
fig.savefig("panel/panel_wiring.png", dpi=150, bbox_inches="tight"); fig.savefig("panel/panel_wiring.pdf", bbox_inches="tight"); plt.close(fig)
print(f"XL {XL:.2f} YR {YR:.2f} Z_BNC {Z_BNC:.1f} Z_JACK {Z_JACK:.1f} OUT_X {[round(x,1) for x in OUT_X]} ANT_A {ANT_A:.1f} ANT_B {ANT_B:.1f} DC {DCJ:.1f}")
print("window", round(w0, 1), round(w1, 1), round(z0, 1), round(z1, 1), "| MH", [(round(x, 1), round(y, 1)) for x, y in MH], "| front gap", round(DEPTH - T - (YR + PS.BOARD_H), 1))
