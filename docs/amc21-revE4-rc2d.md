# AMC-21 rev E.4 rc2d: final pre-fabrication audit and staged procurement plan

Date 2026-12-17 (evening). Branch `amc21-revE4`. This responds to the owner's brief of 18:52, which followed an independent review of
rc2c at commit `9d1de33`.

rc2d is a documentation and manufacturing-file package:
- **no RF architecture, schematic or copper change**;
- the Gerber and drill data are byte-identical to rc2c, apart from tool creation dates;
- the modular branch `amc21-revE4-M` stays on hold and was not touched;
- no further RF optimisation is started.

**Status: no PCB order, component purchase, released fabrication file or mains operation is authorised. Nothing has been built or
measured.** Labels used: *published* (maker or distributor data), *calculation*, *simulation* (ngspice, estimated parasitics), *audit*
(read from the design files by script).

## 1. Findings from the review of rc2c, and what was done

| # | Finding | Action | Result |
| --- | --- | --- | --- |
| 1 | Full-model stability, JLC04161H-3313, 47 Ω, adverse tolerances, 60 °C: review got 0.9607 / 0.9603 / 0.9618 / 0.9659 for the four transistor model sets | Re-run (`sim/tmc/tapped_rc2d_screens.py`, `results_rc2d_screens.json`) | **Reproduced exactly** (simulation): typical 0.9607, limits 0.9603, fast 0.9618, alternative 2N5160 0.9659. The peak is at 296 MHz in every case (the passive high-frequency edge), with no points above 1. A screen below 1 is not proof of stability |
| 2 | Worst-output flatness, nominal BOM: about 1.24 / 1.48 / 0.30 dB (typical / slow / alternative 2N5160) | Compared with the rc2c OUT 1 results | rc2c OUT 1 gives 1.228 / 1.477 / 0.294 dB (simulation), so the two agree. **The owner accepts the flatness uncertainty. The RF copper is not redesigned.** It is measured at commissioning, including the LK3 flat-strap comparison |
| 3 | Bourns 5800-330-RC: the current data sheet gives 1.3 A rated, 2.0 A saturation and 90 mΩ maximum, against the older figures used in rc2c | Data sheet and PCN checked (section 1.1); the MPN text, as-built note, rc2c erratum and `psu_rc2c.py` are updated | No component change. Calculation at REF 0.59 A: 45 % of rating, 53 mV drop, 31 mW, about 7 °C rise. At OPT 0.45 A: 35 %, 41 mV, about 4 °C |
| 4 | Gerber job file: copper layers numbered L1 / L5 / L7 / L4, and 0.48 mm default dielectrics | Stackup written into the board file (`stackup_rc2d.py`). The job file is checked against each Gerber's own X2 header and corrected (`fix_gbrjob_e4.py`). `STACKUP_AND_LAYER_ORDER.txt` is added beside the Gerbers, and the order is stated in the JLCPCB sheet and fab spec M5a | Job file: L1 Top, L2 Inr, L3 Inr, L4 Bot. Dielectrics are 0.10 / 1.265 / 0.10 mm, marked JLC04161H-3313, εr 4.1 / 4.6 / 4.1. The Gerber headers were already correct (L1–L4) |
| 5 | Superseded stability and flatness figures in the readiness document | Readiness items 8, 18, 19, 24, 25, 28 and 29 reconciled | Current figures are stated and the old ones are marked *superseded* |

### 1.1 Bourns 5800 data sheet and the 2016 change notice (published)

- **Change notice.** Bourns' notice "Changes to Bourns® Model 5800 Series High Current Chokes" is dated March 2016. Modified product was
  delivered from 1 July 2016. The notice changed:
  - the marking (the inductance code replaces the full part number);
  - lead diameter: 0.635 → 0.650 mm;
  - operating range: −55 to +105 °C → −40 to +125 °C;
  - DCR, and the current ratings: Irated → Irms (max), Isat → Isat (max).
- **Current values for 5800-330-RC** (distributor listings of the current data sheet): 33 µH ±10 %, 1.3 A, 2.0 A Isat, 90 mΩ maximum
  DCR, 6.99 × 17.78 mm.
- **Fit.** The 1.0 mm drill in the rc2c footprint suits the 0.65 mm lead.
- **Incoming inspection.** Parts made after the change are marked "330" (the inductance code), not "5800-330-RC". Expect that marking on
  arrival.

## 2. Final pre-fabrication audit (rc2d)

| Area | Check | Result | Verdict |
| --- | --- | --- | --- |
| Schematic | KiCad 9.0.3 ERC, all severities | 0 errors, 0 warnings | Pass |
| Board | DRC, all severities, with schematic parity | 0 violations, 0 unconnected pads, 0 footprint errors | Pass |
| Copper | Change since rc2c | None. Gerber copper, mask, outline and both drill files compare identical to the rc2c set (creation stamps excluded) | Pass |
| Copper | Change since rc2b | F601 / L601 footprints and the AC1 / ACF / VM In2 tracks (rc2c, owner-instructed) | Needs owner review (blocker 2) |
| Stackup | In the board file and the job file | JLC04161H-3313: L1 / 0.10 mm 3313 / L2 / 1.265 mm core / L3 / 0.10 mm 3313 / L4. 1 oz outer, 0.5 oz inner, 1.6 mm, HASL-LF | Pass. The core εr (4.6) is an assumption |
| Layer order | Gerber X2 headers vs job file vs documents | L1 .gtl, L2 .g1 (GND plane), L3 .g2, L4 .gbl, consistent in all four places | Pass |
| Drill | PTH / NPTH separate, sizes | 0.4 mm vias to 3.2 mm. The new 1.2 mm (F601) and 1.0 mm (L601) holes were already in M9 | Pass |
| Netlist | IPC-D-356 for the flying-probe test | Exported with the set | Pass |
| Clearance, nets above 30 V | Geometry check (`hv_clearance_e4.txt`) | Unchanged from rc2c; every pair meets 0.13 mm; no mains on the board | Pass |
| Population | R112 / R115 / R116 / R602 in every artifact (`verify_pop_e4.txt`) | PASS: R112 220 Ω both; R115 / R116 0 Ω REF / 47 Ω OPT; R602 2.2 kΩ REF / 2.0 kΩ OPT | Pass |
| Part data | L601, F601, C601 / C602, WIMA films, sleeves | Current data sheets referenced. ESR of ECA-1JHG222 not published; L601 SRF not published | Pass (two values to measure) |
| Footprints vs bodies | Audit plus published sizes | F601 disc 0.8 mm from D603's body in plan and about 1 mm from the J601 wires. Tall parts: C601 / C602 37.5 mm, F601 25.4 mm, L601 about 21 mm | Dry-fit at assembly |
| Thermal | Calculated T_J with the Boyd sleeves | OPT drivers 93 °C open bench (R_thJC 60). REF 104 °C, and enclosures above 100 °C | Open (measure). Not a fabrication blocker |
| RF stability | Simulation | 47 Ω: 0.960–0.966 in the full model (reproduced independently) | Bench stability matrix decides |
| RF flatness | Simulation | OPT about 1.2–1.5 dB (typical / slow), REF 0.3–0.8 dB | Accepted uncertainty; measure |
| Procedures | Commissioning revision 4 | LK1, dummy loads, 100 Ω load, VNA from 50 kHz, fault tests deferred, LK3 strap comparison | Pass |
| Restrictions | Release state | Gerbers marked REVIEW ONLY – NOT RELEASED (README, job file, stackup note); no mains; no fault tests | Pass |

**Fabrication blockers remaining.** No blocking error was found in the design or manufacturing data. These remain:

1. The owner's authorisation of fabrication. Not given.
2. A human review of the copper (rc2c F601 / L601 change), the Gerbers in a viewer, and the drill maps (readiness item 5).
3. Genuine 2N5160s in hand and inspected (readiness item 3). This is procurement stage S1.
4. T1 wound and measured (readiness item 2). Recommended, and also part of S1.
5. JLCPCB quotation with the stackup and layer order shown, and its DFM report approved (stage S0).

**Not blocking fabrication, but still unauthorised:** mains operation (pending the safety review, item 15) and deliberate fault tests.

## 3. Minimum-cost staged procurement plan (estimate; nothing ordered)

Script `hardware/amc21/procurement_e4.py` splits `SHOPPING_amc21_e4_prototype.csv` (one line per item, no double counting) into stages
that follow the commissioning order. Each stage is bought only after the previous stage has retired its risk. Line-by-line detail is in
`PROCUREMENT_amc21_e4_staged.csv`.

| Stage | Buy | Gate before buying | Estimate (USD) | Cumulative |
| --- | --- | --- | --- | --- |
| S0 | Nothing. Human copper / Gerber review; JLCPCB quotation and DFM report (free); stock check of every candidate part | — | 0 | 0 |
| **S1** | **All six 2N5160s (one lot) and the T1 materials** | S0 done | about 135 | 135 |
| S2 | Bare PCBs: JLCPCB, 5 pieces, JLC04161H-3313 | 2N5160s inspected and characterised; T1 wound and measured; owner authorises fabrication | about 120 + shipping | 255 |
| S3 | Supply, logic, relays, front end, links, test points, mechanical; 100 Ω load, thermocouple reader, bench plate | Boards received and inspected | about 214 | 469 |
| S4 | Preamplifier, distribution line, pair 1, the pair-3 dummy load (C415, R415, C416) **and its link L409**, 2N3866s for Q103 and pair 1 plus stock, sleeves, matrix values; DC blocks (2 × BLK-89-S+ with adapters, 1 home-made LF block), terminations, RG-58 | Commissioning steps 1–3 pass | about 225 | 693 |
| S5a | Pair 3 (4 outputs, still within the B&K 1652) | Step 5 (2 outputs) passes | about 25 | 718 |
| S5b | Pairs 2 and 4, and the floating ≥ 1.5 A supply | 4-output stage passes | about 179 | 897 |
| DEF | REF board (category C), noise source, contingency LF generator (only if the URM-25D fails verification), options, pair-2/4 dummy loads (C315 R315 C316, C515 R515 C516) | Owner decision after characterisation | about 604 | — |

**How to keep the cost down.**
- **S1 is the cheapest place to stop.** If genuine 2N5160s cannot be found or fail inspection, nothing else has been spent.
- **Order S3, S4 and S5a together.** S3 and S4 should be one distributor order, and S5a can join it: every separate order adds a
  shipping charge (excluded above), and S5a is only about $25.
- **What staging actually saves.** It defers the pairs 2 / 4 parts and the large supply (about $179), and keeps the REF board and the
  instruments (about $604) out of the plan until the measurements justify them.
- **Leave out S5b if the 4-output result is unsatisfactory.** The total to a working 4-output OPT prototype is about US$718.
- **Total.** The full 8-output OPT build comes to about US$897. That is the shopping-list construction total of US$900 (A + B + D +
  PCB, now with the reconciled DC blocks) less the pair-2/4 dummy loads, which the procedure leaves unused.

All prices are small-quantity estimates and nothing has been ordered. Confirm stock at the time of ordering. Shipping, tax and duty are
excluded.

## 3.1 Corrections after the independent review of rc2d (owner's brief 2026-12-17 22:08)

Documentation and procurement only. The rc2d electrical design, copper and fabrication data are frozen and unchanged.

1. **Procurement rule.** In rc2d the dummy-load rule matched any reference ending in 15 or 16, so it also caught the Lx15 0 Ω follower
   links. It now matches exactly C x15, R x15 and C x16 (pairs 2–4). The Lx15 links follow their own pair's stage (L215 → S4, L415 →
   S5a, L315 / L515 → S5b).
2. **L409 in S4.** L409, pair 3's 0 Ω link, is in S4, so the pair-3 dummy load is connected to the distribution line at the 2-output
   stage.
3. **Split BOM lines.** When a grouped line is split between stages, each stage row now lists only its own references.
4. **AN/URM-25D.** The owner's AN/URM-25D covers 10 kHz–50 MHz (owner, per NAVSHIPS 92134(A)), subject to verification of its
   condition, output level and frequency at 10–50 kHz. It covers the OPT 10 kHz corner and the T1 10 / 30 kHz tests (commissioning
   equipment table, T1 worksheet, readiness item 20). The low-frequency generator is now a category-E contingency, bought only if the
   URM-25D fails.
5. **DC blocks reconciled.**
   - Both kinds are inner-conductor blocks with the outer conductor continuous, rated for at least 50 V DC.
   - The commissioning text "inner and outer" is withdrawn: board GND is meant to sit at instrument ground.
   - **RF, from 100 kHz:** the published BLK-89-S+ is 0.1–8000 MHz, 50 V maximum DC, with SMA-female to SMA-male connectors, so it
     needs SMA–BNC adapters. Its 50 V rating equals the requirement; the highest DC that can reach a test port is a supply rail,
     ≤ 34.4 V.
   - **Below 100 kHz:** a home-made 2 × 4.7 µF 63 V film block in BNC, measured before use.
   - Category D rises from about $327 to about $362.
6. **JLCPCB quotation sheet.** The obsolete sentence telling the reader to ignore the Gerber job file's default stackup is replaced.
   Since rc2d the job file carries JLC04161H-3313 and the corrected layer order, and any mismatch is to be queried.

## 4. Baseline

- **Branch:** `amc21-revE4`. **Archive source commit:** `7430f4d` (`git rev-parse 7430f4d`). The archive holds 348 files, each with its
  SHA-256 in `MANIFEST.txt`.
- **`amc21-revE4-prototype-rc2d.zip` SHA-256:** `01d99c02e6e5124ea6386f3bdceac7e696c0d6aa8e11a0202c74317148e05f0e`.
- **Archive:** `amc21-revE4-prototype-rc2d.zip` (new name). The rc1–rc2c archives are untouched.
- **Review Gerber zip:** `amc21-revE4-rc2d-gerbers-REVIEW_ONLY_NOT_RELEASED.zip`, SHA-256
  `8399eb4bc4da3f1770d37c174e0a432b8c66d114f48369e424b63fc8126dc7e2`. It holds the Gerbers, the drill files, IPC-D-356, the corrected job
  file, `STACKUP_AND_LAYER_ORDER.txt` and the README. NOT RELEASED.
- **After rc2d**, development stays stopped until physical characterisation.
