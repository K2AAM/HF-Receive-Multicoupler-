# AMC-21M (E.4-M) — module interface specification, revision 2

Branch `amc21-revE4-M`. **Status: interface and concept study before any module schematic, PCB outline or connector footprint is
committed.** Nothing here has been built or measured. Every number is labelled as one of:
- **published** — a maker's data sheet or distributor listing, named;
- **estimate** — engineering estimate from geometry;
- **simulation** — ngspice with the stated models;
- **arithmetic**.

The TMC-derived RF circuit as used in E.4 is retained unchanged:
- the complementary preamplifier and the 2N5160 / 2N3866 devices;
- the 12 Ω split distribution;
- eight 2N3866 emitter-follower outputs;
- the internal mains linear supply;
- the modern protection;
- passive relay control.

Revision 1 of this document (commit `88c073d`) is superseded where it differs; its history stays in Git.

**What changed from revision 1**

| Area | Revision 1 | Revision 2 | Reason |
| --- | --- | --- | --- |
| PA-01 | Rear-loading card | **Part of the BP-01 assembly** (preamplifier on the backplane board, or a mezzanine bonded to it at ≤ 0.1 nH) | Section 3.3 |
| Connector choice | DIN 41612 type C chosen | Type C confirmed by a three-way comparison with exact parts (section 2) | — |
| Power-off bypass | Fitted on slot 1 only | **Identical DA-02 cards**, each with the bypass relay; BP-01 decides which slot gets the bypass line | Section 4 |
| Enclosure | 2U | **3U recommended**, 2U still feasible | `amc21-revE4M-mechanical.md` |
| Test fixture source | 12 Ω assumed | **Derived from the network** | Section 6, `amc21-revE4M-fixtures.md` |

## 1. Assemblies

| Assembly | Function | Form |
| --- | --- | --- |
| **PSU-01** | 120 VAC linear supply. Transformer, bridge, C601/C602, F602, Q601 / U601 / U602, crowbar Q602, D611 clamp; all E.4 section 35 values | PSU zone, segregated by an earthed partition. Q601 on its own external finned heatsink (`amc21-revE4M-safety.md`) |
| **FE-01** | Front end, carried over from E.4: <br>• ANT A / B select (K701) <br>• power-off bypass source (K705) <br>• disconnect (K707) <br>• 10 dB pad (K702) <br>• clamps <br>• AM band-stop (K703) <br>• 2 MHz high-pass (K704) <br>• fixed FM-reject low-pass <br>• overload sense | Rear-loading card. ANT A / ANT B BNCs on its rear plate |
| **BP-01** | Backplane: <br>• the PA-01 preamplifier circuit (T1, Q101–Q103, R112 220 Ω, D102–D104, all T1 footprints) <br>• DIST node, R190 / R191 12 Ω, half lines A / B <br>• bypass routing <br>• absent-slot terminations <br>• supply and control buses | Fixed vertical board, mid-chassis. TEST IN from a fixed rear BNC by a short coax pigtail |
| **DA-02 ×4** | Identical dual-output 2N3866 amplifier: <br>• one E.4 output pair <br>• bias network, emitter loads, 47 Ω outputs <br>• bottom-side reverse-VBE clamps <br>• one EC2 bypass changeover relay (section 4) <br>• two BNCs and bias jacks on the rear plate <br>• two-can clamp heatsink | Rear-loading card |
| **CTRL-01** | E.4 stage-2 logic, unchanged: relay drive, overload latch, mute, undervoltage gate. Adds the PROTECT / MUTE LED drivers | Rear-loading card. MUTE jack on its plate |
| **FP-01** | Panel controls and LEDs, harness to BP-01 (DC only) | Panel-mounted parts, no board |

**Card format.**
- **3U (recommended):** standard 100 × 160 mm Eurocards.
- **2U:** 70 × 160 mm.
- **Both:** 1.6 mm FR-4, four layers for DA-02 (the E.4 follower layout transfers unchanged); 6 HP (30.48 mm) pitch; rear loading in card guides.

## 2. Connector families: detailed comparison

The comparison covers exact parts, the simulated effect on performance (section 3) and cost. Prices are distributor listings seen on
2026-12-16 at small quantity; they must be rechecked when ordering. The full per-instrument BOM and cost is in
`amc21-revE4M-connectors.md`.

| | **C: DIN 41612 type 2C, 48-way a-b-c, RF on row b with ground contacts round it** | **M: DIN 41612 type M (24 + 8 coax), 50 Ω coax contacts** | **H: type 2C for DC / control + Amphenol SMP blind-mate RF** |
| --- | --- | --- | --- |
| Card side (published) | Harting **09 23 148 6921** male, angled, a-b-c 48-way, 2.54 mm, coding with loss of contacts | Harting **09 03 124 6901** male angled (24 signal + 8 coax cavities) + coax contacts (angled PCB type) **09 03 000 6262** | 09 23 148 6921 + Amphenol RF **SMP-MSLD-PCE-5T** edge-launch jack per RF path |
| Backplane side (published) | Harting **09 23 248 6824** female straight (or 09 23 248 2825, RS 740-6837) | Harting **09 03 224 6805** female straight + coax contacts (straight PCB) **09 03 000 6165** | 09 23 248 6824 + **SMP-MSLD-PCS18T** straight PCB jack + bullet **SMP-FS2A-696** (or SMP-FSBA-645) |
| Coding | Coding pins in the female, with loss of contacts (Harting coding system; exact coding-pin part to confirm with Harting) | As C | As C |
| Contact rating (published) | 2 A per contact; ≤ 20 mΩ (RS listing for 09 23 248 2825); performance level 2, IEC 60603-2 | Coax: 50 Ω, ≤ 1.4–1.5 A, ≤ 10 mΩ inner / ≤ 3 mΩ outer, return loss > 19–25 dB at 1 GHz | C for DC; SMP per Amphenol |
| Misalignment tolerance | Standard DIN 41612 lead-in | As C | SMP bullets accept radial misalignment (Amphenol: up to about 4°); needs datum control of 3 parts |
| Small-quantity price, one mated RF interface (published listings) | ≈ €10 for a mated 48-way pair (Bürklin €4.59 male; RS €5.36 female) | ≈ £14 housings per pair + ≈ £24 per coax path (RS £11.97 for 09 03 000 6262; 09 03 000 6165 discontinued at RS, price assumed similar) | ≈ €10 for the 2C pair + ≈ US$24–30 per SMP path (jack + jack + bullet) |
| Availability | Many sources, stocked | Fewer sources; one coax contact type not stocked at RS | Amphenol RF stocked at the major US distributors |
| Simulated OPT 1–30 MHz flatness, x0.7 / x1.0 / x1.3 tolerance, PA-01 on BP-01 | **0.08 / 0.10 / 0.11 dB** | 0.10 / 0.12 / 0.14 dB | 0.08 / 0.09 / 0.10 dB |
| Simulated worst screen, no-FE, 'limits' 2N3866, x1.3, PA-01 on BP-01 (OPT / REF) | **0.989 / 0.947** | 1.000 / 0.959 | 0.990 / 0.949 |
| Mechanical complexity | Lowest | Moderate (contact insertion tooling, cavity coding) | Highest (three-part RF float plus a separate connector; datum stack-up) |

**Recommendation: C, DIN 41612 type 2C (Harting 09 23 148 6921 / 09 23 248 6824 or equivalent) for FE-01, DA-02 and CTRL-01, with
PA-01 on BP-01.**

The decision rests on simulated performance and stability, not on cost. Every option meets the 0.25 dB flatness objective once PA-01
is on BP-01:
- H is 0.01 dB flatter than C at the x1.3 tolerance;
- C has the best stability screen;
- M's 24 mm coax path is the worst in both measures. It is a longer series line, and it is not the transparent interconnect that the
  first-pass lumped model suggested (revision 1, now superseded).

Coax, the type M fall-back, therefore has no demonstrated advantage. The hybrid H is kept as the alternative if the connector
characterisation (section 5) finds the type 2C RF pin worse than estimated.

### Pin allocation (type 2C, 48-way, positions 1–16, rows a / b / c)

| Positions | DA-02 (all four identical) | FE-01 | CTRL-01 |
| --- | --- | --- | --- |
| 1–2 | VMO −24 / −27 V on a1 b1 c1 a2 b2 c2 (6 contacts, 2 A each; about 0.12 A used) | URLY (relay rail) | VLOG, URLY |
| 3 | GND a3 b3 c3 | GND | GND |
| 4 | GND a4 c4, **BUS (RF in) b4** | GND a4 c4, **FE OUT b4** (to PA-01 on BP-01) | — |
| 5 | GND a5 b5 c5 | GND | GND |
| 6 | GND a6 c6, **BYP1 (bypass RF to OUT 1 changeover) b6** | GND a6 c6, **BYPASS RF b6** | — |
| 7 | GND a7 b7 c7 | GND | — |
| 8 | GND a8 c8, **BYP2 (to OUT 2 changeover) b8** | GND | Relay drive KC1–KC7 |
| 9–13 | KBY (bypass relay coil, from URLY), bias sense EO1 / K1 / EO2 / K2 for a remote meter, GND | Relay coils KC1–KC7, CLS, OVS | OVS, MUTE, GATE, RESET, LED drivers |
| 14–16 | Coding (slot-type coding), GND | Coding | Coding |

- Every RF pin (row b) has ground contacts at the same position in rows a and c and at both neighbouring positions.
- DC supply and the control bus sit at the two ends.
- Coding keys a slot to a card **type**. All four DA slots share one code, so DA-02 cards are interchangeable among them. A DA-02 cannot
  enter the FE or CTRL slots.

## 3. Interconnect model, revision 2 (simulation, `sim/tmc/mod2_e4m.py`)

### 3.1 What is modelled

**Card grounds.** Each card has its own ground node, joined to the chassis through two paths in parallel:
- the connector ground contacts (estimate: type 2C 1.5 nH, type M 0.8 nH, SMP 1.0 nH);
- the rear-plate bond (estimate 3 nH).

**Signal path through each connector:**
- **Type 2C:** pin L 6 nH and C 0.8 pF, plus mutual coupling k = 0.03 / 0.05 pF between RF pins in the same connector.
- **Type M:** a 24 mm 50 Ω line with 0.5 nH launches.
- **SMP:** a 12 mm line with 0.4 nH launches.

**Supply pins:** 4 nH each.

**Backplane geometry:**
- DIST at the centre; R190 / R191 12 Ω;
- half lines modelled as 5 mm LC sections (0.30 nH and 0.12 pF per mm);
- slots at the real 6 HP pitch;
- an 8 HP pitch case for comparison.

**Bypass relay:** an EC2 relay contact (estimate 4 nH / 0.8 pF) in every output of every DA card.

**Tolerance:** every connector parasitic at x0.7, x1.0 and x1.3.

**Stability screen:** nine-jack scaled norm, 20 MHz–2 GHz, four transistor model sets (typical, slow 'limits' 2N3866, fast 2N3866,
2N5160 set B). Run with the front end in, and also without it (the E.4 section 24 basis, the one that discriminates).

**Kick test:** a transient check that the 50 Ω-terminated network decays.

**Caveats:**
- All parasitics are estimates, not maker data and not measured.
- A screen value below 1 is a sufficient condition under these models only, not proof of unconditional stability.
- A value above 1 is not proof of oscillation either.

### 3.2 Performance

OPT unless marked. Gain at 7 / 30 MHz; flatness 1–30 MHz; NF at 1 / 7 / 30 MHz. All simulation.

| Arrangement | Gain 7 / 30 | Flatness | S11 / S22 | Isolation same / next card | Peak above band | NF |
| --- | --- | --- | --- | --- | --- | --- |
| E.4 monolithic | +2.14 / +2.24 dB | 0.14 dB | −14.9 / −27.6 dB | 43 / 45 dB | +2.2 dB @ 33 MHz | 12.1 / 12.2 / 13.8 dB |
| Ideal connectors (backplane, relays, card grounds only) | +2.14 / +2.16 | 0.06 | −14.9 / −27.1 | 45 / 45 | +2.2 @ 32 | 12.1 / 12.2 / 13.7 |
| C, PA as plug-in card, x1.0 (x0.7 / x1.3) | +2.15 / +2.30 | 0.19 (0.15 / 0.24) | −15.2 / −27.0 | 44 / 45 | +2.3 @ 35 | unchanged |
| M, PA as plug-in card, x1.0 (x0.7 / x1.3) | +2.15 / +2.35 | 0.24 (0.18 / 0.31) | −15.1 / −27.0 | 44 / 45 | +2.5 @ 50 | unchanged |
| H, PA as plug-in card, x1.0 (x0.7 / x1.3) | +2.14 / +2.26 | 0.15 (0.12 / 0.18) | −15.1 / −27.1 | 44 / 45 | +2.3 @ 34 | unchanged |
| **C, PA-01 on BP-01, x1.0 (x0.7 / x1.3)** | **+2.14 / +2.20** | **0.10 (0.08 / 0.11)** | −15.1 / −27.1 | 44 / 45 | +2.2 @ 32 | 12.1 / 12.2 / 13.8 |
| H, PA-01 on BP-01, x1.0 | +2.14 / +2.20 | 0.09 | −15.1 / −27.1 | 45 / 45 | +2.2 @ 33 | unchanged |
| M, PA-01 on BP-01, x1.0 | +2.14 / +2.22 | 0.12 | −15.1 / −27.1 | 45 / 45 | +2.2 @ 34 | unchanged |
| REF, E.4 monolithic | +2.20 / +2.17 | 0.04 | −13.5 / −15.7 | 43 / 44 | +2.2 @ 34 | 12.2 / 12.3 / 13.7 |
| **REF, C, PA-01 on BP-01, x1.0** | +2.19 / +2.11 | 0.08 | −13.6 / −15.7 | 44 / 44 | +2.1 @ 33 | 12.2 / 12.3 / 13.7 |

With PA-01 on BP-01, the modular arrangement is predicted to be as flat as E.4, or flatter. The reason: the PA → DIST connector, which
dominated the revision-1 degradation, no longer exists. The 8 HP pitch case (type 2C, PA as a card) gives 0.25 dB, so the 6 HP pitch is
kept.

### 3.3 Stability: the OPT 0.980 result revisited, and why PA-01 moved to BP-01

**With the front end in place,** every case, monolithic included, saturates at 0.997 (30–300 MHz) and ≈ 1.000 above 300 MHz. The
lossless front-end stopband reflects almost totally, so this screen cannot show margin. No case has a point above 1.

**Without the front end** (the discriminating basis), the typical, fast and 2N5160-set-B models stay at the E.4 levels:
- OPT 0.977–0.981;
- REF 0.91–0.93.

**The slow ('limits') 2N3866 model** with x1.3 parasitics and PA-01 as a plug-in card **exceeds 1 near 80–83 MHz for every connector
family:**

| Connector | OPT | REF |
| --- | --- | --- |
| C | 1.039 | 1.023 |
| M | 1.056 | 1.040 |
| H | 1.041 | 1.022 |

Even at nominal (x1.0) and best-case (x0.7) parasitics, type 2C reaches OPT 1.029 / 1.016.

The revision-1 figure of 0.980 did not include separate card grounds. It is therefore **withdrawn as optimistic**.

**Cause (`sim/tmc/ground_study_e4m.py`):** the PA-01 card's own ground inductance to the chassis.

| Case (OPT, 'limits', x1.3) | Screen |
| --- | --- |
| Only the PA card ground real | 1.036 |
| Only the FE card ground real | 0.986 |
| Only the DA card grounds real | 0.988 |
| Connector signal-pin L / C alone | 0.998 |
| Supply-pin inductance alone | 0.979 |

The preamplifier's input return and its output current share that inductance. The result is a common-ground feedback path at the
frequency where the slow 2N3866 corner has the least margin.

**Mitigations tried** (OPT / REF, 'limits', x1.3):

| Mitigation | Screen OPT / REF |
| --- | --- |
| FE and PA on one card, 0.3 nH bond | 1.004 / 0.972 — not enough |
| PA card with a bolted ground bar of 0.1 nH | 0.992 / 0.955 |
| **PA-01 on BP-01 (preamplifier ground is the backplane plane; PA OUT to DIST is a board trace)** | **0.989 / 0.947** (type 2C) |

So **PA-01 becomes part of BP-01.** The PA circuit is either laid out on the backplane board itself (preferred), or built as a
mezzanine whose ground bond is shown by measurement (section 5) to be ≤ 0.1 nH.

The preamplifier is not replicated, so card interchangeability is unaffected. It is serviced with the top cover off, like the backplane.

**Kick test** (`results_mod2_e4m_kick.json`): with every port terminated in 50 Ω, the response decays by at least 1.5 × 10⁴ by 2–3 µs
in every case. That includes the 'limits' no-FE cases whose screen exceeds 1. This is consistent with the screen being a sufficient
test over all passive terminations, not a prediction of oscillation with 50 Ω loads.

**Still not proof.** The hardware R112 stepping and reactive-load search of E.4 must be repeated on the assembled E.4-M (commissioning
and readiness documents). The 'limits' corner margin is thin (0.989 OPT, against 0.977 monolithic).

### 3.4 Sensitivity results that were *not* drivers

- **Supply-pin inductance (4 nH x1.3):** negligible (0.979).
- **Relays in all outputs:** included in every modular case. Flatness and isolation are no worse than E.4.
- **The bypass relay in all outputs:** accepted (section 4).

## 4. Interchangeable DA-02 cards and the power-off bypass

- **Every DA-02 carries one KEMET EC2-12NU (DPDT).**
  - Pole 1 changes OUT 1 between its amplifier output and pin BYP1.
  - Pole 2 changes OUT 2 between its amplifier output and pin BYP2.
  - The coil is fed from URLY through pin KBY: energised whenever the instrument is powered, released when it is off.
- **BP-01 is the slot-specific part.** Slot 1's BYP1 is routed to FE-01's BYPASS RF output (the E.4 K705 / JP702 path). Every other
  BYP1 and every BYP2 is terminated on BP-01 in 51 Ω, so a powered-off unit presents 50 Ω on those outputs.
- **Which output is bypassed** is decided by one BP-01 trace (OUT 1, as in E.4). Any DA-02 can go in slot 1.
- **Cost:** three relays more than strictly needed, at about US$2.80 each (published DigiKey listing, E.4 sourcing).
- **Benefit:** all eight outputs have the same RF path, including the relay contact, which the simulation shows does not degrade
  flatness or isolation.

**Retention, guides and extraction:**

| Feature | Detail |
| --- | --- |
| Card guides | Standard Eurocard guides (3U), or cut-to-length guides (2U), top and bottom |
| Positive retention | The 3 mm rear plate is held by 2 captive M2.5 screws into the frame |
| Extraction (3U) | A pull handle on each plate |
| Coding | DIN coding pins, plus a mechanical coding tab on the rear plate that matches a notch in the frame for the card type |
| Hot swapping | **None.** Rear-panel engraving: switch off before inserting or removing cards |

## 5. Connector and backplane characterisation fixture (VNA)

Specified in `amc21-revE4M-fixtures.md` (section 1). It measures, on the actual parts and with the owner's VNA:
- the type 2C RF-pin series L and shunt C (TRL-style through / line / reflect coupons);
- **the card-ground-to-backplane inductance** (shunt-through method). This is now the decisive quantity;
- coupling between adjacent RF pins;
- the bond inductance of a PA mezzanine, if that variant is ever built.

The measured values replace the estimates in `mod2_e4m.py` (`OPTIONS`, `REAR_PLATE_L`), and the screen is rerun before layout is
frozen.

## 6. Module test fixtures (derived impedances)

From the assembled network (`sim/tmc/fixture_z_e4m.py`; simulation, OPT and REF agree within 1 Ω in band):

| Quantity | Value | Note |
| --- | --- | --- |
| Source impedance a DA-02 sees at its BUS pin (PA running, other three cards fitted) | **15.9 Ω** resistive from 0.1 to 14 MHz. Becomes inductive above: 14.9 + j5.9 Ω at 30 MHz, 14.8 + j13.8 Ω at 50 MHz | Not 12 Ω: the PA output impedance (about 4.4 Ω) adds to R190 / R191 |
| One DA-02's input impedance | About 690 Ω in parallel with 9.7 pF across 1–30 MHz | — |
| Load presented to PA-01 (distribution + four DA-02) | 179 Ω at 1 MHz, falling to 50 − j69 Ω at 30 MHz (two half lines, each 12 Ω + 345 Ω in parallel with 19.4 pF) | — |
| PA-01 output impedance | 4.4 Ω in band | — |

The fixture circuits built from these values (DA-02 source network, BP-01 dummy DA load cards with monitor ports) are in
`amc21-revE4M-fixtures.md`.

## 7. Backplane symmetry rules (BP-01)

- DIST at the board centre; R190 / R191 within 5 mm of it, mirror-imaged.
- Half lines A (slots 1–2) and B (slots 3–4): 50 Ω microstrip over a solid plane, equal length within 1 mm, slots symmetric about DIST.
- PA-01 circuit on the backplane with its own solid ground region, continuous with the plane. T1 and Q101 as close to the FE-01
  connector as the layout allows. TEST IN pigtail landing beside T1 (E.4 J2 function).
- Bypass trace from the FE-01 BYPASS pin to slot-1 BYP1. 51 Ω terminations at all other BYP pins.
- Absent-slot dummy-load positions at each DA connector (E.4 staging rule: populate slots 1 and 3 for four outputs).
- Stitching vias between every RF connector position. No slots or splits in the ground plane under RF.

## 8. 2-, 4-, 8-output configurations and 12 / 16-output expansion

**Two, four and eight outputs.** The E.4 staging (slots 1 and 3 populated for four outputs, with dummy loads in the absent slots) is
unchanged. The modular simulation was run with all four cards fitted. The 2- and 4-output modular cases are **still to be simulated**
before layout (open item 4).

**Expansion.** The 3U and 2U frames both have two spare 6 HP slots, so 12 outputs would fit mechanically. This would need:
- a third card on each half line;
- a new thermal budget;
- about 50 % more PA current;
- its own stability screen.

Sixteen outputs need a frame wider than one 19-inch rack row. None of this is designed, and nothing in the eight-output design is
compromised for it.

## 9. Open items before module schematics and layout

1. Build the section 5 fixture and measure the type 2C pin and card-ground inductances. Rerun `mod2_e4m.py` with them.
2. Confirm with Harting the coding-pin part numbers for the 09 23 type 2C series, and the female tail length for a 1.6 mm backplane.
3. Decide PA-01 *on* BP-01 (preferred) or as a mezzanine (only if the fixture shows a bond ≤ 0.1 nH).
4. Simulate the 2- and 4-output staged configurations with the modular model.
5. Module schematics, then the backplane schematic and layout, then module PCB layouts, with ERC / DRC per PCB (`amc21-revE4M-plan.md`).
