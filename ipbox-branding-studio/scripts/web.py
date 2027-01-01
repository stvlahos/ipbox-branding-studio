"""Σχέδιο αρχικής σελίδας, υπολογιστής και κινητό.  make(kit, εικόνες προϊόντων) -> {όνομα: σκηνή}
Τα κείμενα έρχονται από το content.json. Αν δεν υπάρχουν προϊόντα, το πάνω μέρος παίρνει το μεγάλο σήμα."""
from logokit import rect
from scene import Scene
NAV = ["Προϊόντα", "Η ιστορία μας", "Επικοινωνία"]

def button(k, s, x, y, t, size, bg, fg):
    from scene import _adv
    w = _adv(t, k.bf, 700)*size+size*2.6; h = size*3; s.shape(rect(x, y, w, h, size*.4), bg); s.text(t, x, y+h/2-size*.66, w, size, fg, k.bf, 700, 1.3, "c"); return x+w, y+h

def page(k, W, pics, mobile):
    c = k.c; w = c.get("site", {}); nav = w.get("nav", NAV)[:4]; M = 24 if mobile else 96; IW = W-2*M; bg, fg, sub, L, tint = k.theme("dark"); s = Scene(W, 9000, k.paper, name="αρχική"); s.ops = []
    P = [(n, f) for n, f in pics.items() if n not in ("seira", "kentriki")]; hero = pics.get("seira" if mobile else "kentriki") or (P[0][1] if P else None); HH = 780 if mobile else 820; s.shape(rect(0, 0, W, HH), bg)
    if hero:
        iw = W if mobile else round(W*.62); ih = 330 if mobile else HH; s.image(hero, W-iw, HH-ih, iw, ih)
    else: h = Scene(W, HH); k.giant(h, tint, W*.1 if mobile else W*.60, HH*.55 if mobile else HH*.12, W*.9 if mobile else W*.52); s.ops += [(p & rect(0, 0, W, HH), q) for p, q in h.ops]
    s.art(k.h, M, 24 if mobile else 36, 120 if mobile else 190, 38 if mobile else 62, L)
    if mobile: [s.shape(rect(W-M-24, 32+i*8, 24, 2), fg) for i in range(3)]
    else:
        x = W-M
        for t in reversed(nav): from scene import _adv; a = _adv(t, k.bf, 600)*17; s.text(t, x-a, 52, a+4, 17, k.ink if hero else fg, k.bf, 600); x -= a+38
    tw = IW if mobile else (W*.38-M-30 if hero else W*.5); y = s.text(c["headline"], M, 104 if mobile else 230, tw, 40 if mobile else 62, fg, k.hf, k.hw, 1.1, max_h=180 if mobile else 290, min_size=28 if mobile else 36); y = s.text(c["sub"], M, y+16, tw, 17 if mobile else 21, fg, k.bf, 450, 1.5, max_h=110 if mobile else 130, min_size=14)
    button(k, s, M, y+24, w.get("button", "Δείτε τα προϊόντα" if P else "Επικοινωνία"), 16 if mobile else 18, k.primary if k.primary != k.dark and _con(k) else k.b["ondark"]["accent"], k.onprimary if k.primary != k.dark and _con(k) else k.dark)
    y = HH+(56 if mobile else 96); y = s.text(c.get("services_title", "Υπηρεσίες"), M, y, IW, 32 if mobile else 48, k.ink, k.hf, k.hw, 1.12)+(20 if mobile else 36)
    if P:
        n = 1 if mobile else min(3, len(P)); g = 24; cw = (IW-g*(n-1))/n
        for i, (key, f) in enumerate(P[:3]):
            it = next(p for a, p in __import__("products").items(k) if a == key); x = M+(i % n)*(cw+g); s.image(f, x, y, cw, cw*(.86 if mobile else 1)); yy = y+cw*(.86 if mobile else 1)+16; yy = s.text(it["name"], x, yy, cw, 22, k.ink, k.hf, k.hw, 1.2); yy = s.text(it.get("text") or it.get("type", ""), x, yy+4, cw-10, 16, k.ink, k.bf, 420, 1.45)
            if mobile: y = yy+30
        if not mobile: y = yy+90 if n == 1 else y+cw+180
    else:
        n = 1 if mobile else 2; cw = (IW-64*(n-1))/n; sv = c["services"][:6]; ys = [y]*n
        for i, v in enumerate(sv): j = i % n; x = M+j*(cw+64); e = s.text(v["name"], x, ys[j], cw, 24, k.ink, k.hf, k.hw, 1.2); ys[j] = s.text(v["text"], x, e+6, cw, 17, k.ink, k.bf, 420, 1.5)+34
        y = max(ys)+50
    bh = 420 if mobile else 380; s.shape(rect(0, y, W, bh), k.primary); q = Scene(W, bh); k.giant(q, k.theme("primary")[4], W*.58 if mobile else W*.66, bh*.35 if mobile else bh*.10, W*.6 if mobile else W*.34); s.ops += [((p & rect(0, 0, W, bh)).move(0, y), z) for p, z in q.ops]
    st = c.get("strategy", {}).get("position", c["sub"]); s.text(st, M, y+(50 if mobile else 80), IW if mobile else W*.55, 28 if mobile else 42, k.onprimary, k.hf, k.hw, 1.22, max_h=bh-110, min_size=20); y += bh
    fh = 230 if mobile else 200; s.shape(rect(0, y, W, fh), k.dark); s.art(k.h, M, y+44, 130 if mobile else 180, 56, L); ct = "\n".join(c["contact"][x] for x in ("phone", "email", "address") if c["contact"].get(x)); s.text(ct, M if mobile else W-M-420, y+(118 if mobile else 48), IW if mobile else 420, 15 if mobile else 17, fg, k.bf, 450, 1.6, "l" if mobile else "r"); s.h = round(y+fh); s.ops.insert(0, (rect(0, 0, W, s.h), k.paper)); s.safe = (0, 0, W, s.h); return s
def _con(k):
    from common import contrast
    return contrast(k.primary, k.dark) >= 1.6
def make(k, pics): return {"arxiki-ypologistis": page(k, 1440, pics, False), "arxiki-kinito": page(k, 390, pics, True)}
