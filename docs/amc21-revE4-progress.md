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

- **Noise figure.** The reconstruction predicts 9.3–9.9 dB against the manual's nominal 5 dB. Possible causes are the inferred T1 ratio and the transistor noise models. This is unresolved and is reported as a discrepancy, not adjusted away.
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

**Findings (simulation):**

1. **Supply voltage and standing current are the main reasons for the TMC's linearity.** Moving from 27 V to 15 V with the same transistor costs about 11 dB of IIP3 at 7 MHz and 7–10 dB at 28 MHz. A 62 mA follower into its ~97 Ω AC load can swing about 6 V peak. E.3's 33 mA follower can swing about 3.2 V.
2. **The transistor matters second.** Under the pessimistic Nexperia model, PXT2222A followers at TMC bias lose about 8 dB of IIP3 against the 2N3866 but still reach +30.6 dBm at 28 MHz, meeting the E.4 worst-case floor. The 2N3866 meets the preferred IIP3 objectives at its data-sheet typical, and nearly so at its limits.
3. **The 2N3866 is also less sensitive to model uncertainty.** It is an RF-characterised device (fT 500–800 MHz minimum at 50 mA, Cob ≤ 3–3.5 pF, specified power gain at 400 MHz). The PXT2222A's predictions swing by 8–10 dB depending on whose model is believed.
4. **Cost of the TMC approach:** about 0.8 W per output device, a 27 V supply and ~16 W total for 8 outputs. That is well above the E.4 current objective (≤ 400 mA) unless the rail rises and the current per port is managed. The TO-39 package needs clip-on heatsinks at this dissipation; that thermal check is still to be done.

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

## 5. Work in progress / still to do

- Four-way PXT2222A model substitution, driver vs ports (running).
- Nexperia-model stability reruns of E.3: nine-jack screen, loop gain, k-μ, transients, Monte Carlo (queued).
- **E.4 candidate: 2N3866 followers in the E.4 architecture**, at raised bias and rail (for example 24 V), with TMC-style 100 Ω stoppers and emitter chokes. To be checked for stability, isolation, thermal and current budget.
- Complementary push-pull driver versus the E.3 dual follower.
- Ferrite damping with Fair-Rite data.
- Characterization PCB, small and cheap:
  - Stages: driver and one port follower.
  - DUT footprints: SOT-89 and TO-39.
  - Interchangeable stopper and damper parts.
  - Purpose: measure which model the real parts follow. The discriminating measurements are IM2 at 0 dBm tones (~25 dB difference between models), S21 at 30 MHz and S22.
- Measure first, then decide: the E.4 classification (GO / CONDITIONAL GO / NO-GO) and whether retaining E.3 is the better recommendation depend on this work.

## 6. Verification status

- **ERC:** first real run (KiCad 9.0.3) on the E.3 schematic gave 0 errors and 164 warnings. All warnings are library-table issues: symbol mismatches, a missing Q_NPN_ECB symbol and a missing relay footprint. None has been suppressed. They are to be resolved in E.4.
- **DRC:** not yet run in KiCad 9 for E.4.
- **Measurements:** none. Every figure in this document is a simulation prediction, or a data-sheet or manual value where so marked.
