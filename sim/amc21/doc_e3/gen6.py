# Prose for sections 9 to 15.
d2 = json.load(open(os.path.join(HW, "tracelen_revE2.json"))); e2p = lambda net, k: d2[net]["paths_mm"][k]
chk = open(os.path.join(HW, "check.txt")).read(); assert "RESULT: PASS" in chk; NEL = re.search(r"matched (\d+) simulation elements", chk).group(1); NCOMP, NNETS, NPINS = re.search(r"(\d+) components, (\d+) nets, (\d+) pin connections", chk).groups()
NPARTS = int(NCOMP); mut = open(os.path.join(HW, "mutation_report_revE3.txt")).read(); assert "ALL MUTATIONS CAUGHT" in mut; NMUT = mut.count("CAUGHT  ")
drc = open(os.path.join(HW, "amc21_single.drc.rpt")).read(); assert "Found 0 DRC violations" in drc and "Found 0 unconnected pads" in drc and "Found 0 Footprint errors" in drc
pcb = open(os.path.join(HW, "check_pcb.txt")).read(); assert "RESULT: PASS" in pcb; NPADS = re.search(r"(\d+) pads checked", pcb).group(1)
cost = open(os.path.join(HW, "order", "costed_bom_summary.md")).read() if os.path.exists(os.path.join(HW, "order", "costed_bom_summary.md")) else ""
rel = open("/tmp/release_e3.log").read(); c8 = re.search(r"Complete eight-port build: (\d+) lines, (\d+) parts, confirmed ([\d.]+) \+ estimated ([\d.]+) = ([\d.]+) USD", rel).groups(); c2 = re.search(r"Two-port engineering prototype.*?= ([\d.]+) USD", rel).group(1)
st_lv = lambda key, p: W(ST3, key, p)
S3 = f"""
## 9. Overload protection, re-evaluated

Nothing in the protection circuit changed: clamp, detector, thresholds, hold, latch, mute, lockout, K7, D28. Their logic and
timing results in the E.2 document (sections 4, 5, 7 and 8 there) were obtained with behavioural models that do not contain the
followers, and stand as they are; they were **not re-run**. What the transistor change affects is the stress on the followers
during the milliseconds before K7 opens, and that was re-run in full with the PXT2222A (`reve3.py e2:stress e2:stress8
e2:stressnd`, {len(ST3) + len(S8) + len(ND3)} runs{", " + str(len(ERR3)) + " of which failed to converge and are not in the tables" if ERR3 else ""}).

Ratings (Nexperia data sheet, 2026-10-20): VEBO 6 V, VCEO 40 V, IC 600 mA, ICM 800 mA for 1 ms; no base-current rating is
published. The model has no base-emitter breakdown in it, so a reverse voltage above 6 V in these tables is what the junction is
asked to stand, not what it does.

{T_STRESS}

With D26 and D27 left out:

{T_ND}

- **Q1 and Q2:** with D26 and D27 fitted their reverse base-emitter voltage stays at about a diode drop at every level
  ({max(W(ST3, qv('q1'), p) for p in LV):.2f} and {max(W(ST3, qv('q2'), p) for p in LV):.2f} V at most). Without the diodes the 6 V rating
  {"still covers +" + str(L_ND) + " dBm" if L_ND else "is exceeded even at the lowest level run"}; the diodes are fitted anyway.
- **The port followers have no such diodes**, and at high levels the bus swings faster than their emitters can follow: the third
  row of the table, {W(ST3, qv('port1'), 30):.1f} V at +30 dBm against a 6 V rating and {W(ST3, qv('port1'), 37):.1f} V at +37 dBm. E.2 did not tabulate this.
- **Highest level with every checked stress inside its rating, pad out: {"+" + str(L_OK) + " dBm" if L_OK else "below the lowest level run"}** (E.2: +24 dBm, limited by the BFQ19S base
  current). {"The first ratings passed, at +" + str(L_FIRST) + " dBm: " + "; ".join(EXC[L_FIRST]) + "." if L_FIRST else "No rating is passed at any level run."}
  No transistor's average dissipation in any overload run exceeds {max(pav('q1'), pav('q2'), pav('port1')):.0f} mW.
- No base-current rating is published for the PXT2222A, so the base currents in the table cannot be judged against one. They are
  far below the 600 mA collector rating and last milliseconds. That is an argument, not a rating.
- D28 still does its job: the sink's peak current stays at {st_lv(lambda r: r['sink_q3_Ic_pk_mA'] or 0, 30):.0f} mA at +30 dBm.

**Input limits claimed for E.3** (selected jack, 50 ohm source, pad out; from simulation and data-sheet arithmetic, **none
tested**): every checked part inside its rating up to **{"+" + str(L_OK) if L_OK else "?"} dBm**. **+30 dBm (1 W) is kept as the outside engineering
target for the few milliseconds before K7 opens, and it needs physical validation**: {"in simulation it passes these ratings: " + "; ".join(EXC[30]) + "." if EXC.get(30) else "in simulation no checked rating is passed there."}
Nothing higher is claimed for any duration. With the pad in, 10 dB more. Unselected jack, muted, and unpowered limits are
unchanged from E.2 (+30 dBm, +40 dBm, and +40 / +30 dBm with JP2 off). The trip thresholds are unchanged: the detector is ahead
of the amplifier. R56 does not alter them: C7 follows the clamp and the sense network.

Not re-run: the detector, logic, mute-timing and bypass analyses (unchanged circuits). Not modelled, as before: a failed
protection circuit; RF switching wear on K7.

## 10. HF performance against E.2

All from the netlist without the track model, eight outputs on 50 ohm, as in every earlier revision, so that the columns
compare (`reve3.py e2:ac e2:nf e2:lin e2:p1db e2:tol e2:env`; results in `results_e3_*.json`).

{T_PERF}

{T_TOL}

Operating point against temperature and rail:

{T_ENV}

What E.3 cost and bought against E.2, in the model: third-order intercept {E2['ip3'][7.0] - E3['ip3'][7.0]:.1f} dB lower at 7 MHz
and {E2['ip3'][28.0] - E3['ip3'][28.0]:.1f} dB lower at 28 MHz (the transistor); second-order products of 28 MHz signals about
20 dB higher (they fall at 56 MHz); noise figure {E3['nf_hi'] - E2['nf_hi']:+.1f} dB at the top of the band and gain
{E3['g7'] - E2['g7']:+.2f} dB (the 220 ohm port stoppers of 6.8: with 100 ohm the noise figure was slightly better than E.2's);
output return loss {s22_3:.0f} dB against {s22_2:.0f}; isolation {iso3:.0f} dB against {iso2:.0f}. The filter's stopband with
R56: C7 no longer shunts to ground directly, so attenuation above about 100 MHz is a few decibels less than E.2's; at 88 MHz
the gain is {mc2.ac(Pn, [88e6])['gain_dB'][0]:.0f} dB (E.2: -35 dB).

Thermal (Nexperia's 250 K/W for the standard SOT-89 footprint; E.2 assumed 125 K/W for the BFQ19S; other thermal resistances
assumed as in E.2):

{T_TH}

Q2 is the hottest transistor at up to {TJ_Q2:.0f} C junction (150 C maximum); the port followers reach {TJ_PORT:.0f} C. Both
are inside the data sheet's derating line (0.41 W allowed at 47 C on the standard footprint) but warmer than in E.2. A square
centimetre of collector copper would take 25 to 40 C off; the layout does not have it.

## 11. Layout

The mirrored pin order forced a new arrangement of the driver and of each port strip. Images: `hardware/amc21/img/revE3_q1q2.png`,
`revE3_port1.png`; E.2's are kept beside them.

| Connection | E.1 | E.2 | E.3 (routed) |
| --- | --- | --- | --- |
| Q1 stopper (R4) to Q1 base | 4.2 mm | {e2p("B1Q", "R4 to Q1 base")} mm | {d['r4_b1']} mm |
| Q1 emitter to D26 anode | 15.4 mm | {e2p("E1Q", "Q1 emitter to D26 anode")} mm | {d['d26_a']} mm |
| D26 cathode to the far side of R4 | 8.3 mm | {e2p("B1C", "D26 cathode to R4 (Q1 base stopper)")} mm | {d['d26_k']} mm |
| Q2 stopper (R6) to Q2 base | 3.8 mm | {e2p("B2Q", "R6 to Q2 base")} mm | {d['r6_b2']} mm |
| Q2 emitter to D27 anode | 27.5 mm | {e2p("E2Q", "Q2 emitter to D27 anode")} mm | {d['d27_a']} mm |
| D27 cathode to the far side of R6 | 91.3 mm | {e2p("E1Q", "Q1 emitter to D27 cathode")} mm (from Q1's emitter) | {d['d27_k']} mm |
| Q2 emitter to the sink Q3 | 35.8 mm | {e2p("E2Q", "Q2 emitter to Q3 collector (current sink)")} mm | {d['d27_a'] + d['e2_q3']:.1f} mm |
| Q2 emitter to C16 (bus) | - | {e2p("E2Q", "Q2 emitter to C16 (bus coupling capacitor)")} mm | {d['e2_c16']} mm |
| Driver collectors to their decouplers | - | not fixed | {pp['drv_c1']} and {pp['drv_c2']} mm |
| D28 loop (both tracks) | - | 30.3 mm | {d['e2_d28'] + d['sbd_q3']:.1f} mm |
| R4 to C14 (feed from T1) | 17.2 mm | {e2p("B1C", "R4 to C14 (coupling capacitor from T1)")} mm | {d['b1c_feed']} mm |
| Q1 emitter net, total copper | 119.1 mm | 16.5 mm | {TL['E1Q']['net_total_mm']} mm |
| Q2 emitter net, total copper | 55.7 mm | 36.5 mm | {TL['E2Q']['net_total_mm']} mm |

Every diode and stopper connection is 3.0 mm or less. All of it is fixed copper in `place_single.py`, so the router cannot
lengthen it. The feed from C14 is still 30 mm; it is in series with T1's secondary and was run at half and at twice its
length. Each port: stopper to base {pp['port_b']} mm (unchanged); emitter to the output resistor {pp['port_e_ro']} mm.
The stability analysis of sections 7 and 8 uses these routed lengths, not E.2's.

Tuning provisions: no new footprints. Every tuning element uses a populated position (R56, R4, R6, the port stoppers, D26,
D27, C7); the driver's stoppers stand on end so that a bead can be added to a lead. Snubber positions were not added because the snubbers
tried made things worse (6.1): an empty footprint for a part the analysis advises against would be a stub with no purpose.
Defaults, ranges and expected effects are tabulated in the commissioning manual, stage 4. Do-not-populate parts are unchanged
from E.2 (the push-pull option, Cx2 and Rx7 in each port).

Board: 212 x 141.6 mm, two layers, 2 oz, outline and mounting unchanged. Routed three times, best kept.

## 12. Verification status

| Check | Status | Result |
| --- | --- | --- |
| **KiCad ERC** | **NOT PERFORMED.** KiCad 7.0.11 has no command-line ERC | Run Inspect > Electrical Rules Checker in the GUI, or `kicad-cli sch erc` in KiCad 8 or later, on `amc21_single.kicad_sch` **before ordering**. `check.py` is not a substitute |
| Rule check on the exported netlist (`check.py` part 1) | Performed | Pass. {NCOMP} components, {NNETS} nets, {NPINS} pin connections. Documented exception as before: `PWR_FLAG` on GND, UIN and VLOG |
| Schematic against the simulation netlist (`check.py` part 2) | Performed | Pass. {NEL} simulation elements matched to parts by connection, polarity and value, including the PXT2222A pin order (pin 1 emitter, 3 base) against the simulated collector, base and emitter nodes |
| Relay static and transitional states (`check.py` part 3) | Performed | Pass, identical to E.2: 19683 pole-by-pole states, no antenna on ground. `relay_report_revE3.md` |
| Does the checker catch errors (`mutate.py`) | Performed | {NMUT} of {NMUT} caught, five of them new: BFQ19S pin order on Q1 and on the ports, R56 bypassed, R56 220 ohm, R4 6.8 ohm. `mutation_report_revE3.txt` |
| **KiCad DRC** | Performed (KiCad 7.0.11) | **0 violations, 0 unconnected pads, 0 footprint errors.** Nothing excluded or downgraded |
| Schematic-to-PCB connectivity (`check_pcb.py`) | Performed | Pass. {NPADS} pads |
| Mechanical (`mech.py`) | Performed | 42 of 42 self-checks; nothing mechanical changed |
| Footprint and pin order of the PXT2222A | By data sheet (2026-10-20, supplied by you): 1 emitter, 2 collector, 3 base, tab = collector | **Not confirmed on a physical part.** Diode-check one before soldering (commissioning, general rules) |
| BOM consistency | Performed | BOM, costed BOM and order files generated from the design table |
| Semiconductor models against maker's S-parameters | **Not performed**: no S-parameter data obtained | Section 2.4 |
| Stability | Simulated: pole identification ({N_ROWS} conditions), transients, base loops, two-port factors, nine-jack bound | Sections 7 and 8. **The brief's phase-margin aim is not met** (7.4) |
| RF performance | Simulated | Section 10 |
| Overload stress | Simulated; protection logic and timing carried from E.2 unchanged | Section 9 |
| Anything measured on hardware | **Nothing** | |

## 13. Cost and risks

Eight-port build: **{c8[4]} USD** ({c8[2]} from prices read at DigiKey on 2026-12-15, {c8[3]} estimated), E.2: 309.36. Two-port
prototype on the full board: {c2} USD. The ten PXT2222A cost about 5 USD against 4 USD for the BFQ19S; R56 adds a few cents.

| # | Risk | Consequence | What settles it |
| --- | --- | --- | --- |
| 1 | **The stability result rests on models**: a Philips-era 2222A parameter set not checked against Nexperia's current file, estimated lead and package inductances, an ideal ground | An oscillation the analysis did not predict | Commissioning steps 4.6a to 4.6k, 5.7, 6.4a. A model from nexperia.com should be compared with the one used before ordering if you can fetch it |
| 2 | **KiCad ERC not run** | An electrical-rule error `check.py` does not model | Run it in the GUI before ordering |
| 3 | **IIP3 at 28 MHz depends on the collector capacitance of the parts bought**: +{E3['ip3'][28.0]:.0f} dBm nominal, {cc['tt_28']['iip3']:.0f} dBm at the 8 pF data-sheet maximum | The +30 dBm minimum missed at the top of HF | Two-tone test (commissioning 6.8); this bench gives a lower bound only. No remedy exists short of a faster transistor, and none is in production |
| 4 | T1 leakage inductance never measured | The 90 to 220 MHz mode; R56 covers 15 to 200 nH in simulation | Commissioning 3.9 |
| 5 | Ground-plane and via inductance, track-to-track coupling and the enclosure are not modelled | Unknown modes, most likely above 500 MHz | The near-field and conducted searches |
| 6 | Q2 runs at up to {TJ_Q2:.0f} C junction on a footprint with little copper | Reduced life at high ambient | Commissioning 4.7, 6.7; add copper in a later revision if it measures hot |
| 7 | PXT2222A supply: one distributor reports constrained supply and takes no back-orders | Delay | Buy spares with the first order; DXT2222A (Diodes Inc.) is a possible second source, pin order and data not checked |
| 8 | The mirrored pin order | A BFQ19S fitted from old stock, or a PXT2222A fitted by habit the old way, does not work | Silkscreen, design-table notes, commissioning rules; mutation test proves the checker would catch it in the schematic |
| 9 | Isolation {iso3:.0f} dB in the model, set partly by the followers' feedback capacitance and partly by assumed strays | Could fall towards the 40 dB minimum | Commissioning 5.4, 6.6 |
| 10 | Ferrite beads were not analysed | If the bench finds an oscillation the stoppers do not cure, the bead option is untested | Measurement |
| 11 | **The band edge, 50 to 65 MHz, is the least-damped part of the design**: modes of damping {Z_LOW[0]:.3f} to 0.02 when the antenna jack is open or reactive, base-loop phase margins down to {LOOP_PM_LOW[0]:.0f} degrees, and a gain peak that grows as the transistors get slower. With 220 ohm port stoppers the nine-jack bound holds for every data-sheet corner; it fails for transistors slower than the data sheet allows | A peak in the response near 60 MHz; with out-of-specification parts and unlucky cable lengths, an oscillation there | Commissioning 5.7a and 6.4b measure the peak. If it exceeds +3 dB, raise the port stoppers (270 to 330 ohm) before going on |
| 12 | Noise figure {E3['nf_lo']:.1f} to {E3['nf_hi']:.1f} dB, over the 12 dB maximum at the top of HF, because of the 220 ohm port stoppers | Sensitivity with a passive antenna on the higher bands | Not measurable on this bench alone (commissioning, first table). A bead on a smaller stopper might recover some of it; not analysed |
| 13 | An ideal-lossless-cable transient grew during this work (7.2), {'and still does on the final circuit' if ID_FINAL_GROWS else ('on the circuit with 100 ohm port stoppers; the repeat on the final circuit did not complete (the simulator failed), and the same case with lossy cables decays' if ID_FINAL_RAN == 0 else 'on the circuit with 100 ohm port stoppers; the final circuit does not show it')}. Its cause was not established | If real, an oscillation with long unterminated cables on every jack | 4.6f and 6.4b with real cables |
| 14 to 32 | Everything in E.2's register that the transistor change does not touch: regulator stability, relay timing, single faults that defeat K7, the latch in a deep brownout, bypass unprotected when enabled, LM2940 stock, T1 core loss, enclosure details, estimated prices, bias-tee hazards | As E.2 | As E.2 (section 13 there) |

Closed since E.2: the BFQ19S last-time-buy; the conflict between the two BFQ19S data-sheet editions; Q1 base current over its
rating; the conditional fitting of D26 and D27. E.2's risk 1 (the simulated oscillation) is closed for this revision by the
change of transistor, and replaced by risk 1 above.

## 14. Fabrication readiness

**{DECISION}**

Why not GO. The default assembly shows no growing mode in any condition analysed, damping of 0.05 or better between 100 MHz and
1.5 GHz, a nine-jack bound that excludes oscillation with any passive terminations for every transistor the data sheet allows,
and transients that decay; it keeps D26, D27 and D28; DRC, connectivity, the netlist checks and the mechanical checks pass.
But: a required electrical check, ERC, has not been run because the tool was not available; the stability case rests on a
transistor model whose provenance I could not tie to the maker's current file, with no S-parameter cross-check; the brief's
45 degree phase-margin aim is not met at the band edge (7.4); and performance objectives are missed (noise figure over its
maximum; gain and output return loss under their preferences; 28 MHz intercept at its minimum and below it at the model's
worst corner).

Why not NO-GO. No known simulated instability remains, protection is retained and improved, and every remaining uncertainty
is named, bounded and of the kind a prototype settles:

| Uncertainty | Bound from the analysis | Settled by |
| --- | --- | --- |
| Transistor model | Stable from 0.7 to 1.5 times the transit time, 1 to 2.5 times the collector capacitance, 0.45 to 1.35 times the gain, 3 times the base resistance, and in thirty random combinations | 4.6a to 4.6k |
| Parasitics | Stable with leads of 3 to 12 nH, tracks halved and doubled, three evaluations of loss and none | The same |
| T1 leakage | 15 to 200 nH with R56 | 3.9 |
| Band-edge peak near 60 MHz | {JPK['s21_peak_dB']:+.1f} dB at worst inside the data sheet; nine-jack bound fails at twice the nominal transit time | 5.7a, 6.4b |
| 28 MHz linearity | {slow['tt_28']['iip3']:.0f} to {max(r['tt_28']['iip3'] for r in VR):.0f} dBm across the model range | 6.8 |
| ERC | - | Ten minutes in the KiCad GUI, **before ordering** |

Before ordering boards: run ERC; if you can, download Nexperia's PXT2222A SPICE model and compare its capacitances and transit
time with section 2.4; find an LM2940CT-12 in stock (E.2's note stands). Build the two-port prototype first.

What you give up by building E.3 instead of E.2: {E2['ip3'][28.0] - E3['ip3'][28.0]:.0f} dB of third-order intercept at 28 MHz and {E2['ip3'][7.0] - E3['ip3'][7.0]:.0f} dB at 7 MHz, and
{E3['nf_hi'] - E2['nf_hi']:.1f} dB of noise figure. What you get: a transistor you can buy, an amplifier that is stable in the model with its
protection diodes fitted and with any passive terminations, and {('+' + str(L_OK) + ' dBm') if L_OK else 'a level still to be established'} inside ratings where E.2 had +24 dBm.

**It has never been built. This is not a production design and nothing here should be read as one.**

## 15. Deliverables and changelog

In the repository (branch `amc21-arch`):

- `docs/amc21-revE3.md` (this file), `docs/amc21-revE3-commissioning.md`, `docs/amc21-revE3-operating.md`. E.2, E.1 and earlier documents are kept.
- `hardware/amc21/`: `design_single.py`, `place_single.py`, `port_template.json` (E.2's kept as `port_template_revE2.json`), `amc21_single.kicad_sch`, `.kicad_pcb`, `.net`, `.pdf`; `check.txt`, `relay_report_revE3.md`, `mutation_report_revE3.txt`, `amc21_single.drc.rpt`, `check_pcb.txt`; `tracelen_revE3.json`; BOM, costed BOM and order files; `fab/amc21_single_revE3_gerbers.zip` with drill and position files; `img/` renders; panel and enclosure drawings (unchanged); `amc21_signal_flow_revE3.png`.
- `sim/amc21/`: `models_e3.lib` (models, provenance in section 2.4), `mc2.py` (netlist, now the E.3 circuit; `mc2.E2` holds the E.2 values), `reve3.py` (every analysis in this document), `results_e3_*.json`, `plots_e3/`, `make_doc_e3.py` with `doc_e3/` (this document is generated from the results, with assertions on the facts it states).

Changelog, E.2 to E.3:

- Q1, Q2 and the eight port followers: BFQ19S to PXT2222A; schematic symbol, pin assignment and layout to match.
- R4 33 to 68 ohm, on end. R5 and R6 on end. C7 43 to 27 pF. R56 22 ohm added in series with C7.
- Port base stoppers R110 to R180: 100 to 220 ohm.
- D26, D27: fitted by default; connection unchanged.
- Driver re-laid in a line; port strips re-templated; fixed copper for every diode and stopper connection.
- Simulation: maker's BFQ19S model added and used as reference; pole-zero identification; lossy parasitic model for the whole amplifier; stability matrix; nine-jack bound.
- Checker: PXT2222A pin order; five new mutations.
- Documents: this one; commissioning manual with an RF stability procedure and a T1 leakage measurement; operating instructions with the new limits.
"""
