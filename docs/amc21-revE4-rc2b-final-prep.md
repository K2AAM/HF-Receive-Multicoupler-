# AMC-21 rev E.4 rc2b — final prototype preparation and readiness report

Date 2026-12-17. Branch `amc21-revE4`. Follows the owner's brief of 2026-12-17 ("Final Prototype Preparation"), which accepted the rc2a
fabrication-readiness audit as the basis for preparation and asked for no further speculative RF redesign.

**Status: no PCB order, component purchase, released fabrication file or mains operation is authorised. Nothing has been built or
measured, and no unperformed test is marked as passed.** Labels used: *published* (maker or distributor data), *calculation*,
*simulation* (ngspice, estimated parasitics), *audit* (read from the design files by script). AMC-21M remains on hold.

## 1. Owner decisions recorded (2026-12-17)

- RF architecture and PCB routing retained.
- R112 = 220 Ω in both assemblies; R115 / R116 = 22 Ω in OPT and 0 Ω in REF.
- Provisional 0.40 dB OPT flatness acceptance retained.
- Individual sleeve heatsinks on Q101–Q103, subject to verification. The Q102 and Q103 cases and heatsinks are never electrically joined.
- Original clamp-bar dimensions retained; the emitter-resistor leads are formed outward rather than thinning the bar.
- JLCPCB is the preferred fabricator.
- Purchasing covers all eight OPT outputs, with staged population and commissioning. REF stays an optional comparison assembly.

## 2. Sleeve heatsinks for Q101–Q103

**Selected part (published data): Boyd (Aavid) 311505B00000G**, push-on sleeve for the TO-5 can, which has the same can outline as
TO-39.

| Property | Value | Source |
| --- | --- | --- |
| Inside / outside diameter | 8.05 mm ID, 9.52 mm OD | DigiKey HS521-ND listing |
| Height | 10.16 mm | DigiKey listing, Boyd data sheet "Push On 3100" |
| Thermal resistance, natural convection | 90 °C/W (45 °C/W at 200 LFM) | DigiKey listing |
| Finish | black anodised aluminium (anodising is NOT relied on as insulation) | Boyd |
| Availability / price | about 1,950 in stock at DigiKey; US$2.99 each at quantity 1 (seen 2026-12-17) | DigiKey |

Rejected:
- **Boyd 325705B00000G** (12.7 mm OD, 6.35 mm tall, 60 °C/W): the gap between the Q102 and Q103 sleeves would be only 0.3 mm.
- **Boyd 321527B00000G** (19.05 mm, 35.2 °C/W, screw-on): too large, and about $22 each.

| Check (audit) | Q101 | Q102 | Q103 |
| --- | --- | --- | --- |
| Case potential | VP (negative rail) | VP | **GND** |
| Sleeve-to-sleeve gap | — | **3.48 mm** to Q103 (centres 13.0 mm) | 3.48 mm to Q102 |
| Nearest part body, measured from the can centre (sleeve outer radius 4.76 mm) | TP7 pad 5.52 mm; R104 body 5.14 mm; C104 body corner 5.40 mm; D102 5.98 mm | D103 glass body passes **under** the can (axis 4.5 mm) | D101 glass body passes **under** the can (axis 4.34 mm) |
| Result | Fits. **TP7 is the Q101 emitter test point and sits 0.76 mm outside the sleeve: bend its loop away and check that it cannot touch the sleeve (VP)** | Fits **if the can is seated with ≥ 3.5 mm lead standoff**, so the flange and sleeve clear D103 | Same, over D101 |

Electrical separation: Q101 and Q102 share VP, so their sleeves may touch each other but nothing else. The Q102 (VP) and Q103 (GND)
sleeves are 3.48 mm apart and must not be bridged. TO-39 compatibility rests on the TO-5 / TO-39 can outline, which is common to both. The
8.05 mm sleeve ID against the actual can diameter is a **physical check** on the real transistors.

### 2.1 Thermal estimate with the selected sleeves (calculation)

T_J = T_air + P × (R_thJC + 5 °C/W assumed can-to-sleeve contact + 90 °C/W sleeve). Two R_thJC values are used: 35 °C/W and the
conservative 60 °C/W. Dissipations are calculated, not measured.

| Device (P) | Open bench, 25 °C, R_thJC 35 / 60 | Vented enclosure, 25 °C room (model) R_thJC 60 | Sealed enclosure, 40 °C room (model) R_thJC 60 |
| --- | --- | --- | --- |
| Q102 / Q103, OPT (0.44 W) | 82 / **93 °C** | 111 °C (model uses 0.51 W) | 132 °C |
| Q102 / Q103, REF (0.51 W) | 91 / **104 °C** | 114 °C | 138 °C |
| Q101, OPT (0.33 W) | 68 / 76 °C | 83 °C | 104 °C |
| Q101, REF (0.39 W) | 76 / 85 °C | 95 °C | 119 °C |
| 2N3866 followers on the clamp bar (unchanged) | — | 67 °C OPT / 89 °C REF | 82 / 104 °C |

**Finding.** With the only sleeve that fits, the OPT drivers stay inside the 100 °C design target on the open bench, but only with the
conservative R_thJC (93 °C). The REF drivers exceed it (104 °C). Every enclosed case exceeds it. This is retained as an open thermal
requirement and is not resolved here. Measure the case temperature and dissipation, and calculate T_J (worksheet W7). Thermal acceptance
for any enclosure needs a separate decision, for example forced air (45 °C/W at 200 LFM, published) or a different arrangement.
`sim/tmc/thermal_e4.py` now uses the selected sleeves.

## 3. Lead forming and clamp-bar dry fit

Drawing: `hardware/amc21/amc21_e4_leadform_clampbar.pdf`. The bar is unchanged: two 6 × 6 mm 6061 halves, 9.0 mm bores, underside 4.2 mm
above the board. As placed, the PR02 body edge (3.9 mm diameter, published) sits **0.05 mm** from the bar. Forming the pad-1 lead
with a 1.5 mm outward joggle, 2 mm above the board, gives about **1.55 mm** clearance. A scripted check shows the formed body stays at
least 0.3 mm from every other part's outline. PR02 Cu leads are 0.78 mm in 1.2 mm holes (published / audit). **Not verified physically.**

## 4. Body dimensions against the board (published data; audit)

| Part | Published | Footprint / board | Result |
| --- | --- | --- | --- |
| WIMA MKS2 63 V 0.047 / 0.1 / 0.47 / 2.2 µF | 2.5×6.5×7.2 / 2.5×6.5×7.2 / 3.5×8.5×7.2 / 7.2×13×7.2, PCM 5 | C_Rect L7.2 W4.5 (W7.2 for 2.2 µF) | OK (part numbers corrected in rc2a) |
| KEMET C320 / C315 discs | 5.08 × 3.18 mm body, 2.54 mm pitch | 3.8 × 2.6 outline | Real bodies placed on the board: no overlap with any other body. C104 lies 0.64 mm outside the Q101 sleeve; check the TO-39 tab orientation |
| Fastron SMCC chokes | 4.0 × 9.5 mm | L9.5 D4.0 (horizontal P12.7, vertical P5.08) | OK |
| Bourns 78F chokes (L701, L702) | 2.79 × 7.11 mm, 0.51 mm leads | MICC footprint L7.0 D3.3 P10.16 | OK (smaller than the outline) |
| Amphenol 031-5431-10RFX BNC | drawing 31-5431-10RFX: body width 14.4 mm REF | footprint body 14.5 mm; jack pitch ≥ 22 mm | OK |
| Vishay PR02 (vertical) | Ø 3.9 × 10.0 mm, Cu lead 0.78 mm | DIN0414 vertical, 1.2 mm holes | OK; clamp bar needs lead forming (section 3) |
| Panasonic EEU-FR1H470 (C612) | 6.3 × 11.2 mm, 2.5 mm leads | D8 / P3.5 | Form the leads (noted in the BOM) |

## 5. Bench grounding — correction

The rc2a open-bench note said: "do not earth [the plate] to mains earth while the bench supply floats". **That is withdrawn.** The
corrected arrangement is drawn in `hardware/amc21/amc21_e4_bench_grounding.pdf`:

- The B&K 1652 output floats. Do not link either output terminal to its earth terminal.
- **Board GND, the base plate, the clamp bar, the BNC shells and the MH standoffs are one node.** As soon as an earthed instrument is
  connected, that node sits at protective-earth potential. This is expected and safe, because the supply floats, so no loop through the
  supply and no short is created.
- **Every earthed instrument ground goes to board GND only:** Tek 2465A probe grounds, VNA / SMG / 8601A / TinySA coax shields. Never clip an
  earthed ground to VM, PRE, VREG, VLOG, RNEG, or a Q101 / Q102 case or sleeve (VP). With another earthed instrument on GND, that shorts
  the rail through protective earth.
- Measure negative rails with the 34401A, whose inputs float, or with a probe **tip** on the rail and its ground clip on board GND.
- Protective earth is never defeated: no cheater plugs, no lifted earth pins. Plug all instruments into one outlet strip.
- Use DC blocks on every VNA / analyser / generator port.
- Initial commissioning is external low-voltage DC only. **Mains operation remains unauthorised.**

## 6. Stackup against the simulation parasitics — a significant finding

> **Superseded in part by rc2c (`amc21-revE4-rc2c.md` section 3):** the far-end ladder below has been replaced by a model built from the
> routed, tapped copper. Its stability conclusion stands and is stronger (22 Ω screens above 1 on both stackups; OPT now 47 Ω). The
> flatness figures are superseded.

**The board file carries no stackup definition.** The Gerber job file therefore shows KiCad's default (0.48 mm dielectrics), and the
fabricator's stackup applies. The RF simulations modelled the routed distribution tracks as series inductance only: 30 nH per half line
and 20 nH per pair feed. They included **no track capacitance**. The routed tracks are 0.6 mm wide over the In1 GND plane, about 78 mm
per half line and 83 mm per pair feed (design record section 33).

Calculation (Hammerstad microstrip; JLCPCB published prepreg εr 4.4 for 7628 and 4.1 for 3313):

| JLCPCB stackup | Outer prepreg | L′ / C′ per mm | 83 mm pair feed |
| --- | --- | --- | --- |
| JLC04161H-7628 (default) | about 0.21 mm, εr 4.4 | 0.234 nH / 0.165 pF | 19.4 nH, 13.7 pF |
| JLC04161H-3313 | about 0.10 mm, εr 4.1 | 0.139 nH / 0.277 pF | 11.6 nH, 23.0 pF |

The inductance assumed in the simulations matches the 7628 stackup. The capacitance was missing. The F.Cu GND pour beside the tracks
adds more, so these figures are a lower bound.

The OPT population was re-simulated with the tracks as six-section LC ladders (`sim/tmc/stackup_rc2b.py`, `stackup_rc2b_pp.py`;
simulation):

| Quantity | As simulated (L only) | JLC 7628 | JLC 3313 |
| --- | --- | --- | --- |
| OPT flatness 1–30 MHz, typical / slow (limits) / fast 2N3866 | 0.148 / 0.264 / 0.108 dB | **0.501 / 0.626** / 0.299 dB | **0.471 / 0.600** / 0.290 dB |
| REF flatness, typical / limits | 0.040 / 0.053 dB | 0.251 / 0.314 dB | 0.172 / 0.226 dB |
| OPT stability screen, low-tolerance corner, slow transistors, 60 °C, R115/R116 = 22 Ω | 0.964 | **1.020** (3 points above 1, 70 MHz) | 0.998 |
| Same, R115 / R116 = 0 Ω | 0.997 | 1.097 | 1.091 |
| Same, R115 / R116 = 47 Ω (existing matrix option) | 0.960 | 0.960 | 0.959 |
| OPT flatness (typical / limits) with 47 Ω stoppers | 0.156 / 0.296 | 0.577 / 0.742 | 0.581 / 0.760 |

What this means:

1. **The OPT prototype may fail the provisional 0.40 dB flatness acceptance.** Simulated flatness is 0.47–0.63 dB with typical or slow
   transistors. The peaking is at the top of the band: gain at 30 MHz rises by about 0.4 dB. REF may miss its 0.25 dB objective with
   7628.
2. **The stability margin is smaller than reported.** With 22 Ω stoppers the adverse-corner screen is about 1.0, and above 1 with
   7628. The 47 Ω option already in the stability matrix restores a screen of 0.96, at the cost of more flatness. A screen above 1 does
   not prove oscillation, and a screen below 1 does not prove stability (standing rule). The bench stability matrix decides.
3. **This is not a fabrication blocker,** and no design change is made or proposed here (owner's instruction). It is a model gap that
   the prototype will settle by measurement. The microstrip figures are calculations, the GND pour is ignored, and the ladders are lumped.
4. **Stackup recommendation:** order **JLC04161H-3313**. It gives the lower adverse-corner screen (0.998 against 1.020) and slightly
   better flatness. If 3313 is unavailable, 7628 is acceptable. Record the stackup actually used in the build log either way. This is now
   a fabrication-spec item (`amc21-revE4-pcb-fab-spec.md` M5a; `amc21-revE4-jlcpcb-config.md`).
5. **Owner decision needed before ordering:** whether to proceed knowing the 0.40 dB OPT gate may not be met as built. In this session's
   view the prototype is still the right next step: the effect is a measurable, well-localised peaking, and REF / OPT population options
   exist for bench experiments.

## 7. Checks re-run (rc2b)

| Check | Result |
| --- | --- |
| KiCad 9.0.3 ERC, all severities | 0 errors, 0 warnings |
| DRC, all severities, schematic parity | 0 violations, 0 unconnected, 0 footprint errors |
| Population check (R112 / R115 / R116 in every artifact) | PASS (`verify_pop_e4.txt`) |
| WIMA corrected part numbers in BOMs, schematic MPN fields, PCB MPN fields, shopping list | present (rc2a commit 6102c94; checked in the rc2b archive) |
| Copper, routing | unchanged since rc1 |

## 8. Final review package

Folder `hardware/amc21/review_rc2b/` (in the repository and in the rc2b archive):

| Item | File |
| --- | --- |
| Copper: top, In1, In2, bottom | `plots/plot_F_Cu.pdf`, `plot_In1_Cu.pdf`, `plot_In2_Cu.pdf`, `plot_B_Cu.pdf` (bottom views mirrored) |
| Solder mask, silkscreen | `plots/plot_F_Mask.pdf`, `plot_B_Mask.pdf`, `plot_F_Silkscreen.pdf`, `plot_B_Silkscreen.pdf` |
| Drill and mounting-hole drawings | `plots/amc21_e4-PTH-drl_map.pdf`, `amc21_e4-NPTH-drl_map.pdf`, `plots/amc21_e4_dimensioned.pdf` |
| Dimensioned assembly / placement | `plots/amc21_e4_dimensioned.pdf`, `amc21_e4_assembly_top.pdf`, `amc21_e4_assembly_bottom.pdf`, `amc21_e4_population.pdf` (vector; zoom freely); `../amc21_e4_placement_{REF,OPT}.csv` |
| Lead forming / clamp bar; bench grounding | `plots/amc21_e4_leadform_clampbar.pdf`, `plots/amc21_e4_bench_grounding.pdf` |
| Bear's old-style schematics, REF and OPT | `plots/AMC21_E4_rc2a_REF_schematic_oldstyle.pdf`, `…_OPT_…` (values unchanged in rc2b) |
| BOMs, shopping list, costs | `BOM_amc21_e4_REF.csv`, `_OPT.csv`, `_options.csv`, `SHOPPING_amc21_e4_prototype.csv`, `COST_amc21_e4_estimate.csv` |
| JLCPCB configuration sheet | `docs/amc21-revE4-jlcpcb-config.md` |
| **Review-only Gerber, Excellon, IPC-D-356** | `gerbers_REVIEW_ONLY_NOT_RELEASED/` with `README_NOT_RELEASED.txt`; also zipped separately as `amc21-revE4-rc2b-gerbers-REVIEW_ONLY_NOT_RELEASED.zip` |

## 9. Purchasing preparation

`SHOPPING_amc21_e4_prototype.csv` is generated from the design source. Every item is on exactly one line, with an estimated unit and line
price, so nothing is double-counted. The fitted transistors are in A only; the extra stock is in B only.

| Category | Contents | Estimate (USD) |
| --- | --- | --- |
| A | Complete eight-output OPT board: all OPT parts (2 × 2N5160 + 9 × 2N3866 fitted), dummy loads, stability-matrix values, 3 sleeves, T1 materials, insulators, bar / bracket stock | about 321 |
| B | Transistor characterisation and replacement: 4 × 2N5160, 6 × 2N3866 | about 98 |
| C | Optional REF comparison board (full REF population, its own 2 + 9 transistors, sleeves, stock) | about 283 |
| D | Mandatory bench accessories: floating 0–40 V ≥ 1.5 A supply, DC blocks, terminations, 100 Ω load, thermocouple reader, RG-58 stubs, base plate and standoffs | about 327 |
| E | Deferred / optional: LF generator, **calibrated noise source (NF validation deferred)**, optional circuit options, alternative T1 cores | about 317 |
| PCB | JLCPCB, 5 bare boards (estimate; get a quote) | about 120 + shipping |

**Estimated total for construction (PCBs + A + B + D): about US$866**, excluding shipping, tax and duty. Adding REF brings it to about
$1,150; adding everything in E brings it to about $1,470. The total for transistor purchasing is 6 × 2N5160 and 15 × 2N3866 for OPT, or
8 and 24 with REF. The two characterisation 2N5160s and the B spares serve both boards.

## 10. Readiness report

**Completed (paper, simulation, audit):**
- rc2a population everywhere; ERC, DRC, parity and population checks.
- Overload and Monte Carlo (rc2a).
- Sleeve heatsink selection and thermal update.
- Lead-forming / clamp-bar drawing.
- Body-dimension audit; grounding correction and diagram.
- Stackup review.
- Review package with NOT RELEASED Gerbers.
- JLCPCB configuration sheet; categorised shopping list and costs.

**Requires owner inspection or decision:**
- **The section 6 finding:** proceed knowing the OPT 0.40 dB gate may not be met as built; choose the stackup (3313 recommended).
- Human review of the copper plots, Gerbers (in a viewer) and drill maps.
- The JLCPCB DFM report, when a quotation is requested.
- Q101–Q103 seating height (≥ 3.5 mm) and TP7 clearance.
- Thermal plan for REF and for any enclosure.

**Fabrication blockers:** none found in the PCB data. Ordering still waits for the owner's authorisation and the stackup choice.

**Construction and commissioning risks:**
- OPT flatness may exceed 0.40 dB (section 6).
- The stability margin is near 1 at the adverse corner with 22 Ω stoppers; the 47 Ω step is available.
- REF driver and enclosure thermal results exceed the 100 °C target in calculation.
- Genuine 2N5160 supply, and part-to-part variation (the flatness Monte Carlo is sensitive to the 2N5160 model).
- T1 is not yet wound.
- Sleeve fit on the real cans; dry-fits (C612, disc bodies, clamp bar).
- The bench supply limit until the D supply is available.

**Branch / commit / archive:** `amc21-revE4` @ `3bd984e`, `amc21-revE4-prototype-rc2b.zip` (SHA-256 in section 11).

## 11. Baseline, commit and archive

- **Branch:** `amc21-revE4`. Earlier baselines (rc1, rc2, rc2a archives) are untouched. The modular branch `amc21-revE4-M` is unchanged.
- **Archive:** `amc21-revE4-prototype-rc2b.zip`, a new name. The rc2a archive was not overwritten. rc2b differs from rc2a in content: it
  has the corrected WIMA part numbers, the rc2b documents and the review package.
- **Archive source commit:** `3bd984ecd91489f6c821c86b51df0621affd38c3`. The archive holds 323 files, each with its SHA-256 in
  `MANIFEST.txt`.
- **`amc21-revE4-prototype-rc2b.zip` SHA-256:** `8883028ffceb7b02c98c92c395409710264748a5e2ae6be5532e63ed8d78f0a7`
- **`amc21-revE4-rc2b-gerbers-REVIEW_ONLY_NOT_RELEASED.zip` SHA-256:** `997f6f8c946d324844ab149129daaaafc6d5b01483669ef5fb276250b25ad5d3`.
  This is the review-only Gerber, Excellon and IPC-D-356 set plus its README. It is NOT RELEASED.
- Both archives are kept beside the earlier ones and are not stored in the repository.
