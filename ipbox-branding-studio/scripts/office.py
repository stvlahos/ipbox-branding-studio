"""Αρχεία γραφείου και Adobe χωρίς πρόσθετες βιβλιοθήκες: DOCX (επιστολόχαρτο, τιμολόγιο) και παλέτα ASE."""
import html, struct, zipfile
from PIL import Image
from common import rgb
X = "http://schemas.openxmlformats.org/"; HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
LETTER = ["[Ημερομηνία]", "Προς: [Όνομα παραλήπτη]", "Θέμα: [Θέμα επιστολής]", "Αγαπητέ κύριε, αγαπητή κυρία,", "[Κείμενο επιστολής]", "", "Με εκτίμηση,", "[Όνομα και θέση]"]
INV_HEAD = ["Αριθμός: [0000]", "Ημερομηνία: [ΗΗ/ΜΜ/ΕΕΕΕ]", "Πελάτης: [Επωνυμία, ΑΦΜ, διεύθυνση]"]
INV_COLS = ["Περιγραφή", "Ποσότητα", "Τιμή", "Σύνολο"]; INV_ROW = ["[Είδος]", "[0]", "[0,00 €]", "[0,00 €]"]; INV_SUM = ["Καθαρή αξία: [0,00 €]", "ΦΠΑ: [0,00 €]", "Πληρωτέο: [0,00 €]"]

def ase(brand, out):
    b = b""; C = brand["colors"]
    for r in ("primary", "accent", "ink", "paper", "dark"):
        n = (f"{brand['name']} {C[r]['name']}\0").encode("utf-16-be"); d = struct.pack(">H", len(n)//2)+n+b"RGB "+struct.pack(">3f", *(v/255 for v in rgb(C[r]["hex"])))+struct.pack(">H", 0); b += struct.pack(">HI", 1, len(d))+d
    out.write_bytes(b"ASEF"+struct.pack(">HHI", 1, 0, 5)+b)
def par(t, bold=False, align="left", size=21, color=None, font=None):
    rp = (f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>' if font else "")+("<w:b/>" if bold else "")+(f'<w:color w:val="{color[1:]}"/>' if color else "")+f'<w:sz w:val="{size}"/>'
    return f'<w:p><w:pPr><w:jc w:val="{align}"/></w:pPr><w:r><w:rPr>{rp}</w:rPr><w:t xml:space="preserve">{html.escape(t)}</w:t></w:r></w:p>'
def docx(k, logo, body, out):
    iw, ih = Image.open(logo).size; cx = 1950000; cy = round(cx*ih/iw)
    if cy > 700000: cx, cy = round(cx*700000/cy), 700000
    pic = f'<w:p><w:pPr><w:spacing w:after="600"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="1" name="logo" descr="{html.escape(k.b["name"])}"/><a:graphic xmlns:a="{X}drawingml/2006/main"><a:graphicData uri="{X}drawingml/2006/picture"><pic:pic xmlns:pic="{X}drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="1" name="logo.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId2"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    q = k.c["contact"]; foot = " | ".join(q[x] for x in ("legal", "phone", "email", "web") if q.get(x)); R = f"{X}officeDocument/2006/relationships"; W = f'xmlns:w="{X}wordprocessingml/2006/main"'; M = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", HEAD+f'<Types xmlns="{X}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'+"".join(f'<Override PartName="/word/{n}.xml" ContentType="{M}{t}+xml"/>' for n, t in (("document", "document.main"), ("styles", "styles"), ("footer1", "footer")))+"</Types>")
        z.writestr("_rels/.rels", HEAD+f'<Relationships xmlns="{X}package/2006/relationships"><Relationship Id="rId1" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/_rels/document.xml.rels", HEAD+f'<Relationships xmlns="{X}package/2006/relationships"><Relationship Id="rId1" Type="{R}/styles" Target="styles.xml"/><Relationship Id="rId2" Type="{R}/image" Target="media/logo.png"/><Relationship Id="rId3" Type="{R}/footer" Target="footer1.xml"/></Relationships>')
        z.writestr("word/styles.xml", HEAD+f'<w:styles {W}><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="{k.bf}" w:hAnsi="{k.bf}" w:cs="{k.bf}"/><w:color w:val="{k.ink[1:]}"/><w:sz w:val="21"/><w:lang w:val="el-GR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="288" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults></w:styles>')
        z.writestr("word/footer1.xml", HEAD+f'<w:ftr {W}>{par(foot, size=16, color=k.accent if k.accent != k.ink else None)}</w:ftr>'); z.write(logo, "word/media/logo.png")
        z.writestr("word/document.xml", HEAD+f'<w:document {W} xmlns:r="{R}" xmlns:wp="{X}drawingml/2006/wordprocessingDrawing"><w:body>{pic}{body}<w:sectPr><w:footerReference w:type="default" r:id="rId3"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>')
def make(k, logo, out):
    out.mkdir(exist_ok=True); docx(k, logo, "".join(par(t, t.startswith("Θέμα")) for t in LETTER), out/"epistoloxarto.docx"); wd = (4638, 1600, 1700, 1700); c = k.ink[1:]
    row = lambda r, b=False: "<w:tr>"+"".join(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{par(t, b, "right" if i else "left")}</w:tc>' for i, (t, w) in enumerate(zip(r, wd)))+"</w:tr>"
    tbl = f'<w:tbl><w:tblPr><w:tblW w:w="9638" w:type="dxa"/><w:tblBorders><w:top w:val="single" w:sz="8" w:color="{c}"/><w:bottom w:val="single" w:sz="8" w:color="{c}"/></w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>'+"".join(f'<w:gridCol w:w="{w}"/>' for w in wd)+"</w:tblGrid>"+row(INV_COLS, True)+row(INV_ROW)*4+"</w:tbl>"
    docx(k, logo, par("Τιμολόγιο", k.hw >= 600, size=40, color=k.primary, font=k.hf)+"".join(map(par, INV_HEAD))+tbl+par("")+"".join(par(t, t.startswith("Πληρ"), "right") for t in INV_SUM), out/"timologio.docx")
