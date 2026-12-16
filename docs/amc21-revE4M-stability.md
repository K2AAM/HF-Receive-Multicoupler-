# AMC-21M (E.4-M) — extended stability campaign and damping options

Branch `amc21-revE4-M`. Owner's briefs of 2026-12-16 (10:35 section 2; 10:59).

**Everything here is SIMULATION** (ngspice, estimated parasitics, `sim/tmc/stab_campaign_e4m.py`, `verify_worst_e4m.py`,
`corner_damping_e4m.py`, `im_damping_e4m.py`). Nothing is measured.

**How to read the numbers**
- **Nine-jack screen.** A scaled norm below 1 is a *sufficient* condition for stability with *any* passive terminations, under these
  models only. It is **not** proof of unconditional stability.
- **A screen above 1 is not proof of oscillation.** It means the sufficient test fails, so explicit cases have to be examined.

## 1. Method

**Arrangement:**
- PA-01 on BP-01, DIN 41612 type 2C;
- identical DA-02 cards with a bypass relay in every output;
- connector and ground parasitics at x1.3 unless stated.

**Analyses:**
- **Screen:** 9-port S-matrix from 1 kHz to 1 GHz (dense 1 MHz linear grid above 2 MHz), screened over 30–300 MHz and above 300 MHz.
- **Explicit terminations:** about 5 570 cases per configuration:
  - receiver loads: open BNC, short, 12.5 / 25 / 100 / 200 Ω, high-Z 1 kΩ ‖ 20 pF, 1 µH, 100 pF, a series-tuned 80 MHz input;
  - behind lossy RG-58-class coax of 0–15 m (0.5 m steps), all outputs alike, plus 300 random per-port mixes;
  - antenna side: 50 Ω, open, short, whip 20 pF, loop 1 µH, behind 0–15 m.

  Reported as the smallest |det(I − SΓ)| over 0.1–500 MHz, a distance from the critical point. This is a margin indicator only.
- **Transient verification** of the worst cases (kick, then the response envelope at 1.5–2.5 µs against 3–4 µs).

**The aborted transients are fixed.** The earlier aborts ("timestep too small" at t = 2·TD) came from ngspice's ideal `T` transmission
line. Cables are now lumped LC ladders (10 cm sections, cut-off about 640 MHz), and those runs complete.

**One numerical failure remains open:** OPT with the front-end path open and shorted 0.5 m cables aborts at about 5 ps. The equivalent
cases with 200 Ω and high-Z loads run and decay.

## 2. Results

### 2.1 Population: 2, 4 and 8 outputs, absent cards and dummy loads (E.4 staging rule)

| Configuration | OPT worst screen (no-FE, typical / slow 2N3866) | REF worst screen |
| --- | --- | --- |
| 8 outputs | 0.980 / **0.989** (at 87 MHz) | 0.926 / 0.947 |
| 4 outputs, slots 1 + 3, no dummies | 0.980 / 0.980 | 0.926 / 0.925 |
| 4 outputs, slots 1 + 3, dummies at 2 + 4 | 0.980 / 0.980 | 0.925 / 0.924 |
| 2 outputs, slot 1, dummy at 3 | 0.980 / 0.980 | 0.925 / 0.924 |
| 2 outputs, slot 1, no dummy | 0.981 / 0.980 | 0.927 / 0.926 |

- With the front end in place, every case sits at 0.997 (the lossless stopband saturates the screen).
- The 2- and 4-output populations are **no worse** than 8. The 87 MHz mode that sets the OPT margin appears only with the full
  population.
- No configuration has a screen point above 1.

### 2.2 Connector-ground and chassis-bond variations (OPT / REF, slow 2N3866, no-FE)

| Variation | Screen OPT / REF |
| --- | --- |
| DA / FE card grounds x0.5, x2, x3 | 0.989–0.990 / 0.947–0.949 (insensitive) |
| Rear-plate bond 1.5 nH or 10 nH | 0.989–0.990 / 0.947–0.948 |
| PA-01 bond to BP-01: 0.05 nH | 0.991 / 0.950 |
| PA-01 bond to BP-01: 0.1 nH | 0.993 / 0.953 |
| PA-01 bond to BP-01: 0.2 nH | **0.997** / 0.959 |

The PA-01 ground stays the sensitive quantity. It confirms **PA-01 laid out directly on BP-01**; no mezzanine.

### 2.3 Transistor, temperature and tolerance corners (no-FE)

| Corner | OPT | REF |
| --- | --- | --- |
| Typical / fast 2N3866 / 2N5160 set B, 0 and 60 °C | 0.980–0.983 | 0.926–0.937 |
| Slow 2N3866, 0 °C | 0.984 | 0.941 |
| Slow 2N3866, 60 °C | **0.997** | 0.956 |
| Component tolerances high (R112 242, stoppers 105, T1 leakage +30 %, chokes +20 %) | 0.949 | 0.949 |
| **Component tolerances low (R112 198, stoppers 95, T1 leakage −30 %, chokes −20 %)** | **1.026 (above 1, 15 points near 87 MHz)** | 0.983 |
| Low tolerances + 60 °C | **1.040** | 0.994 |

**This is the important new finding.** At the unfavourable tolerance corner, the OPT assembly with R112 = 220 Ω **fails the sufficient
test**.

The explicit worst terminations at that corner still decay in transient simulation:
- open antenna on 1 m, high-Z receivers on 0.5 m: growth 0.08;
- other worst cases: growth 0.17–0.95, all below 1 and decaying to the numerical floor.

So oscillation is **not predicted** for the cases tried. But the guarantee is lost, and the margin is not acceptable as it stands.

### 2.4 Transitions (power-up, shutdown, undervoltage, mute, relay transfer, bypass)

**Supply ramp** at 40 / 60 / 80 / 90 % of nominal, bias network fixed, 2N3866 typical and slow:
- OPT 0.980 and REF 0.924–0.926 without FE; 0.997 with FE;
- **no worse than at full supply**.

**Front-end path open** (relay transfer inside FE-01, K707 mute or undervoltage disconnect):
- the screen saturates at 1.000 at about 65 MHz, because the open FE network is a lossless resonator seen by the preamplifier input;
- the smallest |det| sits at the lowest frequency (a floating node), not an active mode;
- transient kicks applied behind the open contact **decay**: growth 0.17 (OPT, high-Z loads), 0.22 (OPT, 200 Ω), 0.48 (REF, 200 Ω);
- OPT with shorted 0.5 m cables **aborted numerically**: open item (section 1).

**Bypass state (power off):** the amplifiers are unpowered and the path is passive.

### 2.5 Explicit open / short / mismatched / reactive receivers and cable lengths

- In every configuration the smallest |det(I − SΓ)| is found near the edge of the screened band:
  - about 490–497 MHz (no-FE), with a loop or open antenna and high-Z receivers on short cables;
  - about 183 MHz (FE in), with the antenna shorted and outputs open.
- The worst cases' transients decay. For example, OPT 8-output slow corner: the response falls by more than 10⁴ to the numerical floor.
- **Limitation:** |det| is a relative indicator. A full generalised-Nyquist encirclement count proved unreliable on finite grids with
  lossless loads and long cables (an earlier attempt gave spurious encirclements in cases the screen guarantees). It is **not** used
  as evidence.

## 3. Damping options (on the same PCB, populated per assembly)

**Performance** (OPT, x1.0, typical models): gain at 7 / 30 MHz, flatness 1–30 MHz, NF at 1 / 7 / 30 MHz.

| Option (OPT) | Gain 7 / 30 | Flatness | NF |
| --- | --- | --- | --- |
| Baseline R112 220 | +2.14 / +2.20 dB | 0.10 dB | 12.1 / 12.2 / 13.8 dB |
| **R112 220 + push-pull base stoppers 47 Ω** | +2.13 / +2.24 | 0.15 | 12.2 / 12.3 / 13.9 |
| R112 220 + push-pull base stoppers 22 Ω | +2.14 / +2.22 | 0.12 | 12.1 / 12.2 / 13.8 |
| R112 330 | +2.13 / +2.17 | 0.08 | **13.3 / 13.4 / 15.1** (+1.2 dB) |
| R112 470 | +2.12 / +2.05 | 0.07 | 14.6 / 14.7 / 16.6 |
| Q1 base R-C 100 Ω / 10 pF | +2.06 / **+0.67** | 1.43 | — (rejected: flatness, S11 −6.6 dB) |
| Q1 base R-L-C 100 Ω / 330 nH / 5.6 pF | +2.11 / +1.50 | 0.62 | rejected |
| Q1 emitter snubber 47 Ω + 47 pF | +2.27 / +3.74 | 1.63 | rejected |

**Screen at the unfavourable corner** (low tolerances, slow 2N3866, no-FE; plain / at 60 °C):

| Option | OPT | REF |
| --- | --- | --- |
| R112 198 (220 −10 %) | 1.026 / 1.040 | 0.983 / 0.994 |
| + push-pull stoppers 22 Ω (−5 %) | 0.981 / 0.994 | 0.944 / 0.954 |
| **+ push-pull stoppers 47 Ω (−5 %)** | **0.934 / 0.945** | 0.903 / 0.912 |
| R112 330 (−10 %) | 0.876 / 0.887 | 0.873 / 0.873 |

**Intermodulation** (OPT, 0 dBm tones):
- baseline IIP3 +41.6 / +34.8 dBm and IIP2 +64.6 / +39.2 dBm at 7 / 28 MHz;
- with 47 Ω push-pull stoppers: IIP3 +41.3 / +33.8 dBm, IIP2 +64.1 / +37.1 dBm. That is about 0.3–1 dB lower IIP3 and 2 dB lower IIP2
  at 28 MHz;
- the stopper runs needed relaxed solver tolerance (reltol 3e-4), so these IM figures are indicative.

**Recommendation** (keeps the TMC architecture; damping parts are additions in series with existing bases):

1. Add **push-pull base-stopper footprints** (R in series with the Q102 and Q103 bases) on BP-01.
   - **OPT:** fit **47 Ω**. It restores the sufficient-condition screen to 0.93–0.95 at the worst corner studied, for +0.1 dB NF and
     about 0.3–1 dB IIP3.
   - **REF:** keep the TMC-faithful 0 Ω link. REF passes at its corner (0.983 / 0.994) but with little margin, so 47 Ω is the
     documented REF option too.
2. Keep R112 = 220 Ω as fitted, with 330 Ω as a population option. It buys the most margin, at about +1.2 dB NF.
3. Keep the Q1 base absorber and snubber footprints **unpopulated**. They damage flatness and S11 in this circuit.
4. Hardware: the E.4 R112 stepping and reactive-load search must still be repeated on the assembled unit, including with the push-pull
   stoppers at 0 / 22 / 47 Ω.

## 4. Open items

- **The OPT FE-open transient with shorted cables aborts numerically** (about 5 ps). It needs a different cable model or solver.
- **Tolerance corners** were run as two extreme sets, not a Monte-Carlo. A per-component sensitivity sweep is still to do.
- **Measured connector and ground parasitics** (coupon) must replace the estimates. The screen is then rerun.
