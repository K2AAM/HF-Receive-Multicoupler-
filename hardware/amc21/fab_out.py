"""Fabrication outputs and copper images from the routed board. Run with /usr/bin/python3 (KiCad 7 pcbnew).
Usage: /usr/bin/python3 fab_out.py REV [outdir]     e.g.  fab_out.py E2     -> fab/amc21_single-*.g*, drill files and maps, position file, fab/amc21_single_revE2_gerbers.zip, img/*.png"""
import sys, os, glob, subprocess, zipfile, io, re, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); N = "amc21_single"; REV = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "fab"); IMG = os.path.join(HERE, "img") if len(sys.argv) <= 2 else OUT
os.makedirs(OUT, exist_ok=True); brd = os.path.join(HERE, N + ".kicad_pcb")
for f in glob.glob(os.path.join(OUT, N + "-*")): os.remove(f)
b = pcbnew.LoadBoard(brd); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pc = pcbnew.PLOT_CONTROLLER(b); po = pc.GetPlotOptions(); po.SetOutputDirectory(OUT); po.SetUseGerberProtelExtensions(True); po.SetUseGerberX2format(True); po.SetIncludeGerberNetlistInfo(True); po.SetCreateGerberJobFile(True)
po.SetSubtractMaskFromSilk(False); po.SetPlotFrameRef(False); po.SetUseAuxOrigin(False); po.SetDrillMarksType(pcbnew.DRILL_MARKS_NO_DRILL_SHAPE)
jw = pcbnew.GERBER_JOBFILE_WRITER(b)
for name, lid in (("F_Cu", pcbnew.F_Cu), ("B_Cu", pcbnew.B_Cu), ("F_Mask", pcbnew.F_Mask), ("B_Mask", pcbnew.B_Mask), ("F_Silkscreen", pcbnew.F_SilkS), ("B_Silkscreen", pcbnew.B_SilkS), ("Edge_Cuts", pcbnew.Edge_Cuts)):
    pc.SetLayer(lid); pc.OpenPlotfile(name, pcbnew.PLOT_FORMAT_GERBER, name); pc.PlotLayer(); jw.AddGbrFile(lid, os.path.basename(pc.GetPlotFileName()))
pc.ClosePlot(); jw.CreateJobFile(os.path.join(OUT, N + "-job.gbrjob"))
dw = pcbnew.EXCELLON_WRITER(b); dw.SetFormat(True); dw.SetOptions(False, False, pcbnew.VECTOR2I(0, 0), False); dw.SetMapFileFormat(pcbnew.PLOT_FORMAT_PDF); dw.CreateDrillandMapFilesSet(OUT, True, True)
subprocess.run(["kicad-cli", "pcb", "export", "pos", "-o", os.path.join(OUT, N + "-pos.csv"), "--format", "csv", "--units", "mm", brd], check=True, capture_output=True)
z = os.path.join(OUT, f"{N}_rev{REV}_gerbers.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(os.path.join(OUT, N + "-*"))):
        if f.endswith((".gbl", ".gbs", ".gbo", ".gm1", ".gtl", ".gts", ".gto", ".gbrjob", ".drl")): zf.write(f, os.path.basename(f))
print("fabrication files:", sorted(os.path.basename(f) for f in glob.glob(os.path.join(OUT, N + "*"))))
import cairosvg
for side, layers, mirror in (("front", "F.Cu,F.SilkS,Edge.Cuts", False), ("back", "B.Cu,B.SilkS,Edge.Cuts", True)):
    svg = f"/tmp/{N}_{side}.svg"; subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", layers, "--page-size-mode", "2", "--exclude-drawing-sheet"] + (["--mirror"] if mirror else []) + ["-o", svg, brd], check=True, capture_output=True)
    cairosvg.svg2png(url=svg, write_to=os.path.join(IMG, f"{N}_{side}.png"), background_color="white", output_width=2400)
print("images written")
