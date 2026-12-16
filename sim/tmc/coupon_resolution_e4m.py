#!/usr/bin/env python3
"""Can the owner's SV4401A resolve the connector parasitics the E.4-M stability model needs?  MONTE-CARLO ERROR ANALYSIS
(arithmetic on stated assumptions - not a measurement and not a VNA specification).

Published SV4401A figures used (from the earlier bench-procedures work): 50 kHz - 4.4 GHz, S21 dynamic range 75 dB, S11 dynamic
range 50 dB.  Everything else below is an ASSUMPTION about the residual errors after a careful SOLT calibration at the cable ends
and a 2X-THRU de-embedding of the CPN-01 launches:
  ED  residual directivity        -40 dB      (S11 DR 50 dB published; 10 dB allowed for cal-kit / cable effects)
  ES  residual source match       -35 dB
  EL  residual load match         -35 dB
  ER/ET reflection / transmission tracking   +-0.10 dB, +-1.0 deg
  N21 transmission noise floor    -75 dB re the through (published DR) ; trace noise 0.01 dB / 0.1 deg (averaging / IFBW reduced)
  DEMB de-embedding residual of each launch (2X-THRU, launch-to-launch spread on the panel)   -35 dB reflection, +-0.5 deg
  LEAK board / launch leakage between the crosstalk ports      -65 dB (EST; to be measured on CPN-CAL with the ports unmated)
  MATE connector re-mating spread   +-3 % of the true L / C (three insertions are averaged)

Quantities and the resolution the stability model needs (from the E.4-M sensitivity runs: a factor 1.3 on all connector parasitics
moves the screen by < 0.01; the requirement below is a factor ~1.25, tighter than needed):
  PIN  : series L 6 nH (+-1.5 nH), shunt C 0.8 pF (+-0.25 pF)            method: 2-port Y-parameters, 100-500 MHz
  GNDL : shared card-ground L 1.5 nH (+-0.4 nH)                          method: TRANSFER IMPEDANCE between b8 and b12, both tied to the
         card ground at the pins: Z21 = j w L_gnd (+ mutual), Z11 = j w (L_pin + L_gnd); 30-300 MHz.  (A one-port shunt-through
         at b8 alone would measure L_pin + L_gnd and could not separate them - that is why CPN-01 uses the 2-port.)
  SUP  : supply-pin group L 4 nH / 6 = 0.7 nH effective (+-0.3 nH)      method: shunt-through, 30-300 MHz
  XT   : coupling C 0.05 pF between RF pins (+-0.03 pF)                 method: |S31| = w Cm Z0/2 on two through lines, 100-500 MHz
Output: results_coupon_resolution_e4m.json - per quantity the 95 % interval of the fitted value and whether it meets the target.
"""
import json, os
import numpy as np
rng = np.random.default_rng(7); N = 2000; Z0 = 50.0
db = lambda x: 10**(x/20)
def rnd(mag_db, n=None):  # random complex error of given magnitude (dB), random phase
    return db(mag_db)*np.exp(1j*rng.uniform(0, 2*np.pi, n))
def track(n=None): return db(rng.uniform(-0.1, 0.1, n))*np.exp(1j*np.deg2rad(rng.uniform(-1, 1, n)))
def noise(n=None, lvl=-75): return db(lvl)*(rng.normal(size=n) + 1j*rng.normal(size=n))/np.sqrt(2)

def measure_2port(S11, S21, S22):
    """Apply one draw of residual errors to a reciprocal 2-port (one-path model with residual terms) - small-error approximation."""
    ED, ES, EL = rnd(-40), rnd(-35), rnd(-35); ER, ET = track(), track()
    D1, D2 = rnd(-35)*0 + rnd(-35), rnd(-35)         # de-embedding launch residual reflections
    ph = np.exp(1j*np.deg2rad(rng.uniform(-0.5, 0.5)))
    # launch residuals as small reflections in series with the DUT (first-order), then VNA residuals
    S11e = S11 + D1*(1 - S11**2) ; S21e = S21*(1 + D1*S11 + D2*S22)*ph
    den = 1 - ES*S11e - EL*S22 + ES*EL*(S11e*S22 - S21e**2)
    S11m = ED + ER*(S11e - EL*(S11e*S22 - S21e**2))/den
    S21m = ET*S21e/den + noise(None)
    S21m *= db(rng.normal(0, 0.01))*np.exp(1j*np.deg2rad(rng.normal(0, 0.1)))
    return S11m, S21m

def pin_true(f, L, C):
    w = 2*np.pi*f; Y11 = 1j*w*C/2 + 1/(1j*w*L); Y12 = -1/(1j*w*L)
    Y = np.array([[Y11, Y12], [Y12, Y11]]); I = np.eye(2)
    S = (I - Z0*Y) @ np.linalg.inv(I + Z0*Y); return S[0, 0], S[1, 0], S[1, 1]

def y_from_s(S11, S21):  # symmetric reciprocal 2-port
    S = np.array([[S11, S21], [S21, S11]]); I = np.eye(2)
    return (I - S) @ np.linalg.inv(I + S)/Z0

out = {"doc": __doc__, "results": {}}
# PIN ---------------------------------------------------------------------------------------------
fs = np.linspace(100e6, 500e6, 9); Lt, Ct = 6e-9, 0.8e-12; Ls, Cs = [], []
for _ in range(N):
    m = rng.uniform(0.97, 1.03); Lp, Cp = Lt*m, Ct*rng.uniform(0.97, 1.03); est_L, est_C = [], []
    for f in fs:
        S11, S21, S22 = pin_true(f, Lp, Cp); S11m, S21m = measure_2port(S11, S21, S22)
        Y = y_from_s(S11m, S21m); w = 2*np.pi*f
        est_L.append(np.real(-1/(1j*w*Y[0, 1]))); est_C.append(np.imag(Y[0, 0] + Y[0, 1])*2/w)
    Ls.append(np.median(est_L)); Cs.append(np.median(est_C))
for name, v, tgt, tol in (("PIN series L (nH)", np.array(Ls)*1e9, 6.0, 1.5), ("PIN shunt C (pF)", np.array(Cs)*1e12, 0.8, 0.25)):
    lo, hi = np.percentile(v, [2.5, 97.5]); out["results"][name] = dict(true=tgt, p2_5=float(lo), p97_5=float(hi), target_tol=tol, resolved=bool(hi - tgt < tol and tgt - lo < tol))
# shunt-through quantities --------------------------------------------------------------------------
def shunt(Lt, tol, name, fs=np.linspace(30e6, 300e6, 10)):
    est = []
    for _ in range(N):
        Lp = Lt*rng.uniform(0.97, 1.03); e = []
        for f in fs:
            w = 2*np.pi*f; Z = 1j*w*Lp + 0.02                        # 20 mohm contact resistance
            S21 = 2*Z/(2*Z + Z0); S11 = S21 - 1
            S11m, S21m = measure_2port(S11, S21, S11)
            Zm = 25*S21m/(1 - S21m); e.append(np.imag(Zm)/w)
        est.append(np.median(e))
    v = np.array(est)*1e9; lo, hi = np.percentile(v, [2.5, 97.5])
    out["results"][name] = dict(true=Lt*1e9, p2_5=float(lo), p97_5=float(hi), target_tol=tol, resolved=bool(hi - Lt*1e9 < tol and Lt*1e9 - lo < tol),
                                S21_dB_at_30MHz=float(20*np.log10(abs(2j*2*np.pi*30e6*Lt/(Z0)))), S21_dB_at_300MHz=float(20*np.log10(abs(2j*2*np.pi*300e6*Lt/(Z0)))))
# GNDL transfer impedance
fs = np.linspace(30e6, 300e6, 10); est = []; est_naive = []
for _ in range(N):
    Lg = 1.5e-9*rng.uniform(0.97, 1.03); Lp = 6e-9*rng.uniform(0.97, 1.03); e = []; e2 = []
    for f in fs:
        w = 2*np.pi*f; Z = np.array([[1j*w*(Lp + Lg) + 0.02, 1j*w*Lg + 0.01], [1j*w*Lg + 0.01, 1j*w*(Lp + Lg) + 0.02]])
        I = np.eye(2); S = (Z - Z0*I) @ np.linalg.inv(Z + Z0*I)
        S11m, S21m = measure_2port(S[0, 0], S[1, 0], S[1, 1])
        Sm = np.array([[S11m, S21m], [S21m, S11m]]); Zm = Z0*(I + Sm) @ np.linalg.inv(I - Sm)
        e.append(np.imag(Zm[1, 0])/w)
        e2.append(np.imag(Zm[0, 0])/w - 6e-9*rng.normal(1, 0.05))      # naive: one-port minus a separately measured pin L (5 % spread)
    est.append(np.median(e)); est_naive.append(np.median(e2))
for name, arr in (("GNDL shared card-ground L, transfer method (nH)", est), ("GNDL by one-port minus pin L (nH) - NOT used", est_naive)):
    v = np.array(arr)*1e9; lo, hi = np.percentile(v, [2.5, 97.5])
    out["results"][name] = dict(true=1.5, p2_5=float(lo), p97_5=float(hi), target_tol=0.4, resolved=bool(hi - 1.5 < 0.4 and 1.5 - lo < 0.4))
shunt(0.7e-9, 0.3, "SUP supply-group effective L (nH)")
# crosstalk -----------------------------------------------------------------------------------------
fs = np.linspace(100e6, 500e6, 9); est = []
for _ in range(N):
    Cm = 0.05e-12*rng.uniform(0.97, 1.03); e = []
    for f in fs:
        w = 2*np.pi*f; S31 = 1j*w*Cm*Z0/2
        m = S31*track() + noise(None) + rnd(-65)*0.5 + rnd(-75)       # leakage floor partly calibrated out by subtracting the unmated CAL leakage
        e.append(abs(m)/(w*Z0/2))
    est.append(np.median(e))
v = np.array(est)*1e12; lo, hi = np.percentile(v, [2.5, 97.5])
out["results"]["XT coupling C (pF)"] = dict(true=0.05, p2_5=float(lo), p97_5=float(hi), target_tol=0.03, resolved=bool(hi - 0.05 < 0.03 and 0.05 - lo < 0.03),
                                             S31_dB_at_100MHz=float(20*np.log10(2*np.pi*100e6*0.05e-12*25)), S31_dB_at_500MHz=float(20*np.log10(2*np.pi*500e6*0.05e-12*25)))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_coupon_resolution_e4m.json"), "w"), indent=1)
for k, r in out["results"].items(): print(f"{k:38s} true {r['true']:.3g}  95% [{r['p2_5']:.3g}, {r['p97_5']:.3g}]  tol +-{r['target_tol']}  resolved {r['resolved']}",
                                       {kk: round(vv, 1) for kk, vv in r.items() if kk.startswith("S")})
