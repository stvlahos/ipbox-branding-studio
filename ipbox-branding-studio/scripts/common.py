import json, sys, importlib.util, tempfile, subprocess, shutil
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.lib.colors import HexColor, CMYKColor
from logokit import FONTS

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def cmyk(h):
    r, g, b = (v/255 for v in rgb(h)); k = 1-max(r, g, b)
    if k > .995: return (0, 0, 0, 100)
    return tuple(round(100*v) for v in ((1-r-k)/(1-k), (1-g-k)/(1-k), (1-b-k)/(1-k), k))
def lum(h):
    f = lambda v: v/12.92 if v <= .03928 else ((v+.055)/1.055)**2.4
    r, g, b = (f(v/255) for v in rgb(h)); return .2126*r+.7152*g+.0722*b
def contrast(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x+.05)/(y+.05)

def load_brand(p):
    b = json.loads(Path(p).read_text("utf-8")); c = b["colors"]
    for r in ("primary", "accent", "ink", "paper", "dark"):
        if r not in c: raise SystemExit(f"brand.json: λείπει colors.{r}")
        q = rgb(c[r]["hex"])                       # σχεδόν μαύρα: σκέτο μαύρο για γράμματα, πλούσιο μαύρο για επιφάνειες
        c[r].setdefault("cmyk", ((0, 0, 0, 100) if r == "ink" else (40, 30, 30, 100)) if max(q) < 48 and max(q)-min(q) < 16 else cmyk(c[r]["hex"]))
    c["dark"].setdefault("on", {})
    b["light"] = {r: c[r]["hex"] for r in ("primary", "accent", "ink")}
    b["ondark"] = {r: c["dark"]["on"].get(r, c["paper"]["hex"] if r == "ink" else c[r]["hex"]) for r in b["light"]}
    b["cmykmap"] = {r: CMYKColor(*(v/100 for v in c[r]["cmyk"])) for r in b["light"]}
    return b

def load_concept(p, brand):
    sys.path.insert(0, str(Path(__file__).parent))
    s = importlib.util.spec_from_file_location("concept_"+Path(p).stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m.build(brand)

_cache = Path(tempfile.gettempdir())/"brandkit-fonts"
def pdf_font(name, weight=400):
    """Στατικό στιγμιότυπο της μεταβλητής γραμματοσειράς, ενσωματώσιμο σε PDF."""
    key = f"{name}-{weight}"
    if key in pdfmetrics.getRegisteredFontNames(): return key
    f = _cache/f"{key}.ttf"
    if not f.exists():
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        _cache.mkdir(exist_ok=True); t = TTFont(FONTS/f"{name}.ttf")
        if "fvar" in t:
            ax = {a.axisTag: a.defaultValue for a in t["fvar"].axes}
            w = next((a for a in t["fvar"].axes if a.axisTag == "wght"), None)
            if w: ax["wght"] = max(w.minValue, min(w.maxValue, weight))
            t = instantiateVariableFont(t, ax)
        for r in t['name'].names:   # μοναδικό όνομα ανά βάρος, αλλιώς τα PDF μπερδεύουν κανονικά και έντονα
            if r.nameID in (1, 4, 6, 16): r.string = key
        t.save(f)
    pdfmetrics.registerFont(RLFont(key, str(f))); return key

def para(c, s, x, y, w, font, size, color, lead=1.4):
    """Κείμενο με αναδίπλωση. y = κορυφή. Επιστρέφει το νέο y."""
    c.setFont(font, size); c.setFillColor(HexColor(color)); line = ""; y -= size
    for word in s.split():
        t = (line+" "+word).strip()
        if line and pdfmetrics.stringWidth(t, font, size) > w: c.drawString(x, y, line); y -= size*lead; line = word
        else: line = t
    c.drawString(x, y, line); return y-size*(lead-1)

def png(svg, out, width=None, height=None):
    if not shutil.which("rsvg-convert"):                       # χωρίς rsvg (π.χ. Windows): resvg-py
        import resvg_py
        from PIL import Image
        import io
        k = {"width": int(width)} if width else {"height": int(height)} if height else {}
        im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_path=str(svg), **k)))).convert("RGBA")
        if width and height and im.size != (int(width), int(height)): im = im.resize((int(width), int(height)))
        im.save(out); return
    a = ["rsvg-convert", str(svg), "-o", str(out), "--keep-aspect-ratio"]
    if width: a += ["-w", str(width)]
    if height: a += ["-h", str(height)]
    subprocess.run(a, check=True)
def pdf_png(pdf, stem, dpi=80):
    if not shutil.which("pdftoppm"):                           # χωρίς poppler: pypdfium2
        import pypdfium2
        d = pypdfium2.PdfDocument(str(pdf)); z = len(str(len(d)))
        for i in range(len(d)): d[i].render(scale=dpi/72).to_pil().save(f"{stem}-{i+1:0{z}d}.png")
        return
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(stem)], check=True)
