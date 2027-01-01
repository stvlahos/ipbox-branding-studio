"""Σκηνή: μία σύνθεση που βγαίνει ίδια σε SVG, PNG, PDF (RGB ή CMYK). Τα κείμενα γίνονται περιγράμματα."""
import tempfile, functools, base64, io
from pathlib import Path
import pathops
import uharfbuzz as hb
from fontTools.pens.transformPen import TransformPen
from reportlab.pdfgen import canvas as rl
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from PIL import Image
from logokit import P, Art, rect, _RL, _font
from common import HexColor, CMYKColor, cmyk, contrast, png

@functools.lru_cache(None)
def _adv(s, font, weight):
    f, upem = _font(font, {"wght": weight}); b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b, {"kern": True, "lnum": True})
    return sum(p.x_advance for p in b.glyph_positions)/upem

def line(s, x, y, font, weight, size):
    f, upem = _font(font, {"wght": weight}); b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b, {"kern": True, "lnum": True})
    p = pathops.Path(); pen = p.getPen(glyphSet=None); k = size/upem
    for i, q in zip(b.glyph_infos, b.glyph_positions):
        if i.codepoint == 0: raise SystemExit(f"Η {font} δεν έχει κάποιον χαρακτήρα του «{s}»")
        f.draw_glyph_with_pen(i.codepoint, TransformPen(pen, (k, 0, 0, -k, x+q.x_offset*k, y-q.y_offset*k))); x += q.x_advance*k
    return P(p)

def wrap(s, w, font, weight, size):
    L = _wrap(s, w, font, weight, size)
    if weight >= 600 and len(L) > 1 and "\n" not in s:      # τίτλοι: ίσες γραμμές, χωρίς μία λέξη μόνη της στο τέλος
        t = w
        while t > w*.55:
            t *= .97; M = _wrap(s, t, font, weight, size)
            if len(M) > len(L) or any(_adv(l, font, weight)*size > w for l in M): break
            L = M
    return L

def _wrap(s, w, font, weight, size):
    out = []
    for par in s.split("\n"):
        cur = ""
        for word in par.split():
            t = (cur+" "+word).strip()
            if cur and _adv(t, font, weight)*size > w: out.append(cur); cur = word
            else: cur = t
        out.append(cur)
    return out


class Pic:
    """Εικόνα μέσα σε σκηνή, κομμένη ώστε να γεμίζει το πλαίσιο."""
    def __init__(self, f, x, y, w, h):
        im = Image.open(f).convert("RGB"); k = min(im.width/w, im.height/h); cw, ch = w*k, h*k; a, b = (im.width-cw)/2, (im.height-ch)*.62; im = im.crop((round(a), round(b), round(a+cw), round(b+ch))); im.thumbnail((2000, 2000)); self.im, self.x, self.y, self.w, self.h = im, x, y, w, h
    def href(self): b = io.BytesIO(); self.im.save(b, "JPEG", quality=90); return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()

class Scene:
    def __init__(self, w, h, bg=None, bleed=0, safe=None, name=""):
        """safe = (x0, y0, x1, y1): όπου πρέπει να μένει κάθε σημαντικό στοιχείο."""
        self.w, self.h, self.bleed, self.safe, self.name = w, h, bleed, safe or (0, 0, w, h), name
        self.ops, self.key = [], []
        if bg: self.fill(bg)
    @property
    def full(self): b = self.bleed; return (-b, -b, self.w+2*b, self.h+2*b)
    def fill(self, col): self.ops.append((rect(*self.full), col))
    def shape(self, p, col, clip=False, key=False):
        if clip: p = p & rect(*self.full)
        if p.area:
            self.ops.append((p, col))
            if key: self.key.append(p.box)
    def image(self, f, x, y, w, h): self.ops.append((Pic(f, x, y, w, h), None))
    def art(self, art, x, y, w=None, h=None, colors=None, ax="l", ay="t", key=True, clip=False):
        """Τοποθετεί λογότυπο μέσα σε κουτί, χωρίς παραμόρφωση. ax: l c r, ay: t c b."""
        s = min(w/art.w if w else 1e9, h/art.h if h else 1e9); a = art.origin().scale(s)
        dx = {"l": 0, "c": ((w or a.w)-a.w)/2, "r": (w or a.w)-a.w}[ax]; dy = {"t": 0, "c": ((h or a.h)-a.h)/2, "b": (h or a.h)-a.h}[ay]
        a = a.move(x+dx, y+dy)
        for p, r in a.items: self.shape(p, colors if isinstance(colors, str) else colors[r], clip, key)
        return a.box
    def text(self, s, x, y, w, size, col, font="Manrope", weight=400, lead=1.3, align="l", max_h=None, min_size=None, key=True):
        """y = κορυφή. Αν δοθεί max_h, μικραίνει μέχρι να χωρέσει. Επιστρέφει το κάτω άκρο."""
        if not s: return y
        while True:
            L = wrap(s, w, font, weight, size)
            fits = (not max_h or len(L)*size*lead <= max_h) and all(_adv(l, font, weight)*size <= w*1.001 for l in L)
            if fits or size <= (min_size or size*.999 if not max_h and not min_size else (min_size or 1)): break
            size *= .95
        if not fits: print(f"ΠΡΟΣΟΧΗ {self.name}: δεν χωράει «{s[:40]}»")
        for i, l in enumerate(L):
            a = _adv(l, font, weight)*size; px = x+{"l": 0, "c": (w-a)/2, "r": w-a}[align]
            self.shape(line(l, px, y+size*(.98+i*lead), font, weight, size), col, key=key)
        return y+size*lead*len(L)
    def bad_safe(self):
        x0, y0, x1, y1 = self.safe; e = .02*min(self.w, self.h)     # οι τόνοι των κεφαλαίων προεξέχουν λίγο αριστερά, και έτσι πρέπει
        return [b for b in self.key if b[0] < x0-e or b[1] < y0-e or b[2] > x1+e or b[3] > y1+e]
    # ---- έξοδοι ----
    def svg(self):
        o = "".join(f'<image x="{p.x:g}" y="{p.y:g}" width="{p.w:g}" height="{p.h:g}" preserveAspectRatio="none" href="{p.href()}" xlink:href="{p.href()}"/>' if isinstance(p, Pic) else f'<path fill="{c}" d="{p.d(2)}"/>' for p, c in self.ops)
        return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">{o}</svg>'
    def png(self, out, width=None):
        f = Path(tempfile.mkdtemp())/"s.svg"; f.write_text(self.svg(), "utf-8"); png(f, out, width or self.w)
    def draw(self, c, x, y, w, conv=HexColor, frame=None, clip=True):
        """Σε canvas, με πλάτος w. (x, y) = κάτω αριστερή γωνία."""
        s = w/self.w; c.saveState()
        if clip: q = c.beginPath(); q.rect(x, y, w, self.h*s); c.clipPath(q, stroke=0, fill=0)
        for p, col in self.ops:
            if isinstance(p, Pic): c.drawImage(ImageReader(p.im), x+p.x*s, y+(self.h-p.y-p.h)*s, p.w*s, p.h*s); continue
            path = c.beginPath(); p.path.draw(TransformPen(_RL(path), (s, 0, 0, -s, x, y+self.h*s)))
            c.setFillColor(conv(col)); c.drawPath(path, stroke=0, fill=1, fillMode=1)
        c.restoreState()
        if frame: c.saveState(); c.setStrokeColor(HexColor(frame)); c.setLineWidth(.4); c.rect(x, y, w, self.h*s); c.restoreState()
        return self.h*s


def press_conv(brand):
    """Χρώματα τυπογραφείου: τα χρώματα της μάρκας από το brand.json, το ink σε σκέτο μαύρο για καθαρά μικρά γράμματα."""
    C = brand["colors"]; m = {C[r]["hex"].upper(): C[r]["cmyk"] for r in ("primary", "accent", "paper", "dark")}
    m[C["ink"]["hex"].upper()] = [0, 0, 0, 100]; m["#FFFFFF"] = [0, 0, 0, 0]
    return lambda h: CMYKColor(*(v/100 for v in m.get(h.upper(), cmyk(h))))

def print_pdf(out, scenes, brand, title):
    """Σκηνές σε χιλιοστά -> PDF σε πραγματικό μέγεθος με ξάκρισμα και σημάδια κοπής."""
    conv = press_conv(brand); c = rl.Canvas(str(out)); c.setTitle(title)
    for s in scenes:
        b, m = s.bleed*mm, (s.bleed+7)*mm if s.bleed else 0; w, h = s.w*mm, s.h*mm; c.setPageSize((w+2*m, h+2*m))
        if b: c.setTrimBox((m, m, m+w, m+h)); c.setBleedBox((m-b, m-b, m+w+b, m+h+b))
        s.draw(c, m, m, w, conv, clip=False)
        if b:
            c.setStrokeColor(CMYKColor(1, 1, 1, 1)); c.setLineWidth(.25); g = b+1*mm; l = 4.5*mm
            for x in (m, m+w): c.line(x, m-g, x, m-g-l); c.line(x, m+h+g, x, m+h+g+l)
            for y in (m, m+h): c.line(m-g, y, m-g-l, y); c.line(m+w+g, y, m+w+g+l, y)
        c.showPage()
    c.save()


class Kit:
    """Κοινά για όλες τις εφαρμογές."""
    def __init__(self, brand, lg, content):
        C = brand["colors"]; self.b, self.lg, self.c = brand, lg, content
        self.ink, self.paper, self.primary, self.accent, self.dark = (C[r]["hex"] for r in ("ink", "paper", "primary", "accent", "dark"))
        self.accent = next(h for h in (self.accent, self.primary, self.ink) if contrast(h, self.paper) >= 4.5 or h == self.ink)     # χρώμα για μικρά γράμματα στο χαρτί: το accent μόνο αν διαβάζεται
        F = brand["fonts"]; self.hf, self.hw, self.bf = F["heading"]["name"], F["heading"].get("weight", 700), F["body"]["name"]
        self.onprimary = "#FFFFFF" if contrast("#FFFFFF", self.primary) >= 3.5 else self.dark
        self.h, self.v = lg.horizontal(), lg.stacked(); self.sym = lg.mark or lg.icon
    def theme(self, name):
        """φόντο, κείμενο, δευτερεύον, χρώματα λογοτύπου, χρώμα σχεδίου"""
        L, D = self.b["light"], self.b["ondark"]
        if name == "paper": return self.paper, self.ink, self.accent, L, self.mix(self.paper, self.ink, .09)
        if name == "dark": return self.dark, self.paper, D["accent"] if contrast(D["accent"], self.dark) >= 4.5 else self.paper, D, self.mix(self.dark, self.paper, .1)
        return self.primary, self.onprimary, self.onprimary, dict.fromkeys(L, self.onprimary), self.mix(self.primary, self.dark, .14)
    @staticmethod
    def mix(a, b, t):
        f = lambda h: [int(h[i:i+2], 16) for i in (1, 3, 5)]; return "#%02X%02X%02X" % tuple(round(x+(y-x)*t) for x, y in zip(f(a), f(b)))
    def giant(self, s, col, x, y, w):
        """Το σήμα τεράστιο και κομμένο στο πλαίσιο: το βασικό γραφικό της ταυτότητας."""
        s.art(self.sym.mono(), x, y, w, None, col, key=False, clip=True)
    def pattern(self, s, col, step, size, alt=None):
        a = self.sym.mono().origin(); k = size/max(a.w, a.h); a = a.scale(k); x0, y0, w, h = s.full; j = 0; y = y0-step*.3
        while y < y0+h:
            x = x0-step*(.3 if j % 2 else .8); i = 0
            while x < x0+w:
                s.shape(a.move(x, y).items[0][0], alt if alt and (i+3*j) % 7 == 3 else col, clip=True); x += step; i += 1
            y += step; j += 1
