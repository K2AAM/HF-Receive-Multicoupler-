"""Bills of materials from the design tables: one CSV per board and a combined order list (1 front end + 2 cards)."""
import csv, collections, importlib
def rows(mod):
    D = importlib.import_module(mod).D; g = collections.OrderedDict()
    for p in D.P:
        if p["ref"].startswith(("TP", "MH")): continue
        g.setdefault((p["value"], p["mpn"], p["fp"].split(":")[-1], p["dnp"]), []).append(p["ref"])
    return D, g
order = collections.OrderedDict()
for mod, nboards in (("design_fe", 1), ("design_card", 2)):
    D, g = rows(mod)
    with open(f"BOM_{D.name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Qty", "References", "Value", "Part", "Footprint", "Fit"])
        for (val, mpn, fp, dnp), refs in g.items():
            w.writerow([len(refs), " ".join(refs), val, mpn, fp, "no (push-pull option)" if dnp else "yes"])
            if not dnp:
                k = (val, mpn); order[k] = order.get(k, 0) + len(refs) * nboards
with open("BOM_order_8port.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Qty for 1 front end + 2 cards", "Value", "Part"])
    for (val, mpn), n in sorted(order.items(), key=lambda kv: kv[0][1]): w.writerow([n, val, mpn])
D, g = rows("design_single")
with open(f"BOM_{D.name}.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Qty", "References", "Value", "Part", "Footprint", "Fit"])
    for (val, mpn, fp, dnp), refs in g.items(): w.writerow([len(refs), " ".join(refs), val, mpn, fp, "no (push-pull option)" if dnp else "yes"])
print("single board:", sum(len(r) for (v, m, f, d), r in g.items() if not d), "parts to fit,", sum(len(r) for (v, m, f, d), r in g.items() if d), "optional")
print("lines:", len(order), "| PXT2222A:", sum(n for (v, m), n in order.items() if "PXT2222A" in v), "| 2N4401:", sum(n for (v, m), n in order.items() if v == "2N4401"))
if getattr(D, "offboard", None):
    with open("BOM_amc21_panel_enclosure.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Qty", "Item", "Part", "Use"]); w.writerows(D.offboard)
    print("panel and enclosure lines:", len(D.offboard))
