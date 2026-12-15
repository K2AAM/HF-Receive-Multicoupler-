#!/usr/bin/env python3
"""Revision E.1 simulation suite. Every analysis is run on the E.1 netlist (mc2.build with the E.1 front end: K5 and K7 contacts,
1 W pad values, clamp sense network, K6 at OUT 1). Nothing is carried over from earlier revisions.

SIMULATED with approximate transistor models and ASSUMED parasitics (mc2.RELAY, RAIL_*, LED_*; the values are estimates, not
measurements). The LM339, TL431, 2N7000 and relay coil in the protection runs are simple behavioural models written for this file.
Usage: python3 reve1.py part [part ...]   parts: ac nf lin p1db stab tol env load bypass sense trip logic power
Results: results_e1_<part>.json and plots_e1/*.png"""
import mc2, stab, copy, json, os, sys, re, itertools, numpy as np
from amc import run
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); PLOTS = os.path.join(HERE, "plots_e1"); os.makedirs(PLOTS, exist_ok=True)
def P_(fe=None, **k):
    P = copy.deepcopy(mc2.BASE); P.update(k); P['FE'] = dict() if fe is None else fe
    return P
def save(part, obj): json.dump(obj, open(os.path.join(HERE, f"results_e1_{part}.json"), "w"), indent=1, default=float)
def db(x): return 20*np.log10(abs(x) + 1e-15)
def plt_():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; return plt
COMBOS = list(itertools.product((0, 1), repeat=3))
def cname(c): return ("pad " if c[0] else "") + ("AM reject " if c[1] else "") + ("HPF" if c[2] else "") or "all out"

# ---------------------------------------------------------------- small-signal response, match, isolation
def _ac(c):
    F = np.logspace(4, 8, 97); P = P_(dict(att=c[0], bsf=c[1], hpf=c[2]))
    v = mc2.acs("* ac\n" + mc2.build(P) + "VS src 0 AC 2\nRS src in 50\n" + mc2.terms(8), F, "v(p1) v(p4) v(p8) v(in)")
    return dict(combo=c, f=list(F), gain=[db(x[0]) for x in v], gain4=[db(x[1]) for x in v], gain8=[db(x[2]) for x in v], s11=[db(x[3]-1) for x in v])
def _iso(cadj):
    F = np.logspace(4, 8, 49); P = P_(CADJ=cadj)
    v = mc2.acs("* iso\n" + mc2.build(P) + "RS in 0 50\nVS src 0 AC 2\nRG src p1 50\n" + mc2.terms(8, skip=(1,)), F, "v(p2) v(p8) v(in) v(p1)")
    w = mc2.acs("* iso45\n" + mc2.build(P) + "RS in 0 50\nVS src 0 AC 2\nRG src p4 50\n" + mc2.terms(8, skip=(4,)), F, "v(p5) v(p3) v(p4)")
    return dict(cadj=cadj, f=list(F), adj=[-db(x[0]) for x in v], far=[-db(x[1]) for x in v], out_in=[-db(x[2]) for x in v], s22_out1=[db(x[3]-1) for x in v],
                p4_to_p5=[-db(x[0]) for x in w], p4_to_p3=[-db(x[1]) for x in w], s22_out4=[db(x[2]-1) for x in w])
def part_ac(ex):
    R = dict(combos=list(ex.map(_ac, COMBOS)), iso=list(ex.map(_iso, (0.03e-12, 0.1e-12, 0.3e-12, 1e-12))))
    F = np.array(R['combos'][0]['f']); at = lambda arr, f: float(np.interp(np.log10(f), np.log10(F), arr))
    base = R['combos'][0]; band = (F >= 1e6) & (F <= 30e6); wide = (F >= 1e5) & (F <= 30e6)
    g = np.array(base['gain']); R['summary'] = dict(
        gain_1MHz=at(g, 1e6), gain_7MHz=at(g, 7e6), gain_30MHz=at(g, 30e6), gain_10kHz=at(g, 1e4), gain_100kHz=at(g, 1e5), gain_50MHz=at(g, 5e7), gain_88MHz=at(g, 88e6),
        flatness_1_30=float(g[band].max() - g[band].min()), flatness_0p1_30=float(g[wide].max() - g[wide].min()),
        port_spread_30MHz=float(max(abs(at(np.array(base[k]), 30e6) - at(g, 30e6)) for k in ('gain4', 'gain8'))),
        s11_worst_0p1_30={cname(c['combo']): float(np.array(c['s11'])[wide].max()) for c in R['combos']},
        pad_atten={f"{f/1e6:g} MHz": at(g, f) - at(np.array(R['combos'][4]['gain']), f) for f in (1e5, 1e6, 7e6, 30e6)})
    Fi = np.array(R['iso'][0]['f']); wi = (Fi >= 1e5) & (Fi <= 30e6)
    R['summary']['iso'] = {f"CADJ {r['cadj']*1e12:g} pF": dict(adj_min=float(np.array(r['adj'])[wi].min()), far_min=float(np.array(r['far'])[wi].min()), p4_p5_min=float(np.array(r['p4_to_p5'])[wi].min()),
                                                               out_in_min=float(np.array(r['out_in'])[wi].min()), s22_worst=float(max(np.array(r['s22_out1'])[wi].max(), np.array(r['s22_out4'])[wi].max()))) for r in R['iso']}
    save("ac", R); plt = plt_()
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    for c in R['combos']:
        ax[0].semilogx(F/1e6, c['gain'], label=cname(c['combo'])); ax[1].semilogx(F/1e6, c['s11'], label=cname(c['combo']))
    ax[0].set_ylim(-70, 5); ax[0].set_ylabel("gain to OUT 1, dB"); ax[1].set_ylabel("input return loss S11, dB"); ax[1].axhline(-15, color="k", lw=0.6, ls=":")
    for a in ax: a.set_xlabel("MHz"); a.grid(True, which="both", alpha=0.3); a.legend(fontsize=7)
    fig.suptitle("Rev E.1 SIMULATED response, all eight pad / filter states"); fig.tight_layout(); fig.savefig(f"{PLOTS}/response.png", dpi=110); plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    ax[0].semilogx(F/1e6, base['gain']); ax[0].set_xlim(0.01, 100); ax[0].set_ylim(-3, 0.5); ax[0].set_ylabel("gain, all out, dB (expanded)")
    for r in R['iso']: ax[1].semilogx(Fi/1e6, r['adj'], label=f"OUT 1 to OUT 2, {r['cadj']*1e12:g} pF jack-to-jack")
    ax[1].semilogx(Fi/1e6, R['iso'][0]['far'], "--", label="OUT 1 to OUT 8"); ax[1].semilogx(Fi/1e6, R['iso'][0]['p4_to_p5'], ":", label="OUT 4 to OUT 5 (across the bus halves)")
    ax[1].axhline(40, color="k", lw=0.6, ls=":"); ax[1].set_ylabel("isolation, dB"); ax[1].legend(fontsize=7)
    for a in ax: a.set_xlabel("MHz"); a.grid(True, which="both", alpha=0.3)
    fig.suptitle("Rev E.1 SIMULATED passband and isolation. Isolation above about 60 dB is set by assumed stray coupling, not by the circuit"); fig.tight_layout(); fig.savefig(f"{PLOTS}/passband_isolation.png", dpi=110); plt.close(fig)
    print(json.dumps(R['summary'], indent=1, default=float))

# ---------------------------------------------------------------- noise
def _nf(a): name, fe, F = a; return dict(case=name, f=F, nf=mc2.noise(P_(fe), F))
def part_nf(ex):
    F = [1e5, 5e5, 1.8e6, 3.5e6, 7e6, 14e6, 21e6, 28e6]
    R = list(ex.map(_nf, [("all out", dict(), F), ("pad in", dict(att=1), F), ("AM reject and HPF in", dict(bsf=1, hpf=1), F[2:])]))
    save("nf", R)
    for r in R: print(r['case'], [round(x, 1) for x in r['nf']])

# ---------------------------------------------------------------- two-tone and single-tone linearity
def _tt(a):
    name, fe, f1, f2, p, upd = a
    try: r = mc2.twotone(P_(fe, **upd), f1, f2, p)
    except Exception as e: return dict(case=name, f1=f1, pin=p, error=str(e)[-160:])
    r.update(case=name, f1=f1, f2=f2); return r
def part_lin(ex):
    cases = [("pad out", dict(), f, f + 0.2e6, 0, {}) for f in (2.0e6, 7.0e6, 14.0e6, 28.0e6)]
    cases += [("pad out", dict(), 7.0e6, 7.2e6, p, {}) for p in (-10, 5, 10)] + [("pad in", dict(att=1), 7.0e6, 7.2e6, p, {}) for p in (0, 10, 14)]
    cases += [("AM reject and HPF in", dict(bsf=1, hpf=1), 7.0e6, 7.2e6, 0, {})]
    R = list(ex.map(_tt, cases))
    old = mc2.TRAN_OPT; mc2.TRAN_OPT = old.replace("cshunt=1e-15", "cshunt=1e-16"); chk = _tt(("pad out, 0.1 fF per node", dict(), 7.0e6, 7.2e6, 0, {})); mc2.TRAN_OPT = old
    R.append(dict(cshunt_check=chk)); save("lin", R); print("cshunt check:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in chk.items()}); R = R[:-1]
    for r in R:
        if 'error' in r: print("FAILED", r); continue
        print(f"{r['case']:22s} {r['f1']/1e6:5.1f}/{r['f2']/1e6:5.1f} MHz {r['pin']:4} dBm/tone: out {r['fund']:6.2f} IM3 {r['im3']:7.1f} dBm IIP3 {r['iip3']:5.1f} OIP3 {r['oip3']:5.1f} IIP2 sum {r['iip2']:5.1f} diff {r['iip2_diff']:5.1f}", flush=True)
def _single(a):
    fe, f, pdbm = a; P = P_(fe); vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/st_{os.getpid()}.txt"; T = 1/f; n = 40; dt = T/200
    try:
        run("* single tone\n" + mc2.build(P) + f"VS src 0 SIN(0 {vpk} {f})\nRS src in 50\n" + mc2.terms(8) +
            f"{mc2.TRAN_OPT}\n.control\ntran {dt} {30e-6+n*T} {30e-6} {dt}\nlinearize v(p1)\nset wr_singlescale\nwrdata {fn} v(p1)\n.endc\n.end\n")
    except Exception as e: return dict(pin=pdbm, error=str(e)[-120:])
    d = np.loadtxt(fn); os.remove(fn); k = int(round(n*T/dt)); t = d[:k, 0]; v = d[:k, 1] - d[:k, 1].mean()
    amp = lambda ff: 2*abs(np.mean(v*np.exp(-2j*np.pi*ff*(t - t[0])))); dbm = lambda x: 10*np.log10(x**2/2/50/1e-3 + 1e-30)
    return dict(att=fe.get('att', 0), f=f, pin=pdbm, fund=dbm(amp(f)), hd2=dbm(amp(2*f)), hd3=dbm(amp(3*f)))
def part_p1db(ex):
    cases = [(dict(), 7e6, p) for p in (-10, 0, 6, 10, 12, 14, 16, 18, 20)] + [(dict(att=1), 7e6, p) for p in (0, 10, 20, 24, 26, 28)] + [(dict(), 1.8e6, 0), (dict(), 28e6, 0)]
    R = list(ex.map(_single, cases)); out = dict(points=R)
    for att in (0, 1):
        pts = [r for r in R if 'error' not in r and r['att'] == att and r['f'] == 7e6]
        g0 = pts[0]['fund'] - pts[0]['pin']; comp = [(r['pin'], r['fund'] - r['pin'] - g0) for r in pts]
        p1 = None
        for (pa, ca), (pb, cb) in zip(comp, comp[1:]):
            if ca > -1 >= cb: p1 = pa + (pb - pa)*(-1 - ca)/(cb - ca)
        out[f"p1db_in_att{att}"] = p1; out[f"p1db_out_att{att}"] = None if p1 is None else p1 + g0 - 1; out[f"compression_att{att}"] = comp
    save("p1db", out)
    for r in R: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    print({k: v for k, v in out.items() if k.startswith("p1db")})

# ---------------------------------------------------------------- stability
def _stab(a):
    name, fe, upd = a; P = P_(fe, **upd)
    try: w = stab.screen(P, name); r = dict(case=name, min_re_z_ohm=float(w[0]), f_MHz=float(w[1]/1e6), where=w[2])
    except Exception as e: return dict(case=name, error=str(e)[-200:])
    try: k = stab.kick(P); r.update(kick_late_over_early=k[0], kick_case=k[1], kick_solver_fallbacks=k[2])
    except Exception as e: r.update(kick="did not converge: " + str(e)[-120:])
    return r
def part_stab(ex):
    R = list(ex.map(_stab, [("everything bypassed", dict(), {}), ("pad and both filters in", dict(att=1, bsf=1, hpf=1), {}), ("AM reject in", dict(bsf=1), {}), ("HPF in", dict(hpf=1), {}),
                            ("everything bypassed, 60 C", dict(), dict(TEMP=60)), ("everything bypassed, rail 12.6 V", dict(), dict(VCC=12.6))]))
    save("stab", R)
    for r in R: print(r)

# ---------------------------------------------------------------- tolerance (Monte Carlo on the netlist text)
SKIP = re.compile(r"^(RZ|CZ|LZ|RK|LK|CK|RRL|LRL|RS[123]x|RH[12]$|RF[123]$|LBS|CBS|CPC|CADJ|CES|LO\d|CGDT|CT[12]$|RBLD|LCA|LCB|RD2[02]|RSB|RSE|RLINK)")
def perturb(net, rng):
    out = []
    for ln in net.splitlines():
        t = ln.split()
        if len(t) == 4 and t[0][0] in "RCL" and not SKIP.match(t[0]):
            m = re.match(r"^([0-9.eE+-]+)(Meg|[pnumkM]?)$", t[3])
            if m:
                tol = 0.05 if t[0].startswith("RP") else 0.01 if t[0][0] == "R" else 0.03 if t[0].startswith("LF") else 0.05 if t[0][0] == "L" else 0.10 if t[0] in ("CC1", "C7") or t[0].startswith(("CI", "CO", "CV")) else 0.05
                ln = f"{t[0]} {t[1]} {t[2]} {float(m.group(1))*(1 + tol*rng.uniform(-1, 1)):.6g}{m.group(2)}"
        out.append(ln)
    return "\n".join(out) + "\n"
def _mc(seed):
    rng = np.random.default_rng(seed); F = [1e6, 3.5e6, 7e6, 14e6, 30e6]; res = {}
    for nm, fe in (("out", dict()), ("pad", dict(att=1)), ("filters", dict(bsf=1, hpf=1))):
        net = perturb(mc2.build(P_(fe)), np.random.default_rng(seed))       # same part values in each state
        v = mc2.acs("* mc\n" + net + "VS src 0 AC 2\nRS src in 50\n" + mc2.terms(8), F, "v(p1) v(in)")
        res[nm] = dict(gain=[db(x[0]) for x in v], s11=[db(x[1]-1) for x in v])
    return res
def part_tol(ex):
    N = 200; runs = list(ex.map(_mc, range(1, N + 1))); F = [1, 3.5, 7, 14, 30]
    g = np.array([r['out']['gain'] for r in runs]); gp = np.array([r['pad']['gain'] for r in runs]); s = np.array([r['out']['s11'] for r in runs]); sp = np.array([r['pad']['s11'] for r in runs]); sf = np.array([r['filters']['s11'] for r in runs])
    att = g - gp; flat = g.max(axis=1) - g.min(axis=1)
    R = dict(runs=N, tolerances="pad resistors 5 %, other resistors 1 %, C0G and X7R 5 %, film 10 %, toroids 5 % (after trimming), low-pass inductors 3 % (VNA-selected); uniform, independent", freqs_MHz=F,
             gain_min=list(g.min(0)), gain_max=list(g.max(0)), flatness_1_30_max=float(flat.max()), pad_atten_min=list(att.min(0)), pad_atten_max=list(att.max(0)),
             s11_worst_out=float(s.max()), s11_worst_pad=float(sp.max()), s11_worst_filters_7MHz_up=float(sf[:, 2:].max()), s11_out_30MHz_95pct=float(np.percentile(s[:, 4], 95)))
    save("tol", R); print(json.dumps(R, indent=1, default=float))

# ---------------------------------------------------------------- temperature and supply
def _env(a):
    name, upd = a; P = P_(dict(), **upd); pw, o = mc2.power(P); acr = mc2.ac(P, [1e6, 7e6, 30e6]); nf = mc2.noise(P, [7e6])
    r = dict(case=name, power_W=pw, i_total_mA=abs(o['vcc#branch'])*1e3, port_mA=o['sep1']/P['RSEP']*1e3, driver_mA=o['sed']/P['RSED']*1e3, q1_mA=o['e1q']/P['REQ1']*1e3, vref=o['vref'],
             ve1q=o['e1q'], ve2q=o['e2q'], ve_port=o['e1'], vc_port=o['vc1'], vcd=o['vcd'], gain=acr['gain_dB'], s11=acr['s11_dB'], iso_adj=acr['iso_adj_dB'], nf_7MHz=nf[0])
    try: t = mc2.twotone(P, 7.0e6, 7.2e6, 0); r.update(iip3_7MHz=t['iip3'], iip2_7MHz=t['iip2'])
    except Exception as e: r.update(iip3_error=str(e)[-100:])
    return r
def part_env(ex):
    R = list(ex.map(_env, [("25 C, 12.0 V", {}), ("-10 C", dict(TEMP=-10)), ("0 C", dict(TEMP=0)), ("45 C", dict(TEMP=45)), ("60 C", dict(TEMP=60)), ("11.4 V", dict(VCC=11.4)), ("12.6 V", dict(VCC=12.6))]))
    save("env", R)
    for r in R: print({k: ([round(x, 2) for x in v] if isinstance(v, list) else round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})

# ---------------------------------------------------------------- output loading
def _load(a):
    name, loads = a; P = P_(dict()); F = [1e6, 7e6, 30e6]
    v = mc2.acs("* load\n" + mc2.build(P) + "VS src 0 AC 2\nRS src in 50\n" + loads, F, "v(p2) v(p5)")
    return dict(case=name, gain_out2=[db(x[0]) for x in v], gain_out5=[db(x[1]) for x in v])
def part_load(ex):
    T = lambda skip=(): mc2.terms(8, skip=skip)
    cases = [("all eight on 50 ohm", T()), ("OUT 1 open", T((1,)) + "RL1 p1 0 1e7\n"), ("OUT 1 shorted", T((1,)) + "RL1 p1 0 0.01\n"), ("OUT 1 on 100 pF", T((1,)) + "CL1 p1 0 100p\nRL1 p1 0 1e7\n"),
             ("OUT 1 on 3 m of open coax", T((1,)) + "TL1 p1 0 pe1 0 Z0=50 TD=15n\nRL1 pe1 0 1e7\n"), ("OUT 3 shorted", T((3,)) + "RL3 p3 0 0.01\n"),
             ("all others open", "RL2 p2 0 50\nRL5 p5 0 50\n" + "".join(f"RL{i} p{i} 0 1e7\n" for i in (1, 3, 4, 6, 7, 8))), ("all others shorted", "RL2 p2 0 50\nRL5 p5 0 50\n" + "".join(f"RL{i} p{i} 0 0.01\n" for i in (1, 3, 4, 6, 7, 8)))]
    R = list(ex.map(_load, cases)); ref = R[0]
    for r in R: r['delta_out2'] = [a - b for a, b in zip(r['gain_out2'], ref['gain_out2'])]; r['delta_out5'] = [a - b for a, b in zip(r['gain_out5'], ref['gain_out5'])]
    save("load", R)
    for r in R: print(f"{r['case']:28s} OUT 2 change {[round(x, 3) for x in r['delta_out2']]} dB, OUT 5 change {[round(x, 3) for x in r['delta_out5']]} dB (1, 7, 30 MHz)")

# ---------------------------------------------------------------- power-off bypass (passive)
def part_bypass(ex):
    K = mc2.RELAY; F = np.logspace(4, 8, 97); R = {}
    def net(z0, jp=True):
        # ANT A jack, gas tube, K1 released, K5 released, JP2, 110 mm of 0.4 mm track over the plane (ASSUMED 120 ohm, 0.64 ns), K6 released, OUT 1 jack.
        # Stubs: K5's open contact into the dead input (1 pF), K6's open contact into the dead port 1 output (1 pF + 50 ohm), 2 pF of pads at each relay.
        s = f"VS src 0 AC 2\nRS src a 50\nCGDT a 0 1p\nRK1 a k1 {K['RC']}\nLK1 k1 b {K['LC']}\nCN1 b 0 2p\nRK5 b k5 {K['RC']}\nLK5 k5 c {K['LC']}\nCO5 b 0 1p\nCN5 c 0 2p\nLJP c d 3n\n"
        s += f"T1 d 0 e 0 Z0={z0} TD=0.64n\nCN6 e 0 2p\nRK6 e k6 {K['RC']}\nLK6 k6 o {K['LC']}\nCO6 o x 1p\nRX x 0 50\nCJ o 0 2p\nRL o 0 50\n"
        return s
    for z0 in (90, 120, 150):
        v = mc2.acs("* bypass\n" + net(z0), F, "v(o) v(a)")
        R[f"Z0 {z0}"] = dict(f=list(F), loss=[-db(x[0]) for x in v], s11=[db(x[1]-1) for x in v])
    inband = (F >= 1e4) & (F <= 30e6)
    R['summary'] = {k: dict(loss_max_to_30MHz=float(np.array(r['loss'])[inband].max()), s11_worst_to_30MHz=float(np.array(r['s11'])[inband].max()), loss_50MHz=float(np.interp(5e7, F, r['loss']))) for k, r in R.items() if k.startswith("Z0")}
    # powered: leakage from the antenna jack to the OUT 1 jack round the amplifier, through the two open contacts and the bypass line grounded at both ends
    s = f"VS src 0 AC 2\nRS src a 50\nRLA a 0 50\nCO5 a c 1p\nLG5 c 0 6n\nT1 c 0 e 0 Z0=120 TD=0.64n\nLG6 e 0 6n\nCO6 e o 1p\nRL o 0 50\n"
    v = mc2.acs("* leak\n" + s, [1e6, 7e6, 30e6], "v(o) v(a)")
    R['powered_leakage_dB'] = dict(f_MHz=[1, 7, 30], antenna_jack_to_out1=[db(x[0]/x[1]) for x in v], note="open contacts 1 pF each, 6 nH to ground at each grounded end (assumed)")
    save("bypass", R); print(json.dumps(R['summary'], indent=1), R['powered_leakage_dB'])
    plt = plt_(); fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for k, r in R.items():
        if k.startswith("Z0"): ax[0].semilogx(F/1e6, r['loss'], label=f"line {k[3:]} ohm"); ax[1].semilogx(F/1e6, r['s11'], label=f"line {k[3:]} ohm")
    ax[0].set_ylabel("insertion loss ANT A to OUT 1, dB"); ax[1].set_ylabel("return loss S11, dB")
    for a in ax: a.set_xlabel("MHz"); a.grid(True, which="both", alpha=0.3); a.legend(fontsize=8)
    fig.suptitle("Rev E.1 SIMULATED power-off bypass path (line impedance is an assumption)"); fig.tight_layout(); fig.savefig(f"{PLOTS}/bypass.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- overload: clamp sense level, attenuator and clamp dissipation
D4148 = ".model D4148 D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n BV=100 IBV=100u)\n"
def fe_small(att, load="RLD n1 0 50\n", sense=True):
    """Antenna jack to the clamp node only (no filters or amplifier): 50 ohm stands for everything after the clamp, which is true inside the passband."""
    s = D4148 + "CGDT in 0 1p\n" + mc2._closed('A', 'in', 'na') + mc2._closed('B5', 'na', 'nb') + mc2._closed('B7', 'nb', 'n0')
    if att: s += "RPI1 n0 0 200\nRPI2 n0 0 180\nRPS1 n0 n1 160\nRPS2 n0 n1 130\nRPO1 n1 0 200\nRPO2 n1 0 180\n"
    else: s += "RBY n0 n1 0.1\n"
    s += "VIC n1 dcl 0\n"
    for k in range(4): s += f"DPA{k} {'dcl' if k==0 else 'pa%d'%k} {'pa%d'%(k+1) if k<3 else 'cls'} D4148\nDPB{k} {'0' if k==0 else 'pb%d'%k} {'pb%d'%(k+1) if k<3 else 'dcl'} D4148\n"
    s += "RCS cls 0 27\nDCS cls 0 D4148\n" + ("ROV cls ovs 10k\nCOV ovs 0 47n\n" if sense else "") + load
    return s
def _sense(a):
    att, f, pdbm, load = a; vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/sn_{os.getpid()}.txt"; T = 1/f; dt = T/400
    ld = {"50": "RLD n1 0 50\n", "open": "RLD n1 0 1e6\n", "short": "RLD n1 0 0.05\n", "cap": "CLD n1 0 300p\nRLD n1 0 1e6\n", "ind": "LLD n1 nl 2u\nRLD nl 0 1\n"}[load]
    nodes = "v(in) v(n0) v(n1) v(cls) i(VIC)"
    try:
        run("* sense\n" + fe_small(att, ld, sense=False) + f"VS src 0 SIN(0 {vpk} {f})\nRS src in 50\n.options reltol=1e-5\n.control\ntran {dt} {40*T} {20*T} {dt}\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    except Exception as e: return dict(att=att, f=f, pin=pdbm, load=load, error=str(e)[-100:])
    d = np.loadtxt(fn); os.remove(fn); vin, n0, n1, cls, ic = d[:, 1:6].T
    r = dict(att=att, f=f, pin=pdbm, load=load, sense_avg_mV=float(cls.mean()*1e3), sense_peak_mV=float(cls.max()*1e3), clamp_node_Vpk=float(abs(n1).max()), clamp_Ipk_mA=float(abs(ic).max()*1e3),
             string_avg_mA=float(np.abs(ic).mean()*1e3/2), diode_mW_each=float(np.mean(np.abs(ic)*np.abs(n1))*1e3/8), jack_Vrms=float(np.sqrt(np.mean(vin**2))), absorbed_W=float(np.mean(vin*(d[:, 1]*0 + (vpk*np.sin(2*np.pi*f*d[:, 0]) - vin)/50))))
    if att:
        r.update(P_in_shunt_W=float(np.mean(n0**2)/94.74), P_series_W=float(np.mean((n0 - n1)**2)/71.72), P_out_shunt_W=float(np.mean(n1**2)/94.74))
        r.update(P_R18_180_W=float(np.mean(n0**2)/180), P_R23_130_W=float(np.mean((n0 - n1)**2)/130), P_R39_180_W=float(np.mean(n1**2)/180))
    return r
def part_sense(ex):
    cases = [(0, 7e6, p, "50") for p in (16, 18, 19, 20, 21, 22, 23, 24, 26, 30, 33, 37, 40)] + [(1, 7e6, p, "50") for p in (26, 28, 29, 30, 31, 32, 33, 34, 36, 40)]
    cases += [(0, f, p, "50") for f in (1e5, 1.8e6, 28e6) for p in (20, 21, 22)]
    cases += [(1, 7e6, p, ld) for ld in ("open", "short", "cap", "ind") for p in (30, 33)] + [(0, 7e6, 21, ld) for ld in ("open", "cap", "ind")]
    R = list(ex.map(_sense, cases)); save("sense", R)
    for r in R: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)

# ---------------------------------------------------------------- behavioural protection logic
LOGIC_MODELS = D4148 + """.model DZ15 D(IS=1n RS=5 N=1.5 BV=15 IBV=1m CJO=30p)
.model MQ5 NMOS(LEVEL=1 VTO={vto} KP=0.25 LAMBDA=0.01)
.model SWM SW(VT=0.5 VH=0.1 RON=1 ROFF=1e9)
.subckt CMP inp inm out gnd vos=0
* LM339 section, BEHAVIOURAL: 25 nA flows out of each input; open-collector output sinks up to 16 mA (about 60 ohm near zero volts); 1.3 us delay; 20 pF at the output
IBP gnd inp 25n
IBM gnd inm 25n
BD d gnd V = 0.5*(1+tanh((v(inm)-v(inp)+{vos})/0.2m))
RD d dd 1k
CD dd gnd 1.3n
BO out gnd I = v(dd)*16m*tanh(max(v(out,gnd),0)/1.0)
CO out gnd 20p
.ends
"""
def logic_net(latch=False, vto=2.1, vosa=0.0, rf=None):
    """Protection logic as built. rf = None: the sense node is driven by VOVS (logic-only run). Otherwise rf is the front-end netlist providing node 'ovs'."""
    s = LOGIC_MODELS.replace("{vto}", str(vto))
    s += "R40 vcc vlog 47\nC36 vlog 0 10u\nR25 vcc urly 4.7\nC25 urly 0 100u\n"
    s += "R42 vlog vr25 2.2k\nBREF vr25 0 I = max(0, v(vr25)-2.495)/0.5\n"                                   # TL431 as an ideal 2.495 V shunt, 0.5 ohm
    s += (rf if rf else "VOVS ovsrc 0 PWL(OVSPWL)\nROV ovsrc ovs 10k\nCOV ovs 0 47n\n")
    s += "R29 ovs ovsf 1k\nC32 ovsf 0 1n\nR30 vr25 vtha 47k\nR33 vtha 0 820\nR34 tripn vtha 2.2Meg\nR35 vlog tripn 22k\n" + f"XA vtha ovsf tripn 0 CMP vos={vosa}\n"
    s += "C31 vlog ct 0.47u\nD22 ct tripn D4148\nR31 ct rtc 3.3Meg\n" + ("RJP1 rtc bh 0.01\n" if latch else "RJP1 rtc vlog 0.01\n")
    s += "R32 ct bp 1Meg\nR36 bh bp 10Meg\nR43 vlog bh 22k\nR44 vlog thr 100k\nR45 thr 0 100k\nC39 thr 0 100n\nXB bp thr bh 0 CMP\n"
    s += "R46 vlog gate 100k\nD23 gate tripn D4148\nD24 gate bh D4148\nD19 gate mutef D4148\nXC gate thr g7 0 CMP\nR47 vlog g7 22k\n"
    s += "R37 vlog la7 3.3k\nDLED la7 lk D4148\nVLEDF lk lk2 1.2\nRLED lk2 g7 1\n"                             # panel LED as a diode plus 1.2 V
    s += "R48 vlog uvs 75k\nR49 uvs 0 27k\nR50 gate uvs 2.2Meg\nXD uvs vr25 gate 0 CMP\n"
    s += "C34 mute 0 10n\nR41 mute mutef 2.2k\nC33 mutef 0 100n\nD25 0 mutef D4148\nSM mute 0 mctl 0 SWM\nRMO mute 0 1e9\n"
    s += "R51 rstr vlog 10k\nSR ct rstr rctl 0 SWM\n"
    s += "R52 g7 gq5 100k\nR53 gq5 0 220k\nC35 gq5 0 1n\nCGS gq5 0 60p\nMQ5 kc7 gq5 0 0 MQ5\nLK7 urly kx 0.7\nRK7 kx kc7 1028\nD17 kc7 kz7 D4148\nD21 urly kz7 DZ15\nCKC kc7 0 30p\n"   # coil inductance 0.7 H is an ASSUMPTION
    return s
def cross(t, v, level, rising, after=0.0):
    i = np.where((t[1:] >= after) & ((v[:-1] < level) & (v[1:] >= level) if rising else (v[:-1] > level) & (v[1:] <= level)))[0]
    return None if len(i) == 0 else float(t[i[0] + 1])
def _logic(a):
    name, latch, vto, seq = a; fn = f"/tmp/lg_{os.getpid()}.txt"
    net = "* logic\n" + logic_net(latch, vto).replace("OVSPWL", seq['ovs']) + f"VCC vcc 0 PWL({seq['vcc']})\nVM mctl 0 PWL({seq['mute']})\nVR rctl 0 PWL({seq['reset']})\n"
    nodes = "v(vcc) v(vlog) v(ovs) v(tripn) v(ct) v(bh) v(gate) v(g7) v(gq5) i(LK7) v(vr25) v(kc7)"
    run(net + f".options reltol=1e-3 method=gear maxord=2 cshunt=1e-13\n.control\ntran 20u {seq['tend']} 0 100u uic\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); return dict(case=name, latch=latch, vto=vto, t=d[:, 0], **{k: d[:, i + 1] for i, k in enumerate("vcc vlog ovs tripn ct bh gate g7 gq5 icoil vr25 kc7".split())})
def part_logic(ex):
    ramp = "0 0 50m 0 60m 12"
    A = dict(vcc=ramp + " 7 12 7.01 8.5 7.3 8.5 7.31 12 8.5 12 8.6 0 9 0", ovs="0 0 0.5 0 0.5001 0.2 0.505 0.2 0.5051 0 4.5 0 4.5001 0.2 4.505 0.2 4.5051 0", mute="0 0 3 0 3.0001 1 3.5 1 3.5001 0 4.6 0 4.6001 1 6.5 1 6.5001 0", reset="0 0", tend=9)
    L = dict(vcc=ramp + " 6 12", ovs="0 0 0.5 0 0.5001 0.2 0.505 0.2 0.5051 0", mute="0 0 1.5 0 1.5001 1 2.0 1 2.0001 0", reset="0 0 3 0 3.0001 1 3.2 1 3.2001 0", tend=5)
    runs = list(ex.map(_logic, [("AUTO, Q5 threshold 2.1 V", False, 2.1, A), ("LATCH", True, 2.1, L), ("AUTO, Q5 threshold 0.8 V", False, 0.8, A), ("AUTO, Q5 threshold 3.0 V", False, 3.0, A)]))
    R = {}; ION = 0.5*12/1028
    for r in runs:
        t = r['t']; on = r['icoil'] > ION                      # "K7 driven": coil current above half its nominal value
        m = dict(coil_on_after_power_up_s=cross(t, r['icoil'], ION, True), vr25=float(r['vr25'][(t > 1) & (t < 1.1)].mean()), vlog=float(r['vlog'][(t > 1) & (t < 1.1)].mean()), coil_mA=float(r['icoil'][(t > 0.3) & (t < 0.4)].mean()*1e3))
        m['trip1_gate_low_s'] = cross(t, r['g7'], 2.0, False, 0.5); m['trip1_coil_off_s'] = cross(t, r['icoil'], ION, False, 0.5); m['trip1_coil_back_s'] = cross(t, r['icoil'], ION, True, 0.51)
        m['kc7_peak_V'] = float(r['kc7'].max())
        if not r['latch']:
            m['hold_s'] = None if m['trip1_coil_back_s'] is None else m['trip1_coil_back_s'] - 0.5
            m['mute_coil_off_s'] = cross(t, r['icoil'], ION, False, 3.0); m['mute_release_coil_on_s'] = cross(t, r['icoil'], ION, True, 3.5)
            m['trip2_coil_back_s'] = cross(t, r['icoil'], ION, True, 4.51)          # second trip at 4.5 s with mute held from 4.6 to 6.5 s: must not come back before 6.5 s
            m['brownout_coil_off_s'] = cross(t, r['icoil'], ION, False, 7.0); m['brownout_coil_back_s'] = cross(t, r['icoil'], ION, True, 7.3)
            m['on_during_brownout'] = bool(on[(t > 7.05) & (t < 7.29)].any()); m['on_during_mute'] = bool(on[(t > 3.02) & (t < 3.49)].any()); m['on_during_hold_or_mute2'] = bool(on[(t > 4.52) & (t < 6.49)].any())
        else:
            m['on_while_latched_before_reset'] = bool(on[(t > 0.52) & (t < 2.99)].any()); m['coil_back_after_reset_s'] = cross(t, r['icoil'], ION, True, 3.0); m['on_at_end'] = bool(on[t > 4.9].all())
        R[r['case']] = m
    save("logic", R); print(json.dumps(R, indent=1, default=float))
    plt = plt_(); fig, ax = plt.subplots(2, 1, figsize=(12, 7))
    for a, r in zip(ax, runs[:2]):
        t = r['t']; a.plot(t, r['vcc'], label="12 V rail"); a.plot(t, r['ct'], label="hold node CT"); a.plot(t, r['gate'], label="permission node GATE"); a.plot(t, r['icoil']*1e3, label="K7 coil current, mA"); a.plot(t, r['ovs']*20, label="sense input x20")
        a.set_title(r['case'] + " (behavioural models)", fontsize=9); a.set_xlabel("s"); a.grid(alpha=0.3); a.legend(fontsize=7, ncol=5, loc="upper right")
    fig.tight_layout(); fig.savefig(f"{PLOTS}/protection_logic.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- overload trip timing with RF (front end + logic + coil)
def _trip(a):
    att, pdbm, f, vto, vosa, zener = a; vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/tr_{os.getpid()}.txt"; t0 = 2e-3
    rf = fe_small(att) + f"BS src 0 V = time > {t0} ? {vpk}*sin(6.283185307*{f}*(time-{t0})) : 0\nRS src in 50\n"
    net = "* trip\n" + logic_net(False, vto, vosa, rf=rf) + "VCC vcc 0 12\nVM mctl 0 0\nVR rctl 0 0\n"
    if not zener: net = net.replace("D21 urly kz7 DZ15", "RD21 urly kz7 0.01")
    nodes = "v(ovs) v(tripn) v(gate) v(g7) v(gq5) i(LK7) v(kc7) v(ct) v(n1)"
    run(net + f".options reltol=1e-4 method=gear maxord=2 cshunt=1e-14\n.control\ntran {1/f/60} {t0 + 6e-3} 0 {1/f/60}\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn)[::4]; os.remove(fn); t = d[:, 0] - t0; ovs, tripn, gate, g7, gq5, ic, kc7, ct, n1 = d[:, 1:10].T
    r = dict(att=att, pin=pdbm, f=f, vto=vto, vos_mV=vosa*1e3, zener=zener, t_detect_ms=None, t_coil_20pct_ms=None)
    td = cross(t, tripn, 6.0, False); tg = cross(t, gq5, vto, False); tc = cross(t, ic, 0.2*0.0116, False)
    r.update(t_detect_ms=None if td is None else td*1e3, t_gate_below_threshold_ms=None if tg is None else tg*1e3, t_coil_20pct_ms=None if tc is None else tc*1e3, kc7_peak_V=float(kc7.max()), ct_min_V=float(ct.min()),
             ovs_final_mV=float(ovs[-200:].mean()*1e3), clamp_node_Vpk=float(abs(n1).max()))
    if (att, pdbm, zener, vto, vosa) == (0, 24, True, 2.1, 0.0):
        plt = plt_(); fig, ax = plt.subplots(figsize=(10, 4.4)); ax.plot(t*1e3, ovs*100, label="sense OVS x100, V"); ax.plot(t*1e3, tripn, label="detector output"); ax.plot(t*1e3, gq5, label="Q5 gate"); ax.plot(t*1e3, ic*1e3, label="K7 coil current, mA"); ax.plot(t*1e3, ct, label="hold node CT")
        ax.set_xlabel("ms after the carrier is applied"); ax.set_xlim(-0.5, 6); ax.grid(alpha=0.3); ax.legend(fontsize=8); ax.set_title("Rev E.1 SIMULATED trip at +24 dBm, pad out (behavioural comparator; 0.7 H coil assumed; contact motion not modelled)", fontsize=9)
        fig.tight_layout(); fig.savefig(f"{PLOTS}/trip_timing.png", dpi=110); plt.close(fig)
    return r
def part_trip(ex):
    F = 200e3      # the sense is an average of the clamp current, the same at 100 kHz and 1.8 MHz in part "sense"; a low carrier keeps the run short
    cases = [(0, p, F, 2.1, 0.0, True) for p in (20, 21, 22, 24, 30)] + [(1, p, F, 2.1, 0.0, True) for p in (30, 31, 32, 36)] + [(0, 21, F, 2.1, 0.009, True), (0, 20, F, 2.1, -0.009, True), (0, 24, F, 2.1, 0.0, False)]
    R = list(ex.map(_trip, cases)); save("trip", R)
    for r in R: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)

# ---------------------------------------------------------------- power-up and power-down of the amplifier
def part_power(ex):
    P = P_(dict()); net = mc2.build(P); assert "VCC vreg 0 12" in net
    fn = "/tmp/pw.txt"; nodes = "v(vcc) v(p1) v(p5) v(e2q) v(vref) v(e1)"
    run("* power\n" + net.replace("VCC vreg 0 12", "VCC vreg 0 PWL(0 0 5m 0 25m 12 400m 12 420m 0 900m 0)") + "VS src 0 0\nRS src in 50\n" + mc2.terms(8) +
        f".options reltol=1e-4 method=gear\n.control\ntran 50u 0.9 0 200u uic\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn); t = d[:, 0]; vcc, p1, p5, e2q, vref, e1 = d[:, 1:7].T
    R = dict(ramp="0 to 12 V in 20 ms, down in 20 ms (the real regulator and its 470 uF reservoir will be slower)", out1_peak_mV_up=float(abs(p1[t < 0.4]).max()*1e3), out1_peak_mV_down=float(abs(p1[t >= 0.4]).max()*1e3),
             out5_peak_mV=float(abs(p5).max()*1e3), settle_ms=float(t[np.where(abs(e1 - e1[(t > 0.3) & (t < 0.39)].mean()) > 0.05)[0][np.where(abs(e1 - e1[(t > 0.3) & (t < 0.39)].mean()) > 0.05)[0] < np.searchsorted(t, 0.39)][-1]]*1e3 - 5),
             ve_port_final=float(e1[(t > 0.3) & (t < 0.39)].mean()), vref_final=float(vref[(t > 0.3) & (t < 0.39)].mean()))
    save("power", R); print(R)
    plt = plt_(); fig, ax = plt.subplots(figsize=(10, 4)); ax.plot(t*1e3, vcc, label="12 V rail"); ax.plot(t*1e3, e1, label="port 1 emitter"); ax.plot(t*1e3, p1*10, label="OUT 1 into 50 ohm, x10"); ax.plot(t*1e3, vref, label="sink reference")
    ax.set_xlabel("ms"); ax.grid(alpha=0.3); ax.legend(fontsize=8); ax.set_title("Rev E.1 SIMULATED power-up and power-down of the amplifier (ideal ramp)", fontsize=9); fig.tight_layout(); fig.savefig(f"{PLOTS}/power_transient.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- two-port prototype (ports 1 and 5 fitted) and long diode tracks
def part_twoport(ex):
    R = {}
    for n in (2, 8):
        P = P_(dict(), N=n); pw, o = mc2.power(P); a = mc2.ac(P, [1e6, 7e6, 30e6])
        R[f"{n} ports"] = dict(i_amp_mA=abs(o['vcc#branch'])*1e3, vref=o['vref'], port_mA=o['sep1']/P['RSEP']*1e3, tp_port_V=o['sep1'], driver_mA=o['sed']/P['RSED']*1e3, ve1q=o['e1q'], ve2q=o['e2q'], ve_port=o['e1'],
                               gain=a['gain_dB'], s11=a['s11_dB'], iso_1_to_2=a['iso_adj_dB'])
    save("twoport", R); print(json.dumps(R, indent=1, default=float))
def part_nodbe(ex):
    """Does adding the base-emitter protection diodes cost linearity? Same two-tone run with and without them."""
    R = list(ex.map(_tt, [("with D26 and D27", dict(), 7.0e6, 7.2e6, 0, {}), ("without D26 and D27", dict(), 7.0e6, 7.2e6, 0, dict(NODBE=1)), ("with, 28 MHz", dict(), 28.0e6, 28.2e6, 0, {}), ("without, 28 MHz", dict(), 28.0e6, 28.2e6, 0, dict(NODBE=1)),
                          ("no front end at all (amplifier only), with", None, 7.0e6, 7.2e6, 0, {})]))
    save("nodbe", R)
    for r in R: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k in ('case', 'f1', 'fund', 'im3', 'iip3', 'iip2', 'iip2_diff', 'error')})
def _stub(a):
    name, upd = a; P = P_(dict(), **upd)
    try: w = stab.screen(P, name); return dict(case=name, min_re_z_ohm=float(w[0]), f_MHz=float(w[1]/1e6), where=w[2])
    except Exception as e: return dict(case=name, error=str(e)[-200:])
def part_stubs(ex):
    R = list(ex.map(_stub, [("diodes at the pads (as simulated elsewhere)", {}), ("40 nH of track to each protection diode", dict(LDB=40e-9)), ("100 nH of track to each protection diode", dict(LDB=100e-9))]))
    save("stubs", R)
    for r in R: print(r)

if __name__ == '__main__':
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for part in sys.argv[1:]:
            print(f"==== {part}", flush=True); globals()["part_" + part](ex)
