"""Social media kit.  make(kit, φάκελος) -> λίστα σκηνών. Μεγέθη και ασφαλείς ζώνες ανά πλατφόρμα."""
from scene import Scene

def avatar(k, n, size, theme="dark"):
    bg, _, _, L, _ = k.theme(theme); s = Scene(size, size, bg, name=n); r = size*.5; m = r*.58     # μέσα στον κύκλο που κόβει η πλατφόρμα
    s.safe = (r-r*.707, r-r*.707, r+r*.707, r+r*.707); s.art(k.lg.icon, r-m, r-m, 2*m, 2*m, L, "c", "c"); return s

def poster(k, n, w, h, safe, theme, title, text="", cta="", logo=True, big=None):
    """Κάθετο ή τετράγωνο: τίτλος πάνω, λογότυπο κάτω, σήμα κομμένο στην άκρη."""
    bg, fg, sub, L, tint = k.theme(theme); s = Scene(w, h, bg, safe=safe, name=n); x0, y0, x1, y1 = safe; W = x1-x0; H = y1-y0
    lh = min(H*.13, W*.16); ts = big or W*.115
    y = s.text(title, x0, y0, W, ts, fg, k.hf, k.hw, 1.08, max_h=H*.46, min_size=ts*.45)
    y = s.text(text, x0, y+ts*.35, W*.86, W*.044, fg, k.bf, 450, 1.42, max_h=H*.24, min_size=W*.03)
    if cta: y = s.text(cta, x0, y+W*.05, W, W*.044, sub if theme == "paper" else fg, k.bf, 700)
    gx = x0
    if logo: gx = s.art(k.h, x0, y1-lh, W*.42, lh, L, "l", "b")[2]
    gx = max(gx+W*.07, w*.5); gy = max(y+H*.06, h*.42)          # το μεγάλο σήμα πιάνει μόνο τον ελεύθερο χώρο
    if h-gy > h*.22: k.giant(s, tint, gx, gy, w*.8)
    return s

def wide(k, n, w, h, safe, theme, title, text="", giant=True):
    bg, fg, sub, L, tint = k.theme(theme); s = Scene(w, h, bg, safe=safe, name=n); x0, y0, x1, y1 = safe; W, H = x1-x0, y1-y0
    lw = min(W*.3, H*1.1); b = s.art(k.h, x0, y0, lw, H, L, "l", "c"); x = b[2]+W*.055; tw = x1-x
    ts = min(H*.24, W*.06); T = Scene(w, h); e = T.text(title, x, 0, tw, ts, fg, k.hf, k.hw, 1.1, max_h=H*.7, min_size=ts*.3)
    e2 = T.text(text, x, e+H*.05, tw, ts*.46, fg, k.bf, 450, 1.35, max_h=max(H*.95-e, 1), min_size=ts*.3) if text else e
    y = y0+(H-e2)/2; y = s.text(title, x, y, tw, ts, fg, k.hf, k.hw, 1.1, max_h=H*.7, min_size=ts*.3)
    if text: s.text(text, x, y+H*.05, tw, ts*.46, fg, k.bf, 450, 1.35, max_h=max(H*.95-e, 1), min_size=ts*.3)
    gx = max(b[2] for b in s.key)+w*.05
    if giant and w-gx > w*.1: k.giant(s, tint, gx, h*.08, max(w*.42, h*.8))
    return s

def grid(k, pics):
    """Οι έξι αναρτήσεις που συμπληρώνουν τις τρεις του content.json σε πλέγμα 3 x 3: προϊόντα, σήμα, μοτίβο, βασική φράση."""
    W, H = 1080, 1350; P = [f for n, f in pics.items() if n not in ("seira", "kentriki")]; c = k.c; safe = (76, 90, 1004, 1260); T = []
    def photo(f, i): s = Scene(W, H, k.dark, name=f"πλέγμα {i}"); s.image(f, 0, 0, W, H); return s
    bg, fg, _, L, _ = k.theme("paper"); s = Scene(W, H, bg, safe=safe, name="πλέγμα σήμα"); s.art(k.sym, 240, 375, 600, 600, L, "c", "c"); mark = s
    bg, fg, _, L, tint = k.theme("dark"); s = Scene(W, H, bg, name="πλέγμα μοτίβο"); k.pattern(s, tint, 180, 98, k.b["ondark"]["primary"]); patt = s
    bg, fg, _, L, tint = k.theme("primary"); s = Scene(W, H, bg, safe=safe, name="πλέγμα φράση"); s.text(c["headline"], 76, 90, 928, 132, fg, k.hf, k.hw, 1.08, max_h=760, min_size=70); s.art(k.h, 76, 1130, 430, 130, L, "l", "b"); phrase = s
    sv = [poster(k, f"πλέγμα {v['name']}", W, H, safe, t, v["name"], v["text"]) for v, t in zip(c["services"], ("dark", "paper", "primary"))]; ph = [photo(f, i) for i, f in enumerate(P[:3])]+sv; return [ph[0], mark, ph[1], patt, ph[2] if len(ph) > 2 else phrase, phrase]

def make(k, pics={}):
    c = k.c; P = c["posts"]; site = c["contact"].get("web", ""); line, sub = c["headline"], c["sub"]; th = ("primary", "paper", "dark"); S = {}
    p45 = (76, 90, 1004, 1260); st = (84, 270, 996, 1560); tk = (84, 200, 940, 1380)
    S["instagram/avatar"] = avatar(k, "ig-avatar", 1080)
    for i, p in enumerate(P[:3]):
        S[f"instagram/post-{i+1}"] = poster(k, f"post-{i+1}", 1080, 1350, p45, th[i], p["title"], p.get("text", ""), p.get("cta", ""))
        S[f"instagram/story-{i+1}"] = poster(k, f"story-{i+1}", 1080, 1920, st, th[(i+1) % 3], p["title"], p.get("text", ""), p.get("cta", ""))
    for i, s in enumerate(grid(k, pics)): S[f"instagram/post-{i+4}"] = s
    for i, t in enumerate(c.get("highlights", [])[:4]):
        s = Scene(1080, 1920, k.theme(th[i % 3])[0], safe=(270, 690, 810, 1230), name=f"highlight-{i+1}"); s.text(t, 290, 960-62, 500, 100, k.theme(th[i % 3])[1], k.hf, k.hw, 1.1, "c", max_h=124, min_size=40); S[f"instagram/highlight-{i+1}"] = s
    S["instagram/reel-cover"] = poster(k, "reel", 1080, 1920, (84, 300, 996, 1500), "primary", line, "", "")
    S["facebook/avatar"] = avatar(k, "fb-avatar", 1080)
    S["facebook/cover"] = wide(k, "fb-cover", 1640, 924, (200, 190, 1440, 734), "paper", line, sub)
    S["facebook/post"] = poster(k, "fb-post", 1080, 1350, p45, "paper", P[0]["title"], P[0].get("text", ""), P[0].get("cta", ""))
    S["facebook/event-cover"] = wide(k, "fb-event", 1920, 1005, (180, 160, 1740, 845), "dark", c.get("event", line), site)
    S["linkedin/logo"] = avatar(k, "li-logo", 400)
    S["linkedin/company-cover"] = wide(k, "li-cover", 1128, 191, (300, 22, 1100, 169), "dark", line)
    S["linkedin/profile-cover"] = wide(k, "li-profile", 1584, 396, (560, 50, 1520, 346), "paper", line, site)
    S["linkedin/post"] = poster(k, "li-post", 1200, 1200, (90, 90, 1110, 1110), "dark", P[1]["title"], P[1].get("text", ""), P[1].get("cta", ""))
    S["youtube/avatar"] = avatar(k, "yt-avatar", 800)
    S["youtube/banner"] = wide(k, "yt-banner", 2560, 1440, (507, 509, 2053, 931), "dark", line, sub)
    S["youtube/thumbnail"] = poster(k, "yt-thumb", 1280, 720, (64, 56, 1216, 620), "primary", P[2]["title"], big=120)   # κάτω δεξιά μπαίνει η διάρκεια
    S["youtube/watermark"] = avatar(k, "yt-mark", 150)
    S["tiktok/avatar"] = avatar(k, "tt-avatar", 720)
    S["tiktok/video-cover"] = poster(k, "tt-cover", 1080, 1920, tk, "paper", P[1]["title"], P[1].get("text", ""))
    S["pinterest/avatar"] = avatar(k, "pin-avatar", 600)
    S["pinterest/pin"] = poster(k, "pin", 1000, 1500, (76, 96, 924, 1380), "paper", P[2]["title"], P[2].get("text", ""), site)
    S["web/share-1200x630"] = wide(k, "og", 1200, 630, (80, 70, 1120, 560), "paper", line, sub)
    return S
