# AMC-21 rev E.4 rc2b — JLCPCB order configuration sheet (for a QUOTATION only)

Date 2026-12-17. **Not an authorisation to order.** Use it to fill in JLCPCB's quotation form, and stop at the quote and DFM review. The
review-only data are in `hardware/amc21/review_rc2c/gerbers_REVIEW_ONLY_NOT_RELEASED/` (rc2c, current; rc2b superseded). Released files would be regenerated from the board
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

## Checks before accepting a quotation

1. **Annular ring:** the 0.15 mm minimum (TO-92 pads, mounting stitching) is above JLCPCB's published 0.13 mm. Accept enlargement of
   rings only if the DFM report shows no clearance violation.
2. **Board size:** 300 × 218 mm is within the 4-layer maximum. Large 4-layer boards may be priced as "large size".
3. **Stackup:** the quotation must show the selected stackup name. The Gerber job file shows KiCad's default stackup; ignore it.
4. **Drill files:** separate PTH and NPTH Excellon files. The NPTH holes are 1.6 mm × 2 (T101 locators) and 2.7 mm × 1 (F602 peg).
5. **Import costs:** shipping, duty and any tariff are outside the cost estimate.
