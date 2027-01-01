"""Συσκευασία: ετικέτα τυπογραφείου και εικόνα για κάθε προϊόν του content.json.
faces(kit) -> {όνομα: σκηνή όψης}   labels(kit) -> {όνομα: (τίτλος, [σκηνή])}   pictures(kit, φάκελος) -> {όνομα: αρχείο PNG}"""
import re, tempfile, unicodedata
from pathlib import Path
from PIL import Image
from logokit import rect, ROLES
from scene import Scene
from mockup import FORMS, FACE, render
GREEK = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "a v g d e z i th i k l m n x o p r s s t y f ch ps o".split()))
def slug(s): s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c)); return re.sub(r"[^a-z0-9]+", "-", "".join(GREEK.get(c, c) for c in s)).strip("-")
def items(k):
    for p in k.c.get("products", [])[:6]:
        if p.get("form", "box") not in FORMS: raise SystemExit(f"content.json: άγνωστη μορφή «{p['form']}». Υπάρχουν: {', '.join(FORMS)}")
        yield slug(p["name"]), {"form": "box", "theme": "dark", **p}

def face(k, p, w, h, s=None, x=0, y=0):
    """Μπροστινή όψη: σήμα, όνομα μάρκας, προϊόν, ποσότητα, στοιχισμένα στο κέντρο. Σε φαρδιές όψεις το σήμα μένει μικρό."""
    bg, fg, sub, L, _ = k.theme(p["theme"]); own = s is None; s = s or Scene(w, h, bg, safe=(w*.07, h*.06, w*.93, h*.94), name=p["name"]); m = w*.10; iw = w-2*m; tall = h > w*1.15
    top = y+h*(.12 if tall else .10); lh = h*(.34 if tall else .42); b = s.art(k.v, x+m, top, iw*(.80 if tall else .62), lh, L, "c"); s.ops[-len(k.v.items):] = []; s.key[-len(k.v.items):] = []
    bw = iw*(.80 if tall else .62); b = s.art(k.v, x+(w-bw)/2, top, bw, lh, L, "c"); z = min(w*.098, h*.066) if tall else min(w*.072, h*.090); yy = y+h*(.58 if tall else .60)
    yy = s.text(p["name"], x+m, yy, iw, z, fg, k.hf, k.hw, 1.15, "c", max_h=z*2.4, min_size=z*.6)
    if p.get("type"): yy = s.text(p["type"], x+m, yy+z*.18, iw, z*.62, fg, k.bf, 450, 1.3, "c", max_h=z*1.7, min_size=z*.42)
    if p.get("size"): s.text(p["size"], x+m, y+h*.90-z*.62, iw, z*.62, sub if p["theme"] == "paper" else fg, k.bf, 600, 1.2, "c")
    return s
def faces(k): return {n: face(k, p, *(v*10 for v in FACE[p["form"]])) for n, p in items(k)}

def labels(k):
    """Ανάπτυγμα ετικέτας: αριστερά η όψη, δεξιά τα υποχρεωτικά στοιχεία ως θέσεις σε [αγκύλες]."""
    O = {}
    for n, p in items(k):
        fw, fh = (v*10 for v in FACE[p["form"]]); fh = min(fh, 150); bw = max(fw*.9, 52); w, h = round(fw+bw), round(fh); bg, fg, sub, L, tint = k.theme(p["theme"]); s = Scene(w, h, bg, 3, (4, 4, w-4, h-4), n); face(k, p, fw, h, s); x = fw+2; tw = w-x-5
        s.shape(rect(fw, h*.10, .25, h*.80), tint); z = max(2.1, h*.019); y = max(6, h*.10); code = min(18, h*.26)
        if p.get("text"): y = s.text(p["text"], x+3, y, tw-3, max(2.5, h*.024), fg, k.bf, 500, 1.4, max_h=h*.24, min_size=1.9)+1.6
        rows = p.get("info") or ["Συστατικά: [κατάλογος]", "Χρήση: [οδηγίες]", "Παρτίδα: [αριθμός]", "Ανάλωση πριν από: [ημερομηνία]", "Υπεύθυνος: [επωνυμία, διεύθυνση]"]
        s.text("\n".join(rows), x+3, y, tw-3, z, fg, k.bf, 450, 1.36, max_h=h-4-code-2-y, min_size=1.35); s.shape(rect(x+3, h-5-code, min(tw-3, 34), code), "#FFFFFF")
        s.text("[barcode]", x+3, h-5-code/2-1.6, min(tw-3, 34), 2.3, "#000000", k.bf, 450, 1.2, "c"); O[f"etiketa-{n}"] = (f"Ετικέτα: {p['name']}, {w} x {h} mm", [s])
    return O

def pictures(k, out):
    """seira.png και kentriki.png (για την αρχική σελίδα) με όλα τα προϊόντα μαζί, και μία εικόνα για το καθένα."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True); T = Path(tempfile.mkdtemp()); I = []; R = {}
    for n, p in items(k):
        s = face(k, p, *(v*10 for v in FACE[p["form"]]))
        if p["form"] == "flask": s.ops = s.ops[1:]                                # γυάλινο: μόνο τα γράμματα, χωρίς φόντο
        s.png(T/f"{n}.png", 1000); col = {"dark": k.dark, "primary": k.primary, "paper": k.paper}[p["theme"]]
        I.append((n, {"form": p["form"], "face": Image.open(T/f"{n}.png").convert("RGBA"), "color": p.get("color", col), "cap": p.get("cap", k.b["ondark"]["accent"]), "metal": p.get("metal", True)}))
    if not I: return R
    bg = k.c.get("scene", k.mix(k.paper, k.dark, .22))
    for n, its in ([(q, [i for _, i in I]) for q in ("seira", "kentriki")] if len(I) > 1 else [])+[(n, [i]) for n, i in I]:
        f = out/f"{n}.png"; render(its, bg, *{"seira": (2000, 1250), "kentriki": (1800, 1650)}.get(n, (1350, 1350)), **({} if n in ("seira", "kentriki") else {"side": .60})).save(f); R[n] = f
    return R
