#!/usr/bin/env python3
"""E.4-M: which card-ground inductance drives the nine-jack screen above unity at about 80 MHz (no-FE basis, slow 'limits' 2N3866
model, parasitics x1.3), and which mitigations restore it. Simulation with ESTIMATED parasitics (mod2_e4m.py); a screen value below 1
is a sufficient condition under these models only, and a value above 1 is not a proof of oscillation (the 50-ohm kick test decays in
every case). Writes results_ground_study_e4m.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mod2_e4m as m
from charb_study import MODELS
from concurrent.futures import ProcessPoolExecutor
lim = dict(MODELS)['limits']; tiny = 1e-12
C = m.OPTIONS["C  DIN 41612 type C/2, G-S-G"]; H = m.OPTIONS["H  power/control connector + SMP blind-mate RF"]; M = m.OPTIONS["M  DIN 41612 type M, 50 ohm coax"]
Z = m.OPTIONS["0  ideal connectors (backplane, relays, card grounds only)"]
def v(base, **k): d = dict(base); d.update(k); return d
V = [("C x1.0", C, 1.0), ("C x0.7", C, 0.7),
     ("C x1.3, Lg only (Ls, Cp ideal)", v(C, Ls=1e-12, Cp=1e-17, k=0, Cm=0, Lsup=1e-12), 1.3), ("C x1.3, Ls / Cp only (Lg ideal)", v(C, Lg=1e-12, k=0, Cm=0, Lsup=1e-12), 1.3),
     ("C x1.3, supply-pin L only", v(Z, Lsup=4e-9), 1.3),
     ("C x1.3, only the FE card ground real", v(C, Lg_gpa=tiny, Lg_gda=tiny), 1.3), ("C x1.3, only the PA card ground real", v(C, Lg_gfe=tiny, Lg_gda=tiny), 1.3),
     ("C x1.3, only the DA card grounds real", v(C, Lg_gfe=tiny, Lg_gpa=tiny), 1.3),
     ("C x1.3, FE + PA on one card, 0.3 nH bond", v(C, bond_gfe=0.3e-9, bond_gpa=0.3e-9), 1.3),
     ("C x1.3, PA card with a bolted ground bar 0.1 nH", v(C, bond_gpa=0.1e-9 / 1.3), 1.3),
     ("C x1.3, PA-01 on BP-01", v(C, pa_on_bp=True, bond_gpa=1e-13), 1.3),
     ("H x1.3, PA-01 on BP-01", v(H, pa_on_bp=True, bond_gpa=1e-13), 1.3), ("M x1.3, PA-01 on BP-01", v(M, pa_on_bp=True, bond_gpa=1e-13), 1.3)]
cases = [(f"{b} no-FE limits | {nm}", dict(m.BASES[b], FE=False, _opt=o, _scale=sc, **lim), "stab") for b in ("OPT", "REF") for nm, o, sc in V]
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(m._job, cases))
    json.dump(R, open(os.path.join(m.HERE, "results_ground_study_e4m.json"), "w"), indent=1, default=float)
    for r in R:
        s = r.get('stab'); print(f"{r['case']:70s}", s and f"{s['30-300 MHz'][0]:.3f} @ {s['30-300 MHz'][1]:.0f} MHz, points > 1: {s['points_above_1']}" or r.get('error'))
