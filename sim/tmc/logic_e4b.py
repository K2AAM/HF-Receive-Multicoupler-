#!/usr/bin/env python3
"""Protection-validation scenarios for the E.4 negative-rail logic (extends logic_e4.py, same netlist and values).
Adds: K707 coil inductance (0.2 H assumed: KEMET gives no inductance; 1028 ohm), positive-voltage PTT (+5 / +12 V), ground-closure PTT,
the optocoupler option (PC817, CTR 0.5 assumed worst, +12 V PTT through R864 1.5k), a slow brown-out through the undervoltage threshold
(chatter check), and AUTO / LATCH recovery after an overload. Relay mechanics are NOT simulated: the datasheet's approximately 2 ms operate
and 1 ms release (excluding bounce) are added afterwards. Simulation only."""
import os, sys, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SRC = open(os.path.join(HERE, "logic_e4.py")).read().split("if __name__")[0]
def make(mute_pwl=None, ovs_pwl=None, vreg_pwl=None, opto=False, latch=False, tend=4.2):
    s = SRC
    if vreg_pwl: s = s.replace('    vreg = T((0, 0), (0.15, -27), (3.8, -27), (4.05, 0))', f'    vreg = T{vreg_pwl}')
    if mute_pwl: s = s.replace('    mute = T((0, -12), (0.9, -12), (0.901, 0), (1.1, 0), (1.101, -12))          # MUTE input: open (pulled to -12 V) except a closure to GND 0.9-1.1 s', f'    mute = T{mute_pwl}')
    if ovs_pwl: s = s.replace('    ovs = T((0, 0), (1.4, 0), (1.401, -0.12), (1.45, -0.12), (1.451, 0))         # clamp sense: an overload burst 1.40-1.45 s', f'    ovs = T{ovs_pwl}')
    s = s.replace("RK7 0 kc7 1028", "RK7 0 kk7 1028\nLK7 kk7 kc7 0.2")
    if opto:   # PC817 replaces Q801/R862/R863; MUTE driven by the PTT voltage source through R864 (LED), R861 not fitted
        s = s.replace("R862 mute mb 22k\nR863 mb vlgf 10k\nC833 mb vlgf 100n\nD825 vlgf mb DD\nQ801 gate mb vlgf QN",
                      "R864 mute mk 1.5k\nDLED mk 0 DL\n.model DL D(IS=1e-18 N=1.8)\nBOPTO gate vlgf I = 0.5*max(-i(VLEDS),0)*tanh(max(v(gate)-v(vlgf),0)/0.3)\nVLEDS 0 0x 0\n")
        s = s.replace("DLED mk 0 DL", "DLED mk 0x DL")
    s = s.replace("def run(latch, tend=4.2):", f"def run(latch={latch}, tend={tend}):")
    ns = {}; exec(compile(s.replace("    t = d[:, 0]; col = lambda k: d[:, 2 * k + 1]", "    RAW.append(d)\n    t = d[:, 0]; col = lambda k: d[:, 2 * k + 1]").replace("import subprocess", "RAW = []\nimport subprocess"), "x", "exec"), ns)
    return ns
def events(ns, latch, tend):
    r = ns["run"](latch, tend); d = ns["RAW"][-1]; return r, d
MS = lambda t: f"{t*1e3:.1f} ms"
if __name__ == "__main__":
    out = []
    def show(title, ns, latch=False, tend=4.2):
        r, d = events(ns, latch, tend); ev = r["events"]; out.append((title, ev)); print(f"{title}: {ev}", flush=True); return r, d
    # 1. ground-closure PTT (baseline, with coil inductance)
    show("PTT closure to GND 0.90-1.10 s, AUTO", make(), False)
    # 2. positive-voltage PTT +5 V and +12 V
    for v in (5, 12):
        show(f"PTT +{v} V 0.90-1.10 s", make(mute_pwl=f"((0, -12), (0.9, -12), (0.901, {v}), (1.1, {v}), (1.101, -12))"), False)
    # 3. optocoupler option, +12 V PTT (input otherwise floating at 0 V with R861 removed -> modelled as 0 V)
    show("Opto option, PTT +12 V 0.90-1.10 s", make(mute_pwl="((0, 0), (0.9, 0), (0.901, 12), (1.1, 12), (1.101, 0))", opto=True), False)
    # 4. slow brown-out: rail 27 V -> 19.5 V -> 27 V over 1.6 s, with 50 mV of 120 Hz ripple ignored (worst case is a slow ramp)
    show("Brown-out 27 -> 19.5 -> 27 V (1.6 s)", make(vreg_pwl="((0, 0), (0.15, -27), (1.0, -27), (1.8, -19.5), (2.6, -27), (3.8, -27), (4.05, 0))", ovs_pwl="((0, 0), (5, 0))", mute_pwl="((0, -12), (5, -12))"), False)
    show("Brown-out parked at 21.3 V (inside the 20.9-21.7 V hysteresis) for 1 s", make(vreg_pwl="((0, 0), (0.15, -27), (1.0, -27), (1.3, -21.3), (2.3, -21.3), (2.6, -27), (3.8, -27), (4.05, 0))", ovs_pwl="((0, 0), (5, 0))", mute_pwl="((0, -12), (5, -12))"), False)
    # 5. overload, AUTO and LATCH; repeated bursts every 0.3 s for AUTO
    show("Overload 1.40-1.45 s, LATCH", make(mute_pwl="((0, -12), (5, -12))"), True)
    show("Overload bursts every 0.3 s from 1.4 s, AUTO", make(mute_pwl="((0, -12), (5, -12))", ovs_pwl="((0, 0), (1.4, 0), (1.401, -0.12), (1.45, -0.12), (1.451, 0), (1.7, 0), (1.701, -0.12), (1.75, -0.12), (1.751, 0), (2.0, 0), (2.001, -0.12), (2.05, -0.12), (2.051, 0))"), False)
