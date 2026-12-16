# Sections 9 to 15: overload, HF performance against E.2, layout, verification status, cost, risks, decision, deliverables.
def R(name, rev): return json.load(open(os.path.join(HERE, f"results_{rev}_{name}.json")))
def perfset(rev):
    ac = R("ac", rev)['summary']; nf = [r for r in R("nf", rev) if r['case'] == "all out"][0]; lin = {(r['case'], r['f1'], r['pin']): r for r in R("lin", rev) if 'f1' in r}; p1 = R("p1db", rev); env = {r['case']: r for r in R("env", rev)}; tol = R("tol", rev)
    return dict(g1=ac['gain_1MHz'], g7=ac['gain_7MHz'], g30=ac['gain_30MHz'], g01=ac['gain_100kHz'], flat=ac['flatness_1_30'], flat01=ac['flatness_0p1_30'], s11=-ac['s11_worst_0p1_30']['all out'], s11_all=ac['s11_worst_0p1_30'],
                nf_lo=min(nf['nf']), nf_hi=max(nf['nf']), ip3={f: lin[("pad out", f*1e6, 0)]['iip3'] for f in (2.0, 7.0, 14.0, 28.0)}, ip2=lin[("pad out", 7e6, 0)]['iip2'], ip2_28=lin[("pad out", 28e6, 0)]['iip2'], ip2d=lin[("pad out", 7e6, 0)]['iip2_diff'],
                p1=p1['p1db_in_att0'], i=env['25 C, 12.0 V']['i_total_mA'], env=env, tol=tol, lin=lin)
E2, E3 = perfset("e2"), perfset("e3"); G7 = E3['g7']
Pn = reve3.P_(dict()); a3 = mc2.ac(Pn, reve3.FGRID); s22_3 = -max(v for f, v in zip(reve3.FGRID, a3['s22_dB']) if f <= 30e6); iso3 = min(a3['iso_adj_dB']); g14_3 = dict(zip(reve3.FGRID, a3['gain_dB']))[14e6]
Pe = reve3.PE2(dict()); a2 = mc2.ac(Pe, reve3.FGRID); s22_2 = -max(v for f, v in zip(reve3.FGRID, a2['s22_dB']) if f <= 30e6); iso2 = min(a2['iso_adj_dB'])
def ok(v, pref, mini=None, hi=True):
    good = v >= pref if hi else v <= pref
    return "meets the preference" if good else ("meets the minimum, not the preference" if mini is not None and (v >= mini if hi else v <= mini) else ("**below the preference**" if mini is None else "**not met**"))
T_PERF = md(["Parameter", "E.2 (BFQ19S), simulated", "E.3 (PXT2222A), simulated", "E.3 objective", "Result"], [
 ("Gain at 100 kHz / 1 / 7 / 14 / 30 MHz, dB", f"{E2['g01']:.2f} / {E2['g1']:.2f} / {E2['g7']:.2f} / - / {E2['g30']:.2f}", f"{E3['g01']:.2f} / {E3['g1']:.2f} / {E3['g7']:.2f} / {g14_3:.2f} / {E3['g30']:.2f}", "0 to +3 dB preferred", "**below the preference** (sections 3 and 6.8)"),
 ("Flatness 1 to 30 MHz, dB peak to peak", f"{E2['flat']:.2f}", f"{E3['flat']:.2f}", "0.5 or less preferred", ok(E3['flat'], 0.5, hi=False)),
 ("IIP3 at 7 MHz, dBm", f"{E2['ip3'][7.0]:.1f}", f"{E3['ip3'][7.0]:.1f}", "+35 preferred, +30 minimum", ok(E3['ip3'][7.0], 35, 30)),
 ("IIP3 at 28 MHz, dBm", f"{E2['ip3'][28.0]:.1f}", f"{E3['ip3'][28.0]:.1f}", "+35 preferred, +30 minimum", ok(E3['ip3'][28.0], 35, 30) + "; the minimum is not met at the worst corner of the transistor model (2.5)"),
 ("IIP3 at 2 / 14 MHz, dBm", f"{E2['ip3'][2.0]:.1f} / {E2['ip3'][14.0]:.1f}", f"{E3['ip3'][2.0]:.1f} / {E3['ip3'][14.0]:.1f}", "", ""),
 ("IIP2 at 7 MHz (sum product), dBm", f"{E2['ip2']:.1f}", f"{E3['ip2']:.1f}", "+60 preferred", ok(E3['ip2'], 60)),
 ("IIP2 at 28 MHz (sum product, at 56 MHz), dBm", f"{E2['ip2_28']:.1f}", f"{E3['ip2_28']:.1f}", "", "20 dB worse than the BFQ19S; the product falls outside HF"),
 ("Input 1 dB compression, dBm", f"{E2['p1']:.1f}", f"{E3['p1']:.1f}" if E3['p1'] else "above the sweep", "+18 preferred", ok(E3['p1'], 18) if E3['p1'] else ""),
 ("Noise figure, 100 kHz to 28 MHz, dB", f"{E2['nf_lo']:.1f} to {E2['nf_hi']:.1f}", f"{E3['nf_lo']:.1f} to {E3['nf_hi']:.1f}", "10 or less preferred, 12 maximum", ok(E3['nf_hi'], 10, 12, hi=False) + (" (the 220 ohm port stoppers: 6.8)" if E3['nf_hi'] > 12 else "")),
 ("Input return loss, worst to 30 MHz, filters out, dB", f"{E2['s11']:.1f}", f"{E3['s11']:.1f}", "15 or more", ok(E3['s11'], 15)),
 ("Output return loss, worst to 30 MHz, dB", f"{s22_2:.0f}", f"{s22_3:.0f}", "20 or more preferred", ok(s22_3, 20)),
 ("Isolation between adjacent outputs, dB", f"{iso2:.0f}", f"{iso3:.0f}", "40 minimum, 50 preferred", ok(iso3, 50, 40) + ". Set by 0.03 pF of assumed stray between jacks and, now, by the followers' own feedback; the layout decides"),
 ("Amplifier current, mA", f"{E2['i']:.0f}", f"{E3['i']:.0f}", "400 or less preferred", ok(E3['i'], 400, hi=False)),
 ("Transistor", "discontinued", "in production", "in production preferred", "meets the preference"),
 ("Reverse base-emitter protection", "conditional (D26, D27 fitted only after a bench check)", "D26, D27 fitted on Q1 and Q2 (rating 6 V). The port followers have no diodes and rely on that rating", "required", "see section 9: inside the rating at every level up to the outside target, in simulation"),
 ("RF stability", "growing oscillation in the model", "no growing mode in any of the conditions run", "required", "met in simulation (sections 7, 8); to be confirmed on the bench")])
t3 = E3['tol']; T_TOL = f"Tolerance spread, {t3['runs']} runs ({t3['tolerances']}): gain at 7 MHz {t3['gain_min'][2]:.2f} to {t3['gain_max'][2]:.2f} dB; flatness 1 to 30 MHz at most {t3['flatness_1_30_max']:.2f} dB; input return loss with the filters out, worst run, {-t3['s11_worst_out']:.1f} dB (95 % of runs better than {-t3['s11_out_30MHz_95pct']:.1f} dB at 30 MHz)."
e3 = E3['env']; T_ENV = md(["Condition", "Total mA", "Port mA", "Driver mA", "TP4 / TP3 / port emitter, V", "Gain 7 MHz, dB"], [(k, f"{v['i_total_mA']:.0f}", f"{v['port_mA']:.1f}", f"{v['driver_mA']:.1f}", f"{v['ve1q']:.2f} / {v['ve2q']:.2f} / {v['ve_port']:.2f}", f"{v['gain'][1] if isinstance(v['gain'], list) and len(v['gain']) > 1 else v['gain']:.2f}") for k, v in e3.items()])
# ---- overload stress with the PXT2222A
ST3 = [r for r in R("stress", "e3") if 'error' not in r]; S8 = [r for r in R("stress8", "e3") if 'error' not in r]; ND3 = [r for r in R("stressnd", "e3") if 'error' not in r]; ERR3 = [r for r in R("stress", "e3") + R("stress8", "e3") + R("stressnd", "e3") if 'error' in r]
def W(L, key, p, att=0): v = [key(r) for r in L if r['pin'] == p and r['fe'].get('att', 0) == att]; return max(v) if v else None
LV = [p for p in (20, 21, 24, 27, 30, 37) if W(ST3, lambda r: 1, p) is not None]
qib = lambda q: (lambda r: max(r[q]['Ib_fwd_pk_mA'], r[q]['Ib_rev_pk_mA'])); qv = lambda q: (lambda r: r[q]['Vbe_rev_pk_V']); qic = lambda q: (lambda r: r[q]['Ic_pk_mA'])
def cell(v, lim=None, unit="", d=0): return "-" if v is None else (f"{v:.{d}f}{unit}" + ("" if lim is None else (" (inside)" if v <= lim else f" (**{v/lim:.2f} x**)")))
q2ic = lambda p: max([x for x in (W(ST3, qic('q2'), p), W(S8, qic('q2'), p)) if x is not None])
T_STRESS = md(["Stress, pad out, worst over 0.1 to 28 MHz and the filter states (rating)"] + [f"+{p} dBm" for p in LV], [
 ("Q1 reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ST3, qv('q1'), p), 6, d=2) for p in LV), ("Q2 reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ST3, qv('q2'), p), 6, d=2) for p in LV),
 ("Port follower reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ST3, qv('port1'), p), 6, d=2) for p in LV),
 ("Q1 base current peak, either direction, mA (no rating published)",) + tuple(cell(W(ST3, qib('q1'), p)) for p in LV), ("Q2 base current peak, mA (no rating published)",) + tuple(cell(W(ST3, qib('q2'), p)) for p in LV),
 ("Q2 collector current peak, mA, eight ports where run (600 mA; 800 mA for 1 ms)",) + tuple(cell(q2ic(p), 600) for p in LV), ("Port follower collector current peak, mA (600 mA)",) + tuple(cell(W(ST3, qic('port1'), p), 600) for p in LV),
 ("Sink Q3 collector current peak, mA (600 mA)",) + tuple(cell(W(ST3, lambda r: r['sink_q3_Ic_pk_mA'] or 0, p), 600) for p in LV),
 ("D26 / D27 peak current, mA (450 mA repetitive)",) + tuple(f"{W(ST3, lambda r: r['d26_Ipk_mA'], p):.0f} / {W(ST3, lambda r: r['d27_Ipk_mA'], p):.0f}" for p in LV),
 ("Clamp diode peak, mA (450 mA repetitive; 1 A for 1 ms)",) + tuple(cell(W(ST3, lambda r: r['clamp_Ipk_mA'], p), 450) for p in LV), ("Clamp string average, mA (150 mA)",) + tuple(cell(W(ST3, lambda r: r['clamp_string_avg_mA'], p), 150) for p in LV)])
NL = [p for p in (21, 24, 27, 30) if W(ND3, lambda r: 1, p) is not None]
T_ND = md(["D26, D27 not fitted (rating)"] + [f"+{p} dBm" for p in NL], [("Q1 reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ND3, qv('q1'), p), 6, d=2) for p in NL), ("Q2 reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ND3, qv('q2'), p), 6, d=2) for p in NL),
                                                                              ("Port follower reverse base-emitter voltage, V (6 V)",) + tuple(cell(W(ND3, qv('port1'), p), 6, d=2) for p in NL)])
def inside(p): return max(W(ST3, qv(q), p) for q in ('q1', 'q2', 'port1')) <= 6 and q2ic(p) <= 600 and W(ST3, qic('port1'), p) <= 600 and W(ST3, lambda r: r['clamp_Ipk_mA'], p) <= 450 and W(ST3, lambda r: r['clamp_string_avg_mA'], p) <= 150
def exceeded(p):
    out = []
    for nm, q in (("Q1", "q1"), ("Q2", "q2"), ("a port follower", "port1")):
        v = W(ST3, qv(q), p)
        if v > 6: out.append(f"reverse base-emitter voltage of {nm} {v:.1f} V (rating 6 V)")
    if q2ic(p) > 600: out.append(f"Q2 collector current {q2ic(p):.0f} mA peak (600 mA)")
    if W(ST3, qic('port1'), p) > 600: out.append("port follower collector current over 600 mA")
    c = W(ST3, lambda r: r['clamp_Ipk_mA'], p)
    if c > 450: out.append(f"clamp diode current {c:.0f} mA peak (450 mA repetitive)")
    c = W(ST3, lambda r: r['clamp_string_avg_mA'], p)
    if c > 150: out.append(f"clamp string average current {c:.0f} mA (150 mA)")
    return out
EXC = {p: exceeded(p) for p in LV}; L_FIRST = min([p for p in LV if EXC[p]], default=None)
L_OK = max([p for p in LV if all(inside(q) for q in LV if q <= p)], default=None)
L_ND = max([p for p in NL if all(max(W(ND3, qv(q), x) for q in ('q1', 'q2', 'port1')) <= 6 for x in NL if x <= p)], default=None)
pav = lambda q: max(r[q]['P_avg_mW'] for r in ST3)
TH = R("thermal", "e3")['rows']; T_TH = md(["Case", "Jack V", "Room C", "Inside air C", "Regulator W / Tj C", "Port follower mW / Tj C", "Q2 mW / Tj C", "Port sink mW / Tj C"], [(t['case'], t['v_jack'], t['room_C'], f"{t['inside_air_C']:.0f}", f"{t['p_regulator_W']:.2f} / {t['tj_regulator_C']:.0f}", f"{t['port_follower_mW']:.0f} / {t['tj_port_follower_C']:.0f}", f"{t['q2_mW']:.0f} / {t['tj_q2_C']:.0f}", f"{t['port_sink_mW']:.0f} / {t['tj_port_sink_C']:.0f}") for t in TH])
TJ_Q2 = max(t['tj_q2_C'] for t in TH); TJ_PORT = max(t['tj_port_follower_C'] for t in TH)
VR = J("var"); slow = [r for r in VR if r['case'].startswith("slow and capacitive")][0]; cc = [r for r in VR if r['case'].startswith("Cc at its 8 pF")][0]      # also needed by section 13, which is built before section 2
