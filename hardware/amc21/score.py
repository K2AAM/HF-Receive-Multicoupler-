"""Routing summary for the single board: RF trace lengths, bottom-layer routing, port symmetry. Prints a score (lower is better) on the first line."""
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else "amc21_single.kicad_pcb"); L = {}; B = {}
for t in b.GetTracks():
    if isinstance(t, pcbnew.PCB_VIA): continue
    l = pcbnew.ToMM(t.GetLength()); L[t.GetNetname()] = L.get(t.GetNetname(), 0) + l
    if t.GetLayer() != pcbnew.F_Cu: B[t.GetNetname()] = B.get(t.GetNetname(), 0) + l
RF = ["ANTA", "ANTB", "INA", "INB", "IN", "BYP0", "FA", "BYP1", "FC", "BYP2", "FB", "TP", "S", "B1C", "E1Q", "E2Q", "BUS"]
sig_vias = sum(1 for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() != "GND")
print(round(sum(L.get(k, 0) for k in RF) + 3 * sum(B.values()) + 20 * sig_vias))
print("RF mm:", {k: round(L.get(k, 0)) for k in RF})
print("bottom mm:", {k: round(v, 1) for k, v in B.items()}, "| signal vias:", sig_vias, "| GND vias:", sum(1 for t in b.GetTracks() if isinstance(t, pcbnew.PCB_VIA)) - sig_vias)
for pre in ("B", "E", "PI", "VC", "VR", "OC", "P"): print(" port", pre, sorted({round(L.get(f"{pre}{i}", 0), 2) for i in range(1, 9)}))
