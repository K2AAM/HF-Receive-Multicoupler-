#!/usr/bin/env python3
"""E.4-M (AMC-21M) PSU-01 regulator heatsinking options for Q601 (TIP127) and U601 (LM337), compared with the E.4 shared side wall.
Arithmetic only (same method and limits as soa_e4.py: onsemi TIP120/D Rev.10 Fig.6 with conservative derating, RthJC 1.92 K/W,
LM337 thermal shutdown taken at 160 C, U601 RthJC 3 K/W). Heatsink resistances are CLASS values to be replaced by the chosen
part's data sheet; nothing here is measured.

Worst case carried over from E.4 section 35: sustained regulated-output short, U601 cycling in thermal shutdown, peak 1.5 A,
VCE(Q601) <= 14 V. E.4 result: Q601 peak Tj 138 C at 40 C ambient (shared wall, 0.6 K/W pad, 1.5 K/W wall).
"""
import json, os
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from soa_e4 import soa_dc, RJC

VCE, VIO, TSD, RJC_U = 14.0, 32.4, 160.0, 3.0
def case(name, amb_int, amb_ext, r_q, r_u, shared, pad_q, pad_u, i_lim=1.5, p_norm=14.0 * 0.71):
    """r_q / r_u: sink-to-air of the Q601 / U601 sinks (K/W); shared=True: one sink (r_q) carries both.
    amb_ext is the air the sink sees (room air for an external rear-panel sink, internal air for an internal one)."""
    # sustained short: U601 cycles; its average power is set by its own junction reaching TSD
    ts_q = ts_u = amb_ext + 20.0
    for _ in range(400):
        p_u = max(0.0, min(VIO * i_lim, (TSD - ts_u) / (RJC_U + pad_u)))
        p_q = VCE * p_u / VIO
        if shared: ts_q = ts_u = amb_ext + r_q * (p_u + p_q)
        else: ts_u = amb_ext + r_u * p_u; ts_q = amb_ext + r_q * p_q
    tc = ts_q + p_q * pad_q; tj_pk = tc + VCE * i_lim * RJC
    # normal running, REF worst mains (E.4 section 29 operating point A)
    tc_n = amb_ext + r_q * (p_norm + (2.0 if shared else 0.0)) + p_norm * pad_q; tj_n = tc_n + p_norm * RJC
    return dict(option=name, air_at_sink_C=amb_ext, short_u601_avg_W=round(p_u, 1), short_q601_avg_W=round(p_q, 1),
                short_q601_case_C=round(tc, 1), short_q601_tj_peak_C=round(tj_pk, 1), short_inside_soa=bool(i_lim <= soa_dc(VCE, tc) and tj_pk <= 150),
                normal_q601_case_C=round(tc_n, 1), normal_q601_tj_C=round(tj_n, 1))

R = {"note": __doc__.split("\n")[0], "ambient_room_C": 40}
O = []
# E.4 reference reproduced with this simpler model (internal air 40 + chassis rise; see soa_e4 for the full box model)
O.append(case("E.4 shared side wall, 0.6 K/W pads (reference; soa_e4 gives 138 C with its box model)", 40, 40 + 0.30 * 32.8, 1.5, 1.5, True, 0.6, 0.6))
O.append(case("2U: shared internal sink, Sil-Pad class 0.6 K/W", 40, 57, 1.5, 1.5, True, 0.6, 0.6))
O.append(case("2U: separate internal sinks 2.5 K/W each, mica+grease 0.3 K/W", 40, 57, 2.5, 2.5, False, 0.3, 0.3))
O.append(case("2U/3U: Q601 on its own EXTERNAL rear-panel finned sink 1.5 K/W (room air), U601 on internal wall 1.5 K/W, 0.3 K/W pads", 40, 40, 1.5, 1.5, False, 0.3, 0.3))
O.append(case("3U: Q601 and U601 on separate EXTERNAL rear-panel finned sinks 1.0 K/W each, 0.3 K/W pads", 40, 40, 1.0, 1.0, False, 0.3, 0.3))
O.append(case("3U: one EXTERNAL rear-panel sink 0.7 K/W shared, 0.3 K/W pads", 40, 40, 0.7, 0.7, True, 0.3, 0.3))
# sensitivity: a TO-220 insulator is often nearer 1 K/W than 0.3 K/W (grease + mica, mounting torque dependent) - check the chosen kit
O.append(case("SENSITIVITY: external Q601 sink 1.5 K/W, insulator 1.0 K/W, U601 internal wall 1.5 K/W", 40, 40, 1.5, 1.5, False, 1.0, 1.0))
O.append(case("SENSITIVITY: external Q601 sink 2.5 K/W, insulator 1.0 K/W", 40, 40, 2.5, 1.5, False, 1.0, 1.0))
R["options"] = O
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_tip127_sink_e4m.json"), "w"), indent=1)
for o in O: print(f"{o['option'][:100]:100s} short Tj pk {o['short_q601_tj_peak_C']:6.1f} C (case {o['short_q601_case_C']}) SOA {o['short_inside_soa']} | normal Tj {o['normal_q601_tj_C']}")
