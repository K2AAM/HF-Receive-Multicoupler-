#!/usr/bin/env python3
"""E.4-M module test fixture: source and load impedances DERIVED FROM THE ASSEMBLED NETWORK (owner's brief: 'rather than assuming a
series 12-ohm resistor'). Simulation (ngspice small-signal, mod2_e4m netlists); not measured.

  Z_src(DA)  : Thevenin impedance seen by a DA-02 card at its backplane connector, looking back into BP-01 with PA-01 running and the
               other three DA-02 cards fitted (the card under test removed, a 1 A AC test current injected at its slot).
  H_oc(DA)   : open-circuit voltage at that slot per volt of 50-ohm source at the antenna jack (for setting the fixture drive level).
  Z_in(DA)   : input impedance of one DA-02 card at its connector (the load the backplane sees per card).
  Z_load(PA) : impedance PA-01 drives at its output connector (R190 / R191 + half lines + four DA-02 cards), PA-01 disconnected.
  Z_out(PA)  : PA-01 output impedance at its connector, distribution removed, input terminated in the front-end source.
"""
import os, sys, json, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import contextlib, io
import mod2_e4m as M
import tmc
from tmc2 import refine
F = [0.01e6, 0.1e6, 1e6, 7e6, 14e6, 30e6, 50e6]
def zprobe(net, node, extra=""):
    t = net + extra + f"IZ 0 {node} AC 1\n"
    d = tmc.run(t, "ac dec 50 5e3 6e7", f"v({node})"); f = d[:, 0]; z = d[:, 1] + 1j*d[:, 2]
    return [complex(np.interp(x, f, z.real) + 1j*np.interp(x, f, z.imag)) for x in F]
def vprobe(net, node, extra):
    t = net + extra; d = tmc.run(t, "ac dec 50 5e3 6e7", f"v({node})"); f = d[:, 0]; v = d[:, 1] + 1j*d[:, 2]
    return [complex(np.interp(x, f, v.real) + 1j*np.interp(x, f, v.imag)) for x in F]
def fmt(z): return dict(R=round(z.real, 2), X=round(z.imag, 2), mag=round(abs(z), 2))
R = {"doc": __doc__, "f_MHz": [x/1e6 for x in F], "cases": {}}
for base in ("OPT", "REF"):
    for on in ("0  ideal connectors (backplane, relays, card grounds only)", "C  DIN 41612 type C/2, G-S-G", "H  power/control connector + SMP blind-mate RF"):
        P = dict(M.D); P.update(M.BASES[base]); P["_opt"] = M.OPTIONS[on]; P = refine(P)
        n = M.mod_net(P) + tmc.terms(P); src = "VS src 0 AC 1\nRS src in 50\n"
        # slot 1 removed: open the backplane-side link of slot 1 (RLBU1) and remove card 1's loads
        cut1 = re.sub(r"^RLBU1 .*$", "RLBU1 bp1 bpl1 1G", n, flags=re.M)
        zs = zprobe(cut1, "bp1", "RS in 0 50\n")
        hoc = vprobe(cut1, "bp1", src)
        # one DA card's input impedance at its connector (backplane side of the link)
        zin = zprobe(cut1.replace("IZ", "IZ"), "bpl1", "RS in 0 50\n")
        # PA load: open the PA -> DIST link at the PA side
        o = M.OPTIONS[on]; cutpa = n
        cutpa = re.sub(r"^(L|R)CPO(a)? pao ", lambda m: m.group(0), cutpa, flags=re.M)
        if o["kind"] == "pin": cutpa = re.sub(r"^LCPO pao (\S+) ", r"LCPO paox \1 ", cutpa, flags=re.M); node_l = "paox"
        else: cutpa = re.sub(r"^LCPOa pao (\S+) ", r"LCPOa paox \1 ", cutpa, flags=re.M); node_l = "paox"
        cutpa += "RPAX pao paox 1G\n"
        zl = zprobe(cutpa, "paox", "RS in 0 50\n")
        zo = zprobe(cutpa, "pao", "RS in 0 50\n")
        R["cases"][f"{base} | {on}"] = dict(Z_src_DA=[fmt(z) for z in zs], H_oc_DA_dB=[round(20*np.log10(abs(h)*2), 2) for h in hoc],
                                            Z_in_DA=[fmt(z) for z in zin], Z_load_PA=[fmt(z) for z in zl], Z_out_PA=[fmt(z) for z in zo])
        print(base, on[:40]); c = R["cases"][f"{base} | {on}"]
        for k, f in enumerate(R["f_MHz"]):
            print(f"  {f:6.2f} MHz  Zsrc {c['Z_src_DA'][k]['R']:7.2f}{c['Z_src_DA'][k]['X']:+7.2f}j  Hoc {c['H_oc_DA_dB'][k]:+6.2f} dB  Zin(DA) {c['Z_in_DA'][k]['R']:8.1f}{c['Z_in_DA'][k]['X']:+8.1f}j"
                  f"  Zload(PA) {c['Z_load_PA'][k]['R']:6.2f}{c['Z_load_PA'][k]['X']:+6.2f}j  Zout(PA) {c['Z_out_PA'][k]['R']:6.2f}{c['Z_out_PA'][k]['X']:+6.2f}j")
json.dump(R, open(os.path.join(HERE, "results_fixture_z_e4m.json"), "w"), indent=1)
