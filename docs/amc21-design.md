# HF receive multicoupler, AMC-21 architecture: design definition

Status 2026-12-08: circuit simulated, schematics drawn and checked, first-pass board layouts routed (`hardware/amc21/`). Nothing built.
Simulation scripts and results: `sim/amc21/`.

## Brief

One active loop feeding 4 to 8 receivers. Must: 100 kHz to 30 MHz, unity gain, strong-signal handling at
least as good as the Stridsberg, buildable at home. Nice: 10 kHz, 50 MHz, 40 dB isolation.
Priority: strong-signal handling, isolation, ease of build, noise figure. Cooler running than the AMC-21.

## Partition

**Update 2026-12-08:** the build is now a single 8-port board (`hardware/amc21/amc21_single.*`), 212 x 132 mm, in a
3D-printed PETG case with a metal rear panel that carries the BNCs and bonds their shells. The circuit below is unchanged;
the coax links and second reference LED of the card version are gone, and each half of the bus is a rail on the board.

**Revision B (same day):** board-mounted BNCs (outputs on the rear edge, two antenna inputs on the left edge), an A/B antenna relay,
relay-switched 10 dB pad and filters controlled by DC from the front panel, a filtered supply input, a T1 footprint with room for a
larger core, wider filter spacing with optional shield fences, and 10 k bleed resistors on the outputs. Board 212 x 141.6 mm.
See `hardware/amc21/README.md`.

Two board types, panel-mount BNCs on short coax, external 13.8 V DC.

**Front-end board (one)**

1. Antenna input pads (coax from panel BNC). Gas discharge tube to chassis.
2. Clamp: two strings of four 1N4148, one each way, to ground.
3. AM broadcast band-stop, switched in or out by a DPDT toggle:
   15 uH || 3.3 nF in series, 4.7 uH + 5.6 nF to ground, 10 uH || 1.5 nF in series.
4. 2 MHz high-pass, switched in or out by a second DPDT toggle:
   1.5 nF series, 3.3 uH shunt, 910 pF series, 3.3 uH shunt, 1.5 nF series.
5. Fixed low-pass (Build A values): 43 pF, 220 nH, 100 pF, 270 nH, 100 pF, 220 nH, 43 pF.
6. T1: 1:2 voltage step-up (1:4 impedance), 220 ohm across the secondary.
7. Q1 BFQ19S follower: 33 ohm base stopper, 4.7 k / 5.6 k bias, 390 ohm emitter resistor (14 mA).
8. Q2 BFQ19S follower: 22 ohm base stopper, 2N4401 current sink (39 mA).
9. Bus outputs: 2.2 uF, then 2.2 ohm to each of two card connectors (SMA or coax pads).
10. Supply: 13.8 V in, reverse-polarity Schottky, resettable fuse, low-dropout 12 V regulator
    (an LM317 lacks headroom for 12 V from 13.8 V; candidate LM2940CT-12, availability to verify).
    12 V out to each card.

**Output card (one for 4 ports, two for 8)**

Per port: 220 nF + 100 ohm into the base, 3.3 k / 4.7 k bias, BFQ19S follower at 31 mA,
2N4401 current sink with 33 ohm emitter resistor, 47 ohm + 1 uF to the output coax pads.
Collector fed from the card's 12 V through 4.7 ohm with 100 nF to ground.
Each card makes its own 1.8 V sink reference (red LED) so cards do not share a reference node.
Footprints for the optional push-pull port stage: 33 ohm in the collector (0 ohm link if unused),
10 nF + 68 ohm from collector to sink base, sink base fed through 1 k.

**Link between front end and card**: keep under about 50 nH (a few cm of coax). Simulated effect of
100 nH: gain +0.7 dB at 50 MHz, same-card isolation at 30 MHz falls from 66 to 53 dB, still stable.

## Simulated performance (8 ports, with estimated board parasitics)

| | Value |
|---|---|
| Supply | 12 V, about 320 mA (3.8 W); about 4.5 W from 13.8 V |
| Gain | -0.8 dB with the low-pass in, flat to 50 MHz, -1.2 dB at 54 MHz |
| Low-pass rejection | 18 dB at 70 MHz, 36 dB at 88 MHz, 50 dB at 108 MHz |
| AM band-stop | 23 dB or more from 0.7 to 1.4 MHz, 10 dB at 0.6 and 1.6 MHz; costs 4 dB at 1.8 MHz, 1 dB at 2.5 MHz |
| 2 MHz high-pass | 30 dB at 1.0 MHz, 11 dB at 1.4 MHz, 1.6 dB at 1.7 MHz |
| Isolation, adjacent ports | 70 dB at 7 MHz, 66 dB at 30 MHz (plan on 50 dB at 30 MHz on a real board) |
| IIP3 | +39 dBm at 7 MHz, +36 dBm at 28 MHz |
| IIP2 | +62 dBm at 7 MHz, +57 dBm at 28 MHz |
| Noise figure | about 10 dB |
| Input / output match | better than 19 dB / 40 dB return loss in the passband |

The clamp diodes cost nothing at 0 dBm per tone. At +10 dBm per tone IIP3 falls to about +29 dBm.

## Parts settled (2026-12-08)

- **BFQ19S pinout:** 1 = B, 2 = C (and tab), 3 = E per the Infineon datasheet; matches the schematic symbol.
- **Regulator:** TI LM2940CT-12/NOPB, active and in stock at DigiKey. Dropout is 0.8 V maximum at 1 A, so
  12 V holds with 13.8 V in; below about 13 V in, the rail follows the input down.
- **T1:** Fair-Rite 2873000202 (BN-73-202), 8 bifilar turns of AWG 30, wired as a 1:2 (1:4 impedance)
  autotransformer. Fair-Rite does not control inductance on 73-material cores; from the usual
  8.5 uH/turn^2 figure this is about 0.5 mH per winding. Simulated gain with that value:
  -1.1 dB at 30 kHz, -1.4 dB at 20 kHz, -2.9 dB at 10 kHz. Measure the wound part.
- **Filter inductors:** Micrometals T50-1 (10 nH/turn^2): 15 uH = 39 turns AWG 28, 10 uH = 32 turns,
  4.7 uH = 22 turns, 3.3 uH = 18 turns (AWG 26). Trim each on the VNA.
- **Capacitors, LED, film parts:** candidate series named in the BOM; stock not yet confirmed line by line.
- **BOM:** `hardware/amc21/BOM_*.csv`. An 8-port build needs 10 BFQ19S and 9 2N4401 before spares.

## Open items

- Transistor models are approximations; confirm intercepts and isolation on the bench.
- T1 core linearity at the low end (ferrite can add distortion below 1 MHz at high level): bench check;
  a larger core is the fallback.
- BFQ19S is on last-time-buy until 2027-05-15: order spares.
- 2N3866 alternative needs larger driver stoppers (100 and 47 ohm) and a TO-39 footprint.
- First-pass layouts exist; footprints still need checking against real parts, and no enclosure is chosen.

## Revision C

The current board is revision C: pad ahead of the clamp, panel indicators on a 2x5 header, corrected supply input, and a simulation that models the real reference and supply rail. See [amc21-revC.md](amc21-revC.md).

Revision C.1 corrects the connector plate, C18's footprint and the regulator's output network, and is the version to build: [amc21-revC1.md](amc21-revC1.md).

Revision D (current) adds the 15 V supply front end, heavier supply traces and labelled test points: [amc21-revD.md](amc21-revD.md).
