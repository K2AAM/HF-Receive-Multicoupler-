#!/usr/bin/env python3
"""Noise-figure breakdown and nine-jack stability screen for the TMC-architecture candidates (netlists from tmc2.py). Simulation predictions only."""
import os, sys, json, re, subprocess, tempfile
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc2
from tmc2 import net, refine, D, LT, LM
KT = 1.380649e-23*300.15
def terms(P, noiseless_load=False, skip=()):
    return "".join(f"RL{i} p{i} 0 50" + (" noisy=0" if (i == 1 and noiseless_load) else "") + "\n" for i in range(1, 2*P['NMOD'] + 1) if i not in skip)
def breakdown(P, f0=7e6, out="p1", noiseless_load=False, mods=""):
    """Output-noise contributions at f0 (100 kHz band), grouped, and the noise figure from the source's share. mods: extra netlist text (e.g. noiseless replacements)."""
    text = net(P) + mods + terms(P, noiseless_load) + "VS src 0 DC 0 AC 1\nRS src in 50\n"
    cir = tempfile.mktemp(suffix=".cir")
    open(cir, "w").write(text + ".options reltol=1e-5 abstol=1e-12 vntol=1e-8 method=gear\n.control\n" + f"noise v({out}) VS lin 2 {f0 - 5e4:g} {f0 + 5e4:g} 1\nsetplot noise2\nprint all\n.endc\n.end\n")
    o = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True).stdout; os.remove(cir)
    v = {m.group(1): float(m.group(2))**2 for m in re.finditer(r"^onoise_total_(\S+)\s*=\s*([-+0-9.eE]+)", o, re.M)}
    tot = float(re.search(r"^onoise_total\s*=\s*([-+0-9.eE]+)", o, re.M).group(1))**2
    # keep only the device totals: names without a noise-type suffix that also appear with suffixes, or plain resistors
    sfx = ("_thermal", "_1overf", "_rb", "_rc", "_re", "_ic", "_ib", "_id", "_rs", "_flicker", "_shot")
    dev = {k: x for k, x in v.items() if not k.endswith(sfx)}
    grp = {}
    def g(k):
        if k == "rs": return "source (50 ohm)"
        if k in ("rp1", "rp2", "rp3"): return "input termination R1 510 + Q1 bias divider"
        if k == "rl1": return "load on the measured output"
        if k.startswith("rl"): return "loads on the other outputs"
        if "xq1." in k: return "Q1 2N5160 input follower"
        if "xq2." in k or "xq3." in k or k in ("rp8", "rp9", "rp6", "rp5", "rp7", "dcr1", "rse", "rsa", "rsb") or "pl4" in k or "pl5" in k: return "driver stage (push-pull or class-A) and its bias"
        if k in ("ri1", "rba1", "rbb1"): return "stopper and bias divider of the measured output follower"
        if "xqo1." in k: return "measured output follower 2N3866"
        if k in ("re1", "ro1", "le1rp"): return "output resistor and emitter load of the measured follower"
        if re.match(r"(ri|rba|rbb)\d", k) or "xqo" in k or re.match(r"(re|ro)\d", k): return "other output followers (via the bus)"
        return "other (chokes, bleeders, coupling)"
    for k, x in dev.items(): grp[g(k)] = grp.get(g(k), 0) + x
    nf = 10*np.log10(tot/dev['rs']) if 'rs' in dev else float('nan')
    sub = {k: x for k, x in v.items() if k.endswith(sfx) and x > 0.01*tot}
    return dict(nf=float(nf), total=tot, share={k: x/tot for k, x in sorted(grp.items(), key=lambda t: -t[1])}, big_terms={k: x/tot for k, x in sorted(sub.items(), key=lambda t: -t[1])})
def _nf(a):
    n, k, kw = a; P = dict(D); P.update(k); P = refine(P)
    try: r = {f"{f/1e6:g}": breakdown(P, f0=f, **kw) for f in (1e6, 7e6, 30e6)}
    except Exception as e: return dict(case=n, error=str(e)[-300:])
    return dict(case=n, r=r, dc=P['_dc'])
NOISELESS_STOP = "".join(f".param dummy{i}=0\n" for i in range(1))   # placeholder (noiseless stoppers are handled by netlist edit below)
def part_nf(ex):
    """Why the reconstruction's noise figure (about 9.5 dB) is above the manual's 5 dB nominal: contribution breakdown and the candidate explanations."""
    base = dict(VS=27.0, VCEO=12.0)
    cases = [("TMC 27 V nominal, 2N3866 typical (ngspice convention: load noise included)", base, {}),
             ("same, measured-output load noiseless (IEEE definition: DUT-added noise only)", base, dict(noiseless_load=True)),
             ("T1 1:2, load noiseless", dict(base, TN=2.0), dict(noiseless_load=True)), ("T1 1:2.5, load noiseless", dict(base, TN=2.5), dict(noiseless_load=True)),
             ("T1 1:4, load noiseless", dict(base, TN=4.0), dict(noiseless_load=True)),
             ("library 2N3866 (fast) set, load noiseless", dict(base, XLIB=tmc.LIB and "", Q3='Q2N3866', QO='Q2N3866'), dict(noiseless_load=True)),
             ("2N5160 set B, load noiseless", dict(base, Q1='Q2N5160B', Q2='Q2N5160B'), dict(noiseless_load=True)),
             ("Iq1 40 mA, load noiseless", dict(base, IQ1=0.040), dict(noiseless_load=True)),
             ("output stopper 47 ohm, load noiseless", dict(base, RSTOP=47.0), dict(noiseless_load=True)),
             ("output stopper 10 ohm (noise experiment only), load noiseless", dict(base, RSTOP=10.0), dict(noiseless_load=True)),
             ("hFE x2 in every transistor, load noiseless", dict(base, XLIB=tmc2.scaled("Q2N3866", "Q3866T", TF=1.8, CJC=2.5, BF=2.0) + tmc2.scaled("Q2N5160", "Q5160H", BF=2.0), Q1='Q5160H', Q2='Q5160H'), dict(noiseless_load=True)),
             ("noise at the preamp output bus (before the output modules)", base, dict(out="bus1", noiseless_load=True))]
    R = list(ex.map(_nf, cases)); json.dump(R, open(os.path.join(HERE, "results_tmc3_nf.json"), "w"), indent=1, default=float)
    for r in R:
        if 'error' in r: print(r['case'], "ERROR", r['error']); continue
        x = r['r']; print(f"{r['case'][:80]:80s} NF 1/7/30 {x['1']['nf']:.2f}/{x['7']['nf']:.2f}/{x['30']['nf']:.2f}")
        print("      7 MHz shares: " + "; ".join(f"{k} {v*100:.0f}%" for k, v in x['7']['share'].items() if v > 0.01))
        print("      largest terms: " + "; ".join(f"{k} {v*100:.0f}%" for k, v in list(x['7']['big_terms'].items())[:8]))
# ---------- nine-jack stability screen ----------
def scaled_norm(S):
    """As reve3.scaled_norm: min over t of the largest singular value of D S D^-1, D = diag(1, t, ..., t). Below 1 at every frequency (and stable on 50 ohm) => no passive terminations on the nine jacks can make it oscillate."""
    out = np.zeros(len(S)); tt = np.logspace(-3, 3, 121); n = S.shape[1]
    for i, s in enumerate(S):
        out[i] = min(np.linalg.norm((np.array([1.0] + [t]*(n - 1))[:, None]*s)/np.array([1.0] + [t]*(n - 1))[None, :], 2) for t in tt)
    return out
def smatrix(P, f0=20e6, f1=250e6, ppd=60):
    N = 2*P['NMOD']; ports = ["in"] + [f"p{i}" for i in range(1, N + 1)]; S = None
    for k, pk in enumerate(ports):
        t = net(P) + "".join(f"RT{j} {pj} 0 50\n" for j, pj in enumerate(ports) if j != k) + f"VD dk 0 AC 2\nRD dk {pk} 50\n"
        d = tmc.run(t, f"ac dec {ppd} {f0:g} {f1:g}", " ".join(f"v({p})" for p in ports)); f = d[:, 0]
        if S is None: S = np.zeros((len(f), len(ports), len(ports)), complex)
        for j in range(len(ports)): S[:, j, k] = d[:, 1 + 2*j] + 1j*d[:, 2 + 2*j] - (1 if j == k else 0)
    return f, S
def _st(a):
    n, k = a; P = dict(D); P.update(k); f1 = P.pop('_f1', 250e6)
    try:
        P = refine(P); f, S = smatrix(P, f1=f1); g = scaled_norm(S); i = int(np.argmax(g)); s21 = 20*np.log10(abs(S[:, 1, 0])); j = int(np.argmax(s21))
        refl = np.abs(np.array([np.diag(s) for s in S])).max(axis=1); kr = int(np.argmax(refl))
        return dict(case=n, norm=float(g[i]), f_norm_MHz=float(f[i]/1e6), peak_dB=float(s21[j]), f_peak_MHz=float(f[j]/1e6), refl=float(refl[kr]), f_refl_MHz=float(f[kr]/1e6),
                    f_MHz=[float(x/1e6) for x in f], g=[float(x) for x in g], s21=[float(x) for x in s21], dc=P['_dc'])
    except Exception as e: return dict(case=n, error=str(e)[-300:])
def stab(ex, part, cases):
    R = list(ex.map(_st, cases)); json.dump(R, open(os.path.join(HERE, f"results_tmc3_{part}.json"), "w"), indent=1, default=float)
    for r in R: print(f"{r['case'][:60]:60s} " + (r['error'][-80:] if 'error' in r else f"scaled norm max {r['norm']:.3f} at {r['f_norm_MHz']:.0f} MHz | S21 peak {r['peak_dB']:+.1f} dB at {r['f_peak_MHz']:.0f} | largest |Sii| {r['refl']:.2f} at {r['f_refl_MHz']:.0f}"), flush=True)
    return R
def part_stab(ex):
    """Nine-jack screen, 20-250 MHz, for the TMC architecture: model corners, supplies, stopper values. Layout parasitics: TO-39 leads (3 nH) and 20 nH bus wiring only - no routed board yet."""
    c = [("TMC 27 V, 2N3866 typical, 100 ohm stoppers", dict(VS=27.0, VCEO=12.0)),
         ("TMC 27 V, library (fast) 2N3866", dict(VS=27.0, VCEO=12.0, XLIB="", Q3='Q2N3866', QO='Q2N3866')),
         ("TMC 27 V, 2N3866 at limits", dict(VS=27.0, VCEO=12.0, XLIB=LM, Q3='Q3866M', QO='Q3866M')),
         ("24 V, 2N3866 typical, 100 ohm", dict(VS=24.0, VCEO=12.0)), ("24 V, library (fast) 2N3866, 100 ohm", dict(VS=24.0, VCEO=12.0, XLIB="", Q3='Q2N3866', QO='Q2N3866')),
         ("24 V, fast 2N3866, 47 ohm stoppers", dict(VS=24.0, VCEO=12.0, XLIB="", Q3='Q2N3866', QO='Q2N3866', RSTOP=47.0)),
         ("24 V, fast 2N3866, 220 ohm stoppers", dict(VS=24.0, VCEO=12.0, XLIB="", Q3='Q2N3866', QO='Q2N3866', RSTOP=220.0)),
         ("24 V, fast 2N3866, bus wiring 60 nH", dict(VS=24.0, VCEO=12.0, XLIB="", Q3='Q2N3866', QO='Q2N3866', LBUS=60e-9)),
         ("18 V, 2N3866 typical, 100 ohm", dict(VS=18.0, VCEO=9.0)), ("15 V, fast 2N3866, 100 ohm", dict(VS=15.0, VCEO=7.5, XLIB="", Q3='Q2N3866', QO='Q2N3866'))]
    stab(ex, "stab", c)
def part_stab2(ex):
    """Damping of the input follower Q1, whose input (antenna jack) shows |S11| > 1 near 110-200 MHz in the reconstruction."""
    c = []
    for lab, m in (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')), ("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B'))):
        for rs in (22.0, 47.0, 100.0):
            c.append((f"24 V, Q1 stopper {rs:.0f} ohm, {lab}", dict(VS=24.0, VCEO=12.0, RSQ1=rs, **m)))
        c.append((f"24 V, Q1 stopper 47 + push-pull stoppers 10, {lab}", dict(VS=24.0, VCEO=12.0, RSQ1=47.0, RSPP=10.0, **m)))
    stab(ex, "stab2", c)
def part_stab3(ex):
    """Further damping of Q1 for the slower 2N3866 corners, at 24 V."""
    c = []
    for lab, m in (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B'))):
        c += [(f"Q1 stopper 150, {lab}", dict(RSQ1=150.0, **m)), (f"Q1 stopper 220, {lab}", dict(RSQ1=220.0, **m)), (f"Q1 100 + push-pull 47, {lab}", dict(RSQ1=100.0, RSPP=47.0, **m)),
              (f"Q1 100 + shunt 100R+10p, {lab}", dict(RSQ1=100.0, RDQ=100.0, CDQ=10e-12, **m)), (f"Q1 47 + push-pull 47, {lab}", dict(RSQ1=47.0, RSPP=47.0, **m))]
    stab(ex, "stab3", [(n, dict(VS=24.0, VCEO=12.0, **k)) for n, k in c])
def part_stab4(ex):
    """The chosen damping (220 ohm Q1 base stopper) screened to 600 MHz under every model case, at 27 V and 24 V and the two output currents."""
    M = (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')), ("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')))
    c = [(f"{V:.0f} V Io {io*1e3:.0f}, Q1 stopper 220, {lab}", dict(VS=V, VCEO=vce, IO=io, RSQ1=220.0, _f1=600e6, **m)) for V, vce, io in ((27.0, 13.5, 0.062), (24.0, 12.0, 0.045), (18.0, 14.0, 0.045)) for lab, m in M]
    stab(ex, "stab4", c)
def part_stab5(ex):
    M = (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')), ("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')))
    c = [(f"{V:.0f} V, Q1 220 || {L*1e9:.0f} nH, {lab}", dict(VS=V, VCEO=vce, IO=io, RSQ1=220.0, LSQ1=L, _f1=600e6, **m)) for V, vce, io in ((24.0, 12.0, 0.045), (27.0, 13.5, 0.062)) for L in (150e-9, 330e-9) for lab, m in M]
    stab(ex, "stab5", c)
def part_stab6(ex):
    M = (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')))
    D6 = (("snubber 47R+47p", dict(SNR=47.0, SNC=47e-12)), ("snubber 22R+100p", dict(SNR=22.0, SNC=100e-12)), ("Q1 47 + snubber 47R+47p", dict(RSQ1=47.0, SNR=47.0, SNC=47e-12)),
          ("Q1 100 + snubber 47R+47p", dict(RSQ1=100.0, SNR=47.0, SNC=47e-12)), ("Q1 47 + snubber 22R+100p", dict(RSQ1=47.0, SNR=22.0, SNC=100e-12)))
    c = [(f"24 V Io 45, {dl}, {lab}", dict(VS=24.0, VCEO=12.0, IO=0.045, _f1=400e6, **d, **m)) for dl, d in D6 for lab, m in M]
    stab(ex, "stab6", c)
def part_stab7(ex):
    M = (("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')), ("typical, 27 V Io 62", dict(VS=27.0, VCEO=13.5, IO=0.062)), ("limits, 27 V Io 62", dict(VS=27.0, VCEO=13.5, IO=0.062, XLIB=LM, Q3='Q3866M', QO='Q3866M')))
    c = [(f"Q1 47 + snubber 47R+47p, {lab}", dict(dict(VS=24.0, VCEO=12.0, IO=0.045, RSQ1=47.0, SNR=47.0, SNC=47e-12, _f1=600e6), **m)) for lab, m in M]
    stab(ex, "stab7", c)
def part_stab8(ex):
    M = (("typical", dict()), ("limits", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')), ("fast", dict(XLIB="", Q3='Q2N3866', QO='Q2N3866')), ("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')))
    c = [(f"24 V Io 45, diplexer 100 MHz, Q1 stopper {rs:.0f}, {lab}", dict(VS=24.0, VCEO=12.0, IO=0.045, DPX=100e6, RSQ1=rs, _f1=600e6, **m)) for rs in (0.0, 47.0) for lab, m in M]
    c += [(f"27 V Io 62, diplexer 100 MHz, Q1 stopper 47, {lab}", dict(VS=27.0, VCEO=13.5, IO=0.062, DPX=100e6, RSQ1=47.0, _f1=600e6, **m)) for lab, m in M[:2]]
    stab(ex, "stab8", c)
if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in sys.argv[1:]: print("====", p, flush=True); globals()["part_" + p](ex)
