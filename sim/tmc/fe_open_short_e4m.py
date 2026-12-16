#!/usr/bin/env python3
"""Open item from the 10:59 brief: the OPT 'FE path open + outputs shorted through 0.5-1 m' transient aborted at a few ps
('timestep too small'). Diagnosis variants on the ACCEPTED configuration (8 HP, 47-ohm PP stoppers) and on the earlier 6 HP basis.
SIMULATION."""
import os, sys, json, time, contextlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, stab_campaign_e4m as S, tmc
from charb_study import MODELS
MOD = dict(MODELS)
def run(P, spec, op, tstep="0.25n", tmax="0.5n"):
    ports = S.ports_of(P)
    t = S.net(P) + "".join(S.load_netlist(str(k), p, kd, L) for k, (p, (kd, L)) in enumerate(zip(ports, spec)))
    t += "VK k 0 PULSE(0 0.01 100n 5n 5n 5n 1)\nRK k fa 1k\n"
    d = tmc.run(t, f"tran {tstep} 4e-6 0 {tmax}", f"v({ports[1]})", opts=op)
    if d[-1, 0] < 4e-6*0.999: return dict(error=f"stopped at {d[-1,0]:.3g} s")
    tt, v = d[:, 0], d[:, 1]
    def env(a, b):
        m = (tt > a) & (tt < b); x = v[m] - np.polyval(np.polyfit(tt[m], v[m], 1), tt[m]); return float(np.max(np.abs(x)))
    return dict(early=env(0.2e-6, 0.8e-6), mid=env(1.5e-6, 2.5e-6), late=env(3e-6, 4e-6), growth=env(3e-6, 4e-6)/max(env(1.5e-6, 2.5e-6), 1e-30))
OPS = {"campaign options (gear, reltol 1e-3)": ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=gear maxord=2 itl4=400 gmin=1e-12",
       "trap, reltol 1e-3, gmin 1e-10, rshunt 1e12": ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=trap itl4=400 gmin=1e-10 rshunt=1e12",
       "gear, cshunt 1e-15, rshunt 1e12": ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=gear maxord=2 itl4=400 gmin=1e-12 rshunt=1e12 cshunt=1e-15"}
def main():
  R = []
  for pitch, pp in ((30.48, None), (40.64, 47.0)):
      with contextlib.redirect_stdout(io.StringIO()): P = S.build("OPT", FE=True, _fe_open=True, _pitch_mm=pitch, **({} if pp is None else dict(RSPP=pp)), **MOD["limits"])
      for L in (0.5, 1.0):
          for sk in ("short", "short 0.1 ohm"):
              spec = [("open", 0.0)] + [("short", L)]*8
              Q = dict(P)
              for on, op in OPS.items():
                  t0 = time.time()
                  if sk == "short 0.1 ohm":
                      orig = S.load_netlist
                      def ln(tag, node, kind, length_m, _o=orig): return _o(tag, node, kind, length_m).replace(" 1m\nLLD", " 0.1\nLLD")
                      S.load_netlist = ln
                  try: r = run(Q, spec, op)
                  except Exception as e: r = dict(error=str(e)[-120:])
                  finally:
                      if sk == "short 0.1 ohm": S.load_netlist = orig
                  r.update(case=f"pitch {pitch} PP {pp} | outs {sk} @{L} m | {on}", s=round(time.time() - t0, 1)); R.append(r); print(r, flush=True)
                  if "error" not in r: break
  json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_fe_open_short_e4m.json"), "w"), indent=1)

if __name__ == "__main__": main()
