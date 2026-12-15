"""Single source of mechanical dimensions for the enclosure, connector plate and front panel (revision E.3; unchanged since E.2).
make_panel.py draws from this file, design_single.py takes the BOM lines from it, and panel/mechanical_dimensions.md is generated from it.
All positions are in mm. z = height above the chassis OUTSIDE bottom; d = distance from the chassis REAR OUTSIDE face;
r = distance from the OUTSIDE face of the connector side wall (the right-hand wall seen from the front panel)."""
import place_single as PS
# ---- verified from manufacturer data
CH_W, CH_D, CH_H, CH_T = 304.8, 203.2, 63.5, 1.3     # Hammond 1444-12825: 12 x 8 x 2.5 in, 0.05 in aluminium (Hammond catalogue table)
BNC_CL, BNC_FACE = 8.6, 7.37                         # Amphenol 031-5431-10RFX drawing: axis above the board; mounting face ahead of the fork row
JACK_CL, JACK_FACE = 6.5, 13.7                       # Same Sky PJ-102AH drawing: axis above the board; front face ahead of pin 1
PCB_T = 1.6
SW_HOLE, LED_HOLE = 6.35, 4.4                        # C&K 7101 bushing (1/4-40); Kingbright RTC-31 clip (distributor data)
# ---- design choices
STANDOFF, PLATE_T = 6.0, 1.5
BNC_HOLE, DC_HOLE, M3_HOLE = 12.9, 12.0, 3.2
SLIDE = 20.0                                         # rearward travel allowed for entering the rear-wall holes
SIDE_OFFSET = 35.0                                   # how far from the side wall the board is lowered before sliding over
# ---- assumptions that need a physical fit check (see FIT_CHECKS)
BNC_NUT_AC = 19.0                                    # circle reserved for the BNC nut and lock washer (a 5/8 in hex is 18.3 across corners)
FLOOR_KEEPOUT = 3.5                                  # height above the inside floor kept clear for the chassis bend radius
LIP_MAX = 15.0                                       # widest inward lip at the open top that the insertion sequence tolerates
# ---- derived: board position in the chassis
EDGE = BNC_FACE - 5.0                                # BNC mounting face beyond the board edge (fork row is 5.0 in from the edge)
R0 = CH_T + PLATE_T + EDGE                           # board x = 0, from the side wall outside face
D0 = CH_T + EDGE                                     # board rear edge, from the rear outside face
Z_BOARD = CH_T + STANDOFF + PCB_T                    # board top surface
Z_BNC, Z_JACK = Z_BOARD + BNC_CL, Z_BOARD + JACK_CL
def d_of(y): return D0 + (PS.BOARD_H - y)            # board y -> d
OUT_R = [R0 + PS.X(k, 12.5) for k in range(8)]       # rear-wall output holes
D_ANT_A, D_ANT_B, D_DC = d_of(PS.PL["J1"][1]), d_of(PS.PL["J8"][1]), d_of(PS.PL["J6"][1])
MH = [(R0 + PS.PL[f"MH{i}"][0], d_of(PS.PL[f"MH{i}"][1])) for i in range(1, 7)]
FRONT_GAP = CH_D - CH_T - (D0 + PS.BOARD_H)          # board front edge to the inside of the front panel
SPARE_W = CH_W - CH_T - (R0 + PS.BOARD_W)
# ---- side-wall window (d0, d1, z0, z1): clears the DC plug hole, both BNC nuts, and the nuts' travel during insertion
WIN = (D_DC - DC_HOLE / 2 - 2.0, D_ANT_A + BNC_NUT_AC / 2 + SLIDE + 1.0, min(Z_BNC - BNC_NUT_AC / 2, Z_JACK - DC_HOLE / 2), Z_BNC + BNC_NUT_AC / 2 + 1.0)
# ---- connector plate, inside the wall
END_LAP, TOP_LAP = 10.0, 12.0
PLATE = (WIN[0] - END_LAP, WIN[1] + END_LAP, CH_T + FLOOR_KEEPOUT, WIN[3] + TOP_LAP)       # d0, d1, z0, z1
PLATE_L, PLATE_H = PLATE[1] - PLATE[0], PLATE[3] - PLATE[2]
PLATE_HOLES = [("ANT A", D_ANT_A, Z_BNC, BNC_HOLE), ("ANT B", D_ANT_B, Z_BNC, BNC_HOLE), ("DC", D_DC, Z_JACK, DC_HOLE)]
_zs = (WIN[2] + 6.0, WIN[3] + TOP_LAP / 2)
PLATE_SCREWS = [(PLATE[0] + END_LAP / 2, _zs[0]), (PLATE[0] + END_LAP / 2, _zs[1]), (PLATE[1] - END_LAP / 2, _zs[0]), (PLATE[1] - END_LAP / 2, _zs[1]),
                (WIN[0] + (WIN[1] - WIN[0]) / 3, _zs[1]), (WIN[0] + 2 * (WIN[1] - WIN[0]) / 3, _zs[1])]
# ---- front panel (x from the left outside edge seen from the front, z as above)
SW_X, SW_Z, LED_Z, PWR_X, OVL_X = [85.0, 120.0, 155.0, 190.0], 28.0, 46.0, 45.0, 230.0
RESET_X = 262.0                                      # RESET push-button, on the toggle row. Standard in rev E.2: the default trip mode is LATCH
# ---- rear wall: MUTE phono jack, beyond OUT 8 where there is no board behind the wall
MUTE_R, MUTE_Z, MUTE_HOLE, MUTE_NUT = 240.0, 32.0, 6.35, 12.0   # 1/4 in hole; 12 mm reserved for the nut and ground lug
def checks():
    """Self-consistency of the geometry above. Returns (description, value, ok)."""
    c = []
    c.append(("plate bottom above the chassis inside floor", PLATE[2] - CH_T, PLATE[2] - CH_T >= FLOOR_KEEPOUT - 1e-9))
    c.append(("plate top below the chassis top edge", CH_H - PLATE[3], CH_H - PLATE[3] > LIP_MAX))
    c.append(("plate overlaps the window: rear end", WIN[0] - PLATE[0], WIN[0] - PLATE[0] >= 8)); c.append(("plate overlaps the window: front end", PLATE[1] - WIN[1], PLATE[1] - WIN[1] >= 8))
    c.append(("plate overlaps the window: top", PLATE[3] - WIN[3], PLATE[3] - WIN[3] >= 8)); c.append(("plate overlaps the window: bottom", WIN[2] - PLATE[2], WIN[2] - PLATE[2] >= 2.5))
    for n, d, z, dia in PLATE_HOLES:
        c.append((f"{n} hole edge to plate bottom", z - dia / 2 - PLATE[2], z - dia / 2 - PLATE[2] >= 3))
        res = BNC_NUT_AC if dia == BNC_HOLE else dia
        c.append((f"{n} nut / plug circle inside the window (final position)", min(d - res / 2 - WIN[0], WIN[1] - d - res / 2, z - res / 2 - WIN[2], WIN[3] - z - res / 2), min(d - res / 2 - WIN[0], WIN[1] - d - res / 2, z - res / 2 - WIN[2], WIN[3] - z - res / 2) >= -1e-9))
        c.append((f"{n} nut circle inside the window with the board {SLIDE:.0f} mm forward", WIN[1] - (d + SLIDE) - res / 2, WIN[1] - (d + SLIDE) - res / 2 >= 0))
    c.append(("ANT A to ANT B nut circles apart", D_ANT_A - D_ANT_B - BNC_NUT_AC, D_ANT_A - D_ANT_B - BNC_NUT_AC >= 2))
    c.append(("ANT B nut circle to DC hole", ((D_ANT_B - D_DC) ** 2 + (Z_BNC - Z_JACK) ** 2) ** 0.5 - BNC_NUT_AC / 2 - DC_HOLE / 2, ((D_ANT_B - D_DC) ** 2 + (Z_BNC - Z_JACK) ** 2) ** 0.5 - BNC_NUT_AC / 2 - DC_HOLE / 2 >= 2))
    for i, (d, z) in enumerate(PLATE_SCREWS):
        edge = min(d - PLATE[0], PLATE[1] - d, z - PLATE[2], PLATE[3] - z) - M3_HOLE / 2
        inwin = WIN[0] < d < WIN[1] and WIN[2] < z < WIN[3]
        wgap = max(WIN[0] - d, d - WIN[1], WIN[2] - z, z - WIN[3]) - M3_HOLE / 2
        c.append((f"plate screw {i+1}: material to the plate edge", edge, edge >= 3.0)); c.append((f"plate screw {i+1}: wall material to the window edge", wgap, (not inwin) and wgap >= 3.0))
        for n, hd, hz, dia in PLATE_HOLES:
            g = ((d - hd) ** 2 + (z - hz) ** 2) ** 0.5 - (BNC_NUT_AC if dia == BNC_HOLE else dia) / 2 - 3.0     # 3.0 = half an M3 nut across corners
            if g < 2: c.append((f"plate screw {i+1} to {n} nut", g, False))
    c.append(("plate front end to the front panel while the board is forward", CH_D - CH_T - (PLATE[1] + SLIDE), CH_D - CH_T - (PLATE[1] + SLIDE) >= 5))
    c.append(("plate rear end to the rear wall", PLATE[0] - CH_T, PLATE[0] - CH_T >= 5))
    c.append(("chassis width left over while the board is lowered", CH_W - 2 * CH_T - 2 * LIP_MAX - (PS.BOARD_W + EDGE + PLATE_T + SIDE_OFFSET - LIP_MAX), CH_W - 2 * CH_T - LIP_MAX - (PS.BOARD_W + EDGE + PLATE_T + SIDE_OFFSET) >= 0))
    c.append(("BNC noses clear the top lip while lowering (offset minus lip)", SIDE_OFFSET - LIP_MAX, SIDE_OFFSET - LIP_MAX >= 18))
    c.append(("room behind the front panel for the toggles", FRONT_GAP - SLIDE, FRONT_GAP - SLIDE >= 25))
    g = ((MUTE_R - OUT_R[7]) ** 2 + (MUTE_Z - Z_BNC) ** 2) ** 0.5 - BNC_NUT_AC / 2 - MUTE_NUT / 2
    c.append(("MUTE jack nut to the OUT 8 nut circle", g, g >= 10))
    c.append(("MUTE jack beyond the board edge (no board behind it)", MUTE_R - MUTE_NUT / 2 - (R0 + PS.BOARD_W), MUTE_R - MUTE_NUT / 2 - (R0 + PS.BOARD_W) >= 10))
    c.append(("MUTE jack to the far side wall", CH_W - CH_T - MUTE_R - MUTE_NUT / 2, CH_W - CH_T - MUTE_R - MUTE_NUT / 2 >= 20))
    c.append(("MUTE jack nut below the chassis top lip", CH_H - MUTE_Z - MUTE_NUT / 2, CH_H - MUTE_Z - MUTE_NUT / 2 >= LIP_MAX))
    c.append(("MUTE jack nut above the inside floor", MUTE_Z - MUTE_NUT / 2 - CH_T, MUTE_Z - MUTE_NUT / 2 - CH_T >= 10))
    c.append(("RESET button to the OVERLOAD LED", ((RESET_X - OVL_X) ** 2 + (SW_Z - LED_Z) ** 2) ** 0.5 - SW_HOLE / 2 - LED_HOLE / 2, ((RESET_X - OVL_X) ** 2 + (SW_Z - LED_Z) ** 2) ** 0.5 >= 20))
    c.append(("RESET button to the panel end", CH_W - RESET_X - SW_HOLE / 2, CH_W - RESET_X - SW_HOLE / 2 >= 20))
    c.append(("RESET button clear of the board edge behind the panel (board is FRONT_GAP back)", FRONT_GAP, FRONT_GAP >= 30))
    return c
VERIFIED = [
 ("Chassis outside size and wall", f"{CH_W} x {CH_D} x {CH_H}, {CH_T} wall", "Hammond 1444 series table (12 x 8 x 2.5 in, 0.05 in)"),
 ("BNC axis above the board; mounting face ahead of the fork row", f"{BNC_CL}; {BNC_FACE}", "Amphenol customer drawing 31-5431-10RFX"),
 ("BNC bushing thread", "1/2-28 UNEF", "Amphenol drawing"),
 ("DC jack axis above the board; face ahead of pin 1; body", f"{JACK_CL}; {JACK_FACE}; 9.0 x 14.4 x 11.0", "Same Sky PJ-102AH drawing, 09/12/2024"),
 ("DC plug the jack accepts", "5.5 mm barrel, 2.0 mm pin, 9.5 mm insertion", "Same Sky drawing"),
 ("Toggle bushing hole", f"{SW_HOLE}", "1/4-40 bushing: C&K 7101 and E-Switch 100SP1T1B1M1QEH distributor data"),
 ("LED clip hole", f"{LED_HOLE}, panel up to 3", "Kingbright RTC-31 distributor data"),
]
FIT_CHECKS = [
 ("Chassis inside bend radius at the floor", f"plate is kept {FLOOR_KEEPOUT} above the inside floor"),
 ("Chassis top lip width", f"sequence works for a lip up to {LIP_MAX:.0f}"),
 ("Chassis corner tabs and spot welds", "nearest feature is the OUT 1 hole, about 22 from the inside corner"),
 ("BNC nut and washer size", f"{BNC_NUT_AC:.0f} circle reserved"),
 ("BNC nose length beyond the mounting face", f"{SLIDE:.0f} of travel allowed"),
 ("BNC bushing thread length", f"must take {CH_T} (rear wall) or {PLATE_T} (plate) plus washer and nut"),
 ("DC plug body diameter", f"{DC_HOLE:.0f} hole lets the plug shoulder reach the jack face"),
 ("Toggle depth behind the panel and lug orientation", "about 20 assumed"),
 ("MUTE phono jack: thread length, nut size, and whether its shell is isolated from the panel", f"{MUTE_HOLE} hole, {MUTE_NUT:.0f} circle reserved; a grounded shell is assumed"),
 ("RESET push-button bushing", f"{SW_HOLE} hole assumed"),
 ("Standoff height against solder-side lead length", f"{STANDOFF:.0f}"),
]
