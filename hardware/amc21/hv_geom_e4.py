import pcbnew, json
b=pcbnew.LoadBoard("amc21_e4.kicad_pcb"); out=[]
HV={'/AC1','/AC2','/ACF','/RNEG','/RNF','/PRE','/PREB','/QE'}
def add(item, layer, net, kind):
    ps=pcbnew.SHAPE_POLY_SET()
    try: item.TransformShapeToPolygon(ps, layer, 0, 5000, pcbnew.ERROR_INSIDE)
    except Exception as e: return
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i); out.append(dict(L=b.GetLayerName(layer), net=net, k=kind, ref=getattr(item,'_ref',''), p=[(o.CPoint(j).x/1e6,o.CPoint(j).y/1e6) for j in range(o.PointCount())]))
for L in (pcbnew.F_Cu, pcbnew.B_Cu):
    for t in b.GetTracks():
        if t.IsOnLayer(L): add(t, L, t.GetNetname(), "via" if t.GetClass()=="PCB_VIA" else "track")
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(L):
                p._ref=f.GetReference()+":"+p.GetNumber(); add(p, L, p.GetNetname(), "pad")
    for z in b.Zones():
        if z.IsOnLayer(L):
            fp=z.GetFilledPolysList(L)
            for i in range(fp.OutlineCount()):
                o=fp.Outline(i); out.append(dict(L=b.GetLayerName(L), net=z.GetNetname(), k="zone", ref="", p=[(o.CPoint(j).x/1e6,o.CPoint(j).y/1e6) for j in range(o.PointCount())]))
json.dump(out, open("geom.json","w"))
print(len(out))
