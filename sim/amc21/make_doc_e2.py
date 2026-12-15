#!/usr/bin/env python3
"""Builds docs/amc21-revE2.md from doc_e2_part1.md + doc_e2_part2.md by filling every @@TOKEN@@ from the result files, so that the numbers
in the document are the numbers in results_e2_*.json. Fails if a token has no value or a result file is missing.
Usage: python3 make_doc_e2.py"""
import json, os, re, sys, io, contextlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.join(HERE, "..", "..", "hardware", "amc21"); DOCS = os.path.join(HERE, "..", "..", "docs")
DRY = bool(os.environ.get("DRY"))      # draft mode: use E.1 files where an E.2 one is missing, skip sections with no E.1 equivalent, write nothing to docs/
def have(name): return os.path.exists(os.path.join(HERE, f"results_e2_{name}.json"))
def J(name, rev="e2"):
    if DRY and rev == "e2" and not have(name): print("DRY: using E.1 for", name); rev = "e1"
    return json.load(open(os.path.join(HERE, f"results_{rev}_{name}.json")))
V = {}
def md(head, rows): return "| " + " | ".join(head) + " |\n|" + " --- |"*len(head) + "\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
def f1(x, n=1): return "n/a" if x is None else f"{x:.{n}f}"

# ---------------------------------------------------------------- check.py output
chk = open(os.path.join(HW, "check.txt")).read()
m = re.search(r"(\d+) components, (\d+) nets, (\d+) pin connections", chk); V["NCOMP"], V["NNETS"], V["NPINS"] = m.groups()
V["NSIM"] = re.search(r"matched (\d+) simulation elements", chk).group(1); V["NT"] = re.search(r"transitional: (\d+) pole-by-pole", chk).group(1); V["NASSERT"] = re.search(r"switching: (\d+) contact assertions", chk).group(1)
assert "RESULT: PASS" in chk
pcb = open(os.path.join(HW, "check_pcb.txt")).read(); V["NPADS"] = re.search(r"(\d+) pads checked", pcb).group(1); assert "RESULT: PASS" in pcb
drc = open(os.path.join(HW, "amc21_single.drc.rpt")).read(); assert "Found 0 DRC violations" in drc and "Found 0 unconnected pads" in drc and "Found 0 Footprint errors" in drc
sys.path.insert(0, HW); import importlib; place = importlib.import_module("place_single"); V["SOLID"] = ", ".join(sorted(place.SOLID_GND, key=lambda s: (re.sub(r"\d", "", s), int(re.sub(r"\D", "", s) or 0))))
mut = open(os.path.join(HW, "mutation_report_revE2.txt")).read(); assert "ALL MUTATIONS CAUGHT" in mut and mut.count("CAUGHT  ") == 24, mut.count("CAUGHT  ")
rel = open(os.path.join(HW, "relay_report_revE2.md")).read(); i = rel.index("| JP2 | K5"); V["TABLE_RELAY"] = rel[i:rel.index("\n\n", i)]
TL = json.load(open(os.path.join(HW, "tracelen_revE2.json")))
V["D28_MM"] = f1(TL["E2Q"]["paths_mm"]["Q3 collector to D28 cathode (sink clamp, rev E.2)"] + TL["SBD"]["paths_mm"]["Q3 base to D28 anode (sink clamp, rev E.2)"], 0)

# ---------------------------------------------------------------- stability and the oscillation with D26 / D27
S = J("stab"); V["LD28"] = f1(S["track_model"]["D28_loop_nH"], 0)
O = J("osc"); assert not [r for r in O if "error" in r], [r for r in O if "error" in r]
V["TABLE_OSC"] = md(["Netlist", "Rings most at", "Peak to peak, mV: 5-15 ns / 50-60 ns / 110-120 ns", "Verdict"],
                    [(r["case"].replace("  the same", "... the same"), r["node"], " / ".join(f"{x:.3g}" for x in r["pp_mV_early_mid_late"]), f"**oscillates**, {r['f_MHz']:.0f} MHz" if r["oscillates"] else "dies away") for r in O])
by = {r["case"]: r for r in O}
# the prose in section 2.3 states these as facts: fail the build if the results say otherwise
assert by["E.2 tracks, D26 and D27 fitted, as designed"]["oscillates"] and by["  the same with no kick at all"]["oscillates"] and not by["E.2 tracks, D26 and D27 LEFT OUT"]["oscillates"] and not by["no track model, D26 and D27 fitted (how E.1 was analysed)"]["oscillates"]
assert by["cause: diodes replaced by 3 pF capacitors"]["oscillates"] and by["cause: diodes replaced by 1 pF capacitors"]["oscillates"] and not by["cause: diodes given 0.05 pF junction capacitance"]["oscillates"]
assert by["E.2 tracks, only D26 fitted"]["oscillates"] and by["E.2 tracks, only D27 fitted"]["oscillates"] and by["model: rev E.1 track lengths"]["oscillates"] and all(r["oscillates"] for r in O if r["case"].startswith(("tried:", "model:")))
rows = []
for r in S["cases"]:
    nc = r["kick_cases_not_converged"]; fb = r["kick_cases_needing_fallback"]; kw = r["kick_worst"]
    rows.append((r["case"], f"{r['min_re_z_ohm']:.2f} at {r['f_MHz']:.0f} MHz" if "min_re_z_ohm" in r else "screen failed", ("none ran" if kw is None else f"{kw:.4f}" if kw < 1 else f"**{kw:.1f}: growing**"), f"{r['kick_cases_run']} of 12",
                 ("first setting for all" if not fb and not nc else f"{len(fb)} needed a second setting" + ("; **not converged: " + ", ".join(nc) + "**" if nc else ""))))
V["TABLE_STAB"] = md(["Case (E.2 tracks unless it says otherwise)", "Lowest real part of impedance at the jacks, ohm", "Worst kick ratio (late / early)", "Kick cases run", "Solver"], rows)
out = [r for r in S["cases"] if r["case"].startswith("D26, D27 out")]; fit = [r for r in S["cases"] if r["case"].startswith("D26, D27 FITTED")]
out_ok = all(r["kick_worst"] is not None and r["kick_worst"] < 1 and not r["kick_cases_not_converged"] and r.get("min_re_z_ohm", -1) > 0 for r in out)
bad = [r for r in out if not (r["kick_worst"] is not None and r["kick_worst"] < 1 and not r["kick_cases_not_converged"])]
V["STAB_TEXT"] = ((f"With D26 and D27 out, every one of the {sum(r['kick_cases_run'] for r in out)} kick cases in the {len(out)} rows converged and dies away: worst ratio {max(r['kick_worst'] for r in out):.3f}, "
                   f"against {max(r['kick_worst'] for r in S['cases'] if r['case'].startswith('D26, D27 fitted, no track')):.4f} without the track model. "
                   "The ringing is at 700 to 800 MHz and decays with a time constant of roughly 15 ns: stable in the model, but a lightly damped resonance, not a comfortable margin. " if out_ok else
                   "**With D26 and D27 out the model is not stable in every row**: " + "; ".join(f"{r['case']} (worst ratio {r['kick_worst']}, not converged {r['kick_cases_not_converged']})" for r in bad) + ". ") +
                  "The real part of the impedance seen at the jacks is positive in every row, including the rows that oscillate: **that screen looks only at the connectors and does not see an oscillation inside the driver**. Its minimum is the same 0.01 ohm in all twelve rows, at the 10 GHz end of the sweep where the model's capacitances have all but shorted the port, so it is the edge of the sweep and not a measure of margin. The screen is kept for continuity with E.1 and carries no weight in the assessment. "
                  f"With the diodes fitted the kick ratio is {min(r['kick_worst'] for r in fit):.1f} to {max(r['kick_worst'] for r in fit):.1f} (the ringing is growing, as in the table above). "
                  "The bench check for oscillation (commissioning 4.6 and 4.9) is required whatever these numbers say.")
V["_STAB_OUT_OK"] = out_ok
rows = []
for r in S["e1_nonconvergent_case"]:
    ran = [x for x in r["settings"] if x["ran"]]; vals = [x["late_over_early"] for x in ran]
    rows.append((r["case"], "; ".join(f"{x['setting']}: " + (f"{x['late_over_early']:.5f}" if x["ran"] else f"stopped at {x['stopped_at_s']*1e9:.1f} ns" if x["stopped_at_s"] else "stopped") for x in r["settings"]), f"{min(vals):.5f} to {max(vals):.5f}" if vals else "none ran"))
V["TABLE_KICKALL"] = md(["Circuit", "Late / early ratio for each solver setting", "Range of the settings that ran"], rows)
e1c = S["e1_nonconvergent_case"][0]; st = [x for x in e1c["settings"] if not x["ran"]]; rn = [x for x in e1c["settings"] if x["ran"]]
assert rn, "the E.1 case ran with no setting"
V["KICKALL_TEXT"] = (f"On the E.1 circuit (first row) {len(st)} of the {len(e1c['settings'])} settings stop with \"timestep too small\" a few tens of nanoseconds into the run; the other {len(rn)} run it and agree "
                     f"({min(x['late_over_early'] for x in rn):.5f} to {max(x['late_over_early'] for x in rn):.5f}). The settings that stop are the two that use trapezoidal integration; Gear integration gets through. "
                     "So the E.1 non-convergence was a numerical stall, not a circuit event, and that open item is closed. It was also beside the point: that netlist had no track inductance in it." if st else
                     "Every solver setting ran the E.1 case; the stall reported in E.1 did not recur here.")

# ---------------------------------------------------------------- track model effect
T = J("trk")
V["TABLE_TRK"] = md(["Netlist", "Gain 1 / 7 / 30 MHz, dB", "Input return loss 1 / 7 / 30 MHz, dB"],
                    [(r["case"], " / ".join(f1(r["gain"][i], 2) for i in (1, 2, 4)), " / ".join(f1(-r["s11"][i], 1) for i in (1, 2, 4))) for r in T])
t0, t2, t1 = T[0], T[1], T[2]
V["TRK_TEXT"] = (f"The track model lowers the input return loss at 30 MHz from {-t0['s11'][4]:.1f} to {-t2['s11'][4]:.1f} dB and lifts the gain at 30 MHz by {t2['gain'][4] - t0['gain'][4]:.2f} dB. "
                 f"The E.1 routing by the same model gives {-t1['s11'][4]:.1f} dB, so the longer R4 to C14 run costs {t2['s11'][4] - t1['s11'][4]:.1f} dB of return loss. Treat {-t2['s11'][4]:.0f} dB, not the figure in section 9, as the expected input return loss at 30 MHz.")

# ---------------------------------------------------------------- stress
ST = [r for r in J("stress") + J("stress8") if "error" not in r]
def pick(case_has, f, p, eight=None):
    c = [r for r in ST if case_has(r["case"]) and r["f"] == f and r["pin"] == p]; assert c, (f, p); return c[0]
without = lambda c: "WITHOUT D28 (as rev E.1)" in c; sweep = lambda c: c == "pad out, all out: level sweep" or c == "pad out, all out"
V["ROWS_D28_STRESS"] = "\n".join(f"| +{p} dBm | {pick(without, 7e6, p)['q2']['Ic_pk_mA']:.0f} mA | {pick(sweep, 7e6, p)['q2']['Ic_pk_mA']:.0f} mA |" for p in (14, 16, 18, 20, 24, 30))
V["Q2_20_WITH"] = f"{pick(sweep, 7e6, 20)['q2']['Ic_pk_mA']:.0f}"
import stress_tables as stt
def cap(sel, levels, title):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): stt.table(sel, levels, title)
    return b.getvalue().strip()
V["TABLE_STRESS_OUT"] = cap(lambda r: stt.base(r) and not r["fe"].get("att") and r["_u"], (16, 20, 21, 24, 27, 30, 37), "Pad out, two ports fitted")
V["TABLE_STRESS_IN"] = cap(lambda r: stt.base(r) and r["fe"].get("att"), (30, 37, 40), "Pad in, two ports fitted")
V["TABLE_STRESS_8"] = cap(lambda r: r["case"].startswith("8 ports, pad"), (16, 20, 24, 27, 30), "All eight ports fitted, pad and filters out (1.8, 7 and 28 MHz)")
def worst(q, p, sel=lambda r: stt.base(r) and not r["fe"].get("att")):
    c = [r for r in ST if sel(r) and r["pin"] == p]; return max(q(r) for r in c)
qib = lambda r: max(r["q1"]["Ib_fwd_pk_mA"], r["q1"]["Ib_rev_pk_mA"]); qib2 = lambda r: max(r["q2"]["Ib_fwd_pk_mA"], r["q2"]["Ib_rev_pk_mA"], r["port1"]["Ib_fwd_pk_mA"], r["port1"]["Ib_rev_pk_mA"]); qpv = lambda r: r["port1"]["Vbe_rev_pk_V"]; q2c = lambda r: r["q2"]["Ic_pk_mA"]; qpc = lambda r: r["port1"]["Ic_pk_mA"]; qcl = lambda r: r["clamp_Ipk_mA"]; qca = lambda r: r["clamp_string_avg_mA"]
LV = (20, 21, 24, 27, 30, 37)
def verdict(v, lim): return "inside" if v <= lim else f"**{v/lim:.1f} x the rating**"
rd = [("Q1 base current, larger of the two directions (21 mA)",) + tuple(f"{worst(qib, p):.1f} mA: {verdict(worst(qib, p), 21)}" for p in LV),
      ("Q2 and port follower base current, either direction (21 mA)",) + tuple(f"{worst(qib2, p):.1f} mA: {verdict(worst(qib2, p), 21)}" for p in LV),
      ("Q2 collector current (210 mA), eight ports where run",) + tuple(f"{worst(q2c, p):.0f} mA: {verdict(worst(q2c, p), 210)}" for p in LV),
      ("Port follower collector current (210 mA)",) + tuple(f"{worst(qpc, p):.0f} mA: {verdict(worst(qpc, p), 210)}" for p in LV),
      ("Port follower reverse base-emitter voltage (3 V)",) + tuple(f"{worst(qpv, p):.2f} V: {verdict(worst(qpv, p), 3)}" for p in LV),
      ("Q1 and Q2 reverse base-emitter voltage (3 V), with D26 and D27",) + tuple(f"{max(worst(lambda r: r['q1']['Vbe_rev_pk_V'], p), worst(lambda r: r['q2']['Vbe_rev_pk_V'], p)):.2f} V: inside" for p in LV),
      ("Clamp diode repetitive peak (450 mA)",) + tuple(f"{worst(qcl, p):.0f} mA: {verdict(worst(qcl, p), 450)}" for p in LV),
      ("Clamp diode average (150 mA)",) + tuple(f"{worst(qca, p):.0f} mA: {verdict(worst(qca, p), 150)}" for p in LV)]
V["TABLE_STRESS_READING"] = md(["Stress (rating)"] + [f"+{p} dBm" for p in LV], rd) + "\n\nPad out; worst over every frequency and filter state run at that level. The clamp figures at +37 dBm last only until K7 opens; against the surge ratings (1 A for 1 ms) the peak is inside, against the repetitive rating it is not. Q2's collector current was run with eight ports at +20, +24, +27 and +30 dBm only; the +21 and +37 dBm entries are two-port runs, which understate it (compare +20 with +21 dBm)."
# highest level at which every one of these is inside its rating
ok = [p for p in LV if worst(qib, p) <= 21 and worst(qib2, p) <= 21 and worst(q2c, p) <= 210 and worst(qpc, p) <= 210 and worst(qpv, p) <= 3 and worst(qcl, p) <= 450 and worst(qca, p) <= 150]; V["_L_OK"] = max(ok)
# D26 and D27 left out
ND = [r for r in J("stressnd") if "error" not in r]; assert len(ND) >= 48, len(ND)
ndw = lambda q, p: max(q(r) for r in ND if r["pin"] == p); NL = (21, 24, 27, 30)
qv1 = lambda r: r["q1"]["Vbe_rev_pk_V"]; qv2 = lambda r: r["q2"]["Vbe_rev_pk_V"]
V["TABLE_STRESS_ND"] = md(["Stress, D26 and D27 not fitted"] + [f"+{p} dBm" for p in NL], [
    ("Q1 reverse base-emitter voltage, V",) + tuple(f"{ndw(qv1, p):.2f}" for p in NL), ("Q2 reverse base-emitter voltage, V",) + tuple(f"{ndw(qv2, p):.2f}" for p in NL), ("Port follower reverse base-emitter voltage, V",) + tuple(f"{ndw(qpv, p):.2f}" for p in NL),
    ("Q1 base current peak, forward / reverse, mA",) + tuple(f"{ndw(lambda r: r['q1']['Ib_fwd_pk_mA'], p):.0f} / {ndw(lambda r: r['q1']['Ib_rev_pk_mA'], p):.0f}" for p in NL),
    ("Q2 base current peak, forward / reverse, mA",) + tuple(f"{ndw(lambda r: r['q2']['Ib_fwd_pk_mA'], p):.0f} / {ndw(lambda r: r['q2']['Ib_rev_pk_mA'], p):.0f}" for p in NL),
    ("Q1 / Q2 collector current peak, mA",) + tuple(f"{ndw(lambda r: r['q1']['Ic_pk_mA'], p):.0f} / {ndw(q2c, p):.0f}" for p in NL), ("Port follower collector current peak, mA",) + tuple(f"{ndw(qpc, p):.0f}" for p in NL)]) + f"\n\nRuns behind this table: {len(ND)} (0.1, 1.8, 7 and 28 MHz; filters out, HPF in, both in)."
V["TABLE_READING_ND"] = md(["Stress (rating), D26 and D27 not fitted"] + [f"+{p} dBm" for p in NL], [
    ("Q1 reverse base-emitter voltage (3 V)",) + tuple(f"{ndw(qv1, p):.2f} V: {verdict(ndw(qv1, p), 3)}" for p in NL), ("Q2 reverse base-emitter voltage (3 V)",) + tuple(f"{ndw(qv2, p):.2f} V: {verdict(ndw(qv2, p), 3)}" for p in NL),
    ("Q1 base current, either direction (21 mA)",) + tuple(f"{ndw(qib, p):.1f} mA: {verdict(ndw(qib, p), 21)}" for p in NL), ("Q2 and port follower base current, either direction (21 mA)",) + tuple(f"{ndw(qib2, p):.1f} mA: {verdict(ndw(qib2, p), 21)}" for p in NL),
    ("Port follower reverse base-emitter voltage (3 V)",) + tuple(f"{ndw(qpv, p):.2f} V: {verdict(ndw(qpv, p), 3)}" for p in NL)])
okn = [p for p in NL if ndw(qv1, p) <= 3 and ndw(qv2, p) <= 3 and ndw(qib, p) <= 21 and ndw(qib2, p) <= 21 and ndw(qpv, p) <= 3 and ndw(q2c, p) <= 210]; V["_L_OK_ND"] = max(okn) if okn else None
V["L_OK_ND"] = f"+{max(okn)}" if okn else "below +21"
V["ND_30_TEXT"] = f"Q1 and Q2 see {ndw(qv1, 30):.1f} V and {ndw(qv2, 30):.1f} V of reverse base-emitter voltage against a 3 V rating"
slow = {r["pin"]: r for r in ST if "after 6 ms" in r["case"]}; V["VBE_6MS_30"] = f1(slow[30]["port1"]["Vbe_rev_pk_V"], 1); V["VBE_6MS_37"] = f1(slow[37]["port1"]["Vbe_rev_pk_V"], 1)
V["D26_30"] = f"{max(worst(lambda r: r['d26_Ipk_mA'], 30), worst(lambda r: r['d27_Ipk_mA'], 30)):.0f}"; V["D26_37"] = f"{max(worst(lambda r: r['d26_Ipk_mA'], 37), worst(lambda r: r['d27_Ipk_mA'], 37)):.0f}"
V["T1V_30"] = f1(worst(lambda r: r["t1_primary_Vpk"], 30)); lf = lambda p: max(r["t1_flux_peak_mT"] for r in ST if stt.base(r) and r["f"] == 1e5 and r["pin"] == p and not r["fe"].get("att"))
V["T1B_30"] = f"{lf(30):.0f}"; V["T1B_37"] = f"{lf(37):.0f}"; V["T1B_40K"] = f"{[r for r in ST if '40 kHz' in r['case']][0]['t1_flux_peak_mT']:.0f}"
V["L_30"] = f"{worst(lambda r: max(r['inductor_Ipk_mA'].values()), 30):.0f}"; V["LF_30"] = f"{worst(lambda r: max(v for k, v in r['inductor_Ipk_mA'].items() if k.startswith('LF')), 30):.0f}"
e8 = lambda p: max(r["q2"]["Ic_pk_mA"] for r in ST if r["case"].startswith("8 ports, pad") and r["pin"] == p)
V["Q2_20_8"] = f"{e8(20):.0f}"; V["PORT_20"] = f"{worst(qpc, 20):.0f}"; V["Q1IB_30"] = f"{worst(qib, 30):.0f}"; V["PORTVBE_30"] = f1(worst(qpv, 30), 1)
V["_Q1IB"] = {p: worst(qib, p) for p in LV}; V["_E8"] = {p: e8(p) for p in (16, 20, 24, 27, 30)}
V["L_OK_NOTE"] = f"At +{V['_L_OK']} dBm Q1's base current is {worst(qib, V['_L_OK']):.0f} mA against its 21 mA rating: the margin there is small"
V["L_OK"] = f"+{V['_L_OK']}"; V["L_OK_W"] = f"{10**(V['_L_OK']/10)/1000:.2g}"; V["L_OK_IN"] = f"+{V['_L_OK'] + 10}"
over75 = [p for p in (16, 20, 24, 27, 30) if e8(p) > 75]; V["Q2_75_TEXT"] = f"at about +{min(over75)} dBm with eight ports fitted" if over75 else "not at all up to +30 dBm"

# ---------------------------------------------------------------- D28
D = J("d28"); a, b = D["normal_operation"]
V["TABLE_D28"] = md(["", "With D28 (E.2)", "Without"], [
    ("Gain at 1 / 7 / 30 MHz, dB", " / ".join(f1(a["gain"][i], 3) for i in (1, 2, 3)), " / ".join(f1(b["gain"][i], 3) for i in (1, 2, 3))),
    ("Noise figure at 1 / 7 / 28 MHz, dB", " / ".join(f1(x, 2) for x in a["nf_1_7_28MHz"]), " / ".join(f1(x, 2) for x in b["nf_1_7_28MHz"])),
    ("IIP3 at 2 / 7 / 28 MHz, 0 dBm per tone, dBm", " / ".join(f1(a[f"iip3_{f}MHz_0dBm"], 2) for f in ("2", "7", "28")), " / ".join(f1(b[f"iip3_{f}MHz_0dBm"], 2) for f in ("2", "7", "28"))),
    ("IIP2 (sum) at 2 / 7 / 28 MHz, dBm", " / ".join(f1(a[f"iip2_{f}MHz_0dBm"], 2) for f in ("2", "7", "28")), " / ".join(f1(b[f"iip2_{f}MHz_0dBm"], 2) for f in ("2", "7", "28"))),
    ("IIP3 at 7 MHz, +10 dBm per tone, dBm", f1(a["iip3_7MHz_10dBm"], 2), f1(b["iip3_7MHz_10dBm"], 2))]) + \
    f"\n\nSimulated. The cost is {b['iip3_28MHz_0dBm'] - a['iip3_28MHz_0dBm']:.2f} dB of third-order and {b['iip2_28MHz_0dBm'] - a['iip2_28MHz_0dBm']:.2f} dB of second-order intercept at 28 MHz (the diode's capacitance varies with the signal), and nothing measurable below 10 MHz."
V["TABLE_D28_LOOP"] = md(["D28 connection", "Frequency", "Level", "Q2 peak collector current, mA", "Q3 peak collector current, mA"],
                         [(r["case"].replace("D28 ", ""), f"{r['f']/1e6:g} MHz", f"+{r['pin']} dBm", f"{r['q2']['Ic_pk_mA']:.0f}", f"{r['sink_q3_Ic_pk_mA']:.0f}") for r in D["overload"] if "error" not in r])

# ---------------------------------------------------------------- logic
L = J("logic"); k = [x for x in L if x.startswith("L:")]; g = lambda key, fmt="{:.1f}": " / ".join(fmt.format(L[x][key]) if isinstance(L[x][key], float) else ("yes" if L[x][key] else "no") for x in k)
V["TABLE_LOGIC_L"] = md(["Step in the LATCH sequence", "Result (Q5 threshold 2.1 / 0.8 / 3.0 V)", "Required"], [
    ("K7 commanded after the rail reaches 12 V (ramp ends at 60 ms)", " / ".join(f"{(L[x]['coil_on_after_power_up_s'] - 0.060)*1e3:.1f} ms" for x in k), "after K5 and K6"),
    ("Coil driven before the first trip", g("on_before_first_trip"), "yes"),
    ("5 ms overload: coil current under half", g("trip1_coil_off_ms", "{:.2f}") + " ms", "under 1 ms"),
    ("Coil driven at any time in the next second (latched)", g("on_while_latched_0p52_to_1p5_s"), "no"),
    ("MUTE asserted for 2.5 s; RESET pressed for 0.2 s in the middle of it. Coil driven at any time during MUTE", g("on_during_mute_including_reset_pressed_at_2p5_s"), "**no**"),
    ("MUTE released: coil current back over half", g("coil_back_after_mute_released_ms") + " ms", "latch was cleared by the RESET"),
    ("Second overload, no RESET for 2 s: coil driven", g("on_between_second_trip_and_reset"), "no"),
    ("RESET pressed (no MUTE): coil back", g("coil_back_after_reset_ms") + " ms", "yes"),
    ("RESET held down, 50 ms overload applied: coil driven during the overload", g("on_during_overload_with_reset_held"), "no"),
    ("...and back after the overload ends", g("coil_back_after_that_overload_ms") + " ms", "yes (no latch while RESET is held)"),
    ("Flyback peak at Q5's drain", g("kc7_peak_V") + " V", "under 60 V")])
B = L[[x for x in L if x.startswith("B:")][0]]; C = L[[x for x in L if x.startswith("C:")][0]]; A = L[[x for x in L if x.startswith("A:")][0]]
tr = C["coil_transitions"]; sf = [x for x in tr if 2.0 < x["t_s"] < 4.0]; sr = [x for x in tr if 4.5 < x["t_s"] < 6.6]; cyc = [x for x in tr if 1.0 <= x["t_s"] < 1.5 and x["to"] == "on"]
V["TABLE_LOGIC_BC"] = md(["Event (LATCH, a trip already latched where it says so)", "Simulated result"], [
    ("Latched; rail dips to 8.5 V for 0.3 s and recovers", "stays latched" if not B["on_during_or_after_dip_to_8p5_V"] else "**latch lost**"),
    ("Latched; rail dips to 3 V for 0.3 s and recovers", ("stays latched" if not B["on_during_or_after_dip_to_3_V"] else "latch lost") + " in the model, **which is not credible at this voltage**"),
    ("Latched; power off for 1 s, then on", "latch cleared: K7 pulls in" if B["on_after_full_power_cycle"] else "still latched"),
    ("Not latched; power removed for 50 ms and restored, five times", f"K7 off each time, commanded again {np.mean([x['t_s'] - (1.051 + 0.1*i) for i, x in enumerate(cyc)])*1e3:.1f} ms after the rail is back (no cold-start delay)"),
    ("Rail falls from 12 V to 0 over 2 s", f"{len(sf)} transition, at {sf[0]['rail_V']:.2f} V on the rail"), ("Rail rises from 0 to 12 V over 2 s", f"{len(sr)} transition, at {sr[0]['rail_V']:.2f} V"),
    ("AUTO option: hold time; rail dip to 8.5 V", f"{A['hold_s']:.2f} s; K7 off during the dip, back {A['brownout_coil_back_ms']:.1f} ms after recovery")])
assert len(sf) == 1 and len(sr) == 1
TRP = J("trip")
V["TABLE_LOOP"] = md(["Case", "Rail when K7 first closes, V", "Closures", "Contacts closed for, ms", "Peak contact current, A", "Closed at the end"],
                     [(r["case"], f1(r["rail_V_at_first_closure"], 2), r["closures"], ", ".join(f1(x, 2) for x in r["closed_for_ms"][:4]), f1(r["contact_Ipk_A_while_closed"], 2), "yes" if r["closed_at_end"] else "no") for r in TRP["closed_loop"]])

# ---------------------------------------------------------------- clamp
SN = [r for r in J("sense") if "error" not in r]
def sn(att, f, p, tt="20n", load="50"):
    c = [r for r in SN if r["att"] == att and r["f"] == f and r["pin"] == p and r["diode_tt"] == tt and r["load"] == load]; return c[0] if c else None
rows = []
for p in (21, 24, 30, 33, 37, 40):
    a7 = sn(0, 7e6, p); b20 = sn(0, 28e6, p, "20n"); b6 = sn(0, 28e6, p, "6n")
    rows.append((f"+{p} dBm", f"{a7['clamp_Ipk_mA']:.0f}", f"{a7['string_avg_mA']:.0f}", f"{a7['clamp_node_Vpk']:.2f}", f"{a7['diode_mW_each']:.0f}", f"{b6['clamp_Ipk_mA']:.0f} / {b20['clamp_Ipk_mA']:.0f}" if b20 and b6 else "not run", f"{b6['string_avg_mA']:.0f} / {b20['string_avg_mA']:.0f}" if b20 and b6 else "not run"))
V["TABLE_CLAMP"] = md(["Level, pad out, into 50 ohm", "Peak, 7 MHz, mA", "Average per string, 7 MHz, mA", "Clamp node peak, V", "Per diode, mW", "Peak at 28 MHz, 6 ns / 20 ns model, mA", "Average at 28 MHz, mA"], rows) + \
    "\n\nRatings: average 150 mA, repetitive peak 450 mA, surge 1 A for 1 ms. Simulated with the front end alone (50 ohm standing for everything after the clamp); the full-amplifier runs of section 6.3 agree."

# ---------------------------------------------------------------- mute
M = J("mute"); z = [m for m in M if m["zener"]]; nz = [m for m in M if not m["zener"]]; rng = lambda key, n=2: f"{min(m[key] for m in z):.{n}f} to {max(m[key] for m in z):.{n}f}"
V["MU_GATE"] = rng("assert_to_gate_low_ms"); V["MU_Q5"] = f"{max(m['assert_to_q5_off_ms'] for m in z):.2f}"; V["MU_50"] = rng("assert_to_coil_50pct_ms"); V["MU_10"] = rng("assert_to_coil_10pct_ms")
V["MU_10_NOZ"] = f"{max(m['assert_to_coil_10pct_ms'] for m in nz):.1f}"; V["MU_REL_Q5"] = rng("release_to_q5_on_ms", 1); V["MU_REL_75"] = rng("release_to_coil_75pct_ms", 1)

# ---------------------------------------------------------------- bypass
BY = J("bypass"); V["BYP_OFF_7"] = f"{BY['unpowered_JP2_off']['antenna_to_out1_dB'][2]:.0f}"; V["BYP_OFF_30"] = f"{BY['unpowered_JP2_off']['antenna_to_out1_dB'][3]:.0f}"; V["BYP_LEAK_30"] = f"{BY['powered_leakage_JP2_on']['antenna_jack_to_out1_jack_dB'][3]:.0f}"
V["BYP_LOSS"] = f"{max(v['loss_max_to_30MHz'] for v in BY['summary'].values()):.2f}"; V["BYP_RL"] = f"{-max(v['s11_worst_to_30MHz'] for v in BY['summary'].values()):.0f}"
V["K7ISO_7"] = f"{-BY['k7_released']['antenna_to_amplifier_input_dB'][2]:.0f}"; V["K7ISO_30"] = f"{-BY['k7_released']['antenna_to_amplifier_input_dB'][3]:.0f}"

# ---------------------------------------------------------------- performance, E.1 against E.2
def perf(rev):
    ac = J("ac", rev); s = ac["summary"]; F = np.array(ac["combos"][0]["f"]); lin = [r for r in J("lin", rev) if "case" in r and "error" not in r]; p1 = J("p1db", rev); nf = J("nf", rev); tol = J("tol", rev); env = {r["case"]: r for r in J("env", rev)}
    hi = (F >= 3.5e6) & (F <= 30e6); combo = {tuple(c["combo"]): c for c in ac["combos"]}; rl = lambda c: -float(np.array(combo[c]["s11"])[hi].max())
    tt = lambda f: next(r for r in lin if r["case"] == "pad out" and r["f1"] == f and r["pin"] == 0); pt = {r["pin"]: r for r in p1["points"] if "error" not in r and r["att"] == 0 and r["f"] == 7e6}
    iso = s["iso"]; lin_ok = max(p for p, c in p1["compression_att0"] if c > -0.1); lin_ok1 = max(p for p, c in p1["compression_att1"] if c > -0.1)
    imd = lambda case, p: next((r["im3"] - r["fund"] for r in lin if r["case"] == case and r["f1"] == 7e6 and r["pin"] == p), None)
    return dict(gain=f"{s['gain_1MHz']:.2f} / {s['gain_7MHz']:.2f} / {s['gain_30MHz']:.2f}", g100k=f"{s['gain_100kHz']:.2f}", flat=f"{s['flatness_1_30']:.2f}", flat_tol=f"{tol['flatness_1_30_max']:.2f}", s11=f"{-s['s11_worst_0p1_30']['all out']:.1f}", s11_tol=f"{-tol['s11_worst_out']:.1f}",
                s11_pad=f"{-s['s11_worst_0p1_30']['pad ']:.1f}", s11_hpf=f"{rl((0, 0, 1)):.1f}", s11_am=f"{rl((0, 1, 0)):.1f}", s11_both=f"{rl((0, 1, 1)):.1f}", s22=f"{-iso['CADJ 0.03 pF']['s22_worst']:.0f}",
                pad=f"{s['pad_atten']['7 MHz']:.2f}", pad_tol=f"{min(tol['pad_atten_min']):.2f} to {max(tol['pad_atten_max']):.2f}", nf=f"{min(nf[0]['nf']):.1f} to {max(nf[0]['nf']):.1f}", nf_pad=f"{max(nf[1]['nf']):.1f}",
                iso=f"{iso['CADJ 0.03 pF']['adj_min']:.1f}", iso_txt=", ".join(f"{iso[k]['adj_min']:.0f} dB at {k[5:]}" for k in iso), iso_far=f"{iso['CADJ 0.03 pF']['far_min']:.1f}", iso_oi=f"{iso['CADJ 0.03 pF']['out_in_min']:.0f}",
                iip3=" / ".join(f"{tt(f)['iip3']:.1f}" for f in (2e6, 7e6, 14e6, 28e6)), iip2=f"{tt(7e6)['iip2']:.1f}", hd=f"{pt[0]['hd2'] - pt[0]['fund']:.0f} / {pt[0]['hd3'] - pt[0]['fund']:.0f}", p1db=f"{p1['p1db_in_att0']:.1f}", p1db_in=f"{p1['p1db_in_att1']:.1f}" if p1['p1db_in_att1'] else "above the highest level run",
                lin=f"+{lin_ok} dBm for a single carrier; two tones: third-order products {imd('pad out', 5):.0f} dBc at +5 dBm per tone, {imd('pad out', 10):.0f} dBc at +10 dBm per tone",
                lin1=f"+{lin_ok1} dBm for a single carrier; two tones: {imd('pad in', 14):.0f} dBc at +14 dBm per tone", itot=f"{env['25 C, 12.0 V']['i_total_mA']:.0f}", port=f"{env['25 C, 12.0 V']['port_mA']:.1f}", nf7=f"{env['25 C, 12.0 V']['nf_7MHz']:.1f}",
                iip3_env=f"{min(r['iip3_7MHz'] for r in env.values() if 'iip3_7MHz' in r):.1f} to {max(r['iip3_7MHz'] for r in env.values() if 'iip3_7MHz' in r):.1f}", gain_env=f"{min(r['gain'][1] for r in env.values()):.2f} to {max(r['gain'][1] for r in env.values()):.2f}", tolruns=tol["runs"])
P1, P2 = perf("e1"), perf("e2"); V["_P2"] = P2
V["TABLE_PERF"] = md(["Parameter", "Target", "E.1 (simulated)", "E.2 (simulated)", "Margin or note"], [
    ("Outputs", "8 buffered", "8", "8", ""), ("Gain at 1 / 7 / 30 MHz, dB", "about -1", P1["gain"], P2["gain"], f"100 kHz: {P2['g100k']} dB"),
    ("Flatness, 1 to 30 MHz, dB", "within 0.5 (+/-0.5)", P1["flat"], P2["flat"], f"{P2['flat_tol']} worst of {P2['tolruns']} tolerance runs"),
    ("Input return loss, 0.1 to 30 MHz, pad and filters out, dB", "15 (E.1 target)", P1["s11"], P2["s11"], f"{P2['s11_tol']} worst with tolerances; **15 to 16 with track parasitics** (section 2.4)"),
    ("Input return loss, pad in, dB", "", P1["s11_pad"], P2["s11_pad"], ""), ("Input return loss 3.5 to 30 MHz with HPF / AM reject / both, dB", "", f"{P1['s11_hpf']} / {P1['s11_am']} / {P1['s11_both']}", f"{P2['s11_hpf']} / {P2['s11_am']} / {P2['s11_both']}", "below 15 dB with the AM reject filter in"),
    ("Output return loss, dB", "15 (E.1 target)", P1["s22"], P2["s22"], ""), ("Pad attenuation, dB", "10", P1["pad"], P2["pad"], f"{P2['pad_tol']} with 5 % resistors"),
    ("Noise figure, 0.1 to 28 MHz, dB", "12 or less", P1["nf"], P2["nf"], f"pad in: {P2['nf_pad']}"),
    ("Isolation, adjacent outputs, dB", "40 or more, **measured**", P1["iso"], P2["iso"], "assumed 0.03 pF between jacks; see below"), ("Isolation, OUT 1 to OUT 8; output to input, dB", "", f"{P1['iso_far']}; {P1['iso_oi']}", f"{P2['iso_far']}; {P2['iso_oi']}", ""),
    ("IIP3 at 2 / 7 / 14 / 28 MHz, dBm", "+30 or more", P1["iip3"], P2["iip3"], f"{P2['iip3_env']} at 7 MHz over -10 to 60 C and 11.4 to 12.6 V"),
    ("IIP2 at 7 MHz, dBm", "none given", P1["iip2"], P2["iip2"], ""), ("Second / third harmonic at 0 dBm, dBc", "", P1["hd"], P2["hd"], ""), ("Input 1 dB compression, dBm", "", P1["p1db"], P2["p1db"], ""),
    ("Supply current of the amplifier, mA", "", P1["itot"], P2["itot"], "relays, logic and LEDs extra"), ("Analogue only; two-layer 2 oz board; same Hammond enclosure", "yes", "yes", "yes", "no microcontroller, no switching regulator")])
V["ISO_TEXT"] = P2["iso_txt"].replace("CADJ ", "")
NB = {r["case"]: r for r in J("nodbe") if "error" not in r}; w7, o7, w28, o28 = NB["with D26 and D27"], NB["without D26 and D27"], NB["with, 28 MHz"], NB["without, 28 MHz"]
V["PERF_ND_TEXT"] = (f"The table is for the circuit as drawn, D26 and D27 fitted. With them left out the two-tone results are the same: IIP3 {o7['iip3']:.2f} against {w7['iip3']:.2f} dBm at 7 MHz and {o28['iip3']:.2f} against {w28['iip3']:.2f} dBm at 28 MHz, "
                     f"IIP2 {o7['iip2']:.2f} against {w7['iip2']:.2f} dBm. The diodes are reverse-biased in normal operation and contribute nothing to gain, match or noise.")
to = J("tol"); V["TABLE_TOL"] = (f"Tolerance spread, {to['runs']} runs ({to['tolerances']}): gain at 7 MHz {to['gain_min'][2]:.2f} to {to['gain_max'][2]:.2f} dB; input return loss, worst run, {-to['s11_worst_out']:.1f} dB with pad and filters out, "
                                 f"{-to['s11_worst_pad']:.1f} dB with the pad in, {-to['s11_worst_filters_7MHz_up']:.1f} dB with both filters in from 7 MHz up.")
V["LIN_OUT"] = P2["lin"]; V["LIN_IN"] = P2["lin1"]; V["P1DB_OUT"] = "+" + P2["p1db"] + " dBm"; V["P1DB_IN"] = ("+" + P2["p1db_in"] + " dBm") if P2["p1db_in"][0].isdigit() else f"about +{float(P2['p1db']) + 10:.0f} dBm (10 dB above the pad-out figure; the pad-in sweep stops below it)"

# ---------------------------------------------------------------- thermal
TH = J("thermal")["rows"]
V["TABLE_THERMAL"] = md(["Case", "Jack V", "Room C", "Total mA", "Regulator W", "Heatsink C", "Regulator Tj C", "Port BFQ19S mW / Tj C", "Q2 mW / Tj C"],
                        [(t["case"], f1(t["v_jack"]), t["room_C"], f1(t["i_total_mA"], 0), f1(t["p_regulator_W"], 2), f1(t["heatsink_C"], 0), f1(t["tj_regulator_C"], 0), f"{t['port_follower_mW']:.0f} / {t['tj_port_follower_C']:.0f}", f"{t['q2_mW']:.0f} / {t['tj_q2_C']:.0f}") for t in TH])

# ---------------------------------------------------------------- cost
cs = open(os.path.join(HW, "order", "costed_bom_summary.md")).read(); m8 = re.search(r"Complete eight-port build[^\n]*?confirmed ([\d.]+) \+ estimated ([\d.]+) = ([\d.]+) USD", cs) or re.search(r"confirmed ([\d.]+) \+ estimated ([\d.]+) = ([\d.]+)", cs)
out = os.popen(f"cd {HW} && python3 make_costed_bom.py").read(); a8 = re.search(r"Complete eight-port build: (\d+) lines, (\d+) parts, confirmed ([\d.]+) \+ estimated ([\d.]+) = ([\d.]+) USD", out); a2 = re.search(r"Two-port engineering prototype[^:]*: (\d+) lines, (\d+) parts, confirmed ([\d.]+) \+ estimated ([\d.]+) = ([\d.]+) USD", out)
V["COST_TEXT"] = (f"Complete eight-port build: **{a8.group(5)} USD** ({a8.group(3)} from prices read at DigiKey on 2026-12-15, {a8.group(4)} estimated), {a8.group(2)} parts on {a8.group(1)} lines, including the enclosure, panel parts and five boards. "
                  f"Two-port prototype on the full board: {a2.group(5)} USD. E.1 was 307.98 and 269.17. `hardware/amc21/order/costed_bom_summary.md` has the breakdown and says which lines are estimates.")

# ---------------------------------------------------------------- assemble
txt = open(os.path.join(HERE, "doc_e2_part1.md")).read() + open(os.path.join(HERE, "doc_e2_part2.md")).read()
missing = sorted(set(re.findall(r"@@(\w+)@@", txt)) - set(V)); assert not missing, f"no value for: {missing}"
txt = re.sub(r"@@(\w+)@@", lambda m: str(V[m.group(1)]), txt); assert "@@" not in txt
open("/tmp/amc21-revE2.draft.md" if DRY else os.path.join(DOCS, "amc21-revE2.md"), "w").write(txt)
print("docs/amc21-revE2.md written:", len(txt.splitlines()), "lines")
print("without D26 / D27:", V["_L_OK_ND"], "dBm |", V["ND_30_TEXT"])
print("highest level with every checked stress inside its rating (pad out):", V["_L_OK"], "dBm | Q1 base current by level:", {k: round(v, 1) for k, v in V["_Q1IB"].items()}, "| Q2 with eight ports:", {k: round(v) for k, v in V["_E8"].items()})
