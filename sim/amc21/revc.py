#!/usr/bin/env python3
"""Revision C study: front-end switch combinations, pad ahead of the clamp, supply-rail realism, overload behaviour.
SIMULATED with approximate device models and assumed parasitics (see mc2.py RELAY, LED_*, RAIL_* and supply()). Nothing here is a measurement."""
import mc2, stab, copy, json, os, sys, itertools, numpy as np
from amc import run
from concurrent.futures import ProcessPoolExecutor
F = [0.5e6, 1e6, 1.8e6, 3.5e6, 7e6, 14e6, 21e6, 28e6, 30e6, 50e6]
def P_(fe=None, **k):
    P = copy.deepcopy(mc2.BASE); P.update(k)
    if fe is not None: P['FE'] = fe
    return P
def combo(args):
    att, bs, hp = args
    P = P_(dict(att=att, bsf=bs, hpf=hp))
    v = mc2.acs("* ac\n" + mc2.build(P) + "VS src 0 AC 2\nRS src in 50\n" + mc2.terms(8), F, "v(p1) v(in)")
    return dict(att=att, bsf=bs, hpf=hp, gain=[20*np.log10(abs(x[0])) for x in v], s11=[20*np.log10(abs(x[1]-1)+1e-12) for x in v])
def tt(args):
    name, fe, p = args
    try: r = mc2.twotone(P_(fe), 7.0e6, 7.2e6, p)
    except Exception as e: return dict(case=name, pin=p, error=str(e)[-200:])
    r['case'] = name; return r
def overload(args):
    name, fe, pdbm = args
    P = P_(fe); vpk = np.sqrt(2*50*1e-3*10**(pdbm/10))*2; fn = f"/tmp/ov_{os.getpid()}.txt"
    nodes = "v(in) v(n0) v(n1) v(ati) v(ato) v(tp) v(b1q) v(dcl)"
    run("* overload\n" + mc2.build(P) + f"VS src 0 SIN(0 {vpk} 7e6)\nRS src in 50\n" + mc2.terms(8) +
        f".options reltol=1e-6 abstol=1e-13 vntol=1e-9 method=gear maxord=2\n.control\ntran 0.25n 12u 8u 0.25n\nlinearize {nodes}\nset wr_singlescale\nwrdata {fn} {nodes}\n.endc\n.end\n")
    d = np.loadtxt(fn); os.remove(fn); vin, n0, n1, ati, ato, tp, b1q, dcl = d[:, 1:9].T
    cn = n1 if fe.get('clamp', 'after') == 'after' else n0
    r = dict(case=name, pin=pdbm, jack_Vpk=float(np.max(abs(vin))), clamp_node_Vpk=float(np.max(abs(cn))), tp_Vpk=float(np.max(abs(tp))),
             clamp_Ipk_mA=float(np.max(abs(cn - dcl))/1e-3*1e3), clamp_Iavg_per_string_mA=float(np.mean(abs(cn - dcl))/1e-3*1e3/2),
             src_W=float(np.mean(vin**2)/50))
    if fe.get('att'):
        r.update(P_R15_R18_each_mW=float(np.mean(ati**2)/191*1e3), P_R16_R23_each_mW=float(np.mean((ati-ato)**2)/143*1e3), P_R17_mW=float(np.mean(ato**2)/95.3*1e3))
    return r
def iso(args):
    name, upd = args; r = mc2.ac(P_(**upd), [1e5, 1e6, 7e6, 30e6]); r['case'] = name; return r
def stabcase(args):
    name, fe, upd = args; P = P_(fe, **upd)
    try: w = stab.screen(P, name); r = dict(case=name, min_re_z_ohm=float(w[0]), f_MHz=float(w[1]/1e6), where=w[2])
    except Exception as e: return dict(case=name, error=str(e)[-200:])
    try: k = stab.kick(P); r.update(kick_late_over_early=k[0], kick_case=k[1], kick_solver_fallbacks=k[2])
    except Exception as e: r.update(kick="did not converge: " + str(e)[-120:])
    return r
def nf(args):
    name, fe = args; return dict(case=name, nf=mc2.noise(P_(fe), [1.8e6, 7e6, 28e6]))
if __name__ == '__main__':
    OUT = dict(freqs=F); ex = ProcessPoolExecutor(2)
    OUT['combos'] = list(ex.map(combo, itertools.product((0, 1), repeat=3)))
    print("== gain (dB) and input return loss (dB) for every pad / filter combination. Columns:", [f/1e6 for f in F])
    for c in OUT['combos']:
        print(f" att {c['att']} bsf {c['bsf']} hpf {c['hpf']} | gain " + " ".join(f"{g:6.1f}" for g in c['gain']) + " | S11 " + " ".join(f"{g:5.1f}" for g in c['s11']), flush=True)
    OUT['iso'] = list(ex.map(iso, [("ideal supply and reference (rev B model)", dict(RAIL='ideal', REF='ideal')), ("regulator, C20-C23, rail trace, LED reference", dict())]))
    for r in OUT['iso']:
        print(f"== {r['case']}: gain {[round(x,2) for x in r['gain_dB']]} adj iso {[round(x,1) for x in r['iso_adj_dB']]} far iso {[round(x,1) for x in r['iso_far_dB']]} out-in {[round(x,1) for x in r['iso_out_in_dB']]} (0.1, 1, 7, 30 MHz)", flush=True)
    OUT['nf'] = list(ex.map(nf, [("pad out, filters out", dict()), ("pad in, filters out", dict(att=1))]))
    for r in OUT['nf']: print("== NF 1.8/7/28 MHz,", r['case'], [round(x, 1) for x in r['nf']], flush=True)
    ovc = [(n, fe, p) for p in (20, 27, 30) for n, fe in (("pad out", dict()), ("pad in, clamp after pad (rev C)", dict(att=1)), ("pad in, clamp before pad (rev B)", dict(att=1, clamp='before')))]
    OUT['overload'] = list(ex.map(overload, ovc))
    for r in OUT['overload']: print("== overload 7 MHz", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    ttc = [(n, fe, p) for p in (-10, 0, 10, 14) for n, fe in (("pad out", dict()), ("pad in, clamp after pad (rev C)", dict(att=1)), ("pad in, clamp before pad (rev B)", dict(att=1, clamp='before')))]
    OUT['twotone'] = list(ex.map(tt, ttc))
    for r in OUT['twotone']:
        if 'error' in r: print("== two-tone FAILED", r); continue
        print(f"== two-tone 7.0/7.2 MHz {r['case']:34s} pin {r['pin']:4} dBm/tone: out {r['fund']:6.1f} IM3 {r['im3']:7.1f} dBm ({r['fund']-r['im3']:5.1f} dBc) IIP3 {r['iip3']:5.1f} IIP2 {r['iip2']:5.1f}", flush=True)
    sc = [("no front end, real rail", None, dict()), ("front end, everything bypassed", dict(), dict()), ("front end, pad and both filters in", dict(att=1, bsf=1, hpf=1), dict()), ("no front end, ideal supply", None, dict(RAIL='ideal', REF='ideal'))]
    OUT['stability'] = list(ex.map(stabcase, sc))
    for r in OUT['stability']: print("== stability", r, flush=True)
    json.dump(OUT, open('results_revc.json', 'w'), indent=1, default=float)
