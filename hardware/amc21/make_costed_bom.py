"""Costed bills of materials for revision E.3, from the design tables.
Writes order/costed_bom_8port.csv, order/costed_bom_2port.csv and order/costed_bom_summary.md.

PRICES. "confirmed" = read from the distributor's page on CHECKED (DigiKey, USD, the price break that the order quantity reaches).
"estimate" = a typical single-order price for that kind of part, NOT looked up; treat the estimates and their total as rough.
Shipping, tax and tariffs are not included."""
import csv, collections, os, re, design_single
CHECKED = "2026-12-15"
D = design_single.D; os.makedirs("order", exist_ok=True)
# pattern on the design's part text -> (manufacturer, MPN, unit USD, basis, distributor, stock, lifecycle, substitute)
DK = "DigiKey"
RULES = [
 (r"Nexperia PXT2222A", ("Nexperia", "PXT2222A,115", 0.544, "confirmed", DK, "4,100 in stock; DigiKey notes constrained supply and takes no back-orders (Avnet and Future also list stock)", "In production at Nexperia (product page read 2026-12-15); data sheet dated 2026-10-20", "Diodes Inc. DXT2222A-13 is the same type in SOT-89: pin order and data NOT checked here. The BFQ19S does not fit: its pin order is the reverse")),
 (r"031-5431-10RFX", ("Amphenol RF", "031-5431-10RFX", 3.011, "confirmed", DK, "6,449 in stock", "Active", "")),
 (r"EC2-12NU", ("KEMET", "EC2-12NU", 2.80, "confirmed", DK, "24,277 in stock", "Active", "")),
 (r"PR0100010(1000)JR500", ("Vishay", "PR01000101000JR500", 0.27, "confirmed", DK, "25,767 in stock", "Active", "any 1 W metal film, 100 ohm, 2.5 x 6.5 mm")),
 (r"PR0100010(2000)JR500", ("Vishay", "PR01000102000JR500", 0.27, "confirmed", DK, "5,233 in stock", "Active", "")),
 (r"PR0100010(1800)JR500", ("Vishay", "PR01000101800JR500", 0.28, "confirmed", DK, "13,415 in stock", "Active", "")),
 (r"PR0100010(1600)JR500", ("Vishay", "PR01000101600JR500", 0.27, "confirmed", DK, "5,007 in stock", "Active", "")),
 (r"PR0100010(1300)JR500", ("Vishay", "PR01000101300JR500", 0.27, "confirmed", DK, "9,577 in stock", "Active", "")),
 (r"LM339N", ("Texas Instruments", "LM339N", 0.59, "confirmed", DK, "listed; quantity not read", "Active (not read)", "any LM339 / LM2901 in DIP-14")),
 (r"TL431", ("Texas Instruments", "TL431ACLP", 0.89, "confirmed", DK, "listed; quantity not read", "not read", "onsemi TL431ACLPG (either TO-92 pinout works)")),
 (r"LM2940CT-12", ("Texas Instruments", "LM2940CT-12/NOPB", 2.42, "estimate", DK, "OUT OF STOCK at DigiKey on the check date, 26-week lead time; check Mouser, TI and Newark", "Active", "LM2940CT-12 without the /NOPB suffix was listed at 2.42 (used here as the estimate)")),
 (r"2873000202", ("Fair-Rite", "2873000202", 0.88, "confirmed", DK, "4,990 in stock", "Active", "")),
 (r"8102-RC", ("Bourns", "8102-RC", 5.39, "confirmed", DK, "listed; quantity not read", "not read", "")),
 (r"PJ-102AH", ("Same Sky", "PJ-102AH", 0.83, "confirmed", DK, "97,402 in stock", "Active", "")),
 (r"2N4401BU", ("onsemi", "2N4401BU", 0.30, "estimate", "", "", "", "any 2N4401 in TO-92 (EBC)")),
 (r"2N7000", ("onsemi", "2N7000", 0.40, "estimate", "", "", "", "any 2N7000 (check the pinout)")),
 (r"1N5245B", ("onsemi", "1N5245B", 0.15, "estimate", "", "", "", "any 15 V 0.5 W zener, DO-35")),
 (r"1N5711", ("STMicroelectronics", "1N5711", 0.50, "estimate", "", "", "", "any small-signal Schottky in DO-35: 1N5711, BAT42, BAT43")),
 (r"1N4148", ("onsemi", "1N4148", 0.10, "estimate", "", "", "", "any 1N4148 / 1N914")),
 (r"MFR-25FBF52-(\S+)", ("Yageo", None, 0.08, "estimate", "", "", "", "any 1 % 0.25 W metal film, 0207 size")),
 (r"0\.33 ohm", ("Vishay", "PR01000103307JR500 (candidate)", 0.30, "estimate", "", "", "", "any 0.33 ohm 0.5 to 1 W metal film (not wirewound)")),
 (r"C320C104K5R5TA", ("KEMET", "C320C104K5R5TA", 0.25, "estimate", "", "", "", "any 100 nF 50 V X7R, 2.5 mm pitch")),
 (r"C320C473K5R5TA", ("KEMET", "C320C473K5R5TA", 0.25, "estimate", "", "", "", "")),
 (r"C320C103K5R5TA", ("KEMET", "C320C103K5R5TA", 0.25, "estimate", "", "", "", "")),
 (r"C315C102J1G5TA", ("KEMET", "C315C102J1G5TA", 0.30, "estimate", "", "", "", "")),
 (r"C325C430JAG5TA", ("KEMET", "C325C430JAG5TA", 0.35, "estimate", "", "", "", "")),
 (r"C315C101G1G5TA", ("KEMET", "C315C101G1G5TA", 0.40, "estimate", "", "", "", "")),
 (r"Goldmax C0G", ("KEMET", "Goldmax C0G 5 %, value as listed (candidate)", 0.40, "estimate", "", "", "", "any C0G / NP0, 50 V, 2.5 mm pitch")),
 (r"Goldmax 10 nF", ("KEMET", "Goldmax 10 nF X7R (candidate)", 0.25, "estimate", "", "", "", "")),
 (r"MKS2 1\.0", ("WIMA", "MKS2 1.0 uF 63 V, 5 mm (candidate)", 0.90, "estimate", "", "", "", "any 1 uF polyester film, 5 mm pitch")),
 (r"MKS2 0\.47", ("WIMA", "MKS2 0.47 uF 63 V, 5 mm (candidate)", 0.75, "estimate", "", "", "", "")),
 (r"MKS2 0\.22", ("WIMA", "MKS2 0.22 uF 63 V, 5 mm (candidate)", 0.60, "estimate", "", "", "", "")),
 (r"R82CC4220DQ70J", ("KEMET", "R82CC4220DQ70J", 1.00, "estimate", "", "", "", "")),
 (r"ECA-1EM100", ("Panasonic", "ECA-1EM100", 0.25, "estimate", "", "", "", "")),
 (r"ECA-1EM101", ("Panasonic", "ECA-1EM101", 0.30, "estimate", "", "", "", "")),
 (r"ECA-1HM471", ("Panasonic", "ECA-1HM471", 0.70, "estimate", "", "", "", "")),
 (r"EEU-FR1E470", ("Panasonic", "EEU-FR1E470", 0.35, "estimate", "", "", "", "")),
 (r"2027-09-BLF", ("Bourns", "2027-09-BLF", 1.20, "estimate", "", "", "", "")),
 (r"RUEF090", ("Littelfuse", "RUEF090", 0.45, "estimate", "", "", "", "")),
 (r"P6KE27A", ("Littelfuse", "P6KE27A", 0.45, "estimate", "", "", "", "")),
 (r"RLB0914-101KL", ("Bourns", "RLB0914-101KL", 0.70, "estimate", "", "", "", "")),
 (r"78FR2[27]K-RC", ("Bourns", None, 0.45, "estimate", "", "", "", "")),
 (r"SK 104", ("Fischer Elektronik", "SK 104 25,4 STC", 1.50, "estimate", "", "not a DigiKey stock line; Mouser or a European distributor", "", "any 14 K/W board-mount TO-220 channel heatsink with the same pin spacing")),
 (r"T50-1", ("Micrometals", "T50-1 toroid", 1.00, "estimate", "kitsandparts.com / Amidon", "", "", "")),
 (r"Wurth 61201021621", ("Wurth", "61201021621", 0.60, "estimate", "", "", "", "any shrouded 2x5 2.54 mm box header")),
 (r"Keystone 5000", ("Keystone", "5000 / 5001", 0.40, "estimate", "", "", "", "a loop of resistor lead in the same hole costs nothing (see the cost notes)")),
 (r"red 3 mm LED", ("Kingbright", "WP710A10ID", 0.20, "estimate", "", "", "", "")),
 (r"2-pin 2\.54 mm header|3-pin 2\.54 mm header", ("any", "2.54 mm pin header", 0.15, "estimate", "", "", "", "")),
 (r"brass or tinplate", ("any", "brass or tinplate strip", 0.50, "estimate", "", "", "", "optional")),
]
OFF = {   # off-board lines: match on the item text
 "Toggle switch": ("E-Switch", "100SP1T1B1M1QEH", 3.08, "confirmed", DK, "16,585 in stock", "Active", "C&K 7101SYZQE (11.07 each on the check date: the part the earlier revisions named)"),
 "LED 3 mm green": ("Kingbright", "WP710A10SGD (candidate)", 0.20, "estimate", "", "", "", ""),
 "LED 3 mm red": ("Kingbright", "WP710A10ID", 0.20, "estimate", "", "", "", ""),
 "LED 3 mm yellow": ("Kingbright", "WP710A10YD (candidate)", 0.20, "estimate", "", "", "", ""),
 "LED panel clip": ("Kingbright", "RTC-31", 0.25, "estimate", "", "", "", ""),
 "IDC socket": ("Wurth", "61201023021 (candidate)", 0.70, "estimate", "", "", "", ""),
 "Flat ribbon": ("3M", "3365/10, 200 mm", 2.00, "estimate", "", "", "", "any 10-way 1.27 mm ribbon"),
 "Aluminium chassis": ("Hammond", "1444-12825", 37.77, "confirmed", DK, "1 in stock, 7 at the factory", "Active", ""),
 "Aluminium plate for": ("Hammond", "1434-22", 17.42, "confirmed", DK, "listed; quantity not read", "not read", ""),
 "Aluminium sheet": ("any", "1.5 mm aluminium offcut", 3.00, "estimate", "", "", "", ""),
 "pan-head screw": ("any", "M3 x 8 screw, nut, star washer", 0.20, "estimate", "", "", "", ""),
 "threaded standoff": ("any", "M3 x 6 standoff with screws", 0.60, "estimate", "", "", "", ""),
 "Phono (RCA) jack": ("Switchcraft", "3501FP (candidate)", 2.50, "estimate", "", "", "", "any panel-mount phono jack for a 1/4 in hole"),
 "Push-button": ("any", "momentary push-button, 1/4 in bushing", 2.00, "estimate", "", "", "", "standard in rev E.2: the default trip mode is LATCH"),
 "Jumper shunt": ("any", "2.54 mm shunt", 0.10, "estimate", "", "", "", ""),
 "socket housing": ("any", "2-way 2.54 mm housing with leads", 0.80, "estimate", "", "", "", ""),
 "Resistor 2.2 k": ("any", "2.2 k 0.25 W", 0.08, "estimate", "", "", "", "bring-up only"),
}
EXTRA = [   # not in the design tables
 (1, "PCB, 212 x 141.6 mm, 2 layers, 1.6 mm, 2 oz copper (minimum order of 5; price is for the 5)", ("offshore prototype fab", "amc21_single_revE3_gerbers.zip", 70.00, "estimate", "", "", "", "1 oz copper is cheaper and electrically adequate; 2 oz was the builder's choice")),
 (1, "Magnet wire: AWG 26, 28 and 30, a few metres of each", ("any", "enamelled copper wire", 8.00, "estimate", "", "", "", "")),
 (1, "DIP-14 socket for U2 (optional)", ("any", "DIP-14 socket", 0.40, "estimate", "", "", "", "")),
]
SPARE = {"PXT2222A,115": 5, "2N4401BU": 2, "EC2-12NU": 1, "1N4148": 5, "031-5431-10RFX": 1, "2N7000": 1, "LM339N": 1, "TL431ACLP": 1}
def price(text):
    for pat, row in RULES:
        m = re.search(pat, text)
        if m:
            row = list(row)
            if row[1] is None: row[1] = m.group(0)
            return row
    return None
def build(ports, fname):
    g = collections.OrderedDict(); missing = []
    for p in D.P:
        r = p["ref"]
        if r.startswith("MH") or p["dnp"] or p["mpn"].startswith("wire link"): continue
        m = re.match(r"^[A-Z]+(1[1-8])\d$", r)                 # port parts are numbered 110-189
        if m and int(m.group(1)) - 10 not in ports: continue
        text = "Keystone 5000" if r.startswith("TP") else p["mpn"]
        g.setdefault((p["value"] if not r.startswith("TP") else "loop test point", text), []).append(r)
    rows = []
    for (val, text), refs in g.items():
        pr = price(text)
        if pr is None: missing.append((val, text)); continue
        sp = SPARE.get(pr[1], 0); q = len(refs)
        rows.append([pr[0], pr[1], val, " ".join(refs), q, sp, q + sp, pr[2], round((q + sp) * pr[2], 2), pr[4], pr[5], pr[6], pr[7], pr[3]])
    for qty, item, part, use in D.offboard:
        pr = next((v for k, v in OFF.items() if k in item), None)
        if pr is None: missing.append((item, part)); continue
        rows.append([pr[0], pr[1], item, use, qty, 0, qty, pr[2], round(qty * pr[2], 2), pr[4], pr[5], pr[6], pr[7], pr[3]])
    for qty, item, pr in EXTRA: rows.append([pr[0], pr[1], item, "", qty, 0, qty, pr[2], round(qty * pr[2], 2), pr[4], pr[5], pr[6], pr[7], pr[3]])
    # merge identical manufacturer part numbers
    merged = collections.OrderedDict()
    for r in rows:
        k = (r[0], r[1]) if r[13] == "confirmed" or r[0] not in ("any",) else (r[0], r[1], r[2])
        if k in merged:
            e = merged[k]; e[3] = (e[3] + " " + r[3]).strip(); e[4] += r[4]; e[6] += r[4]; e[8] = round(e[6] * e[7], 2)
            if r[2] not in e[2]: e[2] += "; " + r[2]
        else: merged[k] = list(r)
    rows = list(merged.values())
    with open(fname, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Manufacturer", "Manufacturer part number", "Value / item", "Reference designators or use", "Required qty", "Spare qty", "Order qty", "Unit price USD", "Extended USD",
                    "Distributor", "Stock status", "Lifecycle", "Substitute", "Price basis", "Date checked"])
        for r in rows: w.writerow(r + [CHECKED if r[13] == "confirmed" else ""])
    conf = sum(r[8] for r in rows if r[13] == "confirmed"); est = sum(r[8] for r in rows if r[13] == "estimate")
    return rows, conf, est, missing
out = []
for name, ports, fn in (("Complete eight-port build", range(1, 9), "order/costed_bom_8port.csv"), ("Two-port engineering prototype (ports 1 and 5 fitted, full-size board)", (1, 5), "order/costed_bom_2port.csv")):
    rows, conf, est, missing = build(ports, fn)
    assert not missing, missing
    opt = sum(r[8] for r in rows if "optional" in (r[12] + r[2]).lower() or "Keystone" in r[0])
    out.append((name, fn, len(rows), sum(r[6] for r in rows), conf, est, opt, [r for r in rows if r[8] >= 8]))
with open("order/costed_bom_summary.md", "w") as f:
    f.write(f"# Costed BOM summary, revision E.3\n\nGenerated by `make_costed_bom.py`. Prices in USD. **Confirmed** lines were read from DigiKey on {CHECKED}; **estimate** lines were not looked up. Shipping, tax and tariffs excluded.\n\n")
    f.write("| Build | File | Lines | Parts | Confirmed prices | Estimated prices | Total | Of which optional (test-point loops, shield strips, reset button, IC socket) |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n")
    for name, fn, n, parts, conf, est, opt, big in out: f.write(f"| {name} | `{fn}` | {n} | {parts} | {conf:.2f} | {est:.2f} | **{conf+est:.2f}** | {opt:.2f} |\n")
    f.write("\nLines of 8 USD or more, eight-port build:\n\n| Item | Qty | Unit | Extended | Basis |\n| --- | --- | --- | --- | --- |\n")
    for r in sorted(out[0][7], key=lambda r: -r[8]): f.write(f"| {r[0]} {r[1]} | {r[6]} | {r[7]:.2f} | {r[8]:.2f} | {r[13]} |\n")
for name, fn, n, parts, conf, est, opt, big in out: print(f"{name}: {n} lines, {parts} parts, confirmed {conf:.2f} + estimated {est:.2f} = {conf+est:.2f} USD (optional {opt:.2f})")
