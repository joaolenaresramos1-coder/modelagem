"""Desenhos e ações do vídeo "As maiores farsas da guerra" (quadro branco dinâmico)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import quadro as Q
from quadro import Pen, Sprite, TINTA, VERM, VERM2, ROT, PELE, com_rotulo
from quadro_acao import Dyn, ease, ease_io

OD = (96, 110, 70); OD2 = (70, 82, 50); CINZA = (140, 146, 150); AGUA = (120, 160, 200, 210); AGUA2 = (60, 100, 150)

def _r(sp, rot): return com_rotulo(sp, rot) if rot else sp

# ------------------------------------------------------------------ tanque (Sherman simplificado)
def _tanque(p, k=1.0, cor=OD, infla=1.0, x=0.0):
    """tanque de perfil, pés (esteira) em y=0. infla < 1 achata de cima para baixo (tanque de borracha murcho)"""
    h = infla; c2 = tuple(v * 8 // 10 for v in cor)
    def Y(y): return y * h
    # esteira
    p.rect(x - 150 * k, Y(-46 * k), x + 150 * k, 0, (60, 60, 58), TINTA, 2, 22 * k * max(h, 0.3))
    for i in range(6): p.circ(x - 112 * k + i * 45 * k, Y(-22 * k), 16 * k * max(h, 0.25), (110, 110, 104), TINTA, 1.6)
    # casco
    p.poly([(x - 160 * k, Y(-46 * k)), (x - 150 * k, Y(-92 * k)), (x + 90 * k, Y(-92 * k)), (x + 162 * k, Y(-50 * k)), (x + 150 * k, Y(-46 * k))], cor, TINTA, 2)
    # torre e canhão
    p.poly([(x - 70 * k, Y(-92 * k)), (x - 58 * k, Y(-140 * k)), (x + 46 * k, Y(-142 * k)), (x + 64 * k, Y(-92 * k))], c2, TINTA, 2)
    p.rect(x + 56 * k, Y(-124 * k), x + 170 * k, Y(-114 * k), c2, TINTA, 1.6)
    p.circ(x - 30 * k, Y(-116 * k), 7 * k * max(h, 0.3), (240, 240, 240), TINTA, 1.4)   # estrela branca simplificada

def tanque(rot=None, k=1.0, cor=OD):
    p = Pen(420 * k + 60, 220 * k + 40, (420 * k + 60) / 2, 180 * k + 20); _tanque(p, k, cor)
    return _r(p.sprite("objeto", "desliza"), rot)

def infla_tanque(k=1.0, dur=1.8, rot=None):
    """tanque de borracha enchendo: começa murcho no chão, enche com tremidinha, com a mangueira e lufadas de ar"""
    def fn(tl, m):
        u = min(1.0, tl / dur); h = 0.12 + 0.88 * ease(u)
        if u >= 1.0: h = 1.0 + 0.04 * math.sin((tl - dur) * 14) * max(0, 1 - (tl - dur) / 0.6)
        p = Pen(520 * k + 60, 260 * k + 80, (420 * k + 60) / 2, 200 * k + 20)
        _tanque(p, k, OD, h)
        # mangueira do compressor e lufadas
        if u < 1.0:
            p.line([(-150 * k, -10), (-200 * k, 10), (-232 * k, 0)], 3, (40, 40, 40))
            p.rect(-262 * k, -36, -222 * k, 4, (170, 60, 50), TINTA, 1.6, 6)
            for i in range(3):
                f = (tl * 2.4 + i / 3) % 1.0
                p.circ(-150 * k + f * 80 * k, -40 * h * k - f * 60, 6 + f * 10, (200, 210, 230, int(200 * (1 - f))), None)
        if rot and u >= 1.0: p.text(0, 32, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    return Dyn(fn, dur + 0.7, "objeto", [(0.0, "vento", 0.6), (dur, "pop", 0.4)])

def levantam_tanque(n=4, t_lev=0.9, s=0.5, gap=82, rot=None):
    """quatro soldados agacham e levantam o tanque de borracha acima da cabeça (ele é leve: ~40 kg)"""
    import atores as AT
    atores = [AT.ator("capacete", None, "feliz", [("agacha", 0.0 + i * 0.05), ("levanta", t_lev + i * 0.04)], s=s, seed=i + 7, chao=False) for i in range(n)]
    def fn(tl, m):
        p = Pen(n * gap + 520, 560, (n * gap + 520) / 2, 470)
        p.line([(-(n - 1) * gap / 2 - 150, 2), ((n - 1) * gap / 2 + 150, 2)], 2, (130, 130, 130), cap=False)
        u = ease_io((tl - t_lev) / 0.45)
        # o tanque: no chão (atrás) e depois erguido acima das mãos
        y_mao_baixo, y_mao_alto = -150 * s, -300 * s
        y_t = y_mao_baixo + (y_mao_alto - y_mao_baixo) * u
        p_t = Pen(520, 260, 260, 210); _tanque(p_t, 0.78, OD); sp_t = p_t.sprite("objeto")
        if tl < t_lev:
            p.paste(sp_t, 0, -150 * s * 0.0 - 4)
            for i, a in enumerate(atores):
                sp, _, _ = a(tl, m); p.paste(sp, (i - (n - 1) / 2) * gap, 0)
        else:
            for i, a in enumerate(atores):
                sp, _, _ = a(tl, m); p.paste(sp, (i - (n - 1) / 2) * gap, 0)
            p.paste(sp_t, 0, y_t + 2)
        if rot: p.text(0, 32, rot, "alegi", 22, ROT)
        return p.sprite("grupo"), 0, 0
    d = Dyn(fn, None, "grupo", [(t_lev, "whoosh", 0.4)], ref_t=t_lev + 1.5, pos_marco=1.0)
    d.acao_fim = t_lev + 0.6; d.parado = False
    return d

def ciclistas(dist=520, dur=1.8, rot=None):
    """dois franceses de bicicleta passando (a roda gira, as pernas pedalam) e freando de susto"""
    import atores as AT
    def fn(tl, m):
        u = min(1.0, tl / dur); x = -dist * (1 - ease(u)); fi = (dist + x) / 22.0
        p = Pen(dist + 700, 420, dist + 350, 330)
        p.line([(-dist - 300, 2), (300, 2)], 2, (130, 130, 130), cap=False)
        for j, dx in enumerate((-150, 30)):
            cx = x + dx
            for wx in (-46, 46):
                p.circ(cx + wx, -30, 30, None, TINTA, 2.4)
                a = fi + j; p.line([(cx + wx + 28 * math.cos(a), -30 + 28 * math.sin(a)), (cx + wx - 28 * math.cos(a), -30 - 28 * math.sin(a))], 1.2, (120, 120, 120))
            p.line([(cx - 46, -30), (cx - 6, -30), (cx + 18, -70), (cx - 20, -70), (cx - 46, -30)], 2.6, (150, 40, 40))
            p.line([(cx - 6, -30), (cx + 46, -30)], 2.6, (150, 40, 40)); p.line([(cx + 18, -70), (cx + 30, -86)], 2.4)
            ps = dict(AT.BASE); ps["by"] = -60; pedal = fi * 1.4
            ps["pe"] = (-30 + 16 * math.cos(pedal), -6 + 16 * math.sin(pedal)); ps["pd"] = (-30 - 16 * math.cos(pedal), -6 - 16 * math.sin(pedal))
            ps["me"] = (40, 30); ps["md"] = (50, 30); ps["inc"] = 10
            q = Pen(400, 400, 200, 330)
            AT.desenha(q, 0, 0.45, "boina", (40, 40, 60), "surpreso" if u > 0.9 else "serio", ps, 1)
            p.paste(q.sprite("boneco"), cx - 10, -30)
        if rot and u >= 1: p.text(-60, 34, rot, "alegi", 22, ROT)
        return p.sprite("grupo"), 0, 0
    d = Dyn(fn, dur + 0.3, "grupo", [(0.0, "passos", 0.3)])
    d.acao_fim = dur + 0.3; d.parado = False
    return d

# ------------------------------------------------------------------ som e rádio
def ondas(n=3, r0=30, r1=160, ang=(-40, 40), cor=VERM2, periodo=1.0, txt=None):
    """ondas de som/rádio saindo de um ponto (arcos que crescem e somem), em loop"""
    def fn(tl, m):
        p = Pen(2 * r1 + 80, 2 * r1 + 80)
        for i in range(n):
            f = ((tl / periodo) + i / n) % 1.0; r = r0 + (r1 - r0) * f; a = int(255 * (1 - f))
            p.arc(0, 0, r, r * 0.9, ang[0], ang[1], 3, cor + (a,) if len(cor) == 3 else cor)
        if txt: p.text(r1 * 0.5, -r1 * 0.55, txt, "mao", 30, VERM)
        return p.sprite("linha"), 0, 0
    d = Dyn(fn, None, "linha", [], ref_t=0.5); d.acao_fim = 0.6; d.parado = False
    return d

def caminhao_som(rot=None, k=1.0):
    """caminhão com alto-falante grande na caçamba"""
    p = Pen(480 * k, 300 * k, 240 * k, 200 * k)
    p.rect(-150 * k, -90 * k, 60 * k, -20 * k, OD, TINTA, 2, 6)
    p.poly([(60 * k, -20 * k), (60 * k, -86 * k), (110 * k, -86 * k), (140 * k, -50 * k), (140 * k, -20 * k)], OD2, TINTA, 2)
    p.rect(76 * k, -78 * k, 112 * k, -52 * k, (170, 200, 220), TINTA, 1.4)
    for x in (-110, -60, 100): p.circ(x * k, -16 * k, 20 * k, (50, 50, 50), TINTA, 2); p.circ(x * k, -16 * k, 8 * k, (150, 150, 150), None)
    p.poly([(-70 * k, -100 * k), (-20 * k, -132 * k), (-20 * k, -60 * k), (-70 * k, -90 * k)], (80, 80, 84), TINTA, 2)   # corneta
    p.rect(-96 * k, -104 * k, -70 * k, -86 * k, (60, 60, 64), TINTA, 1.6)
    s = p.sprite("objeto", "desliza"); s.boca = (-20 * k, -96 * k)
    return _r(s, rot)

# ------------------------------------------------------------------ aviões e mapas
def aviao_passa(dist=900, dur=2.2, y_off=0, rot=None, s=0.8, olha=True):
    """avião de reconhecimento cruzando o céu, com o 'olhar' (cone tracejado) para baixo"""
    av = Q.aviao(False, None, s)
    def fn(tl, m):
        u = min(1.0, tl / dur); x = -dist / 2 + dist * ease_io(u)
        p = Pen(dist + 400, 500, (dist + 400) / 2, 120)
        p.paste(av, x, 0)
        if olha:
            for sx in (-1, 1):
                pts = [(x + sx * 4, 20), (x + sx * 110, 300)]
                for j in range(10):
                    a0 = j / 10; a1 = a0 + 0.06
                    p.line([(pts[0][0] + (pts[1][0] - pts[0][0]) * a0, 20 + 280 * a0), (pts[0][0] + (pts[1][0] - pts[0][0]) * a1, 20 + 280 * a1)], 2, (120, 120, 120))
        if rot: p.text(0, -70, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "motor", 0.6)]); d.acao_fim = dur; d.parado = False
    return d

def rota_aviao(pontos, nomes, dur=2.4, rot=None, w=760, h=300):
    """mapa simples: pontos ligados por linha tracejada; um aviãozinho voa de um ao outro"""
    av = Q.aviao(False, None, 0.35)
    def fn(tl, m):
        p = Pen(w + 120, h + 140)
        u = min(1.0, tl / dur) * (len(pontos) - 1); seg = min(int(u), len(pontos) - 2); f = u - seg
        for i, ((x, y), nome) in enumerate(zip(pontos, nomes)):
            p.circ(x, y, 9, VERM2 if i <= u + 0.01 else (200, 200, 200), None); p.text(x, y + 30, nome, "alegi", 24, ROT)
        for i in range(len(pontos) - 1):
            (x0, y0), (x1, y1) = pontos[i], pontos[i + 1]; lim = 1.0 if i < seg else (f if i == seg else 0.0)
            for j in range(int(lim * 20)):
                a0, a1 = j / 20, j / 20 + 0.03
                p.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)], 3, VERM2)
        (x0, y0), (x1, y1) = pontos[seg], pontos[seg + 1]
        ang = -math.degrees(math.atan2(y1 - y0, x1 - x0))
        p.paste(av, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - 18, ang)
        if rot: p.text(0, h / 2 + 50, rot, "alegi", 22, ROT)
        return p.sprite("linha"), 0, 0
    d = Dyn(fn, dur + 0.05, "linha", [(0.0, "whoosh", 0.4)]); d.acao_fim = dur; d.parado = False
    return d

# ------------------------------------------------------------------ navio dazzle e periscópio
def _navio_pts(k):
    return [(-210 * k, -36 * k), (200 * k, -36 * k), (236 * k, -50 * k), (214 * k, 10 * k), (-196 * k, 10 * k), (-214 * k, -20 * k)]

def _navio(p, k=1.0, listras=0.0, x=0.0, y=0.0, vira=1, seed=3):
    """cargueiro da 1ª Guerra (casco, superestrutura, chaminé, mastros). listras 0..1 = quanto da pintura dazzle já foi feito"""
    def T(pts): return [(x + a * vira, y + b) for a, b in pts]
    casco = _navio_pts(k)
    sup = [(-60 * k, -36 * k), (60 * k, -36 * k), (60 * k, -72 * k), (-60 * k, -72 * k)]
    cham = [(-14 * k, -72 * k), (14 * k, -72 * k), (10 * k, -116 * k), (-18 * k, -116 * k)]
    for pts in (casco, sup, cham): p.poly(T(pts), (200, 202, 204), TINTA, 2)
    for mx in (-150, 150): p.line([(x + mx * k * vira, y - 36 * k), (x + mx * k * vira, y - 150 * k)], 2.4)
    p.line([(x - 150 * k * vira, y - 140 * k), (x + 150 * k * vira, y - 140 * k)], 1, (120, 120, 120))
    if listras > 0:
        # pintura: faixas diagonais pretas/azuis cortadas pelo formato do navio, revelando da proa para a popa
        rnd = random.Random(seed)
        W2, H2 = int(520 * k), int(220 * k)
        im = Image.new("RGBA", (W2 * Q.K, H2 * Q.K), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        ox, oy = W2 / 2, H2 * 0.75
        for i in range(-8, 14):
            a = rnd.choice([(30, 30, 34, 255), (40, 70, 120, 255), (30, 30, 34, 255)])
            x0 = -260 * k + i * 38 * k; sl = rnd.uniform(-1.2, 1.2) * 60 * k
            pts = [(x0, -160 * k), (x0 + 18 * k, -160 * k), (x0 + 18 * k + sl, 20 * k), (x0 + sl, 20 * k)]
            dd.polygon([((ox + u_) * Q.K, (oy + v_) * Q.K) for u_, v_ in pts], fill=a)
        mask = Image.new("L", im.size, 0); dm = ImageDraw.Draw(mask)
        for pts in (casco, sup, cham): dm.polygon([((ox + u_) * Q.K, (oy + v_) * Q.K) for u_, v_ in pts], fill=255)
        rev = Image.new("L", im.size, 0); dr = ImageDraw.Draw(rev)
        xr = (ox - 240 * k + 480 * k * listras) * Q.K
        dr.rectangle([0, 0, xr, im.size[1]], fill=255)
        from PIL import ImageChops
        al = ImageChops.multiply(ImageChops.multiply(im.getchannel("A"), mask), rev); im.putalpha(al)
        if vira < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        sp = Sprite(im.resize((W2, H2), Image.LANCZOS), W2 / 2, oy, "objeto")
        p.paste(sp, x, y)
        for pts in (casco, sup, cham): p.line(T(pts) + [T(pts)[0]], 2)

def navio(rot=None, k=1.0, listras=1.0, mar=True):
    p = Pen(560 * k, 260 * k, 280 * k, 190 * k); _navio(p, k, listras)
    if mar:
        ond = [(-260 * k + i * 13 * k, 6 * k + 4 * math.sin(i * 0.9)) for i in range(41)]
        p.poly(ond + [(260 * k, 40 * k), (-260 * k, 40 * k)], AGUA); p.line(ond, 2, AGUA2, cap=False)
    return _r(p.sprite("objeto", "desliza"), rot)

def pinta_navio(k=1.0, dur=1.6, rot=None):
    """o navio cinza ganha as listras dazzle (revela da proa à popa) e um pincel passa na frente"""
    def fn(tl, m):
        u = min(1.0, tl / dur)
        p = Pen(560 * k, 280 * k, 280 * k, 200 * k)
        _navio(p, k, ease_io(u))
        ond = [(-260 * k + i * 13 * k, 6 * k + 4 * math.sin(i * 0.9 + tl * 2)) for i in range(41)]
        p.poly(ond + [(260 * k, 40 * k), (-260 * k, 40 * k)], AGUA); p.line(ond, 2, AGUA2, cap=False)
        if u < 1.0:
            bx = -240 * k + 480 * k * ease_io(u); by = -80 * k + 40 * k * math.sin(tl * 20)
            p.line([(bx, by), (bx + 30, by - 70)], 6, (150, 110, 70)); p.rect(bx - 8, by - 4, bx + 8, by + 14, (30, 30, 34), TINTA, 1.4)
        if rot and u >= 1: p.text(0, 70 * k, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "riscos", 0.5)]); d.acao_fim = dur; d.parado = False
    return d

def periscopio(dazzle=True, r=170, rot=None):
    """visão do periscópio: círculo preto com retícula; o navio passa; com dazzle, setas de direção trocam e aparece '?'"""
    def fn(tl, m):
        p = Pen(2 * r + 120, 2 * r + 120)
        q = Pen(2 * r + 40, 2 * r + 40)
        q.rect(-r, -r, r, 0, (214, 222, 232), None); q.rect(-r, 0, r, r, (120, 160, 200), None)
        xs = -r * 0.9 + (tl * 50) % (1.8 * r)
        _navio(q, 0.55, 1.0 if dazzle else 0.0, xs, 4)
        im = q.im.copy(); mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).ellipse([(q.ax - r) * Q.K, (q.ay - r) * Q.K, (q.ax + r) * Q.K, (q.ay + r) * Q.K], fill=255)
        from PIL import ImageChops
        im.putalpha(ImageChops.multiply(im.getchannel("A"), mask)); q.im = im
        p.paste(q.sprite("icone"), 0, 0)
        p.circ(0, 0, r, None, (20, 20, 20), 10)
        p.line([(-r, 0), (r, 0)], 1.4, (40, 40, 40)); p.line([(0, -r), (0, r)], 1.4, (40, 40, 40))
        for i in range(-4, 5): p.line([(i * r / 5, -6), (i * r / 5, 6)], 1.4, (40, 40, 40))
        if dazzle:
            sx = 1 if int(tl * 1.6) % 2 == 0 else -1
            p.paste(Q.seta(90 * sx, 0, VERM2, 5), -45 * sx, -r * 0.55)
            p.text(r * 0.62, -r * 0.62, "?", "mao", 64, VERM)
        if rot: p.text(0, r + 40, rot, "alegi", 22, ROT)
        return p.sprite("icone"), 0, 0
    d = Dyn(fn, None, "icone", [(0.0, "tique", 0.4)], ref_t=0.5); d.acao_fim = 1.0; d.parado = False
    return d

def submarino_torpedo(dur=1.6, acerta=False, rot=None):
    """U-boat no mar disparando um torpedo (rastro de bolhas)"""
    def fn(tl, m):
        p = Pen(900, 260, 450, 120)
        ond = [(-440 + i * 20, 4 * math.sin(i * 0.8 + tl * 2)) for i in range(45)]
        p.poly(ond + [(440, 90), (-440, 90)], AGUA); p.line(ond, 2, AGUA2, cap=False)
        p.rect(-380, 14, -200, 44, (70, 74, 80), TINTA, 2, 16); p.rect(-312, -14, -262, 18, (70, 74, 80), TINTA, 2, 6)
        p.line([(-286, -14), (-286, -52)], 3); p.line([(-286, -52), (-270, -52)], 3)
        u = min(1.0, tl / dur); x = -190 + 560 * ease_io(u)
        for j in range(12):
            bx = -190 + (x + 190) * j / 12; p.circ(bx, 30 + 4 * math.sin(j + tl * 8), 3 + (j % 3), (230, 240, 250, 200), None)
        p.rect(x - 22, 26, x + 6, 34, (60, 60, 60), TINTA, 1.4, 4)
        if rot: p.text(-290, 80, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [(0.0, "whoosh", 0.5)], ref_t=dur); d.acao_fim = dur; d.parado = False
    return d

# ------------------------------------------------------------------ objetos pequenos
def dedo_falso(rot=None):
    """mão com um dedo faltando; o dedo falso encaixa no marco 0"""
    def fn(tl, m):
        t_m = m[0] if m else 9e9; u = ease_io((tl - t_m) / 0.5)
        p = Pen(320, 360)
        p.rect(-60, 0, 60, 110, PELE, TINTA, 2.4, 30)
        for i, (dx, hh) in enumerate(((-45, 90), (-15, 110), (15, 104), (45, 84))):
            if i == 1:
                y = -hh - 120 * (1 - u)
                p.rect(dx - 13, y, dx + 13, y + hh + 10, (236, 214, 180) if u > 0 else (236, 214, 180, 0), TINTA if tl >= t_m else (0, 0, 0, 0), 2.4, 12)
                if tl < t_m: p.line([(dx - 12, 2), (dx + 12, 2)], 2.4, VERM2)
            else:
                p.rect(dx - 13, -hh, dx + 13, 10, PELE, TINTA, 2.4, 12)
        p.rect(78, 30, 110, 90, PELE, TINTA, 2.4, 14)
        if rot: p.text(0, 150, rot, "alegi", 22, ROT)
        return p.sprite("icone"), 0, 0
    d = Dyn(fn, None, "icone", [("m0", "pop", 0.6)], ref_t=0.2, pos_marco=0.8); d.parado = False
    return d

def cigarro_copo():
    p = Pen(420, 240)
    p.rect(-170, -10, -40, 6, (245, 245, 240), TINTA, 2, 3); p.rect(-60, -10, -40, 6, (220, 140, 60), TINTA, 2, 3)
    for i in range(3): p.arc(-30 + i * 6, -30 - i * 14, 10, 8, 200, 340, 2, (150, 150, 150))
    p.poly([(60, -60), (120, -60), (112, 40), (68, 40)], (230, 236, 240), TINTA, 2); p.poly([(64, -20), (116, -20), (112, 40), (68, 40)], (210, 160, 60))
    return p.sprite("icone", "pop")

def guia_londres(rot=None):
    p = Pen(300, 300)
    p.rect(-80, -100, 80, 100, (170, 40, 40), TINTA, 2.4, 6); p.rect(-66, -86, 66, 86, None, (240, 210, 120), 1.6, 4)
    p.text(0, -40, "GUIA DE", "alegb", 22, (250, 240, 220)); p.text(0, -10, "LONDRES", "alegb", 26, (250, 240, 220))
    p.rect(-30, 30, 30, 70, None, (240, 210, 120), 2); p.line([(-30, 30), (0, 14), (30, 30)], 2, (240, 210, 120))
    return _r(p.sprite("icone", "cai"), rot)

def maquina_escrever(rot=None):
    p = Pen(360, 260)
    p.rect(-110, -30, 110, 40, (50, 52, 56), TINTA, 2, 10); p.rect(-90, -80, 90, -30, (240, 240, 236), TINTA, 1.6)
    for i in range(3): p.line([(-70, -66 + i * 12), (60 - i * 20, -66 + i * 12)], 1.4, (120, 120, 120))
    for r_ in range(3):
        for c in range(7): p.circ(-72 + c * 24 + r_ * 6, -10 + r_ * 16, 7, (220, 220, 220), TINTA, 1.2)
    return _r(p.sprite("objeto", "cai"), rot)

def rede_27(cols=9, rows=3, rot=None, cps=14):
    """27 agentes falsos surgindo um a um (rostinhos tracejados com nome de código)"""
    rnd = random.Random(4)
    def fn(tl, m):
        p = Pen(cols * 74 + 80, rows * 96 + 100)
        k = int(tl * cps)
        for i in range(min(k, cols * rows)):
            x = (i % cols - (cols - 1) / 2) * 74; y = (i // cols - (rows - 1) / 2) * 96
            p.circ(x, y, 24, PELE, (120, 120, 120), 2)
            p.dot(x - 8, y - 3, 2.4, (90, 90, 90)); p.dot(x + 8, y - 3, 2.4, (90, 90, 90)); p.line([(x - 7, y + 10), (x + 7, y + 10)], 1.8, (90, 90, 90))
            p.rect(x - 22, y - 34, x + 22, y - 22, (60, 60, 64), None, r=4)
            p.text(x, y + 38, f"nº {i + 1}", "alegi", 15, ROT)
        if rot: p.text(0, rows * 48 + 30, rot, "alegi", 22, ROT)
        return p.sprite("icone"), 0, 0
    d = Dyn(fn, (cols * rows) / cps + 0.1, "icone", [(0.0, "tique", 0.4)]); d.acao_fim = (cols * rows) / cps; d.parado = False
    return d

def dinheiro_voa(n=6, dur=1.4, rot=None):
    """notas de dinheiro voando para a direita (salário pago pelos alemães)"""
    rnd = random.Random(2); traj = [(rnd.uniform(-60, 60), rnd.uniform(-40, 40), rnd.uniform(0, 0.5)) for _ in range(n)]
    def fn(tl, m):
        p = Pen(520, 320)
        for x0, y0, at in traj:
            u = ease((tl - at) / dur)
            if tl < at: continue
            x = -170 + x0 * 0.6 + 320 * u; y = y0 - 60 * math.sin(u * math.pi)
            ang = 20 * math.sin(tl * 6 + x0)
            q = Pen(120, 80); q.rect(-40, -20, 40, 20, (140, 190, 130), TINTA, 1.6, 3); q.circ(0, 0, 10, None, (60, 110, 60), 1.6); q.text(-26, -8, "£", "alegb", 14, (40, 80, 40))
            p.paste(q.sprite("icone"), x, y, ang)
        if rot: p.text(0, 140, rot, "alegi", 22, ROT)
        return p.sprite("icone"), 0, 0
    d = Dyn(fn, dur + 0.6, "icone", [(0.0, "whoosh", 0.4)]); d.acao_fim = dur + 0.5; d.parado = False
    return d

def mapa_mancha(t_seta=0.6, rot=None):
    """Inglaterra x França: a seta verdadeira (Normandia) e a falsa (Calais), com o exército de mentira no sudeste"""
    def fn(tl, m):
        p = Pen(820, 460)
        p.rect(-380, -200, 380, 200, (214, 228, 240), TINTA, 2, 8)
        ing = [(-360, -200), (-60, -200), (40, -140), (60, -70), (-10, -40), (-120, -50), (-260, -40), (-360, -60)]
        fra = [(-380, 200), (-380, 120), (-210, 60), (-80, 70), (60, 20), (110, -40), (380, -60), (380, 200)]
        p.poly(ing, (226, 220, 196), TINTA, 2); p.poly(fra, (226, 220, 196), TINTA, 2)
        p.text(-220, -130, "Inglaterra", "alegi", 26, ROT); p.text(150, 120, "França", "alegi", 26, ROT)
        p.circ(-150, 66, 8, VERM2, None); p.text(-150, 100, "Normandia", "alegi", 22, ROT)
        p.circ(90, -30, 8, (60, 60, 60), None); p.text(150, -12, "Calais", "alegi", 22, ROT)
        u = ease_io((tl - t_seta) / 0.8)
        # exército de mentira (tracejado) e a seta falsa
        for i in range(5):
            x = -20 + (i % 3) * 30; y = -150 + (i // 3) * 26
            p.rect(x - 12, y - 8, x + 12, y + 8, None, (110, 110, 110), 1.6, 3)
        p.text(10, -184, "exército falso", "alegi", 18, (110, 110, 110))
        if u > 0:
            n = int(14 * u)
            for j in range(n):
                a0, a1 = j / 14, j / 14 + 0.045
                p.line([(30 + 60 * a0, -110 + 76 * a0), (30 + 60 * a1, -110 + 76 * a1)], 4, (120, 120, 120))
            # a de verdade
            p.paste(Q.seta(-60 * u, 110 * u, VERM2, 6, 20), -120, -40)
        if rot: p.text(0, 230, rot, "alegi", 22, ROT)
        return p.sprite("foto"), 0, 0
    d = Dyn(fn, t_seta + 0.85, "foto", [(t_seta, "whoosh", 0.4)]); d.acao_fim = t_seta + 0.85; d.parado = False
    return d

def mapa_med(t_seta=0.6, rot=None):
    """Mediterrâneo: setas falsas para Grécia e Sardenha; a verdadeira cai na Sicília no marco 0"""
    def fn(tl, m):
        p = Pen(820, 440)
        p.rect(-380, -190, 380, 190, (214, 228, 240), TINTA, 2, 8)
        ita = [(-120, -190), (-40, -190), (40, -90), (120, -10), (150, 40), (120, 50), (60, 0), (0, -60), (-60, -120)]
        p.poly(ita, (226, 220, 196), TINTA, 2)
        sic = [(40, 90), (120, 80), (110, 120), (50, 126)]; p.poly(sic, (226, 220, 196), TINTA, 2); p.text(80, 150, "Sicília", "alegi", 22, ROT)
        sar = [(-210, -40), (-180, -44), (-176, 30), (-206, 34)]; p.poly(sar, (226, 220, 196), TINTA, 2); p.text(-260, 0, "Sardenha", "alegi", 22, ROT)
        gre = [(250, -60), (330, -80), (360, 40), (300, 110), (260, 40)]; p.poly(gre, (226, 220, 196), TINTA, 2); p.text(310, 140, "Grécia", "alegi", 22, ROT)
        p.poly([(-380, 150), (-200, 120), (100, 190), (-380, 190)], (226, 220, 196), TINTA, 2); p.text(-260, 168, "África", "alegi", 20, ROT)
        u = ease_io((tl - t_seta) / 0.7)
        if u > 0:
            for (x0, y0, x1, y1) in ((-120, 150, -190, 40), (150, 160, 290, 60)):
                n = int(14 * u)
                for j in range(n):
                    a0, a1 = j / 14, j / 14 + 0.045
                    p.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)], 4, (120, 120, 120))
            p.text(-40, 60, "o que as cartas diziam", "alegi", 18, (110, 110, 110))
        t_m = m[0] if m else 9e9; v = ease_io((tl - t_m) / 0.6)
        if v > 0: p.paste(Q.seta(0, -70 * v, VERM2, 7), 80, 180)
        if rot: p.text(0, 220, rot, "alegi", 22, ROT)
        return p.sprite("foto"), 0, 0
    d = Dyn(fn, None, "foto", [(t_seta, "whoosh", 0.4), ("m0", "tum", 0.6)], ref_t=t_seta + 2, pos_marco=0.8)
    d.acao_fim = t_seta + 0.8; d.parado = False
    return d

def medalhas(rot=None):
    p = Pen(420, 260)
    # Cruz de Ferro
    p.line([(-120, -90), (-120, -50)], 4, (200, 40, 40)); p.line([(-112, -90), (-112, -50)], 4, (250, 250, 250)); p.line([(-128, -90), (-128, -50)], 4, (30, 30, 30))
    cx, cy, R, r0, w0 = -120, -20, 34, 8, 9      # cruz pátea: braços que alargam para fora
    pts = []
    for k in range(4):
        a = k * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        def gira(x, y): return (cx + x * ca - y * sa, cy + x * sa + y * ca)
        pts += [gira(r0, -w0 * 0.6), gira(R, -w0 * 2.2), gira(R, w0 * 2.2), gira(r0, w0 * 0.6)]
    p.poly(pts, (30, 30, 30), (210, 210, 210), 3)
    p.text(-120, 50, "Cruz de Ferro", "alegi", 20, ROT); p.text(-120, 74, "(alemães)", "alegi", 16, ROT)
    # MBE britânica
    p.rect(104, -92, 136, -54, (200, 60, 90), TINTA, 1.4); p.line([(120, -92), (120, -54)], 3, (150, 150, 160))
    p.poly([(120, -54), (150, -24), (120, 6), (90, -24)], (220, 200, 140), TINTA, 2); p.circ(120, -24, 12, (180, 60, 70), TINTA, 1.4)
    p.text(120, 50, "MBE", "alegi", 20, ROT); p.text(120, 74, "(britânicos)", "alegi", 16, ROT)
    return _r(p.sprite("icone", "pop"), rot)

def pasta_corrente(rot=None):
    p = Pen(340, 260)
    p.rect(-90, -50, 90, 60, (110, 70, 40), TINTA, 2.4, 8); p.rect(-26, -70, 26, -50, None, TINTA, 4, 6)
    p.rect(-12, -6, 12, 10, (220, 190, 90), TINTA, 1.4, 2)
    for i in range(6): p.ell(90 + i * 16, 4 + i * 6, 104 + i * 16, 16 + i * 6, None, (120, 120, 126), 3)
    p.text(0, 22, "SECRETO", "alegb", 16, (240, 220, 200))
    return _r(p.sprite("objeto", "cai"), rot)

def bolso(rot=None):
    """ingressos de teatro, carta de amor e cobrança do banco, em leque"""
    p = Pen(560, 300)
    q = Pen(200, 120); q.rect(-70, -34, 70, 34, (240, 210, 120), TINTA, 2, 4); q.text(0, -8, "TEATRO", "alegb", 18, (120, 60, 30)); q.text(0, 16, "ingresso", "alegi", 14, ROT)
    p.paste(q.sprite("icone"), -170, 0, 10)
    q = Pen(200, 140); q.rect(-70, -46, 70, 46, (250, 240, 240), TINTA, 2, 4); q.line([(-70, -46), (0, 6), (70, -46)], 1.6)
    hx, hy = 0, 24
    q.poly([(hx, hy + 14)] + [(hx + 16 * math.sin(t) ** 3, hy - 13 * math.cos(t) + 5 * math.cos(2 * t) + 2 * math.cos(3 * t) + math.cos(4 * t)) for t in np.linspace(0, 2 * math.pi, 40)], (210, 50, 70))
    p.paste(q.sprite("icone"), 0, -10, -4)
    q = Pen(200, 160); q.rect(-60, -60, 60, 60, (250, 250, 246), TINTA, 2, 2); q.text(0, -36, "BANCO", "alegb", 16, ROT)
    for i in range(3): q.line([(-44, -12 + i * 16), (40, -12 + i * 16)], 1.2, (150, 150, 150))
    q.text(0, 44, "£ deve", "alegb", 16, VERM)
    p.paste(q.sprite("icone"), 170, 0, -10)
    return _r(p.sprite("icone", "pop"), rot)

def identidade(nome="William Martin", rot=None):
    p = Pen(420, 260)
    p.rect(-170, -100, 170, 100, (232, 226, 206), TINTA, 2.4, 8)
    p.rect(-150, -78, -60, 30, (200, 200, 196), TINTA, 1.6)
    p.circ(-105, -40, 22, PELE, TINTA, 2); p.chord(-105, 18, 40, 26, 180, 360, (60, 60, 70))
    p.text(60, -60, "NAVAL ID", "alegb", 20, ROT); p.text(60, -20, "Major", "alegi", 20, ROT); p.text(60, 10, nome, "alegb", 22, TINTA)
    p.text(60, 50, "Royal Marines", "alegi", 18, ROT)
    return _r(p.sprite("icone", "cai"), rot)

def corpo_deriva(dur=3.0, rot=None):
    """submarino solta o corpo (com colete salva-vidas) e as ondas o levam até a praia"""
    def fn(tl, m):
        p = Pen(980, 340, 490, 180)
        ond = [(-470 + i * 20, 4 * math.sin(i * 0.8 + tl * 2)) for i in range(36)]
        p.poly(ond + [(230, 110), (-470, 110)], AGUA); p.line(ond, 2, AGUA2, cap=False)
        p.poly([(230, 110), (230, 0), (480, 30), (480, 110)], (226, 206, 150), TINTA, 2)   # praia
        p.text(360, 80, "Huelva", "alegi", 22, ROT)
        # submarino na superfície (só a torre e o convés aparecem)
        p.rect(-450, -10, -280, 12, (70, 74, 80), TINTA, 2, 10); p.rect(-390, -46, -340, -8, (70, 74, 80), TINTA, 2, 6)
        u = ease_io(tl / dur); x = -260 + 520 * u; y = 2 * math.sin(tl * 2.2) - (0 if u < 1 else 6)
        if u >= 1: y = 0; x = 270
        # corpo boiando: deitado, colete laranja
        q = Pen(240, 120); q.circ(-60, -14, 18, PELE, TINTA, 2); q.line([(-42, -12), (40, -8)], 2.6); q.line([(40, -8), (80, -2)], 2.6); q.line([(40, -8), (78, -16)], 2.6)
        q.rect(-36, -24, 10, 2, (230, 120, 40), TINTA, 1.4, 6)
        p.paste(q.sprite("icone"), x, y - 4 if u < 1 else -20)
        if rot: p.text(-100, 150, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "vento", 0.4)]); d.acao_fim = dur; d.parado = False
    return d

def lapide(t_nome=0.3, rot=None):
    """túmulo com 'William Martin'; no marco 0 o nome verdadeiro é gravado embaixo"""
    def fn(tl, m):
        p = Pen(420, 420, 210, 330)
        p.poly([(-120, 0), (-120, -200), (-90, -240), (90, -240), (120, -200), (120, 0)], (206, 206, 200), TINTA, 2.4)
        p.rect(-170, 0, 170, 20, (150, 130, 100), TINTA, 2, 4)
        p.text(0, -190, "WILLIAM", "alegb", 24, (70, 70, 70)); p.text(0, -160, "MARTIN", "alegb", 24, (70, 70, 70))
        t_m = m[0] if m else 9e9
        if tl >= t_m:
            txt = "Glyndwr Michael"; k = int((tl - t_m) * 18) + 1
            p.text(0, -100, "também conhecido como", "alegi", 15, (90, 90, 90))
            p.text(0, -70, txt[:k], "alegb", 24, VERM)
        if rot: p.text(0, 44, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [("m0", "digita", 0.4)], ref_t=0.5, pos_marco=1.2); d.parado = False
    return d

def claquete2(rot=None):
    import desenhos_tropas as DT
    return DT.claquete(rot)

def canhao_camuflado(rot=None):
    """canhão de campanha pintado com manchas (a camuflagem que Picasso viu em Paris)"""
    p = Pen(460, 280, 230, 210); rnd = random.Random(6)
    ang = math.radians(-16); ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
    def P(a, b): return (-40 + ux * a + nx * b, -50 + uy * a + ny * b)
    p.poly([P(-40, -14), P(220, -9), P(220, 9), P(-40, 14)], (150, 150, 120), TINTA, 2)        # cano
    p.poly([(-110, -20), (30, -74), (52, -30), (-80, 4)], (150, 150, 120), TINTA, 2)            # carreta
    cores = [(70, 80, 50), (170, 150, 100), (60, 50, 40), (110, 120, 70)]
    for k in range(10):
        a = rnd.uniform(-20, 200); p.circ(*P(a, rnd.uniform(-4, 4)), rnd.uniform(5, 8), rnd.choice(cores), None)
    for k in range(7):
        t = rnd.uniform(0.1, 0.9); x = -100 + 140 * t + rnd.uniform(-8, 8); y = -16 - 50 * t + rnd.uniform(4, 16)
        p.circ(x, y, rnd.uniform(6, 10), rnd.choice(cores), None)
    p.line([P(-40, -14), P(220, -9), P(220, 9), P(-40, 14), P(-40, -14)], 2)
    p.line([(-80, 4), (-190, 40)], 7, (90, 80, 60))
    p.circ(-10, -6, 44, None, TINTA, 4); p.line([(-10, -50), (-10, 38)], 2); p.line([(-54, -6), (34, -6)], 2)
    p.line([(-230, 50), (200, 50)], 2, (130, 130, 130), cap=False)
    return _r(p.sprite("objeto", "desliza"), rot)

def cavalete(rot=None):
    p = Pen(260, 340, 130, 300)
    p.line([(-60, 0), (0, -260)], 4, (150, 110, 70)); p.line([(60, 0), (0, -260)], 4, (150, 110, 70)); p.line([(0, -200), (30, 0)], 4, (150, 110, 70))
    p.rect(-70, -230, 70, -110, (250, 250, 246), TINTA, 2)
    q = Pen(200, 120, 100, 90); _tanque(q, 0.36, OD); p.paste(q.sprite('objeto'), 0, -150)
    return _r(p.sprite("objeto", "cai"), rot)

def radio_mesa(rot=None):
    p = Pen(300, 220, 150, 170)
    p.rect(-110, -10, 110, 0, (150, 110, 70), TINTA, 2); p.line([(-90, 0), (-90, 60)], 4, (150, 110, 70)); p.line([(90, 0), (90, 60)], 4, (150, 110, 70))
    p.rect(-70, -80, 60, -10, (90, 96, 80), TINTA, 2, 6)
    for i in range(3): p.circ(-40 + i * 34, -44, 10, (200, 200, 190), TINTA, 1.4)
    p.line([(50, -80), (70, -150)], 2.4)
    return _r(p.sprite("objeto", "cai"), rot)

def fileira_tanques(n=4, k=0.42, rot=None, tracejado=False):
    p = Pen(n * 190 * k / 0.42 + 200, 220)
    for i in range(n): _tanque(p, k, OD, 1.0, (i - (n - 1) / 2) * 190 * k / 0.42)
    return _r(p.sprite("objeto", "desliza"), rot)

def fileira_navios(n=3, k=0.42, rot=None):
    p = Pen(n * 240 + 200, 220, (n * 240 + 200) / 2, 150)
    for i in range(n): _navio(p, k, 1.0, (i - (n - 1) / 2) * 240, (i % 2) * 14, 1, seed=i + 2)
    ond = [(-(n * 240) / 2 - 60 + j * 14, 10 + 4 * math.sin(j * 0.9)) for j in range(int((n * 240 + 120) / 14) + 1)]
    p.poly(ond + [(ond[-1][0], 50), (ond[0][0], 50)], AGUA); p.line(ond, 2, AGUA2, cap=False)
    return _r(p.sprite("objeto", "desliza"), rot)
