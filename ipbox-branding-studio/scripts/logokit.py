"""logokit: διανυσματική γεωμετρία για λογότυπα. Όλα είναι περιγράμματα (y προς τα κάτω, όπως στο SVG).

P(...)   ένα σχήμα (pathops.Path με βολικές πράξεις)   a+b ένωση, a-b αφαίρεση, a&b τομή
Art      λίστα από (P, ρόλος χρώματος). Ρόλοι: primary, accent, ink
"""
import math, unicodedata, io
from pathlib import Path as FP
import pathops
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

FONTS = FP(__file__).resolve().parent.parent / "assets" / "fonts"
ROLES = ("primary", "accent", "ink")


class P:
    def __init__(self, path=None):
        self.path = path if path is not None else pathops.Path()

    @classmethod
    def from_pen(cls, draw, clean=True):
        p = pathops.Path(); draw(p.getPen(glyphSet=None))
        if clean: p.simplify(fix_winding=True, keep_starting_points=False)
        return cls(p)

    def _op(self, o, kind):
        r = pathops.op(self.path, o.path, kind, fix_winding=True, keep_starting_points=False)
        return P(r)
    def __add__(self, o): return self._op(o, pathops.PathOp.UNION)
    def __sub__(self, o): return self._op(o, pathops.PathOp.DIFFERENCE)
    def __and__(self, o): return self._op(o, pathops.PathOp.INTERSECTION)

    def affine(self, a, b, c, d, e, f):
        return P.from_pen(lambda pen: self.path.draw(TransformPen(pen, (a, b, c, d, e, f))))
    def move(self, dx=0, dy=0): return self.affine(1, 0, 0, 1, dx, dy)
    def scale(self, sx, sy=None, at=(0, 0)):
        sy = sx if sy is None else sy
        return self.affine(sx, 0, 0, sy, at[0]*(1-sx), at[1]*(1-sy))
    def rotate(self, deg, at=(0, 0)):
        t = math.radians(deg); c, s = math.cos(t), math.sin(t); x, y = at
        return self.affine(c, s, -s, c, x-c*x+s*y, y-s*x-c*y)
    def flip_x(self, x=0): return self.affine(-1, 0, 0, 1, 2*x, 0)
    def flip_y(self, y=0): return self.affine(1, 0, 0, -1, 0, 2*y)

    @property
    def box(self): return self.path.bounds if self.area else (0, 0, 0, 0)
    @property
    def w(self): b = self.box; return b[2]-b[0]
    @property
    def h(self): b = self.box; return b[3]-b[1]
    @property
    def area(self): return abs(self.path.area)

    def parts(self):
        """Τα ξεχωριστά περιγράμματα, από αριστερά προς τα δεξιά (για επέμβαση σε γράμματα)."""
        out = []
        for c in self.path.contours:
            q = pathops.Path(c) if isinstance(c, pathops.Path) else c
            out.append(P(q))
        return sorted(out, key=lambda p: p.box[0])

    def d(self, nd=2):
        pen = SVGPathPen(None, ntos=lambda v: f"{round(v, nd):g}"); self.path.draw(pen); return pen.getCommands()


# ---------- σχήματα ----------
def svg(d):            return P.from_pen(lambda pen: parse_path(d, pen))
def poly(*pts):        return svg("M" + "L".join(f"{x} {y}" for x, y in pts) + "Z")
def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry; k = .5522847498
    return svg(f"M{cx+rx} {cy}C{cx+rx} {cy+k*ry} {cx+k*rx} {cy+ry} {cx} {cy+ry}"
               f"C{cx-k*rx} {cy+ry} {cx-rx} {cy+k*ry} {cx-rx} {cy}C{cx-rx} {cy-k*ry} {cx-k*rx} {cy-ry} {cx} {cy-ry}"
               f"C{cx+k*rx} {cy-ry} {cx+rx} {cy-k*ry} {cx+rx} {cy}Z")
def circle(cx, cy, r): return ellipse(cx, cy, r)
def ring(cx, cy, r, width): return circle(cx, cy, r) - circle(cx, cy, r-width)
def rect(x, y, w, h, r=0):
    if not r: return poly((x, y), (x+w, y), (x+w, y+h), (x, y+h))
    r = min(r, w/2, h/2); q = r*(1-.5522847498)
    return svg(f"M{x+r} {y}L{x+w-r} {y}C{x+w-q} {y} {x+w} {y+q} {x+w} {y+r}L{x+w} {y+h-r}C{x+w} {y+h-q} {x+w-q} {y+h} {x+w-r} {y+h}"
               f"L{x+r} {y+h}C{x+q} {y+h} {x} {y+h-q} {x} {y+h-r}L{x} {y+r}C{x} {y+q} {x+q} {y} {x+r} {y}Z")
def stroke(d, width, cap="butt", join="miter"):
    """Γραμμή σταθερού πάχους -> συμπαγές περίγραμμα. d = SVG path (μπορεί να είναι ανοιχτό)."""
    p = pathops.Path(); parse_path(d, p.getPen(glyphSet=None))
    p.stroke(width, getattr(pathops.LineCap, cap.upper()+"_CAP"), getattr(pathops.LineJoin, join.upper()+"_JOIN"), 10)
    p.convertConicsToQuads(); p.simplify(fix_winding=True, keep_starting_points=False)
    return P(p)
def around(shape, n, at=(0, 0)):
    r = shape
    for i in range(1, n): r = r + shape.rotate(360/n*i, at)
    return r


# ---------- κείμενο ----------
def upper(s):
    """Κεφαλαία χωρίς τόνους (ΚΑΦΕΣ, όχι ΚΑΦΈΣ). Τα διαλυτικά μένουν, και μπαίνουν όπου χάνεται ο τόνος (ρολόι->ΡΟΛΟΪ)."""
    n = unicodedata.normalize("NFD", s); out = ""; prev_acc = False; prev = ""
    for ch in n:
        if ch == "\u0301":
            prev_acc = True; continue
        if unicodedata.combining(ch): out += ch; continue
        out += ch.upper()
        if prev_acc and prev in "αεοΑΕΟ" and ch in "ιυΙΥ" and (prev + ch).lower() in ("αι","ει","οι","αυ","ευ","ου"):
            out += "\u0308"
        prev, prev_acc = ch, False
    return unicodedata.normalize("NFC", out.replace("\u0308\u0308", "\u0308"))

_faces = {}
def _font(name, axes):
    if name not in _faces:
        f = FONTS / f"{name}.ttf"
        if not f.exists(): raise SystemExit(f"Άγνωστη γραμματοσειρά {name}. Υπάρχουν: " + ", ".join(sorted(p.stem for p in FONTS.glob('*.ttf'))))
        _faces[name] = hb.Face(hb.Blob.from_file_path(str(f)))
    font = hb.Font(_faces[name])
    if axes: font.set_variations(axes)
    return font, _faces[name].upem

def glyphs(s, font="Manrope", weight=600, size=100, tracking=0, features=None, **axes):
    """Λίστα P, ένα ανά γράμμα, στη θέση τους. tracking σε χιλιοστά του em."""
    f, upem = _font(font, {"wght": weight, **axes})
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
    hb.shape(f, buf, {"kern": True, "liga": tracking == 0, **(features or {})})
    k = size/upem; x = 0; out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0: raise SystemExit(f"Η {font} δεν έχει κάποιον χαρακτήρα του «{s}»")
        out.append(P.from_pen(lambda pen: f.draw_glyph_with_pen(info.codepoint, TransformPen(pen, (k, 0, 0, -k, x+pos.x_offset*k, -pos.y_offset*k)))))
        x += pos.x_advance*k + tracking*size/1000
    return out

def text(s, *a, **kw):
    """Λέξη ως ένα σχήμα. Η γραμμή βάσης είναι στο y=0."""
    r = P()
    for g in glyphs(s, *a, **kw): r = r + g
    return r


# ---------- σύνθεση ----------
class Art:
    def __init__(self, *items): self.items = [(p, r) for p, r in items if p.area > 0]
    def __add__(self, o): return Art(*self.items, *o.items)
    def _m(self, fn): return Art(*[(fn(p), r) for p, r in self.items])
    def move(self, dx=0, dy=0): return self._m(lambda p: p.move(dx, dy))
    def scale(self, s): return self._m(lambda p: p.scale(s))
    @property
    def box(self):
        b = [p.box for p, _ in self.items]
        return (min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b))
    @property
    def w(self): b = self.box; return b[2]-b[0]
    @property
    def h(self): b = self.box; return b[3]-b[1]
    def origin(self): b = self.box; return self.move(-b[0], -b[1])
    def mono(self):
        r = P()
        for p, _ in self.items: r = r + p
        return Art((r, "ink"))
    def overlap(self):
        """Πόσο καλύπτονται σχήματα διαφορετικού ρόλου (αυτό χάνεται στη μονόχρωμη έκδοση)."""
        t = 0
        for i, (p, r) in enumerate(self.items):
            for q, s in self.items[i+1:]:
                if r != s: t += (p & q).area
        return t / max(sum(p.area for p, _ in self.items), 1e-9)
    def svg(self, colors, pad=0, bg=None, title=""):
        b = self.box; x, y, w, h = b[0]-pad, b[1]-pad, self.w+2*pad, self.h+2*pad
        t = title.replace("&", "&amp;").replace("<", "&lt;")
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" width="{w:.2f}" height="{h:.2f}" role="img">']
        if t: o.append(f"<title>{t}</title>")
        if bg: o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{bg}"/>')
        o += [f'<path fill="{colors[r]}" d="{p.d()}"/>' for p, r in self.items]
        return "\n".join(o) + "\n</svg>\n"


class _RL(BasePen):
    def __init__(self, path): super().__init__(None); self.p = path
    def _moveTo(self, a): self.p.moveTo(*a)
    def _lineTo(self, a): self.p.lineTo(*a)
    def _curveToOne(self, a, b, c): self.p.curveTo(*a, *b, *c)
    def _closePath(self): self.p.close()

def draw(canvas, art, x, y, w=None, h=None, colors=None, align="center"):
    """Σχεδιάζει Art σε reportlab μέσα στο κουτί (x, y κάτω αριστερά, w, h), χωρίς παραμόρφωση."""
    s = min((w/art.w) if w else 1e9, (h/art.h) if h else 1e9)
    bw, bh = art.w*s, art.h*s; b = art.box
    ox = x + ((w-bw)/2 if align == "center" and w else 0)
    oy = y + ((h-bh)/2 if h else 0) + bh
    for p, r in art.items:
        path = canvas.beginPath(); p.path.draw(TransformPen(_RL(path), (s, 0, 0, -s, ox-b[0]*s, oy+b[1]*s)))
        canvas.setFillColor(colors[r]); canvas.drawPath(path, stroke=0, fill=1, fillMode=1)
    return bw, bh


class Logo:
    """Μία πρόταση. mark: Art ή None, word: Art, tagline: Art ή None, icon: Art για το εικονίδιο (αν λείπει, το mark).
    mark_h: ύψος σήματος ως προς το ύψος της λέξης (οριζόντια). gap: κενό ως προς το ύψος της λέξης.
    stack_w: πλάτος σήματος ως προς τη λέξη (κάθετη)."""
    def __init__(self, title, idea, word, mark=None, tagline=None, icon=None, mark_h=1.9, gap=.7, stack_w=.38, tag_w=1.0, tag_gap=.5):
        self.title, self.idea, self.word, self.mark, self.tagline = title, idea, word.origin(), mark and mark.origin(), tagline and tagline.origin()
        self.icon = (icon or mark); self.icon = self.icon and self.icon.origin()
        if not self.icon: raise SystemExit("Χρειάζεται icon όταν δεν υπάρχει mark (για favicon και εικονίδια)")
        self.mark_h, self.gap, self.stack_w, self.tag_w, self.tag_gap = mark_h, gap, stack_w, tag_w, tag_gap
    def _words(self, tag):
        a = self.word
        if tag and self.tagline:
            t = self.tagline.scale(self.word.w*self.tag_w/self.tagline.w)
            a = a + t.move((self.word.w-t.w)/2 if self.tag_w < 1 else 0, self.word.h*(1+self.tag_gap))
        return a
    def horizontal(self, tag=False):
        w = self._words(tag)
        if not self.mark: return w
        m = self.mark.scale(self.word.h*self.mark_h*(1.15 if tag and self.tagline else 1)/self.mark.h)
        H = max(m.h, w.h)
        return (m.move(0, (H-m.h)/2) + w.move(m.w+self.word.h*self.gap, (H-w.h)/2)).origin()
    def stacked(self, tag=False):
        w = self._words(tag)
        if not self.mark: return w
        m = self.mark.scale(self.word.w*self.stack_w/self.mark.w)
        W = max(m.w, w.w)
        return (m.move((W-m.w)/2, 0) + w.move((W-w.w)/2, m.h+self.word.h*.75)).origin()
    def lockups(self):
        d = {"wordmark": self.word, "icon": self.icon}
        if self.mark: d.update(mark=self.mark, horizontal=self.horizontal(), stacked=self.stacked())
        if self.tagline:
            d["horizontal-tagline"] = self.horizontal(True)
            if self.mark: d["stacked-tagline"] = self.stacked(True)
        return d
