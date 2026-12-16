# Would the 47 Ω push-pull base stoppers benefit the monolithic E.4? (comparison only; E.4 branch NOT modified)

Branch `amc21-revE4-M`. Script: `sim/tmc/e4_ppstop_compare.py`; results: `results_e4_ppstop_compare.json`.
- **Model:** the exact E.4 netlist (`mod2_e4m.mod_net` with `_opt=None`, which reproduces the E.4 basis of `tmc2.net`), with RSPP
  added where stated.
- **Status:** simulation with estimated parasitics. Nothing measured.
- **Branch:** `amc21-revE4` is untouched; nothing here changes it. The owner intends to build and validate E.4 first.

## What E.4 already has

The E.4 PCB already carries the **R115 (Q102 base) and R116 (Q103 base) stopper positions**, fitted as 0 Ω links (E.4 BOM, SimName
RSB2 / RSB3). Adopting stoppers in E.4 would therefore be a **population change only (no PCB change)**: fit 22 Ω or 47 Ω metal film
at R115 and R116.

## Results (E.4, R112 = 220 Ω)

**Stability screen** (no-FE basis, slow "limits" 2N3866, 30–300 MHz):

| Case | No stoppers (as E.4) | 22 Ω | 47 Ω |
| --- | --- | --- | --- |
| OPT nominal, 25 / 60 °C | 0.980 / 0.980 | 0.980 / 0.980 | 0.980 / 0.980 |
| **OPT low-tolerance corner, 25 / 60 °C** | 0.991 / **1.001** (4 points above 1, at 88 MHz) | 0.961 / 0.968 | 0.962 / 0.962 |
| REF nominal | 0.922 / 0.931 | 0.917 / 0.916 | 0.917 / 0.917 |
| REF low corner | 0.955 / 0.965 | 0.922 / 0.931 | 0.886 / 0.895 |

The low-tolerance corner is R112 198 Ω, stoppers 95 Ω, T1 leakage −30 %, chokes 176 µH.

**Performance** (×1.0):

| Assembly / stoppers | Flatness 1–30 MHz, typical / limits / fast | Gain at 7 / 30 MHz (typical) | NF at 1 / 7 / 30 MHz |
| --- | --- | --- | --- |
| OPT none | 0.135 / 0.231 / 0.094 dB | +2.14 / +2.24 | 12.08 / 12.18 / 13.79 dB |
| OPT 22 Ω | 0.148 / 0.264 / 0.108 | +2.14 / +2.24 | 12.13 / 12.23 / 13.85 |
| OPT 47 Ω | 0.156 / 0.296 / 0.132 | +2.13 / +2.25 | 12.20 / 12.31 / 13.92 |
| REF none | 0.040 / 0.053 / 0.203 | +2.20 / +2.17 | 12.23 / 12.33 / 13.72 |
| REF 47 Ω | 0.027 / 0.116 / 0.239 | +2.19 / +2.18 | 12.35 / 12.45 / 13.87 |

## Assessment

- **There is a benefit for E.4 OPT.** At the unfavourable corner and 60 °C, the E.4 OPT screen reaches 1.001. That is not proof of
  oscillation, but the sufficient condition is lost.
  - **22 Ω** restores it to 0.968, nearly all the benefit of 47 Ω (0.962).
  - 22 Ω costs half the flatness: 0.264 instead of 0.296 dB at limit transistors; E.4 OPT without stoppers is 0.231.
  - The NF cost is +0.05 dB at 22 Ω and +0.12 dB at 47 Ω.
- **For E.4 the better trade is 22 Ω, not 47 Ω.** The monolithic layout has no backplane half-lines at card pitch, so it needs less
  damping than the modular 8 HP case.
- **E.4 REF** passes without stoppers (≤ 0.965). Stoppers are optional there.
- **Suggested handling for the E.4 build** (the owner's decision; not applied):
  - build as documented (0 Ω at R115 / R116);
  - in the E.4 commissioning stability matrix, add a step "R115 = R116 = 22 Ω", beside the existing R112 stepping;
  - if hardware shows marginal behaviour, fit 22 Ω permanently for OPT.

  This keeps the TMC circuit as built and treats the stoppers as the already-provided experiment positions.

## A discrepancy found in the E.4 package while doing this (reported, not changed)

**R112 (Q101 base stopper) disagrees between the E.4 documents and the E.4 BOMs.**

| Source | R112 |
| --- | --- |
| `amc21-revE4-as-built.md` section 2 and the commissioning procedure | **220 Ω** for first power-up, both assemblies |
| `design_e4.py` / `amc21_e4.kicad_sch` (value "0R link", Yageo ZOR) | 0 Ω link |
| `BOM_amc21_e4_OPT.csv` and `BOM_amc21_e4_REF.csv` (line 17, together with R115 / R116) | 0 Ω link |

A builder following the BOMs would fit a 0 Ω link. The E.4 stability margin in the design record assumes 220 Ω:
- R112 = 0 is the "simulation criterion not met without damping" case in the E.4 readiness table, item 8;
- a 220 Ω 1/4 W metal film (Yageo MFR-25FBF52-220R) should be fitted.

**Correct the E.4 BOMs / schematic value before the E.4 build.** This is the owner's decision; this session does not modify the
monolithic branch.
