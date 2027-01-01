"""Παρουσίαση προτάσεων.  python proposals.py brand.json out_dir concept_a.py concept_b.py concept_c.py"""
import sys
from pathlib import Path
from reportlab.pdfgen import canvas
from logokit import *
from common import *
brand, out = load_brand(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
C = brand["colors"]; W, H = 1190, 842; paper, dark = C["paper"]["hex"], C["dark"]["hex"]
B, BB = pdf_font(brand["fonts"]["body"]["name"], 400), pdf_font(brand["fonts"]["body"]["name"], 700)
pdf = out/"protaseis-logotypou.pdf"; c = canvas.Canvas(str(pdf), pagesize=(W, H)); c.setTitle(f"{brand['name']}: προτάσεις λογοτύπου")
def box(x, y, w, h, col): c.setFillColor(HexColor(col)); c.rect(x, y, w, h, stroke=0, fill=1)
L = []
for i, f in enumerate(sys.argv[3:]):
    lg = load_concept(f, brand); L.append(lg); k = "ΑΒΓΔΕ"[i]; ink = C["ink"]["hex"]
    ov = lg.horizontal().overlap()
    if ov > .02: print(f"ΠΡΟΣΟΧΗ {f}: σχήματα διαφορετικού χρώματος καλύπτονται ({ov:.0%}). Στη μονόχρωμη έκδοση θα ενωθούν.")
    box(0, 0, W, H, paper)
    draw(c, lg.horizontal(), 90, 400, 600, 340, brand["light"])
    x = 780; box(x, 421, 410, 421, dark); draw(c, lg.stacked(bool(lg.tagline)), x+75, 500, 260, 262, brand["ondark"])
    box(x, 0, 410, 421, C["primary"]["hex"]); m = "#FFFFFF" if contrast("#FFFFFF", C["primary"]["hex"]) >= contrast(dark, C["primary"]["hex"]) else dark
    draw(c, lg.icon.mono(), x+125, 130, 160, 160, {"ink": m})
    c.setFillColor(HexColor(ink)); c.setFont(BB, 24); c.drawString(60, 268, f"{k}. {lg.title}")
    para(c, lg.idea, 60, 250, 400, B, 13, ink, 1.5)
    draw(c, lg.horizontal().mono(), 510, 225, 210, 60, {"ink": "#000000"})
    xx = 510
    for s in (64, 32, 16): draw(c, lg.icon, xx, 130, s, s, brand["light"]); xx += s+26
    wd = 90; draw(c, lg.horizontal(), 510, 78, wd, 30, brand["light"], "left")
    c.setFont(B, 9); c.setFillColor(HexColor(ink)); c.drawString(510, 52, "Μονόχρωμο, εικονίδιο 64/32/16 px, μικρή χρήση"); c.showPage()
box(0, 0, W, H, paper); n = len(L); cw = (W-120)/n
for i, lg in enumerate(L):
    x = 60+i*cw; draw(c, lg.stacked(), x+35, 380, cw-70, 300, brand["light"]); draw(c, lg.icon.mono(), x+cw/2-25, 250, 50, 50, {"ink": C["ink"]["hex"]})
    c.setFont(BB, 15); c.setFillColor(HexColor(C["ink"]["hex"])); c.drawCentredString(x+cw/2, 170, f"{'ΑΒΓΔΕ'[i]}. {lg.title}")
c.showPage(); c.save(); pdf_png(pdf, out/"protasi", 90); print(*sorted(str(p) for p in out.iterdir()), sep="\n")
