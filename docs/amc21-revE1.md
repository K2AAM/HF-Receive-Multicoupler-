# AMC-21-architecture multicoupler: revision E.1 (engineering correction)

> **Superseded by revision E.2: [amc21-revE2.md](amc21-revE2.md).** E.2 corrects the Q1 / Q2 protection-diode layout, removes every relay contact that could short the antenna, changes the jumper defaults, adds a clamp on the driver's current sink and replaces the input limits given below, which E.2 found were not supported. This document is kept unchanged below this note as the record of E.1.

Revision E.1 corrects the protection, bypass and attenuator weaknesses of revision E and re-runs every simulation on
the corrected circuit. The architecture is unchanged: one common amplifier, a low-impedance bus, eight independently
buffered 50 ohm outputs, relay-switched input functions, analogue throughout, one two-layer 2 oz board of
212 x 141.6 mm in a Hammond 1444-12825. The J7 panel harness is unchanged.

**Status: a simulated design that has never been built.** No figure in this document is a measurement. Passing
checks and simulations does not make it production-ready; section 14 says what each subsystem's evidence actually is.

Companion documents: [assembly, commissioning and troubleshooting](amc21-revE1-commissioning.md). Earlier revisions
are kept as written: [E](amc21-revE.md), [D](amc21-revD.md), [C.1](amc21-revC1.md), [C](amc21-revC.md).

Tools: KiCad 7.0.11, ngspice 42, Freerouting 1.9.0, Python 3. Distributor data read on 2026-12-15.

## 1. Changelog, and revision E against E.1

| Area | Revision E | Revision E.1 | Why |
| --- | --- | --- | --- |
| Pad resistors | 0.25 W parts (191, 143, 95.3 ohm) | Six 1 W Vishay PR01, in pairs: 200 with 180 (shunts), 160 with 130 (series). 2 W per position, 10.16 mm pitch | At the pad-in trip level the old input shunts each carried more than their rating |
| Unused-antenna load R14 | 51 ohm, 0.25 W | 100 with 100 ohm (R14, R38), 1 W each: 50 ohm, 2 W | It is exposed to the unused antenna with nothing in front of it |
| Overload detector | A transistor's base-emitter voltage and a MOSFET's gate threshold set level and timing | LM339 comparator against a TL431 2.5 V reference, with hysteresis, on the averaged clamp current | Level and timing no longer depend on device thresholds |
| Hold after a trip | About 0.2 s, then retry; chattered under a sustained overload | 1.4 s hold (AUTO), or latched until RESET or power cycle (LATCH), chosen by jumper JP1 | No rapid cycling |
| Undervoltage | None | K7 released below about 9.1 V, allowed above 9.5 V | Defined behaviour in a brownout |
| K7 flyback | Plain diode | Diode in series with a 15 V zener | Coil current collapses in about a third of the time |
| K7 drive | 2N7000 gate straight from the hold capacitor | Comparator output through a divider; the 2N7000 is only a switch | Gate threshold spread no longer matters |
| OVERLOAD LED | Extra 2N7000 | Driven by the comparator; one transistor fewer | |
| Mute input | Diode to the gate | 10 nF at the connector, 2.2 k, 100 nF, clamp diode, diode into the permission node | Tolerates RF, bounce and an applied voltage; overrides reconnection; cannot clear a latch |
| Mute connector | "Fit a jack somewhere" | Phono jack on the rear wall, drawn and dimensioned; in the BOM | |
| OUT 1 and the bypass | Bypass line joined to the jack with the port amplifier still connected | K6 is a true changeover: the jack is on the amplifier **or** on the bypass line | The dead amplifier no longer loads the bypass path |
| Bypass enable | Always on | Jumper JP2; remove the shunt to disable | Installations that need protection during a power cut |
| Q1, Q2 | Unprotected | D26, D27 limit reverse base-emitter voltage | New finding: -2.6 V and -4.3 V at +30 dBm before the relay opens (section 4) |
| Toggle switches | C&K 7101SYZQE, 11.07 each | E-Switch 100SP1T1B1M1QEH, 3.08 each, same hole | Cost |
| Logic supply | n/a | From the 12 V rail through 47 ohm and 10 uF | |
| Test points | 12 plus one per port | Four more: 2.50 V reference, K7 drive, sense, hold | Commissioning without probing IC pins |

Parts: 319 in the schematic: 273 to fit, 24 test points, 6 mounting holes, 16 push-pull option parts left out. Seven relays, as in revision E.

Not changed, deliberately: amplifier, filters, transformer, port circuit, supply, outline, mounting holes, connector
positions, J7 pinout.

## 2. Attenuator and termination power

Pad as built: input shunt 94.7 ohm, series 71.7 ohm, output shunt 94.7 ohm. Simulated attenuation 10.11 dB, flat within
0.02 dB from 100 kHz to 30 MHz; return loss better than 34 dB. With 5 % resistors the Monte Carlo spread is 9.79 to
10.41 dB (200 runs), inside the 10 +/- 0.5 dB target. Measure the six resistors with the 34401A if you want it closer.

**Share of the available power in each position** (arithmetic on the pad values):

| Load on the pad output | Input shunt pair | Series pair | Output shunt pair |
| --- | --- | --- | --- |
| Matched 50 ohm | 0.53 | 0.33 | 0.05 |
| Open circuit | 0.63 | 0.16 | 0.21 |
| Short circuit, or the clamp conducting hard | 0.43 | 0.56 | 0 |

**Simulated with the clamp and sense network as the load, 7 MHz carrier** (`reve1.py sense`):

| At the jack | Input shunts, each | Series, each | Output shunts, each | Note |
| --- | --- | --- | --- | --- |
| +30 dBm (1 W) | 0.27 W | 0.18 W | 0.03 W | Just below the trip level |
| +31 dBm | 0.34 W | 0.24 W | 0.03 W | **Trip level, pad in** |
| +33 dBm (2 W) | 0.53 W | 0.40 W | 0.04 W | Trip failed |
| +36 dBm (4 W) | 1.03 W | 0.86 W | 0.06 W | Trip failed: at the 1 W rating |
| +30 / +33 dBm, load open | 0.29 / 0.55 W | 0.15 / 0.37 W | 0.05 / 0.06 W | |
| +30 / +33 dBm, load shorted | 0.22 / 0.45 W | 0.31 / 0.62 W | 0 | |
| +30 / +33 dBm, 300 pF or 2 uH load | 0.29 / 0.55 W worst | 0.19 / 0.42 W worst | 0.05 / 0.06 W | Reactive loads sit between the open and short cases |

- **Derating.** PR01: 1 W to 70 C ambient, falling linearly to zero at 155 C. Inside the enclosure the air is
  estimated at 36 to 47 C (section 8), so no derating applies.
- **Pulse energy.** With the trip working the exposure is the 2 to 3 ms it takes K7 to open, at most once per hold
  period. At 20 W (+43 dBm) the input shunt pair takes about 13 W for 3 ms: 40 mJ. That is small against the heat
  capacity of the resistor bodies, but **I have not checked it against Vishay's single-pulse curves for the film**.
- **Relay switching.** K2 can be switched under any level below the trip level without exceeding a contact rating
  (2 A, 60 W); K7 opens under the overload itself, at up to about 1.2 A at 20 W.
- **R14 with R38:** 50 ohm, 2 W continuous, so +33 dBm on the unused antenna jack. Nothing limits it below the gas
  tube, which needs 90 V peak (about 80 W into 50 ohm). **This jack has no active protection.**

## 3. Overload detector and timing

### Circuit

1. **Sense.** The clamp string that conducts on positive peaks returns to ground through R27 (27 ohm) with D20 across
   it. R28 and C30 (10 k, 47 nF, 0.47 ms) average the voltage. The clamp diodes are the rectifier: no detector diode is
   added to the signal line, and with the clamp off nothing flows.
2. **Reference.** U3, a TL431 wired as a 2.5 V shunt.
3. **Detector (U2 section 1).** Trips when the averaged sense voltage passes 47 mV; releases at 43 mV.
4. **Hold timer or latch (section 2).** The detector empties C31 (0.47 uF film). In AUTO, R31 recharges it and the
   comparator, with 1 V of hysteresis, releases after 1.4 s. In LATCH, R31 is returned to the comparator's own output,
   which makes it bistable; RESET (J11) or a power cycle clears it. C31 hangs from the logic supply, so the timer starts
   in the connected state at switch-on in either mode.
5. **Combiner (section 3).** K7 is driven only when the detector, the timer, the mute input and the undervoltage
   comparator all permit it. The detector acts on the combiner directly, so disconnection does not wait for C31.
6. **Undervoltage (section 4).** Uses the same 2.5 V reference.
7. **Driver.** Q5 (2N7000) beside K7, gate through a 100 k / 220 k divider with 1 nF.
8. **Indicator.** OVERLOAD LED on the combiner output: lit whenever K7 is released.

The detector has no clock and switches only at a trip. With no overload its only connection to the signal path is
through four reverse-biased diodes in series, about 1 pF, as in revision E.

### Levels (simulated; diode model generic)

| | Pad out | Pad in |
| --- | --- | --- |
| Clamp starts to conduct (1 mA peak) | about +18 dBm | about +28 dBm |
| Input 1 dB compression | +18.0 dBm | about +28 dBm |
| **Detector trips**, 100 kHz to 7 MHz | **+20.5 to +21 dBm** | **+30.5 to +31 dBm** |
| Detector trips, 28 MHz | about +22 dBm | about +32 dBm (inferred from the pad's 10 dB; not run) |
| Shift for the LM339's worst-case offset (9 mV) | +/- 0.4 dB | +/- 0.4 dB |
| Clamp node at the trip level | 3.2 V peak | 3.2 V peak |

The rise at 28 MHz comes from charge storage in the clamp diode model (transit time 20 ns, which is pessimistic for a
1N4148); the real variation should be smaller. To raise the trip level about 1 dB, change R33 from 820 ohm to 1.2 k.

### Timing (simulated logic with behavioural LM339, TL431 and 2N7000 models; relay coil inductance assumed 0.7 H)

| Event | Time |
| --- | --- |
| Carrier applied to detector output, at +21 / +22 / +24 / +30 dBm, pad out | 0.86 / 0.45 / 0.29 / 0.22 ms |
| Detector output to Q5 off | 0.11 ms |
| Q5 off to coil current below 20 % | 0.28 ms with the zener (0.95 ms with a plain diode) |
| Armature release | about 1 ms (KEMET: "approximately 1 millisecond", excluding bounce) |
| **Carrier to antenna disconnected** | **about 1.6 to 2.3 ms**, plus contact bounce |
| Hold before reconnection, AUTO | 1.40 s simulated; 1.1 to 1.7 s with part tolerances. Independent of Q5's gate threshold (0.8, 2.1, 3.0 V all gave 1.40 s) |
| Peak voltage on Q5 at turn-off | 27.8 V (rated 60 V) |

**What the detector does not know.** It senses downstream of K7. Once K7 is open it sees nothing, so it cannot tell
whether the overload is still there. In AUTO it therefore reconnects blind after the hold and trips again if it must:
one 2 to 3 ms exposure every 1.4 s. In LATCH it stays off. A second detector ahead of K7 would allow reconnection only
when the overload has gone, but it would put a rectifier on the antenna line permanently, where its second-order
products could matter; I judged that a worse trade for a receive multicoupler than the jumper, and did not add one.

**Use AUTO for an unattended receive site and LATCH next to a transmitter.**

### Is the 1N4148 clamp adequate?

| Property | Figure | Assessment |
| --- | --- | --- |
| Capacitance | 4 pF per diode, four in series, two strings: about 2 pF on the line | Negligible to 30 MHz |
| Small-signal distortion | Two-tone results are the same with the whole front end removed (section 9) | No measurable contribution below clamp onset |
| Average current per string | +30 dBm: 70 mA. +33 dBm: 118 mA. +37 dBm: 214 mA | 1N4148 average rating is 150 to 200 mA depending on maker: good to +33 dBm continuous |
| Peak repetitive current | +30 dBm: 246 mA. +33 dBm: 394 mA. +40 dBm: 1.03 A | Rating 450 to 500 mA: good to +33 dBm |
| Dissipation per diode | +33 dBm: 0.12 W | Rating 0.5 W |
| Voltage let through | 3.2 V peak at the trip level, 4.6 V at +30 dBm, 7.1 V at +40 dBm | See section 4 |

Larger diodes were considered and not fitted. BAV21-class parts add about 40 % in current for the same capacitance but
recover ten times more slowly, which weakens clamping at the top of the band. Power Schottky or rectifier diodes
carry far more but put tens to hundreds of picofarads of voltage-dependent capacitance on the antenna line, which is
exactly the distortion mechanism this design avoids. The 1N4148 strings stay.

### Input limits

| | Level at either antenna jack | Basis |
| --- | --- | --- |
| Normal operation, pad out | up to about +15 dBm total | Below compression |
| **Maximum continuous, any switch position, protection working or failed** | **+33 dBm (2 W)** | Every part inside its continuous or repetitive rating by simulation and arithmetic |
| Short-term with protection working | up to about 20 W for the 2 to 3 ms before K7 opens | Resistor energy by arithmetic; **diode peak current above 2 W exceeds the repetitive rating and is not verified** |
| With K7 open | Antenna sees an open circuit; the gas tube fires above about 20 W available | The gas tube is not rated to conduct continuously |
| Unused antenna jack | +33 dBm continuous | R14 with R38 |

**This is receive protection. It is not a substitute for a transmit/receive switch rated for the transmitter, and
nothing here makes the unit safe to connect to a transmitting antenna.**

### Failure behaviour

| Failure | Result | Safe? |
| --- | --- | --- |
| Supply lost | K7 released. K5 and K6 release: with JP2 fitted the antenna goes straight to OUT 1 | Amplifier safe. **The OUT 1 receiver is unprotected** unless JP2 is removed |
| Brownout | K7 released below about 9.1 V, restored above 9.5 V; K5 and K6 hold in to a much lower voltage | Yes |
| TL431 open | Reference rises to the supply: the undervoltage comparator releases K7 | Yes |
| TL431 shorted | Detector threshold zero: trips continuously | Yes |
| Q5 open, gate line broken, U2 output stuck low | K7 never pulls in | Yes (no signal) |
| **Q5 shorted drain to source** | K7 permanently energized | **No** |
| **U2 combiner output stuck high**, or U2 removed with power on | K7 permanently energized | **No.** (Pulling U2 is used as a test in the manual for exactly this reason.) |
| D20 shorted | No sense voltage: no trip. The clamp still limits | **No trip** |
| R27 or D20 open | Sense voltage higher: trips early | Yes |
| C31 open or shorted | No hold: reconnects at once, chatters under a sustained overload | Protection degraded |
| Mute lead shorted to ground | Permanently muted | Yes |
| K7 contact welded | Antenna stays connected | **No**; not detectable by this circuit |

A topology in which a single semiconductor fault cannot leave K7 energized would need a second, independent switch in
series with the coil. Not fitted.

## 4. New finding: reverse bias on Q1 and Q2 during an overload

While checking what reaches the amplifier in the milliseconds before K7 opens, the full-circuit transient showed the
first two followers reverse-biased beyond what a BFQ19S base-emitter junction should see:

| At the jack, pad out, 7 MHz | Q1 reverse V_BE | Q2 reverse V_BE |
| --- | --- | --- |
| +21 dBm (trip level) | none | 0.73 V |
| +24 dBm | 0.08 V | 0.88 V |
| +30 dBm, as revision E | **2.58 V** | **4.33 V** |
| +30 dBm, with D26 and D27 | 0.70 V | 0.70 V |

The model has no junction breakdown, so in a real part the junction would avalanche instead, which degrades gain and
noise over time. This applies to every revision since C. **D26 and D27** (1N4148) now limit it to one diode drop. Each
is connected on the far side of its transistor's base stopper, so nothing is added at a base. Two-tone results with and
without them are identical to 0.02 dB (IIP3 39.82 / 39.81 dBm, IIP2 62.53 / 62.55 dBm at 7 MHz), and the stability
screen shows no change with 40 or 100 nH of track to each diode. As routed, the Q1 emitter net is 119 mm long because
of the diodes; it is a node of a few ohms, but shortening it is a reasonable job for whoever next touches the layout.

## 5. Power-off bypass

| | K5 (at the input) | K6 (at OUT 1) | Result |
| --- | --- | --- | --- |
| Powered | Antenna to the amplifier chain; bypass line grounded | **Jack on the port 1 amplifier**; bypass line grounded | Normal. The bypass line is grounded at both ends and floats from both the antenna and the jack |
| Unpowered, JP2 fitted | Antenna to the bypass line | **Jack on the bypass line; amplifier output disconnected** | ANT A to OUT 1, passive |
| Unpowered, JP2 removed | Antenna to an open stub | Jack on an open line | No bypass. OUT 1 dead, antenna open |

K1 releases without power, so the bypassed antenna is always ANT A; ANT B sits on its 50 ohm load.

- **Sequencing.** The relays are break-before-make and move independently (K5 is on the relay rail, K6 on the 12 V
  rail). `check.py` tests all 27 combinations of K5, K6 and K7 each energized, released or in mid-travel. In none is the
  port 1 amplifier output connected to the bypass line, to ground or to the antenna, and in none is the antenna on the
  amplifier input and the bypass line together. Two harmless transients exist: with K5 released and K6 still energized
  the antenna is grounded through the bypass line, and with K6 released and K5 still energized the OUT 1 jack is
  grounded. Each lasts for the difference in the two relays' release times.
- **Power-up and power-down.** K7 is released first on the way down (undervoltage) and pulled in last on the way up.
  The amplifier's own turn-on transient at OUT 1 is about 40 mV peak into 50 ohm in the model (ideal 20 ms ramp).
- **Bypass path** (lumped model, 110 mm of 0.4 mm track taken as a 120 ohm line): loss under 0.05 dB and return loss
  better than 20 dB to 30 MHz; with the line at 90 or 150 ohm, 0.02 to 0.09 dB and 26 to 18 dB. The 1 dB target is met
  with a wide margin in the model. The track impedance is an assumption.
- **Loading when powered.** OUT 1 has one relay contact (taken as 50 milliohm and 4 nH) in series and about 3 pF more
  to ground than the other ports. Its simulated gain is within 0.04 dB of ports 4 and 8 at 30 MHz.
- **Leakage round the amplifier** through the two open contacts and the grounded line: below -130 dB in the lumped
  model. Real leakage will be set by layout coupling, not by this path.

**With JP2 fitted and the power off, the OUT 1 receiver is connected to the antenna with only the gas tube in the
way: no pad, no clamp, no filters, no overload trip and no mute.** Where the installation needs protection through a
power failure, remove JP2's shunt.

## 6. Mute input

| Item | Design | Figure |
| --- | --- | --- |
| Assert | Ground J10 pin 1: dry contact, open collector or open drain | Threshold at the logic is half the supply, about 5.8 V; the input sits at about 1.1 V when grounded. Tolerates several volts of ground difference |
| Current sourced into the contact | | 0.12 mA |
| RF immunity | 10 nF at the connector, then 2.2 k and 100 nF | 720 Hz corner |
| Applied voltage | Positive: blocked by D19, capacitors rated 50 V. Negative: clamped by D25, limited by R41 | +50 V; -15 V continuous |
| Contact bounce | Assert is fast, release is slow | Asserts in 0.1 ms; releases 7.7 ms after the contact opens (simulated) |
| Power-up | No effect | |
| With overload protection | Holds K7 off regardless of the timer; does not touch C31 | Simulated: a trip followed by a 1.9 s mute reconnects only when the mute ends; in LATCH a mute neither clears nor sets the latch |
| Connector | Phono jack, rear wall, 240 mm from the antenna-side wall, 32 mm up, 6.35 mm hole | `panel/chassis_drilling.pdf` |

**Pre-key delay.** Mute filter 0.1 ms, logic and gate 0.1 ms, coil current 0.4 ms (assumed coil inductance), armature
about 1 ms, bounce allowance 1 to 2 ms: about 3 to 4 ms in all. **Key the mute line at least 10 ms before RF; 15 to
20 ms from a sequencer is better.** Reception returns about 10 ms after the line is released.

## 7. RF transistor: availability and alternative

**Infineon BFQ19SH6327XTSA1**, read from DigiKey on 2026-12-15:

| | |
| --- | --- |
| Lifecycle | **Last Time Buy.** Last order 2027-05-15; Infineon's notice gives last delivery 2030-12-15 and "technology has reached end of life" |
| Stock | 46,842 |
| Price | 0.52 at 1, 0.367 at 10, 0.328 at 25, 0.285 at 100 |
| Package and pinout | SOT-89; 1 base, 2 collector (and tab), 3 emitter. Matches the footprint |
| SPICE model | The simulations use an approximate "BFQ19S-class" model written for this project, **not** a manufacturer's model. I did not find or verify one |
| For production or repair | Suitable for a prototype and a small batch bought now. Not suitable for continuing production. Buy spares with the first order |

**Alternative considered: 2SC3357** (NEC/Renesas original, now second-sourced; EVVO's is an active DigiKey line at about
0.15 to 0.25).

| | BFQ19S | 2SC3357 | In this circuit |
| --- | --- | --- | --- |
| Pinout, SOT-89 | 1 B, 2 C, 3 E | 1 B, 2 C, 3 E (EVVO datasheet) | Same footprint |
| V_CEO | 15 V | 12 V | 6.2 V in use; 12.6 V only in a fault. Marginal on paper |
| I_C max | 120 mA | 100 mA | 33 to 40 mA |
| P_tot | 1 W | 1.2 W | 0.2 to 0.3 W |
| f_T | 5.5 GHz | 6.5 GHz | Both far above need; both need the base stoppers |
| V_EBO | 2 to 3 V (not re-read) | 3 V | Protected by D26, D27 for Q1, Q2 |
| Linearity at 32 mA, capacitances, noise at HF | Not compared | Not compared | **Unknown** |
| SPICE model | approximate | none verified | |

It is a credible candidate, not a qualified substitute: it fits and its ratings cover the operating point, but nothing
here shows that its distortion matches. Qualify it by fitting it to two ports of the prototype and comparing two-tone
results directly. **The prototype keeps the BFQ19S.** NXP's BFU590Q was also looked at and rejected: it is obsolete
(last-time-buy date already passed) and rated 12 V.

## 8. Thermal

Dissipation from the simulated operating points; temperatures from **assumed** thermal resistances (SOT-89 on its pads
125 K/W, TO-92 200 K/W, regulator 4 + 1 K/W to a 14 K/W heatsink, enclosure 6 W/m2K). `sim/amc21/thermal.py`.

| Case | Total current | Regulator headroom | Regulator | Whole unit | Air inside | Heatsink | Regulator junction | Port BFQ19S | Q2 | Port sink |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 15 V, 25 C room | 434 mA | 2.76 V | 1.20 W | 6.5 W | 36 C | 53 C | 59 C | 0.20 W, 61 C | 0.29 W, 72 C | 0.15 W, 66 C |
| 14.5 V, 25 C | 434 mA | 2.26 V | 0.98 W | 6.3 W | 36 C | 49 C | 54 C | | | |
| 18 V, 25 C | 434 mA | 5.76 V | 2.50 W | 7.8 W | 37 C | 72 C | 84 C | 0.20 W, 62 C | 0.29 W, 73 C | 0.15 W, 67 C |
| 18 V, 35 C room, rail at 12.6 V | 437 mA | 5.16 V | 2.26 W | 7.9 W | 47 C | 79 C | 90 C | 0.21 W, 73 C | 0.30 W, 85 C | 0.16 W, 79 C |
| 18 V, 35 C room, parts at 60 C | 435 mA | 5.76 V | 2.51 W | 7.8 W | 47 C | 82 C | 95 C | 0.20 W, 72 C | 0.29 W, 83 C | 0.15 W, 78 C |

All relays and LEDs on. Limits: regulator 125 C, transistors 150 C. Everything is inside its rating at the full 18 V
input with room to spare, on these assumptions.

- **SOT-89 copper.** You asked for heat-spreading copper at the collector pads. **I did not add any.** At 0.2 W per
  device the estimated junction temperature is 60 to 75 C on the existing 0.8 mm collector tracks, and adding copper
  to the collector node of each port means changing the shared port template and re-proving it. If stage 5 of
  commissioning shows a port transistor case above about 70 C, that is the point to add it.
- **Regulator stability.** The output network is unchanged from revision D: 0.33 ohm in series with 47 uF, placing the
  effective series resistance at 0.18 to 0.66 ohm over the capacitor's tolerance and temperature, inside the LM2940's
  0.1 to 1 ohm window, with more than the 22 uF minimum. **That is a calculation against the datasheet window; the
  loop itself is not simulated and must be checked on the bench** (commissioning 1.7, 6.4).
- **Minimum load.** The three always-on relays draw 35 mA, above the 5 mA the regulator is specified from.

## 9. Simulation results (all re-run on the E.1 netlist)

`sim/amc21/reve1.py`; results in `sim/amc21/results_e1_*.json`, plots in `sim/amc21/plots_e1/`.

**Modelled parasitics, all assumed:** relay contacts 50 milliohm and 4 nH closed, 1 pF open, 2 pF per switched node;
3 nH and 2 pF at each output; 0.03 pF between adjacent output jacks; 8 nH of bus per port; T1 with 30 nH leakage and
4 pF and 3 pF winding capacitance; inductor series resistances; capacitor ESR and ESL on the rail; rail trace
resistance and inductance; regulator output impedance. **Not modelled:** ferrite loss and saturation in T1 and the
toroids, ground-plane impedance, coupling between any two tracks or parts other than adjacent jacks, the enclosure.

**Solver note.** With the supply-rail model of revision D the transient analyses stop at their first step unless every
node has some capacitance to ground. All transient runs here add 1 fF per node (`cshunt`). A run with 0.1 fF gives the
same intercepts to 0.01 dB. The revision D and E documents carried the revision C.1 transient figures forward without re-running them; the figures below
supersede those.

### Small signal

![Response](../sim/amc21/plots_e1/response.png)

![Passband and isolation](../sim/amc21/plots_e1/passband_isolation.png)

| Quantity | Simulated | Target | |
| --- | --- | --- | --- |
| Gain, 1 / 7 / 30 MHz | -0.83 / -0.84 / -0.94 dB | about -1 dB | met |
| Gain at 100 kHz / 10 kHz | -0.85 / -1.68 dB | | |
| Gain at 50 MHz / 88 MHz | -1.95 / -35.0 dB | | |
| Flatness, 1 to 30 MHz (and 0.1 to 30 MHz) | 0.10 dB | within +/- 0.5 dB | met |
| Flatness with part tolerances, 200 runs | 0.17 dB worst | | met |
| Port-to-port gain spread at 30 MHz | 0.04 dB | | |
| Input return loss, everything bypassed, 0.1 to 30 MHz | 17.5 dB worst (at 30 MHz) | 15 dB | met; 14.7 dB worst with tolerances |
| Input return loss, pad in | 34 dB | 15 dB | met |
| Input return loss, HPF in, 3.5 to 30 MHz | 15.7 dB | 15 dB | met, no margin |
| Input return loss, AM reject in, 3.5 to 30 MHz | **14.0 dB** (13.3 dB with both filters) | 15 dB | **not met** at the bottom of the passband; 12.3 dB worst with 5 % untrimmed parts |
| Output return loss | 34 dB or better | 15 dB | met |
| Pad | 10.11 dB; 9.79 to 10.41 dB with 5 % parts | 10 +/- 0.5 dB | met |
| Noise figure, 0.1 to 28 MHz | 10.5 to 10.6 dB (20.6 dB pad in) | 12 dB | met |
| Noise figure at 60 C / -10 C | 10.7 / 10.3 dB | | |

Realistic specification for input match: 15 dB with the filters out, 12 dB with the AM reject filter in. Trimming the
toroids on the VNA, as the manual has you do, should do better than the untrimmed spread.

### Isolation

| Coupling assumed between adjacent output jacks | OUT 1 to OUT 2, worst 0.1 to 30 MHz | OUT 4 to OUT 5 (across the bus halves) |
| --- | --- | --- |
| 0.03 pF (model default) | 66.7 dB | 71.5 dB |
| 0.1 pF | 62.9 dB | 66.3 dB |
| 0.3 pF | 56.5 dB | 57.8 dB |
| 1 pF | 47.3 dB | 47.7 dB |

OUT 1 to OUT 8: 71.6 dB. Output to input: 85 dB or more.

**How to read this.** The circuit alone (follower reverse isolation and the shared bus) supports roughly 70 dB. The
table shows that a few tenths of a picofarad between two jacks, which is entirely plausible for adjacent BNCs 25 mm
apart with their tracks, already sets the figure. The model has no ground-plane or enclosure coupling at all. **Expect
the measured isolation to be set by layout, probably between 45 and 65 dB; the 40 dB target looks safe; 70 dB is not a
prediction.**

### Large signal

| Quantity | Simulated | Target |
| --- | --- | --- |
| IIP3, 0 dBm per tone, 2 / 7 / 14 / 28 MHz | +39.9 / +39.8 / +38.8 / +36.7 dBm | +30 dBm: met in the model |
| IIP3 at -10 and +5 dBm per tone, 7 MHz | +39.7, +39.0 dBm | |
| IIP3 at +10 dBm per tone | +30.6 dBm: the peaks reach clamp onset | |
| IIP3, pad in, 0 / +10 / +14 dBm per tone | +49.9 / +49.9 / +49.4 dBm | |
| IIP3, both filters in | +40.0 dBm | |
| **IIP2**, 7 MHz (sum and difference) | **+62.5 dBm** | no target given |
| IIP2 at 14 / 28 MHz | +61 / +58 to +60 dBm | |
| IIP2, pad in | +73 dBm | |
| Harmonics at 0 dBm, 7 MHz | second -69 dBc, third -83 dBc | |
| Input 1 dB compression | +18.0 dBm (output +16.2 dBm); pad in about +28 dBm | |
| IIP3 over temperature, -10 to 60 C | +40.2 to +39.3 dBm | |
| IIP3 over the 12 V rail tolerance, 11.4 to 12.6 V | +39.6 to +40.1 dBm | |
| IIP2 over temperature | +65.1 to +60.9 dBm | |

**IIP2 is the amplifier's own**: the figure is the same with the whole front end removed. It is modest because the
followers are single-ended. Earlier AMC-21-architecture documents did not quote it. If second-order performance
matters for your use (it does when strong medium-wave signals mix into HF), the AM reject filter is the remedy the
design already provides.

Transistor-model caution: the intercepts depend on a model that was fitted to datasheet curves, not extracted. Treat
+39 dBm as "probably above +30", not as a number to design around.

### Stability

| Check | Result |
| --- | --- |
| Real part of the impedance at OUT 1 and at the input, 100 kHz to 10 GHz, other ports on 50 ohm, open, short, 100 pF and open-ended cable; input on 50 ohm, open, short and inductive | Positive everywhere in all six conditions tested (bypassed, each filter, all in, 60 C, 12.6 V rail) |
| Transient kick on the bus, ringing late against early | 0.004 to 0.006 (dies away) in five of six conditions |
| Sixth condition (pad and both filters in, inductive source, capacitive loads) | **Did not converge.** The impedance screen for that condition is clean, but this transient result is missing |
| Tracks to the protection diodes, 40 and 100 nH | No change |

Several kick cases needed the solver fallback described in revision C.1. A clean screen with approximate models is
evidence, not proof: check for oscillation on the bench with real cables.

### Sensitivity

| Variation | Effect |
| --- | --- |
| Temperature -10 to 60 C | Gain +/- 0.01 dB; port current 32.5 to 32.8 mA; reference 1.87 to 1.77 V |
| 12 V rail 11.4 to 12.6 V | Gain unchanged; total amplifier current 328 to 335 mA |
| One output open, shorted, on 100 pF or on 3 m of open coax | Other outputs change by 0.003 dB or less |
| All six other outputs open, or all shorted | +/- 0.011 dB |
| Two ports fitted (prototype) | Reference 1.83 V; port test points 1.09 V; amplifier current 130 mA; gain -0.76 dB |

### Protection

Sections 2, 3, 5 and 6 above. Plots: `trip_timing.png`, `protection_logic.png`, `bypass.png`, `power_transient.png`.

### Not simulated, or not completed

- One stability transient (above).
- T1 and toroid core losses and saturation, so low-band distortion and the 10 kHz end are not credible.
- K7's contact motion and bounce; the relay coil inductance is assumed.
- The LM2940's control loop.
- Trip level against frequency above 28 MHz, and any effect of real diode recovery.
- Anything involving the board or enclosure as a structure.

## 10. Board

- **Protection logic** is in the top right corner, away from the signal path. Its two connections to the input area,
  the filtered sense voltage and the K7 gate line, are both DC. They run on the **bottom** layer hard against the top
  board edge (0.7 and 1.5 mm in), where they cut across no return current.
- **Bottom layer** otherwise: ANT B crossover at K1 7 mm, one relay link 5 mm each at K5 and K2, short DC links inside
  the logic corner (about 65 mm in total, none under RF), 4 mm at the pad output, 5 mm of a coil line, 10 mm of raw
  supply at the jack. No signal vias. 607 ground stitching vias.
- **Ground plane.** Unbroken under the filters, transformer, followers, bus and all eight ports.
- **Bypass line**: top layer, left edge, as revision E, now starting at JP2.
- **K6** rewired as a changeover with both the jack and the amplifier tracks pre-routed.
- **Relay supply** decoupling unchanged (C25, C28, C29). The logic has its own 47 ohm and 10 uF.
- **Detector grounding.** R27, D20, R28 and C30 are at the clamp and return to the plane there; the comparator sees a
  filtered DC level through 1 k and 1 nF at its pin.
- **Mechanical.** MUTE jack on the rear wall, optional RESET button on the front panel; 42 geometry checks pass
  (`panel/mechanical_dimensions.md`). The 1 W resistors have 10.16 mm pads.
- The routed board is the better of two clean autorouter runs. It is not hand-optimised: see the Q1 emitter net in section 4.

![Top copper](../hardware/amc21/img/amc21_single_front.png)

## 11. Verification

| Check | Result |
| --- | --- |
| Schematic against the design table and the simulation netlist (`check.py`) | PASS: 319 components, 695 pins, 182 simulation elements matched |
| Relay truth tables: 16 panel states powered, with K7 released, power off with and without JP2, 27 transitional states | PASS: 977 contact assertions |
| Logic wiring: U2 pin functions, pull-ups, diode directions, mute isolation from the hold capacitor, jumpers, OUT 1 jack | PASS |
| Deliberate errors (K5, K6, K7 contacts swapped; D22 reversed; mute wired to the hold node; U2 inputs swapped) | Each one caught: 1 to 195 failures |
| Board against schematic (`check_pcb.py`) | PASS: 695 pads, nothing unrouted |
| KiCad 7.0.11 design rule check, run on the final board file | 0 violations, 0 unconnected, 0 footprint errors |
| Mechanical clearance checks (`mech.py`) | 42 of 42 |
| BOM consistency: every fitted part priced; order files regenerated from the same table | PASS |
| **KiCad electrical rules check** | **Not run.** KiCad 7 has no command-line ERC and only 7.0.11 is installable here. `check.py` applies the same pin-conflict, undriven-power-input and unconnected-pin rules to the exported netlist. Run ERC once in the KiCad GUI before ordering |
| Footprints and pinouts | Relay, 2N7000 and common-mode choke pin assignments are taken from library symbols or datasheet text and **must be confirmed on the parts** (manual, general rules) |

**Exceptions, all stated rather than suppressed:**

1. `VLOG` carries a KiCad power flag. It feeds U2's supply pin through R40, and a net fed through a resistor has no power-output pin; the flag says it is driven.
2. U2's ground pin is joined to the pours without thermal spokes (as are the regulator-loop grounds): the pours would otherwise give it only one spoke, which KiCad reports as an error.
3. During routing, two findings were fixed at the source rather than waived: that starved thermal, and a 0.07 mm dangling track stub caused by a pre-route end 0.05 mm off its pad.

## 12. Cost

`hardware/amc21/order/costed_bom_8port.csv`, `costed_bom_2port.csv`, `costed_bom_summary.md`. Distributor-importable:
`order/order_upload.csv`.

| Build | Confirmed prices | Estimated prices | Total |
| --- | --- | --- | --- |
| Eight-port | 140.77 | 167.21 | **about 308 USD** |
| Two-port prototype, same board | 120.50 | 148.67 | **about 269 USD** |

Shipping, tax and tariffs excluded. "Confirmed" means read from DigiKey on 2026-12-15; "estimated" lines were **not**
looked up and are typical prices. The total sits at the bottom of the 300 to 350 USD target, but more than half of it
is estimate.

| Saving made | Amount |
| --- | --- |
| Toggle switches: E-Switch 100SP1T1B1M1QEH in place of C&K 7101SYZQE | 32 |
| One 2N7000 fewer | under 1 |

| Further savings open to you | Amount | Cost |
| --- | --- | --- |
| Loops of resistor lead in place of the 32 Keystone test points | about 13 | None electrically |
| 1 oz copper | perhaps 15 to 25 on the board order | The 29 mV of rail drop roughly doubles; R26 can then be a link. Your choice was 2 oz |
| A cut sheet of aluminium in place of the Hammond 1434-22 lid | 17 | Appearance |

Kept at full quality: Amphenol BNCs, BFQ19S, KEMET relays, film and C0G capacitors.

**Sourcing flags**

- **LM2940CT-12/NOPB was out of stock at DigiKey with a 26-week lead time.** Check Mouser, Newark and TI before ordering anything else. The price used is an estimate.
- BFQ19S: last-time-buy (section 7).
- Hammond 1444-12825: one in stock at DigiKey, seven at the factory.
- Fischer SK 104 heatsink and Micrometals toroids are not DigiKey stock lines.

## 13. Risks and limitations

| # | Risk | Consequence | What settles it |
| --- | --- | --- | --- |
| 1 | Transistor models are approximate | Intercepts, noise and stability margins may differ | Stage 5 and 6 measurements |
| 2 | Isolation is set by layout coupling the model does not contain | Could be 45 dB, not 70 | Stage 5.4, 6.6 |
| 3 | LM2940 loop stability unproven | Oscillation on the rail | Stage 1.7, 6.4 |
| 4 | LM2940CT-12 availability | Cannot build | Check stock first |
| 5 | BFQ19S end of life | No long-term supply | Buy spares now; qualify the 2SC3357 |
| 6 | Relay, choke and 2N7000 pin assignments unconfirmed | Wrong contact sense, a shorted supply, or a dead driver | Meter the parts before soldering |
| 7 | T1 core: loss and saturation unmodelled | Low-band distortion, compression below 500 kHz | Stage 5.8 repeated at 200 kHz |
| 8 | Trip level depends on real diode behaviour and comparator offset | A dB or two from prediction, more at 28 MHz | Stage 2.8 by DC; RF needs an amplifier |
| 9 | Diode peak current above 2 W exceeds the repetitive rating during each retry | Clamp diode wear in AUTO under a sustained large overload | Use LATCH near a transmitter; external protection above 2 W |
| 10 | Single faults that leave K7 energized (section 3) | No protection | Accepted; noted |
| 11 | Unpowered bypass is unprotected | OUT 1 receiver exposed in a power cut | Remove JP2 where it matters |
| 12 | Input match 14 dB with the AM reject filter in | Slight mismatch to the antenna near 3.5 MHz | Trim on the VNA; accept 12 dB |
| 13 | IIP2 about +62 dBm | Second-order products from very strong signals | AM reject filter; measure |
| 14 | KiCad ERC not run | An electrical rule violation `check.py` does not model | Run it in the GUI |
| 15 | Enclosure dimensions partly assumed | Holes in the wrong place | Check the chassis before drilling |
| 16 | PR01 single-pulse limits not checked; 0.33 ohm, film and C0G part numbers are candidates | Substitution needed at order time | Check at order time |
| 17 | One stability transient did not converge | An untested corner | Stage 4.6 with every toggle combination |
| 18 | Q1 emitter net is long | Possible pickup or coupling | Stage 5.4; shorten in a later layout |
| 19 | The protection logic is new in this revision and has only been simulated with behavioural models | A logic error would show at stage 2 | Stage 2 tests every function with DC only |

## 14. Assessment by subsystem

| Subsystem | Verified by simulation | By schematic analysis | By automated checks | Needs prototype testing | Unresolved |
| --- | --- | --- | --- | --- | --- |
| Supply and regulator | supply impedance only | headroom, ESR window, thermal | wiring | **stability, heat, dropout** | regulator stock |
| Antenna select, gas tubes, terminations | | power ratings | truth table | match | |
| Pad | attenuation, match, dissipation | derating | truth table, values | accuracy | pulse limits not read |
| Clamp and sense | levels, currents, dissipation | diode ratings | wiring | trip level vs frequency | above 2 W |
| Detector, timer, latch, mute, undervoltage | behavioural models | thresholds, timing, failure table | wiring, mutation tests | **everything, at stage 2** | single-fault cases |
| K7 and driver | coil decay (assumed inductance) | | truth table | release time, bounce | |
| Power-off bypass | lumped path model | sequencing | 27 transitional states | loss, match | unprotected by nature |
| Filters and low-pass | response, match | | values against the simulation | trimming | 14 dB match with AM reject |
| T1 | ideal with leakage and capacitance | | | **loss, saturation, low band** | |
| Followers Q1 to Q3 | gain, distortion, stability, overload | bias, dissipation | netlist match | oscillation, intercepts | models approximate |
| Bus and eight ports | gain, match, isolation, load sensitivity | bias spread | netlist match, one copper template | **isolation**, port currents | isolation figure |
| OUT 1 changeover | gain within 0.04 dB | | truth table | compare with other ports | |
| Panel, harness, indicators | | LED and coil currents | J7 pinout, feeds | function | |
| Board | | return paths, bottom-layer use | DRC, netlist, 42 mechanical checks | solderability, fit | ERC not run |
| Enclosure | | | geometry self-checks | **fit of every hole** | chassis details assumed |
| BOM and cost | | | every part priced | | half the total is estimate |

## 15. Readiness for a prototype

**Ready to order boards and parts for a first prototype, on four conditions that cost nothing but time:**

1. Run KiCad's ERC in the GUI on `amc21_single.kicad_sch`.
2. Find an LM2940CT-12 in stock before ordering anything.
3. When the parts arrive and before any soldering, meter a relay, the common-mode choke and check the 2N7000's pinout.
4. Check the chassis against the drawing before drilling.

I know of no error in the design that would stop the prototype working. I also have no measurement that shows it
does. The staged build is arranged so that the supply, the whole protection system and the passive input chain are
proven with a meter, a second supply and the VNA before any RF transistor is fitted, and so that two ports are
characterised before the other six are populated.

**Not ready, and not claimed:** a design freeze for production. That needs the prototype's measurements, the
transistor question settled, and a decision on the single-fault cases in section 3.

## 16. Files

| | |
| --- | --- |
| Schematic | `hardware/amc21/amc21_single.kicad_sch`, `.pdf`, `.net` |
| Board | `hardware/amc21/amc21_single.kicad_pcb`, `fab/amc21_single_revE1_gerbers.zip`, drill files and maps, `fab/amc21_single-pos.csv` |
| Libraries | `hardware/amc21/amc21.pretty/`, `fp-lib-table`; symbols come from the KiCad 7 standard libraries |
| Generators | `design_single.py`, `place_single.py`, `layout.py`, `make_sch.py`, `check.py`, `check_pcb.py`, `make_bom.py`, `make_order.py`, `make_costed_bom.py`, `make_panel.py`, `make_flow.py`, `mech.py` |
| Reports | `check.txt`, `check_pcb.txt`, `amc21_single.drc.rpt`, `routing_summary.txt` |
| BOMs | `BOM_amc21_single.csv`, `BOM_amc21_panel_enclosure.csv`, `order/` |
| Drawings | `panel/front_panel.pdf`, `chassis_drilling.pdf`, `panel_wiring.pdf`, `mechanical_dimensions.md`; `amc21_signal_flow_revE1.png`; `img/` |
| Simulation | `sim/amc21/mc2.py`, `reve1.py`, `thermal.py`, `results_e1_*.json`, `plots_e1/` |
