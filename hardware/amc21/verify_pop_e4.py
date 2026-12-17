#!/usr/bin/env python3
"""rc2c population check: R112 = 220 ohm (REF and OPT), R115 / R116 = 0 ohm link (REF) / 47 ohm (OPT; rc2c, was 22 in rc2-rc2b),
R602 = 2.2k (REF) / 2.0k (OPT, rc2c), in every artifact that carries a value. Prints one line per artifact and exits non-zero on any mismatch. Run from hardware/amc21 after the regeneration steps."""
import csv, re, subprocess, sys, json, os
bad = []
def chk(name, ok, got): print(f"{'OK  ' if ok else 'FAIL'} {name}: {got}"); (None if ok else bad.append(name))
import design_e4 as d
P = {p["ref"]: p for p in d.D.P}
chk("design_e4.py (schematic value = REF build)", (P["R112"]["value"], P["R115"]["value"], P["R116"]["value"]) == ("220", "0R link", "0R link") and not P["R112"]["dnp"], (P["R112"]["value"], P["R112"]["mpn"], P["R115"]["value"], P["R116"]["value"]))
def sch_val(text, ref):
    m = re.search(r'\(property "Reference" "%s".*?\(property "Value" "([^"]*)"' % ref, text, re.S); return m.group(1) if m else None
s = open("amc21_e4.kicad_sch").read()
chk("amc21_e4.kicad_sch", [sch_val(s, r) for r in ("R112", "R115", "R116")] == ["220", "0R link", "0R link"], [sch_val(s, r) for r in ("R112", "R115", "R116")])
n = open("amc21_e4.net").read()
nv = [re.search(r'\(comp \(ref "%s"\)\s*\(value "([^"]*)"' % r, n).group(1) for r in ("R112", "R115", "R116")]
chk("amc21_e4.net", nv == ["220", "0R link", "0R link"], nv)
b = open("amc21_e4.kicad_pcb").read()
def pcb_val(ref):
    m = re.search(r'\(property "Reference" "%s".*?\(property "Value" "([^"]*)"' % ref, b, re.S); return m.group(1)
chk("amc21_e4.kicad_pcb value fields", [pcb_val(r) for r in ("R112", "R115", "R116")] == ["220", "0R link", "0R link"], [pcb_val(r) for r in ("R112", "R115", "R116")])
def bom(fn):
    out = {}
    for row in csv.reader(open(fn)):
        for r in row[1].split() if len(row) > 1 else []:
            if r in ("R112", "R115", "R116"): out[r] = row[2]
    return out
chk("BOM_amc21_e4_REF.csv", bom("BOM_amc21_e4_REF.csv") == {"R112": "220", "R115": "0R link", "R116": "0R link"}, bom("BOM_amc21_e4_REF.csv"))
chk("BOM_amc21_e4_OPT.csv", bom("BOM_amc21_e4_OPT.csv") == {"R112": "220", "R115": "47", "R116": "47"}, bom("BOM_amc21_e4_OPT.csv"))
o = {r[0]: (r[2], r[3]) for r in csv.reader(open("BOM_amc21_e4_options.csv")) if r[0] in ("R112", "R115", "R116")}
chk("BOM_amc21_e4_options.csv (REF, OPT)", o == {"R112": ("220", "220"), "R115": ("0R link", "47"), "R116": ("0R link", "47")}, o)
for a, exp in (("REF", ["220", "0R link", "0R link"]), ("OPT", ["220", "47", "47"])):
    pl = {r[0]: r[1] for r in csv.reader(open(f"amc21_e4_placement_{a}.csv"))}
    chk(f"amc21_e4_placement_{a}.csv", [pl[r] for r in ("R112", "R115", "R116")] == exp, [pl[r] for r in ("R112", "R115", "R116")])
sh = [r for r in csv.reader(open("SHOPPING_amc21_e4_prototype.csv")) if r[0] == "A" and "matrix" not in r[2] and any(x in r[2].split() for x in ("R112", "R115", "R116"))]
chk("SHOPPING (category A)", sorted((r[2], r[3]) for r in sh) == [("R112", "220"), ("R115 R116", "47")], [(r[2], r[3]) for r in sh])
t = subprocess.run(["pdftotext", "-layout", "amc21_e4_schematic.pdf", "-"], capture_output=True, text=True).stdout.splitlines()
def pdf_val(ref):
    for i, l in enumerate(t):
        for m in re.finditer(r"\b%s\b" % ref, l):
            for nxt in t[i + 1:i + 3]:
                seg = nxt[max(0, m.start() - 4):m.end() + 6].strip()
                if seg: return seg.split()[0] if seg.split() else seg
    return None
pv = [pdf_val(r) for r in ("R112", "R115", "R116")]
chk("amc21_e4_schematic.pdf (value text under each reference)", pv[0] == "220" and all(v and v.startswith("0R") for v in pv[1:]), pv)
sys.path.insert(0, os.path.join("..", "..", "sim", "tmc"))
import charb_study as c
chk("sim defaults PROTO_REF / PROTO_OPT (OPT sims keep RSPP 22 as the characterisation basis; 47 ohm in sim/tmc/tapped_rc2c.py)", (c.PROTO_REF["RSQ1"], c.PROTO_REF.get("RSPP", 0), c.PROTO_OPT["RSQ1"], c.PROTO_OPT["RSPP"]) == (220.0, 0, 220.0, 22.0), (c.PROTO_REF["RSQ1"], c.PROTO_REF.get("RSPP", 0), c.PROTO_OPT["RSQ1"], c.PROTO_OPT["RSPP"]))
def r602(fn):
    for row in csv.reader(open(fn)):
        if len(row) > 1 and "R602" in row[1].split(): return row[2]
chk("R602 in BOMs (REF 2.2k / OPT 2.0k)", (r602("BOM_amc21_e4_REF.csv"), r602("BOM_amc21_e4_OPT.csv")) == ("2.2k", "2.0k"), (r602("BOM_amc21_e4_REF.csv"), r602("BOM_amc21_e4_OPT.csv")))
docs = os.path.join("..", "..", "docs")
for fn in ("amc21-revE4-as-built.md", "amc21-revE4-commissioning.md", "amc21-revE4-prototype-rc2.md"):
    x = open(os.path.join(docs, fn)).read()
    bad_line = [l for l in x.splitlines() if re.search(r"R112[^|\n]{0,40}(0 ?Ω link|0R link|zero-ohm)", l) and "rc1" not in l and "wrongly" not in l and "never" not in l]
    chk(f"docs/{fn}: no instruction to fit R112 as a link", not bad_line, bad_line[:1] or "none")
print("RESULT:", "PASS" if not bad else f"{len(bad)} FAIL: {bad}"); sys.exit(1 if bad else 0)
