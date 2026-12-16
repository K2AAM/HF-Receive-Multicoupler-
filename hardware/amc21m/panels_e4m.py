#!/usr/bin/env python3
"""AMC-21M (E.4-M) dimensioned front- and rear-panel CONCEPT drawings for the 2U and 3U variants (not manufacturing drawings).

Revision 2 (2026-12-16, owner's brief of 09:29):
  * ID plate text exactly "ANTENNA MULTICOUPLER / MODEL AMC-21M / K2AAM / SERIAL NO. ______", black-and-silver engraved plate;
    the TMC acknowledgement moves to the REAR panel (and the documentation);
  * separate 8 OUTPUTS plate; optional "10 kHz - 50 MHz" legend shown dashed, to be engraved only after the range is verified;
  * traditional black pointer knob with an index line on the 4-position FILTER selector (OUT / AM / HP / AM+HP, FM reject always in);
  * PA-01 is no longer a rear-loading card (it moves onto BP-01, interface specification section 3.4): TEST IN becomes a fixed rear
    BNC with an internal coax pigtail; Q601 (TIP127) gets its own external finned heatsink on the rear panel in the PSU zone;
  * 3U variant with standard 100 x 160 mm Eurocards.
Panel: 3.0 mm aluminium, black (satin anodised or textured powder coat), white engraved legends, silver (chrome / satin) handles.
Hole positions are centres from the left panel edge and from the panel bottom (mm). Run: python3 panels_e4m.py
Outputs: amc21m_panels_concept.pdf (2U front, 2U rear, 3U front, 3U rear) and PNG previews."""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
W = 482.6
VARIANTS = {"2U": dict(H=88.1, body_h=88.9, enclosure="Hammond RM2U1913VBK (2U, 421.6 mm body) - candidate", card_h=70.0, handle=76.2),
            "3U": dict(H=132.5, body_h=133.4, enclosure="Hammond RM3U1913VBK (3U, 421.6 mm body) - candidate; confirm the drawing", card_h=100.0, handle=101.6)}
INK = "white"; PANEL = "#1f2022"; DIM = "#c0392b"; SILVER = "#c9cdd1"
def base(ax, w, h, title):
    ax.add_patch(Rectangle((0, 0), w, h, fc=PANEL, ec="black", lw=1.2)); ax.set_xlim(-25, w + 25); ax.set_ylim(-58, h + 28); ax.set_aspect("equal"); ax.axis("off")
    ax.text(w / 2, h + 20, title, ha="center", va="center", fontsize=9, weight="bold")
def dim_h(ax, x0, x1, y, txt):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6)); ax.text((x0 + x1) / 2, y - 3.0, txt, ha="center", va="top", fontsize=4.8, color=DIM)
def dim_v(ax, x, y0, y1, txt):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6)); ax.text(x - 2, (y0 + y1) / 2, txt, ha="right", va="center", fontsize=4.8, color=DIM, rotation=90)
def hole(ax, x, y, d, label=None, dy=-8, fs=4.4, fc="#555"):
    ax.add_patch(Circle((x, y), d / 2, fc=fc, ec="#aaa", lw=0.5))
    if label: ax.text(x, y + dy, label, ha="center", va="center", fontsize=fs, color=INK)
def leg(ax, x, y, t, fs=5.0, **k): ax.text(x, y, t, ha="center", va="center", fontsize=fs, color=INK, **k)
def front(ax, v):
    p = VARIANTS[v]; H = p["H"]; s = H / 88.1; ym = H / 2
    base(ax, W, H, f"AMC-21M front panel - {v} concept, 482.6 x {H} mm, 3 mm Al, black satin / textured, white engraving, silver handles")
    for x in (7.9, W - 7.9):          # EIA-310 slots; 2U: 2 per ear, 3U: 2 per ear at the outer positions (confirm against the rack)
        for y in (6.35, H - 6.35): ax.add_patch(FancyBboxPatch((x - 4.0, y - 3.2), 8.0, 6.4, boxstyle="round,pad=0,rounding_size=3.2", fc="white", ec="#888", lw=0.4))
    hl = p["handle"]
    for x in (22.0, W - 22.0):
        ax.add_patch(FancyBboxPatch((x - 5, ym - hl / 2 - 3), 10, hl + 6, boxstyle="round,pad=0,rounding_size=5", fc=SILVER, ec="#777", lw=0.6))
        hole(ax, x, ym - hl / 2, 4.0); hole(ax, x, ym + hl / 2, 4.0)
    yl = H - 22 * s ** 0.5; yt = ym - 6 * s; ylab = yt - 20 * min(s, 1.2)
    # left group: FUSE / SPARE (F602 secondary DC fuse; mains fuse stays in the rear inlet), POWER toggle, PWR LED
    hole(ax, 52, yl, 13.0, "FUSE  T 1 A", dy=-11); hole(ax, 74, yl, 13.0, "SPARE", dy=-11)
    hole(ax, 52, yt - 6, 12.0, "POWER", dy=-12, fc="#888"); leg(ax, 52, yt + 7, "ON", fs=4.4); hole(ax, 74, yt - 6, 3.2, "PWR", dy=-6, fc="#3a3")
    # ANTENNA and ATTEN toggles with LEDs
    for x, t1, t2, lab in ((108, "A", "B", "ANTENNA"), (130, "0", "10 dB", "ATTEN")):
        hole(ax, x, yt, 6.4, None, fc="#999"); leg(ax, x, yt + 11, t1, fs=4.2); leg(ax, x, yt - 11, t2, fs=4.2); leg(ax, x, ylab, lab, fs=4.4)
        hole(ax, x, yl, 3.2, None, fc="#da3"); leg(ax, x, yl + 7, "ANT B" if x == 108 else "ATTEN", fs=3.8)
    # ID plate: black field, silver border and silver engraved letters (black-and-silver), 4 screws
    pw, ph = 84, 44 * min(s, 1.25); px, py = 214 - pw / 2, ym - ph / 2 + 2 * s
    ax.add_patch(Rectangle((px, py), pw, ph, fc="#0c0c0d", ec=SILVER, lw=1.6))
    for i, (t, fs) in enumerate((("ANTENNA MULTICOUPLER", 5.4), ("MODEL AMC-21M", 6.4), ("K2AAM", 6.8), ("SERIAL NO. ______", 4.8))):
        ax.text(214, py + ph * (0.82 - 0.205 * i), t, ha="center", va="center", fontsize=fs, color=SILVER, weight="bold" if i in (1, 2) else None)
    for xx in (px + 3.5, px + pw - 3.5):
        for yy in (py + 3.5, py + ph - 3.5): ax.add_patch(Circle((xx, yy), 1.2, fc="#888"))
    # 8 OUTPUTS plate (same style) and the optional frequency legend (dashed = not engraved until verified)
    ax.add_patch(Rectangle((262, ym - 12 * s), 32, 28 * s, fc="#0c0c0d", ec=SILVER, lw=1.2)); ax.text(278, ym + 5 * s, "8", ha="center", va="center", fontsize=9, color=SILVER, weight="bold")
    ax.text(278, ym - 5 * s, "OUTPUTS", ha="center", va="center", fontsize=4.6, color=SILVER)
    ax.add_patch(Rectangle((176, py - 11), 76, 7, fc="none", ec="#888", lw=0.5, ls="--")); ax.text(214, py - 7.5, "10 kHz - 50 MHz  (engrave only after verification)", ha="center", va="center", fontsize=3.3, color="#9a9a9a")
    # OVERLOAD AUTO/LATCH toggle, RESET push-button, PROTECT / MUTE LEDs
    hole(ax, 330, yt, 6.4, None, fc="#999"); leg(ax, 330, yt + 11, "AUTO", fs=4.2); leg(ax, 330, yt - 11, "LATCH", fs=4.2); leg(ax, 330, ylab, "OVERLOAD", fs=4.4)
    hole(ax, 352, yt, 9.0, None, fc="#999"); leg(ax, 352, ylab, "RESET", fs=4.4)
    hole(ax, 330, yl, 3.2, None, fc="#d33"); leg(ax, 330, yl + 7, "PROTECT", fs=3.8); hole(ax, 352, yl, 3.2, None, fc="#d33"); leg(ax, 352, yl + 7, "MUTE", fs=3.8)
    # FILTER selector: large black pointer knob with a white index line, legends at 30 degree detents
    kx, ky = 420, ym - 2 * s; R = 14 * min(s, 1.3)
    ax.add_patch(Circle((kx, ky), R, fc="#111", ec="#888", lw=0.8)); ax.add_patch(Circle((kx, ky), R * 0.45, fc="#1b1b1b", ec="#444", lw=0.4))
    a0 = math.radians(150); ax.plot([kx, kx + R * 0.95 * math.cos(a0)], [ky, ky + R * 0.95 * math.sin(a0)], color="white", lw=1.4)
    for k, t in enumerate(("OUT", "AM", "HP", "AM+HP")):
        a = math.radians(150 - 30 * k); leg(ax, kx + (R + 9) * math.cos(a), ky + (R + 9) * math.sin(a), t, fs=4.4)
        ax.plot([kx + (R + 1.5) * math.cos(a), kx + (R + 4) * math.cos(a)], [ky + (R + 1.5) * math.sin(a), ky + (R + 4) * math.sin(a)], color="white", lw=0.6)
    leg(ax, kx, ky - R - 7, "FILTER", fs=5.0); leg(ax, kx, ky - R - 13, "FM REJECT ALWAYS IN", fs=3.3)
    hole(ax, 392, yl + 4, 3.2, None, fc="#da3"); leg(ax, 392, yl + 11, "AM REJ", fs=3.8); hole(ax, 448, yl + 4, 3.2, None, fc="#da3"); leg(ax, 448, yl + 11, "HIGH PASS", fs=3.8)
    # dimensions
    dim_h(ax, 0, W, -46, "482.6 (19 in)"); dim_v(ax, -10, 0, H, f"{H} ({v})")
    for k, (x, t) in enumerate(((52, "52 fuse/power"), (74, "74 spare/PWR"), (108, "108 antenna"), (130, "130 atten"), (214, "214 ID plate CL"), (278, "278 outputs plate"),
                                (330, "330 overload"), (352, "352 reset"), (420, "420 filter"))):
        ax.plot([x, x], [0, -16], color=DIM, lw=0.4, ls=":"); ax.text(x, -18 - 3.0 * (k % 3), t, ha="center", va="top", fontsize=3.8, color=DIM)
    ax.text(0, -34, f"Vertical centres (from the panel bottom): LED row {yl:.1f}, toggles {yt:.1f}, power toggle {yt-6:.1f}, filter knob {ky:.1f}, ID plate {py:.1f}-{py+ph:.1f}. "
                    f"Handle centres {hl} mm.", fontsize=3.9, color=DIM)
    ax.text(0, -40, "Cut-outs: toggles 6.4 mm (1/4-40 bushing), FILTER switch 9.5 mm (3/8-32 bushing) + anti-rotation hole per Grayhill drawing, LEDs 3.2 mm in bezels, "
                    "fuse holders 13 mm D-flat, RESET 9.0 mm.", fontsize=3.9)
    ax.text(0, -55, "Wiring behind this panel carries only DC control and LED lines (URLY -12 V, coil returns, LED feeds) and the POWER toggle's mains leads in their own "
                    "sleeved, segregated run to PSU-01. No RF on the front panel.", fontsize=3.9)
def rear(ax, v):
    p = VARIANTS[v]; H = p["body_h"]; w = 421.6; s = H / 88.9
    base(ax, w, H, f"AMC-21M rear panel - {v} concept, {p['enclosure']}, cut as a card frame")
    # PSU zone: IEC inlet with fuse drawer, PE stud, external Q601 heatsink
    ax.add_patch(Rectangle((4, 4), 120, H - 8, fc="#2c2d30", ec="#777", lw=0.6, ls="--")); leg(ax, 64, H - 8, "PSU-01 zone (mains side, segregated)", fs=4.0)
    ax.add_patch(FancyBboxPatch((10, H * 0.55), 48, 27, boxstyle="round,pad=0,rounding_size=2", fc="#444", ec="#bbb")); leg(ax, 34, H * 0.55 + 13.5, "IEC C14 inlet\nfuse drawer\n120 VAC 60 Hz", fs=3.5)
    hole(ax, 34, H * 0.55 - 9, 6.0, "PE  M5 stud", dy=-7, fc="#bb8", fs=3.6)
    hs_h = min(H - 26, 75); ax.add_patch(Rectangle((68, 10), 50, hs_h, fc="#5c5f63", ec="#ccc", lw=0.6))
    for k in range(9): ax.plot([70 + 5.5 * k, 70 + 5.5 * k], [12, 8 + hs_h], color="#9aa", lw=0.5)
    leg(ax, 93, 10 + hs_h / 2, "Q601 TIP127\nexternal finned sink\n(<= 1.5 K/W, class)\nHOT SURFACE", fs=3.3)
    x0 = 128; pitch = 30.48
    slots = [("FE-01", ["ANT A", "ANT B"]), ("DA-02 #1", ["OUT 1", "OUT 2"]), ("DA-02 #2", ["OUT 3", "OUT 4"]), ("DA-02 #3", ["OUT 5", "OUT 6"]), ("DA-02 #4", ["OUT 7", "OUT 8"]),
             ("CTRL-01", ["MUTE"]), ("spare", []), ("spare", []), ("fixed", ["TEST IN"])]
    for k, (name, bncs) in enumerate(slots):
        x = x0 + k * pitch; c = {"FE": "#456", "DA": "#555", "CT": "#654", "sp": "#333", "fi": "#3a3a2a"}[name[:2]]
        ax.add_patch(Rectangle((x + 0.6, 4), pitch - 1.2, H - 8, fc=c, ec="#bbb", lw=0.6)); leg(ax, x + pitch / 2, H - 9, name, fs=3.6)
        for j, b in enumerate(bncs): hole(ax, x + pitch / 2, H * 0.68 - 26 * j * min(s, 1.15), 9.6, b, dy=-8.5, fs=3.4, fc="#ccc")
        if name.startswith("DA"):
            leg(ax, x + pitch / 2, 17.5, "BIAS EO K | EO K", fs=2.7)
            for j, xx in enumerate((4.5, 10.5, 19.5, 25.5)): hole(ax, x + xx, 10, 2.4, None, fc="#d33" if j % 2 == 0 else "#222")
        if name not in ("fixed",):
            ax.add_patch(Circle((x + pitch / 2, 3), 1.3, fc="#bbb")); ax.add_patch(Circle((x + pitch / 2, H - 3), 1.3, fc="#bbb"))      # captive M2.5 screws
            if v == "3U" and name != "spare": ax.add_patch(Rectangle((x + 3, H * 0.28), pitch - 6, 6, fc="#9aa0a6", ec="#555", lw=0.4))         # extractor handle
    if v == "3U": leg(ax, x0 + 3 * pitch, H * 0.28 - 5, "pull handles / extractors on each card plate", fs=3.2)
    ax.text(x0 + 4.5 * pitch, H * 0.12 if v == "3U" else H * 0.36, "", fontsize=1)
    dim_h(ax, 0, w, -12, "421.6 (enclosure body)"); dim_h(ax, x0, x0 + pitch, -22, "30.48 (6 HP) card pitch"); dim_h(ax, 0, x0, -32, "128 (PSU zone)")
    dim_v(ax, -10, 0, H, f"{H} ({v} body)")
    ax.text(0, -42, f"Cards: {p['card_h']:.0f} x 160 mm, each with a 3 mm rear plate held by 2 captive M2.5 screws; DIN 41612 type 2C (48-way a-b-c) on the mid-chassis BP-01. "
                    "PA-01 is part of the BP-01 assembly (not a rear card).", fontsize=3.9)
    ax.text(0, -48, "Engraved: SWITCH OFF BEFORE REMOVING OR INSERTING CARDS - NO HOT SWAPPING.   RECEIVE ONLY - DO NOT CONNECT TO A TRANSMITTER OUTPUT.", fontsize=4.0, weight="bold")
    ax.text(0, -54, "Engraved, small: Circuit architecture after the Technical Materiel Corp. AMC-21 antenna multicoupler. Independent design by K2AAM - not a TMC product.", fontsize=3.8)
if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    with PdfPages(os.path.join(out, "amc21m_panels_concept.pdf")) as pdf:
        for v in ("2U", "3U"):
            for fn, nm in ((front, "front"), (rear, "rear")):
                h = VARIANTS[v]["H"]
                fig, ax = plt.subplots(figsize=(11.69, 2.6 + h / 30)); fn(ax, v); fig.tight_layout(); pdf.savefig(fig)
                fig.savefig(os.path.join(out, f"amc21m_{nm}_panel_{v}_concept.png"), dpi=160); plt.close(fig)
    print("wrote", os.path.join(out, "amc21m_panels_concept.pdf"))
