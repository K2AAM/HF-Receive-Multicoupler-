"""Reusable drawn circuit blocks shared by the monolithic and modular sheets (same circuit, same designators)."""
from oldstyle import FS
REV = "rc2a"         # set by build_rc2c.py: "rc2c" changes the OPT R115 / R116 value to 47 ohm
ASSY = None          # None: combined drawing (REF values with OPT noted); "REF" or "OPT": values and fitted options of that assembly (rc2a)


def V(ref, opt, both=None):
    """Value text for the selected assembly."""
    return ref if ASSY == "REF" else opt if ASSY == "OPT" else (both if both is not None else f"{ref}\nOPT {opt}")


def S(opt_fitted=True):
    """Option mark: ' *' when the position is empty in the selected assembly (OPT-fitted parts are empty in REF)."""
    return " *" if (ASSY in (None, "REF") or not opt_fitted) else ""


def preamp(s, x0, y0, stopper_note="R115 / R116  0 Ω LINKS (E.4)", r112="R112\n220 *6"):
    if ASSY: r112 = "R112\n220 MF"
    """TMC A10735-6 preamplifier, faithful. PIN enters at (x0, y0); returns the POUT point. Rails drawn as flags."""
    y = y0
    pin = (x0, y)
    s.C((x0 + 0.8, y), (x0 + 0.8, y - 1.8), "C102 *\n47p", loc="top"); s.gnd((x0 + 0.8, y - 1.8)); s.dot((x0 + 0.8, y))
    s.L(pin, (x0 + 0.8, y))
    s.link((x0 + 0.8, y), (x0 + 2.4, y), "L102  0Ω (1.5µH POS.)")
    t = s.place(lambda: __import__("schemdraw").elements.Transformer(t1=4, t2=6).theta(0), "p1", (x0 + 3.0, y), "T101\n1 : 3\n(TR10005 EQUIV.)", loc="top")
    s.L((x0 + 2.4, y), t["p1"]); s.L(t["p2"], (t["p2"][0], t["p2"][1] - 0.5)); s.gnd((t["p2"][0], t["p2"][1] - 0.5))
    s.L(t["s2"], (t["s2"][0], t["s2"][1] - 0.1)); s.gnd((t["s2"][0], t["s2"][1] - 0.1))
    sec = (t["s1"][0] + 0.8, t["s1"][1]); s.L(t["s1"], sec); s.dot(sec); s.T((sec[0], sec[1] + 0.3), "SEC", size=FS - 1)
    s.R(sec, (sec[0], sec[1] - 2.4), "R101\n510", loc="top"); s.gnd((sec[0], sec[1] - 2.4))
    b1 = (sec[0] + 2.4, sec[1])
    s.C(sec, b1, "C103  .01", loc="top"); s.dot(b1)
    s.L((sec[0] + 0.3, sec[1]), (sec[0] + 0.3, sec[1] - 0.8)); s.C((sec[0] + 0.3, sec[1] - 0.8), (b1[0] - 0.3, sec[1] - 0.8), f"C123{S()}  0.47u", loc="bottom"); s.L((b1[0] - 0.3, sec[1] - 0.8), (b1[0] - 0.3, sec[1]))
    s.R(b1, (b1[0], b1[1] + 2.6), "R102\n8.2K", loc="top"); s.rail((b1[0], b1[1] + 2.6), "VP")
    s.L(b1, (b1[0], b1[1] - 0.8)); s.R((b1[0], b1[1] - 0.8), (b1[0], b1[1] - 3.0), "R103\n3K", loc="top"); s.gnd((b1[0], b1[1] - 3.0))
    bs = (b1[0] + 2.2, b1[1]); s.R(b1, bs, r112, loc="top")
    bq1 = (bs[0] + 1.3, bs[1]); s.link(bs, bq1, None); s.T(((bs[0] + bq1[0]) / 2, bs[1] - 0.6), "L112 0Ω", size=FS - 1)
    q1 = s.Q(bq1, "Q101\n2N5160", "pnp", emitter_down=True)
    s.rail(q1["collector"], "VP")
    e1 = (q1["emitter"][0], q1["emitter"][1] - 1.2); s.L(q1["emitter"], e1); s.dot(e1); s.T((e1[0] + 0.45, e1[1] + 0.25), "E1", size=FS - 1)
    s.D((bq1[0] - 0.4, bq1[1]), (bq1[0] - 0.4, e1[1]), None); s.T((bq1[0] - 1.2, e1[1] + 0.6), f"D102{S()}\n1N4148", size=FS - 1.2)
    s.L((bq1[0] - 0.4, bq1[1]), bq1); s.dot((bq1[0] - 0.4, bq1[1])); s.L((bq1[0] - 0.4, e1[1]), e1)
    s.R(e1, (e1[0], e1[1] - 2.2), "R104\n" + V("330 ½W", "270"), loc="top"); s.Lx((e1[0], e1[1] - 2.2), (e1[0], e1[1] - 4.2), "L103\n220µH", loc="top"); s.gnd((e1[0], e1[1] - 4.2))
    # push-pull
    xs = e1[0] + 0.8; yb2, yb3 = e1[1] + 3.6, e1[1] - 3.0
    s.L(e1, (xs, e1[1]), (xs, yb2)); s.L((xs, e1[1]), (xs, yb3)); s.dot((xs, e1[1]))
    b2, b3 = (xs + 2.2, yb2), (xs + 2.2, yb3)
    s.C((xs, yb2), b2, "C104  .01", loc="top"); s.C((xs, yb3), b3, "C105  .01", loc="bottom")
    s.dot(b2); s.dot(b3); s.T((b2[0] - 0.3, b2[1] + 0.3), "B2", size=FS - 1); s.T((b3[0] - 0.3, b3[1] - 0.35), "B3", size=FS - 1)
    s.Lx(b2, (b2[0], b2[1] + 2.0), "L104\n220µH", loc="top"); s.R((b2[0], b2[1] + 2.0), (b2[0], b2[1] + 4.0), "R105\n2K", loc="top"); s.rail((b2[0], b2[1] + 4.0), "VP")
    s.Lx(b3, (b3[0], b3[1] - 2.0), "L105\n220µH", loc="top"); s.R((b3[0], b3[1] - 2.0), (b3[0], b3[1] - 4.0), "R107\n2K", loc="top"); s.gnd((b3[0], b3[1] - 4.0))
    xd = b2[0] + 1.2; s.L(b2, (xd, b2[1])); s.L(b3, (xd, b3[1])); s.dot((xd, b2[1])); s.dot((xd, b3[1]))
    z6 = (xd, b3[1] + 2.6)
    s.RV((xd, b3[1]), z6, "RV106\n500 ADJ", loc="bottom"); s.D(z6, (xd, b2[1]), "D101\n1N456A", loc="bottom")
    bq2, bq3 = (xd + 2.2, b2[1]), (xd + 2.2, b3[1])
    s.R((xd, b2[1]), bq2, "R115" + ("  " + V("0Ω", "47" if REV == "rc2c" else "22") if ASSY else ""), loc="top"); s.R((xd, b3[1]), bq3, "R116" + ("  " + V("0Ω", "47" if REV == "rc2c" else "22") if ASSY else ""), loc="bottom")
    s.T((xd + 1.1, b2[1] - 0.75), stopper_note, size=FS - 1.4)
    q2 = s.Q(bq2, "Q102\n2N5160", "pnp", emitter_down=True); s.rail(q2["collector"], "VP")
    q3 = s.Q(bq3, "Q103\n2N3866", "npn", emitter_down=False)
    s.L(q3["collector"], (q3["collector"][0], q3["collector"][1] - 0.3)); s.gnd((q3["collector"][0], q3["collector"][1] - 0.3))
    e2 = (q2["emitter"][0], q2["emitter"][1] - 0.9); e3 = (q3["emitter"][0], q3["emitter"][1] + 0.9)
    s.L(q2["emitter"], e2); s.L(q3["emitter"], e3); s.dot(e2); s.dot(e3)
    o = (e2[0], (e2[1] + e3[1]) / 2)
    s.R(e2, (o[0], o[1] + 0.15), "R108\n7.5", loc="top"); s.R(e3, (o[0], o[1] - 0.15), "R109\n7.5", loc="top")
    s.L((o[0], o[1] + 0.15), (o[0], o[1] - 0.15)); s.dot(o); s.T((o[0] + 0.35, o[1] + 0.3), "O", size=FS - 1)
    s.D((bq2[0] - 0.35, bq2[1]), (bq2[0] - 0.35, e2[1]), None); s.L((bq2[0] - 0.35, e2[1]), e2); s.dot((bq2[0] - 0.35, bq2[1]))
    s.T((bq2[0] - 1.05, e2[1] + 0.3), f"D103{S()}", size=FS - 1.2)
    s.D((bq3[0] - 0.35, e3[1]), (bq3[0] - 0.35, bq3[1]), None); s.L((bq3[0] - 0.35, e3[1]), e3); s.dot((bq3[0] - 0.35, bq3[1]))
    s.T((bq3[0] - 1.05, e3[1] - 0.3), f"D104{S()}", size=FS - 1.2)
    o7 = (o[0] + 2.4, o[1]); s.C(o, o7, "C107  0.1", loc="top")
    s.L((o[0] + 0.3, o[1]), (o[0] + 0.3, o[1] - 0.8)); s.C((o[0] + 0.3, o[1] - 0.8), (o7[0] - 0.3, o[1] - 0.8), f"C117{S()}  2.2u", loc="bottom"); s.L((o7[0] - 0.3, o[1] - 0.8), (o7[0] - 0.3, o[1]))
    pout = (o7[0] + 1.8, o7[1]); s.link(o7, pout, "L106  0Ω (1.5µH POS.)")
    s.dot(pout); s.T((pout[0], pout[1] - 0.4), "POUT", size=FS - 1)
    return pout, dict(b1=b1, e1=e1, o=o)


def preamp_supply(s, x0, y0, src="VM"):
    """LK2, L101 and the VP decoupling (TMC C1, C6, C8, C9)."""
    s.rail((x0, y0 - 0.6), src, up=True) if False else None
    s.T((x0 - 0.2, y0), src, size=FS, ha="right")
    s.link((x0, y0), (x0 + 1.6, y0), "LK2")
    s.Lx((x0 + 1.6, y0), (x0 + 3.8, y0), "L101  33µH", loc="top")
    s.L((x0 + 3.8, y0), (x0 + 9.4, y0)); s.T((x0 + 9.6, y0), "VP", size=FS, ha="left")
    for k, (ref, v) in enumerate((("C101", "0.1"), ("C106", "0.1"), ("C108", ".01"), ("C109", ".01"))):
        x = x0 + 4.6 + 1.3 * k; s.dot((x, y0)); s.C((x, y0), (x, y0 - 1.6), f"{ref}\n{v}", loc="top"); s.gnd((x, y0 - 1.6))


def out_pair(s, x0, y0, n=1, relay=None, rail="VMO1", show_bus_link=True, bus_name="BUS1", refs=200):
    """One TMC AX10055 output pair (two 2N3866 emitter followers). BUSn enters at (x0, y0). relay: None (OUT 1 straight to its jack),
    'K706' (E.4: OUT 1 through the K706 changeover) or 'K201' (DA-02: both outputs through K201). Returns dict of points."""
    h = refs
    pts = {}
    for j in range(2):
        out = 2 * n - 1 + j
        yy = y0 - 1.6 - j * 9.0
        cb, rs, rba, rbb, re_, le, ro, co = (3, 4, 6, 7, 10, 3, 12, 5) if j == 0 else (4, 5, 8, 9, 11, 4, 13, 6)
        s.L((x0, y0), (x0, yy)); s.dot((x0, yy)) if j == 0 else None
        ri = (x0 + 2.2, yy); s.C((x0, yy), ri, f"C{h + cb}  .047", loc="top")
        s.L((x0 + 0.3, yy), (x0 + 0.3, yy - 0.8)); s.C((x0 + 0.3, yy - 0.8), (ri[0] - 0.3, yy - 0.8), f"C{h + 20 + j}{S()}  0.47u", loc="bottom"); s.L((ri[0] - 0.3, yy - 0.8), (ri[0] - 0.3, yy))
        bo = (ri[0] + 2.2, yy); s.R(ri, bo, f"R{h + rs}  100", loc="top"); s.dot(bo)
        s.T((ri[0] + 1.1, yy - 0.5), f"(+ L{h + 10 + rs} 0Ω)", size=FS - 1.8)
        s.R(bo, (bo[0], bo[1] + 2.3), f"R{h + rba}\n" + V("4.7K", "3.74K"), loc="top"); s.rail((bo[0], bo[1] + 2.3), rail)
        s.R((bo[0], bo[1]), (bo[0], bo[1] - 2.3), f"R{h + rbb}\n" + V("3.3K", "2.74K"), loc="top"); s.gnd((bo[0], bo[1] - 2.3))
        qb = (bo[0] + 0.9, yy); s.L(bo, qb)
        q = s.Q(qb, f"Q{h + 3 + j}\n2N3866", "npn", emitter_down=True)
        s.L(q["collector"], (q["collector"][0], q["collector"][1] + 0.4)); s.T((q["collector"][0], q["collector"][1] + 0.65), "GND (CASE)", size=FS - 1.3)
        eo = (q["emitter"][0], q["emitter"][1] - 0.7); s.L(q["emitter"], eo); s.dot(eo); s.T((eo[0] - 0.55, eo[1] - 0.05), f"EO{out}", size=FS - 1)
        s.D((qb[0] - 0.3, eo[1]), (qb[0] - 0.3, qb[1] - 0.05), None); s.L((qb[0] - 0.3, eo[1]), eo)
        s.T((qb[0] - 1.25, eo[1] + 0.35), f"D{h + 1 + j}{S()}", size=FS - 1.3)
        k = (eo[0], eo[1] - 2.2)
        s.R(eo, k, f"R{h + re_}\n" + V("220 2W", "270 2W"), loc="bottom"); s.dot(k); s.T((k[0] + 0.4, k[1] + 0.2), f"K{out}", size=FS - 1)
        s.Lx(k, (k[0], k[1] - 2.0), f"L{h + le}\n220µH", loc="bottom"); s.rail((k[0], k[1] - 2.0), rail, up=False)
        oc = (eo[0] + 2.4, eo[1]); s.R(eo, oc, f"R{h + ro}  47", loc="top"); s.dot(oc)
        p = (oc[0] + 2.2, oc[1]); s.C(oc, p, f"C{h + co}  0.1", loc="top")
        s.L((oc[0], oc[1]), (oc[0], oc[1] - 0.8)); s.C((oc[0], oc[1] - 0.8), (p[0], oc[1] - 0.8), f"C{h + co + 2}{S()}  2.2u", loc="bottom"); s.L((p[0], oc[1] - 0.8), p)
        s.dot(p); s.T((p[0] + 0.3, p[1] + 0.3), f"P{out}", size=FS - 1)
        pts[f"P{out}"] = p; pts[f"EO{out}"] = eo; pts[f"K{out}"] = k
    return pts


def pair_supply(s, x0, y0, n=1, h=200, link=True):
    """LKn+3, L(h+1) 220 µH and C(h+1) 0.1 film: VM -> VMOn."""
    x = x0
    s.T((x - 0.2, y0), "VM", size=FS, ha="right")
    if link:
        s.link((x, y0), (x + 1.6, y0), f"LK{3 + n}"); x += 1.6
    s.Lx((x, y0), (x + 2.2, y0), f"L{h + 1}  220µH", loc="top")
    s.L((x + 2.2, y0), (x + 3.4, y0)); s.dot((x + 2.8, y0))
    s.C((x + 2.8, y0), (x + 2.8, y0 - 1.6), f"C{h + 1}\n0.1", loc="top"); s.gnd((x + 2.8, y0 - 1.6))
    s.T((x + 3.6, y0), f"VMO{n}" if h != 200 or link else "VM1", size=FS, ha="left")
