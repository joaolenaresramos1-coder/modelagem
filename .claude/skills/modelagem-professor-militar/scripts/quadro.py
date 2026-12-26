"""Modelo QUADRO BRANCO (o formato do vídeo "Cada Tipo de Faca", ver references/modelo_quadro_branco.md).
Página off-white, câmera parada, cabeçalho fixo por item (título em itálico + ícone), elementos que ENTRAM com um
movimento curto (0,3–0,5 s) e depois ficam PARADOS. Um elemento novo a cada ~1,5 s; a página limpa de uma vez a cada ~8 s.

Cada função daqui devolve um Sprite (imagem RGBA já em 1280x720 + ponto de âncora). Quem posiciona é o render_quadro.py.
Coordenadas do desenho: relativas à âncora, em pixels da tela final (o Pen desenha em 2x e reduz -> traço liso).
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
from kit import font, ASSETS, NOW, BGS, P as KP, A as KA

K = 2
PAPEL = (252, 252, 247); TINTA = (30, 30, 30); ROT = (45, 45, 45); VERM = (168, 36, 44); VERM2 = (200, 50, 50)
PAPELAO = (226, 190, 122); PAPELAO2 = (190, 150, 88); AREIA = (228, 198, 140); AREIA2 = (196, 160, 100)
VERDE = (86, 110, 58); VERDE2 = (62, 82, 40); PELE = (255, 255, 255); CAPIM = (54, 130, 60)

class Sprite:
    def __init__(s, img, ax, ay, kind="obj", anim=None):
        s.img, s.ax, s.ay, s.kind, s.anim = img, ax, ay, kind, anim
    @property
    def w(s): return s.img.width
    @property
    def h(s): return s.img.height
    def caixa(s, x, y): return (x - s.ax, y - s.ay, x - s.ax + s.w, y - s.ay + s.h)

class Pen:
    """desenha em 2x num quadro de 1x (w x h) com origem na âncora (ax, ay)"""
    def __init__(s, w=900, h=700, ax=None, ay=None):
        s.W, s.H = w, h; s.ax = w / 2 if ax is None else ax; s.ay = h / 2 if ay is None else ay
        s.im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im, "RGBA")
    def p(s, x, y): return ((x + s.ax) * K, (y + s.ay) * K)
    def pts(s, pts): return [s.p(*q) for q in pts]
    def line(s, pts, w=3, c=TINTA, cap=True):
        s.d.line(s.pts(pts), fill=c, width=max(1, int(w * K)), joint="curve")
        if cap:
            for q in (pts[0], pts[-1]): s.dot(q[0], q[1], w / 2, c)
    def dot(s, x, y, r, c=TINTA):
        X, Y = s.p(x, y); s.d.ellipse([X - r * K, Y - r * K, X + r * K, Y + r * K], fill=c)
    def ell(s, x0, y0, x1, y1, fill=None, out=TINTA, w=3):
        s.d.ellipse([*s.p(x0, y0), *s.p(x1, y1)], fill=fill, outline=out, width=max(1, int(w * K)) if out else 0)
    def circ(s, x, y, r, fill=None, out=TINTA, w=3): s.ell(x - r, y - r, x + r, y + r, fill, out, w)
    def rect(s, x0, y0, x1, y1, fill=None, out=TINTA, w=2, r=0):
        s.d.rounded_rectangle([*s.p(x0, y0), *s.p(x1, y1)], int(r * K), fill=fill, outline=out, width=max(1, int(w * K)) if out else 0)
    def poly(s, pts, fill=None, out=None, w=2):
        s.d.polygon(s.pts(pts), fill=fill)
        if out: s.line(list(pts) + [pts[0]], w, out, cap=False)
    def arc(s, x, y, rx, ry, a0, a1, w=3, c=TINTA):
        s.d.arc([*s.p(x - rx, y - ry), *s.p(x + rx, y + ry)], a0, a1, fill=c, width=max(1, int(w * K)))
    def chord(s, x, y, rx, ry, a0, a1, fill):
        s.d.chord([*s.p(x - rx, y - ry), *s.p(x + rx, y + ry)], a0, a1, fill=fill)
    def text(s, x, y, txt, fn="alegi", sz=22, c=ROT, anchor="mm"):
        s.d.text(s.p(x, y), txt, font=font(fn, sz * K), fill=c, anchor=anchor)
    def tw(s, txt, fn="alegi", sz=22): return font(fn, sz * K).getlength(txt) / K
    def paste(s, sp, x, y, ang=0.0):
        """cola outro Sprite com a âncora em (x, y)"""
        im = sp.img.resize((sp.w * K, sp.h * K), Image.LANCZOS)
        ax, ay = sp.ax * K, sp.ay * K
        if ang:
            R = int(math.hypot(max(ax, im.width - ax), max(ay, im.height - ay))) + 4   # cabe girando em qualquer ângulo
            big = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); big.paste(im, (int(R - ax), int(R - ay)))
            cx, cy = R, R
            big = big.rotate(ang, Image.BICUBIC, center=(cx, cy)); bb = big.getbbox()
            if not bb: return
            im = big.crop(bb); ax, ay = cx - bb[0], cy - bb[1]
        X, Y = s.p(x, y); s.im.alpha_composite(im, (int(X - ax), int(Y - ay)))
    def bbox(s):
        bb = s.im.getbbox()
        return None if bb is None else (bb[0] / K - s.ax, bb[1] / K - s.ay, bb[2] / K - s.ax, bb[3] / K - s.ay)
    def rotulo(s, txt, gap=16, sz=22, acima=False, c=ROT, fn="alegi"):
        bb = s.bbox()
        if acima: s.text((bb[0] + bb[2]) / 2 if bb else 0, (bb[1] if bb else 0) - gap - sz * 0.45, txt, fn, sz, c)
        else: s.text((bb[0] + bb[2]) / 2 if bb else 0, (bb[3] if bb else 0) + gap + sz * 0.45, txt, fn, sz, c)
    def sprite(s, kind="obj", anim=None, ang=0.0):
        im = s.im; ax, ay = s.ax * K, s.ay * K
        if ang:
            im = im.rotate(ang, Image.BICUBIC, center=(ax, ay))
        bb = im.getbbox()
        if bb is None: return Sprite(Image.new("RGBA", (1, 1)), 0, 0, kind, anim)
        x0, y0 = (bb[0] // K) * K - K * 2, (bb[1] // K) * K - K * 2
        x1, y1 = -(-bb[2] // K) * K + K * 2, -(-bb[3] // K) * K + K * 2
        c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) // K, (y1 - y0) // K), Image.LANCZOS)
        return Sprite(c, (ax - x0) / K, (ay - y0) / K, kind, anim)

# ============================================================ textos
def rotulo(txt, sz=22, c=ROT, fn="alegi"):
    p = Pen(1000, 200); p.text(0, 0, txt, fn, sz, c); return p.sprite("texto", "surge")

def texto(txt, sz=34, c=TINTA, fn="alegi", linhas_gap=1.15):
    p = Pen(1100, 500); ls = txt.split("\n"); h = sz * linhas_gap
    for i, l in enumerate(ls): p.text(0, (i - (len(ls) - 1) / 2) * h, l, fn, sz, c)
    return p.sprite("texto", "surge")

def mao(txt, sz=58, c=VERM):
    """palavra-chave escrita à mão, em vermelho (o "símbolo" da referência)"""
    return texto(txt, sz, c, "mao")

def riscado(txt, sz=40, c=TINTA, novo=None):
    p = Pen(1000, 300); w = p.tw(txt, "alegi", sz); p.text(0, 0, txt, "alegi", sz, c)
    p.line([(-w / 2 - 6, 2), (w / 2 + 6, -4)], 4, VERM2)
    if novo: p.text(0, sz * 1.05, novo, "mao", sz * 0.9, VERM)
    return p.sprite("texto", "surge")

def numero(valor, unidade=None, sub=None, sz=72):
    """número grande em vermelho escuro + unidade + legenda vermelha (o "0,28 % das baixas de combate")"""
    p = Pen(800, 400); p.text(0, 0, valor, "aleg", sz, VERM)
    y = sz * 0.62
    if unidade: p.text(0, y + 6, unidade, "alegi", 26, VERM); y += 46
    if sub: p.text(0, y + 12, sub, "alegi", 26, VERM)
    return p.sprite("numero", "pop")

def etiqueta(txt, sz=30, ang=3.0, rot=None):
    """papel kraft levemente torto com texto (o "Memorial de Guerra da Austrália")"""
    ls = txt.split("\n"); p = Pen(900, 400)
    w = max(p.tw(l, "aleg", sz) for l in ls) + 44; h = len(ls) * sz * 1.25 + 30
    p.rect(-w / 2 + 3, -h / 2 + 4, w / 2 + 3, h / 2 + 4, (0, 0, 0, 30), None)
    p.rect(-w / 2, -h / 2, w / 2, h / 2, PAPELAO, PAPELAO2, 1)
    for i, l in enumerate(ls): p.text(0, (i - (len(ls) - 1) / 2) * sz * 1.25, l, "aleg", sz, (55, 42, 28))
    s = p.sprite("etiqueta", "gira", ang)
    return com_rotulo(s, rot) if rot else s

def com_rotulo(sp, txt, acima=None, gap=14, sz=22):
    """junta um rótulo em itálico embaixo (e/ou em cima) de um sprite pronto"""
    p = Pen(sp.w * 2 + 700, sp.h * 2 + 260, None, None)
    p.paste(sp, 0, 0)
    if txt: p.rotulo(txt, gap, sz)
    if acima: p.rotulo(acima, gap, sz, acima=True)
    out = p.sprite(sp.kind, sp.anim); return out

# ============================================================ boneco (palito)
def _chapeu(p, hx, hy, r, tipo, cor):
    if tipo == "capacete":
        c = cor or VERDE
        p.chord(hx, hy - r * 0.18, r * 1.1, r * 0.98, 180, 360, c)
        p.rect(hx - r * 1.2, hy - r * 0.26, hx + r * 1.2, hy - r * 0.1, tuple(v * 8 // 10 for v in c), None, r=3)
        p.arc(hx, hy - r * 0.18, r * 1.1, r * 0.98, 180, 360, 2, TINTA)
    elif tipo == "tatico":
        c = cor or (120, 108, 82)
        p.chord(hx, hy - r * 0.25, r * 1.06, r * 0.95, 180, 360, c)
        p.arc(hx, hy - r * 0.25, r * 1.06, r * 0.95, 180, 360, 2, TINTA)
        p.rect(hx - 11, hy - r * 1.18, hx + 11, hy - r * 0.92, (40, 40, 40), None, r=3)            # suporte do óculos
        for dx in (-9, 9): p.circ(hx + dx, hy - r * 0.86, 7, (30, 34, 30), TINTA, 1.5)         # óculos de visão noturna levantado
        p.rect(hx + r * 0.92, hy - r * 0.55, hx + r * 1.14, hy - r * 0.2, (60, 60, 60), None, r=2)  # trilho/lanterna
    elif tipo == "boina":
        c = cor or (120, 30, 40)
        pts = []
        for i in range(41):
            a = math.pi + math.pi * i / 40
            pts.append((hx + 6 + math.cos(a) * r * 1.16, hy - r * 0.42 + math.sin(a) * r * 0.62 - (i / 40) * r * 0.22))
        pts += [(hx + r * 1.12, hy - r * 0.42), (hx - r * 1.0, hy - r * 0.36)]
        p.poly(pts, c); p.line(pts + [pts[0]], 2, TINTA, cap=False)
        p.rect(hx - r * 1.02, hy - r * 0.48, hx + r * 0.96, hy - r * 0.32, tuple(v * 7 // 10 for v in c), None, r=4)
        p.circ(hx - r * 0.5, hy - r * 0.62, r * 0.17, (225, 200, 120), TINTA, 1.2)               # distintivo
    elif tipo == "balaclava":
        p.circ(hx, hy, r, (36, 36, 38), TINTA, 3)
        p.rect(hx - r * 0.72, hy - r * 0.34, hx + r * 0.72, hy + r * 0.12, PELE, None, r=10)
    elif tipo == "mergulho":
        p.circ(hx, hy, r, (30, 34, 40), TINTA, 3)                                                 # capuz de neoprene
        p.rect(hx - r * 0.8, hy - r * 0.42, hx + r * 0.8, hy + r * 0.2, (150, 200, 220), TINTA, 3, r=12)  # máscara
        p.line([(hx + r * 0.95, hy - r * 0.1), (hx + r * 1.25, hy - r * 0.9)], 6, (230, 190, 40))          # snorkel
    elif tipo == "cabelo":                                                                         # cabelo curto (mulher, anos 1940)
        c = cor or (90, 60, 40)
        p.chord(hx, hy - r * 0.1, r * 1.12, r * 1.05, 180, 360, c)
        p.rect(hx - r * 1.12, hy - r * 0.2, hx - r * 0.72, hy + r * 0.75, c, None, r=8)
        p.rect(hx + r * 0.72, hy - r * 0.2, hx + r * 1.12, hy + r * 0.75, c, None, r=8)
    elif tipo == "aviador":                                                                        # touca de couro de piloto com óculos
        c = cor or (110, 80, 50)
        p.chord(hx, hy - r * 0.05, r * 1.08, r * 1.02, 180, 360, c)
        p.rect(hx - r * 1.08, hy - r * 0.1, hx - r * 0.8, hy + r * 0.55, c, None, r=6)
        p.rect(hx + r * 0.8, hy - r * 0.1, hx + r * 1.08, hy + r * 0.55, c, None, r=6)
        for sx in (-1, 1): p.circ(hx + sx * r * 0.36, hy - r * 0.62, r * 0.24, (190, 220, 235), TINTA, 2)
    elif tipo == "fedora":                                                                         # chapéu de espião
        c = cor or (70, 64, 58)
        p.rect(hx - r * 1.25, hy - r * 0.62, hx + r * 1.25, hy - r * 0.48, c, TINTA, 2, r=4)
        p.poly([(hx - r * 0.78, hy - r * 0.6), (hx - r * 0.66, hy - r * 1.28), (hx, hy - r * 1.14), (hx + r * 0.66, hy - r * 1.28), (hx + r * 0.78, hy - r * 0.6)], c, TINTA, 2)
        p.rect(hx - r * 0.76, hy - r * 0.78, hx + r * 0.76, hy - r * 0.62, (30, 30, 30), None)
    elif tipo == "coco":                                                                           # chapéu-coco
        c = cor or (30, 30, 32)
        p.rect(hx - r * 1.15, hy - r * 0.62, hx + r * 1.15, hy - r * 0.5, c, TINTA, 2, r=4)
        p.chord(hx, hy - r * 0.58, r * 0.82, r * 0.78, 180, 360, c); p.arc(hx, hy - r * 0.58, r * 0.82, r * 0.78, 180, 360, 2, TINTA)
    elif tipo == "quepe":
        c = cor or (40, 50, 80)
        p.rect(hx - r * 0.95, hy - r * 1.2, hx + r * 0.95, hy - r * 0.52, c, TINTA, 2, r=6)
        p.rect(hx - r * 1.05, hy - r * 0.55, hx + r * 1.05, hy - r * 0.4, (25, 25, 25), None, r=3)
        p.circ(hx, hy - r * 0.86, 6, (225, 195, 90), None)

def _rosto(p, hx, hy, r, expr, olhos_y=None):
    ey = hy + (olhos_y if olhos_y is not None else -r * 0.08); ex = r * 0.34
    if expr == "morto":
        for sx in (-1, 1):
            p.line([(hx + sx * ex - 6, ey - 6), (hx + sx * ex + 6, ey + 6)], 2.4); p.line([(hx + sx * ex - 6, ey + 6), (hx + sx * ex + 6, ey - 6)], 2.4)
        p.line([(hx - 10, hy + r * 0.45), (hx + 10, hy + r * 0.45)], 2.4); return
    if expr == "orgulho":
        for sx in (-1, 1): p.arc(hx + sx * ex, ey + 3, 7, 5, 200, 340, 2.4)
    else:
        for sx in (-1, 1): p.dot(hx + sx * ex, ey, 3.6 if expr != "surpreso" else 4.4)
    by = ey - 11
    for sx in (-1, 1):
        if expr in ("serio", "orgulho", "feliz"): p.line([(hx + sx * (ex - 8), by), (hx + sx * (ex + 8), by)], 2.4)
        elif expr == "bravo": p.line([(hx + sx * (ex - 8), by + 4), (hx + sx * (ex + 9), by - 3)], 2.6)
        elif expr == "triste": p.line([(hx + sx * (ex - 8), by - 3), (hx + sx * (ex + 9), by + 3)], 2.4)
        elif expr == "surpreso": p.arc(hx + sx * ex, by - 2, 8, 5, 200, 340, 2.2)
    my = hy + r * 0.45
    if expr in ("feliz", "orgulho"): p.arc(hx, my - 8, 13, 9, 20, 160, 2.6)
    elif expr == "triste": p.arc(hx, my + 6, 12, 7, 200, 340, 2.4)
    elif expr == "surpreso": p.circ(hx, my, 6, None, TINTA, 2.2)
    elif expr == "bravo": p.line([(hx - 11, my + 2), (hx + 11, my - 1)], 2.6)
    else: p.line([(hx - 11, my), (hx + 11, my)], 2.6)

def _corpo(p, x, s, chapeu, cor, expr, pose, sign=None, segura=None, vira=1, olhar=0, fase=None):
    """fase != None: andando (pernas e braços alternam; o corpo sobe e desce um pouco)"""
    r = 46 * s; bob = 0.0 if fase is None else -4 * s * abs(math.sin(fase))
    hx, hy = x, -228 * s + bob
    neck, hip = -182 * s + bob, -96 * s + bob; sh = -158 * s + bob
    p.line([(x, neck), (x, hip)], 3 * s)
    if fase is None:
        p.line([(x, hip), (x - 28 * s, 0)], 3 * s); p.line([(x, hip), (x + 28 * s, 0)], 3 * s)
    else:
        sw = math.sin(fase)
        for k in (1, -1):
            fx = x + k * 30 * s * sw; fy = -max(0.0, k * math.cos(fase)) * 12 * s
            p.line([(x, hip), (x + k * 8 * s * sw, hip * 0.5 + fy * 0.3), (fx, fy)], 3 * s)
    hand_r = None
    if pose == "anda" and fase is not None:
        sw = math.sin(fase)
        p.line([(x, sh), (x - 26 * s * sw, -96 * s + bob)], 3 * s); p.line([(x, sh), (x + 26 * s * sw, -96 * s + bob)], 3 * s)
        pose = "_ok"
    if pose == "placa":
        p.line([(x, sh), (x - 34 * s, -92 * s)], 3 * s); hand_r = (x + 56 * vira * s, -136 * s)
        p.line([(x, sh), hand_r], 3 * s)
    elif pose == "aponta":
        p.line([(x, sh), (x - 34 * s, -92 * s)], 3 * s); hand_r = (x + 64 * vira * s, -176 * s)
        p.line([(x, sh), hand_r], 3 * s)
        p.line([hand_r, (hand_r[0] + 120 * vira * s, hand_r[1] - 92 * s)], 4 * s, (140, 96, 58))
    elif pose == "segura":
        hand_r = (x + 40 * vira * s, -122 * s)
        p.line([(x, sh), (x + 20 * vira * s, -128 * s), hand_r], 3 * s); p.line([(x, sh), (x - 8 * vira * s, -112 * s), hand_r], 3 * s)
    elif pose == "comemora":
        p.line([(x, sh), (x - 40 * s, -228 * s)], 3 * s); p.line([(x, sh), (x + 40 * s, -228 * s)], 3 * s)
    elif pose == "levanta":   # braços erguidos segurando algo acima da cabeça
        p.line([(x, sh), (x - 30 * s, -286 * s)], 3 * s); p.line([(x, sh), (x + 30 * s, -286 * s)], 3 * s)
    elif pose == "maos_quadril":
        for sx in (-1, 1): p.line([(x, sh), (x + sx * 36 * s, -128 * s), (x + sx * 10 * s, -100 * s)], 3 * s)
    elif pose == "continencia":
        p.line([(x, sh), (x - 34 * s, -92 * s)], 3 * s)
        p.line([(x, sh), (x + 40 * s, -196 * s), (x + 22 * s, -246 * s)], 3 * s)
    else:
        p.line([(x, sh), (x - 32 * s, -90 * s)], 3 * s); p.line([(x, sh), (x + 32 * s, -90 * s)], 3 * s)
    if hand_r: p.dot(*hand_r, 4 * s)
    for q in ((x - 34 * s, -92 * s), (x + 32 * s, -90 * s)):
        if pose in ("pe", "placa", "aponta", "continencia") and (pose == "pe" or q[0] < x): p.dot(*q, 4 * s)
    p.circ(hx, hy, r, PELE, TINTA, 3 * s)
    if chapeu in ("balaclava", "mergulho"): _chapeu(p, hx, hy, r, chapeu, cor)
    _rosto(p, hx + olhar * 6 * s, hy, r, expr)
    if chapeu and chapeu not in ("balaclava", "mergulho"): _chapeu(p, hx, hy, r, chapeu, cor)
    if sign and hand_r:
        tx, ty = hand_r[0] + 44 * vira * s, hand_r[1] - 70 * s
        p.line([hand_r, (tx, ty + 18 * s)], 4 * s, (140, 96, 58))
        w = p.tw(sign, "mao", 30 * s) + 30 * s; h = 60 * s
        cx = tx + vira * w * 0.42
        p.rect(cx - w / 2, ty - h / 2, cx + w / 2, ty + h / 2, PAPELAO, (120, 90, 50), 1.6)
        p.text(cx, ty - 2 * s, sign, "mao", 30 * s, (40, 34, 26))
    if segura is not None and hand_r:
        p.paste(segura, hand_r[0] - 6 * vira * s, hand_r[1] + 2 * s)
        # a mão por cima do objeto
        p.dot(hand_r[0], hand_r[1], 4.5 * s)

def boneco(chapeu=None, cor=None, expr="serio", pose="pe", placa=None, segura=None, rot=None, s=1.0, vira=1, olhar=0, anim="desliza"):
    """boneco de palito com cabeça grande. Âncora = entre os pés (ponha y no "chão" imaginário, ~680).
    chapeu: None|capacete|tatico|boina|balaclava|mergulho|quepe ; expr: serio|feliz|bravo|triste|surpreso|orgulho|morto
    pose: pe|placa (com texto em placa)|aponta (varinha)|segura (objeto Sprite)|comemora|maos_quadril|continencia"""
    if placa: pose = "placa"
    if segura is not None and pose == "pe": pose = "segura"
    p = Pen(900, 700, 450, 600)
    _corpo(p, 0, s, chapeu, cor, expr, pose, placa, segura, vira, olhar)
    if rot: p.rotulo(rot, 14)
    return p.sprite("boneco", anim)

def morto(rot=None, chapeu=None, cor=None):
    """boneco caído de costas no chão (olhos em X); âncora no chão"""
    p = Pen(600, 300, 300, 200); r = 40
    hx, hy = -120, -r
    p.line([(hx + r, -26), (40, -20)], 3)                                  # tronco
    p.line([(40, -20), (110, -6)], 3); p.line([(40, -20), (104, -40)], 3)  # pernas
    p.line([(-40, -24), (-14, -2)], 3); p.line([(-40, -24), (-6, -46)], 3)  # braços
    p.circ(hx, hy, r, PELE, TINTA, 3)
    for sx in (-1, 1):
        ex = hx + sx * 13; ey = hy - 6
        p.line([(ex - 5, ey - 5), (ex + 5, ey + 5)], 2.4); p.line([(ex - 5, ey + 5), (ex + 5, ey - 5)], 2.4)
    p.line([(hx - 9, hy + 18), (hx + 9, hy + 18)], 2.4)
    if chapeu: _chapeu(p, hx, hy, r, chapeu, cor)
    if rot: p.rotulo(rot, 12)
    return p.sprite("boneco", "cai")

def grupo(n=3, chapeu="capacete", cor=None, expr="serio", segura=None, rot=None, chao="areia", s=0.62, gap=62):
    """n soldados lado a lado sobre um pedaço de chão (areia/grama). Âncora no meio do chão."""
    p = Pen(1000, 600, 500, 400)
    W = (n - 1) * gap + 150 * s + 60
    if chao:
        c1, c2 = (AREIA, AREIA2) if chao == "areia" else ((120, 168, 90), (86, 128, 62))
        top = [(-W / 2 + i * W / 24, -6 + 5 * math.sin(i * 1.7)) for i in range(25)]
        bot = [(W / 2 - i * W / 24, 30 + 4 * math.sin(i * 2.3)) for i in range(25)]
        p.poly(top + bot, c1); p.line(top + bot + [top[0]], 1.6, c2, cap=False)
    for i in range(n):
        x = (i - (n - 1) / 2) * gap
        _corpo(p, x, s, chapeu, cor, expr, "segura" if segura is not None and i == n - 1 else "pe", None, None)
    if segura is not None:
        p.paste(segura, 0, -122 * s)
    if rot: p.rotulo(rot, 12)
    return p.sprite("grupo", "desliza")

# ============================================================ ícones desenhados
def calendario(ano, rot=None, acima=None, ang=-3.0):
    p = Pen(400, 400)
    w, h = 108, 112
    p.rect(-w / 2 + 3, -h / 2 + 4, w / 2 + 3, h / 2 + 4, (0, 0, 0, 25), None)
    p.rect(-w / 2, -h / 2, w / 2, h / 2, (252, 244, 230), TINTA, 2)
    p.rect(-w / 2, -h / 2, w / 2, -h / 2 + 26, (214, 50, 50), TINTA, 2)
    for i in range(5): xx = -w / 2 + 18 + i * (w - 36) / 4; p.line([(xx, -h / 2 - 12), (xx, -h / 2 + 8)], 2.4)
    p.text(0, 14, str(ano), "mao", 48 if len(str(ano)) <= 4 else 38, (30, 30, 30))
    s = p.sprite("icone", "gira", ang)
    return com_rotulo(s, rot, acima) if (rot or acima) else s

def relogio(txt=None, rot=None):
    """cronômetro"""
    p = Pen(400, 400); p.rect(-12, -86, 12, -70, (60, 60, 60), TINTA, 2, 3); p.line([(30, -64), (42, -76)], 5)
    p.circ(0, 0, 66, (250, 250, 250), TINTA, 4); p.circ(0, 0, 58, None, (150, 150, 150), 1.5)
    for i in range(12):
        a = i * math.pi / 6; p.line([(math.sin(a) * 50, -math.cos(a) * 50), (math.sin(a) * 57, -math.cos(a) * 57)], 2.2)
    p.chord(0, 0, 50, 50, 270, 270 + 102, (214, 60, 60, 150))
    p.line([(0, 0), (0, -46)], 3); p.line([(0, 0), (math.sin(1.78) * 40, -math.cos(1.78) * 40)], 3, VERM2); p.dot(0, 0, 5)
    if txt: p.text(0, 104, txt, "mao", 40, VERM)
    s = p.sprite("icone", "gira")
    return com_rotulo(s, rot) if rot else s

def sino(rot=None):
    p = Pen(400, 400)
    p.line([(0, -92), (0, -70)], 4); p.circ(0, -98, 9, None, TINTA, 3)
    pts = [(-16, -70), (16, -70), (30, -40), (36, 10), (56, 30), (-56, 30), (-36, 10), (-30, -40)]
    p.poly(pts, (214, 170, 70), TINTA, 3)
    p.line([(-24, -30), (-28, 8)], 5, (245, 215, 130)); p.circ(0, 40, 11, (150, 110, 40), TINTA, 2.5)
    p.line([(-56, 30), (56, 30)], 4)
    s = p.sprite("icone", "gira")
    return com_rotulo(s, rot) if rot else s

def tridente(s_=1.0):
    p = Pen(400, 400); g = (212, 168, 62); g2 = (150, 112, 30)
    p.line([(0, 90 * s_), (0, -50 * s_)], 9 * s_, g2); p.line([(0, 90 * s_), (0, -50 * s_)], 5 * s_, g)
    p.line([(-34 * s_, -30 * s_), (-34 * s_, -6 * s_), (34 * s_, -6 * s_), (34 * s_, -30 * s_)], 7 * s_, g2, cap=False)
    for x in (-34, 0, 34):
        x *= s_; top = -80 * s_ if x == 0 else -62 * s_
        p.line([(x, -6 * s_), (x, top + 14 * s_)], 6 * s_, g2)
        p.poly([(x - 10 * s_, top + 16 * s_), (x + 10 * s_, top + 16 * s_), (x, top)], g, g2, 2)
    return p.sprite("icone", "cai")

def boina_icone(cor=(214, 190, 140), badge=(60, 90, 150)):
    """boina vista de frente, com distintivo (ícone de cabeçalho)"""
    p = Pen(500, 300)
    pts = []
    for i in range(61):
        a = math.pi + math.pi * i / 60
        pts.append((14 + math.cos(a) * 118, -6 + math.sin(a) * 56 - (i / 60) * 18))
    pts += [(122, 0), (110, 22), (-100, 24), (-106, 0)]
    p.poly(pts, cor, tuple(v * 7 // 10 for v in cor), 2)
    p.rect(-108, 4, 112, 26, tuple(v * 7 // 10 for v in cor), None, r=8)
    p.ell(-78, -46, -30, -2, badge, (40, 40, 40), 2)
    p.poly([(-54, -40), (-48, -24), (-54, -8), (-60, -24)], (235, 235, 235))
    return p.sprite("icone", "cai")

def bandeira(pais, rot=None, w=150, h=96):
    """bandeira tremulando de leve (uk / eua / brasil / ira / paquistao / alemanha)"""
    p = Pen(500, 400)
    im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    W2, H2 = im.size
    if pais == "uk":
        d.rectangle([0, 0, W2, H2], fill=(20, 40, 110))
        for wl, c in ((H2 * 0.2, (255, 255, 255)), (H2 * 0.08, (200, 30, 40))):
            d.line([(0, 0), (W2, H2)], fill=c, width=int(wl)); d.line([(0, H2), (W2, 0)], fill=c, width=int(wl))
        d.rectangle([W2 * 0.42, 0, W2 * 0.58, H2], fill=(255, 255, 255)); d.rectangle([0, H2 * 0.36, W2, H2 * 0.64], fill=(255, 255, 255))
        d.rectangle([W2 * 0.45, 0, W2 * 0.55, H2], fill=(200, 30, 40)); d.rectangle([0, H2 * 0.41, W2, H2 * 0.59], fill=(200, 30, 40))
    elif pais == "eua":
        for i in range(13): d.rectangle([0, i * H2 / 13, W2, (i + 1) * H2 / 13], fill=(190, 30, 45) if i % 2 == 0 else (255, 255, 255))
        d.rectangle([0, 0, W2 * 0.42, H2 * 7 / 13], fill=(30, 45, 110))
        for i in range(5):
            for j in range(6): d.ellipse([W2 * 0.035 + j * W2 * 0.065 - 3, H2 * 0.05 + i * H2 * 0.1 - 3, W2 * 0.035 + j * W2 * 0.065 + 3, H2 * 0.05 + i * H2 * 0.1 + 3], fill=(255, 255, 255))
    elif pais == "brasil":
        d.rectangle([0, 0, W2, H2], fill=(0, 150, 60)); d.polygon([(W2 * 0.08, H2 / 2), (W2 / 2, H2 * 0.08), (W2 * 0.92, H2 / 2), (W2 / 2, H2 * 0.92)], fill=(250, 210, 0))
        d.ellipse([W2 / 2 - H2 * 0.25, H2 * 0.25, W2 / 2 + H2 * 0.25, H2 * 0.75], fill=(30, 50, 130))
    elif pais == "ira":
        for i, c in enumerate(((35, 160, 70), (255, 255, 255), (210, 30, 40))): d.rectangle([0, i * H2 / 3, W2, (i + 1) * H2 / 3], fill=c)
    elif pais == "paquistao":
        d.rectangle([0, 0, W2, H2], fill=(20, 100, 50)); d.rectangle([0, 0, W2 * 0.25, H2], fill=(255, 255, 255))
        d.ellipse([W2 * 0.42, H2 * 0.2, W2 * 0.78, H2 * 0.8], fill=(255, 255, 255)); d.ellipse([W2 * 0.48, H2 * 0.16, W2 * 0.82, H2 * 0.72], fill=(20, 100, 50))
    elif pais == "israel":
        d.rectangle([0, 0, W2, H2], fill=(255, 255, 255))
        for y0 in (0.1, 0.76): d.rectangle([0, H2 * y0, W2, H2 * (y0 + 0.14)], fill=(20, 60, 170))
        cx, cy, r = W2 / 2, H2 / 2, H2 * 0.17
        for a0 in (-math.pi / 2, math.pi / 2):
            d.polygon([(cx + r * math.cos(a0 + i * 2 * math.pi / 3), cy + r * math.sin(a0 + i * 2 * math.pi / 3)) for i in range(3)], outline=(20, 60, 170), width=int(3 * K))
    elif pais == "uganda":
        for i, c in enumerate(((20, 20, 20), (250, 210, 0), (210, 30, 30)) * 2): d.rectangle([0, i * H2 / 6, W2, (i + 1) * H2 / 6], fill=c)
        d.ellipse([W2 / 2 - H2 * 0.2, H2 * 0.3, W2 / 2 + H2 * 0.2, H2 * 0.7], fill=(255, 255, 255))
    elif pais == "espanha":
        for y0, y1, c in ((0, 0.25, (190, 30, 40)), (0.25, 0.75, (250, 200, 30)), (0.75, 1.0, (190, 30, 40))): d.rectangle([0, H2 * y0, W2, H2 * y1], fill=c)
    elif pais == "russia":
        for i, c in enumerate(((255, 255, 255), (30, 60, 170), (210, 30, 30))): d.rectangle([0, i * H2 / 3, W2, (i + 1) * H2 / 3], fill=c)
    elif pais == "afeganistao":
        for i, c in enumerate(((20, 20, 20), (200, 30, 30), (30, 130, 60))): d.rectangle([i * W2 / 3, 0, (i + 1) * W2 / 3, H2], fill=c)
    elif pais == "franca":
        for i, c in enumerate(((30, 50, 140), (255, 255, 255), (210, 30, 40))): d.rectangle([i * W2 / 3, 0, (i + 1) * W2 / 3, H2], fill=c)
    elif pais == "urss":
        d.rectangle([0, 0, W2, H2], fill=(200, 30, 30))
        cx, cy, r = W2 * 0.16, H2 * 0.2, H2 * 0.09
        d.polygon([(cx + r * math.cos(-math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else 0.45), cy + r * math.sin(-math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else 0.45)) for i in range(10)], fill=(250, 210, 0))
        d.arc([W2 * 0.08, H2 * 0.3, W2 * 0.24, H2 * 0.62], 200, 60, fill=(250, 210, 0), width=int(4 * K))
    elif pais == "alemanha":
        for i, c in enumerate(((20, 20, 20), (210, 30, 30), (250, 200, 0))): d.rectangle([0, i * H2 / 3, W2, (i + 1) * H2 / 3], fill=c)
    # ondulação
    a = np.array(im); out = np.zeros_like(a)
    for x in range(W2):
        dy = int(5 * K * math.sin(x / W2 * math.pi * 2)); out[:, x] = np.roll(a[:, x], dy, axis=0)
        if dy > 0: out[:dy, x] = 0
        elif dy < 0: out[dy:, x] = 0
    sh = (np.sin(np.arange(W2) / W2 * math.pi * 2 + 0.6) * 22).astype(np.int16)
    out[..., :3] = np.clip(out[..., :3].astype(np.int16) + sh[None, :, None], 0, 255)
    fl = Image.fromarray(out)
    p.line([(-w / 2 - 4, -h / 2 - 10), (-w / 2 - 4, h / 2 + 50)], 4, (110, 90, 70))
    X, Y = p.p(-w / 2, -h / 2); p.im.alpha_composite(fl, (int(X), int(Y)))
    if rot: p.rotulo(rot, 12)
    return p.sprite("icone", "cai")

def livro(titulo="", cor=(130, 40, 40), rot=None):
    p = Pen(400, 400)
    p.rect(-58, -76, 62, 80, (240, 236, 224), TINTA, 2, 4); p.rect(-64, -80, 56, 76, cor, TINTA, 2.5, 4)
    p.rect(-64, -80, -50, 76, tuple(v * 7 // 10 for v in cor), None)
    if titulo: p.text(4, -20, titulo, "alegb", 18, (240, 220, 160))
    s = p.sprite("icone", "gira", -4)
    return com_rotulo(s, rot) if rot else s

def check(ok=True):
    p = Pen(200, 200)
    if ok: p.line([(-30, 0), (-8, 24), (34, -30)], 11, (60, 150, 70))
    else: p.line([(-28, -28), (28, 28)], 11, (210, 45, 45)); p.line([(-28, 28), (28, -28)], 11, (210, 45, 45))
    return p.sprite("icone", "pop")

def proibido(sp=None, r=70):
    p = Pen(500, 500)
    if sp is not None:   # o símbolo fica CENTRADO no desenho (não na âncora, que pode ser o pé)
        p.paste(sp, -(sp.w / 2 - sp.ax), -(sp.h / 2 - sp.ay))
        r = max(r, min(150, 0.62 * max(sp.w, sp.h)))
    p.circ(0, 0, r, None, (210, 45, 45), 10); p.line([(-r * 0.7, -r * 0.7), (r * 0.7, r * 0.7)], 10, (210, 45, 45))
    return p.sprite("icone", "pop")

def lua(rot=None):
    p = Pen(300, 300); p.circ(0, 0, 44, (250, 226, 130), (190, 150, 60), 2); p.circ(20, -12, 40, PAPEL, None)
    for x, y in ((48, -40), (60, 20), (-50, -48)): p.text(x, y, "✦", "aleg", 22, (200, 170, 70)) if False else p.dot(x, y, 3, (200, 170, 70))
    s = p.sprite("icone", "cai")
    return com_rotulo(s, rot) if rot else s

def vento(rot=None):
    """nuvem com rajadas (tempestade de vento)"""
    p = Pen(400, 300)
    for cx, cy, r in ((-40, 0, 34), (0, -20, 42), (44, -2, 32), (8, 12, 30)): p.circ(cx, cy, r, (160, 166, 176), None)
    p.rect(-74, 0, 76, 34, (160, 166, 176), None, 16)
    for i, y in enumerate((52, 70, 88)):
        x0 = -70 + i * 16; p.line([(x0, y), (x0 + 90, y)], 3, (110, 120, 136)); p.arc(x0 + 96, y - 8, 8, 8, 270, 450, 3, (110, 120, 136))
    s = p.sprite("icone", "cai")
    return com_rotulo(s, rot) if rot else s

def predio(rot=None, bandeira_cor=((35, 160, 70), (255, 255, 255), (210, 30, 40))):
    """sobrado de embaixada (fachada clara, janelas, bandeira)"""
    p = Pen(500, 500)
    p.rect(-110, -150, 110, 90, (236, 230, 214), TINTA, 2.5)
    p.rect(-118, -160, 118, -146, (200, 194, 180), TINTA, 2)
    for r_ in range(4):
        for c in range(4):
            x = -84 + c * 56; y = -128 + r_ * 50
            p.rect(x - 14, y, x + 14, y + 32, (120, 140, 160), TINTA, 1.6)
    p.rect(-18, 46, 18, 90, (90, 60, 40), TINTA, 2)
    p.line([(80, -160), (80, -232)], 3, (90, 90, 90))
    for i, c in enumerate(bandeira_cor): p.rect(80, -232 + i * 12, 130, -220 + i * 12, c, None)
    s = p.sprite("icone", "cai")
    return com_rotulo(s, rot) if rot else s

def paraquedista(cor=(214, 160, 90), rot=None, expr="serio", s=0.45):
    """paraquedista PENDURADO embaixo do velame: o velame fica bem acima da cabeça e as linhas descem até as mãos.
    Âncora = pés da pessoa."""
    p = Pen(420, 620, 210, 560)
    hy = -286 * s                       # altura das mãos (braços erguidos)
    cy = hy - 120 * s / 0.45            # borda do velame, bem acima da cabeça
    rx, ry = 120 * s / 0.45, 74 * s / 0.45
    for k in range(7):
        x = -rx + k * rx / 3
        p.line([(x, cy), (-30 * s if x < 0 else 30 * s, hy)], 1.3, (90, 90, 90), cap=False)
    p.chord(0, cy, rx, ry, 180, 360, cor); p.arc(0, cy, rx, ry, 180, 360, 2.5)
    for k in (-1, 1): p.arc(0, cy, rx * 0.45, ry, 180, 360, 1.4, tuple(v * 8 // 10 for v in cor))
    p.line([(-rx, cy), (rx, cy)], 2.5)
    _corpo(p, 0, s, "capacete", None, expr, "levanta")
    sp = p.sprite("icone", "cai")
    return com_rotulo(sp, rot) if rot else sp

def aviao(fogo=False, rot=None, s=1.0):
    """avião de hélice da 2ª Guerra, de perfil (alvo no chão)"""
    p = Pen(500, 300); c = (120, 126, 112); c2 = (84, 90, 78)
    p.poly([(-130 * s, -6 * s), (-120 * s, -38 * s), (-104 * s, -40 * s), (-96 * s, -10 * s), (80 * s, -14 * s), (118 * s, -6 * s), (120 * s, 8 * s), (70 * s, 14 * s), (-120 * s, 6 * s)], c, TINTA, 2)
    p.poly([(-20 * s, 0), (40 * s, 0), (20 * s, 14 * s), (-30 * s, 14 * s)], c2)
    p.rect(54 * s, -26 * s, 86 * s, -12 * s, (170, 200, 220), TINTA, 1.5, 4)
    p.line([(124 * s, -26 * s), (124 * s, 24 * s)], 3)
    p.line([(10 * s, 12 * s), (2 * s, 40 * s)], 3); p.circ(2 * s, 44 * s, 7 * s, (40, 40, 40), None)
    p.circ(-116 * s, 12 * s, 5 * s, (40, 40, 40), None)
    if fogo:
        rnd = random.Random(3)
        for i in range(14):
            x = rnd.uniform(-60, 60) * s; y = rnd.uniform(-60, -10) * s; r = rnd.uniform(10, 22) * s
            p.circ(x, y, r, (235, 120 + rnd.randint(0, 80), 40, 220), None)
        for i in range(8): p.circ(rnd.uniform(-50, 50) * s, rnd.uniform(-130, -70) * s, rnd.uniform(16, 28) * s, (70, 70, 70, 160), None)
    sp = p.sprite("objeto", "cai")
    return com_rotulo(sp, rot) if rot else sp

def bote(rot=None, n=0):
    """bote de borracha preto, de perfil"""
    p = Pen(600, 300)
    p.rect(-150, -24, 150, 20, (44, 46, 50), TINTA, 2, 22); p.rect(-140, -10, 138, 6, (70, 72, 78), None, r=8)
    p.poly([(150, -24), (180, -40), (186, -26), (150, 20)], (44, 46, 50), TINTA, 2)
    p.rect(-168, -40, -148, 10, (60, 60, 60), TINTA, 2, 4)
    for i in range(n): _corpo(p, -80 + i * 60, 0.32, "capacete", (50, 56, 60), "serio", "pe")
    s = p.sprite("objeto", "desliza")
    return com_rotulo(s, rot) if rot else s

def chamada(dx, dy, txt=None, sz=22, cor=TINTA):
    """linha fina de legenda: sai do texto (âncora) e vai até o ponto (dx, dy) relativo. Entra 'desenhando'."""
    p = Pen(1200, 800)
    p.line([(0, 0), (dx, dy)], 1.6, cor); p.dot(dx, dy, 3, cor)
    if txt:
        w = p.tw(txt, "alegi", sz)
        p.text(-math.copysign(w / 2 + 8, dx) if abs(dx) > abs(dy) else 0, 0 if abs(dx) > abs(dy) else -math.copysign(16, dy), txt, "alegi", sz, ROT)
    s = p.sprite("linha", "desenha"); s.dir = (dx, dy); return s

def seta(dx, dy, cor=VERM2, w=5, curva=0.0):
    p = Pen(1200, 800)
    n = 20; pts = []
    for i in range(n + 1):
        t = i / n; x, y = dx * t, dy * t
        nx, ny = -dy, dx; L = math.hypot(dx, dy) or 1
        b = curva * 4 * t * (1 - t); pts.append((x + nx / L * b, y + ny / L * b))
    p.line(pts[:-2], w, cor)
    ex, ey = pts[-1]; px, py = pts[-4]; a = math.atan2(ey - py, ex - px); hl = 22
    p.poly([(ex, ey), (ex - hl * math.cos(a - 0.45), ey - hl * math.sin(a - 0.45)), (ex - hl * math.cos(a + 0.45), ey - hl * math.sin(a + 0.45))], cor)
    s = p.sprite("linha", "desenha"); s.dir = (dx, dy); return s

def colchete(w=230, cor=VERM2):
    p = Pen(600, 100); p.line([(-w / 2, -8), (-w / 2, 0), (w / 2, 0), (w / 2, -8)], 2, cor, cap=False); p.line([(0, 0), (0, 8)], 2, cor, cap=False)
    s = p.sprite("linha", "desenha"); s.dir = (1, 0); return s

def divisor(h=360):
    p = Pen(100, h + 40); p.line([(0, -h / 2), (0, h / 2)], 2, (120, 120, 120))
    s = p.sprite("linha", "desenha"); s.dir = (0, 1); return s

# ============================================================ objetos e "fotos" a partir das ilustrações do canal
def _tela_rgba():
    from kit import W, H, S
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im, "RGBA")

def objeto(fn, largura=260, rot=None, anim="cai", acima=None, ang=0.0):
    """recorta qualquer desenho da biblioteca do canal (fuzis, helis, navios, jipe...) como "foto recortada".
    fn(d) desenha no canvas 2x do kit em coordenadas de tela (use x=640, y=360)."""
    from kit import S
    NOW[0] = 0.0
    im, d = _tela_rgba(); fn(d)
    bb = im.getbbox(); im = im.crop(bb)
    k = largura / (im.width / S) if largura else 1.0
    w1, h1 = max(1, int(im.width / S * k)), max(1, int(im.height / S * k))
    sm = im.resize((w1, h1), Image.LANCZOS)
    if ang: sm = sm.rotate(ang, Image.BICUBIC, expand=True)
    sp = Sprite(sm, sm.width / 2, sm.height / 2, "objeto", anim)
    return com_rotulo(sp, rot, acima) if (rot or acima) else sp

def foto(fn, rot=None, w=250, h=150, bg="campo", acima=None, sepia=False, recorte=None):
    """'foto' antiga em preto e branco com moldura fina: fn(im, d) desenha a cena inteira no canvas 2x do kit
    (fundo BGS[bg] já pintado). recorte = (x0, y0, x1, y1) em coordenadas de tela, para enquadrar."""
    from kit import S
    NOW[0] = 0.0
    im = BGS[bg]().convert("RGB") if bg else Image.new("RGB", (1280 * S, 720 * S), (200, 200, 200))
    d = ImageDraw.Draw(im, "RGBA"); fn(im, d)
    if recorte: im = im.crop(tuple(int(v * S) for v in recorte))
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(1.15)
    # recorta proporção w:h no centro
    r = w / h; W0, H0 = g.size
    if W0 / H0 > r: nw = int(H0 * r); g = g.crop(((W0 - nw) // 2, 0, (W0 - nw) // 2 + nw, H0))
    else: nh = int(W0 / r); g = g.crop((0, (H0 - nh) // 2, W0, (H0 - nh) // 2 + nh))
    g = g.resize((w, h), Image.LANCZOS)
    a = np.asarray(g).astype(np.float32)
    rng = np.random.default_rng(abs(hash((rot, w, h))) % 2 ** 31)
    a += rng.normal(0, 7, a.shape)
    yy, xx = np.mgrid[0:h, 0:w]; v = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    a *= 1 - 0.22 * np.clip(v - 0.3, 0, 1)
    g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    rgb = Image.merge("RGB", (g, g.point(lambda v: v * 0.96), g.point(lambda v: v * 0.88))) if sepia else g.convert("RGB")
    fr = Image.new("RGBA", (w + 4, h + 4), (20, 20, 20, 255)); fr.paste(rgb, (2, 2))
    sp = Sprite(fr, fr.width / 2, fr.height / 2, "foto", "cai")
    return com_rotulo(sp, rot, acima) if (rot or acima) else sp

# ============================================================ cabeçalho / chamada de inscrição / cartão final
def cabecalho(titulo):
    p = Pen(1280, 120, 640, 40); p.text(0, 0, titulo, "alegi", 40, TINTA)
    return p.sprite("titulo", "surge")

def apelido(txt):
    p = Pen(1000, 120); p.text(0, 0, f"‘{txt}’", "alegi", 24, ROT)
    return p.sprite("texto", "surge")

_logo = {}
def _logo_redondo(sz):
    if sz not in _logo:
        im = Image.open(os.path.join(ASSETS, "logo.png")).convert("RGBA").resize((sz, sz), Image.LANCZOS)
        m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).ellipse([0, 0, sz - 1, sz - 1], fill=255); im.putalpha(m)
        _logo[sz] = im
    return _logo[sz]

def _cursor(d, x, y, apertado=False):
    s = 0.85 if apertado else 1.0
    pts = [(0, 0), (0, 26), (7, 20), (12, 31), (17, 29), (12, 18), (21, 18)]
    d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=(255, 255, 255), outline=(20, 20, 20))

def pilula(fr, t, canal="Explicação Militar", x=None, y=640):
    """botão de inscrição do canal (entra, o cursor clica, vira 'Inscrito', sai). t = segundos desde o início."""
    dur = 4.6
    if t < 0 or t > dur: return
    p = min(1, t / 0.3) * min(1, (dur - t) / 0.3); d = ImageDraw.Draw(fr, "RGBA")
    f1 = font("mon8", 17); f2 = font("mon8", 14)
    w = 86 + f1.getlength(canal) + 16 + 150 + 20; x = (1280 - w) / 2 if x is None else x
    yy = y + (1 - p) * 30; A = int(255 * p)
    d.rounded_rectangle([x, yy, x + w, yy + 60], 30, fill=(255, 255, 255, A), outline=(210, 210, 210, A), width=1)
    if p > 0.6: lg = _logo_redondo(46); fr.paste(lg, (int(x + 8), int(yy + 7)), lg)
    d.text((x + 64, yy + 30), canal, font=f1, fill=(20, 20, 20, A), anchor="lm")
    bx = x + 64 + f1.getlength(canal) + 16
    clic = t > 2.1
    d.rounded_rectangle([bx, yy + 11, bx + 150, yy + 49], 19, fill=((225, 225, 225, A) if clic else (204, 0, 0, A)))
    d.text((bx + 75, yy + 30), "Inscrito" if clic else "Inscrever-se", font=f2, fill=((60, 60, 60, A) if clic else (255, 255, 255, A)), anchor="mm")
    if 0.6 < t < dur - 0.3:
        u = min(1, (t - 0.6) / 1.2); u = u * u * (3 - 2 * u)
        cx = bx + 210 + (75 - 210) * u; cy = yy + 110 + (30 - 110) * u
        _cursor(d, cx, cy, 1.95 < t < 2.25)

def cartao_final(t, canal="Explicação Militar"):
    """tela final: INSCREVA-SE escrito à mão + soldado de capacete apontando + botão com clique"""
    fr = Image.new("RGB", (1280, 720), PAPEL); d = ImageDraw.Draw(fr, "RGBA")
    d.text((640, 150), "INSCREVA-SE", font=font("mao", 96), fill=(30, 30, 30), anchor="mm")
    sp = _cartao_cache.get("b")
    if sp is None: sp = _cartao_cache["b"] = boneco("capacete", None, "feliz", "aponta", s=1.15)
    k = min(1, t / 0.4); k = 1 - (1 - k) ** 3
    fr.paste(sp.img, (int(330 - sp.ax - (1 - k) * 120), int(680 - sp.ay)), sp.img)
    pilula(fr, min(t, 2.6), canal, x=560, y=430)
    return fr
_cartao_cache = {}
