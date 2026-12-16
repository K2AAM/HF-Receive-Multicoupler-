# AMC-21 rev E.4 — commissioning and characterization procedure (controlled engineering prototype)

Status 2026-12-16. **For a single controlled engineering prototype only, and only once the owner authorises building one (baseline doc
section 28). Nothing in this procedure has been carried out: every expected value below is a prediction from simulation or arithmetic, not a
measurement.** Where a step's result disagrees with the expectation, stop and record it; do not adjust parts to force agreement.

Assemblies: **REF** (faithful TMC, −27.0 V) and **OPT** (−24.0 V, 45 mA per follower, reverse-VBE clamps, 10 kHz couplings). The BOMs are
`hardware/amc21/BOM_amc21_e4_REF.csv`, `..._OPT.csv` and `..._options.csv`.

## 0. Equipment and protection of the test equipment

| Item | Used for | Protection rule |
| --- | --- | --- |
| Current-limited bench supply, 0–40 V, ≥ 1 A | Steps 2–4 (instead of the transformer) | Start at 100 mA limit. Remember the board's **positive** terminal is ground |
| Variac or a 108–132 V source (optional) | Step 1 transformer and step 4 mains-tolerance checks | Isolation transformer ahead of it; never ground the secondary |
| HP 34401A | DC voltages, currents through the LK links | Use the 3 A range only through LK2 / LK4–LK7; fused leads |
| Tek 2465A / 454 | Ripple, relay timing, oscillation search | ×10 probes, ground spring at RF test points; the RF rail is negative |
| VNA (S4401A class) | T1, stability (S11 to 300 MHz), S21 / S22 / isolation | **Never connect the VNA to a powered port without a DC block**: every RF port of the board can carry up to −27 V through a fault. Port power −20 dBm or lower for S-parameters into the amplifier |
| DC blocks (inner and outer, rated ≥ 50 V) | Every VNA and analyser connection | Fit before connecting; check with the ohmmeter |
| 20 dB and 10 dB 2 W attenuators | Analyser inputs; large-signal tests | Two in series ahead of the TinySA for IIP3 tests |
| R&S SMG ×2 (or SMG + second source), hybrid combiner, 6 dB pads on each source | IIP3 / IIP2 | Pads give the source isolation; check the generators' own IMD first (step 11) |
| TinySA | Spectrum checks only | Its own dynamic range limits IIP3 to about +30–35 dBm: see step 11 |
| 50 Ω terminations ×8 | Unused outputs during every RF measurement | All outputs terminated unless the step says otherwise |

## 1. Transformer and mains wiring (before the board is connected)

1. Measure the transformer's no-load secondary and its secondary at a resistive load equal to its rated current (28 V / 2 A = 14 Ω, 60 W
   rating). Regulation = (V_NL − V_FL) / V_FL. Record the mains voltage at the time.
2. Compare with `sim/tmc/psu_e4.py`: any regulation from 5 to 15 % is acceptable with Q601 fitted. Note the value on the commissioning sheet.
3. Check the primary fuse, the earth bond to the chassis, and that the secondary floats (no continuity to the chassis).

## 2. Supply section only (LK2, LK4–LK7 open; no relays energised; F601, F602 fitted)

1. Bench supply instead of the transformer, 30 V, 100 mA limit, + to GND. Expect PRE ≈ −28 V (Q601 follows the input minus about 2 V),
   VREG at the trim setting, VLOG −12.0 V.
2. Raise to 40 V: PRE must stop at −30.4 to −34.4 V (D608 + D610 tolerance). Record it.
3. Set RV601: −27.00 V (REF) or −24.00 V (OPT) at TP VREG.
4. Load VM with a 47 Ω 10 W resistor (about 0.57 A): VM must not move by more than 50 mV. Measure ripple at VM with the scope (expect < 2 mV p-p).
5. Short VM to GND through an ammeter for no more than 2 s: note the current (U601 limit; expect 0.3–1.5 A), then remove. **F602 is not
   expected to blow** — it is not the protection for this case (section 20). Check that U601 and Q601 recover.

## 3. Logic and relays (LK2, LK4–LK7 still open)

1. Power with 32 V. K705 and K706 should energise at once (URLY). K707 connects when |VM| passes about 21.7 V (simulated 0.12 s after a 150 ms ramp).
2. **Mute, ground closure:** short J10 MUTE to MRET. K707 must release; scope on KC7: expect the coil release to start within about 0.6 ms
   and the contacts to open within about 1 ms more (KEMET: release about 1 ms excluding bounce). Record the time from the closure to the
   contact opening (use a second relay pole or a continuity signal through the antenna path).
3. **Mute, positive voltage:** +5 V and +12 V into MUTE through 1 kΩ: same result expected. **Optocoupler option:** only if U803 is fitted.
4. **Overload:** inject a 7 MHz carrier at ANT A rising from −10 dBm with the amplifier stages still unpowered (LK2 open) — the clamp and
   detector work from the front end alone. Record the level at which K707 releases. In AUTO it should reconnect about 1.5 s after the carrier
   stops; repeated bursts closer than that keep it released. In LATCH it stays released until RESET.
5. **Brown-out:** lower the bench supply slowly. K707 must release at |VM| ≈ 20.9 V and reconnect at ≈ 21.7 V with no chatter; hold at
   21.3 V for 10 s and confirm it stays in whichever state it was.
6. **Power-off bypass:** with the board unpowered, ANT A should reach OUT 1 through K705 / K706 when JP702 is on 1–2 (VNA, DC block; expect a
   few tenths of a dB). With JP702 on 2–3 OUT 1 is isolated.

## 4. Preamplifier alone (LK1 open, LK2 fitted, LK3 open; J2 in, J3 out)

1. Q1 base stopper: **R112 = 220 Ω fitted (first power-up configuration)**, D102 per assembly.
2. Supply current through LK2 (ammeter): expect about 60 mA (19 mA Q101 + 39 mA push-pull + bias). Test points: E1 −6.5 V, E2 −13.6 V, E3 −12.4 V, O −13 V.
3. Set RV106 for 1.17 V between E3 and E2 (39 mA). Note the temperature; repeat after 30 minutes.
4. **Stability search (section 24):** scope (×10, ground spring) on O and on E1; spectrum analyser through 30 dB on J3. No output with J2
   terminated, then with J2 open, then shorted. Any spur that does not move with the input is an oscillation.
5. **S11 at J2, 50 kHz–300 MHz,** DC-blocked, −25 dBm port power. Section 24 gives the interpretation.
6. S21 J2 → J3 (J3 loaded by the VNA through a DC block): expect +2 to +3 dB, 100 kHz–30 MHz (REF) or 10 kHz–30 MHz (OPT).

## 5. T1

Wind, measure and record T1 before it goes on the board (section 23). Fit the candidate and repeat step 4.6.

## 6. Distribution line and the first pair (LK3 fitted, LK4 fitted; dummy load at pair 3)

1. Current through LK4: expect 124 mA (REF) or 90 mA (OPT). EO1/K1, EO2/K2: 13.6 V across R210/R211 (REF) → 62 mA each.
2. S21 ANT → OUT 1 and OUT 2, S22 at each output, isolation OUT 1 ↔ OUT 2. Compare with section 17 (simulated).
3. Repeat the stability search (4.4) at the outputs.

## 7. Four outputs (pairs 1 and 3), then eight

Fit the pairs in the order of section 12; repeat 6.1–6.3 for each new pair. With eight outputs remove every dummy load.

## 8. Full RF characterization (each assembly)

| Quantity | Method | Notes on accuracy |
| --- | --- | --- |
| Gain, flatness 10 kHz–50 MHz | VNA S21, DC blocks, others terminated | ±0.1 dB after a through calibration including the DC blocks |
| S11, S22 | VNA, one-port calibration at the cable end | De-embed nothing; report at the jack |
| Isolation (same pair, next pair, opposite half) | VNA S21 between outputs | Below about −60 dB the VNA's own crosstalk limits it; record its floor |
| Noise figure | Y-factor or a calibrated noise source into an analyser with a preamp | Expect 9–14 dB depending on the Q1 damping. The ±0.5–1 dB typical NF uncertainty of a hobby setup is large compared with the differences between damping options |
| IIP3 (7, 14, 28 MHz) | Two SMGs, 6 dB pads, hybrid; tones 0 to +10 dBm each at the jack | Measure the combiner + analyser alone first: the system's own IIP3 must be ≥ 10 dB above the claim. A TinySA cannot show +40 dBm IIP3: report "≥ (system limit)" where it applies |
| IIP2 (7 MHz requirement +60 dBm; 28 MHz objective) | Same, tones at f1 + f2 straddling | As above; IIP2 above about +60 dBm needs a low-distortion combiner and analyser; report the system floor |
| Output-port overload / protection threshold | Single tone rising at ANT; record the K707 release level and any change in gain afterwards | **Do not exceed +27 dBm (OPT) / +20 dBm (REF) during qualification** (section 21); measure S21 before and after |

## 9. Thermal

After 2 hours at the highest available mains: case temperatures of one follower in each pair (thermocouple on the cap rim), Q101–Q103,
Q601, U601, U602, the clamp bar at the centre and the ends, and the box air near the top. Compare with `sim/tmc/thermal_e4.py`; the
can-to-bar resistance (assumed 5 °C/W) is the first number to check. Re-measure EO/K bias after warm-up.

## 10. Recording

One sheet per board: assembly (REF/OPT), T1 details, R112 value, every measured value above with date, mains voltage and ambient,
equipment serial numbers and calibration dates. Simulated values go in a separate column and are never copied into the measured column.

## 11. Measurement limits that must be stated with the results

- IIP3 / IIP2 claims are limited by the generator, combiner and analyser IMD; measure and quote that floor every time.
- NF measurements below about 3 dB uncertainty are unlikely with hobby equipment; quote the uncertainty.
- VNA isolation and S11 near the instrument's noise floor are floor-limited; quote the floor.
- Overload thresholds depend on the source impedance; this procedure uses 50 Ω.
