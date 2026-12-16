"""Second stage of the KiCad 9 refresh, in a fresh process: schematic values / DNP, hidden fields, net names, starved-thermal pads, zone refill."""
import sys, os, pcbnew
HERE = os.path.dirname(os.path.abspath(sys.argv[1])); dst = sys.argv[2]; b = pcbnew.LoadBoard(sys.argv[1])
# values, DNP flags and net names exactly as the schematic has them (schematic parity), part-number fields hidden on silk
import json, re
parts = json.load(open(os.path.join(HERE, "parts.json")))
names = set(re.findall(r'\(net \(code "\d+"\) \(name "([^"]*)"', open(os.path.join(HERE, "amc21_e4.net")).read()))
b.BuildListOfNets()
for ref in parts:
    fp = b.FindFootprintByReference(ref)
    if fp is None: continue
    p = parts.get(ref)
    if p: fp.SetValue(p["value"]); fp.SetDNP(bool(p["dnp"])); fp.SetExcludedFromBOM(False)
    for f in fp.GetFields():
        if f.GetName() != "Reference" and f.IsVisible(): f.SetVisible(False)
for n in list(b.GetNetInfo().NetsByName().values()):
    nm = n.GetNetname()
    if nm and nm not in names and "/" + nm in names: n.SetNetname("/" + nm)
# pads that DRC reported as starved thermal reliefs (file written by post_e4.sh from a first DRC pass) get a solid zone connection
sf = os.path.join(HERE, "starved.txt")
if os.path.exists(sf):
    for line in open(sf):
        ref, num = line.split()
        fp = b.FindFootprintByReference(ref)
        for pd in fp.Pads():
            if pd.GetNumber() == num: pd.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL); print("solid zone connection:", ref, num)
b.BuildConnectivity()
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
b.Save(dst)

# TO-220 column at the right edge: the KiCad 9 library puts the reference on the tab outline for Q601 / U601; use U602's (clear) placement
ref = b.FindFootprintByReference("U602"); off = ref.Reference().GetPosition() - ref.GetPosition()
for r in ("Q601", "U601"):
    fp = b.FindFootprintByReference(r); fp.Reference().SetPosition(fp.GetPosition() + off); fp.Reference().SetTextAngle(ref.Reference().GetTextAngle())
b.Save(dst)
