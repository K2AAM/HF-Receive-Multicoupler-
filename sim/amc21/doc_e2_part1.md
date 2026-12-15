# AMC-21-architecture multicoupler: revision E.2 (final pre-fabrication correction)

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
| 4 | K5's second pole grounded the bypass line and K6 grounded its other end, so the antenna was shorted for the instant between K5 and K6 moving | No relay contact goes to ground. The bypass line ends in R55 (51 ohm) while powered. JP2 has an OFF position that grounds the line on the receiver side only | Netlist analysis: @@NT@@ pole-by-pole states, none with an antenna on ground (section 5). Not a measurement |
| 5 | K7's second pole grounded the amplifier input when released: if its two poles moved at different instants the antenna was shorted | K7's two poles are in series (double break). Nothing is grounded | Same analysis |
| 6 | Defaults were AUTO retry and bypass enabled; RESET was optional | JP1 default LATCH, JP2 default OFF, RESET button part of the standard build. RESET cannot reconnect while MUTE is asserted | Wiring rules in `check.py`; behaviour simulated with behavioural logic models (section 4). Bench: commissioning 2.9 to 2.14 |
| 7 | Input limits of 2 W continuous and 20 W transient were stated without a component-by-component basis | Stress analysis of every part in the overload path (section 6). **The supported figures are much lower: @@L_OK@@ dBm (@@L_OK_W@@ W) within ratings in simulation, +30 dBm (1 W) as a target. Nothing above 1 W is claimed** | Simulation and datasheet arithmetic. All survivability figures are engineering targets until tested |
| 8 | Not known in E.1: above about +16 dBm the driver's current sink Q3 saturates on each cycle and leaves saturation with a current pulse through Q2 (187 mA peak at +20 dBm, where nothing trips) | D28, a Schottky diode from Q3's base to its collector, keeps Q3 out of saturation: @@Q2_20_WITH@@ mA peak at +20 dBm | Simulated (section 3). Bench: commissioning 4.8 |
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
part adds **6 nH** of lead (assumed). D28's loop (section 3) is included as @@LD28@@ nH. The model is one lossless L
and one C per segment: sound to a few hundred megahertz, a coarse guide above that. The transistor model is the
approximate one used throughout (no maker's SPICE model exists for the BFQ19S).

**Result: with the track model the Q1/Q2 driver oscillates near 600 MHz whenever D26 and D27 are fitted.** It starts
by itself, with no disturbance applied, and settles at several volts peak to peak on the bases and emitters of Q1
and Q2. With D26 and D27 left out, the same netlist is stable. Without the track model it is stable either way,
which is why every earlier revision's stability run passed: none of them contained any track inductance.

Each row below is a transient of 120 ns after a 20 mA, 0.5 ns kick on the bus (unless it says otherwise), with the
peak-to-peak voltage at the node that rings most, 5 to 15 ns, 50 to 60 ns and 110 to 120 ns after the start
(`reve2.py osc`, `results_e2_osc.json`).

@@TABLE_OSC@@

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

@@TABLE_STAB@@

@@STAB_TEXT@@

**The case that did not converge in E.1** (pad and both filters in, inductive source, capacitive loads), run with
every solver setting:

@@TABLE_KICKALL@@

@@KICKALL_TEXT@@

### 2.4 What the track model does to the small-signal results

The figures in section 9 come from the netlist without the track model, as in every earlier revision, so that they
can be compared. With it:

@@TABLE_TRK@@

@@TRK_TEXT@@ These are small-signal AC results at the DC operating point: they say nothing about the oscillation of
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
@@ROWS_D28_STRESS@@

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

@@TABLE_D28@@

D28 is reached through @@D28_MM@@ mm of track (@@LD28@@ nH with its leads). The clamp works the same through that
inductance and through twice it:

@@TABLE_D28_LOOP@@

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

@@TABLE_LOGIC_L@@

Behavioural models of the LM339, TL431, 2N7000 and relay coil (0.7 H assumed); three values of Q5's threshold. Two
things to know. A RESET pressed during MUTE **does** clear the latch, so K7 returns when MUTE is released (7.6 ms
later): if the overload is still there it trips again within a millisecond or two and latches again. And holding
RESET down does not defeat the protection while an overload is present, because the detector holds GATE low by
itself; it does remove the latch for as long as it is held.

### 4.3 Supply interruptions and the latch

@@TABLE_LOGIC_BC@@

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

@@TABLE_LOOP@@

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
JP2 on 1-2, on 2-3 and with no shunt, @@NT@@ states in all. That covers any order and any timing of the four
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

@@TABLE_RELAY@@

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
