# Revision E.1: assembly, commissioning and troubleshooting

> **Superseded by [amc21-revE2-commissioning.md](amc21-revE2-commissioning.md).** Do not build a revision E.2 board from this manual: the jumper defaults, the fit lists and several expected readings differ.

For the design itself see [amc21-revE1.md](amc21-revE1.md). This manual builds the board in seven stages, each with a
test that must pass before the next stage is soldered. **Expected readings are simulated or calculated, not measured;
write down what you actually see.** If a reading is well outside the range given, stop and use the troubleshooting
section.

## Instruments and their limits

| Instrument | Used for | Limit to respect |
| --- | --- | --- |
| B&K 1652 bench supply | Powering the board through J6 | Set 15.0 V. Use the current limits given in each stage |
| HP 34401A | All DC readings | For TP16 (HOLD) select the high-impedance input (over 10 G ohm, 10 V range); on 10 M ohm it reads about 25 % low |
| S4401A VNA | Response, match, isolation, bypass path | Keep the level at the VNA ports under 0 dBm. Set the source to -10 dBm for every sweep here. Never sweep into a powered-off board with the pad out expecting gain |
| R&S SMG | Clean single tone for gain, compression and trip tests | Its maximum output is below the trip level; see "what the bench cannot do" |
| HP 8601A | Second tone for two-tone tests; highest-level source on the bench | Harmonics and noise are worse than the SMG's: low-pass filter it for distortion work |
| AN/URM-26D | Not needed. Could serve as a third source above 4 MHz | |
| Tektronix 2465A | Oscillation checks, relay timing, supply ripple | Use a x10 probe with a short ground spring for oscillation checks. Do not probe transistor bases directly: use the emitter test points |
| TinySA Ultra | Harmonics, intermodulation, noise floor | Keep its input under 0 dBm with the Kay attenuators. It is not a calibrated power meter |
| Kay 431C attenuators | Level setting, protecting the analyser | Rated for low power: never put more than 0.5 W into one. Check the rating plate |

### What the bench cannot do without more equipment

| Test | Why | What is needed |
| --- | --- | --- |
| RF overload trip with the pad **in** (about +31 dBm) | No generator here delivers 1 W | A linear amplifier of 2 W or more for HF, a 5 W 20 or 30 dB power attenuator, and a way to read power (a QRP wattmeter is enough) |
| RF overload trip with the pad **out** (about +20.5 to +22 dBm) | The SMG stops below this. The 8601A may reach it on its highest range; do not assume so | The same amplifier, or confirm the 8601A's level on the scope into 50 ohm first (+21 dBm is 7.1 V peak to peak) |
| Third-order intercept near the +39 dBm the model predicts | Needs two tones of about +10 dBm each at the input, isolated from each other, and an analyser that does not make its own products | A hybrid combiner (not a resistive tee), a 6 dB pad on each generator, a low-pass filter on each, and about +17 dBm from each generator. The TinySA can read the products only with 30 dB of attenuation ahead of it and 1 kHz resolution; treat any figure above +30 dBm as a lower bound |
| Noise figure | No calibrated noise source | A noise source of known ENR and a low-noise preamplifier ahead of the analyser (Y-factor), or a gain method: terminated input, measure the output noise density with a preamplifier of known gain and noise figure |
| Second-order intercept | Generator harmonics mask it | Low-pass filter on each generator, cutting off below the sum frequency |

The detector, timer, latch, mute and undervoltage functions can all be tested completely with **DC only** (stage 2).

## General rules

- Leave the push-pull option parts (Cx2, Rx7 in every port) out. Fit a wire link at Rx4.
- The ten SOT-89 transistors go on first within their stage: tin one outer pad, place, solder the tab last. Pin 1 (base) is the left pin with the tab away from you and the marking up.
- The eight 1 W resistors (R14, R15, R16, R17, R18, R23, R38, R39) have a 10.16 mm lead pitch. Mount them 1 to 2 mm clear of the board.
- Before fitting **any** relay, check one EC2-12NU with a meter: 3-4 and 9-10 closed with no coil voltage. Coil is 1 (+) and 12.
- Before fitting L10, check its windings: the board assumes pins 1-4 are one winding and 2-3 the other.
- Check the 2N7000's pinout against its datasheet: flat towards you, leads down, the board expects source, gate, drain from left to right.
- U3 (TL431) can go in either way round as far as its outer pins are concerned: they are joined. The flat still follows the silkscreen.

## Stage 1: supply and references

**Fit:** J6, F1, D11, C27, L9, L10, C26, C19, U1 on HS1 (compound, screw or clip), R24, C20, C21, R26, C22, C23, R25, C25, C28, C29,
R12, D9, C17, TP1, TP2, TP5 to TP9. Solder a temporary 2.2 k resistor from TP1 to TP5 (the regulator is specified from 5 mA up).

| Step | Do | Expect |
| --- | --- | --- |
| 1.1 | Meter, no power: TP1, TP6, TP7, TP2 to ground | No shorts. TP1 reads about 1.6 k (2.2 k in parallel with the reference) |
| 1.2 | Supply 15.0 V, limit 100 mA | Under 25 mA |
| 1.3 | TP6 (RAW IN), TP7 (REG IN) | 14.9 to 15.0 V; TP7 within 0.1 V of TP6 at this current |
| 1.4 | TP1, TP8 (12 V near and far) | 11.64 to 12.36 V (LM2940 limits), both the same |
| 1.5 | TP9 (relay rail) | Within 0.1 V of TP1 |
| 1.6 | TP2 (reference) | 1.75 to 1.95 V. With no sinks fitted yet the LED takes the full 6.8 mA, so this reads up to 0.1 V above its final value |
| 1.7 | Scope on TP1, AC coupled, 20 mV/div, 20 MHz limit off | No oscillation. Add a 100 ohm load (120 mA) by hand: still none, and the step settles without ringing |
| 1.8 | Lower the supply slowly | TP1 starts to fall when TP7 is about 12.3 to 12.6 V. Note the figure |
| 1.9 | Reverse the supply leads for two seconds at a 2 A limit | Supply goes into limit, F1 warms and opens. Nothing else is harmed. Let F1 cool for a minute |

Scope sketch for 1.7: probe tip on TP1, ground spring on TP5.

## Stage 2: relay logic, overload protection and mute (DC only)

**Fit:** all seven relays, D12 to D18, D21, Q5, R52, R53, C35, R13, R19 to R22, J7 and the panel harness, U2 (a socket is worth fitting), U3,
R40, C36, C37, R42, R27, D20, R28, C30, R29, C32, R30, R33, R34, R35, C31, D22, R31, R32, R36, R43, R44, R45, C39, R46, D23, D24, D19,
R47, R37, J9 with the OVERLOAD LED, R48, R49, R50, J10, C34, R41, C33, D25, J11, R51, JP1 (shunt on 1-2, AUTO), JP2 (shunt fitted), TP13 to TP16.
The clamp diodes D1 to D8 are not needed yet.

Remove the 2.2 k: the three always-on relays now load the regulator.

| Step | Do | Expect |
| --- | --- | --- |
| 2.1 | Power up, limit 250 mA | Three relays click (K5, K6, then K7). About 55 mA with all toggles down. OVERLOAD LED off after the first instant |
| 2.2 | TP13 | 2.47 to 2.52 V |
| 2.3 | TP14 (K7 DRV) | Over 10.5 V |
| 2.4 | TP16 (HOLD), high-impedance meter | 11.2 to 12.0 V, equal to the logic supply |
| 2.5 | TP15 (OVS) | 0 V, within 2 mV |
| 2.6 | Each toggle up in turn | One relay clicks, one LED lights, current rises about 15 mA each. All four up: about 115 mA |
| 2.7 | Coil voltage across any energized relay | 11.0 to 12.3 V |
| 2.8 | **Detector.** Second supply (or the 1652's other output) through a **1 M ohm** resistor to TP15, negative to ground. Raise it from zero | K7 drops out and OVERLOAD lights at **3.8 to 5.7 V** (nominally 4.7 V: 47 mV at the comparator). Note the figure |
| 2.9 | Leave it above the trip point | K7 stays out: the detector holds it off continuously. Remove the 1 M: K7 returns after **1.1 to 1.7 s** (nominally 1.4 s) |
| 2.10 | Touch the 1 M to TP15 for an instant with the supply at 8 V | One trip, one hold period, automatic return. Time it on the scope: channel 1 on TP14, single sweep, 500 ms/div |
| 2.11 | **Mute.** Short J10 | K7 out and LED on at once; back about 10 ms after the short is removed |
| 2.12 | Trip as in 2.10 and short J10 within the hold time; keep it shorted for five seconds | K7 stays out for the whole five seconds and returns only when the short is removed |
| 2.13 | **Latch.** Power off, JP1 shunt to 2-3, power on | K7 pulls in normally at switch-on |
| 2.14 | Trip as in 2.10 | K7 stays out indefinitely. Shorting and releasing J10 does not bring it back. Shorting J11 (RESET) does. So does cycling the power |
| 2.15 | **Undervoltage.** JP1 back to 1-2. Lower the supply slowly | K7 drops out when TP1 is about 9.1 V; K5 and K6 stay in until much lower. Raise it: K7 returns at about 9.5 V |
| 2.16 | Scope on K7's coil return (the anode of D17) during a mute | A spike to about 28 V, no higher. If it reaches 60 V the zener D21 is open or reversed |
| 2.17 | **Bypass relays**, power off: ANT A centre pin to OUT 1 centre pin | Continuity, under 1 ohm. Neither is shorted to ground. With JP2's shunt removed: open |
| 2.18 | Power on: ANT A to OUT 1 | Open. K5 pin 3 (the bypass line) to ground: a short |

Connection sketch for 2.8:

    second supply (+) ---[ 1 M ]--- TP15 (OVS)        second supply (-) --- TP5 (GND)
    scope ch 1: TP14 (K7 DRV)      scope ch 2: TP16 (HOLD) through a x10 probe (it loads the node: timing reads a little long)

## Stage 3: input networks and bypass path (VNA)

**Fit:** J1, J8, GDT1, GDT2, R14, R38, the pad (R15 to R18, R23, R39), D1 to D8, the band-stop and high-pass parts, the low-pass parts,
J110 (OUT 1 jack), but **not T1**.

VNA port 1 to ANT A. VNA port 2 through a short coax tail soldered to the T1 primary pad (pad 1) and ground. Port 2 is the 50 ohm load;
add no resistor. Source -10 dBm, 100 kHz to 100 MHz. Unit powered (the relays must be in).

| Step | State | Expect (simulated) |
| --- | --- | --- |
| 3.1 | All toggles down | Loss under 0.5 dB to 30 MHz, about 1 dB at 50 MHz, more than 30 dB down at 88 MHz. Return loss better than 17 dB to 30 MHz (these are for the complete unit; into the VNA's 50 ohm in place of T1 they should be close) |
| 3.2 | ATT up | 10.1 dB more loss, flat within 0.1 dB to 30 MHz. With 5 % resistors allow 9.6 to 10.6 dB. Return loss better than 20 dB |
| 3.3 | AM REJECT up | More than 40 dB down at 1 MHz, about 4 dB at 1.8 MHz, within 0.3 dB of step 3.1 from 3.5 MHz up. Trim L4 to L6 for the notch. Return loss 14 dB at 3.5 MHz, better above |
| 3.4 | HPF up | About 30 dB down at 1 MHz, 0.4 dB at 1.8 MHz, within 0.1 dB of step 3.1 from 3.5 MHz up |
| 3.5 | ANT toggle up, VNA port 1 to ANT B | Same as 3.1. ANT A now measures 50 ohm (the termination): return loss better than 25 dB |
| 3.6 | Mute (short J10) | More than 60 dB of loss at 7 MHz: the antenna is lifted and the amplifier side grounded |
| 3.7 | **Bypass.** Power off. VNA port 2 to OUT 1 | Loss under 0.3 dB and return loss better than 15 dB to 30 MHz. Acceptance: loss no more than 1 dB |
| 3.8 | Power on, port 2 still on OUT 1 | Essentially no transmission (expect more than 60 dB down): the port amplifier is not fitted yet and the bypass is open and grounded |

## Stage 4: common amplifier

**Fit:** remove the coax tail. T1, R1 to R9, C14 to C16, C24, D26, D27, Q1, Q2, Q3, R10, R11, TP3, TP4.

| Step | Do | Expect |
| --- | --- | --- |
| 4.1 | Power up, limit 300 mA | About 110 mA with the toggles down |
| 4.2 | TP4 (Q1 emitter) | 5.0 to 5.5 V |
| 4.3 | TP3 (Q2 emitter) | 4.2 to 4.7 V |
| 4.4 | Across R8 (27 ohm) | 1.0 to 1.2 V (about 40 mA) |
| 4.5 | TP2 | 1.75 to 1.90 V |
| 4.6 | Scope on TP3, x10 probe, 5 mV/div, full bandwidth, with ANT A open, shorted, and on the antenna | No oscillation in any case. Repeat with every toggle combination |
| 4.7 | Feel Q1 and Q2 after five minutes | Warm, not hot (about 0.1 W and 0.3 W) |

## Stage 5: two output channels

**Fit ports 1 and 5** (one on each half of the bus): for each, Cx0, Rx0 to Rx3, Cx1, link at Rx4, Qx0, Qx1, Rx5, Rx6, Rx8, Cx3, Rx9, TPx0, and J150.
With only two ports fitted the reference LED carries more current than it will with eight, so TP2 and the port currents read slightly high:

| | Two ports | Eight ports |
| --- | --- | --- |
| TP2 | 1.83 V | 1.82 V |
| TP110, TP150 | 0.94 to 1.30 V (1.09 V nominal) | 0.92 to 1.28 V (1.08 V nominal) |
| Supply current, toggles down | about 180 mA | about 385 mA |

| Step | Do | Expect |
| --- | --- | --- |
| 5.1 | Power up, limit 400 mA. TP110 and TP150 | As in the table. Port emitters about 5.6 V |
| 5.2 | Terminate OUT 5 in 50 ohm. VNA port 1 to ANT A, port 2 to OUT 1, -10 dBm | Gain -0.5 to -1.3 dB from 100 kHz to 30 MHz, flat within 0.5 dB from 1 to 30 MHz |
| 5.3 | VNA port 2 to OUT 5, OUT 1 terminated | The same within 0.2 dB |
| 5.4 | VNA port 1 to OUT 1, port 2 to OUT 5, ANT A terminated | Isolation. The model says about 70 dB; anything over 40 dB meets the target. Record it across the band |
| 5.5 | VNA S11 at OUT 1 with everything else terminated | Return loss better than 15 dB (model: better than 30 dB) |
| 5.6 | VNA S11 at ANT A | Better than 15 dB to 30 MHz |
| 5.7 | Scope on OUT 1 with OUT 5 open, shorted, and on a few metres of open-ended coax; then the other way round | No oscillation. The level on the port being watched changes by less than 0.1 dB |
| 5.8 | SMG at 7 MHz into ANT A, TinySA on OUT 1 through 30 dB. Raise the level from -10 dBm | Gain stays within 0.1 dB to at least +10 dBm. Second and third harmonics more than 60 dB down at 0 dBm (generator harmonics permitting) |
| 5.9 | Power off, VNA ANT A to OUT 1 | The bypass path as in 3.7: the port 1 amplifier is disconnected by K6 |

## Stage 6: complete eight-port assembly

Fit the remaining six ports **one at a time**. After each: its TPx0 reads 0.92 to 1.28 V and the supply current has risen by 32 to 36 mA.

| Step | Do | Expect |
| --- | --- | --- |
| 6.1 | All eight fitted, toggles down | 370 to 400 mA. All toggles up: 430 to 460 mA |
| 6.2 | TP2 | 1.76 to 1.86 V |
| 6.3 | TP1 and TP8 | Within 40 mV of each other |
| 6.4 | Scope on TP1 | No oscillation at full load. Repeat 1.7 |
| 6.5 | Gain to each output in turn, others terminated | All eight within 0.2 dB of each other |
| 6.6 | Isolation, adjacent pairs and OUT 1 to OUT 8 | Over 40 dB everywhere. Note the worst pair and frequency |
| 6.7 | Heatsink after 30 minutes at your wall supply's real voltage | Hot but touchable at 15 V (about 55 C); at 18 V it will be too hot to hold (about 75 C) and that is still inside ratings |
| 6.8 | Two-tone test if the equipment allows (see the first table) | No third-order product above the analyser's own at +5 dBm per tone |

## Stage 7: enclosure and acceptance

1. Check the chassis against `hardware/amc21/panel/mechanical_dimensions.md` before drilling: bend radius, lip, corner tabs.
2. Drill the rear wall (eight BNC holes and the MUTE jack), the side-wall window, the plate, the front panel and the six standoff holes.
3. Fit the board as described on the drilling drawing. Wire the panel harness, the OVERLOAD LED to J9, the MUTE jack to J10 with a twisted pair, and the RESET button to J11 if you use LATCH.
4. Repeat 2.6, 2.11, 3.7, 5.2, 6.6 and 6.7 with the lid on.
5. With receivers connected and an antenna on ANT A, listen for the unit's own noise with the antenna replaced by a 50 ohm load.

**Acceptance targets** (from the Rev E.1 specification; targets, not guarantees):

| Parameter | Target | How it is measured here |
| --- | --- | --- |
| Gain per port | about -1 dB | 5.2, 6.5 |
| Flatness, 1 to 30 MHz | within 0.5 dB | 5.2 |
| Input and output return loss | 15 dB or better | 5.5, 5.6 |
| Port isolation | 40 dB or better | 6.6 |
| Input third-order intercept | +30 dBm or better | 6.8, lower bound only with this bench |
| Noise figure | 12 dB or less | not measurable with this bench alone |
| Bypass loss | 1 dB or less | 3.7 |
| Pad | 10 dB within 0.5 dB | 3.2 |
| Stability | no oscillation with any load | 4.6, 5.7, 6.4 |
| Thermal | within ratings | 6.7 |

## Troubleshooting

| Symptom | Likely cause | Check |
| --- | --- | --- |
| Supply goes into current limit at switch-on | L10 fitted with the other winding arrangement; D11 reversed; solder bridge on the 12 V rail | Meter L10's pins out of circuit. D11's band is towards the fuse side. Lift R25 and R40 to split the rails |
| TP1 low (under 11.6 V) with 15 V in | Regulator in dropout: too much drop ahead of it, or a tripped polyfuse | TP6 and TP7. F1 reads about 0.1 ohm cold |
| TP1 oscillates | Output capacitor network: R24 missing or wrong value, C20 not a low-impedance type | R24 0.33 ohm. C20 as specified. Stop and do not continue until this is clean |
| TP2 far from 1.8 V | D9 is not a red LED, or is reversed | D9 lights dimly in normal use |
| A relay does not click | Coil pins 1 (+) and 12 swapped by a reversed part; flyback diode reversed (it then shorts the coil and the toggle line draws current) | Coil voltage. Diode band towards the relay rail |
| K7 never pulls in; OVERLOAD LED on | TP13 not 2.5 V (U3 or R42); TP16 low (C31 leaky or wrong way round a polarised substitute, JP1 shunt missing); J10 shorted; supply under 9.5 V; D22 to D24 reversed | TP13, TP16, TP14. Pull U2: TP14 should rise to 11 V and K7 pull in. If it does, the fault is at a comparator input |
| K7 pulls in but never trips in 2.8 | R33 or R30 wrong; R29 open; U2 pin 4 or 5 not soldered | U2 pin 5 should read 43 mV; pin 4 should follow TP15 |
| K7 chatters at the trip point | R34 missing (no hysteresis) or C31 open (no hold) | TP16 should fall to under 1 V at a trip and take over a second to recover |
| Hold time very short or very long | C31 or R31 value; meter or probe loading TP16 | Time it on TP14, not TP16 |
| Trips with no signal | Offset or leakage at TP15 | TP15 must read 0 V. Check D20's direction and C30 |
| LATCH mode comes up latched at switch-on | C31 fitted between HOLD and ground instead of HOLD and the logic supply (wrong holes) | C31's pads: one on U2's supply, one on TP16 |
| No signal with K7 in | K5 or K7 contact sense opposite to the footprint; JP2 irrelevant here | Continuity ANT A to K2 pin 4 with power on |
| Gain low by 6 dB or more | T1 wound or connected as 1:1; a port's 47 ohm (Rx8) wrong | TP4 and TP3 correct means the DC is fine: look at T1 |
| A port's test point reads 0 V | Sink transistor reversed, Rx6 open, link Rx4 missing | Port emitter should be about 5.6 V |
| A port's test point reads high and the BFQ19S is hot | Oscillation, or the base stopper Rx0 missing | Scope on the port emitter |
| Oscillation at VHF or UHF on any emitter | A base stopper (R4, R6, Rx0) not close to the transistor; missing collector bypass (C15, C24, Cx1) | Touch a 100 pF capacitor from the emitter to ground: if it changes, look at that stage |
| OUT 1 lower than the others when powered | K6 contact resistance or a poor joint at K6 | Compare 5.2 and 5.3 |
| Bypass path dead with power off | JP2 shunt missing; K5 or K6 contact sense | 2.17 |
| Mute does nothing | D19 reversed; R41 open | U2 pin 9 should fall under 2 V with J10 shorted |
| Hum or supply noise on the outputs | Switching wall supply; ground loop through the MUTE lead | Try a linear supply. Disconnect the MUTE lead |
