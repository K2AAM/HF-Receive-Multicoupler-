# K2AAM HF receive multicoupler: build document (revision E)

> **Superseded by revision E.1.** This document describes revision E and is kept as written. The current design, its corrections and the commissioning manual are in [amc21-revE1.md](amc21-revE1.md) and [amc21-revE1-commissioning.md](amc21-revE1-commissioning.md). Revision E.1 has in turn been superseded by revision E.2, which is what the board files in `hardware/amc21/` now are: [amc21-revE2.md](amc21-revE2.md).

One active loop or other receive antenna in, eight receivers out. A modern take on the TMC AMC-21's architecture: a
common amplifier driving a low-impedance bus, and one emitter-follower per output so the receivers cannot see each
other.

**Status: a simulated design that has never been built.** Every performance figure below comes from ngspice with
approximate transistor models, or from arithmetic on part values. None is a measurement. The lists of things to check
on real parts and on the bench are part of the design; please read them before ordering.

This document is the entry point. The revision notes hold the detail and the reasoning:
[C](amc21-revC.md) (input chain, simulation), [C.1](amc21-revC1.md) (enclosure, regulator), [D](amc21-revD.md)
(supply, test points), [E](amc21-revE.md) (overload trip, power-off bypass, mute).

## 1. What it is

| | |
| --- | --- |
| Frequency range | 100 kHz to 30 MHz |
| Inputs | ANT A and ANT B, BNC, switch-selected; the unused one is terminated in 51 ohm |
| Outputs | Eight, BNC, 50 ohm |
| Gain | About -1 dB to each output (simulated) |
| Third-order intercept | About +39 dBm at the input with the pad out (simulated, revision C.1; treat as an estimate) |
| Output-to-output isolation | 68 to 70 dB between adjacent ports (simulated; real layout coupling will set the true figure) |
| Front-panel functions | Antenna A/B, 10 dB pad, AM broadcast reject, 2 MHz high-pass |
| Protection | 90 V gas tubes, diode clamp, overload trip with LED, mute input, power-off bypass to OUT 1 |
| Supply | 15 V DC (14.5 to 18 V under load), about 0.45 A, 2.0 mm centre-positive barrel jack; linear supply preferred |
| Board | 212 x 141.6 mm, two layers, **2 oz copper**, through-hole except ten SOT-89 transistors |
| Enclosure | Hammond 1444-12825 chassis with 1434-22 lid |
| Devices | 10 x BFQ19S, 10 x 2N4401, 2 x 2N7000, LM2940CT-12, 7 x EC2-12NU relays |

Not yet known: noise figure, low-band distortion (it depends on the T1 core), and everything else in section 9.

## 2. How it works

![Signal path](../hardware/amc21/amc21_signal_path.png)

The drawing above shows the amplifier and one output port. It does not show the revision E relays K5 to K7 or the
trip circuit; the KiCad schematic (`hardware/amc21/amc21_single.pdf`) is complete and is the electrical source.

**Input chain, in order**

| Stage | Parts | What it does |
| --- | --- | --- |
| Jacks and gas tubes | J1, J8, GDT1, GDT2 | 90 V gas tube across each antenna jack |
| Antenna select | K1, R14 | Picks A or B; the other goes to 51 ohm |
| Power-off bypass | K5, and K6 at OUT 1 | No power: ANT A is wired straight to OUT 1 |
| Antenna disconnect | K7 | Lifts the antenna and grounds the input on overload, mute and at switch-on |
| 10 dB pad | K2, R15 to R18, R23 | Switched pi pad, ahead of the clamp so it also protects it |
| Clamp and overload sense | D1 to D8, R27, D20 | Two strings of four 1N4148. Current in one string trips the overload circuit |
| AM reject | K3, L4 to L6, C8 to C10 | Switched band-stop for the medium-wave broadcast band |
| High-pass | K4, L7, L8, C11 to C13 | Switched 2 MHz high-pass |
| Low-pass | L1 to L3, C4 to C7 | Always in circuit; flat to 50 MHz, 36 dB down at 88 MHz (simulated) |

**Amplifier.** T1 is a 1:2 bifilar autotransformer (8 turns of AWG 30 on a Fair-Rite 2873000202 binocular core). It
feeds two BFQ19S emitter followers in cascade (Q1, Q2) with a 2N4401 current sink (Q3). Q2 drives the bus: ports 1 to
4 on one half and 5 to 8 on the other, each half through 2.2 ohm.

**Each output port** is a BFQ19S follower at about 32 mA with its own 2N4401 sink, a 100 ohm stopper at the base,
its own supply decoupling, and 47 ohm in series with 1 uF to the jack. A receiver that is disconnected, shorted or
badly matched changes the others very little, because each sits behind its own follower. All eight ports are the same
copper pattern.

**Supply.** Barrel jack, polyfuse, TVS (which also shunts a reversed supply and trips the fuse), 100 uH choke,
common-mode choke, 470 uF reservoir, LM2940CT-12 on a board-mounted heatsink. Relays and panel LEDs run from the 12 V
rail through their own 4.7 ohm and 100 uF.

## 3. Controls, indicators and connectors

| Front panel | |
| --- | --- |
| POWER (green) | 12 V rail present |
| ANT A / B toggle, ANT B (red) | Up selects B |
| ATT 10 dB toggle (yellow) | Up puts the pad in |
| AM REJECT toggle (yellow) | Up puts the band-stop in |
| HPF 2 MHz toggle (yellow) | Up puts the high-pass in |
| OVERLOAD (red) | Antenna disconnected: overload, mute, or the half-second after switch-on |

Each toggle grounds one relay coil. Each LED is across its coil, so it shows what was commanded, not that a contact
closed. There is no microcontroller anywhere.

| Board connector | Use |
| --- | --- |
| J7, 2x5 keyed header | Panel: 1 GND, 2 POWER LED, then coil return and LED feed in pairs for K1 to K4. Ten-way ribbon, wire n to pin n |
| J9, 2-pin | OVERLOAD LED: 1 anode, 2 cathode |
| J10, 2-pin | MUTE: ground pin 1 to disconnect the antenna; pin 2 is ground |
| J6 | 15 V DC in |
| J1, J8 | ANT A, ANT B |
| J110 to J180 | OUT 1 to OUT 8. OUT 1 is also the antenna when the unit is off |

Wiring drawing: `hardware/amc21/panel/panel_wiring.pdf`. Panel layout: `panel/front_panel.pdf`.

**Beside a transmitter.** J10 is receive protection, not a T/R switch. Key it from the PTT or amplifier-key line at
least 10 ms before RF. Never route transmit power through this board. See revision E for why.

## 4. Schematic and board files

All in `hardware/amc21/`.

| File | What |
| --- | --- |
| `amc21_single.kicad_sch`, `.pdf` | Schematic (KiCad 7). Label-connected blocks generated from `design_single.py` |
| `amc21_single.kicad_pcb`, `.kicad_pro` | Routed board |
| `amc21.pretty/`, `fp-lib-table` | Project footprints |
| `fab/amc21_single_revE_gerbers.zip` | Gerbers and drill files for ordering |
| `fab/amc21_single-pos.csv`, drill maps | Position file and drill drawings |
| `img/amc21_single_front.png`, `_back.png` | Copper views |
| `design_single.py`, `place_single.py` | The source the schematic and board are generated from |
| `check.txt`, `check_pcb.txt`, `amc21_single.drc.rpt` | Check results for this revision |

**Ordering the board:** two layers, 1.6 mm FR-4, **2 oz copper**, 212 x 141.6 mm, minimum track and gap 0.2 mm,
smallest drill as in the drill file. Any finish. Upload the zip.

## 5. Bill of materials

| File | What |
| --- | --- |
| `BOM_amc21_single.csv` | Board parts: 234 to fit, plus 16 push-pull option parts to leave out |
| `BOM_amc21_panel_enclosure.csv` | Switches, LEDs, ribbon, chassis, plate, hardware |
| `order/order_upload.csv` | 51 lines with manufacturer part numbers and spares, for Mouser's or DigiKey's BOM upload |
| `order/order_to_choose.csv` | 29 lines you pick yourself: generic parts, wire, hardware, and parts marked "candidate" |

Things to know before buying:

- **BFQ19S is on last-time-buy until 2027-05-15.** Buy the ten plus spares now.
- Parts marked "candidate" were chosen from memory of the series, not checked against current stock.
- T1 and the T50 toroids are wound by hand; turns are in the BOM and revision C. L1 to L3 are selected or trimmed on a VNA.
- Leave out the push-pull option parts (Cx2 and Rx7 in each port). Fit a wire link at Rx4.

## 6. Enclosure

Hammond 1444-12825 chassis used open side up, 1434-22 plate as the lid. Outputs go through the rear wall. The two
antenna jacks and the DC jack go through a window in the right-hand side wall (seen from the front), closed by a
102.5 x 35.2 x 1.5 mm aluminium plate on the inside. Six M3 x 6 mm standoffs bond the board ground to the chassis.

- Drilling: `panel/chassis_drilling.pdf`. Every dimension, and the 34 fit checks: `panel/mechanical_dimensions.md`.
- Front panel: four 6.35 mm toggle holes and six 4.4 mm LED holes.
- A rear-panel jack for MUTE is optional and not drawn.
- Several chassis details are **assumed, not verified** (bend radius, lip, corner tabs, BNC nut and thread length).
  Check them on the real parts before drilling.

## 7. Building it

Build and power it in stages. Full procedure: revision C.1 section 6, with the differences in revisions D and E.
In outline:

1. **Bare board.** Check for shorts from the 12 V rail, regulator input and reference to ground.
2. **Meter one relay** (3-4 and 9-10 closed unpowered) **and the common-mode choke** (the board assumes windings 1-4 and 2-3) before fitting either.
3. **Supply** with a temporary 2.2 k load on the 12 V rail and a current-limited bench supply at 15 V. Expect 12.0 V on TP1 and TP8. Do the regulator stability checks in revision C.1 section 3: nothing in this project establishes that the regulator is stable.
4. **Reference:** TP2 about 1.8 V.
5. **Bypass relays** K5 and K6: ANT A to OUT 1 continuity unpowered, open when powered.
6. **Panel relays and wiring:** each toggle clicks one relay and lights one LED.
7. **Trip circuit and K7:** OVERLOAD flashes at switch-on; shorting J10 drops K7 and lights the LED.
8. **Passive networks on a VNA**, before T1 goes in: all pad and filter states; trim the toroids.
9. **Amplifier:** TP4 about 5.2 V, TP3 about 4.4 V. Check for oscillation with the input open, shorted and on an antenna.
10. **Ports one at a time:** each TP110 to TP180 about 1.07 V (0.92 to 1.28 V), supply current rising about 34 mA per port.
11. **Measure** everything in section 9.

Every test point is labelled on the board with its expected reading.

## 8. What has been checked

| Check | Result |
| --- | --- |
| Schematic against the design table and the simulation netlist | PASS: 276 components, 152 nets, 601 pins |
| Relay logic, all 16 panel states plus tripped and power-off cases | PASS: 502 contact assertions |
| Board against schematic | PASS: 601 pads, nothing unrouted |
| KiCad 7.0.11 design rule check | 0 violations, 0 unconnected, 0 footprint errors |
| Mechanical fit checks | 34 of 34 |
| KiCad electrical rules check | **Not run.** KiCad 7 has none on the command line. Run it once in the GUI |
| Two-tone, stability, isolation, tolerance simulations | Last run at revision C.1. **Not re-run** for D or E |
| Overload sense level | Simulated at 7 MHz only; detector, timer and relay not simulated |
| Power-off bypass loss and match | **Not simulated** |

## 9. Still to verify

**On real parts, before drilling or soldering**
- Relay contact sense; common-mode choke windings and height; 2N7000 pinout.
- TO-220 in the heatsink channel; T1 core on its pads; toroids, film capacitors, SOT-89 pads.
- Chassis bend radius, lip and corner tabs; BNC nut, nose and thread length; DC plug in its hole.

**On the bench**
- Regulator stability at start-up, across load and into dropout.
- Gain flatness, noise figure, two-tone intercepts with the pad out and in, port-to-port isolation, output return loss.
- Stability with real cables and receivers on the outputs.
- T1 at the low end of the range.
- Overload trip level at 1, 7 and 28 MHz; hold time; behaviour under a continuous overload.
- Bypass path loss and match with the power off; OUT 1 compared with the other ports with the power on.
- Relay coil voltage; heatsink temperature after half an hour at your supply's real voltage.
- The wall supply's voltage under load, and its noise.

## 10. Regenerating

Needs KiCad 7 (with its Python), ngspice, Java, Freerouting 1.9.0, schemdraw, matplotlib and cairosvg.

    cd hardware/amc21
    python3 make_sch.py design_single
    kicad-cli sch export netlist -o amc21_single.net amc21_single.kicad_sch
    kicad-cli sch export pdf -o amc21_single.pdf amc21_single.kicad_sch
    python3 check.py                # schematic, relay logic, simulation match
    ./best_of.sh 3                  # place, route three times, keep the best clean board
    python3 check_pcb.py            # board against schematic
    python3 make_bom.py && python3 make_order.py && python3 make_panel.py

The autorouter is not deterministic, so a re-route will not reproduce this board track for track.

## 11. Revision history

| Revision | Main change |
| --- | --- |
| B | First single-board layout |
| C | Panel controls and indicators on J7; pad moved ahead of the clamp; supply and simulation reworked |
| C.1 | Connector plate and chassis drawings from one set of dimensions; regulator output network |
| D | 15 V input, common-mode choke, heatsink, heavier traces, labelled test points, 2 oz copper |
| E | Overload trip and LED, mute input, power-off bypass to OUT 1 |
