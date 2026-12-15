"""Render a rectangle of a board (top copper, top silk, fab outlines, edge) to PNG. Board coordinates in mm, origin at the board corner.
Usage: /usr/bin/python3 crop.py board.kicad_pcb out.png x0 y0 x1 y1 [title]"""
import sys, subprocess, re, io, cairosvg
from PIL import Image, ImageDraw
board, out, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7]); title = sys.argv[7] if len(sys.argv) > 7 else ""
svg = "/tmp/crop.svg"; OX = OY = 40.0; S = 30       # px per mm
subprocess.run(["kicad-cli", "pcb", "export", "svg", "--layers", "F.Cu,F.SilkS,F.Fab,Edge.Cuts", "--page-size-mode", "0", "--exclude-drawing-sheet", "-o", svg, board], check=True, capture_output=True)
t = open(svg).read(); m = re.search(r'viewBox="([-0-9. ]+)"', t); vb = list(map(float, m.group(1).split()))
png = cairosvg.svg2png(bytestring=t.encode(), background_color="white", scale=S*vb[2]/float(re.search(r'width="([0-9.]+)', t).group(1)) if False else None, output_width=int(vb[2]*S))
im = Image.open(io.BytesIO(png)).convert("RGB"); px = lambda v, o: int(round((v + o)*S))
im = im.crop((px(x0, OX - vb[0]), px(y0, OY - vb[1]), px(x1, OX - vb[0]), px(y1, OY - vb[1])))
if title:
    d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, 26), fill="white"); d.text((6, 6), title, fill="black")
im.save(out); print(out, im.size)
