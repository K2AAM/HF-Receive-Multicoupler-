import mc2, stab, copy, json, re, sys
from concurrent.futures import ProcessPoolExecutor
FREQS = [1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 7e6, 14e6, 30e6, 40e6, 50e6]
CASES = {
 "A_plain_BFQ19S":  dict(),
 "B_white_BFQ19S":  dict(RCW=33, RWS=68),
 "C_plain_2N3866":  dict(Q='Q3866P', RS1=100, RS2=47),
}
def study(item):
    name, upd = item
    P = copy.deepcopy(mc2.BASE); P.update(upd)
    pw, o = mc2.power(P)
    r = dict(name=name, params=upd, power_W=pw, freqs=FREQS,
             i_port_mA=1e3*abs(o.get('l.xqp1.le#branch', 0)), i_drv_mA=1e3*abs(o.get('l.xq2.le#branch', 0)), i_q1_mA=1e3*abs(o.get('l.xq1.le#branch', 0)))
    r.update(mc2.ac(P, FREQS))
    r['nf_dB'] = mc2.noise(P, [1e6, 7e6, 30e6])
    r['tt7'] = [mc2.twotone(P, 7.0e6, 7.2e6, p) for p in (-10, 0, 5)]
    r['tt28'] = [mc2.twotone(P, 28.0e6, 28.2e6, p) for p in (-10, 0)]
    w = stab.screen(P, name); r['min_re_z'] = dict(ohm=float(w[0]), f_MHz=float(w[1]/1e6), case=w[2])
    try:
        k = stab.kick(P); r['kick'] = dict(late_over_early=k[0], case=k[1])
    except Exception as e:
        m = re.search(r"time = ([-0-9.e+]+)", str(e)); r['kick'] = dict(aborted_at=m.group(1) if m else '?')
    return r
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        res = list(ex.map(study, CASES.items()))
    json.dump({r['name']: r for r in res}, open('results_round2.json', 'w'), indent=1, default=float)
    for r in res:
        print(f"== {r['name']}: {r['power_W']:.2f} W, port {r['i_port_mA']:.0f} mA, driver {r['i_drv_mA']:.0f} mA, Q1 {r['i_q1_mA']:.0f} mA")
        print(" f(MHz)  gain   s11   s22  iso_adj iso_far iso_o-i")
        for i, f in enumerate(r['freqs']):
            print(f" {f/1e6:6.2f} {r['gain_dB'][i]:6.2f} {r['s11_dB'][i]:6.1f} {r['s22_dB'][i]:6.1f} {r['iso_adj_dB'][i]:7.1f} {r['iso_far_dB'][i]:7.1f} {r['iso_out_in_dB'][i]:7.1f}")
        print(" NF 1/7/30:", [round(x, 1) for x in r['nf_dB']])
        for t in r['tt7'] + r['tt28']:
            print(f"  pin {t['pin']:4} fund {t['fund']:6.1f} im3 {t['im3']:7.1f} im2 {t['im2_sum']:7.1f}/{t['im2_diff']:7.1f} IIP3 {t['iip3']:5.1f} IIP2 {t['iip2']:5.1f}/{t['iip2_diff']:5.1f}")
        print(" stability:", r['min_re_z'], r['kick'])
