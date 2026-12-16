"""Board against schematic: every pad's net in the .kicad_pcb must equal the net of that pin in the netlist
exported from the schematic, every schematic pin must have a pad, and nothing may be left unrouted.
Usage: /usr/bin/python3 check_pcb.py"""
import re, sys, pcbnew
bad = 0
for n in (sys.argv[1] if len(sys.argv) > 1 else "amc21_single",):
    txt = open(n + ".net").read(); pin_net = {}
    for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\(net \(code|\Z)', txt, re.S):
        for ref, pin in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)): pin_net[(ref, pin)] = m.group(1).lstrip("/")
    b = pcbnew.LoadBoard(n + ".kicad_pcb"); seen = set()
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNumber() == "": continue          # unplated mechanical holes
            k = (fp.GetReference(), pad.GetNumber()); seen.add(k)
            if pin_net.get(k) != pad.GetNetname(): print("MISMATCH", n, k, "board:", pad.GetNetname(), "schematic:", pin_net.get(k)); bad += 1
    for k in set(pin_net) - seen: print("NO PAD", n, k); bad += 1
    b.BuildConnectivity(); un = b.GetConnectivity().GetUnconnectedCount(False)
    if un: print("UNROUTED", n, un); bad += un
    print(f"{n}: {len(seen)} pads checked against {len(pin_net)} schematic pins, unrouted connections {un}")
print("RESULT:", "PASS" if not bad else f"FAIL ({bad})")
sys.exit(1 if bad else 0)
