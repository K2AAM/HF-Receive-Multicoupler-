# Sections 4 to 8: the E.2 instability, method, remedies, results for the selected design, output buffers.
ST = J("selftest"); MECH = J("mech"); DAMP = {r['case']: r for r in J("damp")}; REP = J("repro"); MAT = J("matrix"); VERJ = J("verify"); VER = VERJ["rows"]; TRAN = J("tran"); KMU = J("kmu"); LOOP = J("loop"); TL = json.load(open(os.path.join(HW, "tracelen_revE3.json")))
for name, L in (("selftest", ST['e2']), ("mech", MECH), ("damp", list(DAMP.values())), ("tran", TRAN), ("verify", VER), ("kmu", KMU), ("loop", LOOP)): assert not [r for r in L if 'error' in r], (name, [r for r in L if 'error' in r][:2])
assert not [r for r in MAT if r.get('error') or r.get('errors')]
def rh(r): return "none" if not r.get('rhp') else "; ".join(f"**{f:.0f} MHz, +{s:.3f}** ({n} node{'s' if n > 1 else ''})" for f, s, n in r['rhp'])
def nz(r, lo, hi): m = near(r, lo, hi); return "-" if not m else f"{m[0]:.3f} at {m[1]:.0f} MHz"
def near(r, lo, hi): m = [(z, f) for f, z in r.get('modes', []) if lo <= f <= hi]; return min(m) if m else None
# 4.1 reproduction
def reprow(r):
    q, trk, dio = [x.strip() for x in r['case'].split(";")]; m = r.get('rhp_modes', [])
    return (q, trk, dio, "none" if not m else "; ".join(f"**{x['f_MHz']:.0f} MHz, +{x['sigma_over_w']:.3f}** ({len(x['nodes'])} nodes)" for x in m), "-" if r['zeta_min'] is None else f"{r['zeta_min']:.3f} at {r['f_MHz']:.0f} MHz")
T_REP = md(["Transistor model", "Parasitic model", "Diodes", "Right-half-plane (growing) pole pairs: frequency, sigma / omega", "Least-damped decaying mode above 20 MHz"], [reprow(r) for r in REP])
byrep = {r['case']: r for r in REP}; unst = lambda k: bool(byrep[k].get('rhp_modes'))
assert unst("E.2 approximate BFQ19S model; E.2 lossless track model; D26, D27 fitted") and unst("Infineon BFQ19S model; E.2 lossless track model; D26, D27 fitted") and not unst("E.2 approximate BFQ19S model; no track model; D26, D27 fitted")
assert unst("Infineon BFQ19S model; E.3 lossy model; D26, D27 out") and unst("E.2 approximate BFQ19S model; E.3 lossy model; D26, D27 out") and not any(unst(k) for k in byrep if k.startswith("PXT2222A"))
T_MECH = md(["BFQ19S (Infineon model), E.2 circuit and routed lengths", "Growing pole pairs", "Least-damped decaying mode, 300 MHz to 1.5 GHz"], [(r['case'].replace("BFQ19S (Infineon model), ", ""), rh(r), nz(r, 300, 1500)) for r in MECH])
mk = {r['case'].replace("BFQ19S (Infineon model), ", ""): r for r in MECH}
def mst(k): return "grows" if mk[k].get('rhp') else "decays"
MECH_TXT = "; ".join(f"{k.split(': ')[1]}: {mst(k)}" for k in mk if k.startswith("D26, D27 out"))
# 5.1 self-test
T_ST = md(["Test circuit (what is known about it)", "Poles found: frequency MHz, sigma / omega (negative = decaying)", "Growing poles reported"], [(r['case'], "; ".join(f"{k}: " + ", ".join(f"{f:g}, {s:+.4f}" for f, s in v[:4]) for k, v in r['poles'].items()), ", ".join(f"{f:g} MHz, +{s:.4f}" for f, s in r['rhp']) or "none") for r in ST['known']]
           + [(r['case'], "lightly damped: " + (", ".join(f"{f} MHz, -{z:.3f}" for f, z in r['modes'] if z < 0.05) or "none under 0.05"), rh(r)) for r in ST['e2']])
# 5.2 parasitic table
d = TL['driver']; pp = TL['par2']; Lmm, Cmm, Z0 = microstrip()
T_PAR = md(["Parasitic", "Value", "Basis"], [
 ("Track lengths round Q1, Q2 and the sink", f"R4 far pad to C14 {d['b1c_feed']} mm; R4 to Q1 base {d['r4_b1']}; Q1 emitter to R6 {d['e1_r6']}, to D26 {d['d26_a']}; D26 to R4 {d['d26_k']}; R6 to Q2 base {d['r6_b2']}; Q2 emitter to D27 {d['d27_a']}, to C16 {d['e2_c16']}; D27 to R6 {d['d27_k']}; D27 anode to Q3 {d['e2_q3']}, to D28 {d['e2_d28']}; Q3 base to D28 {d['sbd_q3']} mm", "**Extracted** from the routed board (`tracelen_e3.py`: shortest copper path between pad centres)"),
 ("Track lengths at each port", f"stopper to base {pp['port_b']} mm; emitter to the 47 ohm resistor {pp['port_e_ro']}; emitter to the sink {pp['port_e_sink']}; collector to its decoupler {pp['port_c']} (including the 7.6 mm wire link); driver collectors to their decouplers {pp['drv_c1']} and {pp['drv_c2']} mm", "**Extracted**; ports 1 and 8 checked equal"),
 ("Track inductance and capacitance", f"{Lmm*1e9:.2f} nH and {Cmm*1e12:.3f} pF per mm ({Z0:.0f} ohm)", "**Calculated**: Hammerstad's microstrip formulas, 0.4 mm track, 70 um copper, 1.6 mm FR-4, permittivity 4.5. Varied: 0.25 and 0.8 mm width, permittivity 4.2 and 4.8, 1.5 mm board"),
 ("Track model", "sections of at most 2.5 mm, each a series L and R and a shunt C with a parallel loss resistor", "A distributed line is warranted above about 1 GHz, where 30 mm is a quarter wave; 2.5 mm sections are under a twentieth of a wavelength at 3 GHz"),
 ("Conductor loss", f"{r_ac(300e6)*1e3:.0f} milliohm per mm at 300 MHz ({r_ac(100e6)*1e3:.0f} at 100 MHz, {r_ac(1e9)*1e3:.0f} at 1 GHz)", "**Calculated** from copper's surface resistance over the track width, times 1.5 for the return current (the 1.5 is an **estimate**). Entered as a fixed resistance evaluated at 300 MHz, because one netlist has to serve AC and transient runs; runs repeated with the 100 MHz and 1 GHz values and with no loss at all"),
 ("Dielectric loss", "loss tangent 0.02", "**Assumed** (typical FR-4). Varied 0.01 to 0.03. Same fixed-frequency treatment"),
 ("Lead inductance of an axial part", "6 nH lying flat, 9 nH standing on end", "**Estimates**. Varied 3 to 12 and 5 to 15 nH"),
 ("Capacitance across a resistor body", "0.25 pF", "**Estimate**. Varied 0 to 0.5 pF"),
 ("100 nF decoupling capacitor", "1.5 nH and 0.05 ohm in series", "**Estimates** for a leaded ceramic with its leads. Varied 0.5 to 3 nH, 0.01 to 0.2 ohm"),
 ("Transistor packages", "BFQ19S: Infineon's package model. PXT2222A: 1.5 nH base and emitter, 0.6 nH collector, 0.1 pF pad to pad", "Maker's model; **estimates**"),
 ("Diode capacitance (D26, D27)", "4 pF at zero bias, which is the 1N4148's maximum", "Data-sheet maximum. Varied 1 to 8 pF"),
 ("T1", "leakage 30 nH referred to the primary; 4 pF between windings, 3 pF across the secondary", "**Assumed**; never measured. Varied 15 to 200 nH and half to double the capacitances. Core loss is not modelled"),
 ("Coupling between a base track and the neighbouring emitter track", "none; 0.2 and 0.5 pF in the sensitivity runs", "**Estimate** of an upper bound for 3 mm of parallel run"),
 ("Ground", "ideal", "The bottom layer is an unbroken plane under the amplifier; via and plane inductance are **not modelled**"),
 ("Supply rail", "regulator output impedance, C20 to C23 with their damping resistors, rail resistance and inductance per millimetre", "As in rev D to E.2: **estimates**. It contains no model of the regulator's feedback loop")])
