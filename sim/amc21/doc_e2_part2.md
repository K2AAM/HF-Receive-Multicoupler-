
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

@@TABLE_STRESS_OUT@@

@@TABLE_STRESS_IN@@

@@TABLE_STRESS_8@@

In no run does the average dissipation of Q1, Q2 or a port follower exceed its no-signal value (89, 291 and 203 mW):
overdrive is a matter of peak current and reverse voltage, not of heat.

**With D26 and D27 left out** (pad out, two ports; one eight-port run at +24 and +30 dBm):

@@TABLE_STRESS_ND@@

Reading these against the ratings, with D26 and D27 fitted:

@@TABLE_STRESS_READING@@

And with D26 and D27 left out:

@@TABLE_READING_ND@@

Two cautions on the table without the diodes. At +24 dBm both of Q1's figures sit at the edge of their ratings
(2.5 V of 3 V; 20.9 mA of 21 mA), in a simulation whose transistor model is approximate: read "+24 dBm" as "at the
rating", not as margin. And the transistor model has no base-emitter breakdown in it, so above 3 V the table shows
the reverse voltage the junction is asked to stand, not what a real junction does there (it avalanches, and
repeated avalanche degrades gain and noise). That is why no target above +24 dBm is given for a unit without D26
and D27.

**Where the bias goes while K7 is still closed.** The coupling capacitors recharge within milliseconds under a
clipped signal. After 6 ms at 200 kHz: at +30 dBm the picture is the same as in the first cycles (port follower
reverse base-emitter voltage @@VBE_6MS_30@@ V). At +37 dBm the port follower is almost cut off and its reverse
base-emitter voltage reaches **@@VBE_6MS_37@@ V**, far beyond the 3 V rating. This, with Q1's base current, is why
nothing above +30 dBm is claimed.

### 6.4 The clamp

@@TABLE_CLAMP@@

The 1N4148 model's transit time sets its reverse recovery. 20 ns is the generic library value; 6 ns reproduces the
4 ns recovery in the data sheets. The two bracket the behaviour at 28 MHz: the peak current is 1.0 to 1.4 times
its low-frequency value (E.1's document said "about double"; that was wrong) and the trip level at 28 MHz is +21
to +22.5 dBm.

### 6.5 Other parts in the path

| Part | Stress | Assessment |
| --- | --- | --- |
| Pad resistors, pad in | At +30 dBm (just under the pad-in trip): 0.27 W in the worst resistor (R18), 0.52 W in the input pair. At +37 dBm for the 6 ms before K7 opens: 1.3 W in R18 | 27 % of rating continuously. The 6 ms case is 8 mJ in a 1 W film resistor: no concern, though the pulse curves were not read |
| Unused-antenna termination R14 with R38 | The whole of whatever arrives at the unselected jack, **with no detection and no disconnection** | Two 1 W parts: +30 dBm (1 W) is 50 % of rating. +33 dBm is 100 %: no margin |
| D26, D27 | Peak @@D26_30@@ mA at +30 dBm, @@D26_37@@ mA at +37 dBm | Small against 450 mA |
| T1 | Primary peak @@T1V_30@@ V at +30 dBm. Flux density at 100 kHz: @@T1B_30@@ mT at +30 dBm, @@T1B_37@@ mT at +37 dBm; at 40 kHz and +30 dBm, @@T1B_40K@@ mT | Well under saturation inside the band **on the estimated core area**. Below roughly 10 kHz the clamp voltage is enough to saturate the core; the primary then looks like a short and nothing is harmed. Core loss and distortion at the low end are not modelled |
| Filter inductors | Largest peak current @@L_30@@ mA at +30 dBm (1.8 MHz, both filters in: the series arms near resonance) | T50-1 toroids with AWG 26 to 28 wire: under 15 mT (calculated). The 0.22 and 0.27 uH low-pass chokes carry up to @@LF_30@@ mA peak; their rated current was not read |
| Relay contacts | Carry at most the source's short-circuit current: 0.28 A rms at +30 dBm, 0.9 A rms at +40 dBm. K7 opens under load: at +30 dBm it breaks about 0.2 A rms and then stands off 20 V peak | Inside the 2 A and 125 VA ratings, with two contacts in series. **RF switching is outside the data sheet** |
| Board conductors | 0.4 mm, 70 um copper: 0.2 A rms at +30 dBm | No concern |
| Gas tubes | With K7 open the jack is an open circuit and the voltage doubles: 20 V peak at +30 dBm, 63 V at +40 dBm, 89 V at +43 dBm | Below the lowest sparkover (72 V) up to +40 dBm. Above that the tube may strike and then conducts for as long as the signal lasts, which it is not rated for |
| Detector input | The sense node is held under 0.6 V by D20 and R27; R28 (10 k) feeds the comparator | No stress |
| Q5, K7 coil | 28 V peak at the drain at release | 2N7000 is rated 60 V |

### 6.6 The seven levels

At the selected antenna jack, 50 ohm source, single carrier. "Pad in" adds 10 dB to every amplifier-side figure.

| | Level | Pad out | Pad in | Basis |
| --- | --- | --- | --- | --- |
| 1 | **Maximum linear operating input** (single carrier: compression under 0.1 dB) | @@LIN_OUT@@ | @@LIN_IN@@ | Simulated. With several strong signals the two-tone figures are the ones that matter: keep the total under about +8 dBm, pad out |
| 2 | **Amplifier compression threshold** (1 dB) | @@P1DB_OUT@@ | @@P1DB_IN@@ | Simulated. Set by the driver's negative swing |
| 3 | **Clamp conduction threshold** (1 mA peak) | about +17 dBm | about +27 dBm | Simulated |
| 4 | **Detector trip threshold** | +20.5 to +21 dBm, 100 kHz to 7 MHz; +21 to +22.5 dBm at 28 MHz | +30.5 to +31 dBm; +31 to +32.5 dBm at 28 MHz | Simulated. A comparator offset of 9 mV moves it by about 0.5 dB |
| 5 | **Maximum continuous survivable input** | **@@L_OK@@ dBm (@@L_OK_W@@ W) consistent with every rating in simulation; +30 dBm (1 W) engineering target. With D26 and D27 not fitted: @@L_OK_ND@@ dBm and no higher target, because at +30 dBm @@ND_30_TEXT@@** | @@L_OK_IN@@ dBm and +40 dBm for the milliseconds before the trip; after it the antenna is open | Above the trip level the unit disconnects, so "continuous" means surviving the first few milliseconds (row 6) and then standing open-circuited, which costs nothing up to +40 dBm. @@L_OK_NOTE@@. Just below the trip nothing disconnects: see the note |
| 6 | **Maximum transient survivable input** against duration | Any duration, from microseconds to the disconnect time (6 ms) and beyond: @@L_OK@@ dBm within ratings, +30 dBm target. **No higher level is claimed for any duration**, however short: the limiting stresses are peak currents and voltages, not heating, so a shorter pulse does not earn a higher level | @@L_OK_IN@@ dBm within ratings in simulation, +40 dBm target, for the 6 ms before K7 opens | Sections 6.3 and 6.4 |
| 7 | **Maximum safe input while unpowered** | JP2 OFF: ANT A is open-circuited: +40 dBm (10 W) before the gas tube can strike. ANT B is on its termination: +30 dBm. **JP2 ON: the limit is the OUT 1 receiver's own input rating; this unit adds no protection** | the same (the pad is not in the unpowered path) | Voltage arithmetic; engineering target |

**Unused antenna jack, powered or not: +30 dBm (1 W) continuous.** It is not monitored.

**With MUTE asserted before the signal arrives** (a sequenced transmitter nearby): the antenna is already
disconnected, and the limit is row 7's +40 dBm. About @@K7ISO_7@@ dB at 7 MHz and @@K7ISO_30@@ dB at 30 MHz of
isolation to the amplifier input is expected through the two open contacts (assumed 1 pF each; board coupling
round the relay is not modelled).

Note on row 5, just below the trip. Between about +16 and +20.5 dBm the amplifier is clipping and nothing
disconnects. In simulation every stress stays inside its rating there (Q2 peaks @@Q2_20_8@@ mA with eight ports
against 210 mA; port follower @@PORT_20@@ mA). Against the older 75 mA collector-current figure the port followers'
peaks pass it at about +17 dBm and Q2's @@Q2_75_TEXT@@. Average dissipation falls, not rises, in clipping.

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
| Input filter: C34, R41, C33, D19 pulling GATE under the comparator threshold | @@MU_GATE@@ ms | Simulated; rail 11.4 to 12.6 V, closure resistance 1 ohm and 1 k |
| Comparator, R52, R53 and C35 to Q5 turning off | to @@MU_Q5@@ ms from the edge | Simulated; Q5 threshold 0.8 to 3.0 V (the 2N7000's full range) |
| Coil current to 50 %; to 10 % | @@MU_50@@ ms; @@MU_10@@ ms from the edge | Simulated; zener flyback; 0.7 H **assumed**. Without the zener: @@MU_10_NOZ@@ ms |
| Armature release | about 1 ms more | KEMET data sheet, "approximately", bounce excluded |
| Contact bounce | not specified for an opening contact; allow 1 ms | Assumption |
| **Nominal total** | **about 1.7 ms** | |
| **Conservative bound** | **5 ms** | 0.7 ms electrical, 3 ms armature, 1 ms bounce, rounded up |

Supply voltage across the regulator's tolerance moves the electrical part by less than 0.05 ms.

### 7.2 From mute released to connected

| Step | Time | Basis |
| --- | --- | --- |
| C33 recharging through R46 until GATE crosses the threshold, Q5 on | @@MU_REL_Q5@@ ms | Simulated |
| Coil current to 75 % (the must-operate level) | @@MU_REL_75@@ ms from the edge | Simulated |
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
| With the bypass off, how much antenna signal reaches OUT 1 through the contacts? | Lumped model: @@BYP_OFF_7@@ dB at 7 MHz, @@BYP_OFF_30@@ dB at 30 MHz | 0.5 pF across the jumper **assumed**; real coupling round the board will be larger. Expect better than 60 dB; measure it |
| Can a brownout enable an unsafe bypass? | No. With JP2 off there is no bypass at any voltage. With JP2 on, K7 opens at 9.4 V, before K5 or K6 can drop out, and every combination of K5 and K6 after that is one of the states in section 5.3 | Netlist analysis; lockout thresholds simulated |
| Does an enabled bypass disturb powered operation? | Powered leakage from the antenna jack to the OUT 1 jack round the amplifier: @@BYP_LEAK_30@@ dB at 30 MHz (model). The line is terminated in R55, not left as a stub | Lumped model, 1 pF per open contact assumed |
| Bypass path itself, JP2 on 1-2, unpowered | Loss under @@BYP_LOSS@@ dB and return loss better than @@BYP_RL@@ dB to 30 MHz for an assumed line impedance of 90 to 150 ohm | Lumped model; line impedance assumed |

**With JP2 on 1-2 and the power off, the antenna is connected straight to the OUT 1 receiver. There is no clamp,
no detector, no disconnect and no MUTE in that state: none of them works without power.** The gas tube on the
jack is all that remains. This is stated on the silkscreen value (`BYPASS 1-2 ON / 2-3 OFF`), in the panel wiring
drawing, in the commissioning manual (steps 2.17, 2.18, 3.7, 3.7a) and in the operating instructions.

## 9. Performance against the targets (simulated)

Every figure below was re-run on the E.2 netlist (`sim/amc21/reve2.py`); none is carried over. The E.1 column is
from `results_e1_*.json`. The E.2 circuit differs electrically from E.1 in normal operation only by K7's second
contact in the signal path and by D28.

@@TABLE_PERF@@

@@PERF_ND_TEXT@@ All of these come from the netlist without the track model (section 2.4).

Isolation above about 60 dB is set by the stray coupling the model assumes between adjacent output jacks (0.03 pF
by default), not by the circuit: @@ISO_TEXT@@. The target is a **measured** 40 dB.

@@TABLE_TOL@@

## 10. Thermal

Dissipation from the simulated operating points; temperatures from **assumed** thermal resistances (SOT-89 on its
pad 125 K/W, TO-92 200 K/W, heatsink 14 K/W, still-air case). `sim/amc21/thermal.py`.

@@TABLE_THERMAL@@

E.2 adds no heat: R55 carries no current in normal use and D28 is reverse-biased.

## 11. Verification status

| Check | Status | Result |
| --- | --- | --- |
| **KiCad ERC** | **NOT PERFORMED.** KiCad 7.0.11 has no command-line ERC and a newer KiCad could not be installed here | Run Inspect > Electrical Rules Checker in the GUI, or `kicad-cli sch erc` in KiCad 8 or later, on `amc21_single.kicad_sch` before ordering. `check.py` is not a substitute |
| Rule check on the exported netlist (`check.py` part 1) | Performed | Pass. Duplicate references, missing footprints, single-pin nets, undriven power inputs, conflicting power outputs. @@NCOMP@@ components, @@NNETS@@ nets, @@NPINS@@ pin connections. Documented exception: `PWR_FLAG` on GND, UIN and VLOG (rails fed through passives) |
| Schematic against the simulation netlist (`check.py` part 2) | Performed | Pass. @@NSIM@@ simulation elements matched to parts by connection, polarity and value |
| Relay static states (`check.py` part 3) | Performed | Pass. 16 switch combinations, powered, K7 released and unpowered, each with JP2 on, off and absent |
| Relay transitional states | Performed | Pass. @@NT@@ pole-by-pole states; @@NASSERT@@ assertions in all. `relay_report_revE2.md` |
| Does the checker catch errors (`mutate.py`) | Performed | 24 of 24 caught. `mutation_report_revE2.txt` |
| **KiCad DRC** | Performed (KiCad 7.0.11) on the released board | **0 violations, 0 unconnected pads, 0 footprint errors.** Nothing excluded or downgraded. Documented exceptions made in the layout, not in the rules: solid (not thermal-relief) ground connections on @@SOLID@@, where a relief would have been starved |
| Schematic-to-PCB connectivity (`check_pcb.py`) | Performed | Pass. @@NPADS@@ pads against @@NPADS@@ schematic pins, no unrouted connection |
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

@@COST_TEXT@@

Against E.1: R55 (0.08), D28 (0.50, estimate), a three-pin header in place of two pins, and the RESET button and
its lead are now counted as standard. No board-size change, no extra relay, no extra IC. The target was 300 to 350
USD before shipping and tax.

## 13. Risk register

| # | Risk | Consequence | What settles it |
| --- | --- | --- | --- |
| 1 | **The Q1/Q2 driver oscillates near 600 MHz in simulation when D26 and D27 are fitted and track inductance is modelled; no remedy was found in the model** (section 2.3). Without them the model is stable but lightly damped | The unit is unusable if it oscillates; with the diodes left out Q1 and Q2 lose their reverse-voltage protection (@@ND_30_TEXT@@ at +30 dBm) | Commissioning 4.6 and 4.9, with a spectrum analyser to at least 3 GHz. If it oscillates even without the diodes, the driver needs redesign |
| 2 | **KiCad ERC not run** | An electrical-rule error that `check.py` does not model | Run it in the GUI before ordering |
| 3 | Transistor models are approximate (no maker's model for the BFQ19S; generic 2N4401) | Intercepts, noise, stability margins and every stress figure in section 6 may differ | Commissioning stages 4 to 6; step 4.8 for the sink pulse |
| 4 | **Q1 base current under overload exceeds its rating above about @@L_OK@@ dBm for the milliseconds before K7 opens** (simulated: @@Q1IB_30@@ mA at +30 dBm against 21 mA) | Possible degradation of Q1 from repeated large overloads | Keep to the limits in section 6.6. LATCH default limits repeats. A measured answer needs an RF source of 1 W |
| 5 | Port followers' reverse base-emitter voltage reaches @@PORTVBE_30@@ V at +30 dBm (rating 3 V) and far more above it | Gain or noise degradation of the port transistors from overloads above 1 W | Nothing above +30 dBm is claimed. A diode per port would fix it and is not fitted |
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
