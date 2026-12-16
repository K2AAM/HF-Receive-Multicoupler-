#!/usr/bin/env python3
"""Revision E.4 analyses. Builds on reve3.py (the E.3 circuit, parasitic model and stability tools) and adds: Nexperia's own PXT2222A model beside the Philips-era set used in E.3,
frequency-selective damping networks at the port stoppers, and the comparisons that decide what E.4 is. Usage: python3 reve4.py <part> [...]; JOBS=n sets the number of processes.
Results go to results_e4_<part>.json."""
import sys, os, re, json, copy
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mc2, reve3
from reve3 import P_, E3, perf, smatrix, scaled_norm, VARIANTS, variant, board3, pzscan, terminated
NXLIB = open(os.path.join(HERE, "models_e4.lib")).read()
def save(part, obj): json.dump(obj, open(os.path.join(HERE, f"results_e4_{part}.json"), "w"), indent=1, default=float)
def load(part): return json.load(open(os.path.join(HERE, f"results_e4_{part}.json")))
def nx(**scale):
    """Library text for Nexperia's PXT2222A model with parameters multiplied (TF=1.2 means TF x 1.2); RBC=value replaces the current-dependent base resistance by a constant."""
    t = NXLIB
    if 'RBC' in scale: rb = scale.pop('RBC'); assert "RB=120 IRB=0.001 RBM=6.2" in t; t = t.replace("RB=120 IRB=0.001 RBM=6.2", f"RB={rb}")
    for k, v in scale.items():
        m = re.search(r"\b%s=([-+0-9.eE]+)" % k, t); assert m, k; t = t.replace(m.group(0), f"{k}={float(m.group(1))*v:.5g}", 1)
    return t
# transistor model cases: (label, parameters to merge into P). "PH" = the Philips-era PZT2222A set used in E.3; "NX" = Nexperia's own PXT2222A file
SL = [v for v in VARIANTS if v.startswith("slow: TF")][0]
def tm(name):
    if name == "PH": return {}
    if name == "PH slow": return dict(Q='QPXTV', XLIB=variant('QPXTV', **VARIANTS[SL]))
    if name == "PH fast": return dict(Q='QPXTV', XLIB=variant('QPXTV', TF=0.7))
    if name == "PH Cc max": return dict(Q='QPXTV', XLIB=variant('QPXTV', CJC=2.5))
    if name == "NX": return dict(Q='QPXTN', XLIB=nx())
    if name == "NX slow": return dict(Q='QPXTN', XLIB=nx(TF=1.25))          # fT at 20 mA down to about the 300 MHz data-sheet minimum
    if name == "NX fast": return dict(Q='QPXTN', XLIB=nx(TF=0.7))
    if name == "NX rb 6": return dict(Q='QPXTN', XLIB=nx(RBC=6.2))
    if name == "NX rb 30": return dict(Q='QPXTN', XLIB=nx(RBC=30))
    if name == "NX rb 120": return dict(Q='QPXTN', XLIB=nx(RBC=120))
    raise KeyError(name)
TMS = ("PH", "PH slow", "NX", "NX slow", "NX fast", "NX rb 6")
def _edge(a):
    """Band-edge figures for one candidate and one transistor model, E.3 parasitic model as routed: nine-jack scaled norm 20 to 250 MHz, gain peak, gain at 7 and 30 MHz."""
    name, k, t = a
    try:
        P = P_(dict(), **E3(**dict(k, **tm(t)))); f, S = smatrix(P, f0=20e6, f1=250e6, ppd=80); g = scaled_norm(S); i = int(np.argmax(g)); s21 = abs(S[:, 1, 0]); j = int(np.argmax(s21))
        f2, S2 = smatrix(P, f0=7e6, f1=30.2e6, ppd=3)
        return dict(case=name, model=t, norm=float(g[i]), f_norm_MHz=float(f[i]/1e6), peak_dB=float(20*np.log10(s21[j])), f_peak_MHz=float(f[j]/1e6), g7=float(20*np.log10(abs(S2[0, 1, 0]))), g30=float(20*np.log10(abs(S2[-1, 1, 0]))),
                    rev_dB=float(20*np.log10(np.abs(S[:, 0, 1:]).max())))
    except Exception as e: return dict(case=name, model=t, error=str(e)[-160:])
def edge(ex, cands, models=TMS):
    R = list(ex.map(_edge, [(n, k, t) for n, k in cands for t in models]))
    for n, k in cands:
        s = f"{n[:34]:34s}"
        for r in [r for r in R if r['case'] == n]: s += f" | {r['model']}: " + (r['error'][-40:] if 'error' in r else f"{r['norm']:.2f}@{r['f_norm_MHz']:.0f} pk{r['peak_dB']:+.1f} g30{r['g30']:+.1f}")
        print(s, flush=True)
    return R
def _perf(a):
    name, k, t = a; r = perf(P_(dict(), **dict(k, **tm(t)))); r.update(case=name, model=t); return r
def perfs(ex, cands, models=("PH", "NX")):
    R = list(ex.map(_perf, [(n, k, t) for n, k in cands for t in models]))
    for r in R:
        try: print(f"{r['case'][:34]:34s} {r['model']:8s} gain 7/30 {r['gain']['7']:+.2f} {r['gain']['30']:+.2f} flat {r['flat_1_30']:.2f} S11 {-r['s11_worst']:.1f} S22 {-r['s22_worst']:.1f} iso {r['iso_adj_min']:.0f} NF {r['nf']['1']:.1f}/{r['nf']['7']:.1f}/{r['nf']['30']:.1f} IIP3 {r['tt_7']['iip3']:.1f}/{r['tt_28']['iip3']:.1f} IIP2 {r['tt_7']['iip2']:.0f}/{r['tt_28']['iip2']:.0f}", flush=True)
        except Exception as e: print(r['case'], r['model'], "ERR", str(e)[:80], flush=True)
    return R
# damping candidates at the port stoppers: (label, parameters)
TRAP = lambda R, L, C, ri: dict(RI=ri, PNET=dict(kind='RLC', R=R, L=L, C=C))
RL = lambda R, L, ri: dict(RI=ri, PNET=dict(kind='RL', R=R, L=L))
def part_model(ex):
    """The E.3 circuit as built under each transistor model: in-band performance (no track model) and band-edge stability figures (as routed)."""
    c = [("E.3 as built", {})]; R = dict(perf=perfs(ex, c, models=("PH", "PH slow", "PH Cc max", "NX", "NX slow", "NX fast", "NX rb 6", "NX rb 30", "NX rb 120")), edge=edge(ex, c + [("E.3 with 100 ohm port stoppers", dict(RI=100))], models=("PH", "PH slow", "NX", "NX slow", "NX fast", "NX rb 6", "NX rb 30", "NX rb 120")))
    save("model", R)
def part_damp1(ex):
    """First pass over frequency-selective damping at the port stoppers: band-edge figures under six transistor model cases."""
    c = [("control: 220 ohm (E.3)", {}), ("100 ohm alone", dict(RI=100)), ("100 + trap 150R//220n//33p", TRAP(150, 220e-9, 33e-12, 100)), ("68 + trap 180R//220n//33p", TRAP(180, 220e-9, 33e-12, 68)), ("68 + trap 220R//150n//47p", TRAP(220, 150e-9, 47e-12, 68)),
         ("47 + trap 220R//220n//33p", TRAP(220, 220e-9, 33e-12, 47)), ("100 + 150R//560n", RL(150, 560e-9, 100)), ("68 + 220R//680n", RL(220, 680e-9, 68)), ("68 + 180R//1u", RL(180, 1e-6, 68))]
    save("damp1", edge(ex, c))
if __name__ == "__main__":
    parts = sys.argv[1:]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in parts: print("====", p, flush=True); globals()["part_" + p](ex)
