import mc2, stab, copy, re
from concurrent.futures import ProcessPoolExecutor
def one(a):
    label, upd = a
    P = copy.deepcopy(mc2.BASE); P.update(upd)
    try:
        k = stab.kick(P); ks = f"kick {k[0]:7.4f} ({k[1]})"
    except Exception as e:
        m = re.search(r"time = ([-0-9.e+]+)", str(e)); ks = f"kick ABORT t={m.group(1) if m else '?'}"
    try:
        t7 = mc2.twotone(P, 7.0e6, 7.2e6, 0); t28 = mc2.twotone(P, 28.0e6, 28.2e6, 0)
        ds = f"7M IIP3 {t7['iip3']:5.1f} IIP2 {t7['iip2']:5.1f} | 28M IIP3 {t28['iip3']:5.1f} IIP2 {min(t28['iip2'],t28['iip2_diff']):5.1f}"
    except Exception as e:
        ds = "tt fail"
    return f"{label:28s} {ks:46s} {ds}"
cases = [("plain", {}), ("W 33", dict(RCW=33)), ("W 33 + 68", dict(RCW=33, RWS=68)), ("W 33 + 150", dict(RCW=33, RWS=150)),
         ("W 22 + 68", dict(RCW=22, RWS=68)), ("W 15", dict(RCW=15)), ("W 15 + 47", dict(RCW=15, RWS=47)), ("W 47 + 220", dict(RCW=47, RWS=220)),
         ("plain 40 mA", dict(IPORT=0.040)), ("plain 45 mA", dict(IPORT=0.045))]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, cases): print(r, flush=True)
