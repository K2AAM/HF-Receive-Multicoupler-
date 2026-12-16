#!/usr/bin/env python3
"""E.4 TIP127 (Q601) safe-operating-area check against the onsemi TIP120/D Rev. 10 (June 2024) data sheet, and the L7912-short check of the
EC2-12NU coils against the KEMET R7002_EC2_EE2 (2026-07-15) data sheet. Data-sheet analysis and arithmetic: nothing here is measured.

Read from onsemi Figure 6 (Active-Region SOA, TC = 25 C, TJ(pk) = 150 C), TIP127 dc curve, by pixel measurement of the 300 dpi page:
  - bonding-wire limit 5 A up to about 12.3 V; thermal (P = 65 W) from 12.3 V to about 20 V (3.05 A);
  - second-breakdown limited above about 20 V: 3.05 A at 20 V falling to 0.26 A at 100 V, i.e. I = 3.05 (V/20)^-1.54.
  - 'Second breakdown pulse limits are valid for duty cycles to 10 % provided TJ(pk) < 150 C ... At high case temperatures, thermal
    limitations will reduce the power that can be handled' (onsemi text). Here the second-breakdown current is ALSO derated with case
    temperature by the thermal factor (150 - TC)/125, which is the conservative reading.
RthJC 1.92 C/W max; 65 W at TC 25 C; derate 0.52 W/C (Table: Maximum Ratings, Thermal Characteristics).
Read from KEMET 'Maximum Coil Voltage' graph (page 12): 150 % of nominal up to 40 C ambient, falling linearly to 100 % at 85 C.
"""
import json, os
RJC = 1.92
def soa_dc(v, tc):
    """TIP127 dc SOA current at VCE = v and case temperature tc (conservative derating)."""
    k = max(0.0, (150.0 - tc) / 125.0)
    if v <= 12.3: i25 = 5.0
    elif v <= 20.0: i25 = 65.0 / v
    else: i25 = 3.05 * (v / 20.0) ** -1.54
    return min(5.0, i25 * k) if v <= 12.3 else i25 * k
def kemet_max_ratio(t):
    return 1.50 if t <= 40 else (1.00 if t >= 85 else 1.50 - 0.50 * (t - 40) / 45)
def short_thermal(amb, i_lim, vce=14.0, vio=32.4, tsd=160.0, rjc_u=3.0, pad=0.6, r_wall=1.5, surf_kpw=0.30, p_other=32.8 - 20.3, p_u602=1.0):
    """Sustained regulated-output short (VREG to GND): U601 at |VI-VO| = vio limits its own current and cycles in thermal shutdown, so its
    average power is (Tsd - Twall) / (RthJC + pad); Q601 carries the same average current at VCE <= 14 V. The box keeps its other loads.
    Peak Q601 junction during a U601 'on' interval uses the dc RthJC (conservative: no credit for Figure 5's transient response)."""
    tw = amb + 30.0
    for _ in range(200):
        p_u = max(0.0, min(vio * i_lim, (tsd - tw) / (rjc_u + pad)))
        i_avg = p_u / vio; p_q = vce * i_avg
        tot = p_other + p_u + p_q + p_u602
        ch = amb + surf_kpw * tot; tw = ch + r_wall * (p_u + p_q + p_u602)
    tc = tw + p_q * pad
    tj_pk = tc + vce * i_lim * RJC
    return dict(ambient=amb, i_peak=i_lim, u601_avg_W=round(p_u, 1), q601_avg_W=round(p_q, 1), wall_C=round(tw, 1), q601_case_C=round(tc, 1),
                q601_tj_peak_C=round(tj_pk, 1), soa_current_at_case=round(soa_dc(vce, tc), 2), inside_soa=bool(vce * i_lim <= vce * soa_dc(vce, tc) and tj_pk <= 150))
R = {"source": "onsemi TIP120/D Rev.10 Fig.6 and ratings; KEMET R7002_EC2_EE2 2026-07-15 p.12; arithmetic in this script"}
# Q601 operating points (VCE, IC, duration) from psu_e4.py and the design record section 29; case temperature from thermal_e4.py
pts = [("A normal, REF, worst mains, 40 C ambient sealed", 14.0, 0.71, "dc", 83 - 14 * 0.71 * RJC),
       ("B regulated-output short, U601 limit taken as 1.5 A (pessimistic for 31-34 V across U601)", 14.0, 1.5, "dc", None),
       ("C startup, U601 low-differential limit", 14.0, 2.2, "<= 5 ms", 60.0),
       ("D U601 short + crowbar fired, with R609/Q603 limit 0.9-1.25 A", 47.0, 1.25, "until something opens", 60.0),
       ("D' same at the low raw rail", 33.0, 1.25, "until something opens", 60.0)]
R["points"] = []
for name, v, i, dur, tc in pts:
    if tc is None: R["points"].append(dict(point=name, vce=v, ic=i, duration=dur, note="see short_thermal")); continue
    lim = soa_dc(v, tc) if dur != "<= 5 ms" else 5.0
    R["points"].append(dict(point=name, vce=v, ic=i, P=round(v * i, 1), duration=dur, case_C=round(tc, 1), soa_dc_limit_A=round(soa_dc(v, tc), 2),
                            inside=bool(i <= (lim if dur == "<= 5 ms" else soa_dc(v, tc)))))
R["sustained_short"] = {f"{amb} C, peak {ilim} A": short_thermal(amb, ilim) for amb in (25, 40) for ilim in (1.5, 1.25)}
# EC2-12NU coils with U602 failed short: clamp at D611
for name, vz_max, zz, iz in (("D611 1N5352B (15 V)", 15.75, 2.5, 0.10), ("D611 1N5351B (14 V)", 14.70, 2.5, 0.11)):
    vc = vz_max + zz * iz; ratio = vc / 12.0
    t_allowed = 40 + (1.50 - ratio) * 45 / 0.50
    R.setdefault("coil", []).append(dict(clamp=name, coil_V_max=round(vc, 2), ratio_pct=round(100 * ratio), max_ambient_C_allowed=round(t_allowed, 1),
                                         relay_air_REF_sealed_40C=59, relay_air_REF_vented_40C=50, margin_sealed_K=round(t_allowed - 59, 1), margin_vented_K=round(t_allowed - 50, 1)))
R["coil_normal"] = dict(v=12.6, ratio_pct=105, max_ambient_C_allowed=round(40 + (1.5 - 1.05) * 90, 1))
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_soa_e4.json"), "w"), indent=1)
print(json.dumps(R, indent=1))
