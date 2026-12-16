#!/usr/bin/env python3
"""Would the 47-ohm push-pull base stoppers (found during E.4-M modular work) benefit the MONOLITHIC E.4 (branch amc21-revE4)?
SIMULATION ONLY, estimated parasitics; the monolithic branch is NOT modified - this script builds the exact E.4 netlist
(mod2_e4m.mod_net with _opt=None reproduces tmc2.net, the E.4 basis) and adds RSPP where asked.

For OPT and REF, with and without RSPP = 47 ohm (and 22 ohm):
  perf : gain 7 / 30 MHz, flatness 1-30 MHz for typical / limits / fast 2N3866 sets, NF 1 / 7 / 30 MHz (typical)
  stab : nine-jack scaled-norm screen 30-300 MHz, no-FE basis (as E.4 section 24), slow-corner (limits) transistors, nominal tolerances
         and the low-tolerance corner (R112 198, stoppers 95, T1 leakage -30 %, chokes -20 %), 25 C and 60 C.
"""
import os, sys, json, contextlib, io
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import stab_campaign_e4m as S, tmc, tmc3
from charb_study import MODELS
MOD = dict(MODELS)
LOW = dict(RSQ1=198.0, RSTOP=95.0, TLK=None, LCH=176e-6)

def mono(base, **kw):
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(base, _opt=None, _scale=1.0, **kw)
    return P

def perf():
    out = []
    for b in ("OPT", "REF"):
        for pp in (None, 22.0, 47.0):
            row = dict(base=b, RSPP=pp)
            for mn in ("typical", "limits", "fast"):
                P = mono(b, **({} if pp is None else dict(RSPP=pp)), **MOD[mn]); a = tmc.ac(P)
                row[mn] = dict(flat=round(a["flat_1_30"], 3), g7=round(a["gain_dB"][2], 2), g30=round(a["gain_dB"][4], 2), s11=round(a["s11_worst"], 1))
                if mn == "typical": row["nf"] = [round(x, 2) for x in tmc.noise(P)]
            out.append(row); print(row, flush=True)
    return out

def _stab(a):
    b, pp, corner, T = a
    kw = dict(FE=False, **MOD["limits"])
    if pp: kw["RSPP"] = pp
    if corner == "low":
        with contextlib.redirect_stdout(io.StringIO()): P0 = S.build(b, _opt=None)
        kw.update(RSQ1=198.0, RSTOP=95.0, TLK=P0["TLK"]*0.7, LCH=176e-6)
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(b, _opt=None, **kw)
    P["_temp"] = T
    f, Sm, ports = S.smat(P, f1=1e9); g = tmc3.scaled_norm(Sm); band = (f >= 30e6) & (f <= 300e6)
    return dict(base=b, RSPP=pp, corner=corner, temp=T, screen=round(float(g[band].max()), 4), f_MHz=round(float(f[band][g[band].argmax()]/1e6), 1),
                above1=int((g[band] > 1).sum()))

if __name__ == "__main__":
    R = dict(doc=__doc__, perf=perf())
    jobs = [(b, pp, c, T) for b in ("OPT", "REF") for pp in (None, 22.0, 47.0) for c in ("nominal", "low") for T in (25, 60)]
    with ProcessPoolExecutor(2) as ex: R["stab"] = list(ex.map(_stab, jobs))
    for r in R["stab"]: print(r)
    json.dump(R, open(os.path.join(HERE, "results_e4_ppstop_compare.json"), "w"), indent=1, default=float)
