"""Worst-case tables from the stress runs (results_e2_stress.json, results_e2_stress8.json): for each level, the largest value of each stress over every
frequency and filter state that was run, with the case that produced it. Prints markdown. Usage: python3 stress_tables.py"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
R = [r for f in ("results_e2_stress.json", "results_e2_stress8.json") if os.path.exists(os.path.join(HERE, f)) for r in json.load(open(os.path.join(HERE, f))) if 'error' not in r]
Q = [("Clamp diode peak current, mA", lambda r: r['clamp_Ipk_mA']), ("Clamp string average current, mA", lambda r: r['clamp_string_avg_mA']), ("Clamp node peak voltage, V", lambda r: r['clamp_node_Vpk']),
     ("T1 primary peak voltage, V", lambda r: r['t1_primary_Vpk']), ("T1 peak flux density (estimated core area), mT", lambda r: r['t1_flux_peak_mT']),
     ("Q1 collector current peak, mA", lambda r: r['q1']['Ic_pk_mA']), ("Q1 base current peak (forward), mA", lambda r: r['q1']['Ib_fwd_pk_mA']), ("Q1 base current peak (reverse: charge swept out after saturation), mA", lambda r: max(0.0, r['q1']['Ib_rev_pk_mA'])), ("Q1 reverse base-emitter voltage, V", lambda r: r['q1']['Vbe_rev_pk_V']),
     ("Q2 collector current peak, mA", lambda r: r['q2']['Ic_pk_mA']), ("Q2 base current peak (forward), mA", lambda r: r['q2']['Ib_fwd_pk_mA']), ("Q2 base current peak (reverse), mA", lambda r: max(0.0, r['q2']['Ib_rev_pk_mA'])), ("Q2 reverse base-emitter voltage, V", lambda r: r['q2']['Vbe_rev_pk_V']),
     ("Port follower collector current peak, mA", lambda r: r['port1']['Ic_pk_mA']), ("Port follower base current peak (forward), mA", lambda r: r['port1']['Ib_fwd_pk_mA']), ("Port follower base current peak (reverse), mA", lambda r: max(0.0, r['port1']['Ib_rev_pk_mA'])),
     ("Port follower reverse base-emitter voltage, V", lambda r: r['port1']['Vbe_rev_pk_V']), ("Port follower collector-emitter voltage peak, V", lambda r: r['port1']['Vce_pk_V']), ("Q3 (sink) collector current peak, mA", lambda r: r['sink_q3_Ic_pk_mA'] or 0),
     ("D26 peak current, mA", lambda r: r['d26_Ipk_mA']), ("D27 peak current, mA", lambda r: r['d27_Ipk_mA']), ("Largest filter inductor peak current, mA", lambda r: max(r['inductor_Ipk_mA'].values()) if r['inductor_Ipk_mA'] else 0)]
def table(sel, levels, title):
    rows = [r for r in R if sel(r)]; print(f"\n**{title}**\n\n| Stress | " + " | ".join(f"{p:+d} dBm" for p in levels) + " |\n|---|" + "---|"*len(levels))
    for name, f in Q:
        cells = []
        for p in levels:
            c = [r for r in rows if r['pin'] == p]
            if not c: cells.append("not run"); continue
            w = max(c, key=f); fs = "none" if not w['fe'] or not any(w['fe'].get(k) for k in ('bsf', 'hpf')) else "+".join(n for k, n in (('bsf', 'AM'), ('hpf', 'HPF')) if w['fe'].get(k))
            cells.append(f"{f(w):.3g} ({w['f']/1e6:g} MHz, {fs}{'' if w['_u'] else ', 8 ports'})")
        print(f"| {name} | " + " | ".join(cells) + " |")
    print(f"\nRuns behind this table: {len(rows)}.")
for r in R: r['_u'] = {} if "8 ports" in r['case'] else {'N': 2}      # empty = all eight ports fitted
base = lambda r: "WITHOUT" not in r['case'] and "after 6 ms" not in r['case'] and "40 kHz" not in r['case'] and "start of the burst" not in r['case'] and "reference" not in r['case']
if __name__ == "__main__":
    table(lambda r: base(r) and not r['fe'].get('att') and r['_u'], (16, 20, 21, 24, 27, 30, 37), "Pad out, two ports fitted: worst case over frequency (0.1 to 28 MHz) and filter state")
    table(lambda r: base(r) and r['fe'].get('att'), (30, 37, 40), "Pad in: worst case over frequency and filter state")
    table(lambda r: "WITHOUT" in r['case'] and r['_u'], (14, 16, 18, 20, 24, 30), "Without D28 (the revision E.1 circuit), 7 MHz, pad and filters out")
    table(lambda r: r['case'].startswith("8 ports, pad"), (16, 20, 24, 27, 30), "All eight ports fitted, pad and filters out")
