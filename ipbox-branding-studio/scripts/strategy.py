"""PDF στρατηγικής.  make(brand, strategy.json, out). Μορφή στο references/strategy.md"""
import json
from reportlab.pdfgen import canvas
from common import *
W, H, M = 595, 842, 58; TITLES = ["Σύνοψη", "Η επιχείρηση", "Τι αλλάζει στην αγορά", "Ανταγωνισμός", "Το κοινό", "Το πρόβλημα που λύνουμε", "Θέση στην αγορά", "Υπόσχεση και αποδείξεις", "Προσωπικότητα και φωνή", "Μηνύματα ανά κοινό", "Οπτική κατεύθυνση", "Πού και πώς θα φαινόμαστε", "Πλάνο 90 ημερών", "Τι μετράμε και τι δεν ξέρουμε"]

def make(brand, path, out):
    S = json.loads(open(path, encoding="utf-8").read()); sec = S["sections"]; ink, paper = brand["colors"]["ink"]["hex"], brand["colors"]["paper"]["hex"]; F = brand["fonts"]; prim = brand["colors"]["primary"]["hex"]; grey = brand["colors"]["accent"]["hex"]
    if len(sec) != 14: raise SystemExit(f"strategy.json: θέλει 14 ενότητες, έχει {len(sec)}")
    HF, B, BB = pdf_font(F["heading"]["name"], F["heading"].get("weight", 700)), pdf_font(F["body"]["name"], 400), pdf_font(F["body"]["name"], 700); c = canvas.Canvas(str(out), pagesize=(W, H)); c.setTitle(f"{brand['name']}: στρατηγική"); src = []; n = [0]
    def new(): 
        if n[0]: c.showPage()
        n[0] += 1; c.setFillColor(HexColor("#FFFFFF")); c.rect(0, 0, W, H, stroke=0, fill=1); c.setFillColor(HexColor(ink)); c.setFont(B, 9); c.drawString(M, 30, f"{brand['name']}: στρατηγική"); c.drawRightString(W-M, 30, str(n[0])); return H-M
    def height(s, w, f, z, l): 
        k, line = 1, ""
        for x in s.split():
            t = (line+" "+x).strip()
            if line and pdfmetrics.stringWidth(t, f, z) > w: k += 1; line = x
            else: line = t
        return k*z*l
    y = new(); y = para(c, brand["name"], M, y-60, W-2*M, HF, 40, ink, 1.15); y = para(c, "Στρατηγική μάρκας", M, y-4, W-2*M, B, 20, ink); y = para(c, S.get("date", ""), M, y-8, W-2*M, B, 12, grey)
    y = para(c, "Πώς διαβάζεται: κάθε στοιχείο από έρευνα έχει αριθμό πηγής. Ό,τι είναι δική μας εκτίμηση γράφει «Υπόθεση» και θέλει επιβεβαίωση.", M, y-26, W-2*M, B, 12, ink, 1.5)-30
    for i, s in enumerate(sec): c.setFont(B, 13); c.setFillColor(HexColor(ink)); c.drawString(M, y, f"{i+1}.  {s['title']}"); y -= 27
    y = new()
    for i, s in enumerate(sec):
        if y < 210: y = new()
        c.bookmarkPage(f"s{i}"); c.addOutlineEntry(s["title"], f"s{i}"); y = para(c, f"{i+1}. {s['title']}", M, y-(0 if y > H-M-5 else 22), W-2*M, HF, 21, ink, 1.2)-8
        for b in s["body"]:
            kind, t = ("p", b) if isinstance(b, str) else next((q, b[q]) for q in ("fact", "assume", "item", "sub", "table") if q in b)
            if kind == "table":
                cols = len(t[0]); cw = (W-2*M)/cols
                for j, row in enumerate(t):
                    f = BB if j == 0 else B; h = max(height(x, cw-12, f, 10, 1.4) for x in row)+10
                    if y-h < 60: y = new()
                    c.setStrokeColor(HexColor(ink)); c.setLineWidth(.4); c.line(M, y, W-M, y)
                    for q, x in enumerate(row): para(c, x, M+q*cw, y-5, cw-12, f, 10, ink)
                    y -= h
                y -= 12; continue
            if kind == "fact":
                u = (b["source"], b["url"]); src.append(u) if u not in src else None; t = f"{t} [{src.index(u)+1}]"
            if kind == "assume": t = "Υπόθεση: "+t
            f, z, ind = (BB, 12, 0) if kind == "sub" else (B, 11, 14 if kind in ("item", "assume", "fact") else 0); h = height(t, W-2*M-ind, f, z, 1.5)
            if y-h < 60: y = new()
            if kind in ("fact", "assume"): c.setFillColor(HexColor(prim if kind == "fact" else grey)); c.rect(M, y-h-1, 2.5, h, stroke=0, fill=kind == "fact"); c.setStrokeColor(HexColor(grey)); c.setLineWidth(.6); kind == "assume" and c.rect(M, y-h-1, 2.5, h, stroke=1, fill=0)
            if kind == "item": c.setFillColor(HexColor(ink)); c.circle(M+3, y-7.5, 1.6, stroke=0, fill=1)
            y = para(c, t, M+ind, y, W-2*M-ind, f, z, ink, 1.5)-8
    if y < 200: y = new()
    y = para(c, "Πηγές", M, y-22, W-2*M, HF, 21, ink)-8
    for i, (a, u) in enumerate(src):
        if y < 80: y = new()
        y0 = y; y = para(c, f"[{i+1}] {a}", M, y, W-2*M, B, 10, ink); e = u if pdfmetrics.stringWidth(u, B, 8.5) < W-2*M else u[:95]+"..."; y = para(c, e, M, y, W-2*M, B, 8.5, grey)-6; c.linkURL(u, (M, y, W-M, y0))
    c.save(); return n[0], len(src)
