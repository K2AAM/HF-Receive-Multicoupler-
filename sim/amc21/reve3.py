#!/usr/bin/env python3
"""Revision E.3: transistor selection, gain study and RF stability analysis.
SIMULATED. Device models: models_e3.lib (provenance in docs/amc21-revE3.md, section 3). Parasitics are calculated or estimated and labelled as such.
Usage: python3 reve3.py part [part ...]   Results: results_e3_<part>.json"""
import mc2, copy, json, os, sys, re, numpy as np
from amc import run
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); PLOTS = os.path.join(HERE, "plots_e3"); os.makedirs(PLOTS, exist_ok=True)
def P_(fe=None, **k):
    P = copy.deepcopy(mc2.BASE); P.update(k); P['FE'] = dict() if fe is None else fe
    return P
def PE2(fe=None, **k):
    """As P_ but starting from the E.2 component values (R4 33 ohm, 43 pF end capacitor, no damper): the candidate comparison was run on the E.2 circuit with only the transistors changed."""
    P = copy.deepcopy(mc2.BASE); P.update(mc2.E2); P.update(k); P['FE'] = dict() if fe is None else fe
    return P
def save(part, obj): json.dump(obj, open(os.path.join(HERE, f"results_e3_{part}.json"), "w"), indent=1, default=float)
def load(part): return json.load(open(os.path.join(HERE, f"results_e3_{part}.json")))
FSPOT = [1e5, 1e6, 7e6, 14e6, 30e6]; FGRID = sorted(set(FSPOT + list(np.round(np.logspace(5, np.log10(3e7), 25), -3))))

# ---------------------------------------------------------------- candidate configurations (driver type, port type)
CAND = [("C0 BFQ19S throughout, E.2 approximate model", dict(Q='QBFQ19')), ("C  BFQ19S throughout, Infineon model", dict(Q='QBFQ19M')),
        ("A1 BCX56 throughout (BCX56 parameter set)", dict(Q='QBCX56')), ("A1 BCX56/BCP56-16 throughout (BCP56-16 parameter set)", dict(Q='QBCP56')),
        ("A2 PXT2222A throughout", dict(Q='QPXT2222A')), ("A3 2N4401 throughout (TO-92)", dict(Q='Q4401F')),
        ("A4 BFP196W throughout", dict(Q='QBFP196W')), ("A5 BFR193W throughout", dict(Q='QBFR193W')),
        ("B1 BFP196W drivers, BCX56 ports", dict(QD='QBFP196W', QP='QBCX56')), ("B2 BFP196W drivers, PXT2222A ports", dict(QD='QBFP196W', QP='QPXT2222A')),
        ("B3 BFQ19S drivers (Infineon model), PXT2222A ports", dict(QD='QBFQ19M', QP='QPXT2222A')), ("B4 PXT2222A drivers, BCX56 ports", dict(QD='QPXT2222A', QP='QBCX56')),
        ("R1 2N5109 throughout (obsolete, reference)", dict(Q='Q2N5109')), ("R2 BFR106 throughout (discontinued, reference)", dict(Q='QBFR106'))]
def perf(P, tones=((7.0e6, 7.2e6), (28.0e6, 28.2e6)), pin=0):
    r = {}
    try:
        o = mc2.op(P); r['i_total_mA'] = abs(o['vcc#branch'])*1e3
        r['q1'] = dict(vce=o['vcd'] - o['e1q']); r['q2'] = dict(vce=o['vcd'] - o['e2q']); r['port'] = dict(vce=o.get('vc1', o['vcd']) - o['e1'], tp_V=o.get('sep1', 0), i_mA=o.get('sep1', 0)/P['RSEP']*1e3); r['q2']['i_mA'] = o.get('sed', 0)/P['RSED']*1e3
        a = mc2.ac(P, FGRID); g = dict(zip(FGRID, a['gain_dB'])); r['gain'] = {f"{f/1e6:g}": g[f] for f in FSPOT}
        band = [g[f] for f in FGRID if 1e6 <= f <= 30e6]; r['flat_1_30'] = max(band) - min(band); wide = [g[f] for f in FGRID]; r['flat_0p1_30'] = max(wide) - min(wide)
        r['s11_worst'] = max(v for f, v in zip(FGRID, a['s11_dB']) if f <= 30e6); r['s22_worst'] = max(v for f, v in zip(FGRID, a['s22_dB']) if f <= 30e6)
        r['iso_adj_min'] = min(a['iso_adj_dB']); r['iso_out_in_min'] = min(a['iso_out_in_dB'])
        r['nf'] = dict(zip(("1", "7", "30"), mc2.noise(P, [1e6, 7e6, 30e6])))
    except Exception as e: r['error_small'] = str(e)[-200:]
    for f1, f2 in tones:
        try: t = mc2.twotone(P, f1, f2, pin); r[f"tt_{f1/1e6:g}"] = {k: t[k] for k in ("fund", "im3", "iip3", "iip2", "iip2_diff")}
        except Exception as e: r[f"tt_{f1/1e6:g}"] = dict(error=str(e)[-200:])
    return r
def _cand(a): name, upd = a; r = perf(PE2(dict(), **upd)); r.update(case=name, upd=upd); return r
def show(r):
    if 'error_small' in r: print("FAILED", r['case'], r['error_small']); return
    t7, t28 = r.get('tt_7', {}), r.get('tt_28', {}); f = lambda d, k: f"{d[k]:5.1f}" if k in d else " fail"
    print(f"{r['case'][:52]:52s} G {r['gain']['0.1']:6.2f} {r['gain']['1']:6.2f} {r['gain']['7']:6.2f} {r['gain']['14']:6.2f} {r['gain']['30']:6.2f} flat {r['flat_1_30']:.2f} | S11 {r['s11_worst']:5.1f} S22 {r['s22_worst']:5.1f} iso {r['iso_adj_min']:4.0f} | NF {r['nf']['7']:5.2f} | IIP3 {f(t7,'iip3')} {f(t28,'iip3')} IIP2 {f(t7,'iip2')} {f(t28,'iip2')} | {r['i_total_mA']:4.0f} mA", flush=True)
def part_cand(ex):
    R = list(ex.map(_cand, CAND)); save("cand", R)
    for r in R: show(r)



# ---------------------------------------------------------------- PXT2222A: model variants, bias and gain study
LIBTXT = open(os.path.join(HERE, "models_e3.lib")).read()
def variant(name, base="MPZT2222A", lb="1.5n", le="1.5n", lc="0.6n", **scale):
    """A copy of a model with some parameters multiplied (TF=1.5 means TF x 1.5), wrapped as subcircuit `name` (c b e). Returns library text for P['XLIB']."""
    m = re.search(r"^\.model %s (.*)$" % base, LIBTXT, re.M | re.I).group(1)
    for k, v in scale.items():
        pat = r"\b%s=([-+0-9.eE]+)([a-zA-Z]*)" % k; mm = re.search(pat, m); assert mm, k
        unit = dict(f=1e-15, p=1e-12, n=1e-9, u=1e-6, m=1e-3).get(mm.group(2)[:1].lower(), 1) if mm.group(2) else 1
        m = re.sub(pat, f"{k}={float(mm.group(1))*unit*v:.5g}", m, count=1)
    return f".model M{name} {m}\n.subckt {name} c b e\nLB b bi {lb}\nLE e ei {le}\nLC c ci {lc}\nCPBE bi ei 0.1p\nCPBC ci bi 0.1p\nQ1 ci bi ei M{name}\n.ends\n"
PXT = dict(Q='QPXT2222A')
# credible range of the 2222A die against the Nexperia data sheet of 2026-10-20: fT 300 MHz minimum at 20 mA (the model gives about 450), Cc 8 pF maximum at 10 V (model 3.2), hFE 100 to 300 at 150 mA (model about 220)
VSLOW = "transistor model: beyond the data sheet: TF x 2 (fT about 225 MHz)"
VARIANTS = {"nominal (Philips model)": {}, "slow: TF x 1.5 (fT near the 300 MHz minimum)": dict(TF=1.5), "fast: TF x 0.7": dict(TF=0.7), "Cc at its 8 pF maximum: CJC x 2.5": dict(CJC=2.5),
            "low gain: BF x 0.45": dict(BF=0.45), "high gain: BF x 1.35": dict(BF=1.35), "RB x 3": dict(RB=3.0), "slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2": dict(TF=1.5, CJC=2.5, CJE=1.2)}
def pxt(vname=None, **k):
    """Parameters for PXT2222A throughout; vname picks a model variant from VARIANTS."""
    d = dict(PXT); d.update(k)
    if vname and VARIANTS[vname]: d.update(Q='QPXTV', XLIB=variant('QPXTV', **VARIANTS[vname]))
    return d
def _opt(a):
    name, upd, tones = a; r = perf((P_ if upd.get('_E3') else PE2)(dict(), **{k: v for k, v in upd.items() if k != '_E3'}), tones=tones); r.update(case=name, upd={k: v for k, v in upd.items() if k != 'XLIB'}); return r
def part_opt(ex):
    """PXT2222A throughout: what bias, stopper values and the T1 ratio do. Two-tone at 28 MHz (and 7 MHz for the ratio rows)."""
    t28 = ((28.0e6, 28.2e6),); both = ((7.0e6, 7.2e6), (28.0e6, 28.2e6))
    cases = [("as E.2 values (port 32 mA, RI 100, driver 40 mA)", pxt(), both)]
    cases += [(f"port current {i*1e3:.0f} mA", pxt(IPORT=i, RSEP=round(1.08/i - 0.5, 1)), t28) for i in (0.045, 0.060)]
    cases += [(f"port base stopper RI {r} ohm", pxt(RI=r), t28) for r in (68, 47, 33)]
    cases += [("driver current 60 mA", pxt(IDRV=0.060, RSED=18), t28), ("driver stoppers 22 and 15 ohm", pxt(RS1=22, RS2=15), t28)]
    cases += [("port 45 mA and RI 47", pxt(IPORT=0.045, RSEP=23.5, RI=47), both)]
    cases += [(f"T1 1:{n:g} (RT {220*(n/2)**2:.0f} ohm)", pxt(TN=n, RT=round(220*(n/2)**2)), both) for n in (2.25, 2.5, 3.0)]
    R = list(ex.map(_opt, cases)); save("opt", R)
    for r in R: show(r)
def part_var(ex):
    """PXT2222A throughout, E.2 values: the credible range of the transistor model."""
    both = ((7.0e6, 7.2e6), (28.0e6, 28.2e6)); R = list(ex.map(_opt, [(v, pxt(v), both) for v in VARIANTS])); save("var", R)
    for r in R: show(r)

# ---------------------------------------------------------------- small-signal stability tools
def acsweep(net, nodes, f0=1e6, f1=6e9, ppd=150, extra=""):
    """One AC sweep; returns f and a dict of complex node voltages. `nodes` are node names; i(V...) entries are passed through."""
    fn = f"/tmp/acs_{os.getpid()}.txt"; vec = " ".join(n if n.startswith("i(") else f"v({n})" for n in nodes)
    run(net + f"\n{extra}\n.control\nac dec {ppd} {f0:g} {f1:g}\nset wr_singlescale\nwrdata {fn} {vec}\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); f = d[:, 0]
    return f, {n: d[:, 1 + 2*k] + 1j*d[:, 2 + 2*k] for k, n in enumerate(nodes)}
def fit_pole(f, z, k, half=6):
    """Second-order rational fit Z = (a0 + a1 s + a2 s^2)/(s^2 + b1 s + b0) to the points round index k (s normalised to the centre frequency).
    Returns (f0, zeta): natural frequency and damping ratio of the pole pair. zeta < 0 is a right-half-plane (growing) pole pair."""
    i = slice(max(k - half, 0), min(k + half + 1, len(f))); w0 = 2*np.pi*f[k]; s = 1j*2*np.pi*f[i]/w0; Z = z[i]/abs(z[k])
    A = np.column_stack([-Z*s, -Z, np.ones_like(s), s, s*s]); b = Z*s*s
    x, *_ = np.linalg.lstsq(np.vstack([A.real, A.imag]), np.concatenate([b.real, b.imag]), rcond=None); b1, b0 = x[0], x[1]
    r = np.roots([1, b1, b0]); p = r[np.argmax(r.imag)] if abs(r[0].imag) > 1e-9 else None
    if p is None: return None
    return float(abs(p)*w0/2/np.pi), float(-p.real/abs(p))
def modes(f, z, fmin=20e6):
    """Resonant modes seen in a driving-point impedance: every local maximum of |Z| above fmin, with the fitted natural frequency, damping ratio and peak impedance."""
    a = abs(z); out = []
    for k in range(2, len(f) - 2):
        if f[k] >= fmin and a[k] > a[k-1] and a[k] >= a[k+1] and a[k] > 1.15*min(a[max(k-25, 0):k+25]):
            p = fit_pole(f, z, k)
            if p and 0.7 < p[0]/f[k] < 1.4: out.append(dict(f_MHz=p[0]/1e6, zeta=p[1], peak_ohm=float(a[k]), re_at_peak=float(z[k].real)))
    return out
def zscan(net, probes, **kw):
    """Driving-point impedance at each probe node (1 A AC injected, one run per node) and the modes found there."""
    R = {}
    for n in probes:
        try:
            f, v = acsweep(net + f"IZP 0 {n} AC 1\n", [n], **kw); z = v[n]
            R[n] = dict(modes=modes(f, z), min_re_ohm=float(z.real.min()), f_min_re_MHz=float(f[np.argmin(z.real)]/1e6))
        except Exception as e: R[n] = dict(error=str(e)[-160:])
    return R
def worst_mode(Z):
    """Least-damped mode over all probe nodes: (zeta, f_MHz, node)."""
    w = [(m['zeta'], m['f_MHz'], n) for n, r in Z.items() if 'modes' in r for m in r['modes']]
    return min(w) if w else (None, None, None)
def series_loop(net, line, **kw):
    """Break the branch `line` ("Rname a b value" style two-terminal element is NOT replaced: a zero-volt AC source is put in series at its `b` end) and
    return f, Zleft, Zright: the impedances seen from the break looking each way. The loop equation is Zleft + Zright = 0."""
    w = line.split(); assert net.count("\n" + line + "\n") == 1, line
    net2 = net.replace("\n" + line + "\n", "\n" + " ".join([w[0], w[1], "zbrk"] + w[3:]) + f"\nVZB zbrk {w[2]} AC 1\n")
    f, v = acsweep(net2, ["zbrk", w[2], "i(VZB)"], **kw); i = v["i(VZB)"]            # i(VZB) flows from zbrk through the source to w[2]
    return f, -v["zbrk"]/i, v[w[2]]/i
def loop_margins(f, zl, zr):
    """Loop ratio L = Zright/Zleft for the series loop (1 + L = 0 at an oscillation). Returns the crossings of the negative real axis (gain margin, dB, positive = stable side)
    and of the unit circle (phase margin, degrees), plus the smallest |1 + L| and where it occurs."""
    L = zr/zl; ph = np.unwrap(np.angle(L)); mag = abs(L); d = abs(1 + L); k = int(np.argmin(d)); gm = []; pm = []
    for j in range(len(f) - 1):
        if (L[j].imag > 0) != (L[j+1].imag > 0) and L[j].real < 0 and L[j+1].real < 0: gm.append((float(f[j]/1e6), float(-20*np.log10(max(mag[j], mag[j+1])))))
        if (mag[j] > 1) != (mag[j+1] > 1): pm.append((float(f[j]/1e6), float(180 - abs(np.degrees(np.angle(L[j]))))))
    return dict(min_dist=float(d[k]), f_min_dist_MHz=float(f[k]/1e6), gain_margins_dB=gm, phase_margins_deg=pm, min_re_sum_ohm=float((zl + zr).real.min()), f_min_re_sum_MHz=float(f[np.argmin((zl + zr).real)]/1e6))
def twoport(net_core, a, b, N, **kw):
    """S-parameters between nodes a and b (50 ohm), every other output on 50 ohm; K, |delta|, mu, mu' against frequency."""
    others = "".join(f"RL{i} p{i} 0 50\n" for i in range(1, N + 1) if f"p{i}" not in (a, b)) + ("" if "in" in (a, b) else "RS in 0 50\n")
    f, v1 = acsweep(net_core + others + f"VS src 0 AC 2\nRG src {a} 50\nRL0 {b} 0 50\n", [a, b], **kw)
    f, v2 = acsweep(net_core + others + f"VS src 0 AC 2\nRG src {b} 50\nRL0 {a} 0 50\n", [a, b], **kw)
    s11, s21, s22, s12 = v1[a] - 1, v1[b], v2[b] - 1, v2[a]; D = s11*s22 - s12*s21
    K = (1 - abs(s11)**2 - abs(s22)**2 + abs(D)**2)/(2*abs(s12*s21) + 1e-30)
    mu = (1 - abs(s11)**2)/(abs(s22 - D*np.conj(s11)) + abs(s12*s21) + 1e-30); mup = (1 - abs(s22)**2)/(abs(s11 - D*np.conj(s22)) + abs(s12*s21) + 1e-30)
    return dict(f=f, s11=s11, s21=s21, s12=s12, s22=s22, K=K, delta=abs(D), mu=mu, mup=mup)



# ---------------------------------------------------------------- pole-zero identification of a frequency response (the method of the STAN tool, in a simple form)
def ratfit(x, H, n, iters=8):
    """Rational fit H(x) ~ N(x)/D(x) on x in [-1, 1], complex coefficients, Chebyshev basis, Sanathanan-Koerner iteration. Returns poles and zeros in x and the relative rms error."""
    T = np.polynomial.chebyshev.chebvander(x, n).astype(complex); w = np.ones(len(x)); hs = np.sqrt(np.mean(abs(H)**2)); b = None
    for _ in range(iters):
        A = np.hstack([T, -(H[:, None]*T[:, 1:])])*w[:, None]; rhs = H*w                       # N - H (D - 1) = H, with D = 1 + sum b_k T_k
        sol, *_ = np.linalg.lstsq(A, rhs, rcond=None); a = sol[:n + 1]; b = np.concatenate([[1], sol[n + 1:]]); D = T @ b; w = 1/np.maximum(abs(D), 1e-12)
    err = np.sqrt(np.mean(abs(T @ a / (T @ b) - H)**2))/hs
    return np.polynomial.chebyshev.chebroots(b), np.polynomial.chebyshev.chebroots(a), float(err)
def pz_identify(f, H, pts=60, overlap=0.5, tol=2e-3, nmax=10):
    """Sliding-band identification. In each band the order is raised until the fit error is under tol. A pole is reported if it lies inside its band (|Re x| < 0.9), is close
    enough to the axis to matter (|Im x| < 1.5) and is not cancelled by a zero (distance over 3 % of the band). Returns a list of (f_Hz, sigma_over_w, band_error):
    sigma_over_w < 0 is a left-half-plane (decaying) pole with damping ratio -sigma_over_w; > 0 is a right-half-plane (growing) pole."""
    out = []; step = max(1, int(pts*(1 - overlap))); lf = np.log(f)
    for i0 in range(0, len(f) - pts + 1, step):
        sl = slice(i0, i0 + pts); fc = 0.5*(f[sl][0] + f[sl][-1]); d = 0.5*(f[sl][-1] - f[sl][0]); x = (f[sl] - fc)/d; h = H[sl]
        for n in range(2, nmax + 1, 2):
            p, z, err = ratfit(x, h, n)
            if err < tol: break
        for q in p:
            if abs(q.real) < 0.9 and abs(q.imag) < 1.5 and (len(z) == 0 or min(abs(q - z)) > 0.03):
                fp = fc + d*q.real; out.append((float(fp), float(-d*q.imag/fp), err, n))          # s = j w: Re(s) = -2 pi d Im(x); sigma/w = -d Im(x)/f
    # merge duplicates found in overlapping bands (same pole within 2 % in frequency): keep the one from the band with the smaller error
    out.sort(); merged = []
    for q in out:
        if merged and abs(q[0] - merged[-1][0]) < 0.02*q[0] and abs(q[1] - merged[-1][1]) < max(0.02, 0.3*abs(q[1])):
            if q[2] < merged[-1][2]: merged[-1] = q
        else: merged.append(q)
    return merged
def _match(q, L): return any(abs(q[0] - p[0]) < 0.03*q[0] and (q[1] > 0) == (p[1] > 0) and abs(q[1] - p[1]) < max(0.02, 0.35*abs(q[1])) for p in L)
def pz_confirmed(f, H, tol=2e-3):
    """Two independent identifications with different band widths and positions. A pole is CONFIRMED when both find it (same frequency within 3 %, same side of the axis, similar damping).
    Poles found by only one of the two are returned separately: band-edge and over-fitting artefacts land there, and so can a real pole that is barely observable at this node."""
    A = [q for q in pz_identify(f, H, pts=60, tol=tol) if q[2] < 5*tol]; B = [q for q in pz_identify(f[17:], H[17:], pts=84, tol=tol) if q[2] < 5*tol]
    return [q for q in A if _match(q, B)], [q for q in A if not _match(q, B)] + [q for q in B if not _match(q, A)]
def pzscan(net, probes, f0=3e6, f1=6e9, ppd=200, tol=2e-3):
    """Current injected at each probe node in turn; poles identified from the node voltage (pz_confirmed).
    rhp: confirmed right-half-plane poles, with the number of probe nodes that show each. rhp_unconfirmed: right-half-plane poles reported by only one of the two fits at a node (to be settled by a transient run).
    least_damped: the confirmed left-half-plane pole closest to the axis, above 20 MHz."""
    R = {}; rhp = []; cand = []; least = (9, None, None)
    for nd in probes:
        try:
            f, v = acsweep(net + f"IZP 0 {nd} AC 1\n", [nd], f0=f0, f1=f1, ppd=ppd); good, odd = pz_confirmed(f, v[nd], tol=tol)
            R[nd] = dict(poles=[(q[0]/1e6, q[1]) for q in good], unconfirmed=[(q[0]/1e6, q[1]) for q in odd if q[1] > 1e-4], worst_fit_err=max([q[2] for q in good + odd], default=0.0))
            for fp, s, e, n in good:
                if s > 1e-4: rhp.append((nd, fp/1e6, s))
                elif -s < least[0] and fp > 20e6: least = (-s, fp/1e6, nd)
            cand += [(nd, q[0]/1e6, q[1]) for q in odd if q[1] > 1e-4]
        except Exception as e: R[nd] = dict(error=str(e)[-160:])
    # a pole of the circuit shows at every node that can observe it: count the nodes for each confirmed right-half-plane pole
    grp = []
    for nd, fp, s in sorted(rhp, key=lambda q: q[1]):
        if grp and abs(fp - grp[-1]['f_MHz']) < 0.03*fp: grp[-1]['nodes'].append(nd); grp[-1]['sigma_over_w'] = max(grp[-1]['sigma_over_w'], s)
        else: grp.append(dict(f_MHz=fp, sigma_over_w=s, nodes=[nd]))
    return dict(nodes=R, rhp=rhp, rhp_modes=grp, rhp_unconfirmed=cand, least_damped=least, errors=[k for k, v in R.items() if 'error' in v])

# ---------------------------------------------------------------- parasitic model, revision E.3
def microstrip(w=0.4, h=1.6, er=4.5, t=0.07):
    """L (H/mm), C (F/mm), Z0 of a track w mm wide on h mm of FR-4 over the ground plane (Hammerstad, with the usual thickness correction). CALCULATED."""
    we = w + t/np.pi*(1 + np.log(2*h/t)); u = we/h; ee = (er + 1)/2 + (er - 1)/2*((1 + 12/u)**-0.5 + (0.04*(1 - u)**2 if u < 1 else 0))
    z0 = 60/np.sqrt(ee)*np.log(8/u + u/4) if u < 1 else 120*np.pi/np.sqrt(ee)/(u + 1.393 + 0.667*np.log(u + 1.444)); c = 299.792458e9      # mm/s
    return z0*np.sqrt(ee)/c, np.sqrt(ee)/(c*z0), z0
def r_ac(f, w=0.4, k=1.5):
    """Conductor loss of the track in ohm per mm at f: surface resistance of copper over the track width, times k for the return current in the plane. CALCULATED; k is an ESTIMATE."""
    return np.sqrt(np.pi*f*4e-7*np.pi*1.72e-8)/(w*1e-3)*k*1e-3
# Everything below that is not from tracelen (the routed board) is an ESTIMATE and is varied in part "sens".
PAR2 = dict(er=4.5, h=1.6, w=0.4, tand=0.02, fref=300e6, lossy=True, lead=6e-9, lead_v=9e-9,      # lead_v: a resistor mounted on end (one lead folded over): estimate          # axial lead inductance, per part (two leads, 7.62 mm pitch): estimate
            c_res=0.25e-12,                                                             # capacitance across an axial resistor body: estimate
            cap_esl=1.5e-9, cap_esr=0.05,                                               # 100 nF leaded ceramic, with its leads: estimate
            port_b=3.0, port_e_ro=6.0, port_e_sink=8.0, port_c=5.0, drv_c1=9.0, drv_c2=9.0,   # mm: port base stopper to base, emitter to Rx8, emitter to sink, decoupler to collector; driver collectors to C15. Replaced from the E.3 board when routed
            cm_be=0.0)                                                                  # coupling capacitance between a base track and an emitter track running side by side: 0 unless given
def e3net(P):
    """mc2.build with the revision E.3 parasitic model: lossy multi-section tracks round the driver (lengths in P['TRK']), and round every port: stopper lead and body, base, emitter and collector tracks, decoupling capacitor ESL and ESR."""
    M = dict(PAR2); M.update(P.get('PAR2', {})); L, C, z0 = microstrip(M['w'], M['h'], M['er']); oldL, oldC, oldM, oldLead = mc2.TRK_L, mc2.TRK_C, mc2.TRK_MODEL, mc2.LEAD_L
    mc2.TRK_L, mc2.TRK_C, mc2.LEAD_L = L, C, M['lead']; mc2.TRK_MODEL = dict(sec_mm=2.5, r_mm=r_ac(M['fref'], M['w']), tand=M['tand'], fref=M['fref']) if M['lossy'] else None
    try:
        net = mc2.build(P); T = mc2.trkseg; N = P['N']; cap = lambda n, a: f"C{n} {a} {n}x 100n\nL{n}S {n}x {n}y {M['cap_esl']}\nR{n}S {n}y 0 {M['cap_esr']}\n"
        def rep(a, b):
            nonlocal net
            assert net.count(a) == 1, (net.count(a), a); net = net.replace(a, b)
        for i in range(1, N + 1):
            ri = re.search(r"^RI%d pi%d b%d (\S+)$" % (i, i, i), net, re.M).group(1)
            rep(f"RI{i} pi{i} b{i} {ri}\n", f"RI{i} pi{i} rim{i} {ri}\nLRI{i} rim{i} rib{i} {M['lead']}\nCRI{i} pi{i} rib{i} {M['c_res']}\n" + T(f"PB{i}", f"rib{i}", f"b{i}", M['port_b']))
            ro = re.search(r"^RO%d e%d (\S+) (\S+)$" % (i, i), net, re.M); rep(ro.group(0) + "\n", T(f"PE{i}", f"e{i}", f"eo{i}", M['port_e_ro']) + f"RO{i} eo{i} {ro.group(1)} {ro.group(2)}\n")
            rep(f"QSP{i} e{i} ", T(f"PK{i}", f"e{i}", f"ek{i}", M['port_e_sink']) + f"QSP{i} ek{i} ")
            rep(f"CV{i} vr{i} 0 100n\n", cap(f"V{i}", f"vr{i}")); rep(f"RCW{i} vr{i} vc{i} 1m\n", T(f"PC{i}", f"vr{i}", f"vc{i}", M['port_c']))
            if M['cm_be']: net += f"CMBE{i} rib{i} eo{i} {M['cm_be']}\n"
        rep("CVD vcd 0 100n\n", cap("VD", "vcd"))
        if P.get('TRK'):
            q1 = re.search(r"^XQ1 vcd (\S+ \S+ \S+)$", net, re.M); rep(q1.group(0) + "\n", T("DC1", "vcd", "vcq1", M['drv_c1']) + f"XQ1 vcq1 {q1.group(1)}\n")
            q2 = re.search(r"^XQ2 vcd (\S+ \S+ \S+)$", net, re.M); rep(q2.group(0) + "\n", T("DC2", "vcd", "vcq2", M['drv_c2']) + f"XQ2 vcq2 {q2.group(1)}\n")
            for nm in ("RS1", "RS2"):
                m = re.search(r"^%s (\S+) (\S+) \S+$" % nm, net, re.M); net += f"C{nm}P {m.group(1)} {m.group(2)[:-1] + 'b'} {M['c_res']}\n"      # across the body and its lead: r4m -> r4b, r6m -> r6b
            if M['cm_be']: net += (f"CMBE_Q1 r4b e1c {M['cm_be']}\nCMBE_Q2 r6b e2a {M['cm_be']}\n" if P['TRK'].get('topo') == 'E3' else f"CMBE_Q1 b1x e1a {M['cm_be']}\nCMBE_Q2 e1c e2a {M['cm_be']}\n")
        return net + P.get('XNET', '')
    finally: mc2.TRK_L, mc2.TRK_C, mc2.TRK_MODEL, mc2.LEAD_L = oldL, oldC, oldM, oldLead

# ---------------------------------------------------------------- driver parasitics for the revision E.3 layout (linear: R4 - Q1 - R6 - Q2 - C16, each diode straight across its transistor's base and emitter pads)
TRK_E3 = dict(topo='E3', b1c_feed=16.0, r4_b1=2.75, d26_k=3.0, d26_a=3.0, e1_r6=2.75, e1_r5=2.6, e1_tp=2.7, r6_b2=2.75, d27_k=3.0, d27_a=3.2, e2_c16=7.2, e2_q3=3.5, e2_d28=3.5, e2_tp=3.0, sbd_q3=6.5, d28_mm=6.9)    # mm; the ESTIMATES used before the board was routed. board3() replaces them from tracelen_revE3.json
_orig_driver_tracks = mc2.driver_tracks
def driver_tracks_e3(P, drv):
    """Driver parasitics, E.3 layout. Default connection ('far', as built): each diode's anode is on its transistor's emitter pad and its cathode on the far pad of that transistor's stopper.
    TRK['diodes'] = 'inside' is the alternative that was studied and rejected: cathodes on the base side of the stoppers."""
    T = P['TRK']
    if T.get('topo') != 'E3': return _orig_driver_tracks(P, drv)
    t = mc2.trkseg; LL = mc2.LEAD_L; LV = P.get('PAR2', {}).get('lead_v', PAR2['lead_v']); out = []; inside = T.get('diodes') == 'inside'; rds = P.get('RDS', 1e-3)
    def stub(n, a, mm): return "" if mm <= 0 else t(n, a, f"st{n}", mm) + f"RTRST{n} st{n} 0 100Meg\n"
    for ln in drv.splitlines():
        w = ln.split()
        if not w: continue
        if w[0] == 'RS1': out.append(t('BC', 'b1c', 'b1x', T['b1c_feed']) + f"RS1 b1x r4m {w[3]}\nLTRR4 r4m r4b {LV}\n" + t('B1', 'r4b', 'b1q', T['r4_b1']))
        elif w[0] == 'RE1Q': out.append(t('E1C', 'e1q', 'e1c', T['e1_r6']) + t('E1R', 'e1c', 'e1r', T['e1_r5']) + f"RE1Q e1r e1rl {w[3]}\nLTRR5 e1rl 0 {LV}\n")
        elif w[0] == 'RS2': out.append(f"RS2 e1c r6m {w[3]}\nLTRR6 r6m r6b {LV}\n" + t('B2', 'r6b', 'b2q', T['r6_b2']))
        elif w[0] == 'RDMP': out.append(t('ZB', 'r6b', 'zbx', T.get('zb_mm', 3.0)) + f"RDMP zbx zbm {w[3]}\nLTRZB zbm zb {LV}\n")
        elif w[0] == 'CDMP': out.append(f"CDMP zb zbc {w[3]}\nLTRCZ zbc 0 {LL}\n")
        elif w[0] == 'XQ2': out.append(ln + "\n" + t('E2A', 'e2q', 'e2a', T['d27_a']) + t('E2K', 'e2a', 'e2k', T['e2_q3']) + t('E2X', 'e2q', 'e2x', T['e2_c16']) + t('E2D', 'e2a', 'e2d', T['e2_d28']) + stub('E2T', 'e2d', T['e2_tp']))
        elif w[0] == 'DBE1': out.append(t('D1A', 'e1c' if inside else 'e1q', 'd1a_', T['d26_a']) + stub('E1T', 'd1a_', T['e1_tp']) + f"DBE1 d1a_ d1k D4148P\nLTRD1 d1k d1s {LL}\nRDS1 d1s d1p {rds}\n" + t('D1K', 'd1p', 'r4b' if inside else 'b1x', T['d26_k']))
        elif w[0] == 'DBE2': out.append(f"DBE2 e2a d2k D4148P\nLTRD2 d2k d2s {LL}\nRDS2 d2s d2p {rds}\n" + t('D2K', 'd2p', 'r6b' if inside else 'e1c', T['d27_k']))
        elif w[0] == 'C7': out.append("C7 e2x bus 2.2u\n")
        elif w[0] == 'QSD': out.append(ln.replace('QSD e2q', 'QSD e2k') + "\n")
        elif w[0] in ('DBK', 'LD28'): out.append((ln + " ").replace(' e2q ', ' e2d ').strip() + "\n")
        else: out.append(ln + "\n")
    s = "".join(out)
    if P.get('NODBE'): s += stub('E1T', 'e1q', T['d26_a'] + T['e1_tp'])      # the test point stays on the emitter net when the diode is left out
    return s
mc2.driver_tracks = driver_tracks_e3
def board3(**k):
    """Driver track lengths for the E.3 layout: from hardware/amc21/tracelen_revE3.json when the board has been routed, otherwise the estimates in TRK_E3."""
    T = dict(TRK_E3); fn = os.path.join(HERE, "..", "..", "hardware", "amc21", "tracelen_revE3.json")
    if os.path.exists(fn):
        J = json.load(open(fn)); T.update(J["driver"]); k = dict(J.get("par2", {}), **k)
    L = microstrip()[0]; d = dict(TRK=T, LD28=T['sbd_q3']*L + PAR2['lead'])      # anode-side track and the diode's leads; the cathode-side track is in the netlist as a track
    if k: d['PAR2'] = k
    return d
def E3(vname=None, **k):
    """The revision E.3 circuit: PXT2222A throughout, E.3 layout parasitics. Keyword arguments override parameters; PAR2=dict(...) overrides parasitic estimates."""
    b = board3(); par2 = dict(b.pop('PAR2', {})); par2.update(k.pop('PAR2', {})); trk = dict(b['TRK']); trk.update(k.pop('TRK', {})); d = pxt(vname); d.update(b); d['TRK'] = trk; d.update(k)
    if par2: d['PAR2'] = par2
    return d


PE0 = dict(port_b=2.9, port_e_ro=14.7, port_e_sink=13.1, port_c=13.0)      # port track estimates for the E.3 strip, until the board is routed
PR_FAST = ["b1q", "e1q", "b2q", "e2q", "ta1", "b1", "e1", "vcd", "sbd", "e2k"]
def lightly(r, lim=0.1): return sorted(set((round(f), round(-s, 3)) for v in r.get('nodes', {}).values() for f, s in v.get('poles', []) if -s < lim and 20 < f < 1500))
def part_tune(ex):
    """Damping of the two lightly damped modes inside the transistors' active range (the driver-and-bus mode near 150 MHz and the diode-loop mode near 700 MHz) against the values that could change it."""
    rows = [("as drawn: RS1 33, RS2 22, RBUS 2.2, RI 100, diodes across B-E", {}), ("bus resistors R10, R11 4.7 ohm", dict(RBUS=4.7)), ("bus resistors 10 ohm", dict(RBUS=10)), ("RS2 10 ohm", dict(RS2=10)), ("RS2 47 ohm", dict(RS2=47)),
            ("RS1 68 ohm", dict(RS1=68)), ("RI 47 ohm", dict(RI=47)), ("RI 47 and bus resistors 4.7 ohm", dict(RI=47, RBUS=4.7)), ("RI 150 ohm", dict(RI=150)), ("10 ohm in series with each diode", dict(RDS=10)), ("22 ohm in series with each diode", dict(RDS=22)),
            ("47 ohm in series with each diode", dict(RDS=47)), ("diode cathodes on the far side of the stoppers", dict(TRK=dict(diodes='far'))), ("diodes out", dict(NODBE=1)), ("driver 60 mA", dict(IDRV=0.060, RSED=18)), ("bus resistors 4.7 ohm and 22 ohm in series with each diode", dict(RBUS=4.7, RDS=22))]
    R = list(ex.map(_zs, [(n, P_(dict(), **E3(PAR2=PE0, PROBES=PR_FAST, **u)), "50", "50") for n, u in rows])); save("tune", R)
    for r in R: zshow(r); print("      zeta < 0.1 below 1.5 GHz:", lightly(r), flush=True)

import reve2
reve2.P_ = P_; reve2.save = save; reve2.PLOTS = PLOTS      # any part of the E.2 suite run from this file uses the E.3 circuit and writes results_e3_*
def board(which="E2"): return dict(TRK=reve2.trk_board(which), LD28=reve2.ld28())
PROBES = ["b1q", "e1q", "b2q", "e2q", "ta1", "tb4", "b1", "e1", "b5", "e5", "b8", "e8", "vcd", "vr1", "in", "p1", "sbd", "sbp1"]
LOADS = {"50": lambda i: f"RL{i} p{i} 0 50\n", "open": lambda i: f"RL{i} p{i} 0 1e7\n", "short": lambda i: f"RL{i} p{i} 0 0.01\n", "100 pF": lambda i: f"CL{i} p{i} 0 100p\nRL{i} p{i} 0 1e7\n",
         "3 m open coax": lambda i: f"TL{i} p{i} 0 pe{i} 0 Z0=50 TD=15n\nRL{i} pe{i} 0 1e7\n", "1 m coax into 1 k || 20 pF": lambda i: f"TL{i} p{i} 0 pe{i} 0 Z0=50 TD=5n\nRL{i} pe{i} 0 1k\nCL{i} pe{i} 0 20p\n",
         "10 m coax, shorted": lambda i: f"TL{i} p{i} 0 pe{i} 0 Z0=50 TD=50n\nRL{i} pe{i} 0 0.01\n"}
SOURCES = {"50": "RS in 0 50\n", "open": "RS in 0 1e7\n", "short": "RS in 0 0.01\n", "1 uH": "LS in ina 1u\nRSX ina 0 0.05\nRS in 0 1e7\n", "100 pF": "CS in 0 100p\nRS in 0 1e7\n", "5 m coax, open": "TS in 0 ine 0 Z0=50 TD=25n\nRS ine 0 1e7\n"}
def ladder(tag, a, td_ns, end, r_per_m=1.7):
    """A coax as a lumped ladder for transient runs: sections of 0.5 ns (cut-off about 640 MHz), 50 ohm, with a series resistance of 1.7 ohm per metre
    (RG-58's loss at 100 MHz, about 0.15 dB per metre; 5 ns per metre). `end` is the netlist of the far-end termination with {n} for the end node."""
    n = int(round(td_ns/0.5)); L = 50*0.5e-9; C = 0.5e-9/50; R = r_per_m*0.1; s = ""; prev = a          # one section is 0.1 m
    for k in range(n):
        nxt = f"{tag}c{k}"; s += f"L{tag}{k} {prev} {tag}m{k} {L}\nR{tag}{k} {tag}m{k} {nxt} {R}\nC{tag}{k} {nxt} 0 {C}\n"; prev = nxt
    return s + end.format(n=prev)
LUMPED_LOADS = {"3 m open coax": lambda i: ladder(f"XL{i}", f"p{i}", 15, "R" + f"XL{i}" + "E {n} 0 1e7\n"), "1 m coax into 1 k || 20 pF": lambda i: ladder(f"XL{i}", f"p{i}", 5, "R" + f"XL{i}" + "E {n} 0 1k\nC" + f"XL{i}" + "E {n} 0 20p\n"),
                "10 m coax, shorted": lambda i: ladder(f"XL{i}", f"p{i}", 50, "R" + f"XL{i}" + "E {n} 0 0.01\n")}
LUMPED_SOURCES = {"5 m coax, open": ladder("XS", "in", 25, "RXSE {n} 0 1e7\n")}
def terminated(P, src="50", load="50"):
    """The E.3 netlist with a source at the antenna jack and a load on every output. `load` is one name from LOADS for all outputs, or a dict {port: name} (other ports on 50 ohm).
    P['CJO'] changes the protection diodes' zero-bias capacitance; P['CTX'] scales T1's winding capacitances; P['MCSEED'] applies component tolerances (reve2.perturb)."""
    net = "* e3\n" + e3net(P)
    if P.get('CJO'): assert "CJO=4p M=0.4 TT=6n" in net; net = net.replace("CJO=4p M=0.4 TT=6n", f"CJO={P['CJO']} M=0.4 TT=6n")
    if P.get('CTX'): net = re.sub(r"^CT1 tp s 4p$", f"CT1 tp s {4*P['CTX']}p", net, flags=re.M); net = re.sub(r"^CT2 s 0 3p$", f"CT2 s 0 {3*P['CTX']}p", net, flags=re.M)
    if 'MCSEED' in P: net = reve2.perturb(net, np.random.default_rng(P['MCSEED']))
    ld = load if isinstance(load, dict) else {i: load for i in range(1, P['N'] + 1)}
    lump = P.get('LUMPED')        # transient runs: lossy lumped cables in place of ngspice's ideal lines (AC runs keep the ideal lines, which are exact there)
    return net + (LUMPED_SOURCES[src] if lump and src in LUMPED_SOURCES else SOURCES[src]) + "".join((LUMPED_LOADS if lump and ld.get(i, "50") in LUMPED_LOADS else LOADS)[ld.get(i, "50")](i) for i in range(1, P['N'] + 1))
def _zs(a):
    name, P, src, load = a
    try: Z = pzscan(terminated(P, src, load), P.get('PROBES', PROBES)); z, f, n = Z['least_damped']; return dict(case=name, source=src, load=load, zeta_min=None if n is None else z, f_MHz=f, node=n, unstable=sorted(Z['rhp'], key=lambda q: -q[2]), rhp_modes=Z['rhp_modes'], unconfirmed=Z['rhp_unconfirmed'], errors=Z['errors'], nodes=Z['nodes'])
    except Exception as e: return dict(case=name, source=src, load=load, error=str(e)[-200:])
def zshow(r):
    if 'error' in r: print("FAILED", r['case'], r['error']); return
    r = dict(r, load=r['load'] if isinstance(r['load'], str) else "mixed")
    print(f"{r['case'][:66]:66s} src {r['source']:14s} load {r['load'][:22]:22s} least-damped mode zeta {r['zeta_min'] if r['zeta_min'] is None else round(r['zeta_min'], 4)} at {r['f_MHz'] and round(r['f_MHz'])} MHz ({r['node']})" + (f"  UNSTABLE {[(k, round(f), round(z, 3)) for k, f, z in r['unstable']][:4]}" if r['unstable'] else "") + (f" errors {r['errors']}" if r['errors'] else ""), flush=True)
def part_repro(ex):
    """Section 2 of the E.3 brief: the E.2 findings again, by an independent method (pole fit of driving-point impedances, small signal) on the E.2 netlist and track model, then with the Infineon BFQ19S model in place of the approximate one, then with the lossy model."""
    B = board("E2"); L0 = dict(lossy=False, c_res=0, cap_esl=1e-12, cap_esr=1e-6, port_b=0.05, port_e_ro=0.05, port_e_sink=0.05, port_c=0.05, drv_c1=0.05, drv_c2=0.05, er=4.36, h=1.6)      # as E.2: lossless, driver tracks only
    rows = []
    for qn, q in (("E.2 approximate BFQ19S model", 'QBFQ19'), ("Infineon BFQ19S model", 'QBFQ19M'), ("PXT2222A (Philips model)", 'QPXT2222A')):
        for dn, d in (("D26, D27 fitted", {}), ("D26, D27 out", dict(NODBE=1))):
            rows.append((f"{qn}; E.2 lossless track model; {dn}", PE2(dict(), Q=q, PAR2=L0, **B, **d), "50", "50"))
            rows.append((f"{qn}; E.3 lossy model; {dn}", PE2(dict(), Q=q, **B, **d), "50", "50"))
        rows.append((f"{qn}; no track model; D26, D27 fitted", PE2(dict(), Q=q, PAR2=L0), "50", "50"))
    R = list(ex.map(_zs, rows)); save("repro", [{k: v for k, v in r.items() if k != 'nodes'} for r in R]); save("repro_nodes", R)
    for r in R: zshow(r)


def part_vals(ex):
    """What the stopper values chosen for damping cost in noise figure, gain and intercept (PXT2222A throughout, no track model, as in the other performance runs)."""
    both = ((7.0e6, 7.2e6), (28.0e6, 28.2e6))
    rows = [("RS1 33, RI 100 (E.2 values)", pxt()), ("RS1 47, RI 100", pxt(RS1=47)), ("RS1 68, RI 100", pxt(RS1=68)), ("RS1 68, RI 68", pxt(RS1=68, RI=68)), ("RS1 68, RI 47", pxt(RS1=68, RI=47)), ("RS1 100, RI 100", pxt(RS1=100)),
            ("RS1 68, RI 150", pxt(RS1=68, RI=150)), ("RS1 68, RI 180", pxt(RS1=68, RI=180)), ("RS1 68, RI 220", pxt(RS1=68, RI=220)), ("RS1 47, RI 220", pxt(RS1=47, RI=220)), ("RS1 68, RI 100, bus resistors 22", pxt(RS1=68, RBUS=22)),
            ("RS1 68, RI 150, bus resistors 10", pxt(RS1=68, RI=150, RBUS=10)), ("RS1 68, RI 100, 47 ohm + 47 pF from Q2 base to ground", pxt(RS1=68, CZB="47p")), ("RS1 68, RI 100, 68 ohm + 33 pF from Q2 base to ground", pxt(RS1=68, RZB=68, CZB="33p"))]
    R = list(ex.map(_opt, [(n, u, both) for n, u in rows])); save("vals", R)
    for r in R: show(r)



# ---------------------------------------------------------------- two-port factors, base-loop margins, transients (E.3 as routed)
def _kmu(a):
    name, P, pa, pb = a
    try: t = twoport("* kmu\n" + e3net(P), pa, pb, P['N'], f0=1e5, f1=6e9, ppd=60)
    except Exception as e: return dict(case=name, error=str(e)[-160:])
    f = t['f']; i = int(np.argmin(t['K'])); j = int(np.argmin(t['mu'])); k = int(np.argmin(t['mup'])); d = int(np.argmax(t['delta'])); g = 20*np.log10(abs(t['s21']) + 1e-30); rg = 20*np.log10(abs(t['s12']) + 1e-30)
    return dict(case=name, ports=f"{pa} to {pb}", K_min=float(t['K'][i]), f_K_min_MHz=float(f[i]/1e6), mu_min=float(t['mu'][j]), f_mu_min_MHz=float(f[j]/1e6), mup_min=float(t['mup'][k]), f_mup_min_MHz=float(f[k]/1e6), delta_max=float(t['delta'][d]),
                s21_max_dB=float(g.max()), s12_max_dB=float(rg.max()), s11_max_dB=float(20*np.log10(abs(t['s11']).max())), s22_max_dB=float(20*np.log10(abs(t['s22']).max())),
                K_below_1=[(float(f[q]/1e6), float(t['K'][q])) for q in np.where(t['K'] < 1)[0][:5]])
def part_kmu(ex):
    """Rollett K, |delta|, mu and mu' of the two-ports antenna jack to OUT 1 and OUT 1 to OUT 2 (every other output on 50 ohm), 100 kHz to 6 GHz. These describe the unit seen from two connectors only."""
    E = lambda fe=None, **k: P_(fe or dict(), **E3(**k)); full = dict(att=1, bsf=1, hpf=1)
    rows = [("all out", E(), "in", "p1"), ("pad and both filters in", E(full), "in", "p1"), ("AM reject in", E(dict(bsf=1)), "in", "p1"), ("OUT 1 to OUT 2", E(), "p1", "p2"), ("OUT 1 to OUT 8", E(), "p1", "p8"),
            ("slow and capacitive transistors", P_(dict(), **E3("slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2")), "in", "p1"), ("fast transistors", P_(dict(), **E3("fast: TF x 0.7")), "in", "p1"), ("two outputs fitted", E(N=2), "in", "p1"),
            ("T1 leakage 120 nH", E(LLEAK=120e-9), "in", "p1"), ("-10 C", E(TEMP=-10), "in", "p1"), ("60 C", E(TEMP=60), "in", "p1")]
    R = list(ex.map(_kmu, rows)); save("kmu", R)
    for r in R: print(r if 'error' in r else f"{r['case'][:34]:34s} {r['ports']:10s} K min {r['K_min']:8.2f} at {r['f_K_min_MHz']:7.1f} MHz | mu min {r['mu_min']:.3f} at {r['f_mu_min_MHz']:.0f} | mu' min {r['mup_min']:.3f} at {r['f_mup_min_MHz']:.0f} | |delta| max {r['delta_max']:.3f} | S21 max {r['s21_max_dB']:.1f} S12 max {r['s12_max_dB']:.1f} dB", flush=True)
def base_loop(net, xname, **kw):
    """Open the base lead of transistor instance `xname` (its base node is the third word of the X line). Returns f, Zs (looking back into the stopper and source) and Zin (looking into the base)."""
    m = re.search(r"^%s (\S+) (\S+) (\S+) (\S+)$" % xname, net, re.M); assert m, xname; b = m.group(2)
    net2 = net.replace(m.group(0), f"{xname} {m.group(1)} zbrk {m.group(3)} {m.group(4)}\nVZB {b} zbrk AC 1")
    f, v = acsweep(net2, [b, "zbrk", "i(VZB)"], **kw); i = v["i(VZB)"]
    return f, -v[b]/i, v["zbrk"]/i
def _bl(a):
    name, P, src, load, xn = a
    try: f, zs, zin = base_loop(terminated(P, src, load), xn, f0=1e6, f1=6e9, ppd=100)
    except Exception as e: return dict(case=name, transistor=xn, error=str(e)[-160:])
    k = int(np.argmin(zin.real)); tot = (zs + zin).real; j = int(np.argmin(tot)); neg = f[zin.real < 0]; band = f <= FMAX*1e6; m = loop_margins(f[band], zs[band], zin[band]); mh = loop_margins(f[~band], zs[~band], zin[~band])
    gin, gs = (1/zin).real, (1/zs).real; gsum = gin + gs; q = int(np.argmin(gsum[band])); gk = int(np.argmin(gin[band]))
    return dict(case=name, transistor=xn, source=src, load=load if isinstance(load, str) else "mixed", re_zin_min_ohm=float(zin.real[k]), f_re_zin_min_MHz=float(f[k]/1e6), re_zs_there_ohm=float(zs.real[k]),
                negative_from_MHz=float(neg.min()/1e6) if len(neg) else None, negative_to_MHz=float(neg.max()/1e6) if len(neg) else None, re_sum_min_ohm=float(tot[j]), f_re_sum_min_MHz=float(f[j]/1e6),
                g_in_min_mS=float(gin[band][gk]*1e3), f_g_in_min_MHz=float(f[band][gk]/1e6), g_source_there_mS=float(gs[band][gk]*1e3), g_sum_min_mS=float(gsum[band][q]*1e3), f_g_sum_min_MHz=float(f[band][q]/1e6),
                above_fmax=dict(min_dist=mh['min_dist'], f_min_dist_MHz=mh['f_min_dist_MHz'], phase_margins_deg=mh['phase_margins_deg']), **m)
def part_loop(ex):
    """The base loop of each follower: where the input resistance looking into the base is negative, and whether the resistance of the stopper and source always exceeds it (then the loop cannot oscillate whatever reactance it sees).
    Loop ratio L = Zin/Zs: crossings of the negative real axis give gain margins, of the unit circle phase margins."""
    rows = []
    for xn in ("XQ1", "XQ2", "XQP1", "XQP8"):
        for s, l in (("50", "50"), ("1 uH", "open"), ("open", "100 pF"), ("50", "3 m open coax"), ("short", "short"), ("100 pF", "1 m coax into 1 k || 20 pF")): rows.append((f"{s} source, outputs {l}", P_(dict(), **E3()), s, l, xn))
        for vn in ("slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2", "fast: TF x 0.7"): rows.append((f"model {vn.split(':')[0]}; open source, outputs 100 pF", P_(dict(), **E3(vn)), "open", "100 pF", xn))
        rows.append(("T1 leakage 120 nH; 50 ohm", P_(dict(), **E3(LLEAK=120e-9)), "50", "50", xn)); rows.append(("leads 12 nH, tracks doubled; open source, outputs 100 pF", P_(dict(), **E3(PAR2=dict(lead=12e-9, lead_v=15e-9), TRK={k: (v if isinstance(v, str) else 2*v) for k, v in board3()['TRK'].items()})), "open", "100 pF", xn))
    R = list(ex.map(_bl, rows)); save("loop", R)
    for r in R: print(r if 'error' in r else f"{r['transistor']:5s} {r['case'][:56]:56s} G(in) min {r['g_in_min_mS']:7.3f} mS at {r['f_g_in_min_MHz']:5.0f} MHz (source there {r['g_source_there_mS']:6.2f}) | G sum min {r['g_sum_min_mS']:7.3f} mS at {r['f_g_sum_min_MHz']:5.0f} | below 1.5 GHz: min |1+L| {r['min_dist']:.2f} at {r['f_min_dist_MHz']:.0f}, PM {[(round(a), round(b)) for a, b in r['phase_margins_deg']][:3]} | above: {r['above_fmax']['min_dist']:.2f}", flush=True)


TRN_ALL = ["p1", "e1", "b1", "e2q", "b2q", "e1q", "b1q", "ta1", "e8", "s"]
def _ring(t, v, t0, t1):
    """Peak-to-peak of v between t0 and t1 (ns) after a cubic trend is removed: what is left is ringing faster than about 1/(t1 - t0)."""
    m = (t >= t0) & (t <= t1)
    if m.sum() < 8: return 0.0
    x = (t[m] - t0)/(t1 - t0); y = v[m]; return float(np.ptp(y - np.polyval(np.polyfit(x, y, 3), x)))
def _tr(a):
    name, P, src, load, stim, t_end, wins = a          # wins: (early0, early1, late0, late1) in ns
    P = dict(P, LUMPED=0 if P.get('IDEAL') else 1); net = terminated(P, src if src else "open", load)
    if not src: net = re.sub(r"^RS in 0 1e7\n", "", net, flags=re.M)
    if callable(stim): net = stim(net)
    else: net += stim
    TRN = [n for n in TRN_ALL if n != "e8" or P['N'] >= 8]; fn = f"/tmp/tr3_{os.getpid()}.txt"; vec = " ".join(f"v({n})" for n in TRN); err = None
    for opt, step in P.get('SOLVERS') or ((".options reltol=1e-4 method=gear maxord=2", "10p"), (".options reltol=1e-4 method=gear maxord=2 cshunt=1e-15", "10p"), (".options reltol=1e-3 method=gear maxord=2 cshunt=1e-14", "5p")):
        try: run(net + f"{opt}\n.save {vec}\n.control\ntran {step} {t_end}n 0 {step}\nlinearize {vec}\nset wr_singlescale\nwrdata {fn} {vec}\n.endc\n.end\n"); err = None; break      # .save: keep only the watched nodes in memory (the full circuit at 10 ps steps is several gigabytes otherwise)
        except Exception as e: err = str(e)[-160:]
    if err: return dict(case=name, error=err)
    d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]*1e9; e0, e1, l0, l1 = wins; early = {n: _ring(t, d[:, k], e0, e1) for k, n in enumerate(TRN, 1)}; late = {n: _ring(t, d[:, k], l0, l1) for k, n in enumerate(TRN, 1)}
    w = max(late, key=late.get); k = TRN.index(w) + 1; m = (t >= l0) & (t <= l1); y = d[m, k]; y = y - np.polyval(np.polyfit(t[m], y, 3), t[m]); sp = abs(np.fft.rfft(y*np.hanning(len(y)))); fr = np.fft.rfftfreq(len(y), (t[1] - t[0])*1e-9)
    return dict(case=name, solver=opt.replace(".options ", "") + ", step " + step, early_pp_mV=float(max(early.values())*1e3), late_pp_mV=float(late[w]*1e3), late_node=w, late_over_early=float(late[w]/max(max(early.values()), 1e-12)),
                late_f_MHz=float(fr[np.argmax(sp[1:]) + 1]/1e6), growing=bool(late[w] > 1.0e-3 and late[w] > 0.5*max(early.values())), early_window_ns=(e0, e1), late_window_ns=(l0, l1))
def _burst(pdbm, f, t_on_ns):
    vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2
    return f"BSRC srcb 0 V = (time < {t_on_ns}n) ? {vpk}*sin(6.283185307*{f}*time) : 0\nRS srcb in 50\n"
def _ramp_up(net): assert net.count("VCC vreg 0 12\n") == 1; return net.replace("VCC vreg 0 12\n", "VCC vreg 0 PWL(0 0 1n 0 201n 12)\n")
def _ramp_dn(net): assert net.count("VCC vreg 0 12\n") == 1; return net.replace("VCC vreg 0 12\n", "VCC vreg 0 PWL(0 12 100n 12 300n 0)\n")
def _mute(net): return net + ".model SWM SW(VT=0.5 VH=0.05 RON=0.05 ROFF=1e9)\nSMUTE srcm in ctl 0 SWM\nVCTL ctl 0 PULSE(1 0 150n 1n 1n 300n 2000n)\nRSM srcm 0 50\nCK7 srcm in 0.5p\n"
def _mute_kick(net): return _mute(net) + "IK 0 ta1 PULSE(0 20m 460n 0.1n 0.1n 0.5n 1)\n"
def part_tran(ex):
    """Transient checks on the E.3 circuit as routed. In every row the ringing left late in the run (cubic trend removed) is compared with the ringing just after the stimulus.
    'growing' = more than 1 mV left and more than half the early ringing. The supply ramps are artificial (200 ns): they are a violent disturbance, not a model of power-up."""
    E = lambda **k: P_(dict(), **E3(**k)); K = lambda node, ma: f"IK 0 {node} PULSE(0 {ma}m 2n 0.1n 0.1n 0.5n 1)\n"; W = (4, 24, 220, 300)
    rows = [("no excitation, 50 ohm everywhere", E(), "50", "50", "", 300, (4, 24, 220, 300)), ("no excitation, source 1 uH, outputs open", E(), "1 uH", "open", "", 300, W), ("no excitation, source open, outputs 100 pF", E(), "open", "100 pF", "", 300, W)]
    for s, l in (("50", "50"), ("1 uH", "open"), ("open", "100 pF"), ("50", "3 m open coax"), ("short", "short"), ("100 pF", "1 m coax into 1 k || 20 pF"), ("5 m coax, open", "10 m coax, shorted")):
        rows.append((f"kick 20 mA into the bus; source {s}, outputs {l}", E(), s, l, K("ta1", 20), 300, W))
    rows += [("kick 5 mA into Q1's base feed", E(), "1 uH", "open", K("b1c", 5), 300, W), ("kick 20 mA into port 1's emitter", E(), "50", {1: "open"}, K("e1", 20), 300, W), ("kick 20 mA into the driver collector rail", E(), "50", "50", K("vcd", 20), 300, W),
             ("kick into the bus, two outputs fitted, open", E(N=2), "1 uH", "open", K("ta1", 20), 300, W), ("kick into the bus, slow and capacitive transistors", P_(dict(), **E3("slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2")), "1 uH", "open", K("ta1", 20), 300, W),
             ("kick into the bus, fast transistors", P_(dict(), **E3("fast: TF x 0.7")), "open", "100 pF", K("ta1", 20), 300, W), ("kick into the bus, T1 leakage 120 nH", E(LLEAK=120e-9), "50", "50", K("ta1", 20), 300, W),
             ("kick into the bus, leads 12 nH and tracks doubled", E(PAR2=dict(lead=12e-9, lead_v=15e-9), TRK={k: (v if isinstance(v, str) else 2*v) for k, v in board3()['TRK'].items()}), "open", "100 pF", K("ta1", 20), 300, W),
             ("kick into the bus, -10 C", E(TEMP=-10), "1 uH", "open", K("ta1", 20), 300, W), ("kick into the bus, 60 C, 12.6 V", E(TEMP=60, VCC=12.6), "1 uH", "open", K("ta1", 20), 300, W),
             ("overdrive: +20 dBm at 7 MHz for 1 us, then off", E(), None, "50", _burst(20, 7e6, 1000), 1400, (1004, 1024, 1300, 1400)), ("overdrive: +20 dBm at 28 MHz for 1 us, then off, outputs open", E(), None, "open", _burst(20, 28e6, 1000), 1400, (1004, 1024, 1300, 1400)),
             ("overdrive: +16 dBm at 1.8 MHz for 2 us, then off", E(), None, "50", _burst(16, 1.8e6, 2000), 2400, (2004, 2024, 2300, 2400)),
             ("antenna (50 ohm) disconnected for 300 ns and reconnected, as MUTE does; then a kick into the bus", E(), None, "50", _mute_kick, 900, (462, 482, 800, 900)),
             ("supply ramped 0 to 12 V in 200 ns from a dead start", E(), "50", "50", _ramp_up, 1200, (205, 225, 1100, 1200)), ("supply ramped 12 V to 0 in 200 ns", E(), "50", "50", _ramp_dn, 800, (100, 300, 700, 800))]
    R = list(ex.map(_tr, rows)); save("tran", R)
    for r in R: print(r if 'error' in r else f"{'GROWING ' if r['growing'] else 'decays  '}{r['case'][:74]:74s} early {r['early_pp_mV']:9.3f} mV, late {r['late_pp_mV']:9.4f} mV ({r['late_node']}, {r['late_f_MHz']:.0f} MHz), ratio {r['late_over_early']:.2e}", flush=True)

# ---------------------------------------------------------------- the stability matrix for the E.3 circuit as routed
MATP = ["b1q", "e1q", "b2q", "e2q", "ta1", "b1", "e1", "b8", "e8", "vcd", "e2k", "s"]
FMAX = 1500.0      # MHz. Above this the 2222A die has no power gain (fT 300 to 650 MHz, fmax estimated under 1 GHz): modes up there are passive lead and track resonances
def summary(r):
    """Per row: right-half-plane poles, the least-damped pole below FMAX and above it, and the nodes that failed."""
    if 'error' in r: return dict(case=r['case'], source=r['source'], load=r['load'], error=r['error'])
    lo = [(-s, f, n) for n, v in r['nodes'].items() for f, s in v.get('poles', []) if 20 < f <= FMAX]; hi = [(-s, f, n) for n, v in r['nodes'].items() for f, s in v.get('poles', []) if f > FMAX]
    amp = [q for q in lo if q[1] > 100]                # above the input filters' own poles (the low-pass band edge is near 58 MHz)
    return dict(case=r['case'], source=r['source'], load=r['load'], rhp=r['unstable'], rhp_modes=r['rhp_modes'], rhp_unconfirmed=r['unconfirmed'], least_below_fmax=min(lo) if lo else None, least_100_to_fmax=min(amp) if amp else None, least_above_fmax=min(hi) if hi else None, errors=r['errors'],
                fit_err=max([v.get('worst_fit_err', 0) for v in r['nodes'].values()], default=0))
def matrix_rows():
    R = []; E = lambda **k: P_(dict(), **E3(**dict(dict(PROBES=MATP), **k)))
    for s in SOURCES:
        for l in LOADS: R.append(("T", f"all outputs on: {l}; source: {s}", E(), s, l))
    for nm, ld in (("OUT 1 open, the rest 50 ohm", {1: "open"}), ("OUT 1 shorted", {1: "short"}), ("OUT 1 on 100 pF", {1: "100 pF"}), ("OUT 1 on 3 m of open coax", {1: "3 m open coax"}), ("OUT 8 on 3 m of open coax, OUT 1 shorted", {8: "3 m open coax", 1: "short"}),
                   ("outputs alternately open and shorted", {i: ("open" if i % 2 else "short") for i in range(1, 9)}), ("outputs alternately 100 pF and 10 m shorted coax", {i: ("100 pF" if i % 2 else "10 m coax, shorted") for i in range(1, 9)})): R.append(("M", nm, E(), "50", ld))
    for n in (1, 2, 4): R.append(("N", f"{n} output stage{'s' if n > 1 else ''} fitted", E(N=n, PROBES=[p for p in MATP if p not in ("b8", "e8")]), "50", "50")); R.append(("N", f"{n} fitted, outputs open, source 1 uH", E(N=n, PROBES=[p for p in MATP if p not in ("b8", "e8")]), "1 uH", "open"))
    for att in (0, 1):
        for bsf in (0, 1):
            for hpf in (0, 1):
                fe = dict(att=att, bsf=bsf, hpf=hpf); nm = ("pad " if att else "") + ("AM reject " if bsf else "") + ("HPF" if hpf else "") or "all out"
                if att or bsf or hpf: R.append(("F", f"front end: {nm}", P_(fe, **E3(PROBES=MATP)), "50", "50")); R.append(("F", f"front end: {nm}; source open, outputs 100 pF", P_(fe, **E3(PROBES=MATP)), "open", "100 pF"))
    for v in (11.4, 12.6, 10.5, 9.0, 7.0, 5.0): R.append(("V", f"rail {v} V", E(VCC=v), "50", "50"))
    for t in (-10, 60): R.append(("V", f"{t} C", E(TEMP=t), "50", "50")); R.append(("V", f"{t} C, outputs open, source 1 uH", E(TEMP=t), "1 uH", "open"))
    R.append(("V", "60 C and 12.6 V", E(TEMP=60, VCC=12.6), "50", "50")); R.append(("V", "-10 C and 11.4 V", E(TEMP=-10, VCC=11.4), "50", "50"))
    for vn in VARIANTS:
        if VARIANTS[vn]: R.append(("X", f"transistor model: {vn}", P_(dict(), **E3(vn, PROBES=MATP)), "50", "50")); R.append(("X", f"transistor model: {vn}; source 1 uH, outputs open", P_(dict(), **E3(vn, PROBES=MATP)), "1 uH", "open"))
    b = board3(); T2 = {k: (v if isinstance(v, str) else 2*v) for k, v in b['TRK'].items()}; P2 = {k: 2*v for k, v in b['PAR2'].items()}; Th = {k: (v if isinstance(v, str) else 0.5*v) for k, v in b['TRK'].items()}
    S = [("axial lead inductance 3 nH", dict(PAR2=dict(lead=3e-9, lead_v=5e-9))), ("axial lead inductance 12 nH", dict(PAR2=dict(lead=12e-9, lead_v=15e-9))), ("tracks 0.25 mm wide (more inductance)", dict(PAR2=dict(w=0.25))), ("tracks 0.8 mm wide (less inductance)", dict(PAR2=dict(w=0.8))),
         ("FR-4 permittivity 4.2", dict(PAR2=dict(er=4.2))), ("FR-4 permittivity 4.8", dict(PAR2=dict(er=4.8))), ("board 1.5 mm thick", dict(PAR2=dict(h=1.5))), ("no track or dielectric loss", dict(PAR2=dict(lossy=False))),
         ("losses evaluated at 100 MHz", dict(PAR2=dict(fref=100e6))), ("losses evaluated at 1 GHz", dict(PAR2=dict(fref=1e9))), ("loss tangent 0.01", dict(PAR2=dict(tand=0.01))), ("loss tangent 0.03", dict(PAR2=dict(tand=0.03))),
         ("no capacitance across resistor bodies", dict(PAR2=dict(c_res=0.0))), ("0.5 pF across resistor bodies", dict(PAR2=dict(c_res=0.5e-12))), ("decoupling capacitors 0.5 nH, 0.01 ohm", dict(PAR2=dict(cap_esl=0.5e-9, cap_esr=0.01))),
         ("decoupling capacitors 3 nH, 0.2 ohm", dict(PAR2=dict(cap_esl=3e-9, cap_esr=0.2))), ("0.2 pF between each base track and its emitter track", dict(PAR2=dict(cm_be=0.2e-12))), ("0.5 pF between each base track and its emitter track", dict(PAR2=dict(cm_be=0.5e-12))),
         ("driver track lengths doubled", dict(TRK=T2)), ("driver track lengths halved", dict(TRK=Th)), ("port track lengths doubled", dict(PAR2=P2)), ("all track lengths doubled, leads 12 nH", dict(TRK=T2, PAR2=dict(P2, lead=12e-9, lead_v=15e-9))),
         ("T1 leakage 15 nH", dict(LLEAK=15e-9)), ("T1 leakage 60 nH", dict(LLEAK=60e-9)), ("T1 leakage 120 nH", dict(LLEAK=120e-9)), ("T1 leakage 200 nH", dict(LLEAK=200e-9)), ("T1 winding capacitances doubled", dict(CTX=2)), ("T1 winding capacitances halved", dict(CTX=0.5)),
         ("diodes D26, D27 1 pF", dict(CJO='1p')), ("diodes D26, D27 2 pF", dict(CJO='2p')), ("diodes D26, D27 8 pF", dict(CJO='8p')), ("D26, D27 not fitted", dict(NODBE=1)), ("D28 not fitted", dict(NOBAKER=1)),
         ("R56 (damper) 10 ohm", dict(RCF4=10)), ("R56 47 ohm", dict(RCF4=47)), ("R56 shorted, T1 leakage 30 nH", dict(RCF4=1e-3)), ("R56 shorted, T1 leakage 120 nH", dict(RCF4=1e-3, LLEAK=120e-9)),
         ("R4 47 ohm", dict(RS1=47)), ("R4 100 ohm", dict(RS1=100)), ("R6 15 ohm", dict(RS2=15)), ("R6 33 ohm", dict(RS2=33)), ("port stoppers 100 ohm (the value E.3 started with)", dict(RI=100)), ("port stoppers 150 ohm", dict(RI=150)), ("port stoppers 180 ohm", dict(RI=180)), ("port stoppers 330 ohm", dict(RI=330)),
         ("bus resistors 1 ohm", dict(RBUS=1.0)), ("bus resistors 4.7 ohm", dict(RBUS=4.7)), ("R1 200 ohm", dict(RT=200)), ("R1 240 ohm", dict(RT=240))]
    for nm, u in S: R.append(("S", nm, E(**u), "50", "50"))
    for nm, u in S[:4] + S[18:22] + S[22:26] + S[28:31]: R.append(("S", nm + "; source 1 uH, outputs open", E(**u), "1 uH", "open"))
    rng = np.random.default_rng(20261215); vn = list(VARIANTS); srcs = list(SOURCES); lds = list(LOADS)
    for k in range(30):
        sc = dict(TF=float(rng.uniform(0.7, 1.5)), CJC=float(rng.uniform(0.8, 2.5)), CJE=float(rng.uniform(0.8, 1.2)), BF=float(rng.uniform(0.45, 1.35)), RB=float(rng.uniform(0.5, 3.0)))
        u = dict(Q='QPXTV', XLIB=variant('QPXTV', **sc), LLEAK=float(rng.uniform(15e-9, 90e-9)), MCSEED=1000 + k, VCC=float(rng.uniform(11.4, 12.6)), TEMP=float(rng.uniform(-10, 60)), CJO=f"{rng.uniform(1, 6):.2f}p",
                 PAR2=dict(lead=float(rng.uniform(3e-9, 12e-9)), lead_v=float(rng.uniform(5e-9, 15e-9)), er=float(rng.uniform(4.2, 4.8)), c_res=float(rng.uniform(0, 0.5e-12)), cap_esl=float(rng.uniform(0.5e-9, 3e-9))))
        s = srcs[int(rng.integers(len(srcs)))]; ld = {i: lds[int(rng.integers(len(lds)))] for i in range(1, 9)}
        R.append(("R", f"random case {k + 1}: tolerances, model, parasitics, rail, temperature, source {s}, a different load on every output", E(**u), s, ld))
    return R
def _mrow(a):
    g, name, P, s, l = a; r = _zs((name, P, s, l)); out = summary(r); out['group'] = g; return out
def part_matrix(ex):
    rows = matrix_rows(); only = os.environ.get("GROUPS")
    if only: rows = [x for x in rows if x[0] in only]
    R = list(ex.map(_mrow, rows)); old = [] if not only or not os.path.exists(os.path.join(HERE, "results_e3_matrix.json")) else [x for x in load("matrix") if x.get('group') not in only]
    save("matrix", old + R); bad = [x for x in R if x.get('rhp') or x.get('error') or x.get('errors')]; print("rows with unconfirmed right-half-plane candidates:", sum(1 for x in R if x.get('rhp_unconfirmed') and not x.get('rhp')))
    for g in sorted(set(x['group'] for x in R)):
        G = [x for x in R if x['group'] == g and 'error' not in x]; lo = min((x['least_100_to_fmax'] for x in G if x['least_100_to_fmax']), default=None); lf = min((x['least_below_fmax'] for x in G if x['least_below_fmax']), default=None)
        print(f"group {g}: {len(G)} rows, RHP in {sum(1 for x in G if x['rhp'])}, least-damped 100 MHz to {FMAX:.0f} MHz: {lo and (round(lo[0], 3), round(lo[1]), lo[2])}, below that band too: {lf and (round(lf[0], 3), round(lf[1]), lf[2])}", flush=True)
    for x in bad: print("PROBLEM:", {k: v for k, v in x.items() if k in ("case", "source", "rhp_modes", "error", "errors")})


# ---------------------------------------------------------------- recorded versions of the investigations behind sections 4 to 6 of the document
def _pz(a):
    """One pole identification on an edited netlist. a = (label, P, src, load, probes, [(old, new) text edits]); returns the confirmed poles between 20 MHz and 1.5 GHz with damping under 0.4 and any right-half-plane pole."""
    label, P, src, load, probes, edits = a
    try:
        net = terminated(P, src, load)
        for o, n in edits:
            if o is None: net += n; continue
            net, k = re.subn(o, n, net, flags=re.M)
            if k < 1: return dict(case=label, error="edit not applied: " + o)
        Z = pzscan(net, probes)
    except Exception as e: return dict(case=label, error=str(e)[-160:])
    modes = sorted(set((round(f), round(-s, 3)) for v in Z['nodes'].values() for f, s in v.get('poles', []) if 20 < f < 1500 and -0.4 < s <= 1e-4))
    return dict(case=label, modes=modes, rhp=[(m['f_MHz'], m['sigma_over_w'], len(m['nodes'])) for m in Z['rhp_modes']], unconfirmed=[(n, f, s) for n, f, s in Z['rhp_unconfirmed']], errors=Z['errors'])
def near(r, lo, hi):
    """Least-damped confirmed mode of a _pz row between lo and hi MHz: (zeta, f) or None."""
    m = [(z, f) for f, z in r.get('modes', []) if lo <= f <= hi]; return min(m) if m else None
def part_selftest(ex):
    """The identification method against circuits whose poles are known analytically, and against the three E.2 cases whose transient behaviour is on record."""
    T = [("parallel RLC, +2 kohm: 503 MHz, zeta 0.0158", "L1 n 0 20n\nC1 n 0 5p\nR1 n 0 2000\n", ["n"]), ("parallel RLC, -2 kohm: 503 MHz, growing, sigma/w 0.0158", "L1 n 0 20n\nC1 n 0 5p\nR1 n 0 -2000\n", ["n"]),
         ("parallel RLC, zeta 0.005", "L1 n 0 20n\nC1 n 0 5p\nR1 n 0 6325\n", ["n"]), ("two coupled tanks, the second with negative resistance (951 MHz, sigma/w 0.008), probed at the first only", "L1 n 0 20n\nC1 n 0 5p\nR1 n 0 500\nCC n m 0.5p\nL2 m 0 8n\nC2 m 0 3p\nR2 m 0 -3000\n", ["n"]),
         ("the same, probed at both", "L1 n 0 20n\nC1 n 0 5p\nR1 n 0 500\nCC n m 0.5p\nL2 m 0 8n\nC2 m 0 3p\nR2 m 0 -3000\n", ["n", "m"]), ("passive 7-element low-pass between 50 ohm terminations", "RS n 0 50\nC1 n 0 82p\nL1 n a 330n\nC2 a 0 150p\nL2 a b 330n\nC3 b 0 82p\nRL b 0 50\n", ["n"]),
         ("passive: 200 ohm, 5 pF and 10 m of shorted lossless coax", "R1 n 0 200\nT1 n 0 e 0 Z0=50 TD=50n\nR2 e 0 0.01\nC1 n 0 5p\n", ["n"])]
    R = []
    for name, net, pr in T:
        Z = pzscan("* st\n" + net, pr, f0=1e7, f1=6e9); R.append(dict(case=name, poles={k: [(round(f, 1), round(s, 4)) for f, s in v['poles']][:6] for k, v in Z['nodes'].items()}, rhp=[(round(m['f_MHz'], 1), round(m['sigma_over_w'], 4)) for m in Z['rhp_modes']], unconfirmed=len(Z['rhp_unconfirmed'])))
    B = board("E2"); L0 = dict(lossy=False, c_res=0, cap_esl=1e-12, cap_esr=1e-6, port_b=0.05, port_e_ro=0.05, port_e_sink=0.05, port_c=0.05, drv_c1=0.05, drv_c2=0.05, er=4.36, h=1.6); pr = ["b1q", "e1q", "b2q", "e2q", "ta1"]
    rows = [("E.2 circuit, no track model, D26 and D27 fitted. E.2 transient: decays", PE2(dict(), PAR2=L0), "50", "50", pr, []), ("E.2 circuit, E.2 track model, D26 and D27 fitted. E.2 transient: oscillates near 600 MHz, and near 733 MHz from rest", PE2(dict(), PAR2=L0, **B), "50", "50", pr, []),
            ("E.2 circuit, E.2 track model, D26 and D27 out. E.2 transient: decays, ringing near 750 MHz with a time constant of about 15 ns (zeta about 0.014)", PE2(dict(), PAR2=L0, NODBE=1, **B), "50", "50", pr, [])]
    R2 = list(ex.map(_pz, rows)); save("selftest", dict(known=R, e2=R2))
    for r in R: print(r)
    for r in R2: print(r['case'][:70], "| RHP", [(round(f), round(s, 3), n) for f, s, n in r.get('rhp', [])], "| lightly damped", [m for m in r.get('modes', []) if m[1] < 0.05])
def part_mech(ex):
    """Which parasitic makes the BFQ19S driver unstable. Infineon model, E.2 circuit values and E.2 routed lengths; one group of parasitics added at a time to the E.2 lossless driver-track model."""
    B = board("E2"); L0 = dict(lossy=False, c_res=0, cap_esl=1e-12, cap_esr=1e-6, port_b=0.05, port_e_ro=0.05, port_e_sink=0.05, port_c=0.05, drv_c1=0.05, drv_c2=0.05); pr = ["b1q", "e1q", "b2q", "e2q", "vcd", "ta1"]; rows = []
    for dn, d in (("D26, D27 out", dict(NODBE=1)), ("D26, D27 fitted", {})):
        for nm, par in (("driver tracks only, lossless (the E.2 model)", L0), ("+ collector tracks of Q1 and Q2 (9 mm each)", dict(L0, drv_c1=9.0, drv_c2=9.0)), ("+ decoupling capacitor inductance and resistance (1.5 nH, 0.05 ohm)", dict(L0, cap_esl=1.5e-9, cap_esr=0.05)),
                        ("+ collector tracks and decoupler inductance together", dict(L0, drv_c1=9.0, drv_c2=9.0, cap_esl=1.5e-9, cap_esr=0.05)), ("+ 0.25 pF across each stopper body", dict(L0, c_res=0.25e-12)), ("+ port tracks and leads", dict(L0, port_b=3.0, port_e_ro=6.0, port_e_sink=8.0, port_c=5.0)),
                        ("+ track and dielectric loss only", dict(L0, lossy=True)), ("everything (the E.3 model)", {})):
            rows.append((f"BFQ19S (Infineon model), {dn}: {nm}", PE2(dict(), Q='QBFQ19M', PAR2=par, **B, **d), "50", "50", pr, []))
    rows.append(("PXT2222A in the E.2 circuit and layout, D26, D27 fitted: everything (the E.3 model)", PE2(dict(), Q='QPXT2222A', **B), "50", "50", pr, []))
    R = list(ex.map(_pz, rows)); save("mech", R)
    for r in R: print(f"{r['case'][:104]:104s} RHP {[(round(f), round(s, 3), n) for f, s, n in r.get('rhp', [])]} least-damped 300 MHz to 1.5 GHz {near(r, 300, 1500)}", r.get('error', ''), flush=True)
def part_damp(ex):
    """The T1-leakage mode and the diode-loop mode of the E.3 circuit as routed: what each candidate remedy does. Every row is the final circuit with one thing changed."""
    pr = ["b1q", "e1q", "b2q", "s"]; E = lambda **k: P_(dict(), **E3(**k)); rows = []
    for ll in (15, 30, 60, 120, 200):
        for r56 in (1e-3, 10, 22, 47): rows.append((f"leak {ll} nH | R56 {r56 if r56 > 1 else 0:g} ohm | R4 68", E(LLEAK=ll*1e-9, RCF4=r56), "50", "50", pr, []))
        for r4 in (33, 100, 150): rows.append((f"leak {ll} nH | R56 0 ohm | R4 {r4}", E(LLEAK=ll*1e-9, RCF4=1e-3, RS1=r4), "50", "50", pr, []))
    for ll in (30, 120):
        b = f"leak {ll} nH, R56 shorted: "; k = dict(LLEAK=ll*1e-9, RCF4=1e-3)
        rows += [(b + "Q1 removed (passive network alone)", E(**k), "50", "50", ["b1q", "s", "tp"], [(r"^XQ1 .*$", "* Q1 removed")]), (b + "150 ohm + 10 pF across T1 secondary", E(**k), "50", "50", pr, [(None, "RSN s snb 150\nCSN snb 0 10p\n")]),
                 (b + "68 ohm + 15 pF across T1 secondary", E(**k), "50", "50", pr, [(None, "RSN s snb 68\nCSN snb 0 15p\n")]), (b + "47 ohm in Q1's collector", E(**k), "50", "50", pr, [(r"^XQ1 vcq1 ", "RCQ1 vcq1 vcq1r 47\nXQ1 vcq1r ")]),
                 (b + "4.7 ohm in series with T1 primary, ahead of C7", E(**k), "50", "50", pr, [(r"^RF3 fx3 tp 1.0$", "RF3 fx3 tp 5.7")]), (b + "R5 150 ohm (Q1 at 35 mA)", E(REQ1=150, **k), "50", "50", pr, []),
                 (b + "R1 150 ohm", E(RT=150, **k), "50", "50", pr, []), (b + "R6 47 ohm", E(RS2=47, **k), "50", "50", pr, []), (b + "T1 winding capacitances removed", E(**k), "50", "50", pr, [(r"^CT1 .*$", ""), (r"^CT2 .*$", "")])]
    pd = ["b1q", "e1q", "b2q", "e2q"]
    rows += [("diode loop: as built (cathodes on the far side of the stoppers)", E(), "50", "50", pd, []), ("diode loop: cathodes on the base side of the stoppers", E(TRK=dict(diodes='inside')), "50", "50", pd, []),
             ("diode loop: cathodes on the base side, 10 ohm in series with each diode", E(TRK=dict(diodes='inside'), RDS=10), "50", "50", pd, []), ("diode loop: cathodes on the base side, 22 ohm in series", E(TRK=dict(diodes='inside'), RDS=22), "50", "50", pd, []),
             ("diode loop: as built, diodes of 8 pF", E(CJO='8p'), "50", "50", pd, []), ("diode loop: as built, diodes of 1 pF", E(CJO='1p'), "50", "50", pd, []), ("diode loop: diodes out", E(NODBE=1), "50", "50", pd, []), ("diode loop: as built, leads 12 nH", E(PAR2=dict(lead=12e-9, lead_v=15e-9)), "50", "50", pd, []),
             ("source open: as built", E(), "open", "50", ["b1q", "s", "e1q"], []), ("source open: Q1 removed (passive network alone)", E(), "open", "50", ["b1q", "s", "tp"], [(r"^XQ1 .*$", "* Q1 removed")]),
             ("source 1 uH: as built", E(), "1 uH", "50", ["b1q", "s", "e1q"], []), ("source 1 uH: Q1 removed (passive network alone)", E(), "1 uH", "50", ["b1q", "s", "tp"], [(r"^XQ1 .*$", "* Q1 removed")]),
             ("source 50 ohm: as built", E(), "50", "50", ["b1q", "s", "e1q"], []), ("source 50 ohm: Q1 removed (passive network alone)", E(), "50", "50", ["b1q", "s", "tp"], [(r"^XQ1 .*$", "* Q1 removed")]),
             ("sink mode: as built", E(), "50", "50", ["e2k", "e2q", "sbd"], []), ("sink mode: D28 not fitted", E(NOBAKER=1), "50", "50", ["e2k", "e2q", "sbd"], []), ("sink mode: Q3 removed", E(), "50", "50", ["e2k", "e2q"], [(r"^QSD .*$", "RQSD e2k 0 120")])]
    R = list(ex.map(_pz, rows)); save("damp", R)
    for r in R: print(f"{r['case'][:76]:76s} modes 50-400 MHz {[m for m in r.get('modes', []) if 50 < m[0] < 400 and m[1] < 0.3]} | 400-1500 {[m for m in r.get('modes', []) if m[0] >= 400 and m[1] < 0.15]} RHP {[(round(f), round(s, 3), n) for f, s, n in r.get('rhp', [])]}", r.get('error', ''), flush=True)

def part_verify(ex):
    """Ground truth for the matrix: every row in which either fit reported a right-half-plane pole is run as a transient with kicks into the bus, Q1's base feed and port 1's emitter.
    A real right-half-plane pole grows; a fitting artefact leaves a decaying response. In the transient the coax lines are lossy lumped ladders (see ladder()): ngspice's ideal
    lossless line is very slow in transient analysis and, in the one such case that was run to the end, gave a growing response that the lumped-line run does not show."""
    M = load("matrix"); iscoax = lambda x: "coax" in json.dumps([x['source'], x['load']]); F = [x for x in M if x.get('rhp_modes') or x.get('rhp_unconfirmed')]; by = {x['case']: x for x in M}; want = {x['case'] for x in F}
    K = "IK1 0 ta1 PULSE(0 20m 2n 0.1n 0.1n 0.5n 1)\nIK2 0 b1c PULSE(0 5m 4n 0.1n 0.1n 0.5n 1)\nIK3 0 e1 PULSE(0 20m 6n 0.1n 0.1n 0.5n 1)\n"
    R = list(ex.map(_tr, [(name, P, s, l, K, 600, (8, 28, 500, 600)) for g, name, P, s, l in matrix_rows() if name in want]))
    for q in R: q['pole_fit'] = dict(confirmed=by[q['case']].get('rhp_modes'), unconfirmed=by[q['case']].get('rhp_unconfirmed')); q['coax'] = iscoax(by[q['case']])
    save("verify", dict(rows=R, not_run=[], flagged=len(F)))
    print(len(R), "rows verified;", sum(1 for q in R if q.get('growing')), "growing;", sum(1 for q in R if 'error' in q), "failed to run")
    for q in R:
        if 'error' in q or q['growing']: print("PROBLEM", q)
    print("largest late/early ratio:", max((q['late_over_early'], q['case']) for q in R if 'error' not in q))

def part_ideal(ex):
    """The one case in which an ideal-line transient grew during this work (open-ended lossless cable on every output and on the antenna jack), run again on the final circuit three ways:
    ngspice's ideal lossless line with two integration methods, and the lossy lumped ladder used everywhere else. 300 ns; kicks as in part "verify"."""
    K = "IK1 0 ta1 PULSE(0 20m 2n 0.1n 0.1n 0.5n 1)\nIK2 0 b1c PULSE(0 5m 4n 0.1n 0.1n 0.5n 1)\nIK3 0 e1 PULSE(0 20m 6n 0.1n 0.1n 0.5n 1)\n"; E = lambda **k: P_(dict(), **E3(**k)); s, l = "5 m coax, open", "3 m open coax"; w = (8, 28, 250, 300)
    rows = [("ideal lossless lines, Gear order 2, 10 ps", E(IDEAL=1, SOLVERS=((".options reltol=1e-4 method=gear maxord=2", "10p"),)), s, l, K, 300, w), ("ideal lossless lines, trapezoidal, 5 ps", E(IDEAL=1, SOLVERS=((".options reltol=1e-4 method=trap", "5p"),)), s, l, K, 300, w),
            ("lossy lumped ladders (as in every other transient), Gear order 2, 10 ps", E(), s, l, K, 300, w), ("ideal lossless lines, port stoppers 100 ohm (the circuit in which the growth was first seen), Gear order 2, 10 ps", E(IDEAL=1, RI=100, SOLVERS=((".options reltol=1e-4 method=gear maxord=2", "10p"),)), s, l, K, 300, w)]
    R = list(ex.map(_tr, rows)); save("ideal", R)
    for q in R: print(q if 'error' in q else f"{'GROWS ' if q['growing'] else 'decays'} {q['case'][:90]:90s} early {q['early_pp_mV']:8.2f} mV late {q['late_pp_mV']:9.3f} mV at {q['late_node']} ({q['late_f_MHz']:.0f} MHz) ratio {q['late_over_early']:.2e}", flush=True)

# ---------------------------------------------------------------- stability against ANY passive terminations on all nine jacks (scaled small-gain test)
def smatrix(P, f0=1e5, f1=6e9, ppd=40):
    """Scattering matrix of the nine jacks (antenna, OUT 1..8) referred to 50 ohm, from nine AC sweeps of the E.3 netlist."""
    N = P['N']; ports = ["in"] + [f"p{i}" for i in range(1, N + 1)]; core = "* smat\n" + e3net(P); S = None
    for k, pk in enumerate(ports):
        net = core + "".join(f"RT{j} {pj} 0 50\n" for j, pj in enumerate(ports) if pj != pk) + f"VS src 0 AC 2\nRG src {pk} 50\n"
        f, v = acsweep(net, ports, f0=f0, f1=f1, ppd=ppd)
        if S is None: S = np.zeros((len(f), len(ports), len(ports)), complex)
        for j, pj in enumerate(ports): S[:, j, k] = v[pj] - (1 if j == k else 0)
    return f, S
def scaled_norm(S):
    """min over t of the largest singular value of D S D^-1 with D = diag(1, t, ..., t) (the antenna jack scaled against the eight outputs), at each frequency.
    If it is below 1 at every frequency, and the circuit is stable on 50 ohm terminations, then no combination of passive terminations on the nine jacks can make it oscillate
    (small-gain theorem with diagonal scaling: det(I - S Gamma) cannot vanish for |Gamma_i| <= 1)."""
    out = np.zeros(len(S)); tt = np.logspace(-3, 3, 121); n = S.shape[1]
    for i, s in enumerate(S):
        best = 1e9
        for t in tt:
            d = np.array([1.0] + [t]*(n - 1)); best = min(best, np.linalg.norm((d[:, None]*s)/d[None, :], 2))
        out[i] = best
    return out
def _sm(a):
    name, P = a
    try: f, S = smatrix(P, ppd=100); g = scaled_norm(S)
    except Exception as e: return dict(case=name, error=str(e)[-160:])
    k = int(np.argmax(g)); refl = np.max(np.abs(np.einsum('fii->fi', S)), axis=1); kr = int(np.argmax(refl)); rev = np.max(np.abs(S[:, 0, 1:]), axis=1); oo = np.abs(S[:, 1:, 1:].copy())
    for i in range(oo.shape[1]): oo[:, i, i] = 0
    return dict(case=name, scaled_norm_max=float(g[k]), f_MHz=float(f[k]/1e6), unscaled_norm_max=float(max(np.linalg.norm(s, 2) for s in S)), refl_max=float(refl[kr]), f_refl_MHz=float(f[kr]/1e6),
                norm_20_300=float(g[(f >= 20e6) & (f <= 300e6)].max()), f_norm_20_300_MHz=float(f[(f >= 20e6) & (f <= 300e6)][int(np.argmax(g[(f >= 20e6) & (f <= 300e6)]))]/1e6),
                s21_peak_dB=float(20*np.log10(abs(S[:, 1, 0]).max())), f_s21_peak_MHz=float(f[int(np.argmax(abs(S[:, 1, 0])))]/1e6), s21_30MHz_dB=float(20*np.log10(abs(S[int(np.argmin(abs(f - 30e6))), 1, 0]))),
                reverse_max_dB=float(20*np.log10(rev.max())), out_to_out_max_dB=float(20*np.log10(oo.max())), norm_at={f"{x:g}": float(g[int(np.argmin(abs(f - x*1e6)))]) for x in (1, 30, 100, 300, 1000, 3000)})
def rho_max(s, tries=4, seed=1):
    """Largest spectral radius of s @ diag(exp(j theta)) over the nine angles theta (lossless terminations of any phase on every jack), by coordinate ascent from several starts. A lower bound on what terminations can do."""
    rng = np.random.default_rng(seed); n = s.shape[0]; best = 0.0; cand = np.linspace(0, 2*np.pi, 24, endpoint=False)
    for t in range(tries):
        th = rng.uniform(0, 2*np.pi, n) if t else np.zeros(n); cur = max(abs(np.linalg.eigvals(s*np.exp(1j*th)[None, :])))
        for sweep in range(6):
            for i in range(n):
                vals = []
                for c in cand: th2 = th.copy(); th2[i] = c; vals.append(max(abs(np.linalg.eigvals(s*np.exp(1j*th2)[None, :]))))
                k = int(np.argmax(vals))
                if vals[k] > cur: cur = vals[k]; th[i] = cand[k]
        best = max(best, float(cur))
    return best
def _worst(a):
    name, P = a
    try: f, S = smatrix(P, f0=20e6, f1=200e6, ppd=60); g = scaled_norm(S); rho = np.array([rho_max(s) for s in S])
    except Exception as e: return dict(case=name, error=str(e)[-160:])
    k = int(np.argmax(g)); j = int(np.argmax(rho))
    return dict(case=name, f_MHz=[float(x/1e6) for x in f], scaled_norm=[float(x) for x in g], search=[float(x) for x in rho], s21_dB=[float(20*np.log10(abs(x))) for x in S[:, 1, 0]], norm_max=float(g[k]), f_norm_max_MHz=float(f[k]/1e6), search_max=float(rho[j]), f_search_max_MHz=float(f[j]/1e6),
                largest_gap=float(np.max(g - rho)))
def part_worst(ex):
    """Is the nine-jack bound tight? At each frequency from 20 to 200 MHz, search over the phases of lossless terminations on all nine jacks for the largest spectral radius of S Gamma, and compare with the scaled norm (an upper bound).
    Where the search exceeds 1, a set of passive terminations exists that puts a pole on the axis at that frequency."""
    SL = [v for v in VARIANTS if v.startswith("slow: TF")][0]; VARIANTS[VSLOW] = dict(TF=2.0)
    rows = [("as built (220 ohm port stoppers), nominal transistors", P_(dict(), **E3())), ("as built, slow transistors", P_(dict(), **E3(SL))), ("as built, transistors beyond the data sheet (TF x 2)", P_(dict(), **E3(VSLOW))),
            ("port stoppers 100 ohm, nominal transistors", P_(dict(), **E3(RI=100))), ("port stoppers 100 ohm, slow transistors", P_(dict(), **E3(SL, RI=100)))]
    R = list(ex.map(_worst, rows)); save("worst", R)
    for r in R: print(r if 'error' in r else f"{r['case'][:58]:58s} scaled norm max {r['norm_max']:.3f} at {r['f_norm_max_MHz']:.0f} MHz | search max {r['search_max']:.3f} at {r['f_search_max_MHz']:.0f} MHz | largest gap {r['largest_gap']:.3f}", flush=True)
def part_plots(ex):
    """Figures for the stability sections, drawn from the result files: plots_e3/band_edge.png (gain and nine-jack norm near the band edge) and plots_e3/matrix_damping.png."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    INK, INK2, GRID, BLUE, ORANGE = "#191919", "#666666", "#e3e3e3", "#257de0", "#f47230"       # text inks, grid, categorical slots 1 and 2 of the default palette (validated on white)
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
    W = {r['case']: r for r in load("worst")}; os.makedirs(PLOTS, exist_ok=True)
    S = [("port stoppers 100 ohm, nominal transistors", ORANGE, "-", "100 ohm, typical transistors"), ("port stoppers 100 ohm, slow transistors", ORANGE, "--", "100 ohm, slowest the data sheet allows"),
         ("as built (220 ohm port stoppers), nominal transistors", BLUE, "-", "220 ohm (fitted), typical"), ("as built, slow transistors", BLUE, "--", "220 ohm (fitted), slowest allowed")]
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 6.4), sharex=True, gridspec_kw=dict(hspace=0.12))
    for key, col, ls, lab in S:
        w = W[key]; f = np.array(w['f_MHz']); ax[0].plot(f, w['s21_dB'], color=col, ls=ls, lw=2, label=lab); ax[1].plot(f, w['scaled_norm'], color=col, ls=ls, lw=2, label=lab)
    ax[1].axhline(1.0, color=INK2, lw=1); ax[1].text(196, 1.03, "above this line some set of passive terminations oscillates", ha="right", va="bottom", color=INK2, fontsize=8)
    ax[0].set_ylim(-30, 10); ax[0].set_ylabel("Gain, antenna jack to OUT 1, dB"); ax[1].set_ylabel("Nine-jack scaled norm"); ax[1].set_xlabel("Frequency, MHz"); ax[1].set_ylim(0, 1.9); ax[1].set_xscale("log"); ax[1].set_xlim(20, 200)
    ax[1].set_xticks([20, 30, 40, 60, 80, 100, 150, 200]); ax[1].set_xticklabels(["20", "30", "40", "60", "80", "100", "150", "200"]); ax[1].minorticks_off()
    for a in ax: a.grid(True, color=GRID, lw=0.6); a.set_axisbelow(True)
    k = W["port stoppers 100 ohm, slow transistors"]; i = int(np.argmax(k['s21_dB'])); ax[0].annotate(f"{k['s21_dB'][i]:+.1f} dB at {k['f_MHz'][i]:.0f} MHz", (k['f_MHz'][i], k['s21_dB'][i]), xytext=(8, 2), textcoords="offset points", fontsize=8, color=INK)
    k = W["as built, slow transistors"]; i = int(np.argmax(k['s21_dB'])); ax[0].annotate(f"{k['s21_dB'][i]:+.1f} dB", (k['f_MHz'][i], k['s21_dB'][i]), xytext=(-6, 26), textcoords="offset points", fontsize=8, color=INK, ha="right", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax[0].legend(title="Port base stoppers (simulated)", frameon=False, loc="lower left", fontsize=8, title_fontsize=8, labelcolor=INK)
    ax[0].set_title("Band edge: what the port stoppers do (ngspice, E.3 as routed; nothing measured)", loc="left", fontsize=10, color=INK)
    fig.savefig(os.path.join(PLOTS, "band_edge.png"), dpi=150, bbox_inches="tight", facecolor="white"); plt.close(fig)
    M = load("matrix"); iscoax = lambda x: "coax" in json.dumps([x['source'], x['load']]); fig, ax = plt.subplots(figsize=(7.2, 4.6))
    isfault = lambda x: x['case'].startswith("R56 shorted")
    for sel, col, lab, mk in ((lambda x: not iscoax(x) and not isfault(x), BLUE, "rows without coax", "o"), (iscoax, ORANGE, "rows with lossless coax on a jack (the cable's own resonances included)", "s")):
        pts = [(x[k][1], x[k][0]) for x in M if sel(x) for k in ("least_below_fmax", "least_above_fmax") if x.get(k)]
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=34, color=col, marker=mk, edgecolors="white", linewidths=0.8, label=f"{lab}", zorder=3, alpha=0.9)
    pts = [(x["least_below_fmax"][1], x["least_below_fmax"][0]) for x in M if isfault(x)]; ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=40, facecolors="none", edgecolors=BLUE, linewidths=1.4, marker="o", zorder=3, label="two deliberate fault rows: R56 shorted")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(20, 6000); ax.set_ylim(0.002, 1); ax.axvspan(FMAX, 6000, color="#f1f1f1", zorder=0); ax.text(FMAX*1.08, 0.6, "above 1.5 GHz: passive network only\n(no transistor on the board has gain;\nmodel not valid)", fontsize=8, color=INK2, va="top")
    ax.plot([100, FMAX], [0.05, 0.05], color=INK2, lw=1); ax.text(104, 0.046, "criterion 4: 0.05 or more from 100 MHz to 1.5 GHz,\nin rows without coax", fontsize=8, color=INK2, va="top")
    ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000, 5000]); ax.set_xticklabels(["20", "50", "100", "200", "500", "1000", "2000", "5000"]); ax.set_yticks([0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1]); ax.set_yticklabels(["0.002", "0.005", "0.01", "0.02", "0.05", "0.1", "0.2", "0.5", "1"]); ax.minorticks_off()
    ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True); ax.set_xlabel("Frequency of the mode, MHz"); ax.set_ylabel("Damping ratio (0 = sustained oscillation)")
    ax.legend(frameon=False, loc="upper left", fontsize=8, labelcolor=INK); ax.set_title(f"Least-damped mode in each of {len(M)} simulated conditions (none grows)", loc="left", fontsize=10, color=INK)
    fig.savefig(os.path.join(PLOTS, "matrix_damping.png"), dpi=150, bbox_inches="tight", facecolor="white"); plt.close(fig); print("plots written to", PLOTS)
def part_jacks(ex):
    """The nine-jack scattering matrix and the scaled small-gain test, for the E.3 circuit as routed and across model, front-end, temperature and parasitic variations."""
    E = lambda fe=None, **k: P_(fe or dict(), **E3(**k)); full = dict(att=1, bsf=1, hpf=1)
    rows = [("as built", E()), ("pad and both filters in", E(full)), ("AM reject in", E(dict(bsf=1))), ("HPF in", E(dict(hpf=1))), ("-10 C", E(TEMP=-10)), ("60 C", E(TEMP=60)), ("rail 11.4 V", E(VCC=11.4)), ("rail 12.6 V", E(VCC=12.6)), ("rail 7 V", E(VCC=7.0)),
            ("T1 leakage 120 nH", E(LLEAK=120e-9)), ("leads 12 nH, all tracks doubled", E(PAR2=dict({k: 2*v for k, v in board3()['PAR2'].items()}, lead=12e-9, lead_v=15e-9), TRK={k: (v if isinstance(v, str) else 2*v) for k, v in board3()['TRK'].items()})),
            ("D26, D27 out", E(NODBE=1))]
    rows += [(f"transistor model: {vn}", P_(dict(), **E3(vn))) for vn in VARIANTS if VARIANTS[vn]]
    SL = [v for v in VARIANTS if v.startswith("slow: TF")][0]; dbl = lambda: dict(PAR2=dict({k: 2*v for k, v in board3()['PAR2'].items()}, lead=12e-9, lead_v=15e-9), TRK={k: (v if isinstance(v, str) else 2*v) for k, v in board3()['TRK'].items()})
    rows += [("slow transistors at 60 C", P_(dict(), **E3(SL, TEMP=60))), ("slow transistors at -10 C", P_(dict(), **E3(SL, TEMP=-10))), ("slow transistors, rail 11.4 V", P_(dict(), **E3(SL, VCC=11.4))),
             ("slow transistors, leads 12 nH and all tracks doubled", P_(dict(), **E3(SL, **dbl()))), ("slow transistors, two outputs fitted", P_(dict(), **E3(SL, N=2))), ("slow transistors, four outputs fitted", P_(dict(), **E3(SL, N=4)))]
    VARIANTS[VSLOW] = dict(TF=2.0); rows += [(VSLOW, P_(dict(), **E3(VSLOW)))]
    # the port stopper value: 100 ohm is what E.3 started with (and E.2 used); 220 ohm is fitted. Each with nominal and slow transistors
    for ri in (100, 150, 180, 220, 270):
        rows += [(f"port stoppers {ri} ohm, nominal transistors", P_(dict(), **E3(RI=ri))), (f"port stoppers {ri} ohm, slow transistors", P_(dict(), **E3(SL, RI=ri)))]
    rows += [("port stoppers 100 ohm, bus resistors 22 ohm, slow transistors", P_(dict(), **E3(SL, RI=100, RBUS=22))), ("port stoppers 150 ohm, bus resistors 10 ohm, slow transistors", P_(dict(), **E3(SL, RI=150, RBUS=10))),
             ("port stoppers 100 ohm, 47 ohm + 47 pF from Q2 base to ground, slow transistors", P_(dict(), **E3(SL, RI=100, CZB="47p"))), ("port stoppers 100 ohm, R4 33 ohm, slow transistors", P_(dict(), **E3(SL, RI=100, RS1=33))),
             ("port stoppers 100 ohm, R6 47 ohm, slow transistors", P_(dict(), **E3(SL, RI=100, RS2=47))), ("port stoppers 100 ohm, 33 ohm + 47 pF from the bus to ground, slow transistors", P_(dict(), **E3(SL, RI=100, XNET="RZ1 bus zz1 33\nCZ1 zz1 0 47p\n")))]
    R = list(ex.map(_sm, rows)); save("jacks", R)
    for r in R: print(r if 'error' in r else f"{r['case'][:60]:60s} scaled norm max {r['scaled_norm_max']:.4f} at {r['f_MHz']:.1f} MHz | 20-300 MHz {r['norm_20_300']:.3f} at {r['f_norm_20_300_MHz']:.0f} | S21 peak {r['s21_peak_dB']:+.1f} dB at {r['f_s21_peak_MHz']:.0f} | largest reflection {r['refl_max']:.3f} at {r['f_refl_MHz']:.0f} MHz | reverse max {r['reverse_max_dB']:.0f} dB | out-to-out max {r['out_to_out_max_dB']:.0f} dB", flush=True)

if __name__ == "__main__":
    parts = sys.argv[1:]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for p in parts: print("====", p, flush=True); (getattr(reve2, "part_" + p[3:]) if p.startswith("e2:") else globals()["part_" + p])(ex)      # e2:<part> runs a part of the E.2 suite on the E.3 circuit
