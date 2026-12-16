#!/usr/bin/env python3
"""T1 winding feasibility on Fair-Rite binocular cores (sim/tmc/t1_fill_e4.py). Core dimensions from Fair-Rite's product pages:
2873000202 / 2843000202: 13.3 x 7.5 mm section, 14.35 mm long, two 3.8 mm apertures, 5.7 mm hole spacing;
2873000302 / 2843000302: same section and apertures, 10.3 mm long.
AL: NOT specified by Fair-Rite for 73 or 43 material. Values below are the commonly published third-party figures for the 202 size (73: 8.5 uH/t^2,
43: 2.89 uH/t^2) and those scaled by length (10.3/14.35) for the 302 size. They are planning numbers only: measure AL on the actual cores.
Wire outside diameters: NEMA MW1000 heavy-build maxima (AWG 28 0.361 mm, 30 0.290 mm, 32 0.236 mm). Fill = conductors per hole x OD^2 / hole area
(square-packing basis). A hand-threaded binocular is practical to about 35 % on this basis and very hard above 40 %."""
import math
HOLE = math.pi * 1.9 ** 2
CORES = {"BN-73-202 (2873000202)": (14.35, 8.5), "BN-73-302 (2873000302)": (10.3, 8.5 * 10.3 / 14.35), "BN-43-202 (2843000202)": (14.35, 2.89)}
WIRE = {"AWG 28": 0.361, "AWG 30": 0.290, "AWG 32": 0.236}
CAND = [("A 4:12 separate windings", 4, 12, "sep"), ("B 7:21 separate", 7, 21, "sep"), ("C 11:33 separate", 11, 33, "sep"),
        ("F 11 t trifilar autotransformer (1:3 V)", 11, 33, "tri"), ("G 13:39 separate", 13, 39, "sep"), ("D 6:18 separate", 6, 18, "sep")]
print(f"hole area {HOLE:.2f} mm^2")
for cn, (L, al) in CORES.items():
    turn = 2 * L + 2 * 5.7 + 1.0
    for nm, np_, ns, kind in CAND:
        cond = np_ + ns if kind == "sep" else 3 * np_
        lp = al * np_ ** 2
        fills = ", ".join(f"{w} {100 * cond * od ** 2 / HOLE:4.0f} %" for w, od in WIRE.items())
        wl = (ns if kind == "sep" else 3 * np_) * turn / 1000
        print(f"{cn:24s} {nm:40s} conductors/hole {cond:3d} | Lp {lp/1000:6.3f} mH (planning) | fill {fills} | secondary wire {wl:.2f} m")
