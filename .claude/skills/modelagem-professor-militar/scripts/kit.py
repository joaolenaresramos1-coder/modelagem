"""Kit visual do canal (estilo azul-marinho): fundos, textos, chamadas e objetos vetoriais.
Coordenadas sempre em 1280x720; o desenho é feito em 2x (S) para ficar suave."""
import os, math, random, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, S = 1280, 720, 2
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
_FILES = {"osw": "oswald-latin-700-normal.woff", "osw5": "oswald-latin-500-normal.woff",
          "mon": "montserrat-latin-700-normal.woff", "mon8": "montserrat-latin-800-normal.woff",
          "comic": "comic-neue-latin-700-normal.woff", "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
          "aleg": "alegreya-sans-latin-400-normal.woff", "alegb": "alegreya-sans-latin-700-normal.woff",
          "alegi": "alegreya-sans-latin-400-italic.woff", "alegi5": "alegreya-sans-latin-500-italic.woff",
          "alegib": "alegreya-sans-latin-700-italic.woff", "mao": "patrick-hand-latin-400-normal.woff"}
_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc:
        p = _FILES[name]; p = p if p.startswith("/") else os.path.join(FD, p)
        _fc[k] = ImageFont.truetype(p, int(size))
    return _fc[k]

NAVY = (14, 22, 38); NAVY2 = (22, 34, 58); LINE = (120, 150, 190)
GOLD = (236, 196, 96); WHITE = (235, 238, 242); GREY = (140, 155, 175)
RED = (205, 45, 45); STEEL = (70, 80, 96); STEEL2 = (95, 106, 124); DARK = (34, 38, 46)
BRASS = (214, 170, 80); BRASS2 = (170, 125, 50); SKIN = (224, 172, 128)
OLIVE = (86, 104, 60); OLIVE2 = (66, 82, 46); KHAKI = (150, 130, 90)

NOW = [0.0]        # tempo global do vídeo (para animações contínuas)
FOCUS = []         # elementos desenhados neste quadro: (t0, x, y, w, h) -> a câmera enquadra o que acabou de entrar
def focus(t0, x, y, w=200, h=80):
    FOCUS.append((t0, x, y, w, h))
def pop(x):
    """ease com leve passada do ponto (entrada com 'pulo')"""
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def bob(k=1.0, speed=1.6, seed=0.0):
    return math.sin(NOW[0] * speed + seed) * k

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def ramp(t, t0, dur=0.35):
    return ease((t - t0) / dur) if dur > 0 else float(t >= t0)
def P(*pts): return [(x * S, y * S) for x, y in pts]
def A(c, a): return tuple(c[:3]) + (int(max(0, min(255, a))),)

DETALHE = [True]   # contorno de nanquim + luz em cima + sombra embaixo em todo polígono de veículo/arma

def relevo(d, dp, col, a, k=1.0, minimo=7):
    """acabamento de ilustração num polígono já preenchido (dp em coordenadas do desenho, já x S):
    contorno escuro, filete de luz nas arestas viradas para cima e de sombra nas viradas para baixo"""
    if not DETALHE[0] or len(dp) < 3 or a < 40: return
    xs = [q[0] for q in dp]; ys = [q[1] for q in dp]
    if max(max(xs) - min(xs), max(ys) - min(ys)) < minimo * S: return
    area = sum(dp[i][0] * dp[i - 1][1] - dp[i - 1][0] * dp[i][1] for i in range(len(dp)))
    sg = 1 if area > 0 else -1
    lw = max(1, int(round(1.6 * k * S))); off = 1.4 * k * S
    luz = tuple(min(255, int(v * 1.28 + 18)) for v in col[:3]); somb = tuple(int(v * 0.62) for v in col[:3])
    n = len(dp)
    for i in range(n):
        (x0, y0), (x1, y1) = dp[i - 1], dp[i]
        ex, ey = x1 - x0, y1 - y0; L = math.hypot(ex, ey)
        if L < 4 * S: continue
        nx, ny = sg * ey / L, -sg * ex / L          # normal para fora
        if ny < -0.4: cor, al = luz, 0.75
        elif ny > 0.4: cor, al = somb, 0.6
        else: continue
        d.line([(x0 - nx * off, y0 - ny * off), (x1 - nx * off, y1 - ny * off)], fill=A(cor, a * al), width=lw)
    tinta = tuple(int(v * 0.38) for v in col[:3])
    d.line(list(dp) + [dp[0]], fill=A(tinta, a * 0.9), width=lw, joint="curve")

_TEX = {}
def _textura(h, w):
    """pintura gasta: manchas grandes + grão fino (fixa, gerada uma vez)"""
    if "t" not in _TEX:
        rng = np.random.default_rng(7)
        big = Image.fromarray((rng.random((40, 40)) * 255).astype(np.uint8)).resize((2048, 2048), Image.BICUBIC)
        mid = Image.fromarray((rng.random((160, 160)) * 255).astype(np.uint8)).resize((2048, 2048), Image.BICUBIC)
        fine = rng.random((2048, 2048))
        t = 0.93 + 0.08 * np.asarray(big, np.float32) / 255 + 0.04 * np.asarray(mid, np.float32) / 255 + 0.03 * fine
        _TEX["t"] = t.astype(np.float32)
        _TEX["m"] = (np.asarray(mid, np.float32) / 255).astype(np.float32)
    t, m = _TEX["t"], _TEX["m"]
    ry, rx = -(-h // 2048), -(-w // 2048)
    if ry > 1 or rx > 1: t, m = np.tile(t, (ry, rx)), np.tile(m, (ry, rx))
    return t[:h, :w], m[:h, :w]

def ilustrar(d, box, desenha, faixa=None, luz=0.2, sujeira=0.3, tinta=(16, 18, 14), lama=(104, 88, 62)):
    """desenha o objeto numa camada própria e dá acabamento de ilustração:
    volume (luz em cima, sombra embaixo), pintura gasta, sujeira na parte de baixo e contorno grosso de nanquim.
    box = (x0, y0, x1, y1) em coordenadas de tela 1280x720; desenha(dl, ox, oy) desenha com origem deslocada (ox, oy)
    e o que ela devolver é devolvido. faixa = (y_topo, y_base) do volume em tela (padrão: altura do desenho)."""
    if not DETALHE[0]: return desenha(d, 0, 0)
    x0, y0, x1, y1 = box
    x0 = max(-200, x0); y0 = max(-200, y0); x1 = min(W + 200, x1); y1 = min(H + 200, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return desenha(d, 0, 0)
    w, h = int((x1 - x0) * S) + 2, int((y1 - y0) * S) + 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay, "RGBA")
    r = desenha(dl, x0, y0)
    bb = lay.getbbox()
    if not bb: return r
    m = 4
    bx0, by0, bx1, by1 = max(0, bb[0] - m), max(0, bb[1] - m), min(w, bb[2] + m), min(h, bb[3] + m)
    lay = lay.crop((bx0, by0, bx1, by1)); h2, w2 = by1 - by0, bx1 - bx0
    arr = np.asarray(lay, dtype=np.float32)
    al = arr[..., 3]
    if faixa: top, bot = (faixa[0] - y0) * S - by0, (faixa[1] - y0) * S - by0
    else: top, bot = m, h2 - m
    yy = np.clip((np.arange(h2, dtype=np.float32) - top) / max(1.0, bot - top), 0, 1.2)
    f = ((1 + luz) - 2 * luz * yy ** 1.3).astype(np.float32)
    tex, mancha = _textura(h2, w2)
    rgb = arr[..., :3] * (tex * f[:, None])[..., None]
    if sujeira > 0:
        k = ((np.clip((yy - 0.62) / 0.38, 0, 1) * sujeira).astype(np.float32)[:, None] * (0.55 + 0.45 * mancha))[..., None]
        rgb = rgb + (np.array(lama, np.float32) - rgb) * k
    out = np.empty((h2, w2, 4), np.uint8); out[..., :3] = np.clip(rgb, 0, 255); out[..., 3] = arr[..., 3]
    obj = Image.fromarray(out, "RGBA")
    if tinta:
        A_ = lay.getchannel("A").filter(ImageFilter.MaxFilter(2 * max(1, int(round(1.6 * S))) + 1))
        base = Image.new("RGBA", (w2, h2), tuple(tinta) + (0,)); base.putalpha(A_.point(lambda v: int(v * 0.92)))
        base.alpha_composite(obj); obj = base
    alvo = d._image; px, py = int(round(x0 * S)) + bx0, int(round(y0 * S)) + by0
    if alvo.mode == "RGBA": alvo.alpha_composite(obj, (max(0, px), max(0, py)), (max(0, -px), max(0, -py)))
    else: alvo.paste(obj, (px, py), obj)
    return r

def sombra_chao(d, x, y, w, h=10, a=70):
    d.ellipse(P((x - w / 2, y - h / 2), (x + w / 2, y + h / 2)), fill=(0, 0, 0, int(a)))

# ---------------- fundos ----------------
_bg = {}
def bg_navy():
    if "navy" in _bg: return _bg["navy"].copy()
    y, x = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    r = np.sqrt(((x - W * S / 2) / (W * S)) ** 2 + ((y - H * S * 0.45) / (H * S)) ** 2)
    k = np.clip(1 - r * 1.3, 0, 1)[..., None]
    img = np.array(NAVY, np.float32) * (1 - k) + np.array(NAVY2, np.float32) * k
    im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for gx in range(0, W * S, 80 * S): d.line([(gx, 0), (gx, H * S)], fill=(255, 255, 255, 6), width=S)
    for gy in range(0, H * S, 80 * S): d.line([(0, gy), (W * S, gy)], fill=(255, 255, 255, 6), width=S)
    d.rounded_rectangle([24 * S, 24 * S, (W - 24) * S, (H - 24) * S], 14 * S, outline=(255, 255, 255, 14), width=S)
    _bg["navy"] = im; return im.copy()

def bg_dusk():
    """campo ao entardecer: céu roxo/laranja, sol, morros, chão"""
    if "dusk" in _bg: return _bg["dusk"].copy()
    y = np.linspace(0, 1, H * S)[:, None, None]
    top, mid, low = np.array([40, 36, 78.]), np.array([150, 80, 110.]), np.array([240, 150, 90.])
    sky = np.where(y < 0.55, top + (mid - top) * (y / 0.55), mid + (low - mid) * ((y - 0.55) / 0.45))
    img = np.broadcast_to(sky, (H * S, W * S, 3)).astype(np.uint8)
    im = Image.fromarray(np.ascontiguousarray(img)); d = ImageDraw.Draw(im, "RGBA")
    for i in range(8, 0, -1):
        r = 40 + i * 14; d.ellipse(P((900 - r, 430 - r), (900 + r, 430 + r)), fill=(255, 210, 140, 14))
    d.ellipse(P((860, 390), (940, 470)), fill=(255, 225, 170, 255))
    d.polygon(P((0, 470), (200, 400), (420, 450), (640, 390), (900, 455), (1100, 405), (1280, 440), (1280, 720), (0, 720)), fill=(70, 50, 80, 255))
    d.polygon(P((0, 520), (300, 490), (700, 515), (1000, 485), (1280, 510), (1280, 720), (0, 720)), fill=(46, 52, 46, 255))
    d.rectangle(P((0, 560), (1280, 720)), fill=(38, 44, 36, 255))
    _bg["dusk"] = im; return im.copy()

def bg_cinema():
    if "cinema" in _bg: return _bg["cinema"].copy()
    im = Image.new("RGB", (W * S, H * S), (20, 14, 18)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle(P((170, 110), (1110, 560)), fill=(46, 58, 86, 255))
    d.rectangle(P((170, 470), (1110, 560)), fill=(36, 44, 64, 255))
    d.polygon(P((900, 0), (980, 0), (760, 560), (560, 560)), fill=(255, 245, 220, 16))
    for side in (0, 1):
        for i in range(7):
            x0 = (i * 22) if side == 0 else (W - 160 + i * 22)
            col = (120 - i * 6, 18, 24, 255) if i % 2 == 0 else (95 - i * 5, 12, 18, 255)
            d.rectangle(P((x0, 0), (x0 + 24, H)), fill=col)
    d.rectangle(P((0, 0), (W, 40)), fill=(90, 10, 16, 255))
    for i in range(16):
        hx = 190 + i * 60
        d.ellipse(P((hx, 640), (hx + 44, 690)), fill=(10, 8, 10, 255)); d.rectangle(P((hx - 4, 670), (hx + 48, H)), fill=(10, 8, 10, 255))
    _bg["cinema"] = im; return im.copy()

def bg_mural():
    if "mural" in _bg: return _bg["mural"].copy()
    im = Image.new("RGB", (W * S, H * S), (34, 44, 36)); d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(5)
    for _ in range(1500):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); d.point((x * S, y * S), fill=(58, 70, 56, 255))
    d.rectangle(P((80, 110), (250, 320)), fill=(225, 222, 210, 255))
    d.rectangle(P((1030, 420), (1200, 640)), fill=(225, 222, 210, 255))
    _bg["mural"] = im; return im.copy()

def bg_white():
    return Image.new("RGB", (W * S, H * S), (250, 250, 248))

def _grad(top, bot, cut=1.0):
    y = np.linspace(0, 1, H * S)[:, None, None] / cut
    g = np.array(top, np.float32) + (np.array(bot, np.float32) - np.array(top, np.float32)) * np.clip(y, 0, 1)
    return Image.fromarray(np.ascontiguousarray(np.broadcast_to(g, (H * S, W * S, 3)).astype(np.uint8)))

def bg_ceu():
    """céu aberto (aviação): azul-marinho no alto clareando no horizonte"""
    if "ceu" not in _bg: _bg["ceu"] = _grad((18, 32, 62), (96, 140, 182))
    return _bg["ceu"].copy()

def bg_mar():
    """céu + mar (porta-aviões); horizonte em y=470"""
    if "mar" not in _bg:
        im = _grad((22, 38, 70), (120, 160, 196), 470 / H); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle(P((0, 470), (1280, 720)), fill=(24, 56, 86, 255))
        d.rectangle(P((0, 470), (1280, 520)), fill=(40, 78, 110, 255))
        _bg["mar"] = im
    return _bg["mar"].copy()

def bg_pista():
    """céu + campo com pista de pouso; chão em y=560"""
    if "pista" not in _bg:
        im = _grad((22, 38, 70), (130, 168, 196), 560 / H); d = ImageDraw.Draw(im, "RGBA")
        d.polygon(P((0, 520), (260, 490), (560, 515), (900, 480), (1280, 505), (1280, 560), (0, 560)), fill=(60, 80, 90, 255))
        d.rectangle(P((0, 560), (1280, 720)), fill=(58, 78, 52, 255))
        d.rectangle(P((0, 590), (1280, 640)), fill=(62, 64, 68, 255))
        for i in range(0, 1280, 120): d.rectangle(P((i, 612), (i + 60, 618)), fill=(230, 230, 230, 255))
        _bg["pista"] = im
    return _bg["pista"].copy()

def bg_campo():
    """céu + morros + campo aberto (sem pista); chão em y=560"""
    if "campo" not in _bg:
        im = _grad((22, 38, 70), (150, 170, 190), 560 / H); d = ImageDraw.Draw(im, "RGBA")
        d.polygon(P((0, 520), (260, 470), (560, 515), (900, 465), (1280, 505), (1280, 560), (0, 560)), fill=(60, 80, 90, 255))
        d.rectangle(P((0, 560), (1280, 720)), fill=(58, 78, 52, 255))
        _bg["campo"] = im
    return _bg["campo"].copy()

def bg_noite():
    """céu noturno com chão escuro em y=600"""
    if "noite" not in _bg:
        im = _grad((6, 10, 22), (34, 46, 74), 600 / H); d = ImageDraw.Draw(im, "RGBA")
        d.polygon(P((0, 600), (300, 575), (700, 598), (1000, 570), (1280, 590), (1280, 720), (0, 720)), fill=(14, 18, 24, 255))
        _bg["noite"] = im
    return _bg["noite"].copy()

def bg_espaco():
    """céu escuro de grande altitude / espaço (estrelas no ambient)"""
    if "espaco" not in _bg: _bg["espaco"] = _grad((4, 6, 14), (16, 26, 50))
    return _bg["espaco"].copy()

random.seed(11)
NUVENS = [(random.random() * 1.6, random.uniform(90, 520), random.uniform(40, 110), random.uniform(0.5, 1.4)) for _ in range(9)]
def nuvens(d, T, vel=1.0, ymax=520, alpha=1.0):
    """nuvens em paralaxe correndo para a esquerda (dá a sensação de que o avião voa para a direita)"""
    for fx, y, r, z in NUVENS:
        if y > ymax: continue
        x = ((fx * (W + 600) - T * 60 * vel * z) % (W + 600)) - 300
        al = int((26 + 30 * z) * alpha)
        for dx, dy, k in ((0, 0, 1.0), (r * 0.8, r * 0.15, 0.75), (-r * 0.75, r * 0.2, 0.7), (r * 0.3, -r * 0.3, 0.7)):
            rr = r * k * z
            d.ellipse(P((x + dx - rr * 1.5, y + dy - rr * 0.6), (x + dx + rr * 1.5, y + dy + rr * 0.6)), fill=(235, 242, 250, al))

BGS = {"navy": bg_navy, "dusk": bg_dusk, "cinema": bg_cinema, "mural": bg_mural, "white": bg_white,
       "ceu": bg_ceu, "ceu_rapido": bg_ceu, "mar": bg_mar, "pista": bg_pista, "campo": bg_campo, "noite": bg_noite, "espaco": bg_espaco}

random.seed(7)
DUST = [(random.random() * W, random.random() * H, random.uniform(0.6, 1.8), random.uniform(4, 14)) for _ in range(70)]
def dust(d, T, alpha=55):
    for x, y, r, sp in DUST:
        yy = (y - T * sp) % H; xx = x + math.sin(T * 0.5 + y) * 6
        d.ellipse([(xx - r) * S, (yy - r) * S, (xx + r) * S, (yy + r) * S], fill=(200, 215, 235, alpha))

# ---------------- textos e UI ----------------
def text_spaced(d, xy, txt, f, fill, spacing=0.0, anchor="l"):
    x, y = xy; ws = [f.getlength(c) for c in txt]; tot = sum(ws) + spacing * (len(txt) - 1)
    if anchor == "c": x -= tot / 2
    elif anchor == "r": x -= tot
    for c, w in zip(txt, ws): d.text((x, y), c, font=f, fill=fill, anchor="lm"); x += w + spacing
def label(d, x, y, txt, a=1.0, size=15, color=WHITE, anchor="c"):
    if a <= 0: return
    y = y + (1 - a) * 14
    text_spaced(d, (x * S, y * S), txt, font("mon", size * S), A(color, 255 * a), 1.5 * S, anchor)
def callout(d, t, t0, ax, ay, lx, ly, txt, color=WHITE):
    p = ramp(t, t0, 0.4)
    if p <= 0: return
    lw = len(txt) * 11 + 20                       # largura aproximada do rótulo: a câmera enquadra o texto inteiro
    x0c, x1c = (min(ax, lx - lw), max(ax, lx)) if lx < ax else (min(ax, lx), max(ax, lx + lw))
    focus(t0, (x0c + x1c) / 2, (ay + ly) / 2, x1c - x0c + 60, abs(ly - ay) + 80)
    pr = 4 + 3 * (0.5 + 0.5 * math.sin(NOW[0] * 4 + ax))
    d.ellipse(P((ax - pr - 4, ay - pr - 4), (ax + pr + 4, ay + pr + 4)), outline=A(GOLD, 90 * p), width=S)
    d.ellipse(P((ax - 4, ay - 4), (ax + 4, ay + 4)), fill=A(GOLD, 255 * p))
    d.line(P((ax, ay), (ax + (lx - ax) * p, ay + (ly - ay) * p)), fill=A(GOLD, 230 * p), width=2 * S)
    q = ramp(t, t0 + 0.25, 0.3); left = lx < ax
    label(d, lx + (-8 if left else 8), ly, txt, q, 16, color, "r" if left else "l")
def count_text(big, k):
    """'3.540 M' contando de 0 até o valor (k=0..1); anos e faixas não contam"""
    m = re.search(r"\d[\d.,]*", big)
    if not m or k >= 1 or re.fullmatch(r"(1[5-9]|20)\d\d", big.strip()) or "–" in big: return big
    num = m.group(0); val = float(num.replace(".", "").replace(",", "."))
    dec = len(num.split(",")[1]) if "," in num else 0
    v = val * k
    s_ = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".") if dec else f"{int(round(v)):,}".replace(",", ".")
    if "." not in num and dec == 0: s_ = str(int(round(v)))
    return big[:m.start()] + s_ + big[m.end():]

def numcard(d, t, t0, cx, cy, big, small, w=240, h=112):
    p = ramp(t, t0, 0.45)
    if p <= 0: return
    focus(t0, cx, cy, w, h)
    big = count_text(big, ramp(t, t0, 0.9))
    cy = cy + bob(2.0, 1.3, cx) + (1 - p) * 24
    sc = 0.8 + 0.2 * pop(min(1, (t - t0) / 0.45)); ww, hh = w * sc, h * sc
    d.rounded_rectangle(P((cx - ww / 2, cy - hh / 2), (cx + ww / 2, cy + hh / 2)), 10 * S, fill=(16, 24, 42, int(235 * p)),
                        outline=(200, 210, 230, int(90 * p)), width=2 * S)
    fs = 54 if len(big) <= 6 else 42
    d.text((cx * S, (cy - 12) * S), big, font=font("osw", fs * S * sc), fill=A(GOLD, 255 * p), anchor="mm")
    label(d, cx, cy + 32 * sc, small, p, 13, WHITE, "c")
def pill(d, t, t0, cx, cy, txt, color=RED):
    p = ramp(t, t0, 0.3)
    if p <= 0: return
    f = font("mon8", 18 * S); tw = f.getlength(txt) / S + 30
    d.rounded_rectangle(P((cx - tw / 2, cy - 17), (cx + tw / 2, cy + 17)), 17 * S, fill=A(color, 255 * p), outline=(255, 255, 255, int(220 * p)), width=2 * S)
    d.text((cx * S, cy * S), txt, font=f, fill=(255, 255, 255, int(255 * p)), anchor="mm")
def bigtext(d, t, t0, cx, cy, txt, size=56, color=GOLD, box=True):
    p = ramp(t, t0, 0.35)
    if p <= 0: return
    q = pop(min(1, (t - t0) / 0.4)); size = size * (0.85 + 0.15 * q)
    f = font("osw", size * S); tw = f.getlength(txt) / S
    focus(t0, cx, cy, tw + 60, size * 1.6)
    if box:
        d.rounded_rectangle(P((cx - tw / 2 - 30, cy - size * 0.75), (cx + tw / 2 + 30, cy + size * 0.75)), 12 * S,
                            fill=(16, 24, 42, int(235 * p)), outline=A(color, 200 * p), width=2 * S)
    d.text((cx * S, cy * S), txt, font=f, fill=A(color, 255 * p), anchor="mm")
def tag(d, t, t0, cx, cy, txt, color=RED, fg=(255, 255, 255), size=17):
    p = ramp(t, t0, 0.3)
    if p <= 0: return
    f = font("mon8", size * S); tw = f.getlength(txt) / S + 34
    focus(t0, cx, cy, tw, 40)
    cx = cx - (1 - pop(min(1, (t - t0) / 0.35))) * 40
    d.rounded_rectangle(P((cx - tw / 2, cy - 20), (cx + tw / 2, cy + 20)), 8 * S, fill=A(color, 245 * p))
    d.text((cx * S, cy * S), txt, font=f, fill=A(fg, 255 * p), anchor="mm")
def xmark(d, t, t0, cx, cy, r=34):
    p = ramp(t, t0, 0.25)
    if p <= 0: return
    focus(t0, cx, cy, r * 3, r * 3)
    r *= p
    d.line(P((cx - r, cy - r), (cx + r, cy + r)), fill=A(RED, 255), width=8 * S)
    d.line(P((cx - r, cy + r), (cx + r, cy - r)), fill=A(RED, 255), width=8 * S)
def check(d, t, t0, cx, cy, r=30):
    p = ramp(t, t0, 0.3)
    if p <= 0: return
    d.line(P((cx - r, cy), (cx - r * 0.3, cy + r * 0.7), (cx - r * 0.3 + (r * 1.3) * p, cy + r * 0.7 - (r * 1.5) * p)), fill=(80, 200, 110, 255), width=8 * S)
def arrow(d, t, t0, x0, y0, x1, y1, color=GOLD, w=4):
    p = ramp(t, t0, 0.4)
    if p <= 0: return
    ex, ey = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    d.line(P((x0, y0), (ex, ey)), fill=A(color, 255), width=w * S)
    ang = math.atan2(ey - y0, ex - x0); L = 16
    d.polygon(P((ex, ey), (ex - L * math.cos(ang - 0.45), ey - L * math.sin(ang - 0.45)), (ex - L * math.cos(ang + 0.45), ey - L * math.sin(ang + 0.45))), fill=A(color, 255))
def paper(im, t, t0, cx, cy, title, lines=6, sub=None, rot=-3, w=500, h=560):
    p = ramp(t, t0, 0.45)
    if p <= 0: return
    focus(t0, cx, cy, w, h); rot = rot + (1 - p) * 8
    pap = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); pd = ImageDraw.Draw(pap)
    pd.rectangle([0, 0, w * S, h * S], fill=(242, 236, 220, 255))
    f = font("serif", 30 * S)
    while f.getlength(title) > (w - 60) * S: f = font("serif", f.size / S * 0.9 * S)
    pd.text((w / 2 * S, 70 * S), title, font=f, fill=(40, 40, 40, 255), anchor="mm")
    pd.line([(50 * S, 110 * S), ((w - 50) * S, 110 * S)], fill=(80, 80, 80, 255), width=2 * S)
    if sub: pd.text((w / 2 * S, 165 * S), sub, font=font("mon8", 26 * S), fill=(40, 40, 40, 255), anchor="mm")
    for i in range(lines):
        yy = 240 + i * 40; pd.line([(60 * S, yy * S), ((w - 60 - (i % 3) * 50) * S, yy * S)], fill=(170, 165, 150, 255), width=3 * S)
    r = pap.rotate(rot, expand=True, resample=Image.BICUBIC)
    oy = int((1 - p) * 80 * S)
    im.paste(r, (int(cx * S - r.width / 2), int(cy * S - r.height / 2) + oy), r)
def bars(d, t, t0, x, y, data, maxv, w=60, gap=50, hmax=260):
    """gráfico de barras simples: data=[(rotulo, valor, cor)]"""
    for i, (lab, v, col) in enumerate(data):
        p = ramp(t, t0 + i * 0.25, 0.6); bx = x + i * (w + gap); hh = hmax * v / maxv * p
        d.rectangle(P((bx, y - hh), (bx + w, y)), fill=A(col, 255))
        label(d, bx + w / 2, y + 22, lab, ramp(t, t0 + i * 0.25), 13, WHITE, "c")
    d.line(P((x - 20, y), (x + len(data) * (w + gap), y)), fill=(200, 210, 230, 180), width=2 * S)

# ---------------- objetos vetoriais ----------------
def Q(x, y, s):
    return lambda px, py: ((x + px * s) * S, (y + py * s) * S)

def rifle(d, x, y, s=1.0, a=255, bayonet=False, col=DARK, wood=(120, 80, 45), mag=True):
    focus(-1, x + (310 if bayonet else 235) * s, y + 20 * s, (620 if bayonet else 470) * s, 90 * s)
    """fuzil de perfil, cano para a direita; (x,y)=início da coronha, linha do cano"""
    q = Q(x, y, s)
    d.polygon([q(0, 0), q(90, -6), q(95, 22), q(10, 48), q(0, 44)], fill=A(wood, a))            # coronha
    d.rectangle([q(90, -10), q(240, 18)], fill=A(col, a))                                           # caixa
    d.rectangle([q(240, -4), q(420, 8)], fill=A(wood, a))                                           # guarda-mão
    d.rectangle([q(240, -2), q(470, 4)], fill=A(col, a))                                            # cano
    d.polygon([q(130, 18), q(150, 18), q(146, 54), q(128, 54)], fill=A(col, a))                     # empunhadura
    if mag: d.polygon([q(170, 18), q(200, 18), q(208, 70), q(180, 74)], fill=A(col, a))
    d.rectangle([q(455, -10), q(461, -2)], fill=A(col, a))
    if bayonet:
        d.rectangle([q(440, 6), q(470, 12)], fill=A((60, 60, 60), a))
        d.polygon([q(470, 5), q(600, 7), q(620, 10), q(600, 13), q(470, 13)], fill=A((205, 210, 220), a))

def soldier(d, x, y, s=1.0, a=255, pose="stand", uni=OLIVE, gun=True, helmet=True):
    focus(-1, x + (-90 * s if pose == "prone" else 20 * s), y - (30 if pose == "prone" else 110) * s, (240 if pose == "prone" else 140) * s, (60 if pose == "prone" else 230) * s)
    """soldado flat, de perfil para a direita; (x,y)=pés (ou barriga, se deitado)"""
    y = y + bob(1.5 * s, 2.2, x * 0.01); boot = (40, 36, 30)
    q = Q(x, y, s)
    if pose == "prone":
        d.rounded_rectangle([q(-150, -26), q(-40, 0)], int(10 * s * S), fill=A(uni, a))
        d.rounded_rectangle([q(-210, -18), q(-150, -2)], int(7 * s * S), fill=A(OLIVE2, a))
        d.ellipse([q(-44, -46), q(-10, -12)], fill=A(SKIN, a))
        if helmet: d.chord([q(-48, -52), q(-6, -14)], 180, 360, fill=A(OLIVE2, a))
        return
    lean = 18 if pose == "charge" else 0
    d.rounded_rectangle([q(-16, -92), q(-3, 0)], int(5 * s * S), fill=A(OLIVE2, a))
    d.rounded_rectangle([q(3, -92), q(16, 0)], int(5 * s * S), fill=A(uni, a))
    d.rectangle([q(-18, -10), q(-1, 0)], fill=A(boot, a)); d.rectangle([q(1, -10), q(20, 0)], fill=A(boot, a))
    d.polygon([q(-20, -175), q(20 + lean, -175), q(20, -86), q(-20, -86)], fill=A(uni, a))
    hx = lean
    d.ellipse([q(-17 + hx, -214), q(17 + hx, -180)], fill=A(SKIN, a))
    if helmet: d.chord([q(-22 + hx, -222), q(22 + hx, -186)], 180, 360, fill=A(OLIVE2, a)); d.rectangle([q(-24 + hx, -205), q(24 + hx, -200)], fill=A(OLIVE2, a))
    if gun and pose in ("aim", "charge"):
        d.rounded_rectangle([q(0, -165), q(70, -150)], int(7 * s * S), fill=A(uni, a))
        rifle(d, x - 30 * s, y - 160 * s, 0.32 * s, a, bayonet=(pose == "charge"))
    elif gun:
        d.rounded_rectangle([q(-6, -170), q(8, -100)], int(7 * s * S), fill=A(uni, a))

def bullet(d, x, y, s=1.0, a=255, trail=0.0):
    q = Q(x, y, s)
    if trail > 0:
        for i in range(5):
            yy = -8 + i * 4; d.line([q(-30 - 120 * trail, yy), q(-10, yy)], fill=(255, 255, 255, int(70 * a / 255)), width=max(1, int(2 * S)))
    d.polygon([q(0, -8), q(26, -8), q(40, -3), q(44, 0), q(40, 3), q(26, 8), q(0, 8)], fill=A((200, 120, 70), a))

def rings(d, x, y, n, rmax, a=200, color=GOLD, arc=None, loop=True):
    for i in range(n):
        ph = ((i + (NOW[0] * 1.5 % 1.0)) / n) if loop else (i + 1) / n
        r = max(2, rmax * ph); a_i = a * (1 - ph) if loop else a * (1 - i / (n + 1))
        if arc: d.arc(P((x - r, y - r), (x + r, y + r)), arc[0], arc[1], fill=A(color, a_i), width=3 * S)
        else: d.ellipse(P((x - r, y - r), (x + r, y + r)), outline=A(color, a_i), width=3 * S)

def ear(d, x, y, s=1.0, a=255, color=WHITE):
    focus(-1, x, y - 10 * s, 80 * s, 100 * s)
    q = Q(x, y, s)
    d.arc([q(-30, -50), q(30, 30)], 180, 90, fill=A(color, a), width=int(5 * s * S))
    d.arc([q(-14, -30), q(14, 4)], 180, 20, fill=A(color, a), width=int(4 * s * S))

def car(d, x, y, s=1.0, a=255, door_open=True, highlight=None):
    focus(-1, x, y - 80 * s, 540 * s, 200 * s)
    """carro de perfil (frente à direita); (x,y)=chão no meio"""
    q = Q(x, y, s); body = (150, 40, 40)
    d.rounded_rectangle([q(-260, -110), q(260, -30)], int(26 * s * S), fill=A(body, a))
    d.polygon([q(-150, -110), q(-90, -175), q(100, -175), q(170, -110)], fill=A(body, a))
    d.polygon([q(-130, -112), q(-82, -165), q(0, -165), q(0, -112)], fill=A((120, 160, 190), a))
    d.polygon([q(12, -112), q(12, -165), q(92, -165), q(150, -112)], fill=A((120, 160, 190), a))
    for wx in (-160, 170):
        d.ellipse([q(wx - 48, -78), q(wx + 48, 18)], fill=A((25, 25, 28), a))
        d.ellipse([q(wx - 24, -54), q(wx + 24, -6)], fill=A((160, 160, 170), a))
    d.rectangle([q(150, -100), q(255, -45)], fill=A((120, 30, 30), a))                     # capô/motor
    if door_open:
        d.polygon([q(10, -112), q(80, -150), q(80, -40), q(10, -30)], fill=A((175, 55, 55), a))
        d.polygon([q(16, -110), q(74, -142), q(74, -100), q(16, -80)], fill=A((140, 175, 200), a))
    if highlight == "motor":
        d.rounded_rectangle([q(150, -105), q(262, -40)], int(8 * s * S), outline=A(GOLD, a), width=int(4 * S))
    if highlight == "porta":
        d.polygon([q(10, -112), q(80, -150), q(80, -40), q(10, -30)], outline=A(GOLD, a), width=int(4 * S))

def helmet(d, x, y, s=1.0, a=255, col=OLIVE):
    focus(-1, x, y - 60 * s, 250 * s, 130 * s)
    q = Q(x, y, s)
    d.chord([q(-110, -120), q(110, 80)], 180, 360, fill=A(col, a))
    d.rounded_rectangle([q(-122, -24), q(122, -10)], int(6 * s * S), fill=A(OLIVE2, a))
    for i in range(4):
        d.arc([q(-100 + i * 6, -112 + i * 18), q(100 - i * 6, 70)], 200, 340, fill=A((110, 128, 80), a * 0.5), width=max(1, int(2 * S)))

def fragments(d, x, y, r, a=255, n=28, seed=1, color=(190, 190, 200)):
    rnd = random.Random(seed)
    for i in range(n):
        ang = i / n * 2 * math.pi + rnd.uniform(-0.1, 0.1); rr = r * rnd.uniform(0.7, 1.0)
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        d.line(P((px - math.cos(ang) * 10, py - math.sin(ang) * 10), (px, py)), fill=A(color, a * 0.5), width=2 * S)
        d.polygon(P((px, py), (px + 6, py + 2), (px + 2, py + 6)), fill=A(color, a))

def smoke(d, x, y, r, a=150, seed=2, col=(130, 130, 135)):
    rnd = random.Random(seed)
    for i in range(14):
        ph = rnd.uniform(0, 6.28)
        ox = rnd.uniform(-r, r) * 0.8 + math.sin(NOW[0] * 0.9 + ph) * r * 0.06
        oy = rnd.uniform(-r, r * 0.4) * 0.7 + math.cos(NOW[0] * 0.7 + ph) * r * 0.05
        rr = r * rnd.uniform(0.35, 0.6) * (1 + 0.05 * math.sin(NOW[0] * 1.3 + ph))
        dv = rnd.randint(-15, 15); c = tuple(max(0, min(255, v + dv)) for v in col)   # mesma variação nos 3 canais: fumaça cinza, sem manchas coloridas
        d.ellipse(P((x + ox - rr, y + oy - rr), (x + ox + rr, y + oy + rr)), fill=A(c, a))

def fireball(d, x, y, r, a=255):
    for i, col in enumerate([(200, 60, 20), (240, 120, 30), (255, 190, 60), (255, 240, 170)]):
        rr = r * (1 - i * 0.22)
        smoke(d, x, y - i * r * 0.05, rr, a, seed=10 + i, col=col)

def glow(d, x, y, r, a=255, col=(255, 190, 90)):
    for i in range(8, 0, -1):
        rr = r * i / 8; d.ellipse(P((x - rr, y - rr), (x + rr, y + rr)), fill=A(col, a * 0.16))

def frag_grenade(d, x, y, s=1.0, a=255, pin=True, lever=True, lever_open=0.0):
    focus(-1, x, y, 130 * s, 160 * s)
    q = Q(x, y, s)
    d.ellipse([q(-46, -50), q(46, 60)], fill=A((84, 96, 60), a))
    d.ellipse([q(-30, -36), q(-6, -4)], fill=A((120, 134, 90), a * 0.5))
    d.rectangle([q(-18, -66), q(18, -46)], fill=A((110, 110, 118), a))                     # espoleta
    if lever:
        ang = lever_open * 70
        cx, cy = 14, -62
        L = 100; ex = cx + L * math.sin(math.radians(20 + ang)); ey = cy + L * math.cos(math.radians(20 + ang)) * 0.2 + 30 * (1 - lever_open)
        d.line([q(cx - 10, cy), q(cx + 30, cy), q(56, -20 + 60 * lever_open * 0), q(52, 30)] if lever_open == 0 else [q(cx, cy), q(cx + 60 * math.cos(math.radians(-ang)), cy + 60 * math.sin(math.radians(-ang)))],
               fill=A((150, 150, 158), a), width=int(9 * s * S), joint="curve")
    if pin:
        d.ellipse([q(-56, -84), q(-22, -50)], outline=A((200, 200, 210), a), width=int(5 * s * S))
        d.line([q(-24, -66), q(0, -60)], fill=A((200, 200, 210), a), width=int(4 * s * S))

def flashbang(d, x, y, s=1.0, a=255):
    focus(-1, x, y, 100 * s, 210 * s)
    q = Q(x, y, s)
    d.rounded_rectangle([q(-34, -70), q(34, 70)], int(10 * s * S), fill=A((60, 66, 74), a))
    for i in range(4):
        for j in range(2):
            d.ellipse([q(-18 + j * 26, -46 + i * 28), q(-6 + j * 26, -34 + i * 28)], fill=A((25, 28, 32), a))
    d.rectangle([q(-14, -92), q(14, -70)], fill=A((110, 110, 118), a))
    d.ellipse([q(-46, -110), q(-16, -80)], outline=A((200, 200, 210), a), width=int(5 * s * S))

def starburst(d, x, y, r, a=255, col=(255, 255, 230), n=16):
    pts = []
    for i in range(n * 2):
        ang = i / (n * 2) * 2 * math.pi; rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(P(*pts), fill=A(col, a))

def rpg(d, x, y, s=1.0, a=255, warhead=True, fly=0.0):
    focus(-1, x + 240 * s, y, 520 * s, 90 * s)
    """lançador (tubo) + granada na boca; fly>0 = granada já voando para a direita"""
    q = Q(x, y, s); tube = (70, 74, 70); wood = (130, 90, 50)
    d.rectangle([q(0, -12), q(330, 12)], fill=A(tube, a))
    d.polygon([q(-30, -24), q(0, -12), q(0, 12), q(-30, 24)], fill=A(tube, a))               # abertura traseira
    d.rectangle([q(120, -14), q(200, 14)], fill=A(wood, a))
    d.polygon([q(140, 12), q(156, 12), q(150, 50), q(136, 50)], fill=A(DARK, a)); d.polygon([q(200, 12), q(214, 12), q(210, 46), q(196, 46)], fill=A(DARK, a))
    d.rectangle([q(150, -30), q(172, -14)], fill=A(DARK, a))
    if warhead:
        ox = 330 + fly
        d.rectangle([q(ox, -6), q(ox + 40, 6)], fill=A((80, 84, 80), a))
        d.polygon([q(ox + 40, -24), q(ox + 110, -24), q(ox + 150, -6), q(ox + 160, 0), q(ox + 150, 6), q(ox + 110, 24), q(ox + 40, 24)], fill=A((95, 110, 70), a))

def m60(d, x, y, s=1.0, a=255, belt=True):
    focus(-1, x + 235 * s, y + 30 * s, 470 * s, 140 * s)
    q = Q(x, y, s)
    d.polygon([q(0, 0), q(80, -8), q(84, 26), q(6, 40)], fill=A(DARK, a))
    d.rectangle([q(80, -14), q(260, 22)], fill=A(DARK, a))
    d.rectangle([q(260, -6), q(470, 6)], fill=A((55, 58, 64), a))
    d.rectangle([q(300, -10), q(360, 10)], fill=A(DARK, a))
    for i in range(10): d.ellipse([q(310 + i * 15, -4), q(318 + i * 15, 4)], fill=A((25, 25, 28), a))
    d.polygon([q(130, 22), q(150, 22), q(146, 60), q(128, 60)], fill=A(DARK, a))
    d.line([q(420, 6), q(390, 70)], fill=A(DARK, a), width=int(5 * s * S)); d.line([q(420, 6), q(450, 70)], fill=A(DARK, a), width=int(5 * s * S))
    if belt:
        for i in range(12):
            bx, by = 180 - i * 8, 26 + i * 12
            d.polygon([q(bx, by), q(bx + 24, by - 4), q(bx + 30, by), q(bx + 24, by + 4)], fill=A(BRASS, a))

def barrel_heat(d, x, y, w, heat, a=255):
    """cano visto de lado; heat 0..1 vai do aço ao vermelho incandescente"""
    focus(-1, x + w / 2, y, w, 60)
    c0 = np.array([90, 95, 105.]); c1 = np.array([255, 80, 30.]); c2 = np.array([255, 220, 120.])
    c = c0 + (c1 - c0) * min(1, heat * 1.4) if heat < 0.72 else c1 + (c2 - c1) * (heat - 0.72) / 0.28
    if heat > 0.4:
        for i in range(6, 0, -1):
            e = 14 + 40 * heat * i / 6
            d.rounded_rectangle(P((x - e * 0.3, y - e), (x + w + e * 0.3, y + e)), int(e * S), fill=A((255, 120, 40), a * 0.07 * heat))
    d.rounded_rectangle(P((x, y - 14), (x + w, y + 14)), 6 * S, fill=A(tuple(int(v) for v in c), a))

def thermometer(d, x, y, level, a=255):
    d.rounded_rectangle(P((x - 12, y - 160), (x + 12, y)), 12 * S, outline=A(WHITE, a), width=3 * S)
    d.ellipse(P((x - 22, y - 10), (x + 22, y + 34)), fill=A(RED, a))
    hh = 150 * level
    d.rounded_rectangle(P((x - 6, y - hh), (x + 6, y + 4)), 6 * S, fill=A(RED, a))

def stopwatch(d, x, y, r, frac, a=255, color=GOLD):
    focus(-1, x, y, 2 * r + 20, 2 * r + 40)
    d.ellipse(P((x - r, y - r), (x + r, y + r)), outline=A(WHITE, a), width=4 * S)
    d.rectangle(P((x - 8, y - r - 16), (x + 8, y - r - 4)), fill=A(WHITE, a))
    d.pieslice(P((x - r + 8, y - r + 8), (x + r - 8, y + r - 8)), -90, -90 + 360 * frac, fill=A(color, a * 0.8))

def tooth(d, x, y, s=1.0, a=255, broken=False):
    q = Q(x, y, s)
    d.polygon([q(-40, -50), q(40, -50), q(46, -10), q(30, 60), q(12, 60), q(0, 20), q(-12, 60), q(-30, 60), q(-46, -10)], fill=A((245, 245, 235), a))
    if broken: d.line([q(-30, -50), q(-5, -10), q(-20, 10), q(10, 40)], fill=A(RED, a), width=int(5 * s * S))

def fridge(d, x, y, s=1.0, a=255, ang=0):
    lay = Image.new("RGBA", (int(220 * s * S), int(380 * s * S)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    q = lambda px, py: (px * s * S, py * s * S)
    ld.rounded_rectangle([q(10, 10), q(210, 370)], int(24 * s * S), fill=(225, 220, 200, 255), outline=(140, 140, 130, 255), width=int(3 * S))
    ld.line([q(10, 130), q(210, 130)], fill=(140, 140, 130, 255), width=int(4 * S))
    ld.rounded_rectangle([q(180, 50), q(192, 110)], int(5 * S), fill=(150, 150, 150, 255))
    ld.rounded_rectangle([q(180, 150), q(192, 230)], int(5 * S), fill=(150, 150, 150, 255))
    return lay.rotate(ang, expand=True, resample=Image.BICUBIC) if ang else lay

def mushroom(d, x, y, s=1.0, a=255, grow=1.0):
    focus(-1, x, y - 200 * s, 260 * s, 420 * s)
    q = Q(x, y, s); g = grow
    d.polygon([q(-30, 0), q(-18, -260 * g), q(18, -260 * g), q(30, 0)], fill=A((180, 120, 90), a))
    smoke(d, x, y - 280 * g * s, 120 * s * g, a, seed=21, col=(230, 150, 90))
    smoke(d, x, y - 300 * g * s, 90 * s * g, a, seed=22, col=(250, 200, 130))
    smoke(d, x, y, 90 * s * g, a, seed=23, col=(150, 110, 90))

def building(d, x, y, s=1.0, a=255, person=True):
    focus(-1, x, y - 160 * s, 330 * s, 400 * s)
    q = Q(x, y, s); c = (130, 134, 140)
    d.rectangle([q(-160, -360), q(160, 0)], fill=A(c, a))
    for r in range(6):
        for k in range(4):
            d.rectangle([q(-130 + k * 70, -330 + r * 55), q(-90 + k * 70, -295 + r * 55)], fill=A((70, 80, 100), a))
    d.rectangle([q(-160, 0), q(160, 40)], fill=A((100, 104, 110), a))
    if person:
        d.rectangle([q(-30, -165), q(30, -130)], fill=A((240, 200, 120), a))
        d.ellipse([q(-6, -162), q(6, -150)], fill=A((40, 40, 40), a)); d.rectangle([q(-5, -150), q(5, -132)], fill=A((40, 40, 40), a))

def scope_view(d, x, y, r, a=255):
    focus(-1, x, y, 2 * r, 2 * r)
    d.ellipse(P((x - r, y - r), (x + r, y + r)), fill=A((20, 26, 30), a), outline=A(WHITE, a), width=3 * S)
    d.line(P((x - r, y), (x + r, y)), fill=A(WHITE, a * 0.8), width=2 * S); d.line(P((x, y - r), (x, y + r)), fill=A(WHITE, a * 0.8), width=2 * S)
    for i in range(1, 5): d.line(P((x - 8, y + i * r / 5), (x + 8, y + i * r / 5)), fill=A(WHITE, a * 0.7), width=2 * S)

def trajectory(d, t, t0, x0, y0, x1, y1, h, color=GOLD, dur=1.2):
    p = ramp(t, t0, dur)
    if p <= 0: return
    pts = []
    for i in range(int(60 * p) + 1):
        u = i / 60; xx = x0 + (x1 - x0) * u; yy = y0 + (y1 - y0) * u - h * 4 * u * (1 - u)
        pts.append((xx, yy))
    for i in range(0, len(pts) - 1, 2): d.line(P(pts[i], pts[i + 1]), fill=A(color, 255), width=3 * S)

def trench(d, a=255):
    d.rectangle(P((0, 540), (1280, 720)), fill=A((60, 48, 36), a))
    d.polygon(P((0, 540), (1280, 540), (1280, 560), (0, 575)), fill=A((80, 64, 46), a))
    for i in range(14):
        x = 40 + i * 92
        d.line(P((x, 545), (x, 490)), fill=A((50, 44, 40), a), width=4 * S)
        d.arc(P((x - 46, 480), (x + 46, 520)), 180, 360, fill=A((120, 120, 120), a), width=2 * S)


def ambient(im, bg, T):
    """movimento contínuo de fundo: feixe de luz que varre, brilho que pulsa, cintilação de projetor"""
    d = ImageDraw.Draw(im, "RGBA")
    if bg == "navy":
        x = (T * 60) % (W + 800) - 400
        d.polygon(P((x, 0), (x + 160, 0), (x - 140, H), (x - 300, H)), fill=(120, 160, 220, 7))
        dust(d, T)
    elif bg == "cinema":
        fl = 10 + 8 * (0.5 + 0.5 * math.sin(T * 23)) + 5 * math.sin(T * 7.3)
        d.polygon(P((900, 0), (980, 0), (760 + 30 * math.sin(T * 0.4), 560), (560 + 30 * math.sin(T * 0.4), 560)), fill=(255, 245, 220, int(fl)))
        d.rectangle(P((170, 110), (1110, 560)), fill=(255, 255, 255, int(4 + 4 * math.sin(T * 17))))
        dust(d, T, 35)
    elif bg == "dusk":
        g = 0.5 + 0.5 * math.sin(T * 0.8)
        for i in range(5, 0, -1):
            r = 60 + i * 22 + 10 * g; d.ellipse(P((900 - r, 430 - r), (900 + r, 430 + r)), fill=(255, 210, 140, 8))
        for k in range(3):   # pássaros/fumaça distante passando
            bx = (T * (18 + k * 7) + k * 400) % (W + 200) - 100; by = 200 + k * 40 + 6 * math.sin(T * 2 + k)
            d.line(P((bx - 8, by - 4), (bx, by), (bx + 8, by - 4)), fill=(40, 30, 50, 160), width=2 * S)
    elif bg in ("ceu", "ceu_rapido"):
        nuvens(d, T, 1.0 if bg == "ceu" else 6.0)
    elif bg == "mar":
        nuvens(d, T, 0.4, 380, 0.8)
        for i in range(26):
            x = ((i * 97 + T * 30) % (W + 100)) - 50; y = 480 + (i * 53) % 230
            d.line(P((x, y), (x + 40, y)), fill=(200, 225, 245, 40), width=2 * S)
    elif bg in ("pista", "campo"):
        nuvens(d, T, 0.5, 420, 0.8)
    elif bg in ("noite", "espaco"):
        for i in range(60):
            x = (i * 211) % W; y = (i * 97) % 520; tw = 0.5 + 0.5 * math.sin(T * 2 + i)
            d.ellipse(P((x - 1.2, y - 1.2), (x + 1.2, y + 1.2)), fill=(230, 235, 255, int(60 + 100 * tw)))
    elif bg == "mural":
        x = (T * 40) % (W + 600) - 300
        d.ellipse(P((x - 300, 100), (x + 300, 620)), fill=(255, 240, 200, 6))
