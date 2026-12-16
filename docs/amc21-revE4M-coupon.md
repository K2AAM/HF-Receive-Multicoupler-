# AMC-21M connector characterisation coupon CPN-01: design and review-only fabrication package

Branch `amc21-revE4-M`. **PRELIMINARY — NOT RELEASED — NOT ORDERED.** This is the first standalone fabrication candidate, prepared for
the owner's review. Ordering it needs the owner's separate approval and the release checks in section 7.

Supersedes the outline in `amc21-revE4M-fixtures.md` section 1 (CF-01), which stays valid for the method.

Generator: `hardware/amc21m/coupon/make_coupon.py` (KiCad 9.0.3 pcbnew). Boards are in `hardware/amc21m/coupon/boards/`. The review
package is `hardware/amc21m/coupon/CPN-01_fab_REVIEW_NOT_RELEASED.zip`.

## 1. Purpose

Replace the estimated type 2C connector and card-ground parasitics in `sim/tmc/mod2_e4m.py` with measured ones before any layout is
frozen. The quantities are:

| Parameter | Current estimate |
| --- | --- |
| Pin series L | 6 nH |
| Pin shunt C | 0.8 pF |
| Shared card-ground L | 1.5 nH |
| Supply-group L | 4 nH per contact |
| RF-pin coupling C | 0.05 pF |
| Coupling coefficient k | 0.03 |
| Rear-plate bond | 3 nH |

The coupon also checks the connector-to-board escape geometry that the production cards will use.

## 2. Boards and structures

All three boards share these choices:
- 4 layers, 1.6 mm: F.Cu signal / In1 GND / In2 GND / B.Cu GND.
- Stackup class JLC04161H-7628: 0.21 mm prepreg to In1, εr about 4.4.
- RF lines are 50 Ω GCPW: **0.36 mm track, 0.30 mm gap (ESTIMATE: to be set with the fabricator's impedance calculator before
  release)**, with via fences every 2 mm.
- **Amphenol RF 132134 vertical SMA** on every port. Edge launches were rejected because on the 160 mm card they would sit in the
  Eurocard guide strips. Using the same launch everywhere lets the 2X-THRU de-embed all of them.

| Board | Size | Structures |
| --- | --- | --- |
| **CPN-C card** | 160 × 100 mm (3U Eurocard) | Harting 09 23 148 6921 class male angled type C/2 (KiCad DIN41612_C2_3x16_Male_Horizontal). See the card-structure table below |
| **CPN-B backplane** | 120 × 96 mm | Harting 09 23 248 6824 class female straight. Matching SMAs for b4 / b6 / b10 / b11. **GND-L transfer port pair:** b8 → J8, b12 → J9. **SUP shunt-through:** a1 → J6 and a2 → J7, with a1–c2 joined. Two M2.5 holes for the frame angle that brings the card's rear bond back to backplane ground |
| **CPN-CAL** | 140 × 110 mm | 2X-THRU (2 × 15 mm launch); LINE = 2X-THRU + 83 mm (TRL line, 90° at about 500 MHz, usable about 110–890 MHz); THRU-REF (90 mm, no connector: the connector-free reference); SHUNT-REF (0 Ω 0402 to ground at the midpoint: reference for the shunt and transfer methods); REFLECT-SHORT (0 Ω 0402) and REFLECT-OPEN |

**CPN-C card structures** (production pin allocation):

| Pin(s) | Structure | Port |
| --- | --- | --- |
| b4 | PIN | SMA J4 |
| b6 | XT, the production neighbour with GND b5 between | SMA J5 |
| b10 / b11 | ADJ, adjacent pins with no ground between: worst-case coupling | SMAs J2 / J3 |
| **b8 and b12** | GND-L: both tied to the card ground at the pins | — |
| a1–c2 | SUP: supply group shorted to ground by 0 Ω R1 at the local decoupling position | — |
| Rear end | BOND: two M2.5 plated holes for the rear-plate bond | — |

**Why GND-L is a 2-port transfer measurement.** With b8 and b12 both tied to the card ground on CPN-C:
- Z11 = jω(L_pin + L_gnd);
- **Z21 = jω L_gnd** (the shared card-ground inductance, the quantity that couples cards in the stability model).

A one-port shunt-through at b8 alone measures L_pin + L_gnd and cannot separate them. Section 4 shows that subtracting a separately
measured pin inductance does not reach the needed accuracy.

**Escape geometry.** Each RF trace leaves its row-b pad diagonally to the centre of the b / c pad quad, then runs straight out between
the row-c ground pads. That clears the pads by 0.35 mm. The production cards are intended to use the same escape, so the coupon
measures it rather than an idealised launch.

**Known limitation.** On CPN-C the b10 / b11 lines run about 12 mm side by side, 2.54 mm apart, before they diverge. That board
coupling adds to the connector coupling.
- Estimate: well below the connector term with the via fence between the lines.
- Not verified. **Review item:** add an XT-REF pair (same geometry, no connector) to CPN-CAL before release, or accept the bound.

## 3. DRC (KiCad 9.0.3; reports in `boards/*.drc.rpt`; nothing suppressed, no custom rules)

| Board | Errors | Warnings and their disposition |
| --- | --- | --- |
| CPN-B | 0 | 0 |
| CPN-C | 0 | 2 × silk_edge_clearance: the connector's own footprint silkscreen crosses the board edge, which is expected for an angled DIN connector at the edge. Accepted; the fabricator clips silk at the edge |
| CPN-CAL | 0 | 1 × track_dangling: the REFLECT-OPEN standard is an open-ended line by design. Accepted |

There are no unconnected pads and no footprint errors. **Not checked:**
- the KiCad footprints against Harting's own drawings;
- the board-edge position of the angled connector (placed at the footprint's "Board edge" mark, local y = −4.8 mm).

Both are release checks.

## 4. Can the SV4401A resolve what the model needs? (Monte Carlo arithmetic, `sim/tmc/coupon_resolution_e4m.py`)

**Published SV4401A figures:** 50 kHz–4.4 GHz, S21 dynamic range 75 dB, S11 dynamic range 50 dB.

**Assumed after SOLT calibration and 2X-THRU de-embedding** (not specifications):

| Error term | Assumed value |
| --- | --- |
| Directivity | −40 dB |
| Source / load match | −35 dB |
| Tracking | ±0.1 dB / ±1° |
| Noise floor | −75 dB |
| Launch de-embedding residual | −35 dB |
| Board leakage | −65 dB |
| Connector re-mating spread | ±3 %, averaged over three insertions |

The "needed" tolerance is set from the E.4-M sensitivity runs: a factor of 1.3 on all connector parasitics moves the screen by less
than 0.01.

| Quantity (true value assumed) | Method | 95 % interval of the fitted value | Needed | Resolved? |
| --- | --- | --- | --- | --- |
| Pin series L (6 nH) | 2-port Y-parameters, 100–500 MHz | 5.4–6.6 nH | ±1.5 nH | **yes** |
| Pin shunt C (0.8 pF) | same | 0.59–1.00 pF | ±0.25 pF | **yes** (marginal) |
| Shared card-ground L (1.5 nH) | **transfer Z21**, 30–300 MHz | 1.45–1.56 nH | ±0.4 nH | **yes** |
| — same quantity, one-port minus a separately measured pin L | (not used) | 1.0–2.0 nH | ±0.4 nH | **no**: why the 2-port structure exists |
| Supply group, effective (0.7 nH) | shunt-through | 0.67–0.73 nH | ±0.3 nH | yes |
| RF-pin coupling C (0.05 pF) | \|S31\| on two through lines, 100–500 MHz (−62 dB at 100 MHz, −48 dB at 500 MHz) | 0.045–0.056 pF | ±0.03 pF | yes, **if** the board leakage is −65 dB or better (measure it on CPN-CAL / with the pair unmated) |

**Conclusion (arithmetic, on stated assumptions).** The SV4401A should resolve every quantity the stability model needs, with the
transfer-impedance GND-L structure.

The weakest points:
- the pin shunt C;
- the coupling measurement's dependence on the fixture's own leakage.

The assumed residual errors must be checked on the day: measure the 2X-THRU and THRU-REF after calibration, and the residual
directivity with a good load.

## 5. Measurement procedure (summary)

1. **Calibrate.** SOLT at the cable ends, IF bandwidth ≤ 1 kHz, 10–1000 MHz plus a low-frequency sweep from 50 kHz. Check: THRU-REF S21
   is within the expected loss, and |S11| of a good load is below −40 dB.
2. **De-embed.** Measure 2X-THRU and use it to remove the launches (IEEE P370-style split). Cross-check the de-embedded THRU-REF against
   a pure GCPW line of the same length, and check LINE against TRL over 110–890 MHz.
3. **Mate.** Mate CPN-C into CPN-B at right angles, with the card supported and the rear bond **open**. For each structure, take three
   mate / unmate cycles.
   - PIN (b4: J4 card ↔ backplane J2) and XT (b6), 2-port each; then b4 / b6 as a 4-port pair (two 2-port sweeps, others terminated).
   - ADJ (b10 / b11) likewise.
   - **GND-L: J8 / J9 2-port, with every CPN-C SMA cable REMOVED.** Cable shields would otherwise add a parallel ground return.
   - SUP: J6 / J7 with R1 fitted (0 Ω), then with R1 open as the reference.
4. **Bond.** Repeat GND-L with the rear bond fitted: card holes H1 / H2 → aluminium angle → backplane holes, M2.5, torque as the
   enclosure document. The change in Z21 is the bond's contribution.
5. **Report.**
   - The fitted values, with the spread over the three matings and the fit residual.
   - The values written into `mod2_e4m.OPTIONS` / `REAR_PLATE_L`.
   - A re-run of the stability screen, the tolerance Monte Carlo (`tol_8hp_e4m.py`) and the 2/4/8-output runs with the measured
     values.

## 6. Bill of materials (coupon set; prices to be confirmed, nothing ordered)

| Part | Qty | Note |
| --- | --- | --- |
| Harting 09 23 148 6921 (male angled, type 2C) | 1 (+1 spare) | as `amc21-revE4M-connectors.md` |
| Harting 09 23 248 6824 (female straight, type 2C) | 1 (+1 spare) | |
| Amphenol RF 132134 vertical SMA | 4 (CPN-C) + 8 (CPN-B) + 10 (CPN-CAL) = 22 | |
| 0 Ω 0805 (CPN-C R1), 0 Ω 0402 (CPN-CAL R1 / R2) | 1 + 2 | |
| M2.5 screws, nuts, aluminium angle about 15 × 15 × 1.5 mm, 100 mm long | 1 set | rear-bond path |
| PCBs, 4-layer, 1.6 mm, ENIG | 3 designs | quote only when released |

## 7. Release checks (all open; owner approval needed after them)

1. Set the track width and gap from the fabricator's impedance calculator for the chosen stackup; regenerate.
2. Check both connector footprints and the CPN-C board-edge position against the Harting drawings.
3. Set THRU-REF to the final mated GCPW length of CPN-C + CPN-B (now 90 mm, EST).
4. **Add the XT-REF structure to CPN-CAL (owner decision, 2026-12-16: required before release; section 2).**
5. Re-run DRC; regenerate the package; change NOT RELEASED to a release mark only with the owner's approval.
