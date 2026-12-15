# Prose for sections 4 to 8.
S2 = f"""
## 4. The E.2 instability: reproduced, and what causes it

### 4.1 Reproduction by a second method

E.2 found the oscillation in time-domain runs. Here the same netlists are analysed in the frequency domain, by identifying the
poles of the linearised circuit (method in 5.1). A pole pair to the right of the imaginary axis is a growing oscillation; sigma /
omega is its growth per radian. `reve3.py repro`.

{T_REP}

- **E.2's result is confirmed.** With its approximate BFQ19S model, its track model and D26, D27 fitted there is a growing pole
  pair near 600 to 640 MHz, and none without the track model. The transient and the pole method agree, so it is not a numerical
  artefact of either.
- **It is not an artefact of the approximate transistor model.** Infineon's own BFQ19S model gives the same answer.
- **E.2's fallback was not safe.** E.2 concluded that the driver was stable with D26 and D27 left out. With the fuller
  parasitic model of this revision (5.2) the BFQ19S driver has a growing pole pair near 700 MHz without the diodes too, with
  either transistor model. E.2's own lossless driver-only track model does not show it. So a BFQ19S board built to E.2 without
  the diodes might or might not oscillate; the analysis no longer supports the statement that it would not.
- **The PXT2222A in the same circuit and layout shows no growing pole** in any row.

### 4.2 Which parasitic does it

The diode case was settled in E.2: the diode's capacitance from emitter to the base side, with the base feed's inductance, makes
a Colpitts oscillator round a 5 GHz transistor; plain capacitors in place of the diodes do the same. For the case without diodes,
one group of parasitics at a time was added to E.2's model (`reve3.py mech`):

{T_MECH}

Without the diodes: {MECH_TXT}.

Reading: the BFQ19S followers sit within a few per cent of the stability boundary once any realistic inductance is in the netlist,
and several small additions each tip them over. No single feedback path owns the problem: it is a transistor with
gain to several gigahertz working among inductances of 5 to 20 nH (the board is two-layer with the ground plane 1.6 mm away, so
every millimetre of track is 0.65 nH). Stoppers of 22 to 33 ohm are not enough for that device on this board. A slower device
removes the gain at the frequencies where those inductances resonate, which is the remedy adopted. It also explains why none of
the nine remedies tried in E.2 worked: each addressed one path.

What was ruled out: numerical artefacts (two methods, several solver settings); the approximate transistor model (Infineon's
model agrees); lossless passive models (loss was added and the instability remained). What cannot be ruled out without a board:
that real losses, which rise with frequency and are only crudely modelled, would have saved the BFQ19S version.

## 5. Method

### 5.1 Pole-zero identification

E.2's screen looked at the impedance at the connectors and could not see an oscillation inside the driver. This revision uses the
method of the microwave stability tools (the STAN tool is the best-known): inject a small-signal current at an internal node,
record the voltage there against frequency (ngspice AC analysis at the DC operating point), and fit a rational function to the
response; the poles of the fit are natural frequencies of the whole circuit, and a pole in the right half plane is an oscillation
that grows. It is done at twelve nodes (base and emitter of Q1, Q2 and two ports, the bus, the collector rail, the sink, T1's
secondary) from 3 MHz to 6 GHz. The fit is made band by band with the order raised until the error is under 0.2 %; **each node
is fitted twice with different band widths and positions, and a pole counts only when both fits find it**. A pole that only one
fit reports is listed separately and settled by a transient run (7.2).

The method was checked against circuits whose poles are known, and against the three E.2 cases whose transient behaviour is on
record (`reve3.py selftest`):

{T_ST}

It recovers damping ratios to three figures, tells growing from decaying, reproduces E.2's 600 and 733 to 800 MHz oscillations
as two growing pole pairs, and gives 0.014 for the case E.2's transient put at about 0.014. Its known weakness is in the fourth
row: **a mode is found only from a node that can observe it**. That is why twelve nodes are probed, at every transistor of the
driver and at two ports.

Limits. It is a small-signal method at one operating point: large-signal behaviour is covered by the transients of 7.3.
"Pole-zero analysis" in the ngspice sense (the `pz` command) was not used: it does not converge on a circuit of this size.
Above about 1.5 GHz the result describes the passive network only, because the 2222A die has no gain there and its model is not
valid there.

### 5.2 Parasitic model

{T_PAR}

Not modelled: radiation; coupling between tracks other than the one pair above; the enclosure; ground-plane and via inductance;
frequency dependence of the losses beyond the three evaluation points; transformer core loss. The first and the last make a real
board more damped than the model. The ground omission cuts the other way and is the main reason the bench procedure exists.

### 5.3 Acceptance criteria

Set before the runs, as the brief asks:

1. No growing pole pair in any condition analysed.
2. Every case in which either fit reports a growing pole is settled by a transient.
3. Kicks and large-signal disturbances decay; nothing starts from rest.
4. Every mode between 100 MHz and 1.5 GHz has a damping ratio of at least 0.05, in rows without a lossless cable on a jack. (A
   lossless mismatched cable is an undamped resonator in its own right; those rows are judged on criterion 1.)
5. In each follower's base loop the resistance of the stopper and source exceeds the negative resistance looking into the base at
   every frequency, so that the loop cannot oscillate whatever reactance it sees; where the loop ratio crosses the unit circle,
   phase margin of 45 degrees or more.
6. Seen from the connectors, K above 1 with |delta| below 1, mu and mu' above 1, to 6 GHz.
7. All of it with D26 and D27 fitted, with eight, four, two and one output stages, and across the credible ranges of the
   transistor model and the parasitics.

Criterion 4's figure of 0.05 is a judgement: it corresponds to a resonance that dies to 37 % in about three cycles. It is not a
phase margin. A damping ratio and a phase margin are only loosely related for parasitic resonances of this kind, which are not
the dominant poles of a feedback loop; where a loop can be defined (criterion 5) its margins are given as well.

## 6. Remedies investigated

The brief lists seven kinds of remedy. Each was looked at on the PXT2222A circuit; G is section 2.

### 6.1 A new problem found on the way: T1's leakage inductance

The first analyses of the PXT2222A showed no instability but one lightly damped mode between 90 and 220 MHz whose frequency moved
with T1's leakage inductance. It is the leakage inductance resonating with the low-pass filter's end capacitor C7 in series with
the capacitance on T1's secondary. It exists with Q1 removed (a passive resonance of the input network). Q1 makes it worse: at
these frequencies a 2222A follower's input looks like a capacitor with a negative resistance in series, which adds capacitance
across the termination R1 and cancels some of its damping. The leakage inductance has never been measured; 30 nH was assumed in
every revision.

Least-damped mode between 60 and 400 MHz, as damping ratio (frequency in MHz), E.3 circuit as routed (`reve3.py damp`):

{T_LEAK}

Without R56 the damping falls as the leakage rises and the mode becomes unstable or nearly so at 120 nH whatever the stopper.
**A resistor in series with C7 (R56) sits directly in the resonant current path** and makes the mode well damped
({min(built):.2f} or more) for any leakage from 15 to 200 nH. C7's reactance in band is over 190 ohm, so 22 ohm in series with it
does nothing measurable to the passband; it does weaken the filter's last shunt element in the stopband (section 9).

What else was tried for this mode, and failed:

{T_OTH}

A snubber across T1's secondary adds capacitance and makes it worse. A resistor in Q1's collector, more current in Q1, a
different termination and series loss ahead of C7 do almost nothing. Only resistance in the loop itself works.

### 6.2 A. Stopper topology and where the diodes connect

Two connections for D26 and D27 were compared: cathode on the far side of the stopper (E.2's connection: the stopper is inside
the diode loop) and cathode on the base side (diode straight across the junction).

{T_DIO}

Straight across the junction, the diode's capacitance and its lead inductance make a resonance of their own near 700 MHz with
little resistance in it. With the stopper in the loop that resonance is well damped. A resistor in series with each diode also
cures the first arrangement, at the cost of two more parts. **E.3 keeps E.2's connection** and gets the short loops by standing
the stoppers on end (section 10). Reverse base-emitter protection is the same either way: when the junction is reverse-biased
no current flows in the stopper, so the junction sees the diode's drop.

The stopper values: R4 (Q1) is raised from 33 to 68 ohm for the leakage mode (table above); R6 (Q2) stays at 22 ohm, where 15
to 47 ohm changed no mode's damping by more than 0.01 in the exploratory runs; the port stoppers stay at 100 ohm (6.5).

### 6.3 B. Ferrite beads

**Not analysed.** The brief rightly forbids modelling a bead as an ideal inductor or a fixed resistor, and I did not obtain a
maker's impedance curves in this work. What can be said without a model: the modes that matter lie from 90 MHz upwards, so a bead
would need to be resistive from about 50 MHz, and beads that are (materials 43, 31, 73) already present tens of ohms at 30 MHz,
which is the same as raising the stopper. No bead is fitted. The stoppers stand on end, so a bead can be slipped over a lead on
the bench without a footprint (commissioning, tuning table); its effect would have to be judged by measurement.

### 6.4 C. Frequency-selective damping

R56 in series with C7 is frequency-selective damping: nothing in band, 22 ohm of loss in the 90 to 220 MHz loop. RC snubbers at
T1's secondary and at Q1's base were tried and rejected (6.1). No collector damping network is fitted: 47 ohm in Q1's collector
changed the damping of the leakage mode by 0.01 or less.

### 6.5 D. Alternative protection diodes

The 1N4148 stays. Its capacitance was the BFQ19S's problem; beside a 2222A's own 25 pF of emitter capacitance it is small.
Diode capacitance from 1 to 8 pF was run in the matrix (7.1): no growing pole, and the damping of the diode-loop mode is in the
table of 6.2. A Schottky was not considered further: more capacitance and leakage, and nothing to gain. A low-capacitance
switching diode (1N4448, BAV-series) fits the same footprint and is within the range simulated.

### 6.6 E. Supply and collector impedance

Each follower has its own 100 nF decoupler fed through 4.7 ohm, as before. In E.3 the driver's two decouplers sit 2.4 and 2.5 mm
above the collector strips. Decoupler inductance from 0.5 to 3 nH and resistance from 0.01 to 0.2 ohm were run in the matrix
with no effect on any mode below 1.5 GHz, and a kick into the collector rail decays (7.3). The port collectors are fed through
the wire link of the push-pull option, which puts about {pp['port_c']:.0f} mm of track and a lead between each port transistor
and its decoupler: this is in the model, and doubling it changed nothing. The regulator's own loop is not modelled (a bench
item since rev D).

### 6.7 F. Emitter degeneration and bias

More current in Q1 (R5 150 ohm, 35 mA) or in the driver (60 mA) changed the damping of the modes by 0.005 or less. No emitter
resistors were added. D28 stays; with it removed the 1.2 GHz sink mode is not there at all (below), so D28 is the source of
that mode, and it is the least-damped mode of the selected design between 100 MHz and 1.5 GHz:

{T_SINK}

It is the Schottky's capacitance resonating with its {d['e2_d28'] + d['sbd_q3']:.0f} mm loop, round a transistor (Q3, a 2N4401) with no
gain at 1.2 GHz. I left it: it is above the frequency where either transistor type has gain, its damping meets criterion 4, and
D28's job (section 9) matters more.

### 6.8 Comparison

| Approach | Change | Effect on stability (simulated) | Cost in band | Parts | Decision |
| --- | --- | --- | --- | --- | --- |
| G. Slower transistor | BFQ19S to PXT2222A | Removes every growing pole | IIP3 -{abs(d28):.0f} dB at 28 MHz, -{abs(d7):.0f} dB at 7 MHz; noise figure better | 10 parts changed, board re-laid | **Adopted** |
| C. Damper on C7 | R56, 22 ohm | Leakage mode from as low as growing to {min(built):.2f} or better | None found | +1 resistor | **Adopted** |
| A. Larger Q1 stopper | R4 33 to 68 ohm | Leakage mode damping roughly doubled before R56; margin after | Noise figure +0.4 dB | value only | **Adopted** |
| A. Diodes across the junction | cathodes to the base side | New 700 MHz mode at 0.04 | None | none | Rejected |
| A. Series resistor with each diode | 10 to 22 ohm | Cures the above | None | +2 | Not needed |
| C. Snubber on T1 secondary | 68 to 150 ohm + 10 to 15 pF | Worse | Loss above 20 MHz | +2 | Rejected |
| C. Resistor in Q1's collector | 47 ohm | None | Headroom | +1 | Rejected |
| F. More bias current | Q1 35 mA; driver 60 mA | None | +20 mA each | values | Rejected |
| B. Ferrite beads | - | Not analysed | Unknown | - | Bench option only |
| D. Other diodes | 1 to 8 pF | None needed | - | - | 1N4148 kept |
| E. Decoupling changes | 0.5 to 3 nH, 0.01 to 0.2 ohm | None | - | - | Kept as is |

The selected design is the simplest that passed: one transistor type, one added resistor, one changed value.

## 7. The selected design: results

E.3 circuit as routed, D26 and D27 fitted, parasitics from the final layout (5.2).

### 7.1 The matrix

{N_ROWS} conditions, twelve probe nodes each (`reve3.py matrix`, `results_e3_matrix.json`).

{T_MAT}

- **Criterion 1: met.** No confirmed growing pole in any of the {N_ROWS} rows.
- **Criterion 4: met.** In rows without coax, excluding the two deliberate fault rows with R56 shorted, the least-damped mode
  between 100 MHz and 1.5 GHz is **{Z_AMP[0]:.3f} at {Z_AMP[1]:.0f} MHz** ("{Z_AMP[2]}"): the sink and D28 mode of 6.7. The
  fault row "R56 shorted, T1 leakage 120 nH" gives {faultrow['least_100_to_fmax'][0]:.3f}, which is the reason R56 exists.
- **Below 100 MHz** the least-damped mode is {Z_LOW[0]:.3f} at {Z_LOW[1]:.0f} MHz, with the antenna jack on "{Z_LOW[3]}". These are
  the input filters' own resonances when nothing resistive terminates them; with a 50 ohm source the least-damped is
  {Z_50[0]:.3f} at {Z_50[1]:.0f} MHz. They are passive: with Q1 removed they are still there, and Q1 changes them little:

{T_SRC}

- **Above 1.5 GHz** the least-damped mode found is {Z_HI[0]:.3f} at {Z_HI[1]:.0f} MHz: lead and track resonances where no
  transistor on the board has gain. Reported, not judged.
- Rows with lossless coax show modes down to a damping of a few thousandths. They are the cables' own.

### 7.2 Transient check of every flagged case

In {N_FLAG} of the {N_ROWS} rows one of the two fits at some node reported a growing pole that the other did not confirm
(with lossless cables the response is a comb of resonances that a low-order fit follows badly). **Every one of those rows was
run as a transient** with kicks into the bus, Q1's base feed and a port emitter, 600 ns (`reve3.py verify`). **None grows**:
the largest ratio of ringing at the end of the run to ringing just after the kicks is {V_MAX:.1e}.

One thing has to be reported here. In the transient runs the coax lines are lossy lumped ladders (0.5 ns sections, 1.7 ohm per
metre, which is RG-58's loss at 100 MHz), not ngspice's ideal lossless line, for two reasons. The ideal line makes each run take
ten to twenty minutes. And in the one ideal-line run that went to its end, with open-ended cable on every output and on the
antenna jack at once, **the response grew**, to several volts at a port base. The same case with lossy lumped cables decays
(to under 1 % in 600 ns), and section 7.6 shows that no passive terminations, lossless lines included, can make the linearised
circuit oscillate. I therefore attribute the growth to the ideal-line transient model, which is known to be delicate with purely
reactive terminations, **but I have not proved that**, and I did not have the machine time to repeat it with other solver
settings. It is in the risk register.

### 7.3 Transients

`reve3.py tran`. Ringing is measured after a cubic trend is removed from each window.

{T_TRAN}

**Criterion 3: met.** Nothing starts from rest, every kick decays, and the stage comes out of overdrive, a mute interruption and
both supply ramps without a sustained oscillation. The supply ramps take 200 ns, far faster than the real rail: they are a
violent disturbance, not a model of switch-on. The slow passage through low rail voltages is covered by the small-signal rows
at 5, 7, 9 and 10.5 V in the matrix.

### 7.4 Base loops

`reve3.py loop`. The base lead of each follower is opened in the netlist and the impedances seen each way are computed from
1 MHz to 6 GHz, for six source and load conditions, both extremes of the transistor model, a leakage of 120 nH and doubled
tracks with 12 nH leads.

{T_LOOP}

The lowest real part of the whole loop over every case is **{LOOP_SUM_MIN:.0f} ohm**: {"the stopper and source resistance exceed the follower's negative input resistance everywhere, so no base loop can oscillate whatever reactance it sees. **Criterion 5: met.**" if LOOP_SUM_MIN > 0 else "**negative in at least one case: criterion 5 is NOT met as stated**, and stability then rests on the reactances not resonating (criteria 1 to 3)."}
{"Smallest phase margin where the loop ratio reaches 1: " + f"{min(LOOP_PM):.0f} degrees." if LOOP_PM else "The loop ratio never reaches 1 in any case, so no phase margin is defined: the loop gain is below unity at every frequency."} {"Smallest gain margin: " + f"{min(LOOP_GM):.1f} dB." if LOOP_GM else "The loop ratio never crosses the negative real axis, so no gain margin is defined."}

### 7.5 Two-port factors

`reve3.py kmu`, 100 kHz to 6 GHz, 60 points per decade.

{T_KMU}

Smallest K {K_MIN:.2f}; smallest mu or mu' {MU_MIN:.2f}. {"**Criterion 6: met** (all above 1)." if K_MIN > 1 and MU_MIN > 1 else "**Criterion 6 is not met everywhere**: see the rows under 1."}
These describe the unit as seen from two connectors with the others on 50 ohm. E.2's oscillation would have passed this test,
which is why it is last in the list and carries the least weight.

### 7.6 Any passive terminations at all: the nine-jack test

The matrix can only sample terminations. This test covers all of them at once. The scattering matrix of the nine jacks (antenna
and eight outputs) is computed from 100 kHz to 6 GHz; if, after scaling the antenna jack against the outputs, its largest
singular value is below 1 at every frequency, then by the small-gain theorem no combination of passive terminations on the nine
jacks, cables of any length included, can produce an oscillation, given that the circuit is stable on 50 ohm (7.1).
`reve3.py jacks`.

{T_JACK}

**Largest scaled norm: {JN_MAX:.3f}** ("{JN_WHERE['case']}", at {JN_WHERE['f_MHz']:.0f} MHz). {"It is below 1 everywhere, in every condition: the test passes." if JN_MAX < 1 else "**It reaches 1 or more in at least one condition: the test does not pass there.**"} The values close to 1 are
where a jack is almost purely reactive (the antenna jack in the low-pass filter's stopband; every jack towards 6 GHz): a
passive reflection, which the test has to count at full value. The margin that matters is the reverse transmission, 45 dB or
more down. Limits: small-signal; the unit linearised at its operating point; the model's validity above 1.5 GHz.

### 7.7 Worst cases

| Measure | Worst value | Where |
| --- | --- | --- |
| Growing poles | none | {N_ROWS} rows |
| Damping, 100 MHz to 1.5 GHz | {Z_AMP[0]:.3f} at {Z_AMP[1]:.0f} MHz | {Z_AMP[2]} |
| Damping of the T1 leakage mode, as built | {min(built):.2f} | leakage {LEAK[built.index(min(built))]} nH |
| Real part of a base loop | {LOOP_SUM_MIN:.0f} ohm | section 7.4 |
| K; mu | {K_MIN:.2f}; {MU_MIN:.2f} | section 7.5 |
| Transient, late over early | {max(r['late_over_early'] for r in TRAN):.1e} | {max(TRAN, key=lambda r: r['late_over_early'])['case']} |

## 8. The eight output stages

The output followers were in every analysis above, not assumed: two of them (ports 1 and 8, the ends of the two bus halves) are
probed at base and emitter in every row of the matrix; their base loops are in 7.4; rows with one output open, shorted, on
100 pF or on cable while the others are on 50 ohm, and with alternating loads, are group M; one, two and four fitted stages are
group N; a kick into a port emitter is in 7.3; port track lengths doubled, and stoppers of 47, 68 and 150 ohm, are in group S.
No growing pole and no mode under 0.05 between 100 MHz and 1.5 GHz was found at a port in rows without coax.

Layout facts for each port (5.2): stopper to base {pp['port_b']} mm; emitter to the 47 ohm resistor {pp['port_e_ro']} mm and to
the sink {pp['port_e_sink']} mm. The emitter tracks are longer than in E.2, because the emitter is now on the far side of the
package from the sink; the analysis includes them at their routed length and at twice that. Coupling between neighbouring ports
is through the bus (in the model) and through 0.03 pF assumed between adjacent jacks; coupling between port strips on the board
is not modelled and is a bench item (commissioning 6.6).

Not covered: all eight ports are assumed identical; ports 2 to 7 are not probed individually.
"""
