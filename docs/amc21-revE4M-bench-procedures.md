# AMC-21 (E.4 and E.4-M) — bench measurement procedures with the owner's equipment

Branch `amc21-revE4-M`. Status: **procedures only. Nothing here has been carried out, and no figure in this document is a
measurement.** Expected values are quoted from simulation (named) so that a result can be compared against a prediction;
they are not acceptance evidence. Fabrication and mains operation are not authorised by this document.

## 0. Equipment and what it can and cannot do

| Item (owner's) | Role here | Limits that matter (source) |
| --- | --- | --- |
| R&S SMG signal generator | Tone 1; CW drive for gain, compression, isolation | Frequency and level range, harmonics and spurious **to be read from the owner's SMG manual / data sheet** before use; not verified here |
| HP 8601A sweep generator | Tone 2 (CW); swept response | **To be confirmed from the HP manual** (commonly listed as 0.1–110 MHz). A sweep generator's harmonics are usually much worse than a synthesiser's: always follow it with a low-pass filter for IM work (§2.3) |
| Kay 431C variable attenuators ×2 | Generator isolation and level setting | Step range, accuracy and frequency range **to be confirmed from the Kay data**; check each step with the VNA before relying on it (§1.3) |
| Mini-Circuits ZSC-2-1 (owner's unit; standard, not a -19 variant) | Two-tone combiner, 50 Ω | Published: 2-way 0°, 50 Ω, **0.1–400 MHz**, isolation about 26 dB at 0.1 MHz (typ.), 1 W max as a splitter, 0.125 W internal dissipation (Mini-Circuits ZSC-2-1+ data sheet). **Not usable below 100 kHz.** |
| HP 5246L frequency counter | Tone-frequency and spacing checks, generator frequency verification | Counting range set by the mainframe and the **installed plug-in**; read both from the instrument / its manual before use. A counter, not a level meter |
| TinySA Ultra | Spectrum / level measurement | Its own intermodulation and spurious responses are **not known here**; they are measured as part of the residual test (§2.2). Treat its absolute level accuracy as ±1–2 dB (assumption) until checked against the calibrated SMG output; all IM results are taken as level **differences** on the same analyser setting |
| SV4401A VNA (owner's "S4401A") | Gain, flatness, S11/S22, isolation, fixture and connector characterisation | Published (WiMo listing): 50 kHz–4.4 GHz, S21 dynamic range 75 dB, S11 dynamic range 50 dB; supplied with an SMA open/short/load kit. **Its lowest frequency is 50 kHz**, so 10–50 kHz is not covered. SOLT calibration at the fixture reference plane (a thru adapter as the thru standard) for every S-parameter measurement |
| Tek 2465A | Relay timing, supply transients, bias waveform checks | 350 MHz analogue oscilloscope (owner). Use ×10 probes with short ground springs at RF. Its probe grounds are at protective earth: never connect it to the mains primary (see `amc21-revE4M-safety.md`) |
| HP 34401A | DC bias, supply currents, attenuator / resistor checks, bonding resistance | DC and low-frequency AC only. **Not an HF power or level meter**: no RF level in these procedures is read with it |
| B&K Precision 1652 | Bench DC supply for module tests | Published: two 0–24 V outputs at 0–500 mA each, plus a fixed 5 V / 4 A output; series tracking for higher voltage, parallel for higher current (B&K 1651A/1652 data sheet). **So: at most 48 V / 0.5 A (series) or 24 V / 1 A (parallel).** See §6 for the consequences |

## 1. Preparation (once)

1.1 **Reference plane and cables.** Use the same set of short BNC/SMA cables for every test, labelled. Calibrate the VNA at the
cable ends that will meet the DUT or fixture.

1.2 **Terminations.** Eight 50 Ω terminations (BNC), checked with the VNA (return loss better than 30 dB below 50 MHz). Every
unused AMC-21 output is terminated during every RF test: isolation and stability depend on it.

1.3 **Attenuator check.** With the VNA, record S21 of each Kay 431C at 1, 7, 14, 30 and 50 MHz for the steps you will use (0, 3, 6,
10, 20 dB) and S11 at 0 dB. Keep the table with the test record.

1.4 **Combiner check (ZSC-2-1).** With the VNA, three ports terminated as appropriate:
- S21 and S31 (sum → each port): expect about −3.2 to −3.6 dB for the ZSC-2-1 per its data sheet (total loss);
- isolation S23 (port 1 ↔ port 2, sum port terminated): about 25–26 dB typical for the ZSC-2-1;
- all three return losses.
Measure from 100 kHz (the ZSC-2-1's lower limit) to 60 MHz. The owner's unit is the standard ZSC-2-1 (0.1–400 MHz, 50 Ω); there is no second
combiner, so a resistive combiner is used below 100 kHz (§2.3).

1.5 **Low-pass filters after each generator** (needed for IIP2 and for the HP 8601A in all IM work): a 5- or 7-pole 50 Ω low-pass
per tone, cut-off about 1.3 × the tone frequency, measured with the VNA. Harmonics of the generators otherwise land on, or mix to, the
second-order products being measured.

## 2. Two-tone intermodulation (IIP3 and IIP2)

### 2.1 Set-up

```
SMG ── LPF ── Kay #1 (≥10 dB) ──┐
                                ZSC-2-1 (sum) ── [optional 3 dB pad] ── DUT IN (ANT A)
8601A ─ LPF ── Kay #2 (≥10 dB) ─┘
DUT OUT n ── [step attenuator / 10 dB pad] ── TinySA Ultra          all other outputs: 50 Ω
```

Tone plans (chosen so that no generator harmonic lands on a product being measured):

| Test | f1 | f2 | Product measured | Note |
| --- | --- | --- | --- | --- |
| IM3, 7 MHz | 7.000 MHz | 7.100 MHz | 6.900 and 7.200 MHz | Compare with the E.4 prediction (below) |
| IM3, 28 MHz | 28.000 | 28.100 | 27.900 / 28.200 | |
| IM3, wide spacing (if the analyser limits, §2.4) | 6.000 | 7.000 | 5.000 / 8.000 | Lets a simple filter suppress the tones at the analyser |
| IM2, 7 MHz | 2.000 | 5.100 | f1 + f2 = 7.100 | 2f1 = 4.0, 2f2 = 10.2: clear of 7.1 |
| IM2, 28 MHz | 12.000 | 16.100 | 28.100 | LPF on f2 below 24 MHz; 2f1 = 24, clear |

Set each tone to **0 dBm at the DUT input** (the simulated condition) after accounting for combiner loss and pads; check the level at
the DUT input plane with the TinySA (DUT replaced by a through) before connecting the DUT.

### 2.2 Residual intermodulation of the test system (do this first, every session)

1. Replace the DUT with a through. **The analyser-input tone levels must be identical in the through and DUT measurements**: in the
   through case raise both generator levels by the DUT gain (about +2.2 dB at 7 MHz, simulation) or remove the same amount of attenuation
   ahead of the analyser, and record the tone levels read on the TinySA in both cases. Products are compared only at equal tone
   levels.
2. Measure the IM3 (and IM2) products exactly as for the DUT. This is the **system residual**.
3. **Analyser check:** increase the attenuation in front of the TinySA by 10 dB. Tones drop by 10 dB. Products that drop by 10 dB
   come from before the analyser (generators, combiner); products that drop by about 30 dB (IM3) or 20 dB (IM2) are generated inside
   the analyser. Increase the analyser-input attenuation until its own products are below the noise floor, and keep that setting.
4. **Generator check:** **increase** the Kay #2 attenuation by 10 dB (tone 2 falls by 10 dB). A pure third-order product 2f1−f2 should drop by 10 dB, and
   2f2−f1 by 20 dB. A different slope shows generator-to-generator coupling: increase both Kay attenuations (§2.3).
5. Record the residual as an equivalent IIP3 of the test system: IIP3,sys = P_tone + (P_tone − P_IM3)/2, all at the DUT input plane.

**Rule for using a DUT result:** the DUT product must be at least **10 dB** above the residual product for an error below about 3 dB,
and **20 dB** above it for an error below about 1 dB (the two may add in phase). If it is not, report the DUT result only as a bound
(for example, "IIP3 ≥ +38 dBm, limited by the test system"), never as a value.

### 2.3 Generator isolation and attenuation requirement

Each generator sees the other's tone coming back through the combiner. The reverse level at generator 1's output is about

  P_tone2(at combiner port) − isolation(ZSC) − A1

where A1 is the attenuation between generator 1 and the combiner. With the ZSC-2-1's about 25 dB isolation and **A ≥ 10 dB** per
generator, the reverse tone is at least 35 dB below the forward tone at each generator plus the further loss of A on the way out.
Requirement used here: **reverse tone at each generator output ≤ −40 dBm** (to be confirmed against the SMG's and 8601A's reverse-IM
behaviour in step 2.2-4). Raise the generator output and the Kay attenuation together until the step 2.2-4 slopes are correct;
the SMG and 8601A output-level ranges (to be read from their manuals) set how far this can go.

Below 100 kHz the ZSC-2-1 cannot be used. A resistive three-resistor combiner (16.7 Ω star, 6 dB loss, only about 6 dB isolation)
needs **≥ 20 dB** of attenuation per generator to reach a similar reverse level, which limits the available tone power. Low-frequency
IM testing (10–100 kHz) is therefore expected to be limited by the test system; report bounds only.

### 2.4 What to expect, and the measurement-floor problem

E.4 simulation (design record `amc21-revE4-tmc-baseline.md`, section 17 and the OPT summary): **IIP3 about +41.6 / +34.7 dBm at
7 / 28 MHz, IIP2 about +64 / +38 dBm (OPT, 0 dBm tones)**; REF +43.4 / +36.5 dBm IIP3. These are simulation predictions.

With 0 dBm tones and +42 dBm IIP3, the IM3 products are about **84 dB below the tones**. That is very probably beyond the TinySA
Ultra's own intermodulation-free range at a tone level that also keeps the products above its noise floor. If step 2.2 shows the
system residual cannot get 10 dB below −84 dBc:

- use the wide-spacing tone plan (6 / 7 MHz → products at 5 and 8 MHz) and put a measured filter in front of the analyser that
  passes the product and attenuates both tones by at least 25–30 dB (a simple LC band-pass at 5 MHz or high-pass at 8 MHz). The filter
  loss at the product frequency is taken from its VNA sweep. This moves the analyser's dynamic-range problem out of the way;
- or raise the tones to +5 dBm each (the E.4 simulation's second column) — the products rise 15 dB while the tones rise 5 dB.

The 28 MHz IM3 and the 28 MHz IM2 (+38 dBm predicted) are much easier to see and should be measured first, to prove the set-up.

### 2.5 Result record

Per test: tone frequencies and levels at the DUT input plane, the product levels at the output, the residual from 2.2, the computed
IIP3 or IIP2 (or bound), the FILTER and ATTEN settings, which output port, the supply voltage and current, and the room temperature.

## 3. Gain, frequency response, return loss and isolation (VNA)

3.1 **Gain and flatness:** VNA port 1 → ANT A, port 2 → OUT n, the other seven outputs terminated, FILTER = OUT (or each position in
turn). Port power **−20 dBm** (well below compression). Sweep 10 kHz (or the VNA's lowest frequency) to 200 MHz, IF bandwidth narrow
enough that the trace noise is below 0.02 dB. Record S21 at 0.1, 1, 7, 14, 30, 50 MHz, the 1–30 MHz flatness and the peak above
30 MHz (prediction: OPT +2.14 / +2.24 dB at 7 / 30 MHz, flatness 0.14 dB, peak about +2.2 dB near 33 MHz — monolithic E.4
simulation; the E.4-M predictions per connector option are in the interface specification).

3.2 **Return loss:** S11 at ANT A with all outputs terminated; S22 at each output (prediction OPT −14.9 dB / −27.6 dB worst
0.1–30 MHz).

3.3 **Output-to-output isolation:** VNA port 1 into OUT j, port 2 at OUT k, ANT A and the other six outputs terminated. Measure all
pairs on the same DA card and adjacent cards at least (prediction about 43–45 dB). Also OUT → ANT (reverse isolation).

3.4 **All outputs:** S21 to every output; the spread between outputs is the symmetry check of the distribution (half lines A / B).

## 4. Compression

SMG → Kay → ANT A, OUT n → 20 dB pad → TinySA (relative levels on one analyser setting; the 34401A is not used for RF level). Step the input from −10 dBm
in 1 dB steps at 7 and 28 MHz until the output gain has fallen 1 dB. Stop at the input level stated in the E.4 protection notes; do not
exceed the overload / clamp limits documented in `amc21-revE4-tmc-baseline.md`. The overload LED and clamp action are part of the
result: record where they start.

## 5. Module characterisation (E.4-M)

The fixtures are specified in the interface specification, section "Module test fixtures". The source and load impedances there are
derived from the assembled network by simulation (`sim/tmc/fixture_z_e4m.py`), not assumed.

5.1 **DA-02 alone:** supply −24 V (OPT) or −27 V (REF) from the 1652 in series tracking, current limit 0.25 A, ammeter link in series.
Check the bias at the EO / K jacks with the 34401A before applying RF. Then: S21 from the fixture input to each output (normalise to
the fixture's through-calibration standard), S22 of each output, output-to-output isolation, two-tone IM3 at 7 and 28 MHz (tone
level set to produce the same bus voltage as 0 dBm at the instrument input: the fixture document gives the conversion).

5.2 **PA-01 alone:** supply the preamp rail with the 1652 (0.25 A limit). Input from 50 Ω (VNA port 1 through the FE-equivalent
pad if the front end is not fitted). Output into the distribution-equivalent load; the fixture's two 50 Ω monitor ports read the
half-line voltages. Gain, S11, the balance between the two half-line ports, compression and two-tone IM.

5.3 **Comparison with simulation:** for every measured quantity, list the REF and OPT predictions (from the result JSON files named
in the interface specification) beside the measurement, with the difference. A difference larger than the stated model tolerance is
an open item, not a failure to be explained away.

## 6. Consequences of the B&K 1652 for the existing commissioning procedures

- **Maximum 0.5 A in series tracking (up to 48 V).** The E.4 commissioning procedure was written for a floating 0–40 V supply of at
  least 1.5 A. With the 1652:
  - single modules (one DA-02, PA-01, CTRL-01) are within 0.5 A and can be powered directly;
  - the full RF section (E.4: about 453–590 mA predicted, REF/OPT, plus the logic) **exceeds 0.5 A**. Bring it up in stages (PA-01
    plus DA cards in slots 1 and 3, the documented four-output staging) and leave the full population to the internal supply after the
    mains-safety review;
  - **E.4 commissioning step 2.6 (brief output short at 34 V with a 1.0 A limit) cannot be performed as written.** With a 0.5 A limit the
    bench supply, not U601, limits the current, so the step would not exercise U601's current limit. Mark it "not performed — bench
    supply limited to 0.5 A" in the record, or use a supply that meets the original requirement. Do not parallel the 1652's outputs to
    reach 1 A at 34 V: parallel tracking is limited to 24 V.
- The AMC-21 uses a negative rail with GND as the positive side; the 1652 outputs are floating, so connect + to the instrument GND.
- Set the current limit before connecting, and always run through the ammeter link so the 34401A sees the current.

## 7. Optional engineering comparison: transformer (hybrid) splitter distribution

Requested as supplemental work, not a design change. **Conclusion: no demonstrated advantage; the TMC 12 Ω / emitter-follower
distribution is retained.** Reasons, from published data and from the E.4 simulations (no new measurement):

- **Frequency coverage.** The objective is 10 kHz–50 MHz. Of the Mini-Circuits coaxial 2-way splitters checked, only the ZSC-2-2
  class is rated from 2 kHz (2 kHz–60 MHz, isolation about 20–45 dB across that range per its data sheet); the ZSCJ-2-2 is 10 kHz–
  20 MHz; the ZSC-2-1 starts at 100 kHz. An eight-way tree needs seven ZSC-2-2-class units or an 8-way part of equivalent coverage.
- **Isolation depends on the loads.** A hybrid splitter's port-to-port isolation is specified with every port terminated in 50 Ω.
  The receivers connected to a multicoupler — boatanchors in particular — are often far from 50 Ω across 10 kHz–50 MHz. In the TMC
  design each output has its own emitter follower, so output-to-output isolation (about 43–45 dB simulated) comes from the follower's
  reverse isolation and is much less sensitive to the receiver's input impedance.
- **Loss and noise.** An eight-way passive tree loses about 9 dB of split plus roughly 1 dB of excess loss. To keep the present
  +2 dB net gain, the preamplifier would need about 11 dB more gain ahead of the tree, with a corresponding IIP3 penalty referred to
  the antenna, which the present architecture does not pay.
- **Reverse leakage.** A receiver's LO leakage at one output reaches the others attenuated only by the splitter isolation (about
  20–25 dB at the band edges for these parts), compared with about 43–45 dB through the followers.

**What a measurement could add (optional, cheap with owned parts):** above 100 kHz, compare one ZSC-2-1 used as a 2-way split against
two AMC-21 outputs (E.4 or E.4-M), with two receivers or with mismatched loads (for example a 25 Ω and a 100 Ω termination) on the
outputs. Measure output-to-output isolation and the gain change when one load is open-circuited. This would quantify the load
sensitivity argued above. It does not cover 10–100 kHz (the ZSC-2-1 starts at 100 kHz).
