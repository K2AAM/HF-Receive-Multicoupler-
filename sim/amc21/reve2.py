#!/usr/bin/env python3
"""Revision E.2 simulation suite. Every analysis is run on the E.2 netlist (mc2.build: K5, K7 with both poles in series, 1 W pad
values, clamp sense network, K6 at OUT 1), so that all figures in docs/amc21-revE2.md come from one revision. Nothing is carried over.

SIMULATED with approximate transistor models and ASSUMED parasitics (mc2.RELAY, RAIL_*, LED_*, TRK_*; estimates, not measurements).
The LM339, TL431, 2N7000, relay coil and relay contact motion in the protection runs are simple behavioural models written for this file.
New in E.2: stab (track parasitics from the routed board, every kick case reported, extended solver ladder), stress (component stress under
overload), sense at 28 MHz with two diode recovery times, bypass (R55 termination, JP2 on / off), logic (LATCH default, reset during mute,
brownout while latched, power cycling), mute (timing budget), trip (power-up into an overload, closed loop with K7), trk (effect of the tracks),
d28 (what the sink clamp diode costs in normal operation), osc (the oscillation the track model shows with D26 and D27 fitted, its cause,
and every remedy tried), stressnd (the stress runs with D26 and D27 left out).
Usage: python3 reve2.py part [part ...]
Results: results_e2_<part>.json and plots_e2/*.png"""
import mc2, stab, copy, json, os, sys, re, itertools, numpy as np
from amc import run
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); PLOTS = os.path.join(HERE, "plots_e2"); os.makedirs(PLOTS, exist_ok=True)
def P_(fe=None, **k):
    P = copy.deepcopy(mc2.BASE); P.update(mc2.E2); P.update(k); P['FE'] = dict() if fe is None else fe      # mc2.BASE is now the E.3 circuit: this file stays on the E.2 values
    return P
def save(part, obj): json.dump(obj, open(os.path.join(HERE, f"results_e2_{part}.json"), "w"), indent=1, default=float)
def db(x): return 20*np.log10(abs(x) + 1e-15)
def plt_():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; return plt
COMBOS = list(itertools.product((0, 1), repeat=3))
def trk_board(which="E2"):
    """Track lengths round Q1 / Q2 for mc2.driver_tracks, from the routed board (hardware/amc21/tracelen_rev<which>.json, written by tracelen.py)."""
    if which == "E1": return dict(mc2.TRK_E1)
    L = json.load(open(os.path.join(HERE, "..", "..", "hardware", "amc21", "tracelen_revE2.json"))); p = lambda net, k: L[net]["paths_mm"][k]
    e1, b1, e2 = L["E1Q"]["paths_mm"], L["B1C"]["paths_mm"], L["E2Q"]["paths_mm"]
    T = dict(e1_d26=e1["Q1 emitter to D26 anode"], d26_r4=b1["D26 cathode to R4 (Q1 base stopper)"], r4_b1=p("B1Q", "R4 to Q1 base"), b1c_rest=b1["R4 to C14 (coupling capacitor from T1)"],
             e1_r5=e1["Q1 emitter to R5"] - e1["Q1 emitter to D26 anode"], e1_d27=e1["Q1 emitter to D27 cathode"] - e1["Q1 emitter to D26 anode"], d27_r6=e1["Q1 emitter to R6 (Q2 base stopper)"] - e1["Q1 emitter to D27 cathode"],
             r6_b2=p("B2Q", "R6 to Q2 base"), e2_d27=e2["Q2 emitter to D27 anode"], e2_rest=max(e2["Q2 emitter to C16 (bus coupling capacitor)"], e2["Q2 emitter to Q3 collector (current sink)"]),
             e1_tp=e1["Q1 emitter to test point TP4"] - e1["Q1 emitter to R6 (Q2 base stopper)"], e1_tp_at='e1c', e2_tp=1.9)
    # in the model R5 and D27 branch at D26's anode pad, R6 follows D27's cathode pad and TP4 hangs on R6's pad, which is how the fixed copper is laid; a negative difference would mean the router did otherwise
    assert min(v for v in T.values() if not isinstance(v, str)) >= 0, T
    return T
def ld28():
    """Loop inductance in series with the sink clamp D28: its two tracks (from the routed board) plus its leads."""
    L = json.load(open(os.path.join(HERE, "..", "..", "hardware", "amc21", "tracelen_revE2.json")))
    return (L["E2Q"]["paths_mm"]["Q3 collector to D28 cathode (sink clamp, rev E.2)"] + L["SBD"]["paths_mm"]["Q3 base to D28 anode (sink clamp, rev E.2)"])*mc2.TRK_L + mc2.LEAD_L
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
    fig.suptitle("Rev E.2 SIMULATED response, all eight pad / filter states"); fig.tight_layout(); fig.savefig(f"{PLOTS}/response.png", dpi=110); plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    ax[0].semilogx(F/1e6, base['gain']); ax[0].set_xlim(0.01, 100); ax[0].set_ylim(-3, 0.5); ax[0].set_ylabel("gain, all out, dB (expanded)")
    for r in R['iso']: ax[1].semilogx(Fi/1e6, r['adj'], label=f"OUT 1 to OUT 2, {r['cadj']*1e12:g} pF jack-to-jack")
    ax[1].semilogx(Fi/1e6, R['iso'][0]['far'], "--", label="OUT 1 to OUT 8"); ax[1].semilogx(Fi/1e6, R['iso'][0]['p4_to_p5'], ":", label="OUT 4 to OUT 5 (across the bus halves)")
    ax[1].axhline(40, color="k", lw=0.6, ls=":"); ax[1].set_ylabel("isolation, dB"); ax[1].legend(fontsize=7)
    for a in ax: a.set_xlabel("MHz"); a.grid(True, which="both", alpha=0.3)
    fig.suptitle("Rev E.2 SIMULATED passband and isolation. Isolation above about 60 dB is set by assumed stray coupling, not by the circuit"); fig.tight_layout(); fig.savefig(f"{PLOTS}/passband_isolation.png", dpi=110); plt.close(fig)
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
    # In hard clipping (2 dB or more past the 1 dB point) the strict two-tone solver settings crawl; the stress-run settings are used there. They read the fundamental to well under 0.1 dB
    hard = pdbm - 10*fe.get('att', 0) >= 18; opt = STRESS_OPT if hard else mc2.TRAN_OPT
    try:
        run("* single tone\n" + mc2.build(P) + f"VS src 0 SIN(0 {vpk} {f})\nRS src in 50\n" + mc2.terms(8) +
            f"{opt}\n.control\ntran {dt} {30e-6+n*T} {30e-6} {dt}\nlinearize v(p1)\nset wr_singlescale\nwrdata {fn} v(p1)\n.endc\n.end\n")
    except Exception as e: return dict(att=fe.get('att', 0), f=f, pin=pdbm, error=str(e)[-120:])
    d = np.loadtxt(fn); os.remove(fn); k = int(round(n*T/dt)); t = d[:k, 0]; v = d[:k, 1] - d[:k, 1].mean()
    amp = lambda ff: 2*abs(np.mean(v*np.exp(-2j*np.pi*ff*(t - t[0])))); dbm = lambda x: 10*np.log10(x**2/2/50/1e-3 + 1e-30)
    return dict(att=fe.get('att', 0), f=f, pin=pdbm, fund=dbm(amp(f)), hd2=dbm(amp(2*f)), hd3=dbm(amp(3*f)), solver="stress-run settings" if hard else "two-tone settings")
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

# ---------------------------------------------------------------- stability (track parasitics, all kick cases)
KICK_LADDER = [("trapezoidal, reltol 1e-4, 5 ps", ".options reltol=1e-4", "5p"), ("Gear 2, 5 ps", ".options reltol=1e-4 method=gear maxord=2", "5p"), ("trapezoidal, 2 ps", ".options reltol=1e-4", "2p"),
               ("Gear 2, 1 fF per node, 5 ps", ".options reltol=1e-4 method=gear maxord=2 cshunt=1e-15", "5p"), ("Gear 2, 1 fF per node, 2 ps", ".options reltol=1e-4 method=gear maxord=2 cshunt=1e-15", "2p"),
               ("Gear 2, 10 fF per node, 5 ps", ".options reltol=1e-4 method=gear maxord=2 cshunt=1e-14", "5p")]
KICK_IN = (("LS in ina 1u\nRS ina 0 1e6\n", "inductive"), ("RS in 0 1e6\n", "open"), ("RS in 0 50\n", "50"))
def kick_one(P, inp, ld, every=False):
    """One kick case: 20 mA, 0.5 ns pulse into the bus; ringing 50-60 ns after it over ringing 5-15 ns after it, worst of six nodes. Tries each solver setting in turn
    (all of them if every=True) and reports which ones ran. A setting that stops is retried with other stop times, because ngspice sometimes aborts on the last step."""
    nodes = "v(p1) v(e1) v(e2q) v(ta1) v(b1q) v(e1q)"; fn = f"/tmp/k2_{os.getpid()}.txt"; got = []
    net = "* kick\n" + mc2.build(P) + inp + stab.loads(P['N'], ld) + "IK 0 ta1 PULSE(0 20m 1n 0.1n 0.1n 0.5n 1)\n"
    for label, opt, step in KICK_LADDER:
        ok = False; err = ""
        for ts in ('61n', '60n', '62n', '63n', '64n'):
            try: run(net + opt + f"\n.control\ntran {step} {ts} 0 {step}\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n"); ok = True; break
            except RuntimeError as e: err = str(e)
        if not ok:
            m = re.search(r"time = ([-0-9.e+]+)", err); got.append(dict(setting=label, ran=False, stopped_at_s=float(m.group(1)) if m else None)); continue
        d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]; e = (t > 5e-9) & (t < 15e-9); l = (t > 50e-9) & (t < 60e-9)
        got.append(dict(setting=label, ran=True, late_over_early=float(max(np.ptp(d[l, k])/max(np.ptp(d[e, k]), 1e-12) for k in range(1, d.shape[1]))), early_pp_mV=float(max(np.ptp(d[e, k]) for k in range(1, d.shape[1]))*1e3)))
        if not every: break
    return got
def _stab(a):
    name, fe, upd = a; P = P_(fe, **upd); r = dict(case=name)
    try: w = stab.screen(P, name); r.update(min_re_z_ohm=float(w[0]), f_MHz=float(w[1]/1e6), where=w[2])
    except Exception as e: r.update(screen_error=str(e)[-200:])
    K = {}
    for inp, il in KICK_IN:
        for ld in ('50', 'open', 'cap', 'short'):
            g = kick_one(P, inp, ld); ok = [x for x in g if x['ran']]
            K[f"input {il}, loads {ld}"] = dict(late_over_early=ok[0]['late_over_early'] if ok else None, setting=ok[0]['setting'] if ok else None, settings_that_stopped=[x['setting'] for x in g if not x['ran']])
    r['kick'] = K; v = [x['late_over_early'] for x in K.values() if x['late_over_early'] is not None]
    r.update(kick_worst=max(v) if v else None, kick_cases_run=len(v), kick_cases_not_converged=[k for k, x in K.items() if x['late_over_early'] is None], kick_cases_needing_fallback={k: x['setting'] for k, x in K.items() if x['settings_that_stopped'] and x['late_over_early'] is not None})
    return r
def _kickall(a):
    name, fe, upd, inp, il, ld = a; return dict(case=name, kick=f"input {il}, loads {ld}", settings=kick_one(P_(fe, **upd), inp, ld, every=True))
def part_stab(ex):
    T2, T1 = trk_board("E2"), trk_board("E1"); full = dict(att=1, bsf=1, hpf=1); B = dict(TRK=T2, LD28=ld28())      # E.2 as routed: driver tracks and the D28 loop
    ND = dict(B, NODBE=1)      # D26 and D27 left out
    cases = [("D26, D27 out: everything bypassed", dict(), ND), ("D26, D27 out: pad and both filters in", full, ND), ("D26, D27 out: AM reject in", dict(bsf=1), ND), ("D26, D27 out: HPF in", dict(hpf=1), ND),
             ("D26, D27 out: everything bypassed, 60 C", dict(), dict(ND, TEMP=60)), ("D26, D27 out: everything bypassed, -10 C", dict(), dict(ND, TEMP=-10)), ("D26, D27 out: rail 12.6 V", dict(), dict(ND, VCC=12.6)),
             ("D26, D27 out: track lengths doubled", dict(), dict(TRK={k: (v if isinstance(v, str) else 2*v) for k, v in T2.items()}, LD28=2*ld28(), NODBE=1)), ("D26, D27 out: D28 also out", dict(), dict(TRK=T2, NOBAKER=1, NODBE=1)),
             ("D26, D27 FITTED: everything bypassed", dict(), B), ("D26, D27 FITTED: rev E.1 track lengths, no D28", dict(), dict(TRK=T1, NOBAKER=1)), ("D26, D27 fitted, no track model (the E.1 method)", dict(), {})]
    R = dict(track_model=dict(L_nH_per_mm=mc2.TRK_L*1e9, C_pF_per_mm=mc2.TRK_C*1e12, lead_nH=mc2.LEAD_L*1e9, E2_mm=T2, E1_mm=T1, D28_loop_nH=ld28()*1e9), cases=list(ex.map(_stab, cases)))
    # the case that did not converge in rev E.1 (pad and both filters in, inductive source, capacitive loads): every solver setting, with and without the track model
    R['e1_nonconvergent_case'] = list(ex.map(_kickall, [("pad and both filters in, no track model, no D28 (the E.1 circuit)", full, dict(NOBAKER=1), KICK_IN[0][0], "inductive", "cap"), ("pad and both filters in, no track model", full, {}, KICK_IN[0][0], "inductive", "cap"),
                                                        ("pad and both filters in, E.2 tracks, D26 and D27 out", full, ND, KICK_IN[0][0], "inductive", "cap")]))
    save("stab", R)
    for r in R['cases']: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != 'kick'}, flush=True)
    for r in R['e1_nonconvergent_case']: print(r['case'], "|", r['kick'], [(x['setting'], round(x['late_over_early'], 5) if x['ran'] else f"stopped at {x['stopped_at_s']}") for x in r['settings']])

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

# ---------------------------------------------------------------- power-off bypass (passive), rev E.2 wiring
def part_bypass(ex):
    K = mc2.RELAY; F = np.logspace(4, 8, 97); R = {}; LINE = "T1 d 0 e 0 Z0={z0} TD=0.64n\n"      # 110 mm of 0.4 mm track over the plane: ASSUMED 120 ohm, 0.64 ns
    def off_on(z0):
        # unpowered, JP2 on 1-2 (bypass ON): ANT A jack, gas tube, K1 released, K5 released, JP2, line, K6 released, OUT 1 jack. K5's second pole and its open contact hang on the path (3 pF);
        # K6's open contacts look into R55 (51 ohm) and the dead port 1 output (1 pF + 50 ohm).
        s = f"VS src 0 AC 2\nRS src a 50\nCGDT a 0 1p\nRK1 a k1 {K['RC']}\nLK1 k1 b {K['LC']}\nCN1 b 0 2p\nRK5 b k5 {K['RC']}\nLK5 k5 c {K['LC']}\nCO5 b 0 1p\nCN5 c 0 3p\nLJP c d 3n\nCJP d 0 0.5p\n"
        return s + LINE.format(z0=z0) + f"CN6 e 0 2p\nCO6T e t 1p\nRT55 t 0 51\nRK6 e k6 {K['RC']}\nLK6 k6 o {K['LC']}\nCO6 o x 1p\nRX x 0 50\nCJ o 0 2p\nRL o 0 50\n"
    def off_off(z0):
        # unpowered, JP2 on 2-3 (bypass OFF, default): the antenna path ends at JP2 pin 1; pin 2 (line) is tied to pin 3 (ground). Coupling is pin 1 to pin 2 across the shunt: ASSUMED 0.5 pF
        s = f"VS src 0 AC 2\nRS src a 50\nCGDT a 0 1p\nRK1 a k1 {K['RC']}\nLK1 k1 b {K['LC']}\nCN1 b 0 2p\nRK5 b k5 {K['RC']}\nLK5 k5 c {K['LC']}\nCO5 b 0 1p\nCN5 c 0 3p\nLJP c d0 3n\nCJP d0 d 0.5p\nLG d 0 4n\n"
        return s + LINE.format(z0=z0) + f"RZD d0 0 1e9\nRZE e 0 1e9\nCN6 e 0 2p\nRK6 e k6 {K['RC']}\nLK6 k6 o {K['LC']}\nCO6 o x 1p\nRX x 0 50\nCJ o 0 2p\nRL o 0 50\n"
    def powered(jp):
        # powered: antenna jack to OUT 1 jack round the amplifier. K5 open contact (1 pF) into the line; line ends in R55 through K6 pole 1 (closed); K6 pole 2 open contact (1 pF) to the jack.
        # jp 'on': line continuous from K5; 'off': line grounded at JP2 and K5's side is a stub
        s = "VS src 0 AC 2\nRS src a 50\nRLA a 0 50\nCO5 a c 1p\nCN5 c 0 3p\n" + ("LJP c d 3n\n" if jp == 'on' else "LJP c d0 3n\nCJP d0 d 0.5p\nLG d 0 4n\n")
        return s + LINE.format(z0=120) + f"RZC c 0 1e9\nRZD d 0 1e9\nRZE e 0 1e9\nCN6 e 0 2p\nRK6 e k6 {K['RC']}\nLK6 k6 t {K['LC']}\nRT55 t 0 51\nCO6 e o 1p\nRL o 0 25\n"       # the jack sees its load in parallel with the amplifier's 50 ohm output
    for z0 in (90, 120, 150):
        v = mc2.acs("* bypass on\n" + off_on(z0), F, "v(o) v(a)"); R[f"Z0 {z0}"] = dict(f=list(F), loss=[-db(x[0]) for x in v], s11=[db(x[1]-1) for x in v])
    inband = (F >= 1e4) & (F <= 30e6)
    R['summary'] = {k: dict(loss_max_to_30MHz=float(np.array(r['loss'])[inband].max()), s11_worst_to_30MHz=float(np.array(r['s11'])[inband].max()), loss_50MHz=float(np.interp(5e7, F, r['loss']))) for k, r in R.items() if k.startswith("Z0")}
    FS = [1e5, 1e6, 7e6, 30e6]
    v = mc2.acs("* bypass off\n" + off_off(120), FS, "v(o) v(a)"); R['unpowered_JP2_off'] = dict(f_MHz=[x/1e6 for x in FS], antenna_to_out1_dB=[db(x[0]) for x in v], antenna_s11_dB=[db(x[1]-1) for x in v],
                                                                                                note="antenna open-circuited at JP2 (S11 near 0 dB is the intended result); coupling 0.5 pF across the jumper, ASSUMED")
    for jp in ('on', 'off'):
        v = mc2.acs("* leak\n" + powered(jp), FS, "v(o) v(a)"); R[f'powered_leakage_JP2_{jp}'] = dict(f_MHz=[x/1e6 for x in FS], antenna_jack_to_out1_jack_dB=[db(x[0]/x[1]) for x in v], note="open contacts 1 pF each (ASSUMED); compare the amplifier path at about -1 dB")
    # K7 released (trip, mute, undervoltage): what still reaches the amplifier input through the two open contacts in series. 1 pF per open contact and 2 pF on the node between them (ASSUMED)
    v = mc2.acs("* k7 open\nVS src 0 AC 2\nRS src a 50\nCO7A a m 1p\nCNM m 0 2p\nRZM m 0 1e9\nCO7B m o 1p\nRL o 0 50\n", FS, "v(o) v(a)")
    R['k7_released'] = dict(f_MHz=[x/1e6 for x in FS], antenna_to_amplifier_input_dB=[db(x[0]) for x in v], antenna_s11_dB=[db(x[1]-1) for x in v], note="two open contacts in series, 1 pF each, 2 pF between them (ASSUMED); board coupling round the relay is not modelled")
    save("bypass", R); print(json.dumps({k: v for k, v in R.items() if not k.startswith("Z0")}, indent=1, default=float))
    plt = plt_(); fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for k, r in R.items():
        if k.startswith("Z0"): ax[0].semilogx(F/1e6, r['loss'], label=f"line {k[3:]} ohm"); ax[1].semilogx(F/1e6, r['s11'], label=f"line {k[3:]} ohm")
    ax[0].set_ylabel("insertion loss ANT A to OUT 1, dB"); ax[1].set_ylabel("return loss S11, dB")
    for a in ax: a.set_xlabel("MHz"); a.grid(True, which="both", alpha=0.3); a.legend(fontsize=8)
    fig.suptitle("Rev E.2 SIMULATED power-off bypass path, JP2 on 1-2 (line impedance is an assumption)"); fig.tight_layout(); fig.savefig(f"{PLOTS}/bypass.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- overload: clamp sense level, attenuator and clamp dissipation
D4148 = ".model D4148 D(IS=2.52n RS=0.568 N=1.752 CJO=4p M=0.4 TT=20n BV=100 IBV=100u)\n"
def fe_small(att, load="RLD n1 0 50\n", sense=True, tt="20n", k7="closed"):
    """Antenna jack to the clamp node only (no filters or amplifier): 50 ohm stands for everything after the clamp, which is true inside the passband."""
    s = D4148.replace("TT=20n", f"TT={tt}") + "CGDT in 0 1p\n" + mc2._closed('A', 'in', 'na') + mc2._closed('B5', 'na', 'nb')
    if k7 == "closed": s += mc2._closed('B7', 'nb', 'nm') + mc2._closed('B8', 'nm', 'n0')          # rev E.2: both poles of K7 in series
    else: s += f"SK7A nb nm kst 0 SWK\nCK7A nb nm 1p\nSK7B nm n0x kst 0 SWK\nCK7B nm n0x 1p\nVK7 n0x n0 0\nRZNM nm 0 100Meg\nRZN0 n0 0 100Meg\n"      # contacts follow node kst (see logic_net)
    if att: s += "RPI1 n0 0 200\nRPI2 n0 0 180\nRPS1 n0 n1 160\nRPS2 n0 n1 130\nRPO1 n1 0 200\nRPO2 n1 0 180\n"
    else: s += "RBY n0 n1 0.1\n"
    s += "VIC n1 dcl 0\n"
    for k in range(4): s += f"DPA{k} {'dcl' if k==0 else 'pa%d'%k} {'pa%d'%(k+1) if k<3 else 'cls'} D4148\nDPB{k} {'0' if k==0 else 'pb%d'%k} {'pb%d'%(k+1) if k<3 else 'dcl'} D4148\n"
    s += "RCS cls 0 27\nDCS cls 0 D4148\n" + ("ROV cls ovs 10k\nCOV ovs 0 47n\n" if sense else "") + load
    return s
def _sense(a):
    att, f, pdbm, load, tt = a; vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/sn_{os.getpid()}.txt"; T = 1/f; dt = T/400
    ld = {"50": "RLD n1 0 50\n", "open": "RLD n1 0 1e6\n", "short": "RLD n1 0 0.05\n", "cap": "CLD n1 0 300p\nRLD n1 0 1e6\n", "ind": "LLD n1 nl 2u\nRLD nl 0 1\n"}[load]
    nodes = "v(in) v(n0) v(n1) v(cls) i(VIC)"
    try:
        run("* sense\n" + fe_small(att, ld, sense=False, tt=tt) + f"VS src 0 SIN(0 {vpk} {f})\nRS src in 50\n.options reltol=1e-5\n.control\ntran {dt} {40*T} {20*T} {dt}\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    except Exception as e: return dict(att=att, f=f, pin=pdbm, load=load, diode_tt=tt, error=str(e)[-100:])
    d = np.loadtxt(fn); os.remove(fn); vin, n0, n1, cls, ic = d[:, 1:6].T
    r = dict(att=att, f=f, pin=pdbm, load=load, diode_tt=tt, sense_avg_mV=float(cls.mean()*1e3), sense_peak_mV=float(cls.max()*1e3), clamp_node_Vpk=float(abs(n1).max()), clamp_Ipk_mA=float(abs(ic).max()*1e3),
             string_avg_mA=float(np.abs(ic).mean()*1e3/2), diode_mW_each=float(np.mean(np.abs(ic)*np.abs(n1))*1e3/8), jack_Vrms=float(np.sqrt(np.mean(vin**2))), absorbed_W=float(np.mean(vin*(d[:, 1]*0 + (vpk*np.sin(2*np.pi*f*d[:, 0]) - vin)/50))))
    if att:
        r.update(P_in_shunt_W=float(np.mean(n0**2)/94.74), P_series_W=float(np.mean((n0 - n1)**2)/71.72), P_out_shunt_W=float(np.mean(n1**2)/94.74))
        r.update(P_R18_180_W=float(np.mean(n0**2)/180), P_R23_130_W=float(np.mean((n0 - n1)**2)/130), P_R39_180_W=float(np.mean(n1**2)/180))
    return r
def part_sense(ex):
    """diode_tt is the transit time in the 1N4148 model. 20 ns is the generic library value; 6 ns reproduces the 4 ns reverse recovery in the datasheets. The two bracket the HF behaviour."""
    cases = [(0, 7e6, p, "50", "20n") for p in (16, 18, 19, 20, 21, 22, 23, 24, 26, 30, 33, 37, 40)] + [(1, 7e6, p, "50", "20n") for p in (26, 28, 29, 30, 31, 32, 33, 34, 36, 40)]
    cases += [(0, f, p, "50", "20n") for f in (1e5, 1.8e6, 28e6) for p in (20, 21, 22)]
    cases += [(0, f, p, "50", tt) for tt in ("20n", "6n") for f in (1e5, 1.8e6, 7e6, 28e6) for p in (30, 33, 37, 40)] + [(0, 28e6, p, "50", "6n") for p in (20, 21, 22, 23, 24)] + [(1, 28e6, p, "50", tt) for tt in ("20n", "6n") for p in (30, 33, 37, 40)]
    cases += [(1, 7e6, p, ld, "20n") for ld in ("open", "short", "cap", "ind") for p in (30, 33)] + [(0, 7e6, 21, ld, "20n") for ld in ("open", "cap", "ind")] + [(0, 7e6, p, ld, "20n") for ld in ("open", "short") for p in (30, 37)]
    cases = list(dict.fromkeys(cases)); R = list(ex.map(_sense, cases)); save("sense", R)
    for r in R: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)

# ---------------------------------------------------------------- behavioural protection logic
LOGIC_MODELS = D4148 + """.model DZ15 D(IS=1n RS=5 N=1.5 BV=15 IBV=1m CJO=30p)
.model MQ5 NMOS(LEVEL=1 VTO={vto} KP=0.25 LAMBDA=0.01)
.model SWM SW(VT=0.5 VH=0.1 RON={ron} ROFF=1e9)
.model SWK SW(VT=0.5 VH=0.05 RON=0.05 ROFF=1e9)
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
def logic_net(latch=False, vto=2.1, vosa=0.0, rf=None, ron=1, lag=None):
    """Protection logic as built. rf = None: the sense node is driven by VOVS (logic-only run). Otherwise rf is the front-end netlist providing node 'ovs'."""
    s = LOGIC_MODELS.replace("{vto}", str(vto)).replace("{ron}", str(ron))
    # K7 contact state, closed-loop runs only (lag given): follows the coil current (operate above 75 % of nominal, release below 20 %) after a fixed lag that stands for armature travel (ASSUMED)
    if lag: s += f"BKS ksr 0 V = 0.5*(1+tanh((i(LK7) - (0.75 - 0.55*v(kst))*{12/1028:.5f})/0.2m))\nRKS ksr kst {(lag or 1e-3)/0.693/1e-9:.6g}\nCKS kst 0 1n\n"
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
    """Sequences for the E.2 defaults. L: LATCH (default). A: AUTO (option). B: a latched trip through supply dips. C: power cycling and slow supply ramps."""
    ramp = "0 0 50m 0 60m 12"; burst = lambda t, w=5e-3: f" {t} 0 {t+1e-4} 0.2 {t+w} 0.2 {t+w+1e-4} 0"; pulse = lambda a, b: f" {a} 0 {a+1e-4} 1 {b} 1 {b+1e-4} 0"
    L = dict(vcc=ramp + " 10 12", ovs="0 0" + burst(0.5) + burst(5.0) + burst(8.5, 50e-3), mute="0 0" + pulse(1.5, 4.0), reset="0 0" + pulse(2.5, 2.7) + pulse(7.0, 7.2) + pulse(8.0, 9.0), tend=10)
    A = dict(vcc=ramp + " 7 12 7.01 8.5 7.3 8.5 7.31 12 8.5 12 8.6 0 9 0", ovs="0 0" + burst(0.5) + burst(4.5), mute="0 0" + pulse(3.0, 3.5) + pulse(4.6, 6.5), reset="0 0", tend=9)
    B = dict(vcc=ramp + " 2.0 12 2.01 8.5 2.3 8.5 2.31 12 3.5 12 3.51 3 3.8 3 3.81 12 5.0 12 5.01 0 6.0 0 6.06 12 7 12", ovs="0 0" + burst(0.5), mute="0 0", reset="0 0", tend=7)
    C = dict(vcc=ramp + "".join(f" {1.0+0.1*k:.3f} 12 {1.001+0.1*k:.3f} 0 {1.05+0.1*k:.3f} 0 {1.051+0.1*k:.3f} 12" for k in range(5)) + " 2.0 12 4.0 0 4.5 0 6.5 12 7 12", ovs="0 0", mute="0 0", reset="0 0", tend=7)
    runs = list(ex.map(_logic, [("L: LATCH (default), Q5 threshold 2.1 V", True, 2.1, L), ("L: LATCH, Q5 threshold 0.8 V", True, 0.8, L), ("L: LATCH, Q5 threshold 3.0 V", True, 3.0, L), ("A: AUTO (option)", False, 2.1, A),
                                ("B: latched trip through supply dips", True, 2.1, B), ("C: power cycling and slow ramps", True, 2.1, C)]))
    R = {}; ION = 0.5*12/1028
    for r in runs:
        t = r['t']; on = r['icoil'] > ION; anyon = lambda a, b: bool(on[(t > a) & (t < b)].any()); allon = lambda a, b: bool(on[(t > a) & (t < b)].all()); c = r['case'][0]
        m = dict(coil_on_after_power_up_s=cross(t, r['icoil'], ION, True), vr25=float(r['vr25'][(t > 0.3) & (t < 0.4)].mean()), vlog=float(r['vlog'][(t > 0.3) & (t < 0.4)].mean()), coil_mA=float(r['icoil'][(t > 0.3) & (t < 0.4)].mean()*1e3), kc7_peak_V=float(r['kc7'].max()))
        if c == 'L':
            m.update(on_before_first_trip=allon(0.3, 0.49), trip1_coil_off_ms=(cross(t, r['icoil'], ION, False, 0.5) - 0.5)*1e3, on_while_latched_0p52_to_1p5_s=anyon(0.52, 1.5),
                     on_during_mute_including_reset_pressed_at_2p5_s=anyon(1.5, 4.0), coil_back_after_mute_released_ms=None, on_between_second_trip_and_reset=anyon(5.02, 7.0), coil_back_after_reset_ms=None,
                     on_during_overload_with_reset_held=anyon(8.503, 8.549), coil_back_after_that_overload_ms=None, on_at_end=allon(9.5, 10))
            for k, t0 in (("coil_back_after_mute_released_ms", 4.0), ("coil_back_after_reset_ms", 7.0), ("coil_back_after_that_overload_ms", 8.55)):
                x = cross(t, r['icoil'], ION, True, t0); m[k] = None if x is None else (x - t0)*1e3
        elif c == 'A':
            b = cross(t, r['icoil'], ION, True, 0.51); m.update(hold_s=None if b is None else b - 0.5, mute_coil_off_ms=(cross(t, r['icoil'], ION, False, 3.0) - 3.0)*1e3, mute_release_coil_on_ms=(cross(t, r['icoil'], ION, True, 3.5) - 3.5)*1e3,
                     on_during_mute=anyon(3.02, 3.49), on_during_hold_or_second_mute=anyon(4.52, 6.49), coil_back_after_second_mute_s=cross(t, r['icoil'], ION, True, 4.51), on_during_brownout=anyon(7.05, 7.29),
                     brownout_coil_off_ms=(cross(t, r['icoil'], ION, False, 7.0) - 7.0)*1e3, brownout_coil_back_ms=(cross(t, r['icoil'], ION, True, 7.3) - 7.3)*1e3)
        elif c == 'B':
            m.update(on_while_latched=anyon(0.52, 1.99), on_during_or_after_dip_to_8p5_V=anyon(2.0, 3.49), on_during_or_after_dip_to_3_V=anyon(3.5, 4.99), on_after_full_power_cycle=allon(6.5, 7.0),
                     note="the comparator model has no supply pin, so behaviour below about 3 V on the logic rail is not credible: bench check required")
        else:
            edges = np.where(np.diff(on.astype(int)) != 0)[0]; m['coil_transitions'] = [dict(t_s=float(t[k + 1]), to="on" if on[k + 1] else "off", rail_V=float(r['vcc'][k + 1])) for k in edges]
            m['transitions_in_slow_fall_2_to_4_s'] = int(sum(1 for k in edges if 2.0 < t[k + 1] < 4.0)); m['transitions_in_slow_rise_4p5_to_6p5_s'] = int(sum(1 for k in edges if 4.5 < t[k + 1] < 6.6))
        R[r['case']] = m
    save("logic", R); print(json.dumps(R, indent=1, default=float))
    plt = plt_(); fig, ax = plt.subplots(3, 1, figsize=(12, 10))
    for a, r in zip(ax, (runs[0], runs[3], runs[5])):
        t = r['t']; a.plot(t, r['vcc'], label="12 V rail"); a.plot(t, r['ct'], label="hold node CT"); a.plot(t, r['gate'], label="permission node GATE"); a.plot(t, r['icoil']*1e3, label="K7 coil current, mA"); a.plot(t, r['ovs']*20, label="sense input x20")
        a.set_title(r['case'] + " (behavioural models)", fontsize=9); a.set_xlabel("s"); a.grid(alpha=0.3); a.legend(fontsize=7, ncol=5, loc="upper right")
    fig.tight_layout(); fig.savefig(f"{PLOTS}/protection_logic.png", dpi=110); plt.close(fig)

# ---------------------------------------------------------------- transmitter mute timing (electrical part only; armature travel is not simulated)
def _mute(a):
    vcc, vto, ron, zener = a; fn = f"/tmp/mu_{os.getpid()}.txt"; t1, t2 = 0.30, 0.40
    net = "* mute\n" + logic_net(True, vto, ron=ron).replace("OVSPWL", "0 0") + f"VCC vcc 0 PWL(0 0 20m 0 30m {vcc})\nVM mctl 0 PWL(0 0 {t1} 0 {t1+1e-6} 1 {t2} 1 {t2+1e-6} 0)\nVR rctl 0 0\n"
    if not zener: net = net.replace("D21 urly kz7 DZ15", "RD21 urly kz7 0.01")
    nodes = "v(mutef) v(gate) v(g7) v(gq5) i(LK7) v(kc7) v(mute)"
    run(net + f".options reltol=1e-4 method=gear maxord=2 cshunt=1e-13\n.control\ntran 2u 0.46 0.29 2u uic\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]; mutef, gate, g7, gq5, ic, kc7, mute = d[:, 1:8].T; I0 = float(ic[(t > 0.295) & (t < 0.2999)].mean()); ms = lambda x, t0: None if x is None else (x - t0)*1e3
    return dict(rail_V=vcc, q5_threshold_V=vto, mute_contact_ohm=ron, zener=zener, coil_mA=I0*1e3,
                assert_to_gate_low_ms=ms(cross(t, gate, 6.0, False, t1), t1), assert_to_q5_off_ms=ms(cross(t, gq5, vto, False, t1), t1), assert_to_coil_50pct_ms=ms(cross(t, ic, 0.5*I0, False, t1), t1),
                assert_to_coil_10pct_ms=ms(cross(t, ic, 0.1*I0, False, t1), t1), mute_line_low_V=float(mute[(t > t1 + 0.05) & (t < t2)].mean()), kc7_peak_V=float(kc7.max()),
                release_to_q5_on_ms=ms(cross(t, gq5, vto, True, t2), t2), release_to_coil_75pct_ms=ms(cross(t, ic, 0.75*I0, True, t2), t2), release_to_coil_90pct_ms=ms(cross(t, ic, 0.9*I0, True, t2), t2))
def part_mute(ex):
    cases = [(v, vto, 1, True) for v in (11.4, 12.0, 12.6) for vto in (0.8, 2.1, 3.0)] + [(12.0, 2.1, 1000, True), (12.0, 2.1, 1, False), (12.6, 0.8, 1, False)]
    R = list(ex.map(_mute, cases)); save("mute", R)
    for r in R: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)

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
        ax.set_xlabel("ms after the carrier is applied"); ax.set_xlim(-0.5, 6); ax.grid(alpha=0.3); ax.legend(fontsize=8); ax.set_title("Rev E.2 SIMULATED trip at +24 dBm, pad out (behavioural comparator; 0.7 H coil assumed; contact motion not modelled)", fontsize=9)
        fig.tight_layout(); fig.savefig(f"{PLOTS}/trip_timing.png", dpi=110); plt.close(fig)
    return r
def _loop(a):
    """Closed loop: the detector sits behind K7, whose contacts follow the coil current after a fixed lag (ASSUMED). The carrier is present from the start."""
    name, att, pdbm, f, latch, lag, vccpwl, tend = a; vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/lp_{os.getpid()}.txt"
    rf = fe_small(att, k7="sw") + f"BS src 0 V = {vpk}*sin(6.283185307*{f}*time)\nRS src in 50\n"
    net = "* loop\n" + logic_net(latch, 2.1, 0.0, rf=rf, lag=lag) + f"VCC vcc 0 PWL({vccpwl})\nVM mctl 0 0\nVR rctl 0 0\n"
    nodes = "v(vcc) v(kst) i(LK7) v(tripn) v(ovs) i(VK7) v(n1) v(gate)"
    run(net + f".options reltol=1e-4 method=gear maxord=2 cshunt=1e-14\n.control\ntran {1/f/50} {tend} 0 {1/f/50} uic\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]; vcc, kst, ic, tripn, ovs, ik, n1, gate = d[:, 1:9].T; cl = kst > 0.5; e = np.diff(cl.astype(int)); up = t[1:][e == 1]; dn = t[1:][e == -1]
    spans = [(float(u), float(dn[dn > u][0]) if (dn > u).any() else float(t[-1])) for u in up]
    return dict(case=name, att=att, pin=pdbm, carrier_Hz=f, latch=latch, contact_lag_ms=lag*1e3, closures=len(spans), closed_at_s=[x[0] for x in spans], closed_for_ms=[(x[1] - x[0])*1e3 for x in spans],
                rail_V_at_first_closure=float(np.interp(spans[0][0], t, vcc)) if spans else None, contact_Ipk_A_while_closed=float(abs(ik[cl]).max()) if cl.any() else 0.0, clamp_node_Vpk=float(abs(n1).max()), closed_at_end=bool(cl[-1]),
                conducting_ms_total=float(sum(x[1] - x[0] for x in spans)*1e3))
def part_trip(ex):
    F = 200e3      # the sense is an average of the clamp current, the same at 100 kHz and 1.8 MHz in part "sense"; a low carrier keeps the run short
    cases = [(0, p, F, 2.1, 0.0, True) for p in (20, 21, 22, 24, 30, 37)] + [(1, p, F, 2.1, 0.0, True) for p in (30, 31, 32, 36)] + [(0, 21, F, 2.1, 0.009, True), (0, 20, F, 2.1, -0.009, True), (0, 24, F, 2.1, 0.0, False)]
    R = dict(open_loop=list(ex.map(_trip, cases)))
    for r in R['open_loop']: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    up = "0 0 5m 0 25m 12"; on = "0 12"
    loops = [("power-up into +30 dBm, LATCH (default)", 0, 30, F, True, 1e-3, up, 0.12), ("power-up into +37 dBm, LATCH", 0, 37, F, True, 1e-3, up, 0.12), ("power-up into +30 dBm, LATCH, 3 ms contact lag", 0, 30, F, True, 3e-3, up, 0.12),
             ("slow power-up (2 s ramp) into +30 dBm, LATCH", 0, 30, 20e3, True, 1e-3, "0 0 2 12", 2.6), ("power-up into +30 dBm, AUTO: retries", 0, 30, 20e3, False, 1e-3, up, 3.3), ("power-up into +36 dBm with the pad in, LATCH", 1, 36, F, True, 1e-3, up, 0.12),
             ("power-up into +19 dBm (below the trip level), LATCH", 0, 19, F, True, 1e-3, up, 0.12)]
    R['closed_loop'] = list(ex.map(_loop, loops)); save("trip", R)
    for r in R['closed_loop']: print({k: (round(v, 3) if isinstance(v, float) else [round(x, 4) for x in v] if isinstance(v, list) else v) for k, v in r.items()}, flush=True)

# ---------------------------------------------------------------- component stress under overload (full amplifier netlist)
STRESS_OPT = ".options reltol=1e-4 abstol=1e-11 vntol=1e-7 method=gear maxord=2 cshunt=1e-14"      # looser than the two-tone runs: these read volts and milliamps, not -100 dBc products
AE_T1 = 27e-6       # m2. ESTIMATED from the catalogue dimensions of Fair-Rite 2873000202: centre web (5.7 - 3.8 mm) x 14.35 mm long, which carries the flux of both holes. Not a maker's figure
def probes(net):
    """Zero-volt sources to read the currents of Q1, Q2, the port 1 follower, D26, D27 and the clamp."""
    for a, b in (("XQ1 vcd b1q e1q", "VPC1 vcd c1p 0\nVPB1 b1q b1p 0\nXQ1 c1p b1p e1q"), ("XQ2 vcd b2q e2q", "VPC2 vcd c2p 0\nVPB2 b2q b2p 0\nXQ2 c2p b2p e2q"), ("XQP1 vc1 b1 e1", "VPCP vc1 cpp 0\nVPBP b1 bpp 0\nXQP1 cpp bpp e1"),
                 ("DBE1 e1q b1c D4148P", "RPD1 e1q d1a 0.1\nDBE1 d1a b1c D4148P"), ("DBE2 e2q e1q D4148P", "RPD2 e2q d2a 0.1\nDBE2 d2a e1q D4148P")):      # 0.1 ohm sense resistors for the diodes; the clamp link RKD is 1 mohm
        if a.startswith("DBE") and a not in net: net += f"RPD{a[3]} e{a[3]}q d{a[3]}a 0.1\n"; continue          # D26 / D27 left out (NODBE): dummy sense node, no current
        assert net.count(a) == 1, a; net = net.replace(a, b)
    if "QSD e2q" in net: net = net.replace("QSD e2q", "VPSK e2q e2s 0\nQSD e2s")       # collector current of the driver's current sink Q3
    return net
def _stress(a):
    name, fe, f, pdbm, ncyc, skip, upd = a; P = P_(fe, **upd); vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/sx_{os.getpid()}.txt"; T = 1/f; dt = T/100
    net = probes(mc2.build(P)); ind = [n for n in ("LS1", "LS2", "LS3", "LH1", "LH2", "LF1", "LF2", "LF3") if re.search(rf"^{n} ", net, re.M)]
    nodes = "v(in) v(n1) v(tp) v(s) v(b1q) v(e1q) v(b2q) v(e2q) v(vcd) v(b1) v(e1) v(vc1) v(p1) i(VPC1) i(VPB1) i(VPC2) i(VPB2) i(VPCP) i(VPBP) v(d1a) v(d2a) v(dcl) v(b1c) " + " ".join(f"i({n})" for n in ind) + (" i(VPSK)" if "VPSK" in net else "")
    try:
        run("* stress\n" + net + f"VS src 0 SIN(0 {vpk} {f})\nRS src in 50\n" + mc2.terms(P['N']) + f"{STRESS_OPT}\n.control\ntran {dt} {ncyc*T} {skip*T} {dt}\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    except Exception as e: return dict(case=name, f=f, pin=pdbm, error=str(e)[-160:])
    d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]; c = d[:, 1:].T; vin, n1, tp, sec, b1q, e1q, b2q, e2q, vcd, b1, e1, vc1, p1, ic1, ib1, ic2, ib2, icp, ibp, id1, id2, ikd, b1c = c[:23]; il = c[23:23 + len(ind)]; id1, id2, ikd = (e1q - id1)/0.1, (e2q - id2)/0.1, (n1 - ikd)/1e-3
    flux = np.cumsum(tp)*dt; flux -= flux.mean()
    def q(vc, vb, ve, ic, ib): return dict(Ic_pk_mA=float(ic.max()*1e3), Ic_avg_mA=float(ic.mean()*1e3), Ib_fwd_pk_mA=float(ib.max()*1e3), Ib_rev_pk_mA=float(-ib.min()*1e3), Vbe_rev_pk_V=float(max(0.0, (ve - vb).max())),
                                           Vce_pk_V=float((vc - ve).max()), Vce_min_V=float((vc - ve).min()), Vcb_min_V=float((vc - vb).min()), P_avg_mW=float(np.mean((vc - ve)*ic + (vb - ve)*ib)*1e3))
    isk = c[23 + len(ind)] if c.shape[0] > 23 + len(ind) else None
    return dict(case=name, fe=fe, f=f, pin=pdbm, cycles=f"{skip} to {ncyc}", sink_q3_Ic_pk_mA=None if isk is None else float(isk.max()*1e3), e2q_min_V=float(e2q.min()), jack_Vpk=float(abs(vin).max()), clamp_node_Vpk=float(abs(n1).max()), clamp_Ipk_mA=float(abs(ikd).max()*1e3), clamp_string_avg_mA=float(np.abs(ikd).mean()*1e3/2),
                t1_primary_Vpk=float(abs(tp).max()), t1_secondary_Vpk=float(abs(sec).max()), t1_flux_peak_mT=float(np.ptp(flux)/2/8/AE_T1*1e3), q1=q(vcd, b1q, e1q, ic1, ib1), q2=q(vcd, b2q, e2q, ic2, ib2), port1=q(vc1, b1, e1, icp, ibp),
                d26_Ipk_mA=float(id1.max()*1e3), d26_avg_mA=float(np.clip(id1, 0, None).mean()*1e3), d27_Ipk_mA=float(id2.max()*1e3), d27_avg_mA=float(np.clip(id2, 0, None).mean()*1e3), out1_Vpk=float(abs(p1 - p1.mean()).max()),
                b1c_dc_V=float(b1c.mean()), inductor_Ipk_mA={n: float(abs(x).max()*1e3) for n, x in zip(ind, il)})
def part_stress(ex):
    N2 = dict(N=2)      # two ports fitted keeps the run short; Q1, Q2 and the port follower see the same drive (the bus is lightly loaded either way)
    cases = [("no signal reference (-20 dBm)", dict(), 7e6, -20, 60, 20, N2)]
    cases += [("pad out, all out: level sweep", dict(), f, p, 60, 20, N2) for f in (1.8e6, 7e6, 28e6) for p in (10, 14, 16, 18, 20, 24, 27)]
    cases += [(f"pad out, {cname((0, b, h))}", dict(bsf=b, hpf=h), f, p, 60, 20, N2) for (b, h) in ((0, 0), (1, 0), (0, 1), (1, 1)) for f in (1e5, 1e6, 1.8e6, 7e6, 28e6) for p in (21, 30, 37)]
    cases += [(f"pad in, {cname((0, b, h))}", dict(att=1, bsf=b, hpf=h), f, p, 60, 20, N2) for (b, h) in ((0, 0), (1, 1)) for f in (1e5, 7e6, 28e6) for p in (30, 37, 40)]
    cases += [("pad out, all out, 8 ports (check of the 2-port shortcut)", dict(), 7e6, 30, 60, 20, {}), ("pad out, all out, start of the burst (cycles 0 to 40)", dict(), 7e6, 30, 40, 0, N2), ("pad out, all out, 40 kHz (below the band)", dict(), 4e4, 30, 30, 10, N2)]
    # how the stress moves while the relay is still closed: 200 kHz carrier for 6 ms (the coupling capacitors recharge in milliseconds), last 40 cycles reported
    cases += [("pad out, all out, 200 kHz, after 6 ms", dict(), 2e5, p, 1200, 1160, N2) for p in (20, 30, 37)]
    # the sink clamp D28 (new in E.2): the same level sweep without it, to show what it is there for
    cases += [("WITHOUT D28 (as rev E.1): pad out, all out", dict(), 7e6, p, 60, 20, dict(N=2, NOBAKER=1)) for p in (14, 16, 18, 20, 24, 30)]
    R = list(ex.map(_stress, cases)); save("stress", R)
    for r in R:
        if 'error' in r: print("FAILED", r); continue
        print(f"{r['case'][:44]:44s} {r['f']/1e6:6.2f} MHz {r['pin']:4} dBm | clamp {r['clamp_node_Vpk']:5.2f} V {r['clamp_Ipk_mA']:6.0f} mA | T1 {r['t1_primary_Vpk']:5.2f} V {r['t1_flux_peak_mT']:6.1f} mT | Q1 Ic {r['q1']['Ic_pk_mA']:5.0f} Ib {r['q1']['Ib_fwd_pk_mA']:5.1f}/-{r['q1']['Ib_rev_pk_mA']:4.1f} Vbe- {r['q1']['Vbe_rev_pk_V']:4.2f} P {r['q1']['P_avg_mW']:4.0f} | Q2 Ic {r['q2']['Ic_pk_mA']:5.0f} Vbe- {r['q2']['Vbe_rev_pk_V']:4.2f} P {r['q2']['P_avg_mW']:4.0f} | port Ic {r['port1']['Ic_pk_mA']:5.0f} Vbe- {r['port1']['Vbe_rev_pk_V']:4.2f} | D26 {r['d26_Ipk_mA']:5.1f} D27 {r['d27_Ipk_mA']:5.1f} mA | L {max(r['inductor_Ipk_mA'].values()):5.0f} mA | Q3 {r['sink_q3_Ic_pk_mA'] or 0:4.0f} mA", flush=True)

def part_stressnd(ex):
    """The same overload runs with D26 and D27 left out (they are fitted only if the oscillation check passes: see part "osc")."""
    cases = [("no D26 / D27, pad out, " + cname((0, b, h)), dict(bsf=b, hpf=h), f, p, 60, 20, dict(N=2, NODBE=1)) for (b, h) in ((0, 0), (0, 1), (1, 1)) for f in (1e5, 1.8e6, 7e6, 28e6) for p in (21, 24, 27, 30)]
    cases += [("no D26 / D27, 8 ports, pad out, all out", dict(), 7e6, p, 60, 20, dict(NODBE=1)) for p in (24, 30)]
    R = list(ex.map(_stress, cases)); save("stressnd", R)
    for p in (21, 24, 27, 30):
        c = [x for x in R if 'error' not in x and x['pin'] == p]; q = lambda k, kk: max(x[k][kk] for x in c)
        print(f"+{p} dBm ({len(c)} runs): Q1 reverse Vbe {q('q1', 'Vbe_rev_pk_V'):.2f} V, Q2 {q('q2', 'Vbe_rev_pk_V'):.2f} V, port {q('port1', 'Vbe_rev_pk_V'):.2f} V | Q1 Ib fwd {q('q1', 'Ib_fwd_pk_mA'):.1f} rev {q('q1', 'Ib_rev_pk_mA'):.1f} mA | Q2 Ib fwd {q('q2', 'Ib_fwd_pk_mA'):.1f} rev {q('q2', 'Ib_rev_pk_mA'):.1f} | Q2 Ic {q('q2', 'Ic_pk_mA'):.0f} mA", flush=True)
    print("failed:", [x for x in R if 'error' in x])

# ---------------------------------------------------------------- the oscillation found with the track model: what causes it, what was tried
def _osc(a):
    label, upd, lead, edits, kick, tend = a
    old = mc2.LEAD_L; mc2.LEAD_L = lead
    try:
        P = P_(dict(), **upd); nodes = "v(p1) v(e2q) v(b1q) v(e1q) v(b2q)"; net = mc2.build(P)
    finally: mc2.LEAD_L = old
    for o, n in edits:
        if net.count(o) < 1: return dict(case=label, error="edit not applied: " + o)
        net = net.replace(o, n)
    fn = f"/tmp/os_{os.getpid()}.txt"; net = "* osc\n" + net + "RS in 0 50\n" + stab.loads(P['N'], '50') + (f"IK 0 ta1 PULSE(0 {kick} 1n 0.1n 0.1n 0.5n 1)\n" if kick else "")
    try: run(net + f".options reltol=1e-4 method=gear maxord=2\n.control\ntran 5p {tend}n 0 5p\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    except Exception as e: return dict(case=label, error=str(e)[-120:])
    d = np.loadtxt(fn); os.remove(fn); t = d[:, 0]*1e9; wins = ((5, 15), (tend/2 - 10, tend/2), (tend - 10, tend)); names = nodes.replace('v(', '').replace(')', '').split()
    pp = {n: [float(np.ptp(d[(t > x) & (t < y), k])*1e3) for x, y in wins] for k, n in enumerate(names, 1)}; w = max(pp, key=lambda n: pp[n][2]); v = d[t > tend/2, names.index(w) + 1]; v = v - v.mean()
    f = np.fft.rfftfreq(len(v), 5e-12); sp = abs(np.fft.rfft(v*np.hanning(len(v)))); late = pp[w][2]
    return dict(case=label, lead_nH=lead*1e9, kick_mA=kick*1e3 if kick else 0, node=w, pp_mV_early_mid_late=pp[w], f_MHz=float(f[np.argmax(sp[1:]) + 1]/1e6) if late > 5 else None, oscillates=bool(late > 5))
def part_osc(ex):
    """With the track model the driver oscillates near 600 MHz whenever D26 and D27 are fitted. Each row: the kick transient to tend ns, peak-to-peak at the node that rings most,
    5 to 15 ns, the middle 10 ns and the last 10 ns. "oscillates" = more than 5 mV still there at the end. Every remedy that was tried is listed, including those that failed."""
    T2 = trk_board("E2"); B = dict(TRK=T2, LD28=ld28()); L = 6e-9; K = 20e-3
    Q1E = lambda x: ("XQ1 vcd b1q e1q QBFQ19", f"XQ1 vcd b1q e1int QBFQ19\nREM1 e1int e1q {x}"); Q2E = lambda x: ("XQ2 vcd b2q e2q QBFQ19", f"XQ2 vcd b2q e2int QBFQ19\nREM2 e2int e2q {x}")
    SER = lambda x: [("DBE1 e1a d1k D4148P", f"DBE1 e1a ds1 D4148P\nRDSER1 ds1 d1k {x}"), ("DBE2 e2a d2k D4148P", f"DBE2 e2a ds2 D4148P\nRDSER2 ds2 d2k {x}")]
    CAP = lambda c: [("DBE1 e1a d1k D4148P", f"CDBE1 e1a d1k {c}"), ("DBE2 e2a d2k D4148P", f"CDBE2 e2a d2k {c}")]; BASE = [("LTRD1B d1p b1x", "LTRD1B d1p b1q"), ("LTRD2 d2k e1b", "LTRD2 d2k b2q")]
    cases = [("no track model, D26 and D27 fitted (how E.1 was analysed)", {}, L, [], K, 120),
             ("E.2 tracks, D26 and D27 fitted, as designed", B, L, [], K, 120), ("  the same with no kick at all", B, L, [], 0, 120), ("  the same, 0.2 mA kick", B, L, [], 0.2e-3, 120),
             ("E.2 tracks, D26 and D27 LEFT OUT", dict(B, NODBE=1), L, [], K, 120), ("E.2 tracks, only D26 fitted", B, L, [("DBE2 e2a d2k D4148P", "RDBE2 e2a d2k 1e9")], K, 120), ("E.2 tracks, only D27 fitted", B, L, [("DBE1 e1a d1k D4148P", "RDBE1 e1a d1k 1e9")], K, 120),
             ("cause: diodes replaced by 3 pF capacitors", B, L, CAP("3p"), K, 120), ("cause: diodes replaced by 1 pF capacitors", B, L, CAP("1p"), K, 120), ("cause: diodes given 0.05 pF junction capacitance", B, L, [("CJO=4p M=0.4 TT=6n", "CJO=0.05p M=0.4 TT=6n")], K, 120),
             ("model: 3 nH per lead instead of 6", B, 3e-9, [], K, 120), ("model: 1 nH per lead", B, 1e-9, [], K, 120), ("model: rev E.1 track lengths", dict(TRK=trk_board("E1"), NOBAKER=1), L, [], K, 120),
             ("tried: 22 ohm in series with each diode", B, L, SER(22), K, 120), ("tried: 100 ohm in series with each diode", B, L, SER(100), K, 120), ("tried: diode cathodes on the bases (inside the stoppers)", B, L, BASE, K, 120),
             ("tried: base stoppers 68 and 47 ohm", dict(B, RS1=68, RS2=47), L, [], K, 120), ("tried: base stoppers 150 and 100 ohm", dict(B, RS1=150, RS2=100), L, [], K, 120),
             ("tried: 22 ohm in Q1's emitter lead", B, L, [Q1E(22)], K, 120), ("tried: 22 ohm in Q1's and 10 ohm in Q2's emitter lead", B, L, [Q1E(22), Q2E(10)], K, 120),
             ("tried: 10 pF from each base to ground", B, L, [("XQ1 vcd b1q", "CBB1 b1q 0 10p\nXQ1 vcd b1q"), ("XQ2 vcd b2q", "CBB2 b2q 0 10p\nXQ2 vcd b2q")], K, 120),
             ("tried: 47 ohm + 10 pF snubber at the far end of R4", B, L, [("RS1 b1x r4m", "RSNB b1x snb 47\nCSNB snb 0 10p\nRS1 b1x r4m")], K, 120), ("tried: half-capacitance diodes (2 pF)", B, L, [("CJO=4p M=0.4 TT=6n", "CJO=2p M=0.4 TT=6n")], K, 120),
             ("tried: R4 to C14 run cut to 8 mm", dict(B, TRK=dict(T2, b1c_rest=8.0)), L, [], K, 120)]
    R = list(ex.map(_osc, cases)); save("osc", R)
    for r in R: print(("OSCILLATES " if r.get('oscillates') else "dies away " if 'error' not in r else "FAILED     ") + f"{r['case']:62s}", "" if 'error' in r else f"{r['node']:4s} p-p mV " + " / ".join(f"{x:9.3f}" for x in r['pp_mV_early_mid_late']) + (f" | {r['f_MHz']:.0f} MHz" if r['f_MHz'] else ""), r.get('error', ''), flush=True)

def part_stress8(ex):
    """Two follow-ups to part "stress". (1) Q2 feeds every port, so its current depends on how many are fitted: the level sweep again with all eight ports (the two-port runs understate Q2).
    (2) Q1's base current is highest with a filter in circuit: the filter states again at +24 and +27 dBm, to find where it passes the 21 mA rating."""
    N2 = dict(N=2)
    cases = [("8 ports, pad out, all out", dict(), f, p, 60, 20, {}) for f in (1.8e6, 7e6, 28e6) for p in (16, 20, 24, 27, 30)]
    cases += [("8 ports, WITHOUT D28", dict(), 7e6, p, 60, 20, dict(NOBAKER=1)) for p in (16, 20, 30)]
    cases += [(f"pad out, {cname((0, b, h))}", dict(bsf=b, hpf=h), f, p, 60, 20, N2) for (b, h) in ((1, 0), (0, 1), (1, 1)) for f in (1.8e6, 7e6) for p in (24, 27)]
    cases += [("pad out, all out", dict(), f, p, 60, 20, N2) for f in (1e5, 1e6) for p in (24, 27)]
    R = list(ex.map(_stress, cases)); save("stress8", R)
    for r in R:
        if 'error' in r: print("FAILED", r); continue
        print(f"{r['case'][:34]:34s} {r['f']/1e6:6.2f} MHz {r['pin']:4} dBm | Q1 Ic {r['q1']['Ic_pk_mA']:5.0f} Ib {r['q1']['Ib_fwd_pk_mA']:5.1f} | Q2 Ic {r['q2']['Ic_pk_mA']:5.0f} avg {r['q2']['Ic_avg_mA']:4.0f} Ib {r['q2']['Ib_fwd_pk_mA']:5.1f} P {r['q2']['P_avg_mW']:4.0f} | port Ic {r['port1']['Ic_pk_mA']:5.0f} Ib {r['port1']['Ib_fwd_pk_mA']:5.1f} Vbe- {r['port1']['Vbe_rev_pk_V']:4.2f} | Q3 {r['sink_q3_Ic_pk_mA'] or 0:4.0f} mA | D26 {r['d26_Ipk_mA']:5.1f} D27 {r['d27_Ipk_mA']:5.1f}", flush=True)

# ---------------------------------------------------------------- what the track model changes in the small-signal and two-tone results
def _trk(a):
    name, upd = a; P = P_(dict(), **upd); F = [1e5, 1e6, 7e6, 14e6, 30e6, 50e6]; r = dict(case=name, f_MHz=[x/1e6 for x in F]); acr = mc2.ac(P, F); r.update(gain=acr['gain_dB'], s11=acr['s11_dB'], s22=acr['s22_dB'])
    return r
def part_trk(ex):
    R = list(ex.map(_trk, [("no track model (as in the other parts)", {}), ("rev E.2 tracks as routed", dict(TRK=trk_board("E2"), LD28=ld28())), ("rev E.1 tracks as routed (before; no D28)", dict(TRK=trk_board("E1"), NOBAKER=1))])); save("trk", R)
    for r in R: print({k: ([round(x, 3) for x in v] if isinstance(v, list) else round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})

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
    ax.set_xlabel("ms"); ax.grid(alpha=0.3); ax.legend(fontsize=8); ax.set_title("Rev E.2 SIMULATED power-up and power-down of the amplifier (ideal ramp)", fontsize=9); fig.tight_layout(); fig.savefig(f"{PLOTS}/power_transient.png", dpi=110); plt.close(fig)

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
    R = list(ex.map(_stub, [("diodes at the pads (as simulated elsewhere)", {}), ("40 nH of track to each protection diode", dict(LDB=40e-9)), ("100 nH of track to each protection diode", dict(LDB=100e-9))]))      # superseded by part "stab" in E.2; kept for comparison with E.1
    save("stubs", R)
    for r in R: print(r)

if __name__ == '__main__':
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "2"))) as ex:
        for part in sys.argv[1:]:
            print(f"==== {part}", flush=True); globals()["part_" + part](ex)
