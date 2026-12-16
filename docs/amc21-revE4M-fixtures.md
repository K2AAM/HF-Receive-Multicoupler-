# AMC-21M (E.4-M) — characterisation and module test fixtures

Branch `amc21-revE4-M`. **Design description; nothing built or measured.** Source and load values are derived by simulation from the
assembled network (`sim/tmc/fixture_z_e4m.py`, `results_fixture_z_e4m.json`), not assumed. Use the owner's VNA, TinySA Ultra, 34401A,
2465A and B&K 1652 (procedures: `amc21-revE4M-bench-procedures.md`). Fixture PCBs are two-layer FR-4, 1.6 mm, with a solid bottom
ground. SMA edge launches are used for VNA work; BNC adapters are used for the generators.

## 1. Connector and backplane characterisation fixture (CF-01)

**Purpose.** Replace the estimated connector and card-ground parasitics in `sim/tmc/mod2_e4m.py` with measured ones, before layout is
frozen. The card-ground inductance is the decisive quantity: interface specification section 3.3.

**Parts.** A coupon set made with the production connector parts (Harting 09 23 148 6921 / 09 23 248 6824):
- a "card" coupon, 100 × 60 mm;
- a "backplane" coupon, 100 × 60 mm, mated at right angles exactly as in the chassis.

| Coupon | What it measures | How |
| --- | --- | --- |
| **THRU-REF** | Reference: the same total length of 50 Ω grounded-coplanar line with no connector | 2-port S21 / S11 |
| **PIN** | One row-b RF pin between its ground contacts, the production pin allocation | 2-port. De-embed THRU-REF, then fit series L and shunt C (half each side) to S11 / S21 to 500 MHz |
| **GND-L** | Card-ground-to-backplane inductance | Shunt-through: the card ground is the only return path for a shunt short from a 50 Ω line on the backplane to the card ground plane. Z = 25 · S21 / (1 − S21); fit L at 10–200 MHz. Two versions: rear-plate bond absent, then fitted with its 2 × M2.5 screws to a frame coupon |
| **XTALK** | Coupling between adjacent RF pins (FE OUT and BYPASS on FE-01; BUS and BYP1 on DA-02) | 4-port with two 2-port sweeps, the other ports terminated. Fit k and Cm |
| **SUPPLY** | Supply-pin inductance with the 6-pin VMO group | Shunt-through method into the card's local decoupling position (capacitor removed) |
| **MEZZ** (only if a PA-01 mezzanine is ever considered) | Mezzanine ground-bond inductance | GND-L method across the mezzanine bond. The mezzanine is acceptable only if it is ≤ 0.1 nH |

**Calibration and reporting.**
- SOLT calibration at the SMA cable ends. Fixture launches removed by de-embedding with THRU-REF (or with a 2x-thru on the same panel).
- Report: the fitted L / C / k with their fit residual, at three insertions (connector wear spread), and the values written into
  `OPTIONS` / `REAR_PLATE_L` for the screen rerun.

## 2. DA-02 module fixture (MF-DA)

**Source network.** The derived source a DA-02 sees at BUS is **15.9 Ω resistive** (0.1–14 MHz). It turns slightly inductive above
30 MHz (14.9 + j5.9 Ω at 30 MHz).

**Fixture:**

```
generator (50 Ω) ── 6 dB pad ── SMA ──┬── 23.5 Ω (2 × 47 Ω 0805 in parallel) to ground
                                      └── short trace (≈ 30 nH total incl. connector at 30 MHz is in the same direction as the network)
                                           └── type 2C female (09 23 248 6824) BUS pin b4, grounds a3-c5 to the plane
```

- **Thévenin source** at the BUS pin: 50 ‖ 23.5 Ω = **16.0 Ω**, with an open-circuit voltage of 0.32 × the generator EMF (the pad
  improves the generator's source match).
- **Monitor:** an SMA tee to a high-impedance probe point at the BUS pin, for setting the level with the 2465A or TinySA through a
  10:1 resistive probe.
- **DC:**
  - VMO from the B&K 1652, series-tracking (−24 V OPT / −27 V REF), current limit 0.25 A, 34401A in series through an ammeter link;
  - KBY coil feed from a separate 12 V output (polarity: coil pin 1 to GND, KBY to −12 V);
  - a switch so the bypass relay can be measured energised and released.
- **BYP1 / BYP2:** SMA to 50 Ω terminations, or to the VNA when measuring the bypass path.
- **Outputs:** the card's own BNCs to the VNA / TinySA. The other output is terminated.
- **Level equivalence:** in the instrument, the BUS voltage is +8.8 dB above the available voltage at the antenna jack (open-circuit
  transfer at the DA slot, simulation). For two-tone tests, set the fixture so the BUS pin sees the same voltage as 0 dBm tones at the
  instrument input would produce.

### 2a. Optional frequency-dependent source fixture (MF-DA-FD), accepted configuration

Derivation: simulation, `sim/tmc/fixture_fd_e4m.py`, `results_fixture_fd_e4m.json`. Nothing built or measured. The simple resistive
MF-DA above is kept; this is the optional equivalent requested by the owner.

**Source a DA-02 sees at its connector.** Accepted configuration: 8 HP pitch, 47 Ω push-pull stoppers, type 2C, PA-01 on BP-01,
other three cards fitted, antenna jack in 50 Ω.

| Slot | Z at 1 MHz | Z at 30 MHz | Z at 50 MHz | Fit: R / series L / series C |
| --- | --- | --- | --- | --- |
| OPT outer (1) | 16.2 + j0.1 Ω | 15.8 + j7.1 | 17.5 + j14.9 | 16.2 Ω / 39.9 nH / 2.49 µF |
| OPT inner (2) | 16.2 + j0.0 | 15.8 + j4.7 | 17.3 + j11.0 | 16.2 / 27.6 nH / 2.49 µF |
| REF outer (1) | 16.2 − j1.4 | 16.0 + j6.9 | 17.6 + j13.8 | 16.2 / 38.2 nH / 0.127 µF |
| REF inner (2) | 16.2 − j1.5 | 16.0 + j4.5 | 17.5 + j9.9 | 16.2 / 25.8 nH / 0.127 µF |

At 10 kHz the REF source is 71 − j107 Ω: the TMC 0.1 µF coupling plus the PA's own low-frequency behaviour.

**Network** (all on the fixture PCB of MF-DA, same type 2C female and BUS pin):

```
generator EMF, 50 Ω ── SMA ──┬── R1 17.4 Ω 1 % 0805 to ground          Thevenin: 50 || 17.4 + 3.3 = 16.2 Ω
                             └── R2 3.3 Ω ── L1 ── C1 ── BUS pin b4    Voc = −11.8 dB re the generator EMF
L1 (0 Ω-link-selectable pair):  36 nH Coilcraft 0805CS-360XJLC (outer-slot equivalent)  /  27 nH 0805CS-270XJLC (OPT inner)
                                22 nH 0805CS-220XJLC (REF inner)
C1:  2.2 µF film (OPT: WIMA MKS2 class)  /  0.1 µF film (REF)  — the population's own coupling value
monitor: as MF-DA (high-impedance probe point at b4)
```

**Agreement with the simulated source** (|Z_fixture − Z_source|, 0.1–50 MHz; fixture strays estimated at 1.5 pF and 3 nH):

| Variant | FD fixture: max error | FD fixture: error at 30 MHz | Resistive MF-DA: max error | Resistive MF-DA: error at 30 MHz |
| --- | --- | --- | --- | --- |
| OPT outer (36 nH) | 2.9 Ω | 0.5 Ω | 14.2 Ω | 6.6 Ω |
| OPT inner (27 nH) | 1.9 | 1.0 | 10.2 | 4.2 |
| REF outer (36 nH) | 2.1 | 0.5 | 14.8 | 6.4 |
| REF inner (22 nH) | 2.5 | 0.3 | 14.8 | 4.0 |

Below 100 kHz the REF source is not reproduced (76 Ω error at 10 kHz). Use the MF-BP fixture for REF work under 100 kHz.

**BOM.**

| Ref | Part | Qty |
| --- | --- | --- |
| R1 | 17.4 Ω 1 % 0805 thin film (e.g. Yageo RT0805FRE0717R4L; candidate) | 1 |
| R2 | 3.3 Ω 1 % 0805 | 1 |
| L1a / L1b / L1c | Coilcraft 0805CS-360XJLC, -270XJLC, -220XJLC (fit one; candidates) | 1 each |
| C1 | 2.2 µF film (OPT) or 0.1 µF film (REF), 63 V, 5 mm | 1 |
| Links | 0 Ω 0805, for selecting L1 | 3 |

The connector and SMA are as MF-DA.

**Calibration standards and the expected response of the bare fixture** (before a card is fitted). VNA port 1 at the generator SMA,
port 2 at b4 through a mating type 2C-to-SMA adapter from CPN-01, calibrated at both SMA planes.

| f | S21, OPT (36 nH) | S11, OPT | S21, REF |
| --- | --- | --- | --- |
| 10 kHz | −8.23 dB, +6° | −4.68 dB | −16.5 dB, +67° |
| 100 kHz | −8.18 dB, +1° | −4.67 dB | −8.43 dB, +14° |
| 1 / 7 MHz | −8.18 dB, 0 / −2° | −4.67 dB | −8.18 dB |
| 30 MHz | −8.22 dB, −7° | −4.68 dB | −8.22 dB, −7° |
| 50 MHz | −8.30 dB, −11° | −4.70 dB | −8.30 dB, −11° |

A difference of more than 0.1 dB or 2° from this (after the CPN-01 adapter is de-embedded) means the fixture strays differ from the
estimate; measure L1's real value in place.

## 3. BP-01 + PA-01 fixture (MF-BP)

PA-01 is part of BP-01, so the preamplifier is characterised on the backplane itself, with **dummy load cards** in the DA slots.

**Dummy DA load card (DL-01)**, one per DA slot. Each presents the derived DA-02 input impedance, **≈ 690 Ω ‖ 9.7 pF**:

```
BUS pin ── 640 Ω (0.1 %) ── SMA monitor port (into 50 Ω: total 690 Ω)
   └── 8.2 pF C0G to ground (+ ≈ 1.5 pF connector and trace = 9.7 pF)
```

- **Monitor ratio:** V(port) = V(BUS) × 50 / 690, i.e. −22.8 dB. Calibrate each dummy card on the VNA against a reference BUS drive.
- **BYP pins:** 51 Ω terminations (as BP-01's own terminations).

**Assembly checks on BP-01:**
- antenna drive from the VNA into a FE-01 card, or into a **FE bypass card** (FE-THRU: a type 2C card with a 50 Ω through from an SMA
  on its plate to FE OUT b4, plus the C707 / R756 network so the PA sees the E.4 source);
- PA gain to each dummy port;
- balance between half lines A and B (symmetry rule);
- compression;
- two-tone IM.

**Bias access:** PA test points (E.4 locations) on BP-01; the 34401A reads Q101 / Q102 / Q103 bias with the top cover off.

**DC:** the preamplifier rail from the B&K 1652 (0.25 A limit, ammeter link) through a fixture harness into the BP-01 supply bus
(PSU-01 not connected).

## 4. FE-01 module fixture (MF-FE)

A one-slot backplane coupon:
- **RF:** FE OUT (b4) and BYPASS (b6) on SMA, to the VNA.
- **Relay coils KC1–KC7:** to a 7-way DIP switch that grounds each coil return to −12 V (URLY) from the 1652. Coil pin 1 goes to GND,
  as in the instrument.
- **Clamp sense CLS / OVS:** to test points.

**Measure:**
- S21 / S11 ANT A → FE OUT in each filter state (OUT, AM, HP, AM+HP) and with the 10 dB pad;
- ANT A ↔ ANT B isolation;
- the power-off bypass path ANT A → BYPASS with all coils released.

## 5. CTRL-01 module fixture (MF-CT)

DC only:
- **Supplies:** VLOG / URLY from the 1652 (0.1 A limit).
- **Loads:** 1028 Ω resistors on the KC lines (the EC2 coil resistance), plus one real EC2 relay for timing.
- **Sense input:** a pot to drive the OVS / CLS sense voltage.
- **Panel:** switches for MUTE and RESET.

**Check against the E.4 logic truth table:** overload latch / auto, undervoltage gate, mute, and the PROTECT / MUTE LED drivers.
Timing of coil drive and the relay contact transfer is checked with the 2465A on the real relay (selector document section 3).

## 6. Grounding and RF practice for every fixture

- A solid bottom ground. Connector ground pins straight into it. SMA launches with stitching vias.
- Every fixture is bolted to a common aluminium base plate with the DUT's rear plate, so the rear-plate bond is present as in the
  chassis.
- Current-limited DC only: B&K 1652, limits as stated. The ammeter link is always in circuit.
- No mains on any fixture.
