#!/usr/bin/env python3
"""Rev E.4: what a small characterization board would show. One port follower exactly as on the AMC-21 board (bias divider, coupling capacitor, base stopper,
2N4401 current sink at about 33 mA, 47 ohm output resistor, 6 V emitter), driven from a 50 ohm source and loaded by 50 ohm, simulated with each PXT2222A model.
The point is to find measurements, possible with the bench listed in the brief, on which the two models disagree by much more than the measurement uncertainty."""
import os, sys, json, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import reve4, mc2
LIB = open(os.path.join(HERE, "models_e3.lib")).read() + "\n" + reve4.nx() + "\n" + mc2.MODELS
def stage(q, ri=220, ro=47, rsrc=50):
    # bias: emitter about 6.07 V at 32.7 mA as on the board (sink: 2N4401 from a 1.82 V reference through 33 ohm); base fed through 3.3k / 4.7k from 12 V as RBA / RBB
    return f"""VCC vcc 0 12
RBA b vcc 3.3k
RBB b 0 4.7k
CI src_c pi 220n
RS src src_c {rsrc}
RI pi b {ri}
XQ vcc b e {q}
QSK e sb sk Q4401
RSK sk 0 33
VSB sb 0 1.82
RO e eo {ro}
CO eo out 1u
RL out 0 50
"""
def run(net, an, vecs):
    fn = tempfile.mktemp(suffix=".txt"); cir = tempfile.mktemp(suffix=".cir")
    open(cir, "w").write("* char\n" + LIB + net + f".options reltol=1e-5 abstol=1e-12 vntol=1e-8 method=gear\n.control\n{an}\nset wr_singlescale\nwrdata {fn} {vecs}\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True).stdout; os.remove(cir)
    if not os.path.exists(fn): raise RuntimeError(out[-400:])
    d = np.loadtxt(fn, ndmin=2); os.remove(fn); return d
def sparams(q, ri):
    # S21 and S11 with the source port driving; S22 by driving the output through 50 ohm with the source port terminated
    a = run(stage(q, ri) + "VS src 0 AC 2\n", "ac lin 4 1e6 30e6", "v(out) v(src_c)")
    s21 = 20*np.log10(np.abs(a[:, 1] + 1j*a[:, 2])); s11 = 20*np.log10(np.abs((a[:, 3] + 1j*a[:, 4]) - 1))
    b = run(stage(q, ri).replace("RL out 0 50\n", "RL out d 50\nVD d 0 AC 2\n") + "VS src 0 0\n", "ac lin 4 1e6 30e6", "v(out)")
    s22 = 20*np.log10(np.abs((b[:, 1] + 1j*b[:, 2]) - 1)); return dict(f_MHz=list(a[:, 0]/1e6), s21_dB=list(s21), s11_dB=list(s11), s22_dB=list(s22))
def twotone(q, ri, f1, df=0.5e6, pin=0.0):
    vpk = np.sqrt(2*50*1e-3*10**(pin/10))*2; T = 1/df; dt = 0.25e-9
    d = run(stage(q, ri) + f"VS src 0 SIN(0 {vpk} {f1}) \nVS2 src x2 SIN(0 0 1)\n".replace("VS src 0 SIN", "VA src y SIN").replace("VS2 src x2 SIN(0 0 1)", f"VB y 0 SIN(0 {vpk} {f1 + df})"), f"tran {dt} {6*T} {2*T} {dt}\nlinearize v(out)", "v(out)")
    v = d[:, 1] - d[:, 1].mean(); n = len(v); sp = np.abs(np.fft.rfft(v))/n*2; fr = np.fft.rfftfreq(n, dt)
    P = lambda f: 10*np.log10((sp[int(np.argmin(abs(fr - f)))])**2/2/50*1e3)
    fund = P(f1); im3 = max(P(2*f1 - df), P(2*(f1 + df) - f1)); im2 = P(2*f1 + df)
    return dict(f1_MHz=f1/1e6, pin_dBm=pin, out_dBm=fund, im3_dBm=im3, im2_dBm=im2, iip3=pin + (fund - im3)/2, iip2=pin + (fund - im2))
if __name__ == "__main__":
    R = []
    for name, q in (("Philips set (E.3)", "QPXT2222A"), ("Nexperia file", "QPXTN")):
        for ri in (220, 100):
            r = dict(model=name, ri=ri, s=sparams(q, ri), tt=[twotone(q, ri, f) for f in (7e6, 28e6)])
            R.append(r)
            print(f"{name:18s} RI {ri:3d}: S21 1/30 MHz {r['s']['s21_dB'][0]:+.2f}/{r['s']['s21_dB'][-1]:+.2f} dB | S11 {r['s']['s11_dB'][-1]:.1f} | S22 1/30 MHz {r['s']['s22_dB'][0]:.1f}/{r['s']['s22_dB'][-1]:.1f} dB | "
                  + " | ".join(f"{t['f1_MHz']:.0f} MHz, 0 dBm tones: out {t['out_dBm']:.1f}, IM3 {t['im3_dBm']:.1f} dBm (IIP3 {t['iip3']:.1f}), IM2 {t['im2_dBm']:.1f} (IIP2 {t['iip2']:.1f})" for t in r['tt']), flush=True)
    json.dump(R, open(os.path.join(HERE, "results_e4_charboard.json"), "w"), indent=1)
