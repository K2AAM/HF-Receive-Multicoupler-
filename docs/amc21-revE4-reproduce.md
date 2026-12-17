# AMC-21 rev E.4 — reproducing the design files

Everything in the release candidate is generated from Python sources in this repository, except the hand-drawn footprints in
`hardware/amc21/amc21.pretty` and the documents. These steps rebuild the schematic, board, BOMs, drawings and simulations from scratch.

## Tools (versions used for this release candidate)

| Tool | Version used | Used for | Install (Debian / Ubuntu) |
| --- | --- | --- | --- |
| Python | 3.13 (scripts) | Schematic source, BOMs, drawings, simulations | `apt install python3 python3-pip` |
| numpy, scipy, matplotlib | numpy 2.2, scipy 1.16+, matplotlib 3.10+ | Simulations, drawings | `pip install numpy scipy matplotlib` |
| ngspice | 42 | All circuit simulations (`sim/tmc`) | `apt install ngspice` |
| KiCad 7 **with its Python module (pcbnew)** | 7.0.11 | Board build, placement, RF routing, Freerouting session import | `apt install kicad` on a release that ships 7.0, or the KiCad 7 PPA |
| shapely (for the KiCad 7 Python) | 2.0+ | RF router (`rfroute.py`) | `/usr/bin/python3 -m pip install shapely` |
| KiCad 9 (kicad-cli and Python) | 9.0.3 | ERC, DRC, footprint refresh, netlist, PDFs | KiCad 9 package or AppImage; here it ran in a chroot at `/opt/q` |
| Java + Freerouting | OpenJDK 21; Freerouting 1.9 jar (SHA-256 prefix in the release notes) | Autorouting of the non-RF nets | `apt install openjdk-21-jre xvfb`; jar from the Freerouting releases page; set `FREEROUTING=/path/to/freerouting.jar` |

The KiCad 7 / KiCad 9 split exists because the board-building scripts were written for the KiCad 7 Python API. KiCad 9 is used for
every check that is reported.

## Steps (from `hardware/amc21`)

```sh
python3 make_sch.py design_e4            # schematic from design_e4.py + design_e4_fe.py
python3 localize_sym.py amc21_e4 e4      # project symbol library
kicad-cli sch erc --severity-all -o erc_e4_kicad9.rpt amc21_e4.kicad_sch                  # KiCad 9
kicad-cli sch export netlist -o amc21_e4.net amc21_e4.kicad_sch
/usr/bin/python3 layout4.py check        # placement overlaps / edge (KiCad 7 python)
PASSES=60 bash route4.sh                 # build, RF nets first (rfroute.py), Freerouting, pours  (about 30 min on 2 cores)
bash fix_e4.sh                           # scripted post-route clean-up (see below)
bash post_e4.sh                          # stitching, silkscreen, KiCad 9 footprint refresh, parity fields, DRC (about 40 min)
bash drawings_e4.sh                      # schematic PDF, assembly drawings (top, bottom mirrored), copper plots
chroot /opt/q python3 /work/e4/dump9.py && chroot /opt/q bash -c 'cd /work/e4 && python3 leads_e4.py amc21_e4.kicad_pcb > leads_e4.json'
python3 make_bom_e4.py                   # REF / OPT / options BOMs
python3 mech_e4.py                       # mechanical drawings
python3 review_plots_e4.py               # annotated RF review plots
```

Paths inside `route4.sh` and `post_e4.sh` assume KiCad 9's `kicad-cli` and Python inside a chroot at `/opt/q`. Change the
`chroot /opt/q` prefixes if KiCad 9 is installed normally.

`fix_e4.sh` records, as scripts, everything done to the routed board before `post_e4.sh`: routing the pairs Freerouting left open
(`fixroute.py`, F.Cu / B.Cu / In2.Cu, 0.25 mm clearance); re-routing the comparator area with the MSOP ground pins tied to the plane
first (`ripnets.py`); stub removal (`dangle.py`); the follower clamp diodes moved to bottom-side SOD-123 (`swap_fp.py`); removal of
copper that joins nothing (`prune.py`); and the RF-node test points and R114 / C114 moved beside their nodes (`move_fp.py`, positions
from `find_spot.py`). On the released board these steps were run one at a time in the same order; the script repeats them. Placement
changes are also in `place_e4.py`, so a fresh `route4.sh` starts from the corrected positions (the clean-up steps then find nothing to
move).

Freerouting is not fully deterministic between versions and machines, so a rebuild will route the non-RF nets differently. The RF nets
(`rfroute.py`) are deterministic.

## Simulations (from `sim/tmc`)

```sh
python3 charb_study.py perf2 region2 stress stressd stressq perfq   # E.4 predictions and overload studies (hours on 2 cores)
python3 psu_e4.py ; python3 thermal_e4.py ; python3 t1_fill_e4.py ; python3 logic_e4b.py
```

Results are written to `results_*.json` next to the scripts; the design record quotes them.

## rc2 (2026-12-16): value-only update, no re-routing

rc2 changed component values only (R112; R115 / R116 in OPT), so the routing scripts and `post_e4.sh` were **not** re-run. From
`hardware/amc21`:

```sh
python3 make_sch.py design_e4 ; python3 localize_sym.py amc21_e4 e4
# KiCad 9 (chroot /opt/q): ERC, netlist as above
python3 -c "import json, design_e4 as d; json.dump({p['ref']: {'value': p['value'], 'mpn': p['mpn'], 'dnp': p['dnp']} for p in d.D.P}, open('/opt/q/work/e4/vals.json', 'w'))"
chroot /opt/q bash -c "cd /work/e4 && python3 setvals.py amc21_e4.kicad_pcb vals.json"     # value / MPN fields only, copper untouched
chroot /opt/q kicad-cli pcb drc --severity-all --schematic-parity -o /work/e4/drc9.rpt /work/e4/amc21_e4.kicad_pcb
sh drawings_e4.sh
chroot /opt/q kicad-cli pcb export pos --format csv --units mm --side both -o /work/e4/amc21_e4_placement.csv /work/e4/amc21_e4.kicad_pcb
python3 make_bom_e4.py ; python3 placement_e4.py ; python3 population_e4.py ; python3 shopping_e4.py ; python3 review_plots_e4.py
python3 verify_pop_e4.py > verify_pop_e4.txt        # R112 / R115 / R116 in every artifact; exits non-zero on a mismatch
sh release_e4.sh amc21-revE4-prototype-rc2         # refuses to overwrite an existing archive
```

Simulations for rc2 (`sim/tmc`): `python3 charb_study.py proto` (prototype population: performance, flatness by model, stability screen;
about 10 minutes on 2 cores) and `python3 thermal_e4.py` (now with R_thJC 35 and 60 °C/W).

## rc2c (2026-12-17): two footprints changed, short re-route, values

From `hardware/amc21` (KiCad 9 in the `/opt/q` chroot; `W=/opt/q/work/e4`, rc2b board as input):

```sh
cp -r amc21.pretty pcb_rc2c.py $W/ ; chroot /opt/q bash -c "cd /work/e4 && python3 pcb_rc2c.py /work/e4/amc21_e4.kicad_pcb /work/e4/amc21.pretty"
python3 make_sch.py design_e4 ; python3 localize_sym.py amc21_e4 e4       # then ERC, netlist, setvals.py and DRC with parity as for rc2
python3 make_bom_e4.py ; sh drawings_e4.sh ; (placement export, placement_e4.py, population_e4.py, shopping_e4.py as for rc2)
chroot /opt/q bash -c "cd /work/e4 && python3 dump9.py" ; python3 dimdrawing_e4.py ; python3 verify_pop_e4.py > verify_pop_e4.txt
(cd ../schematics_oldstyle && python3 build_rc2c.py) ; sh review_export_e4.sh review_rc2c      # refuses an existing folder
chroot /opt/q python3 /work/e4/rfgeo_e4.py /work/e4/amc21_e4.kicad_pcb /work/e4/rfgeo_e4.json   # -> sim/tmc/board_rf_geometry_e4.json
```

Simulations (`sim/tmc`): `python3 psu_rc2c.py` (calculation) and `python3 tapped_rc2c.py all` (about 15 minutes on 2 cores).
