"""Placement for the front-end board. Board coordinates in mm, origin at the top-left corner, x right, y down.
Signal flow: input and protection (top left) -> SW1 with the band-stop folded beside it -> SW2 with the high-pass
folded beside it -> low-pass along the top -> T1 (right) -> followers along the bottom, right to left -> bus outputs.
Each switched filter is folded so its input and output both sit next to its switch."""
BOARD_W, BOARD_H = 125.0, 76.0
PL = {
 "MH1": (5, 5, 0), "MH2": (120, 5, 0), "MH3": (5, 71, 0), "MH4": (120, 71, 0),
 # input and protection
 "J1": (16, 6, 0), "GDT1": (12, 12, 270),
 "D1": (20, 11, 270), "D2": (23, 11, 270), "D3": (26, 11, 270), "D4": (29, 11, 270),
 "D5": (32, 11, 270), "D6": (35, 11, 270), "D7": (38, 11, 270), "D8": (41, 11, 270),
 # AM band-stop, folded around SW1
 "SW1": (22, 23, 0), "L4": (37, 24, 0), "C8": (35.7, 34, 0), "L5": (52, 24, 0), "C9": (50.7, 34, 0), "L6": (37, 40, 0), "C10": (35.7, 50, 0),
 # 2 MHz high-pass, folded around SW2
 "SW2": (48, 42, 0), "C11": (57.2, 43.5, 0), "L7": (68, 38, 0), "C12": (66.7, 49, 0), "L8": (83, 38, 0), "C13": (72.5, 53, 0),
 # fixed low-pass (middle inductor at right angles to the other two)
 "C4": (62, 5, 270), "L1": (65, 5, 0), "C5": (78.5, 5, 270), "L2": (82.5, 5, 270), "C6": (86.5, 10.5, 0), "L3": (87, 15.2, 0), "C7": (100, 15.2, 270),
 # transformer and followers
 "T1": (111, 26, 0), "R1": (121, 12, 270), "C14": (121.5, 24, 270), "R2": (121, 40, 180), "R3": (121, 43.5, 180), "R4": (118.6, 47.5, 270),
 "Q1": (113, 57, 180), "R5": (108, 52, 180), "R6": (108, 56.5, 180), "Q2": (95, 57, 180), "R7": (101, 62, 0), "C15": (111.5, 63, 0),
 "Q3": (86, 50, 0), "R8": (82.5, 49, 270), "R9": (87.3, 54, 270),
 # bus outputs
 "C16": (95, 62, 270), "R10": (89.5, 66.5, 180), "R11": (89.5, 70.5, 180), "J2": (72, 66.5, 0), "J3": (72, 72, 0), "J4": (55, 66.5, 0), "J5": (55, 72, 0),
 # reference and supply
 "R12": (60, 58, 0), "D9": (71, 58, 0), "C17": (77, 60, 0),
 "J6": (11, 60, 0), "F1": (20.5, 60, 0), "D10": (40.5, 60, 180), "C18": (14, 69, 0), "C19": (23, 69, 0),
 "U1": (31, 70, 0), "C20": (41.5, 70, 0), "C21": (46.5, 70, 0),
 "TP1": (48, 58, 0), "TP2": (79, 53, 0), "TP3": (92, 50, 0), "TP4": (112, 49, 0), "TP5": (48, 63, 0),
}
PREROUTE = []
