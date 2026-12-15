# Tables and prose for sections 6 to 8 (remedies, results for the selected design, output buffers).
LEAK = (15, 30, 60, 120, 200)
def lk(ll, r56, r4=68): r = DAMP[f"leak {ll} nH | R56 {r56:g} ohm | R4 {r4}"]; m = near(r, 60, 400); return ("**grows**" if r.get('rhp') else "-") if (r.get('rhp') or not m) else f"{m[0]:.3f} ({m[1]:.0f})"
T_LEAK = md(["T1 leakage, nH (primary side)", "R56 absent, R4 33", "R56 absent, R4 68", "R56 absent, R4 100", "R56 absent, R4 150", "R56 10, R4 68", "**R56 22, R4 68 (built)**", "R56 47, R4 68"],
            [(ll, lk(ll, 0, 33), lk(ll, 0), lk(ll, 0, 100), lk(ll, 0, 150), lk(ll, 10), "**" + lk(ll, 22) + "**", lk(ll, 47)) for ll in LEAK])
built = [near(DAMP[f"leak {ll} nH | R56 22 ohm | R4 68"], 60, 400)[0] for ll in LEAK]; bare = [DAMP[f"leak {ll} nH | R56 0 ohm | R4 68"] for ll in LEAK]
assert min(built) > 0.1 and not any(DAMP[f"leak {ll} nH | R56 22 ohm | R4 68"].get('rhp') for ll in LEAK), built
def oth(ll):
    b = f"leak {ll} nH, R56 shorted: "; out = []
    for k, r in DAMP.items():
        if k.startswith(b): m = near(r, 60, 400); out.append((k[len(b):], "**grows**" if r.get('rhp') else (f"{m[0]:.3f} at {m[1]:.0f} MHz" if m else "-")))
    return out
o30, o120 = dict(oth(30)), dict(oth(120)); T_OTH = md(["Tried instead of R56 (R56 shorted, R4 68)", "Leakage 30 nH: least-damped mode 60 to 400 MHz", "Leakage 120 nH"], [(k, o30[k], o120[k]) for k in o30])
T_DIO = md(["Diode loop", "Least-damped mode 400 MHz to 1.5 GHz", "Growing poles"], [(k.replace("diode loop: ", ""), nz(r, 400, 1500), rh(r)) for k, r in DAMP.items() if k.startswith("diode loop")])
T_SRC = md(["Antenna jack", "Circuit", "Least-damped mode 20 to 100 MHz"], [(k.split(":")[0].replace("source ", ""), k.split(": ")[1], nz(r, 20, 100)) for k, r in DAMP.items() if k.startswith("source ")])
T_SINK = md(["Case", "Least-damped mode 900 MHz to 1.5 GHz"], [(k.replace("sink mode: ", ""), nz(r, 900, 1500)) for k, r in DAMP.items() if k.startswith("sink mode")])
# 7: the matrix
GN = dict(T="Source and load terminations: six sources by seven loads on all eight outputs", M="A different load on one output, or alternating loads", N="One, two and four output stages fitted", F="Pad and filter combinations", V="Rail 5 to 12.6 V; -10 and 60 C", X="Transistor model across its range",
          S="Parasitic and component sensitivities, one at a time", R="Thirty random cases: tolerances, model, parasitics, rail, temperature, source, and a different load on every output")
def coax(x): return "coax" in json.dumps([x['source'], x['load']])
def fault(x): return x['case'].startswith("R56 shorted")
def mrow(g):
    G = [x for x in MAT if x['group'] == g]; ok = [x for x in G if not coax(x) and not fault(x)]
    a = min((x['least_100_to_fmax'][:2] + [x['case']] for x in ok if x['least_100_to_fmax']), default=None); b = min((x['least_below_fmax'][:2] + [x['case']] for x in ok if x['least_below_fmax']), default=None)
    c = min((x['least_below_fmax'][:2] + [x['case']] for x in G if x['least_below_fmax'] and coax(x)), default=None)
    return (GN[g], len(G), sum(1 for x in G if x['rhp_modes']), sum(1 for x in G if x['rhp_unconfirmed']), f"{a[0]:.3f} at {a[1]:.0f} MHz" if a else "-", f"{b[0]:.3f} at {b[1]:.0f} MHz" if b else "-", f"{c[0]:.3f} at {c[1]:.0f} MHz" if c else "no such rows")
T_MAT = md(["Group", "Rows", "Rows with a confirmed growing pole", "Rows where one fit reported a growing pole (checked by transient below)", "Least-damped mode, 100 MHz to 1.5 GHz (rows without coax)", "Least-damped mode, 20 MHz to 1.5 GHz (rows without coax)", "The same, rows with lossless coax on a jack"], [mrow(g) for g in "TMNFVXSR"])
N_ROWS = len(MAT); N_RHP = sum(1 for x in MAT if x['rhp_modes']); N_UNC = sum(1 for x in MAT if x['rhp_unconfirmed'] and not x['rhp_modes'])
okrows = [x for x in MAT if not coax(x) and not fault(x)]; Z_AMP = min(x['least_100_to_fmax'][:2] + [x['case']] for x in okrows if x['least_100_to_fmax']); Z_LOW = min(x['least_below_fmax'][:2] + [x['case'], x['source']] for x in okrows if x['least_below_fmax'])
Z_50 = min(x['least_below_fmax'][:2] + [x['case']] for x in okrows if x['least_below_fmax'] and x['source'] == "50"); Z_HI = min(x['least_above_fmax'][:2] + [x['case']] for x in MAT if x['least_above_fmax'])
faultrow = [x for x in MAT if x['case'] == "R56 shorted, T1 leakage 120 nH"][0]
assert N_RHP == 0, [x['case'] for x in MAT if x['rhp_modes']]
N_VER = len(VER); N_GROW = sum(1 for r in VER if r['growing']); V_MAX = max(r['late_over_early'] for r in VER); assert N_GROW == 0, [r['case'] for r in VER if r['growing']]
N_VER_COAX = sum(1 for r in VER if r['coax']); N_NOTRUN = len(VERJ['not_run']); N_FLAG = VERJ['flagged']; assert N_VER + N_NOTRUN == N_FLAG
assert {r['case'] for r in VER} >= {x['case'] for x in MAT if (x['rhp_unconfirmed'] or x['rhp_modes']) and not coax(x)}, "a flagged row without coax was not verified"
T_TRAN = md(["Stimulus and terminations", "Ringing just after, mV p-p", "Ringing at the end of the run, mV p-p", "Ratio", "Verdict"], [(r['case'], f"{r['early_pp_mV']:.3g}", f"{r['late_pp_mV']:.2g}", f"{r['late_over_early']:.1e}", "**grows**" if r['growing'] else "decays") for r in TRAN])
assert not any(r['growing'] for r in TRAN), [r['case'] for r in TRAN if r['growing']]
T_KMU = md(["Two-port (others on 50 ohm)", "Ports", "K minimum (at MHz)", "mu minimum (at MHz)", "mu' minimum (at MHz)", "|delta| maximum", "S21 maximum, dB", "S12 maximum, dB"],
           [(r['case'], r['ports'].replace("p", "OUT ").replace("in", "antenna"), f"{r['K_min']:.2f} ({r['f_K_min_MHz']:.0f})", f"{r['mu_min']:.2f} ({r['f_mu_min_MHz']:.0f})", f"{r['mup_min']:.2f} ({r['f_mup_min_MHz']:.0f})", f"{r['delta_max']:.2f}", f"{r['s21_max_dB']:.1f}", f"{r['s12_max_dB']:.1f}") for r in KMU])
K_MIN = min(r['K_min'] for r in KMU); MU_MIN = min(min(r['mu_min'], r['mup_min']) for r in KMU)
QN = dict(XQ1="Q1", XQ2="Q2", XQP1="port 1 follower", XQP8="port 8 follower")
def lrow(xn):
    L = [r for r in LOOP if r['transistor'] == xn]; a = min(L, key=lambda r: r['re_zin_min_ohm']); b = min(L, key=lambda r: r['re_sum_min_ohm']); c = min(L, key=lambda r: r['min_dist'])
    gm = [g for r in L for f, g in r['gain_margins_dB']]; pm = [p for r in L for f, p in r['phase_margins_deg']]
    return (QN[xn], len(L), f"{a['re_zin_min_ohm']:.0f} ohm at {a['f_re_zin_min_MHz']:.0f} MHz" + (f" (negative from {min(r['negative_from_MHz'] for r in L if r['negative_from_MHz']):.0f} to {max(r['negative_to_MHz'] for r in L if r['negative_to_MHz']):.0f} MHz)" if a['re_zin_min_ohm'] < 0 else " (never negative)"),
            f"{b['re_sum_min_ohm']:.0f} ohm at {b['f_re_sum_min_MHz']:.0f} MHz", f"{c['min_dist']:.2f} at {c['f_min_dist_MHz']:.0f} MHz", f"{min(gm):.1f} dB" if gm else "no crossing of the negative real axis", f"{min(pm):.0f} degrees" if pm else "the loop ratio never reaches 1")
T_LOOP = md(["Base loop of", "Cases", "Lowest real part of the impedance looking into the base", "Lowest real part of the whole loop (stopper and source plus base)", "Closest approach of the loop ratio to -1", "Smallest gain margin", "Smallest phase margin"], [lrow(x) for x in ("XQ1", "XQ2", "XQP1", "XQP8")])
LOOP_SUM_MIN = min(r['re_sum_min_ohm'] for r in LOOP); LOOP_DIST = min(r['min_dist'] for r in LOOP); LOOP_PM = [p for r in LOOP for f, p in r['phase_margins_deg']]; LOOP_GM = [g for r in LOOP for f, g in r['gain_margins_dB']]

JACK = J("jacks"); assert not [r for r in JACK if 'error' in r], [r for r in JACK if 'error' in r]
T_JACK = md(["Condition", "Scaled norm, maximum over 100 kHz to 6 GHz (at MHz)", "At 30 / 100 / 300 / 1000 MHz", "Largest reflection at any jack (at MHz)", "Largest transmission from an output back to the antenna jack, dB"],
            [(r['case'], f"{r['scaled_norm_max']:.3f} ({r['f_MHz']:.0f})", " / ".join(f"{r['norm_at'][k]:.2f}" for k in ("30", "100", "300", "1000")), f"{r['refl_max']:.3f} ({r['f_refl_MHz']:.0f})", f"{r['reverse_max_dB']:.0f}") for r in JACK])
JN_MAX = max(r['scaled_norm_max'] for r in JACK); JN_WHERE = max(JACK, key=lambda r: r['scaled_norm_max'])
