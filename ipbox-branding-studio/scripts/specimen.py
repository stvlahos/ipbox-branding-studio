"""Το όνομα σε όλες τις γραμματοσειρές.  python specimen.py "Όνομα" out.png [--upper] [--weight 600] [--fonts A,B]"""
import argparse, tempfile
from pathlib import Path
from logokit import *
from common import png
a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("out"); a.add_argument("--upper", action="store_true")
a.add_argument("--weight", type=int, default=600); a.add_argument("--fonts"); a = a.parse_args()
s = upper(a.name) if a.upper else a.name
names = a.fonts.split(",") if a.fonts else sorted(f.stem for f in FONTS.glob("*.ttf"))
items = Art(); COL = 760; ROW = 150
for i, n in enumerate(names):
    w = Art((text(s, n, a.weight, 64), "ink")); w = w.scale(min(1, (COL-60)/w.w)); x, y = (i % 2)*COL, (i//2)*ROW
    items = items + w.move(x, y) + Art((text(n, "Manrope", 500, 15), "accent")).move(x, y+48)
f = Path(tempfile.mkdtemp())/"s.svg"; f.write_text(items.svg({"ink": "#111", "accent": "#777", "primary": "#111"}, 40, "#fff"), "utf-8"); png(f, a.out, 1500); print(a.out)
