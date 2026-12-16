# Revision E.3: assembly, commissioning and troubleshooting

> **Reclassified during revision E.4 (2026-12-15): unverified experimental fallback, not a confirmed high-linearity design.** E.3's
> performance figures were computed with a Philips-era PZT2222A parameter set. Nexperia's own PXT2222A SPICE model (extraction
> dated week 25 of 2014), obtained during E.4, predicts much poorer in-band performance for the same circuit: IIP3 +30.2 / +20.3 dBm
> at 7 / 28 MHz (this document: +37.9 / +30.2), IIP2 +37 dBm at 7 MHz (+60), noise figure 14.8 to 17.3 dB (12.1 to 13.7) and
> adjacent-output isolation 38.5 dB (51). Which model is nearer the real part is not known; only a two-tone measurement on hardware
> can settle it. The figures below are kept unchanged as E.3's historical predictions. See docs/amc21-revE4-progress.md.

For the design itself see [amc21-revE3.md](amc21-revE3.md); for day-to-day use see [amc21-revE3-operating.md](amc21-revE3-operating.md).
This manual builds the board in seven stages, each with a test that must pass before the next stage is soldered. It replaces the
revision E.2 manual. What is different from E.2:

- **All ten followers are Nexperia PXT2222A, not BFQ19S. The PXT2222A's pin order is the reverse: pin 1 is the EMITTER, pin 3 the base.** A BFQ19S does not work on this board and a PXT2222A does not work on an E.2 board.
- R4, R5, R6 and the new R56 stand on end. C7 is 27 pF and returns to ground through R56 (22 ohm).
- D26 and D27 are fitted with the rest of stage 4. The simulated oscillation that made them conditional in E.2 belongs to the BFQ19S; with the PXT2222A the model is stable with them in place.
- T1's leakage inductance is measured before T1 is fitted (step 3.9), because the stability analysis depends on it.
- **The eight port base stoppers (R110, R120 ... R180) are 220 ohm, not 100 ohm.** They damp a gain peak just above the passband. Never fit less than 180 ohm.
- Stage 4 has a full RF stability procedure (steps 4.6a to 4.6k), repeated in part at stages 5 and 6.
- The response just above the passband is measured at stages 5 and 6 (steps 5.7a and 6.4b). In the analysis this is where the design has least margin.

**Expected readings are simulated or calculated, not measured; write down what you actually see.** If a reading is well outside
the range given, stop and use the troubleshooting section.

## Instruments and their limits

| Instrument | Used for | Limit to respect |
| --- | --- | --- |
| B&K 1652 bench supply | Powering the board through J6 | Set 15.0 V. Use the current limits given in each stage |
| HP 34401A | All DC readings | For TP16 (HOLD) select the high-impedance input (over 10 G ohm, 10 V range); on 10 M ohm it reads about 25 % low |
| S4401A VNA | Response, match, isolation, bypass path | Keep the level at the VNA ports under 0 dBm. Set the source to -10 dBm for every sweep here. Never sweep into a powered-off board with the pad out expecting gain |
| R&S SMG | Clean single tone for gain, compression and trip tests | Its maximum output is below the trip level; see "what the bench cannot do" |
| HP 8601A | Second tone for two-tone tests; highest-level source on the bench | Harmonics and noise are worse than the SMG's: low-pass filter it for distortion work |
| AN/URM-26D | Not needed. Could serve as a third source above 4 MHz | |
| Tektronix 2465A | Oscillation checks below 350 MHz, relay timing, supply ripple | **350 MHz bandwidth: it cannot show the 450 MHz to 1.2 GHz region where the least-damped modes of this board lie, and it did not reach the 600 to 750 MHz oscillation predicted for E.2. Never take a clean trace on this scope as proof of stability.** Use a x10 probe with a short ground spring. Do not probe transistor bases directly: a probe's 10 to 15 pF is a larger load than anything in the analysis |
| TinySA Ultra (ZS406) | Harmonics, intermodulation, noise floor, **and every oscillation search above 350 MHz** | **Absolute limits: never more than +6 dBm RF and never any DC at its input.** Always a DC block (a 10 nF or 100 nF capacitor in series, or a commercial block) and at least 20 dB of Kay attenuation between this board and the analyser; start every new connection with 40 dB and take pads out while watching. Use its internal attenuator on AUTO. It is not a calibrated power meter. Above 800 MHz use its Ultra mode; spurs that move when the IF or the span changes are the analyser's own |
| Kay 431C attenuators | Level setting, protecting the analyser | Rated for low power: never put more than 0.5 W into one. Check the rating plate |

### What the bench cannot do without more equipment

| Test | Why | What is needed |
| --- | --- | --- |
| RF overload trip with the pad **in** (about +31 dBm) | No generator here delivers 1 W | A linear amplifier of 2 W or more for HF, a 5 W 20 or 30 dB power attenuator, and a way to read power (a QRP wattmeter is enough) |
| RF overload trip with the pad **out** (about +20.5 to +22.5 dBm) | The SMG stops below this. The 8601A may reach it on its highest range; do not assume so | The same amplifier, or confirm the 8601A's level on the scope into 50 ohm first (+21 dBm is 7.1 V peak to peak) |
| Third-order intercept near the +38 dBm the model predicts at 7 MHz | Needs two tones of about +10 dBm each at the input, isolated from each other, and an analyser that does not make its own products | A hybrid combiner (not a resistive tee), a 6 dB pad on each generator, a low-pass filter on each, and about +17 dBm from each generator. The TinySA can read the products only with 30 dB of attenuation ahead of it and 1 kHz resolution; treat any figure above +30 dBm as a lower bound |
| Noise figure | No calibrated noise source | A noise source of known ENR and a low-noise preamplifier ahead of the analyser (Y-factor), or a gain method: terminated input, measure the output noise density with a preamplifier of known gain and noise figure |
| Second-order intercept | Generator harmonics mask it | Low-pass filter on each generator, cutting off below the sum frequency |

The detector, timer, latch, mute and undervoltage functions can all be tested completely with **DC only** (stage 2).

## General rules

- Leave the push-pull option parts (Cx2, Rx7 in every port) out. Fit a wire link at Rx4.
- The ten SOT-89 transistors are **PXT2222A** (marking code ending 1P). They go on first within their stage: tin one outer pad, place, solder the tab last. **Pin 1 is the EMITTER**: the left pin with the tab away from you and the marking up; pin 3 (right) is the base. Before soldering any, put one on a meter's diode range: base (pin 3) to emitter (pin 1) and base to collector (pin 2 and the tab) each read about 0.65 V with the positive lead on pin 3, and open the other way.
- Do not fit a BFQ19S anywhere on this board: its base and emitter are the other way round.
- R4, R5, R6 and R56 stand on end: the body goes on the pad with the circle on the silkscreen, the other lead is folded over into the second pad. Keep the folded lead short.
- The eight 1 W resistors (R14, R15, R16, R17, R18, R23, R38, R39) have a 10.16 mm lead pitch. Mount them 1 to 2 mm clear of the board.
- Before fitting **any** relay, check one EC2-12NU with a meter: 3-4 and 9-10 closed with no coil voltage. Coil is 1 (+) and 12.
- JP1 and JP2 are three-pin headers. **Defaults: both shunts on 2-3** (JP1 = LATCH, JP2 = bypass OFF). Pin 1 is the square pad.
- D26 and D27 (1N4148) lie just below Q1 and Q2, bands towards R4 and R6 respectively (to the right), as on the silkscreen.
- **T1: wind it as a twisted pair (about 3 twists per centimetre), 8 turns, and keep the leads to the board under 5 mm.** A loosely wound or separately wound T1 has several times the leakage inductance, which is the one parasitic the stability of this revision is sensitive to. Measure it (step 3.9).
- D28 is a Schottky diode (1N5711), not a 1N4148: keep it apart from the others on the bench. Its band goes towards C16. On a meter's diode range it reads 0.25 to 0.4 V where a 1N4148 reads about 0.6 V.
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
R47, R37, J9 with the OVERLOAD LED, R48, R49, R50, J10, C34, R41, C33, D25, J11 with the RESET push-button (or a wire to touch across it), R51, R55 (on end), JP1 (shunt on 2-3, LATCH), JP2 (shunt on 2-3, OFF), TP13 to TP16.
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
| 2.9 | Leave it above the trip point | K7 stays out. Remove the 1 M: **K7 still stays out** (LATCH, the default). OVERLOAD stays lit |
| 2.10 | Press RESET (short J11) for a moment | K7 returns and OVERLOAD goes out |
| 2.11 | **Mute.** Short J10 | K7 out and LED on at once; back about 10 ms after the short is removed |
| 2.12 | **Reset cannot override mute.** Trip as in 2.8 and remove the 1 M. Short J10 and keep it shorted. Press RESET | K7 stays out for as long as J10 is shorted, whatever is done to RESET. Open J10: K7 returns about 10 ms later (the latch was cleared by the RESET press) |
| 2.13 | **Reset cannot hold off a trip.** Hold RESET down and touch the 1 M to TP15 with the second supply at 8 V | K7 drops out while the 1 M is on TP15 and returns when it is taken away. Release RESET |
| 2.14 | **AUTO option.** Power off, JP1 shunt to 1-2, power on. Touch the 1 M to TP15 for an instant | One trip, then K7 returns by itself after **1.1 to 1.7 s** (nominally 1.4 s). Time it on the scope: channel 1 on TP14, single sweep, 500 ms/div. Trip again and short J10 within the hold time for five seconds: K7 stays out the whole five seconds. **Put JP1 back on 2-3** |
| 2.15 | **Undervoltage.** Lower the supply slowly | K7 drops out when TP1 is about 9.1 V (allow 8.8 to 9.4 V); K5 and K6 stay in until much lower. Raise it: K7 returns at about 9.5 V. One clean transition each way, no chatter |
| 2.16 | Scope on K7's coil return (the anode of D17) during a mute | A spike to about 28 V, no higher. If it reaches 60 V the zener D21 is open or reversed |
| 2.17 | **Bypass OFF (default, JP2 on 2-3)**, power off. Meter ANT A centre pin to OUT 1 centre pin; each to ground | ANT A to OUT 1: open. ANT A to ground: open. **OUT 1 to ground: a short** (intended: the receiver on OUT 1 sees a grounded line, not the antenna) |
| 2.18 | **Bypass ON (JP2 on 1-2)**, power off | ANT A to OUT 1: continuity, under 1 ohm. Neither is shorted to ground. Power on: ANT A to OUT 1 open; the bypass line (JP2 pin 2) to ground reads **51 ohm** (R55). **Put JP2 back on 2-3** |
| 2.19 | **Mute timing.** T1 and the pad are not fitted yet, so the amplifier side of K7 (K2 pin 4, net IN) floats. Feed +5 V through 1 k to the ANT A centre pin. Scope channel 1 on J10 pin 1 (trigger, falling edge), channel 2 with a x10 probe on K2 pin 4, 1 ms/div. Short J10 with a toggle switch or a relay, twenty times | Channel 2 falls from 5 V towards zero (through the probe's 10 M) **1 to 3 ms** after the mute edge. Simulated electrical delay 0.55 to 0.67 ms; the armature adds about 1 ms. **Write down the longest of the twenty** |
| 2.20 | Same set-up, trigger on the rising edge of J10 (mute released), 5 ms/div | Channel 2 returns to 5 V **9 to 14 ms** after the edge, possibly with a few bounces in the first millisecond or two. Write down the shortest |
| 2.21 | **Trip timing.** Same set-up. Trigger channel 1 on TP15 instead, rising, and touch the 1 M (second supply at 8 V) to TP15 | Channel 2 falls 1 to 4 ms after TP15 starts to rise (the 1 M and C30 slow the edge, so this reads long). The point is that it is milliseconds, not tens of milliseconds |

Connection sketch for 2.8:

    second supply (+) ---[ 1 M ]--- TP15 (OVS)        second supply (-) --- TP5 (GND)
    scope ch 1: TP14 (K7 DRV)      scope ch 2: TP16 (HOLD) through a x10 probe (it loads the node: timing reads a little long)

## Stage 3: input networks and bypass path (VNA)

**Fit:** J1, J8, GDT1, GDT2, R14, R38, the pad (R15 to R18, R23, R39), D1 to D8, the band-stop and high-pass parts, the low-pass parts
(C7 is 27 pF; R56, 22 ohm, stands on end beside it), J110 (OUT 1 jack), but **not T1**.

VNA port 1 to ANT A. VNA port 2 through a short coax tail soldered to the T1 primary pad (pad 1) and ground. Port 2 is the 50 ohm load;
add no resistor. Source -10 dBm, 100 kHz to 100 MHz. Unit powered (the relays must be in).

| Step | State | Expect (simulated) |
| --- | --- | --- |
| 3.1 | All toggles down | Loss under 0.5 dB to 30 MHz, about 1 dB at 50 MHz, more than 30 dB down at 88 MHz. Return loss better than 17 dB to 30 MHz (these are for the complete unit; into the VNA's 50 ohm in place of T1 they should be close) |
| 3.2 | ATT up | 10.1 dB more loss, flat within 0.1 dB to 30 MHz. With 5 % resistors allow 9.6 to 10.6 dB. Return loss better than 20 dB |
| 3.3 | AM REJECT up | More than 40 dB down at 1 MHz, about 4 dB at 1.8 MHz, within 0.3 dB of step 3.1 from 3.5 MHz up. Trim L4 to L6 for the notch. Return loss 14 dB at 3.5 MHz, better above |
| 3.4 | HPF up | About 30 dB down at 1 MHz, 0.4 dB at 1.8 MHz, within 0.1 dB of step 3.1 from 3.5 MHz up |
| 3.5 | ANT toggle up, VNA port 1 to ANT B | Same as 3.1. ANT A now measures 50 ohm (the termination): return loss better than 25 dB |
| 3.6 | Mute (short J10) | More than 50 dB of loss at 7 MHz and more than 35 dB at 30 MHz: two open contacts in series (estimate from 1 pF per open contact: 59 and 47 dB). ANT A now reads as an open circuit on the VNA |
| 3.7 | **Bypass.** Move JP2 to 1-2. Power off. VNA port 2 to OUT 1 | Loss under 0.3 dB and return loss better than 15 dB to 30 MHz. Acceptance: loss no more than 1 dB |
| 3.7a | JP2 back on 2-3, power still off | More than 60 dB down everywhere. ANT A reads as an open circuit, OUT 1 as a short |
| 3.8 | Power on, port 2 still on OUT 1 | Essentially no transmission (expect more than 60 dB down): the port amplifier is not fitted yet and the bypass line is isolated at both ends |
| 3.9 | **T1 leakage inductance, on the bench before T1 is fitted.** Solder a short across the secondary (the S end to the ground end, leads as short as they will be on the board). VNA S11 into the primary (TP end to ground), 1 to 30 MHz, read the series inductance at 10 MHz from the Smith chart | **Under 45 nH** (the analysis assumes 30 nH and is comfortable to 120 nH with R56 fitted). If it reads over 60 nH, rewind with a tighter twist and shorter leads. Write the figure down: it goes in the commissioning record |

## Stage 4: common amplifier and RF stability

**Fit:** remove the coax tail. T1, R1 to R3, R4 (68 ohm, on end), R5 (on end), R6 (22 ohm, on end), R7 to R9, C14 to C16, C24, D26, D27, D28,
Q1, Q2 (PXT2222A), Q3, R10, R11, TP3, TP4. D28 (the Schottky) stands below C16 to the left of Q3, band uppermost.

**What the analysis says, so that you know what you are looking for** (design document, sections 5 to 8). With the PXT2222A no
unstable mode was found in any of the simulated conditions. The least-damped modes inside the range where these transistors have gain
are at 50 to 65 MHz (the band edge: the input low-pass filter's own resonance, and a gain peak of the follower chain that the 220 ohm
port stoppers keep down; **this is the least-damped part of the design** and is measured in steps 5.7a and 6.4b), 90 to 300 MHz if T1's leakage is high or R56 is
missing, 450 to 900 MHz (stopper, lead and track resonances) and about 1.15 GHz (the sink Q3 and D28). **An oscillation, if there is
one, is most likely between 50 MHz and 1.2 GHz.** The models are approximate; the bench decides.

| Step | Do | Expect |
| --- | --- | --- |
| 4.1 | **Current-limited power-up.** Supply 15.0 V, limit 150 mA, meter in series or the supply's own reading. Toggles down | About 110 mA (62 mA for this stage plus the relays). If the supply goes into limit, switch off: a transistor is on the wrong way round or shorted |
| 4.2 | TP4 (Q1 emitter) | 5.3 to 5.8 V (model 5.54 V) |
| 4.3 | TP3 (Q2 emitter) | 4.5 to 5.1 V (model 4.81 V) |
| 4.4 | Across R8 (27 ohm) | 1.0 to 1.2 V (about 40 mA) |
| 4.5 | TP2 | 1.75 to 1.90 V |
| 4.6a | **Powered against unpowered baseline.** TinySA Ultra with DC block and 20 dB pad, on a near-field probe (see below) held 5 mm over Q1 and Q2. Unit switched OFF. Sweep 1 MHz to 3 GHz in three spans (1 to 100 MHz, 100 MHz to 1 GHz, 1 to 3 GHz), RBW 100 kHz or less, max hold for 30 s each. Save or photograph all three | This is the room: broadcast, cellular, the analyser's own spurs. Every later step is compared with it |
| 4.6b | **Scope**, x10 probe with ground spring on TP3, then TP4, 5 mV/div, full bandwidth, unit ON | Noise only. This covers 0 to 350 MHz and nothing above |
| 4.6c | **Near-field search, unit ON.** Same three spans and settings as 4.6a, probe over Q1, then Q2, then Q3, then T1. Then one sweep 3 to 6 GHz | Nothing that is not in the baseline. A carrier that appears only with the unit on, and that moves or vanishes when a finger approaches the transistor, is an oscillation: note its frequency and where the probe reads it strongest |
| 4.6d | **Conducted search.** Solder a 1 pF (or 2.2 pF) capacitor to the centre of a short coax tail, shield to TP5 (ground). Touch the capacitor to TP3, analyser through DC block and 20 dB. Same spans. Then TP4 | As 4.6c. (The capacitor lightly loads the node; 1 pF is under a tenth of the load already there) |
| 4.6e | **DC signature.** Meter on TP4, TP3 and across R8 during all of 4.6f to 4.6j | Each stays within 5 mV of its 4.2 to 4.4 value. A step of tens of millivolts when a condition changes means a stage has started to oscillate, even if the analyser shows nothing |
| 4.6f | **Source terminations.** Repeat 4.6c (100 MHz to 1 GHz span only) with ANT A: open; shorted; 50 ohm load; 1 m of open-ended coax; 5 m of open-ended coax; the real antenna feed line. Then with every combination of ATT, AM REJECT and HPF on a 50 ohm load, and once with MUTE asserted | No carrier in any state |
| 4.6g | **Supply voltage.** With ANT A open, lower the bench supply slowly from 15 V until TP1 reads 9.5 V (K7 drops out; note it), on down to TP1 = 5 V, and back up, watching the 100 MHz to 1 GHz span on max hold and the DC readings. Then 18 V at the jack | No carrier at any voltage. The DC readings follow the rail smoothly, with no steps |
| 4.6h | **Temperature.** Warm Q1 and Q2 with a hair dryer until too hot to touch for more than a second (about 60 C), sweep; cool them with freezer spray or a cold pack, sweep | No carrier hot or cold |
| 4.6i | **Controlled injection.** SMG into ANT A at 7 MHz, 0 dBm, then +10 dBm; analyser conducted from TP3 through DC block and **40 dB**. Look between the harmonics from 100 MHz to 1 GHz. Repeat at 28 MHz | Harmonics of the generator only (compare with the generator straight into the analyser through the same pads). No line that is not a harmonic, and none that stays when the generator is switched off |
| 4.6j | **Overload recovery.** Generator at 7 MHz, the most it gives (up to +18 dBm; stop if a trip occurs). Near-field probe over Q2 and Q3, 100 MHz to 1 GHz, max hold. Switch the generator's RF off and on ten times | Nothing but generator harmonics while it is on, and nothing at all within a second of switching it off. DC readings return to their 4.2 to 4.4 values |
| 4.6k | **Tuning options, only if curious or if something was found**: see the table below. Change one thing, repeat 4.6c and 4.6f, write down the result | |
| 4.7 | Feel Q1 and Q2 after five minutes | Q1 barely warm (0.09 W); Q2 hot but touchable (0.28 W: about 70 C above the air on this footprint by the data sheet figure) |
| 4.8 | **Driver under overdrive** (do this at stage 5 or 6, when ports are fitted to load the bus). Generator at 7 MHz into ANT A, pad out. Scope, x10 probe with the short ground spring, across **R8** (27 ohm, tip on the Q3 end). Raise the level from 0 dBm to the most the generator gives, up to +18 dBm; if a trip occurs, stop | About 1.1 V DC with RF ripple on it. **No narrow spikes above 2 V.** If you see them, check D28 (it reads 0.25 to 0.4 V on a diode range, not 0.6 V). Record the highest peak and the level at which it was seen |

**Instrument protection, in one place.** TinySA Ultra: DC block always, 20 dB minimum, 40 dB whenever a generator is connected
or the pick-off is conducted from a node that carries signal; never above +6 dBm at its connector. Kay attenuators: under 0.5 W.
VNA: -10 dBm source, never connected to an output while a generator drives the input. Scope: x10 probe only on this board. Bench
supply: current limit set before every power-up (150 mA here, 250 mA with two ports, 500 mA with eight).

**The near-field probe.** A single turn of wire 8 to 10 mm across, soldered between the centre and the shield at the end of a thin
coax, the joint and loop insulated with tape or heat-shrink so that it cannot short anything. It picks up magnetic field: hold it
flat, 5 mm above the part, and turn it for the strongest reading. Limits to keep in mind: it is uncalibrated (it says "there is a
signal here and it is stronger over this part", not how many volts); its sensitivity falls below about 50 MHz; it also picks up
broadcast and cellular signals, which is why the unpowered baseline comes first; and an oscillation inside a part with very little
loop area (the body of an SOT-89) couples weakly, which is why the conducted pick-off and the DC signature are done as well.
**What would settle the matter properly and is not on this bench:** an active probe or an oscilloscope of 1 GHz or more to see the
waveform at a node, and a network analyser reaching 1.5 GHz or more to measure the damping of the modes the analysis predicts
(check the S4401A's upper frequency limit before relying on it for this).

**Tuning options and what the analysis expects of each.** Every one uses a footprint that is already populated; nothing has to be
added to the board. Permitted ranges are the ranges that were simulated.

| Part | Fitted | Permitted range | Expected effect (simulated) |
| --- | --- | --- | --- |
| R56 (in series with C7) | 22 ohm | 10 to 47 ohm | Damps the resonance of T1's leakage with C7 (90 to 220 MHz). Without it the damping of that mode falls to a few per cent of critical, and to nothing for a leakage of 120 nH. Larger values damp more and cost nothing in band |
| R4 (Q1 base stopper) | 68 ohm | 47 to 100 ohm | More resistance: more damping of the same mode; noise figure rises about 0.2 to 0.4 dB per step (47, 68, 100) |
| R6 (Q2 base stopper) | 22 ohm | 15 to 33 ohm | Little effect on stability in the model. Larger values make Q2's output more inductive |
| R110 to R180 (port stoppers) | **220 ohm** | **180 to 330 ohm. Never less than 180 ohm** | They damp a gain peak near 55 to 60 MHz (design document 6.8). With 100 ohm and transistors at the slow end of the data sheet the model peaks by 7 dB there and can be made to oscillate by reactive terminations. 270 or 330 ohm: more damping, about 0.5 and 1 dB more noise figure and loss. Decide from step 5.7a, not from a quiet analyser |
| Ferrite bead on the folded lead of R4 or R6 | none | one bead, material 43 or 31, if an oscillation above 300 MHz is found there | **Not simulated**: the maker's impedance curves were not read in this work, and a material 43 bead already adds some tens of ohms at 30 MHz. A last resort, to be judged by measuring gain and noise as well as stability |
| D26, D27 | 1N4148 | any small-signal silicon switching diode of 4 pF or less (1N4448, 1N914); not a Schottky | 1 to 8 pF simulated: no unstable mode. If one is suspected, lift one lead: the unit then runs to the lower "diodes not fitted" overload limit |
| C7 | 27 pF | 22 to 33 pF | Input match above 20 MHz only |
| C15, C24, Cx1 (collector decouplers) | 100 nF | 10 to 100 nF ceramic, leads as short as possible | 0.5 to 3 nH and 0.01 to 0.2 ohm simulated: no effect on stability |

If an oscillation is found and none of this cures it, stop and report: frequency, which probe position was strongest, the state of
every toggle and termination, and the DC readings. Do not go on to fit the ports.

## Stage 5: two output channels

**Fit ports 1 and 5** (one on each half of the bus): for each, Cx0, Rx0 (the base stopper, **220 ohm**) to Rx3, Cx1, link at Rx4, Qx0, Qx1, Rx5, Rx6, Rx8, Cx3, Rx9, TPx0, and J150.
With only two ports fitted the reference LED carries more current than it will with eight, so TP2 and the port currents read slightly high:

| | Two ports | Eight ports |
| --- | --- | --- |
| TP2 | 1.83 V | 1.82 V |
| TP110, TP150 | 0.94 to 1.30 V (1.09 V nominal) | 0.92 to 1.28 V (1.08 V nominal) |
| Supply current, toggles down | about 180 mA | about 385 mA |

| Step | Do | Expect |
| --- | --- | --- |
| 5.1 | Power up, limit 400 mA. TP110 and TP150 | As in the table. Port emitters about 6.1 V |
| 5.2 | Terminate OUT 5 in 50 ohm. VNA port 1 to ANT A, port 2 to OUT 1, -10 dBm | Gain -0.8 to -1.7 dB from 100 kHz to 30 MHz (model: -1.25 dB with eight ports fitted, a little higher with two), flat within 0.5 dB from 1 to 30 MHz |
| 5.3 | VNA port 2 to OUT 5, OUT 1 terminated | The same within 0.2 dB |
| 5.4 | VNA port 1 to OUT 1, port 2 to OUT 5, ANT A terminated | Isolation. The model says about 70 dB; anything over 40 dB meets the target. Record it across the band |
| 5.5 | VNA S11 at OUT 1 with everything else terminated | Return loss better than 15 dB (model: 17 dB at 30 MHz, better lower down) |
| 5.6 | VNA S11 at ANT A | Better than 15 dB to 30 MHz (model: 17 dB at 30 MHz). If it is poor only above 20 MHz, C7 is the trimmer: 22 to 33 pF |
| 5.7 | **Output stage stability.** Repeat 4.6c to 4.6f with the near-field loop over Q110 and then Q150, and conducted from OUT 1 (through the DC block and 20 dB), with OUT 5 open, shorted, on 100 pF, on 1 m and on a few metres of open-ended coax; then the other way round. Scope on OUT 1 as well | No carrier in any state. TP110 and TP150 steady within 5 mV. The level on the port being watched changes by less than 0.1 dB |
| 5.7a | **Band-edge response.** VNA port 1 to ANT A, port 2 to OUT 1, -10 dBm, OUT 5 terminated, sweep 20 to 150 MHz (the response falls steeply above 60 MHz). Note the highest gain between 40 and 70 MHz and its frequency. Repeat with the board warmed as in 4.6h. If the VNA does not reach 150 MHz, use the SMG and the TinySA through 20 dB, stepping 2 MHz from 40 to 80 MHz | With two ports fitted the model shows no peak at all: the gain stays below its passband value (about -1.2 dB) and falls away above 55 MHz. **A peak above 0 dB here is already a warning; above +3 dB, stop.** The transistors are slower than the model assumes: raise every port stopper to 270 or 330 ohm before fitting more ports, and repeat. Record the figure either way |
| 5.8 | SMG at 7 MHz into ANT A, TinySA on OUT 1 through 30 dB. Raise the level from -10 dBm | Gain stays within 0.1 dB to at least +10 dBm. Second and third harmonics more than 60 dB down at 0 dBm (generator harmonics permitting) |
| 5.9 | Power off, VNA ANT A to OUT 1 | The bypass path as in 3.7: the port 1 amplifier is disconnected by K6 |

## Stage 6: complete eight-port assembly

Fit the remaining six ports **one at a time**. After each: its TPx0 reads 0.92 to 1.28 V, the supply current has risen by 32 to 36 mA, and a quick look with the near-field loop over the new transistor (step 4.6c) shows no carrier.

| Step | Do | Expect |
| --- | --- | --- |
| 6.1 | All eight fitted, toggles down | 370 to 400 mA. All toggles up: 430 to 460 mA |
| 6.2 | TP2 | 1.76 to 1.86 V |
| 6.3 | TP1 and TP8 | Within 40 mV of each other |
| 6.4 | Scope on TP1 | No oscillation at full load. Repeat 1.7 |
| 6.4a | **Full stability run with eight ports**: repeat 4.6c to 4.6k complete | As stage 4. Record the result of each step |
| 6.4b | **Band-edge response with eight ports**: repeat 5.7a, to OUT 1 and to OUT 8, the other outputs terminated. Then, **scope on TP3** (x10, ground spring; 60 MHz is well inside the 2465A's range), with ANT A open, then on 1 m and on 5 m of open-ended coax, and every output in turn left open, on open-ended coax, and all eight open together | Highest gain between 40 and 70 MHz, antenna to output (the passband is about -1.2 dB). Model: -0.5 dB at 54 MHz with typical transistors; +1.0 dB with the slowest the data sheet allows (+1.4 dB hot); +2.7 dB with those and every stray doubled. **Up to +1.5 dB: as expected. Above +3 dB: stop** and raise the port stoppers as in 5.7a. On the scope: no sustained signal near 50 to 65 MHz in any combination |
| 6.5 | Gain to each output in turn, others terminated | All eight within 0.2 dB of each other |
| 6.6 | Isolation, adjacent pairs and OUT 1 to OUT 8 | Over 40 dB everywhere. Note the worst pair and frequency |
| 6.7 | Heatsink after 30 minutes at your wall supply's real voltage | Hot but touchable at 15 V (about 55 C); at 18 V it will be too hot to hold (about 75 C) and that is still inside ratings |
| 6.8 | Two-tone test if the equipment allows (see the first table) | No third-order product above the analyser's own at +5 dBm per tone |

## Stage 7: enclosure and acceptance

1. Check the chassis against `hardware/amc21/panel/mechanical_dimensions.md` before drilling: bend radius, lip, corner tabs.
2. Drill the rear wall (eight BNC holes and the MUTE jack), the side-wall window, the plate, the front panel and the six standoff holes.
3. Fit the board as described on the drilling drawing. Wire the panel harness, the OVERLOAD LED to J9, the MUTE jack to J10 with a twisted pair, and the RESET button to J11.
4. Repeat 2.6, 2.9 to 2.12, 2.17, 5.2, 6.6 and 6.7 with the lid on. Confirm both shunts are on 2-3 before closing the box unless you have decided otherwise.
5. If a transmitter shares the station: repeat 2.19 and 2.20 with the sequencer you will actually use driving the MUTE jack, and set its delays from the operating instructions.
6. With receivers connected and an antenna on ANT A, listen for the unit's own noise with the antenna replaced by a 50 ohm load.

**Acceptance targets** (from the Rev E.1 to E.3 specifications; targets, not guarantees):

| Parameter | Target | How it is measured here |
| --- | --- | --- |
| Gain per port | about -1.2 dB | 5.2, 6.5 |
| Flatness, 1 to 30 MHz | within 0.5 dB | 5.2 |
| Input and output return loss | 15 dB or better | 5.5, 5.6 |
| Port isolation | 40 dB or better | 6.6 |
| Input third-order intercept | +30 dBm or better (model: +38 dBm at 7 MHz, +30 dBm at 28 MHz, so no margin there) | 6.8, lower bound only with this bench |
| Noise figure | 12 dB or less was the objective; the model gives 12.1 dB at 7 MHz and 13.5 dB at 30 MHz with the 220 ohm port stoppers | not measurable with this bench alone |
| Bypass loss | 1 dB or less | 3.7 |
| Pad | 10 dB within 0.5 dB | 3.2 |
| Stability | no oscillation with any load, source, rail voltage or temperature tried; gain between 40 and 70 MHz no higher than +1.5 dB | 4.6a to 4.6k, 5.7, 5.7a, 6.4a, 6.4b |
| Thermal | within ratings | 6.7 |
| T1 leakage inductance | under 45 nH | 3.9 |
| Mute: antenna disconnected within | 5 ms of the mute edge | 2.19 |
| Driver peak current under overdrive | no spikes above 2 V across R8 at 7 MHz | 4.8 |
| Unpowered, JP2 on 2-3 | antenna open, OUT 1 grounded | 2.17, 3.7a |

## Troubleshooting

| Symptom | Likely cause | Check |
| --- | --- | --- |
| Supply goes into current limit at switch-on | L10 fitted with the other winding arrangement; D11 reversed; solder bridge on the 12 V rail | Meter L10's pins out of circuit. D11's band is towards the fuse side. Lift R25 and R40 to split the rails |
| TP1 low (under 11.6 V) with 15 V in | Regulator in dropout: too much drop ahead of it, or a tripped polyfuse | TP6 and TP7. F1 reads about 0.1 ohm cold |
| TP1 oscillates | Output capacitor network: R24 missing or wrong value, C20 not a low-impedance type | R24 0.33 ohm. C20 as specified. Stop and do not continue until this is clean |
| TP2 far from 1.8 V | D9 is not a red LED, or is reversed | D9 lights dimly in normal use |
| A relay does not click | Coil pins 1 (+) and 12 swapped by a reversed part; flyback diode reversed (it then shorts the coil and the toggle line draws current) | Coil voltage. Diode band towards the relay rail |
| K7 never pulls in; OVERLOAD LED on | A latched trip: press RESET. TP13 not 2.5 V (U3 or R42); TP16 low (C31 leaky or wrong way round a polarised substitute, JP1 shunt missing); J10 shorted; supply under 9.5 V; D22 to D24 reversed | TP13, TP16, TP14. Pull U2: TP14 should rise to 11 V and K7 pull in. If it does, the fault is at a comparator input |
| K7 pulls in but never trips in 2.8 | R33 or R30 wrong; R29 open; U2 pin 4 or 5 not soldered | U2 pin 5 should read 43 mV; pin 4 should follow TP15 |
| K7 chatters at the trip point | R34 missing (no hysteresis) or C31 open (no hold) | TP16 should fall to under 1 V at a trip and take over a second to recover |
| Hold time very short or very long | C31 or R31 value; meter or probe loading TP16 | Time it on TP14, not TP16 |
| Trips with no signal | Offset or leakage at TP15 | TP15 must read 0 V. Check D20's direction and C30 |
| LATCH mode comes up latched at switch-on | C31 fitted between HOLD and ground instead of HOLD and the logic supply (wrong holes) | C31's pads: one on U2's supply, one on TP16 |
| No signal with K7 in | K5 or K7 contact sense opposite to the footprint; JP2 irrelevant here | Continuity ANT A to K2 pin 4 with power on (it passes through K1, K5 and both poles of K7) |
| RESET does nothing | MUTE is held (J10 shorted or the sequencer is keyed): by design RESET cannot reconnect during mute. R51 open; J11 wiring | TP16 should rise to the logic supply while RESET is pressed |
| Spikes across R8 in step 4.8 | D28 missing, reversed, or a 1N4148 fitted in its place | D28 reads about 0.25 to 0.4 V on a meter's diode range, not 0.6 V |
| Gain low by 6 dB or more | T1 wound or connected as 1:1; a port's 47 ohm (Rx8) wrong | TP4 and TP3 correct means the DC is fine: look at T1 |
| A follower's emitter sits near 0 V or near the rail and the part is hot | PXT2222A soldered as if it were a BFQ19S, or a BFQ19S fitted | Diode-check the part in place: pin 3 is the base |
| A port's test point reads 0 V | Sink transistor reversed, Rx6 open, link Rx4 missing | Port emitter should be about 6.1 V |
| A port's test point reads high and the PXT2222A is hot | Oscillation, or the base stopper Rx0 missing | Scope on the port emitter |
| Oscillation at VHF or UHF | See the table of tuning options at the end of stage 4. Also: a BFQ19S or other fast transistor fitted in place of a PXT2222A; a stopper (R4, R6, Rx0) missing or shorted; a missing collector bypass (C15, C24, Cx1); R56 missing or shorted; T1 loosely wound | Find the stage with the near-field loop (strongest pick-up), then work through the tuning table |
| TP3 or TP4 away from its expected voltage, or moving when a hand comes near | The driver is oscillating | 4.6c to 4.6f with the analyser |
| OUT 1 lower than the others when powered | K6 contact resistance or a poor joint at K6 | Compare 5.2 and 5.3 |
| Bypass path dead with power off | JP2 on 2-3 (the default: bypass OFF) or missing; K5 or K6 contact sense | 2.17, 2.18 |
| OUT 1 receiver dead with the unit switched off | Normal with JP2 on 2-3: the jack is grounded | Operating instructions, "Power off" |
| Mute does nothing | D19 reversed; R41 open | U2 pin 9 should fall under 2 V with J10 shorted |
| Hum or supply noise on the outputs | Switching wall supply; ground loop through the MUTE lead | Try a linear supply. Disconnect the MUTE lead |
