# AMC-21-architecture multicoupler: revision C

> **Superseded in part by revision C.1.** See [amc21-revC1.md](amc21-revC1.md) for the current supply (section 4 here), enclosure (7), bring-up (9) and open items (10). The connector plate, C18 footprint and regulator output network described below were corrected there.

Single 8-port board, 212 x 141.6 mm (outline unchanged from revision B). Amplifier architecture unchanged: 1:2 transformer,
two followers, low-impedance bus, one follower with a current-sink load per output.

**Status: simulated design, never built.** Every performance figure below is a simulation result from approximate device
models and assumed parasitics. None is a measurement.

Tools used: KiCad 7.0.11 (pcbnew Python, `kicad-cli`), ngspice 42, Freerouting 1.9.0, Python 3 with matplotlib 3.11 and
schemdraw 0.23. KiCad 7 has no command-line ERC, so KiCad's own ERC was **not run**; see "Checks".

## 1. Review findings

| Finding | Verdict | What was done |
| --- | --- | --- |
| ERC conflict: PWR_FLAG on VCC and U1's power-output pin | **Confirmed.** `D.flags` put a flag on VCC, which the regulator symbol already drives | Flag removed. `check.py` now fails on any net with both a flag and a power output (tested by putting it back) |
| Starved thermal relief at C20's ground pad | **Not reproducible in KiCad 7.0.11** (its DRC reported none), but accepted: it depends on how each version fills the pour | C20, C21 and U1 ground pads are now joined to the pours solidly, no spokes. Needs a hotter iron on those three pads |
| "Library not found" DRC notices | **Environment only**: no global footprint table when KiCad runs headless | The project `fp-lib-table` now lists the standard libraries it uses. The edge-connector outlines moved to the fab layer in the library itself, which removed the 11 "does not match library" notices. DRC is now 0 items with nothing filtered |
| Relay normally-closed / normally-open sense unverified | **Consistent with KiCad's `Relay:EC2-xNU` symbol** (3 and 10 closed when released, 5 and 8 when energized; 4 and 9 common), which cites the KEMET datasheet. I could not read the datasheet's own drawing | Wiring unchanged. Confirm on one relay with a meter before soldering four (bench item) |
| LM2940 output capacitor | **Fault.** The datasheet wants 22 uF minimum with ESR between 0.1 and 1 ohm. C20 was a general-purpose ECA part with no ESR figure | C20 and C22 are now Panasonic EEU-FR1E470: 0.30 ohm at 100 kHz and 20 C (1 ohm at -10 C), same 5 x 11 mm, 2.0 mm footprint |
| LM2940 headroom from 13.8 V | **Marginal in revision B.** Schottky, polyfuse and two chokes left about 13.0 V at the regulator, 1.0 V above the output | Series Schottky removed and a lower-resistance polyfuse fitted: about 13.4 V at the regulator. See section 4 |
| TVS clamping | **Partly a fault.** P6KE18CA clamps at 25.2 V maximum at 24 A. The LM2940 is rated to 26 V operating and 45 V transient, but C18 was a 25 V part | C18 is now 35 V. The TVS is now the unidirectional P6KE18A so it also handles reverse polarity |
| Polyfuse footprint | **Fault.** RXEF075 is 10.2 mm wide; the footprint is 7.4 x 3.0 mm | RUEF090 fitted: 7.4 x 3.0 mm, 5.1 mm leads, which is what the footprint was |
| Barrel jack footprint | **Confirmed correct** against the Same Sky PJ-102AH drawing (09/12/2024): pins 6.0 apart on the axis, third pin 3.0 ahead and 4.7 to the side. Slots were 1 x 3 mm against the recommended 1.0 x 1.6 | New project footprint with 1.1 x 1.7 mm slots. Jack moved 2.4 mm outward so its face is level with the BNC panel plane; in revision B it sat 2.4 mm behind the panel and a plug would not have seated fully |
| Choke footprint | **Confirmed.** Bourns RLB0914-101KL is 8.7 mm diameter with 5.0 mm leads; the footprint is 10 mm with 5.0 mm leads | No change |
| C18 footprint | **Mismatch.** ECA-1EM101 is a 6.3 mm can with 2.5 mm leads on an 8 mm, 3.5 mm footprint | The 35 V part (ECA-1VM101) should be the 8 x 11.5 mm case that fits; I did not retrieve its drawing, so confirm it |
| Pad cannot protect the clamp from distortion | **Confirmed** by simulation: with the pad in, revision B's clamp still sees the full antenna level | Pad moved ahead of the clamp. See section 3 |
| Simulation used an ideal reference and supply | **Confirmed** | Modelled. See section 5 |

## 2. Front panel

**J7 is now a keyed 2x5 shrouded header. It is not compatible with the revision B six-pin harness.**

| Pin | Net | Goes to |
| --- | --- | --- |
| 1 | GND | Ground bus: centre lug of all four toggles, POWER LED cathode |
| 2 | LEDA | POWER LED anode (R13 3.3k from the relay supply) |
| 3 | KC1 | S1 ANT end lug, and ANT B LED cathode |
| 4 | LA1 | ANT B LED anode (R19 3.3k) |
| 5 | KC2 | S2 ATT end lug, and ATT LED cathode |
| 6 | LA2 | ATT LED anode (R20 3.3k) |
| 7 | KC3 | S3 AM REJECT end lug, and AM REJECT LED cathode |
| 8 | LA3 | AM REJECT LED anode (R21 3.3k) |
| 9 | KC4 | S4 HPF end lug, and HPF LED cathode |
| 10 | LA4 | HPF LED anode (R22 3.3k) |

A 10-way ribbon puts each function's two wires next to each other. Wiring diagram: `hardware/amc21/panel/panel_wiring.png`.

- **How it works.** Each toggle grounds a coil return. Each status LED is across its relay coil: anode to the relay supply
  through its own resistor on the board, cathode to the switched coil return. All five resistors are on the board, so the
  panel carries only switches and LEDs and no wire on the ribbon is an unlimited supply.
- **Indication.** The LEDs show the commanded state. They do not sense RF contact closure.
- **Defaults.** All levers down: antenna A, pad bypassed, both switched filters bypassed, no coil current. The low-pass is always in.
- **LED current.** (13.4 - 2.0) / 3.3k = 3.5 mA nominal; 3.2 to 3.9 mA over 12.8 to 14.6 V at the relay supply and 1.9 to 2.2 V LEDs.
- **Resistor dissipation.** 49 mW worst case in a 0.25 W part.
- **Relay release.** The flyback diode holds the coil return one diode drop above the supply, so the LED sees about 0.7 V reverse. LEDs are rated 5 V.
- **Off state.** Both LED ends sit at the relay supply through the resistor and the coil: zero volts, zero current, no glow.
- **Coil voltage.** About 13.4 V on a 12 V, 1028 ohm coil (13 mA). Must-operate is 9 V. KEMET gives the maximum coil voltage only as a curve, which I could not read: bench item.
- The bias-reference LED D9 and VREF go nowhere near the panel; `check.py` fails if VREF reaches a connector.

**Hardware**

| Item | Part | Verified |
| --- | --- | --- |
| Toggles, 4 | C&K 7101SYZQE, SPDT on-none-on, solder lug | 1/4-40 bushing, 6.35 mm hole, body 12.7 x 6.86 mm (distributor data) |
| LED clips, 5 | Kingbright RTC-31 | 4.4 mm hole, panel up to 3 mm (distributor data) |
| LEDs | Kingbright 3 mm: WP710A10ID red; green and yellow from the same family | Green and yellow part numbers are candidates, not checked |
| Header and socket | Wurth 61201021621 / 61201023021 or equivalent 2x5 2.54 mm | Candidates, not checked |

**Panel drawing:** `hardware/amc21/panel/front_panel.png` and `.pdf`. Toggles at 85, 120, 155 and 190 mm from the left edge,
28 mm up; LEDs above them at 46 mm; POWER LED at 45 mm. Lever up = relay energized = LED lit.

## 3. Pad ahead of the clamp

Order is now: gas tube at each jack, K1 antenna select (unused antenna still loaded by R14), **K2 pad, then the clamp**,
K3 band-stop, K4 high-pass, low-pass, T1. The clamp strings hang directly on the K2-to-K3 link.

Simulated two-tone test, 7.0 and 7.2 MHz, third-order product at an output:

| Level at the jack, per tone | Pad out | Pad in, revision C | Pad in, revision B order |
| --- | --- | --- | --- |
| 0 dBm | -80 dBm | -110 dBm | -109 dBm |
| +10 dBm | -32 dBm | -81 dBm | -67 dBm |
| +14 dBm | -10 dBm | -68 dBm | -30 dBm |

Below about 0 dBm per tone the clamp contributes nothing either way. Above it, the clamp dominates with the pad out, and
the new order is 14 dB better at +10 dBm and 38 dB better at +14 dBm with the pad in.

**Trade-offs**

- With the pad in, the pad resistors now take the antenna power before the clamp limits it. The input shunt and series
  arms are each two 0.25 W resistors in parallel (191 || 191, 143 || 143). Simulated at +30 dBm continuous, 7 MHz: 258 mW
  in each input shunt resistor (just over rating), 168 mW in each series resistor. **Continuous limit with the pad in:
  about +29 dBm (0.8 W).**
- With the pad out the clamp sits on the antenna as before: at +30 dBm, 77 mA average per string and 270 mA peak, inside 1N4148 ratings.
- Between those levels and the 90 V gas tubes nothing limits power. A nearby transmitter can deliver more than 1 W into a
  receive antenna, so this needs deciding at the bench, not here.
- The unused antenna's 51 ohm load (R14) is one 0.25 W resistor: +24 dBm continuous.
- At +30 dBm with the pad out the transformer primary reaches 4 V peak. What that does to Q1's base-emitter junction was not analysed.

## 4. Supply

`jack -> F1 RUEF090 -> D11 P6KE18A to return -> L9 / L10 100 uH -> C18, C19 -> U1 LM2940CT-12 -> C20, C21`

| Item | Value |
| --- | --- |
| Board current from 12 V (simulated) | 332 mA nominal; 270 to 410 mA over the bias spread in section 5 |
| Relays | 13 mA each, 52 mA with all four energized |
| Indicators | 3.5 mA each, 17 mA with all five lit |
| Regulator ground current | 10 to 30 mA assumed; the datasheet gives no figure this close to dropout (bench item) |
| Total at the jack | about 350 mA with everything off, 420 mA with everything on, up to about 500 mA at the high-bias corner |
| Drops at 420 mA | polyfuse 0.03 to 0.05 V (0.09 V after a trip), two chokes 0.24 V maximum, jack and wiring about 0.1 V |
| Voltage at the regulator | about 13.4 V from 13.8 V (13.0 V in revision B) |
| Dropout | 0.11 V typical at 100 mA and 0.5 V typical at 1 A from the datasheet; I take 0.4 V as a working maximum at 350 mA |
| Lowest supply that still regulates | about 12.8 V at the jack |
| Regulator dissipation | 0.5 to 0.8 W at 13.8 V, about 1.2 W at 15 V. Fit a small clip-on TO-220 heatsink |

- **TI recommends the input be at least 2 V above the output for full regulation.** At 13.8 V this design has 1.4 V. It
  will regulate, but line rejection will be below the datasheet figure. Use a clean linear 13.8 V supply and measure rail noise.
- **Reverse polarity** is now handled by D11 conducting forward and tripping F1, which removed the 0.4 V Schottky drop.
  Downstream sees about -1 V until the fuse opens. A supply that cannot deliver 1.8 A will sit there with D11 dissipating 1 to 2 W.
- **Sustained overvoltage is not protected.** D11 starts conducting between 17.1 and 18.9 V. A 19 V supply would cook it
  before the polyfuse trips. Do not connect more than 15 V.
- **Output capacitor.** 47 uF, 0.30 ohm sits in the middle of the 0.1 to 1 ohm window at room temperature. It reaches the
  1 ohm limit at -10 C, so this is an indoor design. C22 at the far end of the rail is the same part behind about 0.1 ohm of trace.
- **Startup** was not simulated.

## 5. Simulation changes

`sim/amc21/mc2.py` now builds, by default:

- the real reference: R12 from the 12 V rail into red LED D9, loaded by all nine sink bases through their 100 ohm resistors;
- the sink emitter resistors as fitted (33 and 27 ohm);
- the regulator's output impedance, C20 to C23 with ESR and lead inductance, and the VCC rail as a tapped line with one tap per port;
- the 10 dB pad, and each relay as contact resistance and inductance when closed and capacitance when open.

**Assumptions, all in one block at the top of `mc2.py`:** relay contact 50 mohm + 4 nH closed, 1 pF open, 2 pF per switched
node; LED curve fitted to 2.0 V at 20 mA with about -2 mV/K; rail 0.61 mohm and 0.55 nH per mm; regulator 60 mohm rising
as 5 uH. Transistor models are unchanged and still approximate.

**Reference.** With R12 at 2 k the sink bases took about a third of the LED's current. R12 is now 1.5 k.

| | Nominal | Over LED -0.10 / +0.20 V, 2N4401 gain 80 to 300, rail 11.4 to 12.6 V |
| --- | --- | --- |
| VREF | 1.81 V | 1.68 to 2.03 V |
| Port current | 32.4 mA | 27.8 to 38.9 mA |
| Driver (Q2) current | 39.2 mA | 33.5 to 47.2 mA |
| Board power | 3.95 W | 3.2 to 4.9 W |

The LED's forward voltage is the largest term (29 to 37 mA across its range), then transistor gain (31.5 to 34 mA). All
eight ports share the reference, so they track each other. From 0 to 50 C the port current moves 0.2 mA. If VREF measures
outside about 1.75 to 1.90 V, try another LED or change R12.

**Switch combinations** (gain to one output; full table in `sim/amc21/results_revc.txt`):

| State | Gain | Input return loss |
| --- | --- | --- |
| Everything bypassed | -0.8 dB, 0.5 to 30 MHz; -1.3 dB at 50 MHz | 18 dB or better to 30 MHz, 12 dB at 50 MHz |
| Pad in | -10.9 dB | 35 dB or better |
| High-pass in | -30 dB at 1 MHz, -1.2 dB at 1.8 MHz, -0.9 dB above | 15 dB or better from 1.8 MHz |
| Band-stop in | -44 dB at 1 MHz, -4.9 dB at 1.8 MHz, -1.0 dB from 3.5 MHz | 13 dB at 3.5 MHz, 17 dB or better above; reflective in and near the stopband |
| Both filters in | -67 dB at 1 MHz, -5.3 dB at 1.8 MHz, -1.0 dB from 3.5 MHz | 13 dB or better from 3.5 MHz |

With the pad in, every combination shows 20 dB or better return loss, because the pad isolates the filters from the antenna.

**Other results**

- Supply realism changed little: adjacent-port isolation 68 dB at 100 kHz (70 dB with an ideal supply) and 66 dB at 30 MHz (unchanged). Still plan on 50 dB from a real board.
- Intercepts with the pad out: IIP3 +39.6 dBm, IIP2 +63 dBm at 7 MHz, as before.
- Noise figure 10.5 dB pad out, 20.6 dB pad in.
- Stability screen (real part of port and input impedance, 100 kHz to 10 GHz, five load cases): positive in every case, with and without the front end. The transient kick test passed for three configurations; for "front end, everything bypassed" the run did not converge and has no result.

**Relay connectivity.** `check.py` now steps through all 16 switch combinations on the exported netlist (368 assertions):
selected antenna to the pad, the other antenna to its load, each network either in the path or lifted at both ends with
its bypass closed, and the stated defaults when released. It also checks coil, flyback-diode and indicator wiring and the J7 pinout.

## 6. Board changes

- Clamp diodes moved to the K2-to-K3 link, snaked so both strings start and end on it. That link is now straight and on the top layer (it was 21 mm on the bottom).
- K1 and K2 coil lines run along the top edge on the top layer so they do not cut the ground plane under the input chain.
- J7 and the five indicator resistors sit on the top edge between K3 and K4.
- Two more pad resistors (R18, R23); D10 removed; mounting hole MH6 moved from (60, 8) to (38, 8) mm.
- 233 parts in the schematic: 206 to fit, 16 push-pull option parts, the rest test points, fence pads and holes.
- RF trace lengths are in `hardware/amc21/routing_summary.txt`. No signal vias. The bottom layer carries 21 mm of track in total: 5 mm of the pad's bypass link, 4 mm at Q1's emitter, and two 6 mm DC links.
- All eight ports are still laid from one copper template and are identical.

## 7. Enclosure

Board-mounted connectors on two adjacent edges rule out most ready-made boxes: the board cannot enter round holes in two
walls at once, and die-cast boxes have corner bosses where the board's corner needs to be. What works:

- **Hammond 1444-12825** aluminium chassis, 305 x 203 x 64 mm, 1.3 mm wall, used open side up, with the **1434-22** plate as the lid.
- Outputs go through eight 12.9 mm holes in the rear wall.
- The antenna-jack wall gets one rectangular window. A 1.5 mm aluminium plate, on the inside, carries the two antenna BNCs
  and the DC plug hole. It goes onto the BNCs first, slides along the wall as the board is pushed back into the rear
  holes, and is then screwed to the wall.
- Six M3 x 6 mm metal standoffs bond the board ground to the floor. BNC nuts bond the rear wall and the plate.
- **Seen from the front panel, the antenna and DC jacks are on the right-hand side and output 1 is at the rear right.**
- The board outline did not change. The chassis leaves 86 mm spare on the left and 57 mm between the board and the front panel.

Drilling drawing: `hardware/amc21/panel/chassis_drilling.png` and `.pdf`. Only the chassis's catalogue outside size is
verified. Its lip width, corner tabs and bend radii are not, so offer the board up to the real chassis before drilling.

## 8. Checks

| Check | Result |
| --- | --- |
| `check.py` rules, schematic against simulation, relay states | PASS. 233 components, 137 nets, 508 pin connections; 173 simulation elements matched; 368 switching assertions |
| `check.py` fault injection | Six deliberate faults (swapped relay contacts, flag on VCC, reversed flyback diode, shared LED resistor, clamp on the wrong net, wrong pad value): all caught |
| `check_pcb.py` board against schematic | PASS. 508 pads on the right nets, 0 unrouted |
| KiCad 7.0.11 DRC | 0 violations, 0 unconnected, 0 footprint errors, nothing excluded |
| Placement | 0 courtyard overlaps, 0 parts over the edge other than the eleven edge connectors |
| KiCad ERC | **Not run.** No command-line ERC in KiCad 7. Run it in the GUI (KiCad 8 or later also has `kicad-cli sch erc`) |
| KiCad 10 DRC | **Not run.** The reviewer's C20 finding was fixed by construction, not re-tested in KiCad 10 |

The autorouter is not deterministic. `best_of.sh` routed three times (scores 396, 422, 430) and kept the best.

## 9. Bring-up

Leave the push-pull parts (Cx2, Rx7) out throughout. Fit a wire link at Rx4 and 100 ohm at Rx6.

1. **Bare board.** Check for shorts from VCC, UIN and VREF to ground. Check one relay's contacts with a meter: 3-4 and 9-10 closed with no power.
2. **Supply only.** Fit J6, F1, D11, L9, L10, C18, C19, U1, C20, C21, C22, C23. Bench supply at 13.8 V, limited to 100 mA.
   Expect 12.0 V (11.4 to 12.6) on TP1 and under 30 mA. Look at TP1 on a scope for oscillation. Drop the supply to find
   where regulation is lost (expect about 12.5 V unloaded). Reverse the supply briefly at a 2 A limit: F1 should trip.
3. **Reference.** Fit R12, D9, C17. TP2 should read about 1.85 V with no sinks fitted.
4. **Relays and panel.** Fit K1 to K4, D12 to D15, R13, R19 to R22, J7, and wire the panel. Each toggle should click one
   relay and light one LED; all down should draw no coil current. Measure coil voltage.
5. **Front end, passive.** Fit the gas tubes, R14, pad, clamp, filters and low-pass, but not T1. Put 50 ohm across the T1
   primary pads and sweep jack to that point on the VNA in each of the eight pad / filter states. Trim the toroids. Compare with section 5.
6. **Followers.** Fit T1, R1 to R9, C14 to C16, C24, Q1, Q2, Q3, R10, R11. Raise the current limit to 150 mA. Expect Q1 emitter
   (TP4) about 5.2 V (13 mA in R5), Q2 emitter (TP3) about 4.4 V, and 1.07 V across R8 (39 mA). Check TP3 for oscillation with the input open, shorted and on an antenna.
7. **One port.** Fit port 1 only. Expect about 5.6 V on the emitter and 1.08 V across R115 (32 mA); 28 to 39 mA is within the predicted spread.
   Re-measure TP2: about 1.8 V. Terminate OUT 1 and measure gain (expect about -1 dB), then output return loss.
   Check for oscillation with OUT 1 open, shorted and on a few metres of open cable.
8. **Remaining ports,** one at a time, watching supply current rise about 34 mA each. Final total about 350 mA. Check U1's tab temperature.
9. **Measurements that decide whether the design is right:** port-to-port isolation, two-tone IIP3 and IIP2 with the pad out
   and in, noise figure, and gain flatness from 100 kHz to 30 MHz (the low end depends on T1).

## 10. Still to be measured or fitted

**Bench**
- Everything in bring-up step 9. No intercept, isolation, noise or stability figure here is measured.
- T1: inductance per turn, low-frequency distortion, and whether the small core is enough.
- Stability with real cables and receivers on the ports.
- VREF and bias currents against the predicted ranges.
- Regulator behaviour with 1.4 V headroom: rail noise, ground current, tab temperature, startup.
- Relay coil voltage against KEMET's maximum; relay contact sense; open-contact isolation of the bypassed filters.
- How much continuous RF the input should be asked to survive, and Q1's stress at that level.
- Filter alignment (all toroids are trim-on-the-VNA).

**Physical fit**
- The chassis against the drilling drawing: lip width, corner tabs, whether the board drops in as described.
- BNC bushing length through 1.3 mm of wall (rear) and 1.5 mm of plate.
- C18 in the 35 V part; the T1 core on its pads; T50 toroids standing in their footprints; film capacitors; SOT-89 pads; the TO-220 heatsink beside C20.
- Toggle lug orientation and the keyway washer.

**Not checked**
- Stock and exact part numbers marked "candidate" in the BOMs (film and C0G capacitors, green and yellow LEDs, header, socket).
- BFQ19S is on last-time-buy until 2027-05-15; buy spares.
- KiCad ERC, and DRC in any KiCad newer than 7.0.11. No Gerbers generated.
