#!/usr/bin/env python3
"""Thermal estimate. Dissipation comes from the simulated operating points (results_<rev>_env.json); temperatures come from
ASSUMED thermal resistances, listed below. Nothing here is a measurement. Writes results_<rev>_thermal.json and prints a table.
Usage: python3 thermal.py [e2|e1]   (default e2)"""
import json, os, sys
REV = sys.argv[1] if len(sys.argv) > 1 else "e2"
HERE = os.path.dirname(os.path.abspath(__file__)); E = {r['case']: r for r in json.load(open(os.path.join(HERE, f"results_{REV}_env.json")))}
# ---- assumptions
RTH = dict(sot89=125.0,     # BFQ19S on its footprint with the collector copper as laid out (K/W junction to air). ASSUMED: typical SOT-89 on about 1 cm2 of 2 oz copper
           to92=200.0,      # 2N4401 junction to air, from the onsemi datasheet
           reg_jc=4.0, reg_cs=1.0, hs=14.0)   # LM2940 TO-220 junction to case (ASSUMED 4), compound (ASSUMED 1), Fischer SK 104 25.4 (14 K/W, maker's figure in free air)
if REV == 'e3': RTH['sot89'] = 250.0     # PXT2222A: Nexperia data sheet 2026-10-20, Rth(j-a) on FR-4 with the standard footprint (156 K/W with 1 cm2 of collector copper). The board has only the collector strip and a 0.8 mm track, so the standard-footprint figure is used
PATH_R = 0.55               # ohm, jack to regulator input: polyfuse, both chokes, traces (revision D figure)
I_RELAY, I_LED = 12.0/1028*1e3, 2.9
I_FIXED = 3*I_RELAY + 4.1 + 1.0 + 0.4 + I_LED      # K5, K6, K7; TL431; LM339; logic dividers and pull-ups; POWER LED (mA)
I_PANEL = 4*I_RELAY + 4*I_LED                      # all four panel relays and their LEDs
A_BOX = 2*(0.3048*0.2032) + 2*(0.3048*0.0635) + 2*(0.2032*0.0635); H_BOX = 6.0    # m2; W/m2K for bare aluminium in still air (ASSUMED), bottom included at the same figure
def unit(case, vjack, ambient, panel=True):
    r = E[case]; ip = r['port_mA']; idr = r['driver_mA']; iq1 = r['q1_mA']
    d = dict(port_follower_mW=(r['vc_port'] - r['ve_port'])*ip, port_sink_mW=(r['ve_port'] - ip*33e-3)*ip, q1_mW=(r['vcd'] - r['ve1q'])*iq1, q2_mW=(r['vcd'] - r['ve2q'])*idr, q3_sink_mW=(r['ve2q'] - idr*27e-3)*idr)
    i_tot = r['i_total_mA'] + I_FIXED + (I_PANEL if panel else 0); vreg_in = vjack - PATH_R*i_tot*1e-3; vout = 12.6 if '12.6' in case else 11.4 if '11.4' in case else 12.0
    p_reg = (vreg_in - vout)*i_tot*1e-3; p_box = vjack*i_tot*1e-3
    box_rise = p_box/(H_BOX*A_BOX); inside = ambient + box_rise + 5.0          # 5 K more for the air inside over the case (ASSUMED)
    t = dict(case=case, v_jack=vjack, room_C=ambient, i_total_mA=i_tot, regulator_in_V=vreg_in, headroom_V=vreg_in - vout, p_regulator_W=p_reg, p_total_W=p_box, case_rise_K=box_rise, inside_air_C=inside,
             tj_regulator_C=inside + p_reg*(RTH['reg_jc'] + RTH['reg_cs'] + RTH['hs']), heatsink_C=inside + p_reg*RTH['hs'])
    for k, rth in (('port_follower', 'sot89'), ('q1', 'sot89'), ('q2', 'sot89'), ('port_sink', 'to92'), ('q3_sink', 'to92')):
        t[k + '_mW'] = d[k + '_mW']; t['tj_' + k + '_C'] = inside + d[k + '_mW']*1e-3*RTH[rth]
    return t
rows = [unit("25 C, 12.0 V", 15.0, 25), unit("25 C, 12.0 V", 18.0, 25), unit("12.6 V", 18.0, 35), unit("60 C", 18.0, 35), unit("25 C, 12.0 V", 14.5, 25)]
json.dump(dict(assumptions=dict(RTH=RTH, PATH_R=PATH_R, I_FIXED_mA=I_FIXED, I_PANEL_mA=I_PANEL, box_area_m2=A_BOX, h_W_m2K=H_BOX), rows=rows), open(os.path.join(HERE, f"results_{REV}_thermal.json"), "w"), indent=1)
print("| Case | Jack V | Room C | Total mA | Reg. in V | Headroom V | Reg. W | Unit W | Inside air C | Heatsink C | Reg. Tj C | Port follower mW / Tj | Q2 mW / Tj | Port sink mW / Tj |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for t in rows:
    print(f"| {t['case']} | {t['v_jack']:.1f} | {t['room_C']} | {t['i_total_mA']:.0f} | {t['regulator_in_V']:.2f} | {t['headroom_V']:.2f} | {t['p_regulator_W']:.2f} | {t['p_total_W']:.1f} | {t['inside_air_C']:.0f} | {t['heatsink_C']:.0f} | {t['tj_regulator_C']:.0f} | "
          f"{t['port_follower_mW']:.0f} / {t['tj_port_follower_C']:.0f} | {t['q2_mW']:.0f} / {t['tj_q2_C']:.0f} | {t['port_sink_mW']:.0f} / {t['tj_port_sink_C']:.0f} |")
