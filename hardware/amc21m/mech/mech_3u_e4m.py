#!/usr/bin/env python3
"""AMC-21M 3U concept-A mechanical model: assembly STEP, per-part STEP / DXF, dimensioned PDF drawing set, preview images.

STATUS: CONCEPT / PRELIMINARY. Commercial parts (subrack, rails, guide rails, connectors, transformer, switches) are ENVELOPE models
built from the dimensions in params_3u.py (tagged STD / PUB / EST / DES). They are not the makers' STEP files and are not verified.
The custom parts are drawn from the same parameters and are therefore PRELIMINARY: they are for review, not manufacture, until every
EST dimension they depend on has been replaced by a maker's drawing (list in amc21-revE4M-enclosure.md). Nothing is ordered.
Run: python3 mech_3u_e4m.py   (CadQuery 2.8, ezdxf, matplotlib). Outputs in ./out
"""
import os, sys, math, json
import cadquery as cq
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.backends.backend_pdf import PdfPages
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from params_3u import *
OUT = os.path.join(HERE, "out"); os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl_y(x, z, d, y0, y1):          # cylinder along +y
    return cq.Workplane("XZ").center(x, z).circle(d/2).extrude(-(y1 - y0)).translate((0, y0, 0))
def cyl_z(x, y, d, z0, z1):
    return cq.Workplane("XY").center(x, y).circle(d/2).extrude(z1 - z0).translate((0, 0, z0))

# ------------------------------------------------------------------ slot geometry (front-view x)
def slot_x(k):           # slot k counted from the REAR-left; returns front-view x range (variable HP widths)
    x1 = X_CAGE0 + CAGE_W - HP*sum(h for _, h in SLOTS[:k]); return x1 - SLOTS[k][1]*HP, x1
def pcb_x(k):            # PCB plane (front-view x) inside slot k
    return slot_x(k)[1] - PCB_OFFSET_IN_SLOT

# ------------------------------------------------------------------ custom part definitions (2D flat features shared by STEP/DXF/PDF)
PARTS = {}
def flat_part(name, w, h, t, holes, rects=(), slots=(), note="", vendor="", finish="", texts=(), material="Al 5052/6061"):
    """holes: (x, y, d, label); rects: (xc, yc, w, h, label); slots: (xc, yc, length, width, angle_deg, label). Origin bottom-left."""
    PARTS[name] = dict(w=w, h=h, t=t, holes=list(holes), rects=list(rects), slots=list(slots), note=note, vendor=vendor, finish=finish, texts=list(texts), material=material)

# P1 front panel (FPE): 482.6 x 132.5 x 4, black anodised, white-filled engraving
fp_holes = [(x, z, d, n) for n, (x, z, d, _) in FP_HOLES.items()]
fp_holes += [(x, HANDLE_CC/2 + PANEL_H/2 - HANDLE_CC/2 + y, 4.5, "handle M4") for x in HANDLE_X for y in (-HANDLE_CC/2, HANDLE_CC/2)]
fp_holes = [(x, (PANEL_H/2 + (y - PANEL_H/2)) if n.startswith("handle") else y, d, n) for x, y, d, n in fp_holes]
# ID / OUTPUTS plate fixing holes (M2.5 tapped blind would need milling: use through holes + 2.5 mm acorn nuts behind, or FPE threaded studs)
idx, idz, idw, idh = ID_PLATE; ox, oz, ow, oh = OUT_PLATE
fp_holes += [(idx + sx*(idw/2 - 4), idz + sz*(idh/2 - 4), 2.7, "ID plate stud M2.5") for sx in (-1, 1) for sz in (-1, 1)]
fp_holes += [(ox + sx*(ow/2 - 3.5), oz + sz*(oh/2 - 3.5), 2.7, "OUTPUTS plate stud M2.5") for sx in (-1, 1) for sz in (-1, 1)]
# fixing to the subrack front horizontal rails' threaded strips (M2.5, 5.08 mm grid): 6 per rail
fp_holes += [(X_CAGE0 + HP*(6 + 14*i), zz, 2.9, "rail fixing M2.5") for i in range(6) for zz in (5.0, PANEL_H - 5.0)]
flat_part("P01_front_panel_3U", PANEL_W, PANEL_H, PANEL_T, fp_holes,
          slots=[(x, z, 10.0, 6.5, 0, "rack slot") for x, z in RACK_SLOTS],
          note="TMC-style 19 in front panel. Engraving (white fill) done in Front Panel Designer after DXF import: see legends list.",
          vendor="Front Panel Express (FPD import of P01 DXF)", finish="black anodised (or black textured powder coat), white engraving",
          texts=[(52, 92, "FUSE  T 1 A"), (74, 92, "SPARE"), (52, 37, "POWER"), (52, 64, "ON"), (74, 43, "PWR"), (108, 113, "ANT B"), (130, 113, "ATTEN"),
                 (108, 68, "A"), (108, 46, "B"), (130, 68, "0"), (130, 46, "10 dB"), (108, 37, "ANTENNA"), (130, 37, "ATTEN"),
                 (330, 113, "PROTECT"), (352, 113, "MUTE"), (330, 68, "AUTO"), (330, 46, "LATCH"), (330, 37, "OVERLOAD"), (352, 37, "RESET"),
                 (392, 117, "AM REJ"), (448, 117, "HIGH PASS"), (420, 40, "FILTER"), (420, 33, "FM REJECT ALWAYS IN"),
                 (398, 76, "OUT"), (408, 86, "AM"), (424, 90, "HP"), (440, 86, "AM+HP")])
flat_part("P02_ID_plate", idw, idh, 1.5, [(sx, sz, 2.7, "M2.5") for sx in (4, idw - 4) for sz in (4, idh - 4)],
          note="Separate engraved identification plate. Text exactly: ANTENNA MULTICOUPLER / MODEL AMC-21M / K2AAM / SERIAL NO. ______",
          vendor="Front Panel Express", finish="black anodised, engraved to bright aluminium (black-and-silver); edges sanded",
          texts=[(idw/2, idh*0.80, "ANTENNA MULTICOUPLER"), (idw/2, idh*0.60, "MODEL AMC-21M"), (idw/2, idh*0.40, "K2AAM"), (idw/2, idh*0.20, "SERIAL NO. ______")])
flat_part("P03_outputs_plate", ow, oh, 1.5, [(sx, sz, 2.7, "M2.5") for sx in (3.5, ow - 3.5) for sz in (3.5, oh - 3.5)],
          note="8 OUTPUTS plate", vendor="Front Panel Express", finish="as P02", texts=[(ow/2, oh*0.62, "8"), (ow/2, oh*0.30, "OUTPUTS")])
# Plug-in panels (FPE, 3U x 6 HP, 2.5 mm): collar-screw holes 5.9 x 3.3 mm (Schroff 21101-101 / sleeve 21100-464) - positions EST
PIU_FIX = [(7.5, 3.0), (7.5, PIU_H - 3.0)]   # EST: hole centres from bottom-left; confirm with IEC 60297-3-102 / Schroff drawing (122.4 mm pitch)
def piu(name, holes, texts, note, w=PIU_W6):
    flat_part(name, w, PIU_H, PIU_T, holes, slots=[(x, y, 5.9, 3.3, 0, "collar screw slot 5.9 x 3.3") for x, y in PIU_FIX],
              note=note + " Handle: Schroff static handle kit or pull handle, fixed with 2 x M2.5 (EST positions).",
              vendor="Front Panel Express", finish="black anodised, white engraving", texts=texts)
bnc = 9.7     # EST: BNC bulkhead D-hole class (take the chosen BNC's panel cut-out)
piu("P05_DA02_plugin_panel_8HP", [(20.15, 92, bnc, "OUT n BNC"), (20.15, 60, bnc, "OUT n+1 BNC")] + [(x, 24, 4.1, "bias tip jack, insulated (Cinch 105 series class)") for x in (8.0, 15.0, 25.3, 32.3)]
    + [(20.15, 112, 3.2, "card ID / rev label rivet")], [(20.15, 104, "OUT"), (20.15, 16, "BIAS EO K EO K")],
    "DA-02 rear plate, 8 HP (x4, identical). Base: Schroff 3U 8 HP panel (30849-091 class) drilled from the 1:1 template.", w=PIU_W[8])
piu("P06_FE01_plugin_panel", [(15.05, 92, bnc, "ANT A"), (15.05, 60, bnc, "ANT B")], [(15.05, 104, "ANT A"), (15.05, 48, "ANT B")], "FE-01 rear plate.")
piu("P07_CTRL01_plugin_panel", [(15.05, 92, bnc, "MUTE BNC (or 3.5 mm jack)")], [(15.05, 104, "MUTE")], "CTRL-01 rear plate.")
piu("P08_TESTIN_plate_4HP", [(10.0, 92, bnc, "TEST IN BNC")], [(10.0, 104, "TEST IN")], "Fixed 4 HP plate: TEST IN BNC with coax pigtail to BP-01.", w=PIU_W[4])
# P04 PSU rear plate (30 HP): IEC inlet, PE stud, external heatsink fixing, Q601 lead window, labels
psu_w = PSU_HP*HP - 0.4
flat_part("P04_PSU_rear_plate_30HP", psu_w, PIU_H, 3.0,
          [(30.0, 40.0, 5.5, "PE stud M5 (pressed-in PEM stud, SendCutSend option)")] + [(x, y, 3.4, "heatsink M3") for x in (88.0, 128.0) for y in (24.0, 104.0)]
          + [(x, y, 2.9, "rail fixing M2.5") for x in (7.5, psu_w - 7.5) for y in (3.0, PIU_H - 3.0)],
          rects=[(30.0, 88.0, IEC_CUT[0], IEC_CUT[1], "IEC C14 + fuse drawer snap-in cut-out (EST)"), (108.0, 64.0, 12.0, 20.0, "Q601 lead / insulator window")],
          note="PSU-01 rear plate; external Q601 heatsink bolts on the outside. Mains only inside the PSU column.",
          vendor="Front Panel Express or SendCutSend (3 mm 5052 + PEM stud)", finish="black anodised or powder coat",
          texts=[(30.0, 112.0, "120 VAC 60 Hz"), (30.0, 66.0, "T 1 A"), (108.0, 116.0, "HOT SURFACE"), (psu_w/2, 8.0, "RECEIVE ONLY - NO HOT SWAPPING")])
# P09 divider plate between PSU column and card cage (bent flanges top/bottom/front: drawn flat with bend lines in the note)
div_d = Y_REAR - RAIL_D - 2*RAIL_D           # EST usable length between front and rear rails
flat_part("P09_divider_plate", div_d, BODY_H - 2*RAIL_H - 2, DIV_T,
          [(x, y, 3.4, "M3 PEM nut / U601 + U602 mounting") for x, y in ((60.0, 40.0), (60.0, 75.0), (95.0, 40.0), (95.0, 75.0))]
          + [(x, y, 3.4, "rail fixing M3 (flange)") for x in (15.0, div_d - 15.0) for y in (4.0, BODY_H - 2*RAIL_H - 6.0)],
          rects=[(div_d - 40.0, 20.0, 20.0, 12.0, "harness pass-through, grommet (DC only)")],
          note="Earthed partition: segregates the mains / PSU column from the card cage. 15 mm flanges top and bottom, bent 90 deg (bend lines at y=0/h).",
          vendor="SendCutSend (5052 0.080 in, bend, PEM nuts)", finish="clear (conductive) or chromate - not anodised, it is a bonding part", material="Al 5052-H32 2.0 mm")
# P10 PSU tray
flat_part("P10_PSU_tray", PSU_HP*HP - 4.0, 200.0, 2.0,
          [(x, y, 3.4, "PSU-01 standoff M3") for x in (15.0, 135.0) for y in (95.0, 185.0)] + [(74.0, 45.0, 6.5, "toroid centre bolt M6")]
          + [(x, y, 3.4, "fixing to side panel / divider flange M3") for x in (4.0, PSU_HP*HP - 8.0) for y in (20.0, 180.0)],
          note="Bottom tray in the PSU column: toroid (front) and PSU-01 board (rear). 10 mm flanges both sides bent up.",
          vendor="SendCutSend (5052 0.080 in, bend)", finish="clear / chromate", material="Al 5052-H32 2.0 mm")
# P11 DA-02 two-can clamp block (CNC): drawn as its plan view
flat_part("P11_DA02_clamp_block", 30.0, 14.0, 16.0, [(8.5, 7.0, 9.4, "TO-39 can bore (split clamp)"), (21.5, 7.0, 9.4, "TO-39 can bore"), (15.0, 7.0, 3.4, "clamp screw M3")],
          note="Height 16 mm max (6 HP component limit EST 19.3 mm). Split through the bores, M3 clamp; bolted to the card's ground pour.",
          vendor="SendCutSend CNC machining (6061-T6)", finish="clear / chromate (cans at ground, no insulator)", material="Al 6061-T6")
# P12 bias-jack guard (protects the rear bias test points)
flat_part("P12_bias_guard", PIU_W[8] - 2.0, 16.0, 1.5, [(4.0, 8.0, 2.7, "M2.5")] + [(PIU_W[8] - 6.0, 8.0, 2.7, "M2.5")],
          rects=[((PIU_W[8] - 2.0)/2, 8.0, 30.0, 6.0, "probe window")],
          note="OPTIONAL (finished build). Prototype: insulated tip jacks + vinyl dust caps instead. Recessed guard over the bias jacks.",
          vendor="SendCutSend (polycarbonate 1.5 mm or Al)", finish="black", material="PC or Al")

# ------------------------------------------------------------------ build flat-part solids
def part_solid(p):
    s = cq.Workplane("XY").box(p["w"], p["h"], p["t"], centered=False)
    for x, y, d, _ in p["holes"]: s = s.cut(cq.Workplane("XY").center(x, y).circle(d/2).extrude(p["t"]))
    for xc, yc, w, h, _ in p["rects"]: s = s.cut(cq.Workplane("XY").center(xc, yc).rect(w, h).extrude(p["t"]))
    for xc, yc, L, W, ang, _ in p["slots"]: s = s.cut(cq.Workplane("XY").center(xc, yc).slot2D(L, W, ang).extrude(p["t"]))
    return s

def export_dxf(name, p):
    doc = ezdxf.new("R2010", setup=True); msp = doc.modelspace()
    for lay, col in (("CUT_OUTLINE", 7), ("CUT_HOLES", 1), ("ENGRAVE_REF", 3), ("NOTES", 8)): doc.layers.add(lay, color=col)
    msp.add_lwpolyline([(0, 0), (p["w"], 0), (p["w"], p["h"]), (0, p["h"])], close=True, dxfattribs={"layer": "CUT_OUTLINE"})
    for x, y, d, _ in p["holes"]: msp.add_circle((x, y), d/2, dxfattribs={"layer": "CUT_HOLES"})
    for xc, yc, w, h, _ in p["rects"]:
        msp.add_lwpolyline([(xc - w/2, yc - h/2), (xc + w/2, yc - h/2), (xc + w/2, yc + h/2), (xc - w/2, yc + h/2)], close=True, dxfattribs={"layer": "CUT_HOLES"})
    for xc, yc, L, W, ang, _ in p["slots"]:     # horizontal obround as closed polyline with bulges
        a = (L - W)/2; r = W/2
        msp.add_lwpolyline([(xc - a, yc - r, 0), (xc + a, yc - r, 1), (xc + a, yc + r, 0), (xc - a, yc + r, 1)], format="xyb", close=True, dxfattribs={"layer": "CUT_HOLES"})
    for x, y, t in p["texts"]:
        msp.add_text(t, height=2.5, dxfattribs={"layer": "ENGRAVE_REF"}).set_placement((x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text(f"{name}  t={p['t']} mm  PRELIMINARY - NOT FOR MANUFACTURE until EST dimensions are verified", height=2.0,
                 dxfattribs={"layer": "NOTES"}).set_placement((0, -6))
    doc.saveas(os.path.join(OUT, "parts", f"{name}.dxf"))

def draw_pdf_page(pdf, name, p):
    w, h = p["w"], p["h"]; fig_w = 11.69; fig_h = max(4.0, min(8.27, 11.69*(h + 70)/(w + 80)))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h)); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), w, h, fc="#f4f4f4", ec="black", lw=0.8))
    for i, (x, y, d, lab) in enumerate(p["holes"]):
        ax.add_patch(Circle((x, y), d/2, fc="white", ec="black", lw=0.5)); ax.text(x + d/2 + 0.5, y + d/2 + 0.3, f"H{i+1}", fontsize=3.4, color="#a00")
    for i, (xc, yc, rw, rh, lab) in enumerate(p["rects"]):
        ax.add_patch(Rectangle((xc - rw/2, yc - rh/2), rw, rh, fc="white", ec="black", lw=0.5)); ax.text(xc, yc, f"R{i+1}", fontsize=3.6, ha="center", color="#a00")
    for i, (xc, yc, L, W, ang, lab) in enumerate(p["slots"]):
        ax.add_patch(Rectangle((xc - L/2, yc - W/2), L, W, fc="white", ec="black", lw=0.5)); ax.text(xc, yc + W/2 + 0.5, f"S{i+1}", fontsize=3.4, ha="center", color="#a00")
    for x, y, t in p["texts"]: ax.text(x, y, t, fontsize=3.0, ha="center", va="center", color="#2a7")
    ax.annotate("", (0, -8), (w, -8), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text(w/2, -11, f"{w:.2f}", ha="center", va="top", fontsize=5)
    ax.annotate("", (-8, 0), (-8, h), arrowprops=dict(arrowstyle="<->", lw=0.5)); ax.text(-10, h/2, f"{h:.2f}", ha="right", va="center", fontsize=5, rotation=90)
    ax.set_xlim(-30, w + 10); ax.set_ylim(-60 - 4*len(p["holes"])/6, h + 22)
    ax.text(0, h + 15, f"{name}   t = {p['t']} mm   material: {p['material']}   finish: {p['finish']}", fontsize=6, weight="bold")
    ax.text(0, h + 9, f"Vendor: {p['vendor']}.  {p['note']}", fontsize=4.4)
    ax.text(0, h + 4, "PRELIMINARY - NOT FOR MANUFACTURE. Origin bottom-left, mm. Dimensions tagged EST in params_3u.py must be verified first.", fontsize=4.4, color="#a00")
    rows = [f"H{i+1}: ({x:.2f}, {y:.2f}) D{d:.2f} {lab}" for i, (x, y, d, lab) in enumerate(p["holes"])] + \
           [f"R{i+1}: centre ({xc:.2f}, {yc:.2f}) {rw:.2f} x {rh:.2f} {lab}" for i, (xc, yc, rw, rh, lab) in enumerate(p["rects"])] + \
           [f"S{i+1}: centre ({xc:.2f}, {yc:.2f}) slot {L:.1f} x {W:.1f} {lab}" for i, (xc, yc, L, W, a, lab) in enumerate(p["slots"])]
    ncol = 3 if len(rows) > 30 else 2; per = math.ceil(len(rows)/ncol)
    for c in range(ncol):
        ax.text(-25 + c*(w + 35)/ncol, -16, "\n".join(rows[c*per:(c + 1)*per]), fontsize=2.9 if len(rows) > 30 else 3.6, va="top", family="monospace")
    fig.tight_layout(); pdf.savefig(fig); plt.close(fig)

# ------------------------------------------------------------------ assembly
def assembly():
    A = cq.Assembly(name="AMC-21M_3U_conceptA")
    C = lambda r, g, b, a=1.0: cq.Color(r, g, b, a)
    al, dark, pcb, blk, plast, red, cu = C(.78, .80, .82), C(.15, .15, .16), C(.1, .45, .2), C(.05, .05, .05), C(.85, .25, .2), C(.8, .1, .1), C(.85, .55, .2)
    # front panel (P01) placed in the XZ plane at y = -PANEL_T .. 0
    fp = part_solid(PARTS["P01_front_panel_3U"]).rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, 0))
    A.add(fp, name="P01_front_panel", color=dark)
    idp = part_solid(PARTS["P02_ID_plate"]).rotate((0, 0, 0), (1, 0, 0), 90).translate((idx - idw/2, -PANEL_T, idz - idh/2))
    A.add(idp, name="P02_ID_plate", color=C(.1, .1, .1))
    op = part_solid(PARTS["P03_outputs_plate"]).rotate((0, 0, 0), (1, 0, 0), 90).translate((ox - ow/2, -PANEL_T, oz - oh/2))
    A.add(op, name="P03_outputs_plate", color=C(.1, .1, .1))
    for i, x in enumerate(HANDLE_X):      # generic 3U pull handle envelope (choose part: 101.6 mm centres, silver)
        h = box(x - 5, x + 5, -PANEL_T - 38, -PANEL_T - 30, PANEL_H/2 - HANDLE_CC/2 - 5, PANEL_H/2 + HANDLE_CC/2 + 5)
        for zz in (PANEL_H/2 - HANDLE_CC/2, PANEL_H/2 + HANDLE_CC/2): h = h.union(box(x - 5, x + 5, -PANEL_T - 38, -PANEL_T, zz - 5, zz + 5))
        A.add(h, name=f"handle_{i}", color=al)
    # front-panel controls (envelopes behind / in front of the panel)
    for n, (x, z, d, note) in FP_HOLES.items():
        if "LED" in n: A.add(cyl_y(x, z, 6.0, 0, 12), name=f"led_{n}", color=C(.2, .2, .2)); continue
        depth = {"FUSE": 45, "SPARE": 45, "POWER": 30, "FILTER": 38, "RESET": 22}.get(n, 25)
        A.add(box(x - 7, x + 7, 0, depth, z - 9, z + 9) if n not in ("FUSE", "SPARE", "FILTER") else cyl_y(x, z, 28 if n == "FILTER" else 16, 0, depth),
              name=f"ctl_body_{n}", color=blk)
        if n == "FILTER":
            A.add(cyl_y(x, z, 32, -PANEL_T - 20, -PANEL_T), name="knob_FILTER_pointer", color=blk)
        elif n in ("POWER", "ANT_SW", "ATT_SW", "OVL_SW"):
            A.add(cyl_y(x, z, 3.0, -PANEL_T - 18, -PANEL_T), name=f"lever_{n}", color=al)
        elif n in ("FUSE", "SPARE", "RESET"):
            A.add(cyl_y(x, z, d + 2, -PANEL_T - 8, -PANEL_T), name=f"cap_{n}", color=blk)
    # subrack (europacPRO 3U 84HP 355): side panels, horizontal rails (front, BP, rear), cover plates, 19 in brackets
    for xs in (X_CAGE0 - SIDE_T, X_CAGE0 + CAGE_W):
        A.add(box(xs, xs + SIDE_T, 0, SUBRACK_D, 0, BODY_H), name=f"side_panel_{int(xs)}", color=al)
    for yname, y0 in (("front", 0.0), ("bp", Y_BP - RAIL_D), ("rear", Y_REAR - RAIL_D)):
        for zname, z0 in (("bot", 0.0), ("top", BODY_H - RAIL_H)):
            A.add(box(X_CAGE0, X_CAGE0 + CAGE_W, y0, y0 + RAIL_D, z0, z0 + RAIL_H), name=f"hrail_{yname}_{zname}", color=al)
    for zname, z0 in (("bottom", -1.0), ("top", BODY_H)):
        A.add(box(X_CAGE0, X_CAGE0 + CAGE_W, 0, SUBRACK_D, z0, z0 + 1.0), name=f"cover_plate_{zname}", color=C(.7, .72, .74, 0.35))
    for xs, xe in ((X_CAGE0 - SIDE_T - 3, X_CAGE0 - SIDE_T), (X_CAGE0 + CAGE_W + SIDE_T, X_CAGE0 + CAGE_W + SIDE_T + 3)):
        A.add(box(xs, xe, 0, 60, 0, BODY_H), name=f"bracket19_leg_{int(xs)}", color=al)
        fx0, fx1 = (12.0, xe) if xs < 100 else (xs, PANEL_W - 12.0)
        A.add(box(fx0, fx1, 0, 3, 0, BODY_H), name=f"bracket19_flange_{int(xs)}", color=al)
    # card cage: guide rails, cards, plug-in panels, connectors, BP-01 + PA-01 area
    A.add(box(X_DIV + 2.0, X_CAGE0 + CAGE_W - 1.0, Y_BP, Y_BP + BP_T, RAIL_H + 1, BODY_H - RAIL_H - 1), name="BP-01_backplane_with_PA-01", color=pcb)
    A.add(box(300, 370, Y_BP - 22, Y_BP, 30, 100), name="PA-01_component_envelope_on_BP", color=C(.3, .3, .35))
    for k, (name, hp) in enumerate(SLOTS):
        x0, x1 = slot_x(k); xp = pcb_x(k)
        for z0 in (RAIL_H, BODY_H - RAIL_H - 6):
            A.add(box(xp - 4, xp + 4, Y_BP + 8, Y_REAR - 3, z0, z0 + 6), name=f"guide_rail_s{k}_{int(z0)}", color=plast)
        if name in ("spare", "blank"):
            A.add(box(x0 + 0.2, x1 - 0.2, Y_REAR, Y_REAR + PIU_T, (BODY_H - PIU_H)/2, (BODY_H + PIU_H)/2), name=f"blank_panel_s{k}", color=dark); continue
        A.add(box(x0 + 0.2, x1 - 0.2, Y_REAR, Y_REAR + PIU_T, (BODY_H - PIU_H)/2, (BODY_H + PIU_H)/2), name=f"plugin_panel_s{k}_{name}", color=dark)
        if name.startswith("TEST"):
            A.add(cyl_y((x0 + x1)/2, 95, 9.0, Y_REAR - 30, Y_REAR), name="TEST_IN_bnc_body", color=al)
            continue
        A.add(box(xp - CARD_T, xp, Y_BP + 10, Y_BP + 10 + CARD_D, Z_CARD0, Z_CARD0 + CARD_H), name=f"card_s{k}_{name}", color=pcb)
        A.add(box(xp - CARD_T - 0.1 - CONN_M_W, xp - CARD_T - 0.1, Y_BP + BP_T, Y_BP + 10 + 2, Z_CONN_CENTRE - CONN_M_L/2, Z_CONN_CENTRE + CONN_M_L/2), name=f"din2C_male_s{k}", color=C(.9, .9, .85))
        A.add(box(xp - CARD_T - 0.1 - CONN_M_W, xp - CARD_T - 0.1, Y_BP - CONN_F_H*0.2, Y_BP, Z_CONN_CENTRE - CONN_F_L/2, Z_CONN_CENTRE + CONN_F_L/2), name=f"din2C_female_tails_s{k}", color=C(.9, .9, .85))
        # component envelope on the component side (toward lower front-view x), max height per 6 HP
        A.add(box(xp - CARD_T - max_component_h(hp), xp - CARD_T, Y_BP + 25, Y_REAR - 20, Z_CARD0 + 5, Z_CARD0 + CARD_H - 5), name=f"component_envelope_s{k}", color=C(.5, .6, .9, 0.25))
        if name.startswith("DA"):
            for zz in (85, 50):
                A.add(cyl_y((x0 + x1)/2, zz, 9.5, Y_REAR - 22, Y_REAR), name=f"bnc_s{k}_{zz}", color=al)
            for j, zz in enumerate((40, 75)):     # Boyd 578305B00000G snap-on (PUB: 19.05 mm tall along the can axis, 21.08 x 10.03 mm footprint, ID 8.03 mm)
                # TO-39 standing on the card: seated height ~3 mm (EST) + 19.05 mm sink -> ~22.5 mm from the card surface
                A.add(box(xp - CARD_T - 22.5, xp - CARD_T - 3.0, Y_REAR - 70, Y_REAR - 70 + 10.03, zz, zz + 21.08), name=f"to39_heatsink_s{k}_{j}", color=blk)
        if name.startswith("FE"):
            for zz in (85, 50): A.add(cyl_y((x0 + x1)/2, zz, 9.5, Y_REAR - 22, Y_REAR), name=f"bnc_fe_{zz}", color=al)
    # PSU column
    A.add(box(X_DIV, X_DIV + DIV_T, RAIL_D, Y_REAR - RAIL_D, RAIL_H, BODY_H - RAIL_H), name="P09_divider_plate", color=al)
    A.add(box(X_CAGE0 + 1, X_DIV - 1, 40, 240, RAIL_H, RAIL_H + 2), name="P10_PSU_tray", color=al)
    A.add(cyl_z(104, 95, TOROID_D, RAIL_H + 2, RAIL_H + 2 + TOROID_H), name="T601_toroid_56VA_envelope", color=cu)
    A.add(box(44, 164, 150, 150 + PSU_PCB[0], RAIL_H + 12, RAIL_H + 13.6), name="PSU-01_board", color=pcb)
    for i, (y0) in enumerate((175, 205)):
        A.add(box(X_DIV - 18, X_DIV, y0, y0 + 10, 60, 76), name=f"U60x_TO220_on_divider_{i}", color=blk)
    A.add(box(X_CAGE0, X_DIV, Y_REAR, Y_REAR + 3.0, (BODY_H - PIU_H)/2, (BODY_H + PIU_H)/2), name="P04_PSU_rear_plate", color=dark)
    A.add(box(X_CAGE0 + 50, X_CAGE0 + 50 + HS_EXT[0], Y_REAR + 3, Y_REAR + 3 + HS_EXT[2], 14, 14 + HS_EXT[1]), name="Q601_external_heatsink_envelope", color=C(.35, .35, .38))
    A.add(box(X_DIV - 30 - IEC_CUT[0]/2, X_DIV - 30 + IEC_CUT[0]/2, Y_REAR - 35, Y_REAR, 88 - IEC_CUT[1]/2 + 2, 88 + IEC_CUT[1]/2 + 2), name="IEC_C14_inlet_envelope", color=blk)
    # keep-outs: front-panel DC harness zone, mains zone (PSU column only)
    A.add(box(X_DIV + 3, X_CAGE0 + CAGE_W - 2, 45, Y_BP - RAIL_D - 3, RAIL_H + 2, BODY_H - RAIL_H - 2), name="KEEPOUT_front_harness_DC_only", color=C(1, .9, .2, 0.12))
    A.add(box(X_CAGE0 + 2, X_DIV - 2, 0, 60, RAIL_H + 2, BODY_H - RAIL_H - 2), name="KEEPOUT_mains_switch_and_fuse_wiring", color=C(1, .2, .2, 0.12))
    return A

if __name__ == "__main__":
    A = assembly()
    A.save(os.path.join(OUT, "amc21m_3U_conceptA_assembly.step"))
    comp = A.toCompound()
    bb = comp.BoundingBox()
    with PdfPages(os.path.join(OUT, "amc21m_3U_conceptA_custom_parts_PRELIMINARY.pdf")) as pdf:
        for n, p in PARTS.items():
            s = part_solid(p); cq.exporters.export(s, os.path.join(OUT, "parts", f"{n}.step")); export_dxf(n, p); draw_pdf_page(pdf, n, p)
    for nm, d in (("iso", (1, -1.2, 0.8)), ("front", (0, -1, 0)), ("rear", (0, 1, 0)), ("top", (0, 0, 1))):
        cq.exporters.export(comp, os.path.join(OUT, f"view_{nm}.svg"), opt={"width": 1400, "height": 800, "projectionDir": d, "showHidden": False, "strokeWidth": 0.25})
    json.dump(dict(bbox_mm=[bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax], parts=list(PARTS), y_backplane=Y_BP, x_divider=X_DIV,
                   max_component_height_6HP_EST=MAX_COMPONENT_H_6HP), open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    print("bbox", [round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], "parts", len(PARTS))

def cutaway_views():
    """Review images without the cover plates (and, for the plan view, without the top rails)."""
    import cairosvg
    A = assembly()
    keep = [c for n, c in A.traverse() if c.obj is not None and not n.startswith(("cover_plate", "KEEPOUT"))]
    shapes = []
    for c in keep:
        o = c.obj; o = o.val() if hasattr(o, "val") else o
        shapes.append(o.moved(c.loc) if c.loc is not None else o)
    comp = cq.Compound.makeCompound(shapes)
    for nm, d in (("iso_cutaway", (-1.0, 1.3, -0.9)), ("iso_cutaway_front", (1.0, -1.3, -0.9)), ("plan_cutaway_from_below", (0, 0, -1)), ("plan_cutaway_from_above", (0, 0, 1))):
        f = os.path.join(OUT, f"view_{nm}.svg")
        cq.exporters.export(comp, f, opt={"width": 1600, "height": 900, "projectionDir": d, "showHidden": False, "strokeWidth": 0.2})
        cairosvg.svg2png(url=f, write_to=f[:-4] + ".png", output_width=1800, background_color="white")
if __name__ == "__main__" and "--views" in sys.argv: cutaway_views()

def drilling_templates():
    """1:1 drilling templates for the home-drilled panels, in A4 and US Letter. Each page: the panel outline at 1:1 with centre crosses and
    short hole IDs (H1, R1 ...), a hole table (ID, X / Y from the panel's lower-left corner, size, purpose) below it, and 100 mm and 4 in
    scale bars to check the print scale. All positions are PRELIMINARY: panel fixing positions are estimates until confirmed on the
    nVent drawing of the panel actually bought."""
    import textwrap
    names = [k for k in PARTS if k.startswith(("P04", "P05", "P06", "P07", "P08"))]
    paths = []
    for paper, (PW, PH) in (("A4", (210.0, 297.0)), ("Letter", (215.9, 279.4))):
        path = os.path.join(OUT, f"amc21m_drilling_templates_1to1_{paper}.pdf"); paths.append(path)
        with PdfPages(path) as pdf:
            for n in names:
                p = PARTS[n]
                fig = plt.figure(figsize=(PW/25.4, PH/25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.axis("off")
                head = (f"{n}  -  1:1 DRILLING TEMPLATE ({paper})  -  PRELIMINARY, NOT RELEASED. Print at 100 % ('actual size', no 'fit to page'); "
                        "check both scale bars before drilling. Tape to the panel's FRONT face, align the outline, centre-punch each cross, "
                        "pilot 2.5 mm, open to size with a step drill; deburr. Verify the panel and part drawings first.")
                for k, line in enumerate(textwrap.wrap(head, 118)):
                    ax.text(12, PH - 10 - 3.6*k, line, fontsize=6.2, va="top")
                ox, oy = (PW - p["w"])/2, PH - 30 - p["h"]
                ax.add_patch(Rectangle((ox, oy), p["w"], p["h"], fill=False, lw=0.5))
                ax.text(ox, oy - 2.5, "lower-left datum (0, 0)", fontsize=5, va="top")
                rows = []
                def label(x, y, txt, below):
                    ax.text(x, y + (-1 if below else 1), txt, fontsize=5, ha="center", va="top" if below else "bottom", color="#a00")
                hs = sorted(enumerate(p["holes"]), key=lambda t: (round(t[1][1], 1), t[1][0]))
                for j, (i, (x, y, d, lab)) in enumerate(hs):
                    X, Y = ox + x, oy + y
                    ax.add_patch(Circle((X, Y), d/2, fill=False, lw=0.35)); c = max(1.5, d/2 + 1.0)
                    ax.plot([X - c, X + c], [Y, Y], lw=0.25, color="k"); ax.plot([X, X], [Y - c, Y + c], lw=0.25, color="k")
                    crowded = any(abs(q[1][0] - x) < 10 and abs(q[1][1] - y) < 0.5 and q[0] != i for q in hs)
                    below = crowded and (j % 2 == 1)
                    label(X, Y + (-(c) if below else c), f"H{i+1}", below)
                    rows.append((f"H{i+1}", x, y, f"dia {d:.1f}", lab))
                for i, (xc, yc, w, h, lab) in enumerate(p["rects"]):
                    ax.add_patch(Rectangle((ox + xc - w/2, oy + yc - h/2), w, h, fill=False, lw=0.35)); ax.text(ox + xc, oy + yc, f"R{i+1}", fontsize=5, ha="center", va="center", color="#a00")
                    rows.append((f"R{i+1}", xc, yc, f"{w:.1f} x {h:.1f} cut-out (centre)", lab))
                for i, (xc, yc, L, W, a, lab) in enumerate(p["slots"]):
                    ax.add_patch(Rectangle((ox + xc - L/2, oy + yc - W/2), L, W, fill=False, lw=0.35, ls="--"))
                    rows.append((f"S{i+1}", xc, yc, f"{L:.1f} x {W:.1f} slot", "existing fixing slot - do not drill (position EST)"))
                # hole table
                ty = oy - 10
                ax.text(12, ty, "ID", fontsize=5.6, weight="bold"); ax.text(24, ty, "X mm", fontsize=5.6, weight="bold"); ax.text(40, ty, "Y mm", fontsize=5.6, weight="bold")
                ax.text(56, ty, "size", fontsize=5.6, weight="bold"); ax.text(92, ty, "purpose", fontsize=5.6, weight="bold")
                for k, (idn, x, y, sz, lab) in enumerate(rows):
                    yy = ty - 3.6*(k + 1)
                    if yy < 30: ax.text(12, yy, "(table continues: see DXF)", fontsize=5.4); break
                    ax.text(12, yy, idn, fontsize=5.4); ax.text(24, yy, f"{x:7.2f}", fontsize=5.4); ax.text(40, yy, f"{y:7.2f}", fontsize=5.4)
                    ax.text(56, yy, sz, fontsize=5.4); ax.text(92, yy, textwrap.shorten(str(lab), 95), fontsize=5.4)
                # scale bars
                ax.plot([12, 112], [16, 16], lw=0.8, color="k"); [ax.plot([12 + 10*q, 12 + 10*q], [15, 17 if q % 5 else 18], lw=0.5, color="k") for q in range(11)]
                ax.text(62, 19, "100 mm", fontsize=6, ha="center")
                ax.plot([12, 12 + 101.6], [8, 8], lw=0.8, color="k"); [ax.plot([12 + 25.4*q, 12 + 25.4*q], [7, 10], lw=0.5, color="k") for q in range(5)]
                ax.text(62, 10.5, "4 in", fontsize=6, ha="center")
                ax.text(PW - 12, 8, f"AMC-21M  {n}  {paper}", fontsize=5, ha="right")
                pdf.savefig(fig); plt.close(fig)
    return paths
if __name__ == "__main__" and "--templates" in sys.argv: print(drilling_templates())
