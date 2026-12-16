# AMC-21 rev E.4 — prototype readiness assessment

Date 2026-12-16 (updated the same afternoon: items 1, 4, 7 after the onsemi and KEMET data sheets; D611 changed to 14 V). Scope: one controlled engineering prototype board, assembled as OPT (operating configuration) and/or REF (engineering control).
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
| 6 | SCR (2N6505) surge / I²t against the bulk-capacitor discharge; F602 I²t | Crowbar coordination in the double fault | CC (bench test with a charged capacitor bank, board unpowered) | Section 31 |
| 7 | ~~EC2 coil maximum voltage~~ **Closed (data sheet, section 35.2):** D611 changed to 14 V; coils at ≤ 125 % in a U602 short, allowed to 62.7 °C relay ambient (3.7 K margin sealed REF at 40 °C room, 12.7 K vented) | Residual: relay ambient is an estimate | CC | Measure relay ambient in commissioning step 9 |
| 8 | Q1 stability: not proven | Simulation criterion not met without damping; 220 Ω passes with 8 % margin | CC | Stability matrix, R112 stepping (design record section 24) |
| 9 | Noise figure (9–14 dB predicted, model-dependent) | Performance only | CC | Calibrated noise source |
| 10 | IIP2 at 28 MHz below the additional objective (+38 to +44 dBm predicted) | Performance only | CC | Measure; the 7 MHz criterion (+60 dBm) is met in simulation with R112 = 220 Ω |
| 11 | Overload thresholds and protection levels | Simulation only | CC (step 3.5) | Do not exceed the simulated limits |
| 12 | Thermal: can-to-bar resistance, box temperatures | Junction estimates rest on assumptions | CC | Commissioning step 9 |
| 13 | Transformer regulation (unknown until measured) | U601 headroom at low mains, OPT especially (2.7 V vs 2.5 V needed at 108 V with a 5 % transformer) | CC (first commissioning step) | Measure before connecting the board |
| 14 | Mechanical drawings not test-fitted | Clamp bar fit, panel cut-outs | CC (before final assembly) | Trial fit |
| 15 | Mains wiring / safety review of the enclosure (primary fuse, earthing, switch) | Personal safety | **BF for powering from mains** | A qualified review; the board itself runs from a bench supply first |
| 16 | Isolation 43–45 dB (meets the 40 dB minimum, not the 50 dB preference) | Inherent in the TMC 12 Ω split line | CC | Measure; accept or study fences |
| 17 | Freerouting is not deterministic | A rebuild routes the non-RF nets differently | — | Keep the released board file; review the copper, not the script |

## 3. PCB status

- **Routing complete:** 0 unconnected items. KiCad 9.0.3 DRC, all severities, with schematic parity: 0 violations, 0 unconnected pads,
  0 footprint errors (`drc_e4_kicad9.rpt`). With KiCad's five default-ignored checks raised to warnings: only 32
  `footprint_filters_mismatch` notes, no courtyard problems (`drc_e4_kicad9_alltests.rpt`). No exclusions, no rule relaxed.
- **ERC:** 0 errors, 0 warnings (`erc_e4_kicad9.rpt`).
- **RF layout review** (design record section 33): two layout defects found and corrected (follower clamp diodes and preamplifier test
  points far from their nodes); everything else assessed and recorded there.
- **Bottom-side parts:** D201 … D502 (SOD-123, OPT only). All else top side.
- **No Gerber or drill files are in the release.** They would be generated only after fabrication is authorised.

## 4. Readiness statement

**Not ready to authorise fabrication.** The items marked BF above remain. When they are closed, the remaining uncertainties are the kind
the prototype exists to measure, and a single controlled prototype could reasonably be considered. That decision is the owner's.
Production, or reliance on the unit for station use, would wait for the prototype's measured results and an update of every document from
measured data.
