"""Front-panel drawing, chassis drilling drawing, connector-plate drawing, panel wiring diagram and the mechanical dimension list (revision C.1).
Every dimension comes from mech.py, which takes the connector and mounting-hole positions from place_single.py.
Orientation: the board is drawn in KiCad with the outputs along the bottom edge and the antenna jacks on the left. In the chassis, seen from the
front panel, the outputs are at the rear and the antenna jacks and DC jack are on the RIGHT-hand side wall; output 1 is at the rear right."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import place_single as PS, mech as M, os, sys
os.makedirs("panel", exist_ok=True)
bad = [c for c in M.checks() if not c[2]]
if bad: sys.exit("mechanical self-check failed: " + "; ".join(f"{d} = {v:.2f}" for d, v, _ in bad))
W, DEPTH, H, T = M.CH_W, M.CH_D, M.CH_H, M.CH_T
SW_X, SW_Z, LED_Z, PWR_X = M.SW_X, M.SW_Z, M.LED_Z, M.PWR_X
SW_NAMES = [("ANT", "B", "A"), ("ATT 10 dB", "IN", "BYPASS"), ("AM REJECT", "IN", "BYPASS"), ("HPF 2 MHz", "IN", "BYPASS")]
def dim(ax, x1, y1, x2, y2, txt, off=0, fs=7):
    ax.annotate("", (x1, y1), (x2, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, color="0.25"))
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + off, txt, ha="center", va="center", fontsize=fs, color="0.15", bbox=dict(fc="white", ec="none", pad=0.6))
def setup(ax, title, xl, yl):
    ax.set_aspect("equal"); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.axis("off"); ax.set_title(title, fontsize=10, loc="left")
# ------------------------------------------------------------------ front panel
fig, ax = plt.subplots(figsize=(15, 5.2)); setup(ax, "FRONT PANEL: front wall of Hammond 1444-12825, seen from outside. Dimensions in mm from the left and bottom outside edges.", (-12, W + 100), (-30, H + 22))
ax.add_patch(Rectangle((0, 0), W, H, fc="#f2f2ee", ec="k", lw=1.2))
for i, x in enumerate(SW_X):
    ax.add_patch(Circle((x, SW_Z), M.SW_HOLE / 2, fc="white", ec="k")); ax.add_patch(Circle((x, LED_Z), M.LED_HOLE / 2, fc="white", ec="k"))
    n, up, dn = SW_NAMES[i]
    ax.text(x, LED_Z + 6.5, n, ha="center", fontsize=8, weight="bold"); ax.text(x, SW_Z + 8.2, up, ha="center", fontsize=7); ax.text(x, SW_Z - 10.5, dn, ha="center", fontsize=7)
    ax.plot([x, x], [-4, 0], color="0.4", lw=0.5); ax.text(x, -7, f"{x:.0f}", ha="center", fontsize=7)
ax.add_patch(Circle((PWR_X, LED_Z), M.LED_HOLE / 2, fc="white", ec="k")); ax.text(PWR_X, LED_Z + 6.5, "POWER", ha="center", fontsize=8, weight="bold")
ax.add_patch(Circle((M.OVL_X, LED_Z), M.LED_HOLE / 2, fc="white", ec="k")); ax.text(M.OVL_X, LED_Z + 6.5, "OVERLOAD", ha="center", fontsize=8, weight="bold")
ax.plot([M.OVL_X, M.OVL_X], [-4, 0], color="0.4", lw=0.5); ax.text(M.OVL_X, -7, f"{M.OVL_X:.0f}", ha="center", fontsize=7)
ax.plot([PWR_X, PWR_X], [-4, 0], color="0.4", lw=0.5); ax.text(PWR_X, -7, f"{PWR_X:.0f}", ha="center", fontsize=7)
ax.add_patch(Circle((M.RESET_X, SW_Z), M.SW_HOLE / 2, fc="white", ec="k")); ax.text(M.RESET_X, SW_Z + 8.2, "RESET", ha="center", fontsize=8, weight="bold"); ax.text(M.RESET_X, SW_Z - 10.5, "push-button\n(clears a trip)", ha="center", va="top", fontsize=6.5)
ax.plot([M.RESET_X, M.RESET_X], [-4, 0], color="0.4", lw=0.5); ax.text(M.RESET_X, -7, f"{M.RESET_X:.0f}", ha="center", fontsize=7)
dim(ax, 0, -14, W, -14, f"{W:.1f} (12 in)"); dim(ax, -6, 0, -6, H, f"{H:.1f}", fs=7)
for z, lab in ((SW_Z, f"{SW_Z:.0f}  toggle row: 5 holes dia 6.35 (1/4 in), four toggles and RESET"), (LED_Z, f"{LED_Z:.0f}  LED row: 6 holes dia 4.4")):
    ax.plot([W, W + 4], [z, z], color="0.4", lw=0.5); ax.text(W + 6, z, lab, va="center", fontsize=7)
dim(ax, SW_X[0], H + 6, SW_X[1], H + 6, "35 pitch"); dim(ax, PWR_X, H + 6, SW_X[0], H + 6, f"{SW_X[0]-PWR_X:.0f}")
ax.text(0, -22, "Lever up = relay energized = LED lit (ANT B, pad in, filter in). All levers down: antenna A, pad and both switched filters bypassed, no relay current.\n"
               "Toggle: any miniature SPDT on-on with a 1/4-40 bushing (E-Switch 100SP1T1B1M1QEH or C&K 7101SYZQE), 6.35 mm hole, optional 2 mm keyway-washer hole 4.9 mm above each toggle centre if the anti-rotation washer is used (check the washer supplied).\n"
               f"LEDs: 3 mm in Kingbright RTC-31 clips (4.4 mm hole, panel up to 3 mm). The board sits at the right-hand end, {M.FRONT_GAP:.0f} mm behind this panel, so nothing on it is behind the holes.", fontsize=7, va="top")
fig.savefig("panel/front_panel.png", dpi=170, bbox_inches="tight"); fig.savefig("panel/front_panel.pdf", bbox_inches="tight"); plt.close(fig)
# ------------------------------------------------------------------ chassis drilling
fig, axs = plt.subplots(3, 1, figsize=(15, 17.5), gridspec_kw=dict(height_ratios=[1.0, 1.15, 3.1]))
ax = axs[0]; setup(ax, f"REAR WALL, seen from behind the unit. Eight holes dia {M.BNC_HOLE} for the 1/2-28 BNC bushings. The antenna-jack side wall is at the left of this view.", (-12, W + 12), (-22, H + 16))
ax.add_patch(Rectangle((0, 0), W, H, fc="#f2f2ee", ec="k", lw=1.2))
for k, x in enumerate(M.OUT_R):
    ax.add_patch(Circle((x, M.Z_BNC), M.BNC_HOLE / 2, fc="white", ec="k")); ax.text(x, M.Z_BNC + 10, f"OUT {k+1}" + ("\n(antenna when off)" if k == 0 else ""), ha="center", fontsize=8, weight="bold")
    ax.text(x, -6, f"{x:.1f}", ha="center", fontsize=7); ax.plot([x, x], [-3, 0], color="0.4", lw=0.5)
dim(ax, -6, 0, -6, M.Z_BNC, f"{M.Z_BNC:.1f}"); dim(ax, M.OUT_R[0], H + 6, M.OUT_R[1], H + 6, f"{PS.PITCH:.1f} pitch")
ax.add_patch(Circle((M.MUTE_R, M.MUTE_Z), M.MUTE_HOLE / 2, fc="white", ec="k")); ax.text(M.MUTE_R, M.MUTE_Z + 9, "MUTE\n(phono jack)", ha="center", fontsize=8, weight="bold")
ax.text(M.MUTE_R, -6, f"{M.MUTE_R:.1f}", ha="center", fontsize=7); ax.plot([M.MUTE_R, M.MUTE_R], [-3, 0], color="0.4", lw=0.5); ax.text(M.MUTE_R + 6, M.MUTE_Z, f"dia {M.MUTE_HOLE}, z = {M.MUTE_Z:.1f}", fontsize=7, va="center")
ax.text(0, -12, f"Positions are from the left edge of this view (outside face of the antenna-jack side wall). Height {M.Z_BNC:.1f} = wall {T} + standoff {M.STANDOFF} + board {M.PCB_T} + connector axis {M.BNC_CL}.", fontsize=7, va="top")
ax = axs[1]; setup(ax, "ANTENNA-JACK SIDE WALL (right-hand wall seen from the front panel), from outside: front panel to the left, rear to the right. All d figures are from the REAR outside face, z from the outside bottom.", (-12, W + 30), (-48, H + 16))
V = lambda d: DEPTH - d
ax.add_patch(Rectangle((0, 0), DEPTH, H, fc="#f2f2ee", ec="k", lw=1.2))
p0, p1, pz0, pz1 = M.PLATE; w0, w1, z0, z1 = M.WIN
ax.add_patch(Rectangle((V(p1), pz0), M.PLATE_L, M.PLATE_H, fc="none", ec="0.35", ls="--", lw=0.9)); ax.text(V(p1) + 1, pz1 + 1.5, "plate, inside the wall (dashed)", fontsize=6.5, color="0.3")
ax.add_patch(Rectangle((V(w1), z0), w1 - w0, z1 - z0, fc="white", ec="k")); ax.text(V(w1) + 2, z1 - 4, "window", fontsize=7)
for n, d, z, dia in M.PLATE_HOLES:
    ax.add_patch(Circle((V(d), z), dia / 2, fc="none", ec="0.5", ls=":")); ax.text(V(d), z, n, ha="center", va="center", fontsize=5.5)
for d, z in M.PLATE_SCREWS: ax.add_patch(Circle((V(d), z), M.M3_HOLE / 2, fc="white", ec="k"))
dim(ax, V(w1), -7, V(w0), -7, f"window d {w0:.1f} to {w1:.1f}  ({w1-w0:.1f} long)"); dim(ax, -7, z0, -7, z1, f"z {z0:.1f}\nto {z1:.1f}", fs=6.5)
ax.text(0, -27, "Wall screw holes dia " + f"{M.M3_HOLE}" + " (d, z): " + ",  ".join(f"({d:.1f}, {z:.1f})" for d, z in M.PLATE_SCREWS) + ".  Best marked through the plate with the board in place.", fontsize=7, va="top")
# plate detail, own origin at its rear-bottom corner, drawn as seen from outside (rear to the right)
ox, oz = DEPTH + 12, 12
ax.add_patch(Rectangle((ox, oz), M.PLATE_L, M.PLATE_H, fc="#e6e6e0", ec="k", lw=1.0))
PX = lambda d: ox + (p1 - d)
for n, d, z, dia in M.PLATE_HOLES:
    ax.add_patch(Circle((PX(d), oz + z - pz0), dia / 2, fc="white", ec="k")); ax.text(PX(d), oz + z - pz0 - dia / 2 - 2.2, f"{n}\ndia {dia:g}\n({d-p0:.1f}, {z-pz0:.1f})", ha="center", va="top", fontsize=5.5)
for d, z in M.PLATE_SCREWS: ax.add_patch(Circle((PX(d), oz + z - pz0), M.M3_HOLE / 2, fc="white", ec="k"))
dim(ax, ox, oz + M.PLATE_H + 4, ox + M.PLATE_L, oz + M.PLATE_H + 4, f"{M.PLATE_L:.1f}"); dim(ax, ox + M.PLATE_L + 5, oz, ox + M.PLATE_L + 5, oz + M.PLATE_H, f"{M.PLATE_H:.1f}")
ax.text(ox, oz + M.PLATE_H + 9, f"CONNECTOR PLATE, {M.PLATE_T} mm aluminium, from outside", fontsize=8, weight="bold")
ax.text(ox, oz - 14, "Hole positions (a, b) are from the plate\'s REAR-BOTTOM corner\n(bottom right in this view). Six dia " + f"{M.M3_HOLE}" + " screw holes at\n" + ", ".join(f"({d-p0:.1f}, {z-pz0:.1f})" for d, z in M.PLATE_SCREWS[:3]) + ",\n" + ", ".join(f"({d-p0:.1f}, {z-pz0:.1f})" for d, z in M.PLATE_SCREWS[3:]) + ".", fontsize=6.5, va="top")
ax.text(0, -33, f"Plate d {p0:.1f} to {p1:.1f}, z {pz0:.1f} to {pz1:.1f}: bottom edge {pz0-T:.1f} above the inside floor; laps the window {M.END_LAP:.0f} at each end, {pz1-z1:.0f} above and {z0-pz0:.1f} below.\n"
               f"Window is sized for a {M.BNC_NUT_AC:.0f} mm circle round each BNC nut, the {M.DC_HOLE:.0f} mm plug hole, and {M.SLIDE:.0f} mm of forward travel of the ANT A nut during insertion.", fontsize=7, va="top")
ax = axs[2]; setup(ax, f"CHASSIS FLOOR, from above (open side up, front panel at the bottom of this view, antenna-jack wall on the right). Six dia {M.M3_HOLE} holes for M3 x {M.STANDOFF:.0f} standoffs.", (-14, W + 26), (-16, DEPTH + 14))
ax.add_patch(Rectangle((0, 0), W, DEPTH, fc="#f7f7f3", ec="k", lw=1.2))
Mx = lambda r: W - r
bx, by = Mx(M.R0 + PS.BOARD_W), DEPTH - M.D0 - PS.BOARD_H
ax.add_patch(Rectangle((bx, by), PS.BOARD_W, PS.BOARD_H, fc="#dfeadf", ec="g", lw=0.8)); ax.text(bx + PS.BOARD_W / 2, by + PS.BOARD_H / 2, f"board {PS.BOARD_W:.0f} x {PS.BOARD_H:.1f}\n(final position)", ha="center", va="center", fontsize=9, color="g")
ax.add_patch(Rectangle((W - T - M.PLATE_T, DEPTH - p1), M.PLATE_T, M.PLATE_L, fc="k", ec="k")); ax.text(W - T - 4, DEPTH - p1 - 3, "plate", ha="right", fontsize=7)
for i, (r, d) in enumerate(M.MH):
    ax.add_patch(Circle((Mx(r), DEPTH - d), M.M3_HOLE / 2, fc="white", ec="k")); ax.text(Mx(r) - 3, DEPTH - d + 3, f"MH{i+1}\n{r:.1f} from right\n{d:.1f} from rear", fontsize=6.5, ha="right")
for k, r in enumerate(M.OUT_R): ax.add_patch(Rectangle((Mx(r) - 7, DEPTH - 2), 14, 14, fc="0.8", ec="0.4")); ax.text(Mx(r), DEPTH + 6, f"{k+1}", ha="center", fontsize=7)
for n, d, z, dia in M.PLATE_HOLES: ax.add_patch(Rectangle((W - 2, DEPTH - d - 6), 14, 12, fc="0.8", ec="0.4")); ax.text(W + 13, DEPTH - d, n, ha="left", va="center", fontsize=7)
for x in SW_X: ax.add_patch(Rectangle((x - 3.5, T), 7, 20, fc="0.85", ec="0.4"))
ax.text(SW_X[0] - 8, 26, "toggle bodies and lugs: about 20 mm behind the panel (fit check)", fontsize=7)
dim(ax, 0, -8, W, -8, f"{W:.1f}"); dim(ax, -8, 0, -8, DEPTH, f"{DEPTH:.1f}")
dim(ax, T, by + 20, bx, by + 20, f"{M.SPARE_W:.0f} spare"); dim(ax, bx + 60, T, bx + 60, by, f"{M.FRONT_GAP:.0f}")
ax.text(6, by + 70, f"Insertion: fit the plate to the two antenna\nBNCs (nuts finger tight). Lower the board\nat least {M.SIDE_OFFSET:.0f} mm left and {M.SLIDE:.0f} mm forward of\nits final position. Slide it right until the plate\nmeets the side wall, then back {M.SLIDE:.0f} mm into the\nrear holes. Fit rear nuts, standoff screws,\nthen the six plate screws.", fontsize=8)
fig.savefig("panel/chassis_drilling.png", dpi=140, bbox_inches="tight"); fig.savefig("panel/chassis_drilling.pdf", bbox_inches="tight"); plt.close(fig)
# ------------------------------------------------------------------ wiring
fig, ax = plt.subplots(figsize=(15, 8.6)); setup(ax, "FRONT-PANEL WIRING, revision E.3. J7 = 2x5 shrouded header on the board; 10-way ribbon, wire n = pin n. Everything right of the dashed line is on the panel.", (0, 150), (-4, 86))
PIN = {1: ("GND", "0.2"), 2: ("POWER LED +  (R13 3.3k from the relay supply)", "g"), 3: ("KC1  K1 coil return", "b"), 4: ("LA1  (R19 3.3k from the relay supply)", "r"), 5: ("KC2  K2 coil return", "b"),
       6: ("LA2  (R20 3.3k)", "#c9a000"), 7: ("KC3  K3 coil return", "b"), 8: ("LA3  (R21 3.3k)", "#c9a000"), 9: ("KC4  K4 coil return", "b"), 10: ("LA4  (R22 3.3k)", "#c9a000")}
yp = {n: 80 - 7.2 * (n - 1) for n in PIN}
ax.add_patch(Rectangle((2, 10), 9, 75, fc="#eee", ec="k")); ax.text(-0.5, 47, "J7", ha="center", va="center", rotation=90, weight="bold")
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
ax.add_patch(Rectangle((2, 0.5), 9, 7.5, fc="#eee", ec="k")); ax.text(6.5, -1.6, "J9", ha="center", weight="bold")
for nn, yy, lab in ((1, 6, "LA7  (R37 3.3k)"), (2, 2.5, "G7  (U2 pin 14)")):
    ax.add_patch(Circle((9, yy), 0.9, fc="k")); ax.text(6.5, yy, str(nn), ha="center", va="center", fontsize=9, weight="bold"); ax.text(13, yy + 1.0, lab, fontsize=7.5)
led(44, 6, "#e85a5a", ""); ax.text(44, 1.2, "OVERLOAD (red)", ha="center", fontsize=8, weight="bold")
ax.plot([9, 42.4], [6, 6], "r", lw=1.2); ax.plot([45.6, 52, 52, 9], [6, 6, 2.5, 2.5], "b", lw=1.2)
ax.text(64, 5.5, "* Find the right end lug with a meter: on most miniature toggles the lever-up position closes the centre lug to the LOWER lug.\n"
                 "Each status LED is across its relay coil (anode through its own 3.3k to the relay supply, cathode to the switched coil return): it shows the commanded state, not contact closure.\n"
                 "Shorting any ribbon wire to the chassis is harmless: it lights an LED or energizes a relay. Not compatible with the revision B six-pin harness.\n"
                 "OVERLOAD lights whenever the antenna is disconnected: overload hold, mute, or low supply. J9, J10, J11 and jumper JP1 are in the top right corner of the board; JP2 is beside the DC jack.\n"
                 "J10 MUTE: pin 1 to the phono jack centre, pin 2 to its shell (twisted pair). Ground the centre to disconnect the antenna.   J11 RESET: a normally-open push-button across pins 1 and 2 (needed: the default trip mode is LATCH; RESET cannot reconnect while MUTE is held).\n"
                 "JP1 TRIP: shunt 2-3 = LATCH (DEFAULT: stays off until RESET or power is cycled), 1-2 = AUTO (reconnects after the hold time).   JP2 BYPASS: shunt 2-3 = OFF (DEFAULT), 1-2 = ON (unpowered: ANT A straight to OUT 1, with NO overload protection).", fontsize=7, va="top")
fig.savefig("panel/panel_wiring.png", dpi=150, bbox_inches="tight"); fig.savefig("panel/panel_wiring.pdf", bbox_inches="tight"); plt.close(fig)
# ------------------------------------------------------------------ dimension list
with open("panel/mechanical_dimensions.md", "w") as f:
    f.write("# Mechanical dimensions, revision E\n\nGenerated by `make_panel.py` from `mech.py`. Do not edit by hand. All in mm.\n"
            "z = above the chassis outside bottom; d = from the rear outside face; r = from the outside face of the antenna-jack side wall (right-hand wall seen from the front).\n\n")
    f.write("## Verified against manufacturer data\n\n| Item | Value | Source |\n| --- | --- | --- |\n" + "".join(f"| {a} | {b} | {c} |\n" for a, b, c in M.VERIFIED))
    f.write("\n## Not verified: check on the real parts before drilling\n\n| Item | What the design assumes |\n| --- | --- |\n" + "".join(f"| {a} | {b} |\n" for a, b in M.FIT_CHECKS))
    f.write("\n## Derived positions\n\n| Item | Value |\n| --- | --- |\n")
    f.write(f"| Board in the chassis | x = 0 edge at r = {M.R0:.2f}; rear edge at d = {M.D0:.2f}; top surface at z = {M.Z_BOARD:.1f} |\n| BNC axes | z = {M.Z_BNC:.1f} |\n| DC jack axis | z = {M.Z_JACK:.1f} |\n")
    f.write("| Output holes OUT 1 to OUT 8, dia %g | r = %s |\n" % (M.BNC_HOLE, ", ".join(f"{r:.1f}" for r in M.OUT_R)))
    f.write(f"| ANT A, ANT B, DC axes | d = {M.D_ANT_A:.2f}, {M.D_ANT_B:.2f}, {M.D_DC:.2f} |\n| Side-wall window | d {M.WIN[0]:.2f} to {M.WIN[1]:.2f}, z {M.WIN[2]:.1f} to {M.WIN[3]:.1f} |\n")
    f.write(f"| Connector plate | {M.PLATE_L:.1f} x {M.PLATE_H:.1f} x {M.PLATE_T}; d {M.PLATE[0]:.2f} to {M.PLATE[1]:.2f}, z {M.PLATE[2]:.1f} to {M.PLATE[3]:.1f} |\n")
    f.write("| Plate holes, from its rear-bottom corner | " + "; ".join(f"{n} dia {dia:g} at ({d-M.PLATE[0]:.1f}, {z-M.PLATE[2]:.1f})" for n, d, z, dia in M.PLATE_HOLES) + " |\n")
    f.write(f"| Plate screws, dia {M.M3_HOLE}, from its rear-bottom corner | " + ", ".join(f"({d-M.PLATE[0]:.1f}, {z-M.PLATE[2]:.1f})" for d, z in M.PLATE_SCREWS) + " |\n")
    f.write("| Standoff holes MH1 to MH6 (r, d) | " + ", ".join(f"({r:.1f}, {d:.1f})" for r, d in M.MH) + " |\n")
    f.write(f"| Front panel | toggles at x = {', '.join(f'{x:.0f}' for x in SW_X)}, z = {SW_Z:.0f}, dia {M.SW_HOLE}; LEDs above them, POWER at x = {PWR_X:.0f} and OVERLOAD at x = {M.OVL_X:.0f}, z = {LED_Z:.0f}, dia {M.LED_HOLE} |\n")
    f.write(f"| Clear space | {M.FRONT_GAP:.1f} between the board and the front panel; {M.SPARE_W:.1f} beside the board |\n")
    f.write("\n## Geometry self-checks\n\n| Check | Margin | Result |\n| --- | --- | --- |\n" + "".join(f"| {d} | {v:.1f} | {'ok' if ok else 'FAIL'} |\n" for d, v, ok in M.checks()))
print("plate", round(M.PLATE_L, 1), "x", round(M.PLATE_H, 1), "| window", [round(v, 2) for v in M.WIN], "| self-checks", len(M.checks()), "all ok")
