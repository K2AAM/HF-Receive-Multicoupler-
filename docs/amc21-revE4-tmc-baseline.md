# AMC-21 clone, revision E.4: TMC AMC-21C baseline design record

Status: **schematic stage 1 complete (ERC clean in KiCad 9); PCB not yet laid out; NOT authorised for fabrication.** Fabrication waits for the electrical, thermal, mechanical, ERC, DRC and stability reviews listed in section 10.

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

## 10. Reviews required before fabrication

1. Stage-2 schematic complete; ERC clean.
2. 4-layer layout; DRC clean in KiCad 9; board-to-schematic check; no unresolved violations.
3. Stability review with routed parasitics. A Q1 damping configuration must pass all model cases, with measurement steps defined.
4. Thermal review: clamp bar, regulator dissipation (LM337 up to about 5 W at 28 VAC in), enclosure.
5. Mechanical review: bar, BNC pitch, panel, fences, transformer.
6. Protection revalidation of the stage-2 front end on the negative-rail logic.
7. BOM sourcing check (genuine 2N5160 and 2N3866; 1N456A or a documented substitute).
8. Commissioning and characterization procedure, including test-equipment protection, DC blocks, attenuators and stated measurement uncertainty.
