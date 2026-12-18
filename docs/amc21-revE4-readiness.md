# AMC-21 rev E.4 — prototype readiness assessment

Date 2026-12-16; **rc2d update 2026-12-17 (evening): items 8, 18, 19, 24, 25, 28, 29 reconciled with the current models; final audit in `amc21-revE4-rc2d.md`**; rc2c update 2026-12-17: items 6, 22, 27–29 and section 3 (updated the same afternoon: items 1, 4, 7 after the onsemi and KEMET data sheets; D611 changed to 14 V; **rc2 update**: R112 / R115 / R116 population, items 8, 12, 18–21 — see `amc21-revE4-prototype-rc2.md`). Scope: one controlled engineering prototype board, assembled as OPT (operating configuration) and/or REF (engineering control).
**Fabrication is not authorised by this document.** It lists what is done, what remains, and whether each remaining item must be closed
**before fabrication (BF)** or can be closed **during controlled characterization (CC)** on the prototype. Nothing has been built or
measured; every performance figure in the project is a simulation.

## 1. What is complete (in simulation or on paper)

| Area | State | Where |
| --- | --- | --- |
| Schematic | Complete, 423 parts; KiCad 9 ERC 0 errors, 0 warnings | `hardware/amc21/amc21_e4.kicad_sch`, `erc_e4_kicad9.rpt` |
| PCB | Fully routed; KiCad 9 DRC with schematic parity 0 / 0 / 0, nothing excluded (section 3) | `amc21_e4.kicad_pcb`, `drc_e4_kicad9.rpt` |
| Power supply | Worst case over mains, regulation and tolerances; pre-regulator; crowbar; logic-rail clamp; fuse role defined | Design record sections 20, 29, 31, 32 |
| Protection | Logic timing; overload stress with model and bias tolerance; reverse-VBE clamps; levels REF +20 dBm, OPT +27 dBm (simulation only) | Sections 21, 30 |
| Thermal | Enclosure budget; junction estimates | Section 25 |
| Mechanical | Clamp bar, regulator bracket, enclosure drafts | `amc21_e4_mechanical.pdf` |
| T1 | Candidates A, B, C, D, F; feasibility; worksheet | `amc21-revE4-T1-worksheet.md` |
| Build documents | As-built tables, BOMs, commissioning procedure, worksheets, sourcing review, reproduction steps | `docs/amc21-revE4-*.md`, `BOM_amc21_e4_*.csv` |

## 2. Remaining uncertainties

| # | Item | Why it matters | Close | How |
| --- | --- | --- | --- | --- |
| 1 | ~~TIP127 safe operating area not read~~ **Closed (data sheet, section 35.1):** every operating point is inside the onsemi Figure 6 curve; R609 = 0 Ω, Q603 not fitted (a limit would stop F602 clearing a U601 short) | — | — | Optional bracket thermostat as a back-stop (mains safety review, item 15) |
| 2 | **T1 not wound or measured** | The footprint and the OPT / REF choice depend on it | **BF** (recommended) | T1 worksheet. The footprint takes every candidate, so the board could be ordered first, but a failed winding set could need a new footprint |
| 3 | **2N5160 sourcing: no franchised source found** | Two per board; counterfeits likely | **BF** (parts in hand and inspected before ordering the board) | Sourcing document, incoming inspection |
| 4 | EC2-12NU stock (DigiKey 399-11029-5-ND, Active; 20,732 on a cached US page dated 2026-09-27) | Seven per board | Confirm at order | Owner sourcing |
| 5 | Human review of the copper, assembly drawings and RF review plots | Software checks pass; a person has not yet looked at the copper | **BF** | `amc21_e4_rf_review.pdf`, `amc21_e4_copper.pdf`, `amc21_e4_assembly_*.pdf` |
| 6 | SCR (2N6505) surge / I²t against the bulk-capacitor discharge; F602 I²t | Crowbar coordination in the double fault | **Deferred (rc2c):** no deliberate fault test without the owner's separate approval and a qualified safety review | Section 31 |
| 7 | ~~EC2 coil maximum voltage~~ **Closed (data sheet, section 35.2):** D611 changed to 14 V; coils at ≤ 125 % in a U602 short, allowed to 62.7 °C relay ambient (3.7 K margin sealed REF at 40 °C room, 12.7 K vented) | Residual: relay ambient is an estimate | CC | Measure relay ambient in commissioning step 9 |
| 8 | Stability: not proven | **Current figures (rc2c / rc2d, routed-copper model, JLC04161H-3313, adverse corner, 60 °C):** OPT with R115 / R116 = 47 Ω, full model, all four transistor model sets 0.9603–0.9659 (reproduced independently); tapped-only model 0.959–0.963. With 22 Ω the tapped-only model screens 1.009–1.041 (full model 0.960–0.997). *Superseded:* the rc2 figures (REF ≤ 0.961, OPT 22 Ω ≤ 0.979, OPT 0 Ω 0.997) came from the lumped-bus model. A screen below 1 is a model result, not proof | CC | Stability matrix with R112 and R115 / R116 options (prototype package section 11) |
| 9 | Noise figure (9–14 dB predicted, model-dependent) | Performance only | CC | Calibrated noise source |
| 10 | IIP2 at 28 MHz below the additional objective (+38 to +44 dBm predicted) | Performance only | CC | Measure; the 7 MHz criterion (+60 dBm) is met in simulation with R112 = 220 Ω |
| 11 | Overload thresholds and protection levels | Simulation only | CC (step 3.5) | Do not exceed the simulated limits |
| 12 | Thermal: can-to-bar resistance, box temperatures. **With the conservative R_thJC = 60 °C/W the estimated Q102 / Q103 junctions exceed the 100 °C target in a closed box at 40 °C room (114–120 °C) and reach 93–97 °C vented at 25 °C; the followers reach 103–104 °C (REF, sealed, 40 °C)** | Junction estimates rest on assumptions; the bench prototype runs open | CC | Commissioning step 9 with calculated T_J; driver heatsink choice and enclosure venting to be decided from the measurement (no change now) |
| 13 | Transformer regulation (unknown until measured) | U601 headroom at low mains, OPT especially (2.7 V vs 2.5 V needed at 108 V with a 5 % transformer) | CC (first commissioning step) | Measure before connecting the board |
| 14 | Mechanical drawings not test-fitted | Clamp bar fit, panel cut-outs | CC (before final assembly) | Trial fit |
| 15 | Mains wiring / safety review of the enclosure (primary fuse, earthing, switch) | Personal safety | **BF for powering from mains** | A qualified review; the board itself runs from a bench supply first |
| 16 | Isolation 43–45 dB (meets the 40 dB minimum, not the 50 dB preference) | Inherent in the TMC 12 Ω split line | CC | Measure; accept or study fences |
| 18 | Flatness. **Current (rc2c / rc2d full model, 3313, 47 Ω, nominal BOM):** OPT about 1.23 dB typical, 1.48 dB slow, 0.29–0.30 dB alternative 2N5160 (OUT 1; the independent review's worst-output figures 1.24 / 1.48 / 0.30 dB agree); REF 0.3–0.8 dB. *Superseded:* rc2 lumped-bus figures 0.148 / 0.264 / 0.39 dB, and the rc2b far-end-ladder figures (item 25) | Above the 0.40 dB OPT target and the 0.25 dB REF objective in simulation; **owner has accepted the uncertainty: no RF copper redesign** (2026-12-17) | CC | Measure; OPT provisional acceptance 0.40 dB; REF objective 0.25 dB (package section 4) |
| 19 | The owner's B&K 1652 (series 48 V / 0.5 A) cannot run the 8-output stage of either assembly (step 2.6 is deferred in rc2c) | That stage needs ≥ 0.75 A at 34 V | CC | A floating 0–40 V / ≥ 1.5 A supply (shopping list, optional) or defer those steps |
| 20 | Bench gaps: no calibrated noise source (NF only as a ±2–3 dB estimate; NF validation deferred). **Below 100 kHz: the owner's AN/URM-25D (10 kHz–50 MHz per NAVSHIPS 92134(A)) covers the OPT 10 kHz corner and the T1 10 / 30 kHz tests, subject to verification of condition and output (rc2d review)**; DC blocks reconciled (commercial BLK-89-S+ from 100 kHz, home-made film block below); thermocouple reader in shopping category D | Limits what can be measured | CC | Package section 10 |
| 21 | rc1 release candidate listed R112 as a 0 Ω link in the schematic, PCB value field and BOMs | Would have built Q101 without its stopper | **Closed in rc2** | All artifacts regenerated and checked (package section 2) |
| 22 | Driver and Q101 heatsinks do not fit as drawn (Q102 / Q103 13 mm apart, cases at VP and GND; Q101 star collides with C104 / TP7 / R104) | Thermal budget and a possible rail short | ~~BF (part choice)~~ **Part chosen in rc2b (Boyd 311505B sleeves)** / CC: seat cans ≥ 3.5 mm, bend TP7 away, fit on real cans | `amc21-revE4-rc2b-final-prep.md` section 2 |
| 23 | Clamp bar edge within about 0.05 mm of the eight PR02 bodies | Mechanical fit | CC (before assembly) | Owner: keep the bar, form leads outward (rc2b section 3, drawing `amc21_e4_leadform_clampbar.pdf`) |
| 24 | ~~Monte Carlo flatness: 9.7 % of draws above 0.40 dB~~ **Superseded:** the rc2a Monte Carlo used the lumped-bus model and is not representative after rc2c (item 18). The sensitivity to the 2N5160 still holds | Flatness depends on real 2N5160s | CC | Characterise the 2N5160s; measure |
| 25 | ~~Routed distribution-track capacitance missing from the RF models~~ **Superseded by items 8, 18, 27, 28** (rc2c routed-copper model). Stackup decided: JLC04161H-3313, now written into the board file and the Gerber job file (rc2d) | — | **Closed** | rc2c section 3, rc2d section 2 |
| 26 | Q101–Q103 sleeves (Boyd 311505B): REF drivers 104 °C calculated on the open bench (R_thJC 60); enclosure cases higher | Thermal target | CC | Measure; enclosure thermal plan before any enclosed use |
| 27 | **rc2c: tapped-line model** (`amc21-revE4-rc2c.md` section 3): 22 Ω push-pull stoppers screen 1.009–1.041 at the adverse corner; 47 Ω 0.959–0.963 | Stability margin | **Closed for construction by population:** OPT R115 / R116 = 47 Ω initial, 22 Ω characterisation option | Stability matrix (CC) |
| 28 | **rc2c: preamplifier output path** (L106, LK3, O / O7 / POUT copper) with the bus capacitance: full-model OPT flatness 0.9–1.5 dB (typical / limits; up to 2.0 dB with higher assumed link inductance), REF 0.3–0.8 dB, rising toward 30 MHz (simulation, assumed lumped values; reproduced by the independent review) | Flatness objectives | **Acknowledged by the owner 2026-12-17; no RF copper redesign**; CC | Measure with LK3 as fitted and as a flat strap (rc2c section 3.2); no copper change |
| 29 | rc2c supply corrections: L601 (5800-330-RC; current data sheet after the March 2016 PCN: 1.3 A Irms, 2.0 A Isat, 0.090 Ω max — rc2d), OPT R602 2.0 kΩ (−24.0 V was unreachable with 2.2 kΩ), F601 footprint 10.16 mm, C601 / C602 ECA-1JHG222 | Supply | **Closed in rc2c** (design); dry-fit F601 / L601 / C601 heights; L601 SRF not published | rc2c sections 1, 2, 4 |
| 17 | Freerouting is not deterministic | A rebuild routes the non-RF nets differently | — | Keep the released board file; review the copper, not the script |

## 3. PCB status

- **Routing complete:** 0 unconnected items. KiCad 9.0.3 DRC, all severities, with schematic parity: 0 violations, 0 unconnected pads,
  0 footprint errors (`drc_e4_kicad9.rpt`). With KiCad's five default-ignored checks raised to warnings: only 32
  `footprint_filters_mismatch` notes, no courtyard problems (`drc_e4_kicad9_alltests.rpt`, **from rc1; not re-run for rc2**, whose only
  board change is the R112 value and part-number fields). No exclusions, no rule relaxed. rc2: DRC with schematic parity re-run, 0 / 0 / 0.
- **ERC:** 0 errors, 0 warnings (`erc_e4_kicad9.rpt`).
- **RF layout review** (design record section 33): two layout defects found and corrected (follower clamp diodes and preamplifier test
  points far from their nodes); everything else assessed and recorded there.
- **Bottom-side parts:** D201 … D502 (SOD-123, OPT only). All else top side.
- **rc2b / rc2c:** review-only Gerber / Excellon / IPC-D-356 sets, marked **NOT RELEASED**, are in `hardware/amc21/review_rc2b/`, `review_rc2c/` and `review_rc2d/` (current) for inspection and quotation. **rc2c changed copper** (F601 footprint and position, L601 footprint, AC1 / ACF / VM In2 tracks); KiCad 9 DRC with parity 0 / 0 / 0, ERC 0 / 0. **rc2d** (no copper change; Gerber and drill data identical to rc2c): JLC04161H-3313 stackup written into the board file; the Gerber job file's layer numbering corrected and checked against the Gerber headers; current set `review_rc2d/`. Released files would be regenerated only after fabrication is authorised.

## 4. Readiness statement

**Not ready to authorise fabrication.** The items marked BF above remain. When they are closed, the remaining uncertainties are the kind
the prototype exists to measure, and a single controlled prototype could reasonably be considered. That decision is the owner's.
Production, or reliance on the unit for station use, would wait for the prototype's measured results and an update of every document from
measured data.
