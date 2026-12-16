#!/usr/bin/env python3
"""AMC-21M (E.4-M) dimensioned front- and rear-panel CONCEPT drawings (not manufacturing drawings).
2U 19-inch overlay panel, 482.6 x 88.1 mm, 3.0 mm aluminium, black anodised or charcoal powder coat, white engraved legends.
Front: styled on the TMC AMC-21B (Figure 1-1 of its manual) - handles at both ends, FUSE / SPARE holders, metal POWER toggle, central
identification plate and a separate OUTPUTS plate, a large FILTER rotary selector near the right handle - but with AMC-21M / K2AAM
identification and no TMC markings. Rear: the Hammond RM2U1913VBK rear panel (421.6 mm) cut into a frame for rear-loading cards.
Outputs: amc21m_panels_concept.pdf (page 1 front, page 2 rear) and PNG previews. Run: python3 panels_e4m.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
W, H = 482.6, 88.1
INK = "white"; PANEL = "#1f2022"; DIM = "#c0392b"
def base(ax, w, h, title):
    ax.add_patch(Rectangle((0, 0), w, h, fc=PANEL, ec="black", lw=1.2)); ax.set_xlim(-25, w + 25); ax.set_ylim(-52, h + 30); ax.set_aspect("equal"); ax.axis("off")
    ax.text(w / 2, h + 22, title, ha="center", va="center", fontsize=10, weight="bold")
def dim_h(ax, x0, x1, y, txt):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6)); ax.text((x0 + x1) / 2, y - 3.2, txt, ha="center", va="top", fontsize=5, color=DIM)
def dim_v(ax, x, y0, y1, txt):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6)); ax.text(x - 2, (y0 + y1) / 2, txt, ha="right", va="center", fontsize=5, color=DIM, rotation=90)
def hole(ax, x, y, d, label=None, dy=-8, fs=4.6, fc="#555"):
    ax.add_patch(Circle((x, y), d / 2, fc=fc, ec="#aaa", lw=0.5))
    if label: ax.text(x, y + dy, label, ha="center", va="center", fontsize=fs, color=INK, family="DejaVu Sans")
def leg(ax, x, y, t, fs=5.2, **k): ax.text(x, y, t, ha="center", va="center", fontsize=fs, color=INK, **k)
def front(ax):
    base(ax, W, H, "AMC-21M front panel - concept (2U, 482.6 x 88.1 mm, 3 mm Al, black, white engraving)")
    for x in (7.9, W - 7.9):                                   # EIA-310 rack slots (positions to be confirmed against the chosen rack ears)
        for y in (6.35, H - 6.35): ax.add_patch(FancyBboxPatch((x - 4.0, y - 3.2), 8.0, 6.4, boxstyle="round,pad=0,rounding_size=3.2", fc="white", ec="#888", lw=0.4))
    for x in (22.0, W - 22.0):                                 # pull handles, 76.2 mm (3 in) centres, chrome
        ax.add_patch(FancyBboxPatch((x - 5, H / 2 - 41), 10, 82, boxstyle="round,pad=0,rounding_size=5", fc="#cfd3d6", ec="#777", lw=0.6, alpha=0.9))
        hole(ax, x, H / 2 - 38.1, 4.0); hole(ax, x, H / 2 + 38.1, 4.0)
    # fuse / spare holders (DC rail fuse F602 and a spare; mains fuse stays in the rear IEC inlet)
    hole(ax, 52, 62, 13.0, "FUSE  1A T", dy=-11); hole(ax, 74, 62, 13.0, "SPARE", dy=-11)
    hole(ax, 52, 28, 12.0, "POWER", dy=-11, fc="#888"); leg(ax, 52, 40.5, "ON", fs=4.6); leg(ax, 52, 15.5 - 1, "", fs=4.6)
    ax.text(52, 41.5, "", fontsize=1)
    hole(ax, 74, 28, 5.0, "PWR", dy=-7, fc="#3a3")
    # identification plates
    ax.add_patch(Rectangle((176, 24), 76, 40, fc="#b8bcc0", ec="#666", lw=0.6))
    for t, y, fs in (("ANTENNA MULTICOUPLER", 57.5, 5.6), ("MODEL  AMC-21M", 50, 6.2), ("K2AAM", 42, 6.6), ("SERIAL No. ____", 34, 4.8), ("TMC AMC-21 architecture - not a TMC product", 28, 3.2)):
        ax.text(214, y, t, ha="center", va="center", fontsize=fs, color="black", weight="bold" if fs > 6 else None)
    ax.add_patch(Rectangle((260, 30), 34, 28, fc="#b8bcc0", ec="#666", lw=0.6)); ax.text(277, 48, "8", ha="center", fontsize=9, weight="bold"); ax.text(277, 37, "OUTPUTS", ha="center", fontsize=4.6)
    # independent controls: metal toggles and the reset push-button, LEDs above each
    for x, t1, t2, lab in ((108, "A", "B", "ANTENNA"), (130, "0", "10 dB", "ATTEN"), (330, "AUTO", "LATCH", "OVERLOAD")):
        hole(ax, x, 36, 6.4, None, fc="#999"); leg(ax, x, 47, t1, fs=4.4); leg(ax, x, 25, t2, fs=4.4); leg(ax, x, 16, lab, fs=4.6); hole(ax, x, 62, 3.2, None, fc="#d33" if lab == "OVERLOAD" else "#da3")
    hole(ax, 352, 36, 9.0, None, fc="#999"); leg(ax, 352, 16, "RESET", fs=4.6)
    hole(ax, 352, 62, 3.2, None, fc="#d33"); leg(ax, 352, 70, "MUTE", fs=4.0); leg(ax, 330, 70, "PROTECT", fs=4.0)
    leg(ax, 108, 70, "ANT B", fs=4.0); leg(ax, 130, 70, "ATTEN", fs=4.0)
    # FILTER rotary near the right handle, like the AMC-21B, with its two LEDs
    hole(ax, 420, 40, 9.5, None, fc="#777"); ax.add_patch(Circle((420, 40), 13, fc="#111", ec="#999", lw=0.8))
    import math
    for k, t in enumerate(("OUT", "AM", "HP", "AM+HP")):
        a = math.radians(150 - 30 * k); leg(ax, 420 + 22 * math.cos(a), 40 + 22 * math.sin(a), t, fs=4.6)
    leg(ax, 420, 12, "FILTER", fs=5.2); leg(ax, 420, 5.5, "FM REJECT ALWAYS IN", fs=3.4)
    hole(ax, 392, 66, 3.2, None, fc="#da3"); leg(ax, 392, 74, "AM REJ", fs=4.0); hole(ax, 444, 66, 3.2, None, fc="#da3"); leg(ax, 444, 74, "HIGH PASS", fs=4.0)
    # dimensions
    dim_h(ax, 0, W, -42, "482.6 (19 in)"); dim_v(ax, -10, 0, H, "88.1 (2U)")
    for k, (x, t) in enumerate(((52, "52 fuse / power"), (108, "108 antenna"), (130, "130 atten"), (214, "214 ID plate CL"), (277, "277 outputs plate"), (330, "330 overload"), (352, "352 reset"), (420, "420 filter"))):
        ax.plot([x, x], [0, -18], color=DIM, lw=0.4, ls=":"); ax.text(x, -20 - 3.2 * (k % 3), t, ha="center", va="top", fontsize=4.0, color=DIM)
    ax.text(0, -36, "Horizontal positions are centres measured from the left panel edge (mm); vertical centres: LEDs 62-66, toggles 36, plates 24-64.", fontsize=4.0, color=DIM)
    ax.text(0, -50, "Cut-outs: toggles 6.4 mm (1/4-40), rotary 9.5 mm (3/8-32), LEDs 3.2 mm in bezels, fuse holders 13 mm D-flat. Legends engraved 2.5-3.5 mm, white fill. "
                    "Plates: engraved anodised aluminium, 4 screws.", fontsize=4.4)
def rear(ax):
    w = 421.6
    base(ax, w, H, "AMC-21M rear panel - concept (Hammond RM2U1913VBK rear panel, 421.6 x 88.9 mm, cut as a card frame)")
    ax.add_patch(Rectangle((6, 6), 112, H - 12, fc="#2c2d30", ec="#777", lw=0.6, ls="--")); leg(ax, 62, 80, "PSU-01 (mains side, segregated)", fs=4.4)
    ax.add_patch(FancyBboxPatch((18, 28), 50, 28, boxstyle="round,pad=0,rounding_size=2", fc="#444", ec="#bbb")); leg(ax, 43, 42, "IEC C14 inlet\nwith fuse drawer", fs=3.8)
    hole(ax, 92, 42, 6.0, "EARTH STUD M5", dy=-9, fc="#bb8"); leg(ax, 62, 15, "120 VAC 60 Hz  T 0.5 A  (fuse in inlet drawer)", fs=3.6)
    x0 = 126; pitch = 30.48
    slots = [("FE-01", ["ANT A", "ANT B"], "#456"), ("PA-01", ["TEST IN"], "#465"), ("DA-02 #1", ["OUT 1", "OUT 2"], "#555"), ("DA-02 #2", ["OUT 3", "OUT 4"], "#555"),
             ("DA-02 #3", ["OUT 5", "OUT 6"], "#555"), ("DA-02 #4", ["OUT 7", "OUT 8"], "#555"), ("CTRL-01", ["MUTE"], "#654"), ("spare", [], "#333"), ("spare", [], "#333")]
    for k, (name, bncs, c) in enumerate(slots):
        x = x0 + k * pitch
        ax.add_patch(Rectangle((x + 0.6, 4), pitch - 1.2, H - 8, fc=c, ec="#bbb", lw=0.6)); leg(ax, x + pitch / 2, 80, name, fs=3.8)
        for j, b in enumerate(bncs): hole(ax, x + pitch / 2, 60 - 26 * j, 9.6, b, dy=-8.5, fs=3.6, fc="#ccc")
        if name.startswith("DA"):
            leg(ax, x + pitch / 2, 17.5, "BIAS  EO K | EO K", fs=2.9)
            for j, xx in enumerate((4.5, 10.5, 19.5, 25.5)): hole(ax, x + xx, 10, 2.4, None, fc="#d33" if j % 2 == 0 else "#222")
        ax.add_patch(Circle((x + pitch / 2, 3), 1.3, fc="#bbb")); ax.add_patch(Circle((x + pitch / 2, H - 3), 1.3, fc="#bbb"))
    dim_h(ax, 0, w, -14, "421.6 (enclosure body)"); dim_h(ax, x0, x0 + pitch, -24, "30.48 (6 HP) card pitch"); dim_h(ax, 0, x0, -34, "126 (PSU zone)")
    ax.text(0, -46, "Each card carries its own 3 mm rear plate (2 x M2.5 to the frame): unscrew the plate and pull the card rearward out of its DIN 41612 half-size connector "
                    "on the mid-chassis backplane - no need to take the unit out of the rack if the rack's rear is reachable.", fontsize=4.2)
if __name__ == "__main__":
    import os; out = os.path.dirname(os.path.abspath(__file__))
    with PdfPages(os.path.join(out, "amc21m_panels_concept.pdf")) as pdf:
        for fn, nm in ((front, "front"), (rear, "rear")):
            fig, ax = plt.subplots(figsize=(11.69, 3.6)); fn(ax); fig.tight_layout(); pdf.savefig(fig); fig.savefig(os.path.join(out, f"amc21m_{nm}_panel_concept.png"), dpi=160); plt.close(fig)
    print("wrote", os.path.join(out, "amc21m_panels_concept.pdf"))
