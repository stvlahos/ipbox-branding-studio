"""Εικόνες προϊόντων με κώδικα (numpy), χωρίς AI και χωρίς πρόγραμμα 3D.
render(items, bg, width, height) -> PIL.Image.  item: form, face (εικόνα της όψης), color, cap (χρώμα καπακιού), metal (True για μέταλλο).
Μορφές: bottle, jar, candle, tube, flask, box, bag."""
import math
import numpy as np
from PIL import Image, ImageFilter
# πλάτος, ύψος σε εκατοστά, και πού κάθεται η όψη (x, y, w, h ως ποσοστά)
FORMS = {"bottle": (5.6, 17), "jar": (8.4, 6.6), "candle": (8.2, 9.4), "tube": (5.6, 15.5), "flask": (7, 13), "box": (8.6, 14), "bag": (13, 21)}
FACE = {"bottle": (4.9, 9.2), "jar": (7.4, 4), "candle": (7.2, 7), "tube": (4.8, 9.5), "flask": (5.6, 6.6), "box": (7, 14), "bag": (13, 17.5)}     # μέγεθος όψης σε εκατοστά
lin = lambda h: np.array([(int(h[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)])
def step(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def light(nx, ny, nz):
    """Φως στούντιο: πλατύ από αριστερά, στενό από δεξιά, λίγο από πάνω. Επιστρέφει διάχυση και ανάκλαση."""
    rx, ry, rz = 2*nz*nx, 2*nz*ny, 2*nz*nz-1; az = np.degrees(np.arctan2(rx, rz))
    spec = 1.0*step(17, 9, np.abs(az+72)) + .75*step(8, 3, np.abs(az-84)) + .5*step(.55, .85, ry)
    dif = .30+.62*np.clip(-.62*nx+.35*ny+.70*nz, 0, 1)+.20*np.clip(.9*nx+.2*nz, 0, 1); fres = .045+.6*(1-np.clip(nz, 0, 1))**4
    return dif, spec, fres
def shade(alb, n, metal=False, gloss=.55):
    d, s, f = light(*n)
    if metal: return alb*(.16+.55*d[..., None]*.5+1.15*s[..., None])
    return alb*d[..., None]+(gloss*s*(f+.05))[..., None]
def sample(img, u, v):
    """Διγραμμική δειγματοληψία της όψης, 0 έξω από τα όρια."""
    a = img; h, w = a.shape[:2]; x, y = np.clip(u*w-.5, 0, w-1.001), np.clip(v*h-.5, 0, h-1.001); i, j = x.astype(int), y.astype(int); fx, fy = (x-i)[..., None], (y-j)[..., None]
    c = (a[j, i]*(1-fx)+a[j, i+1]*fx)*(1-fy)+(a[j+1, i]*(1-fx)+a[j+1, i+1]*fx)*fy; return c, ((u >= 0) & (u <= 1) & (v >= 0) & (v <= 1))
def revolve(pts, X, Y, px):
    """Στερεό εκ περιστροφής. pts: (ύψος, ακτίνα). Επιστρέφει ακτίνα, κανονικά διανύσματα, κάλυψη."""
    y, r = np.array(pts, float).T; q = np.linspace(y[0], y[-1], 900); z = np.interp(q, y, r); m = max(3, int(900*.16/(y[-1]-y[0]))); z = np.convolve(np.pad(z, m, "edge"), np.hanning(2*m+1)/np.hanning(2*m+1).sum(), "valid"); y, r = q, z; R = np.interp(Y, y, r); e = .03; dr = (np.interp(Y+e, y, r)-np.interp(Y-e, y, r))/(2*e)
    q = np.clip(X/np.maximum(R, 1e-6), -1, 1); c = np.sqrt(1-q*q); k = 1/np.sqrt(1+dr*dr); cov = np.clip((R-np.abs(X))/px+.5, 0, 1)*np.clip((Y-y[0])/px+.5, 0, 1)*np.clip((y[-1]-Y)/px+.5, 0, 1); return R, (q*k, -dr*k, c*k), cov
def over(dst, col, a): return dst[0]*(1-a[..., None])+col*a[..., None], dst[1]*(1-a)+a
def bevel(y0, y1, r, b=.12): return [(y0, r-b), (y0+b*.3, r-b*.4), (y0+b, r), (y1-b, r), (y1-b*.3, r-b*.4), (y1, r-b)]
def obj(it, s):
    """Ένα προϊόν σε κλίμακα s px ανά εκατοστό, με διάφανο φόντο."""
    f = it["form"]; w, h = FORMS[f]; W, H = round((w+3)*s), round((h+1)*s); px = 1/s; X, Y = np.meshgrid((np.arange(W)+.5)/s-(w+3)/2, h+.5-(np.arange(H)+.5)/s)
    img = (np.asarray(it["face"].convert("RGB"), float)/255)**2.2; fw, fh = FACE[f]; c = lin(it["color"]); cap = lin(it.get("cap", "#C9CDD0")); met = it.get("metal", True)
    dst = (np.zeros((H, W, 3)), np.zeros((H, W))); full = lambda v: np.broadcast_to(v, (H, W, 3))
    def body(pts, yb, col=c, glass=False):
        nonlocal dst; R, n, cov = revolve(pts, X, Y, px); u = np.arcsin(np.clip(X/np.maximum(R, 1e-6), -1, 1))*R.max()/fw+.5; v = 1-(Y-yb)/fh; t, on = sample(img, u, v); alb = np.where(on[..., None], t, col)
        o = shade(alb, n)
        if glass: o = np.where(on[..., None], o, o*.8+.10*(1-n[2][..., None])+.02)
        dst = over(dst, o, cov)
    def top(pts, metal=met, knurl=0):
        nonlocal dst; R, n, cov = revolve(pts, X, Y, px); o = shade(full(cap), n, metal)
        if knurl: a = np.arcsin(np.clip(X/np.maximum(R, 1e-6), -1, 1)); o = o*(.86+.14*np.cos(a*knurl))[..., None]
        dst = over(dst, o, cov)
    if f == "bottle": top([(12, .9), (13, .9)]); body([(0, 2.55), (.12, 2.75), (.3, 2.8), (11, 2.8), (11.7, 2.7), (12.1, 2.35), (12.35, 1.7), (12.5, 1.1)], 1.1); top(bevel(12.55, 17, 1.35, .1))
    elif f == "jar": body([(0, 3.7), (.15, 4), (.4, 4.15), (4.6, 4.15), (4.9, 3.9)], .45); top(bevel(4.75, 6.6, 4.2, .1))
    elif f == "candle": body([(0, 3.85), (.15, 4), (.35, 4.1), (9.2, 4.1), (9.4, 4.05)], 1.0, glass=True)
    elif f == "tube": body([(2.1, 2.0), (2.4, 2.3), (3, 2.45), (9, 2.65), (15.5, 2.8)], 4.1); top(bevel(0, 2.2, 1.95, .08), knurl=60)
    elif f == "flask":
        top([(9.4, .75), (10.2, .75)]); r = 1.75; yy = [i*.05 for i in range(0, 71)]; top([(9.9+q, math.sqrt(max(r*r-(q-r+.25)**2, .0004))) for q in yy if q <= 3.1])
        bx, by, rr = 3.5, 9.5, .55; qx, qy = np.abs(X)-bx+rr, np.abs(Y-by/2)-by/2+rr; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-rr; b = np.clip(1+d/.5, 0, 1); g = np.where(np.maximum(qx, qy) > 0, 1, 1); L = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+1e-6
        nx = np.sign(X)*np.where((qx > 0) & (qy > 0), np.maximum(qx, 0)/L, (qx > qy)*1.)*b*.85*g; ny = np.sign(Y-by/2)*np.where((qx > 0) & (qy > 0), np.maximum(qy, 0)/L, (qy >= qx)*1.)*b*.85; nz = np.sqrt(np.clip(1-nx*nx-ny*ny, .05, 1))
        inn = step(-.62, -.78, d); lev = step(8.1, 8.0, Y); deep = c[None, None]*(.75+.5*(Y/by)[..., None]); glassc = c*.35+.42; alb = glassc*(1-inn[..., None])+(deep*lev[..., None]+(c*.3+.5)*(1-lev[..., None]))*inn[..., None]; t, on = sample(img, X/fw+.5, 1-(Y-1.3)/fh); a = it["face"].convert("RGBA").split()[3]; al, _ = sample(np.asarray(a.convert("RGB"), float)/255, X/fw+.5, 1-(Y-1.3)/fh); m = (al[..., :1]*on[..., None]); alb = alb*(1-m)+t*m
        o = shade(alb, (nx, ny, nz), gloss=1.4)+(.10*step(-.2, .2, np.sin((X*.9+Y*.35)*.9+1.1))*inn*.35)[..., None]; dst = over(dst, o, np.clip(-d/px+.5, 0, 1))
    elif f == "box":
        a = math.radians(24); fwc, sd = fw*math.cos(a), 4.6*math.sin(a); x0 = -(fwc+sd)/2; u = (X-x0)/fwc; t, on = sample(img, u, 1-Y/h); front = shade(t, tuple(np.full((H, W), v) for v in (-math.sin(a), 0, math.cos(a))))*(1.02-.10*u)[..., None]
        side = shade(full(c), tuple(np.full((H, W), v) for v in (math.cos(a), 0, math.sin(a))))*(.70-.12*(1-Y/h))[..., None]; yc = np.clip(Y/px+.5, 0, 1)*np.clip((h-Y)/px+.5, 0, 1)
        dst = over(dst, side, yc*np.clip((X-x0-fwc)/px+.5, 0, 1)*np.clip((x0+fwc+sd-X)/px+.5, 0, 1)); dst = over(dst, front, yc*np.clip((X-x0)/px+.5, 0, 1)*np.clip((x0+fwc-X)/px+.5, 0, 1)); dst = (dst[0]+(.10*np.exp(-((X-x0-fwc)/.035)**2)*yc)[..., None], dst[1])
    elif f == "bag":
        hw = 6.1+.35*np.sin(np.clip(Y/h, 0, 1)*math.pi)-.12*step(17, 20, Y); fold = 17.6; rng = np.random.default_rng(7); z = np.zeros((H, W))
        for k in range(9): q, p, m, l = rng.uniform(-1, 1), rng.uniform(0, 6.3), rng.uniform(.5, 1.6), rng.uniform(.03, .10); z += l*np.sin(m*(X*math.cos(q)+Y*math.sin(q))+p+.8*np.sin(X*.5+p))
        z += .55*np.sqrt(np.clip(1-(X/hw)**2, 0, 1))+.16*np.exp(-((X+hw*.72+.05*Y*.2)/.16)**2)-.12*np.exp(-((X-hw*.74)/.14)**2); gy, gx = np.gradient(z, px); nx, ny = -gx*1.1, gy*1.1; l = np.sqrt(nx*nx+ny*ny+1)
        t, on = sample(img, X/fw+.5, 1-(Y-.2)/fh); alb = np.where((on & (Y < fold))[..., None], t, c); o = shade(alb, (nx/l, ny/l, 1/l), gloss=.12); o = o*(1-.30*np.exp(-((Y-fold)/.10)**2)*(Y < fold+.02)-.10*(Y > fold))[..., None]
        zig = h-.18-.22*np.abs(((X/.55) % 1)-.5)*2; dst = over(dst, o, np.clip((hw-np.abs(X))/px+.5, 0, 1)*np.clip(Y/px+.5, 0, 1)*np.clip((zig-Y)/px+.5, 0, 1))
    return dst
def render(items, bg, width=1600, height=1200, fill=.70, side=.80):
    """Τοποθετεί τα προϊόντα δίπλα δίπλα πάνω σε γυαλιστερή επιφάνεια."""
    ss = 2; W, H = width*ss, height*ss; tot = sum(FORMS[i["form"]][0] for i in items)+1.6*(len(items)-1); s = min(W*side/tot, H*fill/max(FORMS[i["form"]][1] for i in items)); fy = int(H*.86)
    b = lin(bg); yy = (np.arange(H)/H)[:, None]; xx = (np.arange(W)/W)[None]; g = np.exp(-(((xx-.5)/.55)**2+((yy-.45)/.55)**2)); L = float(b @ [.2, .7, .1]); C = b*(.62+.5*g[..., None])+(.03+.05*L)*g[..., None]*.6
    fl = yy*H > fy-.10*H; C = np.where(fl[..., None], C*(.84+.16*step(fy-.10*H, fy+.02*H, yy*H))[..., None], C); x = (W-tot*s)/2; R = np.zeros((H, W, 3)); RA = np.zeros((H, W)); lay = []; sh = Image.new("L", (W//4, H//4)); sp = np.zeros((H//4, W//4))
    for it in items:
        w, h = FORMS[it["form"]]; col, a = obj(it, s); oh, ow = a.shape; ox, oy = round(x+w*s/2-ow/2), fy-round((h+.5)*s); lay.append((col, a, ox, oy)); yy4, xx4 = np.mgrid[0:H//4, 0:W//4]
        sp = np.maximum(sp, np.exp(-(((xx4*4-(x+w*s/2))/(w*s*.56))**4+((yy4*4-fy)/(.32*s))**2))); sp = np.maximum(sp, .55*np.exp(-(((xx4*4-(x+w*s*.72))/(w*s*.75))**2+((yy4*4-fy)/(.95*s))**2))); x += (w+1.6)*s
    m = np.asarray(Image.fromarray((sp*255).astype("uint8")).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC), float)/255; C = C*(1-.62*m[..., None])
    def put(col, a, ox, oy, k=1):
        nonlocal C; x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox+a.shape[1], W), min(oy+a.shape[0], H); q = a[y0-oy:y1-oy, x0-ox:x1-ox]; p = col[y0-oy:y1-oy, x0-ox:x1-ox]; k = k if np.isscalar(k) else k[y0-oy:y1-oy, None, None]; q = q[..., None]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1]*(1-q*k)+p*k*np.ones_like(q)*1.
    for col, a, ox, oy in lay: n = a.shape[0]; put(col[::-1], a[::-1], ox, fy-round(.5*s), .20*np.exp(-np.arange(n)/(2.6*s)))
    for l in lay: put(*l)
    C = np.clip(C, 0, None); C = C/(1+.10*C); C = np.clip(C*1.06, 0, 1)**(1/2.2); C = C+np.random.default_rng(1).normal(0, .004, C.shape); return Image.fromarray((np.clip(C, 0, 1)*255).astype("uint8")).resize((width, height), Image.LANCZOS)
