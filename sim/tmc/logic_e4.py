#!/usr/bin/env python3
"""Behavioural transient of the E.4 stage-2 protection logic on the negative rail (hardware/amc21/design_e4_fe.py, same values and nets):
supply ramp-up, mute assert/release, an overload trip (AUTO and LATCH), and power-down. Comparators (TLV1702) are modelled as open-collector
switches valid only above 2.2 V of supply (below that the output is off = pulled to GND by its pull-up). The TL431 is a 2.5 V shunt that needs
its supply. Relay K707 is modelled as a coil current threshold (EC2-12NU: must operate 9 V / release 1.2 V at 1028 ohm -> 8.8 mA / 1.2 mA).
Simulation of the LOGIC only: not of the RF clamp, not of relay contact timing."""
import subprocess, tempfile, os, sys, numpy as np
def run(latch, tend=4.2):
    T = lambda *pts: "PWL(" + " ".join(f"{t} {v}" for t, v in pts) + ")"
    # rails: VREG ramps to -27 V over 150 ms (C604 soft start), stays, then falls from t=2.3 s (mains off, bulk caps discharging over ~0.25 s)
    vreg = T((0, 0), (0.15, -27), (3.8, -27), (4.05, 0))
    mute = T((0, -12), (0.9, -12), (0.901, 0), (1.1, 0), (1.101, -12))          # MUTE input: open (pulled to -12 V) except a closure to GND 0.9-1.1 s
    ovs = T((0, 0), (1.4, 0), (1.401, -0.12), (1.45, -0.12), (1.451, 0))         # clamp sense: an overload burst 1.40-1.45 s
    # open-collector sink, smooth in the input difference, limited to 20 mA (TLV1702 short-circuit sink is ~20 mA), off below 2.2 V supply
    cmp = lambda n, out, ip, im: (f"B{n} {out} vlgf I = 0.5*(1+tanh((v({im})-v({ip}))/5m)) * 0.5*(1+tanh((v(gnd0)-v(vlgf)-2.2)/0.1))"
                                  f" * 20m*tanh(max(v({out})-v(vlgf),0)/0.5)\nCO{n} {out} 0 100p\n")
    net = f"""* E.4 logic
.model SW1 SW(VT=0.5 VH=0.01 RON=50 ROFF=1e9)
VG gnd0 0 0
VREG vreg 0 {vreg}
* -12 V regulator: follows VREG until -12 V (dropout ignored); R801 47 ohm to the logic rail with 10 uF
B7912 vlog 0 V = max(v(vreg), -12)
R801 vlog vlgf 47
C836 vlgf 0 10u
R802 vlog urly 4.7
C825 urly 0 100u
VM vm 0 {vreg}
* TL431: shunt regulator, cathode = GND, anode VR25N held at -2.5 V when enough supply
VTL vt 0 -2.45
DTL vt vr25n DT
.model DT D(IS=1e-12 N=0.3)
R842 vr25n vlgf 2.2k
* overload detector
VOVS ovs 0 {ovs}
R829 ovs ovsf 1k
C832 ovsf 0 1n
R830 vr25n vtha 47k
R833 vtha 0 820
R834 tripn ovsf 2.2Meg
R835 0 tripn 22k
{cmp(1, 'tripn', 'ovsf', 'vtha')}
* hold timer / latch
C831 0 ct 0.47u
D822 ct tripn DD
R831 ct rtc 3.3Meg
{'Rjp bh rtc 1m' if latch else 'Rjp 0 rtc 1m'}
R832 ct bp 1Meg
R836 bh bp 10Meg
R843 0 bh 22k
R844 0 thr 100k
R845 thr vlgf 100k
C839 thr vlgf 100n
{cmp(2, 'bh', 'bp', 'thr')}
* permission node, combiner, undervoltage
R846 0 gate 100k
D823 gate tripn DD
D824 gate bh DD
{cmp(3, 'g7', 'gate', 'thr')}
R847 0 g7 22k
R848 0 uvs 10k
R849 uvs vm 69.8k
R850 vr25n vuvr 10k
R851 gate vuvr 1Meg
{cmp(4, 'gate', 'vuvr', 'uvs')}
* mute inverter Q801 (2N3904) from the MUTE input
VMU mute 0 {mute}
R862 mute mb 22k
R863 mb vlgf 10k
C833 mb vlgf 100n
D825 vlgf mb DD
Q801 gate mb vlgf QN
.model QN NPN(BF=150 IS=1e-14)
* K707 driver Q805 (2N7000) and coil (1028 ohm) from GND to the relay rail
R852 g7 gq5 100k
R853 gq5 urly 220k
C835 gq5 urly 1n
M5 kc7 gq5 urly urly NM
.model NM NMOS(VTO=2.1 KP=0.1)
RK7 0 kc7 1028
D717 kz7 kc7 DD
DZ kz7 0 DZ15
.model DZ15 D(BV=15 IBV=1m)
.model DD D(IS=2.5n N=1.75 RS=0.6 CJO=4p)
.control
option method=gear cshunt=1p reltol=1e-3
tran 0.2m {tend} 0 0.2m uic
wrdata {{F}} v(vreg) v(vlgf) v(gate) v(g7) v(kc7) v(ct) v(tripn) v(vm)
.endc
.end
"""
    fn = tempfile.mktemp(suffix=".txt"); cir = tempfile.mktemp(suffix=".cir"); open(cir, "w").write(net.replace("{F}", fn))
    out = subprocess.run(["ngspice", "-b", cir], capture_output=True, text=True)
    if not os.path.exists(fn): print(out.stdout[-1500:], out.stderr[-800:]); sys.exit(1)
    d = np.loadtxt(fn); os.remove(fn); os.remove(cir)
    t = d[:, 0]; col = lambda k: d[:, 2 * k + 1]
    ik = -col(4) / 1028.0           # coil current from GND into kc7 (positive when energized)
    on = ik > 8.8e-3 / 1.0          # pull-in threshold (must-operate); release below 1.2 mA
    state = np.zeros_like(ik, bool); s = False
    for i, x in enumerate(ik):
        if not s and x > 8.8e-3: s = True
        elif s and x < 1.2e-3: s = False
        state[i] = s
    ev = [(round(float(t[i]), 4), "K707 CONNECT" if state[i] else "K707 RELEASE") for i in range(1, len(t)) if state[i] != state[i - 1]]
    return dict(events=ev, vm_at=[(round(float(t[i]), 4), round(float(col(7)[i]), 2)) for i in range(1, len(t)) if state[i] != state[i - 1]])
if __name__ == "__main__":
    for latch in (False, True):
        r = run(latch); print("LATCH" if latch else "AUTO", r["events"], "rail at each event:", r["vm_at"])
