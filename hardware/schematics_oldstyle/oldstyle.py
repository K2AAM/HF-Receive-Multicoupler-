"""Small drawing kit for 'old style' (hand-drafted, military-manual look) schematic sheets, built on schemdraw.
Coordinates are in drawing units (1 unit = 0.5 in at 100 %); a standard sheet is 44 x 34 units = ANSI C (22 x 17 in).
Everything here is drafting only - the circuit content comes from the design tables named on each sheet."""
import schemdraw
import schemdraw.elements as elm

INK, PAPER = "#1d1b17", "#f2ead3"
schemdraw.config(unit=2, inches_per_unit=0.5, fontsize=7, font="DejaVu Sans", lw=0.85, color=INK, bgcolor=PAPER, margin=0.0)
FS = 6.6


class Sheet:
    def __init__(self, W, H, dwg, sheet, of, title, subtitle, source, date="16 DEC 2026"):
        self.d = schemdraw.Drawing(show=False)
        self.W, self.H = W, H
        self.meta = dict(dwg=dwg, sheet=sheet, of=of, title=title, subtitle=subtitle, source=source, date=date)
        self.frame()

    # ---------------- primitives ----------------
    def add(self, e):
        self.d += e
        return e

    def L(self, *pts, ls="-", lw=None):
        for a, b in zip(pts, pts[1:]):
            e = elm.Line().endpoints(a, b)
            if ls != "-":
                e.linestyle(ls)
            if lw:
                e.linewidth(lw)
            self.add(e)

    def dot(self, p):
        self.add(elm.Dot(radius=0.075).at(p))

    def T(self, p, txt, size=FS, ha="center", va="center", rot=0, color=None, mono=False):
        e = elm.Label().at(p).label(txt, fontsize=size, halign=ha, valign=va, rotate=rot, font="DejaVu Sans Mono" if mono else None)
        if color:
            e.color(color)
        self.add(e)

    def two(self, e, a, b, lab=None, loc="top", ofst=None, size=FS):
        e.endpoints(a, b)
        if lab:
            e.label(lab, loc=loc, ofst=ofst, fontsize=size)
        return self.add(e)

    def R(self, a, b, lab=None, **k): return self.two(elm.Resistor(), a, b, lab, **k)
    def RV(self, a, b, lab=None, **k): return self.two(elm.Potentiometer(), a, b, lab, **k)
    def C(self, a, b, lab=None, **k): return self.two(elm.Capacitor(), a, b, lab, **k)
    def CP(self, a, b, lab=None, **k): return self.two(elm.Capacitor(polar=True), a, b, lab, **k)
    def Lx(self, a, b, lab=None, **k): return self.two(elm.Inductor2(loops=3), a, b, lab, **k)
    def D(self, a, b, lab=None, **k): return self.two(elm.Diode(), a, b, lab, **k)        # a = anode, b = cathode
    def Z(self, a, b, lab=None, **k): return self.two(elm.Zener(), a, b, lab, **k)        # a = anode, b = cathode
    def LED(self, a, b, lab=None, **k): return self.two(elm.LED(), a, b, lab, **k)
    def F(self, a, b, lab=None, **k): return self.two(elm.Fuse(), a, b, lab, **k)
    def GDT(self, a, b, lab=None, **k): return self.two(elm.SparkGap(), a, b, lab, **k)
    def link(self, a, b, lab=None, loc="top", **k):
        """Removable link / header with shunt (horizontal or vertical): two open pins bridged by the shunt."""
        import math
        (x0, y0), (x1, y1) = a, b
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        p = (x0 + ux * (L / 2 - 0.3), y0 + uy * (L / 2 - 0.3)); q = (x0 + ux * (L / 2 + 0.3), y0 + uy * (L / 2 + 0.3))
        self.L(a, p); self.L(q, b)
        for c in (p, q):
            self.add(elm.Dot(radius=0.1, open=True).at(c))
        nx, ny = -uy * 0.25, ux * 0.25
        self.L((p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), lw=1.8)
        if lab:
            m = ((p[0] + q[0]) / 2 + nx * 2.6, (p[1] + q[1]) / 2 + ny * 2.6)
            self.T(m, lab)

    def gnd(self, p, chassis=False):
        self.add((elm.GroundChassis() if chassis else elm.Ground()).at(p).theta(0))

    def rail(self, p, name, up=True):
        """Supply / off-sheet flag: short stub ending in an open arrowhead and the net name."""
        q = (p[0], p[1] + (0.6 if up else -0.6))
        self.add(elm.Line().endpoints(p, q))
        self.add(elm.Arrowhead(headwidth=0.22, headlength=0.25).at(q).theta(90 if up else -90))
        self.T((q[0], q[1] + (0.35 if up else -0.35)), name, size=FS)

    def offsheet(self, p, name, right=True):
        """Off-sheet connector: a hollow pointer with the destination."""
        x, y = p
        s = 1 if right else -1
        pts = [(x, y), (x + s * 0.3, y + 0.22), (x + s * 1.9, y + 0.22), (x + s * 1.9, y - 0.22), (x + s * 0.3, y - 0.22), (x, y)]
        self.L(*pts)
        self.T((x + s * 1.1, y), name, size=FS - 1.0)

    def place(self, make, anchor, target, lab=None, loc="right"):
        """Add the element made by make() so that its anchor lands on target; return its anchors as (x, y) tuples."""
        sd = schemdraw.Drawing(show=False); e0 = make(); sd += e0.at((0, 0))
        off = e0.absanchors[anchor]
        e = make().at((target[0] - off.x, target[1] - off.y))
        if lab:
            e.label(lab, loc=loc, fontsize=FS)
        e = self.add(e)
        return {k: (v.x, v.y) for k, v in e.absanchors.items()}

    def Q(self, base, lab, kind="npn", emitter_down=True, loc="right"):
        """Transistor by its base point. NPN: collector up / emitter down unless emitter_down=False. Same for PNP."""
        if kind == "npn":
            mk = (lambda: elm.BjtNpn(circle=True).theta(0)) if emitter_down else (lambda: elm.BjtNpn(circle=True).theta(0).flip())
        else:
            mk = (lambda: elm.BjtPnp(circle=True).theta(0).flip()) if emitter_down else (lambda: elm.BjtPnp(circle=True).theta(0))
        return self.place(mk, "base", base, lab, loc)

    def npn(self, base, lab, loc="right"):
        q = self.add(elm.BjtNpn(circle=True).at(base).theta(0).label(lab, loc=loc, fontsize=FS))
        return q.absanchors

    def pnp(self, base, lab, loc="right"):
        q = self.add(elm.BjtPnp(circle=True).at(base).theta(0).label(lab, loc=loc, fontsize=FS))
        return q.absanchors

    def sw(self, common, d="right", flip=False, lab=None):
        """Relay contact (SPDT) drawn DE-ENERGIZED. Returns anchors: a = common, b = NC (blade rests here), c = NO."""
        e = getattr(elm.SwitchSpdt2().at(common), d)()
        if flip:
            e.flip()
        if lab:
            e.label(lab, loc="bottom" if not flip else "top", fontsize=FS - 0.4)
        e = self.add(e)
        return {k: (v.x, v.y) for k, v in e.absanchors.items()}

    def coil(self, a, b, lab):
        return self.two(elm.RBox(w=1.1, h=0.45), a, b, lab, loc="top")

    def bnc(self, p, lab, loc="left"):
        self.add(elm.CoaxConnect(radius=0.28).at(p).label(lab, loc=loc, fontsize=FS))

    def box(self, x0, y0, x1, y1, ls="--", lw=0.6):
        self.L((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), ls=ls, lw=lw)

    # ---------------- frame / title block ----------------
    def frame(self):
        W, H = self.W, self.H
        self.L((0, 0), (W, 0), (W, H), (0, H), (0, 0), lw=1.6)
        self.L((0.6, 0.6), (W - 0.6, 0.6), (W - 0.6, H - 0.6), (0.6, H - 0.6), (0.6, 0.6), lw=1.0)
        nx, ny = 8, 6
        for i in range(nx):
            x = 0.6 + (W - 1.2) * (i + 0.5) / nx
            self.T((x, 0.3), str(nx - i), size=6); self.T((x, H - 0.3), str(nx - i), size=6)
            if i:
                xx = 0.6 + (W - 1.2) * i / nx
                self.L((xx, 0), (xx, 0.6), lw=0.6); self.L((xx, H - 0.6), (xx, H), lw=0.6)
        for j in range(ny):
            y = 0.6 + (H - 1.2) * (j + 0.5) / ny
            self.T((0.3, y), "ABCDEF"[j], size=6); self.T((W - 0.3, y), "ABCDEF"[j], size=6)
            if j:
                yy = 0.6 + (H - 1.2) * j / ny
                self.L((0, yy), (0.6, yy), lw=0.6); self.L((W - 0.6, yy), (W, yy), lw=0.6)
        m = self.meta
        x0, x1, y0 = W - 17.6, W - 0.6, 0.6
        rows = [3.6, 2.6, 1.6, 0.8]
        self.L((x0, y0), (x0, y0 + 4.6), (x1, y0 + 4.6), lw=1.0)
        for r in rows:
            self.L((x0, y0 + r), (x1, y0 + r), lw=0.6)
        self.L((x0 + 8.5, y0), (x0 + 8.5, y0 + 1.6), lw=0.6)
        self.L((x0 + 13.0, y0), (x0 + 13.0, y0 + 0.8), lw=0.6)
        self.T((x0 + 8.5, y0 + 4.1), "K2AAM  —  HF RECEIVE MULTICOUPLER", size=8.5)
        self.T((x0 + 8.5, y0 + 3.1), m["title"], size=8.5)
        self.T((x0 + 8.5, y0 + 2.1), m["subtitle"], size=7)
        self.T((x0 + 0.2, y0 + 1.2), f"DWG NO.  {m['dwg']}", size=6.5, ha="left")
        self.T((x0 + 8.7, y0 + 1.2), f"DATE  {m['date']}", size=6.5, ha="left")
        self.T((x0 + 0.2, y0 + 0.4), f"SOURCE  {m['source']}", size=5.6, ha="left")
        self.T((x0 + 8.7, y0 + 0.4), "SCALE  NONE", size=6.0, ha="left")
        self.T((x0 + 13.2, y0 + 0.4), f"SHEET {m['sheet']} OF {m['of']}", size=6.5, ha="left")

    def notes(self, x, y, lines, title="NOTES:", mono=False, size=6.0):
        self.T((x, y), title, size=7 if not mono else size, ha="left", va="top", mono=mono)
        for i, ln in enumerate(lines):
            self.T((x, y - 0.5 - i * 0.42), ln, size=size, ha="left", va="top", mono=mono)

    def save(self, path):
        self.d.save(path)
