"""rc2d: full-model stability screen for all four transistor model sets (JLC04161H-3313, R115/R116 47 ohm, low-tolerance corner,
60 C), to reconcile with the independent review (0.9607 / 0.9603 / 0.9618 / 0.9659).  SIMULATION.  -> results_rc2d_screens.json"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tapped_rc2c as T, charb_study as C
def run(mn):
    T.install(T.make_net("JLC04161H-3313", "full"))
    k = dict(C.PROTO_OPT, RSPP=47.0, _temp=60, **C.LOWCORNER)
    r = C._proto_reg((f"3313 | full | RSPP 47 | low corner | 60 C | {mn}", k, dict(C.MODELS)[mn])); r["model"] = mn; return r
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(run, [m for m, _ in C.MODELS]))
    for r in R: print(f"{r['model']:14s} screen {r['screen']:.4f} at {r['f_MHz']:.0f} MHz, >1: {r['above1']}")
    json.dump(R, open(os.path.join(HERE, "results_rc2d_screens.json"), "w"), indent=1)
