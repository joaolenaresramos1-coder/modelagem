"""Renderizador do vídeo-teste no estilo 'Professor Militar' (fase azul-marinho, motion graphics flat).
Uso: python3 render.py <pasta_voz> <saida.mp4>
"""
import sys, os, json, math, random, subprocess, re, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from roteiro import CENAS

VOZ, SAIDA = sys.argv[1], sys.argv[2]
FPS = 30
W, H = 1280, 720
S = 2  # supersampling do conteúdo
GAP = 0.18
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
def F(name, size):
    paths = {
        "osw": f"{FD}/oswald-latin-700-normal.woff",
        "osw5": f"{FD}/oswald-latin-500-normal.woff",
        "mon": f"{FD}/montserrat-latin-700-normal.woff",
        "mon8": f"{FD}/montserrat-latin-800-normal.woff",
        "comic": f"{FD}/comic-neue-latin-700-normal.woff",
        "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    }
    return ImageFont.truetype(paths[name], int(size))
_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = F(name, size)
    return _fc[k]

# ---------- paleta ----------
NAVY = (14, 22, 38); NAVY2 = (22, 34, 58); LINE = (120, 150, 190)
GOLD = (236, 196, 96); WHITE = (235, 238, 242); GREY = (140, 155, 175)
RED = (205, 45, 45); STEEL = (70, 80, 96); STEEL2 = (95, 106, 124)
BRASS = (214, 170, 80); BRASS2 = (170, 125, 50); SKIN = (224, 172, 128)

def ease(x):  # ease-out cúbico
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ramp(t, t0, dur=0.35):
    return ease((t - t0) / dur) if dur > 0 else float(t >= t0)

# ---------- palavras -> tempos ----------
def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)
class Words:
    def __init__(self, path):
        self.w = [(a, b, norm(t)) for a, b, t in json.load(open(path))]
    def __call__(self, word, n=0, default=0.0):
        k = norm(word); hits = [a for a, b, t in self.w if t == k]
        return hits[n] - 0.05 if len(hits) > n else default

# ---------- fundo ----------
def make_bg():
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    cx, cy = W * S / 2, H * S * 0.45
    r = np.sqrt(((x - cx) / (W * S)) ** 2 + ((y - cy) / (H * S)) ** 2)
    k = np.clip(1 - r * 1.3, 0, 1)[..., None]
    img = (np.array(NAVY, np.float32) * (1 - k) + np.array(NAVY2, np.float32) * k)
    im = Image.fromarray(img.astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for gx in range(0, W * S, 80 * S):
        d.line([(gx, 0), (gx, H * S)], fill=(255, 255, 255, 6), width=S)
    for gy in range(0, H * S, 80 * S):
        d.line([(0, gy), (W * S, gy)], fill=(255, 255, 255, 6), width=S)
    d.rounded_rectangle([24 * S, 24 * S, (W - 24) * S, (H - 24) * S], 14 * S, outline=(255, 255, 255, 14), width=S)
    return im
BG = None

random.seed(7)
DUST = [(random.random() * W, random.random() * H, random.uniform(0.6, 1.8), random.uniform(4, 14)) for _ in range(70)]
def dust(d, t, alpha=60):
    for x, y, r, sp in DUST:
        yy = (y - t * sp) % H; xx = x + math.sin(t * 0.5 + y) * 6
        d.ellipse([(xx - r) * S, (yy - r) * S, (xx + r) * S, (yy + r) * S], fill=(200, 215, 235, alpha))

# ---------- primitivas (coordenadas em 1280x720, multiplicadas por S) ----------
def P(*pts): return [(x * S, y * S) for x, y in pts]
def text_spaced(d, xy, txt, f, fill, spacing=0.0, anchor="l"):
    x, y = xy
    widths = [f.getlength(c) for c in txt]
    total = sum(widths) + spacing * (len(txt) - 1)
    if anchor == "c": x -= total / 2
    elif anchor == "r": x -= total
    for c, wch in zip(txt, widths):
        d.text((x, y), c, font=f, fill=fill, anchor="lm"); x += wch + spacing
    return total
def label(d, x, y, txt, a=1.0, size=15, color=WHITE, anchor="l"):
    if a <= 0: return
    f = font("mon", size * S)
    text_spaced(d, (x * S, y * S), txt, f, color + (int(255 * a),), spacing=1.5 * S, anchor=anchor)
def callout(d, t, t0, ax, ay, lx, ly, txt, color=WHITE):
    """ponto dourado na peça + linha que se desenha + rótulo em caixa alta"""
    p = ramp(t, t0, 0.4)
    if p <= 0: return
    d.ellipse(P((ax - 4, ay - 4), (ax + 4, ay + 4)), fill=GOLD + (int(255 * p),))
    ex, ey = ax + (lx - ax) * p, ay + (ly - ay) * p
    d.line(P((ax, ay), (ex, ey)), fill=GOLD + (int(230 * p),), width=2 * S)
    q = ramp(t, t0 + 0.25, 0.3)
    anchor = "r" if lx < ax else "l"
    off = -8 if lx < ax else 8
    label(d, lx + off, ly, txt, q, 16, color, anchor)
def numcard(d, t, t0, cx, cy, big, small, w=230, h=110):
    p = ramp(t, t0, 0.35)
    if p <= 0: return
    sc = 0.85 + 0.15 * p; ww, hh = w * sc, h * sc
    d.rounded_rectangle(P((cx - ww / 2, cy - hh / 2), (cx + ww / 2, cy + hh / 2)), 10 * S,
                        fill=(16, 24, 42, int(235 * p)), outline=(200, 210, 230, int(90 * p)), width=2 * S)
    d.text((cx * S, (cy - 12) * S), big, font=font("osw", 54 * S * sc), fill=GOLD + (int(255 * p),), anchor="mm")
    label(d, cx, cy + 32 * sc, small, p, 13, WHITE, "c")
def section(d, t, txt):
    a = ramp(t, 0.1, 0.4)
    label(d, W - 60, 72, txt, a * 0.8, 15, (170, 185, 205), "r")
def pill(d, t, t0, cx, cy, txt, color=RED):
    p = ramp(t, t0, 0.3)
    if p <= 0: return
    f = font("mon8", 18 * S); tw = f.getlength(txt) / S + 30
    d.rounded_rectangle(P((cx - tw / 2, cy - 17), (cx + tw / 2, cy + 17)), 17 * S, fill=color + (int(255 * p),),
                        outline=(255, 255, 255, int(220 * p)), width=2 * S)
    d.text((cx * S, cy * S), txt, font=f, fill=(255, 255, 255, int(255 * p)), anchor="mm")

def pistol(d, x, y, s=1.0, a=255, col=STEEL, col2=STEEL2):
    """pistola flat voltada para a direita; (x,y) = canto sup. esq. do ferrolho"""
    def q(px, py): return ((x + px * s) * S, (y + py * s) * S)
    d.rounded_rectangle([q(0, 0), q(300, 52)], int(6 * s * S), fill=col2 + (a,))          # ferrolho
    for i in range(7): d.line([q(18 + i * 9, 10), q(18 + i * 9, 42)], fill=col + (a,), width=max(1, int(3 * s * S)))
    d.rectangle([q(10, 52), q(290, 72)], fill=col + (a,))                                    # armação
    d.polygon([q(20, 70), q(95, 70), q(80, 200), q(5, 200)], fill=col + (a,))                # empunhadura
    d.rounded_rectangle([q(0, 192), q(84, 206)], int(4 * s * S), fill=(50, 58, 72, a))
    d.arc([q(95, 50), q(175, 130)], 0, 180, fill=col + (a,), width=max(2, int(8 * s * S)))  # guarda-mato
    d.line([q(128, 72), q(122, 104)], fill=(140, 150, 170, a), width=max(2, int(6 * s * S)))  # gatilho
    d.rectangle([q(14, -8), q(26, 0)], fill=col + (a,)); d.rectangle([q(282, -8), q(292, 0)], fill=col + (a,))

def person(d, x, y, s=1.0, a=255, shirt=(60, 90, 140), aim=True, hair=(40, 30, 25)):
    """figura flat de perfil virada à direita; (x,y)=pés"""
    def q(px, py): return ((x + px * s) * S, (y + py * s) * S)
    d.rounded_rectangle([q(-14, -90), q(-2, 0)], int(5 * s * S), fill=(45, 52, 70, a))
    d.rounded_rectangle([q(2, -90), q(14, 0)], int(5 * s * S), fill=(55, 62, 82, a))
    d.rounded_rectangle([q(-20, -175), q(20, -85)], int(10 * s * S), fill=shirt + (a,))
    if aim:
        d.rounded_rectangle([q(5, -165), q(95, -150)], int(7 * s * S), fill=shirt + (a,))
        d.ellipse([q(88, -166), q(102, -150)], fill=SKIN + (a,))
        d.polygon([q(92, -172), q(130, -172), q(130, -162), q(104, -162), q(100, -148), q(92, -148)], fill=(30, 34, 42, a))
    else:
        d.rounded_rectangle([q(-6, -170), q(8, -100)], int(7 * s * S), fill=shirt + (a,))
    d.ellipse([q(-17, -212), q(17, -178)], fill=SKIN + (a,))
    d.chord([q(-18, -214), q(18, -182)], 180, 360, fill=hair + (a,))

def cartridge(d, x, y, s=1.0, a=255, bullet=True, crimp=False, powder=True, glow=0.0, t=0.0, cut=True):
    """cartucho em corte, horizontal; (x,y) = centro da base"""
    def q(px, py): return ((x + px * s) * S, (y + py * s) * S)
    d.rounded_rectangle([q(0, -26), q(14, 26)], int(3 * s * S), fill=BRASS2 + (a,))           # aro
    d.rectangle([q(10, -22), q(150, 22)], fill=BRASS + (a,))                                 # estojo
    if cut: d.rectangle([q(16, -16), q(146, 16)], fill=(60, 45, 30, a))                      # interior
    else: d.rectangle([q(10, -22), q(150, -12)], fill=(240, 205, 120, a))                  # brilho
    d.rectangle([q(2, -7), q(12, 7)], fill=(190, 190, 200, a))                               # espoleta
    if powder:
        rnd = random.Random(3)
        for _ in range(120):
            px, py = rnd.uniform(20, 140), rnd.uniform(-13, 13)
            c = (90 + rnd.randint(0, 40), 85 + rnd.randint(0, 30), 70, a)
            d.ellipse([q(px - 2.2, py - 2.2), q(px + 2.2, py + 2.2)], fill=c)
    if bullet:
        d.polygon([q(146, -20), q(190, -20), q(230, -8), q(236, 0), q(230, 8), q(190, 20), q(146, 20)], fill=(200, 110, 70, a))
    if crimp:
        d.polygon([q(146, -22), q(172, -6), q(172, 6), q(146, 22)], fill=BRASS + (a,))
        d.line([q(150, -14), q(166, -4)], fill=BRASS2 + (a,), width=max(1, int(2 * S))); d.line([q(150, 14), q(166, 4)], fill=BRASS2 + (a,), width=max(1, int(2 * S)))
    if glow > 0:
        for i in range(6, 0, -1):
            r = 30 * i * s
            d.ellipse([q(80 - r, -r * 0.6), q(80 + r, r * 0.6)], fill=(255, 170, 60, int(28 * glow)))

def glowball(d, x, y, r, a):
    for i in range(8, 0, -1):
        rr = r * i / 8
        d.ellipse(P((x - rr, y - rr), (x + rr, y + rr)), fill=(255, 190, 90, int(a * 0.16)))

# ---------- cenas ----------
_STICK = None
def sticker_sprite():
    """adesivo (cartucho de festim com borda branca + sombra), calculado uma vez só"""
    global _STICK
    if _STICK is not None: return _STICK
    ss = 2.6; w, h = int(560 * S), int(260 * S)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    cartridge(ld, (w / S) / 2 - 86 * ss, (h / S) / 2, ss, 255, bullet=False, crimp=True, powder=False, cut=False)
    alpha = lay.split()[3]
    outline = alpha.filter(ImageFilter.MaxFilter(25))
    ring = alpha.filter(ImageFilter.MaxFilter(31))
    shadow = ring.filter(ImageFilter.GaussianBlur(10))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste((0, 0, 0, 60), (8 * S, 10 * S), shadow)
    out.paste((185, 185, 185, 255), (0, 0), ring)
    out.paste((255, 255, 255, 255), (0, 0), outline)
    out.alpha_composite(lay)
    _STICK = out
    return out

def sc_sticker(im, d, t, T, Wd):
    # cartão branco com "adesivo" e nome em fonte cômica (vinheta de cada item)
    d.rectangle([0, 0, W * S, H * S], fill=(250, 250, 248, 255))
    p = ramp(t, 0.0, 0.5); sc = 0.7 + 0.3 * p
    spr = sticker_sprite()
    sw, sh = int(spr.width * sc), int(spr.height * sc)
    sp = spr.resize((sw, sh), Image.LANCZOS)
    im.paste(sp, (W * S // 2 - sw // 2, 300 * S - sh // 2), sp)
    d2 = ImageDraw.Draw(im, "RGBA")
    q = ramp(t, 0.25, 0.4)
    d2.text((W / 2 * S, 520 * S), "Festim", font=font("comic", 78 * S), fill=(25, 25, 25, int(255 * q)), anchor="mm")
    q2 = ramp(t, Wd("mentira"), 0.3)
    d2.text((W / 2 * S, 590 * S), "(munição de festim)", font=font("comic", 30 * S), fill=(90, 90, 90, int(255 * q2)), anchor="mm")
    return "white"

def sc_filme(im, d, t, T, Wd):
    d.rectangle([0, 0, W * S, H * S], fill=(20, 14, 18, 255))
    # tela do cinema
    d.rectangle(P((170, 110), (1110, 560)), fill=(46, 58, 86, 255))
    # chão/palco dentro da tela
    d.rectangle(P((170, 470), (1110, 560)), fill=(36, 44, 64, 255))
    # holofote
    d.polygon(P((900, 0), (980, 0), (760, 560), (560, 560)), fill=(255, 245, 220, 18))
    # cortinas
    for side in (0, 1):
        for i in range(7):
            x0 = (i * 22) if side == 0 else (W - 160 + i * 22)
            col = (120 - i * 6, 18, 24, 255) if i % 2 == 0 else (95 - i * 5, 12, 18, 255)
            d.rectangle(P((x0, 0), (x0 + 24, H)), fill=col)
    d.rectangle(P((0, 0), (W, 40)), fill=(90, 10, 16, 255))
    # plateia (cabeças)
    for i in range(16):
        hx = 190 + i * 60; d.ellipse(P((hx, 640), (hx + 44, 690)), fill=(10, 8, 10, 255)); d.rectangle(P((hx - 4, 670), (hx + 48, H)), fill=(10, 8, 10, 255))
    pill(d, t, 0.0, W / 2, 85, "NO FILME")
    tA = Wd("ator"); tD = Wd("dispara"); tB = Wd("barulho"); tF = Wd("fumaca"); tN = Wd("ninguem")
    pa = ramp(t, tA, 0.3)
    person(d, 360, 520, 1.25, int(255 * pa), shirt=(150, 60, 50))
    person(d, 900, 520, 1.25, int(255 * pa), shirt=(60, 90, 140), aim=False)
    if t >= tD:
        k = ramp(t, tD, 0.15)
        flash = max(0, 1 - (t - tD) / 0.35)
        glowball(d, 535, 318, 60, 255 * flash)
    if t >= tB:  # balão BANG
        p = ramp(t, tB, 0.25)
        bx, by = 600, 200
        pts = []
        for i in range(20):
            ang = i / 20 * 2 * math.pi; rr = (70 if i % 2 == 0 else 48) * p
            pts.append((bx + math.cos(ang) * rr * 1.4, by + math.sin(ang) * rr))
        d.polygon(P(*pts), fill=(255, 235, 120, 255), outline=(30, 30, 30, 255))
        d.text((bx * S, by * S), "BANG!", font=font("comic", 34 * S * max(p, 0.1)), fill=(200, 30, 30, 255), anchor="mm")
    if t >= tF:  # fumaça
        for i in range(6):
            p = ramp(t, tF + i * 0.08, 0.6); age = t - tF
            r = (14 + 7 * i) * p
            sx, sy = 545 + i * 16 + age * 10, 312 - i * 6 - age * 8
            d.ellipse(P((sx - r, sy - r), (sx + r, sy + r)), fill=(200, 200, 210, int(110 * p * max(0, 1 - age / 4))))
    if t >= tN:
        p = ramp(t, tN, 0.3)
        d.rounded_rectangle(P((830, 250), (970, 290)), 8 * S, fill=(255, 255, 255, int(235 * p)))
        d.text((900 * S, 270 * S), "INTACTO", font=font("mon8", 16 * S), fill=(30, 120, 60, int(255 * p)), anchor="mm")
    return "dark"

def sc_dentro(im, d, t, T, Wd):
    section(d, t, "POR DENTRO")
    tc = Wd("cartucho"); te = Wd("estojo"); tsp = Wd("espoleta"); tp = Wd("polvora")
    tfalta = Wd("falta"); tbu = Wd("bucha"); tpap = Wd("papel")
    a = ramp(t, tc - 0.2, 0.4)
    show_bullet = t < tfalta + 0.35
    ba = 255 if t < tfalta else int(255 * max(0, 1 - (t - tfalta) / 0.35))
    x0, y0, s = 330, 360, 2.6
    cartridge(d, x0, y0, s, int(255 * a), bullet=False, crimp=False, powder=True)
    if show_bullet and ba > 0:
        def q(px, py): return ((x0 + px * s) * S, (y0 + py * s) * S)
        d.polygon([q(146, -20), q(190, -20), q(230, -8), q(236, 0), q(230, 8), q(190, 20), q(146, 20)], fill=(200, 110, 70, ba))
    if t >= tbu:
        p = ramp(t, tbu, 0.35)
        def q(px, py): return ((x0 + px * s) * S, (y0 + py * s) * S)
        d.rectangle([q(146, -17), q(146 + 16 * p, 17)], fill=(225, 220, 200, 255))  # bucha
    callout(d, t, te, x0 + 90 * s, y0 - 22 * s, x0 + 60 * s, 170, "ESTOJO")
    callout(d, t, tsp, x0 + 7 * s, y0 + 5 * s, 240, 560, "ESPOLETA")
    callout(d, t, tp, x0 + 110 * s, y0 + 10 * s, x0 + 170 * s, 560, "PÓLVORA")
    if t >= tfalta:
        p = ramp(t, tfalta, 0.3)
        # X vermelho onde estaria o projétil
        cx, cy = x0 + 200 * s, y0
        r = 34 * p
        d.line(P((cx - r, cy - r), (cx + r, cy + r)), fill=RED + (255,), width=7 * S)
        d.line(P((cx - r, cy + r), (cx + r, cy - r)), fill=RED + (255,), width=7 * S)
        label(d, cx, cy + 62, "SEM PROJÉTIL", p, 16, (255, 120, 110), "c")
    if t >= tbu:
        callout(d, t, tbu + 0.1, x0 + 152 * s, y0 - 12 * s, x0 + 230 * s, 200, "BUCHA")
    numcard(d, t, tpap, 1040, 470, "0", "PROJÉTIL", 170, 110)
    return "dark"

def sc_disparo(im, d, t, T, Wd):
    section(d, t, "NO DISPARO")
    tq = Wd("queima"); tg = Wd("gas"); tal = Wd("pressao"); tbu = Wd("bucha"); tq2 = Wd("quente")
    # cano em corte (linhas finas, como no canal)
    y = 360
    d.line(P((120, y - 34), (1180, y - 34)), fill=LINE + (200,), width=2 * S)
    d.line(P((120, y + 34), (1180, y + 34)), fill=LINE + (200,), width=2 * S)
    d.line(P((120, y - 60), (330, y - 60)), fill=LINE + (120,), width=2 * S)
    d.line(P((120, y + 60), (330, y + 60)), fill=LINE + (120,), width=2 * S)
    d.line(P((330, y - 60), (330, y - 34)), fill=LINE + (120,), width=2 * S)
    d.line(P((330, y + 60), (330, y + 34)), fill=LINE + (120,), width=2 * S)
    glow = ramp(t, tq, 0.5)
    cartridge(d, 150, y, 1.15, 255, bullet=False, crimp=False, powder=True, glow=glow)
    callout(d, t, tq, 250, y - 14, 270, 230, "PÓLVORA QUEIMA")
    if t >= tg:
        # jato de gás + bucha voando pelo cano
        age = t - tg
        prog = min(1.0, age / 2.2)
        head = 330 + prog * 870
        for i in range(80):
            fx = 330 + (head - 330) * i / 79
            r = 18 + 14 * (i / 79)
            col = (255, 200 - i, 90, int(25 + 30 * (1 - i / 79)))
            d.ellipse(P((fx - r, y - r * 0.9), (fx + r, y + r * 0.9)), fill=col)
        if t >= tbu - 0.2:
            bx = head + 10
            d.rectangle(P((bx, y - 18), (bx + 18, y + 18)), fill=(230, 225, 205, 255))
    label(d, 760, 250, "ALTA PRESSÃO", ramp(t, tal), 22, GOLD, "c")
    label(d, 760, 470, "GÁS QUENTE", ramp(t, tq2), 18, (255, 170, 110), "c")
    if t >= tbu:
        label(d, 1100, 300, "BUCHA", ramp(t, tbu), 16, WHITE, "c")
    return "dark"

def sc_perto(im, d, t, T, Wd):
    section(d, t, "DE PERTO")
    tq = Wd("sabe"); tpe = Wd("perto"); tm = Wd("metros"); tj = Wd("jato"); te = Wd("encostado"); tma = Wd("matar")
    pistol(d, 110, 290, 0.75, 255)
    # zona de perigo: gradiente vermelho a partir do cano
    if t >= tpe:
        p = ramp(t, tpe, 0.8)
        x0 = 330; maxlen = 520 * p
        for i in range(40):
            fx = x0 + maxlen * i / 40
            a = int(150 * (1 - i / 40) * p)
            hh = 22 + 70 * (i / 40)
            d.rectangle(P((fx, 308 - hh), (fx + maxlen / 40 + 1, 308 + hh)), fill=(220, 50, 40, a))
    if t >= tm:
        p = ramp(t, tm, 0.4)
        # régua de distância
        d.line(P((330, 470), (850, 470)), fill=(200, 210, 230, int(200 * p)), width=2 * S)
        for i in range(6):
            xx = 330 + i * 104
            d.line(P((xx, 462), (xx, 478)), fill=(200, 210, 230, int(200 * p)), width=2 * S)
        label(d, 590, 505, "POUCOS METROS", p, 16, WHITE, "c")
    label(d, 600, 210, "PERIGO", ramp(t, tpe), 26, (255, 110, 100), "c")
    if t >= tj:
        p = ramp(t, tj, 0.3)
        label(d, 600, 590, "O JATO RASGA A PELE", p, 18, GOLD, "c")
    if t >= te:
        numcard(d, t, te, 1050, 300, "0 cm", "ENCOSTADO", 210, 110)
    if t >= tma:
        p = ramp(t, tma, 0.25)
        d.rounded_rectangle(P((965, 380), (1135, 420)), 8 * S, fill=RED + (int(255 * p),))
        d.text((1050 * S, 400 * S), "PODE MATAR", font=font("mon8", 17 * S), fill=(255, 255, 255, int(255 * p)), anchor="mm")
    return "dark"

def sc_caso(im, d, t, T, Wd):
    # quadro de cortiça escuro + papel (como os "documentos" do canal)
    d.rectangle([0, 0, W * S, H * S], fill=(34, 44, 36, 255))
    for i in range(400):
        rx, ry = (i * 97) % W, (i * 53) % H
        d.point((rx * S, ry * S), fill=(60, 72, 58, 255))
    d.rectangle(P((80, 90), (250, 300)), fill=(225, 222, 210, 255))
    d.rectangle(P((1030, 420), (1200, 640)), fill=(225, 222, 210, 255))
    p = ramp(t, 0.0, 0.45)
    pap = Image.new("RGBA", (520 * S, 600 * S), (0, 0, 0, 0)); pd = ImageDraw.Draw(pap)
    pd.rectangle([0, 0, 520 * S, 600 * S], fill=(242, 236, 220, 255))
    pd.text((260 * S, 70 * S), "Acidente em Set", font=font("serif", 34 * S), fill=(40, 40, 40, 255), anchor="mm")
    pd.line([(60 * S, 110 * S), (460 * S, 110 * S)], fill=(80, 80, 80, 255), width=2 * S)
    for i in range(7):
        yy = 260 + i * 40
        pd.line([(70 * S, yy * S), ((450 - (i % 3) * 50) * S, yy * S)], fill=(170, 165, 150, 255), width=3 * S)
    tset = Wd("set"); tenc = Wd("encostada"); tfest = Wd("festim")
    q = ramp(t, tset, 0.3)
    pd.text((260 * S, 175 * S), "SET DE TV", font=font("mon8", 30 * S), fill=(40, 40, 40, int(255 * q)), anchor="mm")
    rot = pap.rotate(-3, expand=True, resample=Image.BICUBIC)
    oy = int((1 - p) * 80 * S)
    im.paste(rot, ((W * S - rot.width) // 2 - 20 * S, 50 * S + oy), rot)
    d2 = ImageDraw.Draw(im, "RGBA")
    numcard(d2, t, Wd("1984"), 880, 230, "1984", "ACIDENTE", 220, 110)
    if t >= tenc:
        p2 = ramp(t, tenc, 0.3)
        d2.rounded_rectangle(P((430, 470), (830, 520)), 8 * S, fill=(18, 24, 40, int(235 * p2)))
        label(d2, 630, 495, "ARMA ENCOSTADA", p2, 18, GOLD, "c")
    if t >= tfest:
        p3 = ramp(t, tfest, 0.3)
        d2.rounded_rectangle(P((470, 540), (790, 590)), 8 * S, fill=RED + (int(235 * p3),))
        label(d2, 630, 565, "SÓ FESTIM", p3, 18, WHITE, "c")
    return "paper"

def sc_regra(im, d, t, T, Wd):
    section(d, t, "A REGRA")
    tr = Wd("regra"); tn = Wd("nunca"); tsem = Wd("sem")
    # cartaz de regra
    p = ramp(t, tr, 0.4)
    d.rounded_rectangle(P((330, 150), (950, 420)), 14 * S, fill=(242, 236, 220, int(255 * p)))
    d.text((640 * S, 205 * S), "REGRA DO SET", font=font("osw", 40 * S), fill=(40, 40, 40, int(255 * p)), anchor="mm")
    d.line(P((420, 240), (860, 240)), fill=(120, 120, 120, int(255 * p)), width=2 * S)
    q = ramp(t, tn, 0.3)
    d.text((640 * S, 300 * S), "NUNCA APONTE", font=font("mon8", 36 * S), fill=(190, 35, 35, int(255 * q)), anchor="mm")
    d.text((640 * S, 350 * S), "PARA NINGUÉM", font=font("mon8", 36 * S), fill=(190, 35, 35, int(255 * q)), anchor="mm")
    # frase final
    if t >= tsem:
        a = ramp(t, tsem, 0.35)
        d.rounded_rectangle(P((250, 470), (1030, 560)), 12 * S, fill=(16, 24, 42, int(240 * a)), outline=GOLD + (int(200 * a),), width=2 * S)
        fo = font("osw", 44 * S); A = "SEM PROJÉTIL"; B = "SEM PERIGO"; gapw = 70 * S
        tw = fo.getlength(A) + fo.getlength(B) + gapw; x = 640 * S - tw / 2; col = GOLD + (int(255 * a),)
        d.text((x, 515 * S), A, font=fo, fill=col, anchor="lm"); x += fo.getlength(A)
        mx = x + gapw / 2
        d.line([(mx - 18 * S, 506 * S), (mx + 18 * S, 506 * S)], fill=col, width=5 * S)
        d.line([(mx - 18 * S, 524 * S), (mx + 18 * S, 524 * S)], fill=col, width=5 * S)
        d.line([(mx + 10 * S, 492 * S), (mx - 10 * S, 538 * S)], fill=col, width=5 * S)
        d.text((x + gapw, 515 * S), B, font=fo, fill=col, anchor="lm")
    return "dark"

SCENES = {"sticker": sc_sticker, "filme": sc_filme, "dentro": sc_dentro, "disparo": sc_disparo,
          "perto": sc_perto, "caso": sc_caso, "regra": sc_regra}

# ---------- HUD (fixo, desenhado em 1x por cima do zoom) ----------
def hud(im, n, total, title, kind):
    if kind == "white": return
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([46, 22, 300, 78], 9, fill=(10, 16, 30, 170), outline=(255, 255, 255, 40), width=1)
    f1 = font("osw", 22); f2 = font("osw5", 22)
    x = 62
    d.text((x, 42), f"{n:02d} / {total:02d}", font=f1, fill=GOLD, anchor="lm")
    x += f1.getlength(f"{n:02d} / {total:02d}") + 10
    d.text((x, 42), title, font=f1, fill=WHITE, anchor="lm")
    for i in range(total):
        cx = 66 + i * 18; r = 4 if i == n - 1 else 2.5
        d.ellipse([cx - r, 64 - r, cx + r, 64 + r], fill=GOLD if i == n - 1 else (120, 130, 150))

CANAL = "Explicação Militar"
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo.png")
_logo = None
def logo_img(sz):
    """logo do canal recortado em círculo (assets/logo.png); sem arquivo, usa as iniciais"""
    global _logo
    if not os.path.exists(LOGO): return None
    if _logo is None or _logo.width != sz:
        lg = Image.open(LOGO).convert("RGBA").resize((sz, sz), Image.LANCZOS)
        m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).ellipse([0, 0, sz - 1, sz - 1], fill=255)
        lg.putalpha(Image.composite(lg.split()[3], m, m)); _logo = lg
    return _logo

def thumbs_up(d, x, y, s, col):
    """ícone de like (polegar para cima) desenhado em vetor; (x,y)=canto sup. esq."""
    d.rounded_rectangle([x, y + 9 * s, x + 6 * s, y + 22 * s], int(1.5 * s), fill=col)
    d.polygon([(x + 8 * s, y + 10 * s), (x + 13 * s, y + 2 * s), (x + 15 * s, y + 1 * s), (x + 16 * s, y + 4 * s),
               (x + 14 * s, y + 9 * s), (x + 21 * s, y + 9 * s), (x + 22 * s, y + 12 * s), (x + 19 * s, y + 22 * s),
               (x + 8 * s, y + 22 * s)], fill=col)

def subscribe(im, t, t0):
    """chip do canal: logo + nome + botão INSCREVER-SE + botão de like (entra deslizando)"""
    p = ramp(t, t0, 0.35)
    if p <= 0: return
    d = ImageDraw.Draw(im, "RGBA"); A = int(255 * p)
    x, y = 70 - int((1 - p) * 40), 618
    d.rounded_rectangle([x, y, x + 300, y + 64], 32, fill=(255, 255, 255, int(245 * p)))
    lg = logo_img(50)
    if lg is not None:
        if p > 0.5: im.paste(lg, (x + 7, y + 7), lg)
    else:
        d.ellipse([x + 7, y + 7, x + 57, y + 57], fill=(20, 40, 30, A))
        d.text((x + 32, y + 32), "EM", font=font("mon8", 17), fill=GOLD + (A,), anchor="mm")
    d.text((x + 68, y + 21), CANAL, font=font("mon8", 16), fill=(20, 20, 20, A), anchor="lm")
    # botão inscrever (vira "INSCRITO" cinza 1 s depois, como um clique)
    clicked = t > t0 + 1.2
    d.rounded_rectangle([x + 68, y + 35, x + 196, y + 56], 10, fill=((120, 120, 120, A) if clicked else (220, 30, 30, A)))
    d.text((x + 132, y + 45.5), "INSCRITO" if clicked else "INSCREVER-SE", font=font("mon8", 11),
           fill=(255, 255, 255, A), anchor="mm")
    # botão like
    lx = x + 206
    liked = t > t0 + 1.8
    d.rounded_rectangle([lx, y + 33, lx + 80, y + 58], 12, fill=((30, 110, 230, A) if liked else (235, 235, 235, A)))
    thumbs_up(d, lx + 10, y + 34, 1.0, (255, 255, 255, A) if liked else (40, 40, 40, A))
    d.text((lx + 56, y + 45.5), "LIKE", font=font("mon8", 11), fill=((255, 255, 255, A) if liked else (40, 40, 40, A)), anchor="mm")

# ---------- linha do tempo ----------
def main():
    global BG
    BG = make_bg()
    segs = []; t0 = 0.0
    for i, (nome, txt) in enumerate(CENAS):
        mp3 = f"{VOZ}/{i:02d}.mp3"
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
        segs.append(dict(nome=nome, start=t0, dur=dur + GAP, words=Words(mp3 + ".words.json"), mp3=mp3))
        t0 += dur + GAP
    total = t0
    json.dump([dict(nome=s["nome"], start=s["start"], dur=s["dur"]) for s in segs], open(SAIDA + ".timeline.json", "w"), indent=1)
    print("duração total", round(total, 2))
    tmpv = SAIDA + ".silent.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    nframes = int(total * FPS)
    last_sub = segs[-1]["start"] + segs[-1]["words"]("sem")
    for fi in range(nframes):
        T = fi / FPS
        seg = max((s for s in segs if s["start"] <= T + 1e-9), key=lambda s: s["start"])
        t = T - seg["start"]
        im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
        kind = SCENES[seg["nome"]](im, d, t, T, seg["words"])
        if kind == "dark":
            dust(ImageDraw.Draw(im, "RGBA"), T)
        # zoom lento (push-in) em cada cena
        z = 1.0 + 0.035 * min(1.0, t / seg["dur"])
        cw, ch = W * S / z, H * S / z
        box = ((W * S - cw) / 2, (H * S - ch) / 2, (W * S + cw) / 2, (H * S + ch) / 2)
        frame = im.resize((W, H), Image.LANCZOS, box=box)
        hud(frame, 1, 12, "FESTIM", kind)
        subscribe(frame, T, last_sub)
        # corte seco com 3 frames de 'flash' suave na troca de cena
        if t < 0.1 and seg["start"] > 0:
            k = 1 - t / 0.1
            frame = Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.12 * k)
        ff.stdin.write(frame.convert("RGB").tobytes())
        if fi % 150 == 0: print("frame", fi, "/", nframes, flush=True)
    ff.stdin.close(); ff.wait()

    # ---------- áudio: narração + trilha sintetizada + whooshes ----------
    sr = 44100; n = int(total * sr) + sr
    mix = np.zeros(n, np.float32)
    for s in segs:
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["mp3"], "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"])
        a = np.frombuffer(raw, np.float32); i0 = int(s["start"] * sr)
        mix[i0:i0 + len(a)] += a * 1.0
    tt = np.arange(n) / sr
    # trilha: drone grave + pulso suave (tom documental/tenso)
    pad = (0.5 * np.sin(2 * np.pi * 55 * tt) + 0.3 * np.sin(2 * np.pi * 82.4 * tt) + 0.2 * np.sin(2 * np.pi * 110 * tt + np.sin(tt * 0.3)))
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * (96 / 60) * tt) ** 8
    music = pad * (0.6 + 0.4 * pulse)
    fade = np.minimum(1, tt / 1.5) * np.minimum(1, (total - tt + 0.5) / 2.0).clip(0, 1)
    mix += music * fade * 0.045
    rng = np.random.default_rng(1)
    for s in segs[1:]:
        i0 = int((s["start"] - 0.12) * sr); L = int(0.35 * sr)
        noise = rng.standard_normal(L).astype(np.float32)
        noise = np.convolve(noise, np.ones(30) / 30, mode="same")
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        mix[i0:i0 + L] += noise * env * 0.25
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    wav = SAIDA + ".wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", SAIDA], check=True)
    print("ok", SAIDA)

if __name__ == "__main__":
    if len(sys.argv) > 3:  # modo prévia: renderiza quadros soltos
        BG = make_bg()
        segs = []; t0 = 0.0
        for i, (nome, txt) in enumerate(CENAS):
            mp3 = f"{VOZ}/{i:02d}.mp3"
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
            segs.append((nome, dur, Words(mp3 + ".words.json")))
        tiles = []
        for nome, dur, wd in segs:
            for frac in (0.35, 0.95):
                t = dur * frac; im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
                kind = SCENES[nome](im, d, t, t, wd)
                if kind == "dark": dust(ImageDraw.Draw(im, "RGBA"), t)
                fr = im.resize((W, H), Image.LANCZOS); hud(fr, 1, 12, "FESTIM", kind); tiles.append(fr.convert("RGB"))
        sheet = Image.new("RGB", (640 * 4, 360 * 4))
        for k, tl in enumerate(tiles): sheet.paste(tl.resize((640, 360)), ((k % 4) * 640, (k // 4) * 360))
        sheet.save(sys.argv[3]); print("preview", sys.argv[3])
    else:
        main()
