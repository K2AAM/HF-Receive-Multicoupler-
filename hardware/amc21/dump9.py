"""Dump footprint and pad positions, per-net routed length / vias / layers and zone areas of the finished board to JSON (KiCad 9 python)."""
import sys, pcbnew, json
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else '/work/e4/amc21_e4.kicad_pcb'); O = 40.0
fps = {f.GetReference(): [round(f.GetPosition().x / 1e6 - O, 2), round(f.GetPosition().y / 1e6 - O, 2), f.GetOrientationDegrees(), f.GetLayer(),
        {p.GetNumber(): [round(p.GetPosition().x / 1e6 - O, 2), round(p.GetPosition().y / 1e6 - O, 2), p.GetNetname().lstrip('/')] for p in f.Pads() if p.GetNumber()}] for f in b.GetFootprints()}
nets = {}
for t in b.GetTracks():
    n = t.GetNetname().lstrip('/'); e = nets.setdefault(n, {"len": 0.0, "vias": 0, "layers": {}})
    if t.GetClass() == "PCB_VIA": e["vias"] += 1
    else:
        L = t.GetLength() / 1e6; e["len"] += L; ln = b.GetLayerName(t.GetLayer()); e["layers"][ln] = round(e["layers"].get(ln, 0) + L, 2)
for e in nets.values(): e["len"] = round(e["len"], 2)
zones = [(z.GetNetname(), b.GetLayerName(z.GetLayer()), round(z.GetFilledArea() / 1e12, 1)) for z in b.Zones()]
bb = b.GetBoardEdgesBoundingBox(); edge = [bb.GetLeft() / 1e6 - O, bb.GetTop() / 1e6 - O, bb.GetRight() / 1e6 - O, bb.GetBottom() / 1e6 - O]
st = [(v.GetPosition().x, v.GetPosition().y) for v in b.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname().lstrip("/") == "GND"]
json.dump({"edge": edge, "gnd_vias": len(st), "fps": fps, "nets": nets, "zones": zones}, open(sys.argv[2] if len(sys.argv) > 2 else '/work/e4/dump9.json', 'w'), indent=0)
print(len(fps), len(nets), zones)
