#!/usr/bin/env python3
"""AMC-21M connector characterisation coupon set (CPN-01) - KiCad 9 board generator (run with the pcbnew Python in the /opt/q chroot).

PRELIMINARY - NOT RELEASED - NOT ORDERED. Owner approval is required before any fabrication.

Boards (all 4-layer, 1.6 mm, the intended production stackup class: JLCPCB JLC04161H-7628 or equivalent; F.Cu signal / In1 GND /
In2 GND / B.Cu GND; 50-ohm grounded coplanar waveguide (GCPW) on F.Cu over In1 - trace width / gap are ESTIMATES, to be set with the
fabricator's impedance calculator before release):

  CPN-C   card coupon, 160 x 100 mm (3U Eurocard outline, the DA-02 / FE-01 geometry), Harting 09 23 148 6921 class male angled
          type C/2 3x16 at the card edge (KiCad DIN41612_C2_3x16_Male_Horizontal_THT), production pin allocation:
            b4  PIN  : RF pin -> GCPW -> SMA J2 (top edge)                       (series L / shunt C of one RF pin, 2-port with CPN-B)
            b6  XT-A : RF pin -> GCPW -> SMA J3 (top edge)                       (production neighbour of b4, GND b5 between)
            b8 / b12 GNDL: both tied to the card ground plane AT the pins          (transfer impedance: shared card-ground L)
            b10/b11 XT-ADJ: adjacent RF pins with no ground between -> SMA J4 / J5 (bottom edge)  (worst-case coupling)
            a1..c2 SUP: supply group -> 0 ohm short to ground at the local decoupling position (R1)  (supply-pin inductance)
            BOND: two M2.5 plated holes at the rear-panel end (x = 160) on the card ground  (rear-plate bond path)
  CPN-B   backplane coupon, 120 x 90 mm, Harting 09 23 248 6824 class female straight (KiCad DIN41612_C2_3x16_Female_Vertical_THT):
            b4 / b6 / b10 / b11 -> GCPW -> SMA; b8 and b12 -> SMA each (GND-L transfer-impedance 2-port); the supply group on an\n            SMA-to-SMA through line (shunt-through);
            two M2.5 holes for the frame angle that carries the card's rear bond back to the backplane ground.
  CPN-CAL calibration / de-embedding board, 140 x 90 mm (no connector): THRU-REF (connector-free reference of the same GCPW length
          as the mated card + backplane path), 2X-THRU (launch de-embedding, IEEE P370 style), LINE (2X-THRU + 83 mm: TRL line,
          90 deg at about 500 MHz, usable about 110-890 MHz), REFLECT-SHORT and REFLECT-OPEN (one launch length each), SHUNT-REF
          (through line with a via short at the midpoint: the shunt-through method's own reference).

All geometry in mm.  Board edge of CPN-C at the connector: placed at the footprint's 'Board edge' mark (y = -4.8 mm in the KiCad
footprint) - VERIFY against the Harting drawing before release.
"""
import os, sys, math
import pcbnew
from pcbnew import VECTOR2I_MM as P, FromMM as mm

LIB = "/usr/share/kicad/footprints"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/work/coupon"
W_RF, GAP = 0.36, 0.30           # GCPW on F.Cu over In1 (h = 0.2104 mm 7628 prepreg, er ~4.4): EST ~50 ohm - fabricator to confirm
VIA_D, VIA_DR = 0.6, 0.3

def new_board(w, h, title):
    b = pcbnew.BOARD(); b.SetCopperLayerCount(4)
    ds = b.GetDesignSettings()
    ds.m_CopperEdgeClearance = mm(0.3); ds.m_TrackMinWidth = mm(0.15); ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.3); ds.m_HoleClearance = mm(0.25)
    nc = ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(W_RF)); nc.SetViaDiameter(mm(VIA_D)); nc.SetViaDrill(mm(VIA_DR))
    for (x0, y0, x1, y1) in ((0, 0, w, 0), (w, 0, w, h), (w, h, 0, h), (0, h, 0, 0)):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
    b._w, b._h, b._nets, b._keep, b._vias, b._sma = w, h, {}, [], [], []
    b._title = title
    return b

def titles(b, x, y):
    text(b, b._title, x, y, 1.4, anchor_left=True)
    text(b, "PRELIMINARY - NOT RELEASED - NOT ORDERED - DO NOT FABRICATE WITHOUT OWNER APPROVAL", x, y + 3.0, 0.9, anchor_left=True)

def net(b, name):
    if name not in b._nets:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n); b._nets[name] = n
    return b._nets[name]

def text(b, s, x, y, size=1.0, layer=pcbnew.F_SilkS, anchor_left=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer); t.SetTextSize(P(size, size)); t.SetTextThickness(mm(size*0.15))
    if anchor_left: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(t)

def fp(b, lib, name, ref, x, y, rot=0.0, value=""):
    f = pcbnew.FootprintLoad(os.path.join(LIB, lib + ".pretty"), name)
    f.SetReference(ref); f.SetValue(value or name); f.SetPosition(P(x, y)); f.SetOrientationDegrees(rot); b.Add(f); return f

def pad_xy(f, name):
    for p in f.Pads():
        if p.GetNumber() == name: v = p.GetPosition(); return pcbnew.ToMM(v.x), pcbnew.ToMM(v.y)
    raise KeyError(name)

def track(b, pts, nname, w=W_RF, layer=pcbnew.F_Cu):
    n = net(b, nname)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(x0, y0)); t.SetEnd(P(x1, y1)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t)
    b._keep.append(pts)

def via(b, x, y, nname="GND"):
    if nname == "GND":
        if any(math.hypot(x - a, y - c) < 1.0 for a, c in b._vias): return
        if any(abs(x - a) < 4.2 and abs(y - c) < 4.2 for a, c in b._sma): return
        b._vias.append((x, y))
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetDrill(mm(VIA_DR)); v.SetWidth(pcbnew.F_Cu, mm(VIA_D)) if hasattr(v, "SetFrontWidth") else v.SetWidth(pcbnew.F_Cu, mm(VIA_D)); v.SetNet(net(b, nname)); b.Add(v)

def fence(b, pts, keepout_pts=(), pitch=2.0):
    """GND stitching vias both sides of a GCPW run, skipping anything within 3 mm of keep-out points (connector / SMA pads)."""
    off = W_RF/2 + GAP + VIA_D/2 + 0.35
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6: continue
        ux, uy = (x1 - x0)/L, (y1 - y0)/L; nx, ny = -uy, ux
        k = 1.0
        while k < L - 0.5:
            cx, cy = x0 + ux*k, y0 + uy*k
            for sgn in (1, -1):
                vx, vy = cx + sgn*nx*off, cy + sgn*ny*off
                if all(math.hypot(vx - qx, vy - qy) > 3.0 for qx, qy in keepout_pts) and 2 < vx < b._w - 2 and 2 < vy < b._h - 2 and _clear_of_tracks(b, vx, vy):
                    via(b, vx, vy)
            k += pitch

def _clear_of_tracks(b, x, y):
    lim = W_RF/2 + 0.25 + VIA_D/2
    for pts in b._keep:
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            dx, dy = x1 - x0, y1 - y0; L2 = dx*dx + dy*dy
            t = 0 if L2 == 0 else max(0, min(1, ((x - x0)*dx + (y - y0)*dy)/L2))
            if math.hypot(x - (x0 + t*dx), y - (y0 + t*dy)) < lim: return False
    return True

def zones(b):
    g = net(b, "GND")
    for layer in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(g)
        z.SetLocalClearance(mm(GAP if layer == pcbnew.F_Cu else 0.3)); z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIsFilled(False)
        o = z.Outline(); o.NewOutline()
        for x, y in ((0.3, 0.3), (b._w - 0.3, 0.3), (b._w - 0.3, b._h - 0.3), (0.3, b._h - 0.3)): o.Append(mm(x), mm(y))
        b.Add(z)
    pass   # zones are filled by kicad-cli (drc --refill-zones --save-board)

def sma(b, ref, x, y, nname):
    """Amphenol 132134 vertical through-hole SMA (centre pin + 4 ground posts) - usable anywhere on the board (edge launches would
    collide with the Eurocard guide rails on the card coupon); the same launch on every coupon so that 2X-THRU de-embeds it."""
    f = fp(b, "Connector_Coaxial", "SMA_Amphenol_132134_Vertical", ref, x, y, 0, "Amphenol RF 132134")
    for p in f.Pads(): p.SetNet(net(b, nname if p.GetNumber() == "1" else "GND"))
    b._sma.append((x, y)); return (x, y)

def mhole(b, ref, x, y, plated=True):
    f = fp(b, "MountingHole", "MountingHole_2.7mm_M2.5_Pad_Via" if plated else "MountingHole_2.7mm_M2.5", ref, x, y)
    for p in f.Pads(): p.SetNet(net(b, "GND"))

def connector_pads(f): return {p.GetNumber(): (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)) for p in f.Pads() if p.GetNumber()}

def escape(pads, pin, inward):
    """Escape route from a row-b pin between the row-c pads, toward 'inward' (unit vector into the board): b -> midpoint of the b/c
    pad quad on the lower-numbered side -> straight inward. The same escape is intended for the production cards."""
    bx, by = pads[pin]; num = int(pin[1:]); cx, cy = pads[f"c{num}"]
    ax, ay = pads[f"b{num - 1}"] if num > 1 else pads[f"b{num + 1}"]
    mx, my = (bx + ax)/2 + (cx - bx)/2, (by + ay)/2 + (cy - by)/2           # centre of the quad b(n), b(n-1), c(n), c(n-1)
    out_x, out_y = mx + inward[0]*4.0, my + inward[1]*4.0
    return [(bx, by), (mx, my), (out_x, out_y)]

def drc(path):
    """Reload, fill the zones, save, then the KiCad DRC report (all severities; nothing suppressed)."""
    b = pcbnew.LoadBoard(path); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(path)
    os.system(f"kicad-cli pcb drc --severity-all -o {path.replace('.kicad_pcb', '.drc.rpt')} {path} > /dev/null 2>&1")

# ---------------------------------------------------------------- CPN-C card coupon
def card():
    b = new_board(160.0, 100.0, "AMC-21M CPN-C card coupon (type 2C male angled, 3U 160 x 100)")
    f = fp(b, "Connector_DIN", "DIN41612_C2_3x16_Male_Horizontal_THT", "J1", 0, 0, 0, "Harting 09 23 148 6921 class (type C/2 3x16 male angled)")
    for rot in (90, 270, 0, 180):
        f.SetOrientationDegrees(rot); f.SetPosition(P(0, 0)); pads = connector_pads(f)
        if pads["a1"][0] < pads["c1"][0] - 1: break                       # row a nearest the connector edge (x = 0)
    pads = connector_pads(f)
    f.SetPosition(P(4.8 - pads["a1"][0], 50 - (pads["a1"][1] + pads["a16"][1])/2)); pads = connector_pads(f)
    sig = {"b4": "RF_PIN", "b6": "RF_XT", "b10": "RF_ADJ_A", "b11": "RF_ADJ_B"}
    for p in f.Pads():
        n = p.GetNumber()
        if not n: continue
        if n in sig: p.SetNet(net(b, sig[n]))
        elif n in ("a1", "b1", "c1", "a2", "b2", "c2"): p.SetNet(net(b, "VSUP"))
        else: p.SetNet(net(b, "GND"))                                     # b8 = GNDL: tied to the card ground AT the pin
    ko = list(pads.values())
    up = sorted([q for q in sig if pads[q][1] < 50], key=lambda q: pads[q][1])        # toward y = 0, nearest the edge first
    dn = sorted([q for q in sig if pads[q][1] >= 50], key=lambda q: -pads[q][1])      # toward y = 100
    for group, ysma in ((up, 12.0), (dn, 88.0)):
        for k, pin in enumerate(group):
            xs = 20.0 + 14.0*k; sx, sy = sma(b, f"J{2 + len(b._sma)}", xs, ysma, sig[pin]); ko.append((sx, sy))
            e = escape(pads, pin, (1, 0)); ey = e[-1][1]
            pts = e + [(xs, ey), (sx, sy)]
            track(b, pts, sig[pin]); fence(b, pts, ko)
            text(b, f"{pin} -> J{1 + len(b._sma)}", xs + 4.5, ysma + (5.5 if ysma < 50 else -5.5), 0.9)
    sx, sy = pads["c1"]; r = fp(b, "Resistor_SMD", "R_0805_2012Metric", "R1", sx + 8, sy, 0, "0R (SUP short) / open")
    pv, pg = sorted(r.Pads(), key=lambda p: pcbnew.ToMM(p.GetPosition().x))
    pv.SetNet(net(b, "VSUP")); pg.SetNet(net(b, "GND")); p1 = pad_xy(r, pv.GetNumber())
    track(b, [pads["c1"], p1], "VSUP", w=1.0)
    for q in ("a1", "b1", "a2", "b2", "c2"): track(b, [pads[q], pads["c1"]], "VSUP", w=0.8)
    text(b, "SUP a1-c2: R1 0R = short at the decoupling position", sx + 6, sy + 4.0, 0.8, anchor_left=True)
    mhole(b, "H1", 154.0, 20.0); mhole(b, "H2", 154.0, 80.0); text(b, "REAR BOND (M2.5 x2)", 140.0, 50.0, 1.0)
    text(b, "GNDL: b8 and b12 tied to the card ground at the pins", 30.0, 50.0, 0.9, anchor_left=True)
    titles(b, 60.0, 30.0)
    text(b, "card guide strip: no parts within 5 mm of the top / bottom edges", 60.0, 66.0, 0.8, anchor_left=True)
    zones(b); path = os.path.join(OUT, "cpn_c_card.kicad_pcb"); b.Save(path); drc(path); return path

# ---------------------------------------------------------------- CPN-B backplane coupon
def backplane():
    b = new_board(120.0, 96.0, "AMC-21M CPN-B backplane coupon (type 2C female straight)")
    f = fp(b, "Connector_DIN", "DIN41612_C2_3x16_Female_Vertical_THT", "J1", 0, 0, 0, "Harting 09 23 248 6824 class (type C/2 3x16 female straight)")
    pads = connector_pads(f)
    cx = (min(p[0] for p in pads.values()) + max(p[0] for p in pads.values()))/2; cy = (min(p[1] for p in pads.values()) + max(p[1] for p in pads.values()))/2
    f.SetPosition(P(62 - cx, 50 - cy)); pads = connector_pads(f)
    inward = (1, 0) if pads["c1"][0] > pads["a1"][0] else (-1, 0)        # row c side
    sig = {"b4": "RF_PIN", "b6": "RF_XT", "b10": "RF_ADJ_A", "b11": "RF_ADJ_B"}
    for p in f.Pads():
        n = p.GetNumber()
        if not n: continue
        if n in sig: p.SetNet(net(b, sig[n]))
        elif n in ("a1", "b1", "c1", "a2", "b2", "c2"): p.SetNet(net(b, "SUP_THRU"))
        else: p.SetNet(net(b, "GND"))
    ko = list(pads.values())
    rf = ("b4", "b6", "b10", "b11")
    up = sorted([q for q in rf if pads[q][1] < 50], key=lambda q: pads[q][1])
    dn = sorted([q for q in rf if pads[q][1] >= 50], key=lambda q: -pads[q][1])
    xc = pads["c1"][0]
    for group, ys0, dy in ((up, 10.0, 11.0), (dn, 86.0, -11.0)):
        for k, pin in enumerate(group):
            xv = xc + inward[0]*(9.0 + 6.0*k); ys = ys0 + dy*k
            sx, sy = sma(b, f"J{2 + len(b._sma)}", 108.0 if inward[0] > 0 else 12.0, ys, sig[pin]); ko.append((sx, sy))
            e = escape(pads, pin, inward); ey = e[-1][1]
            pts = e + [(xv, ey), (xv, ys), (sx, sy)]
            track(b, pts, sig[pin]); fence(b, pts, ko); text(b, pin, (sx + xv)/2, ys - 2.6, 0.9)
    # SUP: shunt-through; node = the joined supply group a1..c2; port A enters at a1, port B leaves from a2 (both on the row-a side)
    a1x, a1y = pads["a1"]; a2x, a2y = pads["a2"]; out = -inward[0]; xl = 12.0 if out < 0 else 108.0
    s3 = sma(b, f"J{2 + len(b._sma)}", xl, a1y - 7.0, "SUP_THRU"); s4 = sma(b, f"J{2 + len(b._sma)}", xl, a1y + 5.0, "SUP_THRU")
    la = [s3, (a1x + out*6.0, s3[1]), (a1x + out*6.0, a1y), (a1x, a1y)]
    lb = [(a2x, a2y), (a2x + out*10.0, a2y), (a2x + out*10.0, s4[1]), s4]
    for pts in (la, lb): track(b, pts, "SUP_THRU"); fence(b, pts, ko + [s3, s4])
    for q in ("b1", "c1", "b2", "c2"): track(b, [pads[q], pads["a1" if q[1] == "1" else "a2"]], "SUP_THRU", w=0.8)
    track(b, [pads["a1"], pads["a2"]], "SUP_THRU", w=0.8)
    text(b, "SUP shunt-through", xl + out*-2.0 + 6.0, a1y - 11.0, 0.9, anchor_left=True)
    # GND-L: TRANSFER-IMPEDANCE 2-port. b8 (port A) and b12 (port B) are both tied to the card ground AT the pins on CPN-C, so
    # Z11 = Z22 = j w (L_pin + L_gnd) and Z21 = j w L_gnd: the shared card-ground inductance is separated from the pin inductance.
    def quad(n1, n2):
        return ((pads[f"a{n1}"][0] + pads[f"b{n1}"][0] + pads[f"a{n2}"][0] + pads[f"b{n2}"][0])/4, (pads[f"a{n1}"][1] + pads[f"b{n1}"][1] + pads[f"a{n2}"][1] + pads[f"b{n2}"][1])/4)
    for k, (pin, qn, ys) in enumerate((("b8", (7, 8), pads["b8"][1] - 2.0), ("b12", (12, 13), pads["b12"][1] + 8.0))):
        nname = "GNDL_A" if k == 0 else "GNDL_B"
        for p_ in f.Pads():
            if p_.GetNumber() == pin: p_.SetNet(net(b, nname))
        q = quad(*qn); bx, by = pads[pin]
        s_ = sma(b, f"J{2 + len(b._sma)}", xl, ys, nname)
        pts = [s_, (a1x + out*(8.0 - 3.0*k), ys), (a1x + out*(8.0 - 3.0*k), q[1]), (a1x + out*2.0, q[1]), q, (bx, by)]
        track(b, pts, nname); fence(b, pts[:3], ko + [s_])
    text(b, "GND-L transfer Z: b8 (A) / b12 (B)", 4.0, pads["b12"][1] + 14.0, 0.9, anchor_left=True)
    mhole(b, "H1", 6.0, 92.0, ); mhole(b, "H2", 92.0, 92.0); text(b, "frame-angle bond M2.5 x2", 50.0, 93.0, 0.9)
    titles(b, 4.0, 2.5)
    zones(b); path = os.path.join(OUT, "cpn_b_backplane.kicad_pcb"); b.Save(path); drc(path); return path

# ---------------------------------------------------------------- CPN-CAL
def cal():
    b = new_board(140.0, 110.0, "AMC-21M CPN-CAL calibration / de-embedding")
    titles(b, 4.0, 3.0)
    L_LAUNCH = 15.0      # one launch: SMA reference plane to the de-embedding reference plane (EST; matched to CPN-C/B launch lengths)
    L_MATED = 90.0       # THRU-REF: the GCPW length of the mated CPN-C + CPN-B RF path minus the connector (EST; set from the final CPN-C/B)
    rows = (("2X-THRU", 2*L_LAUNCH), ("LINE (2X-THRU + 83 mm)", 2*L_LAUNCH + 83.0), ("THRU-REF (no connector)", L_MATED), ("SHUNT-REF (0R at midpoint)", 2*L_LAUNCH))
    ko = []
    for k, (name, L) in enumerate(rows):
        y = 18.0 + k*14.0
        # place the two SMAs so that the GCPW between the launch reference points is exactly L
        xa, xb = 70.0 - L/2, 70.0 + L/2
        ko += [sma(b, f"J{2*k + 1}", xa, y, f"CAL{k}"), sma(b, f"J{2*k + 2}", xb, y, f"CAL{k}")]
        pts = [(xa, y), (xb, y)]; track(b, pts, f"CAL{k}")
        if k == 3:
            r = fp(b, "Resistor_SMD", "R_0402_1005Metric", "R1", 70.0, y + 1.0, 90, "0R (shunt short)")
            pr = sorted(r.Pads(), key=lambda p: pcbnew.ToMM(p.GetPosition().y))
            pr[0].SetNet(net(b, f"CAL{k}")); pr[1].SetNet(net(b, "GND"))
            track(b, [(70.0, y), pad_xy(r, pr[0].GetNumber())], f"CAL{k}", w=0.36)
            gx, gy = pad_xy(r, pr[1].GetNumber()); track(b, [(gx, gy), (gx, gy + 0.9)], "GND", w=0.5); via(b, gx, gy + 0.9)
            ko = ko + [(70.0, y + 1.0)]
        fence(b, pts, ko)
        text(b, name, 70.0, y - 3.6, 1.0)
    for k, nm in enumerate(("REFLECT-SHORT (0R)", "REFLECT-OPEN")):
        y = 78.0 + k*12.0; xa = 25.0
        sma(b, f"J{9 + k}", xa, y, f"REF{k}")
        end = (xa + L_LAUNCH, y); track(b, [(xa, y), end], f"REF{k}"); fence(b, [(xa, y), end], [(xa, y)])
        if k == 0:
            r = fp(b, "Resistor_SMD", "R_0402_1005Metric", "R2", end[0] + 0.5, y, 0, "0R (reflect short)")
            pr = sorted(r.Pads(), key=lambda p: pcbnew.ToMM(p.GetPosition().x)); pr[0].SetNet(net(b, "REF0")); pr[1].SetNet(net(b, "GND"))
            track(b, [end, pad_xy(r, pr[0].GetNumber())], "REF0")
            gx, gy = pad_xy(r, pr[1].GetNumber()); track(b, [(gx, gy), (gx + 0.9, gy)], "GND", w=0.5); via(b, gx + 0.9, gy)
        text(b, nm, end[0] + 20.0, y, 1.0)
    zones(b); path = os.path.join(OUT, "cpn_cal.kicad_pcb"); b.Save(path); drc(path); return path

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in (card, backplane, cal): print(fn())
