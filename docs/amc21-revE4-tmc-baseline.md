# AMC-21 clone, revision E.4: TMC AMC-21C baseline design record

Status: **schematic complete, stages 1 and 2 (ERC clean in KiCad 9); 4-layer PCB placed and in routing (section 16); NOT authorised for fabrication.** Fabrication waits for the electrical, thermal, mechanical, ERC, DRC and stability reviews listed in section 10.

All performance figures are ngspice predictions unless marked as coming from the TMC manual. Nothing has been measured.

## 1. Strategy (owner's decision, 2026-12-16)

- The original TMC AMC-21C RF circuitry is the authoritative engineering baseline, not just a comparison reference. That means:
  - the 2N5160 input follower;
  - the complementary 2N5160/2N3866 push-pull driver;
  - eight 2N3866 output followers in pairs (one TMC output module per pair);
  - the TMC transformer, termination, emitter bias and chokes;
  - the −27 V negative supply with the collectors at ground.
- The RF circuit is not changed without a written engineering justification. Every deviation is listed in section 4.
- The surrounding functions are modernised from E.3: A/B antenna select, attenuator, AM reject, high-pass, FM reject, automatic overload protection with auto/latched recovery, transmitter mute, power-off bypass, linear regulation and LEDs.
- One board serves as both the characterization platform and the prototype. It has isolation links, test ports and configurable footprints, and can be populated with 2, 4 or 8 outputs.
- **Two assemblies on the same PCB:**
  - **Reference assembly:** reproduces the TMC values at −27 V.
  - **Optimized assembly:** −24 V, about 45 mA per follower, and a 10 kHz low-frequency extension. Each change is justified in section 4.
- **Kept as independent references:** E.3 (branch `amc21-revE3`), the first TMC reconstruction (`sim/tmc/tmc.py`) and the E.4 TMC-architecture studies (`sim/tmc/tmc2.py`, `tmc3.py`, `charb_study.py`).
- **Superseded:** the separate characterization board CB1 (`hardware/amc21/design_charb.py`, `place_charb.py`; ERC was clean, never routed). It is kept only as a source of circuit blocks.

## 2. What the TMC service manual settles (publication 210308C, February 1994; re-read in full)

The manual is a scanned PDF. It was OCR'd page by page and the schematic and assembly figures were inspected as images.

| Question | Manual evidence | Resolution for E.4 |
| --- | --- | --- |
| Preamplifier values | Parts list A10735-6 (p. 29) and Fig. 7.2/7.3 | Reconstruction values confirmed: R1 510 Ω 2 %, R2 8.2k, R3 3k, R4 330 Ω ½ W, R5/R7 2k, R6 500 Ω pot, R8/R9 7.5 Ω, L1 33 µH, L3–L5 220 µH, C3/C4/C5/C8 0.01 µF, C1/C6/C7 0.1 µF, CR1 1N456A |
| C9 (Q1 collector bypass) | The parts list OCR reads "0.1 µF CC10023"; the tables on Fig. 7.2 and Fig. 7.3 both say .01 µF | 0.01 µF (two drawings agree) |
| L6 1.5 µH at the preamplifier output | Listed in the 50 Ω parts list and drawn on the 50 Ω board (Fig. 7.3). Fig. 7.2 says "L6 may not be required" | Footprint kept; reference fit is a 0 Ω link (deviation D3) |
| C2 47 pF / L2 0.33 µH at the input | 75 Ω version only (Fig. 7.2 table) | Not fitted on the 50 Ω board. Positions kept as options |
| Q3 type | Fig. 7.2 prints "2N3865"; the parts list and Table 1.1 say 2N3866 | 2N3866 |
| Output module values | AX10055 parts list (p. 31) and Fig. 7.4/7.5 | Confirmed: C3/C4 0.047 µF foil, R4/R5 100 Ω, R6/R8 4.7k, R7/R9 3.3k, R10/R11 220 Ω 1 W metal oxide, L1/L3/L4 220 µH, C1/C5/C6 0.1 µF foil, R12/R13 47 Ω. The module board also has unused positions (Q1, Q2, CR1, R1–R3) |
| **Distribution line** | **Fig. 7.1 and 4.2: chassis R1 and R2, 12 Ω ½ W (RC20GF120), take the preamplifier output to two halves of the line (modules J3–J6 and J7–J10). C4/C6 0.22 µF decouple the −27 V module line at each end. Module positions must stay symmetrical "to minimize intermodulation and balance the RF feed line" (section 4.3.1)** | **Missing from the first reconstruction.** Now in the schematic (R190/R191) and the simulation (`RDIST`) |
| Input network | Fig. 7.1: J1 → C1A 22 pF mica (and C1B 22 pF, 50 Ω units only) → RF protection board A10859 → filter switch S1A/S1B → preamplifier | A10859 (Fig. 7.10) holds three 1N914B in series each way (about ±2 V clamp) and a neon lamp across the input. The E.3 clamp and gas tubes take this role in E.4 |
| Transformer T1 (TR10005) | Only the part number and its pins: 1 in, 4 ground (primary); 13 out, 16 ground (secondary). Drawn as a rectangular box on Fig. 7.3 (possibly a can). **No turns, core or inductance anywhere in the manual** | Still unresolved. The 1:3 ratio is inferred from the stated 8 dB preamplifier gain and the 510 Ω termination. Wind and measure (section 3) |
| Bias conditions | The manual specifies none. "The amplifiers do not require any adjustment since all components are of fixed values" (5.5.2), yet R6 is a pot "for the standing current in the output circuit" (4.2.2). Only the supply is trimmed (R7 on A10746, −27 V) | Push-pull Iq is a choice; the simulation shows no RF sensitivity between 39 and 60 mA. Set by measurement |
| Supply | 28 VAC transformer TF443, bridge 1Z1, 2800 µF 50 V, regulator A10746 driving a 2N3055 (−27 V, short-circuit protected). Troubleshooting quotes −28 V at the regulator's pin 6. 25 W maximum | LM337 regulator, 28 VAC (reference) or 24 VAC (optimized) |
| Physical construction | Q1 has a star heatsink; Q2, Q3 and every output 2N3866 have large disc heatsinks (Figs. 7.3, 7.5). Plug-in modules on card-edge sockets, BNCs on the module through the rear panel. The line is wired between the sockets (Fig. 4.2). Convection cooling; stacking more than five units "may" cause heat problems | Grounded clamp bar for the eight 2N3866 (section 7); push-on fins for Q101–Q103 |
| Shielding | No shields, cans or partitions shown apart from the chassis and the T1 box | Pair partitions are optional fences only |
| Noise figure | Spec "less than +7 dB, nominally +5 dB". The maintenance equipment list is an HP 651B generator, a Tek 545 scope and a volt-ohmmeter: **no noise-figure equipment or procedure is given** | The 5 dB figure cannot be traced to a stated measurement (section 9) |
| IMD conditions | "Second order greater than −60 dB for a 0.4-volt input; third order greater than −65 dB" (50 Ω units); no frequency, tone spacing or reference stated | Treated as indicative |

## 3. Transformer T1

- **Target:** 1:3 turns ratio (to be confirmed by the measured 8 dB preamplifier voltage gain).
- **Primary inductance:** at least 1 mH. Simulated gain at 10 kHz relative to mid-band: −4.4 dB with 300 µH, −0.9 dB with 1 mH, −0.4 dB with 3 mH (film couplings fitted).
- **Leakage inductance:** as low as practical.
- **Core material:** Fair-Rite specifies its 73- and 43-material multi-aperture cores for impedance only, with no AL value. Inductance must therefore be measured on the wound part.
- **Plan:** wind a BN-73-202-size core (or the larger 43-material equivalent) and measure Lp and leakage. The 4-pad footprint takes either core.

## 4. Deviations from the TMC RF circuit (each justified)

| # | Deviation | Justification | Assembly |
| --- | --- | --- | --- |
| D1 | R10/R11 (emitter loads) uprated from 1 W to 2 W | The reconstruction dissipates 0.84–0.95 W in a 1 W part | Both |
| D2 | Ceramic X5V capacitors → X7R/C0G; composition resistors → metal film | X5V and carbon composition are obsolete. Metal film is quieter; that cannot be worse for NF | Both |
| D3 | L6 1.5 µH fitted as a 0 Ω link, footprint kept | "May not be required" (Fig. 7.2). Simulated in an eight-output line with PCB wiring, a fitted L6 costs ~6 dB at 30 MHz and cuts isolation to 25 dB. The TMC's 16-port wired line probably differed. Try it at bring-up | Both |
| D4 | Stability options at Q1 (stopper, bead, base absorber, emitter R-C); fitted as links or not fitted in the reference | Reference stays faithful; options exist because the simulated circuit is not unconditionally stable (section 8) | Options |
| D5 | Supply links LK2, LK4–LK7 and test ports J2–J4 | Staged assembly, current measurement, isolating the preamplifier from the front end and from the line | Both |
| D6 | R192 100k from the line to ground | Defines the DC level of a capacitively isolated node | Both |
| D7 | −24 V rail; followers at 45 mA (R6/R8 3.74k, R7/R9 2.74k, R10/R11 270 Ω); Q1 R4 270 Ω | Simulation: about −1.5 dB IIP3 against the reference (+42.5/+36.0 vs +44.0/+36.6 dBm at 7/28 MHz) for 35 % less heat (0.53 against 0.84 W per device); 24 VAC transformers are common | Optimized |
| D8 | C117 / C1x7 2.2 µF film in parallel with the 0.1 µF couplings; T1 Lp ≥ 1 mH | 10 kHz coverage. The TMC is specified from 100 kHz; with its 0.1 µF into 47 + 50 Ω the output corner is near 16 kHz | Optimized |

## 5. Schematic stage 1 (done): `hardware/amc21/design_e4.py` → `amc21_e4.kicad_sch`

- **Parts:** 245.
- **Designators:**
  - 1xx: preamplifier (A10735-6);
  - 19x: chassis distribution parts;
  - 2xx–5xx: output pairs 1–4 (AX10055);
  - 6xx: supply;
  - every part's note names its TMC designator.
- **Isolation links and test ports:**
  - **LK1:** front end to preamplifier. J2 injects into T1 alone.
  - **LK2:** preamplifier supply.
  - **LK3:** preamplifier to distribution line. J3 is the preamplifier output; J4 drives the line.
  - **LK4–LK7:** one supply link per output pair.
  - **Staged population (corrected in section 12):** 2 outputs = pair 1 plus a dummy load at pair 3; 4 outputs = pairs 1 and 3, one on each line half; 8 = all four pairs. *(The first version of this line said "pairs 1–2 for 4 outputs"; that put both pairs on one half and broke the TMC symmetry rule.)*
- **Configurable footprints:**
  - **Q1 base damping:** stopper, bead, R-C absorber.
  - **Q2/Q3 base stoppers.**
  - **Transformer termination:** a second position, plus the 75 Ω C2/L2 positions.
  - **Driver bias:** the R6 pot; CR1 1N456A or 1N4148.
  - **Output follower bias:** resistor values per assembly.
  - **Output matching:** R12/R13 value and a shunt-C option.
  - **Local compensation:** Q1 emitter R-C.
  - **Ferrite positions** on every follower base.
  - **Low-frequency extension capacitors.**
- **Supply:**
  - Floating AC or DC input into a bridge whose positive output is board ground.
  - LM337 rail trimmed −24.2 to −29.4 V (RV601).
  - L7912 −12 V logic/relay rail for stage 2.
- **ERC (KiCad 9.0.3, all severities): 0 violations** (`hardware/amc21/erc_e4_s1_kicad9.rpt`). The symbols are localised into a project library (`localize_sym.py`), so the KiCad 9 library-mismatch notices that the E.3 schematic produced cannot arise.

## 6. Stage 2: modern surroundings, re-referenced to the negative rail (audit and design decisions)

In the TMC arrangement, board ground is the most positive potential. Every E.3 circuit that assumed a +12 V supply over ground must move, so each one was audited:

| E.3 circuit | Issue with ground = + | E.4 decision |
| --- | --- | --- |
| RF path: relays K1–K7, pad, AM reject, high-pass, low-pass/FM reject, gas tubes, clamp diodes | None. Ground-referenced and DC-isolated from the amplifier by T1 | Unchanged |
| Relay coils (EC2-12NU) | Coils were switched against +12 V | Coils between GND and the −12 V VLOG rail, switched by 2N7000s with source at VLOG |
| Overload comparators (LM339) | LM339 inputs must stay ≥ 1.5 V below its V+ (= GND). The clamp-current sense sits within tens of mV of ground | Replace with TI TLV1704 (rail-to-rail inputs including both rails, 2.2–36 V, open collector) powered GND / VLOG. Sense on the clamp string that conducts on negative peaks, so the sense voltage is below ground. TSSOP-14 only (hand-solderable) |
| Reference (TL431) | Was 2.5 V above ground | Cathode at GND, anode fed from VLOG: a reference node at −2.50 V. Thresholds by divider between GND and −2.5 V |
| Undervoltage lockout | Sensed the +12 V rail | Divider from GND to VM against the −2.5 V reference |
| Transmitter mute input (ground-referenced contact or voltage from the transceiver) | A closure to ground is now "high" relative to the logic | Input pulled to VLOG; a closure to GND asserts mute. Optocoupler footprint as an option to break ground loops |
| Power-off bypass (K5/K6 released = bypass) | None (contacts) | Unchanged; coils from VLOG |
| LEDs | Driven by low-side transistors | Anodes at GND, cathodes switched towards VLOG |
| Regulator tabs | LM337 and L7912 tabs are at their (negative) input | Insulating pads to the chassis |
| External supply | A supply with a grounded terminal would short a rail | The bridge input accepts either polarity, but the supply **must be floating**. A transformer secondary is floating by nature |

Stage 2 will port the E.3 blocks (`design_single.py`) with these changes, then simulate the comparator thresholds before PCB placement.

## 7. PCB plan (first plan; superseded by sections 18 and 22)

- **Stack-up:** four layers, 1.6 mm, 2 oz outer copper:
  - L1: components and short RF runs, local ground pour;
  - L2: **continuous RF ground plane**, no splits under the RF path;
  - L3: the VM / VML1–4 rail pours and the logic rail, with ground fill between them;
  - L4: remaining signal routing and ground pour.
- **Floorplan:**
  - The rear edge carries eight BNCs in four pairs.
  - The eight 2N3866 sit in one row parallel to the rear edge, clamped in a grounded aluminium bar bolted to the board ground (HB1, HB2) and to the chassis.
  - Each pair is laid out in the order of the TMC module (Fig. 7.5): jack, R12/C5, transistor, R10, bias network, L1/C1.
  - The preamplifier sits on the centre line in front of the line, so R190 and R191 feed the two halves symmetrically, as the TMC requires.
  - Stage-2 front end on the left; supply and regulators on the right, beside the chassis wall.
  - Optional fence slots (FN1–FN4) between pairs and around the preamplifier.
- **Clamp-bar thermal estimate** (section 7.5 of the progress record):
  - Junction temperature about 73 °C in the reference assembly (0.84 W per device) and about 58 °C in the optimized assembly, for 30 °C ambient and a bar on a 2 K/W chassis wall.
  - To verify: the TO-39 case-to-bar contact (bore 9.2 mm, slit clamp, thermal compound) and the 2N3866 case–collector connection. The data sheets give the connection; check each delivered part with an ohmmeter.
- **Tooling:** `layout.py` builds two-layer boards only. Four-layer support and the bar keep-out are the first PCB task.

## 8. Q1 stability: status

The nine-jack screen (scaled norm, 20–400/600 MHz) was run under four model cases: typical, data-sheet limits, fast, and 2N5160 set B.

| Configuration | Worst scaled norm | NF 1 / 7 / 30 MHz (standard convention) |
| --- | --- | --- |
| Original TMC circuit (no Q1 damping) | 1.09–1.36: **fails** (input \|S11\| > 1 at 100–130 MHz) | 9.25 / 9.27 / 9.90 dB (27 V) |
| + the chassis distribution resistors (12 Ω) | 1.04–1.24: fails | 9.7 / 10.3 dB (7 / 30 MHz) |
| + the chassis input (44 pF, 1N914B strings, 60 nH of wiring) | 1.00–1.28: fails (gain peak +6.3 dB at 85 MHz) | – |
| Q1 stopper 220 Ω | 0.96–0.97: passes | 11.9 / 11.9 / 13.1 dB |
| **Q1 stopper 47 Ω + base absorber 47 Ω / 22 pF** | **0.986–0.993: passes** | **9.6 / 9.8 / 12.6 dB** |
| Q1 stopper 47 Ω + absorber 100 Ω / 15 pF | 0.98–1.01: marginal | 9.6 / 9.8 / 11.9 dB |
| Collector resistor 22–47 Ω at Q1 | 1.02–1.35: fails (no effect) | – |
| T1 leakage 20 / 150 nH (source impedance), Q1 stopper 47 Ω | 1.02–1.27 / 1.00–1.08: fails | – |

**Findings:**

- **The original circuit is not shown to be unconditionally stable in simulation.** The elements recovered from the manual (distribution resistors, input capacitors and wiring) do not cure it.
- **Q1 collector damping and transformer leakage are not the cure.**
- **The R-C absorber at the Q1 base is the most promising lower-noise fix found so far.** It keeps the 7 MHz NF close to the undamped circuit, but its 22 pF costs about 2.7 dB at 30 MHz. The next step is a smaller capacitor, or a series-resonant absorber tuned above 60 MHz, with measurement deciding.
- **Treat these results as model-dependent.** The commercial instrument's layout, wiring and transistors are not modelled.

## 9. Noise figure: status

- **Convention (now standard in both simulators):**
  - devices and source at T0 = 290 K;
  - the measured output's 50 Ω load noiseless;
  - every other port's load noisy;
  - F = input-referred noise / (4 k T0 Rs).
- **Recalculated values (1 / 7 / 30 MHz):**
  - E.3 (Philips set): 11.6 / 11.7 / 13.2 dB.
  - E.3 (Nexperia): 14.5 / 14.7 / 17.1 dB.
  - TMC reconstruction: 9.25 / 9.27 / 9.90 dB.
- **The new convention moved the figures by only 0.1–0.5 dB.**
- **The discrepancy with the manual's 5 dB remains unexplained.**
- **New evidence:** the manual lists no noise-figure test equipment or procedure, so the 5 dB "nominal" cannot be traced to a stated measurement.
- **Model sensitivity** (2N3866 RB, VAF, BF, CJE, MJC, IKF; 2N5160 TF, RB, BF, CJC; one at a time):
  - NF moves at most about 1.5 dB: 2N5160 hFE halved → +1.4 dB; 2N5160 TF × 1.8 → +1.5 dB at 30 MHz.
  - IIP3 moves at most 1.1 dB.
  - IIP2 at 28 MHz moves at most 6 dB (2N5160 TF).
  - The 2N5160 is the more influential and less certain device model.
- **Next:** measure the real noise figure on the board.

## 10. Reviews required before fabrication (status: see section 19)

1. Stage-2 schematic complete; ERC clean.
2. 4-layer layout; DRC clean in KiCad 9; board-to-schematic check; no unresolved violations.
3. Stability review with routed parasitics. A Q1 damping configuration must pass all model cases, with measurement steps defined.
4. Thermal review: clamp bar, regulator dissipation (LM337 up to about 5 W at 28 VAC in), enclosure.
5. Mechanical review: bar, BNC pitch, panel, fences, transformer.
6. Protection revalidation of the stage-2 front end on the negative-rail logic.
7. BOM sourcing check (genuine 2N5160 and 2N3866; 1N456A or a documented substitute).
8. Commissioning and characterization procedure, including test-equipment protection, DC blocks, attenuators and stated measurement uncertainty.


---

# Part 2 (2026-12-16, night): stage 2, power, T1, layout

## 11. The TMC input capacitors C1A / C1B (question 4)

The input section of Fig. 7.1 was re-inspected at 300 dpi. The figure is printed rotated, so the crop was turned to read it.

- **C1A (22 pF mica) and C1B (22 pF, "used with 50 Ω only")** each have one plate on the antenna line and the other drawn to a ground symbol. **They are shunt capacitors, not series elements.** The RF protection board A10859 is also drawn as a shunt to ground.
- **There is no series reactance, so no low-frequency conflict.** The total shunt capacitance is 44 pF. At 30 MHz that is 120 Ω across the 50 Ω input, which accounts for the manual's loose 1.8:1 input VSWR specification. The simulation reproduces it: S11 −13.1 dB with the 44 pF fitted against −15.1 dB without.
- **In E.4 these capacitors are footprints only (C120, C121, not fitted), placed at the preamplifier input (PIN).** Fitting them at the antenna would detune the stage-2 filters. Their VHF shunting role is now taken by the fixed low-pass filter, which ends in C707 43 pF plus the R756 damper.

## 12. Staged population and the load of absent pairs (question 2)

- **Corrected sequence, following the TMC symmetry rule (section 4.3.1):**
  - **2 outputs:** pair 1 only (line half A), with the dummy load fitted at pair 3 (half B).
  - **4 outputs:** pairs 1 and 3, one on each half. Dummy loads at pairs 2 and 4 are optional; they reproduce the full-line loading for characterization.
  - **8 outputs:** all four pairs, no dummy loads.
- **What one TMC output pair presents to the line** (simulation, `sim/tmc/charb_study.py busz2`):

| Frequency | Reference (−27 V, 62 mA) | Optimized (−24 V, 45 mA) |
| --- | --- | --- |
| 100 kHz | 680 Ω ∥ 157 pF (the 0.047 µF couplings) | 658 Ω ∥ 122 pF |
| 1 MHz | 727 Ω ∥ 8.0 pF | 695 Ω ∥ 7.3 pF |
| 7 MHz | 724 Ω ∥ 9.3 pF | 692 Ω ∥ 8.9 pF |
| 30 MHz | 641 Ω ∥ 9.1 pF | 622 Ω ∥ 8.7 pF |
| 100 MHz | 277 Ω ∥ 8.8 pF | 286 Ω ∥ 8.5 pF |

- **Dummy-load footprint per pair:** C2x15 2.2 µF film, R2x15 698 Ω and C2x16 8.2 pF C0G. It matches a real pair from 1 to 30 MHz (within about 10 %), but not the active, non-linear and multiport behaviour of real followers. Isolation and intermodulation with dummy loads are therefore indicative only.

## 13. T1 development (question 3)

**Nothing about the TMC TR10005 is established beyond its pins.** Required properties:

- 1:3 turns ratio, to be confirmed by measurement.
- Primary inductance (Lp):
  - Reference assembly: at least about 130 µH. Simulated, that gives the TMC's 100 kHz–32 MHz response (±1 dB).
  - Optimized assembly: at least 1 mH, for 10 kHz.
- Leakage as low as possible; winding capacitance small enough not to peak below 50 MHz.

Simulated response with each candidate, using the default Q1 220 Ω stopper. Gains are absolute (S21 at an output); mid-band is +2.2 dB:

| Candidate | Lp (expected) | Reference: gain at 10 k / 30 k / 100 kHz | Optimized (film couplings): 10 k / 30 k / 100 kHz | Practical? |
| --- | --- | --- | --- | --- |
| A: BN-73-202 (Fair-Rite 2873000202), 4:12 turns | ~136 µH | −20.3 / −2.1 / +1.4 dB | −7.6 / −0.5 / +1.5 dB | Yes; TMC-like |
| B: BN-73-202, 7:21 | ~416 µH | −13.3 / +0.2 / +1.7 | −0.8 / +1.8 / +1.8 | Yes (about 28 wire passes per hole, AWG 32) |
| C: 11:33, ~1 mH | ~1.0 mH | −11.2 / +0.4 / +1.75 | **+1.3 / +2.1 / +1.9** | **CORRECTED in section 23.** The original remark here ("will not fit a 1.5 mm hole; use BN-73-302 with 3.8 mm holes") was wrong: both cores have 3.8 mm apertures, and the 302 is the *shorter* core (10.3 mm against 14.35 mm). 11:33 fits the BN-73-202 at about 33 % fill with AWG 30 heavy build |
| D: BN-43-202 (2843000202), 6:18 | ~104 µH | −22.5 / −3.3 / +1.2 | −9.7 / −1.7 / +1.3 | Yes; 43 material has lower loss above 10 MHz |
| E: BN-43-7051 (Amidon designation; confirm the Fair-Rite number), 5:15 | ~125 µH | −21.0 / −2.5 / +1.4 | −8.3 / −0.8 / +1.5 | Yes; large holes, easy to wind |

The Lp values use typical AL figures (about 8.5 µH/turn² for BN-73-202, 2.9 for BN-43-202, 5 for BN-43-7051). **Fair-Rite does not specify AL for 73 and 43 material**, and core loss is not frequency-modelled. Every candidate's Lp and its 30–50 MHz behaviour must be measured.

**Recommendation (superseded by section 23):**
- Reference build: start with A (closest to a 1970s TMC binocular design) and D. Keep whichever gives the lower 30 MHz loss and flatter response.
- Optimized build: B on BN-73-202, or C on a larger core.

**Winding instructions:**
- One turn = through hole A and back through hole B.
- Primary and secondary are separate windings (not an autotransformer), each starting on the same end of the core.
- Wind the primary first, spread over the full length; then the secondary over it.
- Use AWG 30–32 solderable enamelled wire. Twist the leads of each winding and keep them under 10 mm to the pads.
- Before winding the final transformer, wind 5 test turns, measure their inductance (L5), and compute AL = L5 / 25. Then primary turns Np = √(Lp target / AL), rounded up, and Ns = 3 × Np.

**Characterization procedure** (VNA S4401A; plus R&S SMG, HP 34401A and Tek 2465A where the VNA's lower frequency limit is too high):

1. **Lp:** secondary open. Measure the primary's S11 and read the reactance at 100 kHz and 1 MHz (Lp = X/2πf). Below the VNA's range, put SMG → 100 Ω series → primary, and use the scope's two channels: at 10 kHz, Lp = 100 Ω × (Vp/Vr)/(2πf) when Vp ≪ Vr.
2. **Leakage:** secondary shorted at the pads. Measure the primary's inductance at 1–10 MHz.
3. **Turns ratio:** SMG at 1 MHz into the primary, secondary open. Ratio of the scope amplitudes; expect 3.0 ± 0.1.
4. **Termination check:** secondary loaded by 470 Ω (close to R101 ∥ Q1's input). Primary |S11| from 100 kHz to 50 MHz should be better than −15 dB through 30 MHz. Record any resonance up to 300 MHz.
5. **Self-resonance:** secondary open; sweep the primary to 300 MHz and note the first series and parallel resonances.
6. Record core part number, turns, wire, L5, Lp, leakage and the S11 plot on the board's commissioning sheet.

## 14. Q1 damping (question 5)

The stability margin is now reported **inside the VHF region where Q1's negative resistance appears (50–250 MHz)**, separately from the passive rise of every jack's reflection towards 1 above 250 MHz. The earlier 0.99 figures mixed the two.

Each scaled norm has four entries, one per model case: typical, limits, fast and 2N5160 set B.

| RF core, no front end (sections 8, 14) | Scaled norm, 50–250 MHz | Worst | NF 1 / 7 / 30 MHz |
| --- | --- | --- | --- |
| Reference, no damping (as TMC) | 1.18 / 1.24 / 1.09 / 1.04 | **1.24: unstable** | 9.7 / 9.7 / 10.3 |
| Reference, 220 Ω stopper (fallback) | 0.88 / 0.92 / 0.89 / 0.90 | **0.92: 8 % margin** | 12.2 / 12.3 / 13.3 |
| Reference, 100 Ω stopper | 1.02 / 1.08 / 0.96 / 0.96 | 1.08 | – |
| Reference, RLC 100 Ω / 330 nH / 5.6 pF + 47 Ω stopper | 0.94 / 0.94 / 0.99 / 0.98 | 0.99 | 10.3 / 10.3 / 11.4 |
| Optimized, 220 Ω stopper | 0.97 / 0.97 / 0.97 / 0.97 (at the 250 MHz edge of the region) | 0.97 | 12.1 / 12.1 / 13.4 |
| Optimized, RLC + 47 Ω | 0.99 / 0.98 / 0.99 / 1.00 | 1.00 | 10.0 / 10.0 / 11.3 |

Series-resonant R-L-C absorbers tuned to about 117–130 MHz were tried at the Q1 base. Five networks, each with and without a 47 Ω stopper, across all four model cases, in both assemblies.

**Findings:**

- **Without a stopper**, every R-L-C fails in at least one model case: worst norms 1.01–1.23.
- **With a 47 Ω stopper**, they reach 0.99–1.00, which is no margin.
- **Every absorber at the Q1 base degrades input match.** The base is a 9× impedance point, so S11 falls to −5…−9 dB even when the network is resonant well above band. The R-C 47 Ω / 22 pF network does worse: S11 −3.2 dB and −1.4 dB gain at 30 MHz. The R-C and R-L-C absorbers therefore stay options, not recommendations.
- **The 220 Ω stopper remains the only configuration with clear margin** (0.92 worst, reference). It is the default fit for first power-up; NF is 12–13 dB in that state.
- **The final choice is to be made by measurement.** With LK1 removed, J2's |S11| from 50 to 300 MHz shows directly whether Q1 presents negative resistance with the real 2N5160 (a reflection above 0 dB). Repeat for stopper values 220 → 150 → 100 → 47 Ω and with the absorber options; keep the lowest-noise configuration that leaves at least 2 dB of margin (|S11| ≤ −2 dB) everywhere.

Results with the stage-2 front end in place are in section 17.

## 15. Power supply review (question 6)

**Design:**
- Floating transformer secondary: 28 VAC for the reference build, 24 VAC for the optimized build.
- Bridge D601–D604 (1N5404), then C601 + C602 2 × 2200 µF 63 V.
- F602 T1 A, then **pre-regulator Q601** (TIP127 PNP Darlington emitter follower, base held at −33 V by D608 1N4752A through R604 1k). It keeps U601's input at or below about 31.7 V.
- **U601 LM337** trimmed to −27.0 V (reference) or −24.0 V (optimized); L601 33 µH filter to the RF rail.
- U602 L7912 −12 V for logic and relays, fed from the rail through R605 56 Ω 2 W.

**Loads:**
- RF section: 590 mA (reference) / 453 mA (optimized).
- Relays: K705, K706 and K707 always on, 35 mA; K701–K704 when selected, up to 47 mA.
- LEDs about 25 mA, logic and TL431 about 10 mA.
- **Total about 0.71 A (reference) / 0.57 A (optimized).**

Assumptions: mains ±10 %; transformer rated at full load; light-load rise up to 15 % for a small transformer; bridge drop 2 V at peak current; ripple I/(2fC) with C = 4400 µF at 60 Hz, giving 1.3 V p-p.

**This table is SUPERSEDED by section 20** (worst case with tolerances; corrected 24 VAC figure; F601 and F602 corrected). Kept as the record of the first review.

| Condition | Reference, 28 VAC | Optimized, 24 VAC (LK8 fitted, Q601 omitted) |
| --- | --- | --- |
| Raw rail at nominal mains, full load (peak / trough) | 37.6 / 36.3 V | 31.9 / 30.8 V |
| Low mains −10 %, full load, trough | 32.3 V → Q601 saturates; PRE ≈ trough − 3.0 V (R604 0.7 V drop + Darlington VBE) ≈ 29.3 V → **U601 headroom 2.3 V** (LM337 dropout about 1.7 V at 0.7 A): **marginal; check at bring-up** | 27.4 V → U601 headroom 3.4 V |
| High mains +10 %, light load (peak) | up to about 48.7 V if the transformer rises 15 %: C601/C602 are 63 V, D601–D604 400 V | about 41 V: **just above U601's 40 V input–output limit if the output is shorted at that moment**. Either specify a transformer with ≤ 8 % regulation, or keep Q601 fitted (D608 must then be 30 V) |
| U601 input–output voltage, any condition (reference) | ≤ 31.7 V, including startup and a shorted output (abs. max. 40 V) ✓ | ≤ 36 V with ≤ 8 % regulation ✓ |
| Q601 dissipation, high mains, full load | (41.6 − 31.7) × 0.71 ≈ **7 W**: chassis mount (θjc 1.9 K/W + insulating pad 1 K/W + chassis ≤ 2 K/W → ≈ 35 K rise) | – |
| U601 dissipation | (31.7 − 27) × 0.71 ≈ **3.4 W**, chassis mount, insulated | (30 − 24) × 0.57 ≈ 3.4 W |
| U602 and R605 | VLIN ≈ 27 − 6.4 = 20.6 V → U602 ≈ 1.0 W (clip-on fin or chassis); R605 0.74 W in a 2 W part | VLIN ≈ 17.6 V → U602 0.65 W |
| Output short (VREG to GND) | U601 limits at 1.5–2.2 A with thermal/SOA protection; Q601 briefly dissipates ≈ 18 W; **F602 (T1 A) clears in seconds**. The PTC F601 protects the transformer | Same; U601 sees ≤ 36 V |
| Startup / shutdown | The logic holds K707 released until \|VM\| > 21.7 V and releases it below 20.9 V while the −12 V rail is still up (simulated, section 16; the 20.7 / 19.8 V first written here were the pre-fix design values) | Same |

- **The −12 V rail needs no pass transistor:** about 0.13 A at worst, and dissipation is split between R605 and U602.
- **An external pass transistor for U601 is not justified:** 3.4 W is within a chassis-mounted TO-220's capability.
- **The pre-regulator Q601 is justified:** without it, a 28 VAC build would exceed the LM337's 40 V input–output limit during an output short at high mains.
- **Open items (closed in section 20):** the low-mains headroom of the reference build; transformer regulation for the 24 VAC build.

## 16. Stage-2 schematic and negative-rail logic validation (question 1)

`hardware/amc21/design_e4_fe.py` ports the whole E.3 front end and protection:
- antenna inputs: A/B select with gas tubes, power-off bypass with OUT 1 changeover, double-break antenna disconnect;
- signal path: 10 dB pad, clamp with overload sense, AM band-stop, 2 MHz high-pass, fixed low-pass / FM reject;
- logic: detector, AUTO/LATCH hold, combiner, undervoltage lockout, reset;
- mute interface, panel header, LEDs and test points.

The circuit is the E.3 logic mirrored between GND (top) and −12 V (bottom). Changes needed by the negative rail:
- TLV1702 comparators, whose input range includes both rails.
- TL431 reference at −2.50 V (cathode at GND).
- Clamp sense on the string that conducts on negative peaks.
- NPN mute inverter, so a closure to GND or a positive voltage asserts mute. A PC817 isolated option is a footprint, with a removable return link.
- Relay coils between GND and the −12 V relay rail, with 2N7000 drivers whose sources sit on that rail.
- Panel header pin 1 is now the −12 V relay rail, not ground.

**Validation** (`sim/tmc/logic_e4.py`): a behavioural transient with the board's values. The TLV1702 is modelled as a 20 mA open-collector sink that turns off below 2.2 V of supply; the K707 coil uses its 9 V operate / 1.2 V release thresholds.

| Event | AUTO | LATCH |
| --- | --- | --- |
| Power-up (rail ramp 150 ms) | K707 connects at t = 0.12 s, rail −21.7 V | Same |
| MUTE closure to GND, 0.90–1.10 s | Releases within 0.7 ms; reconnects 0.1 ms after the closure opens | Same |
| Overload burst at 1.40 s (sense −120 mV for 50 ms) | Releases within 0.6 ms; reconnects after 1.49 s | Releases within 0.6 ms; stays released |
| Power-down (rail decays from 3.8 s) | Releases at rail −20.9 V, while the −12 V logic rail is still regulated | Already released |

**The simulation found and fixed one design error.** The undervoltage hysteresis divider (R850/R851 = 1k/100k) loaded the permission node to −1.25 V. It is now 10k/1M: same hysteresis, and the node sits at −0.24 V.

**Not yet simulated:** relay contact timing, the positive-voltage mute input, and a brown-out with the rail parked near the threshold.

## 17. Current predictions for the E.4 schematic (question 9)

**What the model includes:**
- the stage-2 front end in its default state:
  - pad, AM reject and high-pass bypassed;
  - relay contacts and wiring lumped as 15 nH;
  - both 1N4148 clamp strings and the 27 Ω sense resistor;
  - the fixed low-pass with C707 43 pF and R756 22 Ω;
- LK1 as 10 nH;
- the TMC preamplifier;
- the 12 Ω split line with 30 nH half-lines;
- four output pairs on the 50 Ω loads.

Transistors: 2N3866 at data-sheet typical fT/Cob; 2N5160 library model. T1 primary inductance: reference 300 µH (the earlier assumption), optimized 1.03 mH. Two-tone tests use 0 dBm and +5 dBm per tone. **These are current predictions, kept separate from every earlier table** (those are history: sections 4 and 7 of the progress record and section 8 here).

| Quantity | Objective | REF −27 V, as TMC | REF + 220 Ω Q1 stopper (first power-up) | OPT −24 V, as TMC | OPT + 220 Ω stopper |
| --- | --- | --- | --- | --- | --- |
| Supply current, RF section | ≤ 400 preferred, 600–700 acceptable | 590 mA | 590 mA | 453 mA | 453 mA |
| Gain at 0.1 / 7 / 30 MHz | 0 to +2 dB | +1.76 / +2.21 / +2.10 | +1.69 / +2.20 / +2.17 | +1.94 / +2.15 / +2.14 | +1.86 / +2.14 / +2.18 |
| Flatness 1–30 MHz (0.1–30) | ≤ 0.25 dB | 0.12 (0.45) | 0.04 (0.50) | 0.03 (0.21) | 0.07 (0.32) |
| FM band: gain at 88 MHz | – | −33.5 dB | −34.6 | −32.1 | −34.0 |
| Input return loss (0.1–30 MHz, worst) | ≥ 15 dB | 13.9 dB | 13.5 | 15.6 | 14.8 |
| Output return loss (0.1–30, worst) | ≥ 20 dB | 15.7 dB (set by the 0.1 µF coupling at 100 kHz) | 15.7 | 27.8 | 27.8 |
| Isolation, same pair / next pair | ≥ 50 preferred, ≥ 40 minimum | 43 / 44 dB | 43 / 44 | 44 / 45 | 43 / 45 |
| Isolation, output to input | – | 73 dB | 73 | 74 | 74 |
| NF 1 / 7 / 30 MHz (standard convention) | ≤ 10 preferred, ≤ 12 maximum | 9.7 / 9.8 / 10.7 | **12.2 / 12.3 / 13.7** | 9.3 / 9.4 / 10.5 | **12.1 / 12.2 / 13.8** |
| IIP3 7 MHz (0 / +5 dBm tones) | ≥ +38 | +43.4 / +43.0 dBm | +42.9 / +42.6 | +42.2 / +40.7 | +41.7 / +40.4 |
| IIP3 28 MHz | ≥ +35 | +36.5 / +36.6 | +35.7 / +35.8 | +35.7 / +35.6 | +34.9 / +34.9 |
| **IIP2 7 MHz (original acceptance criterion)** | ≥ +60 | +56 | **+60** | +57 | **+63** |
| IIP2 28 MHz (additional objective, not an acceptance criterion) | ≥ +60 | +44 | +40 | +43 | +39 |
| Stability, antenna-jack screen | < 1 | passes (but see below) | passes | passes | passes |

**Reading the table:**

- **Things that need changes:**
  - **Gain** is 0.1–0.2 dB above the +2 dB ceiling. The TMC itself specifies +2 dB nominal.
  - **Isolation between outputs** (43–45 dB) meets the 40 dB minimum and the TMC's own ">40 dB", not the 50 dB preference. The cause is the original 12 Ω split line, which the first reconstruction omitted.
  - **The reference build's 100 kHz output match** is limited by the TMC's 0.1 µF output capacitors. The optimized build's film capacitors fix it.
- **With the front end, the antenna-jack stability screen passes in every configuration, including no Q1 damping.** Max 0.996 at the 250 MHz top of the region, which is the filter's own stopband reflection. That passive reflection dominates the metric, so the screen cannot measure Q1's own margin with the filter in place.
- **The conservative cases are therefore still** the preamplifier driven directly (LK1 removed, J2), where the 220 Ω stopper gives 0.92 (section 14), and the bench measurement of J2's |S11|.
- **The noise-figure / stability trade-off is unresolved by design.** The TMC circuit as built (no damping) meets the NF objective. The 220 Ω first-power-up fallback does not.

## 18. PCB: four-layer floorplan, placement and routing (questions 7, 8) — first pass, superseded by section 22

Scripts: `hardware/amc21/place_e4.py` (floorplan and per-pair template), `layout4.py` (4-layer build, checks, DRC), `route4.sh` (Freerouting, two passes) and `ses_import.py`, which now maps inner layers.

- **Board:** 300 × 218 mm, 4 layers, 1.6 mm, 2 oz outer copper.
  - **In1.Cu:** a continuous GND plane, declared a plane to the router, so nothing is routed on it.
  - **In2.Cu:** power and slow signals, filled with GND.
  - **F.Cu and B.Cu:** signals, with GND pours.
- **TMC symmetry:**
  - Pairs at x = 91 / 150 / 209 / 268 mm. The preamplifier sits on the centre line x = 179.5 mm.
  - R190 feeds half A (pairs 1–2) and R191 feeds half B (pairs 3–4), each from the centre.
  - Pairs 1 and 4 are 88.5 mm from the centre; pairs 2 and 3 are 29.5 mm from it.
- **Output pairs, each from one template (TMC Fig. 7.5 order):**
  - All eight 2N3866 sit in one row at y = 178 mm, inside an 11 mm-wide keep-out strip for the grounded clamp bar (HB1 and HB2 bond it to ground). Cans are rotated with the base up and emitter/collector across.
  - **Base side:** ferrite position, 100 Ω stopper and 0.047 µF input coupling go straight up from the base pad; the bias divider runs outward from the base.
  - **Emitter side:** R12 47 Ω and the 0.1 µF film go straight down to the BNC. The 2 W emitter resistor and the 220 µH choke stand upright beside the emitter, so their leads are short.
  - **Bias test points** sit beside each follower: EO (emitter), and K (bottom of the 2 W resistor). The voltage between them over the resistor value gives the follower current.
- **Shield partitions:** 8-pad fence rows FN1–FN3 midway between pairs, down to the rear edge; FN4 between the preamplifier and the line.
- **Mechanics:**
  - BNCs on the rear edge, fork pads 2.9 mm inside the board, body projecting 4.5 mm through the panel.
  - Transformer footprint: binocular, 24 × 28 mm clear area.
  - Regulators at the right-hand chassis wall.
  - Six M3 mounting holes bonded to ground.
- **Isolation links** LK1–LK8 sit at their stage boundaries.
- **First routing result** (Freerouting 1.9, two passes):
  - About 371 of the 488 signal and power connections are routed (≈ 76 %). **117 connections remain unrouted.**
  - They are concentrated in the output-pair templates (the EOn, BUSn and Kn nets) and the stage-2 logic.
  - The GND connections go to the four pours.
- **Board against schematic** (`check_pcb.py amc21_e4`): all 843 pads match their schematic nets; no mismatch.
- **KiCad 9 DRC** (`drc_e4_kicad9.rpt`):
  - **0 clearance, short-circuit or hole violations.**
  - 117 unconnected items.
  - 305 silkscreen overlap / silk-over-copper notices, cosmetic and still to tidy.
  - 199 footprint-library mismatch notices: the footprints come from the KiCad 7 libraries. Not an electrical issue; to be resolved by refreshing the footprints.
  - 4 starved thermal reliefs.
  - **The board is not DRC-clean, and nothing here is a release.**
- **Still to do on this layout:**
  - The preamplifier and stage-2 sections are shelf-packed in circuit order, not hand-placed. Q101–Q103 lead lengths, the T1-to-Q1 path and the filter chain order need a hand pass.
  - The output-pair template needs about 1 mm more space between parts for routing.
  - Then reroute, run DRC to zero, tidy the silkscreen and refresh the footprints.
  - The clamp bar and panel need a mechanical drawing.


## 19. Review status (fabrication NOT authorised) — superseded by section 28

| Review | Status |
| --- | --- |
| Schematic complete (stages 1 + 2) | Done. KiCad 9 ERC: 0 errors, 0 warnings (`hardware/amc21/erc_e4_kicad9.rpt`) |
| Negative-rail logic | Behavioural simulation passes: startup, mute, overload AUTO/LATCH, shutdown. One fault found and fixed (R850/R851). Not yet simulated: positive-voltage mute input, brown-out dwell |
| Power supply | Reviewed (section 15). Open: reference-build low-mains headroom (2.3 V); transformer regulation for the 24 VAC build |
| Stability | RF core: unresolved without damping; 220 Ω fallback has 8 % margin. With the front end the jack screen passes but cannot resolve Q1's own margin. **Bench measurement required** (section 14) |
| T1 | Candidates and procedure defined (section 13). **Nothing wound or measured** |
| PCB | Placed and about 76 % routed; not DRC-clean; hand pass needed (section 18) |
| Thermal / mechanical | Estimates only (progress record section 7.5; section 15 here). Clamp-bar and panel drawings not yet made |
| Protection revalidation (front end on the new logic) | Not done |
| BOM sourcing | Not done |
| Commissioning / characterization procedure for E.4 | Not written (the E.3 procedure and section 13's T1 procedure are the starting points) |

---

# Part 3 — engineering review findings of 2026-12-16 (sections 20–28)

Everything below is **simulation, arithmetic or datasheet review. Nothing has been built, wound or measured.** Where this part corrects an
earlier section, the earlier text is kept and marked as superseded.

## 20. Power supply — worst-case review (finding 3)

Script `sim/tmc/psu_e4.py` (time-domain transformer + bridge + capacitor model; assumptions in its header). Inputs:

- **Regulators (selected makers' data):** TI LM337 (SLVS047): input–output abs. max. 40 V, recommended 2.5–37 V. ST LM337: short-circuit
  current 1.5–2.2 A for |VI−VO| ≤ 15 V, falling to 0.15–0.4 A at 40 V (safe-area protection). onsemi TIP127: VBE(on) ≤ 2.5 V at 3 A, hFE ≥ 1000,
  65 W at TC 25 °C derated 0.52 W/°C, RθJC 1.92 °C/W; its SOA curve is only published as a graph (Figure 6), not read numerically here.
- **Transformer:** 115 V primary (Hammond 186/187 series), regulation unknown → swept 5–15 %. **Mains:** 120 V nominal, ANSI C84.1 range B
  110–127 V, plus ±10 % (108–132 V) as a stress case.
- **Capacitors** 2 × 2200 µF −20 %; bridge 2 × 1N5404 (0.7 V + 0.12 Ω each).

**Changes made to the schematic as a result:**

| Change | Why |
| --- | --- |
| **F601 RXEF110 → RXEF250** (2.5 A hold) | The capacitor-input filter draws 1.3–1.5 A RMS from the secondary (1.9–2.1 × IDC). The 1.1 A-hold PTC would have tripped in normal use |
| **D610 1N4148 in series with D608** | Restores U601 headroom: worst-case PRE (zener −5 %, VBE 1.5 V) was 29.85 V → 2.85 V headroom, too close to the 2.5 V minimum once zener current and temperature move it. With D610: **30.4–34.4 V → 3.4 V minimum headroom**, 34.4 V maximum input–output voltage with the output shorted (< 37 V recommended) |
| **Q601 kept in BOTH assemblies; LK8 marked "do not fit"** | Corrected 24 VAC figure: at +10 % mains and 8 % regulation the no-load raw rail is **38.3 V** with a 2 V bridge drop (the owner's correction; the model gives 38.8 V at 127 V on a 115 V primary). That is above the 37 V recommendation, and 39.5–41 V with 10–15 % regulation exceeds the 40 V limit if the output is shorted. With Q601 the 24 VAC build keeps ≥ 2.9 V headroom at 108 V mains and ≤ 34.4 V across U601 |
| **C604, C605, C606 35 V → 50 V** | A failed-short U601 puts PRE (up to 34.4 V) on these nodes |
| **D609 1.5KE39A** TVS at VREG | Double fault (Q601 and U601 both short): the raw rail (up to 49.8 V) would reach the RF rail. The TVS conducts above about 37 V so that F602 clears |
| **R606 6.8 kΩ 1 W** bleeder | C601/C602 hold up to 3.5 J after switch-off; time constant 30 s |
| Q601, U601, U602 moved to the board edge on a wall bracket | Shared chassis heat path (section 25) |

**Worst-case results (115 V primary, 2 A transformer, full load, C −20 %):**

| Case | Raw valley | No-load peak | U601 headroom (need ≥ 2.5 V) | U601 VIO with output shorted (≤ 37 rec., 40 max.) | Q601 dissipation |
| --- | --- | --- | --- | --- | --- |
| REF 28 VAC, 8 % reg., 110 V | 34.2 V | 39.2 V | 3.4 V | 34.4 V | 0.3 W |
| REF 28 VAC, 15 % reg., 108 V | 33.9 V | 40.5 V | 3.4 V | 34.4 V | 0.1 W |
| REF 28 VAC, 15 % reg., 132 V | 42.9 V | 49.8 V | 3.4 V | 34.4 V | 6.5 W |
| OPT 24 VAC, 5 % reg., 108 V | 28.8 V | 32.0 V | 2.7 V | 34.4 V | 0 W |
| OPT 24 VAC, 8 % reg., 127 V | 34.8 V | 38.8 V | 6.4 V | 34.4 V | 0.5 W |
| OPT 24 VAC, 15 % reg., 132 V | 37.4 V | 42.7 V | 6.4 V | 34.4 V | 2.0 W |
| *OPT with LK8 (no Q601), 10 % reg., 127 V* | *35.1 V* | *39.5 V* | *11 V* | ***39.5 V: above 37 V*** | – |

- **Narrowest margin:** OPT at 108 V mains with a stiff (5 %) transformer, 2.7 V against 2.5 V. Low-mains operation of the optimized build
  depends on the transformer's measured regulation (commissioning step 1).
- **Ripple:** 1.0–1.3 V p-p on the raw rail; U601's rejection makes this sub-millivolt on VM (not modelled; measure).
- **Q601 safe operating area:** normal worst 6.5 W at VCE ≈ 11 V. **Output short:** U601 limits to roughly 0.3–1.5 A at 31–34 V across it
  (interpolated from the ST data); Q601 then carries that current at VCE = raw − PRE ≤ 15 V → ≤ 22 W, inside the 65 W thermal rating at a
  case temperature below about 95 °C. Whether (15 V, 1.5 A) DC is inside the second-breakdown line must be read from onsemi Figure 6 — **not
  done here** (graph not machine-readable in this session); it is on the review list.
- **Startup:** U601's input rises with Q601's base (C610); the output capacitors charge through U601's current limit; VIO stays ≤ 34.4 V.
  Not transient-simulated.
- **Fuse coordination (Schurter FST / IEC 60127-2 sheet 3 time-lag):** at 1.5 × In the fuse must not open within 60 min; it opens within
  2 min at 2.1 × In, 0.6–10 s at 2.75 × In, 0.15–3 s at 4 × In and 20–300 ms at 10 × In. **F602 (T1 A) therefore does NOT clear a regulated-rail
  short**, which U601 holds below 1.5 A: U601's current limit and thermal shutdown are the protection, and Q601 must survive it (above). F602
  clears faults where only the transformer limits the current (PRE or a capacitor shorted, double regulator failure with D609 conducting):
  the transformer's short-circuit current is several amperes (≥ 4 × In → ≤ 3 s). The earlier claim "F602 clears in seconds" (section 15) is
  withdrawn.
- **Protection diodes and discharge paths:** D605 (output → input) protects U601 if the input collapses first; D606 discharges C604 on an
  output short; Q601's internal C–E diode discharges PRE if the raw side is shorted; R606 discharges the bulk capacitors.
- **Failure modes:** U601 short → VM = PRE ≤ 34.4 V (followers and drivers survive; 2N5160 VCEO 40 V, 2N3866 VCE ≈ 13 V; capacitors now 50 V);
  Q601 short → U601 sees the raw rail (≤ 49.8 V) at startup or on a short → possible U601 failure → D609/F602; U601 open → K707 releases on
  undervoltage (the receivers see the power-off bypass only if JP702 is set). The −12 V rail: U602 failure short puts VLIN (≈ 21 V) on the logic
  rail — the TLV1702 (36 V) and the relays (coil rating not checked at 21 V) are the exposure; open item.
- **−12 V rail and relay loads:** 82 mA for seven energised relays (EC2-12NU, 1028 Ω), 18 mA LEDs, 6 mA logic and TL431 → about 0.11 A.
  R605 drops 6.2 V (0.68 W); U602 dissipates about 1.0 W. At the undervoltage release point (|VM| = 20.9 V) VLIN is about 14.7 V, enough for
  U602 to stay in regulation (L7912 needs about 13.5–14 V).

## 21. Protection validation (finding 6)

**Logic and relays** (`sim/tmc/logic_e4b.py`, extends `logic_e4.py` with the K707 coil inductance, assumed 0.2 H because KEMET publishes none):

| Scenario | Result (simulated, electrical) |
| --- | --- |
| Mute by a closure to ground | K707 coil current below release 0.5 ms after the closure; reconnects 0.9 ms after it opens |
| Mute by +5 V or +12 V on MUTE (through Q801) | Release within 0.5 ms; same as above |
| Optocoupler option (U803 PC817, CTR 0.5 assumed, +5 / +12 V PTT through R864 1.5 kΩ) | Release within 0.2–0.4 ms |
| Slow brown-out 27 → 19.5 → 27 V over 1.6 s | One release at 20.9 V, one reconnect at 21.7 V: **no chatter** |
| Rail parked inside the hysteresis (21.3 V) for 1 s | No change of state |
| Overload burst, LATCH | Released, stays released |
| Overload bursts every 0.3 s, AUTO | Released at the first burst; reconnects 1.49 s after the LAST burst (retriggerable) |

**Contact timing (not simulated):** KEMET EC2: operate about 2 ms and release about 1 ms, both excluding bounce. Bounce is not specified;
allow 1–2 ms. **Total from a mute or overload event to the antenna path opening: about 1.5 ms, plus bounce.** The suppression is a plain diode
(D716–D718, D717 + D721 15 V zener on K707), which keeps the release fast; it was not changed.

**Overload stress before K707 opens** (`charb_study.py stress, stress3, stressd`; single tone at the selected jack, 50 Ω source, pad out, both
assemblies with the 220 Ω Q1 stopper; the model has no base–emitter breakdown, so voltages above the rating are what the junction is asked to stand):

| Reverse base–emitter voltage, worst of 2 / 7 / 28 MHz (rating) | +20 dBm | +24 dBm | +27 dBm | +30 dBm |
| --- | --- | --- | --- | --- |
| Output follower 2N3866 (3.5 V), as TMC, REF / OPT | 1.0 / 2.3 V | **4.1 / 5.0 V** | 6.7 / 5.2 V | 8.1 / 6.3 V |
| Q101 2N5160 (4.0 V), as TMC, REF / OPT | inside | 0.4 / 0.7 V | **3.0 / 19.9 V** | 21 / 24 V |
| Same with the TMC's three-diode clamp strings, follower | 0.1 / 1.7 V | 2.8 / 4.2 V | 5.1 / 5.3 V | – |
| **With reverse-VBE diodes on Q101 and the eight followers (OPT build):** follower / Q101 | not run | 0.7 / 0.6 V | 0.7 / 0.8 V | 0.7 / 0.8 V |
| … then the drivers Q102 (4.0 V) / Q103 (3.5 V) | not run | 0.1 / 0.6 V | 2.1 / **3.1 V** | **6.6 / 6.6 V** |

- **Finding:** the TMC output followers cannot follow a large negative bus swing (class-A, 45–62 mA into 50 Ω), so their base–emitter
  junctions are reverse-biased beyond 3.5 V from about +24 dBm at the antenna. E.3 recorded the same mechanism for its followers.
- **Change made (documented deviation D9):** footprints for a 1N4148 across each follower's base–emitter (D201/D202 … D501/D502) and Q101's
  (D102). Fitted in OPT, not fitted in REF (faithful). Their effect on normal operation in simulation: IIP3 7 MHz 42.9 vs 43.4 dBm, IIP2 7 MHz
  unchanged at +60 dBm, NF unchanged (REF + 220 Ω).
- **Clamp strings kept at four diodes:** the TMC's three-diode strings lower the stress only a little (row 3) and would start to conduct on
  strong two-tone test signals.
- **Clamp energy before disconnection:** the clamp current at +27 dBm is 64–91 mA peak, at +30 dBm 107–203 mA peak, for the 0.5–2 ms from the
  detector trip to the contacts opening: **under 1 mJ per event** in the clamp string. 1N4148: 450 mA repetitive, 1 A for 1 ms — inside.
- **Protection levels now stated (simulation only, none tested; not increased beyond E.3):**
  - **REF (as TMC, no B–E diodes): every checked stress inside its rating up to +20 dBm** at the selected jack, pad out.
  - **OPT (B–E diodes fitted): up to +27 dBm**, with Q103 at 3.1 V against 3.5 V the narrowest margin.
  - With the 10 dB pad in, 10 dB more. Nothing is claimed above +30 dBm for any duration.
  - **This is LOWER than E.3's +27 dBm claim for the REF build.** The difference is the TMC follower, not the protection circuitry.
- **Power-off bypass failure modes:** K705/K706 de-energised → ANT A goes straight to OUT 1 through JP702. A receiver on OUT 1 then sees the
  antenna with no amplifier and no clamp in the path. If K705 welds energised, the bypass is lost (OUT 1 dead when unpowered) — safe for the
  receivers. If K706 fails half-way, OUT 1 may see the bypass and the amplifier together: a loss of isolation, not a hazard. **The bypass path
  has no surge protection other than the GDTs at the jacks**; that is stated in the operating notes. Downstream receivers are never protected
  against direct transmitter output (unchanged constraint).

## 22. PCB — RF section placed by hand and routed first (finding 2)

**Placement (`hardware/amc21/place_e4.py`, hand coordinates for every RF part):**

- **Front end:** a column up the left edge in signal order — ANT A/B and the GDTs at the rear-left corner, then K701 (A/B), K705 (power-off
  bypass), K707 (disconnect), K702 (pad) with the clamp strings beside its output, K703 (AM band-stop), K704 (high-pass). Every relay is
  turned so the signal enters at pin 4 and leaves at pin 9 straight above it, the switched network hangs on pins 5/8 to the right, and the
  coil is on the left (logic side). The fixed low-pass runs along y = 50 mm into LK1, shunt capacitors below the line.
- **Preamplifier:** LK1 → C120/C121/C102 → L102 → T1 (new compact footprint, pads in signal order) → R101/C103 → stopper R112 → L112 → Q101
  on one row; the R113-L113-C113 absorber and D102 next to Q101's base; R104 straight up from the emitter; C104/C124/C105/C125 and the two
  base links down to Q102/Q103, which stand side by side with D101 between the cans; R108/R109 meet at O, then C107 / C117 / L106 to LK3 on
  the centre line.
- **Distribution:** LK3 at x = 179.5 mm; R190 and R191 left and right; the line at y = 101 mm; one feed link per pair dropping to the pair.
  Pairs 2 and 3 are 29.5 mm from the centre, pairs 1 and 4 88.5 mm, as before.
- **Output pairs:** the unchanged per-pair template (section 18).
- **Regulators** Q601 / U601 / U602 at the right edge, tabs to an angle bracket (mechanical sheet 2). FN4 now separates the preamplifier
  from the supply. Placement check: 0 courtyard overlaps, 0 edge violations.

**Routing:**

- **RF nets first, by script (`hardware/amc21/rfroute.py`).** This is deterministic scripted routing of a fixed list of 128 RF nets
  (front end, preamplifier, distribution line, pair networks, emitter-choke nodes and pair rails), **not hand-drawn in the KiCad editor**.
  Rules: 0.6 mm tracks, 0.25 mm clearance, 45° geometry, F.Cu preferred, B.Cu at 1.5× cost, In1.Cu never used, no F.Cu under the T1
  core, nets in signal order, all tracks locked. **Result: 128 of 128 RF nets routed**, 18 vias, no clearance violation.
- **Then Freerouting** (two passes, 60 + 60) for the DC, bias, logic, relay and supply nets, with the RF tracks fixed.
- **GND:** pours on all four layers; In1.Cu is an unbroken plane (nothing routed on it).
- **Footprints refreshed from the KiCad 9 libraries** (`refresh_fp9.py`): 414 footprints, pad numbers and positions compared old against new
  (no pad moved); nets kept.

**Verification (KiCad 9.0.3, `drc_e4_kicad9.rpt`, with schematic parity):**

| Item | Count | Meaning |
| --- | --- | --- |
| Clearance, short, hole, track-crossing, edge violations | **0** | – |
| **Unconnected** | **35** | Not routed: mostly the protection-logic nets around U801/U802 (VLGF, THR, OVSF, VTHA, UVS, GATE, G7 …) and a few supply links (RNEG, PRE, ADJ, VLIN, VLOG, VP). **The board is not complete** |
| Track dangling | 60 | Short track ends that meet another track mid-segment (T-junctions from the RF script). Copper is connected; KiCad wants the segment split. To clean up in the editor |
| Footprint / symbol parity | 66 | Value and attribute fields of not-fitted option parts differ between the board and the schematic symbols (a tooling issue in how the board is generated); nets and pads all agree |
| Silkscreen overlap | 2 | Cosmetic |
| Starved thermal | 1 | One In2.Cu GND relief with a single spoke |
| Board against schematic (`check_pcb.py`, own netlist comparison) | 867 of 867 pads match | — |

**Status: not DRC-clean and not complete.** What remains is the protection-logic corner (give it more room or hand-route it), the
T-junction clean-up, the parity fields, and a human review of the RF routing in the KiCad editor (return paths, stitching vias around the
RF runs, BNC ground pads, coupling between pairs, shield fences). No Gerbers were made.

## 23. T1 — corrected core data and winding feasibility (finding 1)

**Correction.** Fair-Rite 2873000202 (BN-73-202) and 2873000302 (BN-73-302) have the **same 13.3 × 7.5 mm section and the same two 3.8 mm
apertures**; the 202 is 14.35 mm long and the 302 is 10.3 mm long. Section 13's remark that 11:33 "will not fit" and that the 302 has larger
holes was wrong (it assumed 1.5 mm holes). The 302 is the *shorter* core, so it gives about 28 % less inductance per turn², not more room.

Feasibility (`sim/tmc/t1_fill_e4.py`; wire OD = NEMA heavy-build maximum; fill = conductors per hole × OD² / hole area, hole 11.34 mm²;
practical hand-threading limit about 35 %, very hard above 40 %; AL values are third-party planning numbers, not Fair-Rite data):

| Candidate | Conductors per hole | Lp, BN-73-202 | Fill AWG 28 / 30 / 32 | Secondary wire length (202) | Verdict |
| --- | --- | --- | --- | --- | --- |
| A 4:12 | 16 | ~0.14 mH | 18 / 12 / 8 % | 0.49 m | Easy |
| B 7:21 | 28 | ~0.42 mH | 32 / 21 / 14 % | 0.86 m | Easy in AWG 30–32 |
| **C 11:33** | 44 | ~1.03 mH | 51 / **33** / 22 % | 1.36 m | **Practical on BN-73-202 in AWG 30 (heavy build) or AWG 32**; not in AWG 28 |
| **F 11 turns trifilar, autotransformer 1:3** | 33 | ~1.03 mH (primary = one strand) | 38 / 24 / 16 % | 1.36 m | Practical; tighter coupling (lower leakage) than C |
| G 13:39 on BN-73-302 (same Lp as C) | 52 | ~1.03 mH | 60 / 39 / 26 % | 1.29 m | Only in AWG 32 |
| D 6:18 on BN-43-202 | 24 | ~0.10 mH | 28 / 18 / 12 % | 0.74 m | Easy |

- **Retained:** candidate C (11:33 on BN-73-202, AWG 30 heavy build or AWG 32) and the new candidate F for the OPT build; A or D for REF.
- **Inductance is not enough.** 1.36 m of secondary wire is close to a tenth of a wavelength at 22 MHz in free space and less inside the
  winding; with 73 material whose permeability falls and losses rise through the HF range, the 30–50 MHz response, the winding capacitance and
  the leakage of C may be worse than A's even though its 10 kHz response is better. Candidate F trades DC isolation (not needed: both TMC
  winding ends 4 and 16 are grounded) for much tighter coupling.
- **New footprint** `amc21:T_Binocular_BN202_BN302_6pad`: takes either core lying flat, pads in signal order (primary hot, primary cold,
  secondary cold, secondary hot) at the near end, duplicate secondary pads at the far end, two cable-tie holes, no F.Cu copper under the core
  (enforced by the RF router). It replaces the 24 × 34 mm generic footprint.
- **Characterization plan additions** (to section 13's steps):
  1. **Frequency-dependent core loss:** primary S11 with the secondary open, 10 kHz–100 MHz; convert to series R + jX. R/X(f) is the loss.
     Repeat at 0 °C and 50 °C if possible.
  2. **Winding capacitance:** primary open, secondary driven; first parallel resonance and the slope above it give C.
  3. **Leakage:** secondary shorted, primary inductance 1–30 MHz (as before).
  4. **Insertion loss and flatness in circuit:** 50 Ω source, 450 Ω load (R101 ∥ Q1), S21 10 kHz–50 MHz; |S21| corrected for the 1:9
     impedance ratio.
  5. **Large-signal linearity:** the transformer alone, two tones at 7 MHz at +10 to +20 dBm each into the primary, the secondary loaded with
     450 Ω through a 9:1 pad; IM3 below the test system's floor is the pass criterion. At 10 kHz–100 kHz repeat with a single tone and look
     for 2nd/3rd harmonics (core saturation at low frequency is the risk for the high-turns candidates).
  6. Record core lot, AL from the 5-turn test winding, turns, wire, and every plot.

## 24. Stability review (finding 5)

- **Retained:** R112 = 220 Ω as the first-power-up configuration in both assemblies.
- **What the analysis can and cannot say.** The nine-port scaled-norm test is a *sufficient* condition: a value below 1 guarantees
  stability for every passive termination within the model; a value above 1 does **not** show an oscillation. The undamped core's 1.24 and
  the RLC options' 0.99–1.00 mean "not proven stable", not "unstable". The model's transistor parasitics are themselves uncertain (section 9).
- **A good input reflection on the bench does not prove unconditional stability either:** |S11| at J2 tests one port into one
  termination. The test matrix below varies the terminations the board will meet.
- **Test matrix (each cell: spectrum search with input terminated / open / shorted, then S11 at J2 and S22 at each fitted output, 50 kHz–300 MHz):**

| Variable | Values |
| --- | --- |
| Q1 base damping | 220 Ω → 150 → 100 → 47 Ω → 0 Ω; RLC absorber options |
| Output loading | all 50 Ω; one output open; one shorted; one into 1 m and 3 m of open-ended RG-58 (reactive load sweeping through all phases); one into a receiver |
| Input source | 50 Ω; open; shorted; antenna through 10 m of coax; the T1 candidate fitted |
| Filter state | pad / AM / HPF each in and out; bypass relays energised and released |
| Supply | −24 and −27 V; ±10 % around each |
| Temperature | cold start; after 2 h; with the lid on |
| Population | 2, 4 and 8 outputs with dummy loads at absent pairs |

- **Pass criterion for a damping value:** no spur in any cell, and J2 |S11| ≤ −2 dB everywhere 50–300 MHz with the output terminations of
  the matrix. Choose the smallest stopper that passes with margin (one step larger than the smallest passing value).
- **VNA protection, calibration and de-embedding:** DC block at every port (the board's RF nodes sit at up to −27 V through a fault);
  −25 dBm or less port power; SOLT calibration at the end of the test cable, then the DC block measured and de-embedded (or included in the
  calibration). For J2 / J3 pigtails, calibrate at the SMA end and state that the 30 mm of RG316 is not de-embedded.

## 25. Thermal (finding 4)

`sim/tmc/thermal_e4.py`: one enclosure budget with every part, a shared chassis temperature, then each device's junction. Box 330 × 310 ×
100 mm aluminium (mechanical sheet 3), h = 10 W/m²K, vents 2 × 50 cm².

| | REF 120 V | REF 127 V | OPT 120 V | OPT 127 V |
| --- | --- | --- | --- | --- |
| Total heat in the box | 32.8 W | 34.9 W | 23.3 W | 24.8 W |
| of which chassis-mounted (bar, regulators, transformer) | 20.3 W | 22.4 W | 14.1 W | 15.6 W |
| Box surface rise | 9.8 K | 10.5 K | 7.0 K | 7.5 K |
| Internal air rise, vented / sealed | 9.8 / 17.7 K | 10.3 / 18.9 K | 7.2 / 12.6 K | 7.6 / 13.4 K |

Largest items (REF): emitter resistors 6.7 W, followers 5.9 W, transformer about 5 W (estimate), Q601 3.9–6 W, U601 3.8 W.

Junction temperatures, **40 °C room, sealed box, 127 V** (worst of the table; vented about 10 K lower): followers 86 °C, Q101 90 °C,
Q102/Q103 107 °C (200 °C rating), Q601 83 °C (150 °C), U601 81 °C (125 °C commercial), U602 73 °C. The 2 W emitter resistors run at about
130 °C body temperature at 0.84 W: they stand upright, 3 mm off the board, and nothing temperature-sensitive (film capacitors are rated
100 °C) may touch them. Every coefficient is an assumption to be checked in commissioning step 9.

Mechanical drawings: `hardware/amc21/amc21_e4_mechanical.pdf` (sheet 1 split clamp bar; sheet 2 regulator bracket and driver heatsinks;
sheet 3 enclosure and panels). Drafts, not test-fitted.

## 26. Design-record reconciliation (finding 7)

| Statement | Where | Now |
| --- | --- | --- |
| "4 outputs = pairs 1–2" | section 5 | Corrected there: pairs 1 and 3 (section 12) |
| LM339 comparators | progress record section 9 | Annotated: TLV1702 (section 6) |
| PCB "not yet laid out" / 76 % routed | sections 7, 18 | Marked superseded by section 22 |
| BN-73-302 "larger holes", 11:33 "does not fit" | section 13 | Corrected in place; section 23 |
| Undervoltage thresholds 20.7 / 19.8 V | section 15 | Corrected to the simulated 21.7 / 20.9 V |
| 24 VAC "≤ 36 V across U601" | section 15 | Superseded: 38.3–41 V without Q601 (section 20) |
| "F602 clears an output short in seconds" | section 15, F602 note | Withdrawn (section 20); schematic note corrected |
| RXEF110 primary-side PTC | schematic | RXEF250 (section 20) |
| Transformer footprint 24 × 28 mm | section 18 | New compact footprint (section 23) |
| E.4 current predictions | section 17 | Still current for the RF path (no RF value changed); the B–E diodes change them by ≤ 0.5 dB IIP3 |

Historical simulation results stay in sections 8–9, 13–14, 17 and the progress record; Part 3 adds results without overwriting them.

## 27. BOMs, population and sourcing (finding 8)

- `BOM_amc21_e4_REF.csv` (301 fitted parts), `BOM_amc21_e4_OPT.csv` (330), `BOM_amc21_e4_options.csv` (every option position and its state in
  each assembly), all generated by `make_bom_e4.py` from the schematic source.
- **OPT differences:** bias dividers 3.74k / 2.74k, emitter resistors 270 Ω 2 W, R104 270 Ω, 0.47 µF input and 2.2 µF output film couplings
  and C117 / C123–C125 for 10 kHz, the nine reverse-VBE 1N4148s, 24 VAC transformer, RV601 set to −24.0 V.
- **Population order:** section 12 (2 → pairs 1 + dummy at 3; 4 → pairs 1 and 3; 8 → all) and the commissioning procedure.
- **Sourcing review — NOT done in this session.** Every manufacturer part number is marked "candidate". Known items needing attention:
  genuine 2N5160 / 2N3866 from a trustworthy source (counterfeit TO-39 parts are common: check hFE, VEBO and the case–collector connection
  on arrival); 1N456A (substitute 1N4148 only with a documented bias re-check); RXEF250 footprint pitch; 1.5KE39A; EC2-12NU stock;
  Hammond 186E28 (56 VA) availability; Fair-Rite cores (lead times of 20 weeks are listed by some distributors).

## 28. Review status and authorisation (replaces section 19)

| Review | Status |
| --- | --- |
| Schematic (414 parts) | Done. KiCad 9 ERC 0 errors, 0 warnings (`erc_e4_kicad9.rpt`) |
| Power supply | Worst case done (section 20). Open: TIP127 second-breakdown point to read from the datasheet graph; U602-short exposure of the relays |
| Protection | Logic, timing and overload stress simulated (section 21). Levels: REF +20 dBm, OPT +27 dBm (simulation only) |
| Stability | Not proven; bench matrix defined (section 24) |
| T1 | Feasibility corrected (section 23); nothing wound |
| Thermal / mechanical | Budget done (section 25); drawings drafted, not test-fitted |
| PCB | RF section hand-placed and script-routed first; 35 connections unrouted; not DRC-clean (section 22) |
| BOM / sourcing | BOMs generated; sourcing not checked |
| Commissioning procedure | Written: `docs/amc21-revE4-commissioning.md` (not executed) |

**Status of these items at the end of Part 4 (2026-12-16):** schematic 423 parts, ERC 0 / 0. Power supply: TIP127 operating points and
decision rule done, **the maker's SOA graph still unread** (section 29); U602-short exposure resolved with D611 and a 5 W R605, EC2 coil
graph unread (section 32); crowbar replaces the TVS (section 31). PCB: **fully routed, KiCad 9 DRC with parity clean, nothing excluded;
RF layout reviewed and two layout defects corrected** (section 33). BOMs regenerated; sourcing reviewed (`amc21-revE4-sourcing.md`).
Commissioning procedure rewritten (revision 2). Stability, T1, thermal and protection levels remain measurements to be made.

**Fabrication remains unauthorised.** Two levels are distinguished from here on:

- **Controlled engineering prototype (one board, owner-built, for the measurements in sections 23–25):** could be considered once the PCB
  is fully routed and DRC-clean in KiCad 9, the RF layout has had a human review in the KiCad editor, and the TIP127 SOA point is read. It
  would be built with R112 = 220 Ω, a current-limited bench supply first, and the commissioning procedure. That decision is the owner's.
- **Production (more than one board, or a board relied on for station use):** not before the prototype's stability matrix, T1 choice,
  protection threshold and thermal measurements are complete and the documents are updated from measured data.

---

# Part 4 — prototype release-candidate work, 2026-12-16 (sections 29–34)

Owner's direction: OPT is the intended operating configuration and REF the engineering control; no further RF architecture changes;
R112 = 220 Ω for first power-up. As before, nothing has been built or measured.

## 29. TIP127 safe operating area (finding 3)

*(Closed in section 35.1 from the onsemi data sheet: R609 / Q603 not fitted.)* **At the time of this section the manufacturer's SOA graph had not been read.** The onsemi TIP120-series data sheet gives the forward-bias safe operating area only as
a graph (Figure 6, "Active-Region Safe Operating Area"), whose text is not machine-readable. The onsemi site is blocked from this
workspace's network, and the owner's Chrome was not reachable to view the PDF. **This check stays open and is listed as a pre-fabrication
item (section 34).** Package power is not used as a substitute.

The operating points that must be found inside the curve (case temperature up to 95 °C), from `sim/tmc/psu_e4.py`:

| Point | VCE | IC | Duration | Source |
| --- | --- | --- | --- | --- |
| A Normal, worst mains and transformer | ≤ 14 V | 0.71 A (REF) | DC | Raw peak 44 V − PRE 30.4 V |
| **B Regulated-output short (U601 current-limiting)** | ≤ 14 V | 0.3–1.5 A (ST LM337 short-circuit data, interpolated at 31–34 V input–output) | DC, until U601's thermal shutdown cycles | |
| C Startup | ≤ 14 V | ≤ 2.2 A (U601 limit at low input–output voltage) | ≤ 5 ms (charging about 250 µF to 27 V) | C610 is only 100 nF, so Q601's base follows the raw rail up: no soft start, but VCE stays small while the raw rail rises |
| D Faults (crowbar fired) | up to 49 V | several A | until F602 clears | Q601 is **not** required to survive; it is sacrificial |

**Decision rule:**

1. If point B is inside the DC curve at 95 °C, leave R609 as a 0 Ω link and Q603 unfitted.
2. If point B is outside, fit **R609 = 0.56 Ω 1 W and Q603 2N3906** (both footprints are on the board). Q601's current is then limited to
   about 1.1 A, and its worst dissipation to about 15 W at 14 V. The cost is 0.4 V of U601 headroom: 3.0 V minimum against the 2.5 V
   requirement, REF.
3. Point C must be checked against the 10 ms pulse curve.
4. Read the graph from the data sheet supplied by the actual maker of the parts bought.

## 30. Driver reverse-VBE clamps (finding 6)

`sim/tmc/charb_study.py stressq` and `perfq`. OPT assembly, R112 220 Ω, follower and Q101 clamps fitted. Single tone at the selected
jack, 2 and 7 MHz (the worst frequencies in section 21), +27 and +30 dBm. Five cases: the four transistor model sets of section 9, plus
follower current −15 %. The model has no B–E breakdown, so the values are what the junction would be asked to stand.

| Case | Q103 (2N3866, 3.5 V) at +27 / +30 dBm, **no driver clamps** | Q102 (2N5160, 4.0 V) at +27 / +30 dBm, no driver clamps | Worst of all transistors **with D103 / D104**, +27 / +30 dBm |
| --- | --- | --- | --- |
| Typical | 3.13 / 5.80 V | 2.07 / 4.50 V | 0.82 / 0.92 V |
| **Limits (slow 2N3866)** | **3.57** / 5.83 V | 1.94 / 4.34 V | 0.82 / 0.92 V |
| Fast | 2.93 / 5.79 V | 2.25 / 4.73 V | 0.82 / 0.92 V |
| 2N5160 set B | 1.37 / 2.82 V | 1.12 / 2.32 V | 0.75 / 0.80 V |
| Follower current −15 % | 3.13 / 5.91 V | 2.17 / 4.57 V | 0.82 / 0.92 V |

- **Without the driver clamps, the +27 dBm OPT limit does not survive model tolerance:** Q103 exceeds its rating in the 'limits' case.
- **With them,** every transistor stays at or below 0.92 V up to +30 dBm in every case.
- **Small-signal cost:** none within the printed resolution. OPT + 220 Ω with and without D103/D104: gain +2.14 / +2.24 dB (7 / 30 MHz),
  S11 −14.9 dB, S22 −27.6 dB, NF 12.1 / 12.2 / 13.8 dB, IIP3 +41.6 / +34.7 dBm (7 / 28 MHz, 0 dBm tones), IIP2 +64 / +38 dBm.
- **Decision:** D103 and D104 are **fitted in OPT**, not in REF.
- **The OPT protection level stays +27 dBm** (simulation only, not tested). It is not raised to +30 dBm: the clamp strings, the relay contacts
  and the front-end parts at +30 dBm were not re-examined, and the request was not to increase the rating without evidence.

## 31. F602 and the overvoltage protection: TVS replaced by an SCR crowbar (finding 4)

**Why the 1.5KE39A did not work as a coordinated protection:**

- **Breakdown tolerance.** Its breakdown spans 37.1–41.0 V.
- **Double fault (Q601 and U601 both short).** The RF rail sees the raw rail: 34–50 V depending on mains, load and transformer.
- **Low mains.** With a high-tolerance TVS the raw peaks (about 36–40 V) may never reach breakdown. The rail then sits at up to 41 V
  indefinitely and F602 never clears.
- **High mains.** The TVS conducts only near each peak. It can overheat without drawing enough average current to clear a T1 A fuse quickly.
- **Survival at a 41 V rail.** The 2 W emitter resistors would run at about 1.95 W and U602's input at about 35 V (its absolute limit).
  So the downstream parts would only marginally survive, and nothing guarantees the fault ends.

**Replacement (schematic):**

- **Parts:** Q602 2N6505 SCR (100 V, 25 A RMS, 250 A surge) across VREG, anode at GND. Trigger: D609 1N4751A (30 V) + R607 47 Ω into the
  gate; R608 330 Ω and C614 100 nF gate–cathode against false triggering.
- **Trigger threshold:** Vz (28.5–31.5 V) + VGT (≈ 0.8 V) + up to 1.5 V across R607 at the maximum IGT → **29.3–33.8 V**.
- **Normal rails:** 27.0 V (REF), 24.0 V (OPT), 2.3 V minimum margin. RV601 must not be set past −28.0 V: written on the as-built sheet and
  the commissioning procedure.

**Coordination:**

| Fault | Rail before the crowbar | Crowbar | Then | Downstream |
| --- | --- | --- | --- | --- |
| U601 short (single) | PRE = 30.4–34.4 V | Fires in most of the tolerance range; may not at the low end | If it fires: Q601 has no current limit (option R609/Q603 unfitted), so the bulk capacitors and transformer drive several amperes through Q601 and the SCR. F602 sees > 4 × In and clears within 0.15–3 s; Q601 may fail short first, which only speeds the fuse. If it does not fire: the rail stays at ≤ 34.4 V | Survive either way. At 34.4 V the emitter resistors run at 1.36 W in 2 W parts, the followers at about 1.2 W, U602's input at about 28 V, and the 50 V capacitors are fine |
| Q601 short (single) | Unchanged; U601 regulates | No | U601 sees up to 50 V across it only if the output is also shorted | Survive |
| **Q601 + U601 short (double)** | Raw rail, ≥ 33.9 V | **Fires** (threshold ≤ 33.8 V) | C601/C602 discharge through F602 → Q601 → U601 → SCR: an estimated 250 A peak, I²t about 20 A²s, well above a T1 A fuse's melting I²t. F602 opens in milliseconds. The SCR's 250 A surge rating is at the edge; its I²t rating must be checked against the chosen part (open item) | Rail pinned at about 1–2 V: survive |
| False trigger (no fault) | Normal | Fires on a transient | U601 limits; the SCR holds above its holding current; U601 cycles in thermal shutdown; F602 does not open | Survive; power-cycle to reset. To be watched for in commissioning |

**Open:** the SCR's I²t and surge rating against the measured bulk capacitor ESR, and F602's I²t (a T1 A 5 × 20 mm fuse is typically a
few A²s, maker-dependent). Both are cheap to check on the bench with the board unpowered and a charged capacitor bank. Not done.

## 32. L7912 failed short (finding 5)

If U602 fails short, VLOG takes VLIN: VREG − 56 Ω × load. With seven relays drawing more at the higher voltage, it would settle near
−17.5 V (REF) / −15 V (OPT).

| Item on VLOG | Rating | At −17.5 V without a clamp | With D611 (clamp ≈ 15.5 V) |
| --- | --- | --- | --- |
| EC2-12NU coils (seven energised) | KEMET gives the maximum coil voltage only as a graph (not read); nominal 12 V, 1028 Ω | 146 % of nominal, 0.30 W each: risk of coil overheating | 129 %, 0.23 W: still above nominal; the graph must be checked |
| 2N7000 relay drivers, VGS | ±20 V continuous (onsemi) | 17.5 V: inside, small margin | 15.5 V |
| TLV1702 comparators | 36 V supply | Inside | Inside |
| TL431 (cathode GND, anode via R842 2.2 kΩ) | 100 mA, 36 V | 6.8 mA, inside | Inside |
| LEDs (3.3 kΩ feeds) | 20 mA | 5.3 mA | 4.7 mA |
| C608 10 µF 35 V | 35 V | Inside | Inside |
| PC817 option, Q801 | 35 V / 40 V | Inside | Inside |

**Added:** D611 1N5352B (15 V 5 W zener) across VLOG and **R605 uprated to 5 W**. *(Superseded by section 35.2: D611 is now 1N5351B, 14 V, after the KEMET coil-voltage graph was read.)* With D611 conducting:

- R605: (27 − 15.5) / 56 = 205 mA, 2.4 W (beyond the old 2 W part);
- D611: about 70 mA, 1.1 W.

D611 cannot conduct in normal use: the L7912 holds 12.0 V ±4 %, while D611 needs at least 14.25 V.

## 33. PCB completion and RF layout review (findings 1, 2)

### 33.1 Completion

Every check below was run with the released board file (`hardware/amc21/amc21_e4.kicad_pcb`). They are software checks of the design
files; none of them says anything about a built board.

| Check | Tool | Result | Report |
| --- | --- | --- | --- |
| ERC, all severities | KiCad 9.0.3 `kicad-cli sch erc --severity-all` | 0 errors, 0 warnings | `erc_e4_kicad9.rpt` |
| DRC, all severities, with schematic parity | KiCad 9.0.3 `kicad-cli pcb drc --severity-all --schematic-parity` | 0 violations, 0 unconnected pads, 0 footprint errors | `drc_e4_kicad9.rpt` |
| Same, with the five checks KiCad ignores by default raised to warnings | as above, project copy | 0 violations; 32 `footprint_filters_mismatch` notes (a symbol's footprint filter does not list the footprint chosen; informational, no electrical meaning). Courtyard checks clean | `drc_e4_kicad9_alltests.rpt` |
| Pad-by-pad netlist comparison | `check_pcb.py` (KiCad 7) | 887 pads against 887 schematic pins, 0 unrouted | post_e4 log |
| DRC exclusions | project file | none | |

How the remaining 40 unconnected items, 76 dangling stubs and 4 starved thermals of the last routing run were closed, all scripted in
`fix_e4.sh` and `post_e4.sh`: the open pairs were routed by `fixroute.py`; the MSOP comparator area (U801 / U802) was ripped up and
re-routed with its ground pins tied to the plane first; stubs and copper joining nothing were removed (`dangle.py`, `prune.py`, the last
one keeping only copper whose removal would split a pad group); pads that DRC found starved get a solid pour connection; the two
reference labels on the TO-220 outlines were moved. No rule was relaxed and nothing was excluded.

### 33.2 RF layout review, and what it changed

Lengths are routed copper from `leads_e4.py` / `dump9.py` (in the release, `leads_e4.json`, `dump9.json`, `review9.json`). Annotated
plots: `amc21_e4_rf_review.pdf` (front end, preamplifier, distribution, output pair 2, supply; top and bottom side by side).

**Defects found by the review and corrected on this board:**

1. **Follower clamp diodes 60 mm from their transistors.** D201 … D502 (OPT reverse-VBE clamps) had been packed into the free area above
   the pairs, which left about 70 mm of copper on each 2N3866's base and emitter node (several pF at each node, plus series inductance in
   the clamp path) and made the clamp physically unlike the lumped part simulated in section 30. They are now **1N4148W SOD-123 on the
   bottom side**, 1.8 mm from the base and emitter holes. Base-node copper fell from 65–90 mm to **14 mm**, emitter-node copper from
   83–88 mm to **17 mm**, the same on all eight outputs. Electrically the same part (1N4148 die, SOD-123).
2. **Preamplifier test points 35–70 mm from their nodes.** TP7 (E1), TP8 (O), TP9 (E2) and TP10 (E3) had been packed along the top edge;
   the R114 / C114 emitter R-C option sat 30 mm from Q101. All six were moved beside their nodes. Copper on E2 fell from 87 to **20 mm**,
   E3 from 103 to **21 mm**, O from 102 to **23 mm**, E1 from 84 to **35 mm** (E1 still runs to the four TMC coupling capacitors, which is
   the circuit, not a stub).

**Findings accepted as they are:**

| Item | Finding | Assessment |
| --- | --- | --- |
| Ground return | In1.Cu is a GND pour with **no tracks at all** (unbroken reference plane under all F.Cu RF routing). GND pours on all four layers | Good. The F.Cu RF tracks are 0.6 mm microstrip over In1 |
| Stitching | 2 089 GND vias on a 4 mm grid outside courtyards | Spacing is far below λ/20 at 30 MHz (50 cm); adequate up to UHF |
| BNC grounding | Every BNC has three plated GND pins into all four GND layers, thermal-relief connected (4 spokes × 0.6 mm per layer) | At 30 MHz the spokes add well under 1 nH in parallel; kept for solderability. Solid connection is an option if RF measurement shows a ground problem |
| 2N3866 collector (case) | Pin 3 to all GND layers; can on the grounded clamp bar | As TMC |
| Follower base and emitter leads | Stopper → link 3.2 mm, link → base 5.5 mm, emitter → 47 Ω 8.1 mm, emitter → 2 W resistor 12.1 mm — **identical on all eight outputs** | Short; one template per pair |
| Distribution symmetry | DIST 24.5 mm; half A (BUSA) 77.9 mm vs half B (BUSB) 78.1 mm; pair feeds BUS1–BUS4 82.5–83.4 mm | Symmetric within 0.2 mm per half, 0.9 mm across pairs: negligible at 30 MHz |
| Output-to-output coupling | Nearest output-path copper: 9.0 mm within a pair, 34.7–35.4 mm between pairs; fences FN1–FN3 optional | Isolation is set by the 12 Ω split line (≈ 43–45 dB, item 16 of section 34), not by board coupling; to be measured |
| OUT 1 path | PJ1 34.6 mm (through K706, the power-off bypass relay) vs 14.6–16 mm for the others | Inherent in the bypass; OUT 1 S22 / gain to be measured separately |
| RF on B.Cu | E2 16 mm, BQ2 11 mm, B3 16 mm on B.Cu (next to In2, which also carries signals); crossings with VP and Z6 on In2 (both decoupled DC nodes); no parallel runs | Acceptable; crossing coupling to bypassed nodes |
| T1 | T101 between LK1 and Q101; no tracks inside the core outline (GND pour only) | As intended |
| Preamplifier rails | VP mostly on In2.Cu between the planes | Fine for a decoupled rail |

**Not verified by any of this:** stability with real parasitics, isolation, S22 per output, coupling. These are measurements (section 34,
items 8, 9, 16).

## 34. Readiness

`docs/amc21-revE4-readiness.md` is the readiness assessment; it lists every open item as before-fabrication (BF) or controlled
characterization (CC). Summary at this revision: the design files are complete and pass KiCad 9 ERC / DRC / parity with nothing excluded.
Open before fabrication: the TIP127 SOA graph (section 29), T1 winding and measurement, 2N5160 and EC2-12NU sourcing, and the owner's human
review of the copper and drawings. **Fabrication is not authorised.**

---

# Part 5 — closing the data-sheet checks, 2026-12-16 afternoon (section 35)

Changes since the E.4 design baseline commit `26fa8aa` (tag `amc21-revE4-design-baseline`, which is **not** moved): D611 value
(1N5352B 15 V → 1N5351B 14 V, same footprint, no copper change) and the decision to leave R609 / Q603 unfitted. Everything else in this
section is data-sheet reading and arithmetic (`sim/tmc/soa_e4.py`, `results_soa_e4.json`). Nothing has been measured.

## 35. TIP127 safe operating area and the EC2-12NU coil limit (closes readiness items 1 and 7)

### 35.1 TIP127 (Q601), from the onsemi data sheet TIP120/D Rev. 10 (June 2024)

Ratings used: VCEO 100 V, IC 5 A continuous, 65 W at TC 25 °C derated 0.52 W/°C, RθJC 1.92 °C/W max, TJ 150 °C max.
**Figure 6 (active-region SOA, TC 25 °C), TIP127 dc curve, read by pixel measurement of the 300 dpi page** (reading accuracy about ±10 %):

| VCE | dc limit at TC 25 °C | Limited by |
| --- | --- | --- |
| ≤ 12.3 V | 5 A | bonding wire |
| 12.3–20 V | 65 W / VCE (5.3 → 3.05 A) | thermal |
| 20–100 V | 3.05 A × (VCE / 20 V)^−1.54 (3.05 A → 0.26 A) | **second breakdown** |

onsemi states that the second-breakdown pulse limits hold for duty cycles to 10 % with TJ(pk) < 150 °C, and that at high case temperature
the thermal limit reduces the power below the second-breakdown limit. The check below **also** derates the second-breakdown current by
(150 − TC)/125, the conservative reading.

| Point | VCE | IC | Duration | Case | dc limit at that case | Result |
| --- | --- | --- | --- | --- | --- | --- |
| A normal, REF, worst mains, 40 °C ambient, sealed box | ≤ 14 V | 0.71 A | dc | 64 °C | 3.2 A | **Inside** (thermal region; no second-breakdown exposure below 20 V) |
| C startup | ≤ 14 V | ≤ 2.2 A | ≤ 5 ms | 60 °C | far inside the 5 ms line | **Inside** |
| B sustained regulated-output short (VREG to GND), U601 current taken pessimistically as 1.5 A at 31–34 V across it | ≤ 14 V | ≤ 1.5 A peak | U601 cycles in thermal shutdown indefinitely | 90 °C (25 °C ambient) / 98 °C (40 °C) | 2.2 / 1.9 A | **Inside**; peak TJ 130 / 138 °C (dc RθJC, no credit for Figure 5's transient response) |
| D U601 short, crowbar fired, **with** R609 / Q603 limiting to 0.9–1.25 A | 33–47 V | ≤ 1.25 A | until something opens | ≥ 60 °C | 1.0 / 0.6 A | **Outside** (second breakdown); F602 (T 1 A) would not clear at ≤ 1.25 A |
| D without R609 / Q603 (as built) | up to 47 V | several A | until F602 opens | — | — | Outside, briefly: Q601 is sacrificial here (section 31), the current is several amperes so F602 clears in 0.15–3 s, the crowbar holds the rail |

How point B was obtained: in a dead short U601 limits its own current and cycles in thermal shutdown. Its average dissipation is then
set by (TSD − Twall)/(RθJC + pad) = about 18–21 W. Q601 carries the same average current at VCE ≤ 14 V (8–9 W average), and the
shared regulator wall reaches 85 °C (25 °C ambient) / 93 °C (40 °C ambient). Wall-spreading, pad and box values are those of section 25
(`thermal_e4.py`); the U601 shutdown temperature is taken as 160 °C. Repeated thermal-limit cycling therefore keeps Q601 inside its dc
SOA, with 12 K of junction margin at 40 °C ambient, at the cost of a hot regulator bracket.

**Decision: R609 stays a 0 Ω link and Q603 is not fitted, in both assemblies.** A current limit would add nothing at points A–C, which are
already inside the curve. At point D it would do harm: it would hold Q601 at 33–47 V and about 1 A, outside the second-breakdown limit,
and stop F602 from clearing, so the fault would end only by Q601 failing. Without the limit, the fuse clears. This is the robust choice
the owner asked for, and it does not rely on an optimistic transistor limit: the only transistor stress accepted is in a fault that the
fuse ends within seconds. The footprints stay on the board. U601 headroom is unchanged (no 0.4 V penalty).

**Recommended, not required for the bench prototype:** a TO-220 bimetal thermostat on the regulator bracket as a back-stop against a
sustained output short at high ambient. A candidate is a Sensata-Airpax 67L090 normally-closed thermostat. Its listing says it
opens at 90 °C, resets at 60 °C, has a ±5 °C tolerance, and is rated 1 A at 120 VAC. Its distributor ratings disagree (DigiKey lists only
0.5 A at 48 VDC), so confirm its AC rating from the Sensata data sheet before it is put in series with the transformer primary. That
wiring is part of the mains safety review (readiness item 15). Normal wall temperature is at most 68 °C (REF, 40 °C ambient), and
sustained-short wall temperature is 85–93 °C, so a 90 °C part would trip reliably only in the hotter case.

### 35.2 EC2-12NU coil limit, from the KEMET R7002_EC2_EE2 data sheet (2026-07-15)

The data sheet gives the coil as 12 V nominal and 1 028 Ω ±10 %, with 140 mW nominal power. Recommended drive is the nominal voltage
±5 % at −40 to +85 °C. **The "Maximum Coil Voltage" graph on page 12** shows 150 % of nominal up to 40 °C ambient, falling linearly to
100 % at 85 °C.

| Case | Coil voltage | % of nominal | Allowed up to (relay ambient) | Relay ambient expected (REF, 40 °C room) | Margin |
| --- | --- | --- | --- | --- | --- |
| Normal (L7912 at its 12.6 V limit) | 12.6 V | 105 % | 80 °C | 59 °C sealed / 50 °C vented | 21 K |
| U602 short, **old D611 1N5352B (15 V)**, worst zener + 2.5 Ω × 0.1 A | 16.0 V | 133 % | 55 °C | 59 / 50 °C | **−4 K sealed**, +5 K vented |
| U602 short, **new D611 1N5351B (14 V)** | 15.0 V | 125 % | 62.7 °C | 59 / 50 °C | +3.7 K sealed, +12.7 K vented |

**Change made:** D611 is now 1N5351B (14 V, 5 W, same DO-201AD footprint). It still conducts nothing in normal use: its minimum
breakdown is 13.3 V, and the L7912's maximum output is 12.6 V.

Fault dissipation with the 14 V clamp in REF: R605 carries (27 − 14.7)²/56 ≈ 2.7 W (5 W part), and D611 about 1.6 W (5 W part).

The other parts on VLOG at 15.0 V are inside their ratings:
- 2N7000 VGS, ±20 V;
- TLV1702 supply, 36 V;
- TL431, LEDs, C608 (35 V), PC817 option.

**Residual:** a sealed REF box in a 40 °C room is still only 3.7 K inside the coil curve during a U602 short. A vented box (as
recommended in section 25) gives 12.7 K. The relay ambient is an estimate (section 25 model); it is to be measured in commissioning step 9.

### 35.3 Sourcing update

KEMET EC2-12NU, DigiKey **399-11029-5-ND**:
- Status: Active.
- A cached DigiKey US page (retrieved 2026-09-27) showed 20,732 in stock at $2.80 each (1 off) and a 29-week factory lead time.
- Other DigiKey regional pages showed lead times of 16–99 weeks and, on one, backorder.
- The owner reports substantial DigiKey US stock. Readiness item 4 is downgraded from a blocking risk to "confirm at order".

## 36. Prototype release candidate 2 (owner's brief, 2026-12-16)

- **R112.** The design intent since section 24 was 220 Ω for first power-up in both assemblies; the schematic source still carried the
  stage-1 "0R link" value, so the rc1 schematic, PCB value field and BOMs disagreed with the as-built table. Corrected at the source
  (`design_e4.py`) and regenerated; checked in every artifact (`hardware/amc21/verify_pop_e4.py`).
- **R115 / R116.** OPT fits 22 Ω (owner's decision, justified by the stability screen at the adverse corner: 0.997 → 0.964, with
  +0.01–0.03 dB flatness spread and +0.05 dB NF). REF keeps the TMC's links. Engineering justification for the change to the original RF
  circuit: the TMC drivers have no base stoppers; at the slow-transistor, low-tolerance, 60 °C corner the screen of the OPT build without
  them is within 0.3 % of 1, which leaves no margin for the model's parasitic uncertainty. The change is a population option on existing
  footprints, reversible on the bench, and REF preserves the original.
- **Flatness, thermal, bench supply, stability matrix:** `amc21-revE4-prototype-rc2.md` sections 4, 7, 11, 12.
- **New finding (no change made):** with the conservative TO-39 R_thJC of 60 °C/W, the estimated junctions of Q102 / Q103 exceed the
  100 °C design target in a sealed enclosure at 40 °C ambient (REF 120 °C, OPT 115 °C), and the REF followers reach 104 °C. The bench
  prototype runs open; the measurement decides.
