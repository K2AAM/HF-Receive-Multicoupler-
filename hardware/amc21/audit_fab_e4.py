"""Fabrication-readiness audit data from the released board (KiCad 9 pcbnew). Run inside the KiCad 9 environment:
   python3 audit_fab_e4.py amc21_e4.kicad_pcb > audit_fab_e4.json.  Reads only; writes nothing to the board."""
import sys, json, collections, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = lambda v: round(v / 1e6, 4)
out = {}
bb = b.GetBoardEdgesBoundingBox(); out["outline_mm"] = [mm(bb.GetWidth()), mm(bb.GetHeight())]
out["copper_layers"] = b.GetCopperLayerCount(); ds = b.GetDesignSettings(); out["board_thickness_mm"] = mm(ds.GetBoardThickness())
out["stackup"] = "see the (stackup) block of the .kicad_pcb file"
tw = collections.defaultdict(lambda: 1e9); tracks = vias = 0; vsz = collections.Counter(); netw = collections.defaultdict(lambda: 1e9)
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        vias += 1; vsz[(mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue()))] += 1
    else:
        tracks += 1; L = b.GetLayerName(t.GetLayer()); tw[L] = min(tw[L], mm(t.GetWidth())); n = t.GetNetname(); netw[n] = min(netw[n], mm(t.GetWidth()))
out["tracks"] = tracks; out["vias"] = vias; out["min_track_by_layer"] = dict(tw); out["via_sizes"] = {f"{k[0]}/{k[1]}": v for k, v in vsz.items()}
out["min_track_by_net_selected"] = {n: w for n, w in netw.items() if any(s in n for s in ("VM", "RNEG", "PRE", "GND", "AC", "VREG", "VLOG", "RNF", "RAW", "VLIN"))}
drills = collections.Counter(); ann = []; npth = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            d = mm(p.GetDrillSize().x); drills[(d, "NPTH" if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH")] += 1
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                s = min(mm(p.GetSize(pcbnew.F_Cu).x), mm(p.GetSize(pcbnew.F_Cu).y)); ann.append((round((s - d) / 2, 3), f.GetReference(), p.GetNumber(), d, s))
            else: npth.append((f.GetReference(), d, mm(p.GetPosition().x), mm(p.GetPosition().y)))
ann.sort(); out["drills"] = {f"{k[0]} {k[1]}": v for k, v in sorted(drills.items())}; out["min_annular_pads"] = ann[:12]
out["npth"] = npth
out["mounting"] = [(f.GetReference(), f.GetFPIDAsString(), mm(f.GetPosition().x), mm(f.GetPosition().y), [(p.GetNumber(), mm(p.GetDrillSize().x), mm(p.GetSize(pcbnew.F_Cu).x), p.GetNetname()) for p in f.Pads()]) for f in b.GetFootprints() if f.GetReference().startswith(("MH", "HB", "H"))]
zs = []
for z in b.Zones():
    for L in z.GetLayerSet().Seq():
        try: n = z.GetFilledPolysList(L).OutlineCount()
        except Exception: n = -1
        zs.append((z.GetNetname(), b.GetLayerName(L), n, round(z.GetFilledArea() / 1e12, 1) if hasattr(z, "GetFilledArea") else None))
out["zones"] = zs
out["fp_count"] = len(b.GetFootprints())
out["fp_heights_not_available"] = True
json.dump(out, sys.stdout, indent=1, default=str)
