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

## Before layout

- Footprints are provisional. T1's footprint does not exist yet.
- Candidate capacitor and LED part numbers in the BOM still need a stock check.
- Run KiCad's own ERC once in the GUI.
