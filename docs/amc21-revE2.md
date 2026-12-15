# AMC-21-architecture multicoupler: revision E.2 (final pre-fabrication correction)

> **Superseded by revision E.3 ([amc21-revE3.md](amc21-revE3.md)). Do not build from this document.** E.3 replaces the discontinued BFQ19S with the Nexperia PXT2222A (the pin order is different, so the boards are not interchangeable), confirms the oscillation reported in section 2.3 by a second method and finds that with a fuller parasitic model the BFQ19S driver is unstable with D26 and D27 left out as well. This document is kept unchanged below as the record of E.2.

**Status: design and simulation only. Nothing has been built or measured.** Every performance and stress figure here is
an ngspice result obtained with approximate transistor models and assumed parasitics, or arithmetic from datasheet
ratings. Figures that rest on an assumption or an estimate say so. **KiCad's electrical rules check (ERC) was not
performed**: the only KiCad available to this work is 7.0.11, which has no command-line ERC. Section 11 lists every
check with its status, including the ones not done.

**One open problem was found by this revision's own analysis and is not solved: with track inductance in the model, the
Q1/Q2 driver oscillates near 600 MHz in simulation whenever the protection diodes D26 and D27 are fitted (section 2.3).**
It is stable in the same model with them left out. E.2 therefore fits those two diodes only after an oscillation check on
the bench. Read section 2.3 before deciding to order boards.

Revision E.2 corrects revision E.1 ([amc21-revE1.md](amc21-revE1.md)); it is not a redesign. The RF architecture, the
enclosure, the board outline (212 x 141.6 mm, two layers, 2 oz), the connectors, the panel and the eight outputs are
unchanged. To build it: [amc21-revE2-commissioning.md](amc21-revE2-commissioning.md). To use it:
[amc21-revE2-operating.md](amc21-revE2-operating.md).

**This is a receive multicoupler. It must not be connected to a transmitter's output, and neither its overload trip
nor its MUTE input replaces a transmit/receive switch rated for the transmitter.** The input limits in section 6 are
for signals picked up by a receive antenna.

## 1. Revision E.1 against E.2

| # | Issue in E.1 | What E.2 does | Verification status |
| --- | --- | --- | --- |
| 1 | D26 and D27 sat at the ends of long tracks: 15 mm and 91 mm from Q1's emitter, 28 mm from Q2's | Each diode lies beside its transistor's base stopper on fixed copper: every diode connection is 2.6 to 3.0 mm (D27's cathode 6.6 mm) | Lengths measured on the routed board by `tracelen.py`; DRC clean |
| 2 | Q1's emitter net was 119 mm long | 16.5 mm. The extra length was the long branch to D27 with test point TP4 hung 23 mm beyond it; TP4 is now 3 mm from R6's pad | Measured on the board |
| 3 | One stability transient did not converge and was carried forward. No stability run included track inductance | The non-convergence is a solver stall: the same case runs with four other solver settings, which agree. **The re-run with track parasitics found a real problem instead: the driver oscillates in simulation when D26 and D27 are fitted**, in the E.1 layout as well as this one. Nine remedies were tried in the model; none worked. D26 and D27 are now fitted only after a bench oscillation check | **OPEN.** Simulated only, with a coarse lossless track model and an approximate transistor model. Stable in the model without the diodes. Bench: commissioning 4.6 and 4.9 |
| 4 | K5's second pole grounded the bypass line and K6 grounded its other end, so the antenna was shorted for the instant between K5 and K6 moving | No relay contact goes to ground. The bypass line ends in R55 (51 ohm) while powered. JP2 has an OFF position that grounds the line on the receiver side only | Netlist analysis: 19683 pole-by-pole states, none with an antenna on ground (section 5). Not a measurement |
| 5 | K7's second pole grounded the amplifier input when released: if its two poles moved at different instants the antenna was shorted | K7's two poles are in series (double break). Nothing is grounded | Same analysis |
| 6 | Defaults were AUTO retry and bypass enabled; RESET was optional | JP1 default LATCH, JP2 default OFF, RESET button part of the standard build. RESET cannot reconnect while MUTE is asserted | Wiring rules in `check.py`; behaviour simulated with behavioural logic models (section 4). Bench: commissioning 2.9 to 2.14 |
| 7 | Input limits of 2 W continuous and 20 W transient were stated without a component-by-component basis | Stress analysis of every part in the overload path (section 6). **The supported figures are much lower: +24 dBm (0.25 W) within ratings in simulation, +30 dBm (1 W) as a target. Nothing above 1 W is claimed** | Simulation and datasheet arithmetic. All survivability figures are engineering targets until tested |
| 8 | Not known in E.1: above about +16 dBm the driver's current sink Q3 saturates on each cycle and leaves saturation with a current pulse through Q2 (187 mA peak at +20 dBm, where nothing trips) | D28, a Schottky diode from Q3's base to its collector, keeps Q3 out of saturation: 55 mA peak at +20 dBm | Simulated (section 3). Bench: commissioning 4.8 |
| 9 | Mute timing was quoted from the coil current only | Budget from the mute edge to open contacts, with a pre-key recommendation (section 7) | Electrical part simulated; armature time from the datasheet; bench: commissioning 2.19, 2.20 |
| 10 | Bypass: the unpowered OUT 1 receiver was unprotected by default | Bypass is off by default. With it off, an unpowered unit leaves the antenna open and grounds the OUT 1 jack | Netlist analysis and a lumped model (section 8) |
| 11 | The checker's own ability to catch errors was shown with six hand mutations | `mutate.py`: 24 deliberate wiring errors, 12 of them made in the design table itself so that only the independent rules can catch them. All caught | Automated; `mutation_report_revE2.txt` |

Not changed: the detector (LM339 and TL431), its thresholds and hold time, the clamp, the pad, the filters, T1, the
followers, the supply, the enclosure and panel drilling. Parts added: R55, D28. JP2 is now a three-pin header. The
design table has 321 entries (E.1: 319). Cost: section 12.

## 2. Q1 and Q2 protection diodes

### 2.1 What was wrong

D26 (Q1 emitter to the far side of its base stopper R4) and D27 (the same for Q2 and R6) limit the reverse
base-emitter voltage that an overload puts on Q1 and Q2. In E.1 they were added late and the autorouter reached them
with whatever track it could find. Measured on the E.1 board:

| Connection | E.1, mm | E.2, mm |
| --- | --- | --- |
| Q1 emitter pad to D26 anode | 15.4 | **2.8** |
| D26 cathode to R4 (base stopper, far end) | 8.3 | **3.0** |
| R4 to Q1 base pad | 4.2 | 2.8 |
| Q2 emitter pad to D27 anode | 27.5 | **2.6** |
| D27 cathode to Q1 emitter pad | 91.3 | **6.6** |
| R6 (Q2 base stopper) to Q2 base pad | 3.8 | 2.6 |
| Q1 emitter pad to test point TP4 | 114.4 | 12.6 (3.0 beyond R6's pad) |
| Q1 emitter net, all copper | 119.1 | **16.5** |
| Q2 emitter net, all copper | 55.7 | 36.5 |
| Q2 emitter pad to the sink Q3 | 35.8 | 25.1 |
| Q1 collector to Q2 collector (decoupled rail) | 29.6 | 18.8 |
| R4 to C14 (the coupling capacitor from T1) | 17.2 | 29.4 |

Lengths are along the copper, pad to pad, from `hardware/amc21/tracelen.py` (`tracelen_revE1.json`,
`tracelen_revE2.json`). The diode and stopper bodies add 7.6 mm of lead each, which no layout removes.

**The Q1 emitter length that had nothing to do with the diodes** was test point TP4. In E.1 it was chained onto the
end of the D27 branch, 114 mm from the emitter. With D27 moved that branch no longer exists; TP4 now hangs 3 mm
below R6's pad. TP3 (Q2 emitter) is 1.9 mm off the run from C16 to Q3.

### 2.2 The change

R4 and D26 lie side by side to the left of Q1, their far ends joined; R6 and D27 lie side by side to the right of Q2.
Each diode's anode pad is beside its transistor's emitter pad. All of this copper is fixed in `place_single.py`
(`PREROUTE`), so the autorouter cannot lengthen it. No part of T1, the bias network, the bus or the output ports was
moved, so transformer placement and the input-to-output geometry are as in E.1.

![Rev E.1](../hardware/amc21/img/revE2_q1q2_before.png)

![Rev E.2](../hardware/amc21/img/revE2_q1q2_after.png)

Both images are top copper with silkscreen and fabrication outlines at the same scale (`hardware/amc21/crop.py`).

Two things got longer and are accepted:

- **R4 to C14: 29.4 mm (was 17.2 mm).** Moving R4 beside Q1 took its far end away from T1. This run is on the source
  side of the stopper. Its small-signal effect is in section 2.4. It is also 20 nH of inductance in Q1's base feed,
  which matters for section 2.3; cutting it to 8 mm in the model does not change that section's result.
- **The sink Q3 is 25 mm from Q2's emitter.** Inductance in series with a current sink does not load the emitter.

**Thermal copper.** The SOT-89 footprints and the copper on the collector tabs are as in E.1; nothing was removed
and no pour was added. The thermal estimate (section 10) assumes 125 K/W for this arrangement, which is an
assumption for a tab pad with its tracks, not a measured figure. Q2 dissipates 0.29 W.

### 2.3 Stability with track parasitics: the driver oscillates in simulation with D26 and D27 fitted

The stability analysis was re-run with the tracks round Q1 and Q2 in the netlist (`mc2.driver_tracks`), using the
lengths above. Each segment is a series inductance and a shunt capacitance of **0.68 nH and 0.049 pF per mm**
(calculated for a 0.4 mm track over the ground plane on 1.6 mm FR-4, about 118 ohm; not measured), and each axial
part adds **6 nH** of lead (assumed). D28's loop (section 3) is included as 27 nH. The model is one lossless L
and one C per segment: sound to a few hundred megahertz, a coarse guide above that. The transistor model is the
approximate one used throughout (no maker's SPICE model exists for the BFQ19S).

**Result: with the track model the Q1/Q2 driver oscillates near 600 MHz whenever D26 and D27 are fitted.** It starts
by itself, with no disturbance applied, and settles at several volts peak to peak on the bases and emitters of Q1
and Q2. With D26 and D27 left out, the same netlist is stable. Without the track model it is stable either way,
which is why every earlier revision's stability run passed: none of them contained any track inductance.

Each row below is a transient of 120 ns after a 20 mA, 0.5 ns kick on the bus (unless it says otherwise), with the
peak-to-peak voltage at the node that rings most, 5 to 15 ns, 50 to 60 ns and 110 to 120 ns after the start
(`reve2.py osc`, `results_e2_osc.json`).

| Netlist | Rings most at | Peak to peak, mV: 5-15 ns / 50-60 ns / 110-120 ns | Verdict |
| --- | --- | --- | --- |
| no track model, D26 and D27 fitted (how E.1 was analysed) | b2q | 12.7 / 0.0108 / 0.00269 | dies away |
| E.2 tracks, D26 and D27 fitted, as designed | b2q | 6.48e+03 / 6.42e+03 / 8e+03 | **oscillates**, 600 MHz |
| ... the same with no kick at all | b2q | 0.106 / 6.57e+03 / 8.8e+03 | **oscillates**, 733 MHz |
| ... the same, 0.2 mA kick | b2q | 4.51e+03 / 7.55e+03 / 6.28e+03 | **oscillates**, 600 MHz |
| E.2 tracks, D26 and D27 LEFT OUT | b2q | 53.9 / 2.94 / 0.0791 | dies away |
| E.2 tracks, only D26 fitted | b2q | 3.96e+03 / 3.81e+03 / 3.77e+03 | **oscillates**, 600 MHz |
| E.2 tracks, only D27 fitted | b2q | 1.01e+04 / 1.04e+04 / 9.79e+03 | **oscillates**, 567 MHz |
| cause: diodes replaced by 3 pF capacitors | b1q | 5.65e+03 / 4.62e+03 / 4.61e+03 | **oscillates**, 633 MHz |
| cause: diodes replaced by 1 pF capacitors | e2q | 2.46e+03 / 9.42e+03 / 1.19e+04 | **oscillates**, 1250 MHz |
| cause: diodes given 0.05 pF junction capacitance | b2q | 52 / 3.21 / 0.102 | dies away |
| model: 3 nH per lead instead of 6 | b1q | 4.55e+03 / 4.1e+03 / 4.05e+03 | **oscillates**, 633 MHz |
| model: 1 nH per lead | b1q | 4.83e+03 / 5.5e+03 / 5.63e+03 | **oscillates**, 650 MHz |
| model: rev E.1 track lengths | e2q | 17.6 / 253 / 1.52e+03 | **oscillates**, 517 MHz |
| tried: 22 ohm in series with each diode | b2q | 4.84e+03 / 4.47e+03 / 4.45e+03 | **oscillates**, 617 MHz |
| tried: 100 ohm in series with each diode | b2q | 617 / 4.63e+03 / 4.63e+03 | **oscillates**, 650 MHz |
| tried: diode cathodes on the bases (inside the stoppers) | b2q | 4.19e+03 / 4.37e+03 / 4.37e+03 | **oscillates**, 650 MHz |
| tried: base stoppers 68 and 47 ohm | b2q | 2.8e+03 / 2.17e+03 / 1.96e+03 | **oscillates**, 583 MHz |
| tried: base stoppers 150 and 100 ohm | b2q | 87.8 / 850 / 850 | **oscillates**, 567 MHz |
| tried: 22 ohm in Q1's emitter lead | b1q | 5.75e+03 / 5.09e+03 / 4.97e+03 | **oscillates**, 650 MHz |
| tried: 22 ohm in Q1's and 10 ohm in Q2's emitter lead | b1q | 2.7e+03 / 3.67e+03 / 3.66e+03 | **oscillates**, 650 MHz |
| tried: 10 pF from each base to ground | e2q | 3.76e+03 / 1.43e+04 / 1.44e+04 | **oscillates**, 3783 MHz |
| tried: 47 ohm + 10 pF snubber at the far end of R4 | b2q | 5.04e+03 / 6.66e+03 / 6.97e+03 | **oscillates**, 667 MHz |
| tried: half-capacitance diodes (2 pF) | e2q | 5.27e+03 / 6.66e+03 / 6.51e+03 | **oscillates**, 617 MHz |
| tried: R4 to C14 run cut to 8 mm | b2q | 2.9e+03 / 6.79e+03 / 6.85e+03 | **oscillates**, 683 MHz |

What this says:

- **The cause is the diodes' capacitance**, about 3 pF each. Plain 3 pF capacitors in their place give the same
  oscillation; 1 pF still oscillates; 0.05 pF does not. Either diode alone is enough.
- **The mechanism** is an emitter follower with an inductive source at its base and a capacitor from its emitter
  back to the base side: a Colpitts oscillator. The inductance is the base feed (the 29 mm run from C14 for Q1,
  Q1's inductive output for Q2) and the leads; the diode supplies the capacitor. The base stoppers do not sit in
  that loop when the diode's cathode is on their far side, and are too small to matter when it is on the base.
- **It is not a property of the E.2 layout.** The E.1 routing oscillates in the same model. Lead inductance of 1,
  3 or 6 nH makes no difference to the verdict.
- **Nothing I tried cures it in the model**: series resistors with the diodes, cathodes moved to the bases, larger
  base stoppers, resistors in the emitter leads, capacitors from base to ground, a snubber on the base feed,
  lower-capacitance diodes, a shorter base feed. All are in the table. I did not find a change that makes the
  diode-fitted driver stable in this model, so **no compensation or damping part has been added**: adding one that
  the analysis does not support would be guesswork.

How far to trust it. The track model has no loss at all, treats each run as one lumped section, and feeds a
transistor model built from data-sheet figures. A real board has skin-effect and dielectric loss, lossy resistor
bodies and radiation, all of which damp a 600 MHz resonance, and real followers of this kind are routinely made
stable with base stoppers alone. So this result does **not** show that the built unit will oscillate. It does show
that the margin the E.1 document claimed did not exist in any analysis, and that the two diodes move the stage in
the wrong direction. That cannot be settled by more simulation with these models; it needs the board.

**What E.2 does about it.** The footprints for D26 and D27 are where the specification asked for them, and the
parts are in the BOM. **They are fitted only after the driver has passed an oscillation check without them**, one
at a time, with the check repeated after each (commissioning step 4.9). If the stage oscillates with them, they
stay out, and the input limits of section 6.6 for "D26 and D27 not fitted" apply. If it oscillates without them,
the design needs work that this revision does not contain: stop and report.

**Stability of the driver without D26 and D27** (the configuration the model finds stable), by the two tests used
in E.1. Screen: the real part of the impedance looking into OUT 1 and into the antenna jack from 100 kHz to 10 GHz,
for 50 ohm, open, short, 100 pF and open-ended cable on the other ports and 50 ohm, open, short and inductive
sources. Kick: the ringing 50 to 60 ns after the kick over that at 5 to 15 ns, for three source and four load
conditions (twelve cases per row); under 1 means it is dying away. Rows with the diodes fitted are included for
comparison.

| Case (E.2 tracks unless it says otherwise) | Lowest real part of impedance at the jacks, ohm | Worst kick ratio (late / early) | Kick cases run | Solver |
| --- | --- | --- | --- | --- |
| D26, D27 out: everything bypassed | 0.01 at 10000 MHz | 0.0657 | 12 of 12 | 5 needed a second setting |
| D26, D27 out: pad and both filters in | 0.01 at 10000 MHz | 0.0657 | 12 of 12 | 7 needed a second setting |
| D26, D27 out: AM reject in | 0.01 at 10000 MHz | 0.0657 | 12 of 12 | 7 needed a second setting |
| D26, D27 out: HPF in | 0.01 at 10000 MHz | 0.0657 | 12 of 12 | 6 needed a second setting |
| D26, D27 out: everything bypassed, 60 C | 0.01 at 10000 MHz | 0.0619 | 12 of 12 | 7 needed a second setting |
| D26, D27 out: everything bypassed, -10 C | 0.01 at 10000 MHz | 0.0657 | 12 of 12 | 7 needed a second setting |
| D26, D27 out: rail 12.6 V | 0.01 at 10000 MHz | 0.0749 | 12 of 12 | 7 needed a second setting |
| D26, D27 out: track lengths doubled | 0.01 at 10000 MHz | 0.0321 | 12 of 12 | 8 needed a second setting |
| D26, D27 out: D28 also out | 0.01 at 10000 MHz | 0.0910 | 12 of 12 | 4 needed a second setting |
| D26, D27 FITTED: everything bypassed | 0.01 at 10000 MHz | **2.3: growing** | 12 of 12 | first setting for all |
| D26, D27 FITTED: rev E.1 track lengths, no D28 | 0.01 at 10000 MHz | **16.3: growing** | 12 of 12 | 1 needed a second setting |
| D26, D27 fitted, no track model (the E.1 method) | 0.01 at 10000 MHz | 0.0039 | 12 of 12 | 5 needed a second setting |

With D26 and D27 out, every one of the 108 kick cases in the 9 rows converged and dies away: worst ratio 0.091, against 0.0039 without the track model. The ringing is at 700 to 800 MHz and decays with a time constant of roughly 15 ns: stable in the model, but a lightly damped resonance, not a comfortable margin. The real part of the impedance seen at the jacks is positive in every row, including the rows that oscillate: **that screen looks only at the connectors and does not see an oscillation inside the driver**. Its minimum is the same 0.01 ohm in all twelve rows, at the 10 GHz end of the sweep where the model's capacitances have all but shorted the port, so it is the edge of the sweep and not a measure of margin. The screen is kept for continuity with E.1 and carries no weight in the assessment. With the diodes fitted the kick ratio is 2.3 to 16.3 (the ringing is growing, as in the table above). The bench check for oscillation (commissioning 4.6 and 4.9) is required whatever these numbers say.

**The case that did not converge in E.1** (pad and both filters in, inductive source, capacitive loads), run with
every solver setting:

| Circuit | Late / early ratio for each solver setting | Range of the settings that ran |
| --- | --- | --- |
| pad and both filters in, no track model, no D28 (the E.1 circuit) | trapezoidal, reltol 1e-4, 5 ps: stopped at 31.9 ns; Gear 2, 5 ps: 0.00226; trapezoidal, 2 ps: stopped at 22.0 ns; Gear 2, 1 fF per node, 5 ps: 0.00228; Gear 2, 1 fF per node, 2 ps: 0.00227; Gear 2, 10 fF per node, 5 ps: 0.00238 | 0.00226 to 0.00238 |
| pad and both filters in, no track model | trapezoidal, reltol 1e-4, 5 ps: stopped at 25.1 ns; Gear 2, 5 ps: 0.00226; trapezoidal, 2 ps: stopped at 14.8 ns; Gear 2, 1 fF per node, 5 ps: 0.00227; Gear 2, 1 fF per node, 2 ps: 0.00229; Gear 2, 10 fF per node, 5 ps: 0.00238 | 0.00226 to 0.00238 |
| pad and both filters in, E.2 tracks, D26 and D27 out | trapezoidal, reltol 1e-4, 5 ps: stopped at 42.3 ns; Gear 2, 5 ps: 0.06530; trapezoidal, 2 ps: stopped at 0.0 ns; Gear 2, 1 fF per node, 5 ps: 0.06497; Gear 2, 1 fF per node, 2 ps: 0.06495; Gear 2, 10 fF per node, 5 ps: 0.06251 | 0.06251 to 0.06530 |

On the E.1 circuit (first row) 2 of the 6 settings stop with "timestep too small" a few tens of nanoseconds into the run; the other 4 run it and agree (0.00226 to 0.00238). The settings that stop are the two that use trapezoidal integration; Gear integration gets through. So the E.1 non-convergence was a numerical stall, not a circuit event, and that open item is closed. It was also beside the point: that netlist had no track inductance in it.

### 2.4 What the track model does to the small-signal results

The figures in section 9 come from the netlist without the track model, as in every earlier revision, so that they
can be compared. With it:

| Netlist | Gain 1 / 7 / 30 MHz, dB | Input return loss 1 / 7 / 30 MHz, dB |
| --- | --- | --- |
| no track model (as in the other parts) | -0.84 / -0.84 / -0.95 | 27.9 / 28.5 / 17.5 |
| rev E.2 tracks as routed | -0.84 / -0.83 / -0.72 | 27.9 / 29.1 / 15.7 |
| rev E.1 tracks as routed (before; no D28) | -0.84 / -0.82 / -0.63 | 27.9 / 29.0 / 16.0 |

The track model lowers the input return loss at 30 MHz from 17.5 to 15.7 dB and lifts the gain at 30 MHz by 0.23 dB. The E.1 routing by the same model gives 16.0 dB, so the longer R4 to C14 run costs 0.2 dB of return loss. Treat 16 dB, not the figure in section 9, as the expected input return loss at 30 MHz. These are small-signal AC results at the DC operating point: they say nothing about the oscillation of
section 2.3, which an AC analysis does not show.

## 3. New finding: the driver's current sink saturates under overdrive (D28)

The stress analysis the E.2 specification asked for (section 6) showed something E.1 had not looked for.

The bus driver Q2 is an emitter follower whose emitter current is set by the sink Q3 (2N4401, 39 mA). Q2's emitter
sits at 4.4 V. From about +16 dBm at the antenna jack the negative half-cycle takes that emitter down to a few
hundred millivolts and **Q3 saturates**. A saturated 2N4401 stores charge; when the next positive half-cycle pulls
its collector up, the stored charge holds its collector-base junction on for some nanoseconds, the base is dragged
up with the collector, and Q3 conducts a pulse limited only by its 27 ohm emitter resistor. That pulse comes from
the rail through Q2.

| Level at the jack, 7 MHz, pad out | Q2 peak collector current, E.1 circuit | With D28 |
| --- | --- | --- |
| +14 dBm | 45 mA | 46 mA |
| +16 dBm | 95 mA | 47 mA |
| +18 dBm | 152 mA | 49 mA |
| +20 dBm | 187 mA | 55 mA |
| +24 dBm | 300 mA | 71 mA |
| +30 dBm | 358 mA | 87 mA |

Simulated, two ports fitted; with all eight fitted Q2 also carries the ports' base drive (section 6). The quiescent
current is 40 mA. The Infineon BFQ19S data sheet of 2009 gives an absolute maximum collector current of 210 mA
(editions of 1996 and 2001 give 75 mA; see section 6.1). The trip does not operate until +20.5 dBm, so in E.1 a
signal between about +16 and +20 dBm would have produced these pulses **continuously**, at 187 mA by +20 dBm:
inside the newer rating by 11 %, outside the older one from +16 dBm. Average dissipation does not rise, so this is
a peak-current question, not a heating one. The size of the pulse depends on the 2N4401's storage time, which the
model takes from a generic parameter set; the real figure could be larger or smaller.

**D28** is a 1N5711 Schottky diode with its anode on Q3's base and its cathode on Q3's collector (a Baker clamp).
When the collector falls to within about 0.35 V of the base, the base drive goes through the diode instead of into
the collector-base junction, so Q3 does not saturate and stores no charge. One part, no change to the signal path,
reverse-biased by about 2.6 V in normal operation.

This is a change to the circuit, made because the analysis showed a part outside (or at the edge of) its rating in
a condition the protection does not remove. It was not made to improve a simulated figure: it costs a little.

|  | With D28 (E.2) | Without |
| --- | --- | --- |
| Gain at 1 / 7 / 30 MHz, dB | -0.836 / -0.843 / -0.948 | -0.836 / -0.843 / -0.944 |
| Noise figure at 1 / 7 / 28 MHz, dB | 10.52 / 10.51 / 10.65 | 10.52 / 10.51 / 10.65 |
| IIP3 at 2 / 7 / 28 MHz, 0 dBm per tone, dBm | 39.86 / 39.77 / 36.43 | 39.87 / 39.81 / 36.68 |
| IIP2 (sum) at 2 / 7 / 28 MHz, dBm | 62.92 / 62.40 / 59.56 | 62.93 / 62.53 / 60.10 |
| IIP3 at 7 MHz, +10 dBm per tone, dBm | 30.42 | 30.63 |

Simulated. The cost is 0.25 dB of third-order and 0.54 dB of second-order intercept at 28 MHz (the diode's capacitance varies with the signal), and nothing measurable below 10 MHz.

D28 is reached through 30 mm of track (27 nH with its leads). The clamp works the same through that
inductance and through twice it:

| D28 connection | Frequency | Level | Q2 peak collector current, mA | Q3 peak collector current, mA |
| --- | --- | --- | --- | --- |
| ideal connection | 7 MHz | +20 dBm | 55 | 56 |
| through its loop inductance as routed | 7 MHz | +20 dBm | 54 | 53 |
| through twice that | 7 MHz | +20 dBm | 55 | 55 |
| ideal connection | 7 MHz | +30 dBm | 87 | 80 |
| through its loop inductance as routed | 7 MHz | +30 dBm | 87 | 78 |
| through twice that | 7 MHz | +30 dBm | 94 | 85 |
| ideal connection | 28 MHz | +20 dBm | 77 | 71 |
| through its loop inductance as routed | 28 MHz | +20 dBm | 80 | 74 |
| through twice that | 28 MHz | +20 dBm | 83 | 76 |
| ideal connection | 28 MHz | +30 dBm | 98 | 81 |
| through its loop inductance as routed | 28 MHz | +30 dBm | 93 | 82 |
| through twice that | 28 MHz | +30 dBm | 96 | 84 |

**Bench check:** commissioning step 4.8 looks for the pulse across R8 with a scope. If the real 2N4401 behaves
differently from the model this is where it will show.

## 4. Overload protection: defaults and behaviour

The LM339 and TL431 circuit of E.1 is kept without change: clamp-current detector (trip at about 47 mV of sense
voltage), hold capacitor C31, latch or timed release selected by JP1, undervoltage lockout, mute input, one
permission node (GATE) that all of them can pull low, and Q5 driving K7. K7 is energized only while GATE is high.

### 4.1 Defaults

| Item | Default in E.2 | Optional setting |
| --- | --- | --- |
| JP1 TRIP | **2-3: LATCH.** A trip stays off until RESET is pressed or the power is cycled | 1-2: AUTO, reconnects 1.4 s after the overload ends |
| JP2 BYPASS | **2-3: OFF.** Unpowered: antenna open, OUT 1 jack grounded | 1-2: ON, unpowered: ANT A straight to OUT 1 with no protection (section 8) |
| RESET push-button (J11) | **Fitted** (front panel, 6.35 mm hole at x = 262 mm) | |
| MUTE jack (J10) | Fitted; open circuit = not muted | |

Silkscreen values: JP1 `TRIP 1-2 AUTO / 2-3 LATCH`, JP2 `BYPASS 1-2 ON / 2-3 OFF`.

### 4.2 Why RESET cannot reconnect during MUTE

RESET does one thing: it discharges the hold capacitor (J11 joins the hold node CT to the logic supply through R51,
10 k). That clears a latched trip. MUTE acts somewhere else: through D19 it pulls the permission node GATE low
directly. K7's driver follows GATE, and GATE is a wired AND of four conditions (no trip in progress, hold released,
supply above the lockout, MUTE not asserted). Clearing the hold cannot raise GATE while MUTE holds it down. This
is a property of the wiring, checked by rule in `check.py` (D19's direction, JP1's pins) and shown in simulation:

| Step in the LATCH sequence | Result (Q5 threshold 2.1 / 0.8 / 3.0 V) | Required |
| --- | --- | --- |
| K7 commanded after the rail reaches 12 V (ramp ends at 60 ms) | 4.3 ms / 4.4 ms / 4.4 ms | after K5 and K6 |
| Coil driven before the first trip | yes / yes / yes | yes |
| 5 ms overload: coil current under half | 0.61 / 0.66 / 0.57 ms | under 1 ms |
| Coil driven at any time in the next second (latched) | no / no / no | no |
| MUTE asserted for 2.5 s; RESET pressed for 0.2 s in the middle of it. Coil driven at any time during MUTE | no / no / no | **no** |
| MUTE released: coil current back over half | 7.6 / 7.6 / 7.6 ms | latch was cleared by the RESET |
| Second overload, no RESET for 2 s: coil driven | no / no / no | no |
| RESET pressed (no MUTE): coil back | 4.3 / 4.2 / 4.3 ms | yes |
| RESET held down, 50 ms overload applied: coil driven during the overload | no / no / no | no |
| ...and back after the overload ends | 4.7 / 4.7 / 4.8 ms | yes (no latch while RESET is held) |
| Flyback peak at Q5's drain | 27.8 / 27.8 / 27.8 V | under 60 V |

Behavioural models of the LM339, TL431, 2N7000 and relay coil (0.7 H assumed); three values of Q5's threshold. Two
things to know. A RESET pressed during MUTE **does** clear the latch, so K7 returns when MUTE is released (7.6 ms
later): if the overload is still there it trips again within a millisecond or two and latches again. And holding
RESET down does not defeat the protection while an overload is present, because the detector holds GATE low by
itself; it does remove the latch for as long as it is held.

### 4.3 Supply interruptions and the latch

| Event (LATCH, a trip already latched where it says so) | Simulated result |
| --- | --- |
| Latched; rail dips to 8.5 V for 0.3 s and recovers | stays latched |
| Latched; rail dips to 3 V for 0.3 s and recovers | stays latched in the model, **which is not credible at this voltage** |
| Latched; power off for 1 s, then on | latch cleared: K7 pulls in |
| Not latched; power removed for 50 ms and restored, five times | K7 off each time, commanded again 1.0 ms after the rail is back (no cold-start delay) |
| Rail falls from 12 V to 0 over 2 s | 1 transition, at 9.36 V on the rail |
| Rail rises from 0 to 12 V over 2 s | 1 transition, at 9.81 V |
| AUTO option: hold time; rail dip to 8.5 V | 1.41 s; K7 off during the dip, back 4.9 ms after recovery |

The latch is held on C31, which is referred to the logic supply. **Removing power clears it.** That is deliberate
(cycling the power is a reset) but it also means a mains interruption clears a latched trip. If the overload is
still present when power returns, K7 closes, the detector trips and the latch sets again, with one more exposure of
a few milliseconds (section 4.4). Whether the latch survives a deep brownout (logic supply under about 3 V but not
zero) is **not established**: the comparator model has no supply pin. It needs a bench test.

The undervoltage lockout releases K7 at about 9.4 V on the 12 V rail and restores it at about 9.8 V (9.1 and 9.5 V
at the logic supply, which is 0.2 V below the rail). A slow fall or rise through those points gives one clean
transition each way in simulation.

### 4.4 Can an overload get in during power-up?

Before the supply is up, K7 is released and the amplifier is disconnected. K7 can be commanded only when GATE is
high, which needs the rail above the lockout and the mute filter capacitor C33 charged; from a cold start that puts
the command about 6 ms after the rail passes 9.5 V. The detector runs from the same rail and is working well below
9.5 V. So the detector is alive before K7 closes, and an overload already present at switch-on is handled like any
other: K7 closes, the detector sees it, K7 opens.

Closed-loop simulation, carrier present before power is applied. K7's contacts follow the coil current after a
fixed lag that stands for armature travel (1 ms assumed; 3 ms in one run):

| Case | Rail when K7 first closes, V | Closures | Contacts closed for, ms | Peak contact current, A | Closed at the end |
| --- | --- | --- | --- | --- | --- |
| power-up into +30 dBm, LATCH (default) | 12.00 | 1 | 1.17 | 0.32 | no |
| power-up into +37 dBm, LATCH | 12.00 | 1 | 1.13 | 0.79 | no |
| power-up into +30 dBm, LATCH, 3 ms contact lag | 12.00 | 1 | 1.79 | 0.32 | no |
| slow power-up (2 s ramp) into +30 dBm, LATCH | 9.86 | 1 | 0.98 | 0.32 | no |
| power-up into +30 dBm, AUTO: retries | 12.00 | 3 | 1.19, 0.88, 0.94 | 0.32 | no |
| power-up into +36 dBm with the pad in, LATCH | 12.00 | 1 | 1.22 | 0.42 | no |
| power-up into +19 dBm (below the trip level), LATCH | 12.00 | 1 | 90.23 | 0.06 | yes |

So the answer is yes, for one closure: the amplifier is connected to the overload for a few milliseconds at each
power-up, exactly as at any trip, and section 6 treats that as the exposure time. In LATCH it then stays off. In
AUTO it repeats every 1.4 s for as long as the overload lasts, and each repeat closes K7's contacts onto the signal;
that is the reason LATCH is the default.

After a short interruption (tens of milliseconds) C33 is still charged, and K7 is commanded as soon as the rail
recovers, at the same moment as K5 and K6. No order of the three is unsafe (section 5).

### 4.5 What the protection does not cover

Unchanged from E.1, and still true: a short from drain to source in Q5, or the combiner comparator's output stuck
high, leaves K7 energized with no protection; a welded K7 contact cannot be detected; a shorted D20 removes the
sense voltage, so no trip (the clamp still limits). A design in which no single semiconductor fault can leave K7
energized needs a second independent switch in series with the coil. Not fitted in E.2.

## 5. Relay transitional states

### 5.1 What changed

| Relay | E.1 | E.2 |
| --- | --- | --- |
| K5 (power-off bypass select) | Pole 1: antenna to the amplifier chain (energized) or to the bypass line (released). Pole 2 grounded the bypass line while energized | Pole 1 unchanged. **Pole 2 unused**, its three contacts tied to pole 1's released contact. Nothing at K5 touches ground except the coil |
| K6 (OUT 1 changeover) | Pole 2: jack to the amplifier (energized) or to the bypass line (released). Pole 1 grounded the line while energized | Pole 2 unchanged. Pole 1 connects the line to **R55, 51 ohm**, while energized |
| K7 (antenna disconnect) | Pole 1 in the signal path; pole 2 grounded the amplifier input when released | **Both poles in series** in the signal path (double break). No contact goes to ground |
| JP2 | Two pins: bypass line joined or open | Three pins: 1 antenna side, 2 line, 3 ground. 1-2 ON, 2-3 OFF |

The E.1 arrangement shorted the antenna whenever K5 had released and K6 had not, or K7's two poles were in
different positions. E.2 removes the grounds, so there is nothing to sequence.

### 5.2 Method

`check.py` reads the netlist that KiCad exports from the schematic and treats every **pole** of K1, K5, K6 and K7
as independently released, energized, or in mid-travel touching neither contact: 3^8 = 6561 pole states, each with
JP2 on 1-2, on 2-3 and with no shunt, 19683 states in all. That covers any order and any timing of the four
relays (power-up, power-down, abrupt loss, slow collapse, brownout, rapid cycling), unequal travel of the two poles
of one relay (manufacturing spread), contact bounce (a bouncing contact alternates between two of the three
positions) and any difference in coil suppression, since those only change when each pole moves. In none of them is:

- either antenna jack connected directly to ground;
- the two antenna jacks connected to each other;
- the amplifier input, or any node of the antenna path, connected directly to ground;
- the amplifier input connected to the bypass line, to R55 or to the OUT 1 jack;
- amplifier output 1 connected to ground, to the bypass line, to an antenna jack or to the amplifier input;
- an antenna connected to the amplifier input and to the OUT 1 jack at the same time;
- the OUT 1 jack connected directly to ground, except with JP2 on 2-3, where that is the intended unpowered state.

This is a statement about the drawn circuit. It does not cover a welded contact, or a changeover contact bridging
both of its fixed contacts, which is not a normal state of this relay.

### 5.3 Every combination of K5, K6 and K7

From `hardware/amc21/relay_report_revE2.md` (generated). K1 released, antenna A selected; 1 = energized.

| JP2 | K5 | K6 | K7 | When | ANT A jack sees | Amplifier input sees | OUT 1 jack sees | Amplifier output 1 sees |
|---|---|---|---|---|---|---|---|---|
| off | 1 | 1 | 1 | normal operation | amplifier input | ANT A jack | amplifier output 1 | OUT 1 jack |
| off | 1 | 1 | 0 | overload trip, mute or undervoltage | open circuit | open circuit | amplifier output 1 | OUT 1 jack |
| off | 1 | 0 | 1 | transitional: K6 released first | amplifier input | ANT A jack | ground (direct) | open circuit |
| off | 1 | 0 | 0 | transitional: K6 and K7 released, K5 still held | open circuit | open circuit | ground (direct) | open circuit |
| off | 0 | 1 | 1 | transitional: K5 released first | open circuit | open circuit | amplifier output 1 | OUT 1 jack |
| off | 0 | 1 | 0 | transitional: K5 and K7 released, K6 still held | open circuit | open circuit | amplifier output 1 | OUT 1 jack |
| off | 0 | 0 | 1 | transitional: K7 still held after K5 and K6 release | open circuit | open circuit | ground (direct) | open circuit |
| off | 0 | 0 | 0 | power off | open circuit | open circuit | ground (direct) | open circuit |
| on | 1 | 1 | 1 | normal operation | amplifier input | ANT A jack | amplifier output 1 | OUT 1 jack |
| on | 1 | 1 | 0 | overload trip, mute or undervoltage | open circuit | open circuit | amplifier output 1 | OUT 1 jack |
| on | 1 | 0 | 1 | transitional: K6 released first | amplifier input | ANT A jack | open circuit | open circuit |
| on | 1 | 0 | 0 | transitional: K6 and K7 released, K5 still held | open circuit | open circuit | open circuit | open circuit |
| on | 0 | 1 | 1 | transitional: K5 released first | R55 51 ohm to ground | open circuit | amplifier output 1 | OUT 1 jack |
| on | 0 | 1 | 0 | transitional: K5 and K7 released, K6 still held | R55 51 ohm to ground | open circuit | amplifier output 1 | OUT 1 jack |
| on | 0 | 0 | 1 | transitional: K7 still held after K5 and K6 release | OUT 1 jack | open circuit | ANT A jack | open circuit |
| on | 0 | 0 | 0 | power off | OUT 1 jack | open circuit | ANT A jack | open circuit |

### 5.4 The power transitions, one by one

| Event | Order of events | What the antenna and the OUT 1 receiver see on the way |
| --- | --- | --- |
| Power-up from cold | K5 and K6 pull in as the rail passes their operate voltage (9 V at most, in either order, about 2 ms each). K7 is commanded about 6 ms after the rail passes 9.5 V | JP2 OFF: antenna open until K7 closes; the jack goes from ground to the amplifier output when K6 moves. JP2 ON: the antenna leaves the jack when K5 moves; if K5 moves first the jack sees an open line for a moment, if K6 moves first the antenna sees R55 for a moment |
| Power-down, plug pulled | The 470 uF reservoir holds the rail for about 3 ms, then it falls at roughly 1 V/ms. K7 is released at 9.4 V. K5 and K6 drop out later, each at its own voltage (anywhere below 9 V; the data sheet guarantees only that they have released by 1.2 V) | K7 opens first: antenna open. Then as above in reverse |
| Slow supply collapse | Same order, stretched. K5 and K6 can sit in different states for seconds | JP2 ON: either the antenna rests on R55 (51 ohm) with the jack on a dead amplifier, or the jack rests on an open line with the antenna open. JP2 OFF: antenna open throughout |
| Brownout to between the K7 lockout and the relays' drop-out | K7 out at 9.4 V, back at 9.8 V. K5 and K6 stay in | Antenna open during the dip. A latched trip stays latched (simulated to 8.5 V) |
| Rapid power cycling | Each off as power-down, each on as power-up except that K7 is commanded at once (C33 still charged) | Any order of K5, K6 and K7: covered by the sweep |
| Relay tolerances, bounce, coil suppression | K5 and K6 have plain diodes across their coils (slower release), K7 a diode and zener (faster) | Only the timing moves; no state is unsafe |

### 5.5 Transitional states that remain, and what they cost

- **JP2 ON only:** for the milliseconds (or, in a slow collapse, seconds) in which K5 has released and K6 has not,
  the antenna is terminated in R55 and the OUT 1 receiver is still on the amplifier output. No signal reaches that
  receiver; nothing is shorted.
- **JP2 ON only:** in the opposite order the OUT 1 receiver sees an open-ended 110 mm line and the antenna is open.
- **JP2 OFF:** when K6 releases, the OUT 1 jack is grounded. The receiver sees a short in place of a 50 ohm source.
- **K7 open (trip, mute, undervoltage, unpowered with JP2 OFF):** the antenna jack is an open circuit, so whatever
  feeds it sees a full reflection for as long as that lasts.
- K1 (antenna select) is a panel toggle. In mid-travel the selected antenna is open and the other is still on its
  50 ohm termination; the two are never joined.

### 5.6 Active antennas and bias tees

The antenna jack is never shorted to ground and never connected to a supply, in any state or transition. What an
active antenna (LZ1AQ AAA-1C, W6LVP) or its bias tee sees at this unit's input is one of: about 50 ohm (normal),
an open circuit (K7 open, or unpowered with JP2 OFF), 51 ohm (a transition with JP2 ON) or the OUT 1 receiver
(unpowered with JP2 ON).

Two things follow from the circuit and should be known:

- **The input is a DC path to ground in normal operation** (through the low-pass inductors and T1's primary, a few
  ohms; 95 ohm with the pad in; open with the high-pass filter in). A bias tee must therefore sit on the **antenna
  side** of this unit with its DC-blocked port towards it. That is how the LZ1AQ control box and the W6LVP power
  inserter are normally arranged, but I have not verified either product's schematic: **meter the plug that goes
  into ANT A for 0 V DC before connecting it** (operating instructions, step 1).
- **This unit puts no DC on the antenna jack** and cannot power an active antenna.

An active antenna's output stage looking into an open circuit while K7 is open is the same condition as a
disconnected receiver.

## 6. Component stress and input limits

E.1 stated 2 W continuous and 20 W transient. Neither had been shown part by part. This section replaces them.

### 6.1 Ratings used

| Part | Rating | Source and caveat |
| --- | --- | --- |
| BFQ19S (Q1, Q2, port followers) | VCEO 15 V, VCBO 20 V, **VEBO 3 V**, Ptot 1 W at 85 C soldering point. **IC 210 mA, IB 21 mA** in the Infineon data sheet of 2009-11; **IC 75 mA, IB 10 or 12 mA** in the 1996 and 2001 editions | Read from copies of the data sheets on 2026-12-15. The 2009 figures are used here; where the older ones would change a conclusion it is said. **Check the data sheet that comes with the parts bought** |
| 1N4148 (clamp, D20, D26, D27) | Average 150 to 200 mA; repetitive peak 450 to 500 mA; surge 4 A for 1 us, 1 A for 1 ms, 0.5 A for 1 s (NXP), 2 A for 1 us (Vishay); 500 mW; recovery 4 ns | NXP and Vishay data sheets; the lower figure of each pair is used |
| KEMET EC2-12NU (relays) | Contacts 2 A carry and switch, 60 W / 125 VA, 220 V DC / 250 V AC; 1000 V AC across open contacts; operate about 2 ms, release about 1 ms, both excluding bounce | KEMET data sheet. **The switching ratings are for DC and mains frequency; nothing is specified at RF** |
| Vishay PR01 (pad, antenna termination) | 1 W at 70 C | Pulse-load curves not read |
| 2N4401 (sinks) | IC 600 mA, VCEO 40 V | onsemi |
| Gas tubes | 90 V DC sparkover, taken as 72 to 108 V (20 % tolerance assumed) | Part's nominal rating; not re-read |
| T1 core, Fair-Rite 2873000202 | Core area **estimated at 27 mm2** from the catalogue dimensions (centre web 1.9 mm x 14.35 mm); material 73 saturates at roughly 0.4 T | Estimate, not a maker's figure. Core loss is not modelled |

### 6.2 How long the stress lasts

| Step | Time | Basis |
| --- | --- | --- |
| Detector: overload applied to comparator output low | 0.86 ms at +21 dBm, 0.45 ms at +22, 0.29 ms at +24, 0.22 ms at +30, 0.20 ms at +37 dBm | Simulated; set by R28 x C30 (0.47 ms) |
| Combiner and gate filter (R52, R53, C35) to Q5 off | 0.11 ms | Simulated |
| Coil current below 20 % (zener flyback) | 0.28 ms | Simulated, 0.7 H coil inductance **assumed** |
| Armature and contact opening | about 1 ms | KEMET: "approximately 1 millisecond", no tolerance given, bounce excluded |
| **Nominal total** | **1.6 ms at +30 dBm, 2.3 ms at +21 dBm** | |
| **Figure used for stress** | **up to 6 ms** | Allows 3 ms for the armature and 1 ms of arcing or bounce |

Until the contacts open, everything behind K7 carries the overload. After that the antenna jack is an open
circuit. The stress analysis therefore asks what each part sees for a few milliseconds, and separately what a
level just under the trip does for ever.

### 6.3 Simulated stress

Full amplifier netlist driven by a single carrier, 100 kHz to 28 MHz, every filter state, steady state after
twenty cycles; one run of 6 ms to see where the bias settles while K7 is still closed. Two ports fitted in most
runs to keep them short; Q2's current is higher with eight (third table). D28 fitted. **D26 and D27 fitted in the
first three tables and left out in the fourth** (section 2.3: they may have to stay out). These runs use the netlist
without the track model, which does not oscillate. Each cell is the largest value over the frequencies and filter
states run, with the case that gave it.

**Pad out, two ports fitted**

| Stress | +16 dBm | +20 dBm | +21 dBm | +24 dBm | +27 dBm | +30 dBm | +37 dBm |
|---|---|---|---|---|---|---|---|
| Clamp diode peak current, mA | 1.73 (28 MHz, none) | 40.8 (28 MHz, none) | 91.2 (0.1 MHz, AM+HPF) | 145 (28 MHz, none) | 277 (28 MHz, none) | 445 (28 MHz, AM) | 952 (28 MHz, AM) |
| Clamp string average current, mA | 0.456 (28 MHz, none) | 6.15 (28 MHz, none) | 16.3 (0.1 MHz, HPF) | 27 (28 MHz, none) | 54 (28 MHz, none) | 91.1 (28 MHz, AM+HPF) | 239 (28 MHz, AM+HPF) |
| Clamp node peak voltage, V | 2.06 (1.8 MHz, none) | 3.01 (1.8 MHz, none) | 4.07 (0.1 MHz, AM+HPF) | 3.9 (7 MHz, AM+HPF) | 4.37 (28 MHz, none) | 5.11 (0.1 MHz, AM+HPF) | 6.65 (0.1 MHz, AM+HPF) |
| T1 primary peak voltage, V | 1.93 (1.8 MHz, none) | 2.89 (28 MHz, none) | 3.31 (7 MHz, AM+HPF) | 3.83 (7 MHz, HPF) | 4.16 (7 MHz, HPF) | 4.46 (7 MHz, AM) | 5.87 (7 MHz, AM) |
| T1 peak flux density (estimated core area), mT | 0.911 (1.8 MHz, none) | 1.62 (1.8 MHz, none) | 23.4 (0.1 MHz, none) | 30.6 (0.1 MHz, none) | 38.4 (0.1 MHz, none) | 44.9 (0.1 MHz, none) | 71.3 (0.1 MHz, none) |
| Q1 collector current peak, mA | 23.5 (1.8 MHz, none) | 28.7 (28 MHz, none) | 32.5 (7 MHz, AM+HPF) | 51.1 (28 MHz, none) | 57.8 (7 MHz, none) | 81.6 (7 MHz, none) | 134 (7 MHz, none) |
| Q1 base current peak (forward), mA | 0.794 (28 MHz, none) | 1.27 (28 MHz, none) | 3.13 (7 MHz, AM+HPF) | 19 (7 MHz, AM+HPF) | 34.1 (7 MHz, HPF) | 45.2 (7 MHz, HPF) | 92.2 (1.8 MHz, AM) |
| Q1 base current peak (reverse: charge swept out after saturation), mA | 0.549 (28 MHz, none) | 0.924 (28 MHz, none) | 2.23 (7 MHz, AM+HPF) | 20.1 (28 MHz, none) | 26.6 (7 MHz, none) | 40.2 (7 MHz, none) | 45.7 (7 MHz, none) |
| Q1 reverse base-emitter voltage, V | 0 (1.8 MHz, none) | 0 (1.8 MHz, none) | 0.436 (7 MHz, AM+HPF) | 0.695 (7 MHz, HPF) | 0.741 (1.8 MHz, HPF) | 0.765 (1.8 MHz, HPF) | 0.804 (1.8 MHz, HPF) |
| Q2 collector current peak, mA | 65.8 (28 MHz, none) | 77 (28 MHz, none) | 79 (28 MHz, none) | 82 (28 MHz, none) | 85.4 (28 MHz, none) | 97.6 (28 MHz, none) | 169 (7 MHz, none) |
| Q2 base current peak (forward), mA | 1.2 (28 MHz, none) | 4.06 (28 MHz, none) | 4.41 (28 MHz, none) | 4.53 (28 MHz, none) | 10.1 (28 MHz, none) | 15.5 (28 MHz, AM) | 22 (28 MHz, HPF) |
| Q2 base current peak (reverse), mA | 0.501 (28 MHz, none) | 1.52 (28 MHz, none) | 2.21 (28 MHz, AM+HPF) | 14.5 (28 MHz, none) | 18.2 (7 MHz, none) | 23.2 (7 MHz, none) | 34.5 (7 MHz, none) |
| Q2 reverse base-emitter voltage, V | 0 (1.8 MHz, none) | 0.429 (1.8 MHz, none) | 0.549 (7 MHz, AM+HPF) | 0.69 (7 MHz, HPF) | 0.734 (1.8 MHz, HPF) | 0.755 (1.8 MHz, HPF) | 0.79 (1.8 MHz, HPF) |
| Port follower collector current peak, mA | 73.6 (28 MHz, none) | 95 (28 MHz, none) | 99.9 (28 MHz, none) | 105 (28 MHz, none) | 109 (7 MHz, none) | 109 (7 MHz, HPF) | 115 (7 MHz, AM) |
| Port follower base current peak (forward), mA | 2.33 (28 MHz, none) | 3.8 (28 MHz, none) | 3.87 (28 MHz, none) | 3.72 (28 MHz, none) | 5.54 (28 MHz, none) | 10.3 (28 MHz, none) | 17.8 (28 MHz, none) |
| Port follower base current peak (reverse), mA | 1.46 (28 MHz, none) | 2.42 (28 MHz, none) | 2.43 (28 MHz, AM+HPF) | 11.2 (28 MHz, none) | 17.3 (7 MHz, none) | 17.4 (7 MHz, AM) | 25.3 (1.8 MHz, none) |
| Port follower reverse base-emitter voltage, V | 0 (1.8 MHz, none) | 0.345 (28 MHz, none) | 0.714 (0.1 MHz, none) | 1.04 (0.1 MHz, none) | 1.5 (0.1 MHz, none) | 2.3 (0.1 MHz, none) | 5.78 (0.1 MHz, none) |
| Port follower collector-emitter voltage peak, V | 9.39 (1.8 MHz, none) | 9.36 (7 MHz, none) | 9.39 (1.8 MHz, AM+HPF) | 9.36 (7 MHz, AM+HPF) | 9.36 (7 MHz, AM+HPF) | 9.37 (7 MHz, AM+HPF) | 9.38 (1 MHz, AM+HPF) |
| Q3 (sink) collector current peak, mA | 62.4 (28 MHz, none) | 71.4 (28 MHz, none) | 72.8 (28 MHz, none) | 71.8 (28 MHz, none) | 78 (28 MHz, none) | 83.6 (28 MHz, AM+HPF) | 146 (7 MHz, none) |
| D26 peak current, mA | 0.0179 (28 MHz, none) | 0.269 (28 MHz, none) | 0.612 (7 MHz, AM+HPF) | 13 (7 MHz, HPF) | 26.6 (7 MHz, AM+HPF) | 35.6 (7 MHz, AM) | 64.6 (7 MHz, HPF) |
| D27 peak current, mA | 0.15 (28 MHz, none) | 0.895 (28 MHz, none) | 1.06 (7 MHz, AM+HPF) | 11.8 (7 MHz, HPF) | 24.2 (7 MHz, AM+HPF) | 32.1 (7 MHz, AM) | 55.5 (7 MHz, HPF) |
| Largest filter inductor peak current, mA | 42 (28 MHz, none) | 65.9 (28 MHz, none) | 157 (1.8 MHz, AM+HPF) | 217 (1.8 MHz, AM+HPF) | 285 (1.8 MHz, AM+HPF) | 343 (1.8 MHz, AM+HPF) | 476 (1.8 MHz, AM+HPF) |

Runs behind this table: 97.

**Pad in, two ports fitted**

| Stress | +30 dBm | +37 dBm | +40 dBm |
|---|---|---|---|
| Clamp diode peak current, mA | 73 (0.1 MHz, AM+HPF) | 302 (28 MHz, AM+HPF) | 444 (28 MHz, none) |
| Clamp string average current, mA | 11.7 (0.1 MHz, AM+HPF) | 55 (28 MHz, AM+HPF) | 90.2 (28 MHz, AM+HPF) |
| Clamp node peak voltage, V | 3.94 (0.1 MHz, AM+HPF) | 4.7 (0.1 MHz, AM+HPF) | 5.1 (0.1 MHz, AM+HPF) |
| T1 primary peak voltage, V | 2.94 (7 MHz, AM+HPF) | 4.08 (7 MHz, AM+HPF) | 4.32 (7 MHz, AM+HPF) |
| T1 peak flux density (estimated core area), mT | 21.3 (0.1 MHz, none) | 38.2 (0.1 MHz, none) | 44.7 (0.1 MHz, none) |
| Q1 collector current peak, mA | 28.7 (7 MHz, AM+HPF) | 58.8 (7 MHz, none) | 83.3 (7 MHz, none) |
| Q1 base current peak (forward), mA | 1.25 (28 MHz, none) | 30.6 (7 MHz, AM+HPF) | 38.3 (7 MHz, AM+HPF) |
| Q1 base current peak (reverse: charge swept out after saturation), mA | 0.94 (28 MHz, AM+HPF) | 27.6 (7 MHz, none) | 40.4 (7 MHz, none) |
| Q1 reverse base-emitter voltage, V | 0 (0.1 MHz, none) | 0.729 (7 MHz, AM+HPF) | 0.749 (7 MHz, AM+HPF) |
| Q2 collector current peak, mA | 76.8 (28 MHz, none) | 85.8 (28 MHz, AM+HPF) | 95.2 (28 MHz, none) |
| Q2 base current peak (forward), mA | 4.08 (28 MHz, none) | 10.3 (28 MHz, none) | 15.3 (28 MHz, none) |
| Q2 base current peak (reverse), mA | 1.58 (28 MHz, AM+HPF) | 17.3 (28 MHz, none) | 20.2 (7 MHz, none) |
| Q2 reverse base-emitter voltage, V | 0.485 (7 MHz, AM+HPF) | 0.722 (7 MHz, AM+HPF) | 0.741 (7 MHz, AM+HPF) |
| Port follower collector current peak, mA | 94.5 (28 MHz, none) | 112 (7 MHz, none) | 112 (7 MHz, none) |
| Port follower base current peak (forward), mA | 3.63 (28 MHz, AM+HPF) | 5.28 (28 MHz, none) | 9.94 (28 MHz, none) |
| Port follower base current peak (reverse), mA | 2.45 (28 MHz, AM+HPF) | 19.6 (7 MHz, none) | 21 (7 MHz, none) |
| Port follower reverse base-emitter voltage, V | 0.464 (0.1 MHz, none) | 1.48 (0.1 MHz, none) | 2.27 (0.1 MHz, none) |
| Port follower collector-emitter voltage peak, V | 9.36 (7 MHz, AM+HPF) | 9.36 (7 MHz, AM+HPF) | 9.37 (7 MHz, AM+HPF) |
| Q3 (sink) collector current peak, mA | 71.3 (28 MHz, none) | 79.2 (28 MHz, AM+HPF) | 83.5 (28 MHz, AM+HPF) |
| D26 peak current, mA | 0.396 (28 MHz, AM+HPF) | 26.2 (7 MHz, AM+HPF) | 34.5 (7 MHz, AM+HPF) |
| D27 peak current, mA | 0.897 (28 MHz, none) | 23.8 (7 MHz, AM+HPF) | 31.2 (7 MHz, AM+HPF) |
| Largest filter inductor peak current, mA | 65.3 (28 MHz, none) | 136 (7 MHz, AM+HPF) | 152 (7 MHz, AM+HPF) |

Runs behind this table: 18.

**All eight ports fitted, pad and filters out (1.8, 7 and 28 MHz)**

| Stress | +16 dBm | +20 dBm | +24 dBm | +27 dBm | +30 dBm |
|---|---|---|---|---|---|
| Clamp diode peak current, mA | 1.72 (28 MHz, none, 8 ports) | 41.2 (28 MHz, none, 8 ports) | 146 (28 MHz, none, 8 ports) | 287 (28 MHz, none, 8 ports) | 452 (28 MHz, none, 8 ports) |
| Clamp string average current, mA | 0.456 (28 MHz, none, 8 ports) | 6.19 (28 MHz, none, 8 ports) | 27.4 (28 MHz, none, 8 ports) | 53.7 (28 MHz, none, 8 ports) | 88.3 (28 MHz, none, 8 ports) |
| Clamp node peak voltage, V | 2.06 (1.8 MHz, none, 8 ports) | 3.01 (1.8 MHz, none, 8 ports) | 3.83 (1.8 MHz, none, 8 ports) | 4.4 (28 MHz, none, 8 ports) | 5.02 (28 MHz, none, 8 ports) |
| T1 primary peak voltage, V | 1.93 (1.8 MHz, none, 8 ports) | 2.89 (28 MHz, none, 8 ports) | 3.53 (28 MHz, none, 8 ports) | 3.63 (1.8 MHz, none, 8 ports) | 4.1 (7 MHz, none, 8 ports) |
| T1 peak flux density (estimated core area), mT | 0.913 (1.8 MHz, none, 8 ports) | 1.61 (1.8 MHz, none, 8 ports) | 5.18 (1.8 MHz, none, 8 ports) | 6.83 (1.8 MHz, none, 8 ports) | 8.25 (1.8 MHz, none, 8 ports) |
| Q1 collector current peak, mA | 23.6 (1.8 MHz, none, 8 ports) | 28.7 (28 MHz, none, 8 ports) | 49.6 (28 MHz, none, 8 ports) | 57.5 (7 MHz, none, 8 ports) | 79.9 (7 MHz, none, 8 ports) |
| Q1 base current peak (forward), mA | 0.795 (28 MHz, none, 8 ports) | 1.58 (28 MHz, none, 8 ports) | 9.01 (28 MHz, none, 8 ports) | 19.1 (1.8 MHz, none, 8 ports) | 30.7 (1.8 MHz, none, 8 ports) |
| Q1 base current peak (reverse: charge swept out after saturation), mA | 0.553 (28 MHz, none, 8 ports) | 1.1 (28 MHz, none, 8 ports) | 18.7 (28 MHz, none, 8 ports) | 31 (7 MHz, none, 8 ports) | 39.9 (7 MHz, none, 8 ports) |
| Q1 reverse base-emitter voltage, V | 0 (1.8 MHz, none, 8 ports) | 0 (1.8 MHz, none, 8 ports) | 0.633 (28 MHz, none, 8 ports) | 0.683 (28 MHz, none, 8 ports) | 0.73 (7 MHz, none, 8 ports) |
| Q2 collector current peak, mA | 78.9 (28 MHz, none, 8 ports) | 102 (28 MHz, none, 8 ports) | 112 (28 MHz, none, 8 ports) | 143 (28 MHz, none, 8 ports) | 160 (28 MHz, none, 8 ports) |
| Q2 base current peak (forward), mA | 1.67 (28 MHz, none, 8 ports) | 4.07 (28 MHz, none, 8 ports) | 7.06 (28 MHz, none, 8 ports) | 18.1 (28 MHz, none, 8 ports) | 24.7 (28 MHz, none, 8 ports) |
| Q2 base current peak (reverse), mA | 1.01 (28 MHz, none, 8 ports) | 2.27 (28 MHz, none, 8 ports) | 12.1 (28 MHz, none, 8 ports) | 16.8 (28 MHz, none, 8 ports) | 17.6 (7 MHz, none, 8 ports) |
| Q2 reverse base-emitter voltage, V | 0 (1.8 MHz, none, 8 ports) | 0.583 (28 MHz, none, 8 ports) | 0.668 (28 MHz, none, 8 ports) | 0.705 (28 MHz, none, 8 ports) | 0.727 (7 MHz, none, 8 ports) |
| Port follower collector current peak, mA | 72.9 (28 MHz, none, 8 ports) | 94.1 (28 MHz, none, 8 ports) | 102 (28 MHz, none, 8 ports) | 101 (28 MHz, none, 8 ports) | 108 (28 MHz, none, 8 ports) |
| Port follower base current peak (forward), mA | 2.23 (28 MHz, none, 8 ports) | 3.36 (28 MHz, none, 8 ports) | 3.05 (28 MHz, none, 8 ports) | 5.83 (28 MHz, none, 8 ports) | 9.56 (28 MHz, none, 8 ports) |
| Port follower base current peak (reverse), mA | 0.796 (28 MHz, none, 8 ports) | 1.01 (28 MHz, none, 8 ports) | 7.15 (28 MHz, none, 8 ports) | 8.19 (28 MHz, none, 8 ports) | 8.17 (28 MHz, none, 8 ports) |
| Port follower reverse base-emitter voltage, V | 0 (1.8 MHz, none, 8 ports) | 0 (1.8 MHz, none, 8 ports) | 0 (1.8 MHz, none, 8 ports) | 0.149 (28 MHz, none, 8 ports) | 0.454 (28 MHz, none, 8 ports) |
| Port follower collector-emitter voltage peak, V | 9.33 (1.8 MHz, none, 8 ports) | 9.3 (7 MHz, none, 8 ports) | 9.25 (7 MHz, none, 8 ports) | 9.23 (7 MHz, none, 8 ports) | 9.22 (7 MHz, none, 8 ports) |
| Q3 (sink) collector current peak, mA | 61.6 (28 MHz, none, 8 ports) | 70.3 (28 MHz, none, 8 ports) | 73.6 (28 MHz, none, 8 ports) | 83 (28 MHz, none, 8 ports) | 86.2 (28 MHz, none, 8 ports) |
| D26 peak current, mA | 0.0469 (28 MHz, none, 8 ports) | 0.614 (28 MHz, none, 8 ports) | 11.7 (28 MHz, none, 8 ports) | 23.7 (28 MHz, none, 8 ports) | 34.1 (28 MHz, none, 8 ports) |
| D27 peak current, mA | 0.343 (28 MHz, none, 8 ports) | 3.2 (28 MHz, none, 8 ports) | 15.9 (28 MHz, none, 8 ports) | 26.6 (28 MHz, none, 8 ports) | 35.5 (28 MHz, none, 8 ports) |
| Largest filter inductor peak current, mA | 42.1 (28 MHz, none, 8 ports) | 65.9 (28 MHz, none, 8 ports) | 95.5 (28 MHz, none, 8 ports) | 111 (1.8 MHz, none, 8 ports) | 139 (1.8 MHz, none, 8 ports) |

Runs behind this table: 15.

In no run does the average dissipation of Q1, Q2 or a port follower exceed its no-signal value (89, 291 and 203 mW):
overdrive is a matter of peak current and reverse voltage, not of heat.

**With D26 and D27 left out** (pad out, two ports; one eight-port run at +24 and +30 dBm):

| Stress, D26 and D27 not fitted | +21 dBm | +24 dBm | +27 dBm | +30 dBm |
| --- | --- | --- | --- | --- |
| Q1 reverse base-emitter voltage, V | 0.41 | 2.52 | 4.39 | 5.91 |
| Q2 reverse base-emitter voltage, V | 0.72 | 1.57 | 2.78 | 4.66 |
| Port follower reverse base-emitter voltage, V | 0.71 | 1.04 | 1.23 | 1.42 |
| Q1 base current peak, forward / reverse, mA | 3 / 2 | 19 / 21 | 33 / 31 | 43 / 47 |
| Q2 base current peak, forward / reverse, mA | 4 / 2 | 7 / 15 | 8 / 15 | 9 / 28 |
| Q1 / Q2 collector current peak, mA | 32 / 79 | 51 / 85 | 61 / 83 | 77 / 122 |
| Port follower collector current peak, mA | 100 | 105 | 109 | 112 |

Runs behind this table: 50 (0.1, 1.8, 7 and 28 MHz; filters out, HPF in, both in).

Reading these against the ratings, with D26 and D27 fitted:

| Stress (rating) | +20 dBm | +21 dBm | +24 dBm | +27 dBm | +30 dBm | +37 dBm |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 base current, larger of the two directions (21 mA) | 1.6 mA: inside | 3.1 mA: inside | 20.1 mA: inside | 34.1 mA: **1.6 x the rating** | 45.2 mA: **2.2 x the rating** | 92.2 mA: **4.4 x the rating** |
| Q2 and port follower base current, either direction (21 mA) | 4.1 mA: inside | 4.4 mA: inside | 14.5 mA: inside | 18.2 mA: inside | 24.7 mA: **1.2 x the rating** | 34.5 mA: **1.6 x the rating** |
| Q2 collector current (210 mA), eight ports where run | 102 mA: inside | 79 mA: inside | 112 mA: inside | 143 mA: inside | 160 mA: inside | 169 mA: inside |
| Port follower collector current (210 mA) | 95 mA: inside | 100 mA: inside | 105 mA: inside | 109 mA: inside | 109 mA: inside | 115 mA: inside |
| Port follower reverse base-emitter voltage (3 V) | 0.34 V: inside | 0.71 V: inside | 1.04 V: inside | 1.50 V: inside | 2.30 V: inside | 5.78 V: **1.9 x the rating** |
| Q1 and Q2 reverse base-emitter voltage (3 V), with D26 and D27 | 0.58 V: inside | 0.55 V: inside | 0.69 V: inside | 0.74 V: inside | 0.76 V: inside | 0.80 V: inside |
| Clamp diode repetitive peak (450 mA) | 41 mA: inside | 91 mA: inside | 146 mA: inside | 287 mA: inside | 452 mA: **1.0 x the rating** | 952 mA: **2.1 x the rating** |
| Clamp diode average (150 mA) | 6 mA: inside | 16 mA: inside | 27 mA: inside | 54 mA: inside | 91 mA: inside | 239 mA: **1.6 x the rating** |

Pad out; worst over every frequency and filter state run at that level. The clamp figures at +37 dBm last only until K7 opens; against the surge ratings (1 A for 1 ms) the peak is inside, against the repetitive rating it is not. Q2's collector current was run with eight ports at +20, +24, +27 and +30 dBm only; the +21 and +37 dBm entries are two-port runs, which understate it (compare +20 with +21 dBm).

And with D26 and D27 left out:

| Stress (rating), D26 and D27 not fitted | +21 dBm | +24 dBm | +27 dBm | +30 dBm |
| --- | --- | --- | --- | --- |
| Q1 reverse base-emitter voltage (3 V) | 0.41 V: inside | 2.52 V: inside | 4.39 V: **1.5 x the rating** | 5.91 V: **2.0 x the rating** |
| Q2 reverse base-emitter voltage (3 V) | 0.72 V: inside | 1.57 V: inside | 2.78 V: inside | 4.66 V: **1.6 x the rating** |
| Q1 base current, either direction (21 mA) | 3.2 mA: inside | 20.9 mA: inside | 32.8 mA: **1.6 x the rating** | 46.9 mA: **2.2 x the rating** |
| Q2 and port follower base current, either direction (21 mA) | 4.1 mA: inside | 14.8 mA: inside | 17.2 mA: inside | 27.8 mA: **1.3 x the rating** |
| Port follower reverse base-emitter voltage (3 V) | 0.71 V: inside | 1.04 V: inside | 1.23 V: inside | 1.42 V: inside |

Two cautions on the table without the diodes. At +24 dBm both of Q1's figures sit at the edge of their ratings
(2.5 V of 3 V; 20.9 mA of 21 mA), in a simulation whose transistor model is approximate: read "+24 dBm" as "at the
rating", not as margin. And the transistor model has no base-emitter breakdown in it, so above 3 V the table shows
the reverse voltage the junction is asked to stand, not what a real junction does there (it avalanches, and
repeated avalanche degrades gain and noise). That is why no target above +24 dBm is given for a unit without D26
and D27.

**Where the bias goes while K7 is still closed.** The coupling capacitors recharge within milliseconds under a
clipped signal. After 6 ms at 200 kHz: at +30 dBm the picture is the same as in the first cycles (port follower
reverse base-emitter voltage 2.4 V). At +37 dBm the port follower is almost cut off and its reverse
base-emitter voltage reaches **11.0 V**, far beyond the 3 V rating. This, with Q1's base current, is why
nothing above +30 dBm is claimed.

### 6.4 The clamp

| Level, pad out, into 50 ohm | Peak, 7 MHz, mA | Average per string, 7 MHz, mA | Clamp node peak, V | Per diode, mW | Peak at 28 MHz, 6 ns / 20 ns model, mA | Average at 28 MHz, mA |
| --- | --- | --- | --- | --- | --- | --- |
| +21 dBm | 30 | 5 | 3.16 | 3 | 35 / 62 | 5 / 8 |
| +24 dBm | 73 | 15 | 3.77 | 12 | not run | not run |
| +30 dBm | 246 | 70 | 4.61 | 65 | 247 / 353 | 73 / 89 |
| +33 dBm | 393 | 118 | 5.13 | 122 | 394 / 512 | 121 / 140 |
| +37 dBm | 691 | 214 | 6.08 | 257 | 691 / 815 | 218 / 239 |
| +40 dBm | 1025 | 321 | 7.10 | 438 | 1025 / 1145 | 325 / 347 |

Ratings: average 150 mA, repetitive peak 450 mA, surge 1 A for 1 ms. Simulated with the front end alone (50 ohm standing for everything after the clamp); the full-amplifier runs of section 6.3 agree.

The 1N4148 model's transit time sets its reverse recovery. 20 ns is the generic library value; 6 ns reproduces the
4 ns recovery in the data sheets. The two bracket the behaviour at 28 MHz: the peak current is 1.0 to 1.4 times
its low-frequency value (E.1's document said "about double"; that was wrong) and the trip level at 28 MHz is +21
to +22.5 dBm.

### 6.5 Other parts in the path

| Part | Stress | Assessment |
| --- | --- | --- |
| Pad resistors, pad in | At +30 dBm (just under the pad-in trip): 0.27 W in the worst resistor (R18), 0.52 W in the input pair. At +37 dBm for the 6 ms before K7 opens: 1.3 W in R18 | 27 % of rating continuously. The 6 ms case is 8 mJ in a 1 W film resistor: no concern, though the pulse curves were not read |
| Unused-antenna termination R14 with R38 | The whole of whatever arrives at the unselected jack, **with no detection and no disconnection** | Two 1 W parts: +30 dBm (1 W) is 50 % of rating. +33 dBm is 100 %: no margin |
| D26, D27 | Peak 36 mA at +30 dBm, 65 mA at +37 dBm | Small against 450 mA |
| T1 | Primary peak 4.5 V at +30 dBm. Flux density at 100 kHz: 45 mT at +30 dBm, 71 mT at +37 dBm; at 40 kHz and +30 dBm, 93 mT | Well under saturation inside the band **on the estimated core area**. Below roughly 10 kHz the clamp voltage is enough to saturate the core; the primary then looks like a short and nothing is harmed. Core loss and distortion at the low end are not modelled |
| Filter inductors | Largest peak current 343 mA at +30 dBm (1.8 MHz, both filters in: the series arms near resonance) | T50-1 toroids with AWG 26 to 28 wire: under 15 mT (calculated). The 0.22 and 0.27 uH low-pass chokes carry up to 167 mA peak; their rated current was not read |
| Relay contacts | Carry at most the source's short-circuit current: 0.28 A rms at +30 dBm, 0.9 A rms at +40 dBm. K7 opens under load: at +30 dBm it breaks about 0.2 A rms and then stands off 20 V peak | Inside the 2 A and 125 VA ratings, with two contacts in series. **RF switching is outside the data sheet** |
| Board conductors | 0.4 mm, 70 um copper: 0.2 A rms at +30 dBm | No concern |
| Gas tubes | With K7 open the jack is an open circuit and the voltage doubles: 20 V peak at +30 dBm, 63 V at +40 dBm, 89 V at +43 dBm | Below the lowest sparkover (72 V) up to +40 dBm. Above that the tube may strike and then conducts for as long as the signal lasts, which it is not rated for |
| Detector input | The sense node is held under 0.6 V by D20 and R27; R28 (10 k) feeds the comparator | No stress |
| Q5, K7 coil | 28 V peak at the drain at release | 2N7000 is rated 60 V |

### 6.6 The seven levels

At the selected antenna jack, 50 ohm source, single carrier. "Pad in" adds 10 dB to every amplifier-side figure.

| | Level | Pad out | Pad in | Basis |
| --- | --- | --- | --- | --- |
| 1 | **Maximum linear operating input** (single carrier: compression under 0.1 dB) | +14 dBm for a single carrier; two tones: third-order products -68 dBc at +5 dBm per tone, -41 dBc at +10 dBm per tone | +24 dBm for a single carrier; two tones: -71 dBc at +14 dBm per tone | Simulated. With several strong signals the two-tone figures are the ones that matter: keep the total under about +8 dBm, pad out |
| 2 | **Amplifier compression threshold** (1 dB) | +18.0 dBm | about +28 dBm (10 dB above the pad-out figure; the pad-in sweep stops below it) | Simulated. Set by the driver's negative swing |
| 3 | **Clamp conduction threshold** (1 mA peak) | about +17 dBm | about +27 dBm | Simulated |
| 4 | **Detector trip threshold** | +20.5 to +21 dBm, 100 kHz to 7 MHz; +21 to +22.5 dBm at 28 MHz | +30.5 to +31 dBm; +31 to +32.5 dBm at 28 MHz | Simulated. A comparator offset of 9 mV moves it by about 0.5 dB |
| 5 | **Maximum continuous survivable input** | **+24 dBm (0.25 W) consistent with every rating in simulation; +30 dBm (1 W) engineering target. With D26 and D27 not fitted: +24 dBm and no higher target, because at +30 dBm Q1 and Q2 see 5.9 V and 4.7 V of reverse base-emitter voltage against a 3 V rating** | +34 dBm and +40 dBm for the milliseconds before the trip; after it the antenna is open | Above the trip level the unit disconnects, so "continuous" means surviving the first few milliseconds (row 6) and then standing open-circuited, which costs nothing up to +40 dBm. At +24 dBm Q1's base current is 20 mA against its 21 mA rating: the margin there is small. Just below the trip nothing disconnects: see the note |
| 6 | **Maximum transient survivable input** against duration | Any duration, from microseconds to the disconnect time (6 ms) and beyond: +24 dBm within ratings, +30 dBm target. **No higher level is claimed for any duration**, however short: the limiting stresses are peak currents and voltages, not heating, so a shorter pulse does not earn a higher level | +34 dBm within ratings in simulation, +40 dBm target, for the 6 ms before K7 opens | Sections 6.3 and 6.4 |
| 7 | **Maximum safe input while unpowered** | JP2 OFF: ANT A is open-circuited: +40 dBm (10 W) before the gas tube can strike. ANT B is on its termination: +30 dBm. **JP2 ON: the limit is the OUT 1 receiver's own input rating; this unit adds no protection** | the same (the pad is not in the unpowered path) | Voltage arithmetic; engineering target |

**Unused antenna jack, powered or not: +30 dBm (1 W) continuous.** It is not monitored.

**With MUTE asserted before the signal arrives** (a sequenced transmitter nearby): the antenna is already
disconnected, and the limit is row 7's +40 dBm. About 59 dB at 7 MHz and 47 dB at 30 MHz of
isolation to the amplifier input is expected through the two open contacts (assumed 1 pF each; board coupling
round the relay is not modelled).

Note on row 5, just below the trip. Between about +16 and +20.5 dBm the amplifier is clipping and nothing
disconnects. In simulation every stress stays inside its rating there (Q2 peaks 102 mA with eight ports
against 210 mA; port follower 95 mA). Against the older 75 mA collector-current figure the port followers'
peaks pass it at about +17 dBm and Q2's at about +16 dBm with eight ports fitted. Average dissipation falls, not rises, in clipping.

**All of rows 5 to 7 are engineering targets that need physical validation.** None has been tested. They rest on a
transistor model that is approximate, a diode model that is generic and a coil inductance and armature time that
are assumed. What is not claimed: any figure for a failed protection circuit; any rating as a transmit/receive
switch; any level above +30 dBm with the pad out, where the simulation shows Q1's base current at several times
its rating and the port followers' base-emitter junctions reverse-biased beyond 3 V until K7 opens. Even +30 dBm
puts Q1's base current at about twice its rating for those milliseconds, which is why it is a target and not a rating.

### 6.7 Source mismatch

The levels above are available power from 50 ohm. An antenna system is not 50 ohm, and a reactive source can put
up to twice the voltage on the clamp for the same forward power. Treat a badly matched source as up to 6 dB
"hotter" than its forward power suggests. Loads **after** the clamp (a filter in its stopband) were also run: an
open, capacitive or inductive load raises the sense voltage and trips earlier; a short after the clamp (the AM
reject filter's shunt arm at its resonance) removes the voltage from the clamp, so there is no trip, but then
nothing reaches the amplifier either and the source simply drives the filter (inductor currents in section 6.5).

## 7. Transmitter mute timing

MUTE is a contact closure to ground on the rear phono jack (J10). It is not a transmit/receive switch: it
disconnects this unit's antenna input so that a transmitter elsewhere in the station does not drive the trip
circuit. The transmitter must have its own antenna switching.

### 7.1 From the mute edge to open contacts

| Step | Time | Basis |
| --- | --- | --- |
| Input filter: C34, R41, C33, D19 pulling GATE under the comparator threshold | 0.15 to 0.24 ms | Simulated; rail 11.4 to 12.6 V, closure resistance 1 ohm and 1 k |
| Comparator, R52, R53 and C35 to Q5 turning off | to 0.34 ms from the edge | Simulated; Q5 threshold 0.8 to 3.0 V (the 2N7000's full range) |
| Coil current to 50 %; to 10 % | 0.38 to 0.50 ms; 0.55 to 0.67 ms from the edge | Simulated; zener flyback; 0.7 H **assumed**. Without the zener: 1.6 ms |
| Armature release | about 1 ms more | KEMET data sheet, "approximately", bounce excluded |
| Contact bounce | not specified for an opening contact; allow 1 ms | Assumption |
| **Nominal total** | **about 1.7 ms** | |
| **Conservative bound** | **5 ms** | 0.7 ms electrical, 3 ms armature, 1 ms bounce, rounded up |

Supply voltage across the regulator's tolerance moves the electrical part by less than 0.05 ms.

### 7.2 From mute released to connected

| Step | Time | Basis |
| --- | --- | --- |
| C33 recharging through R46 until GATE crosses the threshold, Q5 on | 6.9 to 7.1 ms | Simulated |
| Coil current to 75 % (the must-operate level) | 7.9 to 8.0 ms from the edge | Simulated |
| Armature operate | about 2 ms more | KEMET |
| Bounce on closing | a millisecond or two | Typical; not specified |
| **Total** | **about 10 to 13 ms** | |

### 7.3 Recommendation, subject to measurement

- **Pre-key delay: assert MUTE at least 20 ms before RF.** That is four times the conservative bound. Most
  sequencers offer 20 to 50 ms steps; use the longer if there is a choice.
- **Un-key: hold MUTE until the RF has gone, then release it.** Release it at least 10 ms after the transmitter's
  output has fallen to nothing (after any amplifier relay has dropped). This unit adds about 10 ms of its own
  before it reconnects, which is margin, not the guarantee.
- If MUTE is released while RF is still present, the overload trip takes over (and in LATCH it stays off until
  RESET). It is a backstop; do not rely on it as the sequencing.
- **Measure it** before trusting it: commissioning steps 2.19 and 2.20 give the longest disconnect time and the
  shortest reconnect time of twenty operations of the actual unit, and step 5 of stage 7 repeats them with the
  actual sequencer.

## 8. Power-off bypass

K6 is still a true changeover at the OUT 1 jack: the jack goes to the port 1 amplifier (energized) or to the
bypass line (released), never both.

| Question | Answer | Basis |
| --- | --- | --- |
| Is the unpowered port 1 amplifier disconnected from the bypass path? | Yes: its output is on K6's open contact | Netlist analysis: amplifier output 1 is never joined to the bypass line in any pole state |
| Does JP2 on 2-3 disable the bypass? | Yes. The antenna path ends open at JP2 pin 1; the line and the OUT 1 jack are tied to ground at JP2 | Netlist analysis; commissioning 2.17, 3.7a |
| With the bypass off, how much antenna signal reaches OUT 1 through the contacts? | Lumped model: -102 dB at 7 MHz, -77 dB at 30 MHz | 0.5 pF across the jumper **assumed**; real coupling round the board will be larger. Expect better than 60 dB; measure it |
| Can a brownout enable an unsafe bypass? | No. With JP2 off there is no bypass at any voltage. With JP2 on, K7 opens at 9.4 V, before K5 or K6 can drop out, and every combination of K5 and K6 after that is one of the states in section 5.3 | Netlist analysis; lockout thresholds simulated |
| Does an enabled bypass disturb powered operation? | Powered leakage from the antenna jack to the OUT 1 jack round the amplifier: -87 dB at 30 MHz (model). The line is terminated in R55, not left as a stub | Lumped model, 1 pF per open contact assumed |
| Bypass path itself, JP2 on 1-2, unpowered | Loss under 0.08 dB and return loss better than 18 dB to 30 MHz for an assumed line impedance of 90 to 150 ohm | Lumped model; line impedance assumed |

**With JP2 on 1-2 and the power off, the antenna is connected straight to the OUT 1 receiver. There is no clamp,
no detector, no disconnect and no MUTE in that state: none of them works without power.** The gas tube on the
jack is all that remains. This is stated on the silkscreen value (`BYPASS 1-2 ON / 2-3 OFF`), in the panel wiring
drawing, in the commissioning manual (steps 2.17, 2.18, 3.7, 3.7a) and in the operating instructions.

## 9. Performance against the targets (simulated)

Every figure below was re-run on the E.2 netlist (`sim/amc21/reve2.py`); none is carried over. The E.1 column is
from `results_e1_*.json`. The E.2 circuit differs electrically from E.1 in normal operation only by K7's second
contact in the signal path and by D28.

| Parameter | Target | E.1 (simulated) | E.2 (simulated) | Margin or note |
| --- | --- | --- | --- | --- |
| Outputs | 8 buffered | 8 | 8 |  |
| Gain at 1 / 7 / 30 MHz, dB | about -1 | -0.83 / -0.84 / -0.94 | -0.84 / -0.84 / -0.95 | 100 kHz: -0.86 dB |
| Flatness, 1 to 30 MHz, dB | within 0.5 (+/-0.5) | 0.10 | 0.10 | 0.17 worst of 200 tolerance runs |
| Input return loss, 0.1 to 30 MHz, pad and filters out, dB | 15 (E.1 target) | 17.5 | 17.7 | 14.8 worst with tolerances; **15 to 16 with track parasitics** (section 2.4) |
| Input return loss, pad in, dB |  | 34.3 | 35.6 |  |
| Input return loss 3.5 to 30 MHz with HPF / AM reject / both, dB |  | 15.7 / 14.0 / 13.3 | 15.8 / 14.0 / 13.3 | below 15 dB with the AM reject filter in |
| Output return loss, dB | 15 (E.1 target) | 35 | 35 |  |
| Pad attenuation, dB | 10 | 10.11 | 10.11 | 9.79 to 10.41 with 5 % resistors |
| Noise figure, 0.1 to 28 MHz, dB | 12 or less | 10.5 to 10.6 | 10.5 to 10.6 | pad in: 20.7 |
| Isolation, adjacent outputs, dB | 40 or more, **measured** | 66.7 | 66.7 | assumed 0.03 pF between jacks; see below |
| Isolation, OUT 1 to OUT 8; output to input, dB |  | 71.6; 85 | 71.6; 85 |  |
| IIP3 at 2 / 7 / 14 / 28 MHz, dBm | +30 or more | 39.9 / 39.8 / 38.8 / 36.7 | 39.9 / 39.8 / 38.7 / 36.4 | 39.2 to 40.1 at 7 MHz over -10 to 60 C and 11.4 to 12.6 V |
| IIP2 at 7 MHz, dBm | none given | 62.5 | 62.4 |  |
| Second / third harmonic at 0 dBm, dBc |  | -69 / -83 | -69 / -83 |  |
| Input 1 dB compression, dBm |  | 18.0 | 18.0 |  |
| Supply current of the amplifier, mA |  | 332 | 332 | relays, logic and LEDs extra |
| Analogue only; two-layer 2 oz board; same Hammond enclosure | yes | yes | yes | no microcontroller, no switching regulator |

The table is for the circuit as drawn, D26 and D27 fitted. With them left out the two-tone results are the same: IIP3 39.80 against 39.77 dBm at 7 MHz and 36.44 against 36.43 dBm at 28 MHz, IIP2 62.43 against 62.40 dBm. The diodes are reverse-biased in normal operation and contribute nothing to gain, match or noise. All of these come from the netlist without the track model (section 2.4).

Isolation above about 60 dB is set by the stray coupling the model assumes between adjacent output jacks (0.03 pF
by default), not by the circuit: 67 dB at 0.03 pF, 63 dB at 0.1 pF, 56 dB at 0.3 pF, 47 dB at 1 pF. The target is a **measured** 40 dB.

Tolerance spread, 200 runs (pad resistors 5 %, other resistors 1 %, C0G and X7R 5 %, film 10 %, toroids 5 % (after trimming), low-pass inductors 3 % (VNA-selected); uniform, independent): gain at 7 MHz -0.92 to -0.76 dB; input return loss, worst run, 14.8 dB with pad and filters out, 31.3 dB with the pad in, 12.3 dB with both filters in from 7 MHz up.

## 10. Thermal

Dissipation from the simulated operating points; temperatures from **assumed** thermal resistances (SOT-89 on its
pad 125 K/W, TO-92 200 K/W, heatsink 14 K/W, still-air case). `sim/amc21/thermal.py`.

| Case | Jack V | Room C | Total mA | Regulator W | Heatsink C | Regulator Tj C | Port BFQ19S mW / Tj C | Q2 mW / Tj C |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 25 C, 12.0 V | 15.0 | 25 | 434 | 1.20 | 53 | 59 | 202 / 61 | 290 / 72 |
| 25 C, 12.0 V | 18.0 | 25 | 434 | 2.50 | 72 | 84 | 202 / 62 | 290 / 73 |
| 12.6 V | 18.0 | 35 | 437 | 2.26 | 79 | 90 | 211 / 73 | 303 / 85 |
| 60 C | 18.0 | 35 | 435 | 2.51 | 82 | 95 | 199 / 72 | 286 / 83 |
| 25 C, 12.0 V | 14.5 | 25 | 434 | 0.98 | 49 | 54 | 202 / 61 | 290 / 72 |

E.2 adds no heat: R55 carries no current in normal use and D28 is reverse-biased.

## 11. Verification status

| Check | Status | Result |
| --- | --- | --- |
| **KiCad ERC** | **NOT PERFORMED.** KiCad 7.0.11 has no command-line ERC and a newer KiCad could not be installed here | Run Inspect > Electrical Rules Checker in the GUI, or `kicad-cli sch erc` in KiCad 8 or later, on `amc21_single.kicad_sch` before ordering. `check.py` is not a substitute |
| Rule check on the exported netlist (`check.py` part 1) | Performed | Pass. Duplicate references, missing footprints, single-pin nets, undriven power inputs, conflicting power outputs. 321 components, 170 nets, 700 pin connections. Documented exception: `PWR_FLAG` on GND, UIN and VLOG (rails fed through passives) |
| Schematic against the simulation netlist (`check.py` part 2) | Performed | Pass. 183 simulation elements matched to parts by connection, polarity and value |
| Relay static states (`check.py` part 3) | Performed | Pass. 16 switch combinations, powered, K7 released and unpowered, each with JP2 on, off and absent |
| Relay transitional states | Performed | Pass. 19683 pole-by-pole states; 394974 assertions in all. `relay_report_revE2.md` |
| Does the checker catch errors (`mutate.py`) | Performed | 24 of 24 caught. `mutation_report_revE2.txt` |
| **KiCad DRC** | Performed (KiCad 7.0.11) on the released board | **0 violations, 0 unconnected pads, 0 footprint errors.** Nothing excluded or downgraded. Documented exceptions made in the layout, not in the rules: solid (not thermal-relief) ground connections on C19, C20, C21, C26, HS1, U1, U2, where a relief would have been starved |
| Schematic-to-PCB connectivity (`check_pcb.py`) | Performed | Pass. 700 pads against 700 schematic pins, no unrouted connection |
| Mechanical clearance (`mech.py`) | Performed | 42 of 42 self-checks. Geometry only: the chassis' bend radius, lip and corner tabs are assumed and must be checked on the part |
| Footprints and pinouts | **Partly.** By data sheet: BFQ19S (1 B, 2 C, 3 E), LM339, TL431 (outer pins joined, so either pinout works), EC2 relay | **Not confirmed on physical parts:** relay contact sense, the common-mode choke's winding pairs, the 2N7000's pin order, the 1N5711's band. Meter them before soldering (commissioning, general rules) |
| BOM consistency | Performed | BOM, costed BOM and order files are generated from the same design table as the schematic; every fitted part is priced |
| One revision everywhere | Performed | `release.sh E2` regenerates schematic, netlist, PDF, reports, BOMs, drawings, Gerbers, drill and position files and images from the design table and the routed board. All simulation results quoted are `results_e2_*` |
| RF frequency response, return loss, isolation | Simulated only | Section 9 |
| Stability | Simulated only, with track parasitics | **Not passed with D26 and D27 fitted: the model oscillates.** Passed with them left out. Section 2.3 |
| Overload response, mute timing, power-up and power-down transients | Simulated only, behavioural logic models | Sections 4, 6, 7 |
| Component stress | Simulated and by data-sheet arithmetic | Section 6 |
| Anything measured on hardware | **Nothing** | |

## 12. Cost

Complete eight-port build: **309.36 USD** (140.77 from prices read at DigiKey on 2026-12-15, 168.59 estimated), 352 parts on 100 lines, including the enclosure, panel parts and five boards. Two-port prototype on the full board: 270.55 USD. E.1 was 307.98 and 269.17. `hardware/amc21/order/costed_bom_summary.md` has the breakdown and says which lines are estimates.

Against E.1: R55 (0.08), D28 (0.50, estimate), a three-pin header in place of two pins, and the RESET button and
its lead are now counted as standard. No board-size change, no extra relay, no extra IC. The target was 300 to 350
USD before shipping and tax.

## 13. Risk register

| # | Risk | Consequence | What settles it |
| --- | --- | --- | --- |
| 1 | **The Q1/Q2 driver oscillates near 600 MHz in simulation when D26 and D27 are fitted and track inductance is modelled; no remedy was found in the model** (section 2.3). Without them the model is stable but lightly damped | The unit is unusable if it oscillates; with the diodes left out Q1 and Q2 lose their reverse-voltage protection (Q1 and Q2 see 5.9 V and 4.7 V of reverse base-emitter voltage against a 3 V rating at +30 dBm) | Commissioning 4.6 and 4.9, with a spectrum analyser to at least 3 GHz. If it oscillates even without the diodes, the driver needs redesign |
| 2 | **KiCad ERC not run** | An electrical-rule error that `check.py` does not model | Run it in the GUI before ordering |
| 3 | Transistor models are approximate (no maker's model for the BFQ19S; generic 2N4401) | Intercepts, noise, stability margins and every stress figure in section 6 may differ | Commissioning stages 4 to 6; step 4.8 for the sink pulse |
| 4 | **Q1 base current under overload exceeds its rating above about +24 dBm for the milliseconds before K7 opens** (simulated: 45 mA at +30 dBm against 21 mA) | Possible degradation of Q1 from repeated large overloads | Keep to the limits in section 6.6. LATCH default limits repeats. A measured answer needs an RF source of 1 W |
| 5 | Port followers' reverse base-emitter voltage reaches 2.3 V at +30 dBm (rating 3 V) and far more above it | Gain or noise degradation of the port transistors from overloads above 1 W | Nothing above +30 dBm is claimed. A diode per port would fix it and is not fitted |
| 6 | The two BFQ19S data-sheet editions disagree on maximum collector and base current | Margins in section 6 are smaller, or negative just below the trip, if the older figures apply | Read the data sheet for the parts bought; step 4.8 |
| 7 | D28's benefit depends on the real 2N4401's storage time | The pulse it removes may be larger or smaller than simulated | Step 4.8, with and without D28 if curious |
| 8 | Relay armature time and bounce are data-sheet "approximately" figures; coil inductance is assumed | Disconnect and mute times differ from the budget | Commissioning 2.19 to 2.21 |
| 9 | RF switching by K7 is outside the relay's data sheet | Contact wear when opening under a strong signal | LATCH default; avoid AUTO near strong sources |
| 10 | Single faults that leave K7 energized (Q5 shorted, combiner output stuck high, welded contact) | No protection | Accepted, as in E.1 |
| 11 | A supply interruption clears a latched trip; behaviour of the latch in a deep brownout is not established | One more exposure of a few milliseconds when power returns | Bench test: trip, dip the supply to 4 V and back |
| 12 | Enabled bypass (JP2 on 1-2) is unprotected when unpowered | OUT 1 receiver exposed | Default is OFF |
| 13 | Isolation is set by layout coupling the model does not contain | Could be 45 dB, not 67 | Commissioning 5.4, 6.6 |
| 14 | Input return loss at 30 MHz is 15 to 16 dB once track parasitics are included, with little margin on the 15 dB target; 12 to 14 dB with the AM reject filter in | Slight mismatch at the top of the band | Commissioning 5.6; the low-pass end capacitors can be trimmed on the VNA |
| 15 | LM2940CT-12 was out of stock at DigiKey on 2026-12-15 (26-week lead time) | Cannot build | Find stock before ordering anything |
| 16 | BFQ19S is on last-time-buy (last order 2027-05-15) | No long-term supply | Buy spares with the first order |
| 17 | LM2940 loop stability unproven | Oscillation on the rail | Commissioning 1.7, 6.4 |
| 18 | T1 core loss and saturation unmodelled; core area estimated | Low-band distortion; compression below 500 kHz | Commissioning 5.8 repeated at 200 kHz |
| 19 | Relay, choke, 2N7000 and 1N5711 orientation unconfirmed on parts | A wrong contact sense, a shorted supply, a dead driver or a clamp that does nothing | Meter the parts before soldering |
| 20 | Enclosure details partly assumed | Holes in the wrong place | Check the chassis before drilling |
| 21 | Half the cost total is estimate; several capacitor and resistor part numbers are candidates | Substitution at order time | Check at order time |
| 22 | The protection logic has only been simulated with behavioural models | A logic error would show at stage 2 | Stage 2 tests every function with DC only |
| 23 | A bias tee wired with DC on its receiver port | DC shorted through this unit's input | Meter the plug first (operating instructions) |
| 24 | A receiver on OUT 1 with its own bias-tee output switched on | With this unit unpowered that DC is shorted (JP2 OFF) or sent to the antenna (JP2 ON) | Switch the receiver's bias tee off (operating instructions) |

Closed since E.1: the long Q1 emitter net (E.1 risk 18). The non-convergent stability case (E.1 risk 17) is explained
(a solver stall) but is replaced by risk 1 here, which is more serious. Changed: E.1 risk 9 (clamp diode peak current above 2 W) is superseded by the lower limits here.

## 14. Fabrication readiness

### Verified (by automated analysis of the design files; none of it by measurement)

- The board matches the schematic: every pad on its net, nothing unrouted, DRC clean with no exclusions.
- The schematic matches the simulated circuit, element by element.
- No relay state or transition connects an antenna to ground, joins the two antennas, grounds the amplifier input
  or connects the amplifier to the bypass path.
- JP2 on 2-3 leaves no path from the antenna to OUT 1; RESET and MUTE are wired so that RESET cannot override MUTE.
- D26, D27 and D28 are where the layout says, with the connection lengths in section 2.1 (whether D26 and D27 can be fitted is a separate question: section 2.3).
- BOM, order files, drawings, Gerbers and images all come from one design table and one routed board.
- The checker catches the 24 wiring errors it was tested with.

### Supported by simulation only

- Gain, flatness, match, noise figure, intercepts, compression (section 9).
- Stability **with D26 and D27 left out**, including the track parasitics of the routed board (section 2.3).
- Trip levels and times, hold time, latch, mute, lockout, power sequences (sections 4, 7).
- Component stress and the limits derived from it (section 6).
- D28's effect (section 3).

### Contradicted by simulation

- **Stability with D26 and D27 fitted.** With track inductance in the model the driver oscillates. Section 2.3.

### Needs physical measurement before it can be relied on

- **Everything in the list above.** In particular: isolation (set by the real layout), intercepts (the model is
  approximate), oscillation with real loads, the trip level against frequency, the real disconnect and mute times,
  the sink pulse with D28, regulator stability and temperature rise.
- The latch through a deep brownout.
- Survival of any overload. No overload has been applied to anything.
- Fit of the board and panel in the chassis.

### Not done

- KiCad ERC.
- Pin assignments confirmed on physical relays, the choke, the 2N7000 and the 1N5711.
- Pulse ratings of the PR01 resistors and current ratings of the low-pass chokes read from their data sheets.

### Assessment

E.2 removes the three defects that E.1's review identified (diode layout, antenna shorting during relay
transitions, unsupported overload ratings) and one that review did not know about (the sink pulse). In doing the
stability work the specification asked for, it also found a problem it does not solve: **in simulation the driver
stage oscillates when the two protection diodes are fitted**, and I found no change that cures it in the model.

So this is **not** the clean "final pre-fabrication revision" the specification aimed at, and I am not presenting it
as one. What it is:

- **A sound basis for a first prototype.** The board can be built and brought up without D26 and D27, which is the
  configuration the model finds stable, and the diodes can then be tried one at a time. Their footprints are in
  the right place if they turn out to be harmless. The question of whether the real stage oscillates cannot be
  answered by these models; only the board can answer it.
- **Not a design whose driver stage is proven stable in any configuration.** Even without the diodes the model
  shows a lightly damped resonance near 750 MHz. If the prototype oscillates without the diodes, the driver needs
  work (damping, a different protection arrangement, or a shorter base feed) and the board would need another
  revision.

Before ordering: run ERC in the KiCad GUI; find an LM2940CT-12 in stock; and decide whether you would rather have
the driver-stage question investigated further on paper first. When the parts arrive: meter a relay, the choke, a
2N7000 and a 1N5711; check the chassis against the drilling drawing.

It has never been built. Nothing here means the prototype's measurements will match the simulations, and the
staged commissioning procedure exists because some of them will not.

## 15. Deliverables

| Deliverable | Where |
| --- | --- |
| KiCad schematic | `hardware/amc21/amc21_single.kicad_sch`, `.pdf`, `.net` |
| KiCad PCB | `hardware/amc21/amc21_single.kicad_pcb` |
| Generation scripts | `design_single.py` (source of truth), `place_single.py`, `layout.py`, `make_sch.py`, `best_of.sh`, `route.sh`, `release.sh`, `fab_out.py` |
| Gerbers and drill files | `hardware/amc21/fab/amc21_single_revE2_gerbers.zip`; loose files, drill maps and `amc21_single-pos.csv` beside it |
| BOM and costed BOM | `BOM_amc21_single.csv`, `BOM_amc21_panel_enclosure.csv`, `order/costed_bom_8port.csv`, `costed_bom_2port.csv`, `costed_bom_summary.md`, `order_upload.csv`, `order_to_choose.csv` |
| PCB renders | `img/amc21_single_front.png`, `_back.png`, `img/revE2_q1q2_before.png`, `_after.png` |
| Mechanical drawings | `panel/front_panel.pdf`, `chassis_drilling.pdf`, `panel_wiring.pdf`, `mechanical_dimensions.md`; block diagram `amc21_signal_flow_revE2.png` |
| Simulation files and results | `sim/amc21/mc2.py`, `reve2.py`, `stab.py`, `thermal.py`, `stress_tables.py`, `results_e2_*.json`, `plots_e2/` |
| ERC report | **None: not performed** |
| DRC report | `hardware/amc21/amc21_single.drc.rpt` |
| Relay verification reports | `relay_report_revE2.md`, `check.txt`, `mutation_report_revE2.txt` |
| Overload stress analysis | Section 6 of this document; `results_e2_stress.json`, `results_e2_stress8.json`, `results_e2_stressnd.json`, `results_e2_sense.json`, `results_e2_trip.json`, `results_e2_d28.json` |
| Stability investigation | Section 2.3; `results_e2_stab.json`, `results_e2_osc.json` |
| Commissioning procedures | [amc21-revE2-commissioning.md](amc21-revE2-commissioning.md) |
| Operating instructions | [amc21-revE2-operating.md](amc21-revE2-operating.md) |
| Risk register | Section 13 |
| Revision changelog | Section 16; section 1 for the comparison with E.1 |
| Track-length report | `tracelen_revE1.json`, `tracelen_revE2.json` |
| This document's source | `sim/amc21/doc_e2_part1.md`, `doc_e2_part2.md`, filled from the result files by `make_doc_e2.py` |

Earlier revisions are kept as written: [amc21-revE1.md](amc21-revE1.md), [amc21-revE.md](amc21-revE.md),
[amc21-build.md](amc21-build.md), [amc21-revD.md](amc21-revD.md) and before. `results_e1_*.json`, `reve1.py` and the
E.1 Gerber archive remain in the tree. `mc2.py` now builds the E.2 circuit, so `reve1.py` no longer reproduces the
E.1 figures exactly; the E.1 results on file are the record.

## 16. Changelog, E.1 to E.2

Schematic:

- K5: second pole no longer grounds the bypass line; its contacts are tied to BYPA.
- K6: first pole's energized contact goes to new net BT6 and **R55 (51 ohm)** to ground, not straight to ground.
- K7: poles in series (INB to INM to IN); the grounded contact is gone.
- JP2: three-pin header (1 BYPA, 2 BYPL, 3 GND).
- **D28 (1N5711)** from Q3's base to Q3's collector.
- JP1 and JP2 value text carries the positions; notes record the defaults.
- D26 and D27: unchanged electrically; their notes now say to fit them only after the oscillation check.
- RESET push-button and its lead are standard off-board parts.

Board:

- R4, D26, R6, D27, R5, TP3, TP4 re-placed round Q1 and Q2 with fixed copper; D28 and R55 placed; JP2 footprint.
- Re-routed (best of three runs, score 1435 against 1554 for E.1); DRC clean.

Checks and tools:

- `check.py`: three JP2 positions; pole-by-pole transitional sweep; no contact of K1, K5 or K7 on ground; fixed
  values for the terminations; writes `relay_report_revE2.md`.
- New: `mutate.py`, `tracelen.py`, `crop.py`, `fab_out.py`, `release.sh`.

Simulation:

- `mc2.py`: K7's second contact, D28, optional track model for the driver, optional series inductance for D28.
- `reve2.py`: every E.1 analysis re-run, plus track-model stability with every kick case reported, the oscillation
  investigation (`osc`), component stress with and without D26 and D27, 28 MHz clamp behaviour with two diode recovery times, the E.2 bypass wiring, LATCH-default logic
  sequences, mute timing, closed-loop power-up into an overload, and the cost of D28.

Documents:

- This document, the E.2 commissioning manual and the operating instructions. E.1's documents carry a note that
  they are superseded and are otherwise unchanged.
