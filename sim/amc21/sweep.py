import amc, copy, sys
from concurrent.futures import ProcessPoolExecutor
def one(args):
    name, upd = args
    P = copy.deepcopy(amc.COOL); P.update(upd)
    o = amc.op('cool', 8, P)
    isup = abs(o['vcc#branch'])
    t = amc.twotone('cool', 8, P, 0, 7.0e6, 7.2e6, 0, 200e3)
    a = amc.ac('cool', 8, P, 0, [7e6, 30e6])
    return f"{name:34s} {P['VCC']*isup:5.1f} W port {1e3*(o['e1']/P['RE'] if not P.get('ISINK') else P['ISINK']):4.0f} mA  G {t['fund']:5.2f}  IIP3 {t['iip3']:5.1f}  IIP2 {t['iip2']:5.1f}  iso7 {a['iso_same_dB'][0]:5.1f} iso30 {a['iso_same_dB'][1]:5.1f}"
cases = [
 ("base 32mA R-load", {}),
 ("port 45mA (RE130)", dict(RE=130)),
 ("port 60mA (RE100)", dict(RE=100)),
 ("port isink 32mA", dict(ISINK=0.032)),
 ("port isink 45mA", dict(ISINK=0.045)),
 ("isink 32 + drv isink 40", dict(ISINK=0.032, ISINK2=0.040)),
 ("isink 32 + drv isink 80", dict(ISINK=0.032, ISINK2=0.080)),
 ("15V: port 40mA RE180,", dict(VCC=15, RE=180, REQ2=160, REQ1=470)),
 ("RO 47->RI 220 (more series)", dict(RI=220)),
 ("RBUS 0", dict(RBUS=0.01)),
]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, cases): print(r)
