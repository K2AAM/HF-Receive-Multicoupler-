"""Replace named footprints on a routed board with their current design_e4 footprint, place them from place_e4 (including bottom-side
mounting), keep nets from design_e4. Tracks that served the old position become dangling and are removed by dangle.py; the new pads are
then joined by fixroute.py. Usage: /usr/bin/python3 swap_fp.py in.kicad_pcb out.kicad_pcb REF[,REF...]"""
import sys, pcbnew, design_e4 as DES, place_e4 as P
from layout import load, V
b = pcbnew.LoadBoard(sys.argv[1]); refs = sys.argv[3].split(","); parts = {p["ref"]: p for p in DES.D.P}; nets = b.GetNetsByName()
def net(n): return nets[n] if n in nets else nets["/" + n]
new = {r: load(parts[r]["fp"]) for r in refs}          # load every library footprint before the first Remove (later swig lookups can come back untyped)
olds = [b.FindFootprintByReference(r) for r in refs]
for r, old in zip(refs, olds):
    p = parts[r]; b.Remove(old)
    fp = new[r]; fp.SetReference(r); fp.SetValue(p["value"]); x, y, rot = P.PL[r]
    b.Add(fp); fp.SetPosition(V(x, y))
    if r in P.BOTTOM: fp.Flip(V(x, y), False)
    fp.SetOrientationDegrees(rot); fp.SetProperty("MPN", p["mpn"]); fp.SetProperty("SimName", p.get("gen") or "")
    if p["dnp"]: fp.SetProperty("Fit", "no (option)")
    for pad in fp.Pads():
        if pad.GetNumber(): pad.SetNet(net(p["pins"][pad.GetNumber()]))
    print(r, p["fp"], [(pd.GetNumber(), pd.GetNetname(), round(pd.GetPosition().x / 1e6 - 40, 2), round(pd.GetPosition().y / 1e6 - 40, 2)) for pd in fp.Pads()])
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
