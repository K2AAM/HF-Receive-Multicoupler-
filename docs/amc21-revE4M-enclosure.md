# AMC-21M (E.4-M) — enclosure and card-cage selection for manufacturability (3U)

Branch `amc21-revE4-M`. Owner's brief 2026-12-16 10:41.

**Constraints**
- No CNC mill, laser cutter, press brake or machine shop at home.
- Use commercial mechanical parts wherever possible.
- Outsource only what cannot be bought.
- Keep the TMC-style front panel and the rear-loading modular architecture.
- Do not freeze PCB outlines until the card cage is selected and its dimensions are verified.
- Nothing is ordered or authorised.

**Status: comparison and concept, with a preliminary 3D model.**

Prices are distributor listings seen on 2026-12-16 at quantity 1, in the listed currency. US$ figures are rough conversions
(£1 ≈ US$1.27, €1 ≈ US$1.08) or estimates where marked. Every outsourced-part price is an **estimate** until quoted by the vendor's own
calculator (Front Panel Designer, SendCutSend or Protocase instant quote).

Mechanical dimensions are tagged in `hardware/amc21m/mech/params_3u.py`:

| Tag | Meaning |
| --- | --- |
| STD | IEC 60297 / EIA-310 nominal |
| PUB | published listing |
| EST | estimate — must be replaced by the maker's drawing or STEP model |
| DES | design choice |

## 1. What the instrument needs from the mechanics

- **3U, 19 in.** Full-width TMC-style front panel with handles at the ends.
- **Cards load from the REAR:**
  - FE-01, four identical DA-02 and CTRL-01, plus two spares and a fixed TEST IN plate;
  - nine 6 HP positions;
  - 100 × 160 mm Eurocards;
  - DIN 41612 type 2C (Harting 09 23 148 6921 card side, 09 23 248 6824 backplane side) mating to BP-01 at mid-depth.
- **BP-01 carries PA-01.** It must be reachable for service with the top cover off.
- **PSU-01 column** of about 30 HP beside the card cage, on the front-LEFT. That keeps all mains wiring (inlet, fuse, front POWER toggle,
  transformer primary) inside one segregated column, next to the POWER switch.
- **Q601 on an external rear heatsink.**
- **Passive cooling.**
- **Good RF bonding:** card rear plates and BP-01 to the chassis.

## 2. Approaches compared

### 2.1 Commercial 3U 84 HP subrack systems

**nVent SCHROFF europacPRO** (the family with the most published part numbers and distributor stock):

| Item | Part number | Listing | Price (qty 1) |
| --- | --- | --- | --- |
| Subrack kit, 3U 84 HP, 355 mm, rear rail for backplane with insulation strip | **24563-164** | RS 255-0785 | £60.92 |
| Subrack kit for DIN connector mounting, 3U 84 HP, 355 mm (4 rails, 2 type F side panels, 2 × 19 in brackets, threaded strips) | **24563-194** | RS DE 487-763 | €65.77 |
| Same, 235 mm | 24563-192 | RS 487-747 | £45.64 |
| Backplane-mounting kit, 235 mm | 24563-132 | DigiKey | US$103.43 |
| Backplane-mounting kit, 295 mm | 24563-133 | DigiKey | US$107.19 |

The 24563-133 is listed with a front rail (L-KD), a rear rail for backplanes (L-ST) and insulation strips (Farnell sheet).

**Horizontal rails, 84 HP, 431.8 mm:**

| Part number | Type | Price |
| --- | --- | --- |
| 34560-184 | front, L-KD | €6.17 |
| 34560-484 | backplane, L-ST with insulation strip | £4.80 |
| 34560-884 | rear L-MZ, for DIN connectors | £6.97 |

**Plastic guide rails, 160 mm:** 64568-001 (£0.57) or 64560-143.

**Cover plates (84 HP, perforated, 58 %):**
- 235 mm: 24568-008 (£41.06) or 24560-052.
- 355 mm: **part number to confirm** (listed by RS as "Cover Plate, 3 U 355 mm 84 HP").

**Collar screws and sleeves:**
- Collar screws M2.5 × 12.3, for hole 5.9 × 3.3 mm: 21101-101 (£17.14 per 100).
- Sleeves: 21100-464 (£9.07 per 100).

**Plug-in front panels:**
- U-profile 3U 6 HP, 30.1 × 128.4 mm, front anodised, **rear conductive**: 30849-089 (€11.21).
- Kits with an extraction handle: 20848 series, e.g. RS 255-3899.

**ratiopacPRO complete cases** (same rail system, closed case, front handles):
- 448.9 × 132.6 × 315.5 mm: 24571-738 (€195.91) and 24571-741.
- 375.5 mm with brackets and handles: 24572-634.

**Elma Electronic:** Type 12 / Eco-Kit-11 subracks exist in 3U 84 HP for 160 / 220 / 280 mm Eurocards with 2 mm aluminium side panels.
**No exact Elma part number or price could be confirmed from a distributor listing in this session.** Elma would have to quote through
its configurator.

**Fischer Elektronik:**
- BGT 384/240 universal subrack (3U 84 HP, 2 mm anodised side panels, module rails perforated on the 5.08 mm grid): 10025294.
- BGT 384/300: 10025296 (Bürklin €88.90; for 220 mm boards).
- Threaded strips: BGT 384 2 (10025293, €20.05 per set).
- Guide rails: 10035599 (€1.36).
- Farnell lists the BGT 384 240 as "No Longer Stocked".

**Vector Electronics:**
- CCA60-84-00: assembled 3U 84 HP card rack, 247.65 mm deep, with card guides, 100 × 160 mm (DigiKey €176.27).
- CCK26-84-00: kit (€170.39).

**C/A Design:** 3U 84 HP subrack frames, e.g. 3634110 at 235 mm (DigiKey about US$64).

### 2.2 Hammond RM3U1913VBK with Eurocard rails inside

| Item | Detail |
| --- | --- |
| Enclosure | RM3U1913VBK: 5.25 × 16.60 × 13.00 in (3U × 421 mm × 330 mm), vented, black textured powder coat. Rack flanges included; pull handles 1427P1BK separate |
| Price | DigiKey listings of US$258.61 and US$420.18 were seen for the same part on different regional pages. Use the US price at order time |
| Width | 421 mm external is **narrower than an 84 HP card cage**. The cage must be built from shorter rails (Schroff 42 HP / 63 HP horizontal rails exist) on custom brackets fixed to the Hammond side extrusions |
| Custom parts | Four rail brackets (SendCutSend), a new rear panel with nine card apertures and the PSU cut-outs, and the front overlay panel |
| DIN alignment | Depends on the custom bracket hole positions. Laser-cut tolerance is good, but the reference is our own drawing, not a subrack standard |

### 2.3 Surplus or used Eurocard subracks

New 3U 84 HP subrack frames start at about US$64–120 (C/A Design 3634110; Schroff 24563-131/-132 at DigiKey). A surplus unit saves
little against that, and it brings unknowns:
- depth;
- rail types (backplane or connector rails, threaded strips);
- missing parts;
- non-IEC legacy versions.

**Worth it only if the surplus unit is:**
- a europacPRO, Vero KM6, Elma or similar;
- 3U 84 HP, 295–355 mm deep;
- type F (perforated) side panels;
- complete with threaded strips;
- under about US$60.

**Checklist for a candidate:**
- side-panel hole pattern allows a rail pair 175 mm from the card-insertion end;
- rails are IEC 60297-3-101 type;
- no corrosion on conductive surfaces.

### 2.4 Outsourced custom parts or enclosure

- **Front Panel Express** (Front Panel Designer):
  - anodised aluminium panels, engraving with fill, threaded studs and standoffs, 19-inch HP/U grid sizing;
  - DXF import of outlines and holes;
  - export to DXF, STEP, SVG and PDF;
  - production files are FPD files created only in Front Panel Designer;
  - FPE design service from DXF / STEP at US$100 per hour.
- **SendCutSend:**
  - laser-cut 5052 aluminium 0.040–0.500 in;
  - CNC bending, tapping, countersinking, PEM hardware insertion;
  - Class II anodising (5 colours);
  - powder coat (including textured black, +3–5 days);
  - CNC machining of 6061.
- **Protocase:**
  - fully finished custom enclosures and sheet-metal parts, quantity 1, typically 2–3 days;
  - online quoting through Protocase Designer.
  - **No price was available without a quote:** the enclosure-only estimate below is a guess and is marked so.

## 3. Comparison (3U, eight outputs)

| | **A. europacPRO kit + covers + FPE panels (recommended)** | **A′. ratiopacPRO case + FPE panels** | **B. Hammond RM3U + rails** | **C. Surplus subrack** | **D. Protocase custom chassis** |
| --- | --- | --- | --- | --- | --- |
| Eurocard 100 × 160 compatibility | Native (IEC 60297-3-101 rails and guide rails) | Native | Built from Schroff rails on custom brackets | Native if standard | Native if Schroff rails are bolted in |
| DIN 41612 2C alignment | Standard rail-to-rail spacing for 160 mm cards. BP-01 on an L-ST rail pair. **Verify** that the type F side panel takes that pair 175 mm (EST) from the card-insertion end | As A: verify the rail fitting positions (catalogue p. 5.29) | Our bracket drawing sets it. Highest alignment risk | As A if the side panel allows it | Our drawing sets it |
| Rear loading | Yes: plug-in panels on the rear rail threaded strips | Yes | Yes, through custom rear-panel apertures | Yes | Yes |
| TMC-style front panel | FPE 19 in 4 mm panel on the depth-adjustable 19 in brackets | 84 HP FPE panel between the case brackets; handles on the brackets | FPE overlay on the Hammond front | As A | Protocase or FPE panel |
| Custom parts | FP-01 front panel, ID plate, OUTPUTS plate, PSU rear plate, divider, PSU tray, clamp blocks, bias guards (plug-in panels can be drilled Schroff panels) | Same as A | A's list + 4 rail brackets + full rear panel | Same as A | Chassis + A's list |
| Mechanical BOM estimate | **≈ US$750–1,150** | ≈ US$800–1,200 | ≈ US$800–1,250 | ≈ US$550–950 (if a complete unit is found) | ≈ US$900–1,500 (**guess, quote needed**) |
| Home tools needed | Hex / Pozidriv screwdrivers, M2.5 / M3 nut drivers, torque driver (Schroff cover screws 2.1 N·m, published for 24563/21500 cover plates), step drill (only if DIY-drilling plug-in panels), crimp tool | Same | Same + hacksaw and file for rails, drill for bracket fixing into the extrusions | Same + inspection | Same |
| Thermal | Perforated top / bottom covers (58 % open, published), vertical cards: good chimney. Q601 sink outside | Ventilated covers | Vented top / bottom | As A | Design-dependent |
| RF grounding | Rails conductive (anodised with conductive contact surfaces, published). Schroff plug-in panels have a conductive rear | As A; EMC options | Powder-coated case: bonding needs scraped / masked contact points | Varies | Specify masked bond areas |
| Service access | Cards from the rear. Top cover off for BP-01 / PA-01 and the PSU column | Same | Same | Same | Same |
| Expansion | 84 HP: 2 spare slots + TEST IN slot | Same | Narrower: less spare width | Same | Any |
| Supply risk | Low (stocked parts; a few part numbers to confirm) | Low | Low | Unknown | Low |

**Recommendation: A (europacPRO).** It uses the most standard parts and has the fewest custom parts. Card-to-backplane alignment is
defined by the IEC 60297 rail system, not by a home-made bracket.

A′ (ratiopacPRO) is the fallback if the type F side panel cannot take the extra rail pair at the needed depth, or if a closed, finished
case is preferred.

B is not recommended: the Hammond is too narrow for an 84 HP cage, so it needs more custom parts and our own alignment datum.

## 4. Concept A in detail

### 4.1 Geometry

From `params_3u.py` (EST values flagged):
- **Subrack:** 3U 84 HP type F, 355 mm (24563-164 or -194). A 295 mm kit (24563-133) also fits; it leaves about 95 mm in front of BP-01
  instead of about 155 mm.
- **Rails:**
  - rear rail pair: plug-in panel fixing (card-insertion end);
  - mid rail pair: BP-01 at 175 mm (EST) from the rear plane;
  - front rail pair: carries the FPE front panel.
- **Cards:** in slots 1–9 counted from the rear-left. PSU column 30 HP at the front-left, behind an earthed divider (P09).
- **Component height:** the usable height per 6 HP slot is estimated at about **19 mm**, from the PCB plane offset in the slot (EST).
  **This must be checked against IEC 60297-3-101 / the Schroff guide-rail drawing.** It caps the DA-02 clamp block (P11) at 16 mm.
  If the real limit is lower, DA-02 moves to 8 HP. 84 HP still fits:

  | Card | HP |
  | --- | --- |
  | FE-01 | 6 |
  | DA-02 × 4 | 32 |
  | CTRL-01 | 6 |
  | TEST IN plate | 6 |
  | PSU column | 30 |
  | **Total** | **80** |

### 4.2 Mechanical BOM — commercial parts

| Item | Part | Qty | Price (listing) |
| --- | --- | --- | --- |
| Subrack kit 3U 84 HP 355 mm | Schroff 24563-164 (or 24563-194) | 1 | £60.92 (€65.77) |
| Horizontal rail, extra pair for the front panel | Schroff 34560-184 (L-KD) + threaded insert strip 84 HP (**part number to confirm**) | 2 + 2 | €6.17 each + TBC |
| Cover plates, perforated, 355 mm | Schroff (**part number to confirm**) | 1 pair | est. £45–90 |
| 19 in brackets, depth-adjustable (rack load at the front-panel end) | Schroff europacPRO (**part number to confirm**; RS 291-8644 kit listed with the subracks) | 1 pair | est. US$20–40 |
| Guide rails 160 mm | Schroff 64568-001 | 18 | £0.57 each |
| Collar screws M2.5 / sleeves | Schroff 21101-101 / 21100-464 | 1 bag each | £17.14 / £9.07 |
| Plug-in panels with extraction handle, 3U 6 HP (if drilled at home from the DXF templates) | Schroff 20848 series kit (confirm exact number for 6 HP) | 6 | est. £10–15 each |
| Blank panels 3U 6 HP | Schroff 30849-089 | 2 | €11.21 each |
| PCB-to-panel brackets | Schroff 60807 series (**part number to confirm**) | 6 sets | est. US$5 each |
| Pull handles, 3U, silver, about 101.6 mm centres | generic (choose a stocked part, e.g. a Hammond / Penn-Elcom / Bud 3U handle) | 2 | est. US$15–30 pair |
| Q601 external heatsink ≤ 1.5 K/W | extrusion to choose (maker data) | 1 | est. US$15–40 |
| Fasteners, standoffs, grommets, bonding leads | — | — | est. US$30 |

### 4.3 Custom parts

Preliminary DXF / STEP / PDF in `hardware/amc21m/mech/out/parts/` and `out/amc21m_3U_conceptA_custom_parts_PRELIMINARY.pdf`.

| Part | Vendor | Est. price | Notes |
| --- | --- | --- | --- |
| P01 front panel 19 in 3U, 4 mm, black anodised, engraved | Front Panel Express (import the DXF into Front Panel Designer; legends added there) | US$180–300 (est.) | Rack slots, controls, plate studs, rail fixing |
| P02 ID plate (exact owner text), P03 8 OUTPUTS plate, black-and-silver | Front Panel Express | US$40–70 (est.) | Separate engraved plates |
| P04 PSU rear plate 30 HP (IEC inlet, PE stud, heatsink) | FPE or SendCutSend (3 mm 5052 + PEM stud) | US$40–80 (est.) | — |
| P05–P08 plug-in panels (DA-02 ×4, FE-01, CTRL-01, TEST IN) | FPE engraved, **or** home-drilled Schroff kits from the same DXF | US$25–40 each (est.) | — |
| P09 divider plate (bent, PEM nuts, conductive finish) | SendCutSend | US$20–35 (est.) | — |
| P10 PSU tray (bent) | SendCutSend | US$20–35 (est.) | — |
| P11 DA-02 two-can clamp block ×4 | SendCutSend CNC (6061) | US$15–30 each (est.) | — |
| P12 bias-jack guard ×4 | SendCutSend | US$3–5 each (est.) | — |

**Module identification and revision labels:** an engraved or printed label field on each plug-in panel (P05–P08), plus a rivet or
adhesive label on the card. A slot-number label on the frame rail. Revision letters on the PCB silkscreen.

### 4.4 Assembly sequence (concept A)

1. Assemble the subrack frame:
   - fit the side panels;
   - fit the rails in three pairs: rear, mid (BP), front;
   - fit the threaded strips;
   - leave the covers off.
2. Fit the 19 in depth-adjustable brackets at the front-panel end.
3. Mount BP-01 (with PA-01) on the mid rails:
   - star or serrated washers for bonding at every fixing;
   - do not use the insulation strip where BP ground must bond to the frame;
   - verify bonding with the 34401A (4-wire if available).
4. Fit P09 divider and P10 PSU tray. Install transformer, PSU-01, U601 / U602 on the divider.
5. Fit P04 PSU rear plate with the IEC inlet and PE stud; mount the external Q601 heatsink. Wire PE first, then mains inside the column.
   Fit the column cover.
6. Clip in guide rails top and bottom for slots 1–9.
7. Front panel:
   - mount controls, LEDs and plates on P01;
   - fit the DC harness to BP-01;
   - mains leads from the POWER toggle stay inside the PSU column;
   - bolt P01 to the front rails / brackets.
8. Insert cards from the rear with power off, and secure them with collar screws. Fit blank panels to unused slots.
9. Fit the cover plates (torque per Schroff). Do the protective-bonding checks from `amc21-revE4M-safety.md`.

### 4.5 Front-panel power control: low-voltage switch with a mains relay in PSU-01, compared with the mains toggle

| | Mains toggle on the front panel (current) | Front low-voltage switch + relay in PSU-01 |
| --- | --- | --- |
| Mains at the front panel | Yes: in the PSU column, about 60 mm of sleeved wiring | No: only ELV wiring to the front |
| Extra parts | None | Mains-rated relay (contacts rated for 120 VAC and the toroid inrush), a small always-on supply or a latching scheme, a fuse for it |
| Standby consumption | 0 | A few hundred mW for a standby supply (or 0 with a latching relay and a pulse circuit, which needs more electronics) |
| Failure modes | Switch wear | Relay welding on inrush (needs an inrush-rated relay or NTC); standby-supply failure; more to verify for safety |
| Look | Authentic (AMC-21B has a mains toggle) | Same toggle look, ELV contacts |
| Brief compliance | — | Adds active circuitry (not digital; acceptable under the brief) |

**Recommendation: keep the mains toggle.** The PSU column puts it beside the inlet and transformer, so the mains run is short and
segregated. The relay scheme is documented as an option. It adds parts and new failure modes without a safety gain once the mains
wiring never leaves the PSU column.

### 4.6 Other items asked for

- **Captive screws and extractors:** Schroff collar screws (captive with the sleeve) and 20848 extraction-handle kits.
- **Rear bias test points:** recessed 4 mm jacks behind P12 guard windows (probe-only access).
- **Fixed PA-01 servicing:** top cover off (screws only). PA-01 test points face the front compartment and are reachable from above.
  BP-01 is removable after unplugging all cards, removing the front panel harness and undoing the mid-rail screws.
- **Blank panels:** Schroff 30849-089 (conductive rear) for unused slots.
- **TMC appearance:** black panel, silver handles, engraved separate ID and OUTPUTS plates, black pointer knob. TMC acknowledgement on the
  P04 / rear legend.

## 5. 3D model

**Files:**
- `hardware/amc21m/mech/out/amc21m_3U_conceptA_assembly.step` — enclosure, cards, BP-01 / PA-01 envelope, transformer, heatsinks,
  connectors, front-panel controls, wiring keep-outs.
- Review images `view_*.png`.
- Built by `mech_3u_e4m.py` (CadQuery).

**Commercial parts are ENVELOPES** from the parameters, not the makers' STEP files. Before any PCB outline is frozen:
- download the makers' models (nVent part pages, Harting, Grayhill, the chosen inlet and switches);
- replace the envelopes;
- re-check the clearances.

## 6. Must be verified before PCB outlines are frozen (no outline is frozen yet)

1. The europacPRO type F side panel (355 or 295 mm) accepts a horizontal rail pair at the backplane position for 160 mm cards, measured
   from the card-insertion end (175 mm used, EST). Source: nVent side-panel drawing or configurator.
2. PCB plane position inside a 6 HP slot and the maximum component height (IEC 60297-3-101 / Schroff guide-rail drawing). This decides
   6 HP versus 8 HP for DA-02.
3. Card vertical position (`Z_CARD0`) and the DIN 41612 2C mounting position on BP-01 relative to the L-ST rail.
4. Plug-in panel fixing-hole positions (`PIU_FIX`) and the 20848 handle positions.
5. Cover-plate, threaded-strip, 19 in depth-adjustable bracket and PCB-bracket part numbers.
6. Front-panel control cut-outs from the chosen parts' drawings: switch bushings, fuse holders, rotary anti-rotation tab, IEC inlet.
7. Transformer dimensions (chosen part) and the external heatsink.

## 7. 2U

The 2U concept (`amc21-revE4M-mechanical.md`, panel drawings rev 2) is kept **for historical comparison only**. 3U is the primary design.
