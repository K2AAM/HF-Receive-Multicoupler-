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

## Single 8-port board, revision B (current; first-pass layout, not yet ready to order)

One board for eight receivers, for a 3D-printed case with metal panels at the connector edges.

| File | What it is |
| --- | --- |
| `design_single.py` | Parts and nets (source of truth) |
| `amc21_single.kicad_sch`, `.pdf`, `.net` | Schematic, 228 parts: 201 to fit, 16 push-pull option parts, the rest test points, fence pads and mounting holes |
| `amc21_single.kicad_pcb` | Board, 212 x 141.6 mm, 2 layers |
| `place_single.py`, `port_template.json` | Placement, pre-routed rails, and the copper template every port is laid from |
| `img/amc21_single_front.png`, `_back.png` | Copper views |
| `amc21_signal_path.png` | Readable signal-path schematic |
| `BOM_amc21_single.csv` | Bill of materials |
| `routing_summary.txt`, `check.txt`, `check_pcb.txt`, `amc21_single.drc.rpt` | Check results |

**What revision B added (2026-12-08)**

- Board-mounted BNCs (Amphenol 031-5431-10RFX): eight outputs along the rear edge at 25 mm pitch, ANT A and ANT B on the left edge.
- A/B antenna select relay K1; its second pole loads the unused antenna with 51 ohm. A gas tube at each jack.
- Relay-switched 10 dB input pad (K2), AM band-stop (K3) and 2 MHz high-pass (K4). Relays released = antenna A, pad out, filters out.
  Panel toggles only ground the coil lines on header J7 (GND, ANT, ATT, BS, HP, LED); no RF goes to the panel.
- Supply input: board-mounted 2.1 mm jack, polyfuse, Schottky, TVS, 100 uH in each leg, then the LM2940. Relay coils run from the unregulated side.
- T1 footprint with a 24 x 28 mm clear area for a larger or stacked core, all four wire pads in one row outside the core area.
- Filter toroids spaced about 20 mm apart, each filter folded below its relay; pads for two optional solder-in shield fences (FN1, FN2).
- 10 k bleed resistor on every output. Second collector bypass (C24) at Q2. R2 now biases Q1 from the decoupled collector rail.

**Layout.** Signal runs along the top from the left-edge inputs to T1, then the two followers run back down to the board centre,
where R10 and R11 feed bus A (ports 1-4) and bus B (ports 5-8). All eight ports are laid from one copper template and are identical.
RF trace lengths are in `routing_summary.txt`; the K2-to-K3 link (21 mm) is on the bottom layer.

**Checks.** 0 unrouted connections; 0 DRC violations other than library-compare notices (`lib_footprint_*`); every pad on the net the
schematic says; schematic matches the simulation (166 elements, attenuator out and both filters in); no signal vias.
The simulation was re-run after the R2 change: gain, isolation and intercepts are unchanged.

**Known loose ends.** The area right of T1 is still empty. The ground pour beside port 4 is broken up by the VREF feed between ports 4 and 5.
The autorouter is not deterministic: `route.sh single` was run three times and the best result kept (`score.py`).
The relay's normally-closed / normally-open pin sense, and the barrel-jack, choke and relay footprints, are unverified against datasheets.
The attenuator, relays and supply filter are not in the simulation.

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
