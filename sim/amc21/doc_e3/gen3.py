# Tables and prose for sections 6 to 8 (remedies, results for the selected design, output buffers).
LEAK = (15, 30, 60, 120, 200)
def lk(ll, r56, r4=68): r = DAMP[f"leak {ll} nH | R56 {r56:g} ohm | R4 {r4}"]; m = near(r, 60, 400); return ("**grows**" if r.get('rhp') else "-") if (r.get('rhp') or not m) else f"{m[0]:.3f} ({m[1]:.0f})"
T_LEAK = md(["T1 leakage, nH (primary side)", "R56 absent, R4 33", "R56 absent, R4 68", "R56 absent, R4 100", "R56 absent, R4 150", "R56 10, R4 68", "**R56 22, R4 68 (built)**", "R56 47, R4 68"],
            [(ll, lk(ll, 0, 33), lk(ll, 0), lk(ll, 0, 100), lk(ll, 0, 150), lk(ll, 10), "**" + lk(ll, 22) + "**", lk(ll, 47)) for ll in LEAK])
built = [(near(DAMP[f"leak {ll} nH | R56 22 ohm | R4 68"], 60, 400) or (0.4,))[0] for ll in LEAK]      # no mode listed = damping above 0.4, the listing threshold; bare = [DAMP[f"leak {ll} nH | R56 0 ohm | R4 68"] for ll in LEAK]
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
quiet = lambda r: r['early_pp_mV'] < 1e-3 and r['late_pp_mV'] < 1e-3
T_TRAN = md(["Stimulus and terminations", "Ringing just after, mV p-p", "Ringing at the end of the run, mV p-p", "Ratio", "Verdict"],
            [(r['case'], "under 0.001" if quiet(r) else f"{r['early_pp_mV']:.3g}", "under 0.001" if quiet(r) else f"{r['late_pp_mV']:.2g}", "-" if quiet(r) else f"{r['late_over_early']:.1e}", "**grows**" if r['growing'] else ("nothing starts" if quiet(r) else "decays")) for r in TRAN])
TR_W = max([r for r in TRAN if not quiet(r)], key=lambda r: r['late_over_early']); Z_NOM = [x for x in MAT if x['case'] == "all outputs on: 50; source: 50"][0]['least_100_to_fmax']
assert not any(r['growing'] for r in TRAN), [r['case'] for r in TRAN if r['growing']]
T_KMU = md(["Two-port (others on 50 ohm)", "Ports", "K minimum (at MHz)", "mu minimum (at MHz)", "mu' minimum (at MHz)", "|delta| maximum", "S21 maximum, dB", "S12 maximum, dB"],
           [(r['case'], r['ports'].replace("p", "OUT ").replace("in", "antenna"), f"{r['K_min']:.2f} ({r['f_K_min_MHz']:.0f})", f"{r['mu_min']:.2f} ({r['f_mu_min_MHz']:.0f})", f"{r['mup_min']:.2f} ({r['f_mup_min_MHz']:.0f})", f"{r['delta_max']:.2f}", f"{r['s21_max_dB']:.1f}", f"{r['s12_max_dB']:.1f}") for r in KMU])
K_MIN = min(r['K_min'] for r in KMU); MU_MIN = min(min(r['mu_min'], r['mup_min']) for r in KMU)
QN = dict(XQ1="Q1", XQ2="Q2", XQP1="port 1 follower", XQP8="port 8 follower")
def lrow(xn):
    L = [r for r in LOOP if r['transistor'] == xn]; c = min(L, key=lambda r: r['min_dist']); h = min(L, key=lambda r: r['above_fmax']['min_dist'])
    pm = [(p, f, r['case']) for r in L for f, p in r['phase_margins_deg']]; lo = min(pm) if pm else None
    return (QN[xn], len(L), f"{c['min_dist']:.2f} at {c['f_min_dist_MHz']:.0f} MHz ({c['case']})", f"{lo[0]:.0f} degrees at {lo[1]:.0f} MHz ({lo[2]})" if lo else "the loop ratio never reaches 1", f"{sum(1 for p, f, c_ in pm if p < 45)} of {len(pm)}",
            f"{h['above_fmax']['min_dist']:.2f} at {h['above_fmax']['f_min_dist_MHz']:.0f} MHz")
T_LOOP = md(["Base loop of", "Cases", "Closest approach of the loop ratio to -1, 1 MHz to 1.5 GHz", "Smallest phase margin, to 1.5 GHz", "Unit-circle crossings with less than 45 degrees", "Closest approach above 1.5 GHz (passive network; transistor model not valid there)"], [lrow(x) for x in ("XQ1", "XQ2", "XQP1", "XQP8")])
LOOP_G_MIN = min(r['g_sum_min_mS'] for r in LOOP); LOOP_DIST = min(r['min_dist'] for r in LOOP); LOOP_PM = [p for r in LOOP for f, p in r['phase_margins_deg']]; LOOP_SUM_MIN = min(r['re_sum_min_ohm'] for r in LOOP)
LOOP_PM_LOW = min(((p, f, r['case'], QN[r['transistor']]) for r in LOOP for f, p in r['phase_margins_deg']), default=None); LOOP_ENC = [r for r in LOOP if r['min_dist'] < 0.05]

JACK = J("jacks"); assert not [r for r in JACK if 'error' in r], [r for r in JACK if 'error' in r]
isstudy = lambda r: r['case'].startswith("port stoppers"); isbeyond = lambda r: "beyond the data sheet" in r['case']
JB = [r for r in JACK if not isstudy(r) and not isbeyond(r)]; JS = [r for r in JACK if isstudy(r)]; JX = [r for r in JACK if isbeyond(r)][0]
jrow = lambda r: (r['case'].replace("transistor model: ", "transistors: "), f"{r['norm_20_300']:.3f} ({r['f_norm_20_300_MHz']:.0f})", f"{r['scaled_norm_max']:.4f} ({r['f_MHz']:.1f})", f"{r['s21_peak_dB']:+.1f} ({r['f_s21_peak_MHz']:.0f})", f"{r['reverse_max_dB']:.0f}", f"{r['out_to_out_max_dB']:.0f}")
JH = ["Condition", "Scaled norm, largest between 20 and 300 MHz (at MHz)", "Scaled norm, largest from 100 kHz to 6 GHz (at MHz)", "Highest gain from antenna to OUT 1, dB (at MHz)", "Largest transmission from an output back to the antenna jack, dB", "Largest transmission between two outputs, dB"]
T_JACK = md(JH, [jrow(r) for r in JB] + [jrow(JX)]); T_RI = md(JH, [jrow(r) for r in JS])
JN_MAX = max(r['scaled_norm_max'] for r in JB); JN_WHERE = max(JB, key=lambda r: r['scaled_norm_max']); JN_BAND = max(r['norm_20_300'] for r in JB); JPK = max(JB, key=lambda r: r['s21_peak_dB'])
js = {r['case']: r for r in JS}; J100S = js["port stoppers 100 ohm, slow transistors"]; J100N = js["port stoppers 100 ohm, nominal transistors"]; J220S = js["port stoppers 220 ohm, slow transistors"]; J220N = js["port stoppers 220 ohm, nominal transistors"]
assert J100S['norm_20_300'] > 1 and J220S['norm_20_300'] < 1 and JN_MAX < 1, (J100S['norm_20_300'], J220S['norm_20_300'], JN_MAX)
WORST = J("worst"); assert not [r for r in WORST if 'error' in r]
T_WORST = md(["Condition, 20 to 200 MHz", "Scaled norm (upper bound), largest (at MHz)", "Largest spectral radius found by the search (at MHz)", "Largest difference between the two at any frequency"], [(r['case'], f"{r['norm_max']:.3f} ({r['f_norm_max_MHz']:.0f})", f"{r['search_max']:.3f} ({r['f_search_max_MHz']:.0f})", f"{r['largest_gap']:.3f}") for r in WORST])
W_GAP = max(r['largest_gap'] for r in WORST)
IDEAL = J("ideal") if os.path.exists(os.path.join(HERE, "results_e3_ideal.json")) else None
if IDEAL:
    T_IDEAL = md(["Run (open-ended cable on the antenna jack, 5 m, and on every output, 3 m; 300 ns)", "Solver", "Ringing just after the kicks, mV p-p", "Ringing in the last 50 ns, mV p-p", "Verdict"],
                 [(r['case'], "-", "-", "-", "**did not complete**: ngspice stopped with its time step collapsed" + (" (" + re.search(r"timestep = [-0-9.e]+", r['error']).group(0) + " s)" if re.search(r"timestep = [-0-9.e]+", r['error']) else "")) if 'error' in r else (r['case'], r['solver'], f"{r['early_pp_mV']:.3g}", f"{r['late_pp_mV']:.3g} at {r['late_f_MHz']:.0f} MHz", "**grows**" if r['growing'] else "decays") for r in IDEAL])
    idl = [r for r in IDEAL if r['case'].startswith("ideal") and "100 ohm" not in r['case']]; id100 = [r for r in IDEAL if "100 ohm" in r['case']]; lump = [r for r in IDEAL if r['case'].startswith("lossy")]
    ID_FINAL_GROWS = any(r.get('growing') for r in idl); ID_FINAL_RAN = sum(1 for r in idl if 'error' not in r); ID_100_GROWS = any(r.get('growing') for r in id100); ID_100_RAN = any('error' not in r for r in id100)
    IDEAL_TXT = ("That case was run again at the end of the work, on the final circuit with two integration methods, on the final circuit with the lumped cables, and on the 100 ohm circuit (`reve3.py ideal`):\n\n" + T_IDEAL + "\n\n"
        + ("**On the final circuit an ideal-line run still grows.** For the linearised circuit that contradicts the bound of 7.6, and I have not resolved it: either ngspice's ideal-line transient is at fault or something nonlinear is. Long unterminated cables on every jack at once are therefore an untested condition, and commissioning steps 4.6f and 6.4b are where it is settled." if ID_FINAL_GROWS else
           ("**None of the ideal-line runs completed this time**: ngspice stopped each one with its time step collapsed. That the ideal-line transient cannot be run reliably on this netlist is consistent with the earlier growth being the simulator's and not the circuit's, but it does not prove it, and the question stays open. What stands in its place: the same case with lossy lumped cables decays, on the final circuit and in every row of the check above, and the bound of 7.6 covers lossless cables of any length for the linearised circuit." if ID_FINAL_RAN == 0 and not ID_100_RAN else
            f"On the final circuit {'both ideal-line runs decay' if ID_FINAL_RAN == 2 else 'the ideal-line run that completed decays' if ID_FINAL_RAN == 1 else 'neither ideal-line run completed'}, and the lumped-cable run decays."
            + (" The 100 ohm circuit still grows with ideal lines. With typical transistors its nine-jack norm is below 1 (6.8), so for the linearised circuit that should be impossible: either the ideal-line transient is at fault or the growth is a large-signal effect, and I could not tell which. With the 220 ohm stoppers it does not happen in these runs." if ID_100_GROWS else ("" if ID_FINAL_RAN == 0 and not ID_100_RAN else " The 100 ohm circuit does not grow in this run either, so the earlier growth is not reproduced; it was on an earlier state of the netlist and I cannot now say what caused it." if ID_100_RAN else " The 100 ohm run did not complete.")))))
else:
    ID_FINAL_GROWS = False; ID_FINAL_RAN = None
    IDEAL_TXT = "The same case with lossy lumped cables decays, and section 7.6 shows that no passive terminations, lossless lines included, can make the linearised circuit oscillate. I therefore attribute the growth to the ideal-line transient model, **but I have not proved that**: the ideal-line run was not repeated on the final circuit."
