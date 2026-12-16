#!/usr/bin/env python3
"""Transient verification (simulation) of the worst explicit-termination cases found by stab_campaign_e4m.py, plus the R112 330 option at
the low-tolerance corner. Cables are lumped LC ladders (10 cm sections); the 50-ohm-only kick test is in mod2_e4m.py.
growth = envelope(3-4 us) / envelope(1.5-2.5 us): > 1 growing, < 1 decaying."""
import os, sys, json, contextlib, io, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stab_campaign_e4m as S
from charb_study import MODELS
MOD = dict(MODELS)
LOW = dict(RSQ1=198.0, RSTOP=95.0, TLK=35e-9, LCH=176e-6)
cases = [
 ("OPT 8 out no-FE limits | in loop 1 uH | outs hiZ 1k||20p @0.5 m", "OPT", dict(FE=False, **MOD["limits"]), [("loop 1 uH", 0.0)] + [("hiZ 1k||20p", 0.5)]*8),
 ("OPT 8 out no-FE limits | in short | outs series-tuned 80 MHz @0", "OPT", dict(FE=False, **MOD["limits"]), [("short", 0.0)] + [("series-tuned 80 MHz", 0.0)]*8),
 ("OPT low-tolerance corner no-FE limits | in open 1 m | outs hiZ @0.5 m", "OPT", dict(FE=False, **MOD["limits"], **LOW), [("open", 1.0)] + [("hiZ 1k||20p", 0.5)]*8),
 ("OPT low-tolerance corner + R112 330 | in open 1 m | outs hiZ @0.5 m", "OPT", dict(FE=False, **MOD["limits"], **dict(LOW, RSQ1=330*0.9)), [("open", 1.0)] + [("hiZ 1k||20p", 0.5)]*8),
 ("OPT FE path open (K707 / relay transfer) limits | in open | outs short @1 m", "OPT", dict(FE=True, _fe_open=True, **MOD["limits"]), [("open", 0.0)] + [("short", 1.0)]*8),
 ("REF FE path open limits | in open | outs 200 ohm @0", "REF", dict(FE=True, _fe_open=True, **MOD["limits"]), [("open", 0.0)] + [("200", 0.0)]*8),
 ("OPT 60 C limits no-FE | in loop 1 uH | outs hiZ @0.5 m", "OPT", dict(FE=False, **MOD["limits"], _post__temp=60), [("loop 1 uH", 0.0)] + [("hiZ 1k||20p", 0.5)]*8),
]
def job(c):
    n, b, kw, spec = c; t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()): P = S.build(b, **kw)
    if kw.get("_fe_open"):   # the 'in' node is disconnected inside FE-01: kick at FA instead of at the jack
        pass
    r = S.kick_terms(P, spec, S.ports_of(P)); r.update(case=n, seconds=round(time.time() - t0, 1)); return r
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(job, cases))
    json.dump(R, open(os.path.join(S.HERE, "results_verify_worst_e4m.json"), "w"), indent=1, default=float)
    for r in R: print(f"{r['case'][:75]:75s} " + (r.get('error') or f"early {r['early_V']:.2e} mid {r['mid_V']:.2e} late {r['late_V']:.2e} growth {r['growth']:.3f}") + f" [{r['seconds']} s]")
