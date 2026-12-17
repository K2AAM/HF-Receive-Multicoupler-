"""rc2c: export routed copper (segments, vias, pads) of the RF signal nets from the board for the tapped-line model (sim/tmc/tapped_rc2c.py).
Run with KiCad 9 python:  chroot /opt/q python3 /work/e4c/rfgeo_e4.py <board> <out.json>"""
import pcbnew, json, re, sys
b = pcbnew.LoadBoard(sys.argv[1])
WANT = re.compile(r"(BUS[1-4AB]|DIST|O|O7|POUT|P[1-8]|PJ1|OC[1-8]|RI[1-8]|FEOUT|PIN|TP1)")
segs, vias, pads = [], [], []
for t in b.GetTracks():
    n = t.GetNetname().lstrip('/')
    if not WANT.fullmatch(n): continue
    if t.GetClass() == 'PCB_VIA': vias.append(dict(net=n, x=t.GetPosition().x/1e6, y=t.GetPosition().y/1e6))
    else: segs.append(dict(net=n, x1=t.GetStart().x/1e6, y1=t.GetStart().y/1e6, x2=t.GetEnd().x/1e6, y2=t.GetEnd().y/1e6, w=t.GetWidth()/1e6, layer=pcbnew.LayerName(t.GetLayer())))
for f in b.GetFootprints():
    for p in f.Pads():
        n = p.GetNetname().lstrip('/')
        if WANT.fullmatch(n): pads.append(dict(ref=f.GetReference(), pin=p.GetNumber(), net=n, x=p.GetPosition().x/1e6, y=p.GetPosition().y/1e6, r=max(p.GetSize().x, p.GetSize().y)/2e6))
json.dump(dict(board=sys.argv[1], segs=segs, vias=vias, pads=pads), open(sys.argv[2], 'w'), indent=0)
print(len(segs), "segments", len(vias), "vias", len(pads), "pads")
