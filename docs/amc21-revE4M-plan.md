# AMC-21 E.4-M (modular) — branch record and work plan

## 1. Baseline this branch starts from

| Item | Value |
| --- | --- |
| Monolithic E.4 baseline commit | `26fa8aa19ef99e9665ac5d0c19c400613cd8d153` |
| Branch holding it unchanged | `amc21-revE4` (also the tip of `amc21-arch` at this point) |
| Annotated tag | `amc21-revE4-design-baseline` → commit `26fa8aa` (tag object `aad355f`), exists **locally only**. Investigated 2026-12-16: the remote has no tags; `git push` of the tag ref returns HTTP 403 from the build environment's GitHub proxy, and creating it through the GitHub API (`POST /git/tags`) is refused by the same proxy ("Write access to this GitHub API path is not permitted through this proxy", HTTP 403), although the repository permissions themselves include push. Branch pushes work. Not bypassed; **left pending for the owner** (e.g. `git tag -a amc21-revE4-design-baseline 26fa8aa` then `git push origin amc21-revE4-design-baseline`, or a GitHub release on that commit) |
| Release candidate archive | `amc21-revE4-prototype-rc1.zip` (MANIFEST.txt inside records the commit and SHA-256 of every file) |
| This branch | `amc21-revE4-M`, created from the same commit |

The tag is named *design-baseline* rather than *prototype-baseline* because at tag time one engineering check was open: the TIP127 SOA graph had not
been read (closed afterwards in `5dfbdac`). The monolithic design stays buildable and reproducible from `amc21-revE4`; nothing on this branch changes it.

Physical validation still required for E.4 (needs hardware): transformer regulation; DC bias; the R112 stability matrix; noise figure;
IIP2 / IIP3; isolation; S11 / S22; overload thresholds; crowbar and fuse coordination; EC2 coil heating at 15.5 V; thermal with the lid on;
mechanical fit. Open before an E.4 prototype: T1 winding and measurement, 2N5160 and EC2-12NU sourcing, the owner's review of
the copper. Fabrication is not authorised.

## 2. E.4-M scope (owner's brief, 2026-12-16)

Modules PSU-01, FE-01, PA-01, DA-02 (dual 2N3866 output module, ×4), BP-01 (12 Ω split distribution backplane), CTRL-01, FP-01, in a 19-inch
rack enclosure (2U if the parts and thermal budget allow, else 3U), with an AMC-21B-style front panel, a four-position rotary filter selector
driving the existing relays through DC logic, a module test fixture, and RF / thermal revalidation of the interconnect parasitics. The
TMC AMC-21C circuit stays authoritative; E.4 simulation results are **not** assumed to carry over.

## 3. Order of work

1. Interfaces first: module list, card-edge connector selection (keyed, with ground pins either side of each RF pin), pinouts, the
   backplane netlist. Connector parasitics into the circuit model before anything is laid out.
2. Rotary selector logic and truth table (two-pole four-position, break-before-make, defined states at power-up and between positions).
3. Mechanical envelope: module card size, heatsinks (module-mounted TMC style vs shared bar), transformer, 2U / 3U decision from the
   thermal budget.
4. RF revalidation with connector and backplane models: return loss, isolation, VHF / UHF stability, 2 / 4 / 8 outputs.
5. Module schematics and PCBs, each with its own ERC / DRC; test fixture.
6. Panels, chassis and module drawings; BOMs REF / OPT; sourcing; cost comparison with E.4; commissioning procedure.

## 4. Later E.4 commits

| Commit | Branch | Relationship |
| --- | --- | --- |
| `5dfbdac` | `amc21-revE4` | Follows the baseline `26fa8aa`: TIP127 SOA and EC2 coil checks closed from the maker data sheets; D611 15 V → 14 V; R609 / Q603 decided not fitted (design record section 35) |
| `6ad40f8` | `amc21-revE4-M` | Cherry-pick of `5dfbdac` (the same safety corrections, transferred to the modular branch) |

The tag `amc21-revE4-design-baseline` stays **pending for the owner** (owner's instruction of 2026-12-16 09:29: no further time on it).

## 4a. Milestones on this branch

| Milestone | Status (2026-12-16) | Where |
| --- | --- | --- |
| M1 Interface revision 2: connector three-way comparison with exact parts and prices, interconnect model v2 (card grounds, mutual coupling, supply pins, backplane geometry, tolerances, relays in all outputs, screen to 2 GHz, kick test) | **Done (simulation / analysis)** | `amc21-revE4M-interface.md`, `amc21-revE4M-connectors.md`, `sim/tmc/mod2_e4m.py`, `ground_study_e4m.py` |
| Key finding: PA-01 card-ground inductance drives the no-FE screen above 1 at about 80 MHz for the slow 2N3866 corner with every connector family; the revision-1 figure 0.980 is withdrawn as optimistic. PA-01 moves onto BP-01 (screen OPT 0.989 / REF 0.947, flatness 0.10 dB, type 2C) | Done (simulation) | interface section 3.3 |
| M2 Mechanical: 2U and 3U concepts compared, 3U recommended; Q601 on its own external heatsink (sustained-short Tj 138 → about 100 °C, arithmetic) | Done (concept / arithmetic) | `amc21-revE4M-mechanical.md`, `sim/tmc/tip127_sink_e4m.py` |
| M3 Front and rear panel drawings, 2U and 3U, revised ID plate (exact owner text), TMC acknowledgement moved to the rear | Done (concept drawings) | `hardware/amc21m/amc21m_panels_concept.pdf` |
| M4 Selector: Grayhill 71B30-01-2-04N, transitions analysed with the K703 / K704 Form C topology, EC2 timing and flyback diodes; momentary RF open during every relay transfer stated | Done (analysis; timing to measure) | `amc21-revE4M-selector.md` |
| M5 Mains safety and fault-energy review | Done (analysis; tests listed, not authorised) | `amc21-revE4M-safety.md` |
| M6 Connector / backplane VNA characterisation fixture and module test fixtures with derived impedances (DA source 15.9 Ω, not 12 Ω) | Done (design description) | `amc21-revE4M-fixtures.md`, `sim/tmc/fixture_z_e4m.py` |
| Supplemental: bench procedures for the owner's equipment, B&K 1652 limits, transformer-splitter comparison (not adopted: no demonstrated advantage) | Done (procedures / analysis) | `amc21-revE4M-bench-procedures.md` |
| M2b Enclosure / card-cage selection for manufacturability (europacPRO concept A recommended; Hammond, surplus, ratiopacPRO, Protocase compared), preliminary 3D assembly STEP and custom-part DXF/STEP/PDF | **Done (concept; EST dimensions to verify before outlines are frozen)** | `amc21-revE4M-enclosure.md`, `hardware/amc21m/mech/` |
| M7 Module schematics (FE-01, DA-02, CTRL-01, PSU-01), BP-01 schematic including PA-01; ERC per sheet | **DA-02 stage 1 done (ERC 0 / 0); others not started** | `amc21-revE4M-da02.md`, `hardware/amc21m/da02/` |
| M8 BP-01 and module PCB layouts; DRC per PCB; RF layout review | Not started | — |
| M9 REF / OPT BOMs per module, complete instrument cost, spare DA-02 cost, comparison with E.4 | Not started (connector cost only, in `amc21-revE4M-connectors.md`) | — |
| M10 2- and 4-output modular simulation; full-system evaluation with the as-laid-out geometry | **2 / 4 / 8 outputs done at 6 HP and at the accepted 8 HP + 47 Ω configuration; tolerance Monte Carlo done (simulation)**; as-laid-out evaluation waits for layouts | `amc21-revE4M-stability.md` sections 2 and 4 |
| M11 E.4-M commissioning procedure and readiness assessment | Not started | — |

| Stability campaign, damping options (47 Ω push-pull stoppers), 8 HP accepted (owner 12:40) with tolerance analysis | Done (simulation). OPT flatness objective not supported at limit transistors: owner decision | `amc21-revE4M-stability.md` |
| Connector coupon CPN-01: three boards, DRC, SV4401A resolution analysis, review-only package | Done (NOT RELEASED, not ordered) | `amc21-revE4M-coupon.md`, `hardware/amc21m/coupon/` |
| Mechanical cost reduction, two BOMs, TO-39 verification, transformer coupling, drilling templates A4 + Letter | Done (concept / arithmetic) | `amc21-revE4M-mech-costdown.md` |
| E.4 push-pull stopper comparison (E.4 not modified); E.4 R112 BOM discrepancy found | Done (simulation / review) | `amc21-revE4M-e4-pp-stoppers.md` |
| **Temporary development hold** (owner, 12:40: build and validate E.4 first; accepted 14:48 with OPT 0.40 dB provisional acceptance and XT-REF on CPN-01 before release) | **In force** | `amc21-revE4M-open-issues-hold.md` |

## 5. E.4-M documents

- `amc21-revE4M-interface.md` (revision 2) — assemblies, connector comparison and choice, pin allocation, interconnect model v2 and its
  results, the PA-01-on-BP-01 decision, interchangeable DA-02 bypass scheme, backplane rules, open items.
- `amc21-revE4M-connectors.md` — exact connector parts, mates, coding, per-instrument cost for type 2C, type M and the SMP hybrid.
- `amc21-revE4M-mechanical.md` — 2U vs 3U comparison, 3U recommendation, regulator heatsinking.
- `amc21-revE4M-safety.md` — mains safety and fault-energy review, tests required before mains operation.
- `amc21-revE4M-fixtures.md` — connector / backplane characterisation fixture, DA-02 / BP-01 / FE-01 / CTRL-01 module fixtures.
- `amc21-revE4M-selector.md` (revision 2) — FILTER rotary: exact Grayhill part, transitions with the relay topology.
- `amc21-revE4M-bench-procedures.md` — two-tone IIP2 / IIP3, residual IM, generator isolation, gain / compression / isolation, module
  characterisation, B&K 1652 consequences, transformer-splitter comparison.
- `amc21-revE4M-stability.md` — stability campaign, damping, accepted 8 HP configuration, tolerance Monte Carlo.
- `amc21-revE4M-enclosure.md`, `amc21-revE4M-mech-costdown.md` — card cage selection; cost reduction, BOMs, thermal, coupling.
- `amc21-revE4M-coupon.md` — CPN-01 connector characterisation coupon.
- `amc21-revE4M-da02.md` — DA-02 schematic stage 1.
- `amc21-revE4M-e4-pp-stoppers.md` — stoppers for the monolithic E.4 (comparison only) and the R112 discrepancy.
- `amc21-revE4M-open-issues-hold.md` — open issues and the development hold.
- `hardware/amc21m/amc21m_panels_concept.pdf` — 2U and 3U front and rear panel concept drawings (revision 2). The AMC-21B photograph was
  used only as a style reference and is not stored in the repository.
