"""Generate a KiCad 7 schematic (label-connected functional blocks) from a design table.
Usage: python3 make_sch.py design_fe   (or design_card)"""
import uuid, sys, importlib
from libsym import flatten, pins as allpins
D = importlib.import_module(sys.argv[1]).D
def U(): return str(uuid.uuid4())
G = 2.54
def snap(v): return round(v / 1.27) * 1.27
ROOT = U()
parts = {p["ref"]: p for p in D.P}
assert len(parts) == len(D.P), "duplicate reference"
libs = {p["sym"]: flatten(*p["sym"]) for p in D.P}
libs[("power", "GND")] = flatten("power", "GND"); libs[("power", "PWR_FLAG")] = flatten("power", "PWR_FLAG")
def ser(x): return "(" + " ".join(ser(e) for e in x) + ")" if isinstance(x, list) else x
def unit_pins(sym):
    """{unit: [pins]}; unit 0 = common to all units"""
    res = {}
    for e in sym:
        if isinstance(e, list) and e and e[0] == "symbol":
            unit = int(e[1].strip('"').split("_")[-2])
            ps = allpins(e)
            if ps: res.setdefault(unit, []).extend(ps)
    return res
def eff(hide=False, just=None):
    return f"(effects (font (size 1.27 1.27)){f' (justify {just})' if just else ''}{' hide' if hide else ''})"
items = []
def label(net, x, y, ang):
    just = "left" if ang in (0, 90) else "right"
    items.append(f'(label "{net}" (at {x:.2f} {y:.2f} {ang}) (fields_autoplaced) {eff(just=just)} (uuid {U()}))')
def wire(x1, y1, x2, y2):
    items.append(f'(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f})) (stroke (width 0) (type default)) (uuid {U()}))')
pwr_n = [0]
def power(kind, x, y, rot):
    pwr_n[0] += 1
    ref = f"#PWR{pwr_n[0]:03d}" if kind == "GND" else f"#FLG{pwr_n[0]:03d}"
    items.append(f'(symbol (lib_id "power:{kind}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})'
                 f' (property "Reference" "{ref}" (at {x:.2f} {y+6:.2f} 0) {eff(hide=True)})'
                 f' (property "Value" "{kind}" (at {x:.2f} {y+3.8:.2f} 0) {eff(hide=kind!="GND")})'
                 f' (property "Footprint" "" (at {x:.2f} {y:.2f} 0) {eff(hide=True)}) (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) {eff(hide=True)})'
                 f' (pin "1" (uuid {U()})) (instances (project "{D.name}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
def body_extent(sym):
    xs, ys = [0.0], [0.0]
    def walk(e):
        if not isinstance(e, list) or not e or e[0] == "property": return
        if e[0] in ("xy", "start", "end", "at") and len(e) >= 3:
            try: xs.append(float(e[1])); ys.append(float(e[2]))
            except ValueError: pass
        for x in e[1:]: walk(x)
    walk(sym)
    return min(xs), max(xs), min(ys), max(ys)
def place(p, unit, nunits, X, Y):
    sym = libs[p["sym"]]; lid = f'{p["sym"][0]}:{p["sym"][1]}'
    up = unit_pins(sym); ps = up.get(unit, []) + up.get(0, [])
    x0, x1, y0, y1 = body_extent(sym)
    angs = {int(q[4]) for q in ps}
    horiz = (0 in angs and 180 in angs) or not (angs & {90, 270})
    if horiz: fx_ = X + x0 + 1.0; pos = [(fx_, Y - y1 - 7.0), (fx_, Y - y1 - 4.6)]
    else: fx_ = X + x1 + 1.5; pos = [(fx_, Y - 1.3), (fx_, Y + 1.3)]
    val = p["value"]                     # DNP is carried by the native (dnp yes) flag, so board and schematic values match exactly
    props = [("Reference", p["ref"], *pos[0], False), ("Value", val, *pos[1], False), ("Footprint", p["fp"], X, Y, True),
             ("Datasheet", "", X, Y, True), ("MPN", p["mpn"], X, Y, True)]
    if p.get("gen"): props.append(("SimName", p["gen"], X, Y, True))
    if p.get("note"): props.append(("Note", p["note"], X, Y, True))
    s = f'(symbol (lib_id "{lid}") (at {X:.2f} {Y:.2f} 0) (unit {unit}) (in_bom yes) (on_board yes) (dnp {"yes" if p["dnp"] else "no"}) (uuid {U()})'
    for k, v, x, y, h in props:
        s += f' (property "{k}" "{v}" (at {x:.2f} {y:.2f} 0) {eff(hide=h, just="left")})'
    for unit_ps in up.values():
        for num, *_ in unit_ps: s += f' (pin "{num}" (uuid {U()}))'
    s += f' (instances (project "{D.name}" (path "/{ROOT}" (reference "{p["ref"]}") (unit {unit})))))'
    items.append(s)
    for num, name, px, py, ang, ln, et in ps:
        ex, ey = X + px, Y - py
        d = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(ang)]
        sx, sy = ex + d[0] * G, ey + d[1] * G
        wire(ex, ey, sx, sy)
        net = p["pins"][num]
        if net == "GND": power("GND", sx, sy, {(0, 1): 0, (0, -1): 180, (1, 0): 90, (-1, 0): 270}[d])
        else: label(net, sx, sy, {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[d])
    assert set(p["pins"]) == {q[0] for v in up.values() for q in v}, (p["ref"], p["pins"], up)
# layout: sections flow down the page, then into a second column
PAPER, PW, PH = getattr(D, "paper", ("A2", 594.0, 420.0))
col_w, row_h = 27.94, 33.02
texts = []; sx, sy, colmaxw = 20.32, 25.4, 0
for title, ncol, refs in D.sections:
    cells = []
    for r in refs:
        n = max(1, len([u for u in unit_pins(libs[parts[r]["sym"]]) if u > 0]))
        cells += [(r, u, n) for u in range(1, n + 1)]
    rows = -(-len(cells) // ncol)
    h = 12.7 + rows * row_h
    if sy + h > PH - 45:
        sx += colmaxw + 25.4; sy = 25.4; colmaxw = 0
    colmaxw = max(colmaxw, ncol * col_w)
    texts.append(f'(text "{title}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 2.54 2.54) bold) (justify left)) (uuid {U()}))')
    for i, (r, u, n) in enumerate(cells):
        place(parts[r], u, n, snap(sx + 10.16 + (i % ncol) * col_w), snap(sy + 17.78 + (i // ncol) * row_h))
    sy += h
fx, fy = snap(PW - 110), snap(PH - 60)
for i, net in enumerate(D.flags):
    x = snap(fx + i * 12.7)
    power("PWR_FLAG", x, fy, 0); wire(x, fy, x, fy + G)
    if net == "GND": power("GND", x, fy + G, 0)
    else: label(net, x, fy + G, 270)
texts.append(f'(text "PWR_FLAG markers (ERC)" (at {fx:.2f} {fy-8:.2f} 0) {eff(just="left")} (uuid {U()}))')
texts.append(f'(text "{D.notes}" (at 20.32 {PH-40:.2f} 0) {eff(just="left")} (uuid {U()}))')
hdr = f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {ROOT})\n  (paper "{PAPER}")\n'
hdr += f'  (title_block (title "{D.title}") (date "{getattr(D, 'date', '2026-12-15')}") (rev "{getattr(D, 'rev', 'E.3')}") (company "K2AAM") (comment 1 "{D.comment}") (comment 2 "Simulated design; hardware unbuilt"))\n'
hdr += "  (lib_symbols\n" + "\n".join("    " + ser(v) for v in libs.values()) + "\n  )\n"
open(f"{D.name}.kicad_sch", "w").write(hdr + "\n".join("  " + t for t in items + texts) + '\n  (sheet_instances (path "/" (page "1")))\n)\n')
print(D.name, "parts", len(D.P), "items", len(items))
