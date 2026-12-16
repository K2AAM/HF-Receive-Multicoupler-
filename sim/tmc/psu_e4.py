#!/usr/bin/env python3
"""E.4 power-supply worst-case review (sim/tmc/psu_e4.py). Time-domain model of transformer + bridge + bulk capacitors + constant-current load,
then the pre-regulator (Q601 TIP127 + D608 1N4752A) and U601 LM337 headroom, dissipation and short-circuit cases.

Model assumptions (all stated, none measured):
  - Transformer: ideal source of Vsec_NL = Vrated * (1 + REG) * (mains / primary rating), in series with the winding resistance that gives
    the rated voltage at rated RMS current into a resistive load: Rw = Vrated * REG / Irated. Leakage inductance ignored (it lowers the peak
    further under load, so the valley numbers are slightly optimistic and the no-load peak is exact).
  - Bridge: two 1N5404 in the path, each VF = 0.70 V + 0.12 ohm * I (onsemi max 1.2 V at 3 A at 25 C; hot diodes are lower).
  - Bulk capacitance 2 x 2200 uF, -20 % tolerance (3520 uF) for ripple; ESR ignored.
  - Load: constant DC current (the regulators draw a constant current).
  - Mains: 120 V nominal; ANSI C84.1 Range B 110-127 V as the design range, and 108-132 V (+/-10 %) as the stress check. Transformer
    primary rated 115 V (Hammond 186/187 series) or 120 V.
Datasheet limits used: LM337 |VI-VO| abs max 40 V, recommended 2.5-37 V (TI SLVS047); TIP127 VBE(on) max 2.5 V at 3 A, hFE min 1000 at 0.5 A,
65 W at TC 25 C derated 0.52 W/C, RthJC 1.92 C/W (onsemi TIP120/D); 1N4752A 33 V +/-5 %, 1 W.
"""
import numpy as np, json, os, itertools
F = 60.0
def raw(vrated, irated, reg, mains, prim, idc, c=3520e-6, cycles=40, n=4000):
    vnl = vrated * (1 + reg) * mains / prim; rw = vrated * reg / irated; vpk = vnl * np.sqrt(2)
    dt = 1 / F / n; v = 0.0; out = []
    for k in range(cycles * n):
        vs = abs(vpk * np.sin(2 * np.pi * F * k * dt))
        # diode current: vs - 2*(0.7 + 0.12 i) - rw i = v  ->  i = (vs - 1.4 - v) / (rw + 0.24)
        i = max(0.0, (vs - 1.4 - v) / (rw + 0.24))
        v += (i - idc) * dt / c
        if k >= (cycles - 2) * n: out.append(v)
    out = np.array(out); return dict(peak=float(out.max()), valley=float(out.min()), ripple=float(out.max() - out.min()), vnl_pk=float(vpk - 1.4))
def pre(raw_valley, raw_peak, ic, vz=33.0, vz_tol=0.05, vbe=(1.0, 1.5), hfe=1000, r604=1000.0, izmin=2e-3, vd=(0.55, 0.75)):
    """|PRE| range: zener-limited when the raw valley is high enough, else following the raw valley minus the R604 and VBE drops."""
    ib = ic / hfe
    pre_hi = vz * (1 + vz_tol) + vd[1] - vbe[0]             # highest |PRE| (zener high, D610 high, VBE low)
    pre_reg_lo = vz * (1 - vz_tol) + vd[0] - vbe[1]          # lowest regulated |PRE|
    need = vz * (1 + vz_tol) + vd[1] + (ib + izmin) * r604   # raw needed for the reference to stay in regulation (worst case)
    pre_follow = raw_valley - ib * r604 - vbe[1]              # |PRE| at the valley if the zener has dropped out
    return dict(pre_max=pre_hi, pre_min=min(pre_reg_lo, pre_follow), zener_in_regulation=bool(raw_valley >= need), raw_needed_for_zener=need)
def case(name, vrated, irated, reg, mains, prim, idc, vout, use_pre=True):
    r = raw(vrated, irated, reg, mains, prim, idc); rn = raw(vrated, irated, reg, mains, prim, 0.0, cycles=10)
    d = dict(case=name, vrated=vrated, reg=reg, mains=mains, prim=prim, idc=idc, vout=vout, raw_valley=r['valley'], raw_peak_loaded=r['peak'],
             ripple=r['ripple'], raw_noload=rn['peak'])
    if use_pre:
        p = pre(r['valley'], r['peak'], idc); d.update(p)
        d['u601_headroom'] = p['pre_min'] - vout                 # needs >= 2.5 V (TI recommended minimum)
        d['u601_vio_short'] = p['pre_max']                         # output shorted: U601 sees all of |PRE|
        d['q601_vce_normal'] = r['peak'] - min(p['pre_max'], r['valley'])
        d['q601_p_normal'] = (np.mean([r['peak'], r['valley']]) - min(p['pre_max'], np.mean([r['peak'], r['valley']]))) * idc
        d['u601_p_normal'] = (min(p['pre_max'], np.mean([r['peak'], r['valley']]) - 2.2) - vout) * idc
    else:
        d['u601_headroom'] = r['valley'] - vout; d['u601_vio_short'] = rn['peak']; d['u601_p_normal'] = (np.mean([r['peak'], r['valley']]) - vout) * idc
    return d
if __name__ == "__main__":
    R = []
    MAINS = (("ANSI B low 110 V", 110), ("nominal 120 V", 120), ("ANSI B high 127 V", 127), ("-10 % 108 V", 108), ("+10 % 132 V", 132))
    for reg in (0.05, 0.08, 0.10, 0.12, 0.15):
        for prim in (115, 120):
            for mn, m in MAINS:
                R.append(case(f"REF 28 VAC 2 A, Q601, reg {reg:.0%}, prim {prim}, {mn}", 28, 2.0, reg, m, prim, 0.71, 27.0))
                R.append(case(f"OPT 24 VAC 2 A, Q601, reg {reg:.0%}, prim {prim}, {mn}", 24, 2.0, reg, m, prim, 0.57, 24.0))
                R.append(case(f"OPT 24 VAC 2 A, LK8 (no Q601), reg {reg:.0%}, prim {prim}, {mn}", 24, 2.0, reg, m, prim, 0.57, 24.0, use_pre=False))
    json.dump(R, open(os.path.join(os.path.dirname(__file__), "results_psu_e4.json"), "w"), indent=1)
    for r in R:
        if r['prim'] == 115 and r['mains'] in (110, 127, 108, 132):
            print(f"{r['case'][:64]:64s} raw valley {r['raw_valley']:5.1f} peak {r['raw_peak_loaded']:5.1f} NL {r['raw_noload']:5.1f} rip {r['ripple']:.2f} | "
                  f"U601 headroom {r['u601_headroom']:+5.2f} V (need 2.5)  VIO short {r['u601_vio_short']:5.1f} (abs 40, rec 37)" +
                  (f" | zener reg {r['zener_in_regulation']}  Q601 {r['q601_p_normal']:.1f} W" if 'q601_p_normal' in r else ""))
