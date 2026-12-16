# AMC-21M DA-02 distribution-amplifier card: schematic, stage 1 (mechanics-independent)

Branch `amc21-revE4-M`. **PRELIMINARY — NOT RELEASED.** This is the schematic only. No PCB outline, placement, layout or component
height is implied: those wait for the nVent-verified card-cage dimensions (`amc21-revE4M-mech-costdown.md` section 1).

## Files

All in `hardware/amc21m/da02/`:

| File | What it is |
| --- | --- |
| `design_da02.py` | Source of truth (design table) |
| `amc21m_da02.kicad_sch` | Generated schematic, with its project symbol library `amc21m_da02.kicad_sym` |
| `amc21m_da02_schematic.pdf` | Schematic drawing |
| `amc21m_da02.net` | Netlist |
| `BOM_amc21m_da02_REF_OPT.csv` | BOM with REF and OPT columns |
| `symlib/amc21m.kicad_sym` | A 3 × 16 DIN 41612 type 2C symbol (rows a / b / c as units A / B / C); KiCad's stock library has none |

Build: `PYTHONPATH=. python3 ../../amc21/make_sch.py design_da02 && python3 ../../amc21/localize_sym.py amc21m_da02 da02`, then the
KiCad 9 ERC.

**ERC (KiCad 9.0.3, all severities): 0 errors, 0 warnings** (`erc_da02_kicad9.rpt`).

## Content

**Core: one E.4 output pair, which is TMC module AX10055, unchanged.** Reference designators are those of E.4 pair 1 (2xx), so every
part traces to E.4 and to the TMC module:
- 0.047 µF input couplings, plus 0.47 µF options;
- 100 Ω base stoppers, plus bead positions;
- 4.7 k / 3.3 k bias dividers (OPT 3.74 k / 2.74 k);
- 2N3866 followers;
- 220 Ω 2 W emitter resistors (OPT 270 Ω), with 220 µH chokes;
- 47 Ω output resistors;
- 0.1 µF output couplings (plus the 2.2 µF OPT positions);
- 1N4148W reverse-VBE clamps (OPT);
- module L1 220 µH and C1 0.1 µF.

**Added for the modular card:**

| Part | What it is | Why |
| --- | --- | --- |
| J1 | Harting 09 23 148 6921 class, type 2C. Pin allocation as interface rev 2 | VMO on a1–c2; BUS b4; BYP1 b6; BYP2 b8; KBY b9; bias sense on a10 / b10 / a11 / b11; GND elsewhere; coding positions 14–16 to confirm with Harting |
| K201 | KEMET EC2-12NU bypass relay: energised = amplifier outputs, released = BYP1 / BYP2 (power-off bypass) | D210 flyback diode, C231 coil decoupling |
| C230 | 100 nF at the VMO pins | The backplane supply contacts have about 4 nH each |
| R240–R243 | Bias-sense isolation: 10 k at each emitter (an RF node), 1 k at each choke end | Keeps the rear-plate tip-jack wiring and the backplane sense pins off the RF circuit. A 10 MΩ meter reads EO 0.1 % low |
| L209 | 0 Ω card-input series position | as E.4 LBU1 |
| J211 / J212 | Rear-plate BNCs | |
| J230–J233 | Rear-plate insulated tip-jack pads | |
| TP201–TP206 | Test points | |
| MH201 / MH202 | Rear-plate bond | |

**Case connection.** The 2N3866 case is the collector, which is GND here. The off-board Boyd 578305B00000G heatsinks (OPT, 8 HP slot)
are therefore at card ground.

**Not on this card** (by the interface): the dummy-load footprints, which are on BP-01, and the push-pull stoppers, which are on
BP-01 / PA-01.

## Open items for DA-02

- Harting coding positions and coding-part number (positions 14–16).
- REF heatsink clamp design. Push-on sinks are not acceptable for REF (thermal table, cost-down section 2a).
- Rear-plate tip-jack part number (Cinch 105 series class).
- Layout, after the mechanical verification. The RF escape from J1 follows the CPN-01 coupon geometry, so the coupon measures it.
