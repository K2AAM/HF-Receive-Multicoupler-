"""AMC-21M 3U mechanical parameters (concept A: nVent SCHROFF europacPRO subrack kit as the card cage and frame).

EVERY dimension carries a source tag:
  STD   - IEC 60297-3-100/-101 / EIA-310 nominal (19-inch, U, HP, front-panel heights)
  PUB   - published distributor / maker listing, named in amc21-revE4M-enclosure.md
  EST   - estimate (envelope) to be replaced by the maker's drawing / STEP model before any outline is frozen
  DES   - a design choice of this project
Dimensions marked EST are NOT verified. No PCB outline may be frozen from them (owner's instruction 2026-12-16 10:41).
All mm. Axes: x = width seen from the FRONT (0 = left panel edge), y = depth (0 = rear face of the front panel, + toward the rear),
z = height (0 = bottom of the 3U envelope).
"""
U = 44.45; HP = 5.08                                   # STD
PANEL_W, PANEL_H, PANEL_T = 482.6, 132.5, 4.0          # STD (3U front panel height 132.5); thickness DES (4 mm, FPE)
BODY_H = 3*U                                           # STD 133.35
CAGE_HP = 84; CAGE_W = CAGE_HP*HP                      # STD 426.72 (84 HP between side panels)
X_CAGE0 = (PANEL_W - CAGE_W)/2                         # 27.94: inner face of the left side panel (seen from the front)
SIDE_T = 2.0                                           # PUB (europacPRO type F side panel, 2 mm Al) - thickness EST for the kit in use
SUBRACK_D = 355.0                                      # PUB (24563-164 / 24563-194 family: 355 mm depth)
RAIL_H, RAIL_D = 10.0, 25.0                            # EST envelope of a europacPRO light horizontal rail (34560-x84)
# Card cage geometry (cards load from the REAR)
CARD_H, CARD_D, CARD_T = 100.0, 160.0, 1.6             # STD Eurocard
Z_CARD0 = (BODY_H - CARD_H)/2                          # 16.675: card bottom edge (EST: equal margins; confirm with guide-rail drawing)
Y_REAR = SUBRACK_D                                     # rear plug-in panel mounting plane (rear horizontal rails)
BP_FROM_REAR = 175.0                                   # PUB (Schroff europacPRO catalogue p. 6.9: insertion depth D1 = 175 mm for 160 mm boards, D2 = D1 - 15);
                                                       # exact backplane-face offset from the rail datum still to confirm on the nVent drawing
Y_BP = Y_REAR - BP_FROM_REAR                           # 180: backplane plane
BP_T = 1.6
PIU_H, PIU_W6, PIU_T = 128.4, 30.1, 2.5                # STD/PUB 3U plug-in front panel (Schroff 30849-089: 30.1 x 128.4, 2.5 mm)
# Slot plan seen from the REAR (HP counted from the rear-left = front-right side panel)
# Revision 2 (2026-12-16 10:59): DA-02 at 8 HP (thermal / service), no expansion spares; the remaining 6 HP is a blank panel.
SLOTS = [("FE-01", 6), ("DA-02 #1", 8), ("DA-02 #2", 8), ("DA-02 #3", 8), ("DA-02 #4", 8), ("CTRL-01", 6), ("TEST IN", 4), ("blank", 6)]
PIU_W = {4: 20.0, 6: 30.1, 8: 40.3}                    # PUB (Schroff 30849-087 / -089 / -091 widths: 20.0 / 30.1 / 40.3 mm)
PSU_HP = 30                                            # PSU-01 column, front-LEFT (rear-right): mains stays beside the POWER switch
X_DIV = X_CAGE0 + PSU_HP*HP                            # 180.34: divider plate between PSU column and card cage (front view x)
DIV_T = 2.0                                            # DES (SendCutSend 5052, 0.080")
PCB_OFFSET_IN_SLOT = 1.5*HP                            # EST: PCB plane from the slot's left edge (seen from the rear) - VERIFY against IEC 60297-3-101
def max_component_h(hp): return hp*HP - PCB_OFFSET_IN_SLOT - CARD_T - 2.0   # EST usable component height (2 mm clearance): 6 HP ~19.3, 8 HP ~29.5 mm
MAX_COMPONENT_H_6HP = max_component_h(6)
# DIN 41612 type 2C envelopes (EST from catalogue-class outlines; replace by Harting STEP)
CONN_M_L, CONN_M_W, CONN_M_H = 50.0, 10.2, 12.0        # male angled 09 23 148 6921 on the card (length along card edge x width x height off board)
CONN_F_L, CONN_F_W, CONN_F_H = 50.0, 8.0, 12.0         # female straight 09 23 248 6824 on BP-01
Z_CONN_CENTRE = Z_CARD0 + CARD_H/2                     # DES: connector centred on the card edge
# Power supply column contents (EST envelopes)
TOROID_D, TOROID_H = 80.0, 40.0                        # 56 VA class toroid (EST; maker drawing needed)
PSU_PCB = (120.0, 100.0)                               # PSU-01 board, horizontal on standoffs (EST)
HS_EXT = (60.0, 100.0, 35.0)                           # Q601 external finned sink w x h x fin depth (EST, <= 1.5 K/W class)
IEC_CUT = (27.4, 47.5)                                 # IEC C14 inlet with fuse drawer, snap-in cut-out (EST typical; take the chosen inlet's drawing)
# Front panel features (x centres from the left edge, z centres from the bottom) - same layout as panels_e4m.py rev 2 (3U)
FP_HOLES = {  # name: (x, z, diameter or (w, h) for rectangles, note)
    "FUSE": (52.0, 105.5, 13.0, "fuse holder, D-flat 13 mm (EST: confirm holder drawing)"),
    "SPARE": (74.0, 105.5, 13.0, "fuse holder"),
    "POWER": (52.0, 51.2, 12.0, "mains toggle bushing 12 mm (EST: confirm switch)"),
    "PWR_LED": (74.0, 51.2, 6.4, "LED bezel 6.4 mm (EST)"),
    "ANT_LED": (108.0, 105.5, 6.4, "LED bezel"), "ATT_LED": (130.0, 105.5, 6.4, "LED bezel"),
    "ANT_SW": (108.0, 57.2, 6.4, "toggle 1/4-40 bushing"), "ATT_SW": (130.0, 57.2, 6.4, "toggle"),
    "PROT_LED": (330.0, 105.5, 6.4, "LED bezel"), "MUTE_LED": (352.0, 105.5, 6.4, "LED bezel"),
    "OVL_SW": (330.0, 57.2, 6.4, "toggle"), "RESET": (352.0, 57.2, 9.0, "push-button 9 mm (EST)"),
    "FILTER": (420.0, 63.2, 9.5, "Grayhill 71B30-01-2-04N, 3/8-32 bushing (anti-rotation hole per Grayhill drawing - EST)"),
    "AMREJ_LED": (392.0, 109.5, 6.4, "LED bezel"), "HP_LED": (448.0, 109.5, 6.4, "LED bezel"),
}
RACK_SLOTS = [(7.9, 6.35), (7.9, PANEL_H - 6.35), (PANEL_W - 7.9, 6.35), (PANEL_W - 7.9, PANEL_H - 6.35)]  # STD EIA slots (centres), 10 x 6.5 mm slots
HANDLE_CC = 101.6                                      # DES 4 in handle centres (generic 3U handle; choose part)
HANDLE_X = (22.0, PANEL_W - 22.0)
ID_PLATE = (214.0, 69.3, 84.0, 55.0)                   # centre x, centre z, w, h (separate engraved plate, 1.5 mm)
OUT_PLATE = (278.0, 66.25, 32.0, 37.1)
