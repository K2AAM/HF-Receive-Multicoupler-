#!/usr/bin/env python3
"""Follow-up to fe_open_short_e4m.py: the 8 HP + 47R case 'outs short (1 mohm + 2 nH) @0.5 m' gave a mid->late ratio of 1.31 at the
nV floor with the trapezoidal method. Run 24 us and fit the envelope trend over 4-24 us (trap and gear) - SIMULATION."""
import os, sys, json, contextlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, stab_campaign_e4m as S, tmc
from charb_study import MODELS
from fe_open_short_e4m import OPS
with contextlib.redirect_stdout(io.StringIO()): P = S.build("OPT", FE=True, _fe_open=True, _pitch_mm=40.64, RSPP=47.0, **dict(MODELS)["limits"])
ports = S.ports_of(P); spec = [("open", 0.0)] + [("short", 0.5)]*8
t = S.net(P) + "".join(S.load_netlist(str(k), p, kd, L) for k, (p, (kd, L)) in enumerate(zip(ports, spec))) + "VK k 0 PULSE(0 0.01 100n 5n 5n 5n 1)\nRK k fa 1k\n"
R = []
for on in ("trap, reltol 1e-3, gmin 1e-10, rshunt 1e12",):
    d = tmc.run(t, "tran 0.5n 24e-6 0 0.5n", f"v({ports[1]})", opts=OPS[on].replace("reltol=1e-3", "reltol=1e-4"))
    tt, v = d[:, 0], d[:, 1]; envs = []
    for a in np.arange(2e-6, 24e-6, 2e-6):
        m = (tt > a) & (tt < a + 2e-6)
        if m.sum() < 10: continue
        x = v[m] - np.polyval(np.polyfit(tt[m], v[m], 1), tt[m]); envs.append((float(a*1e6), float(np.max(np.abs(x)))))
    k = np.polyfit([e[0] for e in envs], np.log([e[1] for e in envs]), 1)[0]
    r = dict(case=on + ", reltol 1e-4", t_end=float(tt[-1]), envelopes=envs, log_slope_per_us=float(k)); R.append(r); print(r)
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_fe_open_long_e4m.json"), "w"), indent=1)
