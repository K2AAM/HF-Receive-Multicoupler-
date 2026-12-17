# AMC-21 rev E.4 — as-built configuration (prototype release candidate)

**This is the single source for building and setting up an E.4 board.** It supersedes every population, value and setting instruction in
earlier documents; the design record (`amc21-revE4-tmc-baseline.md`) keeps the history and the reasons. Status: **controlled engineering
prototype candidate; fabrication not authorised; nothing built or measured.** Both assemblies use the same PCB.

**Revision rc2, 2026-12-16 (owner's prototype-preparation brief).** R112 is a **220 Ω metal-film resistor in both assemblies** for
construction and commissioning (rc1's schematic value, PCB value field and BOMs wrongly listed it among the 0 Ω links; only this document
had it right). R115 / R116 are **22 Ω metal film in OPT** and **0 Ω links in REF**. No copper changed. Package index and change record:
`amc21-revE4-prototype-rc2.md`.

**Revision rc2c, 2026-12-17 (independent-review correction package; `amc21-revE4-rc2c.md`).** OPT R115 / R116 are now **47 Ω** for
initial commissioning (22 Ω is retained as the characterisation option); OPT **R602 = 2.0 kΩ** (REF stays 2.2 kΩ) so that −24.0 V is
reachable; **L601 = Bourns 5800-330-RC** (current data sheet: 1.3 A Irms, 2.0 A Isat, 0.090 Ω max) in both; **F601 RXEF250** on a corrected 10.16 mm footprint; **C601 / C602 =
Panasonic ECA-1JHG222**. These supersede the rc2 values below where they differ; the CSVs carry them.

- **OPT** (−24 V, 45 mA per follower) is the intended operating configuration.
- **REF** (faithful TMC, −27 V) is the engineering control: it exists to show what the TMC circuit does, so it keeps the TMC values even where OPT is better.

The machine-readable versions are `hardware/amc21/BOM_amc21_e4_REF.csv`, `BOM_amc21_e4_OPT.csv` and `BOM_amc21_e4_options.csv`
(generated from the schematic source by `make_bom_e4.py`). If this table and the CSVs disagree, the CSVs are right and this table has a typo.

## 1. Parts that differ between the assemblies

| Position | REF (control) | OPT (operating) | Why |
| --- | --- | --- | --- |
| Transformer (off-board) | 28 VAC, 2 A (56 VA), e.g. Hammond 186E28 | 24 VAC, ≥ 2 A | Rail voltage |
| RV601 setting (TP VREG) | **−27.00 V** | **−24.00 V** | Never above −28.0 V: the crowbar may fire. Start from RV601 = 0 Ω (commissioning step 2.4) |
| **R602 (LM337 set resistor)** | **2.2 kΩ** | **2.0 kΩ 1 % (Yageo MFR-25FBF52-2K0), rc2c** | With 2.2 kΩ the −24.0 V set point lies below the lowest reachable voltage at nominal values (`sim/tmc/psu_rc2c.py`) |
| T101 | Candidate A (or D) — from the T1 worksheet | Candidate C or F (B fallback) — from the T1 worksheet | 100 kHz vs 10 kHz response |
| R104 (Q101 emitter) | 330 Ω ½ W | 270 Ω | Q101 current |
| R206/R208, R306/R308, R406/R408, R506/R508 (bias, upper) | 4.7 kΩ | 3.74 kΩ 1 % | 45 mA followers |
| R207/R209 … R507/R509 (bias, lower) | 3.3 kΩ | 2.74 kΩ 1 % | 45 mA followers |
| R210/R211 … R510/R511 (emitter loads) | 220 Ω 2 W | 270 Ω 2 W | 45 mA followers |
| C220/C221 … C520/C521 (input couplings) | not fitted | 0.47 µF film | 10 kHz |
| C207/C208 … C507/C508 (output couplings) | not fitted | 2.2 µF film | 10 kHz |
| C117, C123, C124, C125 | not fitted | fitted (film) | 10 kHz |
| D102 (Q101 reverse-VBE clamp) | not fitted | 1N4148 | Overload protection (+27 dBm class) |
| D201/D202 … D501/D502 (follower reverse-VBE clamps) | not fitted | **1N4148W (SOD-123), bottom side**, directly across each 2N3866's base and emitter pins | Overload protection (section 4) |
| D103/D104 (driver reverse-VBE clamps) | not fitted | **1N4148** | Overload margin of Q103 (section 4) |
| **R115 / R116 (Q102 / Q103 push-pull base stoppers)** | **0 Ω link** (TMC has none) | **47 Ω metal film, 1 %, 0.25 W (Yageo MFR-25FBF52-47R), rc2c**; 22 Ω (MFR-25FBF52-22R) is the characterisation option | rc2c: with the routed, tapped distribution line modelled, 22 Ω screens above 1 at the adverse corner (1.009–1.041) and 47 Ω at 0.959–0.963 (`amc21-revE4-rc2c.md` section 3). rc2 owner decision: simulated nine-jack screen at the slow-transistor, low-tolerance, 60 °C corner improves from 0.997 to 0.964 for 0.01 dB more flatness spread and 0.05 dB more NF (prototype package section 3). 0 / 22 / 47 Ω remain stability-matrix options |

## 2. Parts and settings common to both

| Position | Fit | Note |
| --- | --- | --- |
| **R112 (Q1 base stopper)** | **220 Ω metal film, 1 %, 0.25 W (Yageo MFR-25FBF52-220R), both assemblies — never a 0 Ω link at construction** | Changed only inside the stability matrix; do not reduce for noise figure without the measured stability margin |
| L112, L106, L102, the L2x9 / L2x14 / L2x15 feed links, R865 | 0 Ω links | Footprints for later experiments (R115 / R116: see section 1) |
| R113 / L113 / C113 (Q1 RLC absorber), R114 / C114 (Q1 snubber), R111, C102, C120, C121, C114 | not fitted | Experiment positions (section 7) |
| Q601 (TIP127 pre-regulator) + D608 (33 V) + **D610 (1N4148 in series)** | fitted | Both assemblies |
| **LK8** | **open — never fit** | Bypassing Q601 can exceed U601's limits |
| R609 / Q603 (Q601 current limit option) | **R609 = 0 Ω link, Q603 not fitted** (decided from the TIP127 SOA graph, design record section 35.1) | A current limit would stop F602 clearing a U601 short |
| F601 | RXEF250 (2.5 A hold) | |
| F602 | T 1 A, 5 × 20 mm | |
| Crowbar Q602 (2N6505) + D609 (30 V) + R607 / R608 / C614 | fitted | Fires above about 29.3–33.8 V on VREG |
| D611 **1N5351B (14 V 5 W)** and R605 **56 Ω 5 W** | fitted | Limits the logic / relay rail to ≤ 15.0 V if U602 fails short (relay coils ≤ 125 %, section 35.2) |
| C604, C605, C606 | 50 V parts | |
| JP702 (power-off bypass) | **2–3 OFF** (default); 1–2 ON only with a receiver on OUT 1 that may see the bare antenna | |
| JP801 (overload recovery) | **2–3 LATCH** (default) for first tests; 1–2 AUTO later | |
| J10 mute | R865 0 Ω fitted (ground-referenced input); U803 / R864 (optocoupler) not fitted unless isolation is needed — then remove R865 | |
| Output-pair dummy loads (C2x15, R2x15, C2x16) | only at absent pairs (section 3) | |
| Shield fences FN1–FN4 | optional; fit after first RF measurements | |

## 3. Population stages

| Outputs | Pairs fitted | Links fitted | Dummy loads |
| --- | --- | --- | --- |
| 0 (preamplifier test) | none | LK2 only (LK1, LK3 open) | — |
| 2 | pair 1 (OUT 1, OUT 2) | LK1, LK2, LK3, LK4 | at pair 3 |
| 4 | pairs 1 and 3 (OUT 1, 2, 5, 6) | + LK6 | at pairs 2 and 4 (optional) |
| 8 | all | LK4–LK7 | none |

Pairs 1–2 hang on line half A, pairs 3–4 on half B; fitting pairs 1 and 3 together keeps the two halves equally loaded (TMC symmetry rule).

## 4. Reverse-VBE clamps (D103, D104, D201 … D502)

**OPT: fitted. REF: not fitted** (REF is the TMC control and is limited to +20 dBm anyway). Reason, from the tolerance study in design
record section 30: without them, Q103's reverse base–emitter voltage at +27 dBm reaches 3.57 V against its 3.5 V rating with the slow
2N3866 model ('limits'). With them, every transistor stays below 0.95 V up to +30 dBm in all five model and bias cases. The simulated cost
is nil: gain, match, NF, IIP3 and IIP2 are unchanged to the printed digit.

The follower clamps were moved on 2026-12-16 from DO-35 parts 60 mm away from their transistors to SOD-123 parts on the bottom side,
1.8 mm from the base and emitter pads: the old position put about 70 mm of copper on each follower's base and emitter nodes, which
adds capacitance at both nodes and puts series inductance in the clamp path. The simulation that justified the clamps (section 30)
models them as lumped parts without layout parasitics, so the short placement is the one it describes (design record section 33).

## 5. Assembly order and bottom-side parts

- The eight follower clamps D201 … D502 are the only bottom-side parts. They are SOD-123 diodes soldered on the bottom pads beside each
  2N3866's base and emitter holes (cathode band towards the base). In OPT, fit them **before** the 2N3866s; in REF leave the pads empty.
- Fit the 2N3866s with the clamp bar in place so that the lead length above the board is the bar thickness plus the can seat, the same
  for all eight.
- Everything else is top side, through-hole, except U801 / U802 (MSOP-8, top side).

## 6. Expected DC values (prediction, not measurement)

| Test point | REF | OPT | Meaning |
| --- | --- | --- | --- |
| VREG / VM | −27.0 / −26.9 V | −24.0 / −23.9 V | Set with RV601 |
| PRE | −30.4 to −34.4 V (normal mains) | follows raw −2.2 V | |
| VLOG | −12.0 V (−11.5 to −12.5) | same | |
| E1 | −6.5 V (6.3 V on R104 = 19 mA) | about −5.7 V (21 mA) | Q101 current |
| E3 − E2 | **0.59 V** (39 mA in R108 + R109 = 15 Ω) | same | Set with RV106. *(Earlier documents said 1.17 V: that was wrong.)* |
| EO*n* − K*n* | 13.6 V on 220 Ω = 62 mA | about 12.2 V on 270 Ω = 45 mA | Each follower |
| Supply current (RF section) | about 590 mA | about 453 mA | Plus about 110 mA logic and relays |

Acceptable ranges, the staged currents and the bench-supply limits are in the prototype package (`amc21-revE4-prototype-rc2.md`, sections 6 and 7).

## 7. What the builder may change, and what counts as an experiment

**Authorised configuration experiments** (record each one as an experiment, with before and after measurements):
- stepping R112 (220 → 150 → 100 → 47 Ω) inside the stability matrix;
- R115 / R116 at 0, 22 or 47 Ω (both the same value) inside the stability matrix;
- fitting the Q1 absorber or snubber options;
- fitting L106 1.5 µH; C120 / C121;
- the shield fences;
- JP702 / JP801 settings;
- the optocoupler mute option.

**Everything else is an unexpected result**, not a setting:
- a bias value outside ±15 % of section 6;
- any oscillation;
- a gain or match outside the predictions by more than the measurement uncertainty.

Stop, record it and investigate; do not change parts to make it agree.
