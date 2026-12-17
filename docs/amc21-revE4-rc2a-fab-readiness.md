# AMC-21 rev E.4 rc2a — pre-fabrication analyses and fabrication-readiness audit

Date 2026-12-16. Branch `amc21-revE4`. Follows the owner's brief of 2026-12-16 (15:15), which accepted **rc2a as the controlled
monolithic E.4 pre-construction baseline**.

**Status: fabrication, purchasing and mains operation are NOT authorised. Nothing has been built or measured. No test listed here has
been performed physically, and none is marked as passed.** Labels: *simulation* (ngspice, estimated parasitics), *calculation*,
*published* (data sheet / fabricator page), *audit* (read from the design files by script).

No RF architecture, PCB copper or routing was changed. One BOM error was found and corrected (section 4.2); it changes part-number
text only.

## 1. Overload stress and Monte Carlo with the rc2a OPT population (simulation)

Script `sim/tmc/rc2a_e4.py`; results `results_rc2a_stress.json`, `results_rc2a_perf.json`, `results_rc2a_stab.json`.
Population: R112 = 220 Ω, R115 / R116 = 22 Ω, D102–D104 and D201–D502 fitted, film LF extensions, −24 V, 45 mA.

### 1.1 Overload stress

One tone at ANT A, 2 / 7 / 28 MHz, +20 / +27 / +30 dBm. Cases: the typical, limits and fast 2N3866 model sets, the alternative 2N5160
model set, and follower current −15 %. That is 45 runs, with no solver failures.

| Level | Worst reverse V_BE: Q101 (2N5160, V_EBO 4.0 V) | Q102 (2N5160) | Q103 (2N3866, V_EBO 3.5 V) | Output follower (2N3866) | Clamp-string peak |
| --- | --- | --- | --- | --- | --- |
| +20 dBm | 0.14 V | < 0 | 0.36 V | 0.68 V | — |
| +27 dBm | 0.74 V | 0.65 V | 0.78 V | 0.73 V | — |
| +30 dBm | 0.78 V | 0.69 V | 0.87 V | 0.73 V | 169 mA (all cases) |

In every case the worst reverse V_BE stays below 0.9 V. That leaves at least a 4× margin to the published ratings, the same picture as rc1 with 0 Ω stoppers. The 22 Ω
stoppers do not erode the clamp protection **in simulation**. The OPT protection rating stays at +27 dBm. +30 dBm is a stress case,
not a rating. The overload thresholds remain unmeasured (commissioning step 3.5).

### 1.2 Monte Carlo: performance (1000 draws)

Tolerances (uniform, assumed from the BOM classes):
- R112, R115/R116, output stoppers and output resistors ±1 %; split line ±5 %.
- Follower current ±10 %; push-pull current ±15 %.
- T1 leakage ±30 % and magnetising inductance ±25 %; chokes ±20 %; coupling capacitors ±20 %; bus wiring ±30 %.
- Transistor model set drawn at random; temperature 0–60 °C.

| Quantity | Result |
| --- | --- |
| Flatness 1–30 MHz | median 0.171 dB, 95th percentile 0.411 dB, maximum 0.446 dB |
| Fraction above the 0.25 dB objective / above the 0.40 dB OPT acceptance | 42 % / 9.7 % |
| Flatness by model set (median / max) | typical 0.142 / 0.183; slow ('limits') 2N3866 0.259 / 0.302; fast 0.113 / 0.140; **alternative 2N5160 set 0.396 / 0.446** |
| Gain at 7 MHz | +2.06 to +2.21 dB |
| Worst \|S11\| / \|S22\| | −14.1 / −23.3 dB |
| NF at 7 MHz | 11.3 to 12.4 dB |
| RF-section supply current | 412 to 494 mA |

**Finding:** every draw that exceeds 0.40 dB uses the alternative 2N5160 model set. With any of the three 2N3866 sets and the library
2N5160, the worst draw is 0.302 dB, inside the 0.40 dB provisional acceptance. Whether the prototype passes the flatness gate depends
mainly on which 2N5160 model is closer to the real parts, which is a reason to characterise the 2N5160s (section 6). No design change is
proposed (owner's instruction: no redesign for hundredths of a dB).

### 1.3 Monte Carlo: stability screen (500 draws, same tolerances, no-front-end basis)

| Quantity | Result |
| --- | --- |
| Nine-jack scaled norm, 30–300 MHz | median 0.979, 95th percentile 0.987, **maximum 0.988**; 0 of 500 above 1 |
| Worst draw | alternative 2N5160 set, 37 °C, peak at 290 MHz (top of the band) |
| 300 MHz–1 GHz | up to 0.9998: the passive high-frequency edge already recorded in design record section 24 |

A screen below 1 is a model result, **not proof of stability**. The stability matrix (rc2 package section 11) remains mandatory.

## 2. Bear's old-style schematics (rc2a values)

`hardware/schematics_oldstyle/AMC21_E4_rc2a_REF_schematic_oldstyle.pdf` and `…_OPT_…pdf`. Each is a set of 4 B-size-proportioned sheets
that print on tabloid / A3 (fit to page). Every sheet carries a banner naming the assembly and a drawing number ending -REF or -OPT.
Values shown are that assembly's values:
- **R112:** 220 Ω MF in both.
- **R115 / R116:** 0 Ω (REF) or 22 Ω (OPT).
- **Follower bias and emitter resistors:** 4.7 k / 3.3 k / 220 Ω 2 W (REF) or 3.74 k / 2.74 k / 270 Ω 2 W (OPT); R104 330 Ω (REF) or 270 Ω (OPT).
- **Marking:** an asterisk marks a position left empty in that assembly. The OPT diodes and film capacitors are unstarred in the OPT set.

Built by `build_rc2a.py`. These are drafting aids; the KiCad schematic and BOMs remain authoritative. The earlier combined drawings, with their
now-stale note 6, are superseded.

## 3. Fabrication-readiness audit

Data: `hardware/amc21/audit_fab_e4.py` → `audit_fab_e4.json` and a clearance script (section 3.2), both reading the released board with
KiCad 9.0.3. **Fab-block** means the board cannot be fabricated as is. **Physical check** means something to verify at the bench, by
dry-fit or with a real part.

| # | Item | Finding | Verdict |
| --- | --- | --- | --- |
| 1 | PCB dimensions and stackup | 300.0 × 218.0 mm, 4 layers, 1.6 mm; F.Cu / In1 (continuous GND plane) / In2 / B.Cu | OK |
| 2 | Copper thickness | Highest DC current about 0.7 A on 1.5 mm tracks (VM, AC, RNF); 1 oz outer / 0.5 oz inner is ample | OK |
| 3 | Minimum track and spacing | Track 0.20 mm (F, In2, B); clearance rule 0.20 mm; DRC 0 violations | OK |
| 4 | Drills and annular rings | Vias 0.8 / 0.4 (2127). PTH 0.5–3.2 mm. Minimum annular ring 0.15 mm (TO-92 pads, mounting stitching holes): above JLCPCB's 0.13 mm and OSH Park's 0.10 mm, **equal to** PCBWay's 0.15 mm | OK; flag 0.15 mm in the PCBWay order notes |
| 5 | Ground-plane continuity | In1.Cu GND zone: **one** filled island across the board. B.Cu GND: one island. F.Cu GND: two islands. In2.Cu GND: 18 islands (a routing layer with pour; every island is stitched by the GND vias). DRC reports 0 unconnected items, so every island is connected | OK |
| 6 | Component dimensions against footprints | See section 3.1. **BOM error found:** the 0.1 µF film part number pointed at a 1.0 µF WIMA part (corrected, section 4.2). C612's specified part has 2.5 mm leads on a 3.5 mm footprint (form the leads; noted in the BOM). The KEMET C320 disc bodies (5.08 × 3.18 mm) are larger than the footprint outline (3.8 × 2.6 mm); the lead pitch (2.54 mm) matches | OK after the BOM correction; physical check (dry-fit) |
| 7 | TO-39 pinouts and case potentials | KiCad TO-39-3: pad 1 E, 2 B, 3 C (case). Q101 and Q102 (2N5160): **case = VP**, about −24 V (OPT) / −27 V (REF). Q103 and the eight followers (2N3866): **case = GND**. Matches the schematic and the JEDEC lead order. The tab-to-pad orientation of each can must still be checked against the silkscreen before soldering | OK; physical check |
| 8 | Heatsink clearances | **Three problems with the heatsinks assumed in the thermal model** (section 3.2). Not a PCB error; it changes the thermal budget | Physical check; owner decision on parts |
| 9 | Transformer footprint and mounting (T101) | Six-pad binocular footprint (pads 1.9 mm, 0.9 mm drill) with two 1.6 mm NPTH locators. It takes every candidate (T1 worksheet); no tracks under the core (RF review). The mains transformer T601 is off-board | OK; candidate still to be wound |
| 10 | Mains isolation, creepage and clearance | **No mains on the PCB.** J601 receives the floating transformer secondary (about 48 V peak worst case at high mains). The highest DC rail is about −48 V. An outer-layer check at the IPC-2221B uncoated value for 31–50 V (0.6 mm) was run on the nets above 30 V (section 3.3). Primary-side safety (fuse, earth, switch, enclosure) is outside the PCB and remains a **not-authorised** item | See 3.3 |
| 11 | Mounting holes and chassis clearances | Six M3 plated holes (MH1–MH6: four near the corners, two along the rear edge) and two clamp-bar holes. No part within 5.5 mm of a hole centre except K706 (4.4 mm from MH6) and R511 (4.9 mm from HB2): clear of an M3 head (2.75 mm radius) and a 5.5 mm hex standoff (3.2 mm to the corners). The ten BNC jacks overhang the rear edge by 25.4 mm by design. The TO-220 parts stand at the right edge for the regulator bracket | OK |
| 12 | Schematic-to-PCB parity | KiCad 9.0.3 DRC with schematic parity: 0 violations, 0 unconnected pads, 0 footprint errors. ERC 0 / 0. The board's only changes since rc2 are MPN text fields | OK |
| 13 | REF / OPT population consistency | `verify_pop_e4.py`: R112 / R115 / R116 correct in every artifact (PASS). BOMs, placement files, population map and shopping list are all generated from one source | OK |

### 3.1 Component dimensions against footprints (published data, December 2026)

| Part | Published body / pitch | Footprint | Result |
| --- | --- | --- | --- |
| KEMET C320 / C315 discs | 5.08 × 3.18 mm body, 2.54 mm pitch | C_Disc 3.8 × 2.6, 2.5 mm | Pitch OK; body larger than outline: dry-fit the crowded areas |
| WIMA MKS2 63 V 0.047 / 0.1 µF | 2.5 × 6.5 × 7.2, PCM 5 | C_Rect L7.2 W4.5 | OK |
| WIMA MKS2 63 V 0.47 µF | 3.5 × 8.5 × 7.2, PCM 5 | C_Rect L7.2 W4.5 | OK |
| WIMA MKS2 63 V 2.2 µF | 7.2 × 13 × 7.2, PCM 5 | C_Rect L7.2 W7.2 | OK |
| Panasonic EEU-FR1H470 (C612) | 6.3 × 11.2 mm, 2.5 mm leads | CP D8 P3.5 | **Mismatch, not blocking:** form the leads, or choose an 8 mm / 3.5 mm 47 µF ≥ 50 V part |
| Panasonic EEU-FC1J222 | 18 mm, 7.5 mm pitch | CP D18 P7.5 | OK |
| KEMET EC2-12NU | 15 × 7.5 × 9.4 mm DIP | Relay_DPDT_Kemet_EC2 | OK (library footprint) |
| TO-39 cans | 8.5–9.4 mm flange, 5.08 mm pin circle | TO-39-3 | OK |
| Not checked against a data sheet in this session | Fastron SMCC / Bourns 78F chokes, Vishay PR01 / PR02 / AC05, BNC 031-5431-10RFX, RXEF250 pitch (already flagged in the BOM) | — | Dry-fit before soldering |

### 3.2 Heatsink and clamp-bar clearances (audit, courtyards and assumed heights)

1. **Q102 / Q103.** The centres are 13.0 mm apart. Q102's case is at VP and Q103's case is at GND. With 12.7 mm OD push-on heatsinks
   (the smallest common finned TO-5 / TO-39 type) the gap between the heatsinks is 0.3 mm, below the 1 mm the mechanical drawing requires.
   Larger heatsinks overlap; their anodising is not insulation, so touching heatsinks would short the rail. Options, owner's choice, no
   PCB change:
   - (a) a sleeve-type heatsink of 9.5 mm OD on each (about 3.5 mm gap) — **chosen by the owner 2026-12-17: Boyd 311505B00000G (rc2b)**;
   - (b) a heatsink on one transistor only;
   - (c) Kapton-wrapped 12.7 mm heatsinks, which is not recommended.

   The thermal model's 60 °C/W sink is therefore not assured. On the open bench at 25 °C, with R_thJC 60 and about 80 °C/W heatsinks,
   the calculation gives Q102/Q103 junctions of about 87 °C (OPT) and 96 °C (REF), inside the 100 °C target. In a sealed box at 40 °C
   they are about 115 °C and 130 °C, outside it.
2. **Q101.** The star heatsink of mechanical drawing sheet 2 (about 15.6 mm OD) collides with C104 (5.5 mm from the centre, 7.4 mm
   tall), TP7 (3.2 mm) and R104 (3.4 mm). Only a sleeve of 9.5 mm OD or less fits, or no heatsink. Q101 dissipates about 0.33 W (OPT).
   Without a heatsink the junction calculates to about 80–95 °C on the open bench, using a still-air TO-39 R_thJA of about 175 °C/W
   (assumed). **Measure it.**
3. **Clamp bar.** The bar keep-out is y = 218 ± 6 mm. The eight 2 W emitter resistors (vertical PR02) have courtyards reaching 0.5 mm into it.
   Their bodies (3.9 mm diameter) come within about 0.05 mm of the bar edge. Before assembly either trim the bar edge on the resistor side
   by 0.5 mm (half-width 5.5 mm leaves a 0.9 mm wall at the 9.2 mm bores) or lean the resistors 1 mm outward. Fences FN1–FN3 cross the
   band by design (they stop 1 mm short of the bar). **Owner decision 2026-12-17: keep the original bar and form the leads outward**
   (rc2b final-prep section 3).

### 3.3 Outer-layer clearance for nets above 30 V

The nets checked (outer layers) were /AC1, /AC2, /ACF, /RNEG, /RNF, /PRE, /PREB and /QE, against the IPC-2221B B2 uncoated external
value for 31–50 V (0.6 mm). This is a stricter value than needed where solder mask covers the copper: B4 coated gives 0.13 mm.

Script: `hv_geom_e4.py` (KiCad 9 geometry export) and `hv_clearance_e4.py`; output in `hv_clearance_e4.txt`.

- **Pairs below 0.6 mm:** 104 copper pairs on F.Cu / B.Cu.
- **Minimum:** 0.22 mm, between the pads of the empty TO-92 position Q603, whose pads sit only a few volts apart.
- **Closest pairs with a large voltage between them:** AC / RNEG / PRE pads to the masked GND pour, at 0.30 mm (the zone clearance
  rule).
- **Applicable IPC-2221B values for 31–50 V:**
  - 0.13 mm for component terminations (A6);
  - 0.13 mm for masked conductors (B4);
  - 0.6 mm only for bare conductor to bare conductor (B2).
- **Result:** every pair meets 0.13 mm. The board carries nothing above about 50 V (no mains), so this is a functional-clearance
  question, not a safety-isolation one.
- **Verdict: no fabrication block.** Keep the board clean and dry, and wash off flux residue near the bridge and the regulators.
- **Not done:** a full DRC run with a 0.6 mm custom rule was abandoned. It ran for over 25 minutes without finishing, and the geometric
  check above replaced it.

## 4. Errors found and corrections made

### 4.1 Fabrication-blocking errors

None found.

### 4.2 BOM part-number error (corrected; no design change)

The 0.1 µF film positions (C201 … C501, C205 … C506, 12 parts) carried **WIMA MKS2C041001A00**. In WIMA's numbering that is
**1.0 µF**, not 0.1 µF. The schematic value (0.1 µF) was right; only the part-number text was wrong. Corrected to **MKS2C031001A00**
(0.1 µF 63 V, 2.5 × 6.5 × 7.2 mm). The 0.47 µF and 2.2 µF size letters were corrected to **MKS2C034701C00** and **MKS2C042201K00**.
The change touched `design_e4.py`, the schematic, the PCB MPN fields (37 text fields, no copper), the BOMs and the shopping list. ERC is
0 / 0, DRC with parity is 0 / 0 / 0, and the population check passes.

## 5. PCB fabrication specification

`docs/amc21-revE4-pcb-fab-spec.md`: mandatory requirements (M1–M17), optional preferences, and compatibility with JLCPCB, PCBWay and
OSH Park.

## 6. Genuine 2N5160 and 2N3866 quantities

| | Fitted, OPT board | Fitted, REF board | Characterisation stock | Replacement spares | **Recommended purchase, OPT only** | **With the REF board** |
| --- | --- | --- | --- | --- | --- | --- |
| 2N5160 (Q101, Q102) | 2 | 2 | 2 (choose Q102 against Q103; keep a measured reference part) | 2 | **6** | **10** |
| 2N3866 / 2N3866A (Q103 + eight followers) | 9 | 9 | 3 (V_BE / h_FE grouping, one reference part) | 3 | **15** | **24** |

Incoming inspection (sourcing document §3) applies to every part. 2N5160 has no franchised source found: buy from one lot, keep the
seller's paperwork, and test h_FE, V_BE and C_ob or f_T if possible before fitting. The Monte Carlo (section 1.2) shows flatness is
sensitive to the 2N5160's characteristics, so the measured parts should be compared with the two simulation model sets.

## 7. Cost estimate (ESTIMATE — not a quote; nothing ordered)

`hardware/amc21/COST_amc21_e4_estimate.csv`, generated by `cost_e4.py` from the design source. Unit prices are small-quantity
estimates in US dollars. A few were seen on distributor pages in this session: 2N3866 about $2.94, 2N5160 $15–29 from non-franchised
sellers, EC2-12NU about $2.5–3. Shipping, tax and import duty are excluded.

| Item | Estimate (USD) |
| --- | --- |
| Bare PCBs: JLCPCB 5 pcs | about 120 (80–180) + shipping |
| Bare PCBs: PCBWay 5 pcs | about 180 (120–260) + shipping |
| Bare PCBs: OSH Park 3 pcs (101.4 sq in × $10, published rate) | about 1,014 |
| Two-output OPT prototype (parts + mechanical, no PCB) | about 276 |
| Four-output OPT prototype | about 301 |
| Complete eight-output OPT prototype (no transformer, no enclosure) | about 346 |
| Optional REF comparison board (parts; PCB from the same order) | about 328 |
| Transistor characterisation and spare stock (section 6) | about 138 |
| Required bench accessories (DC blocks, terminations, load, thermometer, RG-58 stubs) | about 162 |
| Optional bench accessories (larger floating supply, LF generator, calibrated noise source) | about 440 |

## 8. Open-bench prototype mounting (no custom enclosure)

- **Base plate:** a flat aluminium sheet, about 350 × 260 × 2–3 mm, or 12 mm plywood with a bonded aluminium sheet on top. It is the
  ground reference and the heat spreader. Mount the PCB on the six MH holes with **10 mm M3 metal standoffs** (MH plated pads = GND).
- **Earthing (CORRECTED in rc2b, `amc21-revE4-rc2b-final-prep.md` section 5):** the plate is board GND, and it sits at protective-earth
  potential whenever an earthed instrument is connected. That is expected. Never connect an earthed ground to a negative rail, and
  never defeat protective earth.
- **Regulator bracket:** a 25 × 25 × 3 mm aluminium angle at the right edge, bolted to the plate, carrying Q601, U601 and U602 on
  separate insulating pads and shoulder washers. Each tab is at a different negative potential; check each tab to the bracket with the
  ohmmeter (open circuit) before power-up.
- **Clamp bar:** the split 6061 bar over the eight followers, bolted through HB1 / HB2 to the plate (bar = GND). Original bar; form the PR02 leads outward (rc2b section 3).
- **BNC jacks:** they overhang the rear edge; support the edge with a strip of angle under the jacks so cable strain does not lift the
  pads. Use short adapters, not long heavy cables hanging from the jacks.
- **Input:** a two-way screw terminal or banana posts on a small insulated bracket feeding J601 with 0.75 mm² wire, labelled as the
  floating DC input. No mains wiring or transformer on the plate (mains operation not authorised).
- **Covers:** an optional clear polycarbonate cover on 25 mm standoffs keeps fingers and probes off the rails and stops draughts during
  thermal tests. Record whether it is fitted, because it changes the thermal results.
- **Thermal tests:** run them open first, then with the cover. Record the ambient. Calculated junction temperatures from measured
  dissipation and case temperature, with the 100 °C target, as in rc2 package section 12.

## 9. Retained unresolved requirements (none closed by this work)

- **Stability:** stability matrix S1–S9 (physical). The simulation screen is not proof.
- **Thermal:**
  - the Q102 / Q103 and Q101 heatsink choice (section 3.2);
  - can-to-bar resistance;
  - every junction temperature calculated from measured dissipation and case temperature.

  The sealed-box estimates exceed 100 °C.
- **Flatness:** measured against REF 0.25 dB and OPT 0.40 dB provisional. The simulation exceeds 0.40 dB only with the alternative 2N5160 model.
- **NF, IIP2 / IIP3, isolation, overload thresholds:** unmeasured.
- **T1:** not wound or measured.
- **Genuine 2N5160:** not in hand.
- **Dry-fit checks:** C612 leads, KEMET disc bodies, clamp bar against the PR02 resistors, heatsinks, TO-39 orientation.
- **Mains:** safety review; mains operation not authorised.
- **Copper review:** human review of the copper, assembly drawings and RF review plots before fabrication (readiness item 5).
- **Bench supply:** the B&K 1652 limits (step 2.6 and the 8-output stage need a larger supply).
