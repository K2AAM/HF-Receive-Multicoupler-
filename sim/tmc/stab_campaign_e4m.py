#!/usr/bin/env python3
"""E.4-M (AMC-21M) extended stability campaign - owner's brief of 2026-12-16 (10:35), section 2.

Arrangement: PA-01 on BP-01, DIN 41612 type 2C, identical DA-02 cards (bypass relay in every output), estimated parasitics from
mod2_e4m.py (x1.3 unless stated). For every configuration the 9-port S-matrix (antenna jack + present outputs) is computed with all
ports at 50 ohm, 1 kHz - 2 GHz (log to 2 MHz, then a 1 MHz linear grid), and two things are evaluated:

 1. the nine-jack scaled-norm SCREEN (tmc3.scaled_norm) - a sufficient condition for stability with ANY passive terminations;
    below 1 is not unconditional proof (models and parasitics are estimates), above 1 is not proof of oscillation;
 2. EXPLICIT TERMINATION CASES by the generalised Nyquist criterion: with port reflection coefficients Gamma(f), the closed network is
    stable if det(I - S Gamma) does not encircle the origin, PROVIDED the 50-ohm-terminated network is itself stable (checked by the
    transient kick test in mod2_e4m.py). Terminations are physical and causal: R / L / C receiver models (open BNC = 1 Mohm || 1 pF,
    short = 1 mohm + 2 nH, 12.5 / 25 / 100 / 200 ohm, high-Z receiver 1 kohm || 20 pF, 1 uH, 100 pF, a series-tuned 80 MHz
    receiver input) behind lossy RG-58-class coax of 0-15 m (0.5 m steps; 0.66 velocity factor, 0.16 dB/m at 100 MHz scaling with
    sqrt(f)), the same on all outputs and in 300 random per-port combinations; antenna side 50 ohm, open, short, short whip
    (20 pF) and small loop (1 uH), each behind 0-15 m of feeder.
    Reported: encirclements found (should be 0) and the smallest |det| over 100 kHz - 2 GHz (distance from the critical point;
    a margin indicator, not a gain margin in dB).
Everything is SIMULATION with estimated parasitics. Nothing is measured.
"""
import os, sys, json, time, itertools
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import contextlib, io
import mod2_e4m as M
import tmc, tmc3
from tmc2 import refine
from charb_study import MODELS
MOD = dict(MODELS)
REC = dict(M.OPTIONS["C  DIN 41612 type C/2, G-S-G"], pa_on_bp=True, bond_gpa=1e-13)

def build(base, **kw):
    """Parameters for one configuration. Keys starting with '_post_' are applied AFTER refine (operating-point changes such as a supply ramp
    or a temperature, which must not re-centre the bias network)."""
    P = dict(M.D); P.update(M.BASES[base]); P.update(_opt=dict(REC), _scale=1.3)
    post = {k[6:]: v for k, v in kw.items() if k.startswith("_post_")}
    opt_mod = kw.pop("_optmod", None)
    P.update({k: v for k, v in kw.items() if not k.startswith("_post_")})
    if opt_mod: P["_opt"] = dict(P["_opt"], **opt_mod)
    P = refine(P); P.update(post); return P

def net(P):
    t = M.mod_net(P)
    if P.get("_temp") is not None: t += f".temp {P['_temp']}\n"
    return t

def ports_of(P):
    pop = P.get("_pop", (1, 2, 3, 4)); return ["in"] + [f"p{i}" for m in sorted(pop) for i in (2*m - 1, 2*m)]

F_LIN_STEP = 1e6       # dense linear grid above 2 MHz: the phase of a 15 m cable turns 2 pi every ~6.6 MHz, so a log grid would alias the Nyquist unwrap
def smat(P, f0=1e3, f1=1e9):
    ports = ports_of(P); S = None
    for k, pk in enumerate(ports):
        t = net(P) + "".join(f"RT{j} {pj} 0 50\n" for j, pj in enumerate(ports) if j != k) + f"VD dk 0 AC 2\nRD dk {pk} 50\n"
        d1 = tmc.run(t, f"ac dec 40 {f0:g} 2e6", " ".join(f"v({p})" for p in ports))
        d2 = tmc.run(t, f"ac lin {int(round((f1 - 3e6)/F_LIN_STEP)) + 1} 3e6 {f1:g}", " ".join(f"v({p})" for p in ports))
        d = np.vstack([d1, d2]); f = d[:, 0]
        if S is None: S = np.zeros((len(f), len(ports), len(ports)), complex)
        for j in range(len(ports)): S[:, j, k] = d[:, 1 + 2*j] + 1j*d[:, 2 + 2*j] - (1 if j == k else 0)
    return f, S, ports

# ---------------- terminations ----------------
def zload(kind, f):
    w = 2*np.pi*f; s = 1j*w
    if kind == "50": return np.full_like(s, 50.0)
    if kind == "open": return 1.0 / (1/1e6 + s*1e-12)
    if kind == "short": return 1e-3 + s*2e-9
    if kind in ("12.5", "25", "100", "200"): return np.full_like(s, float(kind)) + s*5e-9
    if kind == "hiZ 1k||20p": return 1.0 / (1/1e3 + s*20e-12)
    if kind == "1 uH": return 1.0 + s*1e-6
    if kind == "100 pF": return 0.5 + 1/(s*100e-12)
    if kind == "series-tuned 80 MHz": L = 1e-6; C = 1/((2*np.pi*80e6)**2*L); return 5.0 + s*L + 1/(s*C)
    if kind == "whip 20 pF": return 10.0 + 1/(s*20e-12)
    if kind == "loop 1 uH": return 2.0 + s*1e-6
    raise KeyError(kind)
def gamma(kind, f, length_m):
    z = zload(kind, f); g = (z - 50)/(z + 50)
    if length_m <= 0: return g
    beta = 2*np.pi*f/(0.66*3e8); alpha = (0.16/8.686)*np.sqrt(f/1e8)          # nepers per metre
    return g*np.exp(-2*(alpha + 1j*beta)*length_m)
OUT_LOADS = ["open", "short", "12.5", "25", "100", "200", "hiZ 1k||20p", "1 uH", "100 pF", "series-tuned 80 MHz"]
IN_LOADS = ["50", "open", "short", "whip 20 pF", "loop 1 uH"]
LENGTHS = np.arange(0.0, 15.01, 0.5)

def det_scan(f, S, G):
    """G: (ncase, nf, nport) diagonal reflection coefficients. Returns per case: (encirclements, min |det| 0.1 MHz-3 GHz, f at min)."""
    A = np.eye(S.shape[1])[None, None] - S[None] * G[:, :, None, :]           # I - S Gamma  (Gamma diagonal multiplies columns)
    d = np.linalg.det(A)                                                      # (ncase, nf)
    ph = np.unwrap(np.angle(d), axis=1); wind = np.round((ph[:, -1] - ph[:, 0]) / (2*np.pi)).astype(int)
    band = f >= 1e5; mag = np.abs(d[:, band]); i = mag.argmin(axis=1)
    return wind, mag.min(axis=1), f[band][i]

def terminations(f, ports, rng):
    """Returns (description, Gamma matrix nf x nport, spec) with spec = [(load, length_m)] per port (antenna first)."""
    nout = len(ports) - 1; cases = []
    for lin in IN_LOADS:
        for Lin in ((0.0,) if lin == "50" else (0.0, 1.0, 5.0, 15.0)):
            gi = gamma(lin, f, Lin)
            for lo in OUT_LOADS:
                for L in LENGTHS:
                    go = gamma(lo, f, L)
                    cases.append((f"in {lin} {Lin:g} m | all out {lo} {L:g} m", np.column_stack([gi] + [go]*nout), [(lin, Lin)] + [(lo, float(L))]*nout))
    for r in range(300):                                                       # random per-port combinations
        lin = IN_LOADS[rng.integers(len(IN_LOADS))]; Lin = float(rng.choice([0, 1, 5, 15]))
        cols = [gamma(lin, f, Lin)]; desc = [f"in {lin} {Lin:g} m"]; spec = [(lin, Lin)]
        for j in range(nout):
            lo = OUT_LOADS[rng.integers(len(OUT_LOADS))]; L = float(rng.choice(LENGTHS)); cols.append(gamma(lo, f, L)); desc.append(f"{lo}@{L:g}"); spec.append((lo, L))
        cases.append(("random | " + ", ".join(desc), np.column_stack(cols), spec))
    return cases

def load_netlist(tag, node, kind, length_m):
    """SPICE text for a port termination: lossless 50-ohm line (pessimistic: no cable loss) + the load model."""
    s = ""; n = node
    if length_m > 0:     # lumped LC ladder, 10 cm sections (cut-off ~640 MHz, above the 500 MHz screened band): the ideal ngspice T line aborted ("timestep too small") at t = 2*TD
        nsec = max(2, int(round(length_m/0.10))); lt = 50/(0.66*3e8)*length_m/nsec; ct = lt/2500.0; prev = node
        for k in range(nsec):
            nx = f"{node}_c" if k == nsec - 1 else f"{node}_t{k}"
            s += f"LTL{tag}_{k} {prev} {nx} {lt:.4g}\nCTL{tag}_{k} {nx} 0 {ct:.4g}\n"; prev = nx
        n = f"{node}_c"
    z = {"50": f"RLD{tag} {n} 0 50\n", "open": f"RLD{tag} {n} 0 1Meg\nCLD{tag} {n} 0 1p\n", "short": f"RLD{tag} {n} {n}_x 1m\nLLD{tag} {n}_x 0 2n\n",
         "hiZ 1k||20p": f"RLD{tag} {n} 0 1k\nCLD{tag} {n} 0 20p\n", "1 uH": f"RLD{tag} {n} {n}_x 1\nLLD{tag} {n}_x 0 1u\n",
         "100 pF": f"RLD{tag} {n} {n}_x 0.5\nCLD{tag} {n}_x 0 100p\n", "whip 20 pF": f"RLD{tag} {n} {n}_x 10\nCLD{tag} {n}_x 0 20p\n",
         "loop 1 uH": f"RLD{tag} {n} {n}_x 2\nLLD{tag} {n}_x 0 1u\n"}
    if kind in z: return s + z[kind]
    if kind in ("12.5", "25", "100", "200"): return s + f"RLD{tag} {n} {n}_x {kind}\nLLD{tag} {n}_x 0 5n\n"
    if kind == "series-tuned 80 MHz":
        C = 1/((2*np.pi*80e6)**2*1e-6); return s + f"RLD{tag} {n} {n}_x 5\nLLD{tag} {n}_x {n}_y 1u\nCLD{tag} {n}_y 0 {C:.4g}\n"
    raise KeyError(kind)

def kick_terms(P, spec, ports, t_stop=4e-6):
    """Transient check with explicit terminations: a 10 mV, 5 ns kick injected through 1 kohm at the antenna node; envelope of v(p_first)
    at 0.2-0.8 us against 3-4 us after removing the slow LF settling. Ratio > 1 = growing (oscillation); << 1 = decaying."""
    t = net(P) + "".join(load_netlist(str(k), p, kd, L) for k, (p, (kd, L)) in enumerate(zip(ports, spec)))
    t += f"VK k 0 PULSE(0 0.01 100n 5n 5n 5n 1)\nRK k {'fa' if P.get('_fe_open') else 'in'} 1k\n"   # FE open: kick behind the open relay contact
    op = ".options reltol=1e-3 abstol=1e-10 vntol=1e-6 method=gear maxord=2 itl4=400 gmin=1e-12"
    d = tmc.run(t, f"tran 0.25n {t_stop} 0 0.5n", f"v({ports[1]})", opts=op)
    if d[-1, 0] < t_stop*0.999: return dict(error=f"transient stopped at {d[-1,0]:.3g} s")
    tt, v = d[:, 0], d[:, 1]
    def env(a, b):
        m = (tt > a) & (tt < b); x = v[m] - np.polyval(np.polyfit(tt[m], v[m], 1), tt[m]); return float(np.max(np.abs(x)))
    e1, em, e2 = env(0.2e-6, 0.8e-6), env(1.5e-6, 2.5e-6), env(3e-6, 4e-6)
    # growth test: a growing (unstable) response has e2 > em; a decaying one (even a slowly ringing passive high-Q load) has e2 < em
    return dict(early_V=e1, mid_V=em, late_V=e2, ratio=e2/e1 if e1 > 0 else 0.0, growth=e2/em if em > 0 else 0.0)

def evaluate(name, P, n_kick=int(os.environ.get('NKICK', '0'))):
    t0 = time.time()
    try:
        f, S, ports = smat(P)
        g = tmc3.scaled_norm(S); b = (f >= 30e6) & (f <= 300e6); b2 = (f > 300e6)
        res = dict(case=name, ports=len(ports), screen_30_300=float(g[b].max()), f_screen_MHz=float(f[b][g[b].argmax()]/1e6),
                   screen_above_300=float(g[b2].max()), screen_points_above_1=int((g > 1).sum()))
        rng = np.random.default_rng(1); cases = terminations(f, ports, rng)
        band = (f >= 1e5) & (f <= 500e6); fb = f[band]; Sb = S[band]
        mins = []
        for k in range(0, len(cases), 100):
            chunk = cases[k:k + 100]; G = np.stack([c[1][band] for c in chunk])
            d = np.linalg.det(np.eye(Sb.shape[1])[None, None] - Sb[None] * G[:, :, None, :])
            mag = np.abs(d); i = mag.argmin(axis=1)
            mins += [(float(mag[j, i[j]]), float(fb[i[j]]), k + j) for j in range(len(chunk))]
        mins.sort()
        res.update(term_cases=len(cases), min_det=mins[0][0], min_det_f_MHz=mins[0][1]/1e6, min_det_case=cases[mins[0][2]][0],
                   min_det_p05=float(np.percentile([m[0] for m in mins], 5)))
        # transient verification of the worst cases (distinct descriptions)
        kicks = []
        for m, fm, idx in mins[:n_kick]:
            r = kick_terms(P, cases[idx][2], ports); r.update(case=cases[idx][0], det=m, f_MHz=fm/1e6); kicks.append(r)
        res["kicks"] = kicks; res["kick_worst_ratio"] = max((k.get("ratio", 0) for k in kicks), default=0.0)
        res["worst_cases"] = [dict(det=m, f_MHz=fm/1e6, case=cases[idx][0], spec=cases[idx][2]) for m, fm, idx in mins[:5]]
        res["kick_errors"] = sum("error" in k for k in kicks); res["seconds"] = round(time.time() - t0, 1)
        return res
    except Exception as e:
        return dict(case=name, error=str(e)[-300:])

def _job(a):
    name, base, kw = a
    with contextlib.redirect_stdout(io.StringIO()): P = build(base, **kw)
    return evaluate(name, P)

def configs():
    C = []
    for b in ("OPT", "REF"):
        # A. population (E.4 staging rule: 4 = pairs 1 and 3; 2 = pair 1 with the dummy load at pair 3)
        for pn, pk in (("8 outputs", {}), ("4 outputs, slots 1+3, no dummies", dict(_pop=(1, 3))), ("4 outputs, slots 1+3, dummies 2+4", dict(_pop=(1, 3), _dummy=(2, 4))),
                       ("2 outputs, slot 1, dummy at 3", dict(_pop=(1,), _dummy=(3,))), ("2 outputs, slot 1, no dummy", dict(_pop=(1,)))):
            for fe in (True, False):
                for mn in ("typical", "limits"):
                    C.append((f"{b} | A population | {pn} | {'FE' if fe else 'no-FE'} | {mn}", b, dict(FE=fe, **pk, **MOD[mn])))
        # B. connector-ground and chassis-bond variations (no-FE, slow corner)
        for gn, om in (("DA/FE card grounds x0.5", dict(Lg=0.75e-9)), ("DA/FE card grounds x2", dict(Lg=3.0e-9)), ("DA/FE card grounds x3", dict(Lg=4.5e-9)),
                       ("PA bond 0.05 nH (mezzanine)", dict(bond_gpa=0.05e-9/1.3)), ("PA bond 0.1 nH", dict(bond_gpa=0.1e-9/1.3)), ("PA bond 0.2 nH", dict(bond_gpa=0.2e-9/1.3))):
            C.append((f"{b} | B grounds | {gn} | no-FE | limits", b, dict(FE=False, _optmod=om, **MOD["limits"])))
        for rp in (1.5e-9, 10e-9):
            C.append((f"{b} | B grounds | rear-plate bond {rp*1e9:g} nH | no-FE | limits", b, dict(FE=False, _rearplate=rp, **MOD["limits"])))
        # C. transistor models x temperature, tolerance corners
        for mn in MOD:
            for T in (0, 60):
                C.append((f"{b} | C corners | {mn} | {T} C | no-FE", b, dict(FE=False, **MOD[mn], _post__temp=T)))
        C.append((f"{b} | C corners | tolerances low (R112 198, stoppers 95, T1 leakage -30 %, chokes -20 %) | no-FE | limits", b,
                  dict(FE=False, **MOD["limits"], RSQ1=198.0, RSTOP=95.0, TLK=35e-9, LCH=176e-6)))
        C.append((f"{b} | C corners | tolerances high (R112 242, stoppers 105, T1 leakage +30 %, chokes +20 %) | no-FE | limits", b,
                  dict(FE=False, **MOD["limits"], RSQ1=242.0, RSTOP=105.0, TLK=65e-9, LCH=264e-6)))
        # D. transitions: supply ramp (power-up / shutdown / undervoltage), FE path open (relay transfer, K707 mute / undervoltage)
        for fr in (0.4, 0.6, 0.8, 0.9):
            for mn in ("typical", "limits"):
                C.append((f"{b} | D transitions | supply {int(fr*100)} % | FE | {mn}", b, dict(FE=True, **MOD[mn], _post_VS=None, _vsfrac=fr)))
                C.append((f"{b} | D transitions | supply {int(fr*100)} % | no-FE | {mn}", b, dict(FE=False, **MOD[mn], _post_VS=None, _vsfrac=fr)))
        for mn in ("typical", "limits"):
            C.append((f"{b} | D transitions | FE path open (relay transfer / K707) | {mn}", b, dict(FE=True, _fe_open=True, **MOD[mn])))
            C.append((f"{b} | D transitions | FE path open + supply 80 % (undervoltage) | {mn}", b, dict(FE=True, _fe_open=True, **MOD[mn], _post_VS=None, _vsfrac=0.8)))
        # E. damping options that fit the existing footprints (REF / OPT population on the same PCB); slow corner, no-FE, x1.3
        for dn, dk in DAMPING.items():
            C.append((f"{b} | E damping | {dn} | no-FE | limits", b, dict(FE=False, **MOD["limits"], **dk)))
    return C

DAMPING = {"baseline R112 220": {}, "R112 330": dict(RSQ1=330.0), "R112 470": dict(RSQ1=470.0),
           "R112 220 + Q1 base R-C 100R/10p": dict(RDQ=100.0, CDQ=10e-12), "R112 220 + Q1 base R-L-C 100R/330n/5.6p": dict(RDQ=100.0, LDQ=330e-9, CDQ=5.6e-12),
           "R112 220 + push-pull base stoppers 22R": dict(RSPP=22.0), "R112 220 + Q1 emitter snubber 47R+47p": dict(SNR=47.0, SNC=47e-12),
           "R112 330 + push-pull stoppers 22R": dict(RSQ1=330.0, RSPP=22.0)}

def perf_damping():
    """Gain / flatness / NF / IIP3-free metrics for the damping options (PA-01 on BP-01, type 2C x1.0, typical models)."""
    out = []
    for b in ("OPT", "REF"):
        for dn, dk in DAMPING.items():
            with contextlib.redirect_stdout(io.StringIO()): P = build(b, _scale=1.0, **dk)
            a = tmc.ac(P); nf = tmc.noise(P)
            out.append(dict(case=f"{b} | {dn}", g7=a["gain_dB"][2], g30=a["gain_dB"][4], flat=a["flat_1_30"], s11=a["s11_worst"], s22=a["s22_worst"], nf=nf))
            print(f"{b} | {dn:45s} g7/30 {a['gain_dB'][2]:+.2f}/{a['gain_dB'][4]:+.2f} flat {a['flat_1_30']:.2f} S11 {a['s11_worst']:.1f} NF {nf[0]:.1f}/{nf[1]:.1f}/{nf[2]:.1f}", flush=True)
    json.dump(out, open(os.path.join(HERE, "results_damping_perf_e4m.json"), "w"), indent=1, default=float)

def _job2(a):
    name, base, kw = a; kw = dict(kw)
    rp = kw.pop("_rearplate", None); fr = kw.pop("_vsfrac", None)
    M.REAR_PLATE_L = rp if rp else 3e-9          # worker processes are reused: always reset
    with contextlib.redirect_stdout(io.StringIO()):
        P = build(base, **{k: v for k, v in kw.items() if k != "_post_VS"})
    if fr: P["VS"] = P["VS"]*fr
    return evaluate(name, P)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "perf_damping": perf_damping(); sys.exit()
    sel = sys.argv[1] if len(sys.argv) > 1 else ""
    C = [c for c in configs() if sel in c[0]]
    print(len(C), "configurations", flush=True)
    R = []
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for r in ex.map(_job2, C):
            R.append(r)
            if "error" in r: print(r["case"], "ERROR", r["error"][-200:], flush=True); continue
            print(f"{r['case'][:92]:92s} screen {r['screen_30_300']:.3f}@{r['f_screen_MHz']:.0f} | min|det| {r['min_det']:.3f}@{r['min_det_f_MHz']:.0f} "
                  f"({r['min_det_case'][:48]}) | kick worst {r['kick_worst_ratio']:.2e} err {r['kick_errors']} [{r['seconds']} s]", flush=True)
    json.dump(R, open(os.path.join(HERE, f"results_stab_campaign_e4m{('_' + sel.replace(' ', '_')) if sel else ''}.json"), "w"), indent=1, default=float)
