#!/usr/bin/env python3
"""Stability screen: (1) real part of the impedance seen looking into an output port and the input,
100 kHz-10 GHz, for several passive terminations on the other ports; a negative real part means some
passive load could make it oscillate. (2) transient kick with open-ended cables on every port."""
import numpy as np, os, copy, sys
import mc2
from amc import run

def loads(N, kind, skip=()):
    s = ""
    for i in range(1, N+1):
        if i in skip: continue
        if kind == '50': s += f"RL{i} p{i} 0 50\n"
        elif kind == 'open': s += f"RL{i} p{i} 0 1e6\n"
        elif kind == 'short': s += f"RL{i} p{i} 0 0.01\n"
        elif kind == 'cap': s += f"CL{i} p{i} 0 100p\nRL{i} p{i} 0 1e6\n"
        elif kind == 'cable': s += f"TL{i} p{i} 0 pe{i} 0 Z0=50 TD={3+0.7*i}n\nRL{i} pe{i} 0 1e6\n"
    return s

def zsweep(P, node, other, inp):
    fn = f"/tmp/z_{os.getpid()}.txt"
    skip = (1,) if node == 'p1' else ()
    src = {'50': "RS in 0 50\n", 'open': "RS in 0 1e6\n", 'short': "RS in 0 0.01\n", 'ind': "LS in ins 2u\nRSX ins 0 0.05\nRS in 0 1e6\n"}[inp] if node != 'in' else "RS in 0 1e6\n"
    net = "* z\n" + mc2.build(P) + src + loads(P['N'], other, skip) + f"IT 0 {node} AC 1\nRTP {node} 0 1e6\n" + \
          f".control\nac dec 80 1e5 1e10\nset wr_singlescale\nwrdata {fn} real(v({node})) imag(v({node}))\n.endc\n.end\n"
    run(net)
    d = np.loadtxt(fn); os.remove(fn)
    return d[:, 0], d[:, 1]

def screen(P, label):
    worst = (1e6, 0, '')
    for node in ('p1', 'in'):
        for other in ('50', 'open', 'short', 'cap', 'cable'):
            for inp in (('50', 'open', 'short', 'ind') if node == 'p1' else ('x',)):
                f, re_ = zsweep(P, node, other, inp)
                i = np.argmin(re_)
                if re_[i] < worst[0]: worst = (re_[i], f[i], f"{node}, others {other}, input {inp}")
    return worst

def kick(P):
    """Inject a 20 mA, 0.5 ns pulse on the bus and compare ringing early (5-15 ns) and late (50-60 ns).
    Returns the worst late/early ratio over several source and load cases; < 1 means it dies away."""
    nodes = "v(p1) v(e1) v(e2q) v(ta1) v(b1q) v(e1q)"
    worst = (0, ''); fallbacks = []
    for inp, il in (("LS in ina 1u\nRS ina 0 1e6\n", 'inductive'), ("RS in 0 1e6\n", 'open'), ("RS in 0 50\n", '50')):
        for ld in ('50', 'open', 'cap', 'short'):
            fn = f"/tmp/k_{os.getpid()}.txt"
            net = "* kick\n" + mc2.build(P) + inp + loads(P['N'], ld) + "IK 0 ta1 PULSE(0 20m 1n 0.1n 0.1n 0.5n 1)\n.options reltol=1e-4\n" + \
                  f".control\ntran 5p 61n 0 5p\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n"
            # Solver ladder. The first setting is the original one. One case ("front end bypassed, inductive source, open loads") stops with
            # "timestep too small" at the leading edge of the kick under trapezoidal integration at reltol 1e-4; Gear-2, a 2 ps step, or a
            # 1 fF / 1 Gohm shunt all get through it and agree to three figures, so this is a numerical stall, not a circuit event.
            ok = False
            for opt, step in ((".options reltol=1e-4", "5p"), (".options reltol=1e-4 method=gear maxord=2", "5p"), (".options reltol=1e-4", "2p")):
                for ts in ('61n', '60n', '62n', '63n', '64n'):   # ngspice sometimes aborts on the final step; retry with a different stop time
                    try:
                        run(net.replace('.options reltol=1e-4', opt).replace('tran 5p 61n 0 5p', f'tran {step} {ts} 0 {step}')); ok = True; break
                    except RuntimeError:
                        pass
                if ok:
                    if (opt, step) != (".options reltol=1e-4", "5p"): fallbacks.append(f"input {il}, loads {ld}: {opt.replace('.options ', '')}, step {step}")
                    break
            if not ok: raise RuntimeError(f"kick did not converge: input {il}, loads {ld}")
            d = np.loadtxt(fn); os.remove(fn)
            t = d[:, 0]; e = (t > 5e-9) & (t < 15e-9); l = (t > 50e-9) & (t < 60e-9)
            for k in range(1, d.shape[1]):
                r = np.ptp(d[l, k])/max(np.ptp(d[e, k]), 1e-12)
                if r > worst[0]: worst = (float(r), f"input {il}, loads {ld}")
    return worst + (fallbacks,)

def one(args):
    label, upd = args
    P = copy.deepcopy(mc2.BASE); P.update(upd)
    try:
        w = screen(P, label)
        a = f"{label:38s} min Re(Z) {w[0]:8.2f} ohm at {w[1]/1e6:9.1f} MHz ({w[2]})"
    except Exception as e:
        return f"{label:38s} SCREEN FAILED {str(e)[-160:]!r}"
    try:
        k = kick(P)
        return a + f" | kick late/early {k[0]:.4f} ({k[1]})"
    except Exception as e:
        import re
        m = re.search(r"time = ([-0-9.e+]+)", str(e))
        return a + f" | kick sim aborted at t={m.group(1) if m else '?'}"

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    cases = [
     ("BFQ19 plain sinks, RBUS 2.2", {}),
     ("BFQ19 White Rc=33, RBUS 2.2", dict(RCW=33)),
     ("BFQ19 White Rc=33, RBUS 0", dict(RCW=33, RBUS=0.01)),
     ("BFQ19 White, no driver stoppers", dict(RCW=33, RS1=0.01, RS2=0.01)),
     ("3866 White, same stoppers", dict(RCW=33, Q='Q3866P')),
     ("3866 White, RS1 100 RS2 47", dict(RCW=33, Q='Q3866P', RS1=100, RS2=47)),
     ("3866 White, RS1 150 RS2 68 RI 150", dict(RCW=33, Q='Q3866P', RS1=150, RS2=68, RI=150)),
     ("3866 plain, RS1 100 RS2 47", dict(Q='Q3866P', RS1=100, RS2=47)),
    ]
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, cases): print(r, flush=True)
