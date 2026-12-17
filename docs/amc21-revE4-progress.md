# AMC-21 clone, revision E.4: progress record

Status: **engineering in progress, nothing here is a release.** No board should be ordered from this branch. Rev E.3 is preserved unchanged on branch `amc21-revE3` (commit 98cc535) as an unverified experimental fallback.

Every figure below is a **simulation prediction** (ngspice 42) unless it is explicitly marked as coming from a data sheet or the TMC manual. Nothing has been measured.

## 1. Why E.3 was reclassified

E.3's linearity, noise figure and isolation predictions were made with a Philips-era PXT2222A parameter set: RB 1 Ω, VAF 81 V, TF 294 ps. Nexperia publishes its own model for the part (extraction week 25/2014), and that model behaves very differently in the E.3 circuit:

| E.3 circuit, same netlist | IIP3 7 / 28 MHz | IIP2 7 MHz | NF | Output-output isolation | S22 |
| --- | --- | --- | --- | --- | --- |
| Philips set (original E.3 prediction, kept as history) | +37.9 / +30.2 dBm | +60 dBm | 12.1–13.7 dB | 51 dB | −16.9 dB |
| Nexperia model | **+30.2 / +20.3 dBm** | **+37 dBm** | 14.8–17.3 dB | 39 dB | −11.5 dB |

Under the maker's model, E.3 misses the E.4 worst-case IIP3 (≥ +30 dBm at 28 MHz), IIP2 (≥ +60 dBm), the isolation minimum (40 dB) and output return loss (20 dB). Nobody knows yet which model the real part follows, so E.3 is now classified as an **unverified experimental fallback, not a confirmed high-linearity design.** From here on, every comparison table carries the Nexperia-model figures alongside the original ones.

Band-edge stability (nine-jack screen, 20–250 MHz) still passes for E.3's 220 Ω stoppers under every model case. With 100 Ω stoppers it fails under several cases. E.3's stability conclusion is therefore not overturned by the model change. The full Nexperia stability rerun (pole analysis, Monte Carlo, transients) is queued.

## 2. Model audit (PXT2222A) against the data sheet

The audit script is `sim/amc21/audit_e4.py`. Both models use the same SOT-89 package parasitics.

| Quantity | Philips set | Nexperia model | Data sheet (2026-10-20 revision) |
| --- | --- | --- | --- |
| fT, 20 mA / 10 V | 364 MHz | 333 MHz | ≥ 300 MHz |
| Cc at 10 V | 3.28 pF | 3.85 pF | ≤ 8 pF |
| Ce at 0.5 V | 21.3 pF | **29.2 pF** | ≤ 25 pF; the Nexperia model exceeds the limit |
| hFE | ~275 | ~250 | typical curve ~215 |
| Early voltage | 80 V | 43 V | Fig. 6 suggests ~40 V; may include self-heating |
| rbb' at the operating point | 1 Ω | ~95–108 Ω | not specified |
| NF at 200 µA, 2 kΩ, 1 MHz | 3.19 dB | 3.35 dB | ≤ 4 dB; this test cannot tell the two rb values apart |

Neither model is validated for RF intermodulation or noise. The data sheet cannot settle the question, because it has no rbb', IM or high-frequency noise data. Parameter-exchange runs show that base resistance and Early voltage account for most of the gap, with transit time a smaller contributor:

- Nexperia model with RB fixed at 6.2 Ω: IIP3 +32.0 / +24.1 dBm.
- Nexperia model with TF × 0.7: IIP3 +31.4 / +22.4 dBm.

The four-way driver/port substitution is running now (`reve4.py swap`) and will apportion the loss between the driver and the output followers.

## 3. Frequency-selective damping

Series RLC traps and RL networks in the port-stopper position pass the band-edge stability screen, but they do not rescue the device:

- They raise the 30 MHz gain by 0.2–1.5 dB and degrade flatness and S22.
- With the Philips set they recover only about 1–2 dB of noise figure. With the Nexperia model every candidate stays poor.

Ferrite damping based on Fair-Rite measured impedance data (for example 2743007112: R 137 Ω and X 52 Ω at 60 MHz) is still to be run through the stability screen. The ferrite is modelled as a fitted R–L ladder, not as an ideal inductor.

**Conclusion so far:** damping cannot fix a PXT2222A device limitation. It remains a stability tool.

## 4. The original TMC AMC-21C as an engineering control

### 4.1 Reconstruction

The circuit was reconstructed from the service manual, Fig. 7.2 (preamp A10735-6) and Fig. 7.4 (output module AX10055, 50 Ω). The code is `sim/tmc/tmc.py` and the models are in `sim/tmc/tmc_models.lib`.

- **Supply:** −27 V, with the NPN collectors at ground.
- **Preamp:**
  - T1 feeds a 2N5160 PNP follower (Q1).
  - Q1 drives a complementary push-pull pair: 2N5160 (Q2) and 2N3866 (Q3), with 7.5 Ω emitter resistors.
  - The pair is biased by a 1N456A diode and the R6 500 Ω potentiometer.
- **Output modules:** each output is a 2N3866 emitter follower:
  - 100 Ω base stopper.
  - Emitter load of 220 Ω 1 W in series with a 220 µH choke to −27 V.
  - 47 Ω series output resistor.
- **Inferred:** T1 turns ratio 1:3, from R1 510 Ω and the stated 8 dB preamp voltage gain.
- **Assumed:** T1 magnetising inductance 300 µH, leakage 50 nH, choke self-capacitance 2 pF, and R6 set to 250 Ω (the manual gives no standing-current spec).

Reconstructed operating point: Q1 19 mA, push-pull quiescent current 39 mA, each output follower 62 mA at Vce ≈ 13.4 V (0.83 W). Total supply is 585 mA (15.8 W) for 8 outputs, or 1.10 A (29.8 W) for 16.

| TMC reconstruction (8 outputs) | Gain 0.1 / 7 / 30 MHz | Flatness | S11 / S22 | Isolation | NF | IIP3 7 / 28 MHz | IIP2 7 / 28 MHz |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Manual's specification | +2 dB nom., ±1 dB | – | VSWR < 1.8 / < 1.2 | > 40 dB | < 7, nom. 5 dB | IM3 > 65 dB down | IM2 > 60 dB down at 0.4 V |
| Reconstruction, library 2N3866 set | +2.14 / +2.58 / +2.77 | 0.20 dB | −15.0 / −15.7 dB | 54 dB | 9.3–9.9 dB | +45.3 / +39.2 | +72 / +53 |
| 2N3866 at data-sheet typical fT/Cob (800 MHz, ~2.8 pF) | +2.14 / +2.58 / +2.84 | 0.27 | −15.1 / −15.7 | 51 dB | 9.3–9.9 | **+43.7 / +37.0** | +59 / +47 |
| 2N3866 at data-sheet limits (500 MHz, 3.5 pF) | +2.13 / +2.58 / +2.86 | 0.30 | −15.2 / −15.7 | 48 dB | 9.3–10.1 | +42.3 / +35.5 | +54 / +43 |

Gain, VSWR, isolation and power agree with the manual. Two points do not:

- **Noise figure.** The reconstruction predicts 9.3–9.9 dB against the manual's nominal 5 dB. Section 7.4 breaks this down; the discrepancy is only partly explained and is reported, not adjusted away.
- **IIP2 at 28 MHz.** The reconstruction gives +43 to +53 dBm. The manual's IM2 figure is stated only for a 0.4 V input, and the frequency is not given, so a direct comparison is uncertain.

The 2N3866 parameter set found in the KiCad-Spice-Library is unattributed and faster than the data sheet (fT ~1.3–1.45 GHz, Cob 1.1 pF). The "typical" and "limits" rows scale TF and CJC to the Central/Microsemi data-sheet values. Central's own `2N3866.LIB` could not be downloaded from this workspace.

### 4.2 What actually gives the TMC its strong-signal performance

The same reconstruction was rerun with the transistors and supply changed one at a time:

| Variant of the TMC circuit | Output follower current / Vce | IIP3 7 / 28 MHz | IIP2 7 / 28 MHz | NF | Isolation |
| --- | --- | --- | --- | --- | --- |
| Original, 27 V, 2N3866 typical | 62 mA / 13.4 V | +43.7 / +37.0 | +59 / +47 | 9.3–9.9 | 51 dB |
| 27 V, PXT2222A outputs, Philips set | 66 mA | +44.7 / +38.1 | +68 / +51 | 8.4–9.4 | 48 dB |
| 27 V, PXT2222A outputs, **Nexperia model** | 66 mA | **+35.9 / +30.6** | +54 / +46 | 9.7–11.4 | 47 dB |
| 15 V supply, library 2N3866 | 33 mA | +32.7 / +29.9 | +56 / +45 | 8.5–8.9 | 54 dB |
| 15 V supply, 2N3866 typical | 33 mA | +32.3 / +27.2 | +60 / +41 | 8.5–8.9 | 50 dB |
| 15 V supply, PXT2222A outputs, Nexperia model | 35 mA | +28.3 / +24.0 | +44 / +33 | 9.1–10.7 | 44 dB |

The 15 V rows keep TMC's resistor values unchanged, so the push-pull quiescent current also collapses (to 5 mA). Those rows show the direction of the effect, not an optimised low-voltage design.

**Findings (simulation), corrected later the same evening (see section 7.2):**

1. ~~Supply voltage and standing current are the main reasons for the TMC's linearity.~~ **Withdrawn.** The 15 V rows kept the TMC's resistor values, which starved the *driver* (push-pull 5 mA, Q1 9 mA). With the bias re-optimised at each voltage (section 7.2), dropping from 27 V to 15 V costs only about 2–3 dB of IIP3, and the output-follower current above 45 mA buys almost nothing.
2. The transistor matters. Under the pessimistic Nexperia model, PXT2222A followers at TMC bias lose about 8 dB of IIP3 against the 2N3866 but still reach +30.6 dBm at 28 MHz.
3. The 2N3866 is also less sensitive to model uncertainty. It is an RF-characterised device (fT 500–800 MHz minimum at 50 mA, Cob ≤ 3–3.5 pF, specified power gain at 400 MHz). The PXT2222A's predictions swing by 8–10 dB depending on whose model is believed.
4. Cost of the TMC approach: 0.5–0.8 W per output device and ~0.45–0.6 A total. The thermal design is in section 7.5.

### 4.3 Availability (as found 2026-12-15; to be rechecked before any order)

| Device | Status | Sources seen |
| --- | --- | --- |
| 2N3866 | Central: end of life (PDN01114, 2019, stock only) | Microchip listed Active on an aggregator. Digitron (with "-HR" hi-rel option, RFQ). Surplus and eBay lots (unverified provenance). |
| 2N3866A | Mil-qualified production continues | Semicoa JAN/JANTX/JANTXV/JANS at ~$56–151, MOQ 250–500, 26–111 weeks. Newark 2N3866A ~$2.93 at 100. Quest JANTXV ~$9–16, 436 pcs. |
| 2N5160 (PNP) | Central CM5160 obsolete | Brokers only (aeri ~8k pcs, NJ Semi listed Active) |
| PXT2222A / DXT2222A | Active, multi-source | DXT2222A pinout not yet verified as drop-in |
| Modern RF candidates (BFU590Q, BFR183, BFP183W, BFR93A, 2N5109) | EOL / obsolete | – |
| onsemi CPH6001A / CPH6003A | Active, 52-week lead | GHz parts with the BFQ19S-type stability risk; models not obtainable from this workspace |

The PNP 2N5160 is the weakest link for sourcing. The E.4 driver does not need a PNP unless the complementary push-pull preamp is adopted.

## 5–6. Work list (moved)

The work list is now section 8.

## 7. E.4 candidates built on the TMC RF architecture (2026-12-15, evening)

The faithful reconstruction stays in `sim/tmc/tmc.py`. The candidates are generated by `sim/tmc/tmc2.py`, which recomputes every bias resistor for the requested supply, currents and voltages and then checks the operating point by simulation. Stability and noise breakdowns are in `sim/tmc/tmc3.py`. Unless stated otherwise:

- the 2N3866 is the library set scaled to the data sheet's **typical** fT and Cob;
- the 2N5160 is the library set (no maker model yet);
- the output is 8 ports;
- no routed-board parasitics are included, only TO-39 leads and 20 nH of bus wiring.

All figures are simulation predictions.

### 7.1 Driver topology at equal supply and equal currents

At 24 V, every row uses the same output stage: 2N3866 followers at 62 mA, Vce 11.6 V. Only the driver changes.

| Driver | Driver standing current | IIP3 7 / 28 MHz | IIP2 7 / 28 MHz | NF 1 / 7 / 30 MHz | Isolation | S11 | Flatness 1–30 MHz |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TMC push-pull (2N5160/2N3866) behind the 2N5160 follower | Iq 39 mA | +43.4 / +36.1 | +58 / +46 | 9.4 / 9.5 / 10.1 | 51 dB | −14.7 dB | 0.27 dB |
| same | Iq 60 mA | +43.4 / +36.1 | +58 / +45 | 9.4 / 9.5 / 10.1 | 51 | −14.7 | 0.29 |
| Class-A 2N3866 follower behind the 2N5160 follower | 39 mA | +42.8 / +35.9 | +56 / +45 | 9.7 / 9.7 / 10.3 | 48 | −14.9 | 0.08 |
| same | 58 mA (= push-pull Iq 39 + Q1 19 mA) | +43.1 / +36.4 | +56 / +44 | 9.7 / 9.7 / 10.3 | 48 | −14.9 | 0.09 |
| Class-A 2N3866 follower straight from T1, no PNP buffer (our E.3 driver topology, transplanted) | 39 mA | +41.2 / +34.0 | +48 / +34 | 11.1 / 10.7 / 11.4 | 44 | −11.3 | 0.66 |
| same | 77 mA (= whole TMC driver current) | +41.4 / +35.1 | +47 / +33 | 12.6 / 12.3 / 13.0 | 43 | −10.8 | 0.66 |

The 18 V runs show the same pattern. The "Ise 79" label in `results_tmc2_topo.json` is a labelling error: that case actually ran at 58 mA, as shown here.

**Findings:**

- **The complementary push-pull itself is worth little.** Against a class-A follower at the same current it gains 0.3–0.6 dB of IIP3, about 2 dB of IIP2 at 7 MHz, 3 dB of isolation and 0.3 dB of NF, but is less flat.
- **The push-pull quiescent current does not matter** between 39 and 60 mA.
- **The input PNP buffer (Q1) is the stage that matters.** Without it, T1 drives the follower's nonlinear input directly. That costs about 2 dB of IIP3, 10–12 dB of IIP2, 7 dB of isolation and 1.5–3 dB of NF, and S11 falls to −11 dB.

### 7.2 Supply voltage with bias optimised at each voltage

These runs use the TMC driver throughout (Q1 19 mA, push-pull Iq 39 mA). For each output-follower current, the follower's Vce is set either to half the supply or to the supply less 4 V; the emitter resistor takes the rest.

| Supply | Io 45 mA, Vce ½·V: IIP3 / IIP2 7,28 MHz / P per device | Io 45 mA, Vce V−4 | Io 62 mA, Vce ½·V | Io 62 mA, Vce V−4 |
| --- | --- | --- | --- | --- |
| 15 V | +40.5/+33.7, +61/+44, 0.33 W | +41.5/+34.5, +69/+44, 0.49 W | +40.9/+33.8, +59/+44, 0.45 W | +42.0/+34.5, +68/+45, 0.67 W |
| 18 V | +41.3/+34.7, +60/+45, 0.40 W | +42.6/+35.6, +70/+46, 0.62 W | +41.9/+34.8, +58/+44, 0.54 W | +43.3/+35.6, +69/+47, 0.86 W |
| 20 V | +41.8/+35.2, +60/+46, 0.44 W | +43.3/+36.3, +70/+47, 0.71 W | +42.5/+35.3, +58/+45, 0.60 W | +44.0/+36.2, +70/+48, 0.98 W |
| 24 V | +42.5/+36.0, +60/+47, 0.53 W | +44.3/+37.3, +71/+49, 0.89 W | +43.4/+36.1, +58/+46, 0.72 W | +45.3/+37.0, +74/+50, 1.22 W |
| 27 V | +43.0/+36.6, +61/+48, 0.59 W | +44.9/+37.9, +71/+50, 1.02 W | +44.0/+36.6, +59/+47, 0.81 W | +46.1/+37.5, +77/+51, 1.41 W |

Other figures from the same runs:

- **Supply current:** about 450 mA at Io 45, 588 mA at Io 62 and 692 mA at Io 75.
- **Io 75 mA** adds less than 0.3 dB and costs 0.1 A, so it is not worth it.
- **NF:** 9.0–9.4 dB at Io 45, 9.4–9.7 dB at Io 62, 9.6–10.0 dB at Io 75. Base-current noise rises with Io.
- **Isolation:** 50–56 dB. **S11:** −13.3 dB at 15 V to −15.1 dB at 27 V. **S22:** −15.7 dB throughout.

**Findings:**

- With the bias optimised, 15 V against 27 V costs about 2.5–3 dB of IIP3 at 7 MHz and 3 dB at 28 MHz. That is much less than the 11 dB the unoptimised 15 V run in section 4.2 suggested.
- Vce matters more than current. Raising Vce from half the supply to V − 4 adds about 1–2 dB of IIP3 and about 10 dB of IIP2 at 7 MHz, but it raises device dissipation by 50–70 %.
- **IIP2 at 28 MHz is +44 to +51 dBm in every case.** That fails the ≥ +60 dBm objective. The cause has not been found; candidates are the T1 model, Cob nonlinearity and the 2N5160 model. This is an open item.

### 7.3 Stability: the reconstructed TMC circuit fails the nine-jack screen

The screen is the same as E.3's: scaled norm of the 9-port S-matrix, 20–250 MHz; it is extended to 400–600 MHz where noted.

**The reconstruction (no Q1 base stopper) fails.** Its antenna-jack |S11| reaches 1.13–1.19 near 110–130 MHz, and the scaled norm is 1.08–1.36 across the model cases. The 2N5160 follower Q1 presents negative input resistance there. The output jacks reach only 0.19–0.31.

A real antenna, or the E.4 input filters (whose stopbands reflect almost totally), could therefore make the original circuit oscillate in the VHF range. The TMC sold units with this circuit, but its own front end and layout are not modelled here.

| Fix tried (24 V unless noted) | Typical | Limits | Fast | 2N5160 set B | In-band cost |
| --- | --- | --- | --- | --- | --- |
| Q1 base stopper 22 / 47 / 100 Ω | 1.18 / 1.14 / 1.05 | 1.30 / 1.25 / 1.15 | 1.05 / 1.02 / **0.96** | 1.07 / 1.05 / 1.00 | – |
| Q1 stopper 150 Ω | **0.97** | 1.06 | – | **0.96** | – |
| **Q1 stopper 220 Ω** (18, 24, 27 V; to 600 MHz) | **0.96** | **0.97** worst | **0.96** | **0.96** | **NF +2.6 dB** (9.4 → 12.0 dB; 13.0–13.2 at 30 MHz), IIP3 −0.6 to −0.9 dB |
| 220 Ω in parallel with 150 / 330 nH (frequency-selective) | 1.40 / 1.23 | 1.66 / 1.53 | 1.11 / 0.99 | 1.12 / 0.99 | Worse: the inductive source drives the negative resistance |
| Q1 100 Ω + 100 Ω/10 pF shunt at the base | 0.97 | 1.00 | – | 0.98 | Marginal |
| Q1 47 Ω + R-C snubber 47 Ω/47 pF at the Q1 emitter | 0.97 | 0.97 | 0.99 | 0.99 | Rejected: +4 dB gain peak at 39 MHz, IIP3 at 28 MHz falls to +19.8 dBm, S11 −9.9 dB |
| Constant-resistance input diplexer, 100 MHz, + Q1 47 Ω | 0.86 | 0.78 | 1.06 | 1.49 | Rejected: model-dependent; the low-pass arm resonates with T1/Q1 near 190 MHz |

Table values are the scaled norm; below 1 is a pass, and passes are in bold.

**Result:** the only fix found that passes every model case is a 220 Ω Q1 base stopper, and it costs about 2.6 dB of noise figure. That puts NF at the E.4 maximum (12 dB) and over it at 30 MHz. Better damping will have to be found by measurement on the characterization board (section 7.9). The diplexer, snubber and frequency-selective results are kept as negative results.

### 7.4 Why the reconstruction's noise figure is ~9.4 dB, not the manual's 5 dB

ngspice's per-device noise contributions were broken down at 7 MHz for the 27 V reconstruction, with the measured output's load treated as noiseless (the IEEE definition):

| Contributor | Share of output noise |
| --- | --- |
| Measured output follower 2N3866 (mostly base-current shot noise through the 100 Ω stopper) | 27 % |
| Q1 2N5160 input follower (mostly base-current shot noise) | 26 % |
| Input termination R1 510 Ω and Q1 bias divider | 13 % |
| Follower's 100 Ω stopper and bias divider (thermal) | 13 % |
| Source (the reference) | 12 % |
| 47 Ω output resistor and emitter load | 7 % |
| Push-pull driver | 2 % |

| Experiment (NF at 7 MHz, load noiseless unless stated) | NF |
| --- | --- |
| Baseline | 9.13 dB |
| Measurement convention: load noise included (as in every other table) | 9.42 dB (+0.3) |
| T1 1:2 / 1:2.5 / 1:4 (changes gain too) | 8.57 / 8.70 / 10.36 dB |
| Library (fast) 2N3866 / 2N5160 set B | 9.13 / 8.55 dB |
| hFE doubled in every transistor | 8.09 dB |
| Output stoppers 47 Ω / 10 Ω (10 Ω as a noise experiment only) | 7.88 / 7.17 dB |
| Q1 at 40 mA instead of 19 mA | 10.08 dB |
| Preamplifier alone (noise at its output bus) | 6.43 dB |

**Conclusion:** no single explanation reproduces 5 dB.

- **Measurement convention** (load noise, the 290 K reference) is worth at most about 0.5 dB.
- **Transformer ratio** is worth about 0.5 dB in the favourable direction.
- **The largest levers are the transistors' current gain** (the base-current shot noise in Q1 and in each follower) **and the 100 Ω output stoppers.** Real parts with higher hFE than the models would close about 1 dB.
- **The termination resistor sets a floor.** R1 contributes about as much noise as the source, as any resistively terminated input does, so the topology is above about 3 dB before any transistor noise.
- **The preamplifier alone** reaches 6.4 dB. The manual's 5 dB "nominal" may refer to a different measurement point or definition. That cannot be checked from the manual.

The reconstruction is not adjusted to match. Measure on the characterization board.

### 7.5 Thermal, heatsinks, bias drift and the regulator

**Device data used:** 2N3866 and 2N5160 TO-39 parts are rated 1 W in free air at 25 °C and 5 W at a case temperature of 25 °C, with Tj max 200 °C (data sheets). That gives about 175 K/W junction to air and 35 K/W junction to case.

**Key point:** in this topology the NPN collectors, and therefore the **2N3866 cases**, sit at ground. The eight output devices (and Q3) can be clamped into one drilled aluminium bar bolted to the chassis wall **without insulators**. The grounded cans also act as shields. Q1 and Q2 (2N5160) have their cases at the negative rail and need insulated push-on fins.

Assumptions for the table:

- Internal air 45 °C.
- Push-on fin: 45 K/W, typical of TO-5/TO-39 star fins, plus 1 K/W of contact resistance.
- Clamp bar: 2 K/W case to bar; the bar sits at 30 °C plus 2 K/W times the total power of the eight devices.

| Configuration | Per-device dissipation | Tj, bare | Tj, push-on fin | Tj, clamp bar | Emitter resistor dissipation | Supply power |
| --- | --- | --- | --- | --- | --- | --- |
| 27 V, Io 62 (TMC) | 0.81 W | 187 °C | 111 °C | ~73 °C | 0.95 W (the TMC's 1 W part is at its limit) | 15.9 W |
| 24 V, Io 62, Vce 11.6 | 0.72 W | 171 °C | 103 °C | ~68 °C | 0.77 W | 14.1 W |
| 24 V, Io 45, Vce 11.7 | 0.53 W | 137 °C | 88 °C | ~58 °C | 0.55 W | 10.9 W |
| 18 V, Io 45, Vce 13.8 | 0.62 W | 154 °C | 95 °C | ~63 °C | 0.18 W | 8.1 W |

- **Heatsinking.** Only the clamp bar meets the < 100 °C target with margin at 62 mA. The push-pull pair at 24 V dissipates about 0.45 W per device and Q1 about 0.36 W; push-on fins on all three are adequate. Emitter resistors should be 2–3 W parts.
- **Ventilation.** A closed enclosure would rise roughly 15–20 K at 11–16 W. With the clamp bar on the wall most of the heat leaves through the wall; vent slots are still advised.
- **Spacing.** At least one can diameter between the cans, with the bar carrying the heat. The followers sit in pairs, as in the TMC modules.
- **Bias drift (uniform-temperature DC sweep, 0–100 °C; not an electro-thermal simulation):**
  - Output-follower current changes by +3 % (Vce = ½·V) to +6 % (V − 4 split).
  - Push-pull Iq goes from 36.5 to 45.5 mA, which has no RF consequence (section 7.1).
  - No runaway trend was seen.
  - Recommendation: replace the R6 trimmer with a fixed resistor so that no adjustment is needed, as in the TMC, and mount CR1 against Q2/Q3.
- **Regulator (linear only, per the standing rule):** a 24 V negative rail drawing 0.45–0.6 A from an external 28–30 V linear supply dissipates about 2–4 W in the pass transistor, which mounts on the chassis.
  - **Polarity convention:** as in the TMC, the board ground is the supply's positive terminal. The external supply must therefore have a floating output, and the power-entry design must prevent a grounded-negative supply from shorting the rail.
  - An on-board mains transformer is possible but is not recommended near the RF section.

### 7.6 Candidate 4: E.3 driver with 2N3866 port followers

These runs use the full E.3 netlist (`reve4.py c4`), with the port followers changed to 2N3866 (typical corner) and the supply raised.

**Limitation:** the port current did not rise as intended. E.3's sink current is set by its emitter resistors, not by the parameter that was changed, so every run below is at 33–36 mA. The higher-current runs are still to do.

| Case | Model for the PXT2222A driver | Gain 7 / 30 MHz | NF | IIP3 7 / 28 MHz | Isolation | S22 |
| --- | --- | --- | --- | --- | --- | --- |
| E.3 as built (control) | Philips / Nexperia | −1.25 / −1.20 | 12.1–13.7 / 14.8–17.3 dB | +37.9/+30.2 · +30.2/+20.3 | 51 / 39 dB | 16.9 / 11.5 dB |
| 2N3866 ports, 12 V | Philips / Nexperia | −1.40 / −1.31 | 13.6–14.2 / 14.8–15.9 | +38.7/+32.3 · +35.7/+24.9 | 56 / 45 | 22.1 / 21.8 |
| 2N3866 ports, 18 V | Philips / Nexperia | −1.37 / −1.32 | 13.8–14.3 / 14.9–16.1 | +40.5/+34.7 · +38.6/+29.1 | 56 / 47 | 22.4 / 22.2 |
| 2N3866 ports, 24 V | Nexperia (the Philips two-tone run failed to converge, so there is no result) | −1.35 / −0.72 | 15.1–16.3 | +40.6/+31.9 | 48 | 22.5 |

**Findings:**

- 2N3866 ports fix E.3's output return loss and improve its isolation.
- E.3's noise figure (13.6–16 dB) and insertion loss (−1.3 dB) remain far outside the objectives.
- Under the Nexperia model, the PXT2222A driver still limits the 28 MHz IIP3.

Candidate 4 is inferior to the TMC-architecture candidates.

### 7.7 Candidate 5: modern functional equivalents

No modern part with a demonstrable advantage was found:

- The RF-characterised small-signal NPNs found (BFU590Q, BFR183, BFP183W, BFR93A, 2N5109) are end-of-life.
- The active onsemi GHz parts (CPH6001A/6003A) bring the BFQ19S-type stability risk and have no models obtainable from this workspace.
- The PXT2222A's behaviour is model-dependent (section 1).

Following the instruction not to modernise for its own sake, the RF devices stay 2N5160/2N3866 unless measurement shows otherwise.

### 7.8 Keeping the TMC RF core, modernising around it

These are proposals, not yet designed or simulated together:

- **Antenna selection:** E.3's A/B relay ahead of T1.
- **Input filtering:** E.3's pad, AM reject, high-pass and 50 MHz low-pass ahead of T1. Their stopbands reflect almost totally, which is exactly why the Q1 stability fix (section 7.3) is mandatory.
- **Overload protection:** E.3's clamp, TL431 reference and auto/latched modes, referenced to the negative rail. *(Corrected: the comparators are TI TLV1702, not LM339 — the LM339 input range does not reach its V+ = GND; baseline doc section 6.)*
- **Transmitter mute and bypass:** as E.3. The unit is still not a T/R switch and must not see transmitter output.
- **Power management:** fuse, reverse-polarity protection, power-entry filter with common-mode choke, UVLO with RF mute, soft start, and a linear regulator on the chassis.
- **LED indicators:** power, overload, mute and bypass.
- **PCB construction:** one board, 2 oz copper, solid ground plane, the eight 2N3866s in the grounded clamp bar, optional fences between output pairs, as in the TMC's module partitioning.
- **Serviceability:**
  - No bias adjustment.
  - A test point across each emitter resistor, so the current can be read with the HP 34401A.
  - Stage test points at Q1, the bus and each emitter.
  - No transistor sockets, because of the lead inductance they add.

### 7.9 Characterization PCB (revised plan; superseded 2026-12-16, see section 10)

The board is small and cheap, built on a −24 V bench supply (the rail and its polarity are labelled on the board).

**Stage A:** T1 → 2N5160 follower → TMC push-pull (2N5160/2N3866), as candidate C2.
- Damping footprints at the Q1 base: a series stopper (0–220 Ω), a shunt R-C to ground, and a ferrite-bead position.
- Optional stoppers at the push-pull bases.

**Stage B:** one 2N3866 output follower, TMC style.
- Stopper footprint (47–220 Ω).
- Emitter resistor plus 220 µH choke.
- A second follower position with a SOT-89 footprint for the PXT2222A comparison.

| What to measure | Instrument | What it decides |
| --- | --- | --- |
| Input reflection 50–300 MHz: is \|S11\| above 0 dB? | S4401A VNA | The stability fix and the stopper value. This is the key test, and directly measurable. |
| Gain, flatness, S22 | S4401A VNA | Flatness and output-match objectives |
| IM2 and IM3, two tones at 7 and 28 MHz | R&S SMG + HP 8601A through a hybrid combiner, TinySA Ultra with attenuators | Linearity. IM2 has the larger margin; an IIP3 above +40 dBm is near the TinySA's floor, so those results are bounds, not values. |
| Bias currents and temperature drift | HP 34401A across the emitter resistors | Bias and thermal |
| Oscillation search with reactive loads (open and shorted coax stubs) | Tek 2465A and TinySA | Stability under worst-case terminations |
| Noise figure | Only roughly, with a noise source and the TinySA | Treat as indicative only |

### 7.10 Where the best TMC-architecture candidate stands against the E.4 objectives

The candidate: 24 V, Io 45 mA, Vce ½·V, Q1 stopper 220 Ω, 2N3866 at typical.

| Objective | Target | Prediction | Status |
| --- | --- | --- | --- |
| Gain | 0 to +2 dB | +2.4 / +2.8 dB (7 / 30 MHz) | Slightly high (T1 ratio could trim it) |
| Flatness | ≤ 0.25 dB | 0.35 dB (1–30 MHz); 0.84 dB (0.1–30 MHz, set by the assumed T1 inductance) | Not met |
| NF | ≤ 10 preferred, ≤ 12 maximum | 11.9 / 11.9 / 13.0 dB | Not met at 30 MHz |
| IIP3 | ≥ +38 / +35 preferred | +42.1 / +35.2 dBm; at the 2N3866 limits +40.9 / +33.7 | Met at typical |
| IIP2 | ≥ +60 | +67 (7 MHz) / +41 (28 MHz) | Not met at 28 MHz |
| Isolation | ≥ 50 preferred | 52 / 54 dB | Met |
| S11 / S22 | ≥ 15 / ≥ 20 dB | 14.4 / 15.7 dB | Not met |
| Current | ≤ 400 preferred (600–700 acceptable) | 453 mA | Acceptable |
| Stability screen | < 1 | 0.96–0.97, all model cases, to 600 MHz (no layout parasitics) | Met in simulation |
| P1dB, ≥ 500 Monte Carlo runs, transients, protection | – | Not yet run | – |

**Status:** the TMC architecture clearly beats E.3 on linearity, isolation and model robustness, but no candidate yet meets every objective. The remaining gaps are NF (driven by the stability fix), 28 MHz IIP2, S22, S11 and flatness.

**E.4 classification at this point: NO-GO for the eight-port board.** The characterization board is the recommended next build.

## 8. Next steps

1. Characterization PCB (section 7.9): draw it, run ERC/DRC in KiCad 9, and build it.
2. Find a lower-noise stability fix by measurement; reconsider the input-transformer and Q1 design if needed.
3. Find the source of the low IIP2 at 28 MHz (T1 model, Cob nonlinearity, 2N5160 model).
4. Improve S22 (RO trim) and S11 (R1 and T1).
5. Rerun candidate 4 at the intended 45–62 mA (by changing the sink emitter resistors).
6. Obtain maker models (Central 2N3866.LIB, a 2N5160 model) and rerun the corners.
7. Run the four-way PXT2222A model swap and the Nexperia stability reruns (queued since earlier; not run this session).

## 10. Strategy change (2026-12-16): the TMC circuit becomes the E.4 baseline

The owner has decided that E.4 is built directly on the original TMC AMC-21C RF circuitry: one eight-output board that is both the characterization platform and the prototype. The separate characterization board (CB1; schematic drawn, ERC clean, never routed) is superseded.

The design record from here on is **`docs/amc21-revE4-tmc-baseline.md`**. It contains:
- the manual re-read, including the 12 Ω split distribution line and the input network that the first reconstruction missed;
- the deviation list;
- the stage-1 schematic (ERC clean in KiCad 9);
- the negative-rail audit;
- the PCB plan;
- Q1 stability and noise-figure status, including the new Q1 base R-C absorber result;
- the reviews required before fabrication.

Sections 1–8 here stay as the history of how E.4 got there.

## 9. Verification status

- **ERC:** first real run (KiCad 9.0.3) on the E.3 schematic gave 0 errors and 164 warnings. All warnings are library-table issues: symbol mismatches, a missing Q_NPN_ECB symbol and a missing relay footprint. None has been suppressed. They are to be resolved in E.4.
- **DRC:** not yet run in KiCad 9 for E.4.
- **Measurements:** none. Every figure in this document is a simulation prediction, or a data-sheet or manual value where so marked.

## 10. Prototype release candidate 2 (2026-12-16, owner's prototype-preparation brief)

- R112 = 220 Ω in both assemblies, corrected in every artifact (rc1's schematic / PCB value field / BOMs had a 0 Ω link).
- R115 / R116: OPT 22 Ω, REF 0 Ω links; 0 / 22 / 47 Ω kept as stability-matrix options.
- OPT flatness: 0.25 dB objective retained; 0.40 dB provisional prototype acceptance; REF 0.25 dB.
- Thermal acceptance on calculated junction temperature (measured P and case temperature; 60 °C/W when the maker's value is unknown).
- ERC 0 / 0; DRC with schematic parity 0 / 0 / 0; no routing change. Simulations re-run with the prototype population.
- Details, procedures and the shopping list: `amc21-revE4-prototype-rc2.md`. Nothing built or measured; fabrication not authorised.

## 11. rc2a accepted as the pre-construction baseline; pre-fabrication work (2026-12-16, 15:15 brief)

- Overload stress and Monte Carlo (stability and performance) with the rc2a OPT population: simulation only, details in
  `amc21-revE4-rc2a-fab-readiness.md`.
- Bear's old-style schematics: separate REF and OPT sets with rc2a values.
- Fabrication-readiness audit (13 items), fabrication specification (`amc21-revE4-pcb-fab-spec.md`), cost estimate, transistor
  quantities, open-bench mounting. No fabrication-blocking error; one BOM part-number error corrected (WIMA 0.1 µF); heatsink and
  clamp-bar fit items recorded for the owner. Nothing ordered or authorised.

## 12. rc2b final prototype preparation (2026-12-17 brief)

- Sleeve heatsinks selected (Boyd 311505B00000G), thermal model updated; lead-forming / clamp-bar drawing; body-dimension audit; bench
  grounding corrected (protective earth through instruments; floating supply).
- Stackup review: routed-track capacitance missing from the RF models; re-simulated OPT flatness 0.47–0.63 dB and an adverse-corner
  screen of about 1.0 with 22 Ω stoppers. Recorded for the owner; no design change. JLC04161H-3313 recommended.
- Review package with NOT RELEASED Gerber / Excellon / IPC-D-356; JLCPCB configuration sheet; shopping list in categories A–E with
  estimated costs (construction total about US$866). Archive `amc21-revE4-prototype-rc2b.zip`. Nothing ordered or authorised.

## 13. rc2c review corrections (2026-12-17, owner's brief 16:06, independent review of b29a753)

- Supply: L601 → Bourns 5800-330-RC (the SMCC was over its 0.5 A rating in REF); OPT R602 → 2.0 kΩ (−24.0 V was unreachable with
  2.2 kΩ); F601 RXEF250 on a corrected 10.16 mm footprint (copper change: moved between J601 and D603, AC1 / ACF on In2); C601 / C602 →
  ECA-1JHG222. ERC 0 / 0, DRC parity 0 / 0 / 0.
- RF: tapped-line model from the routed copper (`sim/tmc/tapped_rc2c.py`) reconciles with the review (22 Ω screens above 1; 47 Ω
  0.96); OPT R115 / R116 = 47 Ω initial. New simulation finding: the preamplifier output path (L106, LK3, O / O7 / POUT) adds about
  0.5–0.8 dB of rise toward 30 MHz; reported, not redesigned.
- Commissioning revision 4 (LK1, dummy loads, 100 Ω load only, VNA from 50 kHz, fault tests deferred). Archive
  `amc21-revE4-prototype-rc2c.zip`. Development stops pending physical characterisation.

## 14. rc2d final pre-fabrication audit (2026-12-17 evening, independent review of 9d1de33)

- Full-model screens with 47 Ω reproduced exactly (0.9607 / 0.9603 / 0.9618 / 0.9659); flatness uncertainty accepted by the owner, no
  RF copper redesign.
- L601 documented against Bourns' current 5800 data sheet (March 2016 PCN: 1.3 A, 2.0 A Isat, 90 mΩ); no part change.
- JLC04161H-3313 stackup written into the board file; Gerber job-file layer numbering corrected and checked against the Gerber headers;
  copper and drill data identical to rc2c. Readiness figures reconciled. Staged procurement plan (S1 2N5160 lot + T1 materials first).
