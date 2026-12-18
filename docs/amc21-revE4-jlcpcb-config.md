# AMC-21 rev E.4 rc2b — JLCPCB order configuration sheet (for a QUOTATION only)

Date 2026-12-17. **Not an authorisation to order.** Use it to fill in JLCPCB's quotation form, and stop at the quote and DFM review. The
review-only data are in `hardware/amc21/review_rc2d/gerbers_REVIEW_ONLY_NOT_RELEASED/` (rc2d, current; rc2b / rc2c superseded; rc2d copper and drill data are identical to rc2c). Released files would be regenerated from the board
at authorisation, with the same settings. Option names follow JLCPCB's order form as understood on 2026-12-17; re-check them on the form.

| JLCPCB form field | Setting | Mandatory? | Note |
| --- | --- | --- | --- |
| Base material | FR-4 | Mandatory | |
| Layers | 4 | Mandatory | |
| Dimensions | 300 × 218 mm (read automatically from the Gerber outline; check it) | Mandatory | 300.1 × 218.1 bounding box including the outline line width |
| PCB qty | 5 (minimum) | — | 2 needed (OPT + optional REF) |
| Product type | Industrial / consumer electronics | — | |
| Different design | 1 | Mandatory | |
| Delivery format | Single PCB | Mandatory | No panel |
| PCB thickness | 1.6 mm | Mandatory | |
| PCB colour | Green | Preference | Best inspection contrast |
| Silkscreen | White | — | |
| Material type | FR-4 TG135 or better (TG155 preferred) | TG ≥ 130 mandatory | |
| Surface finish | LeadFree HASL, or ENIG (preferred) | Either acceptable | |
| Outer copper weight | 1 oz | Mandatory (minimum) | |
| Inner copper weight | 0.5 oz | Mandatory (minimum) | 1 oz optional |
| **Impedance control / specify stackup** | **Specify stackup: JLC04161H-3313 preferred; JLC04161H-7628 acceptable.** Impedance control itself is **not** required | **Mandatory to choose and record the stackup** | rc2b final-prep document section 6: the stackup changes the track capacitance that affects flatness and stability margin |
| Via covering | Tented (default) or untented | Either | |
| Min via hole size / diameter | 0.4 mm / 0.8 mm | Mandatory | Single via size |
| Board outline tolerance | ±0.2 mm (regular) | — | |
| Confirm production file | **Yes** | Mandatory for this project | Approve the DFM / production file before manufacture; reject automatic pad, drill or copper changes |
| Remove order number | Specify a location (bottom side, clear area), or the paid "remove" option | Preference | Not in the RF area |
| Electrical test | Flying probe, 100 % | Mandatory | Supply the IPC-D-356 netlist if the form accepts it |
| Gold fingers, castellated holes, edge plating, press-fit | No | — | |
| Paper between boards | Optional | — | |
| PCB assembly (PCBA) | **No** | — | Hand-assembled; through-hole parts not sourced via JLCPCB |
| Stencil | No | — | |

## Stackup and layer order (rc2d)

The board file now carries the intended stackup, so the Gerber job file (`amc21_e4-job.gbrjob`) states it too. KiCad 9.0.3 numbered the
inner layers in the job file from its internal layer ids (L5 / L7); `fix_gbrjob_e4.py` checks each copper Gerber's own X2 header and sets
the job file to match (L2 / L3). The same table is in `STACKUP_AND_LAYER_ORDER.txt` beside the Gerbers.

| Order | Gerber | X2 function | Layer | Role | Dielectric below (JLC04161H-3313) |
| --- | --- | --- | --- | --- | --- |
| L1 | `amc21_e4-F_Cu.gtl` | Copper,L1,Top | F.Cu | components, RF tracks, GND pour | 3313 prepreg, about 0.10 mm, εr 4.1 |
| L2 | `amc21_e4-In1_Cu.g1` | Copper,L2,Inr | In1.Cu | **continuous GND plane** | core 1.265 mm (εr about 4.6, not stated by JLCPCB) |
| L3 | `amc21_e4-In2_Cu.g2` | Copper,L3,Inr | In2.Cu | routing + GND pour | 3313 prepreg, about 0.10 mm, εr 4.1 |
| L4 | `amc21_e4-B_Cu.gbl` | Copper,L4,Bot | B.Cu | routing, GND pour, OPT SOD-123 parts | — |

On the order form, add a remark: "Layer order L1 = .gtl, L2 = .g1 (GND plane), L3 = .g2, L4 = .gbl; stackup JLC04161H-3313." Check that the
DFM report and the production file show this order before approving.

## Checks before accepting a quotation

1. **Annular ring:** the 0.15 mm minimum (TO-92 pads, mounting stitching) is above JLCPCB's published 0.13 mm. Accept enlargement of
   rings only if the DFM report shows no clearance violation.
2. **Board size:** 300 × 218 mm is within the 4-layer maximum. Large 4-layer boards may be priced as "large size".
3. **Stackup:** the quotation must show JLC04161H-3313. Since rc2d the Gerber job file carries the same stackup (0.10 mm 3313 / 1.265 mm core / 0.10 mm 3313) and the corrected layer order L1 .gtl, L2 .g1, L3 .g2, L4 .gbl; if the quotation, DFM report or production file shows anything else, stop and query it.
4. **Drill files:** separate PTH and NPTH Excellon files. The NPTH holes are 1.6 mm × 2 (T101 locators) and 2.7 mm × 1 (F602 peg).
5. **Import costs:** shipping, duty and any tariff are outside the cost estimate.
