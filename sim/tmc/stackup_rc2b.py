#!/usr/bin/env python3
"""Stackup check (rc2b): the E.4 simulations model the routed distribution tracks as series inductance only (LW 30 nH per half line, LBUS 20 nH
per pair feed) with NO track capacitance.  The board file carries no stackup block, so the fabricator's default applies.  This script replaces
those inductors with 6-section LC ladders computed from the routed lengths (design record section 33: half lines 77.9 / 78.1 mm, pair feeds
82.5-83.4 mm, 0.6 mm wide F.Cu over the In1 GND plane) for two JLCPCB 4-layer 1.6 mm stackups, and re-runs flatness and the stability screen.
Microstrip L' / C' from Hammerstad-Jensen (calculation, not field-solved).  SIMULATION ONLY.
   JLC04161H-7628: outer prepreg 7628, 0.2104 mm, er 4.4  -> Z0 37.6 ohm, L' 0.234 nH/mm, C' 0.165 pF/mm
   JLC04161H-3313: outer prepreg 3313, 0.0994 mm, er 4.1  -> Z0 22.4 ohm, L' 0.139 nH/mm, C' 0.277 pF/mm
Usage: python3 stackup_rc2b.py  -> results_rc2b_stackup.json"""
import os, sys, re, json
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tmc, tmc2, tmc3, charb_study as C
from tmc2 import D, refine
STACK = {"as simulated (L only)": None, "JLC04161H-7628": (0.234, 0.165), "JLC04161H-3313": (0.139, 0.277)}
LEN_HALF, LEN_FEED, NSEC = 78.0, 83.0, 6
_orig = tmc2.net
def ladder(name, a, b, Lp, Cp, length):
    L, Ct = Lp * length * 1e-9, Cp * length * 1e-12; s = ""; nodes = [a] + [f"{name}_{k}" for k in range(1, NSEC)] + [b]
    for k in range(NSEC):
        s += f"L{name}{k} {nodes[k]} {nodes[k+1]} {L/NSEC}\nC{name}{k} {nodes[k+1]} 0 {Ct/NSEC}\n"
    return s
def make_net(stack):
    def net(P):
        s = _orig(P)
        if not STACK[stack]: return s
        Lp, Cp = STACK[stack]; out = []
        for line in s.splitlines():
            m = re.match(r"^(LWd[AB]) (\S+) (\S+) ", line); n = re.match(r"^(LBU\d) (\S+) (\S+) ", line)
            if m: out.append(ladder(m.group(1), m.group(2), m.group(3), Lp, Cp, LEN_HALF).rstrip())
            elif n: out.append(ladder(n.group(1), n.group(2), n.group(3), Lp, Cp, LEN_FEED).rstrip())
            else: out.append(line)
        return "\n".join(out) + "\n"
    return net
def install(stack):
    f = make_net(stack); tmc2.net = f; tmc.net = f; tmc3.net = f if hasattr(tmc3, "net") else None
    for mod in (tmc3, C):
        if hasattr(mod, "net"): mod.net = f
def _flat(a):
    stack, asm, mn = a; install(stack); base = C.PROTO_OPT if asm == "OPT" else C.PROTO_REF
    P = dict(D); P.update(base); P.update(dict(C.MODELS)[mn]); r = tmc.ac(refine(P))
    return dict(stack=stack, asm=asm, model=mn, flat_1_30=r["flat_1_30"], g7=r["gain_dB"][2], g30=r["gain_dB"][4], s11=r["s11_worst"], s22=r["s22_worst"])
def _scr(a):
    stack, corner, T = a; install(stack)
    k = dict(C.PROTO_OPT, _temp=T, **(C.LOWCORNER if corner else {}))
    r = C._proto_reg((f"{stack} | {'low corner' if corner else 'nominal'} | {T} C", k, dict(C.MODELS)["limits"])); r["stack"] = stack; return r
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        F = list(ex.map(_flat, [(s, a, m) for s in STACK for a in ("OPT", "REF") for m, _ in C.MODELS]))
        S = list(ex.map(_scr, [(s, c, T) for s in STACK for c in (False, True) for T in (25, 60)]))
    for r in F: print(f"{r['stack']:24s} {r['asm']} {r['model']:14s} flat 1-30 {r['flat_1_30']:.3f} dB  g7 {r['g7']:+.2f} g30 {r['g30']:+.2f}  S11 {r['s11']:.1f} S22 {r['s22']:.1f}")
    for r in S: print(f"{r['case']:42s} screen {r['screen']:.4f} at {r['f_MHz']:.0f} MHz, >1: {r['above1']}")
    json.dump(dict(doc=__doc__, flat=F, screen=S), open(os.path.join(HERE, "results_rc2b_stackup.json"), "w"), indent=1)
