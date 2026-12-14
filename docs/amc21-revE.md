# AMC-21-architecture multicoupler: revision E

Revision E adds three things at the input: an **overload trip** that disconnects the antenna, a **power-off bypass**
that hands the antenna to OUT 1 when the unit is unpowered, and a **mute input** for use beside a transmitter. The
amplifier, filters, ports, supply, outline, mounting holes and J7 panel harness are unchanged from revision D.

For the whole design in one place, read [amc21-build.md](amc21-build.md). This document covers only what changed.

**Status: simulated design, never built.** No figure here is a measurement.

Tools: KiCad 7.0.11, ngspice 42, Freerouting 1.9.0, Python 3.

## What changed

| Change | Why |
| --- | --- |
| **K7 antenna disconnect** between the antenna relay and the pad | Lifts the antenna and grounds the amplifier input on overload, on mute, and for a moment after switch-on |
| **Overload trip**: R27, D20, R28, Q4, R31, C31, R32, Q5 | Senses current in the clamp diodes and releases K7. No comparator, no microcontroller |
| **OVERLOAD LED** on a new two-pin header J9 (Q6, R37) | Lit whenever the antenna is disconnected |
| **MUTE input** on a new two-pin header J10 (D19, C33) | Ground it from a PTT or amplifier-key line to disconnect the antenna during transmit |
| **Power-off bypass**: K5 at the input, K6 at OUT 1, joined by a line down the left board edge | With no power, ANT A is connected straight to the OUT 1 jack, so one receiver still works |
| R25 is 4.7 ohm (was 10) | The relay rail now carries two more coils all the time |
| K1's ANT B crossover is a fixed 7 mm link on the bottom layer | The router otherwise ran ANT B right round the ANT A input |

Parts: 276 in the schematic, 234 to fit, 16 push-pull option parts. Seven relays (was four).

J7 and its ten-way harness are **unchanged**; a revision C or D panel harness still fits. J9 and J10 are separate
two-pin headers beside it.

## Input chain

ANT A / ANT B jacks and gas tubes → K1 select → **K5 bypass** → **K7 disconnect** → K2 pad → clamp → K3 band-stop → K4
high-pass → low-pass → T1.

| Relay | Coil | Released | Energized |
| --- | --- | --- | --- |
| K5 | Relay rail to ground: on whenever the unit is powered | Antenna to the bypass line | Antenna to K7. Second pole grounds the bypass line |
| K6 | 12 V rail to ground: on whenever the unit is powered | Bypass line joined to the OUT 1 jack | Line lifted from the jack and grounded |
| K7 | Relay rail, switched by Q5 | Antenna lifted, amplifier input grounded | Antenna connected (normal) |

K7 is energized in normal use, so anything that removes its drive (overload, mute, a failed driver, no power)
leaves the input disconnected and grounded. The bypass line is grounded at both ends while the unit is powered, so it
cannot carry signal round the amplifier.

## Overload trip

The clamp is two strings of four 1N4148 from the signal line to ground. The string that conducts on positive peaks now
returns to ground through R27 (27 ohm) with D20 across it. Nothing flows there until the clamp conducts, so the trip
adds nothing to the small-signal path.

1. Clamp current makes a voltage across R27. D20 limits it to one diode drop and carries the current beyond that.
2. Through R28 (1 k) that voltage turns on Q4 on the signal peaks. Q4 empties the hold capacitor C31 (1 uF).
3. With C31 empty, Q5 (2N7000) turns off and K7 releases: antenna lifted, amplifier input grounded.
4. With the antenna gone the clamp current stops. R31 (1 M) recharges C31; when it passes Q5's gate threshold K7 pulls
   in again. If the overload is still there it trips again.
5. Q6 (2N7000), driven from K7's coil return, lights the OVERLOAD LED whenever K7 is released.

**Simulated trip level, 7 MHz carrier** (`sim/amc21/ovl.py`, results in `sim/amc21/ovl_result.txt`):

| At the antenna jack | Pad out: peak across R27 | | Pad in: level for the same reading |
| --- | --- | --- | --- |
| +18 dBm | 86 mV | clamp just starting | |
| +20 dBm | 298 mV | no trip | +30 dBm |
| +21 dBm | 436 mV | no trip | +31 dBm |
| +22 dBm | 571 mV | about where Q4 starts to conduct | +32 dBm |
| +23 dBm | 663 mV | trips | +33 dBm |

So the trip is at roughly **+22 to +23 dBm with the pad out and +32 to +33 dBm with it in**. That is the sense
voltage only. Q4, the timer and the relay are **not simulated**, the diode model is generic, and Q4 will need more
drive toward 30 MHz than at 7 MHz, so the trip level will rise with frequency. Measure it.

**Timing, calculated from part values, not simulated.** Reconnection comes about 0.2 s after the overload ends (0.07
to 0.3 s across the 2N7000's 0.8 to 3 V gate threshold spread). The same delay applies at switch-on, so the OVERLOAD
LED flashes briefly every time the unit is powered: that is the lamp test. Under a continuous overload the relay
cycles a few times a second, with the antenna connected only for the few milliseconds it takes to trip again.

**What it is for.** The clamp and gas tubes are still what protect the amplifier in the first instant. The trip is
there so that a sustained overload does not sit in the clamp diodes and R27, and so that you can see it happened.

## Mute input (J10) and transmitters

J10 pin 1 is MUTE, pin 2 is ground. Grounding pin 1 pulls Q5's gate low through D19, K7 releases, and the antenna is
lifted with the amplifier input grounded. Open it again and the antenna reconnects after a fraction of the normal hold
time. D19 means nothing on the mute line can drive the board; C33 bypasses the line for RF where it enters.

- Use a contact or open-collector line that pulls to ground: a PTT line, an amplifier-key output.
- Key the mute line **at least 10 ms before RF**. A small signal relay releases in a few milliseconds, slowed slightly by its flyback diode; the figure is an estimate, not a measurement.
- Mount a phono or 3.5 mm jack for it wherever suits your rear panel. No hole is drawn for it.

**This is receive protection, not a T/R switch.** Do not pass transmit power through this board: the relays are
2 A signal relays, the antenna traces are 0.4 mm wide, and the gas tubes fire at 90 V, which is about 80 W in 50 ohm.
A separate antenna relay rated for the transmitter belongs outside this box; its spare contact or the rig's key line
can drive J10.

## Power-off bypass

With no power, K5 and K6 are released and ANT A is wired straight to the OUT 1 jack. K1 is released too, which selects
ANT A; ANT B sits on its 51 ohm termination. The gas tube on ANT A is still across the line. Nothing else is: no pad,
no clamp, no filters.

The line is about 115 mm of 0.4 mm track down the left edge of the board, on the top layer over the ground plane. It
is roughly a 120 ohm line, short enough at HF that the mismatch should be small. **Its loss and match have not been
simulated or measured.**

OUT 1 was chosen because it is the output nearest the antenna jacks. With the unit powered OUT 1 is an ordinary port;
the open relay contact and a few millimetres of track are the only additions to it. Whether that shows up in OUT 1's
isolation or return loss against the other seven is a bench item.

## Supply

Three coils are now on all the time (K5, K6, K7), about 12 mA each, so the unit draws about 0.45 A with every panel
relay on (was 0.41 A). Regulator dissipation at 15 V rises from about 1.4 W to about 1.5 W. The relay rail sits at
about 11.6 to 11.8 V; the test point label still reads 11.5 V.

Once K6 is fitted it loads the regulator with more than the 5 mA it is specified for, so the temporary 2.2 k load in
the bring-up procedure is only needed before the relays go in.

## Board

- K5 and K7 sit between K1 and the pad relay. The trip circuit is in the pocket above the K3-to-K4 link. J9 and J10 are beside J7.
- K6 is at the lower left beside OUT 1. The 1.8 V reference parts and TP2 moved about 1 mm to make room for the bypass line and K6's coil feed along the left edge.
- Bottom layer carries about 72 mm of track: the OVERLOAD LED return (40 mm, DC), ANT B at K1 (18 mm), the trip sense line (9 mm) and one 5 mm relay link. No signal vias. Revision D had about 20 mm.
- The routed board is the best of several autorouter runs, chosen by `score.py`; `hardware/amc21/routing_summary.txt` has the lengths.

## Checks

| Check | Result |
| --- | --- |
| Schematic against design table and simulation (`check.py`) | PASS: 276 components, 152 nets, 601 pins |
| Relay logic: all 16 panel states, powered, tripped and power-off cases, 502 contact assertions | PASS. A deliberately swapped K7 contact produced 94 failures |
| Coil, flyback, indicator, J7, J9, J10 and trip-circuit wiring | PASS |
| Board against schematic (`check_pcb.py`) | PASS: 601 pads, 0 unrouted |
| KiCad 7.0.11 DRC | 0 violations, 0 unconnected, 0 footprint errors |
| Mechanical self-checks (`mech.py`) | 34 of 34 |
| KiCad ERC | **Not run** (no command-line ERC in KiCad 7) |

**Not re-run for revision E:** two-tone intercept, stability, isolation and tolerance simulations. The last full set
is from revision C.1. Two relay contacts and a few centimetres of track were added in series with the input; I expect
no change to those figures but have not shown it.

## Bring-up additions

1. Meter one EC2 relay before fitting any: 3-4 and 9-10 closed with no power.
2. **Bypass, before any power.** Fit K5, K6, D16, D18. With the board unpowered, check continuity from the ANT A centre pin to the OUT 1 centre pin, and that neither is shorted to ground.
3. Power up. Both relays should click. ANT A to OUT 1 should now be open, and the bypass line (K5 pin 3) should read a short to ground.
4. **Trip circuit.** Fit K7, D17, the trip parts, J9 with its LED, and J10. At switch-on the OVERLOAD LED should flash for a fraction of a second and K7 should click in. Measure C31 (about 11.5 V).
5. Short J10: K7 drops out and the LED lights. Open it: K7 returns.
6. Short Q4's collector to ground for a moment (that is C31): same result, with the hold delay on release.
7. With a signal generator and the pad out, raise a 7 MHz carrier until the LED starts to flash. Note the level, then repeat at 1 MHz and 28 MHz. Do not hold it there longer than needed.
8. With the unit off, sweep ANT A to OUT 1 on the VNA for the bypass loss and match.

## Still open

**New in this revision**
- Trip level against frequency, and the hold time, on the bench.
- Whether the relay chattering under a continuous overload is acceptable, or the hold should be lengthened (raise C31).
- Bypass path loss and match; OUT 1 against the other ports with power on.
- Mute timing against your transmitter's key-to-RF delay.
- 2N7000 pinout against the part you buy (source, gate, drain with the flat towards you is assumed).
- C31 part number (candidate).

**Carried over:** everything in revision D's list and revision C.1 section 7: regulator stability on the bench,
common-mode choke winding assignment, heatsink and enclosure fit, T1, relay contact sense, all RF performance, KiCad
ERC in the GUI.
