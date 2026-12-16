# AMC-21-architecture multicoupler: revision E.3 (transistor change and RF stability)

> **Reclassified during revision E.4 (2026-12-15): unverified experimental fallback, not a confirmed high-linearity design.** E.3's
> performance figures were computed with a Philips-era PZT2222A parameter set. Nexperia's own PXT2222A SPICE model (extraction
> dated week 25 of 2014), obtained during E.4, predicts much poorer in-band performance for the same circuit: IIP3 +30.2 / +20.3 dBm
> at 7 / 28 MHz (this document: +37.9 / +30.2), IIP2 +37 dBm at 7 MHz (+60), noise figure 14.8 to 17.3 dB (12.1 to 13.7) and
> adjacent-output isolation 38.5 dB (51). Which model is nearer the real part is not known; only a two-tone measurement on hardware
> can settle it. The figures below are kept unchanged as E.3's historical predictions. See docs/amc21-revE4-progress.md.

**Status: design and simulation only. Nothing has been built or measured.** Every performance, stability and stress figure here is an
ngspice result, or arithmetic from data-sheet ratings. Figures that rest on an assumption or an estimate say so.
**KiCad's electrical rules check (ERC) was again not performed**: the only KiCad available to this work is 7.0.11, which has no
command-line ERC. Section 12 lists every check with its status.

**Fabrication readiness: CONDITIONAL GO: experimental fabrication only** (section 14).

What this revision found and did, in five lines:

1. **There is no currently manufactured replacement for the BFQ19S of the same kind.** Every medium-power RF transistor of several
   gigahertz that I checked is discontinued at its maker. The best part in production is the **Nexperia PXT2222A** (a 2222A in
   SOT-89), and E.3 uses it for all ten followers. It costs about 6 dB of third-order intercept at 28 MHz
   (30.2 dBm for E.3 as built against 36.4 dBm for E.2, in simulation) and about 2 dB at 7 MHz.
2. **The E.2 oscillation was real in the model, and worse than E.2 reported.** Reproduced by an independent method, it appears with
   Infineon's own BFQ19S model as well as with my approximate one, and with a fuller parasitic model the BFQ19S version is
   unstable even with D26 and D27 left out.
3. **With the PXT2222A no unstable mode was found** in 189 simulated conditions, with D26 and D27 fitted. One new
   lightly damped resonance (T1's leakage inductance against the low-pass filter's end capacitor) was found and damped with one
   resistor, R56.
4. **A second weakness turned up at the band edge and was removed.** With transistors at the slow end of the data sheet and
   E.2's 100 ohm port stoppers, the gain peaked by 7 dB near 60 MHz and an unlucky set of reactive
   terminations could make the model oscillate there. The eight port stoppers are now 220 ohm. That passes for every transistor
   the data sheet allows, and costs 1.9 dB of noise figure: 12.1 to
   13.5 dB, **over the 12 dB maximum** at the top of the band.
5. **Gain is about -1.2 dB.** Raising it costs intercept decibel for decibel, and intercept ranks higher.

Revision E.3 supersedes E.2 ([amc21-revE2.md](amc21-revE2.md), kept). To build it: [amc21-revE3-commissioning.md](amc21-revE3-commissioning.md).
To use it: [amc21-revE3-operating.md](amc21-revE3-operating.md).

**This is a receive multicoupler. It must not be connected to a transmitter's output, and neither its overload trip nor its MUTE
input replaces a transmit/receive switch rated for the transmitter.**

## 1. What changed from E.2

| # | E.2 | E.3 | Why | Status |
| --- | --- | --- | --- | --- |
| 1 | Ten BFQ19S followers (Infineon, discontinued) | Ten **PXT2222A** (Nexperia, in production). Same SOT-89 footprint, **pin order reversed** (1 emitter, 2 collector, 3 base) | Availability; stability; robustness (VEBO 6 V against 3 V, IC 600 mA against 210 mA) | Section 2. Simulated |
| 2 | D26, D27 fitted only after a bench oscillation check | **Fitted by default.** Cathodes on the far side of the stoppers, as in E.2 | The model is stable with them | Section 7 |
| 3 | C7 43 pF to ground | **C7 27 pF in series with R56, 22 ohm** | 27 pF restores the input match (the PXT2222A has more input capacitance); R56 damps the resonance of T1's leakage inductance with C7 | Sections 6.1 and 10 |
| 4 | R4 (Q1 base stopper) 33 ohm, lying flat | **68 ohm**, standing on end beside the base pad. R5, R6 also on end | More damping of the same resonance; shorter loops | Section 6 |
| 5 | Driver laid out for the BFQ19S pin order | **New driver layout** in one line: R4, Q1, R6, Q2, C16. Stopper to base 2.8 mm; emitter to diode 3.0 mm; diode to stopper 3.0 mm; Q2 emitter to the sink 6.5 mm (25 mm in E.2) | The mirrored pin order forced it | Section 11. Lengths measured on the routed board |
| 6 | Port strips laid out for the BFQ19S | Port transistor turned a quarter turn, base on the same pad as before; emitter track runs round the body | Same | Section 11 |
| 7 | Stability judged by kick transients and a connector-impedance screen | **Pole-zero identification** of the whole circuit from small-signal responses at twelve internal nodes, checked against circuits with known poles and against E.2's transients; then transients, two-port factors and base-loop margins | The E.2 screen could not see an internal oscillation | Section 5 |
| 8 | Lossless single-section track model round Q1 and Q2 only | Lossy multi-section tracks round the driver **and every port**, lead and body parasitics of resistors, capacitor ESL and ESR, collector feeds | Section 4 of the brief | Section 5.2 |
| 9 | Port base stoppers R110 to R180: 100 ohm | **220 ohm** | Damps a gain peak near 60 MHz that, with slow transistors, could be made to oscillate by reactive terminations. Costs noise figure | Sections 6.8 and 7.6 |
| 10 | Stability with arbitrary terminations judged from samples | **Nine-jack test**: a bound that covers every passive termination of all nine connectors at once | It is what found item 9 | Section 7.6 |
| 11 | "No maker's SPICE model exists for the BFQ19S" | **That was wrong.** Infineon's RF transistor library (version 2.1, 2016) contains one, with package parasitics. It is used here as the reference | Corrected | Section 2.4 |

Not changed: eight outputs, two antenna inputs, K1 to K7 and their contact assignments, pad, clamp, switched filters, the detector
(LM339 and TL431), latch, mute, undervoltage lockout, power-off bypass, D28, the supply, enclosure, panels, board outline, two
layers of 2 oz copper. The design table has 322 entries (E.2: 321): R56 is the only new part.

## 2. Transistor selection

### 2.1 What is still made

Maker status was read from the makers' own pages where I could reach them, on 2026-12-15. Where only a distributor's status was
read, the table says so.

| Type | Maker | Package | fT | Ratings (VCEO / IC / VEBO) | Status | Source |
| --- | --- | --- | --- | --- | --- | --- |
| BFQ19S | Infineon | SOT-89 | 5.5 GHz | 15 V / 210 mA / 3 V | Discontinued (stated in the brief). DigiKey showed last-time-buy, last order 2027-05-15 | Brief; distributor (read for E.2). Not re-read on infineon.com |
| BFR106 | Infineon | SOT-23 | 5 GHz | 15 V / 210 mA / - | **Discontinued, end of life** | infineon.com/part/BFR106 |
| BFP196WN | Infineon | SOT-343 | 7.5 GHz | 12 V / 150 mA / - | **Discontinued, end of life** | infineon.com/part/BFP196WN (a stored copy of the page dated 2026-11-17) |
| BFP196W | Infineon | SOT-343 | 7.5 GHz | 12 V / 150 mA / 2 V | Discontinued at RS Components | Distributor only |
| BFR193 | Infineon | SOT-23 | 8 GHz | 12 V / 80 mA / - | **Discontinued, end of life** | infineon.com/part/BFR193 (stored copy dated 2026-10-21) |
| BFQ790 | Infineon | SOT-89 | about 2 GHz | 5 V / 250 mA / 2 V (distributor's table) | Not checked | Rejected on voltage: the followers run at 6 to 7 V |
| 2SC5551A | onsemi | SOT-89 | 3.5 GHz | 30 V / 300 mA / 2 V | **"Last Shipments"** | onsemi.com product page |
| 2SC5347A | onsemi | SOT-89 | 4.7 GHz | 12 V / 150 mA / 2 V | **Discontinued, not recommended for new design** | Marked on onsemi's data sheet |
| NE85634 / 2SC3357 | CEL / Renesas | SOT-89 | 6.5 GHz | 12 V / 100 mA | Obsolete at DigiKey; data sheet stamped "phase-out" | Distributor and data sheet |
| 2N5109 | Central | TO-39 | 1.2 GHz | 20 V / 400 mA / 3 V | Obsolete at DigiKey (Central's discontinuation notice is attached to its data sheet). Microchip and Semicoa list military versions; price and stock not read | Distributor |
| BFU590 family | NXP | SOT-89 / SOT-223 | 8 GHz | | End of life (stated in the brief) | Not re-read |
| **PXT2222A** | Nexperia | SOT-89 | 300 MHz minimum at 20 mA | 40 V / 600 mA / 6 V | **In production.** Data sheet dated 2026-10-20 | nexperia.com/pip/PXT2222A; data sheet supplied by you |
| PZT2222A | Nexperia | SOT-223 | same die | same | In production | nexperia.com/pip/PZT2222A |
| BCX56-16 | Nexperia | SOT-89 | 180 MHz typical, 100 MHz minimum, at 50 mA | 80 V / 1 A / 5 V | In production | nexperia.com/pip/BCX56-16; data sheet rev. 9 |
| BCP56-16 | Nexperia | SOT-223 | same die | same | In production | nexperia.com/pip/BCP56-16 |
| PMBT2369 | Nexperia | SOT-23 | 500 MHz minimum | 15 V / 200 mA / 4.5 V | In production | nexperia.com/pip/PMBT2369. Rejected: a 250 mW package for stages that dissipate 0.2 to 0.3 W |
| 2N4401 | onsemi | TO-92 | 250 MHz minimum | 40 V / 600 mA / 6 V | Used for the sinks since rev C; not re-read today | - |

**Reading of this table.** Infineon has ended its older silicon RF bipolar line, onsemi its ex-Sanyo line, and CEL the ex-NEC
parts. I found no medium-power NPN with a transition frequency between 0.5 and 8 GHz that is in production at a mainstream maker,
with a maker's model, in a package that takes 0.3 W. I did not check every maker (Toshiba, Rohm, specialist RF houses), and the
Chinese second sources of the 2SC3357 were not considered because none has a maker's model or a long-term commitment I could
verify. So the search is not exhaustive; it is enough to say that the brief's preferred class (0.5 to 2 GHz, in production) is
empty among the parts I could verify.

### 2.2 Whole-multicoupler comparison

Each row is the complete E.2 circuit with only the transistors changed (E.2 component values, 100 ohm port stoppers included, no
track model, eight outputs on 50 ohm). Two-tone tests at 0 dBm per tone, 200 kHz apart. `reve3.py cand`, `results_e3_cand.json`.

| Configuration | Gain 0.1 / 1 / 7 / 14 / 30 MHz, dB | Flatness 1-30 MHz, dB | Return loss in / out, worst to 30 MHz, dB | IIP3 7 / 28 MHz, dBm | IIP2 7 / 28 MHz, dBm | NF 7 MHz, dB | Isolation, adjacent, dB | Amplifier mA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C. BFQ19S throughout, E.2's approximate model [discontinued] | -0.86 / -0.84 / -0.84 / -0.86 / -0.95 | 0.11 | 17.5 / 34.6 | 39.8 / 36.4 | 62.4 / 59.6 | 10.5 | 66 | 332 |
| C. BFQ19S throughout, Infineon's model [discontinued] | -0.84 / -0.82 / -0.83 / -0.83 / -0.90 | 0.08 | 17.3 / 34.4 | 39.9 / 36.5 | 61.4 / 56.9 | 10.5 | 65 | 332 |
| A. BCX56-16 throughout (BCX56 parameter set) [in production] | -0.78 / -0.76 / -0.72 / -0.48 / 1.12 | 1.88 | 5.9 / 15.3 | 34.8 / 11.6 | 50.9 / 19.0 | 10.5 | 33 | 332 |
| A. BCX56-16 / BCP56-16 throughout (BCP56-16 parameter set) [in production] | -0.80 / -0.77 / -0.69 / -0.33 / 2.40 | 3.17 | 7.4 / 13.3 | 35.4 / 10.5 | 54.8 / 18.7 | 10.6 | 29 | 333 |
| A. PXT2222A throughout [in production] | -0.74 / -0.72 / -0.70 / -0.63 / -0.39 | 0.33 | 13.9 / 22.6 | 38.7 / 30.7 | 61.5 / 41.6 | 9.8 | 49 | 333 |
| A. 2N4401 throughout (TO-92) [in production] | -0.73 / -0.71 / -0.67 / -0.53 / 0.10 | 0.81 | 13.3 / 19.3 | 38.9 / 28.8 | 56.5 / 36.0 | 10.4 | 44 | 333 |
| A. BFP196W throughout [discontinued] | -0.86 / -0.83 / -0.84 / -0.86 / -0.96 | 0.13 | 17.4 / 34.4 | 39.6 / 36.3 | 64.8 / 60.9 | 10.6 | 66 | 332 |
| A. BFR193W throughout [discontinued] | -0.84 / -0.82 / -0.83 / -0.84 / -0.94 | 0.12 | 17.7 / 34.3 | 39.8 / 36.7 | 61.9 / 57.1 | 10.6 | 67 | 332 |
| B. BFP196W drivers, BCX56 ports [discontinued] | -0.81 / -0.79 / -0.82 / -0.92 / -1.59 | 0.80 | 17.3 / 15.9 | 35.9 / 18.7 | 62.7 / 34.6 | 10.5 | 45 | 332 |
| B. BFP196W drivers, PXT2222A ports [discontinued] | -0.78 / -0.76 / -0.76 / -0.74 / -0.76 | 0.03 | 17.4 / 22.6 | 39.0 / 31.5 | 64.2 / 48.4 | 10.2 | 51 | 332 |
| B. BFQ19S drivers, PXT2222A ports [discontinued] | -0.77 / -0.75 / -0.75 / -0.72 / -0.70 | 0.06 | 17.3 / 22.6 | 39.1 / 31.4 | 63.3 / 47.4 | 10.2 | 51 | 332 |
| B. PXT2222A drivers, BCX56 ports [in production] | -0.77 / -0.75 / -0.75 / -0.72 / -0.79 | 0.08 | 14.1 / 15.8 | 35.6 / 16.7 | 76.9 / 30.3 | 10.2 | 42 | 333 |
| Reference: 2N5109 throughout [discontinued] | -1.49 / -1.47 / -1.47 / -1.47 / -1.51 | 0.05 | 16.2 / 26.3 | 38.9 / 33.6 | 61.5 / 43.9 | 12.3 | 52 | 328 |
| Reference: BFR106 throughout [discontinued] | -0.83 / -0.81 / -0.81 / -0.82 / -0.89 | 0.08 | 17.4 / 34.0 | 39.7 / did not converge | 63.0 / - | 10.6 | 66 | 332 |

What it shows:

- **BCX56-16 / BCP56-16 (the brief's suggestion): not usable here.** With either parameter set the third-order intercept at
  28 MHz collapses to about +11 dBm, the gain peaks by 2 to 3 dB at 30 MHz and the input return loss falls to 6 or 7 dB. The die is
  too slow and too capacitive (about 6 pF collector capacitance and a transit time near 0.7 ns): at 28 MHz it has a current gain of
  about 6 and cannot hold a follower linear. Its higher current and voltage ratings do not help.
- **PXT2222A throughout: the only candidate in production that meets the minimum.** 38.7 dBm at 7 MHz and
  30.7 dBm at 28 MHz, noise figure 9.8 dB, isolation 49 dB in this like-for-like comparison. E.3 as
  built differs from this row in its input filter and its port stoppers; its own figures are in section 10
  (37.9 and 30.2 dBm, noise figure 12.1 to 13.5 dB).
- **Configuration B does not rescue 28 MHz.** With gigahertz drivers and PXT2222A ports the 28 MHz intercept is 31.5 dBm: the
  output stages set it. And no gigahertz driver is in production anyway.
- **The discontinued RF parts are all equivalent to the BFQ19S** within a decibel. Choosing among them buys nothing.
- **Infineon's BFQ19S model agrees with the approximate model used up to E.2** on every in-band figure (first two rows). The
  in-band results of earlier revisions stand; their stability results do not (section 5).

### 2.3 Criteria, part by part

| Criterion | BFQ19S (reference) | PXT2222A (chosen) | BCX56-16 |
| --- | --- | --- | --- |
| Maker's status | Discontinued | In production | In production |
| Distributor stock, 2026-12-15 | 46,842 at DigiKey (read for E.2), last-time-buy | 4,100 at DigiKey, which reports constrained supply and takes no back-orders; Avnet and Future also list stock | In stock (Future 4,000) |
| Maker's SPICE model | Yes: Infineon RF library 2.1, Gummel-Poon with package, "valid up to 6 GHz" | A Philips-era Gummel-Poon parameter set for the PZT2222A (same die). **Not downloaded from nexperia.com in this work and not checked against Nexperia's current file** | NXP-era parameter sets for BCX56 and BCP56-16; same caveat |
| fT at the working current | about 5 GHz (model) | about 450 MHz in the model at 20 to 40 mA; **data sheet gives only a minimum, 300 MHz at 20 mA** | 155 to 180 MHz typical at 50 mA |
| hFE | 126 in the model | 100 to 300 at 150 mA, at least 75 at 10 mA (data sheet); about 220 in the model | 100 to 250 |
| Collector capacitance | about 1.2 pF | **8 pF maximum at 10 V (data sheet); 3.2 pF in the model.** The largest single uncertainty: see 2.5 | 6 pF typical |
| Emitter capacitance | 4.6 pF zero-bias (model) | 25 pF maximum at 0.5 V reverse | about 120 pF zero-bias (model) |
| Base resistance | 5.6 ohm (model) | 1 ohm in the model; not in the data sheet | 0.5 to 10 ohm in the two sets |
| VCEO / VEBO | 15 V / 3 V | 40 V / **6 V** | 80 V / 5 V |
| IC / peak | 210 mA (2009 sheet) | 600 mA / 800 mA for 1 ms. The data sheet's table has a second line of 200 mA under the same heading with the symbol cell blank; I take it to be the peak base current and have not relied on it | 1 A / 2 A |
| Dissipation | 1 W at 85 C soldering point | 0.5 W at 25 C ambient on the standard footprint (250 K/W); 0.8 W with 1 cm2 of collector copper | 0.5 W standard footprint |
| Noise | NF 10.5 dB for the unit | 9.8 dB for the unit (lower: less base resistance) | about 10.5 dB |
| Package and pin order | SOT-89: 1 B, 2 C, 3 E | SOT-89: **1 E, 2 C, 3 B** | SOT-89: 1 E, 2 C, 3 B |
| Cost, each, small quantity | 0.37 USD | 0.54 USD (10 off) | about 0.2 USD |

### 2.4 Model provenance

| Model | Origin | How obtained | Checked against |
| --- | --- | --- | --- |
| BFQ19S, BFR106, BFP196W, BFR193W | "Infineon SPICE model library for RF transistors", version 2.1, dated 2016-04-06, (C) Infineon Technologies AG | Copied unaltered (comments stripped) from a public mirror, github.com/kicad-spice-library/KiCad-Spice-Library. **Not downloaded from infineon.com in this work**: compare with Infineon's file before relying on it | In-band agreement with E.2's approximate model (section 2.2). The library states a validity limit of 6 GHz |
| PXT2222A (as PZT2222A) | Philips parameter set (tagged mfg=Philips in the collection) | Same mirror | Data sheet of 2026-10-20: emitter capacitance consistent (21 pF at 0.5 V against 25 pF maximum); collector capacitance 3.2 pF at 10 V against 8 pF maximum; fT 450 MHz at 20 mA against 300 MHz minimum. No typical curves are published, so the model sits somewhere inside the data sheet's limits and cannot be placed more closely |
| BCX56, BCP56-16 | NXP parameter sets | Same mirror | Data sheet: BCP56-16 set gives 6.0 pF at 10 V (data sheet 6 pF typical) and fT near 200 MHz (180 typical) |
| 2N5109 | Motorola parameter set | Same mirror | Not checked; reference only |
| 2N4401 (sinks) | The set used since rev C | In the repository | Not re-checked |
| Package inductances of the PXT2222A, BCX56, 2N4401 | 1.5 nH base and emitter, 0.6 nH collector (SOT-89); 4 nH per lead (TO-92) | **Estimates** | - |

No S-parameter files were obtained for any candidate; the cross-check against maker's S-parameters asked for in the brief was
therefore **not done**. Infineon's library carries the package model that such data would test; for the PXT2222A nothing of the
kind is published.

### 2.5 The credible range of the PXT2222A model

Because the data sheet gives limits and no typical RF curves, the model was varied across those limits (E.2 component values,
`reve3.py var`):

| Configuration | Gain 0.1 / 1 / 7 / 14 / 30 MHz, dB | Flatness 1-30 MHz, dB | Return loss in / out, worst to 30 MHz, dB | IIP3 7 / 28 MHz, dBm | IIP2 7 / 28 MHz, dBm | NF 7 MHz, dB | Isolation, adjacent, dB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nominal (Philips model) | -0.74 / -0.72 / -0.70 / -0.63 / -0.39 | 0.33 | 13.9 / 22.6 | 38.7 / 30.7 | 61.5 / 41.6 | 9.8 | 49 |
| slow: TF x 1.5 (fT near the 300 MHz minimum) | -0.74 / -0.72 / -0.69 / -0.58 / -0.12 | 0.60 | 14.0 / 19.9 | 38.7 / 29.3 | 61.8 / 36.4 | 9.9 | 45 |
| fast: TF x 0.7 | -0.74 / -0.72 / -0.71 / -0.66 / -0.53 | 0.19 | 14.0 / 24.7 | 38.7 / 31.3 | 61.3 / 43.9 | 9.8 | 52 |
| Cc at its 8 pF maximum: CJC x 2.5 | -0.74 / -0.72 / -0.72 / -0.69 / -0.69 | 0.07 | 10.4 / 23.0 | 37.1 / 26.0 | 49.0 / 30.7 | 9.8 | 49 |
| low gain: BF x 0.45 | -0.81 / -0.79 / -0.77 / -0.70 / -0.46 | 0.33 | 13.9 / 22.8 | 38.7 / 30.7 | 63.9 / 41.7 | 10.4 | 49 |
| high gain: BF x 1.35 | -0.72 / -0.70 / -0.69 / -0.62 / -0.38 | 0.33 | 14.0 / 22.5 | 38.7 / 30.7 | 61.0 / 41.5 | 9.7 | 49 |
| RB x 3 | -0.74 / -0.72 / -0.70 / -0.63 / -0.37 | 0.35 | 13.9 / 22.4 | 38.7 / 30.6 | 61.5 / 41.2 | 9.9 | 49 |
| slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2 | -0.74 / -0.72 / -0.71 / -0.62 / -0.28 | 0.44 | 10.2 / 19.9 | 36.9 / 23.8 | 49.4 / 26.8 | 9.9 | 44 |

**The collector capacitance matters most.** At the data-sheet maximum of 8 pF the 28 MHz intercept falls to
26 dBm, and with a slow die as well to 24 dBm: below the +30 dBm minimum. At 7 MHz
the intercept stays at 37 dBm or better across the whole range. So: **+30 dBm at 28 MHz is
met by the nominal model and not by its worst corner.** Typical 2222A dice measure 4 to 5 pF, between the two; the real figure for
the parts bought will not be known until a two-tone test is done on a built unit (commissioning 6.8), and that bench can only
give a lower bound. This is the main performance risk of the transistor change and it is not hidden by anything in this revision.

### 2.6 Decision

PXT2222A for all ten followers (configuration A). Against the brief's order of priorities:

| Priority | BFQ19S | PXT2222A |
| --- | --- | --- |
| 1. RF stability | Unstable in the model with realistic parasitics, with or without D26 and D27 (section 5.1) | No unstable mode found (sections 6 to 8) |
| 2. Protection and reliability | VEBO 3 V; needs D26, D27; base-current rating exceeded above +24 dBm | VEBO 6 V, 600 mA; D26, D27 fitted as well |
| 3. Availability | Discontinued | In production; one distributor reports constrained supply |
| 4. Dynamic range | IIP3 +39.9 / +36.5 dBm (7 / 28 MHz) | +38.7 / +30.7 dBm nominal in the like-for-like comparison, +37.9 / +30.2 dBm as built; the 28 MHz figure is uncertain by several dB (2.5) |

The BFQ19S remains the better transistor for linearity at the top of HF. It is rejected because it is discontinued and because,
with these models, it is the cause of the instability. If you hold a stock of BFQ19S and value 28 MHz linearity above everything
else, E.2's board is the one that takes it, with the stability caveats of section 5.1, which are now stronger than E.2 stated.

## 3. Gain

The original target was about +2.4 dB per output; E.2 gave -0.84 dB. Where the decibels go, at 7 MHz: the 1:2 step-up gives
+6.0 dB; the 47 ohm output resistor working into 50 ohm takes 6.0 dB; three followers, the bus resistors and the termination
account for the remaining 0.7 to 0.8 dB, and E.3's larger port stoppers for half a decibel more. With a follower architecture and a matched 50 ohm output the only large lever is the
transformer ratio.

| Change from the E.2 values (PXT2222A throughout) | Gain 7 / 30 MHz, dB | Input return loss, worst to 30 MHz, dB | IIP3 7 / 28 MHz, dBm | NF 7 MHz, dB | Amplifier mA |
| --- | --- | --- | --- | --- | --- |
| as E.2 values (port 32 mA, RI 100, driver 40 mA) | -0.70 / -0.39 | 13.9 | 38.7 / 30.7 | 9.83 | 333 |
| port current 45 mA | -0.68 / -0.34 | 14.0 | not run / 31.2 | 9.95 | 430 |
| port current 60 mA | -0.67 / -0.30 | 14.0 | not run / 31.3 | 10.08 | 541 |
| port base stopper RI 68 ohm | -0.55 / -0.21 | 14.0 | not run / 31.0 | 9.24 | 333 |
| port base stopper RI 47 ohm | -0.46 / -0.10 | 14.0 | not run / 31.2 | 8.86 | 333 |
| port base stopper RI 33 ohm | -0.39 / -0.04 | 14.0 | not run / 31.4 | 8.60 | 333 |
| driver current 60 mA | -0.69 / -0.37 | 13.9 | not run / 32.2 | 9.84 | 351 |
| driver stoppers 22 and 15 ohm | -0.70 / -0.47 | 14.0 | not run / 31.0 | 9.60 | 333 |
| port 45 mA and RI 47 | -0.44 / -0.06 | 14.0 | 40.8 / 31.6 | 8.89 | 430 |
| T1 1:2.25 (RT 278 ohm) | 0.22 / 0.46 | 12.2 | 37.7 / 29.5 | 9.25 | 333 |
| T1 1:2.5 (RT 344 ohm) | 1.03 / 1.17 | 10.7 | 36.6 / 28.5 | 8.78 | 333 |
| T1 1:3 (RT 495 ohm) | 2.35 / 2.20 | 8.1 | 34.9 / 26.8 | 8.20 | 333 |

- **Transformer ratio.** Every decibel of gain is a decibel of intercept and of compression point lost, because the followers see a
  larger swing: 1:2.5 gives +1.0 dB with IIP3 36.6 / 28.5 dBm; 1:3 gives +2.3 dB with 34.9 / 26.8 dBm and an input return loss of
  8 dB unless the low-pass filter is redesigned. The trip threshold would have to move as well, since the followers would clip
  3.5 dB earlier for the same level at the jack.
- **Bias current.** 45 or 60 mA per port changes the 28 MHz intercept by half a decibel for 100 to 200 mA more supply current.
  Not worth it. Driver current likewise.
- **Stoppers.** Lower port stoppers would recover gain and noise figure, but they are what damps the band-edge peak (6.8).
  They went up, not down, and the gain is 0.5 dB lower for it. The rows of this table
  were run with the 100 ohm value.
- **A voltage-gain stage** was not designed: the simpler levers were enough to show the trade, and the brief asks that such a
  stage be a separately evaluated candidate. None is proposed.

**Decision: T1 stays 1:2 and the gain is about -1.2 dB.** The 0 to +3 dB preference is not met. With the PXT2222A the
28 MHz intercept is already at the +30 dBm minimum, so there is nothing to trade. Winding T1 as 4 + 5 turns (1:2.25) gives +0.2 dB
at the cost of 1 dB of intercept and is a builder's option, not the default.

## 4. The E.2 instability: reproduced, and what causes it

### 4.1 Reproduction by a second method

E.2 found the oscillation in time-domain runs. Here the same netlists are analysed in the frequency domain, by identifying the
poles of the linearised circuit (method in 5.1). A pole pair to the right of the imaginary axis is a growing oscillation; sigma /
omega is its growth per radian. `reve3.py repro`.

| Transistor model | Parasitic model | Diodes | Right-half-plane (growing) pole pairs: frequency, sigma / omega | Least-damped decaying mode above 20 MHz |
| --- | --- | --- | --- | --- |
| E.2 approximate BFQ19S model | E.2 lossless track model | D26, D27 fitted | **637 MHz, +0.185** (4 nodes); **812 MHz, +0.019** (4 nodes) | 0.016 at 89 MHz |
| E.2 approximate BFQ19S model | E.3 lossy model | D26, D27 fitted | **604 MHz, +0.247** (4 nodes); **783 MHz, +0.067** (4 nodes) | 0.016 at 89 MHz |
| E.2 approximate BFQ19S model | E.2 lossless track model | D26, D27 out | none | 0.014 at 757 MHz |
| E.2 approximate BFQ19S model | E.3 lossy model | D26, D27 out | **764 MHz, +0.057** (5 nodes) | 0.016 at 89 MHz |
| E.2 approximate BFQ19S model | no track model | D26, D27 fitted | none | 0.016 at 89 MHz |
| Infineon BFQ19S model | E.2 lossless track model | D26, D27 fitted | **586 MHz, +0.175** (4 nodes); **769 MHz, +0.010** (5 nodes) | 0.016 at 89 MHz |
| Infineon BFQ19S model | E.3 lossy model | D26, D27 fitted | **549 MHz, +0.230** (4 nodes); **740 MHz, +0.064** (4 nodes) | 0.014 at 4266 MHz |
| Infineon BFQ19S model | E.2 lossless track model | D26, D27 out | none | 0.011 at 708 MHz |
| Infineon BFQ19S model | E.3 lossy model | D26, D27 out | **685 MHz, +0.060** (6 nodes) | 0.015 at 4231 MHz |
| Infineon BFQ19S model | no track model | D26, D27 fitted | none | 0.016 at 89 MHz |
| PXT2222A (Philips model) | E.2 lossless track model | D26, D27 fitted | none | 0.016 at 89 MHz |
| PXT2222A (Philips model) | E.3 lossy model | D26, D27 fitted | none | 0.016 at 89 MHz |
| PXT2222A (Philips model) | E.2 lossless track model | D26, D27 out | none | 0.016 at 89 MHz |
| PXT2222A (Philips model) | E.3 lossy model | D26, D27 out | none | 0.016 at 89 MHz |
| PXT2222A (Philips model) | no track model | D26, D27 fitted | none | 0.016 at 89 MHz |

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

| BFQ19S (Infineon model), E.2 circuit and routed lengths | Growing pole pairs | Least-damped decaying mode, 300 MHz to 1.5 GHz |
| --- | --- | --- |
| D26, D27 out: driver tracks only, lossless (the E.2 model) | none | 0.011 at 706 MHz |
| D26, D27 out: + collector tracks of Q1 and Q2 (9 mm each) | **672 MHz, +0.055** (4 nodes) | 0.079 at 930 MHz |
| D26, D27 out: + decoupling capacitor inductance and resistance (1.5 nH, 0.05 ohm) | none | 0.017 at 694 MHz |
| D26, D27 out: + collector tracks and decoupler inductance together | **663 MHz, +0.044** (5 nodes) | 0.033 at 1499 MHz |
| D26, D27 out: + 0.25 pF across each stopper body | none | 0.015 at 706 MHz |
| D26, D27 out: + port tracks and leads | none | 0.011 at 706 MHz |
| D26, D27 out: + track and dielectric loss only | **741 MHz, +0.002** (4 nodes) | 0.092 at 885 MHz |
| D26, D27 out: everything (the E.3 model) | **685 MHz, +0.060** (5 nodes) | 0.089 at 886 MHz |
| D26, D27 fitted: driver tracks only, lossless (the E.2 model) | **586 MHz, +0.174** (4 nodes); **769 MHz, +0.009** (4 nodes) | 0.094 at 927 MHz |
| D26, D27 fitted: + collector tracks of Q1 and Q2 (9 mm each) | **551 MHz, +0.217** (4 nodes); **743 MHz, +0.057** (4 nodes) | 0.090 at 928 MHz |
| D26, D27 fitted: + decoupling capacitor inductance and resistance (1.5 nH, 0.05 ohm) | **581 MHz, +0.172** (4 nodes); **766 MHz, +0.011** (4 nodes) | 0.096 at 926 MHz |
| D26, D27 fitted: + collector tracks and decoupler inductance together | **548 MHz, +0.212** (4 nodes); **739 MHz, +0.058** (4 nodes) | 0.094 at 928 MHz |
| D26, D27 fitted: + 0.25 pF across each stopper body | **586 MHz, +0.170** (4 nodes); **766 MHz, +0.006** (4 nodes) | 0.091 at 929 MHz |
| D26, D27 fitted: + port tracks and leads | **586 MHz, +0.174** (4 nodes); **769 MHz, +0.010** (4 nodes) | 0.098 at 929 MHz |
| D26, D27 fitted: + track and dielectric loss only | **590 MHz, +0.196** (4 nodes); **767 MHz, +0.018** (4 nodes) | 0.098 at 875 MHz |
| D26, D27 fitted: everything (the E.3 model) | **549 MHz, +0.230** (4 nodes); **740 MHz, +0.064** (4 nodes) | 0.098 at 877 MHz |
| PXT2222A in the E.2 circuit and layout, D26, D27 fitted: everything (the E.3 model) | none | 0.097 at 899 MHz |

Without the diodes: driver tracks only, lossless (the E.2 model): decays; + collector tracks of Q1 and Q2 (9 mm each): grows; + decoupling capacitor inductance and resistance (1.5 nH, 0.05 ohm): decays; + collector tracks and decoupler inductance together: grows; + 0.25 pF across each stopper body: decays; + port tracks and leads: decays; + track and dielectric loss only: grows; everything (the E.3 model): grows.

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

| Test circuit (what is known about it) | Poles found: frequency MHz, sigma / omega (negative = decaying) | Growing poles reported |
| --- | --- | --- |
| parallel RLC, +2 kohm: 503 MHz, zeta 0.0158 | n: 503.2, -0.0158 | none |
| parallel RLC, -2 kohm: 503 MHz, growing, sigma/w 0.0158 | n: 503.2, +0.0158 | 503.2 MHz, +0.0158 |
| parallel RLC, zeta 0.005 | n: 503.3, -0.0050 | none |
| two coupled tanks, the second with negative resistance (951 MHz, sigma/w 0.008), probed at the first only | n: 478, -0.0599 | none |
| the same, probed at both | n: 478, -0.0599; m: 959.4, +0.0073 | 959.4 MHz, +0.0073 |
| passive 7-element low-pass between 50 ohm terminations | n: 39.4, -0.1764 | none |
| passive: 200 ohm, 5 pF and 10 m of shorted lossless coax | n: 14.9, -0.0542, 24.9, -0.0325, 34.8, -0.0232, 44.8, -0.0180 | none |
| E.2 circuit, no track model, D26 and D27 fitted. E.2 transient: decays | lightly damped: none under 0.05 | none |
| E.2 circuit, E.2 track model, D26 and D27 fitted. E.2 transient: oscillates near 600 MHz, and near 733 MHz from rest | lightly damped: none under 0.05 | **637 MHz, +0.185** (4 nodes); **812 MHz, +0.019** (4 nodes) |
| E.2 circuit, E.2 track model, D26 and D27 out. E.2 transient: decays, ringing near 750 MHz with a time constant of about 15 ns (zeta about 0.014) | lightly damped: 757 MHz, -0.014 | none |

It recovers damping ratios to three figures, tells growing from decaying, reproduces E.2's 600 and 733 to 800 MHz oscillations
as two growing pole pairs, and gives 0.014 for the case E.2's transient put at about 0.014. Its known weakness is in the fourth
row: **a mode is found only from a node that can observe it**. That is why twelve nodes are probed, at every transistor of the
driver and at two ports.

Limits. It is a small-signal method at one operating point: large-signal behaviour is covered by the transients of 7.3.
"Pole-zero analysis" in the ngspice sense (the `pz` command) was not used: it does not converge on a circuit of this size.
Above about 1.5 GHz the result describes the passive network only, because the 2222A die has no gain there and its model is not
valid there.

### 5.2 Parasitic model

| Parasitic | Value | Basis |
| --- | --- | --- |
| Track lengths round Q1, Q2 and the sink | R4 far pad to C14 30.0 mm; R4 to Q1 base 2.8; Q1 emitter to R6 2.8, to D26 3.0; D26 to R4 3.0; R6 to Q2 base 2.8; Q2 emitter to D27 3.0, to C16 3.5; D27 to R6 3.0; D27 anode to Q3 3.5, to D28 3.5; Q3 base to D28 8.2 mm | **Extracted** from the routed board (`tracelen_e3.py`: shortest copper path between pad centres) |
| Track lengths at each port | stopper to base 2.9 mm; emitter to the 47 ohm resistor 15.3; emitter to the sink 12.5; collector to its decoupler 20.82 (including the 7.6 mm wire link); driver collectors to their decouplers 2.4 and 2.5 mm | **Extracted**; ports 1 and 8 checked equal |
| Track inductance and capacitance | 0.65 nH and 0.053 pF per mm (111 ohm) | **Calculated**: Hammerstad's microstrip formulas, 0.4 mm track, 70 um copper, 1.6 mm FR-4, permittivity 4.5. Varied: 0.25 and 0.8 mm width, permittivity 4.2 and 4.8, 1.5 mm board |
| Track model | sections of at most 2.5 mm, each a series L and R and a shunt C with a parallel loss resistor | A distributed line is warranted above about 1 GHz, where 30 mm is a quarter wave; 2.5 mm sections are under a twentieth of a wavelength at 3 GHz |
| Conductor loss | 17 milliohm per mm at 300 MHz (10 at 100 MHz, 31 at 1 GHz) | **Calculated** from copper's surface resistance over the track width, times 1.5 for the return current (the 1.5 is an **estimate**). Entered as a fixed resistance evaluated at 300 MHz, because one netlist has to serve AC and transient runs; runs repeated with the 100 MHz and 1 GHz values and with no loss at all |
| Dielectric loss | loss tangent 0.02 | **Assumed** (typical FR-4). Varied 0.01 to 0.03. Same fixed-frequency treatment |
| Lead inductance of an axial part | 6 nH lying flat, 9 nH standing on end | **Estimates**. Varied 3 to 12 and 5 to 15 nH |
| Capacitance across a resistor body | 0.25 pF | **Estimate**. Varied 0 to 0.5 pF |
| 100 nF decoupling capacitor | 1.5 nH and 0.05 ohm in series | **Estimates** for a leaded ceramic with its leads. Varied 0.5 to 3 nH, 0.01 to 0.2 ohm |
| Transistor packages | BFQ19S: Infineon's package model. PXT2222A: 1.5 nH base and emitter, 0.6 nH collector, 0.1 pF pad to pad | Maker's model; **estimates** |
| Diode capacitance (D26, D27) | 4 pF at zero bias, which is the 1N4148's maximum | Data-sheet maximum. Varied 1 to 8 pF |
| T1 | leakage 30 nH referred to the primary; 4 pF between windings, 3 pF across the secondary | **Assumed**; never measured. Varied 15 to 200 nH and half to double the capacitances. Core loss is not modelled |
| Coupling between a base track and the neighbouring emitter track | none; 0.2 and 0.5 pF in the sensitivity runs | **Estimate** of an upper bound for 3 mm of parallel run |
| Ground | ideal | The bottom layer is an unbroken plane under the amplifier; via and plane inductance are **not modelled** |
| Supply rail | regulator output impedance, C20 to C23 with their damping resistors, rail resistance and inductance per millimetre | As in rev D to E.2: **estimates**. It contains no model of the regulator's feedback loop |

Not modelled: radiation; coupling between tracks other than the one pair above; the enclosure; ground-plane and via inductance;
frequency dependence of the losses beyond the three evaluation points; transformer core loss. The first and the last make a real
board more damped than the model. The ground omission cuts the other way and is the main reason the bench procedure exists.

### 5.3 Acceptance criteria

1. No growing pole pair in any condition analysed.
2. Every case in which either fit reports a growing pole is settled by a transient.
3. Kicks and large-signal disturbances decay; nothing starts from rest.
4. Every mode between 100 MHz and 1.5 GHz has a damping ratio of at least 0.05, in rows without a lossless cable on a jack. (A
   lossless mismatched cable is an undamped resonator in its own right; those rows are judged on criterion 1.)
5. At each follower's base the loop ratio (impedance looking into the base over impedance looking back at the source) keeps
   clear of -1; its phase margin where it crosses the unit circle is reported against the brief's aim of 45 degrees.
6. Seen from two connectors, K above 1 with |delta| below 1, mu and mu' above 1, to 6 GHz.
7. All of it with D26 and D27 fitted, with eight, four, two and one output stages, and across the credible ranges of the
   transistor model and the parasitics.
8. Seen from all nine connectors at once: the scaled norm of the nine-jack scattering matrix below 1 at every frequency (7.6),
   for the nominal transistor model and for every corner of it that the data sheet allows. This is the condition under which
   **no** combination of passive terminations can make the linearised circuit oscillate.

Criteria 1 to 4, 6 and 7 were fixed before the final runs, as the brief asks. Two were changed during the work, and that is
recorded here, not tidied away. Criterion 5 first asked that the resistance of the stopper and source exceed the negative resistance
looking into the base at every frequency. The runs showed that to be the wrong test: every follower with a capacitive load
fails it over a wide band while being perfectly stable, because the negative resistance is in series with a large capacitive
reactance. It was replaced by the loop-ratio form above. Criterion 8 was added when the base-loop margins turned out poor near
60 MHz and a test was needed that did not depend on which terminations happened to be in the matrix; the circuit as first
drawn for E.3 failed it, and was changed (6.8).

Criterion 4's figure of 0.05 is a judgement: it corresponds to a resonance that dies to 37 % in about three cycles. It is not a
phase margin. **The brief's aims of 45 degrees of phase margin and 6 dB of gain margin are not met by every loop in this
design** (7.4); what is shown instead is the absence of growing modes, the damping of each mode, and criterion 8.

## 6. Remedies investigated

The brief lists seven kinds of remedy. Each was looked at on the PXT2222A circuit; G is section 2.

### 6.1 A new problem found on the way: T1's leakage inductance

The first analyses of the PXT2222A showed no instability but one lightly damped mode between 90 and 220 MHz whose frequency moved
with T1's leakage inductance. It is the leakage inductance resonating with the low-pass filter's end capacitor C7 in series with
the capacitance on T1's secondary. It exists with Q1 removed (a passive resonance of the input network). At the higher leakage
values Q1 makes it much worse (first row of the second table below against the R4 68 column of the first): at these
frequencies a 2222A follower's input looks like a capacitor with a negative resistance in series, which adds capacitance
across the termination R1 and cancels some of its damping. The leakage inductance has never been measured; 30 nH was assumed in
every revision.

Least-damped mode between 60 and 400 MHz, as damping ratio (frequency in MHz), E.3 circuit as routed (`reve3.py damp`):

| T1 leakage, nH (primary side) | R56 absent, R4 33 | R56 absent, R4 68 | R56 absent, R4 100 | R56 absent, R4 150 | R56 10, R4 68 | **R56 22, R4 68 (built)** | R56 47, R4 68 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | 0.083 (245) | 0.087 (257) | 0.076 (263) | 0.064 (266) | 0.258 (263) | **-** | 0.394 (70) |
| 30 | 0.027 (180) | 0.049 (183) | 0.056 (186) | 0.058 (189) | 0.170 (184) | **0.378 (73)** | 0.393 (70) |
| 60 | 0.003 (137) | 0.017 (136) | 0.027 (137) | 0.035 (138) | 0.104 (135) | **0.207 (136)** | 0.390 (70) |
| 120 | **grows** | 0.003 (107) | 0.007 (107) | 0.013 (107) | 0.070 (107) | **0.153 (106)** | 0.386 (72) |
| 200 | 0.002 (93) | - | 0.383 (67) | 0.345 (66) | 0.060 (93) | **0.129 (92)** | 0.315 (76) |

Without R56 the damping falls as the leakage rises and the mode becomes unstable or nearly so at 120 nH whatever the stopper.
**A resistor in series with C7 (R56) sits directly in the resonant current path** and makes the mode well damped
(0.13 or more) for any leakage from 15 to 200 nH. C7's reactance in band is over 190 ohm, so 22 ohm in series with it
does nothing measurable to the passband; it does weaken the filter's last shunt element in the stopband (section 10).
A dash in these tables means that no mode with a damping under 0.4 was confirmed by both fits in that range for that case; it
is not by itself evidence of good damping.

What else was tried for this mode, and failed:

| Tried instead of R56 (R56 shorted, R4 68) | Leakage 30 nH: least-damped mode 60 to 400 MHz | Leakage 120 nH |
| --- | --- | --- |
| Q1 removed (passive network alone) | 0.043 at 198 MHz | 0.028 at 108 MHz |
| 150 ohm + 10 pF across T1 secondary | 0.041 at 182 MHz | - |
| 68 ohm + 15 pF across T1 secondary | 0.034 at 181 MHz | - |
| 47 ohm in Q1's collector | 0.058 at 182 MHz | 0.004 at 106 MHz |
| 4.7 ohm in series with T1 primary, ahead of C7 | 0.050 at 183 MHz | 0.009 at 107 MHz |
| R5 150 ohm (Q1 at 35 mA) | 0.047 at 183 MHz | 0.006 at 107 MHz |
| R1 150 ohm | 0.048 at 182 MHz | 0.005 at 107 MHz |
| R6 47 ohm | 0.046 at 185 MHz | 0.008 at 107 MHz |
| T1 winding capacitances removed | 0.127 at 194 MHz | 0.016 at 117 MHz |

A snubber across T1's secondary adds capacitance and makes it worse. A resistor in Q1's collector, more current in Q1, a
different termination and series loss ahead of C7 do almost nothing. Only resistance in the loop itself works.

### 6.2 A. Stopper topology and where the diodes connect

Two connections for D26 and D27 were compared: cathode on the far side of the stopper (E.2's connection: the stopper is inside
the diode loop) and cathode on the base side (diode straight across the junction).

| Diode loop | Least-damped mode 400 MHz to 1.5 GHz | Growing poles |
| --- | --- | --- |
| as built (cathodes on the far side of the stoppers) | 0.113 at 680 MHz | none |
| cathodes on the base side of the stoppers | 0.043 at 703 MHz | none |
| cathodes on the base side, 10 ohm in series with each diode | 0.110 at 701 MHz | none |
| cathodes on the base side, 22 ohm in series | 0.177 at 664 MHz | none |
| as built, diodes of 8 pF | 0.119 at 536 MHz | none |
| as built, diodes of 1 pF | 0.223 at 1143 MHz | none |
| diodes out | 0.335 at 486 MHz | none |
| as built, leads 12 nH | 0.082 at 607 MHz | none |

Straight across the junction, the diode's capacitance and its lead inductance make a resonance of their own near 700 MHz with
little resistance in it. With the stopper in the loop that resonance is well damped. A resistor in series with each diode also
cures the first arrangement, at the cost of two more parts. **E.3 keeps E.2's connection** and gets the short loops by standing
the stoppers on end (section 11). Reverse base-emitter protection is the same either way: when the junction is reverse-biased
no current flows in the stopper, so the junction sees the diode's drop.

The stopper values: R4 (Q1) is raised from 33 to 68 ohm for the leakage mode (table above); R6 (Q2) stays at 22 ohm, where 15
to 47 ohm changed no mode's damping by more than 0.01 in the exploratory runs. The port stoppers are another matter: 6.8.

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
the wire link of the push-pull option, which puts about 21 mm of track and a lead between each port transistor
and its decoupler: this is in the model, and doubling it changed nothing. The regulator's own loop is not modelled (a bench
item since rev D).

### 6.7 F. Emitter degeneration and bias

More current in Q1 (R5 150 ohm, 35 mA) or in the driver (60 mA) changed the damping of the modes by 0.005 or less. No emitter
resistors were added. D28 stays; with it removed the 1.2 GHz sink mode is not there at all (below), so D28 is the source of
that mode, and it is the least-damped mode of the selected design between 100 MHz and 1.5 GHz:

| Case | Least-damped mode 900 MHz to 1.5 GHz |
| --- | --- |
| as built | 0.057 at 1169 MHz |
| D28 not fitted | 0.133 at 1073 MHz |
| Q3 removed | 0.135 at 1081 MHz |

It is the Schottky's capacitance resonating with its 12 mm loop, round a transistor (Q3, a 2N4401) with no
gain at 1.2 GHz. I left it: it is above the frequency where either transistor type has gain, its damping meets criterion 4, and
D28's job (section 9) matters more.

### 6.8 A second problem found on the way: a gain peak near 60 MHz with slow transistors

The base-loop margins (7.4) were poor just above the band, which led to the nine-jack test of 7.6. The circuit as first drawn
for E.3, with E.2's 100 ohm port stoppers, **failed that test for transistors at the slow end of the data sheet** (fT 300 MHz
at 20 mA, which the model reaches with the transit time multiplied by 1.5). The gain from the antenna jack to an output then
peaks at +7.3 dB near 60 MHz, and there are reactive terminations of the nine
jacks (an antenna that reflects out of band, together with unterminated cables of unlucky lengths on the outputs) for which the
model oscillates there: scaled norm 1.77. With nominal transistors the same circuit passes, with a peak of
+1.7 dB. None of the matrix rows had found it, because none combined slow transistors with that set of
reflections; the pole identification of those rows was correct as far as it went.

My reading of the cause: three followers in cascade. Above about 40 MHz the current gain of a slow 2222A is down to five or so
and lags by nearly 90 degrees. The output impedance of a follower fed from a resistance is then inductive, and a follower fed
from an inductive source has an output resistance that is negative. Q2, fed from Q1, presents that to the bus, where it meets the
input capacitance of eight port followers. The resistance in that loop is the port stoppers and the two small bus resistors.
The table is the evidence; the explanation is consistent with it (a smaller R4 helps, a larger R6 raises the peak, resistance
at the bus or the ports cures it) but was not proved separately.

![Gain and nine-jack norm near the band edge for 100 and 220 ohm port stoppers](../sim/amc21/plots_e3/band_edge.png)

Each row is the E.3 circuit as routed with one thing changed (`reve3.py jacks`):

| Condition | Scaled norm, largest between 20 and 300 MHz (at MHz) | Scaled norm, largest from 100 kHz to 6 GHz (at MHz) | Highest gain from antenna to OUT 1, dB (at MHz) | Largest transmission from an output back to the antenna jack, dB | Largest transmission between two outputs, dB |
| --- | --- | --- | --- | --- | --- |
| port stoppers 100 ohm, nominal transistors | 0.980 (106) | 0.9963 (6000.0) | +1.7 (56) | -47 | -20 |
| port stoppers 100 ohm, slow transistors | 1.770 (61) | 1.7702 (60.9) | +7.3 (60) | -32 | -14 |
| port stoppers 150 ohm, nominal transistors | 0.980 (106) | 0.9964 (6000.0) | +0.8 (54) | -48 | -25 |
| port stoppers 150 ohm, slow transistors | 1.074 (62) | 1.0736 (62.3) | +3.9 (58) | -37 | -20 |
| port stoppers 180 ohm, nominal transistors | 0.980 (106) | 0.9964 (6000.0) | +0.3 (54) | -49 | -27 |
| port stoppers 180 ohm, slow transistors | 0.980 (106) | 0.9964 (6000.0) | +2.5 (57) | -38 | -23 |
| port stoppers 220 ohm, nominal transistors | 0.980 (106) | 0.9965 (6000.0) | -0.5 (54) | -50 | -27 |
| port stoppers 220 ohm, slow transistors | 0.980 (106) | 0.9965 (6000.0) | +1.0 (56) | -40 | -26 |
| port stoppers 270 ohm, nominal transistors | 0.980 (106) | 0.9965 (6000.0) | -1.4 (43) | -51 | -27 |
| port stoppers 270 ohm, slow transistors | 0.980 (106) | 0.9965 (6000.0) | -0.6 (56) | -42 | -27 |
| port stoppers 100 ohm, bus resistors 22 ohm, slow transistors | 0.980 (106) | 0.9963 (6000.0) | +2.3 (57) | -38 | -21 |
| port stoppers 150 ohm, bus resistors 10 ohm, slow transistors | 0.980 (106) | 0.9964 (6000.0) | +2.4 (57) | -38 | -22 |
| port stoppers 100 ohm, 47 ohm + 47 pF from Q2 base to ground, slow transistors | 0.980 (106) | 0.9963 (6000.0) | +0.8 (43) | -42 | -25 |
| port stoppers 100 ohm, R4 33 ohm, slow transistors | 1.408 (64) | 1.4078 (63.8) | +4.9 (60) | -35 | -16 |
| port stoppers 100 ohm, R6 47 ohm, slow transistors | 1.722 (58) | 1.7224 (58.2) | +8.6 (57) | -32 | -16 |
| port stoppers 100 ohm, 33 ohm + 47 pF from the bus to ground, slow transistors | 4.488 (60) | 4.4879 (59.5) | +17.5 (58) | -23 | -8 |

What each cure costs in band (PXT2222A throughout, E.2's input filter values, no track model, as in the comparison tables of
section 2; `reve3.py vals`):

| R4 68 ohm and | Gain 7 / 30 MHz, dB | Noise figure 1 / 7 / 30 MHz, dB | IIP3 7 / 28 MHz, dBm | Isolation, adjacent outputs, dB | Output return loss, worst to 30 MHz, dB |
| --- | --- | --- | --- | --- | --- |
| port stoppers 100 ohm (E.2's value) | -0.71 / -0.38 | 10.2 / 10.3 / 11.2 | 38.6 / 30.6 | 49 | 23 |
| port stoppers 150 ohm | -0.93 / -0.69 | 11.0 / 11.1 / 12.2 | 38.3 / 30.3 | 50 | 20 |
| port stoppers 180 ohm | -1.07 / -0.90 | 11.5 / 11.6 / 12.8 | 38.1 / 30.2 | 50 | 18 |
| **port stoppers 220 ohm (fitted)** | -1.25 / -1.19 | 12.1 / 12.2 / 13.6 | 38.0 / 30.2 | 50 | 17 |
| port stoppers 220 ohm with R4 47 ohm | -1.24 / -1.19 | 11.9 / 12.0 / 13.4 | 38.0 / 30.2 | 50 | 17 |
| port stoppers 100 ohm, bus resistors 22 ohm | -1.07 / -0.92 | 10.7 / 10.8 / 11.9 | 38.1 / 30.2 | 36 | 21 |
| port stoppers 150 ohm, bus resistors 10 ohm | -1.07 / -0.91 | 11.2 / 11.3 / 12.5 | 38.1 / 30.2 | 43 | 19 |
| port stoppers 100 ohm, 47 ohm + 47 pF from Q2's base to ground | -0.70 / -0.61 | 10.2 / 10.3 / 11.4 | 37.6 / 23.4 | 48 | 23 |
| port stoppers 100 ohm, 68 ohm + 33 pF from Q2's base to ground | -0.70 / -0.48 | 10.2 / 10.3 / 11.3 | 38.0 / 26.3 | 49 | 23 |

- **Larger port stoppers** work and cost noise figure, a little gain and output return loss; isolation and intercept are
  untouched. 180 ohm passes with slow transistors at room temperature; 220 ohm also passes hot, cold, on a low rail, and with every
  lead and track doubled (7.6).
- **Larger bus resistors** (R10, R11) work and cost little noise, but they are shared by four outputs each, and isolation
  between neighbours falls to 36 dB with 22 ohm: under the 40 dB minimum.
- **A series RC from Q2's base to ground** works and costs the 28 MHz intercept (23 dBm with 47 ohm and
  47 pF): Q1, at 14 mA, cannot drive it.
- A smaller R4 helps a little. A larger R6 raises the peak. An RC from the bus to ground makes it much worse.

**Adopted: port stoppers R110 to R180 raised from 100 to 220 ohm.** With them the nine-jack test passes for every corner the
data sheet allows, and the worst peak among those is +2.7 dB ("slow transistors, leads 12 nH and all tracks doubled"). The cost is
1.9 dB of noise figure (12.2 dB at 7 MHz, 13.6 dB at
30 MHz, **over the brief's 12 dB maximum**), 0.54 dB of gain and an output return loss of
17 dB where 20 is preferred. That follows the brief's order: stability first, isolation and intercept
above noise figure, gain last. A unit that follows an active antenna will not notice 2 dB of noise figure; one fed from a
small passive antenna will, at the top of HF.

The margin is not unlimited. With the transit time doubled (fT about 225 MHz, outside the data sheet) the test fails again
with a norm of 1.12 and a peak of +3.1 dB. The band-edge response is measured on the bench
before the unit is trusted (commissioning, steps 5.7a and 6.4b), and the port stoppers must not be reduced below 180 ohm on
the strength of a quiet analyser alone.

### 6.9 Comparison

| Approach | Change | Effect on stability (simulated) | Cost in band | Parts | Decision |
| --- | --- | --- | --- | --- | --- |
| G. Slower transistor | BFQ19S to PXT2222A | Removes every growing pole above 100 MHz | IIP3 -6 dB at 28 MHz, -1 dB at 7 MHz | 10 parts changed, board re-laid | **Adopted** |
| C. Damper on C7 | R56, 22 ohm | Leakage mode from as low as growing to 0.13 or better | None found | +1 resistor | **Adopted** |
| A. Larger Q1 stopper | R4 33 to 68 ohm | Leakage mode damping roughly doubled before R56; margin after | Noise figure +0.4 dB | value only | **Adopted** |
| A. Larger port stoppers | R110 to R180, 100 to 220 ohm | Band-edge peak with slow transistors +7.3 to +1.0 dB; nine-jack norm 1.77 to 0.98 | Noise figure +1.9 dB, gain -0.5 dB, output return loss 17 dB | 8 values | **Adopted** |
| A. Larger bus resistors | R10, R11, 2.2 to 22 ohm | Cures the band-edge peak | Isolation 36 dB | 2 values | Rejected |
| C. RC at Q2's base | 47 ohm + 47 pF to ground | Cures the band-edge peak | IIP3 at 28 MHz 23 dBm | +2 | Rejected |
| C. RC on the bus | 33 ohm + 47 pF to ground | Much worse | - | +2 | Rejected |
| A. Diodes across the junction | cathodes to the base side | New 700 MHz mode at 0.04 | None | none | Rejected |
| A. Series resistor with each diode | 10 to 22 ohm | Cures the above | None | +2 | Not needed |
| C. Snubber on T1 secondary | 68 to 150 ohm + 10 to 15 pF | Worse | Loss above 20 MHz | +2 | Rejected |
| C. Resistor in Q1's collector | 47 ohm | None | Headroom | +1 | Rejected |
| F. More bias current | Q1 35 mA; driver 60 mA | None | +20 mA each | values | Rejected |
| B. Ferrite beads | - | Not analysed | Unknown | - | Bench option only |
| D. Other diodes | 1 to 8 pF | None needed | - | - | 1N4148 kept |
| E. Decoupling changes | 0.5 to 3 nH, 0.01 to 0.2 ohm | None | - | - | Kept as is |

The selected design is the simplest that passed: one transistor type, one added resistor, two changed values.

## 7. The selected design: results

E.3 circuit as routed, D26 and D27 fitted, parasitics from the final layout (5.2).

### 7.1 The matrix

189 conditions, twelve probe nodes each (`reve3.py matrix`, `results_e3_matrix.json`).

| Group | Rows | Rows with a confirmed growing pole | Rows where one fit reported a growing pole (checked by transient below) | Least-damped mode, 100 MHz to 1.5 GHz (rows without coax) | Least-damped mode, 20 MHz to 1.5 GHz (rows without coax) | The same, rows with lossless coax on a jack |
| --- | --- | --- | --- | --- | --- | --- |
| Source and load terminations: six sources by seven loads on all eight outputs | 42 | 0 | 9 | 0.057 at 1169 MHz | 0.014 at 52 MHz | 0.014 at 62 MHz |
| A different load on one output, or alternating loads | 7 | 0 | 4 | 0.057 at 1169 MHz | 0.057 at 1169 MHz | 0.016 at 398 MHz |
| One, two and four output stages fitted | 6 | 0 | 1 | 0.057 at 1168 MHz | 0.015 at 52 MHz | no such rows |
| Pad and filter combinations | 14 | 0 | 7 | 0.057 at 1169 MHz | 0.014 at 62 MHz | no such rows |
| Rail 5 to 12.6 V; -10 and 60 C | 12 | 0 | 5 | 0.056 at 1187 MHz | 0.016 at 52 MHz | no such rows |
| Transistor model across its range | 14 | 0 | 3 | 0.057 at 1171 MHz | 0.011 at 53 MHz | no such rows |
| Parasitic and component sensitivities, one at a time | 64 | 0 | 19 | 0.050 at 973 MHz | 0.016 at 52 MHz | no such rows |
| Thirty random cases: tolerances, model, parasitics, rail, temperature, source, and a different load on every output | 30 | 0 | 11 | - | - | 0.010 at 52 MHz |

![Damping ratio and frequency of the least-damped mode in every row of the matrix](../sim/amc21/plots_e3/matrix_damping.png)

- **Criterion 1: met.** No confirmed growing pole in any of the 189 rows.
- **Criterion 4: met, with nothing to spare at one corner.** In rows without coax, excluding the two deliberate fault rows with
  R56 shorted, the least-damped mode between 100 MHz and 1.5 GHz is **0.050 at 973 MHz** ("all track lengths doubled, leads 12 nH; source 1 uH, outputs open").
  In the circuit as routed, on 50 ohm, it is 0.057 at 1169 MHz: the sink and D28 mode of 6.7. The
  fault row "R56 shorted, T1 leakage 120 nH" gives 0.003, which is the reason R56 exists.
- **Below 100 MHz** the least-damped mode is 0.011 at 53 MHz, with the antenna jack on "1 uH". These are
  the input filters' own resonances when nothing resistive terminates them; with a 50 ohm source the corresponding mode has a
  damping of about 0.10. The mode near 52 MHz is passive: with Q1 removed it is still there, and Q1 changes it little:

| Antenna jack | Circuit | Least-damped mode 20 to 100 MHz |
| --- | --- | --- |
| open | as built | 0.015 at 52 MHz |
| open | Q1 removed (passive network alone) | 0.012 at 52 MHz |
| 1 uH | as built | 0.017 at 52 MHz |
| 1 uH | Q1 removed (passive network alone) | 0.013 at 52 MHz |
| 50 ohm | as built | 0.100 at 58 MHz |
| 50 ohm | Q1 removed (passive network alone) | 0.114 at 58 MHz |

  With the amplifier in place and the antenna jack open there is a second mode near 62 MHz of about the same damping. It
  belongs to the band-edge behaviour of 6.8 and 7.4: this corner of the spectrum, just above the low-pass filter's cut-off,
  is the least-damped part of the design, and criterion 4 does not cover it. Criterion 8 does.

- **Above 1.5 GHz** the least-damped mode found is 0.004 at 4640 MHz: lead and track resonances where no
  transistor on the board has gain. Reported, not judged.
- Rows with lossless coax show modes down to a damping of a few thousandths. They are the cables' own.

### 7.2 Transient check of every flagged case

In 59 of the 189 rows one of the two fits at some node reported a growing pole that the other did not confirm
(with lossless cables the response is a comb of resonances that a low-order fit follows badly). **Every one of those rows was
run as a transient** with kicks into the bus, Q1's base feed and a port emitter, 600 ns (`reve3.py verify`). **None grows**:
the largest ratio of ringing at the end of the run to ringing just after the kicks is 3.1e-02.

One thing has to be reported here. In the transient runs the coax lines are lossy lumped ladders (0.5 ns sections, 1.7 ohm per
metre, which is RG-58's loss at 100 MHz), not ngspice's ideal lossless line. The ideal line makes each run take ten to twenty
minutes. And earlier in this work, on the circuit with 100 ohm port stoppers, the one ideal-line run that went to its end,
with open-ended cable on every output and on the antenna jack at once, **grew**, to several volts at a port base.
That case was run again at the end of the work, on the final circuit with two integration methods, on the final circuit with the lumped cables, and on the 100 ohm circuit (`reve3.py ideal`):

| Run (open-ended cable on the antenna jack, 5 m, and on every output, 3 m; 300 ns) | Solver | Ringing just after the kicks, mV p-p | Ringing in the last 50 ns, mV p-p | Verdict |
| --- | --- | --- | --- | --- |
| ideal lossless lines, Gear order 2, 10 ps | - | - | - | **did not complete**: ngspice stopped with its time step collapsed (timestep = 1.25e-23 s) |
| ideal lossless lines, trapezoidal, 5 ps | - | - | - | **did not complete**: ngspice stopped with its time step collapsed (timestep = 6.25e-24 s) |
| lossy lumped ladders (as in every other transient), Gear order 2, 10 ps | reltol=1e-4 method=gear maxord=2, step 10p | 247 | 3.74 at 60 MHz | decays |
| ideal lossless lines, port stoppers 100 ohm (the circuit in which the growth was first seen), Gear order 2, 10 ps | - | - | - | **did not complete**: ngspice stopped with its time step collapsed (timestep = 1.25e-23 s) |

**None of the ideal-line runs completed this time**: ngspice stopped each one with its time step collapsed. That the ideal-line transient cannot be run reliably on this netlist is consistent with the earlier growth being the simulator's and not the circuit's, but it does not prove it, and the question stays open. What stands in its place: the same case with lossy lumped cables decays, on the final circuit and in every row of the check above, and the bound of 7.6 covers lossless cables of any length for the linearised circuit.

### 7.3 Transients

`reve3.py tran`. Ringing is measured after a cubic trend is removed from each window.

| Stimulus and terminations | Ringing just after, mV p-p | Ringing at the end of the run, mV p-p | Ratio | Verdict |
| --- | --- | --- | --- | --- |
| no excitation, 50 ohm everywhere | under 0.001 | under 0.001 | - | nothing starts |
| no excitation, source 1 uH, outputs open | under 0.001 | under 0.001 | - | nothing starts |
| no excitation, source open, outputs 100 pF | under 0.001 | under 0.001 | - | nothing starts |
| kick 20 mA into the bus; source 50, outputs 50 | 91.4 | 0.24 | 2.6e-03 | decays |
| kick 20 mA into the bus; source 1 uH, outputs open | 130 | 1 | 7.7e-03 | decays |
| kick 20 mA into the bus; source open, outputs 100 pF | 77.6 | 1.3 | 1.7e-02 | decays |
| kick 20 mA into the bus; source 50, outputs 3 m open coax | 104 | 0.32 | 3.1e-03 | decays |
| kick 20 mA into the bus; source short, outputs short | 78.7 | 0.11 | 1.4e-03 | decays |
| kick 20 mA into the bus; source 100 pF, outputs 1 m coax into 1 k || 20 pF | 107 | 0.29 | 2.8e-03 | decays |
| kick 20 mA into the bus; source 5 m coax, open, outputs 10 m coax, shorted | 104 | 3.7 | 3.5e-02 | decays |
| kick 5 mA into Q1's base feed | 159 | 8 | 5.0e-02 | decays |
| kick 20 mA into port 1's emitter | 114 | 0.029 | 2.5e-04 | decays |
| kick 20 mA into the driver collector rail | 52.8 | 0.0061 | 1.1e-04 | decays |
| kick into the bus, two outputs fitted, open | 171 | 0.68 | 4.0e-03 | decays |
| kick into the bus, slow and capacitive transistors | 90.1 | 2.8 | 3.1e-02 | decays |
| kick into the bus, fast transistors | 68.9 | 0.66 | 9.6e-03 | decays |
| kick into the bus, T1 leakage 120 nH | 87 | 0.22 | 2.6e-03 | decays |
| kick into the bus, leads 12 nH and tracks doubled | 127 | 1.7 | 1.3e-02 | decays |
| kick into the bus, -10 C | 129 | 0.8 | 6.3e-03 | decays |
| kick into the bus, 60 C, 12.6 V | 135 | 1.2 | 9.0e-03 | decays |
| overdrive: +20 dBm at 7 MHz for 1 us, then off | 1.39e+03 | 13 | 9.0e-03 | decays |
| overdrive: +20 dBm at 28 MHz for 1 us, then off, outputs open | 1.91e+03 | 50 | 2.6e-02 | decays |
| overdrive: +16 dBm at 1.8 MHz for 2 us, then off | 323 | 45 | 1.4e-01 | decays |
| antenna (50 ohm) disconnected for 300 ns and reconnected, as MUTE does; then a kick into the bus | 91.4 | 0.16 | 1.7e-03 | decays |
| supply ramped 0 to 12 V in 200 ns from a dead start | 0.00322 | 3.5e-05 | 1.1e-02 | decays |
| supply ramped 12 V to 0 in 200 ns | 0.0461 | 7.8e-05 | 1.7e-03 | decays |

**Criterion 3: met.** Nothing starts from rest, every kick decays, and the stage comes out of overdrive, a mute interruption and
both supply ramps without a sustained oscillation. The supply ramps take 200 ns, far faster than the real rail: they are a
violent disturbance, not a model of switch-on. The slow passage through low rail voltages is covered by the small-signal rows
at 5, 7, 9 and 10.5 V in the matrix.

### 7.4 Base loops

`reve3.py loop`. The base lead of each follower is opened in the netlist and the impedances seen each way are computed from
1 MHz to 6 GHz, for six source and load conditions, both extremes of the transistor model, a leakage of 120 nH, and doubled
tracks with 12 nH leads. The loop ratio is the impedance looking into the base divided by the impedance looking back at the
stopper and source; the loop is on the edge of oscillation where it equals -1. Stability itself is established in 7.1; this
table measures how near each loop comes. Figures are for 1 MHz to 1.5 GHz, the range in which the transistor model means
something.

| Base loop of | Cases | Closest approach of the loop ratio to -1, 1 MHz to 1.5 GHz | Smallest phase margin, to 1.5 GHz | Unit-circle crossings with less than 45 degrees | Closest approach above 1.5 GHz (passive network; transistor model not valid there) |
| --- | --- | --- | --- | --- | --- |
| Q1 | 10 | 0.52 at 53 MHz (model slow and capacitive; open source, outputs 100 pF) | 27 degrees at 53 MHz (model slow and capacitive; open source, outputs 100 pF) | 2 of 14 | 0.13 at 3961 MHz |
| Q2 | 10 | 0.69 at 53 MHz (model slow and capacitive; open source, outputs 100 pF) | 42 degrees at 101 MHz (50 source, outputs 3 m open coax) | 2 of 10 | 0.18 at 3611 MHz |
| port 1 follower | 10 | 0.89 at 103 MHz (50 source, outputs 3 m open coax) | 54 degrees at 71 MHz (50 source, outputs 3 m open coax) | 0 of 12 | 0.37 at 5599 MHz |
| port 8 follower | 10 | 0.86 at 73 MHz (50 source, outputs 3 m open coax) | 51 degrees at 71 MHz (50 source, outputs 3 m open coax) | 0 of 12 | 0.50 at 4549 MHz |

- The conductance looking into a follower's base is negative over a wide band whenever its load is capacitive. That is normal.
  It is also why the first form of criterion 5 was the wrong test (5.3): the lowest sum of series resistances round a loop is
  -2411 ohm, in loops that are stable.
- Closest approach of any loop ratio to -1: **0.52**. No loop comes closer than 0.05.
- **The brief's aim of 45 degrees of phase margin is not met.** The smallest is 27 degrees at
  53 MHz (Q1, "model slow and capacitive; open source, outputs 100 pF"), and 4 of the 48
  unit-circle crossings are under 45 degrees. The low ones lie just above the band, where the source seen by Q1 and Q2 is the
  reactive stopband of the input filter and of whatever is on the output cables. This is the result that led to 6.8 and to the
  test of 7.6, which bounds the consequence: with the port stoppers at 220 ohm no passive terminations make the loop
  oscillate, for any transistor the data sheet allows.
- No gain margin is quoted. This loop ratio is large at low frequency and crosses the negative real axis there with a
  magnitude far above 1, which is not an instability; a single "gain margin" number would mislead.

### 7.5 Two-port factors

`reve3.py kmu`, 100 kHz to 6 GHz, 60 points per decade.

| Two-port (others on 50 ohm) | Ports | K minimum (at MHz) | mu minimum (at MHz) | mu' minimum (at MHz) | |delta| maximum | S21 maximum, dB | S12 maximum, dB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all out | antenna to OUT 1 | 137.03 (59) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.5 | -50.2 |
| pad and both filters in | antenna to OUT 1 | 1646.11 (55) | 1.00 (6000) | 1.01 (6000) | 0.99 | -10.5 | -60.1 |
| AM reject in | antenna to OUT 1 | 136.71 (59) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.4 | -49.9 |
| OUT 1 to OUT 2 | OUT 1 to OUT 2 | 8.82 (6000) | 1.03 (3120) | 1.00 (6000) | 0.96 | -29.1 | -29.1 |
| OUT 1 to OUT 8 | OUT 1 to OUT 8 | 632.52 (2780) | 1.03 (3002) | 1.00 (6000) | 0.96 | -33.2 | -33.2 |
| slow and capacitive transistors | antenna to OUT 1 | 86.78 (55) | 1.00 (6000) | 1.01 (6000) | 0.99 | -1.4 | -43.8 |
| fast transistors | antenna to OUT 1 | 327.92 (59) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.9 | -56.9 |
| two outputs fitted | antenna to OUT 1 | 211.51 (57) | 1.00 (6000) | 1.01 (6000) | 0.99 | -1.3 | -52.0 |
| T1 leakage 120 nH | antenna to OUT 1 | 175.36 (57) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.9 | -52.4 |
| -10 C | antenna to OUT 1 | 174.39 (59) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.7 | -52.0 |
| 60 C | antenna to OUT 1 | 105.08 (59) | 1.00 (6000) | 1.01 (6000) | 0.99 | -0.3 | -48.1 |

Smallest K 8.82; smallest mu or mu' 1.00. **Criterion 6: met** (all above 1).
These describe the unit as seen from two connectors with the others on 50 ohm. E.2's oscillation would have passed this test,
which is why it is last in the list and carries the least weight.

### 7.6 Any passive terminations at all: the nine-jack test

The matrix can only sample terminations. This test covers all of them at once. The scattering matrix of the nine jacks (antenna
and eight outputs) is computed from 100 kHz to 6 GHz, 100 points per decade. If, after scaling the antenna jack against the
outputs, its largest singular value is below 1 at every frequency, then by the small-gain theorem no combination of passive
terminations on the nine jacks, cables of any length included, can produce an oscillation, given that the circuit is stable on
50 ohm (7.1). `reve3.py jacks`.

| Condition | Scaled norm, largest between 20 and 300 MHz (at MHz) | Scaled norm, largest from 100 kHz to 6 GHz (at MHz) | Highest gain from antenna to OUT 1, dB (at MHz) | Largest transmission from an output back to the antenna jack, dB | Largest transmission between two outputs, dB |
| --- | --- | --- | --- | --- | --- |
| as built | 0.980 (106) | 0.9965 (6000.0) | -0.5 (54) | -50 | -27 |
| pad and both filters in | 0.507 (82) | 0.9965 (6000.0) | -10.5 (54) | -60 | -27 |
| AM reject in | 0.981 (104) | 0.9965 (6000.0) | -0.4 (54) | -49 | -27 |
| HPF in | 0.981 (97) | 0.9999 (0.1) | -0.5 (54) | -50 | -27 |
| -10 C | 0.980 (106) | 0.9965 (6000.0) | -0.7 (54) | -52 | -27 |
| 60 C | 0.980 (106) | 0.9965 (6000.0) | -0.3 (54) | -48 | -27 |
| rail 11.4 V | 0.980 (106) | 0.9965 (6000.0) | -0.5 (54) | -49 | -27 |
| rail 12.6 V | 0.980 (106) | 0.9965 (6000.0) | -0.6 (54) | -50 | -27 |
| rail 7 V | 0.980 (106) | 0.9965 (6000.0) | +0.4 (56) | -46 | -27 |
| T1 leakage 120 nH | 0.980 (108) | 0.9965 (6000.0) | -0.9 (38) | -52 | -27 |
| leads 12 nH, all tracks doubled | 0.980 (106) | 0.9965 (6000.0) | +0.5 (54) | -48 | -28 |
| D26, D27 out | 0.980 (106) | 0.9965 (6000.0) | -0.7 (54) | -50 | -27 |
| transistors: slow: TF x 1.5 (fT near the 300 MHz minimum) | 0.980 (106) | 0.9965 (6000.0) | +1.0 (56) | -40 | -26 |
| transistors: fast: TF x 0.7 | 0.980 (106) | 0.9965 (6000.0) | -0.9 (44) | -56 | -27 |
| transistors: Cc at its 8 pF maximum: CJC x 2.5 | 0.980 (106) | 0.9965 (6000.0) | -1.4 (1) | -52 | -27 |
| transistors: low gain: BF x 0.45 | 0.980 (106) | 0.9965 (6000.0) | -0.6 (54) | -50 | -27 |
| transistors: high gain: BF x 1.35 | 0.980 (106) | 0.9965 (6000.0) | -0.5 (54) | -50 | -27 |
| transistors: RB x 3 | 0.980 (106) | 0.9965 (6000.0) | -0.4 (54) | -50 | -27 |
| transistors: slow and capacitive: TF x 1.5, CJC x 2.5, CJE x 1.2 | 0.980 (106) | 0.9965 (6000.0) | -1.4 (1) | -43 | -27 |
| slow transistors at 60 C | 0.980 (106) | 0.9965 (6000.0) | +1.4 (56) | -39 | -25 |
| slow transistors at -10 C | 0.980 (106) | 0.9965 (6000.0) | +0.6 (56) | -42 | -26 |
| slow transistors, rail 11.4 V | 0.980 (106) | 0.9965 (6000.0) | +1.1 (56) | -40 | -26 |
| slow transistors, leads 12 nH and all tracks doubled | 0.980 (106) | 0.9965 (6000.0) | +2.7 (57) | -38 | -24 |
| slow transistors, two outputs fitted | 0.980 (106) | 0.9965 (6000.0) | -1.3 (17) | -44 | -27 |
| slow transistors, four outputs fitted | 0.980 (106) | 0.9965 (6000.0) | -1.0 (54) | -43 | -27 |
| transistors: beyond the data sheet: TF x 2 (fT about 225 MHz) | 1.116 (58) | 1.1158 (58.2) | +3.1 (56) | -33 | -23 |

The bound is close to exact here. A search over the reflection phases of lossless terminations on all nine jacks, frequency by
frequency (`reve3.py worst`), comes within 0.008 of it, so a norm above 1 does mean that some set of passive terminations
brings a pole to the axis:

| Condition, 20 to 200 MHz | Scaled norm (upper bound), largest (at MHz) | Largest spectral radius found by the search (at MHz) | Largest difference between the two at any frequency |
| --- | --- | --- | --- |
| as built (220 ohm port stoppers), nominal transistors | 0.980 (108) | 0.980 (108) | 0.001 |
| as built, slow transistors | 0.980 (108) | 0.980 (108) | 0.002 |
| as built, transistors beyond the data sheet (TF x 2) | 1.107 (59) | 1.106 (59) | 0.002 |
| port stoppers 100 ohm, nominal transistors | 0.980 (108) | 0.980 (108) | 0.002 |
| port stoppers 100 ohm, slow transistors | 1.764 (61) | 1.763 (61) | 0.008 |

**Criterion 8: met for every row inside the data sheet.** Largest norm 0.9999 ("HPF in", at
0.1 MHz). The values near 1 are where a jack is almost a pure reactance and reflects nearly everything: the
antenna jack in the stopband of the low-pass filter (0.98 from about 70 MHz up), every jack towards 6 GHz, and the antenna jack at
100 kHz with the high-pass filter in. Those are passive reflections, which the test has to count at face value; between 20 and
300 MHz the largest figure in any of these rows is 0.981. **The last row, transistors slower than the data sheet permits,
fails** (1.12): see 6.8.

Limits of the test: small-signal; linearised at the operating point; the transistor model above 1.5 GHz; and 50 ohm stability
is taken from 7.1. It says nothing about a jack connected to something active.

### 7.7 Worst cases

| Measure | Worst value | Where |
| --- | --- | --- |
| Growing poles | none | 189 rows |
| Damping, 100 MHz to 1.5 GHz | 0.050 at 973 MHz | all track lengths doubled, leads 12 nH; source 1 uH, outputs open |
| Damping of the T1 leakage mode, as built | 0.13 | leakage 200 nH |
| Base loops: closest approach of a loop ratio to -1; smallest phase margin | 0.52; 27 degrees | section 7.4 |
| Nine-jack scaled norm, data-sheet corners | 0.9999 (passive reflection); 0.981 between 20 and 300 MHz | section 7.6 |
| Highest gain peak above the band, data-sheet corners | +2.7 dB at 57 MHz | slow transistors, leads 12 nH and all tracks doubled |
| K; mu | 8.82; 1.00 | section 7.5 |
| Transient, ringing at the end over ringing just after the stimulus | 1.4e-01 | overdrive: +16 dBm at 1.8 MHz for 2 us, then off |

## 8. The eight output stages

The output followers were in every analysis above, not assumed: two of them (ports 1 and 8, the ends of the two bus halves) are
probed at base and emitter in every row of the matrix; their base loops are in 7.4; rows with one output open, shorted, on
100 pF or on cable while the others are on 50 ohm, and with alternating loads, are group M; one, two and four fitted stages are
group N; a kick into a port emitter is in 7.3; port track lengths doubled, and stoppers of 100, 150, 180 and 330 ohm, are in group S.
Their stoppers were raised to 220 ohm for the reason given in 6.8.
No growing pole and no mode under 0.05 between 100 MHz and 1.5 GHz was found at a port in rows without coax.

Layout facts for each port (5.2): stopper to base 2.9 mm; emitter to the 47 ohm resistor 15.3 mm and to
the sink 12.5 mm. The emitter tracks are longer than in E.2, because the emitter is now on the far side of the
package from the sink; the analysis includes them at their routed length and at twice that. Coupling between neighbouring ports
is through the bus (in the model) and through 0.03 pF assumed between adjacent jacks; coupling between port strips on the board
is not modelled and is a bench item (commissioning 6.6).

Not covered: all eight ports are assumed identical; ports 2 to 7 are not probed individually.

## 9. Overload protection, re-evaluated

Nothing in the protection circuit changed: clamp, detector, thresholds, hold, latch, mute, lockout, K7, D28. Their logic and
timing results in the E.2 document (sections 4, 5, 7 and 8 there) were obtained with behavioural models that do not contain the
followers, and stand as they are; they were **not re-run**. What the transistor change affects is the stress on the followers
during the milliseconds before K7 opens, and that was re-run in full with the PXT2222A (`reve3.py e2:stress e2:stress8
e2:stressnd`, 196 runs).

Ratings (Nexperia data sheet, 2026-10-20): VEBO 6 V, VCEO 40 V, IC 600 mA, ICM 800 mA for 1 ms; no base-current rating is
published. The model has no base-emitter breakdown in it, so a reverse voltage above 6 V in these tables is what the junction is
asked to stand, not what it does.

| Stress, pad out, worst over 0.1 to 28 MHz and the filter states (rating) | +20 dBm | +21 dBm | +24 dBm | +27 dBm | +30 dBm | +37 dBm |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 reverse base-emitter voltage, V (6 V) | 0.00 (inside) | 0.28 (inside) | 0.61 (inside) | 0.80 (inside) | 0.91 (inside) | 0.97 (inside) |
| Q2 reverse base-emitter voltage, V (6 V) | 0.21 (inside) | 0.53 (inside) | 0.63 (inside) | 0.77 (inside) | 0.83 (inside) | 0.83 (inside) |
| Port follower reverse base-emitter voltage, V (6 V) | 0.64 (inside) | 0.84 (inside) | 0.31 (inside) | 1.61 (inside) | 5.47 (inside) | 7.11 (**1.19 x**) |
| Q1 base current peak, either direction, mA (no rating published) | 7 | 9 | 20 | 23 | 90 | 143 |
| Q2 base current peak, mA (no rating published) | 22 | 24 | 30 | 36 | 62 | 55 |
| Q2 collector current peak, mA, eight ports where run (600 mA; 800 mA for 1 ms) | 190 (inside) | 99 (inside) | 288 (inside) | 233 (inside) | 430 (inside) | 239 (inside) |
| Port follower collector current peak, mA (600 mA) | 87 (inside) | 90 (inside) | 90 (inside) | 90 (inside) | 96 (inside) | 95 (inside) |
| Sink Q3 collector current peak, mA (600 mA) | 186 (inside) | 76 (inside) | 295 (inside) | 107 (inside) | 427 (inside) | 219 (inside) |
| D26 / D27 peak current, mA (450 mA repetitive) | 1 / 2 | 1 / 1 | 18 / 11 | 87 / 40 | 231 / 101 | 410 / 84 |
| Clamp diode peak, mA (450 mA repetitive; 1 A for 1 ms) | 43 (inside) | 91 (inside) | 152 (inside) | 295 (inside) | 465 (**1.03 x**) | 974 (**2.16 x**) |
| Clamp string average, mA (150 mA) | 6 (inside) | 16 (inside) | 28 (inside) | 54 (inside) | 92 (inside) | 242 (**1.61 x**) |

With D26 and D27 left out:

| D26, D27 not fitted (rating) | +21 dBm | +24 dBm | +27 dBm | +30 dBm |
| --- | --- | --- | --- | --- |
| Q1 reverse base-emitter voltage, V (6 V) | 0.27 (inside) | 1.63 (inside) | 3.30 (inside) | 4.87 (inside) |
| Q2 reverse base-emitter voltage, V (6 V) | 0.61 (inside) | 3.18 (inside) | 1.98 (inside) | 3.87 (inside) |
| Port follower reverse base-emitter voltage, V (6 V) | 0.84 (inside) | 1.06 (inside) | 1.25 (inside) | 1.46 (inside) |

- **Q1 and Q2:** with D26 and D27 fitted their reverse base-emitter voltage stays at about a diode drop at every level
  (0.97 and 0.83 V at most). Without the diodes the 6 V rating
  still covers +30 dBm; the diodes are fitted anyway.
- **The port followers have no such diodes**, and at high levels the bus swings faster than their emitters can follow: the third
  row of the table, 5.5 V at +30 dBm against a 6 V rating and 7.1 V at +37 dBm. E.2 did not tabulate this.
- **Highest level with every checked stress inside its rating, pad out: +27 dBm** (E.2: +24 dBm, limited by the BFQ19S base
  current). The first ratings passed, at +30 dBm: clamp diode current 465 mA peak (450 mA repetitive).
  No transistor's average dissipation in any overload run exceeds 275 mW.
- No base-current rating is published for the PXT2222A, so the base currents in the table cannot be judged against one. They are
  far below the 600 mA collector rating and last milliseconds. That is an argument, not a rating.
- D28 still does its job: the sink's peak current stays at 427 mA at +30 dBm.

**Input limits claimed for E.3** (selected jack, 50 ohm source, pad out; from simulation and data-sheet arithmetic, **none
tested**): every checked part inside its rating up to **+27 dBm**. **+30 dBm (1 W) is kept as the outside engineering
target for the few milliseconds before K7 opens, and it needs physical validation**: in simulation it passes these ratings: clamp diode current 465 mA peak (450 mA repetitive).
Nothing higher is claimed for any duration. With the pad in, 10 dB more. Unselected jack, muted, and unpowered limits are
unchanged from E.2 (+30 dBm, +40 dBm, and +40 / +30 dBm with JP2 off). The trip thresholds are unchanged: the detector is ahead
of the amplifier. R56 does not alter them: C7 follows the clamp and the sense network.

Not re-run: the detector, logic, mute-timing and bypass analyses (unchanged circuits). Not modelled, as before: a failed
protection circuit; RF switching wear on K7.

## 10. HF performance against E.2

All from the netlist without the track model, eight outputs on 50 ohm, as in every earlier revision, so that the columns
compare (`reve3.py e2:ac e2:nf e2:lin e2:p1db e2:tol e2:env`; results in `results_e3_*.json`).

| Parameter | E.2 (BFQ19S), simulated | E.3 (PXT2222A), simulated | E.3 objective | Result |
| --- | --- | --- | --- | --- |
| Gain at 100 kHz / 1 / 7 / 14 / 30 MHz, dB | -0.86 / -0.84 / -0.84 / - / -0.95 | -1.28 / -1.25 / -1.25 / -1.22 / -1.20 | 0 to +3 dB preferred | **below the preference** (sections 3 and 6.8) |
| Flatness 1 to 30 MHz, dB peak to peak | 0.10 | 0.06 | 0.5 or less preferred | meets the preference |
| IIP3 at 7 MHz, dBm | 39.8 | 37.9 | +35 preferred, +30 minimum | meets the preference |
| IIP3 at 28 MHz, dBm | 36.4 | 30.2 | +35 preferred, +30 minimum | meets the minimum, not the preference; the minimum is not met at the worst corner of the transistor model (2.5) |
| IIP3 at 2 / 14 MHz, dBm | 39.9 / 38.7 | 40.1 / 35.0 |  |  |
| IIP2 at 7 MHz (sum product), dBm | 62.4 | 60.1 | +60 preferred | meets the preference |
| IIP2 at 28 MHz (sum product, at 56 MHz), dBm | 59.6 | 43.9 |  | 20 dB worse than the BFQ19S; the product falls outside HF |
| Input 1 dB compression, dBm | 18.0 | 18.5 | +18 preferred | meets the preference |
| Noise figure, 100 kHz to 28 MHz, dB | 10.5 to 10.6 | 12.1 to 13.5 | 10 or less preferred, 12 maximum | **not met** (the 220 ohm port stoppers: 6.8) |
| Input return loss, worst to 30 MHz, filters out, dB | 17.7 | 17.0 | 15 or more | meets the preference |
| Output return loss, worst to 30 MHz, dB | 35 | 17 | 20 or more preferred | **below the preference** |
| Isolation between adjacent outputs, dB | 66 | 51 | 40 minimum, 50 preferred | meets the preference. Set by 0.03 pF of assumed stray between jacks and, now, by the followers' own feedback; the layout decides |
| Amplifier current, mA | 332 | 333 | 400 or less preferred | meets the preference |
| Transistor | discontinued | in production | in production preferred | meets the preference |
| Reverse base-emitter protection | conditional (D26, D27 fitted only after a bench check) | D26, D27 fitted on Q1 and Q2 (rating 6 V). The port followers have no diodes and rely on that rating | required | see section 9: inside the rating at every level up to the outside target, in simulation |
| RF stability | growing oscillation in the model | no growing mode in any of the conditions run | required | met in simulation (sections 7, 8); to be confirmed on the bench |

Tolerance spread, 200 runs (pad resistors 5 %, other resistors 1 %, C0G and X7R 5 %, film 10 %, toroids 5 % (after trimming), low-pass inductors 3 % (VNA-selected); uniform, independent): gain at 7 MHz -1.33 to -1.16 dB; flatness 1 to 30 MHz at most 0.09 dB; input return loss with the filters out, worst run, 13.8 dB (95 % of runs better than 14.9 dB at 30 MHz).

Operating point against temperature and rail:

| Condition | Total mA | Port mA | Driver mA | TP4 / TP3 / port emitter, V | Gain 7 MHz, dB |
| --- | --- | --- | --- | --- | --- |
| 25 C, 12.0 V | 333 | 32.7 | 39.6 | 5.53 / 4.81 / 6.07 | -1.25 |
| -10 C | 331 | 32.5 | 39.4 | 5.48 / 4.69 / 6.01 | -1.23 |
| 0 C | 332 | 32.6 | 39.5 | 5.49 / 4.72 / 6.03 | -1.23 |
| 45 C | 334 | 32.7 | 39.6 | 5.56 / 4.86 / 6.10 | -1.25 |
| 60 C | 334 | 32.8 | 39.7 | 5.59 / 4.91 / 6.12 | -1.26 |
| 11.4 V | 329 | 32.5 | 39.3 | 5.22 / 4.49 / 5.72 | -1.25 |
| 12.6 V | 337 | 32.9 | 39.8 | 5.85 / 5.12 / 6.42 | -1.24 |

What E.3 cost and bought against E.2, in the model: third-order intercept 1.8 dB lower at 7 MHz
and 6.2 dB lower at 28 MHz (the transistor); second-order products of 28 MHz signals about
20 dB higher (they fall at 56 MHz); noise figure +2.9 dB at the top of the band and gain
-0.40 dB (the 220 ohm port stoppers of 6.8: with 100 ohm the noise figure was slightly better than E.2's);
output return loss 17 dB against 35; isolation 51 dB against 66. The filter's stopband with
R56: C7 no longer shunts to ground directly, so attenuation above about 100 MHz is a few decibels less than E.2's; at 88 MHz
the gain is -54 dB (E.2: -35 dB).

Thermal (Nexperia's 250 K/W for the standard SOT-89 footprint; E.2 assumed 125 K/W for the BFQ19S; other thermal resistances
assumed as in E.2):

| Case | Jack V | Room C | Inside air C | Regulator W / Tj C | Port follower mW / Tj C | Q2 mW / Tj C | Port sink mW / Tj C |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25 C, 12.0 V | 15.0 | 25 | 36 | 1.20 / 59 | 188 / 83 | 273 / 104 | 163 / 68 |
| 25 C, 12.0 V | 18.0 | 25 | 37 | 2.51 / 85 | 188 / 84 | 273 / 105 | 163 / 70 |
| 12.6 V | 18.0 | 35 | 47 | 2.26 / 90 | 197 / 96 | 286 / 119 | 175 / 82 |
| 60 C | 18.0 | 35 | 47 | 2.51 / 95 | 187 / 94 | 270 / 114 | 165 / 80 |
| 25 C, 12.0 V | 14.5 | 25 | 36 | 0.98 / 54 | 188 / 83 | 273 / 104 | 163 / 68 |

Q2 is the hottest transistor at up to 119 C junction (150 C maximum); the port followers reach 96 C. Both
are inside the data sheet's derating line (0.41 W allowed at 47 C on the standard footprint) but warmer than in E.2. A square
centimetre of collector copper would take 25 to 40 C off; the layout does not have it.

## 11. Layout

The mirrored pin order forced a new arrangement of the driver and of each port strip. Images: `hardware/amc21/img/revE3_q1q2.png`,
`revE3_port1.png`; E.2's are kept beside them.

| Connection | E.1 | E.2 | E.3 (routed) |
| --- | --- | --- | --- |
| Q1 stopper (R4) to Q1 base | 4.2 mm | 2.8 mm | 2.8 mm |
| Q1 emitter to D26 anode | 15.4 mm | 2.8 mm | 3.0 mm |
| D26 cathode to the far side of R4 | 8.3 mm | 3.0 mm | 3.0 mm |
| Q2 stopper (R6) to Q2 base | 3.8 mm | 2.6 mm | 2.8 mm |
| Q2 emitter to D27 anode | 27.5 mm | 2.6 mm | 3.0 mm |
| D27 cathode to the far side of R6 | 91.3 mm | 6.6 mm (from Q1's emitter) | 3.0 mm |
| Q2 emitter to the sink Q3 | 35.8 mm | 25.1 mm | 6.5 mm |
| Q2 emitter to C16 (bus) | - | 10.9 mm | 3.5 mm |
| Driver collectors to their decouplers | - | not fixed | 2.4 and 2.5 mm |
| D28 loop (both tracks) | - | 30.3 mm | 11.7 mm |
| R4 to C14 (feed from T1) | 17.2 mm | 29.4 mm | 30.0 mm |
| Q1 emitter net, total copper | 119.1 mm | 16.5 mm | 15.1 mm |
| Q2 emitter net, total copper | 55.7 mm | 36.5 mm | 17.7 mm |

Every diode and stopper connection is 3.0 mm or less. All of it is fixed copper in `place_single.py`, so the router cannot
lengthen it. The feed from C14 is still 30 mm; it is in series with T1's secondary and was run at half and at twice its
length. Each port: stopper to base 2.9 mm (unchanged); emitter to the output resistor 15.3 mm.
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
| Rule check on the exported netlist (`check.py` part 1) | Performed | Pass. 322 components, 171 nets, 702 pin connections. Documented exception as before: `PWR_FLAG` on GND, UIN and VLOG |
| Schematic against the simulation netlist (`check.py` part 2) | Performed | Pass. 184 simulation elements matched to parts by connection, polarity and value, including the PXT2222A pin order (pin 1 emitter, 3 base) against the simulated collector, base and emitter nodes |
| Relay static and transitional states (`check.py` part 3) | Performed | Pass, identical to E.2: 19683 pole-by-pole states, no antenna on ground. `relay_report_revE3.md` |
| Does the checker catch errors (`mutate.py`) | Performed | 29 of 29 caught, five of them new: BFQ19S pin order on Q1 and on the ports, R56 bypassed, R56 220 ohm, R4 6.8 ohm. `mutation_report_revE3.txt` |
| **KiCad DRC** | Performed (KiCad 7.0.11) | **0 violations, 0 unconnected pads, 0 footprint errors.** Nothing excluded or downgraded |
| Schematic-to-PCB connectivity (`check_pcb.py`) | Performed | Pass. 702 pads |
| Mechanical (`mech.py`) | Performed | 42 of 42 self-checks; nothing mechanical changed |
| Footprint and pin order of the PXT2222A | By data sheet (2026-10-20, supplied by you): 1 emitter, 2 collector, 3 base, tab = collector | **Not confirmed on a physical part.** Diode-check one before soldering (commissioning, general rules) |
| BOM consistency | Performed | BOM, costed BOM and order files generated from the design table |
| Semiconductor models against maker's S-parameters | **Not performed**: no S-parameter data obtained | Section 2.4 |
| Stability | Simulated: pole identification (189 conditions), transients, base loops, two-port factors, nine-jack bound | Sections 7 and 8. **The brief's phase-margin aim is not met** (7.4) |
| RF performance | Simulated | Section 10 |
| Overload stress | Simulated; protection logic and timing carried from E.2 unchanged | Section 9 |
| Anything measured on hardware | **Nothing** | |

## 13. Cost and risks

Eight-port build: **312.15 USD** (143.43 from prices read at DigiKey on 2026-12-15, 168.72 estimated), E.2: 309.36. Two-port
prototype on the full board: 272.28 USD. The ten PXT2222A cost about 5 USD against 4 USD for the BFQ19S; R56 adds a few cents.

| # | Risk | Consequence | What settles it |
| --- | --- | --- | --- |
| 1 | **The stability result rests on models**: a Philips-era 2222A parameter set not checked against Nexperia's current file, estimated lead and package inductances, an ideal ground | An oscillation the analysis did not predict | Commissioning steps 4.6a to 4.6k, 5.7, 6.4a. A model from nexperia.com should be compared with the one used before ordering if you can fetch it |
| 2 | **KiCad ERC not run** | An electrical-rule error `check.py` does not model | Run it in the GUI before ordering |
| 3 | **IIP3 at 28 MHz depends on the collector capacitance of the parts bought**: +30 dBm nominal, 26 dBm at the 8 pF data-sheet maximum | The +30 dBm minimum missed at the top of HF | Two-tone test (commissioning 6.8); this bench gives a lower bound only. No remedy exists short of a faster transistor, and none is in production |
| 4 | T1 leakage inductance never measured | The 90 to 220 MHz mode; R56 covers 15 to 200 nH in simulation | Commissioning 3.9 |
| 5 | Ground-plane and via inductance, track-to-track coupling and the enclosure are not modelled | Unknown modes, most likely above 500 MHz | The near-field and conducted searches |
| 6 | Q2 runs at up to 119 C junction on a footprint with little copper | Reduced life at high ambient | Commissioning 4.7, 6.7; add copper in a later revision if it measures hot |
| 7 | PXT2222A supply: one distributor reports constrained supply and takes no back-orders | Delay | Buy spares with the first order; DXT2222A (Diodes Inc.) is a possible second source, pin order and data not checked |
| 8 | The mirrored pin order | A BFQ19S fitted from old stock, or a PXT2222A fitted by habit the old way, does not work | Silkscreen, design-table notes, commissioning rules; mutation test proves the checker would catch it in the schematic |
| 9 | Isolation 51 dB in the model, set partly by the followers' feedback capacitance and partly by assumed strays | Could fall towards the 40 dB minimum | Commissioning 5.4, 6.6 |
| 10 | Ferrite beads were not analysed | If the bench finds an oscillation the stoppers do not cure, the bead option is untested | Measurement |
| 11 | **The band edge, 50 to 65 MHz, is the least-damped part of the design**: modes of damping 0.011 to 0.02 when the antenna jack is open or reactive, base-loop phase margins down to 27 degrees, and a gain peak that grows as the transistors get slower. With 220 ohm port stoppers the nine-jack bound holds for every data-sheet corner; it fails for transistors slower than the data sheet allows | A peak in the response near 60 MHz; with out-of-specification parts and unlucky cable lengths, an oscillation there | Commissioning 5.7a and 6.4b measure the peak. If it exceeds +3 dB, raise the port stoppers (270 to 330 ohm) before going on |
| 12 | Noise figure 12.1 to 13.5 dB, over the 12 dB maximum at the top of HF, because of the 220 ohm port stoppers | Sensitivity with a passive antenna on the higher bands | Not measurable on this bench alone (commissioning, first table). A bead on a smaller stopper might recover some of it; not analysed |
| 13 | An ideal-lossless-cable transient grew during this work (7.2), on the circuit with 100 ohm port stoppers; the repeat on the final circuit did not complete (the simulator failed), and the same case with lossy cables decays. Its cause was not established | If real, an oscillation with long unterminated cables on every jack | 4.6f and 6.4b with real cables |
| 14 to 32 | Everything in E.2's register that the transistor change does not touch: regulator stability, relay timing, single faults that defeat K7, the latch in a deep brownout, bypass unprotected when enabled, LM2940 stock, T1 core loss, enclosure details, estimated prices, bias-tee hazards | As E.2 | As E.2 (section 13 there) |

Closed since E.2: the BFQ19S last-time-buy; the conflict between the two BFQ19S data-sheet editions; Q1 base current over its
rating; the conditional fitting of D26 and D27. E.2's risk 1 (the simulated oscillation) is closed for this revision by the
change of transistor, and replaced by risk 1 above.

## 14. Fabrication readiness

**CONDITIONAL GO: experimental fabrication only**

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
| Band-edge peak near 60 MHz | +2.7 dB at worst inside the data sheet; nine-jack bound fails at twice the nominal transit time | 5.7a, 6.4b |
| 28 MHz linearity | 24 to 31 dBm across the model range | 6.8 |
| ERC | - | Ten minutes in the KiCad GUI, **before ordering** |

Before ordering boards: run ERC; if you can, download Nexperia's PXT2222A SPICE model and compare its capacitances and transit
time with section 2.4; find an LM2940CT-12 in stock (E.2's note stands). Build the two-port prototype first.

What you give up by building E.3 instead of E.2: 6 dB of third-order intercept at 28 MHz and 2 dB at 7 MHz, and
2.9 dB of noise figure. What you get: a transistor you can buy, an amplifier that is stable in the model with its
protection diodes fitted and with any passive terminations, and +27 dBm inside ratings where E.2 had +24 dBm.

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
