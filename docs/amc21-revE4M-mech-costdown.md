# AMC-21M — mechanical cost reduction, two BOMs, 8 HP DA-02, heatsinks, bias guards, transformer coupling, Schroff verification

Branch `amc21-revE4-M`. Owner's briefs 2026-12-16 10:59 and 12:40 (8 HP DA-02 with 47 Ω push-pull stoppers **accepted**,
subject to the stability campaign and dimensional verification; both BOMs and the engraved finished front panel retained). The architecture (europacPRO 3U 84 HP, concept A) is approved as the design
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

**Accepted by the owner (12:40) with the 47 Ω push-pull base stoppers** (`amc21-revE4M-stability.md` section 4). OPT flatness rises to
0.21 dB, against the 0.25 dB objective.

**RF tolerance at the accepted configuration:** see `amc21-revE4M-stability.md` section 4.
- The 0.25 dB OPT flatness objective holds with typical 2N3866 parts.
- It does not hold at the data-sheet fT / Cob limits: 0.25–0.37 dB in simulation.
- The owner decides how to treat this; nothing was changed.

### 2a. TO-39 package, case connection and heatsink compatibility (verified against published data)

| Item | Published data | Consequence |
| --- | --- | --- |
| 2N3866 case connection | **Collector internally connected to the case** (Microsemi T4-LDS-0175; Comset; Philips) | Lead code 1 = E, 2 = B, 3 = C, as used in the E.4 / DA-02 schematics |
| 2N5160 case connection | **Collector connected to the case** (NSN / MIL data, Lintech listing) | Q101 and Q102 cases sit at the preamplifier rail VP (about −24 / −27 V): their heatsinks must not touch ground (already noted in E.4) |
| Case potential of the DA-02 followers | Collector = GND in the TMC circuit (emitter followers from a negative rail) | **Every DA-02 heatsink is at card ground.** Touching the rear plate, another heatsink or a shield is electrically harmless. No insulator is needed, and no shock or short risk comes from them |
| TO-39 (TO-205AD) dimensions | Cap diameter 8.24–8.51 mm, flange 9.24–9.40 mm max, body height 6.1–6.6 mm (Comset; Philips; Microsemi) | |
| Boyd 578305B00000G | Snap-on for TO-5 / TO-39: **ID 8.03 mm** (spring grip on the 8.2–8.5 mm cap), **19.05 mm tall** along the can axis, footprint **21.08 × 10.03 mm** (Boyd 5780 data sheet; DigiKey HS218-ND) | The earlier CAD envelope (10 mm "fin height") was wrong and is corrected. On a vertical card the sink stands about 22.5 mm off the board (about 3 mm seated height, EST, plus 19.05 mm). **That fits the 8 HP slot (about 29.5 mm usable, EST) and does NOT fit 6 HP (about 19.3 mm).** Followers at least 22 mm apart, centre to centre |
| Boyd 321527B00000G | Collar type for TO-5 / TO-39, 35.2 °C/W (Master Electronics listing) | Lower alternative, about 5.3 mm tall |
| 2N3866 θJC | **35 °C/W** (Central Semiconductor, Comset) but **60 °C/W** (Microsemi T4-LDS-0175 / MIL type); Philips gives Rth j-mb 50 K/W | The source matters. Both bounds are evaluated below |

**Thermal (arithmetic, `sim/tmc/mech_thermal_mag_e4m.py`).**

Conditions: 2N3866 junction temperature, 3U, 1U gaps shaded, 40 °C room. The catalogue natural-convection R_sa is quoted at a large
temperature rise (75 °C for Boyd's similar parts), so the "low ΔT" column multiplies it by 1.3 (EST).

| Heatsink, 8 HP | θJC 35, catalogue R_sa | θJC 35, low ΔT | θJC 60, catalogue R_sa | θJC 60, low ΔT |
| --- | --- | --- | --- | --- |
| Boyd 578305B00000G, **OPT** | 93 °C | 99 °C | 106 °C | 112 °C |
| Boyd 578305B00000G, REF | 120 | 130 | 141 | 151 |
| Two-can clamp block to the rear plate, OPT | 76 | — | 89 | — |
| Two-can clamp block to the rear plate, REF | 94 | — | 115 | — |

**OPT with the commercial Boyd sink:**
- inside the 100 °C target only if the parts are near the 35 °C/W class;
- about 106–112 °C with 60 °C/W parts;
- far below the 200 °C rating in every case.

**Conditions for using it:**
- **Thermal validation on the built instrument:** thermocouple on the can, closed case, 40 °C room or corrected to it;
- the 2N3866 source chosen with its data-sheet θJC known.

If validation shows more than about 85 °C on the case at a 40 °C room, use the clamp block for OPT too.

**REF:** push-on sinks are not acceptable (120–151 °C). REF keeps the clamp arrangement, and with 60 °C/W parts even that gives about
115 °C. REF thermal margin is an open item.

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
| DA-02 TO-39 heatsinks (OPT; subject to the thermal validation in section 2a) | Boyd 578305B00000G | 8 | CAD$6.59 | ≈ $40 |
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

- **Drilling templates revised 2026-12-16 12:40.** No crowded or clipped annotations: each hole carries a short ID and is listed
  in a hole table (X / Y from the panel's lower-left corner, size, purpose). Supplied in **A4 and US Letter**, each with 100 mm and
  4 in scale bars: `amc21m_drilling_templates_1to1_A4.pdf`, `amc21m_drilling_templates_1to1_Letter.pdf`.

- `amc21m_3U_conceptA_custom_parts_PRELIMINARY.pdf` and the `parts/` STEP / DXF files.
- `amc21m_3U_conceptA_assembly.step`, updated for 8 HP DA-02, push-on heatsinks and the 4 HP TEST IN plate.

**Status:** all preliminary until the section 1 items are confirmed from nVent drawings.
