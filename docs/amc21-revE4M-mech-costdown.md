# AMC-21M — mechanical cost reduction, two BOMs, 8 HP DA-02, heatsinks, bias guards, transformer coupling, Schroff verification

Branch `amc21-revE4-M`. Owner's brief 2026-12-16 10:59. The architecture (europacPRO 3U 84 HP, concept A) is approved as the design
direction, subject to dimensional verification. **Nothing is ordered or authorised.**

**Classification used below**
- **Prices:** distributor listings seen on 2026-12-16 (PUB) or estimates (EST). Outsourced-part prices are EST until quoted by the
  vendor's own calculator.
- **Thermal and magnetic figures:** ARITHMETIC (`sim/tmc/mech_thermal_mag_e4m.py`).
- **RF figures:** SIMULATION.

## 1. What the Schroff documentation confirms, and what still needs nVent

**From the Schroff europacPRO catalogue section** (Farnell datasheet 1844963, pages 6.9–6.50):

| Item | Catalogue content | Consequence |
| --- | --- | --- |
| 3U flexible-kit insertion depths | D1 = 175/235, 175/235/295, 175/235/295/355; **D2 (board depth) = D1 − 15 mm** | A 160 mm board uses **D1 = 175 mm**. That matches the 175 mm used in the model, and it is a standard position offered by the 355 mm kit family. |
| Side panel type F | Depths include 355 mm. Round holes for horizontal rails on a **15 mm depth grid** | The rail pair for BP-01 can sit at the standard 175 mm insertion depth from the card-insertion end. |
| Rear rail for direct DIN 41612 fixing | Type H-MZ with Z-rail, **34560-984** (84 HP, 431.80 mm) | Listed for the record. BP-01 uses backplane mounting, not direct connector fixing. |
| Guide rails | 4 HP wide, 2 mm groove, for 1.6 mm boards, IEC 60297-3-100 / IEEE 1101.10/11. Standard 160 mm: **24560-351** | Part numbers for the BOM. |
| Threaded insert, 84 HP | M2.5: **34561-384** (SPQ 10); M3: 34561-484. Perforated strip 30845-253. Insulation strip 24560-884 | Part numbers for the BOM. |
| Cover plate, 355 mm, 84 HP | **24568-020** (rugged cover plate, 1 pair, catalogued for 220 mm boards) | Fit with the type F side panel to be confirmed. |
| 3U front-panel height | 128.4 mm | Plug-in panels. |

**Still requires nVent confirmation.** The STEP / CAD models on nvent.com require a login, so this session could not download them.
1. The exact backplane-surface offset from the rail datum at D1 = 175 mm, including the insulation-strip / standoff stack with L-ST rails.
2. The PCB plane position within the HP grid, and therefore the **maximum component height** per 6 / 8 HP slot. The catalogue gives none.
   The model uses an estimate: about 19 mm at 6 HP, about 29 mm at 8 HP.
3. The card bottom-edge height above the rail (guide-rail section).
4. The 3U plug-in panel fixing-hole positions, and handle positions for the chosen panel and handle kits.
5. That cover plate 24568-020 fits the 24563-194 type F side panels at 355 mm, or else the correct cover part number.
6. The part number of a depth-adjustable 19 in bracket for mounting at the front-panel end. The catalogue excerpt lists telescopic-slide
   adaptors 24562-453…458, which are not the same part.

**Action for the owner:** with a free nVent account, download the STEP models of 24563-194, 24568-020, 34560-184, 34561-384, 24560-351 and
the chosen plug-in panel kits. I will replace the envelope models with them before any outline is frozen. No PCB outline has been frozen.

## 2. 8 HP DA-02 (evaluated)

**Slot plan:**

| Position | HP |
| --- | --- |
| FE-01 | 6 |
| DA-02 × 4 | 4 × 8 = 32 |
| CTRL-01 | 6 |
| TEST IN plate | 4 |
| Blank | 6 |
| PSU column | 30 |
| **Total** | **84** |

No expansion slots, as you allowed.

**RF (simulation, type 2C, PA-01 on BP-01):** the 8 HP pitch lengthens the half lines.

| Assembly | Pitch | OPT flatness 1–30 MHz | Screen, slow corner | Screen, low-tolerance corner without → with 47 Ω PP stoppers |
| --- | --- | --- | --- | --- |
| OPT | 6 HP | 0.10 dB | 0.989 | 1.026 → **0.934** |
| OPT | 8 HP | 0.15 dB (0.21 dB with 47 Ω PP stoppers) | 0.997 | 1.038 → **0.939** |
| REF | 6 HP | 0.08 dB | 0.947 | 0.983 → 0.903 |
| REF | 8 HP | 0.05 dB (0.03 dB with stoppers) | 0.957 | 0.995 → 0.908 |

**8 HP is acceptable only together with the push-pull base stoppers** (`amc21-revE4M-stability.md`). Even then OPT flatness rises to
0.21 dB, against the 0.25 dB objective.

**Thermal (arithmetic):** 8 HP gives about 29 mm of component height instead of about 19 mm. That leaves a wider air channel and room
for finned heatsinks, and better finger and probe access.

| 2N3866 Tj, 3U, 1U gaps shaded, 40 °C room | 6 HP REF / OPT | 8 HP REF / OPT |
| --- | --- | --- |
| Boyd 578305B00000G press-fit finned (35 °C/W natural, published) | 125 / 95 °C | 120 / 93 °C |
| Boyd 321527B00000G (35.2 °C/W) | 125 / 95 | 120 / 93 |
| Boyd 326005B00000G (57 °C/W) | 148 / 110 | 141 / 105 |
| Two-can clamp block to the rear plate | 94 / 76 | 94 / 76 |

**Assumptions:**
- 2N3866 θJC about 35 K/W, from the commonly published 5 W at Tc 25 °C and Tj 200 °C. **Confirm on the chosen maker's data sheet.**
- Contact 3 K/W.
- Catalogue sink resistance derated ×1.25 at 6 HP and ×1.10 at 8 HP for the card cage.

**Conclusions:**
- **OPT:** a commercial push-on heatsink is enough. Boyd 578305B00000G (DigiKey HS218-ND, CAD$6.59 listing) gives about 93–95 °C,
  inside the 100 °C project target. No CNC part is needed.
- **REF:** push-on sinks reach about 120–125 °C. That is inside the 2N3866's 200 °C rating, but well above the 100 °C target, so REF
  still needs a clamp arrangement. Low-cost options, in order:
  - (a) a clamp bar made from stock 6061 bar (3/8 × 1 in): two 3/8 in holes and a hacksaw slit, about US$10–15 of material. It needs a
    drill press, hacksaw and file. **Confirm you can do this at home;** otherwise
  - (b) SendCutSend CNC block P11, about US$15–30 each (EST).
- **Recommendation:** 8 HP for serviceability and air channel, together with the 47 Ω stoppers. If the 0.21 dB OPT flatness is
  unwelcome, 6 HP plus push-on sinks also works for OPT. The decision is yours.

## 3. Bias test-point guards (inexpensive)

**Prototype and finished:** insulated 2 mm tip jacks (Cinch Johnson 105-series class, e.g. 105-0752-001; **exact part and colour
numbers to confirm**) recessed in the 8 HP panel, with vinyl dust caps. Probe-only access, no metal exposed when capped.

The P12 recessed guard plate is now an **optional** finished-build item.

## 4. Mains-transformer magnetic coupling into the RF circuitry (arithmetic)

**Model:** dipole far field, B = μ0·m / (4π r³), axial worst case. Pick-up loop of 1 cm² in the RF input wiring (EST).

| Source | At 150 mm | At 250 mm |
| --- | --- | --- |
| Toroid "one-turn" field, 0.47 A primary | 0.08 µT; EMF about 0.003 µV at 60 Hz; ≤ 0.01 µV in-band (≥ 10 kHz, EST) | 0.02 µT |
| Rectifier / reservoir loop, 5 A pulses, **tight 5 cm² loop** | 0.15 µT; about 0.02 µV at 20 kHz (EST harmonic level) | 0.03 µT; about 0.004 µV |
| Same, **careless 30 cm² loop** | 0.9 µT; about 0.11 µV at 20 kHz | 0.19 µT; about 0.02 µV |

**Interpretation:**
- 60 Hz and its low harmonics are below the 10 kHz band edge. The T1 input transformer and the coupling network attenuate them heavily.
- The concern is rectifier-pulse harmonics in the 10–100 kHz range. With a careless rectifier loop they could reach about 0.1 µV,
  comparable to the noise floor in narrow bandwidths at VLF.
- The **rectifier and reservoir loop area** matters more than the transformer itself.

**Layout rules:**
1. Toroidal transformer (already chosen), axis vertical, in the front-left corner of the PSU column. At least 150 mm from T1 and from
   the PA-01 area on BP-01; about 200 mm in the model.
2. Rectifier, F601 and C601 / C602 in a loop of 5 cm² or less. Secondary leads twisted.
3. The divider plate (aluminium) gives eddy-current shielding at kHz, not at 60 Hz. No mu-metal is recommended on this evidence.
4. Snubbers across the rectifier diodes as an option (footprints), to soften the current-pulse edges.
5. **Verification (when the supply may be run):**
   - antenna jack terminated, a receiver or the TinySA on one output, 10–200 kHz;
   - compare PSU-01 against a bench supply;
   - also check 60 / 120 Hz sidebands on an SMG carrier.
   - Until then the figures are arithmetic only.

## 5. Two mechanical BOMs (concept A, 8 HP DA-02)

**Common to both** (PUB price unless EST):

| Item | Part | Qty | Unit | Extended |
| --- | --- | --- | --- | --- |
| Subrack kit, 3U 84 HP, 355 mm, for DIN connectors (4 horizontal rails, 2 type F side panels, 2 × 19 in brackets, threaded strips) | Schroff 24563-194 | 1 | €65.77 | ≈ $71 |
| Extra horizontal rails for the third pair | Schroff 34560-184 | 2 | €6.17 | ≈ $13 |
| Threaded inserts M2.5, 84 HP (for the extra pair) | Schroff 34561-384 | 2 | EST $5 | ≈ $10 |
| Cover plates 355 mm, pair (fit to confirm) | Schroff 24568-020 | 1 pair | EST $60–80 | ≈ $70 |
| Guide rails 160 mm | Schroff 24560-351 (or 64568-001, £0.57) | 14 | ≈ $0.75 | ≈ $11 |
| Collar screws / sleeves | Schroff 21101-101 / 21100-464 | 1 bag each | £17.14 / £9.07 | ≈ $34 |
| Pull handles 3U, silver, about 101.6 mm centres | generic (choose a stocked part) | 2 | EST $8–12 | ≈ $20 |
| DA-02 TO-39 heatsinks (OPT) | Boyd 578305B00000G | 8 | CAD$6.59 | ≈ $40 |
| Insulated tip jacks + caps | Cinch 105-series class (confirm) + vinyl caps | 16 + 16 | EST | ≈ $15 |
| Q601 external heatsink, ≤ 1.5 K/W class | extrusion to choose | 1 | EST | ≈ $20 |
| Fasteners, standoffs, grommets, bonding leads, wire | — | — | EST | ≈ $25 |
| **Common subtotal** | | | | **≈ $330** |

**Prototype (inexpensive, functional):**

| Item | Choice | Est. |
| --- | --- | --- |
| Front panel | SendCutSend 0.125 in 5052, laser-cut holes from the P01 DXF, **textured black powder coat**; legends by laser-printed waterslide decals + clear coat, or label tape | $55–75 |
| ID and OUTPUTS plates | Printed labels (engraved plates deferred) | $0–5 |
| Rear plug-in panels | Schroff 3U plug-in kits with handle: 4 × 8 HP, 2 × 6 HP, 1 × 4 HP, 1 × 6 HP blank. **Drilled at home from the 1:1 templates** (step drill) | $85–110 |
| PSU rear plate + divider / tray (combined L-part) | SendCutSend 0.125 in and 0.080 in 5052, PEM stud / nuts, bends | $50–70 |
| REF only: clamp bars | home-made from 6061 bar (if a drill press is available) | $10–15 |
| **Prototype total** | | **≈ $520–610** |

**Finished instrument:**

| Item | Choice | Est. |
| --- | --- | --- |
| Front panel | Front Panel Express, 4 mm black anodised, engraved, white fill (P01 DXF imported into Front Panel Designer) | $180–260 |
| ID plate + 8 OUTPUTS plate | FPE black anodised, engraved to bright aluminium | $40–60 |
| Rear panels | The same Schroff kits, plus small engraved FPE legend strips (or FPE full panels at about $25–35 each) | $130–220 |
| PSU rear plate | FPE engraved, or SendCutSend powder coat + engraved legend strip | $50–90 |
| Divider / tray, clamp bars (REF) | as prototype | $40–70 |
| **Finished total** | | **≈ $770–1,000** |

**Meeting $500–600:** the prototype build reaches it. The finished build does not: the engraved FPE front panel alone is about
$180–260. Two ways to bring the finished build to about $600–700, keeping the engraved TMC look on the front where it is seen:
- keep the Schroff rear panels with printed legends;
- or engrave only the ID plate (FPE) and put it on the powder-coated SendCutSend front panel. Front legends would then be printed, not
  engraved.

## 6. Drawings and models

- `hardware/amc21m/mech/out/amc21m_drilling_templates_1to1_A4.pdf` — 1:1 drilling templates for the Schroff plug-in panels and the PSU
  plate (print at actual size; check the 100 mm bar).
- `amc21m_3U_conceptA_custom_parts_PRELIMINARY.pdf` and the `parts/` STEP / DXF files.
- `amc21m_3U_conceptA_assembly.step`, updated for 8 HP DA-02, push-on heatsinks and the 4 HP TEST IN plate.

**Status:** all preliminary until the section 1 items are confirmed from nVent drawings.
