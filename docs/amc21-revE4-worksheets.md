# AMC-21 rev E.4 — blank measurement worksheets (one set per board)

Fill in by hand or copy into a spreadsheet. **Measured values only in the "Measured" columns.** Predictions are printed for comparison and
must never be copied into a measured column. Commissioning step numbers refer to `amc21-revE4-commissioning.md`.

## Header

| Board serial | Assembly (REF / OPT) | T101 candidate | R112 value (220 Ω as built) | R115 / R116 value (REF 0 Ω, OPT 22 Ω as built) | D103 / D104 fitted? | Date | Ambient °C | Supply (bench model / transformer) | Operator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

Equipment (model, serial, calibration date): VNA ______ · SMG ______ / ______ · Analyser ______ · DMM ______ · Scope ______ · Noise source ______ (ENR table date ______)

## W1 Transformer (step 1)

| V no-load | V loaded (rated A) | Regulation % | Secondary floating (Y/N) |
| --- | --- | --- | --- |
| | | | |

## W2 Supply (step 2)

| Step | Supply V | Current mA | PRE V | VREG V | VLOG V | Ripple on VM mV p-p | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.1 | 20 | | | | | | |
| 2.2 | 32 | | | | | | |
| 2.3 | 40 | | | | | | |
| 2.4 | 34 | | | set: | | | |
| 2.5 | 34, 100 Ω load (rc2c; the 47 Ω load is withdrawn) | | | | | | |
| 2.7 | 34 | | | | | | |

## W3 Logic and protection (step 3)

| Test | Expected (prediction) | Measured | Notes |
| --- | --- | --- | --- |
| K707 connect, \|VM\| | ≈ 21.7 V | | |
| Mute closure → coil released | ≈ 0.6 ms | | |
| Mute closure → contacts open | ≈ 1.5 ms + bounce | | |
| Mute +5 V / +12 V | as above | | |
| Overload trip level at the jack, 7 MHz | not predicted precisely | | |
| AUTO reconnect delay | ≈ 1.5 s | | |
| Brown-out release / reconnect | 20.9 / 21.7 V | | |
| Hold at 21.3 V, chatter? | none | | |
| Power-off bypass loss, JP702 1–2 | a few tenths of a dB | | |

## W4 DC operating points (steps 4–6)

| Point | REF prediction | OPT prediction | Measured | Measured after 30 min |
| --- | --- | --- | --- | --- |
| LK2 current | ≈ 60 mA | ≈ 60 mA | | |
| E1 | −6.5 V | −5.7 V | | |
| E3 − E2 (set) | 0.59 V | 0.59 V | | |
| EO1 − K1 … EO8 − K8 (one row each) | 13.6 V | 12.2 V | | |
| Total supply current, 8 outputs | ≈ 0.70 A | ≈ 0.56 A | | |

## W5 Stability (step 4 and section 24 of the design record)

| Cell ID (package section 11) | R112 | R115 / R116 | Outputs fitted | Output loading | Source | Filter state | Supply | Temperature | Spur found? (freq / level) | Worst J2 \|S11\| 50–300 MHz | Worst S22 | Pass? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 220 Ω | as built | 2 | all 50 Ω | 50 Ω | all bypassed | nominal | cold start | | | | |
| | | | | | | | | |

## W6 RF results (step 8)

| Quantity | Frequency | Prediction (design record section 17) | Measured | Uncertainty / system floor |
| --- | --- | --- | --- | --- |
| Gain | 0.01 / 0.1 / 1 / 7 / 30 / 50 MHz | | | |
| Input return loss, worst 0.1–30 MHz | | | | |
| Output return loss, worst | | | | |
| Isolation same pair / next pair / opposite half | 7 / 30 MHz | | | |
| NF | 1 / 7 / 30 MHz | | | |
| IIP3 (7.0 + 7.5 MHz; 28.0 + 28.5 MHz), tones 0 and +5 dBm | | | | |
| IIP2 (sum product 14.5 / 56.5 MHz; and 3 + 4 → 7 MHz) | | | | |

## W7 Thermal (step 9) — measured and calculated kept apart

R_thJC: the transistor maker's figure if the maker is known (write it and the source), otherwise **60 °C/W** (conservative TO-39).
**Design target: T_J(calc) ≤ 100 °C.** Columns M are measured, C are calculated; a calculated value is never entered as a measurement.

| Device | M: V_CE (V) | M: I_C (mA) — from V across the emitter resistor ÷ its measured R | C: P = V_CE × I_C (W) | M: T_C case (°C) | R_thJC used (°C/W, source) | C: T_J = T_C + P × R_thJC (°C) | ≤ 100 °C? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q301 follower (OUT 1) … one row per fitted follower | | | | | | | |
| Q101 2N5160 | | | | | | | |
| Q102 2N5160 | | | | | | | |
| Q103 2N3866 | | | | | | | |

| Other location | Predicted °C (`sim/tmc/thermal_e4.py`, state ambient and lid) | M: measured °C |
| --- | --- | --- |
| Clamp bar centre / ends | | |
| Q601 / U601 / U602 case | | |
| 2 W emitter resistor body | | |
| Internal air (or bench ambient if lid off) | | |

## W8 Experiments and unexpected results

| Date | Experiment (authorised) or unexpected result | Configuration before | After | Measurements | Conclusion |
| --- | --- | --- | --- | --- | --- |
| | | | | | |
