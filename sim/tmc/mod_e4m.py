#!/usr/bin/env python3
"""E.4-M (modular) interconnect study: the E.4 TMC netlist (tmc2.net) with the module connectors and backplane inserted, run through the
same nine-jack stability screen (tmc3.smatrix / scaled_norm, 20-600 MHz) and the same small-signal metrics (tmc.ac, tmc.noise).

Where the connectors sit (E.4-M architecture, docs/amc21-revE4M-interface.md):
  FE-01 -> PA-01   front-end output (FEOUT) into the preamplifier's T1 primary          : connector 'cin'
  PA-01 -> BP-01   preamplifier output coupling capacitor to the distribution node DIST  : connector 'cpo'
  BP-01 -> DA-02   each half-line feed (BUS1..4) into a dual-output amplifier card      : connector 'cda' (x4), plus backplane trace
  outputs          BNC mounted on the DA-02 card: no connector in the RF path
Each connector is a series loop inductance (signal pin plus its ground return, the ground pins being in parallel) with half its pin
capacitance at each end. Supply pins are not modelled: every card keeps its own local decoupling (as in E.4), so a few nH of supply-pin
inductance is behind 0.1 uF + choke and does not reach the RF nodes.

Connector parasitics are ESTIMATES from geometry (loop of a pin of the given length over its ground pins), not maker data and not
measured; the study brackets them with a pessimistic case. Every result is a simulation prediction.
"""
import os, sys, json, re
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc2, tmc3
from tmc2 import D, refine
from charb_study import REF, OPT, MODELS
_base_net = tmc2.net
CONN = {   # name: (loop L, total C) per RF connection, and backplane trace length to each DA card (mm)
    "E.4 monolithic (no connectors)": None,
    "DIN 41612 type M, 50 ohm coax contacts": dict(L=1.5e-9, C=0.3e-12),
    "DIN 41612 type C, signal pin between ground pins (G-S-G)": dict(L=8e-9, C=0.8e-12),
    "0.156 in card edge, signal between two ground contacts": dict(L=12e-9, C=1.2e-12),
    "pessimistic: 25 nH / 2 pF (single distant ground contact)": dict(L=25e-9, C=2.0e-12),
}
TRACE_NH_PER_MM = 0.30   # 50 ohm microstrip on FR-4 over a ground plane: Z0 / v ~ 50 / 1.7e8 m/s
def mod_net(P, src="50", load="50"):
    s = _base_net(P, src, load); c = P.get('_conn')
    if not c: return s
    L, C = c['L'], c['C']
    # FE-01 -> PA-01: the 10 nH link LLK1 feout -> tfe becomes the connector
    s = s.replace("LLK1 feout tfe 10n\n", f"LCIN feout xcin {L}\nRCIN xcin tfe 0.02\nCCIN1 feout 0 {C/2}\nCCIN2 tfe 0 {C/2}\n")
    # PA-01 -> BP-01: after the output coupling capacitor
    s = re.sub(r"CP7 o (\S+) (\S+)\n", lambda m: f"CP7 o xpo {m.group(2)}\nCCPO1 xpo 0 {C/2}\nLCPO xpo {m.group(1)} {L}\nCCPO2 {m.group(1)} 0 {C/2}\n", s, count=1)
    # BP-01 -> DA-02: each pair feed = backplane trace + connector, with the pin capacitance at the card side
    lt = P.get('_trace_mm', 40.0) * TRACE_NH_PER_MM * 1e-9
    s = re.sub(r"LBU(\d+) (\S+) bus(\d+) (\S+)\n", lambda m: f"LBU{m.group(1)} {m.group(2)} bus{m.group(3)} {lt + L:.4g}\nCCDA{m.group(1)} bus{m.group(3)} 0 {C}\n", s)
    return s
tmc2.net = mod_net; tmc.net = mod_net; tmc3.net = mod_net
def _st(a):
    n, k = a; P = dict(D); P.update(k)
    try:
        P = refine(P); f, S = tmc3.smatrix(P, f1=600e6); g = tmc3.scaled_norm(S); i = int(np.argmax(g))
        refl = np.abs(np.array([np.diag(s) for s in S])).max(axis=1); kr = int(np.argmax(refl))
        s21 = 20*np.log10(abs(S[:, 1, 0])); j = int(np.argmax(s21))
        mb = (f >= 30e6) & (f <= 300e6); ib = int(np.argmax(np.where(mb, g, -1)))
        m5 = f <= 500e6; i5 = int(np.argmax(np.where(m5, g, -1)))
        return dict(case=n, norm_30_300=float(g[ib]), f_norm_30_300_MHz=float(f[ib]/1e6), norm_lt500=float(g[i5]), f_norm_lt500_MHz=float(f[i5]/1e6), n_above_1=int((g > 1.0).sum()), norm=float(g[i]), f_norm_MHz=float(f[i]/1e6), refl=float(refl[kr]), f_refl_MHz=float(f[kr]/1e6), s21_peak=float(s21[j]), f_s21_MHz=float(f[j]/1e6))
    except Exception as e: return dict(case=n, error=str(e)[-300:])
def _pf(a):
    n, k = a; P = dict(D); P.update(k)
    try:
        P = refine(P); r = dict(case=n, ac=tmc.ac(P), nf=tmc.noise(P), dc=P['_dc']); return r
    except Exception as e: return dict(case=n, error=str(e)[-300:])
BASE = {"OPT": dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1, DQ23=1), "REF": dict(REF, FE=True, RSQ1=220.0)}
if os.environ.get("NOFE"):   # E.4 screen without the front end (antenna jack straight into T1): the front end's lossless stopband pins the
    # nine-port scaled norm at 0.999 above ~300 MHz, which hides any margin change; without it the screen discriminates (E.4 section 24 basis)
    BASE = {k + " no-FE": dict(v, FE=False) for k, v in BASE.items()}
def cases_stab():
    c = []
    for asm, b in BASE.items():
        for cn, cv in CONN.items():
            for mn, m in MODELS:
                c.append((f"{asm} | {cn} | {mn}", dict(b, _conn=cv, _trace_mm=40.0, **m)))
    # longer backplane runs (a wider card pitch), card-edge connector, OPT
    for tm in (80.0, 160.0):
        for mn, m in MODELS: c.append((f"OPT | 0.156 in card edge, trace {tm:.0f} mm | {mn}", dict(BASE[next(iter(BASE))], _conn=CONN["0.156 in card edge, signal between two ground contacts"], _trace_mm=tm, **m)))
    return c
def cases_perf():
    return [(f"{asm} | {cn}", dict(b, _conn=cv, _trace_mm=40.0)) for asm, b in BASE.items() for cn, cv in CONN.items()]
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "both"
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        if what in ("perf", "both"):
            R = list(ex.map(_pf, cases_perf())); json.dump(R, open(os.path.join(HERE, "results_mod_e4m_perf.json"), "w"), indent=1, default=float)
            for r in R:
                if 'error' in r: print(r['case'], r['error'][-120:]); continue
                a = r['ac']; print(f"{r['case'][:80]:80s} g7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} pk {a['gain_peak_above_band']:+.1f}@{a['f_peak_MHz']:.0f} NF {r['nf'][0]:.1f}/{r['nf'][1]:.1f}/{r['nf'][2]:.1f}", flush=True)
        if what in ("stab", "both"):
            R = list(ex.map(_st, cases_stab())); json.dump(R, open(os.path.join(HERE, "results_mod_e4m_stab" + ("_nofe" if os.environ.get("NOFE") else "") + ".json"), "w"), indent=1, default=float)
            for r in R: print(f"{r['case'][:96]:96s} " + (r['error'][-80:] if 'error' in r else f"norm 30-300 MHz {r['norm_30_300']:.3f} @ {r['f_norm_30_300_MHz']:.0f} | norm<=500MHz {r['norm_lt500']:.3f} @ {r['f_norm_lt500_MHz']:.0f} | pts>1 {r['n_above_1']} | norm to 600 {r['norm']:.3f} @ {r['f_norm_MHz']:.0f} | |Sii| max {r['refl']:.2f} @ {r['f_refl_MHz']:.0f} | S21 pk {r['s21_peak']:+.1f} @ {r['f_s21_MHz']:.0f}"), flush=True)
