"""rc2d: write the intended JLCPCB JLC04161H-3313 stackup into the board's setup block (no copper, footprint or rule change), so that
the Gerber job file carries the real dielectrics instead of KiCad's 0.48 mm defaults.  Values (JLCPCB published 4-layer 1.6 mm
2313/3313 structure): outer Cu 0.035, 3313 prepreg 0.1 mm (er 4.1), inner Cu 0.0175 supplied / 0.0152 finished (0.0152 used),
core 1.265 mm (er 4.6 assumed: JLCPCB does not state the core er for this structure).  Text edit of the .kicad_pcb, idempotent."""
import re, sys
p = sys.argv[1]; s = open(p).read()
if "(stackup" in s: print("stackup already present"); sys.exit(0)
L = lambda n, body: f'\t\t\t(layer "{n}"\n\t\t\t\t{body}\n\t\t\t)\n'
st = "\t\t(stackup\n"
st += L("F.SilkS", '(type "Top Silk Screen")') + L("F.Paste", '(type "Top Solder Paste")') + L("F.Mask", '(type "Top Solder Mask")\n\t\t\t\t(thickness 0.01)')
st += L("F.Cu", '(type "copper")\n\t\t\t\t(thickness 0.035)')
st += L("dielectric 1", '(type "prepreg")\n\t\t\t\t(color "FR4 natural")\n\t\t\t\t(thickness 0.1)\n\t\t\t\t(material "3313 (JLC04161H-3313)")\n\t\t\t\t(epsilon_r 4.1)\n\t\t\t\t(loss_tangent 0.02)')
st += L("In1.Cu", '(type "copper")\n\t\t\t\t(thickness 0.0152)')
st += L("dielectric 2", '(type "core")\n\t\t\t\t(color "FR4 natural")\n\t\t\t\t(thickness 1.265)\n\t\t\t\t(material "FR4 core (JLC04161H-3313)")\n\t\t\t\t(epsilon_r 4.6)\n\t\t\t\t(loss_tangent 0.02)')
st += L("In2.Cu", '(type "copper")\n\t\t\t\t(thickness 0.0152)')
st += L("dielectric 3", '(type "prepreg")\n\t\t\t\t(color "FR4 natural")\n\t\t\t\t(thickness 0.1)\n\t\t\t\t(material "3313 (JLC04161H-3313)")\n\t\t\t\t(epsilon_r 4.1)\n\t\t\t\t(loss_tangent 0.02)')
st += L("B.Cu", '(type "copper")\n\t\t\t\t(thickness 0.035)')
st += L("B.Mask", '(type "Bottom Solder Mask")\n\t\t\t\t(thickness 0.01)') + L("B.Paste", '(type "Bottom Solder Paste")') + L("B.SilkS", '(type "Bottom Silk Screen")')
st += '\t\t\t(copper_finish "HAL lead-free")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'
s = s.replace("\t(setup\n", "\t(setup\n" + st, 1); open(p, "w").write(s); print("stackup written")
