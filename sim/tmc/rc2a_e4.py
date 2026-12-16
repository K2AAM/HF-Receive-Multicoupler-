#!/usr/bin/env python3
"""E.4 rc2a OPT population (R112 = 220 ohm, R115 / R116 = 22 ohm, reverse-VBE clamps D102-D104 and D201-D502, film LF extensions):
overload stress and Monte-Carlo tolerance analysis on the E.4 netlist (tmc2.net).  SIMULATION ONLY - estimated parasitics, nothing measured.

  stress : single tone at ANT A (front end in the default state), 2 / 7 / 28 MHz, +20 / +27 / +30 dBm available, for the four transistor
           model sets plus the follower current -15 %, -> worst reverse base-emitter voltage of Q101, Q102, Q103 and output follower 1, and the
           clamp-string sense current.  Ratings: 2N3866 VEBO 3.5 V, 2N5160 VEBO 4.0 V (data sheets).  Same method as charb_study.stressq.
  perf N : Monte Carlo of gain / flatness / match / NF.
  stab N : Monte Carlo of the nine-jack scaled-norm screen, no-FE basis (design record section 24), 30-300 MHz and 300 MHz-1 GHz.
Tolerance model (uniform, independent; ASSUMED from the BOM classes, not measured):
  R112 220 +-1 % (MF 1 %), R115/R116 22 +-1 %, output stoppers 100 +-1 %, output resistors 47 +-1 %, split line 12 +-5 % (PR01 5 %),
  follower current +-10 % (VBE / hFE / divider spread), push-pull current +-15 % (RV106 drift after setting), T1 leakage +-30 %,
  T1 magnetising L +-25 %, chokes +-20 %, film / ceramic coupling capacitors +-20 %, bus wiring inductance +-30 %,
  transistor model set drawn from {typical, limits, fast, 2N5160 set B}, temperature 0-60 C.
Usage: python3 rc2a_e4.py stress | perf N | stab N      -> results_rc2a_<mode>.json"""
import os, sys, json, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc3, charb_study as C
from tmc2 import D, refine
MOD = dict(C.MODELS)
BASE = dict(C.PROTO_OPT)                     # OPT, FE in, R112 220, RSPP 22, DBE / DQ1 / DQ23 clamps fitted

def _stress(a):
    n, k, f, pin = a; P = dict(D); P.update(k); P = refine(P)
    try: r = C.overload(P, f, pin)
    except Exception as e: r = dict(error=str(e)[-160:])
    r.update(case=n); return r

def draw(rng):
    u = lambda lo, hi: float(rng.uniform(lo, hi))
    k = dict(BASE)
    k.update(RSQ1=220*u(.99, 1.01), RSPP=22*u(.99, 1.01), RSTOP=100*u(.99, 1.01), RO=47*u(.99, 1.01), RDIST=12*u(.95, 1.05),
             IO=BASE["IO"]*u(.9, 1.1), IQPP=D["IQPP"]*u(.85, 1.15), TLK=BASE["TLK"]*u(.7, 1.3), TLP=BASE["TLP"]*u(.75, 1.25),
             LCH=D["LCH"]*u(.8, 1.2), LBUS=D["LBUS"]*u(.7, 1.3))
    for c in ("CIN", "CBUS", "CIB", "COUT"): k[c] = BASE[c]*u(.8, 1.2)
    mn = ["typical", "limits", "fast", "2N5160 set B"][int(rng.integers(4))]
    k.update(MOD[mn]); return k, mn, u(0, 60)

def _perf(seed):
    rng = np.random.default_rng(seed); k, mn, T = draw(rng)
    if seed == 0: k, mn, T = dict(BASE), "typical", None
    P = dict(D); P.update(k)
    if T is not None: P["XLIB"] = P.get("XLIB", "") + f"\n.temp {T:.1f}\n"
    try:
        P = refine(P); r = tmc.ac(P); nf = tmc.noise(P)
        return dict(seed=seed, model=mn, temp=T, flat_1_30=r["flat_1_30"], flat_0p1_30=r["flat_0p1_30"], g7=r["gain_dB"][2], g30=r["gain_dB"][4],
                    s11=r["s11_worst"], s22=r["s22_worst"], nf7=nf[1], isup_mA=P["_dc"]["isup_mA"])
    except Exception as e: return dict(seed=seed, error=str(e)[-200:])

def _stab(seed):
    rng = np.random.default_rng(1000 + seed); k, mn, T = draw(rng)
    P = dict(D); P.update(k); P["FE"] = False; P["XLIB"] = P.get("XLIB", "") + f"\n.temp {T:.1f}\n"
    t0 = time.time()
    try:
        P = refine(P); f, S = tmc3.smatrix(P, f0=20e6, f1=1e9, ppd=60); g = tmc3.scaled_norm(S)
        b = (f >= 30e6) & (f <= 300e6)
        return dict(seed=seed, model=mn, temp=T, screen=float(g[b].max()), f_MHz=float(f[b][g[b].argmax()]/1e6), above1=int((g[b] > 1).sum()),
                    screen_300_1000=float(g[f > 300e6].max()), s=round(time.time() - t0, 1))
    except Exception as e: return dict(seed=seed, error=str(e)[-200:])

def pct(x, q): return float(np.percentile(x, q))
if __name__ == "__main__":
    mode = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        if mode == "stress":
            cases = [(mn, dict(BASE, **m)) for mn, m in C.MODELS] + [("typical, Io -15 %", dict(BASE, IO=BASE["IO"]*0.85))]
            R = list(ex.map(_stress, [(n, k, f, p) for n, k in cases for f in (2e6, 7e6, 28e6) for p in (20.0, 27.0, 30.0)]))
            for r in R: print(f"{r['case']:20s} " + (r['error'] if 'error' in r else f"{r['f_MHz']:3.0f} MHz {r['pin']:+5.1f} dBm | Q101 {r['q1_rev']:+.2f} Q102 {r['q2_rev']:+.2f} Q103 {r['q3_rev']:+.2f} foll {r['qo_rev']:+.2f} V | clamp {r['clamp_sense_peak_mA']:.0f} mA pk"), flush=True)
            ok = [r for r in R if 'error' not in r]
            summ = {p: dict(q101=max(r['q1_rev'] for r in ok if r['pin'] == p), q102=max(r['q2_rev'] for r in ok if r['pin'] == p),
                            q103=max(r['q3_rev'] for r in ok if r['pin'] == p), follower=max(r['qo_rev'] for r in ok if r['pin'] == p)) for p in (20.0, 27.0, 30.0)}
            print("worst reverse VBE by level:", summ); R = dict(doc=__doc__, cases=R, worst=summ, errors=len(R) - len(ok))
        elif mode == "perf":
            R = list(ex.map(_perf, range(N))); ok = [r for r in R if 'error' not in r]
            fl = np.array([r['flat_1_30'] for r in ok])
            summ = dict(n=len(ok), errors=len(R) - len(ok), flat_median=pct(fl, 50), flat_p95=pct(fl, 95), flat_max=float(fl.max()),
                        frac_over_0p25=float((fl > 0.25).mean()), frac_over_0p40=float((fl > 0.40).mean()),
                        g7_range=[min(r['g7'] for r in ok), max(r['g7'] for r in ok)], s11_worst=max(r['s11'] for r in ok), s22_worst=max(r['s22'] for r in ok),
                        nf7_range=[min(r['nf7'] for r in ok), max(r['nf7'] for r in ok)], isup_range=[min(r['isup_mA'] for r in ok), max(r['isup_mA'] for r in ok)],
                        flat_by_model={m: [round(pct([r['flat_1_30'] for r in ok if r['model'] == m], 50), 3), round(max([r['flat_1_30'] for r in ok if r['model'] == m]), 3)] for m in MOD if any(r['model'] == m for r in ok)})
            print(summ); R = dict(doc=__doc__, summary=summ, runs=R)
        elif mode == "stab":
            R = list(ex.map(_stab, range(N))); ok = [r for r in R if 'error' not in r]
            sc = np.array([r['screen'] for r in ok])
            summ = dict(n=len(ok), errors=len(R) - len(ok), screen_median=pct(sc, 50), screen_p95=pct(sc, 95), screen_max=float(sc.max()),
                        n_over_1=int((sc > 1).sum()), worst=max(ok, key=lambda r: r['screen']), edge_300_1000_max=max(r['screen_300_1000'] for r in ok),
                        by_model={m: round(max([r['screen'] for r in ok if r['model'] == m]), 4) for m in MOD if any(r['model'] == m for r in ok)})
            print(summ); R = dict(doc=__doc__, summary=summ, runs=R)
    json.dump(R, open(os.path.join(HERE, f"results_rc2a_{mode}.json"), "w"), indent=1, default=float)
