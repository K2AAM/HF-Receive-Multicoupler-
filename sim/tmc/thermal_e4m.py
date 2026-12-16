#!/usr/bin/env python3
"""E.4-M first-pass thermal comparison (arithmetic, not measured): 2U Hammond RM2U1913VBK (88.9 x 421.6 x 330.2 mm, vented top/bottom)
vs the E.4 box, with the E.4 power budget (thermal_e4.py). Surface heat-transfer coefficient taken from the E.4 model (box surface rise
9.8 K at 32.8 W over 0.333 m2 -> about 10 W/m2K). In a rack the top and bottom are shaded by neighbours: modelled as losing them.
Output-device junctions for three mountings: TMC-style push-on star fin per can (45 K/W + 1 contact), a two-can clamp block per card
bolted to its rear plate (case-block 5 K/W, block to rear frame 3 K/W for the card's two cans in parallel = per-card 3 K/W, frame to
ambient via the enclosure), and the E.4 shared clamp bar (for reference). RthJC 35 K/W (2N3866: 5 W at TC 25 C, Tj 200 C)."""
import json, os
H = 32.8 / (9.8 * 0.333)
def area(h, w, d, top=True): return 2 * (w * d) * (1 if top else 0) + 2 * (h * w + h * d)
BOX = {"2U rack, free top/bottom": area(0.0889, 0.4216, 0.3302), "2U rack, top/bottom shaded by neighbours": area(0.0889, 0.4216, 0.3302, top=False),
       "3U rack, top/bottom shaded": area(0.1333, 0.4216, 0.3302, top=False)}
P = {"REF": dict(total=32.8, per_dev=0.81), "OPT": dict(total=23.3, per_dev=0.53)}
R = {}
for b, A in BOX.items():
    for asm, p in P.items():
        surf = p["total"] / (H * A); air = surf * 1.8 * 0.55   # vented: the E.4 model's vented air rise was about 0.55 of sealed (9.8 vs 17.7 K)
        for amb in (25, 40):
            ch = amb + surf; ai = amb + air
            R[f"{b} | {asm} | {amb} C"] = dict(area_m2=round(A, 3), chassis_C=round(ch, 1), internal_air_C=round(ai, 1),
                Tj_star_fin=round(ai + p["per_dev"] * (35 + 46), 0), Tj_card_clamp_block=round(ch + 2 * p["per_dev"] * 3 + p["per_dev"] * (35 + 5), 0))
json.dump(dict(h_W_m2K=round(H, 1), results=R), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_thermal_e4m.json"), "w"), indent=1)
for k, v in R.items(): print(f"{k:58s} {v}")
