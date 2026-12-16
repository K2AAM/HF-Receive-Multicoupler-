# AMC-21M (E.4-M) — module interface specification, connector selection and enclosure concept

Branch `amc21-revE4-M`. Status: **concept and interface study, before any PCB dimension or connector footprint is committed.**
Everything here is either published data (named), geometry estimates (marked *est.*), arithmetic, or simulation
(`sim/tmc/mod_e4m.py`, `thermal_e4m.py`). Nothing has been built or measured. The TMC AMC-21C RF circuit, as used in E.4, stays
authoritative; no RF architecture change is proposed.

## 1. Assemblies

| Assembly | Function | Carries | Form |
| --- | --- | --- | --- |
| **PSU-01** | Internal 120 VAC 60 Hz linear supply | Transformer, bridge, bulk capacitors, F602, Q601 / U601 / U602, crowbar, D611 clamp (E.4 section 35 values) | Board on the left side wall, regulators bolted to the wall; mains compartment segregated by an earthed partition |
| **FE-01** | Antenna A/B, power-off bypass, disconnect, 10 dB pad, clamps, AM band-stop, 2 MHz high-pass, fixed FM-reject low-pass | E.4 stage-2 front end (K701–K707), overload sense | Rear-loading card, ANT A / ANT B BNCs on its rear plate |
| **PA-01** | TMC complementary preamplifier (T1, Q101 2N5160, Q102 / Q103) | E.4 preamplifier incl. R112 220 Ω, Q1 damping options, D102–D104, T1 footprint for all candidates | Rear-loading card; TEST IN (J2 equivalent) on its rear plate |
| **BP-01** | Symmetric distribution backplane | DIST node, R190 / R191 12 Ω, half lines A / B, pair feed links, absent-pair dummy-load positions, supply bus, control bus | Vertical board across the chassis, about 60 mm behind the front panel |
| **DA-02** ×4 | Identical dual-output 2N3866 amplifier | One E.4 output pair: two followers, bias, emitter loads, 47 Ω outputs, couplings, bottom-side reverse-VBE clamps, two BNCs, bias test jacks | Rear-loading card, BNCs on its rear plate |
| **CTRL-01** | Relay drive, overload, mute, undervoltage | E.4 stage-2 logic (U801 / U802, TL431, timing), MUTE input | Rear-loading card (MUTE jack on its plate) |
| **FP-01** | Front-panel controls and indicators | Toggles, RESET, FILTER rotary, LEDs, harness to BP-01 | Panel-mounted parts, wired harness (no board needed) |

**Card format (proposed):** 160 mm deep × 70 mm tall, 1.6 mm FR-4 (the DA-02 four-layer like E.4, so the follower layout transfers
unchanged), rear-loading into card guides, 6 HP (30.48 mm) pitch. 9 slot positions are available behind a 126 mm PSU zone: FE, PA,
4 × DA, CTRL and two spares (room for the optional 12-output study, section 9).

## 2. Connector families compared

| | **A. 0.156 in (3.96 mm) card edge** (EDAC 305/306, Vishay EBT156, Sullins) | **B. DIN 41612 type C** (Harting 09 03, TE, ERNI), half size, 2.54 mm | **C. DIN 41612 type M (mixed)** with 50 Ω coax contacts (Harting 09 03 000 6160 / 6260) |
| --- | --- | --- | --- |
| Availability / cost | Many sources, a few US$ per connector; card needs no mating part (gold edge fingers) | Many sources; 32- to 96-way, a few to ~US$15 each half | Housings plus coax contacts at roughly £9–10 each per gender (RS, 100-pack pricing); fewer sources |
| Contact resistance | 10 mΩ max (EDAC 305/306) ; 30 mΩ at rated current (Sullins, Vishay) | ≤ 15–20 mΩ (Harting, class C2) | ≤ 10 mΩ inner, ≤ 3 mΩ outer (coax contact) |
| Current | 5 A per contact (EDAC, Vishay) ; Sullins 3 A one contact energised | 2 A per contact | 1.4–1.5 A per coax contact; signal contacts as type C |
| Loop inductance / capacitance, RF pin between grounds (*est.*) | ~12 nH / ~1.2 pF (long bellows contact plus edge finger) | ~8 nH / ~0.8 pF (G-S-G, about 12 mm path) | ~1–2 nH / ~0.3 pF (coaxial, 50 Ω; return loss > 19–25 dB at 1 GHz per Harting) |
| Ground allocation | Every other finger can be ground; both sides of the card | Rows a and c as ground beside a row-b signal, or a full ground row | Coax shell is the RF ground; plus signal contacts for supply |
| Retention | Friction only; needs card retainers or rear-plate screws | Two-part connector, insertion ≤ 90 N, withdrawal ≤ 60 N (Harting, 96-way); rear-plate screws hold it | As B |
| Keying | Polarising keys between or on contacts | Coding pins in the female (loss of a contact) or side coding (no loss) | As B |
| PCB thickness | Fixed: 1.37–1.78 mm card (edge fingers); hard gold edge plating | Any (male connector soldered to the card) | Any |
| Serviceability | Edge fingers wear; ≥ hundreds of cycles; no part to replace on the card | ≥ 400 mating cycles (performance level 2, IEC 60603-2); replaceable connector halves | As B; coax contacts replaceable |
| RF ≤ 50 MHz, stability to UHF | Usable in band; the highest parasitic (section 3) | Good (section 3) | Best; effectively transparent |

**Recommendation: B, DIN 41612 type C, half size (16 positions × 3 rows = 48 contacts), Harting 09 03 or equivalent,** with every RF
signal on row b between ground contacts on rows a and c at the same and the two neighbouring positions (5 grounds around each RF pin),
supply pins grouped at one end, the control bus at the other. **Option C (type M with coax contacts) is kept as the fall-back** for the
DIST and BUS paths if measurement shows the flatness or isolation degrading more than predicted. A is rejected: it is the most
parasitic, its card thickness is fixed, and retention and wear are worse.

### Pin allocation (all cards, 48-way C/2, positions 1–16, rows a b c)

| Positions | DA-02 | PA-01 | FE-01 | CTRL-01 |
| --- | --- | --- | --- | --- |
| 1–2 | VMO (−24 / −27 V) on a1 b1 c1 a2 b2 c2 (6 contacts, 2 A each, 0.12 A used) | VP (preamp rail) | URLY (relay rail −12 V) | VLOG, URLY |
| 3 | GND a3 b3 c3 | GND | GND | GND |
| 4 | GND a4 c4, **BUS (RF in) b4** | GND a4 c4, **PA IN (from FE) b4** | GND a4 c4, **FE OUT b4** | — |
| 5 | GND a5 b5 c5 | GND a5 b5 c5 | GND | GND |
| 6–7 | GND, b6 / b7 reserved | GND a6 c6, **PA OUT → DIST b6**, GND a7 b7 c7 | GND a6 c6, **BYPASS RF (to DA #1, OUT 1 power-off bypass) b6** | — |
| 8–13 | Bias sense (EO1, K1, EO2, K2) for a remote bias meter, BYP RF in (slot 1 only) with grounds | VP, Q1 test points | Relay coils KC1–KC7, clamp sense CLS, OVS | Relay drive, KC1–KC7, OVS, MUTE, GATE, RESET |
| 14–16 | Coding pins (slot-unique), GND | Coding | Coding | Coding |

Coding pins make each slot accept only its card type (DA-02 cards are interchangeable among the four DA slots, but cannot enter the PA,
FE or CTRL slots). The power-off bypass (E.4 K705 / K706) keeps its function: FE-01 sends the bypassed antenna on backplane line BYP to
DA-02 slot 1, whose K706 position is populated only in slot 1 (same PCB; option fitted per slot, written on the card's rear plate).

## 3. Interconnect parasitics, simulated before layout

`sim/tmc/mod_e4m.py` inserts the connector (loop L, half the pin C each side) at FE→PA, PA→DIST and DIST-half-line→each DA card
(plus a backplane trace at 0.30 nH/mm), then runs the E.4 metrics. OPT = 24 V / 45 mA, R112 220 Ω, all reverse-VBE clamps; REF = TMC
values, R112 220 Ω. Backplane trace 40 mm unless stated. **Simulation only; connector values are estimates.**

| Assembly / interconnect | Gain 7 / 30 MHz | Flatness 1–30 MHz | S11 / S22 | Isolation same / next card | Peak above band | NF 1 / 7 / 30 MHz |
| --- | --- | --- | --- | --- | --- | --- |
| OPT, E.4 monolithic | +2.14 / +2.24 dB | 0.14 dB | −14.9 / −27.6 dB | 43 / 45 dB | +2.2 dB @ 33 MHz | 12.1 / 12.2 / 13.8 |
| OPT, type M coax | +2.14 / +2.24 | 0.14 | −14.8 / −27.7 | 44 / 45 | +2.3 @ 33 | 12.1 / 12.2 / 13.7 |
| **OPT, type C G-S-G** | +2.15 / +2.35 | **0.25** | −14.9 / −27.5 | 43 / 44 | +2.4 @ 35 | 12.1 / 12.2 / 13.8 |
| OPT, 0.156 in card edge | +2.15 / +2.43 | 0.32 | −15.0 / −27.5 | 42 / 44 | +2.5 @ 36 | 12.1 / 12.2 / 13.8 |
| OPT, pessimistic 25 nH / 2 pF | +2.16 / +2.67 | 0.56 | −15.1 / −27.2 | 41 / 43 | +3.1 @ 50 | 12.1 / 12.2 / 13.8 |
| REF, E.4 monolithic | +2.20 / +2.17 | 0.04 | −13.5 / −15.7 | 43 / 44 | +2.2 @ 34 | 12.2 / 12.3 / 13.7 |
| REF, type C G-S-G | +2.20 / +2.28 | 0.08 | −13.4 / −15.7 | 42 / 43 | +2.3 @ 36 | 12.2 / 12.3 / 13.7 |
| REF, 0.156 in card edge | +2.21 / +2.36 | 0.17 | −13.5 / −15.7 | 42 / 43 | +2.6 @ 52 | 12.2 / 12.3 / 13.7 |

**Degradation caused by modularisation (type C):** a 30 MHz gain rise of 0.1 dB (series L resonating with the card-side capacitance
near 50 MHz), OPT flatness 0.14 → 0.25 dB (exactly at the ≤ 0.25 dB objective, so no margin left), isolation −1 dB. S11, S22 and NF
unchanged. Card edge would break the flatness objective (0.32 dB). Type M coax removes the degradation entirely.

**Stability (nine-jack scaled-norm screen, 20–600 MHz, four transistor model cases; < 1 = pass):**

- With the front end in place the norm sits at 0.998–0.999 above about 300 MHz in **every** case, monolithic included. The cause is the
  front end's lossless stopband, which reflects almost totally. No case has a point above 1. The screen cannot show margin here.
- Without the front end (antenna jack straight into T1, the E.4 section 24 basis), the screen does discriminate, and every case still
  passes. The worst case is the slow ('limits') 2N3866 near 74–90 MHz:

  | Assembly | Monolithic | Coax (type M) | Type C | Card edge | Pessimistic |
  | --- | --- | --- | --- | --- | --- |
  | REF, worst norm 30–300 MHz | 0.922 | 0.926 | 0.942 | 0.950 | 0.960 |
  | OPT, worst norm 30–300 MHz | 0.979 | 0.979 | 0.980 | 0.984 | 0.988 |

  Longer backplane runs (80 / 160 mm, card edge, OPT) give 0.985 / 0.984: trace length is not the driver.
- **Conclusion:** connector inductance spends some of the stability margin at 74–90 MHz but does not remove it in any modelled case.
  This is not proof of stability. The E.4 R112 stepping matrix must be repeated on E.4-M hardware (section 10), and the E.4 stability
  result does not carry over by itself.

**Not modelled yet:** ground-contact sharing between RF and supply return (each RF pin has its own grounds by the pin allocation above),
card-to-card radiated coupling, supply-pin inductance (each card keeps its local decoupling, as in E.4), the bypass line. To do before
layout: a 3-D estimate of the chosen connector's loop L from the Harting drawing, and a check that the DIST node's two 12 Ω feeds see
equal backplane lengths (symmetry rule, section 4).

## 4. Backplane symmetry rules (BP-01)

- DIST (PA OUT) enters at the backplane centre; R190 and R191 sit within 5 mm of it, mirror-imaged.
- Half line A feeds DA slots 1 and 2, half line B slots 3 and 4. Each half is a 50 Ω microstrip over a solid ground plane, **equal
  length to within 1 mm**, slots placed symmetrically about the DIST point. (E.4 board: 77.9 / 78.1 mm.)
- Pair feed links (E.4 L2x9) and the absent-pair dummy-load positions sit on the backplane at each DA connector, so a slot can be left
  empty with a defined load (E.4 staging rule: populate 1 and 3 for four outputs).
- Ground: one continuous plane, connector ground pins straight into it, stitching vias between every RF connector position.

## 5. Front-panel selector (FP-01)

See `amc21-revE4M-selector.md`: a 2-pole 4-position break-before-make rotary switch (Grayhill 71-series class, 250 mA, 30 VDC) drives
the existing K703 (AM) and K704 (HP) coils through DC only. No diodes are needed, and no RF goes to the panel.

## 6. Enclosure

**Candidate:** Hammond RM2U1913VBK. It is 2U, 88.9 × 421.6 × 330.2 mm, extruded aluminium with 3.2 mm front and rear panels and
vented top and bottom; it is stocked by distributors. A 19-inch, 2U, 3 mm black overlay front panel carries the handles and engraving.
The supplied rear panel is machined into the card frame.

**2U is feasible.** All of the following fit inside the 2U height:
- cards 70 mm tall in Vector / Bivar-type cut-to-length card guides;
- half-size DIN 41612 connectors (41 mm long on a 70 mm card edge);
- a 56 VA toroidal transformer (about 80 mm diameter × 40 mm) in the PSU zone;
- 2N3866 cans with clamp blocks, 15–20 mm above the card.

**Thermal** (`thermal_e4m.py`, arithmetic with the E.4 heat-transfer coefficient, not measured):

| 40 °C room | Chassis / internal air | 2N3866 Tj, TMC-style star fin per can | 2N3866 Tj, two-can clamp block per card to its rear plate |
| --- | --- | --- | --- |
| 2U, top / bottom free (or 1U vent gap above and below in the rack) | REF 48 °C, OPT 46 °C | REF 113 °C, OPT 88 °C | REF 85 °C, OPT 70 °C |
| 2U, top / bottom shaded by neighbouring units | REF 64 °C, OPT 57 °C | REF 130 °C, OPT 100 °C | REF 102 °C, OPT 82 °C |
| 3U, shaded | REF 56 °C, OPT 52 °C | REF 122 °C, OPT 94 °C | REF 94 °C, OPT 76 °C |

**Heatsinks:** the original TMC-style individual star fins are adequate for OPT (88–100 °C) but too hot for REF (113–130 °C, against the
project's 100 °C design target; rating 200 °C). **Recommended:** a two-can aluminium clamp block per DA-02 card, bolted to the card's
rear plate. The cans are at ground, so no insulators are needed. This keeps every case at or below about 100 °C and makes each card a
self-contained thermal unit, which the shared monolithic clamp bar could not be on a removable card.

**Rack rule:** leave 1U of space (or a vent panel) above and below the unit. In the shaded REF case at a 40 °C room temperature, the
relay ambient (64 °C) is above the 62.7 °C limit that the E.4 section 35.2 coil check allows during a U602 short.

**Mains:**
- IEC C14 inlet with a fuse drawer at the rear (primary fuse), and an M5 protective-earth stud bonded to the chassis.
- The front POWER toggle switches the primary, as on the AMC-21B. Use a mains-rated metal toggle with an insulating boot, and run its
  wiring in the PSU zone only.
- An earthed partition separates the PSU zone from the card cage.
- The front FUSE holder carries the secondary DC fuse (F602 function), so that the AMC-21B FUSE / SPARE look is kept without bringing
  the mains fuse to the front.
- Strain relief on every mains lead; insulated terminals throughout.
- A qualified mains-safety review is required before connection to mains (as E.4 readiness item 15).

**Removal from the rear:** each card's 3 mm rear plate is held by two M2.5 screws into the frame. Unscrew it and the card slides out
of the DIN 41612 on the backplane, with no need to take the instrument out of the rack if the rear of the rack is reachable. No hot
swapping: switch off first. This is engraved on the rear panel.

**Drawings:** `hardware/amc21m/amc21m_panels_concept.pdf` (front and rear panel concepts, dimensioned).

## 7. Test points and independent characterisation

- **DA-02:** EO / K bias tip jacks for both followers on the rear plate (read with the 34401A while the unit is in the rack).
- **All cards:** the E.4 test points kept on the card.
- **Test fixture (to design):** a short backplane section with one DIN 41612 female connector. It provides:
  - an SMA/BNC input into the BUS pin through a 12 Ω resistor (the same source impedance the DA card sees in the instrument), plus the
    absent-pair dummy loads for the other half;
  - a current-limited −24 / −27 V feed with an ammeter link;
  - a ground block.
- **PA-01 fixture:** the same backplane section. It feeds PA IN from 50 Ω, loads PA OUT with the 12 Ω / 6 Ω-equivalent distribution
  network (R190 / R191 into four DA-equivalent loads, 700 Ω ‖ 9 pF each per the E.4 busz2 study), and gives the VP rail through an
  ammeter link.

## 8. Transfer from E.4

The E.4 safety corrections (D611 14 V, R609 / Q603 not fitted, crowbar, D610, F601 / F602, LK8 never fitted) were transferred to this
branch by cherry-pick of `5dfbdac` (recorded as `6ad40f8`) and apply to PSU-01 / CTRL-01 unchanged.

## 9. Optional future study (not designed): 12 or 16 outputs

The rear frame has two spare 6 HP slots, so six DA-02 cards (12 outputs) fit mechanically. The distribution then needs:
- each 12 Ω half line driving three cards, so the drive impedance and isolation change;
- PA output current about 50 % higher;
- supply current about +0.2 A (OPT);
- a new thermal budget;
- its own stability screen.

Sixteen outputs would need a third half line, or 3U. None of this is evaluated here, and the eight-output design is not compromised
for it.

## 10. Open before E.4-M layout

1. Pick the exact DIN 41612 C/2 parts (male right-angle on the card, female straight on the backplane) and model their loop L from the
   drawing.
2. Card and backplane schematics: split the E.4 schematic along the interfaces above, with ERC per assembly.
3. Card outline, guide and rear-plate drawings; transformer and PSU layout; mains-segregation drawing.
4. The selector circuit on FP-01 / CTRL-01 (section 5).
5. Repeat the E.4 stability matrix on hardware (R112 stepping, reactive-load search) per card and assembled.
6. BOMs (REF / OPT), sourcing, cost comparison with E.4, commissioning procedure for the modular build.
