# AMC-21 rev E.4 rc2c — review corrections: change record and fabrication blockers

Date 2026-12-17. Branch `amc21-revE4`. This package answers the owner's brief of 2026-12-17 (16:06), which passed on an independent
review of rc2b at commit `b29a753`. The modular branch `amc21-revE4-M` stays on hold and is untouched. rc2c is a focused correction
package. After it, development stops until the physical prototype has been characterised.

**Status: no PCB order, component purchase, released fabrication file or mains operation is authorised. Nothing has been built or
measured.** Labels used below:
- *published*: maker or distributor data, seen 2026-12-17;
- *calculation*;
- *simulation*: ngspice with estimated parasitics;
- *audit*: read from the design files by script.

## 1. Change record

> **rc2d erratum (2026-12-17 evening):** the L601 figures below are from Bourns' pre-2016 5800 data sheet. The current data sheet
> (after Bourns' March 2016 change notification for the 5800 series) gives 5800-330-RC as **1.3 A Irms, 2.0 A Isat max, 0.090 Ω max**,
> 0.65 mm leads, −40 to +125 °C. No component change is needed: REF's 0.59 A is 45 % of the rating, 53 mV drop, about 7 °C rise.
> See `amc21-revE4-rc2d.md` section 1.

| # | Item | rc2b | rc2c | Basis |
| --- | --- | --- | --- | --- |
| 1 | **L601** (VREG → VM choke) | Fastron SMCC-330J-02: 0.5 A, 0.92 Ω max. REF draws about 0.59 A through it, which is **over its rating** | **Bourns 5800-330-RC**: 33 µH ±10 %, 0.075 Ω max, 1.008 A rated (35 °C rise), 2.2 A Isat, 7.0 × 17.8 mm axial. Mounted vertically on a new 7.62 mm footprint | Published (Bourns 5800 data sheet). Calculation: 0.59 A gives 44 mV drop, 26 mW and about 12 °C rise (REF); 0.45 A gives 34 mV and about 7 °C (OPT). Self-resonant frequency is not published; measure it as a loose part (VNA, from 50 kHz) |
| 2 | **R602** (LM337 set resistor) | 2.2 kΩ in both assemblies | **REF 2.2 kΩ; OPT 2.0 kΩ** (Yageo MFR-25FBF52-2K0) | Calculation (`sim/tmc/psu_rc2c.py`), from the published LM337 figures: V_REF 1.213–1.287 V at 25 °C (1.20–1.30 V over temperature) and I_ADJ 65 / 100 µA. With 2.2 kΩ the lowest reachable rail is −24.31 V nominal, so **OPT's −24.0 V set point could not be reached**: this was a real error. With 2.0 kΩ, the low end of the trim range is −22.2 V nominal (−23.6 V at worst tolerance) and the high end −27.45 V nominal (−25.4 V at worst tolerance). −24.0 V is therefore reachable at every tolerance. Section 2 covers crowbar coordination |
| 3 | **F601** (RXEF250) footprint | 5.1 mm pitch, 7.4 × 3 mm outline (the RXEF030 body) | New footprint: 10.16 mm pitch, 1.2 mm drills (the leads are 0.81 mm), 20.8 × 3.0 mm plan outline. **The part moved** into the free strip between J601 and D603, and AC1 / ACF are re-routed on In2.Cu at 1.5 mm | Published: disc 20.8 mm × 3.0 mm, 25.4 mm seated height maximum, 10.15 mm lead spacing (DigiKey; element14 lists 10.9 mm; the review quotes 9.4–10.9 mm). **This is the only copper change** (section 4) |
| 4 | **C601 / C602** part number | Panasonic EEU-FC1J222 | **Panasonic ECA-1JHG222** (NHG: 2200 µF, 63 V, 18 × 35.5 mm, 7.5 mm pitch, 105 °C, 2000 h) | No EEU-FC1J222 was found in Panasonic FC listings, so it is treated as an invalid part number. ECA-1JHG222 (published): ripple 1.61 A at 120 Hz, DigiKey P5587-ND active. ESR is **not published** on the listings seen. Calculation: about 0.54–0.69 A ripple per capacitor (0.34–0.43 of rating). Footprint unchanged. **Height 35.5 mm (37.5 mm seated maximum)**: check it against any cover |
| 5 | **R115 / R116 OPT** | 22 Ω | **47 Ω for initial commissioning**; 22 Ω kept as the characterisation option | Section 3: with the tapped-line model, 22 Ω screens above 1 at the adverse corner |
| 6 | Stackup | JLC04161H-3313 recommended | Unchanged: **JLC04161H-3313** | Section 3 |
| 7 | Commissioning procedure | revision 3 | **Revision 4** (section 5) | Owner's list |
| 8 | Old-style schematics | rc2a sets | `AMC21_E4_rc2c_REF/OPT_schematic_oldstyle.pdf` (OPT R115 / R116 47 Ω, R602 2.0 kΩ, L601 1 A) | Drafting only |

Files regenerated from `design_e4.py` and the population rules:
- schematic, netlist and PCB value / MPN fields;
- BOMs (REF, OPT, options), placement files, population map, shopping list and costs;
- assembly, copper, dimensioned and review drawings;
- the review Gerber set (`hardware/amc21/review_rc2c/`).

The rc2b review set stays as it was.

## 2. Supply: tolerance, headroom and crowbar coordination (calculation)

| Assembly | R602 | Trim range, nominal | Low end, highest | High end, lowest | High end, highest | Set point reachable at every tolerance? |
| --- | --- | --- | --- | --- | --- | --- |
| REF | 2.2 kΩ | −24.31 to −29.55 V | −25.84 V | −27.39 V | −31.91 V | yes (−27.0 V) |
| OPT (rc2b) | 2.2 kΩ | −24.31 to −29.55 V | −25.84 V | −27.39 V | −31.91 V | **no (−24.0 V)** |
| OPT (rc2c) | 2.0 kΩ | −22.21 to −27.45 V | −23.61 V | −25.42 V | −29.68 V | yes (−24.0 V) |

**Crowbar.** The Q602 crowbar fires somewhere between −29.3 and −33.8 V, according to the design note.
- **REF:** the trimmer can reach the crowbar even at nominal values, because the top of the trim range is −29.55 V. This was already
  covered by the rule "never past −28.0 V" and is unchanged.
- **OPT (rc2c):** the top of the trim range is 1.85 V short of the crowbar at nominal values. Only the worst-case tolerance combination
  (−29.68 V) reaches it.
- **Both:** commissioning now begins with RV601 at 0 Ω, the lowest rail magnitude (step 2.4).

**Regulator headroom.** U601's headroom depends on the set point, which is unchanged, so the `psu_e4.py` results still apply. The new
L601 lowers the drop from VREG to VM from 0.42–0.54 V to 0.03–0.04 V, so VM now sits within about 40 mV of VREG.

**Supply fault tests.** No deliberate short or crowbar test is performed. They are deferred (section 5).

## 3. RF model: tapped distribution geometry, reconciled with the independent review

**Model.** rc2b replaced the lumped bus inductors with uniform LC ladders, but it assumed both pairs of a half line tapped at its far end.
`sim/tmc/tapped_rc2c.py` builds the network from the routed copper instead:
- `board_rf_geometry_e4.json` is exported from the board by `hardware/amc21/rfgeo_e4.py`;
- every segment becomes ≤ 3 mm π-sections with microstrip L′ and C′ and copper resistance, joined at the real junctions;
- every part is connected at its own pad: each coupling capacitor and each OPT film parallel separately, plus the dummy-load stubs.

**Taps (audit).**
- R190 → L309 (pair 2): 17.7 mm straight line; the line then continues to L209 (pair 1, 76 mm).
- BUSB is the same: L409 near, L509 far.
- Pair feeds are 82.5–83.3 mm with branches.

**Assumed values (lumped).**
- 0 Ω wire links: 5 nH.
- Header plus shunt: 3 nH.
- K706 contact path: 8 nH.
- The F.Cu ground pour beside the tracks is ignored, so C′ is a lower bound.

Model levels: *tapped* means the distribution line only. *full* adds the preamplifier output path (O, C107 / C117, O7, L106, POUT, LK3),
the output paths (OC, P1–P8, OUT 1 through K706 and PJ1) and the front end into T101 (FEOUT, LK1, PIN, L102, TP1).

### 3.1 Reconciliation (OPT, slow-transistor adverse corner for the screen)

| Quantity, JLC04161H-3313 | rc2b (far-end ladder) | Independent review (tapped) | **rc2c tapped** | rc2c full |
| --- | --- | --- | --- | --- |
| OPT flatness, typical | 0.470 | 0.365 | **0.443** | 1.100 |
| OPT flatness, slow / limits | 0.599 | 0.483 | **0.567** | 1.285 |
| OPT flatness, alternative 2N5160 | 0.457 | 0.665 | **0.482** | 0.227 |
| Screen, 22 Ω, 60 °C, 7628 | 1.020 | 1.033 | **1.041** | 0.997 |
| Screen, 22 Ω, 60 °C, 3313 | 0.998 | 1.012 | **1.027** | 0.960 |
| Screen, 47 Ω, 60 °C, 7628 / 3313 | 0.960 / 0.959 | 0.959 / 0.959 | **0.963 / 0.959** | 0.961 / 0.960 |

**Agreement.** The tapped model agrees with the independent review on the stability conclusion. With 22 Ω the adverse-corner screen is
above 1 on both stackups, peaking at 66–72 MHz with 2–5 points above 1. With 47 Ω it is 0.959–0.963. Flatness agrees in direction and
to within about 0.1 dB, except the alternative-2N5160 case, where the review's figure is higher.

**Recommendation accepted** for conservative initial OPT commissioning:
- JLC04161H-3313;
- R112 = 220 Ω;
- **R115 / R116 = 47 Ω**, with 22 Ω kept as a characterisation option in the stability matrix.

The cost of 47 Ω is about 0.1 dB more flatness spread in the tapped model:
- tapped 3313, typical: 0.557 dB with 47 Ω against 0.443 dB with 22 Ω;
- tapped 3313, limits: 0.733 dB against 0.567 dB.

A screen below 1 is not proof of stability. The bench stability matrix still decides.

### 3.2 New finding: preamplifier output path (simulation; reported, not redesigned)

Adding the routed preamplifier output path to the tapped model is the largest single effect. This path runs from the 7.5 Ω emitter
resistors through C107 / C117, O7, the L106 link, POUT and the LK3 header to DIST.
- **OPT flatness (3313, typical):** 0.443 → 1.042 dB, with the gain at 30 MHz rising by about 0.6 dB.
- **The output paths** add 0.06–0.18 dB. The **front-end path** changes little.

Series inductance in that path resonates with the capacitance of the distribution line and the modules, which totals several hundred
picofarads, at roughly 50–90 MHz. Below that resonance the gain rises towards 30 MHz.

| OPT, 3313 (flatness 1–30 MHz, dB) | typical | limits | fast | alt. 2N5160 |
| --- | --- | --- | --- | --- |
| full, 22 Ω | 1.100 | 1.285 | 0.873 | 0.227 |
| full, 47 Ω | 1.228 | 1.477 | 0.929 | 0.294 |
| full, links 2 nH / header 1 nH, 47 Ω | 0.943 | 1.160 | 0.685 | 0.265 |
| full, links 10 nH / header 9 nH / relay 12 nH, 22 Ω | 1.792 | 2.025 | 1.490 | 0.768 |
| REF full, typical / limits (links 5 nH) | 0.671 | 0.780 | 0.505 | 0.221 |

**How to read this.**
- It is a simulation finding with assumed lumped values and ideal capacitors. ESL is not modelled; it would add inductance rather than
  remove it.
- It says the prototype **may** show a rising response of roughly 0.5–1.5 dB towards 30 MHz on OPT, and 0.3–0.8 dB on REF. That
  exceeds the 0.40 dB OPT target and the 0.25 dB REF objective.
- **It is not a fabrication blocker.** The owner has stated that 0.40 dB is a characterisation target, not a prerequisite for building.
- **No copper is changed for it** (standing instruction).

**Measurement plan.** On the bench, measure the response with:
- LK3 as fitted (header and shunt) and with LK3 replaced by a short flat strap (an assembly variant, not a design change);
- L106 as a short link held flat against the board.

Record both. If the rise is confirmed, any remedy (such as damping at the bus, or the TMC L6 position) is a decision for after
characterisation.

**Stability in the full model.** The same path inductance reduces the 66–72 MHz screen peak. In the full model 22 Ω is 0.960–0.997 and
47 Ω is 0.960–0.961 (296 MHz edge). 47 Ω is still kept as the initial value, because the screen is model-dependent.

## 4. Copper change and checks (rc2c)

**F601**
- Pads at (267.52, 48.2) and (277.68, 48.2) in board coordinates.
- Plan-view courtyard 21.3 × 3.5 mm, clear of J601 (above) and D603 (below), with no courtyard overlap.
- The disc's plan outline is 0.8 mm from D603's body and about 1 mm from the J601 power-wire pads. **Dry-fit, and dress the J601 wires
  away from the disc.**
- AC1: J601 pin 1 → F601 pin 1, In2.Cu, 1.5 mm. ACF: F601 pin 2 → the existing ACF run, In2.Cu, 1.5 mm. The old AC1 / ACF stubs were
  removed.

**L601**
- Pad 1 stays at (285.77, 126.07). Pad 2 is now at (293.39, 126.07), with the body standing over it.
- The VM In2.Cu track now starts at pad 2.
- Courtyard 12.6 × 7.5 mm, clear of C605, C614, Q602 and C606.

**Zones** were refilled.

**Script:** `hardware/amc21/pcb_rc2c.py` (KiCad 9). It carries the hidden MPN fields over hidden; a first attempt had exposed them on
the silkscreen and DRC caught it.

| Check (KiCad 9.0.3) | Result |
| --- | --- |
| ERC, all severities | 0 errors, 0 warnings |
| DRC, all severities, schematic parity | 0 violations, 0 unconnected pads, 0 footprint errors |
| Outer-layer clearance, nets above 30 V (`hv_clearance_e4.txt`) | Unchanged: 104 pairs below 0.6 mm, minimum 0.22 mm (Q603 pads); all meet the 0.13 mm A6 / B4 values. AC1 / ACF pads to GND pour 0.30 mm |
| Population check (`verify_pop_e4.txt`) | PASS: R112 220 Ω both; R115 / R116 REF 0 Ω / OPT 47 Ω; R602 REF 2.2 kΩ / OPT 2.0 kΩ |
| Visual check of the F601 and L601 areas (rendered top layer) | done |

**Review package:** `hardware/amc21/review_rc2c/`.
- Layer plots, drill maps and drawings.
- Gerber / Excellon / IPC-D-356 in `gerbers_REVIEW_ONLY_NOT_RELEASED/` with `README_NOT_RELEASED.txt`, also zipped separately.
- **Review only, not released.**

## 5. Commissioning procedure, revision 4

`amc21-revE4-commissioning.md`:
- **LK1 is refitted** (power off) before any antenna-to-output measurement. This is in step 5 and sections 6 and 8. Steps 3.5 and 4
  leave it open.
- **The pair-3 dummy load** (C415, R415, C416) is removed before pair 3 is populated. Remaining dummy loads are removed before the
  8-output stage.
- **The 47 Ω supply-test load is withdrawn.** Only the 100 Ω, ≥ 25 W housed load is used (step 2.5, equipment table, worksheet W2).
- **Every VNA sweep starts at 50 kHz** (SV4401A lower limit). The OPT 10–50 kHz region is measured with the generator and the scope.
- **Step 2.6 is deferred.** No deliberate supply short, crowbar or SCR / F602 surge test is part of commissioning. Each needs the owner's
  separate approval and a qualified safety review.
- **RV601 starts at 0 Ω**, and the set point is checked against R602.

## 6. Shopping and cost (estimate)

`SHOPPING_amc21_e4_prototype.csv` and `COST_amc21_e4_estimate.csv`, regenerated:

| Category | Contents | Estimate (USD) |
| --- | --- | --- |
| A | OPT board | about 320 |
| B | Transistor stock | about 98 |
| C | Optional REF board | about 283 |
| D | Bench accessories | about 327 |
| E | Deferred | about 317 |

**Construction total (PCB + A + B + D): about US$865.**

The R115 / R116 matrix line now carries 2 × 22 Ω and 2 × 0 Ω links, because the fitted parts are 47 Ω. Each item is still on one line,
with no double counting. Estimates only: nothing has been ordered.

## 7. Remaining fabrication blockers

There are no blocking errors in the PCB data. Before ordering:

1. **Owner authorisation of fabrication.** Not given.
2. **Readiness item 5: human review** of the rc2c copper, Gerbers and drill maps. This is the first review since the F601 / L601 change.
3. **Readiness item 3: genuine 2N5160s in hand and inspected.** Recommended before ordering the board.
4. **Readiness item 2: T1 wound and measured.** Recommended; the footprint takes every candidate.
5. **Stackup** stated on the order (JLC04161H-3313), and the JLCPCB DFM report approved.
6. **Owner acknowledgement** of section 3.2: the flatness risk of the preamplifier output path. Not a blocker; recorded so that it is a
   conscious decision.

**Not authorised.** Mains operation remains unauthorised; the mains safety review (item 15) is a blocker only for mains operation.
Deliberate fault tests are also not authorised.

## 8. Baseline

- **Branch:** `amc21-revE4`. **Archive source commit:** `a1d345e70b1513913b77b15ed7890f07e7103e15`. The archive holds 338 files, each
  with its SHA-256 in `MANIFEST.txt`.
- **`amc21-revE4-prototype-rc2c.zip` SHA-256:** `1c10ab6c9f5616c0c912625d2363d9a2aa1567f1e254378957169b9522c9e397`
- **`amc21-revE4-rc2c-gerbers-REVIEW_ONLY_NOT_RELEASED.zip` SHA-256:** `caaafb0e44c5814b11dcd57940103cdcb96d0f4a61754e450519990c4f561c91`.
  This is the review-only Gerber / Excellon / IPC-D-356 set and its README. It is NOT RELEASED.
- **Archive:** `amc21-revE4-prototype-rc2c.zip` (new name). The rc1, rc2, rc2a and rc2b archives are untouched, and the archives are kept
  outside the repository.
- After rc2c, **development stops** pending physical prototype characterisation. Any further material defect found in review will be
  reported, not redesigned.
