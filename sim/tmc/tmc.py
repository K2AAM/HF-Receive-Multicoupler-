#!/usr/bin/env python3
"""Reconstruction of the TMC AMC-21C RF circuitry (Technical Manual for the AMC-21, figures 7.2 Preamplifier A10735 and 7.4 Output Amplifier AX10055/56),
50 ohm version, as an engineering control for revision E.4. Supply -27 V (collectors of the NPN followers at ground). Values from the figures; where the
manual gives none, the assumption is stated in DEFAULT below. Usage: python3 tmc.py <part> ...   Results: results_tmc_<part>.json"""
import os, sys, json, subprocess, tempfile, copy
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = open(os.path.join(HERE, "tmc_models.lib")).read() + ".model D1N456A D(IS=2n N=1.8 RS=1 CJO=3p BV=30)\n.model D1N914 D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n BV=75)\n.model D1N4148 D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n BV=75)\n"
DEFAULT = dict(
    VS=27.0,            # supply magnitude (manual: -27 V DC, set by R7 on the regulator)
    TN=3.0,             # T1 turns ratio, secondary / primary. NOT GIVEN in the manual: inferred from R1 (510 ohm, 50 ohm units; 910 ohm, 75 ohm units) in parallel with the 2.2 kohm bias divider, which reflects to about 50 / 75 ohm with a 1:3 ratio, and from the stated 8 dB preamplifier voltage gain
    TLP=300e-6,         # T1 primary inductance: ASSUMED (enough for 100 kHz)
    TLK=50e-9,          # T1 leakage inductance referred to the primary: ASSUMED
    R6=250.0,           # push-pull bias trimmer setting: NOT GIVEN (the manual says no adjustment is required); sets the quiescent current of Q2/Q3, swept in part "bias"
    NMOD=4,             # output modules: 4 = 8 outputs, as in our unit
    LCH=220e-6, CCH=2e-12, RCH=30e3,   # 220 uH chokes: self-capacitance and loss ASSUMED
    Q1='Q2N5160', Q2='Q2N5160', Q3='Q2N3866', QO='Q2N3866',
    LBUS=20e-9,         # wiring inductance between the preamplifier output and each module: ASSUMED
    CJACK=0.05e-12,     # stray between adjacent output jacks: ASSUMED
)
def ch(n, a, b, P, L=None): L = L or P['LCH']; return f"L{n} {a} {b} {L}\nC{n}P {a} {b} {P['CCH']}\nR{n}P {a} {b} {P['RCH']}\n"
def net(P, src="50", load="50"):
    k = np.sqrt(1 - P['TLK']/P['TLP']); s = f"* TMC AMC-21C reconstruction\n{LIB}\n{P.get('XLIB', '')}\nVSUP vm 0 -{P['VS']}\n"
    # preamplifier A10735-6 (50 ohm): L1 33 uH and C1 0.1 uF supply filter; Q1 2N5160 PNP emitter follower; complementary push-pull Q2 2N5160 / Q3 2N3866
    s += ch("PL1", "vm", "vp", P, 33e-6) + "CP1 vp 0 0.1u\nCP6 vp 0 0.1u\nCP8 vp 0 0.01u\nCP9 vp 0 0.01u\n"
    s += f"LP1 in 0 {P['TLP']}\nLS1 sec 0 {P['TN']**2*P['TLP']}\nKT LP1 LS1 {k:.9f}\nCT1 sec 0 3p\n"
    s += "RP1 sec 0 510\nCP3 sec b1 0.01u\nRP2 b1 vp 8.2k\nRP3 b1 0 3k\n"
    s += f"XQ1 vp b1 e1 {P['Q1']}\nRP4 e1 x4 330\n" + ch("PL3", "x4", "0", P)
    s += "CP4 e1 b2 0.01u\nCP5 e1 b3 0.01u\n"
    s += "RP7 0 y7 2k\n" + ch("PL5", "y7", "b3", P) + f"RP6 b3 z6 {P['R6']}\nDCR1 z6 b2 D1N456A\n" + ch("PL4", "b2", "w5", P) + "RP5 w5 vp 2k\n"
    s += f"XQ2 vp b2 e2 {P['Q2']}\nXQ3 0 b3 e3 {P['Q3']}\nRP8 e2 o 7.5\nRP9 e3 o 7.5\nCP7 o bus0 0.1u\nRBLD bus0 0 1Meg\n"
    # output modules AX10055: two 2N3866 followers each, bases biased from -27 V by 4.7k / 3.3k, emitter load 220 ohm 1 W + 220 uH, 47 ohm output resistor
    for m in range(1, P['NMOD'] + 1):
        s += f"LBU{m} bus0 bus{m} {P['LBUS']}\n" + ch(f"M{m}L1", "vm", f"vm{m}", P) + f"CM{m}1 vm{m} 0 0.1u\n"
        for j, side in ((1, 'a'), (2, 'b')):
            i = 2*(m - 1) + j; b, e = f"bo{i}", f"eo{i}"
            s += f"CI{i} bus{m} ri{i} 0.047u\nRI{i} ri{i} {b} 100\nRBA{i} {b} vm{m} 4.7k\nRBB{i} {b} 0 3.3k\nXQO{i} 0 {b} {e} {P['QO']}\n"
            s += f"RE{i} {e} k{i} 220\n" + ch(f"LE{i}", f"k{i}", f"vm{m}", P) + f"RO{i} {e} oo{i} 47\nCO{i} oo{i} p{i} 0.1u\nCJ{i} p{i} 0 2p\n"
            if i > 1: s += f"CJX{i} p{i-1} p{i} {P['CJACK']}\n"
    return s
def terms(P, skip=()):
    return "".join(f"RL{i} p{i} 0 50\n" for i in range(1, 2*P['NMOD'] + 1) if i not in skip)
def run(text, an, vecs, opts=".options reltol=1e-5 abstol=1e-12 vntol=1e-8 method=gear itl1=500 gmin=1e-13"):
    fn = tempfile.mktemp(suffix=".txt"); cir = tempfile.mktemp(suffix=".cir")
    open(cir, "w").write(text + f"{opts}\n.control\n{an}\nset wr_singlescale\nwrdata {fn} {vecs}\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True).stdout + ""; os.remove(cir)
    if not os.path.exists(fn): raise RuntimeError(out[-500:])
    if "Transient op" in out or "source stepping failed" in out: raise RuntimeError("operating point did not converge normally")
    d = np.loadtxt(fn, ndmin=2); os.remove(fn); return d
def dc(P):
    v = "v(b1) v(e1) v(b2) v(b3) v(e2) v(e3) v(o) v(bo1) v(eo1) i(VSUP) i(XQ2.LC) i(XQ3.LC)"
    d = run(net(P) + terms(P), "op", "v(b1) v(e1) v(b2) v(b3) v(e2) v(e3) v(o) v(bo1) v(eo1) i(VSUP)")
    r = dict(zip(["b1", "e1", "b2", "b3", "e2", "e3", "o", "bo1", "eo1", "isup"], [float(x) for x in d[0, 1:]]))
    r['iq_pushpull_mA'] = float((r['e3'] - r['e2'])/15e-3 if r['e3'] > r['e2'] else 0.0)      # current through R8 + R9 when both conduct (approximation: the base current paths are small)
    r['iq1_mA'] = float(-r['e1']/330e-3); r['io_mA'] = float((r['eo1'] + P['VS'])/220e-3); r['isup_mA'] = float(-r['isup']*1e3); r['p_W'] = r['isup_mA']*P['VS']/1e3
    r['p_q1_W'] = r['iq1_mA']/1e3*(r['e1'] + P['VS']); r['p_out_W'] = r['io_mA']/1e3*(-r['eo1']); r['p_re_W'] = (r['io_mA']/1e3)**2*220; r['p_q2_W'] = r['iq_pushpull_mA']/1e3*(r['e2'] + P['VS']); r['p_q3_W'] = r['iq_pushpull_mA']/1e3*(-r['e3'])
    return r
def ac(P, F=(0.1e6, 1e6, 7e6, 14e6, 30e6, 40e6, 50e6, 60e6, 88e6)):
    F = list(F); fs = " ".join(f"{f:g}" for f in F)
    a = run(net(P) + terms(P) + "VS src 0 AC 2\nRS src in 50\n", "ac dec 400 5e4 2e8", "v(p1) v(p2) v(p3) v(in)")
    f = a[:, 0]; g = lambda col: a[:, col] + 1j*a[:, col + 1]
    s21 = 20*np.log10(np.abs(g(1))); s11 = 20*np.log10(np.abs(g(7) - 1)); idx = [int(np.argmin(abs(f - x))) for x in F]
    b = run(net(P) + terms(P, skip=(1,)) + "RS in 0 50\nVD dr 0 AC 2\nRD dr p1 50\n", "ac dec 400 5e4 2e8", "v(p1) v(p2) v(p3) v(in)")
    s22 = 20*np.log10(np.abs(b[:, 1] + 1j*b[:, 2] - 1)); i12 = 20*np.log10(np.abs(b[:, 3] + 1j*b[:, 4])); i13 = 20*np.log10(np.abs(b[:, 5] + 1j*b[:, 6])); i1in = 20*np.log10(np.abs(b[:, 7] + 1j*b[:, 8]))
    band = (f >= 1e6) & (f <= 30e6); band2 = (f >= 0.1e6) & (f <= 30e6)
    return dict(f_MHz=[x/1e6 for x in F], gain_dB=[float(s21[k]) for k in idx], flat_1_30=float(s21[band].max() - s21[band].min()), flat_0p1_30=float(s21[band2].max() - s21[band2].min()),
                s11_worst=float(s11[band2].max()), s22_worst=float(s22[band2].max()), iso_same_module=float(-i12[band2].max()), iso_next_module=float(-i13[band2].max()), iso_out_in=float(-i1in[band2].max()),
                gain_peak_above_band=float(s21[(f > 30e6) & (f < 2e8)].max()), f_peak_MHz=float(f[(f > 30e6) & (f < 2e8)][int(np.argmax(s21[(f > 30e6) & (f < 2e8)]))]/1e6))
def noise(P, F=(1e6, 7e6, 30e6)):
    out = []
    for f0 in F:
        tl = terms(P).replace("RL1 p1 0 50\n", "RL1 p1 0 50 noisy=0\n")      # standard convention (see mc2.noise): T0 = 290 K, measured-output load noiseless
        d = run(net(P) + tl + "VS src 0 DC 0 AC 1\nRS src in 50\n.options temp=16.85\n", f"noise v(p1) VS lin 3 {f0*0.99:g} {f0*1.01:g}\nsetplot noise1", "inoise_spectrum")
        out.append(float(10*np.log10(d[1, 1]**2/(4*1.380649e-23*290.0*50))))
    return out
def twotone(P, f1, pin=0.0, df=0.5e6, dt=0.25e-9, opts=".options reltol=1e-4 abstol=1e-11 vntol=1e-7 method=gear maxord=2 cshunt=1e-14"):
    vpk = np.sqrt(2*50*1e-3*10**(pin/10))*2; T = 1/df
    d = run(net(P) + terms(P) + f"VA src y SIN(0 {vpk} {f1})\nVB y 0 SIN(0 {vpk} {f1 + df})\nRS src in 50\n", f"tran {dt} {8*T} {4*T} {dt}\nlinearize v(p1)", "v(p1)", opts=opts)
    v = d[:, 1] - d[:, 1].mean(); n = len(v); w = np.hanning(n); sp = np.abs(np.fft.rfft(v*w))/np.sum(w)*2; fr = np.fft.rfftfreq(n, dt)
    Pw = lambda f: 10*np.log10(max(sp[int(np.argmin(abs(fr - f)))], 1e-12)**2/2/50*1e3)
    fund = Pw(f1); im3 = max(Pw(2*f1 - df), Pw(2*(f1 + df) - f1)); im2 = Pw(2*f1 + df)
    return dict(f1_MHz=f1/1e6, pin=pin, out=fund, im3=im3, im2=im2, iip3=pin + (fund - im3)/2, iip2=pin + (fund - im2))
def perf(P):
    r = dict(dc=dc(P))
    try: r['ac'] = ac(P)
    except Exception as e: r['ac_error'] = str(e)[-200:]
    try: r['nf'] = noise(P)
    except Exception as e: r['nf_error'] = str(e)[-200:]
    for f in (7e6, 28e6):
        try: r[f"tt_{f/1e6:g}"] = twotone(P, f, pin=5.0); r[f"tt_{f/1e6:g}_m10"] = twotone(P, f, pin=0.0)
        except Exception as e: r[f"tt_{f/1e6:g}"] = dict(error=str(e)[-200:])
    return r
def show(name, r):
    d = r['dc']; a = r.get('ac', {}); s = f"{name[:40]:40s} Iq1 {d['iq1_mA']:.0f} Iqpp {d['iq_pushpull_mA']:.0f} Iout {d['io_mA']:.0f} mA, supply {d['isup_mA']:.0f} mA {d['p_W']:.1f} W"
    if a: s += f" | gain 0.1/1/7/30 {a['gain_dB'][0]:+.2f}/{a['gain_dB'][1]:+.2f}/{a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} flat {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} S22 {a['s22_worst']:.1f} iso {a['iso_same_module']:.0f}/{a['iso_next_module']:.0f} pk {a['gain_peak_above_band']:+.1f}@{a['f_peak_MHz']:.0f}"
    if 'nf' in r: s += f" | NF {r['nf'][0]:.1f}/{r['nf'][1]:.1f}/{r['nf'][2]:.1f}"
    for k in ('tt_7', 'tt_28'):
        t = r.get(k, {}); u = r.get(k + "_m10", {}); s += f" | {k[3:]}: " + (t['error'][-50:] if 'error' in t else f"IIP3 {t['iip3']:.1f} ({u.get('iip3', float('nan')):.1f} at 0 dBm) IIP2 {t['iip2']:.1f} ({u.get('iip2', float('nan')):.1f})")
    print(s, flush=True)
def _p(a): n, k = a; P = dict(DEFAULT); P.update(k); r = perf(P); r['case'] = n; r['P'] = {x: y for x, y in P.items()}; return r
import re
def scaled(base, name, **k):
    """A copy of one of the TO-39 models in tmc_models.lib (subckt name `base`) with model parameters multiplied, as subckt `name`."""
    t = open(os.path.join(HERE, "tmc_models.lib")).read(); m = re.search(r"^\.subckt %s c b e\n(.*?)\.ends" % base, t, re.S | re.M); body = m.group(1)
    mname = re.search(r"^Q1 ci bi ei (\S+)$", body, re.M).group(1); mline = re.search(r"^\.MODEL %s .*$" % mname, t, re.M | re.I).group(0)
    for p, v in k.items():
        mm = re.search(r"\b%s=([-+0-9.eE]+)([a-zA-Z]?)" % p, mline); u = dict(p=1e-12, n=1e-9, f=1e-15, m=1e-3).get(mm.group(2).lower(), 1) if mm.group(2) else 1
        mline = mline.replace(mm.group(0), f"{p}={float(mm.group(1))*u*v:.5g}", 1)
    return mline.replace(mname, "M" + name, 1) + f"\n.subckt {name} c b e\n" + body.replace(mname, "M" + name) + ".ends\n"
def pxt_lib():
    sys.path.insert(0, os.path.join(HERE, "..", "amc21")); import reve4
    return open(os.path.join(HERE, "..", "amc21", "models_e3.lib")).read() + "\n" + reve4.nx() + "\n"
TYP3866 = dict(TF=1.8, CJC=2.5)      # brings the 2N3866 set to the data sheet's typical fT (800 MHz at 50 mA, 15 V) and typical Cob (2.8 pF at 28 V)
MIN3866 = dict(TF=2.8, CJC=3.2)      # the data sheet's limits: fT 500 MHz minimum, Cob 3.5 pF maximum
def part_ctrl(ex):
    """The reconstruction as an engineering control: realistic 2N3866 corners, PXT2222A in the output modules, and the supply voltage."""
    LT = scaled("Q2N3866", "Q3866T", **TYP3866); LM = scaled("Q2N3866", "Q3866M", **MIN3866)
    cases = [("2N3866 at data-sheet typical fT and Cob", dict(XLIB=LT, Q3='Q3866T', QO='Q3866T')), ("2N3866 at data-sheet limits (fT 500 MHz, Cob 3.5 pF)", dict(XLIB=LM, Q3='Q3866M', QO='Q3866M')),
             ("outputs PXT2222A, Nexperia model, TMC bias", dict(XLIB=pxt_lib(), QO='QPXTN')), ("outputs PXT2222A, Philips set, TMC bias", dict(XLIB=pxt_lib(), QO='QPXT2222A')),
             ("supply 15 V (outputs about 37 mA, 6.9 V)", dict(VS=15.0)), ("supply 15 V, 2N3866 typical", dict(VS=15.0, XLIB=LT, Q3='Q3866T', QO='Q3866T')),
             ("supply 15 V, outputs PXT2222A Nexperia", dict(VS=15.0, XLIB=pxt_lib(), QO='QPXTN'))]
    R = list(ex.map(_p, cases)); json.dump(R, open(os.path.join(HERE, "results_tmc_ctrl.json"), "w"), indent=1, default=float)
    for r in R: show(r['case'], r)
def part_base(ex):
    """The reconstruction at its nominal assumptions, the bias trimmer across its useful range, the other 2N5160 parameter set, and 16 outputs."""
    cases = [("TMC nominal (R6 250, 8 outputs)", {})] + [(f"R6 {r6:.0f} ohm", dict(R6=r6)) for r6 in (200, 300)] + [("2N5160 set B", dict(Q1='Q2N5160B', Q2='Q2N5160B')), ("16 outputs", dict(NMOD=8)), ("T1 1:2.5", dict(TN=2.5))]
    R = list(ex.map(_p, cases)); json.dump(R, open(os.path.join(HERE, "results_tmc_base.json"), "w"), indent=1, default=float)
    for r in R: show(r['case'], r)
if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in sys.argv[1:]: print("====", p, flush=True); globals()["part_" + p](ex)
