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
  - **Staged population:** pair 1 (2 outputs), pairs 1–2 (4), or all four pairs (8). Pairs 1–2 hang on line half A, pairs 3–4 on half B. That follows the manual's symmetry rule as far as 2 and 4 outputs allow. Dummy-load footprints stand in for absent pairs.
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

## 7. PCB plan (not yet laid out)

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
| C: 11:33, ~1 mH | ~1.0 mH | −11.2 / +0.4 / +1.75 | **+1.3 / +2.1 / +1.9** | **Not on BN-73-202:** 44 passes of AWG 32 per 1.5 mm hole will not fit. Use a larger core (BN-73-302 = 2873000302, 3.8 mm holes) with the turns recomputed from a measured AL |
| D: BN-43-202 (2843000202), 6:18 | ~104 µH | −22.5 / −3.3 / +1.2 | −9.7 / −1.7 / +1.3 | Yes; 43 material has lower loss above 10 MHz |
| E: BN-43-7051 (Amidon designation; confirm the Fair-Rite number), 5:15 | ~125 µH | −21.0 / −2.5 / +1.4 | −8.3 / −0.8 / +1.5 | Yes; large holes, easy to wind |

The Lp values use typical AL figures (about 8.5 µH/turn² for BN-73-202, 2.9 for BN-43-202, 5 for BN-43-7051). **Fair-Rite does not specify AL for 73 and 43 material**, and core loss is not frequency-modelled. Every candidate's Lp and its 30–50 MHz behaviour must be measured.

**Recommendation:**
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
| Startup / shutdown | The logic holds K707 released until \|VM\| > 20.7 V and releases it below 19.8 V while the −12 V rail is still up (section 16) | Same |

- **The −12 V rail needs no pass transistor:** about 0.13 A at worst, and dissipation is split between R605 and U602.
- **An external pass transistor for U601 is not justified:** 3.4 W is within a chassis-mounted TO-220's capability.
- **The pre-regulator Q601 is justified:** without it, a 28 VAC build would exceed the LM337's 40 V input–output limit during an output short at high mains.
- **Open items:** the low-mains headroom of the reference build; transformer regulation for the 24 VAC build.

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

## 18. PCB: four-layer floorplan, placement and routing (questions 7, 8)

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


## 19. Review status (fabrication NOT authorised)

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
