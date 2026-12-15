"""Distributor order files from the design tables (revision E.2). Works with DigiKey's and Mouser's BOM upload tools, which match on
manufacturer part number and quantity. Writes:
  order/order_upload.csv      lines with an exact manufacturer part number
  order/order_to_choose.csv   lines where the design names a type but not an exact part number, and items not sold by either distributor
Part numbers come from design_single.py. For prices and stock see make_costed_bom.py, which records what was checked and when."""
import csv, collections, os, re, design_single
D = design_single.D; os.makedirs("order", exist_ok=True)
EXACT = re.compile(r"^(Amphenol RF|Bourns|Keystone|KEMET|Yageo|onsemi|Infineon|Panasonic|Same Sky \(CUI\)|Littelfuse|TI|Fair-Rite|C&K|E-Switch|Vishay|Kingbright|Hammond) ([A-Za-z0-9][A-Za-z0-9/\-.]+)")
SPARE = {"BFQ19SH6327XTSA1": 5, "2N4401BU": 2, "EC2-12NU": 1, "1N4148": 5, "2N7000": 1, "LM339N": 1, "LM2940CT-12/NOPB": 1, "RUEF090": 1, "031-5431-10RFX": 1}
MFR = {"Same Sky (CUI)": "Same Sky", "TI": "Texas Instruments"}
up = collections.OrderedDict(); choose = []
def add(mpn_text, qty, refs, desc):
    m = EXACT.match(mpn_text)
    if ("candidate" in mpn_text and "PR01000" not in mpn_text) or "e.g." in mpn_text and not m or not m or "Goldmax" in mpn_text or "MKS2" in mpn_text or "0.33 ohm" in mpn_text:
        m2 = re.search(r"(Kingbright) (WP710A10ID)", mpn_text)
        if not m2: choose.append([qty, refs, desc, mpn_text]); return
        m = m2
    k = (MFR.get(m.group(1), m.group(1)), m.group(2)); e = up.setdefault(k, [0, [], desc]); e[0] += qty; e[1].append(refs)
g = collections.OrderedDict()
for p in D.P:
    if p["ref"].startswith("MH") or p["dnp"]: continue
    if p["ref"].startswith("TP"): p = dict(p, value="loop test point", mpn="Keystone 5000")
    g.setdefault((p["value"], p["mpn"]), []).append(p["ref"])
for (val, mpn), refs in g.items():
    if mpn.startswith("wire link"): choose.append([len(refs), " ".join(refs), "0 ohm link", "use resistor lead offcuts; nothing to buy"]); continue
    add(mpn, len(refs), " ".join(refs), val)
for qty, item, part, use in D.offboard: add(part if EXACT.match(part) else "(off-board) " + part, qty, use, item)
with open("order/order_upload.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Manufacturer Part Number", "Manufacturer", "Quantity", "Board quantity", "Spares added", "Customer Reference", "Description"])
    for (mf, pn), (q, refs, desc) in sorted(up.items()):
        s = SPARE.get(pn, 0); w.writerow([pn, mf, q + s, q, s, " ".join(refs)[:120], desc])
with open("order/order_to_choose.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Quantity", "References or use", "What it is", "What the design says"]); w.writerows(choose)
choose.append([1, "L4-L8, T1", "Magnet wire", "AWG 26 and AWG 28 for the five T50-1 toroids (about 3 m), AWG 30 for T1; Micrometals T50-1 cores are not usually stocked by DigiKey or Mouser"])
with open("order/order_to_choose.csv", "a", newline="") as f: csv.writer(f).writerow(choose[-1])
print("upload lines:", len(up), "| parts:", sum(v[0] for v in up.values()), "| to choose:", len(choose))
