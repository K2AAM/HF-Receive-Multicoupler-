#!/usr/bin/env python3
"""Low-tolerance corner (R112 -10 %, stoppers -5 %, T1 leakage -30 %, chokes -20 %) and 60 C, slow 2N3866, no-FE, x1.3, with the
damping options that cost no NF (push-pull base stoppers) and with R112 330. Screen + explicit terminations (simulation)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stab_campaign_e4m as S
from charb_study import MODELS
from concurrent.futures import ProcessPoolExecutor
M = dict(MODELS)
LOW = dict(RSTOP=95.0, TLK=35e-9, LCH=176e-6)
C = []
for b in ("OPT", "REF"):
    for nm, kw in (("low corner, R112 198", dict(RSQ1=198.0)), ("low corner, R112 198 + PP stoppers 22R (-5 %)", dict(RSQ1=198.0, RSPP=20.9)),
                   ("low corner, R112 330 (-10 %: 297)", dict(RSQ1=297.0)), ("low corner, R112 297 + PP stoppers 20.9", dict(RSQ1=297.0, RSPP=20.9)),
                   ("low corner, R112 198 + PP stoppers 47R (-5 %)", dict(RSQ1=198.0, RSPP=44.7))):
        C.append((f"{b} | F corner damping | {nm} | no-FE | limits", b, dict(FE=False, **M["limits"], **LOW, **kw)))
        C.append((f"{b} | F corner damping | {nm} | 60 C | no-FE | limits", b, dict(FE=False, **M["limits"], **LOW, **kw, _post__temp=60)))
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(S._job2, C))
    json.dump(R, open(os.path.join(S.HERE, "results_corner_damping_e4m.json"), "w"), indent=1, default=float)
    for r in R: print(f"{r['case'][:80]:80s} screen {r.get('screen_30_300', 0):.3f}@{r.get('f_screen_MHz', 0):.0f} >1 pts {r.get('screen_points_above_1')}", r.get('error', ''))
