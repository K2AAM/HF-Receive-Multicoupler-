# AMC-21-architecture multicoupler: revision D

Revision D gives the board a proper supply front end for a linear wall supply, heavier supply traces, and test points with
their expected readings printed beside them. The RF design is unchanged from revision C.1: same amplifier, same input
chain, same eight identical ports, same 212 x 141.6 mm outline, same panel header and wiring.

Read with [amc21-revC1.md](amc21-revC1.md) (enclosure, panel, bring-up order) and [amc21-revC.md](amc21-revC.md)
(input chain, simulation). **This document replaces the supply sections of both.**

**Status: simulated design, never built.** No figure here is a measurement.

Tools: KiCad 7.0.11, ngspice 42, Freerouting 1.9.0, Python 3.

## What changed

| Change | Why |
| --- | --- |
| Input is now **15 V DC nominal, 14.5 to 18 V under load** | Gives the regulator real headroom. At 13.8 V it sat on the edge of its specified range |
| **Common-mode choke** L10 (Bourns 8102-RC, 2.5 mH) in both supply legs | Keeps noise riding on the supply lead out. Replaces the single choke in the negative leg |
| 100 nF across the jack (C27), 100 uH series choke kept (L9), **470 uF reservoir** (C26) | Differential filtering ahead of the regulator, and ripple smoothing for an unregulated supply |
| TVS is now P6KE27A; input capacitors are 50 V | Stand-off 23.1 V suits the higher input; the capacitors are rated above the 37.5 V it can let through |
| **Relays and panel LEDs moved to the 12 V rail** through R25 (10 ohm) and C25 | 12 V coils should not see an 18 V input. R25 and C25 keep relay switching off the amplifier rail |
| 100 nF at each end of the relay rail (C28, C29) | That rail runs past both switched filters; grounded for RF at both ends it cannot carry signal round them |
| **Board-mounted heatsink** HS1 (Fischer SK 104, 14 K/W), regulator in its channel | 1.4 W at 15 V and up to 3 W at 18 V |
| R26, 0.33 ohm, in series with C22 | In 2 oz copper the rail trace no longer damps the far-end capacitor (see below) |
| Supply path and 12 V feed **1.5 mm wide**; 12 V rail 1.5 mm (was 0.8) | Heavier traces; rail drop to the far port falls from 52 mV to 29 mV in the model |
| **20 test points** (was 5), each labelled with its expected reading | Bring-up without probing component legs |
| Designed for **2 oz copper** | Your choice. Minimum track and gap stay 0.2 mm, which fabs accept in 2 oz |

Parts: 256 in the schematic, 214 to fit, 16 push-pull option parts.

## Choosing the wall supply

| | |
| --- | --- |
| Best | A **regulated linear** 15 V DC supply, 0.8 A or more, 2.0 mm centre-positive plug |
| Acceptable | An unregulated linear supply that measures **14.5 to 18 V at 0.4 A**. Check it loaded: a "15 V" unregulated supply can sit at 20 V or more at this light a load |
| Avoid | Switching wall supplies if you can. The filtering will take a lot out, but a linear supply has nothing to take out |
| Absolute limits | 23 V (TVS stand-off). Above about 18 V the regulator runs hot and may shut itself down |

**Headroom.** The regulator needs 13.6 V at its pin to be inside its specified range.

| Case | At the jack | Current | Path resistance | At the regulator |
| --- | --- | --- | --- | --- |
| Typical, everything on | 15.0 V | 0.41 A | 0.55 ohm | 14.8 V |
| Worst case | 14.5 V | 0.50 A | 0.85 ohm | 14.1 V |

So the regulator is inside its guaranteed range in every case, which revision C.1 could not claim. Path resistance: jack
contacts up to 0.06, polyfuse up to 0.12 (0.22 after a trip), L9 up to 0.28, common-mode choke 0.18 (two windings), traces 0.01.

**Heat.** Heatsink 14 K/W plus about 4 K/W for the regulator and its joint.

| Input under load | Regulator dissipation | Rise above the air in the box |
| --- | --- | --- |
| 15 V | 1.4 W (1.6 W worst case) | about 25 to 30 C |
| 18 V | 2.6 W (3.0 W worst case) | about 47 to 54 C |
| 22 V | about 5 W | too hot: expect thermal shutdown |

**Ripple.** An unregulated supply's 120 Hz ripple is too slow for the chokes to touch; the regulator deals with it (its
rejection is specified at 120 Hz, and it now has the headroom to deliver it). The chokes and C26 work from about 1 kHz up.
How well the common-mode choke works at HF depends on its winding capacitance, which Bourns does not give: bench item.

## Regulator output network in 2 oz copper

Thicker, wider copper cut the rail's resistance from about 0.17 ohm to 0.05 ohm, so the trace no longer damps C22.
Without help the whole network would fall to 0.03 to 0.09 ohm, below the LM2940's 0.1 ohm minimum. R26 (0.33 ohm) now sits
in series with C22, matching R24 on C20.

| Capacitor ESR assumed | Network, 1 kHz to 100 kHz |
| --- | --- |
| 0.03 ohm (hot, or a good unit) | 0.18 to 0.19 ohm |
| 0.15 ohm (typical, 20 C) | 0.23 to 0.25 ohm |
| 0.30 ohm (maximum, 20 C) | 0.30 to 0.32 ohm |
| 1.0 ohm (maximum, -10 C) | 0.53 to 0.66 ohm |

All inside the 0.1 to 1 ohm window, with more margin at the bottom than revision C.1 had. As before, this is arithmetic
against the datasheet, not a simulation of the regulator's loop: its stability is a bench measurement.

## Relay and indicator rail

- R25 drops 0.6 V with all four relays and all LEDs on, leaving about 11.4 V. Coils need 9 V to operate.
- LED current is now 2.9 mA each (was 3.5).
- The POWER LED now shows that the 12 V rail is up, not merely that the jack has voltage.
- The checker confirms the rail comes only from the 12 V rail through R25, carries C25, C28 and C29, and never reaches a connector directly.
- Panel wiring and the J7 pinout are unchanged from revision C.

## Test points

Keystone 5000-series loops. The label on the board is the expected reading.

| Test point | Net | Label | Where |
| --- | --- | --- | --- |
| TP6 | After the fuse | RAW IN | Beside F1 |
| TP7 | Regulator input | REG IN | Beside C26 |
| TP1 | 12 V rail, near end | 12V | Left end of the rail |
| TP8 | 12 V rail, far end | 12V FAR | Right end of the rail |
| TP9 | Relay rail | RLY 11.5V | Beside R25 |
| TP2 | Sink reference | 1.8V | Left edge |
| TP4 | Q1 emitter | 5.2V | Followers |
| TP3 | Q2 emitter | 4.4V | Followers |
| TP110 to TP180 | Each port's sink emitter resistor | 1.07V | One per port. 1.07 V across 33 ohm is 32 mA; 0.92 to 1.28 V is inside the predicted spread |
| TP5, TP10, TP11, TP12 | Ground | GND | Spread across the board |

Not added: test points on the relay coil lines (they are already on J7's pins) and on the T1 primary (its own pad is the access point for the VNA).

## Board

- Supply corner re-laid: jack, C27 and L9 beside the heatsink; fuse, TVS, common-mode choke and reservoir in the row below, with the reservoir directly under the regulator's input pin.
- The K3-to-K4 link is now fixed on the top layer, like the K2-to-K3 link. The router had started dropping it to the bottom.
- Bottom layer carries about 20 mm of track in total (two short filter-relay links of 5 and 9 mm and one 6 mm relay coil line). No signal vias.
- All eight ports still come from one copper template, now including the bias test point.
- RF trace lengths: `hardware/amc21/routing_summary.txt`.

## Checks

| Check | Result |
| --- | --- |
| Schematic against design table and simulation | PASS |
| All 16 relay combinations, coil, flyback, indicator and J7 checks | PASS |
| Board against schematic | PASS, 0 unrouted |
| KiCad 7.0.11 DRC | 0 violations, 0 unconnected, 0 footprint errors |
| KiCad ERC | **Not run** (no command-line ERC in KiCad 7). The checker's own pin rules pass |

Simulation: bias, gain and isolation re-run with the new rail model and unchanged within 1 dB. The full two-tone and
stability set was **not** re-run for revision D, since nothing in the signal path changed.

## Bring-up differences from revision C.1

1. **Before fitting L10, check its windings with a meter.** The board assumes pins 1-4 are one winding and 2-3 the other.
   If the part is 1-2 and 3-4 it would short the supply through a winding (the polyfuse would trip).
2. Supply step: feed 15 V. TP6 and TP7 should read within about 0.3 V of the jack; TP1 and TP8 12.0 V. Keep the 2.2 k temporary load from TP1 to ground.
3. Find dropout by lowering the supply: expect TP1 to start falling when TP7 is around 12.3 to 12.6 V.
4. Relay step: TP9 about 11.9 V with nothing energized, about 11.4 V with everything on.
5. Ports: read each port's bias directly on TP110 to TP180.
6. Feel the heatsink after 30 minutes at your supply's actual voltage.

## Still open

**New in this revision**
- Common-mode choke winding assignment and height (sources give 15 or 23 mm; the chassis has room for either).
- Heatsink: that the TO-220 sits in the channel as drawn, screw or clip fixing, and its solder pins against the 2.5 mm holes.
- The wall supply's real voltage under load, and its noise.
- P6KE27A figures are the standard series values; I did not re-fetch its datasheet.
- R24, R26 part number (candidate).

**Carried over:** everything in revision C.1's list: regulator stability on the bench, enclosure fit, T1, relay contact
sense, all RF performance, KiCad ERC in the GUI.
