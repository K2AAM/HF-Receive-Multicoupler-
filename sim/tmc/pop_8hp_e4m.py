#!/usr/bin/env python3
"""Accepted configuration (8 HP pitch, 47 ohm push-pull stoppers, type 2C, PA-01 on BP-01): 2 / 4 / 8-output populations with and
without the E.4 dummy loads - nine-jack screen (no-FE basis, 'limits' 2N3866, parasitics x1.3) and performance (typical, x1.0).
SIMULATION, estimated parasitics."""
import os, sys, json, contextlib, io
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stab_campaign_e4m as S, tmc, tmc3
from charb_study import MODELS
MOD = dict(MODELS)
POPS = (("8 outputs", {}), ("4 outputs, slots 1+3, no dummies", dict(_pop=(1, 3))), ("4 outputs, slots 1+3, dummies 2+4", dict(_pop=(1, 3), _dummy=(2, 4))),
        ("2 outputs, slot 1, dummy at 3", dict(_pop=(1,), _dummy=(3,))), ("2 outputs, slot 1, no dummy", dict(_pop=(1,))))
def job(a):
    b, pn, pk = a
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(b, FE=False, _pitch_mm=40.64, RSPP=47.0, **pk, **MOD["limits"])
    f, Sm, ports = S.smat(P, f1=1e9); g = tmc3.scaled_norm(Sm); band = (f >= 30e6) & (f <= 300e6)
    with contextlib.redirect_stdout(io.StringIO()): Q = S.build(b, _scale=1.0, _pitch_mm=40.64, RSPP=47.0, **pk)
    r = tmc.ac(Q)
    return dict(base=b, pop=pn, screen=round(float(g[band].max()), 4), f_MHz=round(float(f[band][g[band].argmax()]/1e6), 1),
                g7=round(r["gain_dB"][2], 2), g30=round(r["gain_dB"][4], 2), flat=round(r["flat_1_30"], 3), s11=round(r["s11_worst"], 1))
if __name__ == "__main__":
    J = [(b, pn, pk) for b in ("OPT", "REF") for pn, pk in POPS]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(job, J))
    for r in R: print(r)
    json.dump(dict(doc=__doc__, runs=R), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_pop_8hp_e4m.json"), "w"), indent=1)
