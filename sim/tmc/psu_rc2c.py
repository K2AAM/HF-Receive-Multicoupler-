#!/usr/bin/env python3
"""rc2c power-supply corrections: calculation only (no simulation, nothing measured).

1. LM337 set range with R601 = 120, R602 = 2.2k (REF) / 2.0k (OPT), RV601 = 500 (3296W).
   |VO| = VREF (1 + (R602 + RV)/R601) + IADJ (R602 + RV).
   Published (TI SLVS047L / onsemi LM337): VREF 1.213-1.287 V at 25 C, 1.20-1.30 V over temperature; IADJ 65 typ / 100 max uA.
   Tolerances: R601, R602 1 % (MFR-25); RV601 end-to-end +/-10 % (Bourns 3296 standard tolerance; from recall, confirm).
   The question for each assembly: is the set point inside the range for every tolerance combination, and can the trimmer reach the
   crowbar threshold?  Crowbar (design note on Q602 / D609): fires when |VREG| exceeds about 29.3-33.8 V.
2. L601 33 uH: old Fastron SMCC-330J-02 (published 0.5 A, 0.92 ohm max) against Bourns 5800-330-RC (published: 33 uH +/-10 %,
   DCR 0.075 ohm max, Isat 2.2 A, rated 1.008 A for a 35 C rise).  Load currents: OPT about 0.41-0.49 A, REF about 0.59 A
   (RF-section currents from the simulations; rc2a Monte Carlo 412-494 mA OPT).
   rc2d: the current Bourns sheet (after the March 2016 PCN, deliveries from July 2016) gives 0.090 ohm max, 1.3 A Irms, 2.0 A Isat max;
   rc2c used the older 1.008 A / 0.075 ohm / 2.2 A figures.  The temperature-rise estimate uses 35 C at the rated current for both.
3. C601 / C602 ripple: Panasonic ECA-1JHG222 (NHG, 2200 uF 63 V, 18 x 35.5 mm, 7.5 mm pitch; published ripple 1.61 A at 120 Hz,
   105 C).  Secondary RMS 1.3-1.5 A (psu_e4.py note) with DC load 0.57 (OPT) / 0.71 A (REF): capacitor ripple = sqrt(Irms^2 - Idc^2),
   shared by two capacitors (equal split assumed).
Usage: python3 psu_rc2c.py -> results_psu_rc2c.json"""
import itertools, json, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
def vout(vref, r1, r2, rv, iadj): return vref * (1 + (r2 + rv) / r1) + iadj * (r2 + rv)
def span(r2nom, temp="over temperature"):
    vr = (1.20, 1.30) if temp == "over temperature" else (1.213, 1.287)
    lo = [vout(v, r1, r2, 0.0, i) for v in vr for r1 in (118.8, 121.2) for r2 in (r2nom*0.99, r2nom*1.01) for i in (65e-6, 100e-6)]
    hi = [vout(v, r1, r2, rv, i) for v in vr for r1 in (118.8, 121.2) for r2 in (r2nom*0.99, r2nom*1.01) for rv in (450.0, 550.0) for i in (65e-6, 100e-6)]
    return dict(nominal_min=round(vout(1.25, 120, r2nom, 0, 65e-6), 2), nominal_max=round(vout(1.25, 120, r2nom, 500, 65e-6), 2),
                min_end_highest=round(max(lo), 2), min_end_lowest=round(min(lo), 2), max_end_lowest=round(min(hi), 2), max_end_highest=round(max(hi), 2))
R = {}
for asm, r2, vset in (("REF R602 2.2k", 2200.0, 27.0), ("OPT R602 2.2k (rc2b, as drawn)", 2200.0, 24.0), ("OPT R602 2.0k (rc2c)", 2000.0, 24.0)):
    s = span(r2); s["set_point"] = vset
    s["set_point_always_reachable"] = s["min_end_highest"] < vset < s["max_end_lowest"]
    s["trimmer_can_reach_crowbar_min_29.3V"] = s["max_end_highest"] >= 29.3
    s["trimmer_end_margin_to_29.3V_nominal"] = round(29.3 - s["nominal_max"], 2)
    R[asm] = s
L = {}
for part, dcr, irated in (("Fastron SMCC-330J-02 (rc2b)", 0.92, 0.5), ("Bourns 5800-330-RC (rc2c, pre-2016 sheet: 0.075 ohm, 1.008 A)", 0.075, 1.008), ("Bourns 5800-330-RC (current sheet after the March 2016 PCN: 0.090 ohm, 1.3 A Irms)", 0.090, 1.3)):
    for asm, i in (("OPT", 0.453), ("OPT MC max", 0.494), ("REF", 0.59)):
        L[f"{part} | {asm} {i} A"] = dict(drop_V=round(i*dcr, 3), loss_W=round(i*i*dcr, 3), fraction_of_rated=round(i/irated, 2),
                                          rise_C_est=round(35*(i/irated)**2, 1) if "5800" in part else None, over_rating=i > irated)
Cap = {}
for asm, idc in (("OPT", 0.57), ("REF", 0.71)):
    for irms in (1.3, 1.5):
        ic = math.sqrt(max(irms**2 - idc**2, 0)); Cap[f"{asm} Isec {irms} A"] = dict(total_cap_ripple_A=round(ic, 2), per_capacitor_A=round(ic/2, 2), rating_A=1.61, fraction=round(ic/2/1.61, 2))
out = dict(doc=__doc__, lm337=R, l601=L, bulk=Cap)
json.dump(out, open(os.path.join(HERE, "results_psu_rc2c.json"), "w"), indent=1)
for k, v in R.items(): print(k, v)
for k, v in L.items(): print(k, v)
for k, v in Cap.items(): print(k, v)
