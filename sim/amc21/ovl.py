#!/usr/bin/env python3
"""Revision E overload sense: voltage on the clamp sense node (R27 27 ohm with D20 across it) against input level, 7 MHz carrier.
Q4 starts to conduct when the sense peaks reach about 0.55 to 0.6 V, which empties the hold capacitor and releases K7.
SIMULATED with a generic 1N4148 model; the trip level on a real board will differ by a dB or two. Q4, the hold timer and the relay are not simulated."""
import mc2, copy, os, numpy as np, sys
from amc import run
def sense(pdbm, att):
    P = copy.deepcopy(mc2.BASE); P['FE'] = dict(att=att); vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/ovl_{os.getpid()}.txt"
    run("* ovl\n" + mc2.build(P) + f"VS src 0 SIN(0 {vpk} 7e6)\nRS src in 50\n" + mc2.terms(8) +
        f".options reltol=1e-4\n.control\ntran 0.25n 8u 4u 0.25n\nlinearize v(cls) v(in)\nset wr_singlescale\nwrdata {fn} v(cls) v(in)\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); return float(np.mean(d[:, 1])*1e3), float(np.max(d[:, 1])*1e3)
if __name__ == '__main__':
    for att in (0, 1):
        print("pad", "in" if att else "out")
        for p in ((18, 20, 21, 22, 23, 24, 27) if not att else (30, 31, 32, 33, 34)):
            try: m, pk = sense(p, att)
            except RuntimeError: print(f"  {p:+3d} dBm: run did not converge"); continue
            print(f"  {p:+3d} dBm at the jack: sense peak {pk:6.0f} mV, average {m:6.1f} mV  {'TRIP (peak above 600 mV)' if pk > 600 else 'marginal' if pk > 500 else ''}", flush=True)
