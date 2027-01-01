from logokit import *
def build(b):
    gl = glyphs("Αλισαχνη", "Literata", 480, 100, -4, opsz=72)
    w = P()
    for g in gl: w = w + g
    x = (gl[4].box[0]+gl[4].box[2])/2; top = gl[4].box[1]
    # ο τόνος γίνεται κρύσταλλος
    k = rect(-9, -9, 18, 18).rotate(45).move(x+2, top-23)
    al = text("α", "Literata", 560, 100, opsz=72); bx = al.box
    ic = Art((al, "ink"), (rect(-10, -10, 20, 20).rotate(45).move((bx[0]+bx[2])/2+2, bx[1]-22), "accent"))
    t = Art((text("ΧΕΙΡΟΠΟΙΗΤΟ ΑΛΑΤΙ ΑΠΟ ΤΟ ΜΕΣΟΛΟΓΓΙ", "Commissioner", 500, 20, 90), "primary"))
    return Logo("Ο τόνος", "Μόνο το όνομα, χωρίς ξεχωριστό σήμα. Ο τόνος στο άλφα γίνεται κόκκος αλατιού και στέκει μόνος του ως εικονίδιο.", Art((w, "ink"), (k, "accent")), None, t, ic)
