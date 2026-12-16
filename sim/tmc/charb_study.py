#!/usr/bin/env python3
"""Bounded studies that set the characterization board (rev E.4, CB1) and its predictions. Simulation predictions only.
  nfstd  noise figure recomputed with the standard convention (T0 = 290 K, measured-output load noiseless) for E.3 and the TMC-architecture cases
  lf     10 kHz - 50 MHz response: T1 magnetising inductance and core loss, coupling capacitors, emitter-choke impedance
  busz   input impedance one output follower presents to the bus -> the R-C network that stands in for the six absent followers
  stab9  Q1 stability: absorptive R-C at the Q1 base, collector damping, T1 leakage (source impedance)
  sens   one-at-a-time model uncertainty beyond fT/Cob: RB, VAF, BF, junction-capacitance grading, 2N5160 parameters"""
import os, sys, json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "amc21"))
import tmc, tmc2, tmc3
from tmc2 import D, refine, scaled, TYP3866
C2 = dict(VS=24.0, VCEO=12.0, IO=0.045)
NEWCAPS = dict(CIN=0.47e-6, CBUS=2.2e-6, CIB=0.47e-6, COUT=2.2e-6)       # characterization-board values (film), chosen for 10 kHz
def save(name, R): json.dump(R, open(os.path.join(HERE, f"results_charb_{name}.json"), "w"), indent=1, default=float)
# ---------------- noise figure, standard convention ----------------
def _nf_tmc(a):
    n, k = a; P = dict(D); P.update(k); P = refine(P); return dict(case=n, nf=tmc.noise(P))
def _nf_e3(a):
    n, k, t = a
    import reve4, mc2
    if t == "c4": kk = dict(k, **reve4.tm("PH")); kk['XLIB'] = kk.get('XLIB', '') + "\n" + reve4.TMCLIB; P = reve4.P_(dict(), **kk)
    else: P = reve4.P_(dict(), **dict(k, **reve4.tm(t)))
    return dict(case=n, nf=mc2.noise(P, (1e6, 7e6, 30e6)))
def part_nfstd(ex):
    import reve4
    a = [("TMC reconstruction 27 V (no Q1 stopper)", dict(VS=27.0, VCEO=13.5)), ("C2 24 V Io 45, push-pull, no Q1 stopper", C2),
         ("C2 + Q1 stopper 220", dict(C2, RSQ1=220.0)), ("C2 class-A driver (SE) + Q1 stopper 220", dict(C2, RSQ1=220.0, DRV='SE', ISE=0.039)),
         ("C2 class-A driver (SE), no Q1 stopper", dict(C2, DRV='SE', ISE=0.039)), ("24 V, no PNP buffer (DIR)", dict(C2, DRV='DIR', ISE=0.039))]
    b = [("E.3 as built, Philips PXT2222A set", {}, "PH"), ("E.3 as built, Nexperia PXT2222A model", {}, "NX"), ("Candidate 4: E.3 driver + 2N3866 ports 18 V (34 mA), Philips", reve4.c4case(18, 0.062), "c4")]
    R = list(ex.map(_nf_tmc, a)) + list(ex.map(_nf_e3, b)); save("nfstd", R)
    for r in R: print(f"{r['case'][:66]:66s} NF 1/7/30 MHz {r['nf'][0]:.2f} / {r['nf'][1]:.2f} / {r['nf'][2]:.2f} dB", flush=True)
# ---------------- 10 kHz - 50 MHz ----------------
F_LF = (10e3, 30e3, 100e3, 1e6, 7e6, 30e6, 50e6)
def lf_sweep(P):
    a = tmc.run(tmc2.net(P) + tmc.terms(P) + "VS src 0 AC 2\nRS src in 50\n", "ac dec 100 5e3 1e8", "v(p1) v(in)")
    f = a[:, 0]; s21 = 20*np.log10(np.abs(a[:, 1] + 1j*a[:, 2])); s11 = 20*np.log10(np.abs(a[:, 3] + 1j*a[:, 4] - 1))
    g = lambda x: float(s21[int(np.argmin(abs(f - x)))]); b = (f >= 10e3) & (f <= 50e6); b30 = (f >= 10e3) & (f <= 30e6)
    return dict(gain=[g(x) for x in F_LF], flat_10k_30M=float(s21[b30].max() - s21[b30].min()), flat_10k_50M=float(s21[b].max() - s21[b].min()),
                s11_worst_10k_50M=float(s11[b].max()), f=[float(x) for x in f], s21=[float(x) for x in s21])
def _lf(a):
    n, k = a; P = dict(D); P.update(k); P = refine(P)
    try: r = lf_sweep(P)
    except Exception as e: return dict(case=n, error=str(e)[-200:])
    r['case'] = n; return r
def part_lf(ex):
    base = dict(C2, RSQ1=220.0)
    c = [("TMC values (T1 Lp 300 uH, 0.01/0.047/0.1 uF couplings)", base),
         ("board couplings (0.47 / 2.2 uF film), T1 Lp 300 uH", dict(base, **NEWCAPS)),
         ("board couplings, T1 Lp 1 mH", dict(base, TLP=1e-3, **NEWCAPS)), ("board couplings, T1 Lp 3 mH", dict(base, TLP=3e-3, **NEWCAPS)),
         ("board couplings, T1 Lp 3 mH, core loss 1 kohm across primary", dict(base, TLP=3e-3, RCORE=1e3, **NEWCAPS)),
         ("board couplings, T1 Lp 3 mH, core loss 300 ohm across primary", dict(base, TLP=3e-3, RCORE=300.0, **NEWCAPS)),
         ("board couplings, T1 Lp 3 mH, leakage 150 nH (more turns)", dict(base, TLP=3e-3, TLK=150e-9, **NEWCAPS)),
         ("board couplings, T1 3 mH, emitter chokes 1 mH", dict(base, TLP=3e-3, LEM=1e-3, **NEWCAPS)),
         ("board couplings, T1 3 mH, emitter chokes 1 mH with 8 pF self-capacitance", dict(base, TLP=3e-3, LEM=1e-3, CCH=8e-12, **NEWCAPS))]
    R = list(ex.map(_lf, c)); save("lf", R)
    for r in R: print(f"{r['case'][:72]:72s} " + (r['error'] if 'error' in r else "gain 10k/30k/100k/1M/7M/30M/50M " + " ".join(f"{x:+.2f}" for x in r['gain']) + f" | flat 10k-30M {r['flat_10k_30M']:.2f} 10k-50M {r['flat_10k_50M']:.2f} | S11 {r['s11_worst_10k_50M']:.1f}"), flush=True)
# ---------------- bus loading by one follower ----------------
def part_busz(ex):
    P = dict(D); P.update(C2, **NEWCAPS); P = refine(P)
    full = tmc2.net(dict(P, NMOD=1)); start = full.index("CM11"); body = full[full.index("LBU1"):]
    t = f"* one follower module seen from the bus\n{tmc.LIB}\n{P['XLIB']}\nVSUP vm 0 -{P['VS']}\n" + body + "RL1 p1 0 50\nRL2 p2 0 50\nVT bus0 0 DC 0 AC 1\n"
    a = tmc.run(t, "ac dec 50 1e4 3e8", "i(VT)"); f = a[:, 0]; z = -1/(a[:, 1] + 1j*a[:, 2])/2       # module has 2 followers: per follower = 2x module impedance... computed below
    zf = 2*(-1/(a[:, 1] + 1j*a[:, 2]))                 # one follower (the module holds two)
    R = []
    for x in (1e5, 1e6, 7e6, 14e6, 30e6, 50e6, 100e6):
        k = int(np.argmin(abs(f - x))); y = 1/zf[k]; R.append(dict(f_MHz=x/1e6, Z_re=float(zf[k].real), Z_im=float(zf[k].imag), Rp=float(1/y.real), Cp_pF=float(y.imag/(2*np.pi*x)*1e12)))
    save("busz", R)
    for r in R: print(f"{r['f_MHz']:7.2f} MHz  one follower Z = {r['Z_re']:.0f} {r['Z_im']:+.0f}j ohm  = Rp {r['Rp']:.0f} ohm || Cp {r['Cp_pF']:.2f} pF   six in parallel: Rp {r['Rp']/6:.0f} ohm || {6*r['Cp_pF']:.1f} pF", flush=True)
# ---------------- Q1 stability, further options ----------------
MODELS = (("typical", dict()), ("limits", dict(XLIB=tmc2.LM, Q3='Q3866M', QO='Q3866M')), ("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')))
def part_stab9(ex):
    O = (("no damping, Q1 collector via 5 nH to 10 nF at the can", dict(LCQ=5e-9)),
         ("absorber at Q1 base 47R + 22p, no stopper", dict(RDQ=47.0, CDQ=22e-12)), ("absorber 47R + 22p, stopper 47", dict(RDQ=47.0, CDQ=22e-12, RSQ1=47.0)),
         ("absorber 100R + 15p, stopper 47", dict(RDQ=100.0, CDQ=15e-12, RSQ1=47.0)),
         ("collector R 22 ohm + 10 nF at the can, stopper 47", dict(LCQ=5e-9, RCQ=22.0, RSQ1=47.0)), ("collector R 47 ohm + 10 nF at the can, no stopper", dict(LCQ=5e-9, RCQ=47.0)),
         ("T1 leakage 20 nH, stopper 47", dict(TLK=20e-9, RSQ1=47.0)), ("T1 leakage 150 nH, stopper 47", dict(TLK=150e-9, RSQ1=47.0)))
    c = [(f"{on}, {ml}", dict(C2, _f1=400e6, **ok, **mk)) for on, ok in O for ml, mk in MODELS]
    tmc3.stab(ex, "charb_stab9", c)
def _nfq(a):
    n, k = a; P = dict(D); P.update(k); P = refine(P); return dict(case=n, nf=tmc.noise(P))
def part_stab9nf(ex):
    c = [("absorber 47R + 22p, stopper 47", dict(C2, RDQ=47.0, CDQ=22e-12, RSQ1=47.0)), ("absorber 100R + 15p, stopper 47", dict(C2, RDQ=100.0, CDQ=15e-12, RSQ1=47.0)),
         ("collector R 22 + stopper 47", dict(C2, LCQ=5e-9, RCQ=22.0, RSQ1=47.0)), ("stopper 47 only", dict(C2, RSQ1=47.0)), ("stopper 220 only", dict(C2, RSQ1=220.0))]
    R = list(ex.map(_nfq, c)); save("stab9nf", R)
    for r in R: print(f"{r['case'][:50]:50s} NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f}", flush=True)
# ---------------- model uncertainty, one at a time ----------------
def lib_variant(**k3866):
    return scaled("Q2N3866", "QV3866", **dict(TYP3866, **k3866))
def _sens(a):
    n, k = a; P = dict(D); P.update(dict(C2, RSQ1=220.0)); P.update(k)
    try:
        P = refine(P); r = dict(case=n, nf=tmc.noise(P), t7=tmc.twotone(P, 7e6), t28=tmc.twotone(P, 28e6))
        f, S = tmc3.smatrix(P, f1=400e6); g = tmc3.scaled_norm(S); r['norm'] = float(g.max()); r['f_norm'] = float(f[int(np.argmax(g))]/1e6); return r
    except Exception as e: return dict(case=n, error=str(e)[-200:])
def part_sens(ex):
    V = [("2N3866 typical (reference)", {})]
    for lab, kk in (("RB x0.5", dict(RB=0.5)), ("RB x2", dict(RB=2.0)), ("VAF x0.5", dict(VAF=0.5)), ("BF x0.5", dict(BF=0.5)), ("BF x2", dict(BF=2.0)),
                    ("CJE x1.5", dict(CJE=1.5)), ("MJC x1.3 (steeper Cc grading)", dict(MJC=1.3)), ("IKF x0.5 (earlier high injection)", dict(IKF=0.5))):
        V.append((f"2N3866 {lab}", dict(XLIB=lib_variant(**kk), Q3='QV3866', QO='QV3866')))
    for lab, kk in (("TF x1.8", dict(TF=1.8)), ("RB x2", dict(RB=2.0)), ("BF x0.5", dict(BF=0.5)), ("CJC x1.5", dict(CJC=1.5))):
        V.append((f"2N5160 {lab}", dict(XLIB=tmc2.LT + scaled("Q2N5160", "QV5160", **kk), Q1='QV5160', Q2='QV5160')))
    R = list(ex.map(_sens, V)); save("sens", R)
    for r in R: print(f"{r['case'][:40]:40s} " + (r['error'][-60:] if 'error' in r else f"NF {r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 {r['t7']['iip3']:.1f}/{r['t28']['iip3']:.1f} IIP2 {r['t7']['iip2']:.0f}/{r['t28']['iip2']:.0f} | stability norm {r['norm']:.3f} @ {r['f_norm']:.0f} MHz"), flush=True)
# ---------------- the TMC chassis elements missing from the first reconstruction (manual Fig 7.1, parts lists) ----------------
ORIG = dict(VS=27.0, VCEO=13.5)
def _orig(a):
    n, k = a; P = dict(D); P.update(k); P = refine(P); r = dict(case=n)
    try: r['ac'] = tmc.ac(P); r['nf'] = tmc.noise(P)
    except Exception as e: r['err'] = str(e)[-150:]
    for ml, mk in MODELS[:2] + MODELS[3:]:
        Q = dict(P); Q.update(mk); Q = refine(Q); f, S = tmc3.smatrix(Q, f1=400e6); g = tmc3.scaled_norm(S); i = int(np.argmax(g)); r[f"norm_{ml}"] = (float(g[i]), float(f[i]/1e6))
    return r
def part_orig(ex):
    c = [("A  first reconstruction (no chassis elements)", ORIG), ("B  + R1/R2 12 ohm split distribution line", dict(ORIG, RDIST=12.0)),
         ("C  + 12 ohm split + L6 1.5 uH", dict(ORIG, RDIST=12.0, L6=1.5e-6)), ("D  + 12 ohm split + input C1A/C1B 44 pF, diodes, 60 nH wiring", dict(ORIG, RDIST=12.0, CJIN=44e-12)),
         ("E  + 12 ohm split + L6 + input 44 pF, diodes, wiring", dict(ORIG, RDIST=12.0, L6=1.5e-6, CJIN=44e-12)),
         ("F  + 12 ohm split + input 22 pF (C1A only), diodes, wiring", dict(ORIG, RDIST=12.0, CJIN=22e-12))]
    R = list(ex.map(_orig, c)); save("orig", R)
    for r in R:
        a = r.get('ac', {}); s = f"{r['case'][:64]:64s}"
        if a: s += f" g 0.1/7/30 {a['gain_dB'][0]:+.2f}/{a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} pk {a['gain_peak_above_band']:+.1f}@{a['f_peak_MHz']:.0f} NF {r['nf'][1]:.2f}/{r['nf'][2]:.2f}"
        s += " | norm " + " ".join(f"{k[5:]} {v[0]:.3f}@{v[1]:.0f}" for k, v in r.items() if k.startswith("norm_"))
        print(s, flush=True)
# ---------------- E.4 stage: RLC absorber, absent-pair bus load, T1 candidates, current predictions ----------------
REF = dict(VS=27.0, VCEO=13.5, RDIST=12.0)                                       # E.4 reference assembly RF core (TMC values, 12 ohm split line, L6 = link)
OPT = dict(VS=24.0, VCEO=12.0, IO=0.045, RDIST=12.0, TLP=1.03e-3, TLK=110e-9, CIN=0.48e-6, CBUS=2.3e-6, CIB=0.517e-6, COUT=2.3e-6)   # optimized: 24 V, 45 mA, film LF extension (film in parallel with the TMC ceramics/foils), T1 candidate C
def _st2(a):
    n, k = a; P = dict(D); P.update(k); r = dict(case=n, norms={})
    for ml, mk in MODELS:
        Q = dict(P); Q.update(mk); Q = refine(Q); f, S = tmc3.smatrix(Q, f1=500e6); g = tmc3.scaled_norm(S); i = int(np.argmax(g[f <= 450e6])); r['norms'][ml] = (float(g[i]), float(f[i]/1e6))
    Q = refine(dict(P)); r['nf'] = tmc.noise(Q); a2 = tmc.ac(Q); r['g30'] = a2['gain_dB'][4]; r['flat'] = a2['flat_1_30']; r['s11'] = a2['s11_worst']
    return r
def part_rlc(ex):
    c = []
    for base_n, base in (("ref 27 V", REF), ("opt 24 V", OPT)):
        c += [(f"{base_n}: stopper 220 (fallback)", dict(base, RSQ1=220.0)), (f"{base_n}: stopper 47 + R-C 47R/22p", dict(base, RSQ1=47.0, RDQ=47.0, CDQ=22e-12))]
        for R, L, C in ((47, 330e-9, 5.6e-12), (100, 330e-9, 5.6e-12), (47, 150e-9, 12e-12), (68, 220e-9, 8.2e-12), (33, 100e-9, 15e-12)):
            for rs in (0.0, 47.0):
                c.append((f"{base_n}: RLC {R}R {L*1e9:.0f}n {C*1e12:.1f}p (f0 {1/(2*np.pi*np.sqrt(L*C))/1e6:.0f} MHz), stopper {rs:.0f}", dict(base, RSQ1=rs, RDQ=float(R), LDQ=L, CDQ=C)))
    R = list(ex.map(_st2, c)); save("rlc", R)
    for r in R: print(f"{r['case'][:70]:70s} norms " + " ".join(f"{v[0]:.3f}" for v in r['norms'].values()) + f" (worst {max(v[0] for v in r['norms'].values()):.3f}) | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | g30 {r['g30']:+.2f} fl {r['flat']:.2f} S11 {r['s11']:.1f}", flush=True)
def part_busz2(ex):
    """Input impedance of one complete output pair (TMC module) at the distribution line, reference and optimized values -> the dummy load for an absent pair."""
    for nm, base in (("reference 27 V", REF), ("optimized 24 V", OPT)):
        P = dict(D); P.update(base); P = refine(P)
        full = tmc2.net(dict(P, NMOD=1, RDIST=None)); body = full[full.index("LBU1"):]
        t = f"* one pair\n{tmc.LIB}\n{P['XLIB']}\nVSUP vm 0 -{P['VS']}\n" + body + "RL1 p1 0 50\nRL2 p2 0 50\nVT bus0 0 DC 0 AC 1\n"
        a = tmc.run(t, "ac dec 50 1e4 3e8", "i(VT)"); f = a[:, 0]; z = -1/(a[:, 1] + 1j*a[:, 2])
        print("====", nm)
        for x in (0.01e6, 0.1e6, 1e6, 7e6, 14e6, 30e6, 50e6, 100e6):
            k = int(np.argmin(abs(f - x))); y = 1/z[k]; print(f"  {x/1e6:7.2f} MHz  pair Z = {z[k].real:6.0f} {z[k].imag:+6.0f}j  =  Rp {1/y.real:6.0f} ohm || Cp {y.imag/(2*np.pi*x)*1e12:6.2f} pF", flush=True)
def part_t1(ex):
    c = []
    for nm, base in (("ref (TMC couplings)", REF), ("opt (film couplings)", OPT)):
        for lab, lp, lk in (("A BN-73-202 4:12, ~136 uH", 136e-6, 40e-9), ("B BN-73-202 7:21, ~416 uH", 416e-6, 70e-9), ("C BN-73-202 11:33, ~1.0 mH", 1.03e-3, 110e-9),
                            ("D BN-43-202 6:18, ~104 uH", 104e-6, 60e-9), ("E BN-43-7051 5:15, ~125 uH", 125e-6, 50e-9)):
            c.append((f"{nm}: T1 {lab}, leakage {lk*1e9:.0f} nH", dict(base, TLP=lp, TLK=lk, RSQ1=220.0)))
    R = list(ex.map(_lf, c)); save("t1", R)
    for r in R: print(f"{r['case'][:76]:76s} " + (r.get('error', '') or "gain 10k/30k/100k/1M/7M/30M/50M " + " ".join(f"{x:+.2f}" for x in r['gain']) + f" | flat 10k-30M {r['flat_10k_30M']:.2f} 0.1-30M n/a | S11 {r['s11_worst_10k_50M']:.1f}"), flush=True)
def _pf(a):
    n, k = a; P = dict(D); P.update(k); P = refine(P); r = dict(case=n, dc=P['_dc'], ac=tmc.ac(P), nf=tmc.noise(P))
    for f in (7e6, 28e6):
        for pin in (0.0, 5.0): r[f"tt_{f/1e6:g}_{pin:g}"] = tmc.twotone(P, f, pin=pin)
    return r
def part_perf(ex):
    c = [("REF -27 V, TMC values, no Q1 damping (as TMC)", REF), ("REF -27 V + Q1 stopper 220 (fallback)", dict(REF, RSQ1=220.0)),
         ("OPT -24 V 45 mA, T1 C, films, no Q1 damping", OPT), ("OPT -24 V + Q1 stopper 220 (fallback)", dict(OPT, RSQ1=220.0))]
    R = list(ex.map(_pf, c)); save("perf", R)
    for r in R:
        a = r['ac']; print(f"{r['case'][:50]:50s} I {r['dc']['isup_mA']:.0f} mA | g 0.1/7/30 {a['gain_dB'][0]:+.2f}/{a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} fl0.1-30 {a['flat_0p1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} out-in {a['iso_out_in']:.0f} | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 7: {r['tt_7_0']['iip3']:.1f}/{r['tt_7_5']['iip3']:.1f} 28: {r['tt_28_0']['iip3']:.1f}/{r['tt_28_5']['iip3']:.1f} | IIP2 7: {r['tt_7_0']['iip2']:.0f} 28: {r['tt_28_0']['iip2']:.0f}", flush=True)

def _reg(a):
    n, k = a; P = dict(D); P.update(k); r = dict(case=n, region={}, edge={})
    for ml, mk in MODELS:
        Q = dict(P); Q.update(mk); Q = refine(Q); f, S = tmc3.smatrix(Q, f1=500e6); g = tmc3.scaled_norm(S)
        m = (f >= 50e6) & (f <= 250e6); i = int(np.argmax(g[m])); r['region'][ml] = (float(g[m][i]), float(f[m][i]/1e6)); r['edge'][ml] = float(g[f > 250e6].max())
    return r
def part_region(ex):
    """Stability margin in the VHF region where the negative resistance appears (50-250 MHz), separated from the passive high-frequency edge."""
    c = []
    for bn, base in (("ref 27 V", REF), ("opt 24 V", OPT)):
        c += [(f"{bn}: no Q1 damping (as TMC)", base), (f"{bn}: stopper 220 (fallback)", dict(base, RSQ1=220.0)), (f"{bn}: stopper 100", dict(base, RSQ1=100.0)),
              (f"{bn}: RLC 100R 330n 5.6p + stopper 47", dict(base, RSQ1=47.0, RDQ=100.0, LDQ=330e-9, CDQ=5.6e-12))]
    R = list(ex.map(_reg, c)); save("region", R)
    for r in R: print(f"{r['case'][:50]:50s} 50-250 MHz: " + " ".join(f"{v[0]:.3f}@{v[1]:.0f}" for v in r['region'].values()) + f" | worst {max(v[0] for v in r['region'].values()):.3f} | above 250 MHz (passive edge) max {max(r['edge'].values()):.3f}", flush=True)
def part_perf2(ex):
    """CURRENT predictions for the E.4 schematic: RF core + stage-2 front end (default state), 12 ohm split line, reference and optimized assemblies."""
    c = [("REF -27 V, as TMC (no Q1 damping)", dict(REF, FE=True)), ("REF -27 V, Q1 stopper 220 (fallback)", dict(REF, FE=True, RSQ1=220.0)),
         ("OPT -24 V, no Q1 damping", dict(OPT, FE=True)), ("OPT -24 V, Q1 stopper 220 (fallback)", dict(OPT, FE=True, RSQ1=220.0))]
    R = list(ex.map(_pf, c)); save("perf2", R)
    for r in R:
        a = r['ac']; print(f"{r['case'][:40]:40s} I {r['dc']['isup_mA']:.0f} mA | g 0.1/7/30/88 {a['gain_dB'][0]:+.2f}/{a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f}/{a['gain_dB'][8]:+.1f} fl1-30 {a['flat_1_30']:.2f} fl0.1-30 {a['flat_0p1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} out-in {a['iso_out_in']:.0f} | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 7 {r['tt_7_0']['iip3']:.1f}/{r['tt_7_5']['iip3']:.1f} 28 {r['tt_28_0']['iip3']:.1f}/{r['tt_28_5']['iip3']:.1f} | IIP2 7 {r['tt_7_0']['iip2']:.0f} 28 {r['tt_28_0']['iip2']:.0f}", flush=True)
def part_region2(ex):
    c = []
    for bn, base in (("ref 27 V + FE", dict(REF, FE=True)), ("opt 24 V + FE", dict(OPT, FE=True))):
        c += [(f"{bn}: no Q1 damping", base), (f"{bn}: stopper 220", dict(base, RSQ1=220.0)), (f"{bn}: stopper 220, R756 0", dict(base, RSQ1=220.0, R756=1e-3)),
              (f"{bn}: RLC 100R 330n 5.6p + stopper 47", dict(base, RSQ1=47.0, RDQ=100.0, LDQ=330e-9, CDQ=5.6e-12))]
    R = list(ex.map(_reg, c)); save("region2", R)
    for r in R: print(f"{r['case'][:50]:50s} 50-250 MHz: " + " ".join(f"{v[0]:.3f}@{v[1]:.0f}" for v in r['region'].values()) + f" | worst {max(v[0] for v in r['region'].values()):.3f} | >250 MHz {max(r['edge'].values()):.3f}", flush=True)
def overload(P, f, pin, ncyc=60):
    """Single tone at the antenna jack (50 ohm source, available power pin dBm), front end in the default state. Returns the worst reverse
    base-emitter voltage of Q101 (PNP), Q102 (PNP), Q103 (NPN) and output follower 1 (NPN), the clamp sense current and the follower peak current."""
    vpk = 2*np.sqrt(2*50*1e-3*10**(pin/10)); T = 1/f; dt = T/80
    d = tmc.run(tmc2.net(P) + tmc.terms(P) + f"VA src 0 SIN(0 {vpk} {f})\nRS src in 50\n", f"tran {dt} {ncyc*T} {ncyc*T/2} {dt}",
                "v(bq1) v(e1) v(bq2) v(e2) v(bq3) v(e3) v(bo1) v(eo1) i(VSUP) v(cls)", opts=".options reltol=1e-4 abstol=1e-11 vntol=1e-7 method=gear maxord=2 cshunt=1e-14")
    c = lambda k: d[:, 1 + 2*k] if d.shape[1] > 12 else d[:, 1 + k]
    cols = [d[:, j] for j in range(1, d.shape[1])]
    v = cols[0::2] if len(cols) >= 20 else cols
    bq1, e1, bq2, e2, bq3, e3, bo1, eo1, isup, cls = v[:10]
    return dict(f_MHz=f/1e6, pin=pin, q1_rev=float(np.max(bq1 - e1)), q2_rev=float(np.max(bq2 - e2)), q3_rev=float(np.max(e3 - bq3)), qo_rev=float(np.max(eo1 - bo1)),
                clamp_sense_peak_mA=float(np.max(-cls)/27*1e3), clamp_sense_avg_mA=float(np.mean(-cls)/27*1e3))
def _ov(a):
    n, k, f, pin = a; P = dict(D); P.update(k); P = refine(P)
    try: r = overload(P, f, pin)
    except Exception as e: r = dict(error=str(e)[-160:])
    r['case'] = n; return r
def part_stress(ex):
    c = [(nm, k, f, pin) for nm, k in (("REF + 220", dict(REF, FE=True, RSQ1=220.0)), ("OPT + 220", dict(OPT, FE=True, RSQ1=220.0)))
         for f in (2e6, 7e6, 28e6) for pin in (10.0, 20.0, 24.0, 27.0, 30.0)]
    R = list(ex.map(_ov, c)); save("stress", R)
    for r in R: print(f"{r['case']:10s} " + (r['error'] if 'error' in r else f"{r['f_MHz']:4.0f} MHz {r['pin']:+5.1f} dBm | reverse VBE Q101 {r['q1_rev']:+.2f} Q102 {r['q2_rev']:+.2f} Q103 {r['q3_rev']:+.2f} follower {r['qo_rev']:+.2f} V | clamp string A peak {r['clamp_sense_peak_mA']:.0f} mA avg {r['clamp_sense_avg_mA']:.1f} mA"), flush=True)
def part_stress3(ex):
    """Same as part_stress with the TMC's own three-diode clamp strings (A10859: 3 x 1N914B each way) instead of E.3's four."""
    c = [(nm, k, f, pin) for nm, k in (("REF + 220, 3D", dict(REF, FE=True, RSQ1=220.0, NCLAMP=3)), ("OPT + 220, 3D", dict(OPT, FE=True, RSQ1=220.0, NCLAMP=3)))
         for f in (2e6, 7e6, 28e6) for pin in (20.0, 24.0, 27.0, 30.0)]
    R = list(ex.map(_ov, c)); save("stress3", R)
    for r in R: print(f"{r['case']:14s} " + (r['error'] if 'error' in r else f"{r['f_MHz']:4.0f} MHz {r['pin']:+5.1f} dBm | reverse VBE Q101 {r['q1_rev']:+.2f} Q102 {r['q2_rev']:+.2f} Q103 {r['q3_rev']:+.2f} follower {r['qo_rev']:+.2f} V | clamp string A peak {r['clamp_sense_peak_mA']:.0f} mA avg {r['clamp_sense_avg_mA']:.1f} mA"), flush=True)
def part_stressd(ex):
    """Overload stress with optional reverse base-emitter diodes (DNP footprints): D on every output follower (anode emitter, cathode base) and on Q1 (anode base, cathode emitter). E.3 four-diode clamp strings."""
    c = [(nm, k, f, pin) for nm, k in (("REF+220 +D", dict(REF, FE=True, RSQ1=220.0, DBE=1, DQ1=1)), ("OPT+220 +D", dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1)))
         for f in (2e6, 7e6, 28e6) for pin in (24.0, 27.0, 30.0)]
    R = list(ex.map(_ov, c)); save("stressd", R)
    for r in R: print(f"{r['case']:12s} " + (r['error'] if 'error' in r else f"{r['f_MHz']:4.0f} MHz {r['pin']:+5.1f} dBm | reverse VBE Q101 {r['q1_rev']:+.2f} Q102 {r['q2_rev']:+.2f} Q103 {r['q3_rev']:+.2f} follower {r['qo_rev']:+.2f} V | clamp A peak {r['clamp_sense_peak_mA']:.0f} mA avg {r['clamp_sense_avg_mA']:.1f} mA"), flush=True)
def part_perfd(ex):
    c = [("REF 220 + BE diodes", dict(REF, FE=True, RSQ1=220.0, DBE=1, DQ1=1)), ("OPT 220 + BE diodes", dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1)),
         ("REF 220, 3-diode clamp", dict(REF, FE=True, RSQ1=220.0, NCLAMP=3)), ("OPT 220, 3-diode clamp", dict(OPT, FE=True, RSQ1=220.0, NCLAMP=3))]
    R = list(ex.map(_pf, c)); save("perfd", R)
    for r in R:
        a = r['ac']; print(f"{r['case'][:40]:40s} I {r['dc']['isup_mA']:.0f} mA | g 7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 7 {r['tt_7_0']['iip3']:.1f}/{r['tt_7_5']['iip3']:.1f} 28 {r['tt_28_0']['iip3']:.1f}/{r['tt_28_5']['iip3']:.1f} | IIP2 7 {r['tt_7_0']['iip2']:.0f} 28 {r['tt_28_0']['iip2']:.0f}", flush=True)
def part_stressq(ex):
    """OPT overload stress with model and bias tolerance: four transistor model cases plus follower current -15 %, with the follower / Q1 diodes,
    without and with driver diodes (D103/D104)."""
    base = dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1)
    cases = []
    for mn, m in MODELS + (("typical, Io -15 %", dict(IO=OPT['IO'] * 0.85)),):
        for dn, dd in (("no driver D", {}), ("driver D", dict(DQ23=1))):
            cases.append((f"{mn} | {dn}", dict(base, **m, **dd)))
    c = [(nm, k, f, pin) for nm, k in cases for f in (2e6, 7e6) for pin in (27.0, 30.0)]
    R = list(ex.map(_ov, c)); save("stressq", R)
    for r in R: print(f"{r['case']:34s} " + (r['error'] if 'error' in r else f"{r['f_MHz']:3.0f} MHz {r['pin']:+5.1f} dBm | Q101 {r['q1_rev']:+.2f} Q102 {r['q2_rev']:+.2f} Q103 {r['q3_rev']:+.2f} foll {r['qo_rev']:+.2f}"), flush=True)
def part_perfq(ex):
    c = [("OPT 220, follower+Q1 diodes", dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1)), ("OPT 220, + driver diodes", dict(OPT, FE=True, RSQ1=220.0, DBE=1, DQ1=1, DQ23=1))]
    R = list(ex.map(_pf, c)); save("perfq", R)
    for r in R:
        a = r['ac']; print(f"{r['case'][:40]:40s} I {r['dc']['isup_mA']:.0f} mA | g 7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 7 {r['tt_7_0']['iip3']:.1f}/{r['tt_7_5']['iip3']:.1f} 28 {r['tt_28_0']['iip3']:.1f}/{r['tt_28_5']['iip3']:.1f} | IIP2 7 {r['tt_7_0']['iip2']:.0f} 28 {r['tt_28_0']['iip2']:.0f}", flush=True)
# ---------- E.4 prototype population (owner's decision 2026-12-16 14:48) ----------
# R112 (RSQ1) = 220 ohm in BOTH assemblies for construction and commissioning.  R115 / R116 (RSPP): OPT 22 ohm, REF 0 ohm link.
# OPT also fits D102-D104 and D201-D502 (reverse base-emitter clamps) and the film LF extensions (BOM_amc21_e4_OPT.csv).
PROTO_REF = dict(REF, FE=True, RSQ1=220.0)
PROTO_OPT = dict(OPT, FE=True, RSQ1=220.0, RSPP=22.0, DBE=1, DQ1=1, DQ23=1)
LOWCORNER = dict(RSQ1=198.0, RSTOP=95.0, TLK_SCALE=0.7, LCH=176e-6)
def _corner(k):
    k = dict(k); s = k.pop("TLK_SCALE", None)
    if s: k["TLK"] = k.get("TLK", D["TLK"]) * s
    return k
def _proto_reg(a):
    """Nine-jack scaled-norm screen, no-FE basis (as design record section 24 and the E.4-M comparison), 20 MHz - 1 GHz, band of interest 30-300 MHz."""
    n, k, mk = a; P = dict(D); P.update(_corner(k)); P.update(mk); P["FE"] = False; T = P.pop("_temp", None)
    if T is not None: P["XLIB"] = P.get("XLIB", "") + f"\n.temp {T}\n"
    P = refine(P); f, S = tmc3.smatrix(P, f0=20e6, f1=1e9, ppd=80); g = tmc3.scaled_norm(S); m = (f >= 30e6) & (f <= 300e6); i = int(np.argmax(g[m]))
    return dict(case=n, screen=float(g[m][i]), f_MHz=float(f[m][i]/1e6), above1=int((g[m] > 1).sum()), edge_300_1000=float(g[f > 300e6].max()))
def _proto_flat(a):
    n, k = a; out = dict(case=n)
    for ml, mk in MODELS:
        P = dict(D); P.update(_corner(k)); P.update(mk); P = refine(P); r = tmc.ac(P); out[ml] = dict(flat_1_30=r['flat_1_30'], g7=r['gain_dB'][2], g30=r['gain_dB'][4])
    return out
def part_proto(ex):
    """E.4 prototype population: performance (REF, OPT with R115/R116 = 0 / 22 / 47), flatness for every 2N3866 model set, VHF screen (50-250 MHz,
    FE in, E.4 basis) nominal and at the low-tolerance corner, 25 and 60 C.  SIMULATION."""
    pp = [("PROTO REF (R112 220, R115/R116 0R)", PROTO_REF), ("PROTO OPT (R112 220, R115/R116 22R)", PROTO_OPT),
          ("OPT experiment R115/R116 0R", dict(PROTO_OPT, RSPP=0.0)), ("OPT experiment R115/R116 47R", dict(PROTO_OPT, RSPP=47.0))]
    R = dict(perf=list(ex.map(_pf, pp)))
    R["flat"] = list(ex.map(_proto_flat, pp))
    reg = []
    for n, k in pp:
        for cn, ck in (("nominal", {}), ("low corner", LOWCORNER)):
            for T in (25, 60):
                for ml in ("typical", "limits"): reg.append((f"{n} | {cn} | {ml} | {T} C", dict(k, _temp=T, **ck), dict(MODELS)[ml]))
    R["region"] = list(ex.map(_proto_reg, reg))
    save("proto", R)
    for r in R["perf"]:
        a = r['ac']; print(f"{r['case'][:40]:40s} I {r['dc']['isup_mA']:.0f} mA | g 0.1/7/30 {a['gain_dB'][0]:+.2f}/{a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} fl1-30 {a['flat_1_30']:.3f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} | NF {r['nf'][0]:.2f}/{r['nf'][1]:.2f}/{r['nf'][2]:.2f} | IIP3 7 {r['tt_7_0']['iip3']:.1f} 28 {r['tt_28_0']['iip3']:.1f} | IIP2 7 {r['tt_7_0']['iip2']:.0f} 28 {r['tt_28_0']['iip2']:.0f}", flush=True)
    for r in R["flat"]: print(f"{r['case'][:40]:40s} flatness 1-30 MHz by model: " + " ".join(f"{m} {v['flat_1_30']:.3f}" for m, v in r.items() if m != 'case'), flush=True)
    for r in R["region"]: print(f"{r['case'][:72]:72s} screen 30-300 MHz {r['screen']:.3f} at {r['f_MHz']:.0f} MHz, points > 1: {r['above1']} | 300 MHz-1 GHz max {r['edge_300_1000']:.3f}", flush=True)

if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in sys.argv[1:]: print("====", p, flush=True); globals()["part_" + p](ex)
