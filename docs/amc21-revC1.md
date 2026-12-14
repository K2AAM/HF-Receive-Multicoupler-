# AMC-21-architecture multicoupler: revision C.1

> **Supply superseded by revision D** ([amc21-revD.md](amc21-revD.md)): 15 V input, common-mode choke, heatsink, relays on the 12 V rail, more test points. Section 3's headroom table and the 13.8 V figures below describe revision C.1 only.

A cleanup of revision C before a prototype board is ordered. The amplifier, eight outputs, pad-before-clamp order, four
toggles, five LEDs, the 2x5 panel header and the 212 x 141.6 mm outline are unchanged. Revision C's description
([amc21-revC.md](amc21-revC.md)) still applies except where this document replaces it: **supply (its section 4),
enclosure (7), bring-up (9) and open items (10) are superseded here.**

**Status: simulated design, never built.** No figure in this project is a measurement.

Tools: KiCad 7.0.11 (pcbnew Python, `kicad-cli`), ngspice 42, Freerouting 1.9.0, Python 3 with numpy, matplotlib 3.11, schemdraw 0.23.

## Change log

| # | Change | Files |
| --- | --- | --- |
| 1 | Connector plate redesigned: 102.5 x 35.2 x 1.5 mm, six screws; window resized; DC plug hole 12 mm. One file now holds every mechanical dimension | `mech.py` (new), `make_panel.py`, `panel/*`, BOM |
| 2 | C18 footprint changed to 6.3 mm, 2.5 mm pitch to match ECA-1VM101 | `common.py`, `design_single.py`, `place_single.py`, board |
| 3 | R24, 0.33 ohm, added in series with C20 so the LM2940's output network has a defined minimum ESR | design, board, `mc2.py`, `reg_esr.py` (new) |
| 4 | Supply headroom re-stated as nominal versus guaranteed; no change to the supply path | this document |
| 5 | Bring-up: 2.2 k temporary load in the supply-only step; VNA sweep uses the VNA's own 50 ohm port | this document |
| 6 | Stability kick test: solver ladder added; the aborted case now completes | `stab.py`, `revc.py`, results |
| 7 | Checker: ERC-equivalent pin rules on the netlist; R24 matched against the simulation | `check.py` |
| 8 | Panel BOM: plate from `mech.py`, plate screws, heatsink, bring-up resistor | `BOM_amc21_panel_enclosure.csv` |

## 1. Connector plate and chassis

**Your four findings are confirmed.** From the revision C sources: connector axes at 128.27, 106.27 and 84.27 mm from the
rear face, 17.5 and 15.4 mm up; window 75.27 to 157.27 mm. The drawn 82 x 44 plate put its bottom edge 5.55 mm below the
chassis's outside bottom, and spanned 65.27 to 147.27 mm, leaving 10 mm of window open. The BOM said 70 x 40.

**New plate** (d = from the rear outside face, z = above the outside bottom):

| | d | z |
| --- | --- | --- |
| Window in the side wall | 76.27 to 158.77 (82.5 long) | 8.0 to 28.0 |
| Plate, inside the wall | 66.27 to 168.77 (102.5 long) | 4.8 to 40.0 (35.2 high) |
| ANT A, ANT B holes, 12.9 dia | 128.27, 106.27 | 17.5 |
| DC plug hole, 12 dia | 84.27 | 15.4 |
| Six M3 screws | 71.27 and 163.77 at z 14 and 34; 103.77 and 131.27 at z 34 | |

- Bottom edge is 3.5 mm above the inside floor, to clear the bend.
- It laps the window by 10 mm at each end, 12 mm above and 3.2 mm below, in the final position.
- Every screw has at least 3.4 mm of plate and of wall around its hole. There are none along the bottom, where the lap is small.
- The window allows a 19 mm circle round each BNC nut and 20 mm of forward travel for the ANT A nut during insertion.
- The DC hole went from 10 to 12 mm so a plug's body can reach the jack face instead of stopping on the plate.
- Insertion: plate onto the antenna BNCs; lower the board at least 35 mm from the side wall and 20 mm forward; slide to the wall; slide back into the rear holes.

`mech.py` computes all of this from the board placement and runs 34 margin checks; `make_panel.py` refuses to draw if one
fails. The plate line in the BOM and the generated list `hardware/amc21/panel/mechanical_dimensions.md` come from the same numbers.

**Verified from manufacturer data:** chassis outside size and wall thickness; BNC axis height, mounting-face position and
thread; DC jack axis height, face position and body; toggle and LED-clip hole sizes.

**Assumed, needs the real parts:** chassis bend radius, top lip width (sequence tolerates up to 15 mm) and corner tabs;
BNC nut size, nose length and thread length; DC plug body diameter; toggle depth behind the panel.

## 2. C18

Confirmed from distributor listings of Panasonic's data: ECA-1VM101 is 6.3 x 11.2 mm with 2.5 mm lead spacing. Revision C
had it on an 8 mm, 3.5 mm footprint. The footprint is now `CP_Radial_D6.3mm_P2.50mm`; the part is unchanged.

## 3. LM2940 supply

### Output network

The datasheet requires at least 22 uF with ESR between 0.1 and 1 ohm over the whole temperature range, and says the ESR
of paralleled capacitors is the parallel combination.

Revision C treated the EEU-FR1E470's 0.30 ohm as its ESR. That figure is a **maximum** impedance at 100 kHz and 20 C
(1.0 ohm at -10 C). Panasonic publishes no minimum, and a good unit when warm will be well under it.

`sim/amc21/reg_esr.py` computes the impedance of the whole network the regulator sees: C20, C21, the trace to the rail,
C22 and C23 at the far end, and the nine 100 nF bypasses behind their 4.7 ohm resistors. Real part, 1 kHz to 100 kHz:

| Capacitor ESR assumed | Revision C | Revision C.1, R24 = 0.33 ohm |
| --- | --- | --- |
| 0.03 ohm (hot, or a good unit) | 0.03 to 0.06: **below the window** | 0.13 to 0.14 |
| 0.15 ohm (typical, 20 C) | 0.10 to 0.12 | 0.19 to 0.20 |
| 0.30 ohm (maximum, 20 C) | 0.18 to 0.19 | 0.26 to 0.27 |
| 1.0 ohm (maximum, -10 C) | not run | 0.52 to 0.61 |

- **R24** in series with C20 gives that branch at least 0.33 ohm whatever the capacitor does.
- **C22** at the far end of the rail is damped by about 0.17 ohm of trace, set by the copper geometry.
- **Ceramics.** C21 and C23 (100 nF) are too small to matter below about 1 MHz. The port bypasses sit behind 4.7 ohm.
- **C22 must be fitted.** With it left out and a cold capacitor the network reaches 1.27 ohm, above the window.

**Assumptions:** the 0.03 ohm floor and 0.15 ohm typical are mine, not Panasonic's. Trace resistance assumes 35 um copper.
R24 is specified as 0.33 ohm metal film, not wirewound; its part number is a candidate.

**What this is not.** The supply in `mc2.py` is an ideal source behind 60 mohm and 5 uH, plus this network. It is a
supply-impedance model for estimating coupling between stages. It has no error amplifier or pass transistor and says
nothing about the real regulator's loop. `reg_esr.py` is arithmetic against the datasheet window, not a stability
simulation either. Whether the LM2940 is stable on this board is a bench result.

### Input headroom

The 12 V version's output voltage is specified for 13.6 V to 26 V at the regulator's input pin.

| Case | At the jack | Current | Path resistance | At the regulator |
| --- | --- | --- | --- | --- |
| Typical, relays off | 13.80 V | 0.35 A | 0.55 ohm | 13.61 V |
| Typical, all relays and LEDs on | 13.80 V | 0.42 A | 0.55 ohm | 13.57 V |
| Worst case | 13.80 V | 0.54 A | 0.86 ohm | 13.34 V |
| Worst case, supply 1.5 % low | 13.60 V | 0.54 A | 0.86 ohm | 13.14 V |

- Path resistance: jack contacts 0.03 to 0.06 ohm, polyfuse 0.07 to 0.12 (0.22 after a trip), two chokes 0.56 maximum
  (0.4 assumed typical; Bourns gives only a maximum), traces 0.02. Supply cable not included.
- Worst-case current: high-bias corner 0.41 A, regulator ground current 60 mA (the datasheet's 1 A maximum; it gives no
  figure for dropout-mode operation), relays and LEDs 70 mA.
- Dropout at 0.54 A, interpolated between the datasheet's over-temperature maxima (0.2 V at 100 mA, 1.0 V at 1 A): about 0.6 V.

**Expected:** it regulates in every case above. Even the last row leaves 13.14 V against 12.36 V maximum output plus
0.6 V dropout, a margin of about 0.2 V.

**Guaranteed:** no. From 13.8 V the regulator's input is at or below 13.6 V in every row but the first, so the datasheet's
output-voltage limits do not formally apply. Expect reduced line rejection.

**Why the supply path was not changed.** Only 0.2 V separates 13.8 V from 13.6 V. No arrangement with a fuse and
filter chokes fits inside that at 0.5 A with tolerances. Two things would help and are left as options:

- Set the external supply to 14.0 to 14.2 V if it is adjustable. That meets 13.6 V at the pin in the typical cases and
  comes within 0.1 V in the worst. Stay below 15 V.
- Bourns RLB1314-101KL chokes are 0.12 ohm maximum against 0.28, worth about 0.15 V. Distributors disagree on their lead
  spacing (7 or 9 mm), so I did not change the footprint.

### Prototype measurements for the regulator

| Test | How | Look for |
| --- | --- | --- |
| Startup | Scope on TP1 and on C18, switch the supply on; with only the 2.2 k load, then fully populated | Monotonic rise, overshoot under 0.5 V, no burst of oscillation |
| Oscillation | Scope AC-coupled at C20 and at C22, 20 MHz bandwidth: 5 mA load, full load, each relay state | Nothing above a few millivolts. Repeat with the regulator and C20 warmed to about 60 C, and with freezer spray on C20 |
| Load step | Switch 120 ohm (100 mA) on and off across the rail with a MOSFET or a clean toggle | Dip and recovery without more than two or three cycles of ringing |
| Dropout | Lower the supply from 14.5 V. Record the jack voltage, the voltage at U1 pin 1 and TP1 | The pin voltage at which TP1 has fallen 100 mV; expect 12.2 to 12.6 V. Also note where ripple rejection visibly worsens |
| Ground current | Jack current minus the current in the load, at 13.8 V and near dropout | Compare with the 60 mA assumed |
| Headroom | Voltage at U1 pin 1 at 13.8 V in, all relays on | Compare with the table above |
| Temperature | Tab temperature after 30 minutes, with and without the heatsink | Under about 70 C |

## 4. Stability simulation

The transient kick test for "front end, everything bypassed" stopped in revision C. Cause: in one of its twelve source
and load cases, ngspice's trapezoidal integration at reltol 1e-4 stalled ("timestep too small") on the leading edge of
the injected pulse, 1.003 ns into the run. It is a numerical stall, not a circuit event: Gear-2 integration, a 2 ps step,
a looser tolerance, or a 1 fF or 1 Gohm shunt each get through it, and all five give the same answer to three figures.

`stab.py` now tries the original setting first, then Gear-2, then a 2 ps step, and records which cases needed a fallback.

| Configuration | Ringing late / early (below 1 = dies away) | Fallbacks used |
| --- | --- | --- |
| No front end, modelled rail | 0.0075 | none |
| **Front end, everything bypassed** | **0.0039** | Gear-2 for two of twelve cases |
| Front end, pad and both filters in | 0.0032 | none |
| No front end, ideal supply | 0.0075 | none |

Which case stalls moves from run to run as the netlist changes, which is itself a sign that it is numerical. All four
configurations now have a result, and the impedance screen is positive throughout. This is still a simulation with
approximate transistor models: stability with real cables and receivers stays on the bench list.

Gain, intercept and isolation figures moved by about 1 dB or less with R24 in the model (`sim/amc21/results_revc.txt`).

## 5. Checks

| Check | Result |
| --- | --- |
| Schematic against the design table and the simulation (`check.py`) | PASS. 234 components, 138 nets, 510 pin connections; 174 simulation elements matched |
| All 16 relay combinations and released defaults | PASS, 368 assertions |
| Indicator resistors, flyback diodes, J7 pinout, VREF kept off every connector | PASS |
| ERC-equivalent pin rules on the netlist: conflicting drivers, flag on a driven net, undriven power input, unconnected or single-pin nets | PASS |
| Board against schematic (`check_pcb.py`) | PASS. 510 pads, 0 unrouted |
| KiCad 7.0.11 DRC | 0 violations, 0 unconnected, 0 footprint errors, nothing excluded and no library warnings |
| Placement | 0 courtyard overlaps |
| Mechanical self-checks (`mech.py`) | 34 of 34 |
| Changed footprints on the board | C18 is the 6.3 mm, 2.5 mm part; R24 sits between U1's output and C20; C20, C21 and U1 ground pads still solid |
| **KiCad ERC** | **Not run.** KiCad 7.0.11's `kicad-cli sch` offers only `export`. The pin rules above are my own implementation, not KiCad's |

Routing: three runs scored 397, 398 and 393; the best was kept. No signal vias; 24 mm of track on the bottom layer in total.

## 6. Bring-up

Leave the push-pull parts (Cx2, Rx7) out throughout. Fit a wire link at Rx4 and 100 ohm at Rx6.

1. **Bare board.** Check for shorts from VCC, UIN and VREF to ground. Check one relay with a meter: 3-4 and 9-10 closed with no power.
2. **Supply.** Fit J6, F1, D11, L9, L10, C18, C19, U1, R24, C20, C21, C22, C23. **Solder a temporary 2.2 k resistor from
   TP1 to TP5 (ground)**: it draws 5.5 mA, above the 5 mA at which the regulator is specified. Bench supply at 13.8 V,
   limited to 100 mA. Expect 12.0 V (11.4 to 12.6) on TP1 and under 40 mA. Do the startup, oscillation, load-step and
   dropout tests in section 3. Reverse the supply briefly at a 2 A limit: F1 should trip. Leave the 2.2 k in place until step 6.
3. **Reference.** Fit R12, D9, C17. TP2 should read about 1.85 V.
4. **Panel controls.** Fit K1 to K4, D12 to D15, R13, R19 to R22, J7, and wire the panel. Each toggle should click one
   relay and light one LED. All levers down should draw no coil current. Measure the coil voltage.
5. **Passive networks.** Fit the gas tubes, R14, pad, clamp, filters and low-pass, but not T1. Connect VNA port 1 to the
   antenna jack and VNA port 2 to the T1 primary pads (pad 1 and ground) through a short coax tail. **Port 2 is the
   50 ohm load; add no resistor.** Sweep all eight pad and filter states, trim the toroids, and compare with revision C section 5.
6. **Front end.** Remove the coax tail. Fit T1, R1 to R9, C14 to C16, C24, Q1, Q2, Q3, R10, R11. Remove the 2.2 k. Raise the
   current limit to 150 mA. Expect TP4 about 5.2 V, TP3 about 4.4 V, and 1.07 V across R8. Check TP3 for oscillation with
   the input open, shorted and on an antenna.
7. **One plain output channel.** Fit port 1 only. Expect about 5.6 V on its emitter and 1.08 V across R115 (32 mA; 28 to
   39 mA is within the predicted spread). TP2 about 1.8 V. Terminate OUT 1; measure gain (about -1 dB) and output
   return loss. Check for oscillation with OUT 1 open, shorted and on a few metres of open cable.
8. **Remaining channels,** one at a time, watching the supply current rise about 34 mA each to about 350 mA. Repeat the
   regulator oscillation check at full load.
9. **Performance:** port-to-port isolation, two-tone IIP3 and IIP2 with the pad out and in, noise figure, gain flatness from 100 kHz to 30 MHz.

## 7. Remaining physical checks and bench measurements

**Physical, before drilling or ordering**
- Chassis: bend radius, top lip width, corner tabs; that the board and plate go in as drawn.
- BNC nut size, nose length and thread length through 1.3 mm of wall and 1.5 mm of plate.
- DC plug body in the 12 mm hole.
- T1 core on its pads, T50 toroids upright, film capacitors, SOT-89 pads.
- TO-220 heatsink beside R24 and C20.
- Relay contact sense on one part.

**Bench**
- Regulator: every row of the table in section 3. Its stability is not established by anything in this project.
- Relay coil voltage (about 13.4 V on a 12 V coil) against KEMET's limit.
- VREF and bias currents against the predicted ranges.
- Stability with real cables and receivers; all of bring-up step 9; T1 at the low end.
- How much continuous RF the input should survive.

**Paperwork**
- KiCad ERC in the GUI. DRC in a newer KiCad if you use one. No Gerbers generated.
- Parts marked "candidate" in the BOMs: R24, film and C0G capacitors, green and yellow LEDs, header and socket.
- BFQ19S last-time-buy ends 2027-05-15.
