"""Sensitivity: push-pull stopper option (R115/R116 0/22/47) and R112 (220/330 is NOT an option; only 220 shown) with routed-track capacitance. SIMULATION."""
import json, os
from concurrent.futures import ProcessPoolExecutor
import stackup_rc2b as S, charb_study as C, tmc
from tmc2 import D, refine
def scr(a):
    st, rspp, T = a; S.install(st); k = dict(C.PROTO_OPT, RSPP=rspp, _temp=T, **C.LOWCORNER)
    r = C._proto_reg((f"{st} | RSPP {rspp} | low corner | {T} C", k, dict(C.MODELS)["limits"])); return r
def fl(a):
    st, rspp, mn = a; S.install(st); P = dict(D); P.update(C.PROTO_OPT, RSPP=rspp); P.update(dict(C.MODELS)[mn]); r = tmc.ac(refine(P)); return dict(case=f"{st} | RSPP {rspp} | {mn}", flat=r["flat_1_30"])
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        A = list(ex.map(scr, [(s, r, T) for s in ("JLC04161H-7628", "JLC04161H-3313") for r in (0.0, 22.0, 47.0) for T in (25, 60)]))
        B = list(ex.map(fl, [(s, r, m) for s in ("JLC04161H-7628", "JLC04161H-3313") for r in (0.0, 22.0, 47.0) for m in ("typical", "limits")]))
    for r in A: print(f"{r['case']:48s} {r['screen']:.4f} @ {r['f_MHz']:.0f} MHz >1: {r['above1']}")
    for r in B: print(f"{r['case']:48s} flat {r['flat']:.3f}")
    json.dump(dict(screen=A, flat=B), open("results_rc2b_stackup_pp.json", "w"), indent=1)
