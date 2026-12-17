#!/usr/bin/env python3
"""E.4 enclosure-level thermal budget (sim/tmc/thermal_e4.py). Steady-state hand model; every coefficient is an ASSUMPTION stated below,
none is measured. Device operating points come from the E.4 schematic test-point voltages (design_e4.py) and psu_e4.py.

Enclosure model: aluminium box 330 x 310 x 100 mm (hardware/amc21/mech_e4.py sheet 3), painted or anodized (emissivity ~0.85), standing on feet in still air.
  Combined surface coefficient h = 10 W/m2K (about 5 natural convection + 5 radiation at these temperatures).
  Sealed box: internal air rise = surface rise x 1.8 (internal convection film in series; rule of thumb, +/-30 %).
  Vented box: 50 cm2 of slots low on the sides and 50 cm2 high, chimney height 0.08 m, discharge coefficient 0.6.
Shared-chassis model: every chassis-mounted part (clamp bar, Q601, U601, U602, transformer) dumps into the SAME box; the chassis temperature is
  ambient + the whole-box surface rise, plus a local spreading rise at each mount.
"""
import numpy as np, json, os
A_BOX = 2 * (0.33 * 0.31 + 0.33 * 0.10 + 0.31 * 0.10); H = 10.0
def vent_air_rise(P, area=50e-4, height=0.08, cd=0.6, T=300.0):
    """Solve for the internal air rise dT with surface loss and chimney flow sharing P (vented box)."""
    for dT in np.arange(0.5, 60, 0.05):
        v = cd * np.sqrt(2 * 9.81 * height * dT / T); flow = 1.2 * 1005 * v * area * dT
        surf = H * A_BOX * dT / 1.3                  # surface sees most of the internal rise when vented
        if flow + surf >= P: return float(dT)
    return 60.0
def budget(build):
    if build == "REF":
        vs, nf, ic_f, ve_f, re_ = 26.8, 8, 0.062, 11.8, 220.0
        pre = dict(q1=(20.3, 0.019), q2=(13.2, 0.039), q3=(12.4, 0.039))
        irail = 0.59; vreg = 27.0; pre_v = 32.4; raw_avg = {"nominal 120 V": 38.0, "ANSI high 127 V": 41.0}
    else:
        vs, nf, ic_f, ve_f, re_ = 23.9, 8, 0.045, 10.6, 270.0
        pre = dict(q1=(17.3, 0.019), q2=(11.4, 0.039), q3=(10.6, 0.039))
        irail = 0.453; vreg = 24.0; pre_v = None; raw_avg = {"nominal 120 V": 32.6, "ANSI high 127 V": 35.3}
    ilog = 0.110
    out = {}
    for mn, raw in raw_avg.items():
        itot = irail + ilog
        pv = pre_v if pre_v else min(33.65, raw - 2.2)
        pv = min(pv, raw - 2.2)
        d = {}
        d["8 output followers (clamp bar)"] = nf * ic_f * ve_f
        d["8 emitter resistors R1x0/R1x1"] = nf * 13.6 ** 2 / re_ if build == "REF" else nf * ic_f ** 2 * re_   # 13.6 V across R1x0 (test-point table)
        d["8 base dividers + module chokes"] = nf * vs ** 2 / 8000 + 4 * (2 * ic_f) ** 2 * 3.0
        d["Q101 (star heatsink)"] = pre["q1"][0] * pre["q1"][1]
        d["Q102 + Q103 (disc heatsinks)"] = pre["q2"][0] * pre["q2"][1] + pre["q3"][0] * pre["q3"][1]
        d["Preamp resistors, chokes, bias"] = 0.12 + 0.25
        d["Q601 TIP127 pre-regulator (chassis)"] = max(raw - pv, 0) * itot
        d["U601 LM337 (chassis)"] = (pv - vreg) * itot
        d["L601 + R605 + U602 L7912 (chassis)"] = itot ** 2 * 0.3 + ilog ** 2 * 56 + (vreg - ilog * 56 - 12) * ilog
        d["Relay coils, LEDs, comparators, TL431"] = 12 * ilog + 0.2
        d["Bridge D601-D604"] = 1.5 if build == "REF" else 1.1
        d["Transformer (56 VA, estimate)"] = 5.0 if build == "REF" else 4.0
        tot = sum(d.values()); chassis_parts = sum(v for k, v in d.items() if "chassis" in k or "clamp" in k or "Transformer" in k)
        surf = tot / (H * A_BOX); sealed = 1.8 * surf; vent = vent_air_rise(tot)
        out[mn] = dict(items=d, total_W=tot, chassis_W=chassis_parts, surface_rise=surf, air_rise_sealed=sealed, air_rise_vented=vent)
    return out
# rc2b (2026-12-17): heatsinks are the owner-selected Boyd 311505B00000G push-on sleeves (9.52 mm OD, 8.05 mm ID, 10.16 mm tall; published
# natural-convection 90 C/W) on Q101, Q102 and Q103, plus an ASSUMED 5 C/W can-to-sleeve contact.  The star (45) and disc (60) values of rc2a are withdrawn:
# those parts do not fit the board (rc2a readiness audit section 3.2).
SINK_Q1 = 90.0 + 5.0
SINK_Q23 = 90.0 + 5.0


def junctions(b, amb, air_rise, surf_rise, rjc=35.0):
    """Junction temperatures, worst mains case of the build. Rth values: 2N3866 / 2N5160 RthJC 35 C/W (5 W at TC 25 C) AND the conservative 60 C/W
    (Microsemi / MIL 2N3866 figure; used for acceptance when the actual maker's value is not established); design target Tj <= 100 C; clamp-bar sleeve with
    compound 5 C/W; bar to chassis 1.0 C/W (two bolted joints); Q101-Q103 Boyd 311505B sleeve 90 C/W + 5 C/W contact (rc2b); TIP127 RthJC 1.92 + pad 0.6 C/W; LM337 RthJC 3 + pad 0.6
    (TI KCS; check the chosen maker); L7912 RthJC 5 + 0.6; chassis-wall spreading 1.5 C/W per mount for the regulator cluster."""
    it = b["items"]; ch = amb + surf_rise; air = amb + air_rise
    pf = it["8 output followers (clamp bar)"] / 8; bar = ch + it["8 output followers (clamp bar)"] * 1.0
    wall = ch + 1.5 * (it["Q601 TIP127 pre-regulator (chassis)"] + it["U601 LM337 (chassis)"] + it["L601 + R605 + U602 L7912 (chassis)"])
    return {"chassis": ch, "internal air": air, "clamp bar": bar, "2N3866 follower Tj (200 max)": bar + pf * (rjc + 5), "2N3866 follower case (sleeve)": bar + pf * 5,
            "Q101 2N5160 Tj (200 max)": air + it["Q101 (star heatsink)"] * (rjc + SINK_Q1),
            "Q102/Q103 Tj (200 max)": air + 0.51 * (rjc + SINK_Q23), "regulator wall": wall,
            "Q601 Tj (150 max)": wall + it["Q601 TIP127 pre-regulator (chassis)"] * 2.5, "U601 Tj (125 max, LM337C)": wall + it["U601 LM337 (chassis)"] * 3.6,
            "U602 Tj (125 max)": wall + 1.0 * 5.6, "220/270 ohm 2 W resistor body (hot spot)": air + 70 * (it["8 emitter resistors R1x0/R1x1"] / 8) / 0.84}
if __name__ == "__main__":
    R = {}
    for b in ("REF", "OPT"):
        R[b] = budget(b)
        for mn, r in R[b].items():
            print(f"\n=== {b} at {mn}: total {r['total_W']:.1f} W (chassis-mounted {r['chassis_W']:.1f} W); box surface rise {r['surface_rise']:.1f} K, internal air rise sealed {r['air_rise_sealed']:.1f} K, vented {r['air_rise_vented']:.1f} K")
            for k, v in r['items'].items(): print(f"   {k:42s} {v:5.2f} W")
            for amb in (25, 40):
                for mode, ar in (("vented", r['air_rise_vented']), ("sealed", r['air_rise_sealed'])):
                    for rjc in (35.0, 60.0):
                        j = junctions(r, amb, ar, r['surface_rise'], rjc); r.setdefault("tj", {})[f"{amb} C {mode} RthJC {rjc:.0f}"] = j
                        print(f"   ambient {amb} C {mode}, TO-39 RthJC {rjc:.0f} C/W: " + ", ".join(f"{k} {v:.0f}" for k, v in j.items()))
    json.dump(R, open(os.path.join(os.path.dirname(__file__), "results_thermal_e4.json"), "w"), indent=1)
