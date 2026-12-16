"""Board build, placement check and rendering for the AMC-21-architecture boards (run with /usr/bin/python3).
Usage: /usr/bin/python3 layout.py fe|card build|check"""
import sys, importlib, pcbnew
WHICH = {"fe": ("design_fe", "place_fe"), "card": ("design_card", "place_card"), "single": ("design_single", "place_single"), "charb": ("design_charb", "place_charb")}
OX, OY = 40.0, 40.0
LIBROOT = "/usr/share/kicad/footprints"
SUPPLY = ["VCC", "UIN", "UINA", "UINB", "J6A", "J6B", "VIN", "VF", "VM", "AC1", "AC2", "ACF", "RNEG", "RNF", "PRE", "VREG"]      # 1.5 mm (VIN/VF/VM: characterization board CB1)
POWER = ["VCD", "URLY", "VP", "VMO", "VPL", "VLIN", "VLOG", "VLGF"] + [f"VML{i}" for i in range(1, 5)] + [f"VMO{i}" for i in range(1, 5)] + [f"VR{i}" for i in range(1, 9)] + [f"VC{i}" for i in range(1, 9)]
def V(x, y): return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
def load(fpid):
    lib, name = fpid.split(":")
    fp = pcbnew.FootprintLoad("amc21.pretty" if lib == "amc21" else f"{LIBROOT}/{lib}.pretty", name)
    if fp is None: raise RuntimeError(fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); return fp
def tidy_silk(fp):
    ref = fp.Reference()
    if fp.GetReference().startswith("MH"): ref.SetVisible(False); return
    cy = fp.GetCourtyard(pcbnew.F_CrtYd); bb = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False, False)
    ref.SetPosition(bb.Centre()); ref.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8))); ref.SetTextThickness(pcbnew.FromMM(0.12))
    ref.SetTextAngle(pcbnew.EDA_ANGLE(90 if bb.GetHeight() > bb.GetWidth() * 1.3 else 0, pcbnew.DEGREES_T))
    fp.Value().SetLayer(pcbnew.F_Fab); fp.Value().SetVisible(True)
    if fp.GetReference().startswith("TP"):      # expected reading printed beside each test point
        v = fp.Value(); v.SetLayer(pcbnew.F_SilkS); v.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8))); v.SetTextThickness(pcbnew.FromMM(0.12))
        c = bb.Centre(); v.SetPosition(pcbnew.VECTOR2I(c.x, c.y + pcbnew.FromMM(2.5))); ref.SetPosition(pcbnew.VECTOR2I(c.x, c.y - pcbnew.FromMM(2.5)))
def get(which):
    d, p = WHICH[which]; return importlib.import_module(d).D, importlib.import_module(p)
def outline(place):
    W, H = place.BOARD_W, place.BOARD_H; return [(0, 0), (W, 0), (W, H), (0, H)]
def build(which, outfile):
    D, place = get(which)
    b = pcbnew.BOARD(); ds = b.GetDesignSettings(); ds.SetCopperLayerCount(2)
    ds.m_TrackMinWidth = pcbnew.FromMM(0.2); ds.m_MinClearance = pcbnew.FromMM(0.2); ds.m_ViasMinSize = pcbnew.FromMM(0.6)
    ds.m_MinThroughDrill = pcbnew.FromMM(0.3); ds.m_HoleClearance = pcbnew.FromMM(0.25); ds.m_CopperEdgeClearance = pcbnew.FromMM(0.4)
    ds.SetBoardThickness(pcbnew.FromMM(1.6))
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(pcbnew.FromMM(0.2)); nc.SetTrackWidth(pcbnew.FromMM(0.4)); nc.SetViaDiameter(pcbnew.FromMM(0.8)); nc.SetViaDrill(pcbnew.FromMM(0.4))
    nets = {}
    for p in D.P:
        for n in p["pins"].values():
            if n not in nets: ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    for p in D.P:
        fp = load(p["fp"]); fp.SetReference(p["ref"]); fp.SetValue(p["value"])
        x, y, r = place.PL[p["ref"]]; fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r)
        fp.SetProperty("MPN", p["mpn"]); fp.SetProperty("SimName", p.get("gen") or "")
        if p["dnp"]: fp.SetProperty("Fit", "no (push-pull option)")
        b.Add(fp); tidy_silk(fp)
        if p["ref"] in getattr(place, "OVERHANG", ()):          # outline of an edge connector would be clipped by the board edge
            for g in fp.GraphicalItems():
                if g.GetLayer() == pcbnew.F_SilkS: g.SetLayer(pcbnew.F_Fab)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num == "": continue
            if num not in p["pins"]: raise RuntimeError(f"{p['ref']} pad {num} has no net")
            pad.SetNet(nets[p["pins"][num]])
            if p["ref"] in getattr(place, "SOLID_GND", ()) and p["pins"][num] == "GND": pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        assert {pad.GetNumber() for pad in fp.Pads()} >= set(p["pins"]), (p["ref"], "symbol pin with no pad")
    for net, width, pts, *lay in getattr(place, "PREROUTE", []):      # straight, locked rails so the autorouter cannot unbalance them (optional 4th item "B" = bottom layer)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetLayer(pcbnew.B_Cu if lay else pcbnew.F_Cu)
            t.SetWidth(pcbnew.FromMM(width)); t.SetNet(nets[net]); t.SetLocked(True); b.Add(t)
    pts = outline(place)
    for i in range(len(pts)):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
        s.SetStart(V(*pts[i])); s.SetEnd(V(*pts[(i + 1) % len(pts)])); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
    b.Save(outfile); return b
def check(which):
    D, place = get(which); build(which, f"/tmp/{which}_place.kicad_pcb"); b = pcbnew.LoadBoard(f"/tmp/{which}_place.kicad_pcb")
    polys = {}
    for fp in b.GetFootprints():
        fp.BuildCourtyardCaches(); c = fp.GetCourtyard(pcbnew.F_CrtYd)
        if c.OutlineCount() == 0:
            bb = fp.GetBoundingBox(False, False); c = pcbnew.SHAPE_POLY_SET(); c.NewOutline()
            for x, y in ((bb.GetLeft(), bb.GetTop()), (bb.GetRight(), bb.GetTop()), (bb.GetRight(), bb.GetBottom()), (bb.GetLeft(), bb.GetBottom())): c.Append(x, y)
        polys[fp.GetReference()] = c
    refs = list(polys); bad = 0
    for i in range(len(refs)):
        for j in range(i + 1, len(refs)):
            a = pcbnew.SHAPE_POLY_SET(polys[refs[i]]); a.BooleanIntersection(polys[refs[j]], pcbnew.SHAPE_POLY_SET.PM_FAST)
            if a.OutlineCount() and a.Area() > 1e10: print("OVERLAP", refs[i], refs[j], round(a.Area() / 1e12, 2), "mm2"); bad += 1
    for fp in b.GetFootprints():
        bb = polys[fp.GetReference()].BBox()
        x0, x1, y0, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom()))
        if fp.GetReference() in getattr(place, "OVERHANG", ()): continue      # edge connectors project past the board by design
        if x0 < OX + 0.5 or y0 < OY + 0.5 or x1 > OX + place.BOARD_W - 0.5 or y1 > OY + place.BOARD_H - 0.5:
            print("EDGE", fp.GetReference(), round(x0 - OX, 1), round(x1 - OX, 1), round(y0 - OY, 1), round(y1 - OY, 1)); bad += 1
    print(which, "placement issues:", bad); return bad
def fix_dsn(src, dst):
    """Net classes for the autorouter: signal 0.4 mm, power 0.8 mm, supply input and 12 V feed 1.5 mm, GND left to the pours."""
    import re
    s = open(src).read()
    m = re.search(r'\(class kicad_default "" (.*?)\n      \(circuit', s, re.S)
    nets = m.group(1).split(); pw = [n for n in nets if n in POWER]; sup = [n for n in nets if n in SUPPLY]; sig = [n for n in nets if n not in POWER + SUPPLY and n != "GND"]
    def cls(name, ns, w):
        return (f'    (class {name} {" ".join(ns)}\n      (circuit\n        (use_via Via[0-1]_800:400_um)\n      )\n'
                f'      (rule\n        (width {w})\n        (clearance 250.1)\n      )\n    )\n')
    start = s.rfind("    (class kicad_default", 0, m.end()); end = s.find("\n    )\n", m.end()) + 7
    s = s[:start] + cls("kicad_default", sig, 400) + cls("power", pw, 800) + cls("supply", sup, 1500) + cls("gnd", ["GND"], 800) + s[end:]
    open(dst, "w").write(s); print("signal nets", len(sig), "power nets", len(pw))
def finish(which, placed_routed, ses, out):
    """Import the final session, add GND pours on both layers, make starved GND pads solid, fill."""
    import ses_import, re
    D, place = get(which); b = pcbnew.LoadBoard(placed_routed)
    print("ses import", ses_import.import_ses(b, ses)); gnd = b.FindNet("GND")
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); o = z.Outline(); o.NewOutline()
        for x, y in outline(place): o.Append(V(x, y))
        z.SetLocalClearance(pcbnew.FromMM(0.3)); z.SetMinThickness(pcbnew.FromMM(0.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(pcbnew.FromMM(0.4)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName("GND_" + ("F" if layer == pcbnew.F_Cu else "B")); b.Add(z)
    b.Save(out); b = pcbnew.LoadBoard(out)
    for t in b.GetTracks(): t.SetLocked(False)
    for rep in range(3):
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pcbnew.WriteDRCReport(b, "/tmp/starved.rpt", pcbnew.EDA_UNITS_MILLIMETRES, True)
        hits = re.findall(r"PTH pad (\S+) \[GND\] of (\S+)", "\n".join(k for k in open("/tmp/starved.rpt").read().split("\n[") if k.startswith("starved")))
        if not hits: break
        for num, ref in hits:
            for pad in b.FindFootprintByReference(ref).Pads():
                if pad.GetNumber() == num: pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        print("solid GND pads:", sorted(set(f"{r}.{n}" for n, r in hits)))
    b.Save(out)
def drc(f, rep):
    import re, collections
    b = pcbnew.LoadBoard(f); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f)
    pcbnew.WriteDRCReport(b, rep, pcbnew.EDA_UNITS_MILLIMETRES, True)
    txt = open(rep).read()
    for line in txt.splitlines():
        if line.startswith("**") or "Found" in line: print(line)
    c = collections.Counter(re.findall(r"^\[(\w+)\]", txt, re.M))
    # lib_footprint_* notices compare footprints with the library copies (no global table when headless; edge-connector outlines moved off silk)
    print("by type:", dict(c), "| excluding library-compare notices:", sum(v for k, v in c.items() if not k.startswith("lib_footprint")))
if __name__ == "__main__":
    which, cmd = sys.argv[1], sys.argv[2]
    if cmd == "build": build(which, sys.argv[3])
    elif cmd == "check": sys.exit(1 if check(which) else 0)
    elif cmd == "dsn": b = pcbnew.LoadBoard(sys.argv[3]); assert pcbnew.ExportSpecctraDSN(b, sys.argv[4])
    elif cmd == "fixdsn": fix_dsn(sys.argv[3], sys.argv[4])
    elif cmd == "planeB":
        t = open(sys.argv[3]).read(); t2 = t.replace("(layer B.Cu\n      (type signal)", "(layer B.Cu\n      (type power)", 1); assert t2 != t; open(sys.argv[4], "w").write(t2)
    elif cmd == "lock":
        import ses_import
        b = pcbnew.LoadBoard(sys.argv[3]); print("pass 1", ses_import.import_ses(b, sys.argv[4]))
        for t in b.GetTracks(): t.SetLocked(True)
        b.Save(sys.argv[5]); assert pcbnew.ExportSpecctraDSN(b, sys.argv[6])
    elif cmd == "finish": finish(which, sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == "drc": drc(sys.argv[3], sys.argv[4])
