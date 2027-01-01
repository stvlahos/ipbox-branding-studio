from logokit import *
def build(b):
    # Η νιφάδα αλατιού μεγαλώνει σαν κούφια πυραμίδα: τετράγωνα σκαλοπάτια γύρω από κέντρο
    def frame(s, w): return rect(-s, -s, 2*s, 2*s) - rect(-s+w, -s+w, 2*(s-w), 2*(s-w))
    fr = frame(50, 11) + frame(28, 11)
    cut = poly((0, 0), (80, -6), (80, 6)) + poly((0, 0), (-6, 80), (6, 80))
    cut = cut + cut.rotate(180)
    m = Art(((fr - cut).rotate(45), "primary"), (rect(-7, -7, 14, 14).rotate(45), "accent"))
    ic = Art(((frame(50, 17) - cut).rotate(45), "primary"), (rect(-14, -14, 28, 28).rotate(45), "accent"))
    w = Art((text("Αλισάχνη", "Commissioner", 560, 100, 4, FLAR=100), "ink"))
    t = Art((text("ΧΕΙΡΟΠΟΙΗΤΟ ΑΛΑΤΙ ΑΠΟ ΤΟ ΜΕΣΟΛΟΓΓΙ", "Commissioner", 500, 20, 90), "primary"))
    return Logo("Η νιφάδα", "Η αφρίνα κρυσταλλώνει σε κούφιες τετράγωνες πυραμίδες. Το σήμα είναι μια τέτοια νιφάδα από πάνω, με τον πρώτο κόκκο στο κέντρο.", w, m, t, ic, mark_h=1.75, gap=.45)
