# AMC-21 rev E.4 — prototype release candidate 2 (rc2): package index, changes and prototype procedures

Date 2026-12-16. Branch `amc21-revE4`. Follows the owner's prototype-preparation brief of 2026-12-16 (14:48).

**Status: controlled engineering prototype candidate. Fabrication, component purchasing and mains operation are NOT authorised by this
document. Nothing has been built or measured.** Every figure below is labelled as one of: **specification** (owner's requirement),
**simulation** (ngspice model, estimated parasitics), **calculation** (arithmetic from stated values) or **measurement** (none yet).
The baseline is preserved: rc1 (`amc21-revE4-prototype-rc1.zip`, commit `5dfbdac`) is untouched; rc2 is a new archive.

This is a prototype-preparation exercise, not an architectural revision: no copper, no topology and no RF value other than the three
stoppers below has changed.

## 1. What changed from rc1

| # | Change | Files |
| --- | --- | --- |
| 1 | **R112 (Q101 base stopper) = 220 Ω metal film in both assemblies.** rc1's schematic, netlist, PCB value field and BOMs listed it among the 0 Ω links; only the as-built table had 220 Ω. A builder following the BOM would have fitted a link | `design_e4.py` → schematic, netlist, PCB value/MPN fields, all BOMs, placement files, drawings |
| 2 | **R115 / R116 (Q102 / Q103 push-pull base stoppers): OPT 22 Ω metal film; REF 0 Ω links** (schematic value stays the REF link; the OPT value is applied by the population rules, like every other OPT difference) | `design_e4.py` notes, `make_bom_e4.py`, BOMs, as-built §1 |
| 3 | Flatness criteria separated into objective / simulation / prototype acceptance (section 4) | this document, readiness |
| 4 | Thermal acceptance changed from case temperature to **calculated junction temperature** from measured dissipation (section 12) | commissioning §9, worksheet W7, `sim/tmc/thermal_e4.py` |
| 5 | Commissioning current limits corrected (rc1 steps 2.2–2.4 and 4 did not allow for the ≈ 110 mA logic and relay current); bench supply plan for the owner's B&K 1652 (section 7) | commissioning §0, §2–§6 |
| 6 | Procedures reviewed against the owner's bench (section 10); T1 worksheet gains a bench note | commissioning §0, T1 worksheet §4 |
| 7 | New: assembly-specific placement files, population map, shopping list, population verification | `amc21_e4_placement_{REF,OPT}.csv`, `amc21_e4_population.pdf`, `SHOPPING_amc21_e4_prototype.csv`, `verify_pop_e4.py` / `.txt` |
| 8 | Simulation: prototype population study (`charb_study.py proto`, `PROTO_REF` / `PROTO_OPT` are the prototype defaults); thermal model with R_thJC 35 and 60 °C/W | `sim/tmc/charb_study.py`, `results_charb_proto.json`, `thermal_e4.py`, `results_thermal_e4.json` |
| 9 | RF review plot annotations (R112, R115 / R116) | `review_plots_e4.py`, `amc21_e4_rf_review.pdf` |

No PCB routing changed: segments, vias and zones are identical in count to rc1 (1413 / 2127 / 73) and the only board-file difference is
R112's Value and MPN fields.

## 2. Initial recommended population (the three positions that changed)

| Position | Function | REF (TMC control) | OPT (initial prototype) | Stability-matrix options |
| --- | --- | --- | --- | --- |
| **R112** | Q101 base stopper | **220 Ω** MF 1 % 0.25 W, Yageo MFR-25FBF52-220R | **220 Ω** (same) | 220 → 150 → 100 → 47 Ω, only after the matrix passes at 220 Ω |
| **R115** | Q102 base stopper | 0 Ω link (Yageo ZOR-25-B-52-0R) | **22 Ω** MF 1 % 0.25 W, Yageo MFR-25FBF52-22R | 0 / 22 / 47 Ω |
| **R116** | Q103 base stopper | 0 Ω link | **22 Ω** MF (same) | 0 / 22 / 47 Ω (always equal to R115) |

**No document in the package tells the builder to fit R112 as a link.** This was checked mechanically in every artifact that carries a
value (`hardware/amc21/verify_pop_e4.py`, output in `verify_pop_e4.txt`): design table, schematic, netlist, schematic PDF, PCB value
fields, REF / OPT / options BOMs, both placement files, shopping list, simulation defaults, as-built and commissioning documents — all
PASS. The assembly drawings (`amc21_e4_assembly_*.pdf`) show references only; values come from the BOM or the population map.

Optional damping positions (all **not fitted** initially): R113 / C113 / L113 (Q1 RLC absorber), R114 / C114 (Q1 emitter snubber),
C120 / C121, R111, C102, C209 … C510 (output compensation), C219 … C519 (module-rail bypass), L106 1.5 µH (fitted as a link).

## 3. Push-pull base stoppers: simulation basis (owner's decision recorded)

**Simulation**, E.4 netlist (`sim/tmc/charb_study.py proto`, `results_charb_proto.json`). R112 = 220 Ω in every case; OPT includes its
reverse-VBE clamps and film LF extensions. Nine-jack scaled-norm screen on the no-front-end basis (as design record section 24), 30–300
MHz; "low corner" = R112 −10 %, output stoppers −5 %, T1 leakage −30 %, chokes −20 %. A screen below 1 is a model result, **not proof of
stability**; above 1 would not prove oscillation.

| Case | Screen, slow ('limits') 2N3866, nominal 25 °C | Same, low corner, 60 °C | Flatness 1–30 MHz typ / limits / fast (dB) | Gain 7 / 30 MHz (dB) | NF 1 / 7 / 30 MHz (dB) | IIP3 7 / 28 MHz (dBm) | IIP2 7 / 28 MHz (dBm) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REF, R115 / R116 0 Ω | 0.922 | 0.961 | 0.040 / 0.053 / 0.203 | +2.20 / +2.17 | 12.23 / 12.33 / 13.72 | 42.9 / 35.7 | 60 / 40 |
| **OPT, 22 Ω (initial)** | 0.979 (at 296 MHz, band edge) | **0.964** (88 MHz) | 0.148 / **0.264** / 0.108 | +2.14 / +2.24 | 12.13 / 12.23 / 13.85 | 41.5 / 34.5 | 63 / 38 |
| OPT, 0 Ω (experiment) | 0.979 | **0.997** (88 MHz) | 0.135 / 0.231 / 0.094 | +2.14 / +2.24 | 12.08 / 12.18 / 13.79 | 41.6 / 34.7 | 64 / 38 |
| OPT, 47 Ω (experiment) | 0.979 | 0.960 | 0.156 / 0.296 / 0.132 | +2.13 / +2.25 | 12.20 / 12.31 / 13.92 | 41.3 / 34.2 | 63 / 37 |

With the alternative 2N5160 model set, flatness is 0.390 dB (OPT 22 Ω), 0.402 (0 Ω), 0.379 (47 Ω), 0.483 (REF). Above 300 MHz every case
approaches 1.000 — the passive high-frequency edge already recorded in design record section 24, not a negative-resistance region.
The E.4-M branch's comparison (`results_e4_ppstop_compare.json`, built with that branch's netlist builder) gave 1.001 / 0.968 for the
same two OPT corner cases; the 0.004 difference is the two builders' parasitic sets, and both show the same improvement.

Decision (owner): 22 Ω in OPT; REF keeps the TMC's links. Cost: +0.01 to +0.03 dB flatness spread, +0.05 dB NF, −0.1 to −0.2 dB IIP3.

## 4. Flatness: objective, simulation, acceptance

| | REF | OPT |
| --- | --- | --- |
| **Engineering objective** (specification) | ≤ 0.25 dB, 1–30 MHz | ≤ 0.25 dB, 1–30 MHz (retained) |
| **Simulated** (typical / slow / fast 2N3866; 2N5160 set B) | 0.040 / 0.053 / 0.203; 0.483 | 0.148 / 0.264 / 0.108; 0.390 |
| **Prototype acceptance** (measured, VNA through-calibrated with DC blocks) | **0.25 dB** | **0.40 dB provisional**, subject to measured performance |

The OPT acceptance limit is a prototype criterion, not a new design objective. The amplifier is not to be redesigned to recover a few
hundredths of a decibel. A measured OPT result between 0.25 and 0.40 dB passes the prototype gate and is recorded against the objective.
Measurement uncertainty (about ±0.1 dB, commissioning §8) is reported beside the result, not subtracted from it.

## 5. Package contents

| Item | File(s) |
| --- | --- |
| Complete KiCad project (KiCad 9.0.3) | `hardware/amc21/amc21_e4.kicad_pro / .kicad_sch / .kicad_pcb / .kicad_sym`, `sym-lib-table`, `fp-lib-table`, `amc21_e4_fp.pretty`, `amc21.pretty` |
| Schematic (REF values; OPT differences in the BOMs and population map) | `amc21_e4_schematic.pdf` |
| BOMs | `BOM_amc21_e4_REF.csv`, `BOM_amc21_e4_OPT.csv`, `BOM_amc21_e4_options.csv` (every option and its state in each assembly) |
| Initial recommended OPT population | `BOM_amc21_e4_OPT.csv`, `amc21-revE4-as-built.md`, section 2 above |
| Optional damping components | `BOM_amc21_e4_options.csv`, section 2, shopping list category B |
| PCB assembly drawings | `amc21_e4_assembly_top.pdf`, `amc21_e4_assembly_bottom.pdf` (mirrored), `amc21_e4_copper.pdf`, `amc21_e4_rf_review.pdf` |
| Component placement reference | `amc21_e4_population.pdf` (per assembly, top and bottom, values shown), `amc21_e4_placement_REF.csv`, `amc21_e4_placement_OPT.csv`, `amc21_e4_placement.csv` (raw KiCad export) |
| Transformer winding and characterization | `amc21-revE4-T1-worksheet.md` (§3 winding, §4 measurement, §5 decision rules; bench note in §4) |
| Staged 2- / 4- / 8-output assembly | section 8; as-built §3 |
| DC bias expectations and ranges | section 6; as-built §6 |
| Bench supply requirements and limits | section 7; commissioning §0, §2–§6 |
| RF commissioning | `amc21-revE4-commissioning.md` §4–§8 |
| Stability test matrix | section 11; worksheet W5 |
| Thermal measurement worksheet | section 12; worksheet W7 |
| Outstanding engineering and safety checks | section 13; `amc21-revE4-readiness.md` |
| Shopping list | `SHOPPING_amc21_e4_prototype.csv`, section 14 |
| Reports | `erc_e4_kicad9.rpt`, `drc_e4_kicad9.rpt`, `verify_pop_e4.txt` |
| Manifest | `MANIFEST.txt` in the archive: commit identifier and SHA-256 of every file |

## 6. DC bias expectations and acceptable ranges (calculation from the schematic; not measured)

"Acceptable" = within the range; outside it is an **unexpected result** (stop, record, investigate — commissioning preamble). Ranges are
±15 % unless stated, the same rule as as-built §7.

| Quantity | Where | REF expected (range) | OPT expected (range) |
| --- | --- | --- | --- |
| VREG / VM | TP3 / VM | −27.00 V set (−26.9 to −27.1 after warm-up) | −24.00 V set (−23.9 to −24.1) |
| VLOG | TP | −12.0 V (−11.5 to −12.5) | same |
| PRE (bench input 34 V) | TP | about −30.4 V (−29 to −32) | same |
| Q101 emitter E1 | TP7 | −6.5 V (−5.5 to −7.5) | −5.7 V (−4.8 to −6.6) |
| Q101 current, from V(R104) / R104 | R104 | 19 mA (16–22) | 21 mA (18–24) |
| E3 − E2 (set with RV106) | TP10 − TP9 | 0.59 V set (39 mA); must be settable | same |
| Push-pull midpoint O | TP8 | about half the rail, −13 V (−12 to −14) | about −12 V (−11 to −13) |
| LK2 current (preamplifier) | meter in LK2 | about 60 mA (45–80) | about 60 mA (45–80) |
| EO*n* − K*n* (each follower) | across R*x*10 ∥ R*x*11 | 13.6 V (11.6–15.6) → 62 mA | 12.2 V (10.4–14.0) → 45 mA |
| Per-pair link current (LK4 … LK7) | meter in the link | about 131 mA (111–151) | about 97 mA (83–112) |
| Supply current from the bench (incl. ≈ 110 mA logic and relays) | bench meter | preamp stage 0.17 A; 2 outputs 0.30 A; 4 outputs 0.43 A; 8 outputs 0.70 A | 0.17 / 0.27 / 0.37 / 0.56 A |
| Any follower pair mismatch | two followers of one pair | — | EO − K of the two within 5 % of each other (indicates bias or transistor mismatch; record, not a stop) |

## 7. Bench supply requirements and current limits

The board's ground is its **positive** rail; the bench supply must be **floating** (no earth link on either terminal) and connects only
to J601 (either polarity, through the bridge). Owner's supply: **B&K 1652**, 2 × 0–24 V / 0.5 A; **series mode 0–48 V / 0.5 A** is the
only mode that reaches the 34 V used below (parallel mode, 24 V / 1 A, is below the regulator's headroom: OPT needs about 30 V, REF about 33 V
at J601).

| Stage (commissioning step) | Bench voltage | Current limit | Expected | 1652 (series 0.5 A) usable? |
| --- | --- | --- | --- | --- |
| 2.1 supply, below regulation | 20 V | 100 mA | < 60 mA | yes |
| 2.2–2.4, 2.7 supply, logic and relays live | 32–40 V | 200 mA | ≈ 110 mA | yes (40 V within 48 V) |
| 2.5 load test | 34 V | 0.5 A | 100 Ω load: 0.27 A (REF) / 0.24 A (OPT) + 0.11 A | yes, with 100 Ω (rc1's 47 Ω load needs > 0.5 A) |
| 2.6 output short | 34 V | 1.0 A | 0.3–1.0 A for ≤ 5 s | **no — deferred** |
| 3 logic and protection | 32 V | 250 mA | ≈ 110 mA | yes |
| 4 preamplifier | 34 V | 250 mA | ≈ 0.17 A | yes |
| 5 pair 1 (2 outputs) | 34 V | 400 mA | 0.27 A OPT / 0.30 A REF | yes |
| 6 pairs 1 + 3 (4 outputs) | 34 V | 0.5 A | 0.37 A OPT / 0.43 A REF | yes (REF close to the limit) |
| 6 all pairs (8 outputs) | 34 V | 0.75 A OPT / 0.9 A REF | 0.56 A OPT / 0.70 A REF | **no** — needs a floating 0–40 V / ≥ 1.5 A supply (shopping list D) |

In series mode set both channels' current limits to the value in the table and check before connecting that the two outputs are
floating with respect to the 1652's earth terminal. Raise the voltage slowly from zero at each stage and watch the current: a current that
reaches the limit is an unexpected result. Transformer (mains) operation, commissioning §7, is **not authorised**.

## 8. Staged assembly (2, 4 and 8 outputs)

Before stage 0: incoming inspection of every 2N3866 and 2N5160 (sourcing document §3); wind and measure T1 (T1 worksheet); make the clamp
bar and regulator bracket (`amc21_e4_mechanical.pdf`); check the bare board for shorts between VM, PRE, VLOG and GND.

| Stage | Fit | Leave open / empty | Dummy loads | Test (commissioning) |
| --- | --- | --- | --- | --- |
| 0 — supply and logic | Supply section (§6xx), logic (§8xx), relays and front end (§7xx), J601, F601 / F602, Q601 / U601 / U602 on the insulated bracket | LK1–LK7 open; no transistors in the RF section | — | §1 (transformer: not authorised — skip), §2, §3 |
| 1 — preamplifier | T101 (chosen candidate), Q101–Q103 with heatsinks, R101–R116 incl. **R112 220 Ω** and **R115 / R116 per assembly**, D101 (+ D102–D104 OPT), RV106, L101–L106, C101–C125 per BOM, J2 / J3 pigtails | LK1, LK3 open; LK2 fitted via the meter | — | §4 (oscillation search, J2 S11, J2 → J3 S21) |
| 2 — two outputs | Pair 1 (2xx parts; **D201 / D202 bottom side before the 2N3866s**), R190 / R191, J11 / J12, clamp bar | Pairs 2–4 empty | **Pair 3** (C415, R415 698 Ω, C416 8.2 pF) | §5 |
| 4 — four outputs | Pair 3 (4xx parts, J31 / J32); **remove the pair-3 dummy load** | Pairs 2 and 4 empty | **Pairs 2 and 4** (C315/R315/C316, C515/R515/C516; the pair-3 parts can be moved) | §6 (pairs 1 + 3) |
| 8 — eight outputs | Pairs 2 and 4 (3xx, 5xx, J21 / J22, J41 / J42, LK5, LK7); **remove both dummy loads** | — | none | §6 (all pairs), §8, §9, §10 — needs the larger supply (section 7) |

Pairs 1–2 hang on line half A and 3–4 on half B: fitting pairs 1 and 3 first keeps the halves equally loaded (TMC symmetry rule). Every
output that exists is terminated in 50 Ω in every RF test.

## 9. Transformer T1

Winding instructions, candidates (A, B, C, D, F), the AL test, the per-transformer measurements and the decision rules are in
`amc21-revE4-T1-worksheet.md`; unchanged except the bench note in its §4 (10–30 kHz tests need a low-frequency generator the owner's list
does not include; otherwise the 10 kHz inductance is recorded as an extrapolation from 50–100 kHz, not as a measurement).

## 10. Procedures reviewed against the owner's bench

| Owner's instrument | Used for | Limitation found | Effect on the procedures |
| --- | --- | --- | --- |
| B&K 1652 | All DC stages | Series 48 V / 0.5 A | Section 7: step 2.6 and the 8-output stage need a larger floating supply |
| HP 34401A | DC V, link currents (1 A range), AC V to 300 kHz | Not an RF power meter; no thermocouple input | Thermal readings need a K-type reader (shopping list D) |
| Tek 2465A (350 MHz) | Ripple, relay timing, oscillation search | — | Ground springs on ×10 probes at RF test points |
| SV4401A VNA | S11, S21, S22, isolation, T1 | Starts at **50 kHz**; S21 dynamic range 75 dB | The OPT 10 kHz corner and T1's 10 kHz inductance need a generator + scope; isolation below about −70 dB is reported as "below the VNA floor" |
| R&S SMG | Injection, one IM tone, overload drive to +13 dBm | Starts at 100 kHz; +13 dBm maximum | Overload tests above +13 dBm need an amplifier — outside this procedure unless the owner decides |
| HP 8601A | Second IM tone (≤ 110 MHz) | Sweep generator: frequency drift and harmonics | Measure its drift and harmonic level first; low-pass filter on each source for IIP2 |
| Mini-Circuits ZSC-2-1 | Two-tone combiner | Check its rated band covers 3–57 MHz (IIP2 sum products) | Measure the system's own IM floor first (commissioning §8) |
| Kay 431C × 2 | Pads in front of the analyser and between sources | Record their frequency range and power rating | ≥ 30 dB in front of the TinySA in overload tests |
| TinySA Ultra | Spectrum search, IM products | Input +10 dBm max; its own IMD | Report "≥ system limit" when the floor is reached |
| HP 5246L | Frequency of any spur | Plug-in sets the range | Use the scope / TinySA for anything outside it |
| — (none listed) | NF | No calibrated noise source | NF reported as an estimate, ±2–3 dB (commissioning §8) |

## 11. Stability test matrix

Run at 220 Ω (R112) with the as-built R115 / R116 first. A cell passes with no spur in the spectrum search (input terminated, open and
shorted; 100 kHz–350 MHz on the TinySA through 30 dB; scope on O and E1) **and** J2 |S11| ≤ −2 dB everywhere 50–300 MHz. Passing at
220 Ω is required before any other R112 value is tried; R115 / R116 options are tried only at R112 = 220 Ω.

| Cell | Variable stepped | Values | Other variables |
| --- | --- | --- | --- |
| S1 | Population | 2, 4, 8 outputs (dummy loads at absent pairs) | 50 Ω loads, 50 Ω source, filters bypassed, nominal supply, cold |
| S2 | Output loading | all 50 Ω; one output open; one shorted; one into 1 m and 3 m open RG-58; one into a receiver | 8 outputs if available, else 4 |
| S3 | Input source | 50 Ω; open; shorted; antenna on 10 m of coax | as S2 worst |
| S4 | Filter state | pad / AM / HPF each in and out; bypass relays energised and released | as S2 worst |
| S5 | Supply | REF −24.3 to **−28.0 V** (never past −28.0 V: the crowbar may fire, so not +10 %); OPT −21.6 to −26.4 V (K707 releases near −20.9 V) | worst of S2–S4 |
| S6 | Temperature | cold start; after 2 h; with a cover over the board | worst of S2–S5 |
| S7 | **R115 / R116** | **0, 22, 47 Ω** (both equal) — OPT; REF optionally | worst cell of S2–S6, R112 = 220 Ω |
| S8 | R112 | 220 → 150 → 100 → 47 Ω, only after S1–S7 pass | worst cell, R115 / R116 at the chosen value |
| S9 | Q1 absorber / snubber options | R113 / C113 / L113, R114 / C114 | only if S1–S8 show a problem |

Choose the smallest stopper value that passes every cell with one step of margin. Record each cell in worksheet W5; a change of R112 or
R115 / R116 is an authorised configuration experiment (as-built §7) and is recorded before and after.

## 12. Thermal measurement

**Method (replaces any fixed case-temperature threshold).** For each transistor: measure V_CE and I_C (I_C from the voltage across its
emitter resistor divided by that resistor's measured value), giving **P = V_CE × I_C**; measure the case temperature **T_C** with a
thermocouple on the can rim. Then **T_J(calc) = T_C(meas) + P × R_thJC**, with R_thJC from the actual maker's data sheet when the
transistors' maker is established, otherwise the conservative **60 °C/W** (Microsemi / MIL 2N3866 TO-39; Central and Comset give 35 °C/W).
**Design target T_J(calc) ≤ 100 °C.** T_C is a measurement; T_J is a calculation and is never reported as a measurement. Worksheet W7 has
separate columns.

**Simulation / calculation for orientation** (`sim/tmc/thermal_e4.py`; assumed enclosure, nothing measured; worst mains case):

| Junction (calc.) | REF 25 °C vented, 35 / 60 °C/W | REF 40 °C sealed, 35 / 60 | OPT 25 °C vented, 35 / 60 | OPT 40 °C sealed, 35 / 60 |
| --- | --- | --- | --- | --- |
| 2N3866 follower | 71 / 89 | 86 / **104** | 55 / 67 | 70 / 82 |
| Q101 2N5160 | 66 / 76 | 90 / 99 | 59 / 67 | 80 / 88 |
| Q102 / Q103 (push-on heatsinks) | 84 / 97 | **107 / 120** | 81 / 94 | **102 / 115** |

The model gives Q102 / Q103 0.51 W in both assemblies (conservative for OPT). **Finding:** with the conservative R_thJC the drivers miss
the 100 °C target in a closed box at 40 °C room, and REF's followers do too. On the open bench at room temperature the estimates are
within the target. This is recorded as an open item (section 13), not acted on: the measurement decides whether better push-on heatsinks
or enclosure venting are needed.

## 13. Outstanding engineering and safety checks

| # | Item | Kind | When |
| --- | --- | --- | --- |
| 1 | Human review of copper, assembly drawings and RF review plots | engineering | before fabrication |
| 2 | T1 wound and measured; candidate chosen | engineering | before fabrication (recommended) |
| 3 | Genuine 2N5160 in hand and inspected (no franchised source found) | sourcing | before fabrication |
| 4 | Stability not proven: matrix S1–S9 | engineering | commissioning |
| 5 | Flatness: OPT simulated 0.264 dB with slow transistors (acceptance 0.40 dB); REF 0.25 dB | engineering | commissioning |
| 6 | Thermal: drivers and REF followers above 100 °C T_J(calc) in a sealed box at 40 °C with 60 °C/W (section 12) | engineering | commissioning; decide heatsinks / venting from measurement |
| 7 | B&K 1652 cannot run step 2.6 or the 8-output stage | equipment | before those steps |
| 8 | NF only as an estimate without a calibrated noise source | equipment | commissioning |
| 9 | SCR surge / F602 I²t coordination (crowbar) | safety | bench test with the board unpowered, owner's go-ahead |
| 10 | Mains wiring, earthing, primary fuse, enclosure | **safety** | before any mains operation — **not authorised** |
| 11 | Overload limits (REF +20 dBm, OPT +27 dBm) are simulation only; never connect transmitter output | safety | always |
| 12 | Isolation 43–45 dB predicted (40 dB minimum met, 50 dB preference not) | performance | commissioning |
| 13 | Freerouting is not deterministic: keep the released board file | process | — |
| 14 | `drc_e4_kicad9_alltests.rpt` is from rc1, not re-run | process | optional |

Full list with closure criteria: `amc21-revE4-readiness.md`.

## 14. Shopping list (nothing ordered; candidates, stock and price unchecked)

`hardware/amc21/SHOPPING_amc21_e4_prototype.csv`, generated by `shopping_e4.py` from the schematic source and the OPT rules, so it cannot
disagree with the BOMs. Quantities are for one board without spares.

- **A — Mandatory for the initial OPT prototype** (preamplifier, supply, logic and relays, pairs 1 and 3, dummy loads for absent pairs,
  T1 cores and wire, TO-39 heatsinks, TO-220 insulators, bracket and clamp bar, shunts): 134 board lines plus off-board items.
  Includes R112 220 Ω and R115 / R116 22 Ω.
- **B — Optional experimental**: R112 matrix values (150 / 100 / 47 Ω), R115 / R116 47 Ω and 0 Ω, Q1 absorber and snubber, C120 / C121,
  L106 1.5 µH, rail bypasses, isolated mute, alternative T1 cores, spare transistors, REF control assembly (second board only).
- **C — Eight-output instrument only**: pairs 2 and 4 (OUT 3, 4, 7, 8) with their jacks and power links; mains transformer, enclosure and
  mains entry (mains operation not authorised).
- **D — Bench accessories not in the owner's list**: larger floating supply, DC blocks, terminations, supply-test load, thermocouple
  reader, low-frequency generator, calibrated noise source, RG-58 stubs.

## 15. Verification performed in rc2

| Check | Result |
| --- | --- |
| Schematic regenerated (`make_sch.py design_e4`, `localize_sym.py`) | done. `make_sch.py` gives every symbol and wire a new random UUID on each run, so the schematic diff against rc1 is large; the board's footprints carry no symbol paths and are matched by reference, which is what the parity check below verifies |
| KiCad 9.0.3 ERC, all severities | **0 errors, 0 warnings** (`erc_e4_kicad9.rpt`) |
| Netlist exported | done (`amc21_e4.net`) |
| PCB values applied (`setvals.py`, KiCad 9) — no routing step run | R112 value and MPN changed; copper unchanged (counts above) |
| KiCad 9.0.3 DRC, all severities, **with schematic parity** | **0 violations, 0 unconnected pads, 0 footprint errors** (`drc_e4_kicad9.rpt`) |
| BOMs, placement files, population map, shopping list regenerated | done |
| R112 / R115 / R116 in every artifact | **PASS** (`verify_pop_e4.txt`) |
| Simulations with the prototype population | section 3 (performance, NF, IM, flatness by model, stability screen ×2 corners ×2 temperatures) and section 12 (thermal) |
| Overload stress re-run with 22 Ω stoppers | **not performed** — rc1's stress results are for 0 Ω; 22 Ω in series with the driver bases is expected to change the reverse V_BE only slightly, but this is unverified (open) |
| Monte Carlo tolerance run with 22 Ω stoppers | **not performed** on this branch (the E.4-M branch ran it for 47 Ω in the modular build) |
| Any physical test | **none performed — nothing is classified as passed** |

## 15a. Release archive

`amc21-revE4-prototype-rc2.zip` (not stored in the repository; kept beside rc1, which was not overwritten): built by
`release_e4.sh` from commit `c206e2c73b6207f43327b861e0274994eb7c7e92`, 241 files, SHA-256 of the archive
`085b1b41c3b9a08a2269487fdef6639e28ea53faed2854487d15863b0debdf16`. Its `MANIFEST.txt` lists the SHA-256 of every file. rc1 archive
SHA-256 for reference: `5677067a51b56fb0fe39cad7249f77cbbb82cd18d6a2dfdc4bf0b47fdbacfd49`.

**Superseded the same day by `amc21-revE4-prototype-rc2a.zip`, which is the package to use.** A final review after packaging rc2 found
four inconsistencies in the commissioning procedure (the 47 Ω / 50 W supply-test load in the equipment table, "two SMGs" in the IIP3 row,
the VNA flatness row starting at 10 kHz, and the transformer steps not marked as unauthorised) and one judgement-sounding sentence in
section 15 of this document. These were corrected in commits `b9bc888` … `2dd77b2`; no design file, BOM or drawing changed. rc2 is
kept unaltered, as rc1 is. rc2a's source commit and per-file SHA-256 are in its `MANIFEST.txt`; the archive's own SHA-256 is recorded in
the commit that follows it: **rc2a** — source commit `e5fbf85cd80d31546bd558f58248f615850294c8`, archive SHA-256
`3d167f7ebc19c9aaca1369ac9adadeea529717d16546521605ea1fac39d478c0`.

## 16. Modular branch (AMC-21M, `amc21-revE4-M`)

Remains on temporary development hold. The hold document on that branch records the owner's relaxed OPT flatness acceptance (0.40 dB,
provisional) and the instruction to add the XT-REF coupling-reference structure to CPN-01 before release when development resumes.
