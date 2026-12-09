#!/usr/bin/env python3
"""Revision C bias study: the real R12 / D9 reference loaded by all nine sink bases, with component spread.
Operating points only. LED forward-voltage shift, 2N4401 current gain, regulator output and temperature are varied;
1 % resistors are a second-order term and are folded into the stated ranges as +/- 1 %.
ASSUMPTIONS: LED curve fitted to a typical red 3 mm part (2.0 V at 20 mA); unit spread taken as -0.10 / +0.20 V;
2N4401 hFE 80 to 300 near 30 mA (datasheet limits are 80 min at 10 mA, 100-300 at 150 mA); LM2940-12 output 11.4 to 12.6 V."""
import mc2, copy, itertools, json, sys
def point(upd):
    P = copy.deepcopy(mc2.BASE); P.update(upd); pw, o = mc2.power(P)
    ports = [o[f'sep{i}']/P['RSEP']*1e3 for i in range(1, 9)]
    return dict(vref=o['vref'], port_min=min(ports), port_max=max(ports), drv=o['sed']/P['RSED']*1e3, q1=o['e1q']/P['REQ1']*1e3,
                led_mA=(o[mc2_tap(P)] - o['vref'])/P['RREF']*1e3 - sum(0 for _ in ()), power=pw, vcc_far=o.get('vl8', P['VCC']), ve=o['e1'], vb=o['b1'])
def mc2_tap(P): return 'vls' if P.get('RAIL') == 'real' else 'vcc'
if __name__ == '__main__':
    out = {}
    for rref in (2e3, 1.5e3):
        rows = []
        for dv, bf, vcc in itertools.product((-0.10, 0.0, 0.20), (80, 180, 300), (11.4, 12.0, 12.6)):
            r = point(dict(RREF=rref, DVLED=dv, BF4401=bf, VCC=vcc)); r.update(dv=dv, bf=bf, vcc=vcc); rows.append(r)
        temps = []
        for t in (0, 25, 50):
            r = point(dict(RREF=rref, BF4401=180, TEMP=t)); r.update(temp=t); temps.append(r)
        nom = point(dict(RREF=rref, BF4401=180))
        out[f"R12={rref:g}"] = dict(nominal=nom, corners=rows, temperature=temps)
        pm = [r['port_min'] for r in rows] + [r['port_max'] for r in rows]; dr = [r['drv'] for r in rows]; vr = [r['vref'] for r in rows]; pw = [r['power'] for r in rows]
        print(f"R12 = {rref:g}: nominal VREF {nom['vref']:.3f} V, port {nom['port_min']:.1f} mA, driver {nom['drv']:.1f} mA, Q1 {nom['q1']:.1f} mA, {nom['power']:.2f} W")
        print(f"   corners: VREF {min(vr):.3f}..{max(vr):.3f} V | port {min(pm):.1f}..{max(pm):.1f} mA | driver {min(dr):.1f}..{max(dr):.1f} mA | power {min(pw):.2f}..{max(pw):.2f} W")
        for key, lab in (('dv', 'LED Vf shift'), ('bf', '2N4401 hFE'), ('vcc', 'VCC')):
            print("   by", lab, {v: round(sum(r['port_min'] for r in rows if r[key] == v)/9, 1) for v in sorted({r[key] for r in rows})})
        print("   temperature (hFE 180):", {r['temp']: (round(r['vref'], 3), round(r['port_min'], 1), round(r['drv'], 1)) for r in temps})
        print(f"   port-to-port spread at nominal: {nom['port_max']-nom['port_min']:.2f} mA; VCC at the far end of the rail {nom['vcc_far']:.3f} V")
    json.dump(out, open('results_revc_bias.json', 'w'), indent=1, default=float)
