# AMC-21 E.4-M (modular) — branch record and work plan

## 1. Baseline this branch starts from

| Item | Value |
| --- | --- |
| Monolithic E.4 baseline commit | `26fa8aa19ef99e9665ac5d0c19c400613cd8d153` |
| Branch holding it unchanged | `amc21-revE4` (also the tip of `amc21-arch` at this point) |
| Annotated tag | `amc21-revE4-design-baseline` — created locally; **the push was refused (HTTP 403 for tag refs from the build environment)**, so the owner needs to push it |
| Release candidate archive | `amc21-revE4-prototype-rc1.zip` (MANIFEST.txt inside records the commit and SHA-256 of every file) |
| This branch | `amc21-revE4-M`, created from the same commit |

The tag is named *design-baseline* rather than *prototype-baseline* because one engineering check is still open: the TIP127 SOA graph has not
been read. The monolithic design stays buildable and reproducible from `amc21-revE4`; nothing on this branch changes it.

Physical validation still required for E.4 (needs hardware): transformer regulation; DC bias; the R112 stability matrix; noise figure;
IIP2 / IIP3; isolation; S11 / S22; overload thresholds; crowbar and fuse coordination; EC2 coil heating at 15.5 V; thermal with the lid on;
mechanical fit. Open before an E.4 prototype: TIP127 SOA, T1 winding and measurement, 2N5160 and EC2-12NU sourcing, the owner's review of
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

## 4. Inputs still needed from the owner

- **The AMC-21B front-panel photograph** mentioned in the brief: only the text of the brief arrived, not the image.
