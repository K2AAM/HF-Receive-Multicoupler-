#!/usr/bin/env python3
"""Enlarged, annotated RF-layout review plots of the E.4 board (hardware/amc21/review_plots_e4.py -> img/review_e4_*.png and
amc21_e4_rf_review.pdf). Renders with KiCad 9 (kicad-cli, chroot /opt/q), one image per layer group, then crops and annotates with Pillow.
The annotations say what a reviewer should look at; they are not a pass/fail verdict.
Usage: python3 review_plots_e4.py   (after post_e4.sh)."""
import subprocess, os, re
from PIL import Image, ImageDraw, ImageFont
import place_e4 as P
W = "/opt/q/work/e4"; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img"); PX = 14.0      # pixels per mm
J = None   # filled from dump9.json (KiCad 9 dump of the finished board): footprint and pad positions
def at(a):
    """Annotation anchor: (x, y) board mm, "REF" (footprint origin) or "REF:pad"."""
    if isinstance(a, tuple): return a
    r, _, pn = a.partition(":"); f = J["fps"][r]
    return tuple(f[4][pn][:2]) if pn else (f[0], f[1])
VIEWS = {   # name: ((x0, y0, x1, y1) board mm, title, [(anchor, text, dx, dy)])  dx, dy: label offset in mm
    "front_end": ((0, 40, 76, 216), "Front end: antenna select, bypass, disconnect, pad, clamp, AM / HPF / LPF chain", [
        ("J1", "ANT A BNC: centre on F.Cu; ground pins plated through all four GND layers", 14, -8),
        ("K701", "K701 A/B select", 16, -4), ("K705", "K705 power-off bypass", 16, 0), ("K707", "K707 double-break disconnect", 16, 0),
        ("K702", "K702 10 dB pad", 16, 0), ("K703", "K703 AM band-stop", 16, 0), ("K704", "K704 2 MHz high-pass", 16, 0),
        ((6, 202), "In1.Cu under the whole chain is the unbroken GND plane (not drawn)", -4, 8)]),
    "preamp": ((124, 22, 226, 100), "Preamplifier (TMC A10735-6): T1, Q101 follower, Q102/Q103 push-pull, output to LK3", [
        ("LK1", "LK1: front end -> preamplifier link", -4, -14), ("J2", "J2 test injection pigtail", -8, 12),
        ("T101", "T101: no tracks inside the core outline (GND pour only)", 4, -10), ("R112", "R112 220 ohm, REF and OPT (construction and commissioning)", -14, 9), ("R115", "R115/R116: REF 0R link, OPT 22 ohm", -10, 14),
        ("Q101:2", "Q101 base", -14, -16), ("Q101", "Q101 2N5160", 6, -12),
        ("D101", "D101 between the driver cans", -6, -14), ("D103", "D103 (OPT)", -12, -6), ("D104", "D104 (OPT)", 3, -6),
        ("R108", "R108 / R109 7.5 ohm meet at O", -24, 7), ("LK3", "LK3 on the centre line x = 179.5 mm", -30, 4)]),
    "distribution": ((136, 84, 224, 118), "Distribution line (TMC chassis R1 / R2): symmetric about x = 179.5 mm", [
        ("R190", "R190 12 ohm -> half A (pairs 1, 2)", -34, 5), ("R191", "R191 12 ohm -> half B (pairs 3, 4)", 4, 5),
        ("L309", "Pair 2 feed link", -12, -6), ("L409", "Pair 3 feed link", 2, -6)]),
    "pair2": ((120, 112, 182, 218), "Output pair 2 (OUT 3, OUT 4): the same template is used for all four pairs", [
        ("Q303", "2N3866 OUT 3 (case = collector = GND, clamp bar)", -14, -10), ("R304", "100 ohm base stopper", -16, -6),
        ("D301", "D301 bottom side: across base and emitter (OPT)", -14, 6), ("R312", "47 ohm output resistor", -16, 6),
        ("R310", "2 W emitter resistor", -18, 12), ("FN1", "FN1 fence (optional shield)", 2, -18), ("J21", "OUT 3 BNC", -10, -6)]),
    "supply": ((222, 0, 300, 118), "Supply: pre-regulator, LM337, crowbar, logic rail", [
        ("Q601", "Q601 TIP127 (tab to bracket, insulated)", -40, 4), ("U601", "U601 LM337", -30, 4), ("U602", "U602 L7912", -30, 4),
        ("Q602", "Q602 crowbar SCR", -10, -8), ("D611", "D611 logic-rail clamp", -10, 8), ("FN4", "FN4 fence: preamplifier / supply", 2, 10)]),
}
def render(layers, name):
    subprocess.run(["chroot", "/opt/q", "kicad-cli", "pcb", "export", "svg", "--layers", layers, "--exclude-drawing-sheet", "--page-size-mode", "0",
                    "-o", f"/work/e4/{name}.svg", "/work/e4/amc21_e4.kicad_pcb"], check=True, capture_output=True)
    return open(f"{W}/{name}.svg").read()
def crop(svg, box, name):
    x0, y0, x1, y1 = box; s = re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', f'width="{int((x1 - x0) * PX)}" height="{int((y1 - y0) * PX)}" viewBox="{x0 + 40} {y0 + 40} {x1 - x0} {y1 - y0}"', svg, count=1)
    open(f"/tmp/{name}.svg", "w").write(s); subprocess.run(["rsvg-convert", "-b", "white", f"/tmp/{name}.svg", "-o", f"/tmp/{name}.png"], check=True)
    return Image.open(f"/tmp/{name}.png").convert("RGB")
def main():
    global J
    import json; J = json.load(open(f"{W}/dump9.json"))
    os.makedirs(OUT, exist_ok=True)
    top = render("F.Cu,F.SilkS,F.Fab,Edge.Cuts", "rv_top"); bot = render("B.Cu,In2.Cu,B.SilkS,B.Fab,Edge.Cuts", "rv_bot")
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22); tfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except OSError: font = tfont = ImageFont.load_default()
    pages = []
    for name, ((x0, y0, x1, y1), title, notes) in VIEWS.items():
        a = crop(top, (x0, y0, x1, y1), name + "_t"); b = crop(bot, (x0, y0, x1, y1), name + "_b")
        canvas = Image.new("RGB", (a.size[0] * 2 + 30, a.size[1] + 70), "white"); canvas.paste(a, (0, 70)); canvas.paste(b, (a.size[0] + 30, 70))
        d = ImageDraw.Draw(canvas); d.text((10, 10), title, fill="black", font=tfont)
        d.text((10, 44), "left: top copper, silkscreen, fab   |   right: bottom copper, In2.Cu, bottom silk / fab, seen from the top (In1.Cu = unbroken GND plane, not drawn)", fill=(60, 60, 60), font=font)
        for (anc, t, dx, dy) in notes:
            x, y = at(anc); px, py = (x - x0) * PX, (y - y0) * PX + 70; tx, ty = px + dx * PX, py + dy * PX
            tx = min(max(tx, 4), a.size[0] - 10); ty = min(max(ty, 74), canvas.size[1] - 30)
            d.ellipse((px - 9, py - 9, px + 9, py + 9), outline=(220, 0, 0), width=4); d.line((px, py, tx, ty), fill=(220, 0, 0), width=3)
            tb = d.textbbox((tx, ty), t, font=font)
            if tb[2] > a.size[0] - 4: tx -= tb[2] - (a.size[0] - 4); tb = d.textbbox((tx, ty), t, font=font)
            d.rectangle((tb[0] - 4, tb[1] - 3, tb[2] + 4, tb[3] + 3), fill=(255, 255, 210), outline=(220, 0, 0)); d.text((tx, ty), t, fill=(150, 0, 0), font=font)
        f = os.path.join(OUT, f"review_e4_{name}.png"); canvas.save(f); pages.append(canvas); print("wrote", f, canvas.size)
    pages[0].save(os.path.join(os.path.dirname(OUT), "amc21_e4_rf_review.pdf"), save_all=True, append_images=pages[1:], resolution=150)
if __name__ == "__main__": main()
