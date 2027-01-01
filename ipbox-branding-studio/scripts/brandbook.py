"""Brand book (23 σελίδες, οριζόντιο).  make(kit, social, stationery, out)"""
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from logokit import draw, Art, ROLES, rect
from common import *
from scene import Scene, Kit
W, H, M = 1190, 842, 64
GRID = (4, 1, 5, 2, 6, 3, 8, 7, 9)     # σειρά των αναρτήσεων στο πλέγμα

def make(k, soc, sta, out, lab={}, web={}, pics={}):
    b, lg, c = k.b, k.lg, k.c; C = b["colors"]; F = b["fonts"]; cv = canvas.Canvas(str(out), pagesize=(W, H)); cv.setTitle(f"{b['name']}: brand book")
    HF, B, BB = pdf_font(F["heading"]["name"], F["heading"].get("weight", 700)), pdf_font(F["body"]["name"], 400), pdf_font(F["body"]["name"], 700)
    ink, paper, L, D = k.ink, k.paper, b["light"], b["ondark"]; pg = [0]; WH = dict.fromkeys(ROLES, "#FFFFFF"); BK = dict.fromkeys(ROLES, "#000000"); toc = []
    def box(x, y, w, h, col, line=None):
        cv.setFillColor(HexColor(col)); cv.setLineWidth(.6)
        if line: cv.setStrokeColor(HexColor(line))
        cv.rect(x, y, w, h, stroke=bool(line), fill=1)
    def page(title, text=None, bg=None, fg=None):
        pg[0] += 1; bg = bg or paper; fg = fg or ink; box(0, 0, W, H, bg)
        if title:
            toc.append((title, pg[0])); cv.bookmarkPage(title); cv.addOutlineEntry(title, title); cv.setFillColor(HexColor(fg)); cv.setFont(HF, 34); cv.drawString(M, H-M-30, title); cv.setFont(B, 10); cv.drawRightString(W-M, 34, str(pg[0])); cv.drawString(M, 34, b["name"])
            if text: para(cv, text, M, H-M-56, 620, B, 14, fg, 1.5)
    def label(s, x, y, col=None, size=11): cv.setFont(B, size); cv.setFillColor(HexColor(col or ink)); cv.drawString(x, y, s)
    def scenes(items, x, y, w, h, gap=26, labels=True):
        """Βάζει σκηνές σε μία σειρά με ίδιο ύψος, χωρίς να ξεπερνούν το πλάτος."""
        r = [s.w/s.h for _, s in items]; hh = min(h, (w-gap*(len(items)-1))/sum(r)); xx = x
        for (n, s), a in zip(items, r):
            if not s.ops or s.ops[0][0].area < s.w*s.h: box(xx, y+h-hh, hh*a, hh, "#FFFFFF")
            s.draw(cv, xx, y+h-hh, hh*a, frame=k.mix(paper, ink, .2))
            if labels: label(n, xx, y+h-hh-18)
            xx += hh*a+gap
    main = "horizontal" if lg.mark else "wordmark"; tag = bool(lg.tagline)
    # 1 εξώφυλλο
    page(None); s = Scene(W, H, k.primary); x = s.art(k.lg.horizontal(tag), M, 90, 520, 300, k.theme("primary")[3])[2]; k.giant(s, k.theme("primary")[4], 600, 330, 720); s.draw(cv, 0, 0, W); cv.setFont(HF, 26); cv.setFillColor(HexColor(k.onprimary)); cv.drawString(M, M, "Brand book"); cv.showPage()
    TOC = pg[0]+1; plan = c.get("_toc"); page("Περιεχόμενα"); y = H-190
    for i, (t, n) in enumerate(plan or []): xx = M+(i//13)*540; yy = y-(i % 13)*42; label(t, xx, yy, size=16); cv.drawRightString(xx+470, yy, str(n)); cv.linkAbsolute("", t, (xx, yy-10, xx+470, yy+20))
    cv.showPage()
    st = c.get("strategy", {})
    page("Ποιοι είμαστε", bg=k.dark, fg=paper); y = para(cv, st.get("position", c["sub"]), M, H-190, 900, HF, 36, paper, 1.3); para(cv, st.get("audience", ""), M, y-40, 640, B, 16, paper, 1.55); cv.showPage()
    v = c.get("voice", {}); page("Πώς μιλάμε", "Ο τρόπος που γράφουμε είναι ίδιος παντού: στο site, στα social, στο email.")
    for x, t, a in ((M, "Κάνουμε", v.get("is", [])), (W/2, "Δεν κάνουμε", v.get("isnt", []))):
        cv.setFont(BB, 16); cv.setFillColor(HexColor(ink)); cv.drawString(x, H-210, t); y = H-230
        for q in a: y = para(cv, q, x, y, 460, B, 15, ink, 1.45)-12
    y = 330
    if v.get("pairs"):
        for x, t in ((M, "Αντί για"), (W/2, "Γράφουμε")): cv.setFont(BB, 13); cv.setFillColor(HexColor(ink)); cv.drawString(x, y, t)
        for a, z in v["pairs"][:4]: y -= 18; cv.setStrokeColor(HexColor(ink)); cv.setLineWidth(.5); cv.line(M, y, W-M, y); y2 = para(cv, a, M, y-8, 470, B, 15, k.accent); y = min(y2, para(cv, z, W/2, y-8, 470, BB, 15, ink))-8
    cv.showPage()
    page("Η ιδέα του λογότυπου"); draw(cv, k.sym, M, 150, 470, 470, L); y = para(cv, lg.title, 640, 560, 480, HF, 28, ink); para(cv, lg.idea, 640, y-10, 440, B, 17, ink, 1.55); cv.showPage()
    page("Το βασικό λογότυπο", "Η πρώτη επιλογή για κάθε χρήση."); draw(cv, k.h, M+110, 160, W-2*M-220, 400, L); cv.showPage()
    # χώρος
    page("Χώρος προστασίας", "Γύρω από το λογότυπο αφήνουμε κενό ίσο με το μισό ύψος του. Εκεί δεν μπαίνει κείμενο, εικόνα ή άλλο λογότυπο."); a = k.h; q = .5*a.h; s = min(860/(a.w+2*q), 440/(a.h+2*q)); w, h, q = a.w*s, a.h*s, q*s; x = (W-w)/2; y = 100+(440-h)/2
    box(x-q, y-q, w+2*q, h+2*q, k.mix(paper, k.primary, .14)); box(x, y, w, h, paper); draw(cv, a, x, y, w, h, L); cv.showPage()
    page("Ελάχιστο μέγεθος", "Κάτω από αυτά τα όρια βάζουμε μόνο το εικονίδιο."); mm = 72/25.4; draw(cv, k.h, M, 430, 25*mm, 80, L, "left"); label("Έντυπο: 25 mm πλάτος", M, 400, size=14); draw(cv, k.h, 420, 430, 90, 80, L, "left"); label("Οθόνη: 120 px πλάτος", 420, 400, size=14); draw(cv, k.lg.icon, 780, 440, 8*mm, 8*mm, L); label("Εικονίδιο: 8 mm ή 16 px", 780, 400, size=14); cv.showPage()
    page("Εκδόσεις", "Κάθε έκδοση υπάρχει έτοιμη στον φάκελο logo."); it = [(n, a) for n, a in lg.lockups().items()][:6]; names = {"wordmark": "Μόνο το όνομα", "icon": "Εικονίδιο", "mark": "Σήμα", "horizontal": "Οριζόντια", "stacked": "Κάθετη", "horizontal-tagline": "Οριζόντια με υπότιτλο", "stacked-tagline": "Κάθετη με υπότιτλο"}
    for i, (n, a) in enumerate(it): x = M+(i % 3)*360; y = 370-(i//3)*280; box(x, y, 340, 230, "#FFFFFF"); draw(cv, a, x+50, y+45, 240, 140, L); label(names[n], x, y-18, size=12)
    cv.showPage()
    page("Χρωματικές εκδόσεις", "Έγχρωμο όπου γίνεται. Μονόχρωμο σε σφραγίδα, χάραξη ή όταν τυπώνουμε ένα χρώμα."); gm = k.theme("primary")[3]
    for i, (bg, col, t) in enumerate(((paper, L, "Σε ανοιχτό"), (k.dark, D, "Σε σκούρο"), (k.primary, gm, "Στο βασικό χρώμα"), ("#FFFFFF", BK, "Μαύρο"), ("#000000", WH, "Λευκό"))):
        x = M+(i % 3)*360; y = 370-(i//3)*280; box(x, y, 340, 230, bg, k.mix(paper, ink, .25)); a = k.h if i < 2 else k.h.mono(); draw(cv, a, x+50, y+45, 240, 140, col); label(t, x, y-18, size=12)
    cv.showPage()
    page("Τι δεν κάνουμε", "Χρησιμοποιούμε πάντα τα έτοιμα αρχεία."); a = k.h
    for i, t in enumerate(("Δεν το παραμορφώνουμε", "Δεν το γέρνουμε", "Δεν αλλάζουμε χρώματα", "Δεν το βάζουμε σε φόντο που το σβήνει", "Δεν βάζουμε σκιά", "Δεν αλλάζουμε τη θέση του σήματος")):
        x = M+(i % 3)*360; y = 370-(i//3)*280; box(x, y, 340, 230, k.mix(k.dark, paper, .3) if i == 3 else "#FFFFFF"); cv.saveState(); cv.translate(x+170, y+115)
        if i == 0: cv.scale(1.25, .6)
        if i == 1: cv.rotate(-14)
        if i == 4: draw(cv, a.mono(), -106, -76, 220, 140, {"ink": "#BBBBBB"})
        if i == 5 and lg.mark: draw(cv, lg.word and Art(*lg.word.items), -110, -50, 140, 100, L); draw(cv, k.sym, 50, -10, 70, 70, L)
        else: draw(cv, a, -110, -70, 220, 140, dict(zip(L, ("#7A3FF2", "#1FA66A", "#1463C7"))) if i == 2 else dict.fromkeys(L, k.dark) if i == 3 else L)
        cv.restoreState(); label(t, x, y-18, size=12)
    cv.showPage()
    R = ("primary", "accent", "ink", "paper", "dark"); page("Χρώματα"); x = M; ww = (.34, .14, .16, .2, .16); TW = W-2*M
    for r, f in zip(R, ww): v = C[r]; box(x, 330, TW*f, 330, v["hex"], k.mix(paper, ink, .25) if r == "paper" else None); x += TW*f
    x = M; cw = TW/5
    for r in R: v = C[r]; y = para(cv, v["name"], x, 300, cw-16, BB, 14, ink); y = para(cv, f"{v['hex'].upper()}", x, y-6, cw, B, 12, ink); y = para(cv, "RGB "+" ".join(map(str, rgb(v["hex"]))), x, y, cw, B, 12, ink); y = para(cv, "CMYK "+" ".join(map(str, v["cmyk"])), x, y, cw, B, 12, ink); para(cv, v.get("use", ""), x, y-6, cw-22, B, 11, ink); x += cw
    cv.showPage()
    page("Ποιο χρώμα πάνω σε ποιο", "Οι αριθμοί είναι η αντίθεση κατά WCAG. Μικρά κείμενα θέλουν 4,5 και πάνω, μεγάλοι τίτλοι 3."); prs = [(ink, paper), (C["accent"]["hex"], paper), (k.primary, paper), (paper, k.dark), (D["primary"], k.dark), (k.onprimary, k.primary)]
    for i, (f, g) in enumerate(prs): x = M+(i % 3)*360; y = 370-(i//3)*280; r = contrast(f, g); box(x, y, 340, 230, g, k.mix(paper, ink, .25)); cv.setFillColor(HexColor(f)); cv.setFont(HF, 72); cv.drawString(x+28, y+90, "Αα"); cv.setFont(BB, 22); cv.drawRightString(x+312, y+98, f"{r:.1f}".replace(".", ",")); label("Για όλα τα κείμενα" if r >= 4.5 else "Μόνο μεγάλα γράμματα και σχήματα" if r >= 3 else "Μόνο διακοσμητικά", x, y-18, size=12)
    cv.showPage()
    page("Τυπογραφία"); y = para(cv, F["heading"]["name"], M, H-160, 700, HF, 84, ink, 1.1); label(f"Τίτλοι: {F['heading']['name']} {F['heading'].get('weight', 700)}. Κείμενα: {F['body']['name']} 400 και 700. Άδεια SIL OFL, δωρεάν για κάθε χρήση.", M, y-26, size=14)
    y -= 70; y = para(cv, "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ αβγδεζηθικλμνξοπρστυφχψω άέήίόύώϊϋ", M, y, W-2*M, HF, 28, ink, 1.4); y = para(cv, "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 €%&@?!", M, y-14, W-2*M, B, 28, ink, 1.4); cv.showPage()
    page("Ιεραρχία κειμένου"); y = H-170
    for n, f, z, t in (("Τίτλος, 48", HF, 48, c["headline"]), ("Υπότιτλος, 24", HF, 24, c["posts"][0]["title"]), ("Κείμενο, 16", B, 16, c["services"][0]["text"]), ("Λεζάντα, 12", B, 12, " | ".join(x for x in c["contact"].values() if x))): label(n, M, y-z*.75, k.accent, 12); y = para(cv, t, M+190, y, 760, f, z, ink, 1.4 if z < 20 else 1.15)-44
    cv.showPage()
    page("Το μεγάλο σήμα και το μοτίβο", "Το σήμα μεγαλώνει, κόβεται στην άκρη και πιάνει μόνο τον άδειο χώρο. Το μοτίβο πάει σε φακέλους, χαρτί περιτυλίγματος και φόντα."); g = Scene(500, 500, k.primary); k.giant(g, k.theme("primary")[4], 130, 150, 520); p = Scene(500, 500, k.dark); k.pattern(p, k.theme("dark")[4], 74, 40, D["primary"]); g.draw(cv, M, 80, 500); p.draw(cv, W-M-500, 80, 500); cv.showPage()
    page("Φωτογραφία", "Οδηγίες για φωτογράφο ή για επιλογή έτοιμων εικόνων."); y = H-230
    for q in c.get("photo", []): cv.setStrokeColor(HexColor(ink)); cv.setLineWidth(.5); cv.line(M, y, W-M, y); y = para(cv, q, M, y-16, 900, B, 22, ink, 1.4)-22
    cv.showPage()
    g = lambda *n: [(x.split("/")[1], soc[x]) for x in n]
    page("Instagram, TikTok, Pinterest"); scenes(g("instagram/post-1", "instagram/post-2", "instagram/story-3", "tiktok/video-cover", "pinterest/pin"), M, 60, W-2*M, H-230); cv.showPage()
    page("Facebook, LinkedIn, YouTube"); scenes(g("facebook/cover", "youtube/banner"), M, 380, W-2*M, 300); scenes(g("linkedin/profile-cover", "youtube/thumbnail"), M, 80, W-2*M, 220); cv.showPage()
    page("Εννέα αναρτήσεις στη σειρά", "Έτσι φαίνεται το προφίλ. Εναλλάσσουμε προϊόν, μήνυμα και σχήμα, ώστε να μην πέφτουν δύο ίδια δίπλα δίπλα.")
    for i in range(9): soc[f"instagram/post-{GRID[i]}"].draw(cv, M+(i % 3)*160+290, H-330-(i//3)*193, 152)
    cv.showPage()
    e = lambda n: [(sta[n][0]+(", πίσω" if i else ""), s) for i, s in enumerate(sta[n][1])]
    page("Κάρτα και φάκελος"); scenes(e("karta-85x55"), M, 390, 800, 290); scenes(e("fakelos-DL"), M, 80, 800, 240); cv.showPage()
    page("Επιστολόχαρτο, τιμολόγιο, κατάλογος, φυλλάδιο"); scenes(e("epistoloxarto-A4")+e("timologio-A4")+e("katalogos-A4")+e("fylladio-A5"), M, 60, W-2*M, H-230); cv.showPage()
    page("Ταμπέλα, roll-up, αυτοκόλλητο"); scenes(e("tampela-3000x800"), M, 420, 700, 240); scenes(e("aytokollito-100x100"), M, 90, 260, 260); scenes(e("rollup-850x2000"), W-M-250, 60, 250, H-230); cv.showPage()
    if pics:
        page(None); s = Scene(W, H); s.image(pics.get("seira") or next(iter(pics.values())), 0, 0, W, H); s.draw(cv, 0, 0, W); toc.append(("Τα προϊόντα", pg[0])); cv.bookmarkPage("Τα προϊόντα"); cv.showPage()
        page("Ετικέτες", "Οι θέσεις σε [αγκύλες] συμπληρώνονται από την επιχείρηση πριν από την εκτύπωση."); L2 = [(t.replace("Ετικέτα: ", ""), s[0]) for t, s in lab.values()]; h2 = (H-250)/(2 if len(L2) > 2 else 1)-34; scenes(L2[:2] if len(L2) > 2 else L2, M, H-190-h2, W-2*M, h2)
        if len(L2) > 2: scenes(L2[2:5], M, 74, W-2*M, h2)
        cv.showPage()
    if web: page("Ιστοσελίδα", "Σχέδιο αρχικής σελίδας για υπολογιστή και κινητό."); scenes([("Υπολογιστής", web["arxiki-ypologistis"]), ("Κινητό", web["arxiki-kinito"])], M+200, 60, W-2*M-200, H-230, 60); cv.showPage()
    page("Τα αρχεία"); y = H-180
    for a, t in (("logo", "SVG για site, PDF CMYK για τυπογραφείο, PNG για Word και email"), ("icons", "Favicon, εικονίδια εφαρμογής, αρχείο head.html"), ("social", "Έτοιμες εικόνες ανά πλατφόρμα, PNG και SVG"), *([("syskevasia", "Ετικέτες για τυπογραφείο και εικόνες προϊόντων")] if pics else []), ("site", "Σχέδιο αρχικής σελίδας, PNG και SVG"), ("office", "Επιστολόχαρτο και τιμολόγιο σε Word"), ("entypa", "PDF σε πραγματικό μέγεθος με ξάκρισμα 3 mm (10 mm στα μεγάλα)"), ("fonts", "Οι γραμματοσειρές με την άδειά τους"), ("colors.css, colors.ase", "Τα χρώματα για site και για προγράμματα Adobe")): cv.setFont(BB, 18); cv.setFillColor(HexColor(ink)); cv.drawString(M, y, a); para(cv, t, M+230, y+17, 760, B, 17, ink); y -= 46
    para(cv, "Τα χρώματα CMYK υπολογίστηκαν χωρίς χρωματικό προφίλ. Πριν από μεγάλη εκτύπωση ζητάμε δοκίμιο.", M, y-10, 800, B, 14, ink); cv.showPage()
    cv.save(); return [t for t in toc if t[0] != "Περιεχόμενα"], pg[0]
