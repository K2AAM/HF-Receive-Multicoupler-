"""AMC-21M rev E.4-M (MODULAR) - old-style schematic set, 3 sheets: M1 interconnection, M2 BP-01 backplane with PA-01, M3 DA-02 card.
Drafted from docs/amc21-revE4M-interface.md (rev 2, pin allocation), hardware/amc21m/da02/design_da02.py and hardware/amc21/design_e4.py.
FE-01, CTRL-01 and PSU-01 carry the E.4 circuits of AMC21-E4-SCH sheets 1, 4 and 3; their own module schematics are not drawn yet."""
import schemdraw.elements as elm
from oldstyle import Sheet, FS
import circuits as C

SRC = "interface rev 2; amc21m/da02/design_da02.py; design_e4.py"
NOTES = ["1. RESISTANCE IN OHMS, 1/4 W, UNLESS OTHERWISE NOTED.  CAPACITANCE AS MARKED.",
         "2. RELAY CONTACTS SHOWN DE-ENERGIZED (INSTRUMENT OFF).  GND = CHASSIS = MOST POSITIVE; RAILS NEGATIVE.",
         "3. *  = OPTION POSITION, NOT FITTED IN REF.  OPT = 24 V OPTIMIZED ASSEMBLY VALUE.",
         "4. PRELIMINARY: SIMULATED, NOT BUILT, NOT MEASURED, NOT RELEASED.  MECHANICAL DIMENSIONS NOT FROZEN.",
         "5. BACKPLANE CONNECTORS: DIN 41612 TYPE 2C (HARTING 09 23 148 6921 CARD / 09 23 248 6824 BACKPLANE), PINS a/b/c 1-16."]


def conn(s, x, y, ref, rows, side="right", w=3.4, pitch=0.62, title=None):
    """Connector drawn as a box with one row per listed (pin, net) pair; returns {net_or_pin: (x, y)} at the outer edge."""
    h = pitch * len(rows) + 0.4
    s.box(x, y - h, x + w, y, ls="-", lw=0.9)
    s.T((x + w / 2, y + 0.35), title or ref, size=FS - 0.4)
    pts = {}
    for k, (pin, net) in enumerate(rows):
        yy = y - 0.4 - k * pitch
        s.T((x + 0.15, yy), pin, size=FS - 1.6, ha="left", mono=True)
        s.T((x + w - 0.15, yy), net, size=FS - 1.6, ha="right", mono=True)
        ex = x + w if side == "right" else x
        pts[net if net not in pts else net + f"#{k}"] = (ex, yy)
    return pts


def m3(path):
    s = Sheet(44, 34, "AMC21M-E4M-SCH", 3, 3, "AMC-21M REV E.4-M (MODULAR) — SCHEMATIC DIAGRAM", "SHEET M3: DA-02 DISTRIBUTION-AMPLIFIER CARD (×4, IDENTICAL)", SRC)
    s.T((22, 33.0), "SHEET M3  —  DA-02 CARD:  ONE TMC AX10055 OUTPUT PAIR  +  K201 POWER-OFF BYPASS RELAY  +  BIAS-SENSE ISOLATION.   FOUR IDENTICAL CARDS, ANY SLOT", size=8)
    rows = [("a1-c2", "VMO"), ("a3-c3", "GND"), ("b4", "BUS"), ("a4,c4", "GND"), ("a5-c5", "GND"), ("b6", "BYP1"), ("a6,c6", "GND"),
            ("a7-c7", "GND"), ("b8", "BYP2"), ("a8,c8", "GND"), ("b9", "KBY"), ("a10", "SEO1"), ("b10", "SK1"), ("a11", "SEO2"), ("b11", "SK2"),
            ("12-13", "GND"), ("14-16", "CODING/GND")]
    p = conn(s, 1.2, 31.6, "J1", rows, title="J1  TYPE 2C MALE (BACKPLANE)")
    # supply
    vmo = p["VMO"]; s.L(vmo, (6.0, vmo[1])); s.dot((5.4, vmo[1]))
    s.C((5.4, vmo[1]), (5.4, vmo[1] - 1.6), "C230\n0.1", loc="bottom"); s.gnd((5.4, vmo[1] - 1.6))
    s.Lx((6.0, vmo[1]), (8.2, vmo[1]), "L201  220µH", loc="top"); s.L((8.2, vmo[1]), (9.6, vmo[1])); s.dot((9.0, vmo[1]))
    s.C((9.0, vmo[1]), (9.0, vmo[1] - 1.6), "C201\n0.1 FILM", loc="bottom"); s.gnd((9.0, vmo[1] - 1.6))
    s.T((9.8, vmo[1]), "VM1  (MODULE RAIL)", size=FS - 0.6, ha="left")
    s.T((13.2, vmo[1] - 0.8), "C219 * .01 AT VM1", size=FS - 1.4, ha="left")
    # BUS -> L209 -> BUS1 -> follower pair
    bus = p["BUS"]; y0 = 26.4
    s.L(bus, (5.6, bus[1]), (5.6, y0)); s.link((5.6, y0), (7.4, y0), "L209 0Ω")
    s.T((7.6, y0 + 0.35), "BUS1", size=FS - 1, ha="left")
    pts = C.out_pair(s, 8.4, y0, n=1, rail="VM1")
    s.L((7.4, y0), (8.4, y0))
    # K201
    p1, p2 = pts["P1"], pts["P2"]
    xk = p1[0] + 3.0
    a1 = s.sw((xk, p1[1] - 0.4), "left", flip=False)    # pole 1: c (NO) upper = P1, b (NC) lower = BYP1
    s.L(p1, a1["c"])
    a2 = s.sw((xk, p2[1] - 0.4), "left", flip=False)
    s.L(p2, a2["c"])
    s.L((xk - 0.45, p1[1] - 0.6), (xk - 0.45, p2[1] - 0.2), ls="--", lw=0.5)
    s.T((xk + 0.6, (p1[1] + p2[1]) / 2), "K201\nEC2-12NU\n(BYPASS)", size=FS - 1, ha="left")
    for a, nm, jref, out in ((a1, "BYP1", "J211", "OUT 1"), (a2, "BYP2", "J212", "OUT 2")):
        b = a["b"]; s.L(b, (b[0], b[1] - 0.6)); s.T((b[0], b[1] - 0.95), f"{nm}  (J1-b{6 if nm == 'BYP1' else 8})", size=FS - 1.3)
        com = (xk, a["a"][1]); s.L(com, (xk + 2.6, com[1])); s.bnc((xk + 2.9, com[1]), f"{jref}\n{out}", loc="right")
    # BYP and KBY from J1 drawn as named stubs
    for net in ("BYP1", "BYP2"):
        q = p[net]; s.L(q, (q[0] + 0.8, q[1])); s.T((q[0] + 0.9, q[1]), f"→ K201 ({net})", size=FS - 1.4, ha="left")
    kby = p["KBY"]; s.L(kby, (kby[0] + 0.8, kby[1])); s.T((kby[0] + 0.9, kby[1]), "→ KBY", size=FS - 1.4, ha="left")
    # coil block
    cx, cy = 26.0, 8.6
    s.coil((cx, cy + 2.2), (cx, cy), "K201 COIL"); s.rail((cx, cy + 2.2), "GND"); s.L((cx, cy), (cx, cy - 0.8)); s.T((cx, cy - 1.1), "KBY (J1-b9, −12 V URLY)", size=FS - 1.2)
    s.L((cx, cy + 0.4), (cx + 1.4, cy + 0.4)); s.D((cx + 1.4, cy + 0.4), (cx + 1.4, cy + 2.2), None); s.rail((cx + 1.4, cy + 2.2), "GND")
    s.T((cx + 1.8, cy + 1.3), "D210\n1N4148", size=FS - 1.4, ha="left")
    s.L((cx, cy + 0.4), (cx - 1.4, cy + 0.4)); s.C((cx - 1.4, cy + 0.4), (cx - 1.4, cy + 2.2), None); s.rail((cx - 1.4, cy + 2.2), "GND"); s.T((cx - 1.8, cy + 1.3), "C231\n0.1", size=FS - 1.4, ha="right")
    s.dot((cx, cy + 0.4))
    s.T((cx, cy - 2.2), "ENERGIZED WHENEVER THE INSTRUMENT IS ON → AMPLIFIER ON THE JACKS.\nRELEASED (OFF) → OUT 1 / OUT 2 JACKS TO BYP1 / BYP2.  BP-01 ROUTES\nSLOT 1 BYP1 TO THE FE-01 BYPASS PATH; EVERY OTHER BYP PIN IS 51 Ω.", size=FS - 1.4)
    # bias sense
    bx, by = 33.0, 14.0
    s.T((bx + 3.5, by + 1.4), "BIAS SENSE (KEEPS RF OFF THE SENSE WIRING)", size=FS - 0.8)
    for k, (node, r, rv, net, jack) in enumerate((("EO1", "R240", "10K", "SEO1", "J230"), ("K1", "R241", "1K", "SK1", "J231"),
                                                 ("EO2", "R242", "10K", "SEO2", "J232"), ("K2", "R243", "1K", "SK2", "J233"))):
        y = by - k * 1.4
        s.T((bx - 0.2, y), node, size=FS - 1, ha="right"); s.R((bx, y), (bx + 2.2, y), f"{r}  {rv}", loc="top")
        s.L((bx + 2.2, y), (bx + 3.6, y)); s.dot((bx + 2.9, y))
        s.T((bx + 3.7, y), f"{net} → J1", size=FS - 1.3, ha="left")
        s.L((bx + 2.9, y), (bx + 2.9, y - 0.5)); s.add(elm.Dot(radius=0.1, open=True).at((bx + 2.9, y - 0.6)))
        s.T((bx + 6.4, y - 0.3), f"{jack} REAR TIP JACK", size=FS - 1.6, ha="left")
    s.T((bx + 3.5, by - 6.4), "EO-K = 13.6 V → 62 mA (REF);  12.2 V ACROSS 270 Ω → 45 mA (OPT)", size=FS - 1.3)
    s.notes(1.4, 6.2, NOTES + ["6. 2N3866 CASE = COLLECTOR = GND: THE OPT BOYD 578305B SNAP-ON SINKS ARE AT CARD GROUND (8 HP SLOT).  REF: CLAMP (DESIGN OPEN).",
                               "7. REFERENCE DESIGNATORS = E.4 OUTPUT PAIR 1 (2xx).  TEST POINTS TP201-TP206: VM1, EO1, K1, EO2, K2, GND.  REAR BOND MH201 / MH202."], size=5.4)
    s.save(path)


def slot(s, x, y, n, byp1_src, flip_label=False):
    """One DA-02 slot connector on BP-01 (female type 2C) with the backplane parts that belong to the slot."""
    rows = [("a1-c2", "VMO"), ("b4", "BUS"), ("b6", "BYP1"), ("b8", "BYP2"), ("b9", "KBY"), ("a10-b11", "SENSE")]
    p = conn(s, x, y, f"P{n}", rows, side="left", w=3.0, title=f"SLOT {n}  P{n}  (DA-02)")
    s.T((x + 1.5, y - 4.4), "OTHER PINS GND", size=FS - 1.8)
    return p


def m2(path):
    s = Sheet(56, 34, "AMC21M-E4M-SCH", 2, 3, "AMC-21M REV E.4-M (MODULAR) — SCHEMATIC DIAGRAM", "SHEET M2: BP-01 BACKPLANE WITH THE PA-01 PREAMPLIFIER", SRC)
    s.T((28, 33.0), "SHEET M2  —  BP-01 BACKPLANE:  PA-01 PREAMPLIFIER ON THE BACKPLANE (TMC A10735-6),  12 Ω SPLIT DISTRIBUTION,  FOUR DA-02 SLOTS AT 8 HP PITCH,  BYPASS ROUTING", size=8)
    # FE-01 slot
    rows = [("b4", "FE OUT"), ("b6", "BYPASS"), ("1-2", "URLY/VLOG"), ("9-13", "KC1-7,CLS,OVS")]
    pf = conn(s, 1.2, 29.0, "P5", rows, side="right", w=3.4, title="P5  FE-01 SLOT")
    y0 = 21.0
    fe = pf["FE OUT"]; s.L(fe, (fe[0] + 1.2, fe[1]), (fe[0] + 1.2, y0), (5.2, y0)); s.T((5.0, y0 + 0.35), "PIN", size=FS - 1)
    s.L((5.2, y0), (5.2, y0 - 2.6)); s.T((5.2, y0 - 2.95), "TEST IN: REAR BNC VIA\nCOAX PIGTAIL (E.4 J2 ROLE)", size=FS - 1.5)
    pout, pp = C.preamp(s, 5.2, y0, stopper_note="R115 / R116: OPT 47Ω, REF 0Ω LINK", r112="R112\n220")
    C.preamp_supply(s, 7.4, 31.2)
    byp = pf["BYPASS"]; s.L(byp, (byp[0] + 0.3, byp[1]), (byp[0] + 0.3, 32.2), (xa_bypass := 47.5, 32.2)); s.T((26.0, 32.5), "BYPASS LINE: FE-01 BYPASS (E.4 K705 / JP702 PATH) → SLOT 1 BYP1", size=FS - 1.0)
    # distribution
    dist = (pout[0] + 1.6, pout[1]); s.L(pout, dist); s.dot(dist); s.T((dist[0], dist[1] + 0.4), "DIST", size=FS - 1)
    s.R(dist, (dist[0], dist[1] - 2.4), "R192\n100K", loc="top"); s.gnd((dist[0], dist[1] - 2.4))
    xa = dist[0] + 1.4; s.L(dist, (xa, dist[1])); s.dot((xa, dist[1]))
    s.R((xa, dist[1]), (xa, dist[1] + 3.0), "R190\n12  1W", loc="top"); s.R((xa, dist[1]), (xa, dist[1] - 3.0), "R191\n12  1W", loc="top")
    ya, yb = 27.0, 13.0
    s.L((xa, dist[1] + 3.0), (xa, ya)); s.L((xa, dist[1] - 3.0), (xa, yb))
    s.T((xa + 0.5, ya + 0.35), "HALF LINE A — 50 Ω MICROSTRIP, 2 × 40.64 mm (8 HP)", size=FS - 1.2, ha="left")
    s.T((xa + 0.5, yb + 0.35), "HALF LINE B — EQUAL LENGTH ±1 mm", size=FS - 1.2, ha="left")
    xs = [xa + 9.0, xa + 17.0]
    for half, yy, ns in (("A", ya, (2, 1)), ("B", yb, (3, 4))):
        s.L((xa, yy), (xs[1] + 1.0, yy))
        for k, n in enumerate(ns):
            x = xs[k]; s.dot((x, yy)); s.L((x, yy), (x, yy - 1.0))
            sx = x + 1.6
            p = slot(s, sx, yy + 1.3 - 0.0 if False else yy - 1.0 + 0.4 + 0.62 * 1, n, None)
            s.L((x, yy - 1.0), (x, p["BUS"][1]), p["BUS"])
            # dummy-load option at the slot
            s.C((x, yy), (x - 1.6, yy - 0.0), None) if False else None
            s.T((x - 0.4, yy - 1.6), f"DUMMY *\nC 2.2u + 698\n∥ 8.2p", size=FS - 1.8, ha="right")
            # BYP terminations
            for net in ("BYP1", "BYP2"):
                q = p[net]
                if n == 1 and net == "BYP1":
                    s.L(q, (q[0] - 0.4, q[1]), (q[0] - 0.4, q[1] + 0.25)); s.L((q[0] - 0.4, q[1] + 0.25), (q[0] - 0.4, 32.2) if False else (q[0] - 0.4, q[1] + 0.25))
                    s.L((q[0] - 0.4, q[1]), (q[0] - 0.4, 32.2), (47.5, 32.2)); s.T((q[0] - 0.5, q[1] - 0.3), "BYPASS LINE", size=FS - 1.8, ha="right")
                    s.L((49.0, 32.2), (49.0, q[1] + 0.0)) if False else None
                else:
                    s.L(q, (q[0] - 0.4, q[1])); s.T((q[0] - 0.5, q[1]), "51 Ω → GND", size=FS - 1.6, ha="right")
            for net, lab in (("VMO", "VM"), ("KBY", "URLY"), ("SENSE", "BIAS METER (TBD)")):
                q = p[net]; s.L(q, (q[0] - 0.4, q[1])); s.T((q[0] - 0.5, q[1]), lab, size=FS - 1.6, ha="right")
    s.T((44.0, 8.2), "SLOT ORDER FROM DIST:  A: SLOT 2 (NEAR), SLOT 1 (FAR);  B: SLOT 3 (NEAR), SLOT 4 (FAR).\n"
        "4 OUTPUTS: SLOTS 1 + 3 WITH DUMMY LOADS AT 2 + 4;  2 OUTPUTS: SLOT 1 + DUMMY AT 3.\n"
        "PA-01 GROUND IS THE BACKPLANE PLANE (NO MEZZANINE).  STITCHING VIAS BETWEEN ALL RF PINS.", size=FS - 1.3)
    rows = [("1-2", "VLOG,URLY"), ("8", "KC1-KC7"), ("9-13", "OVS,MUTE,GATE,RST,LED")]
    conn(s, 1.2, 12.0, "P6", rows, side="right", w=4.2, title="P6  CTRL-01 SLOT")
    s.T((3.3, 9.0), "PSU-01 HARNESS: VM, VLOG, URLY, GND\nFP-01 HARNESS: PANEL TOGGLES, LEDs\n(DC ONLY — NO RF ON PANEL WIRING)", size=FS - 1.4)
    s.notes(1.4, 6.2, NOTES + ["6. PREAMPLIFIER PARTS AND VALUES AS E.4 SHEET 2, EXCEPT R112 = 220 Ω AND R115 / R116 = 47 Ω IN THE OPT ASSEMBLY (STABILITY CAMPAIGN)."], size=5.4)
    s.save(path)


def m1(path):
    s = Sheet(48, 34, "AMC21M-E4M-SCH", 1, 3, "AMC-21M REV E.4-M (MODULAR) — SCHEMATIC DIAGRAM", "SHEET M1: INTERCONNECTION DIAGRAM", SRC)
    s.T((24, 33.0), "SHEET M1  —  INTERCONNECTION DIAGRAM:  MODULES, BACKPLANE CONNECTORS, RF PATHS AND SUPPLIES (3U, 84 HP, REAR-LOADING CARDS)", size=8)

    def blk(x0, y0, x1, y1, name, lines):
        s.box(x0, y0, x1, y1, ls="-", lw=1.0)
        s.T(((x0 + x1) / 2, y1 - 0.5), name, size=FS + 0.4)
        s.T(((x0 + x1) / 2, (y0 + y1) / 2 - 0.4), lines, size=FS - 0.2)
    # backplane bus
    s.box(4.0, 13.8, 44.0, 16.0, ls="-", lw=1.4)
    s.T((24.0, 14.9), "BP-01 BACKPLANE  (WITH PA-01 PREAMPLIFIER, DIST, R190 / R191, HALF LINES A / B, BYPASS ROUTING, 51 Ω TERMINATIONS)  —  SHEET M2", size=FS)
    blk(4.0, 20.0, 11.0, 30.0, "FE-01", "ANT A / B SELECT  K701\nPOWER-OFF BYPASS  K705\nDISCONNECT  K707\n10 dB PAD  K702,  CLAMPS\nAM STOP K703,  HP K704\nFM-REJECT LOW-PASS\n\nCIRCUIT: E.4 SHEET 1\n6 HP")
    blk(12.5, 20.0, 18.0, 30.0, "DA-02 #2", "SLOT 2\nOUT 3, OUT 4\n\nSHEET M3\n8 HP")
    blk(19.5, 20.0, 25.0, 30.0, "DA-02 #1", "SLOT 1\nOUT 1, OUT 2\nBYP1 = FE BYPASS\n\nSHEET M3\n8 HP")
    blk(26.5, 20.0, 32.0, 30.0, "DA-02 #3", "SLOT 3\nOUT 5, OUT 6\n\nSHEET M3\n8 HP")
    blk(33.5, 20.0, 39.0, 30.0, "DA-02 #4", "SLOT 4\nOUT 7, OUT 8\n\nSHEET M3\n8 HP")
    blk(40.5, 20.0, 46.0, 30.0, "CTRL-01", "PROTECTION LOGIC\nOVERLOAD / LATCH\nUNDERVOLTAGE, MUTE\nK707 DRIVE\nLED DRIVERS\n\nCIRCUIT: E.4 SHEET 4\n6 HP")
    for x, lab in ((7.5, "P5: FE OUT b4, BYPASS b6,\nKC1-KC7, CLS, OVS, URLY"), (15.25, "P2"), (22.25, "P1"), (29.25, "P3"), (36.25, "P4"), (43.25, "P6")):
        s.L((x, 20.0), (x, 16.0), lw=1.4); s.T((x + 0.2, 18.0), lab, size=FS - 1.5, ha="left")
    s.T((24.0, 18.6), "DA SLOTS: VMO a1-c2,  BUS b4,  BYP1 b6,  BYP2 b8,  KBY b9,  SENSE a10-b11", size=FS - 1.2)
    # rear-panel jacks
    for x, lab in ((7.5, "ANT A  ANT B\n(BNC, FE-01 PLATE)"), (15.25, "OUT 3  OUT 4"), (22.25, "OUT 1  OUT 2"), (29.25, "OUT 5  OUT 6"), (36.25, "OUT 7  OUT 8"), (43.25, "MUTE (J10)")):
        s.L((x, 30.0), (x, 31.0)); s.bnc((x, 31.3), "", loc="top"); s.T((x, 32.2), lab, size=FS - 1.4)
    for x in (15.25, 22.25, 29.25, 36.25):
        s.add(elm.Arrow(headwidth=0.25, headlength=0.3).endpoints((x - 0.8, 16.0), (x - 0.8, 20.0)))
    s.add(elm.Arrow(headwidth=0.25, headlength=0.3).endpoints((6.7, 20.0), (6.7, 16.0)))
    s.T((24.0, 19.2) if False else (24.0, 17.2), "", size=1)
    s.T((24.0, 19.2), "RF: ANT → FE-01 → P5 b4 → PA-01 (ON BP-01) → DIST → R190 / R191 → HALF LINES → BUS b4 OF EACH DA-02 → 2 OUTPUTS PER CARD", size=FS - 1.0)
    # PSU and front panel
    blk(4.0, 6.4, 15.0, 12.6, "PSU-01  (SEGREGATED, EARTHED PARTITION)", "IEC INLET + FUSE, POWER SWITCH (FRONT),\nT601 TOROID, BRIDGE, C601 / C602, F602,\nQ601 TIP127 ON EXTERNAL HEATSINK,\nU601 LM337, Q602 CROWBAR, U602 L7912\n\nCIRCUIT: E.4 SHEET 3")
    s.L((9.5, 12.6), (9.5, 13.8), lw=1.4); s.T((9.7, 13.2), "VM, VLOG, URLY, GND (HARNESS)", size=FS - 1.4, ha="left")
    blk(17.0, 6.4, 31.0, 12.6, "FP-01  FRONT PANEL  (DC ONLY)", "POWER SWITCH (MAINS, BOOTED, SEE SAFETY DOC.)\nANT B / ATTEN / AM / HP TOGGLES → KC1-KC4\nFILTER ROTARY (GRAYHILL 71B30) VIA DC LOGIC\nRESET PUSH-BUTTON,  PANEL LEDs (COMMANDED STATE)\nFUSE / SPARE HOLDERS (F602)")
    s.L((24.0, 12.6), (24.0, 13.8), lw=1.4); s.T((24.2, 13.2), "PANEL HARNESS TO BP-01", size=FS - 1.4, ha="left")
    s.T((38.0, 11.2), "NO RF ON THE FRONT-PANEL WIRING.\nNO HOT SWAPPING: SWITCH OFF BEFORE\nINSERTING OR REMOVING CARDS.\nRECEIVE ONLY: NOT A T/R SWITCH.", size=FS - 1.0)
    s.notes(1.4, 5.0, NOTES[3:] + ["6. FE-01, CTRL-01, PSU-01: E.4 CIRCUITS (AMC21-E4-SCH SHEETS 1, 4, 3) REPARTITIONED; THEIR MODULE SCHEMATICS ARE NOT YET DRAWN."], size=5.4)
    s.save(path)


if __name__ == "__main__":
    m1("/tmp/m1.png"); m2("/tmp/m2.png"); m3("/tmp/m3.png")
