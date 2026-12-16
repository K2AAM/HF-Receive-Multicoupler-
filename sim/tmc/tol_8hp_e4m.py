#!/usr/bin/env python3
"""E.4-M accepted configuration (owner, 2026-12-16 12:40): 8 HP DA-02 pitch (40.64 mm), PA-01 on BP-01, DIN 41612 type 2C,
47 ohm push-pull base stoppers.  Monte-Carlo TOLERANCE analysis (SIMULATION, estimated parasitics, nothing measured):

  perf : OPT and REF gain flatness 1-30 MHz (objective 0.25 dB) and 0.1-30 MHz, gain at 7 / 30 MHz, NF, over random component
         tolerances, transistor model sets, parasitic scale and temperature.
  stab : nine-jack scaled-norm screen (30-300 MHz and >300 MHz), no-FE (discriminating basis), with the same tolerance draws.

Tolerance model (uniform distributions, independent; ASSUMED - matches the BOM classes, not measured):
  R112 (RSQ1) 220 +-5 %, PP stoppers (RSPP) 47 +-5 %, output stoppers (RSTOP) 100 +-5 %, RO 47 +-1 %, RDIST 12 +-1 %,
  T1 leakage (TLK) +-30 %, T1 magnetising L (TLP) +-25 %, chokes (LCH) +-20 %, coupling / bypass capacitors (CIN, CBUS, CIB, COUT) +-20 %,
  interconnect parasitic scale (_scale) 0.7-1.3, transistor set drawn from {typical, limits, fast}, temperature 0-60 C (perf: also 25 C).
Usage: python3 tol_8hp_e4m.py perf N | stab N      (results_tol_8hp_e4m_<mode>.json)
"""
import os, sys, json, time, contextlib, io
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import stab_campaign_e4m as S, tmc, tmc3, mod2_e4m as M
from charb_study import MODELS
MOD = dict(MODELS)
PITCH = 40.64
ACCEPTED = dict(RSPP=47.0, _pitch_mm=PITCH)

def draw(base, rng):
    D = dict(M.D); D.update(M.BASES[base])
    u = lambda lo, hi: float(rng.uniform(lo, hi))
    kw = dict(RSQ1=220*u(.95, 1.05), RSPP=47*u(.95, 1.05), RSTOP=100*u(.95, 1.05), RO=47*u(.99, 1.01), RDIST=12*u(.99, 1.01),
              TLK=D["TLK"]*u(.7, 1.3), TLP=D["TLP"]*u(.75, 1.25), LCH=D["LCH"]*u(.8, 1.2))
    for c in ("CIN", "CBUS", "CIB", "COUT"):
        if c in D: kw[c] = D[c]*u(.8, 1.2)
    mn = ["typical", "limits", "fast"][int(rng.integers(3))]
    return kw, mn, u(0.7, 1.3), u(0, 60)

def _perf(a):
    base, seed = a; rng = np.random.default_rng(seed)
    kw, mn, sc, T = draw(base, rng)
    if seed == 0: kw, mn, sc, T = dict(RSPP=47.0), "typical", 1.0, None      # nominal reference
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(base, _pitch_mm=PITCH, _scale=sc, **MOD[mn], **kw)
    if T is not None: P["XLIB"] = P.get("XLIB", "") + f"\n.temp {T:.1f}\n"
    try:
        r = tmc.ac(P)
        return dict(base=base, seed=seed, model=mn, scale=sc, temp=T, kw=kw, flat_1_30=r["flat_1_30"], flat_0p1_30=r["flat_0p1_30"],
                    g1=r["gain_dB"][1], g7=r["gain_dB"][2], g30=r["gain_dB"][4], s11=r["s11_worst"], s22=r["s22_worst"])
    except Exception as e:
        return dict(base=base, seed=seed, error=str(e)[-200:])

def _stab(a):
    base, seed = a; rng = np.random.default_rng(1000 + seed)
    kw, mn, sc, T = draw(base, rng)
    sc = max(sc, 1.0)                    # stability: parasitics never below nominal (conservative)
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(base, FE=False, _pitch_mm=PITCH, _scale=sc, **MOD[mn], **kw)
    P["_temp"] = T
    t0 = time.time()
    try:
        f, Sm, ports = S.smat(P, f1=1e9)
        g = tmc3.scaled_norm(Sm); b = (f >= 30e6) & (f <= 300e6); b2 = f > 300e6
        return dict(base=base, seed=seed, model=mn, scale=sc, temp=T, kw=kw, screen=float(g[b].max()), f_MHz=float(f[b][g[b].argmax()]/1e6),
                    screen_above_300=float(g[b2].max()), s=round(time.time() - t0, 1))
    except Exception as e:
        return dict(base=base, seed=seed, error=str(e)[-200:])

def summarise(R, key):
    out = {}
    for b in ("OPT", "REF"):
        v = np.array([r[key] for r in R if r["base"] == b and "error" not in r])
        if len(v): out[b] = dict(n=len(v), min=float(v.min()), median=float(np.median(v)), p95=float(np.percentile(v, 95)), max=float(v.max()))
    return out

if __name__ == "__main__":
    mode, n = sys.argv[1], int(sys.argv[2])
    jobs = [(b, s) for b in ("OPT", "REF") for s in range(n)]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(_perf if mode == "perf" else _stab, jobs))
    summ = {k: summarise(R, k) for k in (("flat_1_30", "flat_0p1_30", "g30", "s11") if mode == "perf" else ("screen", "screen_above_300"))}
    errs = [r for r in R if "error" in r]
    json.dump(dict(note=__doc__, summary=summ, errors=len(errs), runs=R), open(os.path.join(HERE, f"results_tol_8hp_e4m_{mode}.json"), "w"), indent=1, default=float)
    print(json.dumps(summ, indent=1)); print("errors", len(errs), errs[:3])
    if mode == "perf":
        for b in ("OPT", "REF"):
            bad = sorted([r for r in R if r["base"] == b and "error" not in r], key=lambda r: -r["flat_1_30"])[:3]
            for r in bad: print(b, "worst", round(r["flat_1_30"], 3), r["model"], round(r["scale"], 2), r["temp"] and round(r["temp"]), {k: round(v, 9 if v < 1e-3 else 1) for k, v in r["kw"].items()})
