"""Move footprints on a routed board (KiCad 7 python). Usage: move_fp.py in out REF:x:y:rot ...  (board mm). Copper that served the old
positions is removed afterwards by prune.py and the new pads are joined by fixroute.py."""
import sys, pcbnew
from layout import V
b = pcbnew.LoadBoard(sys.argv[1])
for spec in sys.argv[3:]:
    ref, x, y, rot = spec.split(":"); f = b.FindFootprintByReference(ref); f.SetPosition(V(float(x), float(y))); f.SetOrientationDegrees(float(rot))
    print("moved", ref, x, y, rot)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(sys.argv[2])
