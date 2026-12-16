"""Add GND stitching vias (joining both pours) on a 4 mm grid, outside every courtyard; drop any that DRC flags.
Usage: /usr/bin/python3 stitch4.py board.kicad_pcb  (E.4 four-layer board; the via joins all four GND pours)"""
import sys, re, pcbnew
import layout
f = sys.argv[1]; MM = pcbnew.FromMM
import place_e4 as place
b = pcbnew.LoadBoard(f); gnd = b.FindNet("GND")
cy = []
for fp in b.GetFootprints():
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False, False)
    bb.Inflate(MM(0.6)); cy.append(bb)
vias = []; y = 2.0
while y <= place.BOARD_H - 2.0:
    x = 2.0
    while x <= place.BOARD_W - 2.0:
        p = layout.V(x, y)
        if not any(bb.Contains(p) for bb in cy):
            v = pcbnew.PCB_VIA(b); v.SetPosition(p); v.SetWidth(MM(0.8)); v.SetDrill(MM(0.4)); v.SetNet(gnd); b.Add(v); vias.append(v)
        x += 4.0
    y += 4.0
print("candidate vias", len(vias))
for it in range(6):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.WriteDRCReport(b, "/tmp/st.rpt", pcbnew.EDA_UNITS_MILLIMETRES, True)
    bad = set()
    for blk in open("/tmp/st.rpt").read().split("\n["):
        if blk.startswith("silk") or blk.startswith("lib_"): continue
        for xs, ys in re.findall(r"@\(([\d.]+) mm, ([\d.]+) mm\): Via", blk): bad.add((round(float(xs), 3), round(float(ys), 3)))
    keep = []
    for v in vias:
        p = v.GetPosition()
        if (round(pcbnew.ToMM(p.x), 3), round(pcbnew.ToMM(p.y), 3)) in bad: b.Remove(v)
        else: keep.append(v)
    print("iter", it, "removed", len(vias) - len(keep))
    if len(keep) == len(vias): break
    vias = keep
print("stitching vias kept", len(vias))
b.Save(f)
