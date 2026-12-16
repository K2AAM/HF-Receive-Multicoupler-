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
if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in sys.argv[1:]: print("====", p, flush=True); globals()["part_" + p](ex)
