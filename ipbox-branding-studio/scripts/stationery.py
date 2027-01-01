"""Έντυπα σε χιλιοστά, πραγματικό μέγεθος.  make(kit) -> {όνομα: (τίτλος, [σκηνές])}"""
import html
from logokit import rect
from scene import Scene
from office import INV_HEAD, INV_COLS, INV_ROW, INV_SUM

def contact(c, keys=("phone", "mobile", "email", "web", "address")): return [c["contact"][x] for x in keys if c["contact"].get(x)]

def make(k):
    c = k.c; L = k.b["light"]; D = k.b["ondark"]; pn = c.get("person", {}); O = {}; J = "\n".join(contact(c)); hf, hw, bf = k.hf, k.hw, k.bf
    # κάρτα 85x55
    f = Scene(85, 55, k.paper, 3, (6, 6, 79, 49), "κάρτα"); f.art(k.h, 6, 6, 40, 15, L); y = f.text(pn.get("name", ""), 6, 28, 40, 4.1, k.ink, hf, hw, 1.2)
    f.text(pn.get("title", ""), 6, y, 36, 2.7, k.accent, bf, 450, 1.3); n = len(contact(c)); f.text(J, 45, 49-n*3.75, 34, 2.75, k.ink, bf, 450, 1.36, "r")
    r = Scene(85, 55, k.primary, 3, (6, 6, 79, 49), "κάρτα πίσω"); e = r.text(c["headline"], 6, 7, 62, 6.6, k.onprimary, hf, hw, 1.14, max_h=30, min_size=4); k.giant(r, k.theme("primary")[4], 46, max(e+4, 24), 50)
    O["karta-85x55"] = ("Επαγγελματική κάρτα", [f, r])
    # επιστολόχαρτο Α4
    s = Scene(210, 297, None, 3, (12, 12, 198, 288), "επιστολόχαρτο"); s.art(k.h, 20, 16, 52, 19, L); s.shape(rect(-3, 296, 216, 4), k.primary)
    s.text(c["contact"].get("legal", k.b["name"]), 20, 280, 90, 2.9, k.accent, bf, 450); s.text(" | ".join(contact(c, ("phone", "email", "web"))), 90, 280, 100, 2.9, k.accent, bf, 450, align="r"); O["epistoloxarto-A4"] = ("Επιστολόχαρτο", [s])
    # τιμολόγιο Α4, με κενές θέσεις σε [αγκύλες]
    s = Scene(210, 297, None, 3, (12, 12, 198, 288), "τιμολόγιο"); s.art(k.h, 20, 16, 52, 19, L); s.text("Τιμολόγιο", 110, 17, 80, 9.5, k.primary, hf, hw, 1.1, "r"); s.text("\n".join(INV_HEAD), 20, 52, 120, 3.7, k.ink, bf, 450, 1.6); cols = ((20, 78, "l"), (98, 26, "r"), (126, 30, "r"), (158, 32, "r")); y = 84
    for i, r in enumerate([INV_COLS]+[INV_ROW]*4):
        for t, (x, w, al) in zip(r, cols): s.text(t, x, y, w, 3.6, k.ink, bf, 700 if not i else 430, 1.3, al)
        if not i: s.shape(rect(20, y+7, 170, .5), k.ink)
        y += 11
    s.shape(rect(20, y, 170, .3), k.ink); s.text("\n".join(INV_SUM[:2]), 110, y+6, 80, 3.7, k.ink, bf, 450, 1.7, "r"); s.text(INV_SUM[2], 90, y+21, 100, 5, k.ink, bf, 700, 1.3, "r"); s.text(c["contact"].get("legal", k.b["name"]), 20, 280, 90, 2.9, k.accent, bf, 450); s.text(" | ".join(contact(c, ("phone", "email", "web"))), 90, 280, 100, 2.9, k.accent, bf, 450, align="r"); O["timologio-A4"] = ("Τιμολόγιο", [s])
    # φάκελος DL
    s = Scene(220, 110, None, 3, (8, 8, 212, 102), "φάκελος"); s.art(k.h, 12, 10, 46, 16, L); s.text("\n".join(contact(c, ("address", "web"))), 12, 90, 80, 2.9, k.accent, bf, 450, 1.35)
    t = Scene(220, 110, k.dark, 3, name="φάκελος πίσω"); k.pattern(t, k.theme("dark")[4], 20, 11, D["primary"]); O["fakelos-DL"] = ("Φάκελος DL", [s, t])
    # φυλλάδιο Α5
    s = Scene(148, 210, k.primary, 3, (12, 12, 136, 198), "φυλλάδιο"); y = s.text(c["headline"], 12, 15, 118, 17, k.onprimary, hf, hw, 1.06, max_h=90, min_size=9)
    e = s.text(c["sub"], 12, y+4, 98, 5.6, k.onprimary, bf, 500, 1.4, max_h=42, min_size=3.6); x = s.art(k.h, 12, 174, 56, 24, k.theme("primary")[3], "l", "b")[2]; k.giant(s, k.theme("primary")[4], x+9, max(e+10, 92), 104)
    t = Scene(148, 210, k.paper, 3, (12, 12, 136, 198), "φυλλάδιο πίσω"); y = 14; sv = c["services"][:5]; step = 128/len(sv)
    for v in sv:
        e = t.text(v["name"], 12, y, 92 if v.get("price") else 124, 6.8, k.ink, hf, hw, 1.15, max_h=15, min_size=4.4)
        if v.get("price"): t.text(v["price"], 104, y, 32, 5.6, k.primary, hf, hw, align="r")
        t.text(v["text"], 12, e+1.2, 120, 4.2, k.ink, bf, 420, 1.42, max_h=step-(e-y)-4, min_size=2.9); y += step
    t.shape(rect(-3, 156, 154, 57), k.dark); t.art(k.h, 12, 168, 52, 26, D, "l", "c"); t.text(J, 76, 183-n*3.1, 60, 4.1, k.paper, bf, 500, 1.5, "r"); O["fylladio-A5"] = ("Φυλλάδιο Α5", [s, t])
    # κατάλογος υπηρεσιών Α4
    s = Scene(210, 297, k.paper, 3, (18, 16, 192, 284), "κατάλογος"); s.art(k.h, 18, 16, 56, 21, L); s.text(c.get("services_title", "Υπηρεσίες"), 18, 54, 174, 15, k.ink, hf, hw, 1.1); y = 82; al = c["services"][:8]; step = min(178/len(al), 40)
    for v in al:
        s.shape(rect(18, y-4, 174, .35), k.ink); e = s.text(v["name"], 18, y, 62, 6, k.ink, hf, hw, 1.18, max_h=step-6, min_size=4)
        s.text(v["text"], 86, y+.3, 76 if v.get("price") else 106, 4.5, k.ink, bf, 420, 1.42, max_h=step-5, min_size=3)
        if v.get("price"): s.text(v["price"], 164, y, 28, 5.4, k.primary, hf, hw, align="r")
        y += step
    s.text(" | ".join(contact(c)), 18, 276, 174, 3.4, k.accent, bf, 500, max_h=6, min_size=2.6); O["katalogos-A4"] = ("Κατάλογος Α4", [s])
    # ταμπέλα 3000x800, roll-up 850x2000
    s = Scene(3000, 800, k.dark, 10, (150, 110, 2850, 690), "ταμπέλα"); x = s.art(k.h, 190, 130, 1700, 540, D, "l", "c")[2]; k.giant(s, k.theme("dark")[4], x+260, 90, 900); O["tampela-3000x800"] = ("Ταμπέλα 3000 x 800 mm", [s])
    s = Scene(850, 2000, k.paper, 10, (80, 100, 770, 1840), "roll-up"); s.art(k.h, 80, 110, 560, 230, L); s.text(c["headline"], 80, 470, 690, 104, k.ink, hf, hw, 1.06, max_h=560, min_size=60); s.text(c["sub"], 80, 1010, 620, 38, k.ink, bf, 450, 1.42, max_h=230, min_size=26)
    s.shape(rect(-10, 1330, 870, 680), k.primary); k2 = Scene(850, 2000, bleed=10); k.giant(k2, k.theme("primary")[4], 500, 1690, 520)
    for p, col in k2.ops: s.shape(p & rect(-10, 1330, 870, 680), col)
    s.text("\n".join(contact(c, ("phone", "email", "web"))), 80, 1440, 690, 58, k.onprimary, hf, hw, 1.35); O["rollup-850x2000"] = ("Roll-up 850 x 2000 mm", [s])
    # αυτοκόλλητο, συσκευασία
    s = Scene(100, 100, k.dark, 3, (12, 12, 88, 88), "αυτοκόλλητο"); s.art(k.v, 20, 20, 60, 60, D, "c", "c"); O["aytokollito-100x100"] = ("Αυτοκόλλητο ή ετικέτα συσκευασίας", [s])
    return O

def signature(k, logo_url):
    e = html.escape; c = k.c; p = c.get("person", {}); q = c["contact"]; web = q.get("web", "")
    rows = " &nbsp; ".join(x for x in (e(q.get("phone", "")), e(q.get("mobile", "")), f'<a href="mailto:{e(q["email"])}" style="color:{k.ink}">{e(q["email"])}</a>' if q.get("email") else "", f'<a href="https://{e(web)}" style="color:{k.primary}">{e(web)}</a>' if web else "") if x)
    return f'''<!-- Υπογραφή email. Ανέβασε το PNG στον server και βάλε τη διεύθυνσή του στο src. -->
<table cellpadding="0" cellspacing="0" style="font:14px/1.5 Arial,sans-serif;color:{k.ink}"><tr><td style="padding-right:18px"><img src="{e(logo_url)}" width="150" alt="{e(k.b["name"])}" style="display:block"></td>
<td style="border-left:3px solid {k.primary};padding-left:18px"><b>{e(p.get("name", ""))}</b><br>{e(p.get("title", ""))}<br>{rows}</td></tr></table>
'''
