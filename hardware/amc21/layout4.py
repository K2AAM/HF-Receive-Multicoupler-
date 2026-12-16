"""Four-layer build, placement check, routing glue and DRC for the E.4 board (run with /usr/bin/python3, KiCad 7 pcbnew).
Stack-up: F.Cu components / signals; In1.Cu continuous GND plane (declared a plane to the router: nothing is routed on it);
In2.Cu power and slow signals, GND fill; B.Cu signals, GND pour. 1.6 mm, 2 oz outer copper (fabrication note).
Usage: layout4.py build out.kicad_pcb | check | dsn in out | inner in out | finish placed ses out | drc pcb rpt"""
import sys, re, collections, pcbnew
import layout as L
from layout import V, load, tidy_silk
import design_e4 as DES, place_e4 as P
def bbox_fn():
    b = pcbnew.BOARD(); cache = {}
    def f(fpid, rot):
        if (fpid, rot) in cache: return cache[(fpid, rot)]
        fp = load(fpid); b.Add(fp); fp.SetPosition(pcbnew.VECTOR2I(0, 0)); fp.SetOrientationDegrees(rot); fp.BuildCourtyardCaches()
        c = fp.GetCourtyard(pcbnew.F_CrtYd); bb = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False, False)
        cache[(fpid, rot)] = tuple(pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom())); return cache[(fpid, rot)]
    return f
def build(outfile):
    over = P.pack(bbox_fn(), DES.D.sections)
    if over: print("REGION OVERFLOW:", over)
    b = pcbnew.BOARD(); ds = b.GetDesignSettings(); ds.SetCopperLayerCount(4)
    ds.m_TrackMinWidth = pcbnew.FromMM(0.2); ds.m_MinClearance = pcbnew.FromMM(0.2); ds.m_ViasMinSize = pcbnew.FromMM(0.6)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.3); ds.m_HoleClearance = pcbnew.FromMM(0.25); ds.m_CopperEdgeClearance = pcbnew.FromMM(0.4); ds.SetBoardThickness(pcbnew.FromMM(1.6))
    nc = ds.m_NetSettings.m_DefaultNetClass; nc.SetClearance(pcbnew.FromMM(0.2)); nc.SetTrackWidth(pcbnew.FromMM(0.4)); nc.SetViaDiameter(pcbnew.FromMM(0.8)); nc.SetViaDrill(pcbnew.FromMM(0.4))
    nets = {}
    for p in DES.D.P:
        for n in p["pins"].values():
            if n not in nets: ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    for p in DES.D.P:
        fp = load(p["fp"]); fp.SetReference(p["ref"]); fp.SetValue(p["value"]); x, y, r = P.PL[p["ref"]]
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r); fp.SetProperty("MPN", p["mpn"]); fp.SetProperty("SimName", p.get("gen") or "")
        if p["dnp"]: fp.SetProperty("Fit", "no (option)")
        b.Add(fp)
        if p["ref"] in getattr(P, "BOTTOM", ()): fp.Flip(V(x, y), False); fp.SetOrientationDegrees(r)   # bottom side: flip, then the listed rotation
        tidy_silk(fp)
        if p["ref"] in P.OVERHANG:
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_SilkS: g.SetLayer(pcbnew.F_Fab)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num == "": continue
            if num not in p["pins"]: raise RuntimeError(f"{p['ref']} pad {num} has no net")
            pad.SetNet(nets[p["pins"][num]])
    W, H = P.BOARD_W, P.BOARD_H
    for (x1, y1), (x2, y2) in zip([(0, 0), (W, 0), (W, H), (0, H)], [(W, 0), (W, H), (0, H), (0, 0)]):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
    # clamp-bar keep-out outline on the fab and silk layers (mechanical reference)
    for lay in (pcbnew.F_Fab, pcbnew.Dwgs_User):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(lay); s.SetStart(V(P.XC[0] - 28.5, P.Y_BAR - 6.0)); s.SetEnd(V(P.XC[3] + 28.0, P.Y_BAR + 6.0)); s.SetWidth(pcbnew.FromMM(0.15)); b.Add(s)
    b.Save(outfile); return b
def check():
    build("/tmp/e4_place.kicad_pcb"); b = pcbnew.LoadBoard("/tmp/e4_place.kicad_pcb"); polys = {}
    side = {}
    for fp in b.GetFootprints():
        fp.BuildCourtyardCaches(); c = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
        if c.OutlineCount() == 0:
            bb = fp.GetBoundingBox(False, False); c = pcbnew.SHAPE_POLY_SET(); c.NewOutline()
            for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())): c.Append(x, y)
        polys[fp.GetReference()] = c; side[fp.GetReference()] = fp.IsFlipped()
    refs = list(polys); bad = 0   # courtyards are compared only between parts on the same side
    for i in range(len(refs)):
        bi = polys[refs[i]].BBox()
        for j in range(i + 1, len(refs)):
            if side[refs[i]] != side[refs[j]] or not bi.Intersects(polys[refs[j]].BBox()): continue
            a = pcbnew.SHAPE_POLY_SET(polys[refs[i]]); a.BooleanIntersection(polys[refs[j]], pcbnew.SHAPE_POLY_SET.PM_FAST)
            if a.OutlineCount() and a.Area() > 1e10: print("OVERLAP", refs[i], refs[j], round(a.Area() / 1e12, 2), "mm2"); bad += 1
    for fp in b.GetFootprints():
        if fp.GetReference() in P.OVERHANG: continue
        bb = polys[fp.GetReference()].BBox(); x0, x1, y0, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom()))
        if x0 < L.OX + 0.5 or y0 < L.OY + 0.5 or x1 > L.OX + P.BOARD_W - 0.5 or y1 > L.OY + P.BOARD_H - 0.5: print("EDGE", fp.GetReference(), round(x0 - L.OX, 1), round(y0 - L.OY, 1)); bad += 1
    print("placement issues:", bad); return bad
def inner_plane(src, dst):
    t = open(src).read(); t2 = t.replace("(layer In1.Cu\n      (type signal)", "(layer In1.Cu\n      (type power)", 1); assert t2 != t, "In1.Cu not found"; open(dst, "w").write(t2)
def finish(placed_routed, ses, out):
    import ses_import
    b = pcbnew.LoadBoard(placed_routed); print("ses import", ses_import.import_ses(b, ses)); gnd = b.FindNet("GND"); W, H = P.BOARD_W, P.BOARD_H
    for layer, name in ((pcbnew.F_Cu, "F"), (pcbnew.In1_Cu, "In1"), (pcbnew.In2_Cu, "In2"), (pcbnew.B_Cu, "B")):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); o = z.Outline(); o.NewOutline()
        for x, y in ((0, 0), (W, 0), (W, H), (0, H)): o.Append(V(x, y))
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.4)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName("GND_" + name); z.SetAssignedPriority(1 if name == "In1" else 0); b.Add(z)
    b.Save(out); b = pcbnew.LoadBoard(out)
    for t in b.GetTracks(): t.SetLocked(False)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(out)
def drc(f, rep):
    b = pcbnew.LoadBoard(f); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f); pcbnew.WriteDRCReport(b, rep, pcbnew.EDA_UNITS_MILLIMETRES, True)
    txt = open(rep).read(); c = collections.Counter(re.findall(r"^\[(\w+)\]", txt, re.M))
    for line in txt.splitlines():
        if line.startswith("**") or "Found" in line: print(line)
    print("by type:", dict(c))
if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build": build(sys.argv[2])
    elif cmd == "check": sys.exit(1 if check() else 0)
    elif cmd == "dsn": b = pcbnew.LoadBoard(sys.argv[2]); assert pcbnew.ExportSpecctraDSN(b, sys.argv[3])
    elif cmd == "inner": inner_plane(sys.argv[2], sys.argv[3])
    elif cmd == "finish": finish(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "drc": drc(sys.argv[2], sys.argv[3])
