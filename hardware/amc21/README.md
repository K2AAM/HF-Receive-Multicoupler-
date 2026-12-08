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

## Boards (first-pass layout, for review; not yet ready to order)

| File | What it is |
| --- | --- |
| `amc21_frontend.kicad_pcb` | Front-end board, 125 x 76 mm, 2 layers |
| `amc21_card.kicad_pcb` | 4-port output card, 112 x 62 mm, 2 layers |
| `img/*_front.png`, `img/*_back.png` | Copper views |
| `place_fe.py`, `place_card.py` | Placement (and the pre-routed rails on the card) |
| `route.sh`, `layout.py`, `stitch.py`, `silk_fix.py`, `ses_import.py` | Build, autoroute (Freerouting 1.9.0, two passes), pours, stitching, silkscreen, DRC |
| `*.drc.rpt`, `check_pcb.txt` | KiCad DRC reports and the board-against-schematic check |

Run `./route.sh card` or `./route.sh fe` (needs KiCad 7 python, Java, xvfb-run and `FREEROUTING=/path/to/freerouting-1.9.0.jar`).
Freerouting is not deterministic; re-run the checks after any re-route.

**Card.** Four identical port strips at 25 mm pitch. The bus, VCC and VREF rails are straight, pre-routed and
locked, so every port has the same trace lengths (bus-to-base 13 mm including the stopper, emitter node 12 mm).

**Front end.** Each switched filter is folded beside its switch; low-pass along the top; T1 on the right;
followers along the bottom. Longest RF traces: IN 52 mm, low-pass feed (FB) 54 mm, SW1-to-SW2 link (FA) 33 mm,
part of it on the bottom layer.

**Checks.** Both boards: 0 unrouted connections, 0 DRC violations other than `lib_footprint_issues`
(the headless run has no footprint library table to compare against), every pad on the net the schematic says,
no signal vias. All routing is on the top layer except short pad-to-pad links (15 mm on the card, 49 mm on the front end).

## Before ordering boards

- Check every footprint against the real part: film capacitors, T50 toroids (vertical), T1 pads, switches,
  coax pads, SOT-89 pads. Several were chosen before the parts were.
- Decide the enclosure, then move mounting holes and connectors to suit; neither board has been fitted to one.
- Run KiCad's own ERC and DRC once in the GUI. Gerbers have not been generated yet.
- Front end: consider shortening the SW1-to-SW2 link and the low-pass feed, and whether the filter toroids need more spacing.
