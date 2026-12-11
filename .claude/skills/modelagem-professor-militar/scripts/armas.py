"""Armas e alvos de solo/mar para vídeos de mísseis: lançador tipo Astros, salva de foguetes, tanque, helicóptero,
navio de guerra, flares, V-1, V-2, Terra com atmosfera, cidade. Coordenadas em 1280x720 (P() desenha em 2x)."""
import math
from kit import *
from jets import _tf, _sh, missil, explosao, voo, rastro

def _poly(d, pts, x, y, s, ang, vira, col, a):
    d.polygon(_tf(pts, x, y, s, ang, vira), fill=A(col, a))

def foguete(d, x, y, s=1.0, ang=0.0, chama=1.0, a=255, vira=1, cor=(210, 214, 220)):
    """foguete simples (sem asas de guiagem): corpo, ponta e empenas"""
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    if chama > 0:
        fl = 22 * chama * (0.8 + 0.2 * math.sin(NOW[0] * 50 + x))
        d.polygon(tf([(-30, -4), (-30 - fl, 0), (-30, 4)]), fill=A((255, 170, 60), a))
    d.polygon(tf([(30, 0), (22, -4), (-30, -4), (-30, 4), (22, 4)]), fill=A(cor, a))
    d.polygon(tf([(30, 0), (22, -4), (22, 4)]), fill=A((90, 96, 90), a))
    for sy in (-1, 1): d.polygon(tf([(-20, 4 * sy), (-31, 10 * sy), (-33, 10 * sy), (-31, 4 * sy)]), fill=A(_sh(cor, 0.7), a))

def lancador(d, x, y, s=1.0, elev=35.0, a=255, vira=1, cor=(96, 104, 72), caixa=(84, 92, 64), tubos=(4, 3)):
    """caminhão lançador (tipo Astros) de perfil, cabine à direita; (x,y) = chão no meio. Devolve a boca da caixa (x, y, ang)."""
    sg = vira; L = lambda v: v * s
    # chassi + cabine
    d.rectangle(P((x - L(150), y - L(46)), (x + L(110), y - L(28))), fill=A(_sh(cor, 0.8), a))
    cx = x + sg * L(110)
    d.polygon(P(*[(x + sg * L(px), y - L(py)) for px, py in ((90, 28), (150, 28), (150, 70), (132, 96), (90, 96))]), fill=A(cor, a))
    d.polygon(P(*[(x + sg * L(px), y - L(py)) for px, py in ((126, 70), (146, 70), (132, 90), (126, 90))]), fill=A((52, 86, 120), a))
    for wx in (-120, -70, 110):
        wc = (x + sg * L(wx), y - L(16))
        d.ellipse(P((wc[0] - L(17), wc[1] - L(17)), (wc[0] + L(17), wc[1] + L(17))), fill=A((30, 32, 34), a))
        d.ellipse(P((wc[0] - L(7), wc[1] - L(7)), (wc[0] + L(7), wc[1] + L(7))), fill=A((90, 94, 98), a))
    # caixa de tubos, girando em torno do pino traseiro
    px, py = x - sg * L(130), y - L(52)
    box = [(0, -26), (200, -26), (200, 26), (0, 26)]
    d.polygon(_tf(box, px, py, s, elev, sg), fill=A(caixa, a))
    nx, ny = tubos
    for i in range(nx):
        for j in range(ny):
            c = _tf([(196, -18 + j * 36 / max(1, ny - 1))], px, py, s, elev, sg)[0]
            r = L(5) * S
            d.ellipse([c[0] - r * 0.6, c[1] - r, c[0] + r * 0.6, c[1] + r], fill=A((24, 26, 28), a))
    d.line(_tf([(60, 26), (40, 60)], px, py, s, elev, sg), fill=A(_sh(cor, 0.6), a), width=max(1, int(6 * S * s)))
    mx, my = _tf([(200, 0)], px, py, s, elev, sg)[0]
    focus(-1, x, y - L(90), L(330), L(200))
    return mx / S, my / S, elev

def salva(d, t, t0, boca, alvo, n=8, cad=0.18, dur=2.2, arco=220, espalha=90, explode=True, seed=3):
    """salva de foguetes saindo da boca (x,y,ang) até a área alvo (x,y), espalhados; explosões no impacto"""
    import random
    rnd = random.Random(seed)
    bx, by, _ = boca
    for i in range(n):
        ti = t0 + i * cad
        if t < ti: continue
        ax = alvo[0] + rnd.uniform(-espalha, espalha); ay = alvo[1] + rnd.uniform(-10, 10)
        f = lambda tt, ax=ax, ay=ay, ti=ti: voo(tt, ti, dur, (bx, by), (ax, ay), arco)
        if t < ti + dur:
            rastro(d, f, t, n=14, dt=0.04, cor=(230, 230, 230), a0=110, w=4)
            x, y, ang = f(t); foguete(d, x, y, 0.55, ang if ax >= bx else 180 - ang)
            if t - ti < 0.15: glow(d, bx, by, 40, 200)
        elif explode:
            explosao(d, t, ti + dur, ax, ay, 45)

def tanque(d, x, y, s=1.0, a=255, vira=1, cor=(96, 104, 72), dano=0.0, cano=0.0, anda=0.0):
    """tanque de perfil, canhão para a direita; (x,y) = chão no meio. anda = velocidade (gira as rodas). dano 0..1 = fogo e fumaça"""
    sg = vira; L = lambda v: v * s; T = NOW[0]
    pts = lambda *pp: P(*[(x + sg * L(px), y - L(py)) for px, py in pp])
    d.rounded_rectangle([min(pts((-140, 0))[0][0], pts((140, 0))[0][0]), (y - L(40)) * S, max(pts((-140, 0))[0][0], pts((140, 0))[0][0]), y * S], int(L(20) * S), fill=A((40, 42, 44), a))
    for i in range(7):
        wc = (x + sg * L(-110 + i * 37), y - L(20))
        d.ellipse(P((wc[0] - L(15), wc[1] - L(15)), (wc[0] + L(15), wc[1] + L(15))), fill=A((70, 72, 74), a))
        ph = T * anda * 3 + i
        d.line(P((wc[0] - L(10) * math.cos(ph), wc[1] - L(10) * math.sin(ph)), (wc[0] + L(10) * math.cos(ph), wc[1] + L(10) * math.sin(ph))), fill=A((40, 42, 44), a), width=max(1, int(3 * S * s)))
    d.polygon(pts((-150, 40), (150, 40), (170, 62), (160, 76), (-150, 76)), fill=A(cor, a))
    d.polygon(pts((-80, 76), (60, 76), (80, 110), (-70, 116)), fill=A(_sh(cor, 1.1), a))
    d.polygon(pts((70, 92 + cano), (230, 96 + cano * 2), (230, 104 + cano * 2), (70, 102 + cano)), fill=A(_sh(cor, 0.7), a))
    if dano > 0:
        for i in range(3):
            smoke(d, x + L(20 * i - 20) + 10 * math.sin(T + i), y - L(130 + 60 * i) - (T * 30 % 40), L(40 + 20 * i), int(170 * dano), seed=i)
        fireball(d, x, y - L(110), L(45) * (0.8 + 0.2 * math.sin(T * 20)), int(255 * dano))
    focus(-1, x, y - L(60), L(380), L(150))

def helicoptero(d, x, y, s=1.0, ang=0.0, a=255, vira=1, cor=(96, 104, 72)):
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    d.polygon(tf([(70, 0), (60, -22), (20, -32), (-40, -28), (-60, -12), (-60, 10), (40, 18), (66, 10)]), fill=A(cor, a))
    d.polygon(tf([(-55, -10), (-170, -8), (-170, 0), (-55, 6)]), fill=A(_sh(cor, 0.85), a))
    d.polygon(tf([(-160, -6), (-182, -34), (-172, -34), (-150, -6)]), fill=A(_sh(cor, 0.85), a))
    d.polygon(tf([(66, -4), (50, -24), (28, -26), (36, -4)]), fill=A((52, 86, 120), a))
    d.line(tf([(-20, 24), (50, 24)]), fill=A((40, 40, 40), a), width=max(1, int(3 * S * s)))
    d.line(tf([(0, -32), (0, -42)]), fill=A((40, 40, 40), a), width=max(1, int(4 * S * s)))
    hub = tf([(0, -44)])[0]; R = 150 * s * S
    d.ellipse([hub[0] - R, hub[1] - 5 * s * S, hub[0] + R, hub[1] + 5 * s * S], fill=(210, 215, 220, int(a * 0.25)))
    k = math.cos(NOW[0] * 28)
    d.line([(hub[0] - R * k, hub[1]), (hub[0] + R * k, hub[1])], fill=A((30, 30, 32), a * 0.8), width=max(1, int(4 * S * s)))
    tr = tf([(-176, -20)])[0]; r = 22 * s * S
    d.ellipse([tr[0] - r, tr[1] - r, tr[0] + r, tr[1] + r], outline=(210, 215, 220, int(a * 0.4)), width=max(1, int(2 * S * s)))
    focus(-1, x, y, 360 * s, 120 * s)

def navio(d, x, y, s=1.0, a=255, vira=1, cor=(110, 120, 132), fogo=0.0):
    """navio de guerra (destróier/fragata) de perfil, proa à direita; (x,y) = linha d'água no meio"""
    sg = vira; L = lambda v: v * s; T = NOW[0]
    pts = lambda *pp: P(*[(x + sg * L(px), y - L(py)) for px, py in pp])
    d.polygon(pts((-260, 40), (270, 40), (240, -10), (-240, -10)), fill=A(cor, a))
    d.polygon(pts((-240, -10), (240, -10), (230, -22), (-232, -22)), fill=A((120, 46, 42), a))
    d.polygon(pts((-120, 40), (60, 40), (50, 90), (-100, 90)), fill=A(_sh(cor, 1.1), a))
    d.polygon(pts((-40, 90), (10, 90), (0, 150), (-30, 150)), fill=A(_sh(cor, 0.9), a))
    d.line(pts((-15, 150), (-15, 190)), fill=A(_sh(cor, 0.7), a), width=max(1, int(3 * S * s)))
    d.polygon(pts((-170, 40), (-130, 40), (-136, 76), (-164, 76)), fill=A(_sh(cor, 0.85), a))
    d.polygon(pts((140, 40), (180, 40), (180, 56), (140, 56)), fill=A(_sh(cor, 0.8), a))
    d.line(pts((175, 50), (225, 58)), fill=A(_sh(cor, 0.6), a), width=max(1, int(4 * S * s)))
    if fogo > 0:
        for i in range(4):
            smoke(d, x + sg * L(-40 + i * 25) - (T * 25 % 30), y - L(120 + 50 * i), L(40 + 18 * i), int(180 * fogo), seed=i, col=(70, 70, 74))
        fireball(d, x + sg * L(-20), y - L(60), L(40) * (0.85 + 0.15 * math.sin(T * 17)), int(255 * fogo))
    focus(-1, x, y - L(60), L(560), L(220))

def flares(d, t, t0, x, y, n=6, vira=-1):
    """flares soltos por um avião/helicóptero: bolas de fogo caindo em leque, com rastro de fumaça"""
    for i in range(n):
        k = t - (t0 + i * 0.12)
        if k <= 0 or k > 2.5: continue
        vx = vira * (60 + 25 * i); vy = -40 + 15 * i
        for j in range(10):
            kk = k - j * 0.06
            if kk < 0: break
            px, py = x + vx * kk, y + vy * kk + 90 * kk * kk
            if j == 0:
                glow(d, px, py, 26, int(230 * (1 - k / 2.5)), (255, 230, 160))
                d.ellipse(P((px - 6, py - 6), (px + 6, py + 6)), fill=A((255, 250, 220), 255 * (1 - k / 2.5)))
            else:
                d.ellipse(P((px - 4 - j, py - 4 - j), (px + 4 + j, py + 4 + j)), fill=(220, 220, 225, int(60 * (1 - j / 10) * (1 - k / 2.5))))

def v1(d, x, y, s=1.0, ang=0.0, a=255, vira=1, chama=1.0):
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    if chama > 0:
        fl = 30 * chama * (0.6 + 0.4 * abs(math.sin(NOW[0] * 30)))
        d.polygon(tf([(-70, -26), (-70 - fl, -21), (-70, -16)]), fill=A((255, 170, 60), a))
    d.polygon(tf([(80, 0), (60, -9), (-70, -7), (-80, 0), (-70, 7), (60, 9)]), fill=A((110, 118, 100), a))
    d.polygon(tf([(-40, -9), (-70, -26), (-72, -16), (-50, -8)]), fill=A((80, 86, 76), a))
    d.polygon(tf([(-10, -16), (-72, -26), (-72, -16), (-10, -12)]), fill=A((70, 74, 70), a))
    d.polygon(tf([(20, 2), (-10, 2), (-16, 14), (14, 14)]), fill=A((130, 138, 118), a))
    d.polygon(tf([(-60, 0), (-80, -14), (-84, -14), (-74, 0)]), fill=A((90, 96, 84), a))
    focus(-1, x, y, 200 * s, 70 * s)

def v2(d, x, y, s=1.0, ang=90.0, a=255, chama=1.0):
    """V-2 (ou míssil balístico) apontando para 'ang' (90 = para cima)"""
    tf = lambda pts: _tf(pts, x, y, s, ang, 1)
    if chama > 0:
        fl = 60 * chama * (0.8 + 0.2 * math.sin(NOW[0] * 40))
        d.polygon(tf([(-70, -10), (-70 - fl, 0), (-70, 10)]), fill=A((255, 160, 50), a))
        d.polygon(tf([(-70, -5), (-70 - fl * 0.6, 0), (-70, 5)]), fill=A((255, 240, 190), a))
    d.polygon(tf([(90, 0), (60, -14), (-60, -16), (-70, -11), (-70, 11), (-60, 16), (60, 14)]), fill=A((235, 235, 230), a))
    for k in range(4):
        x0 = 40 - k * 30
        d.polygon(tf([(x0, -15 if k % 2 else 0), (x0 - 30, -15 if k % 2 else 0), (x0 - 30, 0 if k % 2 else 15), (x0, 0 if k % 2 else 15)]), fill=A((30, 30, 32), a))
    for sy in (-1, 1): d.polygon(tf([(-40, 15 * sy), (-72, 30 * sy), (-74, 30 * sy), (-70, 11 * sy)]), fill=A((30, 30, 32), a))
    focus(-1, x, y, 120 * s, 200 * s)

TERRA_R, TERRA_CY = 1450, 720 + 1300     # topo da Terra em y=570
def terra(d, a=255, atm=True):
    """curva da Terra no rodapé, com a faixa azul da atmosfera"""
    r, cy = TERRA_R, TERRA_CY
    if atm:
        for i, al in ((70, 16), (45, 22), (22, 30)):
            d.ellipse(P((640 - r - i, cy - r - i), (640 + r + i, cy + r + i)), fill=(110, 170, 255, int(al * a / 255)))
    d.ellipse(P((640 - r, cy - r), (640 + r, cy + r)), fill=A((36, 90, 146), a))
    d.ellipse(P((640 - r, cy - r), (640 + r, cy + r)), outline=A((160, 210, 255), a * 0.8), width=3 * S)
    for k in range(5):   # continentes estilizados
        x0 = 160 + k * 240; y0 = arco_terra_y(x0) + 30
        d.ellipse(P((x0 - 70, y0 - 12), (x0 + 70, y0 + 30)), fill=A((60, 120, 80), a * 0.8))

def arco_terra_y(x):
    """altura do chão da Terra (curva) em x"""
    r, cy = TERRA_R, TERRA_CY
    return cy - math.sqrt(max(0.0, r * r - (x - 640) ** 2))

def cidade(d, y=600, a=255, x0=0, x1=1280, seed=4, cor=(40, 50, 70)):
    import random
    rnd = random.Random(seed); x = x0
    while x < x1:
        w = rnd.uniform(40, 90); h = rnd.uniform(60, 190)
        d.rectangle(P((x, y - h), (x + w - 6, y)), fill=A(cor, a))
        for wy in range(int(y - h + 12), int(y - 10), 22):
            for wx in range(int(x + 8), int(x + w - 14), 18):
                if rnd.random() < 0.45: d.rectangle(P((wx, wy), (wx + 6, wy + 8)), fill=A((240, 210, 120), a * 0.7))
        x += w

def explosao_chao(d, t, t0, x, y, r=60):
    """impacto no chão: clarão, poeira subindo"""
    k = t - t0
    if k < 0: return
    if k < 0.2: starburst(d, x, y - r * 0.3, r * (0.8 + 2 * k), int(255 * (1 - k / 0.2)))
    if k < 0.9: fireball(d, x, y - r * 0.4, r * 0.6 * (0.6 + min(1, k / 0.2) * 0.6), int(255 * (1 - k / 0.9)))
    smoke(d, x, y - r * (0.4 + 0.5 * min(1, k)), r * (0.5 + 0.5 * min(1, k / 1.2)), int(160 * min(1, k / 0.2) * max(0, 1 - (k - 2.0) / 1.5)), col=(140, 130, 120))

def persegue(d, t, t0, dur, p0, alvo, s=0.6, expl=55, curva=0.0, explode=True, cor=(232, 234, 238)):
    """míssil que persegue um alvo (fixo ou em movimento): alvo = (x,y) ou função tt->(x,y).
    curva>0 = sobe no meio do caminho. Explode ao chegar. Devolve True depois do impacto."""
    if t < t0: return False
    af = alvo if callable(alvo) else (lambda tt, p=alvo: p)
    def pos(tt):
        u = max(0.0, min(1.0, (tt - t0) / dur)); tx, ty = af(min(tt, t0 + dur))
        k = u * u * 0.45 + u * 0.55
        return p0[0] + (tx - p0[0]) * k, p0[1] + (ty - p0[1]) * k - curva * 4 * u * (1 - u)
    if t < t0 + dur:
        rastro(d, lambda tt: (*pos(max(tt, t0)), 0), t, n=26, dt=0.035, cor=(225, 225, 230), a0=120, w=5)
        x, y = pos(t); x2, y2 = pos(t + 0.02)
        missil(d, x, y, s, math.degrees(math.atan2(-(y2 - y), (x2 - x) + 1e-6)), cor=cor)
        return False
    if explode:
        tx, ty = af(t0 + dur); explosao(d, t, t0 + dur, tx, ty, expl)
    return True

def cruzeiro(d, x, y, s=1.0, ang=0.0, a=255, asas=1.0, chama=0.6, vira=1, cor=(200, 204, 210)):
    """míssil de cruzeiro (tipo Tomahawk): corpo longo, asas pequenas no meio, motor a jato"""
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    if chama > 0:
        fl = 16 * chama * (0.8 + 0.2 * math.sin(NOW[0] * 40))
        d.polygon(tf([(-80, -4), (-80 - fl, 0), (-80, 4)]), fill=A((255, 190, 90), a * 0.8))
    d.polygon(tf([(-14, -2), (-14 - 26 * asas, -4 - 4 * asas), (-22 - 30 * asas, -4 - 4 * asas), (-26, -2)]), fill=A(_sh(cor, 0.7), a))
    d.polygon(tf([(80, 0), (66, -8), (-80, -8), (-80, 8), (66, 8)]), fill=A(cor, a))
    d.polygon(tf([(80, 0), (70, -6), (70, 6)]), fill=A((60, 64, 70), a))
    d.polygon(tf([(-14, 2), (-14 - 26 * asas, 6 + 10 * asas), (-22 - 30 * asas, 6 + 10 * asas), (-26, 2)]), fill=A(_sh(cor, 0.85), a))
    for sy in (-1, 1): d.polygon(tf([(-64, 8 * sy), (-80, 18 * sy), (-84, 18 * sy), (-80, 8 * sy)]), fill=A(_sh(cor, 0.7), a))
    d.polygon(tf([(-40, 8), (-56, 14), (-60, 14), (-56, 8)]), fill=A((50, 54, 60), a))
    focus(-1, x, y, 200 * s, 60 * s)

def satelite(d, x, y, s=1.0, a=255):
    d.rectangle(P((x - 14 * s, y - 10 * s), (x + 14 * s, y + 10 * s)), fill=A((210, 200, 150), a))
    for sg in (-1, 1):
        xa, xb = sorted((x + sg * 18 * s, x + sg * 62 * s)); d.rectangle(P((xa, y - 7 * s), (xb, y + 7 * s)), fill=A((50, 80, 150), a))
        d.line(P((x + sg * 14 * s, y), (x + sg * 18 * s, y)), fill=A(GREY, a), width=2 * S)

def medidor_g(d, cx, cy, r, frac, marcas=(), a=255):
    """mostrador semicircular (0..1); marcas = [(frac, rótulo, cor)]"""
    d.arc(P((cx - r, cy - r), (cx + r, cy + r)), 180, 360, fill=A(LINE, a), width=4 * S)
    for f, txt, col in marcas:
        an = math.radians(180 + 180 * f)
        d.line(P((cx + (r - 14) * math.cos(an), cy + (r - 14) * math.sin(an)), (cx + (r + 6) * math.cos(an), cy + (r + 6) * math.sin(an))), fill=A(col, a), width=4 * S)
        label(d, cx + (r + 30) * math.cos(an), cy + (r + 30) * math.sin(an) - 8, txt, a / 255, 13, col)
    an = math.radians(180 + 180 * max(0, min(1, frac)))
    d.line(P((cx, cy), (cx + (r - 20) * math.cos(an), cy + (r - 20) * math.sin(an))), fill=A(WHITE, a), width=5 * S)
    d.ellipse(P((cx - 9, cy - 9), (cx + 9, cy + 9)), fill=A(GOLD, a))
