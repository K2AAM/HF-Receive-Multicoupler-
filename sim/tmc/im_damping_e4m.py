#!/usr/bin/env python3
"""Two-tone IM (simulation, 0 dBm tones, 0.5 MHz spacing) with and without 47-ohm push-pull base stoppers, PA-01 on BP-01, type 2C x1.0."""
import os, sys, json, contextlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stab_campaign_e4m as S, tmc
from concurrent.futures import ProcessPoolExecutor
C = [(b, nm, kw, f) for b in ("OPT", "REF") for nm, kw in (("baseline", {}), ("PP stoppers 47R", dict(RSPP=47.0))) for f in (7e6, 28e6)]
def job(c):
    b, nm, kw, f = c
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(b, _scale=1.0, **kw)
    try: return dict(case=f"{b} | {nm} | {f/1e6:g} MHz", r=tmc.twotone(P, f))
    except Exception as e: return dict(case=f"{b} | {nm} | {f/1e6:g} MHz", error=str(e)[-200:])
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(job, C))
    json.dump(R, open(os.path.join(S.HERE, "results_damping_im_e4m.json"), "w"), indent=1, default=float)
    for r in R: print(r["case"], r.get("error") or {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r["r"].items()} if isinstance(r.get("r"), dict) else r.get("r"))
