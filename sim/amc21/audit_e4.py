#!/usr/bin/env python3
"""Rev E.4 model audit: the two PXT2222A models (Philips-era PZT2222A parameter set used in E.3; Nexperia's own PXT2222A file) measured in simple test benches
at the data-sheet conditions and at the AMC-21 operating points, so that each can be compared with the data sheet of 2026-10-20 and with each other.
Writes results_e4_audit.json. Both models are used with the same estimated SOT-89 package parasitics (in the wrappers QPXT2222A and QPXTN)."""
import os, re, sys, json, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import reve4
LIB = open(os.path.join(HERE, "models_e3.lib")).read() + "\n" + reve4.nx() + "\n"
MODELS = {"Philips set (E.3)": "QPXT2222A", "Nexperia file": "QPXTN"}
def run(net, vecs, analysis):
    fn = tempfile.mktemp(suffix=".txt"); cir = tempfile.mktemp(suffix=".cir")
    open(cir, "w").write("* audit\n" + LIB + net + f"\n.control\n{analysis}\nset wr_singlescale\nwrdata {fn} {vecs}\n.endc\n.end\n")
    out = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True).stdout; os.remove(cir)
    if not os.path.exists(fn): raise RuntimeError(out[-500:])
    d = np.loadtxt(fn, ndmin=2); os.remove(fn); return d
def ic_bias(q, ic, vce, extra=""):
    """Collector held at vce, collector current set to ic by an ideal current into the emitter (the base is AC- and DC-grounded through 0 V)."""
    return f"VC c 0 {vce}\nVB b 0 0\nIE e 0 DC {ic}\nXQ c b e {q}\n" + extra
def ft(q, ic, vce):
    """|h21| with the collector AC-shorted, at frequencies from 10 MHz to 1 GHz; fT taken as |h21| x f at 100 MHz (the data-sheet method) and as the unity crossing."""
    net = f"VC c 0 {vce}\nIB 0 b DC {ic/150} AC 1\nRB b 0 1e9\nXQ c b e {q}\nVE e 0 0\n"
    # set IB to hit ic: iterate on DC
    ib = ic/200
    for _ in range(6):
        d = run(net.replace(f"DC {ic/150}", f"DC {ib}"), "i(VC)", "op"); icn = -float(d[0, 1]); ib *= ic/icn
    d = run(net.replace(f"DC {ic/150}", f"DC {ib}"), "i(VC)", "ac dec 50 1e7 3e9"); f = d[:, 0]; h = np.abs(d[:, 1] + 1j*d[:, 2])
    k = int(np.argmin(abs(f - 1e8))); fx = f[np.where(h < 1)[0][0]] if (h < 1).any() else None
    return dict(h21_100MHz=float(h[k]), fT_from_100MHz_MHz=float(h[k]*f[k]/1e6), f_unity_MHz=None if fx is None else float(fx/1e6), hfe_dc=float(ic/ib))
def cap(q, which, v):
    """Cc: collector-base capacitance at VCB = v with the emitter open; Ce: emitter-base at VEB = v with the collector open. 1 MHz, the data-sheet frequency."""
    if which == "Cc": net = f"VC c 0 DC {v} AC 1\nVB b 0 0\nRE e 0 1e12\nXQ c b e {q}\n"; vec = "i(VC)"
    else: net = f"VE e 0 DC {v} AC 1\nVB b 0 0\nRC c 0 1e12\nXQ c b e {q}\n"; vec = "i(VE)"
    d = run(net, vec, "ac lin 1 1e6 1e6"); i = d[0, 1] + 1j*d[0, 2]; return float(abs(i.imag)/(2*np.pi*1e6)*1e12)
def hfe_vbe(q, ics, vce=10.0):
    out = []
    for ic in ics:
        net = f"VC c 0 {vce}\nIB 0 b DC 1u\nXQ c b e {q}\nVE e 0 0\n"; ib = ic/200
        for _ in range(8):
            d = run(net.replace("DC 1u", f"DC {ib}"), "i(VC) v(b)", "op"); icn = -float(d[0, 1]); ib *= ic/icn
        out.append(dict(ic_mA=ic*1e3, hfe=float(ic/ib), vbe_V=float(d[0, 2])))
    return out
def early(q, ib, v1=2.0, v2=10.0):
    d = run(f"VC c 0 {v1}\nIB 0 b DC {ib}\nXQ c b e {q}\nVE e 0 0\n.dc VC {v1} {v2} 0.5\n".replace(".dc", "*"), "i(VC)", f"dc VC {v1} {v2} 0.5"); i = -d[:, 1]; v = d[:, 0]
    s = np.polyfit(v, i, 1); return dict(ib_mA=ib*1e3, ic_at_2V_mA=float(i[0]*1e3), ic_at_10V_mA=float(i[-1]*1e3), early_V=float(s[1]/s[0]))
def noise(q, ic=200e-6, vce=5.0, rs=2000.0, f=1e6):
    """Spot noise figure at the data-sheet condition: common emitter, source resistance rs, f = 1 MHz."""
    net = f"VC c 0 {vce}\nVS s 0 DC 0 AC 1\nRS s bx {rs}\nCB bx b 1u\nIB 0 b DC 1u\nXQ c b e {q}\nVE e 0 0\nHO o 0 VC 1000\n"      # noiseless transresistance readout of the collector current
    ib = ic/200
    for _ in range(8):
        d = run(net.replace("DC 1u", f"DC {ib}"), "i(VC)", "op"); icn = -float(d[0, 1]); ib *= ic/icn
    d = run(net.replace("DC 1u", f"DC {ib}") + ".noise v(o) VS lin 3 0.9e6 1.1e6\n".replace(".noise", "*"), "inoise_spectrum", f"noise v(o) VS lin 3 {f*0.9} {f*1.1}\nsetplot noise1")
    vn2 = float(d[1, 1])**2 if d.shape[1] > 1 else None; f0 = 1 + vn2/(4*1.380649e-23*300.15*rs)
    return dict(ic_uA=ic*1e6, rs=rs, nf_dB=float(10*np.log10(f0)))
def rbb(modeltext, ib):
    """The SPICE base resistance at base current ib: RB if IRB is not given, else RBM + 3 (RB - RBM)(tan z - z)/(z tan^2 z)."""
    g = lambda k, d=None: float(re.search(r"\b%s=([-+0-9.eE]+)" % k, modeltext).group(1)) if re.search(r"\b%s=" % k, modeltext) else d
    RB, IRB, RBM = g("RB"), g("IRB"), g("RBM")
    if IRB is None: return RB
    x = np.sqrt(1 + 144/np.pi**2*ib/IRB); z = (x - 1)/(24/np.pi**2*np.sqrt(ib/IRB)); return RBM + 3*(RB - RBM)*(np.tan(z) - z)/(z*np.tan(z)**2)
if __name__ == "__main__":
    OPS = [("Q1 (driver)", 14e-3, 6.2), ("port follower", 33e-3, 5.8), ("Q2 (driver)", 40e-3, 6.9), ("data-sheet fT point", 20e-3, 10.0)]
    R = {}
    for name, q in MODELS.items():
        r = dict(fT={f"{n} ({ic*1e3:.0f} mA, {v:.1f} V)": ft(q, ic, v) for n, ic, v in OPS}, Cc_10V_pF=cap(q, "Cc", 10.0), Cc_6V_pF=cap(q, "Cc", 6.0), Ce_0p5V_pF=cap(q, "Ce", 0.5),
                 hfe=hfe_vbe(q, [0.1e-3, 1e-3, 10e-3, 33e-3, 150e-3, 500e-3]), early=[early(q, ib) for ib in (0.15e-3, 1.3e-3)], noise_ds=noise(q))
        R[name] = r
    txt = {"Philips set (E.3)": re.search(r"^\.model MPZT2222A .*$", LIB, re.M).group(0), "Nexperia file": re.search(r"\.model MPXTN NPN\(.*?\)", LIB, re.S).group(0)}
    for name in R: R[name]['rbb_ohm'] = {f"{lab} ({ic*1e3:.0f} mA)": float(rbb(txt[name], ic/R[name]['hfe'][3]['hfe'])) for lab, ic in (("Q1", 14e-3), ("port", 33e-3), ("Q2", 40e-3))}
    json.dump(R, open(os.path.join(HERE, "results_e4_audit.json"), "w"), indent=1)
    for name, r in R.items():
        print("==", name)
        for k, v in r['fT'].items(): print(f"   fT {k}: {v['fT_from_100MHz_MHz']:.0f} MHz (|h21| x 100 MHz); unity at {v['f_unity_MHz']} MHz; hFE {v['hfe_dc']:.0f}")
        print(f"   Cc at VCB 10 V {r['Cc_10V_pF']:.2f} pF (data sheet <= 8); at 6 V {r['Cc_6V_pF']:.2f} pF | Ce at VEB 0.5 V {r['Ce_0p5V_pF']:.1f} pF (<= 25)")
        print("   hFE / VBE at VCE 10 V:", "; ".join(f"{h['ic_mA']:g} mA: {h['hfe']:.0f}, {h['vbe_V']:.3f} V" for h in r['hfe']))
        print("   Early:", "; ".join(f"IB {e['ib_mA']:.2f} mA: Ic {e['ic_at_2V_mA']:.0f} -> {e['ic_at_10V_mA']:.0f} mA, VA {e['early_V']:.0f} V" for e in r['early']))
        print(f"   NF at 200 uA, 5 V, 2 kohm, 1 MHz: {r['noise_ds']['nf_dB']:.2f} dB (data sheet <= 4)  | rbb at operating points: {r['rbb_ohm']}")
