import pcbnew, json, math
b = pcbnew.LoadBoard('/work/e4/amc21_e4.kicad_pcb'); O = 40
out = {}
inn1 = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.In1_Cu]
out["In1 tracks"] = len(inn1)
# RF copper on B.Cu, and In2 signal copper running under it (In2 is next to B.Cu, not shielded by In1)
RF = ["ANTA","ANTB","AT_IN","AT_OUT","IN","INA","INB","INM","FA","HP_IN","HP_OUT","FEOUT","PIN","SEC","BQ1","E1","B2","B3","BQ2","BQ3","E2","E3","O","O7","POUT","DIST","BUSA","BUSB"] + [f"BUS{i}" for i in range(1,5)] + [f"{p}{i}" for p in ("BO","EO","OC","P","RI","FBI") for i in range(1,9)] + ["PJ1"]
bcu = {}
for t in b.GetTracks():
    n = t.GetNetname().lstrip('/')
    if n in RF and t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.B_Cu: bcu[n] = round(bcu.get(n, 0) + t.GetLength() / 1e6, 1)
out["RF copper on B.Cu (mm)"] = bcu
vias = {}
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        n = t.GetNetname().lstrip('/'); vias[n] = vias.get(n, 0) + 1
out["GND vias"] = vias.get("GND", 0); out["RF vias"] = {n: v for n, v in vias.items() if n in RF}
# T101 core window: any F.Cu copper inside its courtyard other than its own pads?
t1 = b.FindFootprintByReference("T101"); cy = t1.GetCourtyard(pcbnew.F_CrtYd); inside = []
for t in b.GetTracks():
    if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.F_Cu and (cy.Contains(t.GetStart()) or cy.Contains(t.GetEnd())): inside.append(t.GetNetname())
out["T101 F.Cu track ends inside courtyard"] = sorted(set(inside))
# BNC ground pads: zone connection
bnc = {}
for f in b.GetFootprints():
    if "BNC" in f.GetFPIDAsString():
        g = [p for p in f.Pads() if p.GetNetname() == "GND"]
        bnc[f.GetReference()] = (len(g), sorted({str(p.GetLocalZoneConnection()) for p in g}), round(f.GetPosition().x/1e6-O,1))
out["BNC GND pads (count, local zone conn override, x)"] = bnc
# minimum spacing between output-pair RF copper of different outputs (OC/P/EO nets), F.Cu
segs = {}
for t in b.GetTracks():
    n = t.GetNetname().lstrip('/')
    if t.GetClass() != "PCB_VIA" and (n[:1] == "P" and n[1:].isdigit() or n == "PJ1" or n.startswith("OC")):
        o = int(n[1:]) if n[0] == "P" and n != "PJ1" else (1 if n == "PJ1" else int(n[2:]))
        segs.setdefault(o, []).append(t)
def d(a, c):
    return min((pcbnew.VECTOR2I(p) - q).EuclideanNorm() for p in (a.GetStart(), a.GetEnd()) for q in (c.GetStart(), c.GetEnd())) / 1e6
sp = {}
for o in range(1, 8):
    if o in segs and o + 1 in segs: sp[f"OUT{o}-OUT{o+1}"] = round(min(d(a, c) for a in segs[o] for c in segs[o + 1]), 1)
out["closest output-path endpoints between neighbouring outputs (mm)"] = sp
ds = b.GetDesignSettings()
out["board thickness"] = ds.GetBoardThickness() / 1e6
json.dump(out, open('/work/e4/review9.json', 'w'), indent=1); print(json.dumps(out, indent=1))
