#!/usr/bin/env python3
"""Bench grounding diagram for E.4 commissioning from a floating low-voltage DC supply (rc2b). Writes amc21_e4_bench_grounding.pdf.
Mains operation of the multicoupler is not authorised; instruments use their normal earthed mains cords (protective earth never defeated)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(16.5, 11.7)); ax.set_xlim(0, 165); ax.set_ylim(-14, 117); ax.axis("off")
def box(x, y, w, h, t, fc="white", ec="k", fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def line(xs, ys, c="k", lw=1.6, ls="-"): ax.plot(xs, ys, color=c, lw=lw, ls=ls)
def earth(x, y):
    for i, w in enumerate((3, 2, 1)): ax.plot([x - w, x + w], [y - i * 0.9, y - i * 0.9], color="green", lw=1.4)
ax.text(82.5, 113, "AMC-21 E.4 — bench grounding during low-voltage DC commissioning (rc2b)", ha="center", fontsize=13, weight="bold")
ax.text(82.5, 109, "Board GND is the MOST POSITIVE node; VM (−24 V OPT / −27 V REF) and PRE (about −30 V) are negative. Green = protective earth (PE). Blue = board GND / coax shields. Red = negative rails.", ha="center", fontsize=8)
# mains / PE bus
line([8, 157], [100, 100], c="green", lw=2.2); ax.text(9, 101.5, "Mains outlet strip — protective earth (PE) of every earthed instrument (never defeated, no cheater plugs)", fontsize=7.5, color="green")
inst = [(48, "Tek 2465A\nprobe ground = PE"), (74, "SV4401A VNA\n(via USB / PC: PE)"), (100, "R&S SMG / HP 8601A\nBNC shells = PE"), (126, "TinySA Ultra\n(via USB / PC: PE)")]
for x, t in inst:
    box(x, 84, 20, 9, t, fc="#eef6ee"); line([x + 10, x + 10], [93.5, 100], c="green"); line([x + 10, x + 10], [83.5, 66], c="tab:blue")
ax.text(60, 77, "every coax shield and every scope ground clip lands on board GND only (through a DC block on VNA / analyser / generator ports)", fontsize=7.5, color="tab:blue")
box(8, 84, 24, 9, "HP 34401A DMM\ninputs FLOATING\n(use for rail voltages)", fc="#f3f3f3"); line([20, 20], [93.5, 100], c="green", ls=":")
line([16, 16, 44], [83.5, 60, 60], c="0.4", ls="--"); line([24, 24, 44], [83.5, 54, 54], c="0.4", ls="--"); ax.text(25, 79, "HI / LO float:\nmay measure a rail", fontsize=6.5, color="0.3")
box(8, 38, 26, 12, "B&K 1652, SERIES mode\nfloating output (0–48 V, 0.5 A)\nNO link to its earth terminal", fc="#fff6e6")
line([8.5, 5, 5], [44, 44, 100], c="green", ls=":"); ax.text(1, 70, "1652 PE:\nits chassis\nonly", fontsize=6, color="green")
line([28, 28, 44], [50.5, 66, 66], c="tab:blue"); ax.text(29, 67, "+ out", fontsize=7, color="tab:blue")
line([28, 28, 44], [37.5, 54, 54], c="tab:red", lw=0); line([22, 22, 44], [37.5, 32, 32], c="tab:red"); ax.text(23, 33, "− out", fontsize=7, color="tab:red")
box(44, 28, 112, 44, "", fc="#eef3fb", ec="tab:blue"); ax.text(100, 69, "E.4 BOARD  (J601 accepts either polarity: bridge)", ha="center", fontsize=10, weight="bold")
line([44, 156], [66, 66], c="tab:blue", lw=2.6); ax.text(46, 62.5, "board GND: In1 plane, MH pads, BNC shells, clamp bar, Q103 and follower cases — the MOST POSITIVE node", fontsize=7, color="tab:blue")
line([44, 156], [54, 54], c="tab:red", lw=2.0); ax.text(46, 50.5, "negative rails: RNEG / PRE (about −30 V) → VREG / VM (−24 V OPT, −27 V REF) → VLOG (−12 V); Q101 / Q102 cases and sleeves at VP", fontsize=7, color="tab:red")
line([44, 44], [32, 54], c="tab:red")
box(44, 12, 112, 6, "aluminium base plate — bonded to board GND at the six MH standoffs; at PE potential whenever an earthed instrument is connected", fc="#e8e8e8", fs=7)
for x in (52, 75, 98, 121, 144): line([x, x], [18.5, 27.5], c="tab:blue", lw=1.2)
# rules
rules = ["RULES",
 "1. Board GND will be at PE potential as soon as any earthed instrument is connected through a coax or a scope probe. That is expected and safe here:",
 "   the DC supply floats, so this earth reference does not short anything and does not form a loop through the supply.",
 "2. Never connect an earthed ground (scope ground clip, coax shield, analyser input shell) to VM, PRE, VREG, VLOG, RNEG or any negative node.",
 "   With another earthed instrument on board GND, that would short the rail to GND through PE (current limited only by the supply limit).",
 "3. Measure negative rails with the 34401A (floating) or with a scope probe TIP on the rail and its ground clip on board GND.",
 "4. Do not link either 1652 output terminal to its earth terminal. Do not lift or defeat the PE of any instrument. No cheater plugs.",
 "5. Plug every instrument into the same outlet strip to keep the PE loop small; route coax and probe leads together.",
 "6. Use a DC block on every VNA / analyser / generator port (commissioning step 0): the board's RF ports can carry a rail voltage under a fault.",
 "7. The base plate, clamp bar, BNC shells and MH standoffs are board GND. The Q101 / Q102 cases and their sleeves are at VP (negative rail): keep them off the plate and any instrument ground.",
 "8. Mains operation of the multicoupler (transformer T601) is NOT authorised; no mains wiring on the bench plate."]
tx = fig.add_axes([0.04, 0.01, 0.92, 0.09]); tx.axis("off")
col = [rules[:6], rules[6:]]
for c, rr in enumerate(col):
    for i, t in enumerate(rr): tx.text(c * 0.5, 1 - i * 0.2, t, fontsize=6.4, weight="bold" if t == 'RULES' else None, va="top")
fig.savefig("amc21_e4_bench_grounding.pdf"); print("wrote amc21_e4_bench_grounding.pdf")
