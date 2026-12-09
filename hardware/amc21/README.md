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

KiCad 7 has no command-line ERC; run Inspect > Electrical Rules Checker once in the GUI.

## Single 8-port board (current direction; first-pass layout, not yet ready to order)

Decided 2026-12-08: one board for eight receivers instead of a front end plus cards, in a 3D-printed case with a metal rear panel.

| File | What it is |
| --- | --- |
| `design_single.py` | Parts and nets: the front-end table with the card links removed, plus eight ports |
| `amc21_single.kicad_sch`, `.pdf`, `.net` | Schematic, 200 parts (173 to fit, 16 push-pull option parts, the rest test points and mounting holes) |
| `amc21_single.kicad_pcb` | Board, 212 x 132 mm, 2 layers |
| `place_single.py`, `port_template.json` | Placement, pre-routed rails, and the copper template every port is laid from |
| `img/amc21_single_front.png`, `_back.png` | Copper views |
| `BOM_amc21_single.csv` | Bill of materials |

**Layout.** Front-end circuit top left (as on the separate front-end board), 13.8 V input and regulator top right,
eight port strips at 25 mm pitch along the bottom with their coax pads on the bottom edge.
Bus A (ports 1-4) and bus B (ports 5-8) are straight rails fed at the board centre through R10 and R11.
All eight ports are laid from one copper template, so their own nets are identical (bus-to-base 13.2 mm, emitter node 12.0 mm).
Longest RF traces: IN 55 mm, SW1-to-SW2 link 59 mm, low-pass feed 55 mm.

**Checks.** 0 unrouted connections; 0 DRC violations other than `lib_footprint_issues`; all 419 pads on the net the
schematic says; schematic matches the simulation (166 elements); no signal vias; 17 mm of bottom-layer routing in total.

**Known loose ends.** The top-right quarter of the board is nearly empty: spreading the front end across the full
width would cut the height by roughly 20 mm. The ground pour beside port 4 is broken up by the VREF feed that runs
down between ports 4 and 5. The autorouter is not deterministic; `route.sh single` was run three times and the
shortest front-end routing kept.

## Front end plus cards (earlier variant, kept for reference)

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
