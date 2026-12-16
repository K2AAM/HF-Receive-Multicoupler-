#!/usr/bin/env python3
"""E.4-M arithmetic (not measured): (1) DA-02 2N3866 junction temperature with commercial TO-39 heatsinks vs a clamp block, 6 HP vs 8 HP;
(2) order-of-magnitude magnetic coupling from the mains transformer / rectifier loop into the RF circuitry.
Inputs and their status are listed in INPUTS; every result is arithmetic on those inputs."""
import json, math, os
INPUTS = {
 "2N3866 theta_JC": ((35.0, 60.0), "K/W PUB: 35 (Central Semiconductor, Comset); 60 (Microsemi T4-LDS-0175, MIL-PRF-19500/398 class); Philips Rth j-mb 50. Both bounds evaluated"),
 "low-temperature-rise correction of catalogue R_sa": (1.3, "EST: catalogue natural-convection figures are quoted at a large rise (Boyd: 75 C for 3230 series); at a 15-30 C rise the effective R_sa is higher, about (75/25)^0.25 = 1.3"),
 "P per device REF / OPT": ((0.84, 0.53), "W, E.4 simulation (D7 row of the design record)"),
 "internal air 3U shaded REF / OPT": ((56.0, 52.0), "C at 40 C room, thermal_e4m.py arithmetic"),
 "internal air 3U free REF / OPT": ((48.0, 46.0), "C at 40 C room (2U free figures used as a proxy for 3U with 1U gaps)"),
 "contact push-on": (3.0, "K/W EST (press fit, no compound)"),
 "enclosure derating of catalogue natural-convection R_sa": (1.25, "EST: catalogue values are for free air; in a card cage x1.25 (6 HP); x1.10 (8 HP, wider channel)"),
}
SINKS = {  # name: (R_sa natural K/W, source, fin height mm)
 "Boyd 578305B00000G (snap-on, 19.05 mm tall x 21.08 x 10.03 mm, ID 8.03 mm)": (35.0, "PUB DigiKey: 35 C/W natural, 20 C/W @ 300 LFM", 10.03),
 "Boyd 321527B00000G (threaded coupling, 19.05 mm OD, 7.4 mm)": (35.2, "PUB DigiKey: 35.2 C/W natural", 7.37),
 "Boyd 326005B00000G (press fit, 12.7 mm OD, 9.5 mm)": (57.0, "PUB DigiKey: 57 C/W natural", 9.52),
 "Boyd 325705B00000G (push-on, 12.7 mm OD, 6.35 mm)": (60.0, "PUB DigiKey: 60 C/W natural", 6.35),
}
R = {"inputs": {k: v for k, v in INPUTS.items()}, "thermal": [], "magnetic": {}}
pr, po = INPUTS["P per device REF / OPT"][0]
for slot, der in (("6 HP", 1.25), ("8 HP", 1.10)):
    for nm, (rsa, src, fh) in SINKS.items():
        for cond, (ar, ao) in (("shaded", INPUTS["internal air 3U shaded REF / OPT"][0]), ("free", INPUTS["internal air 3U free REF / OPT"][0])):
            row = dict(slot=slot, sink=nm, cond=cond)
            for tjc in (35.0, 60.0):
                for lt, f in (("cat", 1.0), ("lowdT", 1.3)):
                    row[f"tj_REF_jc{tjc:.0f}_{lt}"] = round(ar + pr*(tjc + 3.0 + rsa*der*f)); row[f"tj_OPT_jc{tjc:.0f}_{lt}"] = round(ao + po*(tjc + 3.0 + rsa*der*f))
            R["thermal"].append(row)
# clamp block (thermal_e4m.py used theta_JC 35: 3U shaded REF 94 C, OPT 76 C); with theta_JC 60 add P x 25 K/W
R["thermal"].append(dict(slot="6/8 HP", sink="two-can clamp block to the rear plate (thermal_e4m.py)", cond="shaded",
                         tj_REF_jc35=94, tj_OPT_jc35=76, tj_REF_jc60=round(94 + pr*25), tj_OPT_jc60=round(76 + po*25)))
# --- magnetic coupling (dipole far field, r >> loop size): B = mu0 m / (4 pi r^3) (in-plane, worst orientation x2 on axis)
mu0 = 4e-7*math.pi
def b_dipole(m, r, axial=True): return mu0*m/(4*math.pi*r**3)*(2 if axial else 1)
cases = {
 "toroid one-turn effect, primary 0.47 A rms, mean radius 30 mm": 0.47*math.pi*0.03**2,
 "rectifier / reservoir loop, 5 A peak pulses, loop 5 cm^2 (tight layout)": 5.0*5e-4,
 "rectifier / reservoir loop, 5 A peak pulses, loop 30 cm^2 (careless layout)": 5.0*30e-4,
}
victim_area = 1e-4       # m^2: 1 cm^2 RF input loop (T1 primary wiring / connector loop) - EST
for nm, m in cases.items():
    for r in (0.10, 0.15, 0.25):
        b = b_dipole(m, r)
        for f, lab in ((60.0, "60 Hz"), (2e3, "2 kHz rectifier harmonic (amplitude taken equal: pessimistic)"), (20e3, "20 kHz (amplitude /100 of the pulse, EST)")):
            amp = 1.0 if f <= 2e3 else 0.01
            e = 2*math.pi*f*b*amp*victim_area
            R["magnetic"].setdefault(nm, []).append(dict(r_m=r, f=lab, B_uT=round(b*amp*1e6, 4), emf_uV=round(e*1e6, 4)))
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_mech_thermal_mag_e4m.json"), "w"), indent=1)
for t in R["thermal"]: print(t)
for k, v in R["magnetic"].items():
    print(k); [print("  ", x) for x in v]
