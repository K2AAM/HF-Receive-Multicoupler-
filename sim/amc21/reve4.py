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
DCANDS = [("control: 220 ohm (E.3)", {}), ("100 ohm alone", dict(RI=100)), ("100 + trap 150R//220n//33p", TRAP(150, 220e-9, 33e-12, 100)), ("100 + 150R//560n", RL(150, 560e-9, 100)), ("68 + 180R//1u", RL(180, 1e-6, 68)), ("150 + 100R//1u", RL(100, 1e-6, 150))]
def part_damp2(ex):
    """In-band cost of the damping candidates that passed the band-edge screen, under both transistor models (no track model, as in every performance table)."""
    save("damp2", perfs(ex, DCANDS))
PHTXT = re.search(r"^\.model MPZT2222A .*$", open(os.path.join(HERE, "models_e3.lib")).read(), re.M).group(0)
def hybrid(name, ph_from=None, nx_from=None):
    """A model that is one set with some parameters taken from the other: returns library text defining subcircuit QPXTH (c b e) with the E.3 package parasitics.
    ph_from: start from the Philips set and take these parameter names from the Nexperia file; nx_from: start from the Nexperia file and take these from the Philips set."""
    g = lambda txt, k: re.search(r"\b%s=([-+0-9.eEfpnumkMG]+)" % k, txt).group(1) if re.search(r"\b%s=" % k, txt) else None
    NXM = re.search(r"\.model MPXTN NPN\((.*?)\)", NXLIB, re.S).group(1).replace("\n+", " "); PHM = PHTXT.split("NPN", 1)[1]
    base, src, keys = (PHM, NXM, ph_from) if ph_from else (NXM, PHM, nx_from)
    for k in keys:
        v = g(src, k)
        if g(base, k) is not None: base = re.sub(r"\b%s=[-+0-9.eEfpnumkMG]+" % k, f"{k}={v}" if v is not None else "", base)
        elif v is not None: base += f" {k}={v}"
    if ph_from is None and any(k in ("RB",) for k in nx_from): base = re.sub(r"\bIRB=[-+0-9.eE]+|\bRBM=[-+0-9.eE]+", "", base)
    diode = "D1 bi ci DPXTH\n.model DPXTH D(IS=2.018E-12 N=1.111 BV=1000 IBV=0.001 RS=341.5)\n" if nx_from else ""
    return f".model MPXTH NPN({base.strip()})\n.subckt QPXTH c b e\nLB b bi 1.5n\nLE e ei 1.5n\nLC c ci 0.6n\nCPBE bi ei 0.1p\nCPBC ci bi 0.1p\nQ1 ci bi ei MPXTH\n{diode}.ends\n"
SWAP = [("Philips driver, Philips ports (E.3 as published)", dict()), ("Philips driver, Nexperia ports", dict(QP='QPXTN', XLIB=nx())), ("Nexperia driver, Philips ports", dict(QD='QPXTN', XLIB=nx())),
        ("Nexperia driver, Nexperia ports", dict(Q='QPXTN', XLIB=nx())),
        ("Nexperia file with the Philips RB (1 ohm, no IRB)", dict(Q='QPXTH', XLIB=hybrid("", nx_from=["RB"]))), ("Nexperia file with the Philips transit-time terms (TF XTF VTF ITF)", dict(Q='QPXTH', XLIB=hybrid("", nx_from=["TF", "XTF", "VTF", "ITF", "PTF"]))),
        ("Nexperia file with the Philips Early voltages (VAF VAR)", dict(Q='QPXTH', XLIB=hybrid("", nx_from=["VAF", "VAR"]))), ("Nexperia file with the Philips junction capacitances", dict(Q='QPXTH', XLIB=hybrid("", nx_from=["CJE", "VJE", "MJE", "CJC", "VJC", "MJC", "XCJC"]))),
        ("Nexperia file with the Philips RB and transit-time terms", dict(Q='QPXTH', XLIB=hybrid("", nx_from=["RB", "TF", "XTF", "VTF", "ITF", "PTF"]))),
        ("Philips set with the Nexperia RB (120 ohm, IRB, RBM)", dict(Q='QPXTH', XLIB=hybrid("", ph_from=["RB", "IRB", "RBM"]))), ("Philips set with the Nexperia transit-time terms", dict(Q='QPXTH', XLIB=hybrid("", ph_from=["TF", "XTF", "VTF", "ITF", "PTF"])))]
def part_swap(ex):
    """Four-way substitution of the two PXT2222A models between the common driver (Q1, Q2) and the eight port followers, then single-parameter-group exchanges between the models:
    which stage, and which parameters, account for the difference in IIP2, IIP3, noise figure and isolation. E.3 circuit values, no track model (as in every performance table)."""
    R = list(ex.map(_perf, [(n, k, "PH") for n, k in SWAP]))
    for r in R:
        try: print(f"{r['case'][:66]:66s} gain 7/30 {r['gain']['7']:+.2f} {r['gain']['30']:+.2f} S22 {-r['s22_worst']:.1f} iso {r['iso_adj_min']:.0f} NF {r['nf']['1']:.1f}/{r['nf']['7']:.1f}/{r['nf']['30']:.1f} IIP3 {r['tt_7']['iip3']:.1f}/{r['tt_28']['iip3']:.1f} IIP2 {r['tt_7']['iip2']:.0f}/{r['tt_28']['iip2']:.0f}", flush=True)
        except Exception as e: print(r['case'], "ERR", str(e)[:80], {k: str(v)[-200:] for k, v in r.items() if 'error' in str(k) or (isinstance(v, dict) and 'error' in v)}, flush=True)
    save("swap", R)
NX_VARIANTS = {"nominal (Nexperia file)": {}, "slow: TF x 1.15 (fT at 20 mA down to the 300 MHz data-sheet minimum)": dict(TF=1.15), "fast: TF x 0.7": dict(TF=0.7),
               "Cc at its 8 pF maximum: CJC x 2.1": dict(CJC=2.1), "low gain: BF x 0.45": dict(BF=0.45), "high gain: BF x 1.2": dict(BF=1.2), "base resistance a quarter (RB x 0.25)": dict(RB=0.25),
               "slow and capacitive: TF x 1.15, CJC x 2.1": dict(TF=1.15, CJC=2.1)}
def use_nexperia():
    """Make every E.3 analysis in reve3.py / reve2.py use Nexperia's PXT2222A model and its data-sheet corners, and write results_e4_nx_<part>.json."""
    def nxvariant(name, base=None, lb=None, le=None, lc=None, **scale): return nx(**scale).replace("QPXTN", name).replace("MPXTN", "M" + name).replace("DPXTN", "D" + name)
    mc2.BASE['Q'] = 'QPXTN'; mc2.BASE['XLIB'] = nx(); reve3.PXT = dict(Q='QPXTN', XLIB=nx()); reve3.variant = nxvariant
    reve3.VARIANTS.clear(); reve3.VARIANTS.update(NX_VARIANTS)
    sv = lambda part, obj: json.dump(obj, open(os.path.join(HERE, f"results_e4_nx_{part}.json"), "w"), indent=1, default=float)
    reve3.save = sv; reve3.reve2.save = sv
    reve3.load = lambda part: json.load(open(os.path.join(HERE, f"results_e4_nx_{part}.json")))
# ---------- E.4 candidate 4: the E.3 driver (dual PXT2222A followers) feeding 2N3866 port followers at increased supply and standing current ----------
def _c4(a):
    name, k, t = a; k2 = dict(k, **tm(t)); k2['XLIB'] = k2.get('XLIB', '') + "\n" + TMCLIB
    r = perf(P_(dict(), **k2)); r.update(case=name, model=t); return r
def c4case(vcc, iport, idrv=0.040, q='Q3866T'):
    """Port follower Vce set to half the supply by the base divider (total 8 kohm as in E.3); the driver's own divider is left as E.3 (it scales with VCC)."""
    rbb = 8e3*(vcc/2 + 0.75)/vcc; return dict(VCC=vcc, IPORT=iport, IDRV=idrv, QP=q, RBB=rbb, RBA=8e3 - rbb)
def part_c4(ex):
    """Candidate 4. Port current sinks are E.3's 2N4401 sinks; at the higher supplies they would be replaced by a resistor + choke load (their dissipation is reported, not designed here)."""
    global TMCLIB
    cands = [("E.3 as built (control)", {}), ("2N3866 ports, 12 V, 45 mA", c4case(12, 0.045)), ("2N3866 ports, 18 V, 62 mA", c4case(18, 0.062)), ("2N3866 ports, 24 V, 62 mA", c4case(24, 0.062))]
    R = list(ex.map(_c4, [(n, k, t) for n, k in cands for t in ("PH", "NX")])); save("c4", R)
    for r in R:
        try: print(f"{r['case'][:42]:42s} {r['model']:3s} I {r['i_total_mA']:.0f} mA gain 7/30 {r['gain']['7']:+.2f} {r['gain']['30']:+.2f} flat {r['flat_0p1_30']:.2f} S11 {-r['s11_worst']:.1f} S22 {-r['s22_worst']:.1f} iso {r['iso_adj_min']:.0f} NF {r['nf']['1']:.1f}/{r['nf']['7']:.1f}/{r['nf']['30']:.1f} IIP3 {r['tt_7']['iip3']:.1f}/{r['tt_28']['iip3']:.1f} IIP2 {r['tt_7']['iip2']:.0f}/{r['tt_28']['iip2']:.0f}", flush=True)
        except Exception as e: print(r.get('case'), r.get('model'), "ERR", str(e)[:60], {k: v for k, v in r.items() if 'error' in k})
import sys as _s
_s.path.insert(0, os.path.join(HERE, "..", "tmc"))
def _tmclib():
    import tmc
    return tmc.LIB + tmc.scaled("Q2N3866", "Q3866T", **tmc.TYP3866)
TMCLIB = _tmclib()

if __name__ == "__main__":
    parts = sys.argv[1:]
    if any(p.startswith("nx:") for p in parts): use_nexperia()
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in parts:
            print("====", p, flush=True)
            if p.startswith("nx:"):          # nx:<part> runs part <part> of reve3.py (or nx:e2:<part> of reve2.py) with Nexperia's model
                q = p[3:]; (getattr(reve3.reve2, "part_" + q[3:]) if q.startswith("e2:") else getattr(reve3, "part_" + q))(ex)
            else: globals()["part_" + p](ex)
