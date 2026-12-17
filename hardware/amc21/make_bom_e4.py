#!/usr/bin/env python3
"""Assembly-specific BOMs for the E.4 board: REF (faithful TMC -27 V) and OPT (-24 V, 45 mA per follower).
Writes BOM_amc21_e4_REF.csv, BOM_amc21_e4_OPT.csv (fitted parts, grouped) and BOM_amc21_e4_options.csv (every option position and its state
in each assembly). Part numbers marked 'candidate' have NOT been checked for stock or price in this session (see docs section 27)."""
import csv, re, collections
import design_e4 as d
P = d.D.P
def opt_changes(p):
    """Return (fit, value, mpn, note) for the OPT assembly."""
    r, v, mpn, dnp, note = p["ref"], p["value"], p["mpn"], p["dnp"], p.get("note") or ""
    n = int(re.sub(r"\D", "", r) or 0)
    m = re.search(r"OPT \(24 V assembly\): (.*)", note)
    if r in ("R115", "R116"): return True, "47", "Yageo MFR-25FBF52-47R", "OPT initial push-pull base stopper, conservative (rc2c tapped-line model: 22 ohm screens above 1 at the adverse corner); 22 ohm is the characterisation option; matrix options 0 / 22 / 47 ohm"
    if r == "R602": return True, "2.0k", "Yageo MFR-25FBF52-2K0", "OPT regulator set range (about -22.2 to -27.5 V nominal) so that -24.0 V is reachable at every tolerance"
    if r == "R104": return True, "270", "Vishay PR01000102700JR500 (candidate)", "OPT value"
    if re.fullmatch(r"R[2-5]0[6-9]", r): return True, {"6": "3.74k", "7": "2.74k", "8": "3.74k", "9": "2.74k"}[r[-1]], "Yageo MFR-25FBF52-" + ("3K74" if r[-1] in "68" else "2K74"), "OPT bias divider (45 mA)"
    if re.fullmatch(r"R[2-5]1[01]", r): return True, "270 2W", "Vishay PR02000202700JR500 (candidate)", "OPT emitter resistor (45 mA)"
    if re.fullmatch(r"C[2-5]2[01]", r): return True, v, mpn, "OPT: 0.47 uF in parallel with the 0.047 uF input coupling (10 kHz)"
    if re.fullmatch(r"C[2-5]0[78]", r): return True, v, mpn, "OPT: 2.2 uF output coupling in parallel (10 kHz)"
    if r in ("C123", "C124", "C125", "C117"): return True, v, mpn, "OPT LF extension (10 kHz)"
    if r in ("D102", "D103", "D104") or re.fullmatch(r"D[2-5]0[12]", r): return True, v, mpn, "OPT reverse base-emitter clamp (overload, docs sections 21 and 30)"
    return (not dnp), v, mpn, ""
def ref_state(p): return (not p["dnp"]), p["value"], p["mpn"], ""
def group(rows):
    g = collections.OrderedDict()
    for r, v, fp, mpn, note in rows: g.setdefault((v, fp, mpn, note), []).append(r)
    def key(k): return re.sub(r"\d", "", k[1][0][:3]) + k[0][0]
    return g
def natural(r): return (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))
def write(name, fn):
    rows = []
    for p in P:
        if p["ref"].startswith(("TP", "MH", "HB", "FN")): continue
        fit, v, mpn, note = fn(p)
        if fit: rows.append((p["ref"], v, p["fp"].split(":")[1], mpn, note))
    g = group(rows)
    with open(name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Qty", "References", "Value", "Footprint", "Manufacturer part (candidate unless stated)", "Assembly note"])
        for (v, fp, mpn, note), refs in sorted(g.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])):
            refs = sorted(refs, key=natural); w.writerow([len(refs), " ".join(refs), v, fp, mpn, note])
        tps = [p["ref"] for p in P if p["ref"].startswith("TP")]
        w.writerow([len(tps), f"{tps[0]}-{tps[-1]}", "test point", "TestPoint_Keystone_5000-5004_Miniature", "Keystone 5001 (black, GND) / 5000 (red)", ""])
        for q, desc, mpn, note in d.D.offboard: w.writerow([q, "off-board", desc, "-", mpn, note])
    return len(rows)
if __name__ == "__main__":
    a = write("BOM_amc21_e4_REF.csv", ref_state); b = write("BOM_amc21_e4_OPT.csv", opt_changes)
    with open("BOM_amc21_e4_options.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Reference", "Schematic value", "REF assembly", "OPT assembly", "Purpose"])
        for p in sorted(P, key=lambda p: natural(p["ref"])):
            fr, vr, _, _ = ref_state(p); fo, vo, _, no = opt_changes(p)
            if p["dnp"] or vr != vo or fr != fo or p["ref"] == "R112":
                w.writerow([p["ref"], p["value"], vr if fr else "not fitted", vo if fo else "not fitted", (no or (p.get("note") or ""))[:200]])
    print("REF parts fitted", a, "| OPT parts fitted", b)
