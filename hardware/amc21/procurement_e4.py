"""rc2d minimum-cost staged procurement plan (ESTIMATE; nothing is ordered or authorised).

Splits SHOPPING_amc21_e4_prototype.csv (one line per item, no double counting) into stages that follow the commissioning order, so that
money is spent only after the previous stage has retired its risk.  A shopping line whose references fall in several stages is split by
reference count at its unit price.  Writes PROCUREMENT_amc21_e4_staged.csv and prints the stage totals.

  S0  no spend: human copper / Gerber review, JLCPCB quotation and DFM report (free), stock check of every candidate part
  S1  risk retirement before the board: all 2N5160s (one lot, characterised on arrival) and the T1 materials (wind and measure T1)
  S2  bare PCBs (JLCPCB, 5 pcs, JLC04161H-3313)
  S3  supply, logic, relays, front end, links, test points, mechanical; bench items for steps 2-3 (commissioning steps 1-3)
  S4  preamplifier, distribution line, pair 1, the pair-3 dummy load (C415 R415 C416) and its link L409, heatsinks, matrix values;
      RF bench items (steps 4-5, 2 outputs)
  S5a pair 3 (4 outputs, still within the B&K 1652)
  S5b pairs 2 and 4 + the >= 1.5 A floating supply (8 outputs)
  DEF deferred: REF board (category C), category E (noise source, contingency LF generator, options), pair-2/4 dummy loads
      (C315 R315 C316, C515 R515 C516: the procedure leaves those pairs open)
rc2d review corrections (2026-12-17 22:08): dummy-load rule limited to C x15 / R x15 / C x16; L409 in S4; split rows list only their
own references.
Shipping, tax and duty are excluded: every separate order adds one shipping charge, so S3 + S4 (and S5a) are best placed as one
distributor order once S1 / S2 have succeeded; the plan's value is in deferring S5b, DEF and the REF board, not in splitting small orders.
"""
import csv, re
SH = "SHOPPING_amc21_e4_prototype.csv"; OUT = "PROCUREMENT_amc21_e4_staged.csv"
STAGES = ["S1", "S2", "S3", "S4", "S5a", "S5b", "DEF"]
NAMES = {"S1": "risk retirement (2N5160 lot, T1 materials)", "S2": "bare PCBs (JLCPCB, 5 pcs)", "S3": "supply, logic, relays, front end, mechanical",
         "S4": "preamplifier + distribution + pair 1 (2 outputs), RF bench items", "S5a": "pair 3 (4 outputs)",
         "S5b": "pairs 2 + 4 and the >= 1.5 A supply (8 outputs)", "DEF": "deferred (REF board, category E, unused dummy loads)"}
def stage_of_ref(ref):
    m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
    if not m: return "S3"
    p, n = m.group(1), int(m.group(2))
    if p == "Q" and n in (101, 102): return "S1"
    if p == "T" and n == 101: return "S1"
    if p in ("LK", "TP", "JP", "MH", "HB", "FN"): return "S3"
    if p == "J":
        if n >= 11 and n <= 49 and n % 10 in (1, 2): return {1: "S4", 2: "S5b", 3: "S5a", 4: "S5b"}[n // 10]
        return "S3" if n not in (3, 4) else "S4"
    if 600 <= n < 900: return "S3"
    if 100 <= n < 200: return "S4"
    pair = n // 100 - 1          # 2xx -> pair 1, 3xx -> 2, 4xx -> 3, 5xx -> 4
    if pair in (1, 2, 3, 4):
        # dummy-load positions are exactly C x15, R x15 and C x16 (rc2d review: Lx15 follower links are NOT dummy-load parts)
        if (p, n % 100) in (("C", 15), ("R", 15), ("C", 16)) and pair in (2, 3, 4):
            return "S4" if pair == 3 else "DEF"
        # L409 (pair-3 0 ohm link) is needed at the 2-output stage: it connects the pair-3 dummy load to the distribution line
        if (p, n) == ("L", 409): return "S4"
        return {1: "S4", 2: "S5b", 3: "S5a", 4: "S5b"}[pair]
    return "S3"
KEY = [(r"T101 materials", "S1"), (r"2N5160 stock", "S1"), (r"2N3866 stock", "S4"), (r"heatsinks", "S4"), (r"matrix values", "S4"),
       (r"test points|insulators|bracket|shunts", "S3"), (r"bench supply", "S5b"), (r"supply-test load|thermocouple|bench plate", "S3"),
       (r"DC block|terminations|RG-58", "S4")]
rows, tot = [], {s: 0.0 for s in STAGES}
for r in csv.DictReader(open(SH)):
    cat, refs, unit, line = r["Category"], r["References / item"].strip(), float(r["Unit USD (estimate)"] or 0), float(r["Line USD (estimate)"] or 0)
    split = {}
    if cat in ("C", "E"): split = {"DEF": (int(r["Qty"]), line, refs)}
    elif re.fullmatch(r"([A-Z]+\d+\s*)+", refs):
        by = {}
        for ref in refs.split(): by.setdefault(stage_of_ref(ref), []).append(ref)
        n = sum(len(v) for v in by.values()); split = {s: (len(v), line * len(v) / n, " ".join(v)) for s, v in by.items()}
    else:
        s = next((st for pat, st in KEY if re.search(pat, refs)), "S3"); split = {s: (int(r["Qty"]), line, refs)}
    for s, (q, v, rr) in split.items():      # each stage row lists only the references bought in that stage
        tot[s] += v; rows.append([s, cat, q, rr, r["Value / description"], r["Manufacturer part (candidate unless stated)"], f"{unit:.2f}", f"{v:.2f}"])
pcb = 120.0; tot["S2"] += pcb
rows.append(["S2", "PCB", 5, "bare board", "4 layers 300 x 218 mm, JLC04161H-3313, 1 oz / 0.5 oz, HASL-LF, flying probe", "JLCPCB (quotation first)", "24.00", f"{pcb:.2f}"])
rows.sort(key=lambda x: (STAGES.index(x[0]), x[1], x[3]))
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Stage", "Category", "Qty", "References / item", "Value / description", "Manufacturer part (candidate unless stated)", "Unit USD (estimate)", "Line USD (estimate)"])
    w.writerows(rows)
    for s in STAGES: w.writerow([s, "TOTAL", "", NAMES[s], "", "", "", f"{tot[s]:.2f}"])
cum = 0.0
for s in STAGES:
    if s != "DEF": cum += tot[s]
    print(f"{s:4s} {NAMES[s]:62s} {tot[s]:8.2f}   cumulative to build {cum:8.2f}" if s != "DEF" else f"{s:4s} {NAMES[s]:62s} {tot[s]:8.2f}")
print("all categories A+B+D + PCB:", round(sum(v for k, v in tot.items() if k != "DEF"), 2))
