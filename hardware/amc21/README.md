# KiCad schematics: AMC-21-architecture multicoupler

Design definition: [`docs/amc21-design.md`](../../docs/amc21-design.md). Simulation: `sim/amc21/`.

| File | What it is |
| --- | --- |
| `amc21_signal_path.png` / `.svg` | Readable signal-path schematic for review (one output port shown) |
| `amc21_frontend.kicad_sch`, `.pdf`, `.net` | Front-end board schematic (KiCad 7), 72 parts |
| `amc21_card.kicad_sch`, `.pdf`, `.net` | 4-port output card schematic (KiCad 7), 78 parts |
| `design_fe.py`, `design_card.py` | Source of truth: parts, values, footprints, pin-to-net maps |
| `check.txt` | Result of `check.py` |
| `BOM_amc21_frontend.csv`, `BOM_amc21_card.csv`, `BOM_order_8port.csv` | Bills of materials (`make_bom.py`); the order list is for one front end and two cards |

The KiCad schematics are label-connected blocks generated from the design tables, as on the Build A
board. They are the electrical source for layout; use the signal-path drawing to read the circuit.

## Regenerate

    python3 make_sch.py design_fe && python3 make_sch.py design_card
    kicad-cli sch export netlist -o amc21_frontend.net amc21_frontend.kicad_sch   # same for amc21_card
    kicad-cli sch export pdf -o amc21_frontend.pdf amc21_frontend.kicad_sch
    python3 check.py      # imports sim/amc21/mc2.py to build the simulation netlist
    python3 draw.py       # needs schemdraw and cairosvg

## Checks (`check.py`)

1. Rules: duplicate references, missing footprints, single-pin nets, undriven power pins, and every pin
   in the exported netlist on the net the design table says.
2. Against the simulation: each part that has a simulation element is matched to it, connection by
   connection (transistor and diode polarity included) and by value. Filters are checked with both
   switches in. Verified to catch a swapped transistor pin, a reversed diode, a wrong value and a miswired inductor.

KiCad 7 has no command-line ERC, so **KiCad's ERC has not been run on any revision here**; run Inspect > Electrical Rules Checker once in the GUI (or `kicad-cli sch erc` in KiCad 8 or later) before ordering.

## Single 8-port board, revision E.3 (current)

**Start here: [`docs/amc21-revE3.md`](../../docs/amc21-revE3.md)** (transistor selection, the stability analysis, what changed from E.2, overload limits, verification status, risks, readiness), [`docs/amc21-revE3-commissioning.md`](../../docs/amc21-revE3-commissioning.md) (staged build and tests, with the RF stability procedure in stage 4) and [`docs/amc21-revE3-operating.md`](../../docs/amc21-revE3-operating.md) (use, jumpers, mute sequencing, limits). Gerbers: `fab/amc21_single_revE3_gerbers.zip`. Costed BOMs: `order/`.

All ten followers are Nexperia PXT2222A (schematic symbol `Q_NPN_ECB`: **pin 1 emitter, 2 collector, 3 base**, the reverse of the BFQ19S that E.2 used). R4 is 68 ohm, R4, R5 and R6 stand on end, C7 is 27 pF in series with the new R56 (22 ohm), and the driver area and the port template were laid out again; `port_template_revE2.json` is the E.2 template, kept. `./release.sh E3` regenerates the schematic PDF, netlist, `check.txt`, `mutation_report_revE3.txt`, `relay_report_revE3.md`, `check_pcb.txt`, the DRC report, `tracelen_revE3.json` (`tracelen_e3.py`), the BOMs, order files, drawings, fabrication files and images. Simulation and stability analysis: `sim/amc21/reve3.py` and `sim/amc21/make_doc_e3.py`.

### Revision E.2 (superseded by E.3, kept for reference)

**Start here: [`docs/amc21-revE2.md`](../../docs/amc21-revE2.md)** (what changed from E.1, stress analysis, limits, relay verification, risks, readiness), [`docs/amc21-revE2-commissioning.md`](../../docs/amc21-revE2-commissioning.md) (staged build and tests) and [`docs/amc21-revE2-operating.md`](../../docs/amc21-revE2-operating.md) (use, jumpers, mute sequencing, limits). Gerbers: `fab/amc21_single_revE2_gerbers.zip`. Costed BOMs: `order/`.

After routing (`./best_of.sh 3`), `./release.sh E2` regenerates the schematic PDF, netlist, `check.txt`, `mutation_report_revE2.txt`, `relay_report_revE2.md`, `check_pcb.txt`, the DRC report, `tracelen_revE2.json`, the BOMs, order files, drawings, fabrication files and images, so that everything in the tree belongs to one revision. New helper scripts in E.2: `mutate.py` (does the checker catch wiring mistakes), `tracelen.py` (along-the-track lengths round Q1 and Q2), `crop.py` (board detail images), `fab_out.py` (Gerbers, drill, position file, images), `release.sh`.

### Revision E.1 (superseded by E.2, kept for reference)

**[`docs/amc21-revE1.md`](../../docs/amc21-revE1.md)** (what changed, analyses, simulation results, risks, readiness) and [`docs/amc21-revE1-commissioning.md`](../../docs/amc21-revE1-commissioning.md) (staged build, tests, troubleshooting). Gerbers: `fab/amc21_single_revE1_gerbers.zip`. Costed BOMs: `order/`. The paragraph below is the revision E note, kept for history.

**Start with the build document: [`docs/amc21-build.md`](../../docs/amc21-build.md).** Revision E adds the overload trip and LED, the mute input and the power-off bypass to OUT 1: [`docs/amc21-revE.md`](../../docs/amc21-revE.md). Gerbers: `fab/amc21_single_revE_gerbers.zip`.

Supply, test points and what changed: [`docs/amc21-revD.md`](../../docs/amc21-revD.md). Enclosure, panel and bring-up order: [`docs/amc21-revC1.md`](../../docs/amc21-revC1.md). Input chain and simulation: [`docs/amc21-revC.md`](../../docs/amc21-revC.md).

Input is now 15 V DC (14.5 to 18 V under load) from a linear wall supply. Order the board in 2 oz copper.

| File | What it is |
| --- | --- |
| `design_single.py` | Parts and nets (source of truth), plus the off-board panel and enclosure parts |
| `amc21_single.kicad_sch`, `.pdf`, `.net` | Schematic, 322 parts in revision E.3 (16 push-pull option parts and the mounting holes are not fitted) |
| `amc21_single.kicad_pcb` | Board, 212 x 141.6 mm, 2 layers |
| `place_single.py`, `port_template.json` | Placement, pre-routed rails and links, and the copper template every port is laid from |
| `img/amc21_single_front.png`, `_back.png` | Copper views |
| `amc21_signal_path.png` | Readable signal-path schematic |
| `mech.py` | The one set of mechanical dimensions, with its own margin checks |
| `panel/panel_wiring.png`, `front_panel.png`, `chassis_drilling.png` (and `.pdf`), `mechanical_dimensions.md` | Panel wiring, front panel, chassis and connector-plate drilling, dimension list (`make_panel.py`, from `mech.py`) |
| `BOM_amc21_single.csv`, `BOM_amc21_panel_enclosure.csv` | Bills of materials |
| `routing_summary.txt`, `check.txt`, `check_pcb.txt`, `amc21_single.drc.rpt` | Check results |

Regenerate everything for this board:

    python3 make_sch.py design_single
    kicad-cli sch export netlist -o amc21_single.net amc21_single.kicad_sch
    kicad-cli sch export pdf -o amc21_single.pdf amc21_single.kicad_sch
    python3 check.py > check.txt
    ./best_of.sh 3                      # route three times, keep the best (needs Freerouting, Java, xvfb-run)
    /usr/bin/python3 check_pcb.py > check_pcb.txt
    /usr/bin/python3 score.py > routing_summary.txt
    python3 make_bom.py && python3 draw.py && python3 make_panel.py

J7 is a keyed 2x5 header in revision C and is not compatible with the revision B six-pin harness.

## Front end plus cards (earlier variant, frozen)

Not updated since commit 5788535 and no longer covered by `check.py` / `check_pcb.py`.

| File | What it is |
| --- | --- |
| `amc21_frontend.kicad_pcb` | Front-end board, 125 x 76 mm |
| `amc21_card.kicad_pcb` | 4-port output card, 112 x 62 mm |
| `place_fe.py`, `place_card.py` | Placements; the single board reuses both |

## Tools

`route.sh fe|card|single` builds, autoroutes (Freerouting 1.9.0, two passes), pours, stitches, tidies silkscreen and runs DRC.
Needs KiCad 7 python, Java, xvfb-run and `FREEROUTING=/path/to/freerouting-1.9.0.jar`.
`check_pcb.py` compares every board with its schematic netlist; `check.py` compares every schematic with the simulation.

## Before ordering boards

- Check every footprint against the real part: film capacitors, T50 toroids (vertical), T1 pads, switches,
  coax pads, SOT-89 pads. Several were chosen before the parts were.
- Design the printed case and metal rear panel around the board, then confirm mounting-hole positions.
- Run KiCad's own ERC and DRC once in the GUI. Gerbers have not been generated yet.
- Consider shortening the SW1-to-SW2 link and the low-pass feed, and whether the filter toroids need more spacing.
