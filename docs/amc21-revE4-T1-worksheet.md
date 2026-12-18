# AMC-21 rev E.4 — T1 winding and characterization worksheet

**Purpose:** wind and measure the input transformer candidates **before** the PCB is ordered, so that the footprint and the choice of
candidate rest on measured parts. Standalone: everything needed is on this sheet. Nothing here has been done yet; every "expected" value is
a planning estimate, not a measurement.

T1 sits between the antenna filter chain (LK1, 50 Ω side) and Q101's base network (about 450 Ω side). The TMC part (TR10005) is unknown
beyond its pins, so none of the TMC's transformer parameters are assumed.

## 1. Materials

| Item | Part | Notes |
| --- | --- | --- |
| Core, 73 material, long | Fair-Rite **2873000202** (BN-73-202 size): 13.3 × 7.5 mm, 14.35 mm long, two 3.8 mm holes | Distributor stock and prices: sourcing document |
| Core, 73 material, short | Fair-Rite **2873000302**: same section and holes, 10.3 mm long | About 28 % less inductance per turn² than the 202 |
| Core, 43 material | Fair-Rite **2843000202** (BN-43-202 size) | Lower permeability, lower loss above about 10 MHz |
| Wire | Solderable enamelled copper, **heavy build**: AWG 30 (0.290 mm max OD) and AWG 32 (0.236 mm) | Heavy build because the wire is pulled over ferrite edges |
| Test fixture | Scrap of PCB with an SMA or BNC jack and 4 pads at 2.54 mm pitch | The same pad order as the board: 1 primary hot, 2 primary cold, 4 secondary cold, 3 secondary hot |
| Load resistors | 470 Ω and 51 Ω, 1 %, metal film, leads under 3 mm | 470 Ω ≈ R101 510 Ω ∥ Q101 input |

**One turn** = through hole A, around the centre web and back through hole B. Count turns as passes through **one** hole.

## 2. Candidates (all retained)

| ID | Core | Windings | Turns | Conductors per hole | Fill AWG 30 / 32 | Expected Lp (planning only) | Intended for |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A** | 2873000202 | Separate primary and secondary | 4 : 12 | 16 | 12 / 8 % | ~0.14 mH | REF (TMC-like, 100 kHz) |
| **B** | 2873000202 | Separate | 7 : 21 | 28 | 21 / 14 % | ~0.42 mH | REF or OPT |
| **C** | 2873000202 | Separate | 11 : 33 | 44 | 33 / 22 % | ~1.0 mH | OPT (10 kHz) |
| **D** | 2843000202 | Separate | 6 : 18 | 24 | 18 / 12 % | ~0.10 mH | REF (43 material) |
| **F** | 2873000202 | **Trifilar autotransformer** | 11 turns of three strands | 33 | 24 / 16 % | ~1.0 mH (one strand) | OPT (10 kHz, tighter coupling) |

Fill = conductors per hole × OD² / hole area (11.34 mm²). Above about 35 % threading gets difficult; above 40 % it is impractical.
Expected Lp uses third-party AL figures (73 material about 8.5 µH/t², 43 material about 2.9 µH/t² on the 202 size). **Fair-Rite does not specify
AL for these cores: the AL test in step 4.1 replaces these numbers.**

## 3. Winding instructions

### 3.1 Separate windings (A, B, C, D)

1. Cut the primary wire: turns × 45 mm + 60 mm. Cut the secondary: turns × 45 mm + 60 mm.
2. Wind the **primary first**, spread evenly through both holes, starting and finishing at the **near end** (the end that faces the pads).
3. Wind the **secondary** over it in the **same direction**, also starting and finishing at the near end (or at the far end, where the
   board's duplicate pads 3 and 4 take it).
4. Mark the **start** of each winding (the first lead into hole A) with a dot of paint.
5. Connections: primary start → pad 2 (GND), primary finish → pad 1 (TP1); secondary start → pad 4 (GND), secondary finish → pad 3 (SEC).
   With both windings wound the same way, starts to ground, the two windings are in phase. (The amplifier itself does not care about the sign of
   the gain; in-phase connection keeps the capacitance between the hot ends small.)
6. Twist each winding's two leads together; keep them under 10 mm to the pads.

### 3.2 Trifilar autotransformer (F)

1. Lay three strands of AWG 30 (or 32) side by side, ideally three colours (or mark each end with a different number of paint dots). Twist
   them lightly: about 2–3 twists per cm.
2. Wind 11 turns of the twisted bundle through both holes; start and finish at the near end.
3. Identify the strands with an ohmmeter: **A**, **B**, **C**, each with a start (s) and a finish (f).
4. **Series-aiding connection:** join **A f to B s** (this joint is the **tap**) and **B f to C s**.
5. Pads: **A s → pad 2 (GND)**; **tap (A f + B s) → pad 1 (TP1, 50 Ω input)**; **C f → pad 3 (SEC)**; pad 4 not used (or to ground).
6. Result: the input drives one strand (11 turns); the output takes all three in series (33 turns): voltage ratio 1 : 3, impedance 1 : 9.

**Connection checks (F), before fitting:**

| Check | How | Expect |
| --- | --- | --- |
| Continuity | Ohmmeter pad 2 → pad 3 | Three strands in series: about 3 × one strand's resistance (a fraction of an ohm) |
| Tap | Pad 2 → pad 1 | One strand's resistance |
| Aiding, not bucking | Drive 1 MHz, 1 V into pad 1 (pad 2 ground), scope on pad 3 | **3.0 × input**. About 1 × means one strand is reversed (bucking); fix the joint |
| No short between strands | Before joining: insulation test strand to strand at 50 V | Open |

**DC conditions with F:** the separate-winding version already ties the 50 Ω side (pad 1 → primary → pad 2) and the secondary
(pad 3 → secondary → pad 4) to ground for DC, and C103 blocks DC from Q101's base bias. With F, pad 1 and pad 3 reach ground through the strands
instead: **the DC conditions are the same.** Q101's base bias (R102 / R103) is untouched, and the antenna side is DC-grounded either way.
**What F gives up is galvanic isolation between input and output, which the circuit does not use.**

## 4. Measurements (fill in)

Equipment: VNA (confirm its lowest frequency), R&S SMG, Tek 2465A, HP 34401A. Calibrate the VNA at the fixture's connector (SOLT). Port power
−10 dBm or lower.

**Review against the owner's bench (rc2, 2026-12-16).** The SV4401A starts at 50 kHz and the R&S SMG at 100 kHz, so **the 10 kHz and
30 kHz rows below need a separate low-frequency source.** rc2d: the owner's **AN/URM-25D** (10 kHz–50 MHz per NAVSHIPS 92134(A)) is that source, subject to verification of its condition, output and frequency at 10 / 30 kHz; a contingency generator is in shopping category E only if it fails. Without one:
measure Lp at 50 and 100 kHz on the SV4401A and record Lp(10 kHz) as an **extrapolation, not a measurement** (73 material's permeability
is nearly flat below 1 MHz, so the error is expected to be small but is unverified); and mark the low-frequency saturation row "not
performed". The 7.000 / 7.010 MHz two-tone test uses the SMG and the HP 8601A (record the 8601A's frequency drift over the reading time:
a 10 kHz spacing needs both tones steady within about 1 kHz) combined in the ZSC-2-1, read on the TinySA Ultra; the system-floor
measurement in the same row is mandatory. The HP 34401A's AC ranges (to 300 kHz) can replace the scope for the Vp / Vr ratio where a
generator is available.

### 4.1 AL test (one per core lot)

Wind 5 turns of spare wire. Measure the inductance at 100 kHz (VNA S11 reactance, or the SMG + 100 Ω method of step 4.2).
**AL = L5 / 25.** Then **Np = √(Lp target / AL)** rounded up, Ns = 3 × Np (or 3 strands × Np for F).

| Core part / lot | L5 at 100 kHz | AL (µH/t²) | Np for 0.13 mH | Np for 1 mH |
| --- | --- | --- | --- | --- |
| | | | | |
| | | | | |

### 4.2 Per transformer

| Quantity | Method | A | B | C | D | F |
| --- | --- | --- | --- | --- | --- | --- |
| Lp at 10 kHz | Secondary open. URM-25D → 100 Ω series → primary; scope Vp and Vr: Lp = 100 Ω × (Vp / Vr) / (2πf) when Vp ≪ Vr | | | | | |
| Lp at 100 kHz, 1 MHz | VNA S11 (secondary open), X / 2πf | | | | | |
| Core loss R(f) at 0.1 / 1 / 10 / 30 MHz | Same S11, series R part | | | | | |
| Leakage L (secondary shorted) at 1 and 10 MHz | VNA S11 at the primary | | | | | |
| Turns ratio at 1 MHz | SMG into primary, scope on secondary (open): ratio of amplitudes | | | | | |
| First self-resonance (secondary open) | Sweep primary S11 to 300 MHz | | | | | |
| Winding capacitance | From the self-resonance and Lp, or from S11 above it | | | | | |
| Input match, 470 Ω on the secondary: worst \|S11\| 0.1–30 MHz | VNA | | | | | |
| Same, 10 kHz–0.1 MHz (OPT candidates) | URM-25D / scope bridge below 50 kHz; VNA from 50 kHz | | | | | |
| Same, 30–50 MHz | VNA | | | | | |
| Insertion loss 50 Ω → 470 Ω, 0.1–50 MHz | S21 through a 9:1 minimum-loss pad, or two transformers back to back (halve the loss) | | | | | |
| Large-signal linearity | Two tones 7.000 / 7.010 MHz at +10 dBm each into the primary, 470 Ω load, analyser through 20 dB: IM3 at 6.990 and 7.020 MHz. Record the result and the test system's own IM3 floor (same tones through a resistive pad in place of T1) | | | | | |
| Low-frequency saturation (OPT candidates) | Single tone 10 kHz and 30 kHz at +10 dBm, secondary loaded: 2nd / 3rd harmonic level | | | | | |
| Temperature (optional) | Repeat Lp and S11 at about 0 °C and 50 °C | | | | | |

## 5. Suggested decision rules (the owner decides)

- **REF:** Lp ≥ 0.13 mH; turns ratio 3.0 ± 0.1; worst |S11| ≤ −15 dB from 0.1 to 30 MHz with 470 Ω; no self-resonance below 60 MHz;
  IM3 below the test-system floor. Prefer A unless D is measurably better at 30 MHz.
- **OPT:** Lp ≥ 1 mH; the same match limit from 0.01 to 30 MHz and ≤ −10 dB to 50 MHz; no low-frequency harmonic distortion above the
  system floor at +10 dBm. Choose between C and F on the 30–50 MHz behaviour; B is the fallback if neither holds at HF.
- **If no candidate passes**, stop: report the measurements before the PCB is ordered. The footprint accepts any of these cores; a
  different core would need a new footprint.

## 6. Record

| Field | |
| --- | --- |
| Date, ambient temperature | |
| Core part, lot, quantity bought from | |
| Wire gauge, insulation | |
| Turns, winding method, photos taken | |
| Candidate fitted to REF / to OPT | |
| VNA model, calibration date, port power | |
