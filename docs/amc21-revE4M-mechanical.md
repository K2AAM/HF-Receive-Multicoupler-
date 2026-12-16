# AMC-21M (E.4-M) — 2U and 3U mechanical concepts compared

> **2026-12-16 (10:41 brief):** 3U is the primary design and the 2U concept is retained for historical comparison only. The enclosure / card-cage selection for manufacturability (commercial subrack, Hammond, surplus, outsourced) is in `amc21-revE4M-enclosure.md`, which supersedes the Hammond-based enclosure assumption below.

Branch `amc21-revE4-M`. **Concept only.** Enclosure dimensions for the Hammond RM2U1913VBK are from the Hammond listing used in
revision 1. The RM3U1913 (3U) size is **to be confirmed from the Hammond drawing** before any machining drawing is made. Thermal figures
are arithmetic from `sim/tmc/thermal_e4m.py` and `sim/tmc/tip127_sink_e4m.py`, using the E.4 heat-transfer coefficient. They are not
measured. Drawings: `hardware/amc21m/amc21m_panels_concept.pdf` (2U front, 2U rear, 3U front, 3U rear).

## 1. Comparison

| | **2U** | **3U** |
| --- | --- | --- |
| Front panel | 482.6 × 88.1 mm | 482.6 × 132.5 mm |
| Enclosure body (candidate) | Hammond RM2U1913VBK, 88.9 × 421.6 × 330.2 mm, vented | Hammond RM3U1913VBK (vented) or SBK, 3U × 421.6 × 330.2 mm, **to confirm** |
| Card size | 70 × 160 mm (non-standard height; guides cut to length) | **100 × 160 mm standard Eurocard**: standard guides, extractors, blank cards |
| Internal height above a card for heatsinks | about 12–15 mm | about 25 mm |
| Insertion / removal clearance | Rear plate 2 × M2.5; finger access only (no room for a handle) | Rear plate 2 × M2.5 plus a pull handle on each plate |
| Transformer mounting | 56 VA toroid (about 80 × 40 mm) lying flat in the PSU zone. Fits, with little air above it | Lying flat with room for a thermal cut-out and an insulating cover |
| PSU segregation | Earthed partition at the side of the 128 mm PSU zone; mains wiring routed along the side wall | As 2U, with a full-height partition and a hinged / screwed cover over the mains side |
| Q601 / U601 heatsinking | External finned sink on the rear panel (PSU zone), 2U height limits it to about 70 mm | External sink up to about 115 mm tall: 1.0 K/W class achievable |
| DA-02 heatsinks | Two-can clamp block per card (≤ 15 mm tall) | Clamp block with fins (≤ 25 mm), clear of the neighbouring card |
| Ventilation | Vented top / bottom; 1U gap above and below required in the rack | Same vents; more internal chimney height. The 1U gap is still recommended |
| Internal air rise, REF, 40 °C room, shaded (arithmetic) | 64 °C internal air | 56 °C internal air |
| 2N3866 junction, REF, clamp block, shaded | 102 °C | 94 °C |
| Relay ambient vs the EC2 coil limit (E.4 section 35.2: 62.7 °C with D611 14 V under a U602 short) | Shaded REF exceeds it (64 °C): the 1U rack gap is mandatory | Inside it (56 °C) |
| Connector alignment | Card guides + DIN lead-in. BP-01 located by two dowels to the side walls | Same |
| Rear-panel machining | One panel: IEC inlet, PE stud, heatsink mounting, 9 × 6 HP card apertures. Narrow web (≈ 4 mm) above and below the apertures | Same pattern, with a 20 mm web above and below. Stiffer; easier to engrave the warning text |
| Cost difference (estimate) | — | Enclosure about US$40–80 more (Hammond 3U vs 2U list difference, to confirm). Standard Eurocard hardware is cheaper than custom-cut guides |
| Servicing | Cards out from the rear. BP-01 / PA-01 and PSU-01 with the top cover off | Same, plus handles; more finger room in the PSU zone |
| Expansion | 2 spare slots (12 outputs mechanically) | 2 spare slots. Taller cards would allow a 3-pair card in a future study (not designed) |
| Rack space | 2U + 1U gaps above / below | 3U + 1U gaps |

## 2. Recommendation: 3U

3U is chosen on engineering merit, not on its resemblance to the AMC-21B. It gives:
- standard 100 × 160 mm Eurocard hardware (guides, extractors, blanks);
- the only case where the shaded-REF relay ambient stays inside the EC2 coil limit;
- 8 K lower 2N3866 junctions;
- a 1.0 K/W class external Q601 sink;
- a stiffer, machinable rear frame;
- proper extraction handles.

2U remains feasible. It is less tolerant of rack placement, and it needs non-standard card guides.

## 3. Regulator heatsinking (Q601 TIP127 below the E.4 worst case of 138 °C)

`sim/tmc/tip127_sink_e4m.py` (arithmetic, onsemi TIP120/D Rev. 10 SOA with conservative derating, as in E.4 section 35). Worst case:
sustained regulated-output short at 40 °C room temperature.

| Arrangement | Q601 peak Tj, short | Q601 Tj, normal REF worst mains | In SOA |
| --- | --- | --- | --- |
| E.4: shared side wall, 0.6 K/W pads (this simplified model) | 136 °C (E.4 box model 138 °C) | 93 °C | yes |
| Shared internal sink, 2U | 141 °C | 100 °C | yes |
| Separate internal sinks, 2.5 K/W each | 119 °C | 104 °C | yes |
| **Q601 on its own external rear sink, 1.5 K/W; U601 on the internal wall** | **100 °C** | **77 °C** | yes |
| Same, insulator 1.0 K/W instead of 0.3 K/W (sensitivity) | 104 °C | 84 °C | yes |
| Same, sink 2.5 K/W and insulator 1.0 K/W (2U-sized sink, sensitivity) | 113 °C | 94 °C | yes |
| 3U: Q601 and U601 on separate external sinks, 1.0 K/W each | 96 °C | 72 °C | yes |

**Why separation works:** U601 cycles in thermal shutdown during a short. On a shared sink, its 18–21 W heats Q601's sink. On separate
sinks, Q601 sees only its own 8 W average.

**Chosen:** Q601 on its own external finned sink, sink-to-air ≤ 1.5 K/W (3U: ≤ 1.0 K/W), mica or polyimide insulator with grease and
shoulder bush. The insulator is required because the Q601 tab is at RNF, a negative rail potential.

Normal-running sink temperature is about 55 °C at a 40 °C room. A "HOT SURFACE" legend sits beside the sink, and the accessible-surface
temperature must be checked against the applicable standard by measurement (`amc21-revE4M-safety.md`).

**The sink part is not yet chosen:** any extrusion meeting the K/W figure at the available height, from the maker's data.
