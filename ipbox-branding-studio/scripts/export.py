"""Τελικό πακέτο.  python export.py brand.json concept.py out_dir [content.json [strategy.json]]
Μόνο brand + concept: λογότυπα, εικονίδια, φύλλο ταυτότητας. Με content.json: και social, έντυπα, brand book. Με strategy.json: και στρατηγική."""
import sys, shutil, json
from pathlib import Path
from PIL import Image
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import CMYKColor
from logokit import *
from common import *
brand = load_brand(sys.argv[1]); lg = load_concept(sys.argv[2], brand); slug = brand["slug"]
root = Path(sys.argv[3])/slug
if root.exists(): shutil.rmtree(root)
C = brand["colors"]; D = {k: root/k for k in ("logo/svg", "logo/pdf-rgb", "logo/pdf-cmyk", "logo/png", "icons", "fonts")}
for d in D.values(): d.mkdir(parents=True)
WH = dict.fromkeys(ROLES, "#FFFFFF"); BK = dict.fromkeys(ROLES, "#000000"); locks = lg.lockups()
modes = {"color": (brand["light"], 0), "on-dark": (brand["ondark"], 0), "black": (BK, 1), "white": (WH, 1)}
cm = {"color": brand["cmykmap"], "black": dict.fromkeys(ROLES, CMYKColor(0, 0, 0, 1)), "white": dict.fromkeys(ROLES, CMYKColor(0, 0, 0, 0))}
def vec(path, art, colors, pad):
    w, h = art.w+2*pad, art.h+2*pad; s = 400/max(w, h); c = canvas.Canvas(str(path), pagesize=(w*s, h*s)); c.setTitle(brand["name"])
    draw(c, art, pad*s, pad*s, art.w*s, art.h*s, colors); c.showPage(); c.save()
for ln, art in locks.items():
    pad = min(art.w, art.h)*.12
    for mn, (col, mono) in modes.items():
        a = art.mono() if mono else art; n = f"{slug}-{ln}-{mn}"
        f = D["logo/svg"]/f"{n}.svg"; f.write_text(a.svg(col, pad, title=brand["name"]), "utf-8")
        png(f, D["logo/png"]/f"{n}.png", **({"width": 2400} if art.w >= art.h else {"height": 2400}))
        vec(D["logo/pdf-rgb"]/f"{n}.pdf", a, {k: HexColor(v) for k, v in col.items()}, pad)
        if mn in cm: vec(D["logo/pdf-cmyk"]/f"{n}-cmyk.pdf", a, cm[mn], pad)
# εικονίδια
ic = lg.icon; I = D["icons"]
def square(col, bg, fill, name, size, radius=0, art=ic):
    s = 512*fill/max(art.w, art.h); a = art.origin().scale(s); a = a.move((512-a.w)/2, (512-a.h)/2)
    body = "".join(f'<path fill="{col[r]}" d="{p.d()}"/>' for p, r in a.items)
    r = f'<rect width="512" height="512" rx="{radius}" fill="{bg}"/>' if bg else ""
    f = I/f"{name}.svg"; f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{r}{body}</svg>', "utf-8")
    for z in size: png(f, I/(f"{name}-{z}.png"), z, z)
square(brand["light"], None, .94, "favicon", (16, 32, 48, 64))
tile = C["dark"]["hex"] if brand.get("icon_bg", "dark") == "dark" else C["paper"]["hex"]; tc = brand["ondark"] if brand.get("icon_bg", "dark") == "dark" else brand["light"]
square(tc, tile, .6, "app-icon", (180, 192, 512, 1024)); (I/"app-icon-180.png").rename(I/"apple-touch-icon.png")
square(tc, tile, .5, "maskable", (512,)); square(tc, tile, .52, "social-avatar", (800,))
ims = [Image.open(I/f"favicon-{z}.png") for z in (16, 32, 48)]; ims[-1].save(I/"favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ims[:-1])
(I/"site.webmanifest").write_text(json.dumps({"name": brand["name"], "icons": [{"src": f"/app-icon-{z}.png", "sizes": f"{z}x{z}", "type": "image/png"} for z in (192, 512)]+[{"src": "/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}], "theme_color": C["primary"]["hex"], "background_color": C["paper"]["hex"], "display": "standalone"}, ensure_ascii=False, indent=1), "utf-8")
(I/"head.html").write_text('<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n', "utf-8")
# χρώματα, γραμματοσειρές
names = ("primary", "accent", "ink", "paper", "dark")
(root/"colors.css").write_text(":root{\n"+"".join(f"  --{n}: {C[n]['hex']}; /* {C[n]['name']} */\n" for n in names)+f"  --font-heading: '{brand['fonts']['heading']['name']}';\n  --font-body: '{brand['fonts']['body']['name']}';\n}}\n", "utf-8")
import office as _office; _office.ase(brand, root/"colors.ase")
for r in ("heading", "body"):
    n = brand["fonts"][r]["name"]; shutil.copy(FONTS/f"{n}.ttf", D["fonts"]); shutil.copy(FONTS/"licenses"/f"{n}-OFL.txt", D["fonts"])
# φύλλο ταυτότητας (2 σελίδες Α4)
W, H = A4; M = 48; ink, paper, dark = (C[n]["hex"] for n in ("ink", "paper", "dark")); F = brand["fonts"]
HF, B, BB = pdf_font(F["heading"]["name"], F["heading"].get("weight", 600)), pdf_font(F["body"]["name"], 400), pdf_font(F["body"]["name"], 700)
sheet = root/"fyllo-taftotitas.pdf"; c = canvas.Canvas(str(sheet), pagesize=A4); c.setTitle(f"{brand['name']}: φύλλο ταυτότητας")
def box(x, y, w, h, col): c.setFillColor(HexColor(col)); c.rect(x, y, w, h, stroke=0, fill=1)
def head(s, y): c.setFont(BB, 12); c.setFillColor(HexColor(ink)); c.drawString(M, y, s)
box(0, 0, W, H, paper); box(0, H-330, W, 330, dark); draw(c, lg.horizontal(bool(lg.tagline)), M+40, H-290, W-2*M-80, 250, brand["ondark"])
y = para(c, lg.idea, M, H-360, W-2*M, B, 11, ink, 1.5)-26
head("Εκδόσεις", y); y -= 100; vs = [("horizontal" if lg.mark else "wordmark", "light"), ("stacked" if lg.mark else "icon", "light"), ("mark" if lg.mark else "wordmark", "black")]; cw = (W-2*M)/3
for i, (n, m) in enumerate(vs): draw(c, locks[n] if m == "light" else locks[n].mono(), M+i*cw+8, y, cw-16, 80, brand["light"] if m == "light" else BK)
y -= 45; head("Χώρος προστασίας και ελάχιστο μέγεθος", y); y -= 16; a = locks[vs[0][0]]; q0 = a.h*.5
s = min(270/(a.w+2*q0), 150/(a.h+2*q0)); w, h, q = a.w*s, a.h*s, q0*s; y -= h+2*q
c.setStrokeColor(HexColor(C["primary"]["hex"])); c.setLineWidth(.6); c.setDash(3, 3); c.rect(M, y, w+2*q, h+2*q); c.setDash(); draw(c, a, M+q, y+q, w, h, brand["light"])
para(c, "Άφησε γύρω από το λογότυπο κενό ίσο με το μισό ύψος του. Ελάχιστο πλάτος: 25 mm σε έντυπο, 120 px σε οθόνη. Κάτω από αυτό χρησιμοποίησε μόνο το εικονίδιο.", 345, y+h+2*q, W-M-345, B, 10, ink, 1.5)
c.showPage(); box(0, 0, W, H, paper); y = H-M-12; head("Χρώματα", y); y -= 24
for n in names:
    v = C[n]; box(M, y-62, 120, 62, v["hex"])
    if contrast(v["hex"], paper) < 1.2: c.setStrokeColor(HexColor(ink)); c.setLineWidth(.4); c.rect(M, y-62, 120, 62)
    c.setFillColor(HexColor(ink)); c.setFont(BB, 11); c.drawString(M+138, y-14, v["name"]); c.setFont(B, 9.5)
    c.drawString(M+138, y-31, f"{v['hex'].upper()}    RGB {' '.join(map(str, rgb(v['hex'])))}    CMYK {' '.join(map(str, v['cmyk']))}"); para(c, v.get("use", ""), M+138, y-37, W-2*M-138, B, 9.5, ink); y -= 74
y -= 18; head("Τυπογραφία", y); y -= 46; c.setFont(HF, 32); c.drawString(M, y, F["heading"].get("sample", brand["name"])); y -= 20; c.setFont(B, 9.5); c.drawString(M, y, f"Τίτλοι: {F['heading']['name']} {F['heading'].get('weight', 600)}")
y = para(c, F["body"].get("sample", "Το κείμενο της επιχείρησης γράφεται με αυτή τη γραμματοσειρά, σε ελληνικά και English, με αριθμούς 0123456789."), M, y-14, W-2*M, B, 13, ink, 1.5); c.setFont(B, 9.5); c.drawString(M, y-12, f"Κείμενα: {F['body']['name']} 400 και 700")
c.showPage(); c.save()
soc, sta, content = {}, {}, None
if len(sys.argv) > 4:
    from scene import Kit, print_pdf
    import social, stationery, brandbook, products, office, web
    content = json.loads(Path(sys.argv[4]).read_text("utf-8")); kit = Kit(brand, lg, content); pics = products.pictures(kit, root/"syskevasia/eikones"); soc, sta, lab, site = social.make(kit, pics), stationery.make(kit), products.labels(kit), web.make(kit, pics)
    for n, s in soc.items():
        f = root/"social"/f"{n}.png"; f.parent.mkdir(parents=True, exist_ok=True); s.png(f); g = root/"social/svg"/f"{n.replace('/', '-')}.svg"; g.parent.mkdir(exist_ok=True); g.write_text(s.svg(), "utf-8")
    (root/"entypa").mkdir()
    for n, (t, ss) in sta.items(): print_pdf(root/"entypa"/f"{n}.pdf", ss, brand, f"{brand['name']}: {t}")
    for n, (t, ss) in lab.items(): print_pdf(root/"syskevasia"/f"{n}.pdf", ss, brand, f"{brand['name']}: {t}"); (root/"syskevasia"/f"{n}.svg").write_text(ss[0].svg(), "utf-8")
    if not pics: shutil.rmtree(root/"syskevasia")
    (root/"site").mkdir()
    for n, s in site.items(): s.png(root/"site"/f"{n}.png", s.w*(2 if s.w < 500 else 1)); (root/"site"/f"{n}.svg").write_text(s.svg(), "utf-8")
    office.make(kit, D["logo/png"]/(f"{slug}-horizontal-color.png" if lg.mark else f"{slug}-wordmark-color.png"), root/"office")
    g = Image.new("RGB", (1080*3//2+24, 1350*3//2+24), brand["colors"]["paper"]["hex"])
    for i, j in enumerate(brandbook.GRID): g.paste(Image.open(root/"social/instagram"/f"post-{j}.png").convert("RGB").resize((540, 675), Image.LANCZOS), (i % 3*552, i//3*687))
    g.save(root/"social/instagram/plegma-9.png")
    (root/"entypa/ypografi-email.html").write_text(stationery.signature(kit, f"{slug}-horizontal-color.png" if lg.mark else f"{slug}-wordmark-color.png"), "utf-8")
    content["_toc"], _ = brandbook.make(kit, soc, sta, root/"brand-book.pdf", lab, site, pics); toc, pages = brandbook.make(kit, soc, sta, root/"brand-book.pdf", lab, site, pics)
if len(sys.argv) > 5:
    import strategy
    print("Στρατηγική: %d σελίδες, %d πηγές" % strategy.make(brand, sys.argv[5], root/"stratigiki.pdf"))
(root/"ΔΙΑΒΑΣΕ ΜΕ.txt").write_text(f"""{brand['name']}: αρχεία εταιρικής ταυτότητας

logo/svg        για ιστοσελίδες και επεξεργασία (Illustrator, Figma, Inkscape)
logo/pdf-cmyk   για τυπογραφείο
logo/pdf-rgb    για οθόνη και γενική χρήση
colors.css, .ase τα χρώματα για site και για Adobe
logo/png        διάφανο φόντο, 2400 px, για Word, email, social
{"social          εικόνες ανά πλατφόρμα (PNG) και επεξεργάσιμα SVG" + chr(10) + "entypa          PDF για τυπογραφείο σε πραγματικό μέγεθος, CMYK, με σημάδια κοπής, και υπογραφή email" + chr(10) + "site            σχέδιο αρχικής σελίδας για υπολογιστή και κινητό" + chr(10) + "office          επιστολόχαρτο και τιμολόγιο σε Word (θέλουν εγκατεστημένες τις γραμματοσειρές του φακέλου fonts)" + chr(10) + ("syskevasia      ετικέτες PDF για τυπογραφείο, SVG και εικόνες προϊόντων (οι θέσεις σε αγκύλες συμπληρώνονται)" + chr(10) if pics else "") + "brand-book.pdf  οδηγός χρήσης" + chr(10) if content else ""}icons           favicon, εικονίδια εφαρμογής, avatar για social (head.html για τη σελίδα)
fonts           γραμματοσειρές με άδεια SIL OFL (δωρεάν και για εμπορική χρήση)

Καταλήξεις: color = έγχρωμο, on-dark = για σκούρο φόντο, black / white = μονόχρωμο

Τα CMYK είναι υπολογισμένα από τα RGB, χωρίς χρωματικό προφίλ. Πριν από μεγάλη εκτύπωση ζητήστε δοκίμιο.
Δεν έχει γίνει νομικός έλεγχος σήματος. Πριν από κατοχύρωση χρειάζεται έρευνα σε ΟΒΙ και EUIPO.
""", "utf-8")
# ---------- έλεγχος ----------
bad = []; warn = []; count = 0
def ok(t, m, w=False):
    global count; count += 1
    if not t: (warn if w else bad).append(m)
for f in D["logo/svg"].glob("*.svg"): t = f.read_text("utf-8"); ok("<text" not in t and "<image" not in t and "<path" in t, f"{f.name}: όχι καθαρά διανυσματικό")
for f in D["logo/png"].glob("*.png"):
    im = Image.open(f); al = im.convert("RGBA").getchannel("A"); ok(al.getpixel((0, 0)) == 0 and al.getextrema()[1] == 255, f"{f.name}: φόντο ή κενό"); ok(max(im.size) == 2400, f"{f.name}: μέγεθος")
for f in D["logo/pdf-cmyk"].glob("*.pdf"):
    ops = PdfReader(str(f)).pages[0].get_contents().get_data().split(); ok(b"k" in ops and b"rg" not in ops, f"{f.name}: περιέχει RGB")
for f, s in (("apple-touch-icon", 180), ("app-icon-192", 192), ("app-icon-512", 512), ("app-icon-1024", 1024)): ok(Image.open(I/f"{f}.png").size == (s, s), f"{f}: διαστάσεις")
ok(Image.open(I/"favicon.ico").info["sizes"] >= {(16, 16), (32, 32), (48, 48)}, "favicon.ico: λείπουν μεγέθη")
for p, bg, what in ((brand["light"], paper, "ανοιχτό"), (brand["ondark"], dark, "σκούρο")):
    for r in {r for _, r in locks["horizontal" if lg.mark else "wordmark"].items}: v = contrast(p[r], bg); ok(v >= 3, f"αντίθεση {r} σε {what} φόντο {v:.1f}:1 (στόχος 3:1)", True)
ok(contrast(ink, paper) >= 7, f"κείμενο σε χαρτί {contrast(ink, paper):.1f}:1 (στόχος 7:1)")
for r in ("primary", "accent", "ink", "dark"): ok(sum(C[r]["cmyk"]) <= 300, f"{r}: συνολικό μελάνι {sum(C[r]['cmyk'])}% (όριο 300%)")
ok(lg.horizontal().overlap() < .02 and ic.overlap() < .02, "σχήματα διαφορετικού χρώματος καλύπτονται, άρα η μονόχρωμη έκδοση χάνει λεπτομέρεια")
ok(len(PdfReader(str(sheet)).pages) == 2, "φύλλο ταυτότητας: σελίδες")
for n, s in soc.items():
    im = Image.open(root/"social"/f"{n}.png"); ok(im.size == (s.w, s.h), f"social/{n}: διαστάσεις {im.size}"); ok(not s.bad_safe(), f"social/{n}: στοιχείο έξω από την ασφαλή ζώνη {s.bad_safe()[:1]}")
for d, n, t, ss in [("entypa", n, *v) for n, v in sta.items()]+[("syskevasia", n, *v) for n, v in (lab.items() if content else ())]:
    r = PdfReader(str(root/d/f"{n}.pdf")); ok(len(r.pages) == len(ss), f"{n}: σελίδες")
    for pg, s in zip(r.pages, ss):
        ops = pg.get_contents().get_data().split(); ok(b"rg" not in ops and b"RG" not in ops, f"{n}: περιέχει RGB"); tb = pg.trimbox; ok(abs(float(tb.width)/72*25.4-s.w) < .2 and abs(float(tb.height)/72*25.4-s.h) < .2, f"{n}: τελικό μέγεθος"); ok(not s.bad_safe(), f"{n}: στοιχείο πολύ κοντά στην κοπή {s.bad_safe()[:1]}")
if content:
    import zipfile; from xml.dom import minidom
    for n in ("epistoloxarto", "timologio"):
        with zipfile.ZipFile(root/"office"/f"{n}.docx") as q: ok(q.testzip() is None and all(minidom.parseString(q.read(i)) for i in q.namelist() if i.endswith((".xml", ".rels"))), f"{n}.docx: χαλασμένο αρχείο")
    for n, s in site.items(): ok(not s.bad_safe(), f"site/{n}: στοιχείο έξω από τη σελίδα {s.bad_safe()[:1]}")
    ok(len(lab) == len({*lab}) == len(content.get("products", [])[:6]), "συσκευασία: λείπει ετικέτα (ίδιο όνομα σε δύο προϊόντα;)")
q = (root/"colors.ase").read_bytes(); ok(q[:4] == b"ASEF" and int.from_bytes(q[8:12], "big") == 5, "colors.ase: μορφή")
if content: ok(len(PdfReader(str(root/"brand-book.pdf")).pages) == pages == (27 if pics else 25), "brand book: σελίδες"); ok(content["_toc"] == toc, "brand book: περιεχόμενα")
(root/"elegxos.txt").write_text(f"Αυτόματοι έλεγχοι αρχείων: {count}\nΣφάλματα: {len(bad)}\n" + "".join(f"- {x}\n" for x in bad+warn), "utf-8")
z = shutil.make_archive(str(root), "zip", root.parent, root.name); pdf_png(sheet, root.parent/"_sheet", 80)
print(f"Έλεγχοι: {count}, σφάλματα: {len(bad)}, προειδοποιήσεις: {len(warn)}"); [print("ΣΦΑΛΜΑ", b) for b in bad]; [print("ΠΡΟΣΟΧΗ", b) for b in warn]; print(z)
if content: pdf_png(root/"brand-book.pdf", root.parent/"_book", 50)
if len(sys.argv) > 5: pdf_png(root/"stratigiki.pdf", root.parent/"_strat", 60)
sys.exit(bool(bad))
