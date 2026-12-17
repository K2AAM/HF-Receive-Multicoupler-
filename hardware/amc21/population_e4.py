#!/usr/bin/env python3
"""Population map for the two assemblies (rc2) -> amc21_e4_population.pdf. One A3 page per assembly and side: every footprint drawn at
its board position (dump9.json, KiCad 9 dump of the released board) labelled with reference and ASSEMBLY value; parts that differ
between REF and OPT in orange, positions left empty in grey, R112 / R115 / R116 boxed in red. A placement aid, not a fabrication drawing."""
import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import design_e4 as d
from make_bom_e4 import opt_changes, ref_state
J = json.load(open("dump9.json")); E = J["edge"]; P = {p["ref"]: p for p in d.D.P}
KEY = ("R112", "R115", "R116")
with PdfPages("amc21_e4_population.pdf") as pdf:
    for name, fn in (("OPT (initial prototype)", opt_changes), ("REF (TMC control)", ref_state)):
        for side in (0, 1):
            fig, ax = plt.subplots(figsize=(16.5, 11.7)); ax.set_aspect("equal")
            ax.add_patch(plt.Rectangle((E[0], E[1]), E[2] - E[0], E[3] - E[1], fill=False, lw=1.2))
            for ref, f in J["fps"].items():
                if f[3] != side or ref.startswith(("MH", "HB")): continue
                p = P.get(ref)
                if p is None: fit, v, diff = True, "", False
                else:
                    fit, v = fn(p)[:2]; r = ref_state(p); o = opt_changes(p); diff = (r[0], r[1]) != (o[0], o[1])
                col = "0.6" if not fit else ("tab:orange" if diff else "black")
                txt = f"{ref}\n{v if fit else 'empty'}"
                kw = dict(bbox=dict(boxstyle="square,pad=0.2", ec="red", fc="none", lw=1.5)) if ref in KEY else {}
                ax.text(f[0], f[1], txt, ha="center", va="center", fontsize=3.6 if ref not in KEY else 6, color=col, **kw)
            ax.set_xlim(E[0] - 3, E[2] + 3); ax.set_ylim(E[3] + 3, E[1] - 3)
            if side: ax.invert_xaxis()
            ax.set_title(f"AMC-21 rev E.4 rc2 - population map - {name} - {'TOP' if side == 0 else 'BOTTOM (seen from below)'}\n"
                         "black: same in REF and OPT; orange: differs between assemblies; grey: leave empty; red box: R112 220 ohm both, R115/R116 REF 0R / OPT 47 ohm (rc2c). "
                         "Placement aid only - not a fabrication drawing; fabrication not authorised.", fontsize=9)
            ax.set_xlabel("mm (board coordinates)"); pdf.savefig(fig); plt.close(fig)
print("wrote amc21_e4_population.pdf")
