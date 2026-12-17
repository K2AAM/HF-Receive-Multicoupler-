#!/usr/bin/env python3
"""ESTIMATED cost of the E.4 prototype stages (rc2a). NOT A QUOTE AND NOTHING IS ORDERED.
Unit prices are single-unit / small-quantity US-dollar ESTIMATES (December 2026), from a few distributor listings seen in this session
(2N3866 about $2.94 each at qty 1, Central, DigiKey; 2N5160 $15-29 from non-franchised sellers; EC2-12NU about $2.5-3) and typical
catalogue prices for the rest. Tax, shipping, tariffs and minimum-order quantities are excluded unless stated.
Writes COST_amc21_e4_estimate.csv and prints the stage totals."""
import csv, re, collections
import design_e4 as d
from make_bom_e4 import opt_changes, ref_state
PRICE = [  # (regex on value or MPN, unit price USD)
    (r"2N5160", 20.0), (r"2N3866", 3.0), (r"EC2-12NU", 3.0), (r"031-5431", 5.0), (r"EEU-FC1J222|ECA-1JHG222", 3.0), (r"5800-330-RC", 0.8), (r"3296W", 2.5), (r"1N456A", 1.5),
    (r"2027-09", 1.5), (r"0031\.8201", 2.5), (r"RXEF250", 0.9), (r"RXEF", 0.4), (r"TLV1702", 1.3), (r"LM337", 1.0), (r"L7912", 0.6), (r"TIP127", 0.7),
    (r"2N6505", 1.2), (r"TL431", 0.4), (r"2N3904|2N7000", 0.2), (r"1N5351", 0.6), (r"1N5404", 0.25), (r"1N47|1N5245", 0.2),
    (r"1N4148W", 0.12), (r"1N4148|1N4002", 0.1), (r"Kingbright", 0.3), (r"MKS2C042201", 1.2), (r"MKS2C034701|MKS2 0.47", 0.5),
    (r"MKS2", 0.35), (r"C0G 2%|C315C101G|Goldmax C0G", 0.8), (r"KEMET C3", 0.35), (r"EEU-|ECA-", 0.35), (r"PR02", 0.5),
    (r"PR01|AC05", 0.6), (r"ZOR|0 ohm", 0.1), (r"MFR-", 0.1), (r"SMCC|78FR", 0.4), (r"T50-1", 0.8), (r"Wurth 6120", 0.6),
    (r"header|Header", 0.3), (r"Fair-Rite", 0.7), (r"Custom: see doc", 0.0), (r"Keystone", 0.35), (r"RG316", 1.5)]
def unit(s):
    for p, v in PRICE:
        if re.search(p, s): return v
    return 0.5
if __name__ == "__main__":
    # rc2a staged estimate (superseded by shopping_e4.py categories in rc2b; kept for the record)
    STAGE = {"core": lambda r: not re.fullmatch(r"[A-Z]+[2-5]\d\d", r) and r not in ("J11", "J12", "J21", "J22", "J31", "J32", "J41", "J42", "LK4", "LK5", "LK6", "LK7"),
             "pair1": lambda r: bool(re.fullmatch(r"[A-Z]+2\d\d", r)) or r in ("J11", "J12", "LK4"),
             "pair3": lambda r: bool(re.fullmatch(r"[A-Z]+4\d\d", r)) or r in ("J31", "J32", "LK6"),
             "pairs24": lambda r: bool(re.fullmatch(r"[A-Z]+[35]\d\d", r)) or r in ("J21", "J22", "J41", "J42", "LK5", "LK7")}
    def board_cost(fn):
        c = collections.Counter(); lines = []
        for p in d.D.P:
            r = p["ref"]
            if r.startswith(("MH", "HB", "FN")): continue
            fit, v, mpn, _ = fn(p)
            if r.startswith("TP"): fit, mpn = True, "Keystone"
            if not fit: continue
            u = unit(f"{v} {mpn}")
            for k, f in STAGE.items():
                if f(r): c[k] += u; break
        return c
    opt, ref = board_cost(opt_changes), board_cost(ref_state)
    DUMMY = 3 * (1.2 + 0.1 + 0.35)                          # C/R/C at pairs 2, 3, 4 (reusable)
    MECH = dict(T1_materials=4 * 0.7 + 12.0, TO39_heatsinks=3 * 2.5, TO220_insulators=3 * 0.6, bracket_and_clamp_bar_stock=20.0, shunts_hardware=8.0, standoffs_and_base=25.0)
    mech = sum(MECH.values())
    rows = [("Bare PCB, JLCPCB, 5 pcs, 4-layer 300 x 218 mm, 1.6 mm, 1 oz, HASL-LF (ESTIMATE, get a quote)", 120.0, "range 80-180 + shipping 20-40 + any import duty"),
            ("Bare PCB, PCBWay, 5 pcs (ESTIMATE, get a quote)", 180.0, "range 120-260 + shipping"),
            ("Bare PCB, OSH Park 4-layer, 3 pcs: 101.4 sq in x $10/sq in (published rate; check the current price)", 1014.0, "ENIG, FR408, US-made; far more expensive at this size"),
            ("Two-output OPT prototype: core (front end, preamp, supply, logic, relays) + pair 1 + dummy loads + mechanical", opt["core"] + opt["pair1"] + DUMMY + mech, "excludes PCB"),
            ("Four-output OPT prototype: adds pair 3", opt["core"] + opt["pair1"] + opt["pair3"] + DUMMY + mech, "excludes PCB"),
            ("Complete eight-output OPT prototype: adds pairs 2 and 4 (no mains transformer, no enclosure)", opt["core"] + sum(opt[k] for k in ("pair1", "pair3", "pairs24")) + mech, "excludes PCB"),
            ("Optional REF comparison board: full REF population on a second bare board", sum(ref.values()) + mech, "PCB already in the 5-pc order"),
            ("Transistor spares and screening stock (6 x 2N5160 + 6 x 2N3866 beyond fitted, see section 6)", 6 * 20.0 + 6 * 3.0, "recommended"),
            ("Required bench accessories: DC blocks x2, 8 x 50 ohm terminations, 100 ohm 25 W load, K-type thermometer + probes, RG-58 stubs", 60 + 40 + 12 + 35 + 15, "estimate"),
            ("Optional bench accessories: floating 0-60 V / 3 A supply; LF function generator; calibrated noise source", 130 + 60 + 250, "estimate; the noise source varies widely")]
    with open("COST_amc21_e4_estimate.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Item (ESTIMATE - not a quote, nothing ordered)", "USD (estimate)", "Note"])
        for a, b, c in rows: w.writerow([a, f"{b:.0f}", c])
        w.writerow([]); w.writerow(["Breakdown (OPT parts by stage)", "", ""])
        for k in ("core", "pair1", "pair3", "pairs24"): w.writerow([f"OPT {k}", f"{opt[k]:.0f}", ""])
        w.writerow(["REF full board parts", f"{sum(ref.values()):.0f}", ""]); w.writerow(["Mechanical / T1 / heatsinks (per board)", f"{mech:.0f}", "; ".join(f"{k} {v:.0f}" for k, v in MECH.items())])
    for a, b, c in rows: print(f"{b:8.0f}  {a}")
    print({k: round(v) for k, v in opt.items()}, "REF", round(sum(ref.values())), "mech", round(mech))
