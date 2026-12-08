import json,sys
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'results_v1.json'))
for k,r in d.items():
    print(f"== {k}: {r['supply_V']} V {r['supply_A']*1e3:.0f} mA {r['power_W']:.1f} W  port {r['i_port_mA']:.0f} mA")
    print(" f(MHz)  gain   s11   s22  iso_same iso_other iso_o-i")
    for i,f in enumerate(r['freqs']):
        print(f" {f/1e6:6.2f} {r['gain_dB'][i]:6.2f} {r['s11_dB'][i]:6.1f} {r['s22_dB'][i]:6.1f} {r['iso_same_dB'][i]:7.1f} {r['iso_other_dB'][i]:7.1f} {r['iso_out_in_dB'][i]:7.1f}")
    print(" NF 1/7/30 MHz:", [round(x,1) for x in r['nf_dB']])
    for t in r['tt']+r['tt28']:
        print(f"  pin {t['pin']:4} fund {t['fund']:6.1f} im3 {t['im3']:7.1f} im2 {t['im2_sum']:7.1f}  IIP3 {t['iip3']:5.1f} IIP2 {t['iip2']:5.1f} OIP3 {t['oip3']:5.1f}")
