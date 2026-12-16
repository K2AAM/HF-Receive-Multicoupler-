# Sections 0 to 3 of docs/amc21-revE3.md: status, change list, transistor selection, gain. Executed by make_doc_e3.py with J(), md(), HW in scope.
C = {r['case'][:2].strip(): r for r in J("cand")}; CA = J("cand"); OP = {r['case']: r for r in J("opt")}; VR = J("var"); VL = J("vals")
def prow(r, name=None):
    t7, t28 = r['tt_7'], r['tt_28']; g = r['gain']
    return (name or r['case'], f"{g['0.1']:.2f} / {g['1']:.2f} / {g['7']:.2f} / {g['14']:.2f} / {g['30']:.2f}", f"{r['flat_1_30']:.2f}", f"{-r['s11_worst']:.1f} / {-r['s22_worst']:.1f}", f"{t7['iip3']:.1f} / {t28['iip3']:.1f}" if 'iip3' in t28 else f"{t7['iip3']:.1f} / did not converge",
            f"{t7['iip2']:.1f} / {t28['iip2']:.1f}" if 'iip2' in t28 else f"{t7['iip2']:.1f} / -", f"{r['nf']['7']:.1f}", f"{r['iso_adj_min']:.0f}", f"{r['i_total_mA']:.0f}")
HDR = ["Configuration", "Gain 0.1 / 1 / 7 / 14 / 30 MHz, dB", "Flatness 1-30 MHz, dB", "Return loss in / out, worst to 30 MHz, dB", "IIP3 7 / 28 MHz, dBm", "IIP2 7 / 28 MHz, dBm", "NF 7 MHz, dB", "Isolation, adjacent, dB", "Amplifier mA"]
names = {"C0": "C. BFQ19S throughout, E.2's approximate model", "C": "C. BFQ19S throughout, Infineon's model", "A1": None, "A2": "A. PXT2222A throughout", "A3": "A. 2N4401 throughout (TO-92)", "A4": "A. BFP196W throughout", "A5": "A. BFR193W throughout",
         "B1": "B. BFP196W drivers, BCX56 ports", "B2": "B. BFP196W drivers, PXT2222A ports", "B3": "B. BFQ19S drivers, PXT2222A ports", "B4": "B. PXT2222A drivers, BCX56 ports", "R1": "Reference: 2N5109 throughout", "R2": "Reference: BFR106 throughout"}
rows = []
for r in CA:
    k = r['case'][:2].strip(); nm = names.get(k) or ("A. BCX56-16 throughout (BCX56 parameter set)" if "BCX56 parameter" in r['case'] else "A. BCX56-16 / BCP56-16 throughout (BCP56-16 parameter set)")
    st = "discontinued" if k in ("C0", "C", "A4", "A5", "B1", "B2", "B3", "R1", "R2") else "in production"
    rows.append(prow(r, f"{nm} [{st if k not in ('B4',) else 'in production'}]"))
T_CAND = md(HDR, rows)
pxt = CA[4]; bfq = CA[1]; assert "PXT2222A throughout" in pxt['case'] and "Infineon" in bfq['case']
T_VAR = md(HDR[:1] + HDR[1:8], [prow(r)[:8] for r in VR])
T_VALS = md(["Stoppers"] + HDR[1:8], [prow(r)[:8] for r in VL])
def orow(k): r = OP[k]; return (k, f"{r['gain']['7']:.2f} / {r['gain']['30']:.2f}", f"{-r['s11_worst']:.1f}", (f"{r['tt_7']['iip3']:.1f} / " if 'tt_7' in r and 'iip3' in r['tt_7'] else "not run / ") + f"{r['tt_28']['iip3']:.1f}", f"{r['nf']['7']:.2f}", f"{r['i_total_mA']:.0f}")
T_OPT = md(["Change from the E.2 values (PXT2222A throughout)", "Gain 7 / 30 MHz, dB", "Input return loss, worst to 30 MHz, dB", "IIP3 7 / 28 MHz, dBm", "NF 7 MHz, dB", "Amplifier mA"], [orow(k) for k in OP])
vl = {r['case']: r for r in VL}; V100 = vl["RS1 68, RI 100"]; V220 = vl["RS1 68, RI 220"]; VB22 = vl["RS1 68, RI 100, bus resistors 22"]; VZ = vl["RS1 68, RI 100, 47 ohm + 47 pF from Q2 base to ground"]
def vrow(k, nm): r = vl[k]; return (nm, f"{r['gain']['7']:.2f} / {r['gain']['30']:.2f}", f"{r['nf']['1']:.1f} / {r['nf']['7']:.1f} / {r['nf']['30']:.1f}", f"{r['tt_7']['iip3']:.1f} / {r['tt_28']['iip3']:.1f}", f"{r['iso_adj_min']:.0f}", f"{-r['s22_worst']:.0f}")
T_VALS2 = md(["R4 68 ohm and", "Gain 7 / 30 MHz, dB", "Noise figure 1 / 7 / 30 MHz, dB", "IIP3 7 / 28 MHz, dBm", "Isolation, adjacent outputs, dB", "Output return loss, worst to 30 MHz, dB"],
             [vrow("RS1 68, RI 100", "port stoppers 100 ohm (E.2's value)"), vrow("RS1 68, RI 150", "port stoppers 150 ohm"), vrow("RS1 68, RI 180", "port stoppers 180 ohm"), vrow("RS1 68, RI 220", "**port stoppers 220 ohm (fitted)**"),
              vrow("RS1 47, RI 220", "port stoppers 220 ohm with R4 47 ohm"), vrow("RS1 68, RI 100, bus resistors 22", "port stoppers 100 ohm, bus resistors 22 ohm"), vrow("RS1 68, RI 150, bus resistors 10", "port stoppers 150 ohm, bus resistors 10 ohm"),
              vrow("RS1 68, RI 100, 47 ohm + 47 pF from Q2 base to ground", "port stoppers 100 ohm, 47 ohm + 47 pF from Q2's base to ground"), vrow("RS1 68, RI 100, 68 ohm + 33 pF from Q2 base to ground", "port stoppers 100 ohm, 68 ohm + 33 pF from Q2's base to ground")])
d28 = pxt['tt_28']['iip3'] - bfq['tt_28']['iip3']; d7 = pxt['tt_7']['iip3'] - bfq['tt_7']['iip3']
slow = [r for r in VR if r['case'].startswith("slow and capacitive")][0]; cc = [r for r in VR if r['case'].startswith("Cc at its 8 pF")][0]
S1 = f"""# AMC-21-architecture multicoupler: revision E.3 (transistor change and RF stability)

**Status: design and simulation only. Nothing has been built or measured.** Every performance, stability and stress figure here is an
ngspice result, or arithmetic from data-sheet ratings. Figures that rest on an assumption or an estimate say so.
**KiCad's electrical rules check (ERC) was again not performed**: the only KiCad available to this work is 7.0.11, which has no
command-line ERC. Section 12 lists every check with its status.

**Fabrication readiness: {DECISION}** (section 14).

What this revision found and did, in five lines:

1. **There is no currently manufactured replacement for the BFQ19S of the same kind.** Every medium-power RF transistor of several
   gigahertz that I checked is discontinued at its maker. The best part in production is the **Nexperia PXT2222A** (a 2222A in
   SOT-89), and E.3 uses it for all ten followers. It costs about {E2['ip3'][28.0] - E3['ip3'][28.0]:.0f} dB of third-order intercept at 28 MHz
   ({E3['ip3'][28.0]:.1f} dBm for E.3 as built against {E2['ip3'][28.0]:.1f} dBm for E.2, in simulation) and about {E2['ip3'][7.0] - E3['ip3'][7.0]:.0f} dB at 7 MHz.
2. **The E.2 oscillation was real in the model, and worse than E.2 reported.** Reproduced by an independent method, it appears with
   Infineon's own BFQ19S model as well as with my approximate one, and with a fuller parasitic model the BFQ19S version is
   unstable even with D26 and D27 left out.
3. **With the PXT2222A no unstable mode was found** in {N_ROWS} simulated conditions, with D26 and D27 fitted. One new
   lightly damped resonance (T1's leakage inductance against the low-pass filter's end capacitor) was found and damped with one
   resistor, R56.
4. **A second weakness turned up at the band edge and was removed.** With transistors at the slow end of the data sheet and
   E.2's 100 ohm port stoppers, the gain peaked by {J100S['s21_peak_dB']:.0f} dB near 60 MHz and an unlucky set of reactive
   terminations could make the model oscillate there. The eight port stoppers are now 220 ohm. That passes for every transistor
   the data sheet allows, and costs {V220['nf']['7'] - V100['nf']['7']:.1f} dB of noise figure: {E3['nf_lo']:.1f} to
   {E3['nf_hi']:.1f} dB, **over the 12 dB maximum** at the top of the band.
5. **Gain is about {G7:.1f} dB.** Raising it costs intercept decibel for decibel, and intercept ranks higher.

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
layers of 2 oz copper. The design table has {NPARTS} entries (E.2: 321): R56 is the only new part.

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

{T_CAND}

What it shows:

- **BCX56-16 / BCP56-16 (the brief's suggestion): not usable here.** With either parameter set the third-order intercept at
  28 MHz collapses to about +11 dBm, the gain peaks by 2 to 3 dB at 30 MHz and the input return loss falls to 6 or 7 dB. The die is
  too slow and too capacitive (about 6 pF collector capacitance and a transit time near 0.7 ns): at 28 MHz it has a current gain of
  about 6 and cannot hold a follower linear. Its higher current and voltage ratings do not help.
- **PXT2222A throughout: the only candidate in production that meets the minimum.** {pxt['tt_7']['iip3']:.1f} dBm at 7 MHz and
  {pxt['tt_28']['iip3']:.1f} dBm at 28 MHz, noise figure {pxt['nf']['7']:.1f} dB, isolation {pxt['iso_adj_min']:.0f} dB in this like-for-like comparison. E.3 as
  built differs from this row in its input filter and its port stoppers; its own figures are in section 10
  ({E3['ip3'][7.0]:.1f} and {E3['ip3'][28.0]:.1f} dBm, noise figure {E3['nf_lo']:.1f} to {E3['nf_hi']:.1f} dB).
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
| Noise | NF 10.5 dB for the unit | {pxt['nf']['7']:.1f} dB for the unit (lower: less base resistance) | about 10.5 dB |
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

{T_VAR}

**The collector capacitance matters most.** At the data-sheet maximum of 8 pF the 28 MHz intercept falls to
{cc['tt_28']['iip3']:.0f} dBm, and with a slow die as well to {slow['tt_28']['iip3']:.0f} dBm: below the +30 dBm minimum. At 7 MHz
the intercept stays at {min(r['tt_7']['iip3'] for r in VR):.0f} dBm or better across the whole range. So: **+30 dBm at 28 MHz is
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
| 4. Dynamic range | IIP3 +39.9 / +36.5 dBm (7 / 28 MHz) | +{pxt['tt_7']['iip3']:.1f} / +{pxt['tt_28']['iip3']:.1f} dBm nominal in the like-for-like comparison, +{E3['ip3'][7.0]:.1f} / +{E3['ip3'][28.0]:.1f} dBm as built; the 28 MHz figure is uncertain by several dB (2.5) |

The BFQ19S remains the better transistor for linearity at the top of HF. It is rejected because it is discontinued and because,
with these models, it is the cause of the instability. If you hold a stock of BFQ19S and value 28 MHz linearity above everything
else, E.2's board is the one that takes it, with the stability caveats of section 5.1, which are now stronger than E.2 stated.

## 3. Gain

The original target was about +2.4 dB per output; E.2 gave -0.84 dB. Where the decibels go, at 7 MHz: the 1:2 step-up gives
+6.0 dB; the 47 ohm output resistor working into 50 ohm takes 6.0 dB; three followers, the bus resistors and the termination
account for the remaining 0.7 to 0.8 dB, and E.3's larger port stoppers for half a decibel more. With a follower architecture and a matched 50 ohm output the only large lever is the
transformer ratio.

{T_OPT}

- **Transformer ratio.** Every decibel of gain is a decibel of intercept and of compression point lost, because the followers see a
  larger swing: 1:2.5 gives +1.0 dB with IIP3 36.6 / 28.5 dBm; 1:3 gives +2.3 dB with 34.9 / 26.8 dBm and an input return loss of
  8 dB unless the low-pass filter is redesigned. The trip threshold would have to move as well, since the followers would clip
  3.5 dB earlier for the same level at the jack.
- **Bias current.** 45 or 60 mA per port changes the 28 MHz intercept by half a decibel for 100 to 200 mA more supply current.
  Not worth it. Driver current likewise.
- **Stoppers.** Lower port stoppers would recover gain and noise figure, but they are what damps the band-edge peak (6.8).
  They went up, not down, and the gain is {V100['gain']['7'] - V220['gain']['7']:.1f} dB lower for it. The rows of this table
  were run with the 100 ohm value.
- **A voltage-gain stage** was not designed: the simpler levers were enough to show the trade, and the brief asks that such a
  stage be a separately evaluated candidate. None is proposed.

**Decision: T1 stays 1:2 and the gain is about {G7:.1f} dB.** The 0 to +3 dB preference is not met. With the PXT2222A the
28 MHz intercept is already at the +30 dBm minimum, so there is nothing to trade. Winding T1 as 4 + 5 turns (1:2.25) gives +0.2 dB
at the cost of 1 dB of intercept and is a builder's option, not the default.
"""
