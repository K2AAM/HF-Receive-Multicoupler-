"""AMC-21 rev E.4 (MONOLITHIC) - old-style schematic set, 4 sheets. Drafted from the design tables hardware/amc21/design_e4.py and
design_e4_fe.py (branch amc21-revE4, commit 5dfbdac content as carried on amc21-revE4-M). Drafting only: no circuit change."""
from oldstyle import Sheet as _Sheet, FS
import circuits as _C
ASSY = None           # set by build_rc2a.py / build_rc2c.py: "REF" or "OPT"
REV = "rc2a"          # build_rc2c.py sets "rc2c" (and rebuilds BANNER)
BANNER = {"REF": "REF ASSEMBLY  —  TMC CONTROL, −27 V, 62 mA PER FOLLOWER.  R112 = 220 Ω;  R115 / R116 = 0 Ω LINKS.",
          "OPT": "OPT ASSEMBLY  —  INITIAL PROTOTYPE, −24 V, 45 mA PER FOLLOWER.  R112 = 220 Ω;  R115 / R116 = 22 Ω."}


def Sheet(W, H, dwg, sheet, of, title, subtitle, source):
    if not ASSY: return _Sheet(W, H, dwg, sheet, of, title, subtitle, source)
    s = _Sheet(W, H, f"{dwg}-{ASSY}  {REV}", sheet, of, title.replace("REV E.4 (MONOLITHIC)", f"REV E.4 {REV} — {ASSY}"), subtitle, source)
    s.T((1.6, 1.25), BANNER[ASSY], size=10, ha="left")
    return s

SRC = "hardware/amc21/design_e4.py, design_e4_fe.py"
NOTES = ["1. RESISTANCE IN OHMS, 1/4 W, UNLESS OTHERWISE NOTED.  CAPACITANCE AS MARKED (p = pF, n = nF, u = µF).",
         "2. RELAY CONTACTS ARE SHOWN DE-ENERGIZED (INSTRUMENT SWITCHED OFF).",
         "3. GND = CHASSIS = THE MOST POSITIVE POINT.  ALL SUPPLY RAILS ARE NEGATIVE (TMC CONVENTION).",
         "4. *  = OPTION POSITION, NOT FITTED IN THE REFERENCE (REF) ASSEMBLY.  OPT = 24 V OPTIMIZED ASSEMBLY VALUE.",  # replaced per assembly below
         "5. SIMULATED DESIGN.  NOT BUILT, NOT MEASURED.  NOT FOR FABRICATION."]


def relay_pair(s, x_in, x_out, y, byp_y, name, lab):
    """Bypass-type relay: input pole (common at x_in) and output pole (common at x_out). Returns (NO_in, NO_out) points."""
    a = s.sw((x_in, y), "right", flip=False)            # b (NC) upper, c (NO) lower
    o = s.sw((x_out, y), "left", flip=True)             # b (NC) upper, c (NO) lower
    bi, bo = (a["b"][0], a["b"][1]), (o["b"][0], o["b"][1])
    s.L(bi, (bi[0], byp_y), (bo[0], byp_y), bo)
    s.T(((bi[0] + bo[0]) / 2, byp_y + 0.3), f"{name}  (BYPASS)", size=FS - 0.6)
    s.L((x_in + 0.5, y + 0.25), (x_in + 0.5, y + 1.0), (x_out - 0.5, y + 1.0), (x_out - 0.5, y + 0.25), ls="--", lw=0.5)
    if lab:
        s.T(((x_in + x_out) / 2, y + 1.4), lab, size=FS - 0.3)
    return (a["c"][0], a["c"][1]), (o["c"][0], o["c"][1])


def sheet1(path):
    s = Sheet(44, 34, "AMC21-E4-SCH", 1, 4, "AMC-21 REV E.4 (MONOLITHIC) — SCHEMATIC DIAGRAM", "SHEET 1: ANTENNA INPUTS, PROTECTION, FILTERS (FRONT END)", SRC)
    s.T((22, 33.0), "SHEET 1  —  FRONT END:  ANT A / B SELECT,  POWER-OFF BYPASS SOURCE,  ANTENNA DISCONNECT,  10 dB PAD,  CLAMPS,  AM STOP,  2 MHz HIGH-PASS,  FM-REJECT LOW-PASS", size=8)
    # --- antenna inputs
    s.bnc((2.6, 29), "J1\nANT A"); s.L((2.88, 29), (6.8, 29)); s.dot((4.5, 29))
    s.GDT((4.5, 29), (4.5, 27.4), "GDT701\n90V", loc="bottom"); s.gnd((4.5, 27.4))
    s.bnc((2.6, 23), "J8\nANT B"); s.L((2.88, 23), (6.4, 23)); s.dot((4.5, 23)); s.dot((5.5, 23))
    s.GDT((4.5, 23), (4.5, 21.4), "GDT702\n90V", loc="bottom"); s.gnd((4.5, 21.4))
    k1 = s.sw((8.5, 26), "left", flip=True)
    s.L((6.8, 29), (6.8, 21.2)); s.dot((6.8, k1["b"][1]))
    s.L((6.8, k1["b"][1]), (k1["b"][0], k1["b"][1]))
    s.L((6.4, 23), (6.4, k1["c"][1]), (k1["c"][0], k1["c"][1]))
    k1b = s.sw((8.5, 21.6), "left", flip=False)        # b (NC) lower = ANT B, c (NO) upper = ANT A
    s.L((5.5, 23), (5.5, k1b["b"][1]), (k1b["b"][0], k1b["b"][1]))
    s.L((6.8, 21.2), (6.8, k1b["c"][1])); s.L((6.8, k1b["c"][1]), (k1b["c"][0], k1b["c"][1]))
    s.L((8.05, 25.8), (8.05, 21.9), ls="--", lw=0.5); s.T((8.9, 23.8), "K701", size=FS)
    s.T((8.3, 27.0), "K701A", size=FS - 0.6); s.T((8.3, 20.5), "K701B", size=FS - 0.6)
    s.L((8.5, 21.6), (11.0, 21.6)); s.dot((10.1, 21.6))
    s.R((10.1, 21.6), (10.1, 19.4), "R714\n100", loc="top"); s.R((11.0, 21.6), (11.0, 19.4), "R738\n100", loc="bottom")
    s.L((10.1, 19.4), (11.0, 19.4)); s.gnd((10.55, 19.4)); s.T((10.55, 18.0), "1 W.  TERMINATES THE\nUNSELECTED ANTENNA", size=FS - 1)
    # --- K705 power-off bypass source
    s.L((8.5, 26), (11.0, 26)); s.T((9.7, 26.35), "INA", size=FS - 1)
    k5 = s.sw((11.0, 26), "right", flip=False)
    s.T((11.5, 25.0), "K705A", size=FS - 0.6)
    bya = (k5["b"][0], k5["b"][1])
    s.L(bya, (bya[0], 28.6), (14.0, 28.6)); s.T((12.9, 28.95), "BYPA", size=FS - 1)
    for i, x in enumerate((14.0, 14.8, 15.6)):
        s.add(__import__("schemdraw").elements.Dot(radius=0.1, open=True).at((x, 28.6)))
        s.T((x, 28.15), str(i + 1), size=FS - 1.5)
    s.L((14.8, 28.7), (14.8, 30.4)); s.offsheet((14.8, 30.4), "BYPL  SH 2 K706", right=True)
    s.L((15.6, 28.5), (15.6, 27.6)); s.gnd((15.6, 27.6))
    s.L((14.8, 28.95), (15.6, 28.95), lw=1.6)
    s.T((15.0, 31.3), "JP702  POWER-OFF BYPASS\n1-2 ON  /  2-3 OFF (SHOWN, DEFAULT)", size=FS - 0.8)
    # --- K707 double-break disconnect
    inb = (k5["c"][0], k5["c"][1]); s.L(inb, (16.5, inb[1])); s.T((14.2, inb[1] + 0.3), "INB", size=FS - 1)
    k7 = s.sw((16.5, inb[1]), "right", flip=True)        # flip: b (NC) lower -> tie to common; c (NO) upper
    s.L((k7["b"][0], k7["b"][1]), (k7["b"][0], k7["b"][1] - 0.35), (16.5, k7["b"][1] - 0.35), (16.5, inb[1]))
    inm = (k7["c"][0], k7["c"][1]); s.L(inm, (19.0, inm[1])); s.T((18.4, inm[1] + 0.3), "INM", size=FS - 1)
    k7b = s.sw((19.0, inm[1]), "right", flip=True)
    s.L((k7b["b"][0], k7b["b"][1]), (k7b["b"][0], k7b["b"][1] - 0.35), (19.0, k7b["b"][1] - 0.35), (19.0, inm[1]))
    s.L((16.95, inm[1] - 0.35), (19.45, inm[1] - 0.35), ls="--", lw=0.5)
    s.T((17.9, inm[1] + 1.55), "K707A    K707B\nANTENNA DISCONNECT (DOUBLE BREAK)\nCLOSED ONLY WHEN PERMITTED (SH 4)", size=FS - 0.8)
    y1 = k7b["c"][1]
    s.L((k7b["c"][0], y1), (21.5, y1)); s.T((20.8, y1 + 0.3), "IN", size=FS - 1)
    # --- K702 10 dB pad
    ni, no = relay_pair(s, 21.5, 30.0, y1, 28.0, "BYP0", "K702  10 dB ATTENUATOR")
    yp = ni[1]
    s.L(ni, (23.0, yp)); s.dot((23.0, yp))
    s.R((23.0, yp), (23.0, yp - 2.4), "R715\n200", loc="top"); s.R((23.7, yp), (23.7, yp - 2.4), "R718\n180", loc="bottom")
    s.L((23.0, yp), (24.2, yp)); s.L((23.0, yp - 2.4), (23.7, yp - 2.4)); s.gnd((23.35, yp - 2.4))
    s.R((24.2, yp), (26.4, yp), "R716  160", loc="top"); s.L((24.2, yp), (24.2, yp - 0.9)); s.R((24.2, yp - 0.9), (26.4, yp - 0.9), "R723  130", loc="bottom"); s.L((26.4, yp), (26.4, yp - 0.9))
    s.dot((24.2, yp)); s.dot((26.4, yp))
    s.L((26.4, yp), (no[0], no[1]))
    s.R((27.0, yp), (27.0, yp - 2.4), "R717\n200", loc="top"); s.R((27.7, yp), (27.7, yp - 2.4), "R739\n180", loc="bottom")
    s.dot((27.0, yp)); s.dot((27.7, yp)); s.L((27.0, yp - 2.4), (27.7, yp - 2.4)); s.gnd((27.35, yp - 2.4))
    s.T((25.3, yp - 3.4), "ALL 1 W METAL FILM", size=FS - 1)
    # --- clamps and overload sense
    fa = (30.0, y1); s.L(fa, (33.6, y1)); s.T((30.9, y1 + 0.3), "FA", size=FS - 0.5)
    xb, xa = 32.0, 33.6
    s.dot((xb, y1))
    ys = [y1, y1 - 1.5, y1 - 3.0, y1 - 4.5, y1 - 6.0]
    for k in range(4):
        s.D((xb, ys[k]), (xb, ys[k + 1]), f"D70{k + 5}", loc="top")       # string B: anode up (FA), cathode down to GND
        s.D((xa, ys[k + 1]), (xa, ys[k]), f"D70{k + 1}", loc="bottom")          # string A: anode down (CLS), cathode up (FA)
    s.gnd((xb, ys[4]))
    cls = (xa, ys[4]); s.dot(cls); s.T((xa - 0.45, ys[4] - 0.1), "CLS", size=FS - 1)
    s.R(cls, (xa, ys[4] - 2.0), "R727\n27", loc="top"); s.gnd((xa, ys[4] - 2.0))
    s.L(cls, (34.6, ys[4])); s.dot((34.6, ys[4]))
    s.D((34.6, ys[4]), (34.6, ys[4] - 2.0), "D720", loc="bottom"); s.gnd((34.6, ys[4] - 2.0))
    s.R((34.6, ys[4]), (37.0, ys[4]), "R728  10K", loc="top"); s.dot((37.0, ys[4]))
    s.C((37.0, ys[4]), (37.0, ys[4] - 2.0), "C730\n47n", loc="bottom"); s.gnd((37.0, ys[4] - 2.0))
    s.L((37.0, ys[4]), (38.0, ys[4])); s.offsheet((38.0, ys[4]), "OVS  SH 4 U801", right=True)
    s.T((33.0, ys[4] + 7.4), "DIODE CLAMPS 1N4148\n(STRING A RETURNS THROUGH R727:\nOVERLOAD SENSE)", size=FS - 0.8)
    # --- route FA down to row 2
    s.L((33.6, y1), (40.5, y1), (40.5, 15.6), (2.4, 15.6), (2.4, 12.0), (4.0, 12.0))
    # --- K703 AM band-stop
    yr = 12.0
    ni, no = relay_pair(s, 4.0, 14.0, yr, 14.4, "BYP1", "")
    s.T((9.0, 8.2), "K703  AM BROADCAST BAND-STOP", size=FS - 0.3)
    y2 = ni[1]
    s.L(ni, (5.6, y2)); s.dot((5.6, y2))
    s.Lx((5.6, y2), (7.8, y2), "L704  15µH", loc="top"); s.L((5.6, y2), (5.6, y2 - 1.0)); s.C((5.6, y2 - 1.0), (7.8, y2 - 1.0), "C708 3300p", loc="bottom"); s.L((7.8, y2), (7.8, y2 - 1.0))
    s.dot((7.8, y2)); s.L((7.8, y2), (8.9, y2)); s.dot((8.9, y2)); s.T((8.5, y2 + 0.3), "S1", size=FS - 1)
    s.Lx((8.9, y2), (8.9, y2 - 2.0), "L705\n4.7µH", loc="bottom"); s.C((8.9, y2 - 2.0), (8.9, y2 - 3.6), "C709\n5600p", loc="bottom"); s.gnd((8.9, y2 - 3.6))
    s.L((8.9, y2), (10.0, y2)); s.dot((10.0, y2))
    s.Lx((10.0, y2), (12.2, y2), "L706  10µH", loc="top"); s.L((10.0, y2), (10.0, y2 - 1.0)); s.C((10.0, y2 - 1.0), (12.2, y2 - 1.0), "C710 1500p", loc="bottom"); s.L((12.2, y2), (12.2, y2 - 1.0))
    s.dot((12.2, y2)); s.L((12.2, y2), no)
    # --- K704 2 MHz high-pass
    s.L((14.0, yr), (15.6, yr)); s.T((14.8, yr + 0.3), "FC", size=FS - 0.5)
    ni, no = relay_pair(s, 15.6, 26.6, yr, 14.4, "BYP2", "")
    s.T((21.1, 8.2), "K704  2 MHz HIGH-PASS", size=FS - 0.3)
    s.L(ni, (17.0, y2)); s.C((17.0, y2), (19.0, y2), "C711 1500p", loc="top"); s.dot((19.0, y2))
    s.Lx((19.0, y2), (19.0, y2 - 2.2), "L707\n3.3µH", loc="bottom"); s.gnd((19.0, y2 - 2.2))
    s.C((19.0, y2), (21.4, y2), "C712 910p", loc="top"); s.dot((21.4, y2))
    s.Lx((21.4, y2), (21.4, y2 - 2.2), "L708\n3.3µH", loc="bottom"); s.gnd((21.4, y2 - 2.2))
    s.C((21.4, y2), (23.6, y2), "C713 1500p", loc="top"); s.L((23.6, y2), no)
    s.T((14.8, 6.9), "L704-L708: MICROMETALS T50-1 TOROIDS, TRIMMED ON THE VNA", size=FS - 1)
    # --- fixed low-pass / FM reject
    s.L((26.6, yr), (28.0, yr)); s.T((27.2, yr + 0.3), "FB", size=FS - 0.5); s.dot((28.0, yr))
    s.C((28.0, yr), (28.0, yr - 2.0), "C704\n43p", loc="bottom"); s.gnd((28.0, yr - 2.0))
    s.Lx((28.0, yr), (30.2, yr), "L701 220nH", loc="top"); s.dot((30.2, yr))
    s.C((30.2, yr), (30.2, yr - 2.0), "C705\n100p", loc="bottom"); s.gnd((30.2, yr - 2.0))
    s.Lx((30.2, yr), (32.4, yr), "L702 270nH", loc="top"); s.dot((32.4, yr))
    s.C((32.4, yr), (32.4, yr - 2.0), "C706\n100p", loc="bottom"); s.gnd((32.4, yr - 2.0))
    s.Lx((32.4, yr), (34.6, yr), "L703 220nH", loc="top"); s.dot((34.6, yr)); s.T((35.0, yr + 0.35), "FEOUT", size=FS - 1)
    s.C((34.6, yr), (34.6, yr - 1.8), "C707\n43p", loc="bottom"); s.R((34.6, yr - 1.8), (34.6, yr - 3.6), "R756\n22", loc="bottom"); s.gnd((34.6, yr - 3.6))
    s.T((31.3, yr - 4.6), "FIXED LOW-PASS (FM REJECT)", size=FS - 0.3)
    s.link((34.6, yr), (37.0, yr), "LK1", loc="top"); s.L((37.0, yr), (37.6, yr)); s.offsheet((37.6, yr), "PIN  SH 2 T101", right=True)
    # --- relay table and notes
    s.notes(1.4, 6.2, NOTES)
    tbl = ["RELAY  FUNCTION                                   COIL DRIVE (SHEET 4)",
           "K701   ANT A / ANT B SELECT  (A WHEN RELEASED)          KC1  PANEL TOGGLE",
           "K702   10 dB ATTENUATOR                                 KC2  PANEL TOGGLE",
           "K703   AM BAND-STOP                                     KC3  PANEL TOGGLE",
           "K704   2 MHz HIGH-PASS                                  KC4  PANEL TOGGLE",
           "K705   POWER-OFF BYPASS SOURCE (ENERGIZED WHEN ON)      URLY",
           "K706   OUT 1 BYPASS CHANGEOVER (SHEET 2)                URLY",
           "K707   ANTENNA DISCONNECT, DOUBLE BREAK                 KC7  PROTECTION LOGIC",
           "ALL RELAYS KEMET EC2-12NU, 12 V DPDT."]
    s.notes(17.6, 6.2, tbl[1:], title=tbl[0], mono=True, size=5.6)
    s.save(path)


def k706(s, p1, bypl_label="BYPL  (SH 1, JP702)"):
    """E.4 K706: OUT 1 changeover. Energized = P1 to J11; released = bypass line BYPL to J11; pole 1 terminates BYPL in R755 51 Ω
    while energized. Contacts shown de-energized."""
    x, y = p1
    c2 = (x + 2.4, y - 0.4)
    a2 = s.sw(c2, "left", flip=False)                         # c (NO) upper = P1, b (NC) lower = BYPL
    s.L(p1, a2["c"])
    c1 = (x + 2.4, y - 2.6)
    a1 = s.sw(c1, "left", flip=False)                         # pole 1: c (NO) upper = BT6, b (NC) lower = tied to common
    s.L(a1["b"], (a1["b"][0], a1["b"][1] - 0.3), (c1[0], a1["b"][1] - 0.3), c1)
    bt6 = (x + 0.6, a1["c"][1]); s.L(a1["c"], bt6); s.R(bt6, (bt6[0], bt6[1] - 2.0), "R755\n51", loc="top"); s.gnd((bt6[0], bt6[1] - 2.0))
    s.L(a2["b"], (a2["b"][0], a2["b"][1] - 0.45), (x + 3.2, a2["b"][1] - 0.45), (x + 3.2, c1[1])); s.dot((x + 3.2, c1[1]))
    s.L(c1, (x + 4.0, c1[1])); s.offsheet((x + 4.0, c1[1]), "BYPL  SH 1 JP702", right=True)
    s.L((x + 1.95, y - 0.6), (x + 1.95, y - 2.4), ls="--", lw=0.5); s.T((x + 1.95, y - 4.1), "K706\nOUT 1 CHANGEOVER\n(ENERGIZED WHEN ON)", size=FS - 1)
    s.L(c2, (x + 3.6, c2[1])); s.bnc((x + 3.9, c2[1]), "J11\nOUT 1", loc="right")


def sheet2(path):
    import circuits as C
    s = Sheet(52, 34, "AMC21-E4-SCH", 2, 4, "AMC-21 REV E.4 (MONOLITHIC) — SCHEMATIC DIAGRAM", "SHEET 2: PREAMPLIFIER, DISTRIBUTION LINE, OUTPUT PAIRS", SRC)
    s.T((26, 33.0), "SHEET 2  —  PREAMPLIFIER (TMC A10735-6),  12 Ω SPLIT DISTRIBUTION LINE,  FOUR OUTPUT PAIRS (TMC AX10055),  POWER-OFF BYPASS ON OUT 1", size=8)
    y0 = 21.0
    s.T((1.3, y0 + 0.35), "PIN  (FROM SH 1, LK1)", size=FS - 0.8, ha="left"); s.L((1.3, y0), (3.0, y0)); s.dot((2.2, y0))
    s.L((2.2, y0), (2.2, y0 + 2.2)); s.bnc((2.2, y0 + 2.5), "J2  PRE IN (TEST)", loc="left")
    pout, pp = C.preamp(s, 3.0, y0, stopper_note={"REF": "R115 / R116 = 0Ω LINKS (REF, AS TMC)", "OPT": "R115 / R116 = 47Ω MF (OPT, NOTE 7)" if REV == "rc2c" else "R115 / R116 = 22Ω MF (OPT, NOTE 7)"}.get(ASSY, "R115 / R116 = 0Ω LINKS (NOTE 7)"))
    C.preamp_supply(s, 3.0, 31.2)
    s.T((12.0, 6.6 + 1.0), "PREAMPLIFIER  —  TMC A10735-6 (50 Ω VERSION), FAITHFUL.  TEST LINKS LK2 / LK3,  TEST PORTS J2 / J3.\n"
        "OPTION POSITIONS NOT DRAWN: R111 (2nd T101 LOAD), R113-L113-C113 (Q101 BASE ABSORBER), R114-C114 (Q101 EMITTER SNUBBER),\n"
        "C120 / C121 22p MICA AT PIN.  ALL NOT FITTED.", size=FS - 1.1)
    # distribution
    s.L(pout, (pout[0], pout[1] + 1.4)); s.bnc((pout[0], pout[1] + 1.7), "J3 PRE OUT (TEST)", loc="top")
    dist = (pout[0] + 2.2, pout[1]); s.link(pout, dist, "LK3"); s.dot(dist); s.T((dist[0] + 0.1, dist[1] + 0.4), "DIST", size=FS - 1)
    s.R(dist, (dist[0], dist[1] - 2.4), "R192\n100K", loc="top"); s.gnd((dist[0], dist[1] - 2.4))
    xa = dist[0] + 1.4; s.L(dist, (xa, dist[1])); s.dot((xa, dist[1]))
    s.L((xa, dist[1]), (xa + 0.8, dist[1])); s.bnc((xa + 1.1, dist[1]), "J4\nBUS IN\n(TEST)", loc="bottom")
    busa_y, busb_y = 29.6, 10.2
    s.R((xa, dist[1]), (xa, dist[1] + 3.0), "R190\n12  1W", loc="top"); s.R((xa, dist[1]), (xa, dist[1] - 3.0), "R191\n12  1W", loc="top")
    s.L((xa, dist[1] + 3.0), (xa, busa_y), (36.0, busa_y)); s.T((xa + 0.6, busa_y + 0.35), "BUSA  (OUTPUTS 1-4)", size=FS - 0.8, ha="left")
    s.L((xa, dist[1] - 3.0), (xa, busb_y), (33.4, busb_y)); s.T((xa + 0.6, busb_y + 0.35), "BUSB  (OUTPUTS 5-8)", size=FS - 0.8, ha="left")
    for n, (bx, by, yb) in ((2, (31.0, 25.6, busa_y)), (3, (30.2, 7.6, busb_y)), (4, (33.4, 7.6, busb_y))):
        s.box(bx - 1.4, by - 1.1, bx + 1.4, by + 1.1, ls="-", lw=0.8)
        s.T((bx, by), f"OUTPUT PAIR {n}\nOUT {2*n-1} / OUT {2*n}\nREFS {n+1}xx", size=FS - 1.1)
        s.L((bx, yb), (bx, by + 1.1)); s.dot((bx, yb))
    s.T((31.0, 13.6), "PAIRS 2-4 ARE IDENTICAL TO PAIR 1:\nDESIGNATORS 3xx, 4xx, 5xx;  SUPPLY LINKS\nLK5-LK7;  OUT 3-8 GO STRAIGHT TO\nJ21, J22, J31, J32, J41, J42.\n4 OUTPUTS: FIT PAIRS 1 + 3;  2 OUTPUTS:\nPAIR 1 + DUMMY LOAD AT PAIR 3 (NOTE 8)", size=FS - 1.1)
    # pair 1
    s.link((36.0, busa_y), (37.6, busa_y), "L209 0Ω"); s.T((37.6, busa_y - 0.5), "BUS1", size=FS - 1)
    s.T((44.5, 32.75), "OUTPUT PAIR 1  (TMC AX10055)", size=FS)
    C.pair_supply(s, 38.6, 31.9, n=1, h=200)
    pts = C.out_pair(s, 37.6, busa_y, n=1, rail="VMO1")
    p2 = pts["P2"]; s.L(p2, (p2[0] + 1.0, p2[1])); s.bnc((p2[0] + 1.3, p2[1]), "J12\nOUT 2", loc="right")
    k706(s, pts["P1"])
    s.T((44.0, 8.2), "DUMMY LOAD OPTION FOR AN ABSENT PAIR n (NOT FITTED):\nC(n+1)15 2.2u FILM + R(n+1)15 698 TO GND,  C(n+1)16 8.2p,\nAT BUSn.  HF BYPASS C(n+1)19 .01 AT VMOn *", size=FS - 1.1)
    if ASSY:
        notes = NOTES[:3] + [f"4. *  = OPTION POSITION, NOT FITTED IN THIS ({ASSY}) ASSEMBLY.  VALUES SHOWN ARE THE {ASSY} VALUES ({REV} BOM).", NOTES[4],
                 "6. R112 (Q101 BASE STOPPER) = 220 Ω 1 % METAL FILM IN BOTH ASSEMBLIES.  NEVER A 0 Ω LINK AT CONSTRUCTION.",
                 "7. R115 / R116: " + ("0 Ω LINKS (TMC HAS NONE).  0 / 22 / 47 Ω ARE STABILITY-MATRIX OPTIONS." if ASSY == "REF" else
                                       ("47 Ω 1 % METAL FILM (INITIAL, CONSERVATIVE).  22 Ω IS THE CHARACTERISATION OPTION; 0 / 22 / 47 Ω MATRIX." if REV == "rc2c" else "22 Ω 1 % METAL FILM (INITIAL PROTOTYPE).  0 / 22 / 47 Ω ARE STABILITY-MATRIX OPTIONS.")),
                 "8. " + ("REF LEAVES D102-D104, D201-D502 AND THE 0.47u / 2.2u FILM POSITIONS EMPTY (MARKED *)." if ASSY == "REF" else
                          "OPT FITS D102-D104, D201-D502 (SOD-123, BOTTOM SIDE) AND THE 0.47u / 2.2u FILM CAPACITORS.")]
    else:
        notes = NOTES + ["6. R112: AS-BUILT DOCUMENT = 220 Ω FOR FIRST POWER-UP; THE E.4 BOM CURRENTLY LISTS A 0 Ω LINK (DISCREPANCY OPEN).",
                         "7. R115 / R116: 0 Ω IN E.4.  22 Ω IS SUGGESTED AS A STABILITY-MATRIX STEP (MODULAR STUDY); 47 Ω IN THE MODULAR DESIGN.",
                         "8. OPT ASSEMBLY FITS D102-D104, D201-D502, THE 0.47u / 2.2u FILM POSITIONS AND THE OPT VALUES SHOWN."]
    s.notes(1.4, 6.0, notes, size=5.6)
    s.save(path)



def regbox(s, x, y, name, part, w=2.4, h=1.4, pins=("IN", "OUT", "ADJ")):
    """Three-terminal regulator drawn as a box: IN at left, OUT at right, third pin at the bottom centre. Returns the pin points."""
    s.box(x, y - h / 2, x + w, y + h / 2, ls="-", lw=0.9)
    s.T((x + w / 2, y + 0.15), name, size=FS); s.T((x + w / 2, y - 0.3), part, size=FS - 1.2)
    s.T((x + 0.15, y + 0.45), pins[0], size=FS - 1.8, ha="left"); s.T((x + w - 0.15, y + 0.45), pins[1], size=FS - 1.8, ha="right")
    s.T((x + w / 2, y - h / 2 + 0.2), pins[2], size=FS - 1.8)
    return (x, y), (x + w, y), (x + w / 2, y - h / 2)


def sheet3(path):
    import schemdraw.elements as elm
    s = Sheet(48, 34, "AMC21-E4-SCH", 3, 4, "AMC-21 REV E.4 (MONOLITHIC) — SCHEMATIC DIAGRAM", "SHEET 3: POWER SUPPLY", SRC)
    s.T((24, 33.0), "SHEET 3  —  POWER SUPPLY:  BRIDGE,  TIP127 PRE-REGULATOR,  LM337 RF RAIL,  SCR CROWBAR,  L7912 LOGIC / RELAY RAIL", size=8)
    G, Y = 28.0, 20.0
    s.L((10.4, G), (46.4, G)); s.gnd((46.4, G)); s.T((28.0, G + 0.35), "GND  (CHASSIS, MOST POSITIVE)", size=FS - 0.6)
    # chassis wiring
    s.box(1.2, 14.6, 10.0, 31.2, ls="--", lw=0.6)
    s.T((5.6, 30.8), "CHASSIS WIRING — NOT ON THE BOARD", size=FS - 0.6)
    s.T((1.6, 29.6), "J-AC  IEC C14 INLET\nWITH FUSE DRAWER", size=FS - 1.0, ha="left")
    s.L((2.0, 28.2), (3.0, 28.2)); s.T((1.7, 28.2), "L", size=FS - 1)
    s.F((3.0, 28.2), (5.0, 28.2), "F1  T1A\n(PRIMARY, 250 V)", loc="top")
    s.L((5.0, 28.2), (5.6, 28.2)); s.add(elm.Switch().endpoints((5.6, 28.2), (7.0, 28.2)).label("S1  POWER (DP)", fontsize=FS - 1, loc="top"))
    s.L((2.0, 25.0), (5.6, 25.0)); s.T((1.7, 25.0), "N", size=FS - 1)
    s.add(elm.Switch().endpoints((5.6, 25.0), (7.0, 25.0)))
    s.L((6.3, 27.9), (6.3, 25.3), ls="--", lw=0.5)
    s.L((2.0, 23.4), (2.6, 23.4)); s.T((1.7, 23.4), "PE", size=FS - 1); s.gnd((2.6, 23.4), chassis=True)
    s.T((3.0, 22.3), "PE STUD M5 TO CHASSIS\n(SEE SAFETY DOCUMENT)", size=FS - 1.4, ha="left")
    s.add(elm.Switch().endpoints((7.0, 28.2), (7.0, 26.6)).label("TH1 *\n90°C", fontsize=FS - 1.2, loc="bottom"))
    t = s.place(lambda: elm.Transformer(t1=5, t2=5).theta(0), "p1", (7.8, 26.4), "T601", loc="top")
    s.L((7.0, 26.6), (7.0, 26.4), t["p1"]); s.L((7.0, 25.0), (7.4, 25.0), (7.4, t["p2"][1]), t["p2"])
    s.T((5.6, 17.2), "T601: 120 V : 28 VAC 2 A (REF) OR 24 VAC 2 A (OPT)\nFLOATING SECONDARY.  TH1 * = THERMOSTAT IF THE\nTRANSFORMER HAS NO INTERNAL CUT-OUT.  MAINS\nOPERATION NOT AUTHORIZED (SAFETY DOCUMENT).", size=FS - 1.5)
    ac1, ac2 = t["s1"], t["s2"]
    s.L(ac1, (11.0, ac1[1])); s.L(ac2, (11.0, ac2[1]))
    s.T((11.0, ac1[1] + 0.35), "J601-1 AC1", size=FS - 1.4, ha="left"); s.T((11.0, ac2[1] - 0.35), "J601-2 AC2", size=FS - 1.4, ha="left")
    acf = (14.0, ac1[1]); s.R((11.0, ac1[1]), acf, "F601  PTC\nRXEF250", loc="top")
    cx, cy, r = 16.2, 24.6, 1.5
    L_, R_, T_, B_ = (cx - r, cy), (cx + r, cy), (cx, cy + r), (cx, cy - r)
    s.L(acf, (L_[0], acf[1]), L_); s.L((11.0, ac2[1]), (R_[0], ac2[1]), R_)
    s.D(L_, T_, "D603", loc="top"); s.D(R_, T_, "D604", loc="bottom"); s.D(B_, L_, "D601", loc="bottom"); s.D(B_, R_, "D602", loc="top")
    for p in (L_, R_, T_, B_): s.dot(p)
    s.T((cx, cy), "1N5404\n×4", size=FS - 1.4)
    s.L(T_, (T_[0], G)); s.dot((T_[0], G)); s.T((T_[0] + 0.3, T_[1] + 0.8), "+", size=FS + 1)
    s.L(B_, (B_[0], Y)); s.T((B_[0] + 0.6, Y + 0.3), "RNEG", size=FS - 1)
    for k, (ref, val) in enumerate((("C601", "2200µ 63V"), ("C602", "2200µ 63V"))):
        x = 18.4 + 1.6 * k
        s.CP((x, G - 3.0), (x, Y + 2.0), f"{ref}\n{val}", loc="top"); s.L((x, G), (x, G - 3.0)); s.L((x, Y + 2.0), (x, Y)); s.dot((x, Y)); s.dot((x, G))
    s.R((21.6, G), (21.6, Y), "R606\n6.8K 1W\nBLEEDER", loc="bottom"); s.dot((21.6, G)); s.dot((21.6, Y))
    s.C((23.2, G), (23.2, Y), "C603\n0.1", loc="bottom"); s.dot((23.2, G)); s.dot((23.2, Y))
    s.L(B_, (B_[0], Y), (24.0, Y))
    rnf = (26.0, Y); s.F((24.0, Y), rnf, "F602  T1A", loc="bottom"); s.dot(rnf); s.T((rnf[0], Y - 0.45), "RNF", size=FS - 1)
    # TIP127
    q = s.place(lambda: elm.BjtPnp(circle=True).theta(-90).label("Q601\nTIP127", loc="right", fontsize=FS), "collector", (27.2, Y))
    s.L(rnf, (27.2, Y)); qe = q["emitter"]; preb = q["base"]
    s.T((27.9, Y - 1.5), "EXTERNAL HEATSINK, INSULATED\n(TAB = COLLECTOR = RNF)", size=FS - 1.6)
    pb = (preb[0], preb[1] + 1.0); s.L(preb, pb); s.dot(pb); s.T((pb[0] + 0.3, pb[1] + 0.3), "PREB", size=FS - 1.4, ha="left")
    s.L(pb, (pb[0] - 1.8, pb[1])); s.R((pb[0] - 1.8, pb[1]), (pb[0] - 1.8, Y), None); s.dot((pb[0] - 1.8, Y)); s.T((pb[0] - 2.3, (pb[1] + Y) / 2), "R604\n1K", size=FS - 0.6, ha="right")
    s.D((pb[0], pb[1] + 1.8), pb, None); s.T((pb[0] - 0.4, pb[1] + 0.9), "D610\n1N4148", size=FS - 1.4, ha="right")
    s.Z((pb[0], pb[1] + 1.8), (pb[0], G), None); s.T((pb[0] - 0.4, pb[1] + 3.0), "D608\n33V 1W", size=FS - 1.4, ha="right"); s.dot((pb[0], G))
    s.L(pb, (pb[0] + 1.2, pb[1])); s.C((pb[0] + 1.2, pb[1]), (pb[0] + 1.2, G), None); s.T((pb[0] + 1.6, pb[1] + 2.0), "C610\n0.1", size=FS - 1, ha="left"); s.dot((pb[0] + 1.2, G))
    pre = (30.4, Y); s.link((qe[0], Y), pre, None); s.T(((qe[0] + pre[0]) / 2, Y + 0.6), "R609 0Ω", size=FS - 1.4)
    s.dot(pre); s.T((pre[0] + 0.1, Y - 0.45), "PRE", size=FS - 1)
    s.C((pre[0] + 0.6, G), (pre[0] + 0.6, Y), None); s.dot((pre[0] + 0.6, Y)); s.dot((pre[0] + 0.6, G))
    s.CP((pre[0] + 1.5, G), (pre[0] + 1.5, Y), None); s.dot((pre[0] + 1.5, Y)); s.dot((pre[0] + 1.5, G))
    s.T((pre[0] + 1.05, G - 1.2), "C611 0.1\nC612 47µ", size=FS - 1.4)
    s.T((pre[0] - 3.0, 14.6), "Q603 * / LK8 *: NOT FITTED (LK8: NEVER FIT)", size=FS - 1.5)
    # LM337
    pin, pout, padj = regbox(s, 32.6, Y, "U601", "LM337")
    s.L(pre, pin)
    vreg = (36.6, Y); s.L(pout, vreg); s.dot(vreg); s.T((vreg[0] - 0.2, Y + 0.4), "VREG", size=FS - 1)
    adj = (padj[0], Y - 3.2); s.L(padj, adj); s.dot(adj)
    s.R(vreg, (vreg[0], adj[1]), None); s.L((vreg[0], adj[1]), adj); s.T((vreg[0] - 0.4, Y - 1.5), "R601\n120", size=FS - 1, ha="right")
    s.D((vreg[0] + 0.9, Y), (vreg[0] + 0.9, adj[1]), None); s.dot((vreg[0] + 0.9, Y)); s.L((vreg[0] + 0.9, adj[1]), (vreg[0], adj[1])); s.dot((vreg[0], adj[1]))
    s.T((vreg[0] + 1.3, Y - 1.6), "D606\n1N4148", size=FS - 1.4, ha="left")
    s.R(adj, (adj[0], adj[1] - 2.2), "R602\n" + (_C.V("2.2K", "2.0K") if REV == "rc2c" else "2.2K"), loc="top"); s.RV((adj[0], adj[1] - 2.2), (adj[0], adj[1] - 4.4), "RV601\n500  SET RAIL", loc="top"); s.gnd((adj[0], adj[1] - 4.4))
    s.L(adj, (adj[0] - 1.5, adj[1])); s.CP((adj[0] - 1.5, adj[1] - 2.0), (adj[0] - 1.5, adj[1]), None); s.gnd((adj[0] - 1.5, adj[1] - 2.0)); s.T((adj[0] - 1.9, adj[1] - 1.0), "C604\n10µ 50V", size=FS - 1.2, ha="right")
    s.L(pre, (pre[0], Y - 1.6)); s.D((pre[0], Y - 1.6), (vreg[0] - 0.5, Y - 1.6), "D605  1N4002", loc="bottom"); s.L((vreg[0] - 0.5, Y - 1.6), (vreg[0] - 0.5, Y)); s.dot((vreg[0] - 0.5, Y))
    s.T((33.8, Y + 1.25), "INSULATED: TAB = IN", size=FS - 1.8)
    # crowbar
    xs = 39.2; s.L(vreg, (40.4, Y))
    scr = s.place(lambda: elm.SCR().theta(-90), "start", (xs, G))
    s.L(scr["end"], (xs, Y)); s.dot((xs, Y)); s.dot((xs, G)); s.T((xs + 0.5, G - 0.9), "Q602\n2N6505", size=FS - 1.2, ha="left")
    sg = scr["gate"]; scg = (sg[0] - 0.9, sg[1]); s.L(sg, scg); s.dot(scg)
    s.R(scg, (scg[0], scg[1] + 1.8), None); s.T((scg[0] - 0.4, scg[1] + 0.9), "R607 47", size=FS - 1.4, ha="right")
    s.Z((scg[0], scg[1] + 1.8), (scg[0], G), None); s.T((scg[0] - 0.4, scg[1] + 2.9), "D609 30V", size=FS - 1.4, ha="right"); s.dot((scg[0], G))
    s.R(scg, (scg[0], Y), None); s.dot((scg[0], Y)); s.T((scg[0] - 0.4, (scg[1] + Y) / 2), "R608 330\n∥ C614 0.1", size=FS - 1.4, ha="right")
    s.CP((40.4, G), (40.4, Y), None); s.dot((40.4, G)); s.dot((40.4, Y)); s.T((40.8, G - 1.3), "C605\n100µ", size=FS - 1, ha="left")
    s.T((xs - 0.2, Y - 0.9), "CROWBAR: FIRES ABOVE ≈ 29.3-33.8 V", size=FS - 1.6)
    vm = (44.0, Y); s.Lx((40.4, Y), (42.6, Y), "L601  33µH" + ("  1A" if REV == "rc2c" else ""), loc="top"); s.L((42.6, Y), (46.6, Y)); s.dot((43.4, Y)); s.dot((44.6, Y))
    s.CP((43.4, G), (43.4, Y), None); s.dot((43.4, G)); s.T((43.0, G - 1.6), "C606 100µ\nC607 0.1", size=FS - 1.4, ha="right")
    s.LED((44.6, G), (44.6, G - 2.4), None); s.dot((44.6, G)); s.R((44.6, G - 2.4), (44.6, Y), None)
    s.T((45.0, G - 1.0), "D607\nPOWER", size=FS - 1.4, ha="left"); s.T((45.0, Y + 1.6), "R603\n3.3K", size=FS - 1.4, ha="left")
    s.T((46.7, Y), "VM", size=FS, ha="left"); s.T((45.2, Y - 0.9), "RF RAIL TO SH 2:\nLK2, LK4-LK7", size=FS - 1.4, ha="left")
    # logic / relay rail
    yl = 10.0
    xr = 38.0; s.L((xr, Y), (xr, Y)) 
    s.dot((37.9, Y)); s.L((37.9, Y), (37.9, 14.4)); s.R((37.9, 14.4), (37.9, 12.2), "R605\n56 5W", loc="top"); s.L((37.9, 12.2), (37.9, yl))
    vlin = (37.9, yl); s.dot(vlin); s.T((37.6, yl - 0.4), "VLIN", size=FS - 1.4, ha="right")
    s.C(vlin, (vlin[0], yl - 1.8), "C613\n0.1", loc="top"); s.gnd((vlin[0], yl - 1.8))
    p_in, p_out, p_g = regbox(s, 39.0, yl, "U602", "L7912", pins=("IN", "OUT", "GND"))
    s.L(vlin, p_in); s.L(p_g, (p_g[0], p_g[1] - 0.5)); s.gnd((p_g[0], p_g[1] - 0.5))
    vlog = (42.4, yl); s.L(p_out, (46.6, yl)); s.dot(vlog); s.dot((43.4, yl)); s.dot((44.4, yl))
    s.Z(vlog, (vlog[0], yl - 1.8), None); s.gnd((vlog[0], yl - 1.8)); s.T((vlog[0] - 0.3, yl - 2.5), "D611\n14V 5W", size=FS - 1.4)
    s.CP((43.4, yl - 1.8), (43.4, yl), None); s.gnd((43.4, yl - 1.8)); s.T((43.4, yl - 2.5), "C608\n10µ", size=FS - 1.4)
    s.C((44.4, yl), (44.4, yl - 1.8), None); s.gnd((44.4, yl - 1.8)); s.T((44.4, yl - 2.5), "C609\n0.1", size=FS - 1.4)
    s.T((46.7, yl), "VLOG", size=FS, ha="left"); s.T((45.3, yl + 0.8), "−12 V LOGIC / RELAY\nRAIL TO SH 4", size=FS - 1.4)
    s.T((40.2, yl + 1.25), "TAB = IN", size=FS - 1.8)
    s.notes(1.4, 13.0, ["RAIL           REF (28 VAC)       OPT (24 VAC)",
                        "RNEG (RAW)     ≈ −35 TO −40 V      LOWER",
                        "PRE            ≈ −32 V (PRE-REG)",
                        "VREG / VM      −27.0 V (RV601)     −24.0 V (RV601)",
                        "VLOG           −12 V               −12 V",
                        "KEEP RV601 AT OR BELOW 28.0 V: AT THE 29.4 V END OF",
                        "ITS RANGE THE CROWBAR MAY FIRE."], title="SUPPLY VOLTAGES (TO GND):", mono=True, size=5.6)
    s.notes(1.4, 8.4, NOTES, size=5.6)
    s.save(path)



def comp(s, inm, lab, note=None):
    """Comparator (TLV1702 half) placed by its INVERTING input point; + input 1.24 below. Returns (in-, in+, out)."""
    import schemdraw.elements as elm
    a = s.place(lambda: elm.Opamp(leads=True).theta(0), "in1", inm)
    s.T((a["in1"][0] + 1.4, a["in1"][1] - 0.62), lab, size=FS - 1.2)
    return a["in1"], a["in2"], a["out"]


def gflag(s, p):
    s.rail(p, "GND", up=True)


def sheet4(path):
    import schemdraw.elements as elm
    s = Sheet(52, 34, "AMC21-E4-SCH", 4, 4, "AMC-21 REV E.4 (MONOLITHIC) — SCHEMATIC DIAGRAM", "SHEET 4: PROTECTION LOGIC, MUTE, RELAY COILS, PANEL", SRC)
    s.T((26, 33.0), "SHEET 4  —  PROTECTION LOGIC (OVERLOAD / HOLD-LATCH / UNDERVOLTAGE / MUTE),  K707 DRIVER,  RELAY COILS,  FRONT-PANEL HEADER", size=8)
    # rails
    s.T((1.6, 31.0), "VLOG (SH 3)", size=FS - 0.6, ha="left"); s.L((1.6, 30.6), (2.6, 30.6)); s.dot((2.6, 30.6))
    s.R((2.6, 30.6), (5.0, 30.6), "R801  47", loc="top"); s.L((5.0, 30.6), (8.4, 30.6)); s.T((8.6, 30.6), "VLGF  (LOGIC −12 V)", size=FS - 0.6, ha="left")
    s.CP((6.0, 28.8), (6.0, 30.6), None); s.C((7.2, 30.6), (7.2, 28.8), None); s.dot((6.0, 30.6)); s.dot((7.2, 30.6)); s.gnd((6.0, 28.8)); s.gnd((7.2, 28.8))
    s.T((6.6, 28.2), "C836 10µ  C837 0.1", size=FS - 1.6)
    s.L((2.6, 30.6), (2.6, 27.4)); s.R((2.6, 27.4), (5.0, 27.4), "R802  4.7", loc="top"); s.L((5.0, 27.4), (8.4, 27.4)); s.T((8.6, 27.4), "URLY  (RELAY −12 V)", size=FS - 0.6, ha="left")
    s.CP((6.0, 25.6), (6.0, 27.4), None); s.C((7.2, 27.4), (7.2, 25.6), None); s.dot((6.0, 27.4)); s.dot((7.2, 27.4)); s.gnd((6.0, 25.6)); s.gnd((7.2, 25.6))
    s.T((6.6, 25.0), "C825 100µ  C828, C829 0.1", size=FS - 1.6)
    # reference
    vr = (3.4, 17.6); s.dot(vr); s.T((3.4, vr[1]), "VR25N\n−2.50 V", size=FS - 1.2, ha="right")
    s.Z(vr, (vr[0], vr[1] + 2.0), None); gflag(s, (vr[0], vr[1] + 2.0)); s.T((vr[0] + 0.5, vr[1] + 1.0), "U804 TL431\n(K = REF = GND)", size=FS - 1.4, ha="left")
    s.R(vr, (vr[0], vr[1] - 2.2), "R842\n2.2K", loc="top"); s.rail((vr[0], vr[1] - 2.2), "VLGF", up=False)
    # overload detector U801A
    im, ip, out = comp(s, (12.0, 24.6), "U801A")
    vtha = (10.6, im[1]); s.L(vtha, im); s.dot(vtha)
    s.R(vtha, (vtha[0], vtha[1] + 2.0), None); gflag(s, (vtha[0], vtha[1] + 2.0)); s.T((vtha[0] - 0.4, vtha[1] + 1.0), "R833\n820", size=FS - 1, ha="right")
    s.L(vr, (6.0, vr[1]), (6.0, vtha[1])); s.R((6.0, vtha[1]), vtha, "R830  47K", loc="top"); s.dot((6.0, vr[1]))
    s.T((8.3, vtha[1] - 0.7), "VTHA −43 mV", size=FS - 1.6)
    s.offsheet((5.6, ip[1] - 1.6), "OVS  FROM SH 1", right=False)
    ovsf = (10.6, ip[1]); s.L((5.6, ip[1] - 1.6), (7.6, ip[1] - 1.6)); s.R((7.6, ip[1] - 1.6), (9.8, ip[1] - 1.6), "R829 1K", loc="bottom")
    s.L((9.8, ip[1] - 1.6), (10.6, ip[1] - 1.6), ovsf, ip); s.dot(ovsf)
    s.C((9.8, ip[1] - 1.6), (9.8, ip[1] - 3.4), None); s.dot((9.8, ip[1] - 1.6)); s.gnd((9.8, ip[1] - 3.4)); s.T((9.4, ip[1] - 2.5), "C832\n1n", size=FS - 1.4, ha="right")
    tripn = (out[0] + 0.6, out[1]); s.L(out, tripn); s.dot(tripn); s.T((tripn[0] + 0.1, tripn[1] + 0.35), "TRIPN", size=FS - 1.2, ha="left")
    s.R(tripn, (tripn[0], tripn[1] + 2.4), None); gflag(s, (tripn[0], tripn[1] + 2.4)); s.T((tripn[0] + 0.4, tripn[1] + 1.2), "R835\n22K", size=FS - 1, ha="left")
    s.L(tripn, (tripn[0], ip[1] - 0.9)); s.R((tripn[0], ip[1] - 0.9), (ovsf[0] + 0.6, ip[1] - 0.9), "R834  2.2M", loc="bottom"); s.L((ovsf[0] + 0.6, ip[1] - 0.9), (ovsf[0] + 0.6, ip[1])); s.dot((ovsf[0] + 0.6, ip[1]))
    # hold timer / latch U801B
    ct = (19.0, 17.0); s.dot(ct); s.T((ct[0] - 0.3, ct[1] + 0.35), "CT", size=FS - 1.2, ha="right")
    s.D(ct, (tripn[0], ct[1]) if False else (19.0, 19.6), None)
    s.L((19.0, 19.6), (tripn[0], 19.6), (tripn[0], tripn[1])) if False else s.L((19.0, 19.6), (19.0, 20.4), (tripn[0], 20.4), tripn)
    s.T((19.5, 18.3), "D822", size=FS - 1.4, ha="left"); s.dot((19.0, 20.4))
    s.C((17.4, ct[1] + 2.4), (17.4, ct[1]), None); gflag(s, (17.4, ct[1] + 2.4)); s.L((17.4, ct[1]), ct); s.dot((17.4, ct[1])); s.T((17.0, ct[1] + 1.2), "C831\n0.47u", size=FS - 1.2, ha="right")
    im2, ip2, out2 = comp(s, (24.0, 15.2), "U801B")
    s.R(ct, (21.6, ct[1]), None); s.T((20.3, ct[1] + 0.35), "R832 1M", size=FS - 1.4)
    bp = (21.6, ct[1]); s.L(bp, (21.6, ip2[1]), (ip2[0], ip2[1])) if False else None
    s.L(bp, (22.6, bp[1]), (22.6, ip2[1]), ip2); s.dot(bp)
    thr = (22.6, im2[1] + 0.0); s.L((21.0, im2[1]), im2)
    bh = (out2[0] + 0.7, out2[1]); s.L(out2, bh); s.dot(bh); s.T((bh[0] + 0.2, bh[1] + 0.35), "BH", size=FS - 1.2, ha="left")
    s.R(bh, (bh[0], bh[1] + 2.4), None); gflag(s, (bh[0], bh[1] + 2.4)); s.T((bh[0] + 0.4, bh[1] + 1.2), "R843\n22K", size=FS - 1.2, ha="left")
    s.L(bh, (bh[0], bp[1] + 1.4)); s.R((bh[0], bp[1] + 1.4), (bp[0], bp[1] + 1.4), "R836  10M", loc="top"); s.L((bp[0], bp[1] + 1.4), bp)
    s.R(ct, (ct[0], ct[1] - 2.4), None); s.T((ct[0] - 0.4, ct[1] - 1.2), "R831\n3.3M", size=FS - 1.2, ha="right")
    rtc = (ct[0], ct[1] - 2.4); s.T((rtc[0] - 0.3, rtc[1] - 0.35), "RTC", size=FS - 1.4, ha="right")
    for k, (x, lab) in enumerate(((rtc[0] - 1.0, "1"), (rtc[0], "2"), (rtc[0] + 1.0, "3"))):
        s.add(elm.Dot(radius=0.1, open=True).at((x, rtc[1] - 0.6))); s.T((x, rtc[1] - 1.05), lab, size=FS - 1.6)
    s.L(rtc, (rtc[0], rtc[1] - 0.5)); s.L((rtc[0] - 1.0, rtc[1] - 0.7), (rtc[0] - 1.0, rtc[1] - 1.6)); gflag(s, (rtc[0] - 1.0, rtc[1] - 1.6)) if False else s.T((rtc[0] - 1.0, rtc[1] - 1.7), "GND", size=FS - 1.6)
    s.L((rtc[0], rtc[1] - 0.3), (rtc[0] + 1.0, rtc[1] - 0.3), lw=1.6) if False else s.L((rtc[0] + 0.05, rtc[1] - 0.35), (rtc[0] + 0.95, rtc[1] - 0.35), lw=1.6)
    s.L((rtc[0] + 1.0, rtc[1] - 0.7), (rtc[0] + 1.0, rtc[1] - 1.6), (bh[0], rtc[1] - 1.6), bh)
    s.T((rtc[0] + 0.2, rtc[1] - 2.4), "JP801  1-2 AUTO (≈1.4 s HOLD)  /  2-3 LATCH (SHOWN, DEFAULT)", size=FS - 1.4)
    s.L((21.0, im2[1]), (21.0, 12.0)); s.T((20.6, 12.4), "THR", size=FS - 1.2, ha="right"); s.dot((21.0, 12.0))
    s.R((21.0, 12.0), (21.0, 9.8), None); s.rail((21.0, 9.8), "VLGF", up=False); s.T((21.4, 10.9), "R845 100K\n∥ C839 0.1", size=FS - 1.4, ha="left")
    s.L((21.0, 12.0), (19.6, 12.0)); s.R((19.6, 12.0), (19.6, 14.2) if False else (19.6, 9.8), None) if False else None
    s.T((22.4, 12.7), "R844 100K TO GND\n(THR = −6 V)", size=FS - 1.4, ha="left")
    s.L((21.0, 12.0), (24.6, 12.0)); s.T((24.8, 12.0), "THR → U802A", size=FS - 1.4, ha="left")
    s.add(elm.Line().endpoints((26.0, 22.5), (26.0, 22.5)))
    # reset
    s.L(ct, (ct[0] - 2.2, ct[1])) if False else None
    s.L((17.4, ct[1]), (15.4, ct[1])); s.T((15.3, ct[1] + 0.45), "J811 RESET (PANEL)", size=FS - 1.4, ha="right")
    s.add(elm.Button().endpoints((15.4, ct[1]), (13.6, ct[1])))
    s.R((13.6, ct[1]), (13.6, ct[1] + 2.2), None); gflag(s, (13.6, ct[1] + 2.2)); s.T((13.2, ct[1] + 1.1), "R866\n10K", size=FS - 1.2, ha="right")
    # combiner U802A and undervoltage U802B
    gate = (33.0, 21.4); s.dot(gate); s.T((gate[0] - 0.3, gate[1] + 0.35), "GATE", size=FS - 1.2, ha="right")
    s.R(gate, (gate[0], gate[1] + 2.4), None); gflag(s, (gate[0], gate[1] + 2.4)); s.T((gate[0] + 0.4, gate[1] + 1.2), "R846\n100K", size=FS - 1.2, ha="left")
    s.D(gate, (28.0, gate[1]), "D823", loc="top"); s.L((28.0, gate[1]), (28.0, 20.4), (tripn[0], 20.4))
    s.D((31.0, gate[1]), (31.0, 18.8), None); s.L((31.0, 18.8), (bh[0], 18.8), (bh[0], bh[1])) if False else s.L((31.0, 18.8), (31.0, 18.8))
    s.L((31.0, 18.8), (28.6, 18.8), (28.6, bh[1] + 0.0)); s.L((28.6, bh[1]), bh); s.dot((31.0, gate[1])); s.T((31.4, 19.8), "D824", size=FS - 1.4, ha="left")
    im3, ip3, out3 = comp(s, (34.6, gate[1] + 1.24 - 1.24 + 1.24), "U802A")
    s.L(gate, (34.0, gate[1]), (34.0, ip3[1]), ip3)
    s.L(im3, (33.8, im3[1]), (33.8, 23.6), (24.6, 23.6)) if False else s.L(im3, (34.2, im3[1]))
    s.T((34.0, im3[1] + 0.5), "THR", size=FS - 1.4)
    g7 = (out3[0] + 0.7, out3[1]); s.L(out3, g7); s.dot(g7); s.T((g7[0] + 0.2, g7[1] + 0.35), "G7", size=FS - 1.2, ha="left")
    s.R(g7, (g7[0], g7[1] + 2.4), None); gflag(s, (g7[0], g7[1] + 2.4)); s.T((g7[0] - 0.4, g7[1] + 1.2), "R847\n22K", size=FS - 1.2, ha="right")
    # overload LED note
    s.T((44.6, 15.6), "J9 → OVERLOAD LED (PANEL): ANODE VIA R837 3.3K\nTO GND, CATHODE ON G7.  LIT WHENEVER K707\nIS RELEASED (ANTENNA DISCONNECTED).", size=FS - 1.5)
    im4, ip4, out4 = comp(s, (34.6, 14.6), "U802B")
    s.L(out4, (out4[0] + 0.6, out4[1]), (out4[0] + 0.6, 17.6), (34.0, 17.6) if False else (33.0, 17.6), gate)
    uvs = (32.0, im4[1]); s.L(uvs, im4); s.dot(uvs); s.T((uvs[0] - 0.2, uvs[1] + 0.35), "UVS", size=FS - 1.2, ha="right")
    s.R(uvs, (uvs[0], uvs[1] + 2.2), None) if False else None
    s.R(uvs, (29.6, uvs[1]), "R848 10K", loc="top"); s.L((29.6, uvs[1]), (29.6, uvs[1] + 0.8)); gflag(s, (29.6, uvs[1] + 0.8))
    s.R(uvs, (uvs[0], uvs[1] - 2.4), None); s.rail((uvs[0], uvs[1] - 2.4), "VM", up=False); s.T((uvs[0] - 0.4, uvs[1] - 1.2), "R849\n69.8K", size=FS - 1.2, ha="right")
    vuvr = (33.4, ip4[1]); s.L(vuvr, ip4); s.dot(vuvr)
    s.R(vuvr, (vuvr[0], vuvr[1] - 2.4), None); s.T((vuvr[0] + 0.4, vuvr[1] - 1.2), "R850 10K\nTO VR25N", size=FS - 1.4, ha="left"); s.T((vuvr[0], vuvr[1] - 2.8), "VR25N", size=FS - 1.4)
    s.T((40.6, 13.4), "UNDERVOLTAGE: K707 RELEASED BELOW\n|VM| ≈ 19.8 V, RE-ARMED ABOVE ≈ 20.7 V.\nR851 1M GATE → VUVR (HYSTERESIS)", size=FS - 1.5)
    # K707 driver and coil
    gq5 = (g7[0] + 3.4, g7[1])
    s.L(g7, (g7[0] + 0.8, g7[1])); s.R((g7[0] + 0.8, g7[1]), gq5, "R852 100K", loc="top"); s.dot(gq5)
    q5 = s.place(lambda: elm.NFet(bulk=False).theta(0), "gate", (gq5[0] + 0.6, gq5[1]), "Q805\n2N7000", "right")
    s.L(gq5, (gq5[0] + 0.6, gq5[1]))
    s.R(gq5, (gq5[0], gq5[1] - 2.4), None); s.T((gq5[0] - 0.4, gq5[1] - 1.2), "R853 220K\n∥ C835 1n", size=FS - 1.4, ha="right")
    s.rail((gq5[0], gq5[1] - 2.4), "URLY", up=False)
    src = q5["source"]; drn = q5["drain"]
    s.L(src, (src[0], src[1] - 0.6)); s.rail((src[0], src[1] - 0.6), "URLY", up=False)
    kc7 = (drn[0], drn[1] + 0.8); s.L(drn, kc7); s.dot(kc7); s.T((kc7[0] - 0.3, kc7[1]), "KC7", size=FS - 1.2, ha="right")
    s.coil(kc7, (kc7[0], kc7[1] + 2.2), "K707") ; gflag(s, (kc7[0], kc7[1] + 2.2))
    s.L(kc7, (kc7[0] + 1.6, kc7[1])); s.D((kc7[0] + 1.6, kc7[1]), (kc7[0] + 1.6, kc7[1] + 1.3), None)
    s.Z((kc7[0] + 1.6, kc7[1] + 1.3), (kc7[0] + 1.6, kc7[1] + 2.7), None); gflag(s, (kc7[0] + 1.6, kc7[1] + 2.7))
    s.T((kc7[0] + 2.0, kc7[1] + 0.6), "D717\n1N4148", size=FS - 1.5, ha="left"); s.T((kc7[0] + 2.0, kc7[1] + 2.0), "D721\n15V", size=FS - 1.5, ha="left")
    s.T((kc7[0] + 0.8, kc7[1] - 4.6), "K707 DRIVER: G7 HIGH (≈ GND) TURNS Q805 ON\n→ K707 ENERGIZED → ANTENNA CONNECTED", size=FS - 1.5)
    # mute interface
    mx, my = 3.0, 10.0
    s.T((mx, my + 2.4), "MUTE INPUT (REAR JACK J10): CONTACT OR OPEN COLLECTOR TO GND, OR +3 TO +30 V, ASSERTS MUTE.  ASSERT ≥ 10 ms BEFORE RF.", size=FS - 1.3, ha="left")
    s.T((mx, my + 0.4), "J10-1\nMUTE", size=FS - 1.2, ha="right"); s.L((mx, my), (mx + 1.2, my)); s.dot((mx + 1.2, my))
    s.C((mx + 1.2, my), (mx + 1.2, my - 1.8), None); s.gnd((mx + 1.2, my - 1.8)); s.T((mx + 0.8, my - 1.0), "C834\n10n", size=FS - 1.4, ha="right")
    s.L((mx + 1.2, my), (mx + 2.4, my)); s.dot((mx + 2.4, my)); s.R((mx + 2.4, my), (mx + 2.4, my - 2.2), None); s.rail((mx + 2.4, my - 2.2), "VLGF", up=False); s.T((mx + 2.8, my - 1.1), "R861\n22K", size=FS - 1.4, ha="left")
    mb = (mx + 6.0, my); s.R((mx + 2.4, my), mb, "R862  22K", loc="top"); s.dot(mb); s.T((mb[0], mb[1] + 0.45), "MB", size=FS - 1.4)
    s.R(mb, (mb[0], mb[1] - 2.2), None); s.rail((mb[0], mb[1] - 2.2), "VLGF", up=False); s.T((mb[0] - 0.4, mb[1] - 1.1), "R863 10K ∥\nC833 0.1 ∥\nD825", size=FS - 1.5, ha="right")
    qm = s.Q((mb[0] + 0.9, mb[1]), "Q801\n2N3904", "npn", emitter_down=True)
    s.L(mb, (mb[0] + 0.9, mb[1]))
    s.L(qm["emitter"], (qm["emitter"][0], qm["emitter"][1] - 0.6)); s.rail((qm["emitter"][0], qm["emitter"][1] - 0.6), "VLGF", up=False)
    s.L(qm["collector"], (qm["collector"][0], qm["collector"][1] + 0.6)); s.T((qm["collector"][0], qm["collector"][1] + 0.95), "TO GATE", size=FS - 1.3)
    s.T((mx - 0.2, my - 3.8), "J10-2 MRET → R865 0Ω → GND.  OPTION (*): PC817 U803 + R864 1.5K ISOLATED MUTE INSTEAD OF Q801 / R862 / R863.", size=FS - 1.5, ha="left")
    # relay coils and panel header
    cx0, cy0 = 26.0, 7.6
    s.T((cx0 + 6.0, cy0 + 2.0), "RELAY COILS  (PIN 1 = + TO GND; ENERGIZE BY PULLING THE OTHER END TO −12 V)", size=FS - 1.0)
    for k in range(4):
        x = cx0 + 2.4 * k
        s.coil((x, cy0), (x, cy0 - 1.8), f"K70{k + 1}"); gflag(s, (x, cy0)) if False else None
        s.T((x, cy0 + 0.4), "GND", size=FS - 1.6)
        s.T((x, cy0 - 2.2), f"KC{k + 1}", size=FS - 1.3)
    s.T((cx0 + 3.6, cy0 - 3.0), "FLYBACK D812-D815 1N4148 (K TO GND).  KC1-KC4 TO PANEL HEADER J7:\nTOGGLE CONNECTS KCn TO J7-1 (URLY).  LEDs: R819-R822 3.3K FROM GND\nTO LA1-LA4;  POWER LED R813 3.3K TO LEDA.", size=FS - 1.5)
    for k, nm in enumerate(("K705", "K706")):
        x = cx0 + 10.4 + 2.4 * k
        s.coil((x, cy0), (x, cy0 - 1.8), nm); s.T((x, cy0 + 0.4), "GND", size=FS - 1.6); s.T((x, cy0 - 2.2), "URLY", size=FS - 1.3)
    s.T((cx0 + 11.6, cy0 - 3.0) if False else (cx0 + 11.6, cy0 + 1.2), "D716, D718", size=FS - 1.5)
    s.notes(1.4, 4.9, ["U801, U802: TLV1702 (DUAL, RAIL-TO-RAIL IN, OPEN COLLECTOR); V+ = GND, V− = VLGF.  K707 CONNECTS THE ANTENNA ONLY WHILE",
                       "GATE IS HIGH (≈ GND): NO OVERLOAD, NOT HELD/LATCHED, NOT MUTED, RAIL NOT LOW.  TEST POINTS TP801-TP808: VR25N, OVS, CT, G7, GATE,",
                       "URLY, VLGF, UVS.  SEE SHEET 1 FOR THE RELAY CONTACTS AND SHEET 3 FOR VLOG / VM.  " + NOTES[4]], title="NOTES:", size=5.4)
    s.save(path)


if __name__ == "__main__":
    sheet1("/tmp/e4_s1.png"); sheet2("/tmp/e4_s2.png"); sheet3("/tmp/e4_s3.png"); sheet4("/tmp/e4_s4.png")
