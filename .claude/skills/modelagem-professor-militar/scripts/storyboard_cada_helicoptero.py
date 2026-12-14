"""Storyboard: Cada Tipo de Helicóptero Militar (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (decola, pousa, atira, dobra, puxa, mergulha, reabastece, ejeta...).
Helicópteros detalhados em helis.py; voo por quadros-chave com kf()/voa() (o nariz baixa sozinho quando anda).
Fundo 'campo'/'pista': chão em y=560 (use G=640 para o primeiro plano). Fundo 'mar': linha d'água Y=548."""
import math, random
from kit import *
from helis import heli, downwash, cabo, tanque_voador, soldado_corda, VIDRO
from anim import Ator
from fuzis import _Pen
from storyboard_cada_caca import larga, bandeira, medidor, fly, tracer, morros
from storyboard_cada_navio import mover, oceano, faixa_mar, flag, calendario, cartao, coluna_agua, marinheiro
from storyboard_cada_missil import atirador, alvo_chao, laser
from armas import persegue, explosao_chao, cidade
from jets import caca, explosao, voo, missil, rastro
from blindados import blindado, poeira, caminhao
from navios import navio_g, torpedo, sonar

Y = 548
G = 640
BASE = {"apache": 40, "sabre": 42, "blackhawk": 42, "seahawk": 42, "pavehawk": 42, "chinook": 52, "mi26": 62, "caracal": 46,
        "kiowa": 30, "fennec": 30, "huey": 34, "ka52": 38, "osprey": 40, "valor": 40, "firescout": 32, "x2": 36}
NOITE = (44, 48, 52)

def solo(m, yg, s):
    """y do centro da fuselagem para o helicóptero apoiado no chão yg"""
    return yg - BASE[m] * s

def kf(t, pts, vira=1, curva=ease):
    """quadros-chave [(t, x, y), ...] -> (x, y, ang); o nariz baixa quando anda para a frente e sobe ao frear"""
    def pos(tt):
        if tt <= pts[0][0]: return pts[0][1], pts[0][2]
        for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
            if tt <= t1:
                k = curva((tt - t0) / (t1 - t0)) if t1 > t0 else 1.0
                return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        return pts[-1][1], pts[-1][2]
    x, y = pos(t); x2, _ = pos(t + 0.06)
    vx = (x2 - x) / 0.06 * vira
    return x, y, -max(-8.0, min(12.0, vx / 28))

def voa(d, t, pts, modelo, s=1.0, vira=1, bob=True, dang=0.0, **kw):
    x, y, ang = kf(t, pts, vira)
    if bob: y += 3 * s * math.sin(NOW[0] * 2.2 + pts[0][1] * 0.01)
    r = heli(d, x, y, s, modelo, vira=vira, ang=ang + dang, **kw)
    r["x"], r["y"], r["ang"] = x, y, ang
    return r

def arvores(d, x0, x1, y, s=1.0, seed=1, cor=(46, 74, 48), a=255):
    rnd = random.Random(seed); x = x0
    while x < x1:
        r = rnd.uniform(26, 42) * s; sw = 2 * math.sin(NOW[0] * 1.3 + x * 0.05)
        d.rectangle(P((x - 4 * s, y - r), (x + 4 * s, y)), fill=A((70, 54, 40), a))
        d.ellipse(P((x - r + sw, y - r * 2.4), (x + r + sw, y - r * 0.6)), fill=A(cor, a))
        d.ellipse(P((x - r * 0.6 + sw, y - r * 2.3), (x + r * 0.2 + sw, y - r * 1.5)), fill=A(tuple(min(255, c + 20) for c in cor), a))
        x += r * 1.25

def mata(d, y_topo, a=255, cor=(38, 66, 42)):
    """mata fechada que esconde o que está atrás (topo irregular em y_topo)"""
    d.rectangle(P((0, y_topo + 30), (1280, 720)), fill=A(cor, a))
    for i in range(34):
        x = i * 40 + 10 * math.sin(i * 2.1); r = 34 + 8 * math.sin(i * 1.7)
        sw = 1.5 * math.sin(NOW[0] * 1.2 + i)
        d.ellipse(P((x - r + sw, y_topo + 4 * math.sin(i * 3.3)), (x + r + sw, y_topo + 2 * r)), fill=A(cor, a))
        d.ellipse(P((x - r * 0.5 + sw, y_topo + 8), (x + r * 0.1 + sw, y_topo + r * 0.8)), fill=A(tuple(min(255, c + 22) for c in cor), a))

def jipe(d, x, y, s=1.0, a=255, vira=1, anda=0.0, cor=(96, 104, 72)):
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy, s, 0, vira, 0, a)
        p.poly(cor, (-74, -18), (-74, -46), (6, -48), (18, -74), (46, -74), (52, -48), (78, -42), (80, -18))
        p.rect(VIDRO, 22, -70, 44, -52); p.rect(tuple(int(c * 0.8) for c in cor), -70, -40, -40, -30)
        return {}
    ilustrar(d, (x - 110 * s, y - 100 * s, x + 110 * s, y + 10 * s), desenha, luz=0.15, sujeira=0.2)
    for dx in (-44, 50):
        cx = x + vira * dx * s; cy = y - 12 * s
        d.ellipse(P((cx - 15 * s, cy - 15 * s), (cx + 15 * s, cy + 15 * s)), fill=A((34, 34, 36), a))
        an = NOW[0] * 8 * anda
        d.line(P((cx - 9 * s * math.cos(an), cy - 9 * s * math.sin(an)), (cx + 9 * s * math.cos(an), cy + 9 * s * math.sin(an))), fill=A((120, 120, 120), a), width=max(1, int(2 * S)))
    focus(-1, x, y - 40 * s, 200 * s, 90 * s)

def obus(d, x, y, s=1.0, a=255):
    """canhão rebocado pendurado pelo ponto (x, y)"""
    c = (86, 96, 70)
    for dx, dy in ((-34, 34), (14, 30)): d.line(P((x, y), (x + dx * s, y + dy * s)), fill=A((30, 30, 30), a), width=max(1, int(2 * S)))
    d.line(P((x - 46 * s, y + 46 * s), (x + 70 * s, y + 18 * s)), fill=A(c, a), width=max(1, int(9 * s * S)))
    d.polygon(P((x - 36 * s, y + 32 * s), (x + 16 * s, y + 28 * s), (x + 20 * s, y + 54 * s), (x - 40 * s, y + 56 * s)), fill=A(c, a), outline=A((20, 22, 18), a))
    d.line(P((x - 36 * s, y + 50 * s), (x - 100 * s, y + 64 * s)), fill=A(c, a), width=max(1, int(7 * s * S)))
    for dx in (-24, 4): d.ellipse(P((x + (dx - 14) * s, y + 46 * s), (x + (dx + 14) * s, y + 74 * s)), fill=A((36, 36, 38), a))

def maca(d, x, y, s=1.0, a=255):
    """maca com ferido; (x, y) = centro, altura das mãos"""
    d.line(P((x - 70 * s, y), (x + 70 * s, y)), fill=A((90, 70, 50), a), width=max(1, int(4 * S)))
    d.rounded_rectangle(P((x - 50 * s, y - 12 * s), (x + 40 * s, y)), 5 * S, fill=A((96, 104, 76), a))
    d.ellipse(P((x + 34 * s, y - 16 * s), (x + 54 * s, y + 2 * s)), fill=A(SKIN, a))
    d.rectangle(P((x - 20 * s, y - 12 * s), (x - 4 * s, y - 2 * s)), fill=A((240, 240, 240), a))

def carregadores(d, t, t0, x0, x1, y, s=0.5, vel=130, farda=OLIVE):
    """dois soldados andando com uma maca entre eles"""
    sep = 150 * s
    for k in (0, 1):
        a_ = Ator(x0 + k * sep, y, s, farda=farda, arma=None)
        a_.acao(t0, "walk", ate=x1 + k * sep, vel=vel); a_.desenhar(d, t)
    xx = x0 + (x1 - x0) * max(0.0, min(1.0, (t - t0) * vel * s / max(1, abs(x1 - x0))))
    maca(d, xx + sep / 2, y - 92 * s, s * 1.3)

def paraquedas(d, x, y, s=1.0, a=255, cor=(224, 120, 40)):
    """paraquedas aberto; (x, y) = a pessoa pendurada"""
    sw = 4 * math.sin(NOW[0] * 1.5)
    d.chord(P((x - 50 * s + sw, y - 130 * s), (x + 50 * s + sw, y - 60 * s)), 180, 360, fill=A(cor, a))
    for k in (-1, -0.4, 0.4, 1): d.line(P((x + k * 48 * s + sw, y - 96 * s), (x, y - 26 * s)), fill=A((40, 40, 40), a), width=max(1, int(S)))
    d.ellipse(P((x - 7 * s, y - 34 * s), (x + 7 * s, y - 20 * s)), fill=A(SKIN, a))
    d.line(P((x, y - 20 * s), (x, y + 8 * s)), fill=A((220, 120, 40), a), width=max(1, int(7 * s * S)))
    d.line(P((x, y + 6 * s), (x - 6 * s, y + 24 * s)), fill=A((60, 60, 60), a), width=max(1, int(4 * s * S)))
    d.line(P((x, y + 6 * s), (x + 6 * s, y + 24 * s)), fill=A((60, 60, 60), a), width=max(1, int(4 * s * S)))

def painel(d, cx, cy, w, h, a=1.0, titulo=""):
    d.rounded_rectangle(P((cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)), 14 * S, fill=A((16, 26, 46), 235 * a), outline=A(LINE, 200 * a), width=2 * S)
    for i in range(1, 8): d.line(P((cx - w / 2 + i * w / 8, cy - h / 2), (cx - w / 2 + i * w / 8, cy + h / 2)), fill=A((60, 80, 110), 60 * a), width=S)
    for i in range(1, 5): d.line(P((cx - w / 2, cy - h / 2 + i * h / 5), (cx + w / 2, cy - h / 2 + i * h / 5)), fill=A((60, 80, 110), 60 * a), width=S)
    if titulo: label(d, cx, cy - h / 2 + 22, titulo, a, 15, GOLD)

def faiscas(d, t, t0, x, y, n=4, seed=1):
    """balas batendo na lataria"""
    rnd = random.Random(seed)
    for i in range(n):
        e = t - t0 - i * 0.18
        if 0 <= e < 0.12:
            starburst(d, x + rnd.uniform(-40, 40), y + rnd.uniform(-20, 20), 16, 230, (255, 230, 150), 8)

def heli_topo(d, cx, cy, s, yaw, fase, cauda=True, a=255, cor=(78, 86, 66), R=110):
    """helicóptero visto de cima (diagramas): yaw em graus (0 = nariz para cima)"""
    def rot(px, py):
        c, si = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        return cx + (px * c - py * si) * s, cy + (px * si + py * c) * s
    d.polygon(P(*[rot(*q) for q in ((-6, 20), (6, 20), (4, 130), (-4, 130))]), fill=A(cor, a))
    d.polygon(P(*[rot(*q) for q in ((-22, 120), (22, 120), (22, 128), (-22, 128))]), fill=A(cor, a))
    d.ellipse(P(rot(-26, -50), rot(26, 40)), fill=A(cor, a)) if abs(yaw) < 1 else d.polygon(P(*[rot(26 * math.cos(u * 0.39), -5 + 45 * math.sin(u * 0.39)) for u in range(16)]), fill=A(cor, a))
    d.polygon(P(*[rot(*q) for q in ((-14, -40), (14, -40), (10, -52), (-10, -52))]), fill=A(VIDRO, a))
    if cauda:
        tx, ty = rot(10, 126); r = 18 * s
        d.ellipse(P((tx - 4, ty - r), (tx + 4, ty + r)), fill=A((40, 44, 48), int(a * 0.5)))
    d.ellipse(P((cx - R * s, cy - R * s), (cx + R * s, cy + R * s)), fill=A((40, 44, 48), int(a * 0.22)))
    for k in range(4):
        th = fase + k * math.pi / 2
        d.line(P((cx, cy), (cx + R * s * math.cos(th), cy + R * s * math.sin(th))), fill=A((30, 32, 34), a), width=max(1, int(5 * s * S)))
    d.ellipse(P((cx - 7 * s, cy - 7 * s), (cx + 7 * s, cy + 7 * s)), fill=A((70, 72, 74), a))

def giro(d, cx, cy, r, t, sentido=1, cor=GOLD, a=255):
    """seta circular girando"""
    an0 = (NOW[0] * 140 * sentido) % 360
    d.arc(P((cx - r, cy - r), (cx + r, cy + r)), an0, an0 + 250, fill=A(cor, a), width=4 * S)
    e = math.radians(an0 + (250 if sentido > 0 else 0)); tx, ty = cx + r * math.cos(e), cy + r * math.sin(e)
    dx, dy = -math.sin(e) * sentido, math.cos(e) * sentido
    d.polygon(P((tx + dx * 14, ty + dy * 14), (tx - dy * 8, ty + dx * 8), (tx + dy * 8, ty - dx * 8)), fill=A(cor, a))

def selo_br(d, t, t0, x=1160, y=90):
    bandeira(d, x, y, None, 90, 60, int(255 * ramp(t, t0)), br=True)

# ---------------- adesivos (capa de cada item) ----------------
def _st(m, s=1.6, **k):
    def f(d):
        NOW[0] = 0.4; heli(d, 640, 400, s, m, rotor=0.25, **k)
    return f
st1 = _st("apache", 1.9, foguetes=1); st2 = _st("blackhawk", 1.9, portas=0.6); st3 = _st("chinook", 1.6); st4 = _st("seahawk", 1.9)
st5 = _st("kiowa", 2.2); st6 = _st("pavehawk", 1.8); st7 = _st("blackhawk", 1.9, cor=NOITE); st8 = _st("huey", 2.0, cruz=1)
st9 = _st("ka52", 2.0); st10 = _st("osprey", 1.8, nacela=45); st11 = _st("firescout", 2.4); st12 = _st("x2", 2.2)

# =============== 01 ATAQUE ===============
@larga
def a1(im, d, t, Wd):
    td = Wd("destruir alvos"); tc = Wd("canhao foguetes"); tm = Wd("anti tank"); te = Wd("nenhum espaco")
    r = voa(d, t, [(0, -260, 250), (3.0, 330, 300), (te + 2, 380, 290)], "apache", 1.05, foguetes=1, canhao=-24)
    alvos = [(820, G), (1000, G - 30), (1170, G + 10)]
    for i, (x, y) in enumerate(alvos):
        hit = (tc + 0.5, tc + 1.6, tm + 1.6)[i]
        blindado(d, x, y, 0.42, "t90", vira=-1, dano=ramp(t, hit, 0.4) if t > hit else 0)
    if t > tc - 0.1: tracer(d, t, tc - 0.1, *r["canhao"], n=7, cad=0.08, vel=1500, ang=-14, alcance=560)
    if t > tc + 0.5: explosao_chao(d, t, tc + 0.5, 820, G - 10, 50)
    persegue(d, t, tc + 0.6, 1.0, r["trilho"], (1000, G - 60), 0.5, 55)
    persegue(d, t, tm + 0.4, 1.2, r["trilho"], (1170, G - 30), 0.6, 60, curva=0.3)
    tag(d, t, td, 640, 90, "FEITO PARA DESTRUIR ALVOS NO CHÃO", RED)
    callout(d, t, tc, r["canhao"][0], r["canhao"][1], r["canhao"][0] + 40, 470, "CANHÃO")
    callout(d, t, tc + 0.6, r["trilho"][0], r["trilho"][1], r["trilho"][0] - 160, 470, "FOGUETES")
    label(d, 640, 150, "MÍSSEIS ANTITANQUE", ramp(t, tm), 18, GOLD)
    if t > te:
        d.rounded_rectangle(P((r["porta"][0] - 40, r["porta"][1] - 22), (r["porta"][0] + 10, r["porta"][1] + 10)), 6 * S, outline=A(RED, 230), width=3 * S)
        xmark(d, t, te + 0.3, r["porta"][0] - 15, r["porta"][1] - 60, 22)
        label(d, r["porta"][0] - 15, r["porta"][1] - 100, "QUASE SEM CARGA", ramp(t, te), 15, RED)

def a2(im, d, t, Wd):
    ta = Wd("o atirador senta"); tp = Wd("piloto atras"); th = Wd("um pouco mais alto")
    x = mover(t, 0, 2.0, 900, 620)
    r = heli(d, x, 360 + 4 * math.sin(NOW[0] * 2), 1.7, "apache", foguetes=1, canhao=-14)
    nx, ny = r["nariz"]
    callout(d, t, ta, nx - 40, ny - 36, nx + 40, 200, "ATIRADOR NA FRENTE")
    callout(d, t, tp, nx - 110, ny - 70, nx - 200, 150, "PILOTO ATRÁS", GOLD)
    if t > th:
        k = ramp(t, th, 0.6)
        d.line(P((nx - 120, ny - 66), (nx + 10, ny - 66)), fill=A(GOLD, 230 * k), width=2 * S)
        arrow(d, t, th, nx + 20, ny - 40, nx + 20, ny - 66, GOLD, 3)
        label(d, nx + 120, ny - 60, "MAIS ALTO: OS DOIS ENXERGAM", k, 15, GOLD)
    tag(d, t, 0.2, 640, 90, "AH-64 APACHE · EUA", (30, 60, 130))
    flag(d, 1120, 160, "eua", 80, 52, int(255 * ramp(t, 0.4)))

@larga
def a3(im, d, t, Wd):
    ts = Wd("a2 sabre"); t10 = Wd("a partir de 2010"); tf = Wd("fronteira da amazonia"); t8 = Wd("oito soldados")
    morros(d, 0.0, 200)
    tl = t8 - 2.6
    r = voa(d, t, [(0, -300, 280), (3.2, 420, 330), (tl, 640, 360), (tl + 1.8, 640, solo("sabre", G - 30, 0.95))], "sabre", 0.95)
    arvores(d, -20, 1300, 720, 1.4, seed=3)
    if t > tl + 1.6: downwash(d, 640, G - 26, 0.8, 1 - ramp(t, t8 + 2, 1))
    for i in range(8):
        t0 = t8 + 0.15 + i * 0.22
        if t > t0:
            a_ = Ator(r["porta"][0], G - 24, 0.42, farda=(72, 84, 60)); a_.acao(t0, "run", ate=r["porta"][0] - 200 - i * 70, vel=260); a_.desenhar(d, t)
    selo_br(d, t, 0.3)
    numcard(d, t, t10, 220, 160, "2010", "AH-2 SABRE (Mi-35) NA FAB", 300)
    tag(d, t, tf, 640, 90, "VIGIANDO A FRONTEIRA DA AMAZÔNIA", (40, 110, 60))
    numcard(d, t, t8, 1080, 130, "ATÉ 8", "SOLDADOS A BORDO", 240)

def a4(im, d, t, Wd):
    t30 = Wd("30 milimetros"); tv = Wd("vira a cabeca"); tap = Wd("apontando para onde")
    seq = [(0, -10), (tv, -40), (tv + 1.2, 6), (tv + 2.4, -28), (tap + 0.8, -52)]
    yaw = seq[0][1]
    for (t0, a0), (t1, a1_) in zip(seq, seq[1:]):
        if t >= t0: yaw = a0 + (a1_ - a0) * ease(min(1, (t - t0) / max(0.3, (t1 - t0) * 0.5)))
    r = heli(d, 560, 330, 1.9, "apache", canhao=yaw, rotor=0.6)
    bx, by = r["canhao"]
    # cabeça do atirador (detalhe) que manda no canhão
    cx, cy, rr = 1080, 200, 92
    d.ellipse(P((cx - rr, cy - rr), (cx + rr, cy + rr)), fill=(20, 30, 52, 235), outline=GOLD + (230,), width=3 * S)
    an = math.radians(yaw)
    d.ellipse(P((cx - 30, cy - 34), (cx + 30, cy + 30)), fill=SKIN + (255,))
    d.chord(P((cx - 36, cy - 44), (cx + 36, cy + 22)), 160, 380, fill=(64, 70, 58, 255))
    ex, ey = cx + 24 * math.cos(an), cy - 6 - 24 * math.sin(an)
    d.ellipse(P((ex - 10, ey - 10), (ex + 10, ey + 10)), fill=(60, 120, 170, 255), outline=(20, 20, 20, 255), width=2 * S)
    d.line(P((ex, ey), (ex + 70 * math.cos(an), ey - 70 * math.sin(an))), fill=(255, 220, 120, 200), width=2 * S)
    label(d, cx, cy + rr + 22, "O CAPACETE MANDA", ramp(t, Wd("obedece ao capacete")), 15, GOLD)
    if t > tv:
        L = 900
        d.line(P((bx, by), (bx + L * math.cos(an), by - L * math.sin(an))), fill=(255, 220, 120, int(120 * ramp(t, tv))), width=2 * S)
    if t > tap + 1.0: tracer(d, t, tap + 1.0, bx, by, n=6, cad=0.08, vel=1500, ang=yaw, alcance=700)
    numcard(d, t, t30, 220, 160, "30 MM", "CANHÃO M230", 220)
    tag(d, t, tv, 560, 640, "ELE VIRA A CABEÇA, O CANHÃO VIRA JUNTO", RED)

@larga
def a5(im, d, t, Wd):
    tp = Wd("portatil barato"); tm = Wd("dezenas de milhoes"); tf = Wd("o tanque que voa")
    r = voa(d, t, [(0, 1400, 420), (3.0, 660, 450)], "apache", 0.9, vira=-1, dano=ramp(t, tp + 2.2, 0.6) if t > tp + 2.2 else 0)
    arvores(d, -20, 1300, 720, 1.2, seed=5)
    boca = atirador(d, t, 230, 690, 0.55, tp - 0.4, tp + 0.4)
    if t > tp + 0.4:
        persegue(d, t, tp + 0.4, 1.8, boca, lambda tt: (r["x"], r["y"]), 0.45, 70, curva=0.2)
    tag(d, t, 0.3, 640, 90, "BAIXO E DEVAGAR PERTO DO INIMIGO", RED)
    numcard(d, t, tp, 220, 200, "US$ ~100 MIL", "MÍSSIL DE OMBRO", 260)
    numcard(d, t, tm, 1060, 200, "US$ DEZENAS", "DE MILHÕES", 260)
    bigtext(d, t, tf, 640, 160, "O TANQUE QUE VOA", 46)

# =============== 02 UTILITÁRIO ===============
@larga
def b1(im, d, t, Wd):
    ts = Wd("leva soldados"); tc = Wd("carga feridos"); tm = Wd("metralhadoras nas portas")
    yh = solo("blackhawk", G - 20, 1.0)
    r = voa(d, t, [(0, -260, 220), (ts - 0.2, 560, yh), (tm - 0.3, 560, yh), (tm + 1.2, 640, 300)], "blackhawk", 1.0,
            portas=ramp(t, ts - 0.4, 0.5))
    if r["y"] > yh - 60: downwash(d, r["x"], G - 14, 1.0, 1.0)
    px = r["porta"][0]
    for i in range(4):
        t0 = ts + 0.1 + i * 0.25
        if t > t0 and t < tm:
            a_ = Ator(px + 20, G - 14, 0.5); a_.acao(t0, "run", ate=1250 + i * 60, vel=300); a_.desenhar(d, t)
    if tc < t < tm:
        for i in range(3):
            b = ramp(t, tc + i * 0.3, 0.4)
            if b > 0: d.rectangle(P((px - 120 - i * 44, G - 14 - 36 * b), (px - 84 - i * 44, G - 14)), fill=(170, 140, 80, 255), outline=(40, 30, 20, 255), width=2 * S)
        carregadores(d, t, tc + 0.5, 60, px - 200, G - 14, 0.45)
    if t > tm:
        tracer(d, t, tm + 0.5, r["porta"][0] + 10, r["porta"][1] + 10, n=9, cad=0.07, vel=1300, ang=-30, alcance=500)
        callout(d, t, tm, r["porta"][0], r["porta"][1], r["porta"][0] + 140, 140, "METRALHADORA NA PORTA")
    label(d, 640, 120, "SOLDADOS · CARGA · FERIDOS · SUPRIMENTOS", ramp(t, ts), 18, GOLD)

def b2(im, d, t, Wd):
    t11 = Wd("11 soldados"); tm = Wd("mogadicio em 1993")
    if t < tm:
        r = heli(d, mover(t, 0, 2.2, -200, 560), 330 + 4 * math.sin(NOW[0] * 2), 1.5, "blackhawk", portas=0.7)
        tag(d, t, 0.2, 640, 90, "UH-60 BLACK HAWK · EUA", (30, 60, 130))
        for i in range(11):
            p = pop(ramp(t, t11 + i * 0.09, 0.3))
            if p > 0:
                cx = 640 + (i - 5) * 64
                Ator(cx, 640, 0.36 * p, arma="fuzil").desenhar(d, t)
        label(d, 640, 690, "11 SOLDADOS EQUIPADOS", ramp(t, t11 + 1.0), 18, GOLD)
    else:
        e = t - tm
        cidade(d, 600, 255, 0, 1280, 9, (60, 56, 52))
        hx_, hy_ = 640 + 160 * math.sin(e * 0.6), 300 + 20 * math.sin(e * 1.3)
        r = heli(d, hx_, hy_, 0.8, "blackhawk", portas=0.7,
                 dano=ramp(t, tm + 2.2, 0.5) if t > tm + 2.2 else 0)
        if e > 0.8:
            u = min(1, (e - 0.8) / 1.4)
            gx, gy = 220 + (hx_ - 220) * u, 600 + (hy_ - 600) * u
            if u < 1: rpg(d, gx, gy, 0.5, fly=1.0); smoke(d, gx - 20, gy + 10, 14, 140, seed=4)
            else: explosao(d, t, tm + 2.2, hx_, hy_, 50)
        numcard(d, t, tm, 640, 110, "1993", "BATALHA DE MOGADÍCIO", 300)

@larga
def b3(im, d, t, Wd):
    ta = Wd("na amazonia"); te = Wd("estrada nenhuma")
    selva = (34, 70, 44)
    d.rectangle(P((0, 560), (1280, 720)), fill=selva + (255,))
    for i in range(3):
        r = voa(d, t, [(0, -300 - i * 220, 260 + i * 40), (7.0, 1500 - i * 220, 230 + i * 40)], "blackhawk", 0.55 - i * 0.05)
    arvores(d, -20, 1300, 720, 1.5, seed=7, cor=(40, 80, 46))
    selo_br(d, t, 0.3)
    tag(d, t, ta, 640, 90, "EXÉRCITO E FAB NA AMAZÔNIA", (40, 110, 60))
    if t > te:
        k = ramp(t, te, 0.5)
        d.rounded_rectangle(P((520, 600), (760, 680)), 10 * S, fill=(20, 30, 52, int(230 * k)))
        d.line(P((560, 660), (720, 620)), fill=(150, 140, 120, int(255 * k)), width=10 * S)
        xmark(d, t, te + 0.2, 640, 640, 30)
        label(d, 640, 580, "SEM ESTRADA", k, 18, RED)

def b4(im, d, t, Wd):
    tl = Wd("lider indigena"); tt = Wd("tradicao de batizar")
    nomes = (("APACHE", "apache", 0.55), ("CHINOOK", "chinook", 0.45), ("KIOWA", "kiowa", 0.6), ("BLACK HAWK", "blackhawk", 0.55))
    tn = Wd("como a pache")
    if t < tn:
        heli(d, mover(t, 0, 2.0, -200, 640), 300 + 4 * math.sin(NOW[0] * 2), 1.2, "blackhawk")
        numcard(d, t, tl, 640, 560, "BLACK HAWK", "LÍDER INDÍGENA AMERICANO", 360)
        label(d, 640, 120, "TRADIÇÃO DO EXÉRCITO DOS EUA", ramp(t, tt), 18, GOLD)
    else:
        for i, (nome, m, s) in enumerate(nomes):
            t0 = tn + i * 0.55; k = ramp(t, t0, 0.5)
            if k <= 0: continue
            cx = 200 + i * 290
            heli(d, cx, 340 - 40 * (1 - k) + 4 * math.sin(NOW[0] * 2 + i), s, m, a=int(255 * k))
            cartao(d, cx, 500, 230, 60, k)
            label(d, cx, 490, nome, k, 20, GOLD)
        tag(d, t, tn, 640, 90, "NOMES DE POVOS E LÍDERES INDÍGENAS", (120, 80, 40))

@larga
def b5(im, d, t, Wd):
    tl = Wd("mais lento que um aviao"); tg = Wd("gasta muito combustivel"); tr = Wd("parar para arreabastecer")
    xp = 1000
    r = voa(d, t, [(0, -200, 260), (tr - 0.2, 560, 280), (tr + 1.6, xp - 150, solo("blackhawk", G - 10, 0.8))], "blackhawk", 0.8)
    if t > tl: fly(d, t, tl, 1.4, (-200, 140), (1500, 120), "f5", 0.6, chama=1)
    if t > tl + 0.3: label(d, 640, 80, "UM AVIÃO PASSA VOANDO", ramp(t, tl + 0.3), 16, GOLD)
    comb = 1.0 - 0.75 * ramp(t, tg, 2.0)
    if t > tr + 2.0: comb = min(1.0, 0.25 + 0.75 * ramp(t, tr + 2.0, 2.0))
    medidor(d, 900, 160, 300, comb, "COMBUSTÍVEL", (90, 200, 110) if comb > 0.4 else RED, int(255 * ramp(t, tg)))
    if t > tr: caminhao(d, xp + 60, G, 0.7, "tanque", vira=-1)
    if t > tr + 1.5:
        d.line(P((xp - 10, G - 30), (r["x"], r["y"] + 10)), fill=(30, 30, 30, 255), width=3 * S)
        downwash(d, r["x"], G - 6, 0.6, 0.5)
    tag(d, t, tr, 640, 420, "PRECISA PARAR PARA REABASTECER", RED)

# =============== 03 TRANSPORTE PESADO ===============
@larga
def c1(im, d, t, Wd):
    ts = Wd("dezenas de soldados"); tj = Wd("um jeep"); tc = Wd("canhao pendurado")
    yh = solo("chinook", G, 1.05)
    rampa = ramp(t, 0.3, 0.8) * (1 - ramp(t, tc - 0.5, 0.5))
    r = voa(d, t, [(0, 640, yh), (tc - 0.1, 640, yh), (tc + 1.4, 960, 330), (tc + 2.4, 980, 330), (tc + 6.5, 1700, 200)], "chinook", 1.05, rampa=rampa,
            rotor=0.4 + 0.6 * ramp(t, tc - 1.0, 0.8), bob=False)
    rx, ry = r["rampa"]
    for i in range(7):
        t0 = ts + i * 0.2; x0 = 60 - i * 55; rx0 = 640 - 200 * 1.05
        if t0 < t < min(tc - 0.3, t0 + (rx0 - x0) / (380 * 0.48) + 0.3):
            a_ = Ator(x0, G, 0.48); a_.acao(t0, "run", ate=rx0, vel=380); a_.desenhar(d, t)
    if tj - 0.2 < t < tc:
        xj = mover(t, tj, 2.0, -160, rx + 40, ease)
        if xj < rx + 30: jipe(d, xj, G, 0.6, anda=1)
    g = r["gancho"]
    preso = t > tc + 1.9
    ox, oy = (g[0], min(G - 74, g[1] + 200)) if preso else (1000, G - 74)
    if t > tc + 1.3: d.line(P(g, (ox, oy) if preso else (g[0], g[1] + (oy - g[1]) * ramp(t, tc + 1.3, 0.6))), fill=(30, 30, 30, 255), width=2 * S)
    obus(d, ox, oy, 0.9)
    if r["y"] > yh - 100: downwash(d, r["x"], G, 1.1, 0.8)
    label(d, 640, 110, "DEZENAS DE SOLDADOS", ramp(t, ts), 18, GOLD)
    label(d, 640, 140, "UM JIPE NA CABINE", ramp(t, tj), 18, GOLD)
    tag(d, t, tc, 640, 80, "OU UM CANHÃO PENDURADO EMBAIXO", (30, 60, 130))

def c2(im, d, t, Wd):
    t2 = Wd("dois rotores"); t62 = Wd("desde 1962"); tf = Wd("continua sendo fabricado")
    r = heli(d, mover(t, 0, 2.2, 1500, 620), 350 + 4 * math.sin(NOW[0] * 2), 1.45, "chinook", vira=1)
    tag(d, t, 0.2, 640, 90, "CH-47 CHINOOK · EUA", (30, 60, 130))
    if t > t2:
        for c in ("cubo", "cubo2"):
            if c in r: giro(d, r[c][0], r[c][1] - 20, 40, t, 1 if c == "cubo" else -1, GOLD, int(255 * ramp(t, t2)))
        label(d, 640, 150, "UM ROTOR NA FRENTE, OUTRO ATRÁS", ramp(t, t2), 18, GOLD)
    numcard(d, t, t62, 220, 580, "1962", "EM SERVIÇO DESDE", 220)
    if t > tf: check(d, t, tf, 1060, 580, 32); label(d, 1060, 630, "AINDA EM PRODUÇÃO", ramp(t, tf), 16, GOLD)

@larga
def c3(im, d, t, Wd):
    tm = Wd("o maior das nossas"); ti = Wd("elibras em itajuba"); tf = Wd("o exercito a marinha")
    r = voa(d, t, [(0, -260, 300), (2.4, 560, 320), (ti + 1.5, 560, 330)], "caracal", 1.15)
    selo_br(d, t, 0.2)
    xmark(d, t, 0.3, 160, 130, 26); label(d, 160, 180, "NADA DO TAMANHO DO CHINOOK", ramp(t, 0.3), 14, RED)
    numcard(d, t, tm, 640, 110, "H225M CARACAL", "O MAIOR DAS NOSSAS FORÇAS", 360)
    numcard(d, t, ti, 1060, 300, "HELIBRAS", "ITAJUBÁ · MG", 240)
    for i, (txt, cor) in enumerate((("EXÉRCITO", (90, 110, 70)), ("MARINHA", (40, 70, 130)), ("FORÇA AÉREA", (60, 100, 160)))):
        p = pop(ramp(t, tf + i * 0.35, 0.3))
        if p > 0: pill(d, t, tf + i * 0.35, 330 + i * 310, 640, txt, cor)

@larga
def c4(im, d, t, Wd):
    tr = Wd("russo mi 26"); t02 = Wd("em 2002"); tl = Wd("levantou"); tp = Wd("levou lhe pendurado")
    pts = [(0, -400, 200), (tl - 0.3, 330, 230), (tl + 1.2, 330, 200), (tp + 7.5, 1500, 190)]
    r = voa(d, t, pts, "mi26", 0.62)
    morros(d, 0.2 * t, 255)
    g = r["gancho"]
    chx, chy = 340, G - 22
    if t > tl - 0.3:
        u = ramp(t, tl, 1.0)
        ponta = cabo(d, g, 70 + (chy - 50 - g[1] - 70) * (1 - u), 1.0, balanco=0.5 * u)
        heli(d, ponta[0], ponta[1] + 50 * 0.5, 0.42, "chinook", rotor=0, cor=(96, 100, 80), ang=4 * math.sin(NOW[0] * 1.1), dano=0)
    else:
        heli(d, chx, chy - 26, 0.42, "chinook", rotor=0, cor=(96, 100, 80), ang=-6)
        smoke(d, chx, chy - 60, 26, 100, seed=2)
    label(d, 340, G + 40, "CHINOOK QUEBRADO", ramp(t, Wd("chinuque americano")) * (1 - ramp(t, tl + 0.5)), 15, RED)
    numcard(d, t, tr, 640, 110, "Mi-26", "O MAIOR EM PRODUÇÃO · RÚSSIA", 330)
    flag(d, 900, 110, "russia", 60, 40, int(255 * ramp(t, tr)))
    numcard(d, t, t02, 1100, 260, "2002", "AFEGANISTÃO", 220)

@larga
def c5(im, d, t, Wd):
    ta = Wd("alvo enorme"); tp = Wd("levanta tanta poeira"); ts = Wd("sem enxergar o chao"); tg = Wd("o guindaste que voa")
    r = voa(d, t, [(0, 640, 260), (tp, 640, 330), (ts + 1.5, 640, solo("chinook", G, 1.1))], "chinook", 1.1)
    if t > ta and t < tp:
        k = ramp(t, ta)
        d.ellipse(P((r["x"] - 260, r["y"] - 150), (r["x"] + 260, r["y"] + 110)), outline=(220, 60, 60, int(220 * k)), width=3 * S)
        d.line(P((r["x"] - 280, r["y"] - 20), (r["x"] + 280, r["y"] - 20)), fill=(220, 60, 60, int(200 * k)), width=2 * S)
        label(d, r["x"], r["y"] - 180, "ENORME · LENTO · BARULHENTO", k, 18, RED)
    if t > tp:
        k = ramp(t, tp, 2.2)
        for i in range(16):
            ang = i * 0.7 + NOW[0] * 0.4; rr = (200 + 360 * k) * (0.5 + 0.5 * ((i * 37) % 10) / 10)
            smoke(d, 640 + math.cos(ang) * rr, G - 40 - abs(math.sin(ang)) * 200 * k, 70 + 90 * k, int(200 * k), seed=i, col=(176, 156, 120))
        downwash(d, 640, G, 1.4, 1.0)
    tag(d, t, ts, 640, 120, "POUSA SEM ENXERGAR O CHÃO", RED)
    bigtext(d, t, tg, 640, 640, "O GUINDASTE QUE VOA", 44)

# =============== 04 NAVAL ===============
@larga
def d1(im, d, t, Wd):
    ts = Wd("cacar submarinos"); tn = Wd("atacar navios"); th = Wd("alem do horizonte")
    nav = navio_g(d, 860, Y, 1.25, "fragata", anda=0.3)
    hx, hy = nav["heli"]; s = 0.42
    yd = hy - BASE["seahawk"] * s
    subx, suby = 260, 650
    navio_g(d, subx, suby, 0.32, "submarino", anda=0.4, a=255)
    oceano(d, a=170)
    r = voa(d, t, [(0, hx, yd), (0.5, hx, yd), (2.0, hx - 60, yd - 140), (ts, 420, 330), (tn, 420, 330), (th + 3, 560, 300)], "seahawk", s,
            rotor=0.3 + 0.7 * ramp(t, 0.1, 0.4))
    # torpedo: cai, entra na água e corre até o submarino
    if t > ts + 0.3:
        e = t - ts - 0.3
        if e < 0.8: torpedo(d, 420, 350 + (Y - 350) * e / 0.8, 0.7, -1)
        elif e < 2.8:
            u = (e - 0.8) / 2.0; torpedo(d, 420 - (420 - subx - 40) * u, Y + 20 + (suby - Y - 20) * u, 0.7, -1)
            if e < 1.0: coluna_agua(d, t, ts + 1.1, 420, Y, 0.5)
        elif e < 4.4:
            coluna_agua(d, t, ts + 3.1, subx, Y, 1.0); explosao(d, t, ts + 3.1, subx, suby - 10, 50)
    if t > tn: persegue(d, t, tn + 0.3, 1.6, r["trilho"], (1300, 470), 0.5, 0, curva=0.15, explode=False)
    if t > th + 1.4:
        k = ramp(t, th + 1.4, 0.3) * (1 - ramp(t, th + 2.2, 0.8))
        glow(d, 1250, 470, 80, int(240 * k)); label(d, 1150, 430, "ALÉM DO HORIZONTE", ramp(t, th), 16, GOLD)
    label(d, 640, 90, "CAÇA SUBMARINOS", ramp(t, ts), 20, GOLD)

def d2(im, d, t, Wd):
    tc = Wd("caber no hangar"); td = Wd("dobra as pas")
    # hangar à direita
    d.rectangle(P((860, 180), (1280, 600)), fill=(48, 56, 66, 255)); d.rectangle(P((880, 200), (1280, 600)), fill=(28, 34, 42, 255))
    d.rectangle(P((0, 600), (1280, 720)), fill=(84, 90, 96, 255))
    for i in range(0, 1280, 80): d.line(P((i, 640), (i + 40, 640)), fill=(230, 210, 80, 200), width=3 * S)
    dob = ramp(t, td, 1.8)
    xh = 420 + 620 * ramp(t, td + 2.4, 2.6)
    r = heli(d, xh, solo("seahawk", 600, 1.15), 1.15, "seahawk", rotor=0 if t > td else 0.15, dobra=dob, num="SEAHAWK")
    k = ramp(t, td + 4.4, 0.8)
    if k > 0: d.rectangle(P((880, 200), (1280, 200 + 400 * k)), fill=(60, 68, 78, 255))
    d.rectangle(P((860, 180), (880, 600)), fill=(48, 56, 66, 255))
    tag(d, t, 0.2, 640, 90, "MH-60 SEAHAWK · EUA", (30, 60, 130))
    label(d, 1070, 160, "HANGAR", ramp(t, tc), 18, GOLD)
    callout(d, t, td, r["cubo"][0] - 40, r["cubo"][1], r["cubo"][0] - 160, 200, "PÁS DOBRADAS")
    callout(d, t, td + 1.0, r["cauda"][0], r["cauda"][1], r["cauda"][0] - 40, 520, "CAUDA DOBRADA")

@larga
def d3(im, d, t, Wd):
    tn = Wd("recebeu o nome")
    nav = navio_g(d, 760, Y, 1.0, "fragata", num="F40", anda=0.5)
    oceano(d)
    r = voa(d, t, [(0, -200, 260), (2.6, 420, 300), (6.0, 460, 290)], "seahawk", 0.8, num="SH-16")
    selo_br(d, t, 0.2)
    tag(d, t, 0.3, 640, 90, "MARINHA DO BRASIL", (30, 60, 130))
    numcard(d, t, tn, 1040, 220, "SH-16", "O SEAHAWK BRASILEIRO", 260)
    callout(d, t, tn + 0.5, r["cauda"][0] + 60, r["cauda"][1] + 30, r["cauda"][0] + 20, 450, "SH-16")

@larga
def d4(im, d, t, Wd):
    tc = Wd("descem um cabo"); tp = Wd("preso ao conves"); tu = Wd("puxa o helicoptero"); tt = Wd("trava ele")
    ang_n = 3.5 * math.sin(NOW[0] * 1.6)
    nav = navio_g(d, 760, Y, 1.5, "fragata", ang=ang_n, balanco=False)
    oceano(d)
    for i in range(6):
        x = (i * 230 + NOW[0] * 60) % 1400 - 60
        d.arc(P((x, Y - 16), (x + 120, Y + 14)), 200, 340, fill=(235, 242, 248, 200), width=3 * S)
    hx, hy = nav["heli"]; s = 0.55
    yd = hy - BASE["seahawk"] * s
    yy = mover(t, tu, 2.2, yd - 150, yd) if t > tu else yd - 150
    r = heli(d, hx + (0 if t > tu else 10 * math.sin(NOW[0] * 1.1)), yy + (3 * math.sin(NOW[0] * 2) if t < tu + 2.2 else 0), s, "seahawk",
             ang=(ang_n if t > tu + 2.2 else 0))
    if t > tc:
        g = r["gancho"]; L = (hy - g[1]) * ramp(t, tc, 1.0)
        d.line(P(g, (g[0], g[1] + L)), fill=(240, 200, 60, 255), width=3 * S)
        if t > tp: d.ellipse(P((g[0] - 8, hy - 6), (g[0] + 8, hy + 6)), fill=(240, 200, 60, 255))
    if t > tu: arrow(d, t, tu, hx + 90, yd - 140, hx + 90, yd - 40, GOLD, 4)
    if t > tt:
        d.rounded_rectangle(P((hx - 40, hy - 10), (hx + 40, hy + 6)), 4 * S, fill=(200, 60, 60, int(255 * ramp(t, tt))))
        label(d, hx, hy + 40, "TRAVADO", ramp(t, tt), 16, RED)
    tag(d, t, 0.2, 640, 90, "NAVIO BALANÇANDO, MAR AGITADO", RED)
    label(d, 640, 140, "O NAVIO PUXA O HELICÓPTERO PELO CABO", ramp(t, tu), 18, GOLD)

@larga
def d5(im, d, t, Wd):
    tm = Wd("mergulha um sonar")
    subx = mover(t, 0, 9, 1300, 900)
    navio_g(d, subx, 660, 0.34, "submarino", vira=-1, anda=0.4)
    oceano(d, a=160)
    r = voa(d, t, [(0, -200, 260), (tm - 0.4, 400, 300)], "seahawk", 0.7)
    downwash(d, 400, Y, 0.8, 1.0 if t > tm - 0.6 else 0, agua=True)
    if t > tm:
        L = (640 - r["gancho"][1]) * ramp(t, tm, 1.4)
        ponta = cabo(d, r["gancho"], L, 1.0)
        d.rounded_rectangle(P((ponta[0] - 8, ponta[1] - 4), (ponta[0] + 8, ponta[1] + 22)), 4 * S, fill=(220, 190, 60, 255))
        if t > tm + 1.5:
            sonar(d, ponta[0] + 10, ponta[1] + 10, t, 1.0, vira=1, abre=50)
            label(d, subx, 610, "ACHOU!", ramp(t, tm + 3.0), 18, GOLD)
    label(d, 640, 90, "PARADO NO AR, SONAR NA ÁGUA", ramp(t, tm), 20, GOLD)

@larga
def d6(im, d, t, Wd):
    tu = Wd("um ou dois"); tb = Wd("mar muito bravo"); tn = Wd("simplesmente nao decola"); tf = Wd("o cacador que mora")
    bravo = ramp(t, tb, 1.5)
    ang_n = (0.8 + 5 * bravo) * math.sin(NOW[0] * 1.5)
    nav = navio_g(d, 640, Y, 1.4, "fragata", ang=ang_n, balanco=False)
    hx, hy = nav["heli"]; s = 0.5
    heli(d, hx, hy - BASE["seahawk"] * s, s, "seahawk", rotor=0.25 if t < tb else 0, ang=ang_n, dobra=ramp(t, tn, 1.0))
    oceano(d)
    for i in range(int(4 + 8 * bravo)):
        x = (i * 160 + NOW[0] * (60 + 200 * bravo)) % 1400 - 80; h = 10 + 50 * bravo
        d.polygon(P((x - 20, Y + 6), (x + 30, Y - h * 0.7), (x + 56, Y - h), (x + 70, Y - h * 0.8), (x + 120, Y + 6)), fill=(36, 80, 116, 255))
        d.arc(P((x + 20, Y - h - 6), (x + 92, Y - h + 26)), 180, 330, fill=(230, 240, 248, int(120 + 120 * bravo)), width=4 * S)
    if bravo > 0:
        for i in range(30):
            x = (i * 53 + NOW[0] * 400) % 1300; y0 = (i * 97 + NOW[0] * 700) % 720
            d.line(P((x, y0), (x - 10, y0 + 30)), fill=(200, 220, 240, int(120 * bravo)), width=S)
    numcard(d, t, tu, 220, 140, "1 OU 2", "HELICÓPTEROS POR NAVIO", 260)
    if t > tn: xmark(d, t, tn, hx, hy - 90, 30); label(d, hx, hy - 140, "NÃO DECOLA", ramp(t, tn), 18, RED)
    bigtext(d, t, tf, 640, 660, "O CAÇADOR QUE MORA NO NAVIO", 38)

# =============== 05 RECONHECIMENTO ===============
@larga
def e1(im, d, t, Wd):
    ti = Wd("onde esta o inimigo"); tl = Wd("leve agil"); tv = Wd("dificil de ver")
    for i, x in enumerate((900, 1080)): blindado(d, x, G - 10 + i * 20, 0.38, "t90", vira=-1, anda=0.3)
    r = voa(d, t, [(0, -200, 300), (2.0, 330, 340), (3.0, 360, 330), (tl, 340, 360), (tl + 1.0, 450, 300), (tl + 2.0, 380, 380), (tv + 2, 420, 340)], "kiowa", 0.95)
    if t > ti:
        k = ramp(t, ti, 0.6)
        d.polygon(P(r["bola"], (1180, G - 30), (820, G - 30)), fill=(255, 220, 120, int(50 * k)))
        for x in (900, 1080): xmark(d, t, ti + 0.6, x, G - 120, 24)
    tag(d, t, 0.2, 640, 90, "ANTES DO ATAQUE: ACHAR O INIMIGO", (30, 60, 130))
    label(d, 640, 140, "LEVE · ÁGIL · DIFÍCIL DE VER", ramp(t, tl), 20, GOLD)

@larga
def e2(im, d, t, Wd):
    tb = Wd("uma bola com cameras"); te = Wd("escondido atras das arvores"); ts = Wd("so a bola aparecia")
    yt = 470
    for i, x in enumerate((960, 1140)): blindado(d, x, 520 + i * 6, 0.26, "t90", vira=-1)
    r = voa(d, t, [(0, -200, 300), (1.6, 420, 330), (te, 440, 330), (te + 1.6, 460, yt + 72), (ts + 3, 470, yt + 72)], "kiowa", 1.0, bob=t < te)
    mata(d, yt)
    bx, by = r["bola"]
    if t > tb: callout(d, t, tb, bx, by, bx - 160, 160, "BOLA COM CÂMERAS")
    if t > ts:
        k = ramp(t, ts, 0.5)
        d.line(P((bx + 10, by), (960, 480)), fill=(255, 220, 120, int(200 * k)), width=2 * S)
        d.line(P((bx + 10, by), (1140, 486)), fill=(255, 220, 120, int(200 * k)), width=2 * S)
        glow(d, bx, by, 30, int(200 * k), (255, 230, 150))
        tag(d, t, ts, 640, 640, "SÓ A BOLA APARECE PARA ESPIAR", (30, 60, 130))
    flag(d, 1160, 90, "eua", 70, 46, int(255 * ramp(t, 0.3)))
    label(d, 1000, 140, "OH-58 KIOWA", ramp(t, 0.3), 18, GOLD)

@larga
def e3(im, d, t, Wd):
    tf = Wd("fenec"); tm = Wd("metralhadora e foguetes")
    r = voa(d, t, [(0, -200, 260), (2.4, 420, 320), (tm + 4, 520, 330)], "fennec", 1.0)
    for i, x in enumerate((960, 1140)):
        hit = tm + 0.9 + i * 0.6
        blindado(d, x, G - 10 + i * 16, 0.36, "bmp1", vira=-1, dano=ramp(t, hit + 0.3) if t > hit + 0.3 else 0)
    if t > tm:
        tracer(d, t, tm + 0.1, r["trilho"][0] + 20, r["trilho"][1], n=8, cad=0.07, vel=1500, ang=-16, alcance=700)
        for i in range(2): persegue(d, t, tm + 0.5 + i * 0.6, 0.9, r["trilho"], (960 + i * 180, G - 40 + i * 16), 0.4, 50)
    selo_br(d, t, 0.2)
    numcard(d, t, tf, 640, 110, "HA-1 FENNEC", "EXÉRCITO · HELIBRAS", 300)
    label(d, 640, 180, "METRALHADORA E FOGUETES", ramp(t, tm), 18, GOLD)

@larga
def e4(im, d, t, Wd):
    tdp = Wd("em dupla"); te = Wd("encontrava os alvos"); tp = Wd("passava a posicao"); tg = Wd("o grande atacava")
    alvo = (1080, G - 10)
    blindado(d, alvo[0], alvo[1], 0.4, "t90", vira=-1, dano=ramp(t, tg + 2.0) if t > tg + 1.9 else 0)
    ra = voa(d, t, [(0, -300, 250), (tdp + 1.5, 160, 250)], "apache", 0.55)
    rk = voa(d, t, [(0, -200, 380), (tdp + 1.0, 560, 420)], "kiowa", 0.6)
    arvores(d, 380, 760, 720, 1.4, seed=9)
    if t > te:
        laser(d, rk["bola"][0], rk["bola"][1], alvo[0], alvo[1] - 40, int(255 * ramp(t, te)))
        alvo_chao(d, alvo[0], alvo[1], int(255 * ramp(t, te)))
    if t > tp:
        u = ramp(t, tp, 1.0)
        for i in range(3):
            v = (u + i / 3) % 1
            x = rk["bola"][0] + (ra["x"] - rk["bola"][0]) * v; y = rk["bola"][1] + (ra["y"] - rk["bola"][1]) * v - 40 * math.sin(v * math.pi)
            d.ellipse(P((x - 5, y - 5), (x + 5, y + 5)), fill=(255, 220, 120, 230))
        label(d, 360, 190, "PASSA A POSIÇÃO", ramp(t, tp), 16, GOLD)
    if t > tg: persegue(d, t, tg + 0.4, 1.5, ra["trilho"], (alvo[0], alvo[1] - 30), 0.5, 70, curva=0.25)
    tag(d, t, tdp, 640, 90, "TRABALHO EM DUPLA", (30, 60, 130))
    label(d, 160, 150, "ATACA DE LONGE", ramp(t, tg), 16, RED)

@larga
def e5(im, d, t, Wd):
    tb = Wd("blindagem"); td = Wd("passada para os drones"); tn = Wd("nao arriscam o piloto")
    if t < td:
        r = voa(d, t, [(0, -200, 320), (2.0, 520, 340)], "kiowa", 1.0, dano=ramp(t, tb + 1.2) if t > tb + 1.0 else 0)
        if t > tb:
            tracer(d, t, tb, 1300, 560, n=8, cad=0.08, vel=1500, ang=168, alcance=900)
            faiscas(d, t, tb + 0.4, r["x"], r["y"], 6, 3)
        label(d, 640, 120, "QUASE SEM BLINDAGEM", ramp(t, tb), 20, RED)
    else:
        for i in range(3):
            x, y, an = fly(d, t, td + i * 0.4, 5.0, (-200, 200 + i * 70), (1500, 220 + i * 60), "drone", 0.5, trilha=False)
        numcard(d, t, td + 0.5, 640, 560, "DRONES", "MAIS BARATOS", 260)
        if t > tn:
            Ator(1080, 640, 0.5, arma=None, capacete=True).desenhar(d, t)
            check(d, t, tn, 1080, 480, 28); label(d, 1080, 680, "PILOTO EM SEGURANÇA", ramp(t, tn), 15, GOLD)

# =============== 06 BUSCA E SALVAMENTO ===============
@larga
def f1(im, d, t, Wd):
    tp = Wd("piloto cai"); tn = Wd("um navio afundra"); tq = Wd("quem vai buscar")
    if t < tn:
        x, y, an = fly(d, t, 0, 2.2, (150, 160), (700, 220), "f5", 0.5, chama=1) if t < 2.2 else (700, 220, 0)
        if t > 2.2:
            explosao(d, t, 2.2, 700, 220, 60)
            pyy = 220 + 70 * (t - 2.4)
            if t > 2.4: paraquedas(d, 720 + 20 * math.sin(t), min(600, pyy), 0.8)
        label(d, 640, 90, "PILOTO ATRÁS DAS LINHAS INIMIGAS", ramp(t, tp), 18, RED)
    else:
        e = t - tn
        navio_g(d, 760, Y + 50 * min(1, e / 4), 0.8, "mercante" if False else "patrulha", ang=-8 * min(1, e / 4), dano=0.6)
        oceano(d)
        for i in range(3): d.ellipse(P((500 + i * 50 - 10, Y + 10), (500 + i * 50 + 10, Y + 22)), fill=(230, 120, 40, 255))
        if t > tq:
            voa(d, t, [(tq, -300, 200), (tq + 2.4, 520, 300)], "pavehawk", 0.8)
            label(d, 640, 90, "QUEM VAI BUSCAR É ELE", ramp(t, tq), 20, GOLD)

def f2(im, d, t, Wd):
    tr = Wd("preparado para o resgate"); tc = Wd("mais combustivel"); ts = Wd("mais sensores"); tm = Wd("e metralhadoras")
    r = heli(d, mover(t, 0, 2.0, -200, 600), 340 + 4 * math.sin(NOW[0] * 2), 1.55, "pavehawk", portas=0.6)
    tag(d, t, 0.2, 640, 90, "HH-60 PAVE HAWK · EUA", (30, 60, 130))
    label(d, 640, 140, "UM BLACK HAWK PARA O RESGATE EM COMBATE", ramp(t, tr), 18, GOLD)
    callout(d, t, tc, r["porta"][0] - 60, r["porta"][1] + 20, r["porta"][0] - 220, 600, "+ COMBUSTÍVEL")
    callout(d, t, ts, r["nariz"][0] - 20, r["nariz"][1] + 10, r["nariz"][0] + 40, 600, "+ SENSORES")
    callout(d, t, tm, r["porta"][0], r["porta"][1], r["porta"][0] + 60, 560, "METRALHADORAS")
    callout(d, t, tc + 0.6, r["sonda"][0], r["sonda"][1], r["sonda"][0] + 20, 230, "VARA DE REABASTECER")

@larga
def f3(im, d, t, Wd):
    tpe = Wd("esquadrao pelicano"); tpa = Wd("paraquedistas de resgate"); tm = Wd("no mar na selva")
    r = voa(d, t, [(0, -260, 200), (2.6, 560, 250)], "blackhawk", 0.9, cor=(210, 214, 220), portas=ramp(t, tpa - 0.5))
    oceano(d)
    vx, vy = 560, Y + 6
    d.ellipse(P((vx - 10, vy - 10), (vx + 10, vy + 10)), fill=SKIN + (255,)); d.ellipse(P((vx - 18, vy + 2), (vx + 18, vy + 12)), fill=(230, 120, 40, 255))
    downwash(d, 560, Y, 0.9, 1.0, agua=True)
    if t > tpa:
        e = t - tpa
        if e < 1.6: soldado_corda(d, r["porta"][0], r["porta"][1] + 70 + 120 * e, 0.5, (230, 120, 40))
        else:
            ponta = cabo(d, r["guincho"], Y - r["guincho"][1] - 30)
            yy = Y - 30 - max(0, (e - 3.2)) * 40
            ponta = cabo(d, r["guincho"], max(30, yy - r["guincho"][1]))
            soldado_corda(d, ponta[0], ponta[1] + 60, 0.5, (230, 120, 40))
    selo_br(d, t, 0.2)
    numcard(d, t, tpe, 230, 160, "ESQUADRÃO", "PELICANO · FAB", 240)
    numcard(d, t, tpa, 1050, 120, "PARA-SAR", "PARAQUEDISTAS DE RESGATE", 290)
    label(d, 640, 690, "NO MAR · NA SELVA · EM DESASTRES", ramp(t, tm), 18, GOLD)

@larga
def f4(im, d, t, Wd):
    tr = Wd("reabastecer em pleno voo"); tv = Wd("vara comprida"); tg = Wd("pas do rotor girando")
    xt = mover(t, 0, 2.5, 1600, 760)
    cesta = tanque_voador(d, xt, 170, 0.8, mangueira=ramp(t, tr, 1.4), vira=1)
    alvo = (cesta[0], cesta[1])
    r = voa(d, t, [(0, -300, 360), (tv, alvo[0] - 230, alvo[1] + 70), (tv + 2.0, alvo[0] - 205, alvo[1] + 55)], "pavehawk", 0.9)
    if t > tv + 2.0:
        k = ramp(t, tv + 2.0); glow(d, alvo[0], alvo[1], 20, int(200 * k), (255, 240, 180))
        label(d, alvo[0], alvo[1] + 50, "ENCAIXOU!", k, 16, GOLD)
    tag(d, t, tr, 640, 650, "REABASTECIMENTO EM PLENO VOO", (30, 60, 130))
    if t > tg:
        d.ellipse(P((r["cubo"][0] - 140, r["cubo"][1] - 20), (r["cubo"][0] + 140, r["cubo"][1] + 20)), outline=(220, 60, 60, int(220 * ramp(t, tg))), width=3 * S)
        label(d, r["cubo"][0], r["cubo"][1] - 50, "PÁS A POUCOS METROS DA MANGUEIRA", ramp(t, tg), 15, RED)

@larga
def f5(im, d, t, Wd):
    tpa = Wd("parado no ar"); tb = Wd("baixo e barulhento"); ti = Wd("onde o inimigo esta"); tv = Wd("para que outros vivam")
    yh = 330
    r = voa(d, t, [(0, -260, 220), (tpa, 560, yh)], "pavehawk", 0.95, portas=ramp(t, tpa))
    downwash(d, 560, G, 1.0, 1.0 if t > tpa - 0.5 else 0)
    if t > tpa:
        ponta = cabo(d, r["guincho"], max(20, (G - 120 - r["guincho"][1]) * (1 - ramp(t, tb + 0.8, 2.5))) + 20)
        soldado_corda(d, ponta[0], ponta[1] + 60, 0.5)
    if t > tb: rings(d, r["x"], r["y"], 3, 160, 180, GOLD)
    arvores(d, 900, 1300, 720, 1.2, seed=11)
    if t > ti:
        for i in range(2):
            a_ = Ator(1000 + i * 120, 690, 0.5, vira=-1, farda=(120, 96, 70)); a_.acao(ti, "aim").acao(ti + 0.5, "fire", tiros=6); a_.desenhar(d, t)
        faiscas(d, t, ti + 0.8, r["x"], r["y"], 5, 4)
        label(d, 640, 90, "JUSTAMENTE ONDE O INIMIGO ESTÁ", ramp(t, ti) * (1 - ramp(t, tv)), 20, RED)
    bigtext(d, t, tv, 640, 160, "PARA QUE OUTROS VIVAM", 44)

@larga
def f6(im, d, t, Wd):
    tb = Wd("o black hawk"); tc = Wd("o caracau"); ts = Wd("ou siroc"); te = Wd("escreve nos comentarios")
    bigtext(d, t, 0.1, 640, 110, "QUAL VOCÊ QUER VER EM UM VÍDEO SÓ DELE?", 34)
    for i, (m, nome, t0) in enumerate((("blackhawk", "BLACK HAWK", tb), ("caracal", "CARACAL", tc), ("seahawk", "SEAHAWK SH-16", ts))):
        k = ramp(t, t0, 0.5)
        if k <= 0: continue
        cx = 240 + i * 400
        cartao(d, cx, 400, 340, 280, k)
        heli(d, cx, 380 + 4 * math.sin(NOW[0] * 2 + i), 0.75, m, a=int(255 * k), num="SH-16" if m == "seahawk" else None)
        label(d, cx, 510, nome, k, 22, GOLD)
    tag(d, t, te, 640, 640, "ESCREVE NOS COMENTÁRIOS", RED)

# =============== 07 OPERAÇÕES ESPECIAIS ===============
@larga
def g1(im, d, t, Wd):
    tm = Wd("missoes secretas"); tn = Wd("de noite"); tr = Wd("fugir dos radares")
    d.ellipse(P((1080, 60), (1140, 120)), fill=(230, 230, 210, 255))
    rx, ry = 1150, 560
    d.polygon(P((rx - 40, 600), (rx, ry), (rx + 40, 600)), fill=(30, 34, 40, 255))
    sw = math.radians(-160 + 20 * math.sin(NOW[0] * 0.9))
    if t > tr:
        k = ramp(t, tr)
        d.polygon(P((rx, ry), (rx + 1400 * math.cos(sw - 0.06), ry + 1400 * math.sin(sw - 0.06)), (rx + 1400 * math.cos(sw + 0.06), ry + 1400 * math.sin(sw + 0.06))), fill=(120, 220, 140, int(50 * k)))
        label(d, rx - 60, ry - 40, "RADAR", k, 14, (120, 220, 140))
    for i in range(2):
        voa(d, t, [(0, -300 - i * 260, 520 - i * 20), (6, 1500 - i * 260, 525 - i * 20)], "blackhawk", 0.55, cor=NOITE, portas=0.6)
    tag(d, t, tm, 640, 90, "TROPAS DE ELITE · MISSÕES SECRETAS", (60, 60, 90))
    label(d, 640, 140, "DE NOITE, MUITO BAIXO", ramp(t, tn), 20, GOLD)

def g2(im, d, t, Wd):
    tn = Wd("night stalkers"); tp = Wd("os perseguidores da noite")
    d.ellipse(P((560, 40), (720, 200)), fill=(230, 230, 210, 40))
    heli(d, mover(t, 0, 3, -200, 900), 380 + 4 * math.sin(NOW[0] * 2), 1.1, "blackhawk", cor=NOITE, portas=0.4)
    if t > tn:
        k = pop(ramp(t, tn, 0.5))
        d.ellipse(P((640 - 90 * k, 200 - 90 * k), (640 + 90 * k, 200 + 90 * k)), fill=(30, 30, 40, 240), outline=GOLD + (255,), width=4 * S)
        d.polygon(P((640 - 50 * k, 210), (640, 150 - 10 * k), (640 + 50 * k, 210), (640, 190)), fill=(200, 200, 210, 255))
        label(d, 640, 320, "160º SOAR · NIGHT STALKERS", k, 20, GOLD)
    label(d, 640, 640, "OS PERSEGUIDORES DA NOITE", ramp(t, tp), 22, GOLD)

@larga
def g3(im, d, t, Wd):
    t11 = Wd("em 2011"); tsec = Wd("black hawk secretos"); tc = Wd("um deles caiu"); te = Wd("explodiram o helicoptero")
    tca = Wd("a cauda ficou inteira"); tf = Wd("as fotos revelaram")
    # muro e casa do terreno
    d.rectangle(P((560, 470), (980, 600)), fill=(110, 100, 86, 255)); d.rectangle(P((620, 410), (900, 470)), fill=(124, 112, 96, 255))
    d.rectangle(P((420, 560), (1180, 600)), fill=(90, 82, 70, 255))
    for x in (660, 760, 860): d.rectangle(P((x, 500), (x + 30, 530)), fill=(255, 210, 120, 120))
    stealth = (70, 76, 82)
    voa(d, t, [(0, -300, 300), (tc + 2, 1500, 280)], "blackhawk", 0.55, cor=stealth)
    if t < te:
        xc, yc, an = kf(t, [(0, -500, 330), (tc, 470, 430), (tc + 1.0, 500, 520)])
        dan = 18 * ramp(t, tc, 0.8) if t > tc else 0
        heli(d, xc, yc, 0.55, "blackhawk", cor=stealth, ang=an + dan, dano=0.4 if t > tc + 0.6 else 0)
    else:
        explosao(d, t, te, 500, 520, 110)
    if t > te + 0.6:   # a cauda que sobrou, apoiada no muro
        tx, ty = 420, 548
        k = ramp(t, te + 0.6)
        d.polygon(P((tx, ty), (tx + 120, ty - 14), (tx + 120, ty - 2), (tx, ty + 10)), fill=A(stealth, 255 * k), outline=A((20, 20, 20), 255 * k))
        d.polygon(P((tx + 104, ty - 14), (tx + 134, ty - 70), (tx + 146, ty - 68), (tx + 124, ty - 8)), fill=A(stealth, 255 * k), outline=A((20, 20, 20), 255 * k))
        d.ellipse(P((tx + 120, ty - 82), (tx + 160, ty - 42)), outline=A((40, 40, 40), 255 * k), width=3 * S)
        smoke(d, tx + 60, ty - 60 - (t * 20 % 30), 50, int(140 * k), seed=5)
        callout(d, t, tca, tx + 130, ty - 60, tx + 200, 300, "A CAUDA FICOU INTEIRA", GOLD)
    if t > tf:
        k = ramp(t, tf, 0.4)
        if t < tf + 0.15: d.rectangle(P((0, 0), (1280, 720)), fill=(255, 255, 255, 140))
        d.rounded_rectangle(P((860, 180), (1180, 400)), 8 * S, fill=(240, 240, 236, int(250 * k)))
        d.rectangle(P((880, 200), (1160, 360)), fill=(40, 46, 56, int(255 * k)))
        d.polygon(P((900, 320), (1060, 300), (1060, 314), (900, 334)), fill=A(stealth, 255 * k))
        d.polygon(P((1040, 300), (1080, 230), (1094, 232), (1066, 310)), fill=A(stealth, 255 * k))
        label(d, 1020, 382, "MODELO DESCONHECIDO", k, 14, (40, 40, 40))
    numcard(d, t, t11, 220, 160, "2011", "MISSÃO CONTRA BIN LADEN", 280)
    label(d, 640, 170, "BLACK HAWK SECRETOS: MENOS BARULHO E MENOS RADAR", ramp(t, tsec), 16, GOLD)

@larga
def g4(im, d, t, Wd):
    tc = Wd("carissimo"); tm = Wd("feito quase a mao"); tf = Wd("uma falha"); tmi = Wd("a missao inteira"); to = Wd("o que voa no escuro")
    heli(d, 380, 360 + 4 * math.sin(NOW[0] * 2), 1.1, "blackhawk", cor=(70, 76, 82), dano=ramp(t, tf + 0.6) if t > tf + 0.5 else 0)
    numcard(d, t, tc, 960, 180, "$$$$", "CARÍSSIMO", 220)
    label(d, 960, 270, "FEITO QUASE À MÃO", ramp(t, tm), 18, GOLD)
    if t > tf: tag(d, t, tf, 960, 380, "UMA FALHA, LONGE DE CASA, DE NOITE", RED)
    if t > tmi: xmark(d, t, tmi, 960, 470, 40); label(d, 960, 540, "MISSÃO ENCERRADA", ramp(t, tmi), 18, RED)
    bigtext(d, t, to, 640, 650, "O QUE VOA NO ESCURO", 40)

# =============== 08 EVACUAÇÃO MÉDICA ===============
@larga
def h1(im, d, t, Wd):
    th = Wd("direto para o hospital"); tc = Wd("cruz vermelha"); ta = Wd("nao leva armas")
    yh = solo("huey", G - 16, 0.95)
    r = voa(d, t, [(0, -260, 240), (1.8, 560, yh), (th - 0.2, 560, yh), (th + 2.6, 880, 300)], "huey", 0.95, cruz=1, portas=1)
    if r["y"] > yh - 60: downwash(d, r["x"], G - 10, 0.9, 1.0)
    if t < th: carregadores(d, t, 0.6, 1300, 660, G - 16, 0.45, 150)
    if t > th - 0.2: maca(d, r["porta"][0], r["porta"][1] + 10, 0.6)
    # hospital à direita
    if t > th:
        k = ramp(t, th, 0.6)
        d.rectangle(P((1040, 380), (1240, 580)), fill=A((226, 228, 230), 255 * k))
        for i in range(3): d.rectangle(P((1060 + i * 60, 520), (1100 + i * 60, 560)), fill=A((90, 130, 170), 255 * k))
        d.rectangle(P((1125, 400), (1155, 490)), fill=A((200, 40, 40), 255 * k)); d.rectangle(P((1095, 430), (1185, 460)), fill=A((200, 40, 40), 255 * k))
        label(d, 1140, 356, "HOSPITAL", k, 16, GOLD)
    if t > tc: callout(d, t, tc, r["porta"][0] - 80, r["porta"][1], r["porta"][0] - 200, 140, "CRUZ VERMELHA", RED)
    if t > ta: xmark(d, t, ta, 640, 120, 26); label(d, 640, 170, "SEM ARMAS DE ATAQUE", ramp(t, ta), 16, RED)

@larga
def h2(im, d, t, Wd):
    tv = Wd("guerra do vietna"); ts = Wd("sigla antiga"); tp = Wd("pronunciavam huey")
    arvores(d, -20, 1300, 600, 1.0, seed=13, cor=(54, 84, 50))
    for i in range(3):
        voa(d, t, [(0, 420 - i * 230, 220 + i * 60), (9, 1500 - i * 230, 230 + i * 50)], "huey", 0.6 - i * 0.07, cruz=(i == 0), portas=1)
    numcard(d, t, tv, 240, 160, "VIETNÃ", "1955–1975", 220)
    if t > ts:
        k = ramp(t, ts, 0.5)
        cartao(d, 640, 560, 520, 110, k)
        label(d, 640, 536, "HU-1", k, 40, WHITE)
        label(d, 640, 590, "\"RIUÍ\" = HUEY", ramp(t, tp), 26, GOLD)

@larga
def h3(im, d, t, Wd):
    td = Wd("por decadas"); ta = Wd("missoes da amazonia")
    d.rectangle(P((0, 560), (1280, 720)), fill=(34, 70, 44, 255))
    r = voa(d, t, [(0, -200, 260), (5, 1500, 240)], "huey", 0.85, cor=(150, 156, 150), portas=0.7)
    arvores(d, -20, 1300, 720, 1.5, seed=15, cor=(40, 80, 46))
    selo_br(d, t, 0.2)
    numcard(d, t, td, 640, 110, "DÉCADAS", "UH-1H NA FORÇA AÉREA", 280)
    label(d, 640, 180, "RESGATES E MISSÕES NA AMAZÔNIA", ramp(t, ta), 18, GOLD)

@larga
def h4(im, d, t, Wd):
    tm = Wd("muitas horas"); tv = Wd("no vietna com helicoptero"); t1 = Wd("menos de uma hora"); to = Wd("a hora de ouro"); tg = Wd("mais gente sobrevive")
    label(d, 330, 150, "2ª GUERRA", ramp(t, 0.1), 26, WHITE)
    if t > 0.1:
        stopwatch(d, 330, 330, 110, (t * 0.8) % 1, color=RED)
        label(d, 330, 490, "MUITAS HORAS", ramp(t, tm), 22, RED)
        x = mover(t, 0.2, 6, 120, 540); caminhao(d, x, 640, 0.45, "carga", anda=1)
    if t > tv:
        label(d, 950, 150, "VIETNÃ", ramp(t, tv), 26, WHITE)
        stopwatch(d, 950, 330, 110, min(0.85, (t - tv) * 0.4), color=(90, 200, 110))
        voa(d, t, [(tv, 700, 620), (tv + 3, 1200, 560)], "huey", 0.4, cruz=1, portas=1)
        label(d, 950, 490, "MENOS DE 1 HORA", ramp(t, t1), 22, (90, 200, 110))
    bigtext(d, t, to, 640, 80, "A HORA DE OURO", 44)
    tag(d, t, tg, 640, 690, "QUANTO MAIS RÁPIDO, MAIS GENTE SOBREVIVE", (40, 120, 70))

@larga
def h5(im, d, t, Wd):
    tb = Wd("nao segura uma bala"); tp = Wd("pousar exatamente"); to = Wd("a hora de ouro")
    yh = solo("huey", G - 10, 0.95)
    r = voa(d, t, [(0, 640, 280), (tp, 640, 300), (tp + 2.0, 640, yh)], "huey", 0.95, cruz=1, portas=1)
    if t > tb:
        tracer(d, t, tb, 1300, 300, n=5, cad=0.1, vel=1600, ang=178, alcance=700)
        faiscas(d, t, tb + 0.4, r["porta"][0] - 60, r["porta"][1], 4, 6)
    if t > tp:
        for i in range(5): smoke(d, 200 + i * 220, G - 30 - (NOW[0] * 20 + i * 30) % 60, 60, 120, seed=i, col=(90, 90, 96))
        explosao_chao(d, t, tp + 0.4, 220, G, 60); explosao_chao(d, t, tp + 1.4, 1080, G, 50)
        downwash(d, 640, G, 1.0, 1.0)
        label(d, 640, 90, "POUSA ONDE A LUTA ACABOU DE ACONTECER", ramp(t, tp), 18, RED)
    tag(d, t, tb, 640, 140, "A CRUZ VERMELHA NÃO SEGURA UMA BALA", RED)
    bigtext(d, t, to, 640, 660, "A HORA DE OURO", 40)

# =============== 09 ROTOR COAXIAL ===============
@larga
def i1(im, d, t, Wd):
    tc = Wd("na calda"); tg = Wd("giraria junto")
    if t < tg:
        r = heli(d, 640, 350 + 4 * math.sin(NOW[0] * 2), 1.4, "blackhawk")
        if t > tc: callout(d, t, tc, r["rotor_cauda"][0], r["rotor_cauda"][1], r["rotor_cauda"][0] + 60, 600, "ROTOR DE CAUDA")
    else:
        e = t - tg; yaw = 140 * e * min(1, e / 1.0)
        heli_topo(d, 640, 380, 1.2, yaw, NOW[0] * 12, cauda=False)
        giro(d, 640, 380, 180, t, 1, (120, 200, 255)); giro(d, 640, 380, 220, t, -1, RED)
        label(d, 640, 100, "SEM ELE, O CORPO GIRA AO CONTRÁRIO DAS PÁS", ramp(t, tg), 20, RED)
        xmark(d, t, tg + 0.3, 640 + 1.2 * 126 * math.sin(math.radians(-yaw)), 380 + 1.2 * 126 * math.cos(math.radians(yaw)), 22)

def i2(im, d, t, Wd):
    td = Wd("dois rotores"); tc = Wd("um em cima do outro"); ts = Wd("sentidos opostos")
    r = heli(d, mover(t, 0, 2.0, -200, 640), 380 + 4 * math.sin(NOW[0] * 2), 1.5, "ka52")
    if t > tc:
        callout(d, t, tc, r["cubo2"][0] + 60, r["cubo2"][1], r["cubo2"][0] + 260, 130, "ROTOR DE CIMA")
        callout(d, t, tc + 0.3, r["cubo"][0] + 100, r["cubo"][1], r["cubo"][0] + 300, 240, "ROTOR DE BAIXO")
    if t > ts:
        giro(d, 300, 200, 60, t, 1, GOLD); giro(d, 300, 200, 90, t, -1, (120, 200, 255))
        label(d, 300, 320, "SENTIDOS OPOSTOS", ramp(t, ts), 18, GOLD)
    tag(d, t, td, 640, 640, "DOIS ROTORES, NENHUM NA CAUDA", (30, 60, 130))

@larga
def i3(im, d, t, Wd):
    tk = Wd("k 52"); ta = Wd("helicoptero de ataque"); tl = Wd("lado a lado")
    r = voa(d, t, [(0, -260, 280), (2.4, 460, 320), (6, 520, 330)], "ka52", 1.0)
    for i, x in enumerate((960, 1150)): blindado(d, x, G + i * 16, 0.36, "bradley", vira=-1, dano=ramp(t, ta + 1.4 + i * 0.5) if t > ta + 1.3 + i * 0.5 else 0)
    if t > ta:
        for i in range(2): persegue(d, t, ta + 0.4 + i * 0.5, 1.0, r["trilho"], (960 + i * 190, G - 40 + i * 16), 0.45, 60)
    numcard(d, t, tk, 240, 160, "Ka-52", "ALLIGATOR · RÚSSIA", 260)
    flag(d, 240, 250, "russia", 60, 40, int(255 * ramp(t, tk)))
    if t > tl:
        k = ramp(t, tl, 0.5); cx, cy = 1040, 170
        cartao(d, cx, cy, 260, 160, k)
        d.rounded_rectangle(P((cx - 60, cy - 40), (cx + 60, cy + 40)), 30 * S, fill=A((70, 80, 64), 255 * k))
        for dx in (-22, 22): d.ellipse(P((cx + dx - 16, cy - 16), (cx + dx + 16, cy + 16)), fill=A(SKIN, 255 * k))
        label(d, cx, cy + 66, "PILOTOS LADO A LADO", k, 15, GOLD)

def i4(im, d, t, Wd):
    tej = Wd("acento ejetavel"); tr = Wd("rarissima"); tc = Wd("cargas explosivas arrancam"); tcs = Wd("cortado na saida")
    sem = t > tc + 0.2
    r = heli(d, 640, 420 + 4 * math.sin(NOW[0] * 2), 1.4, "ka52", sem_rotor=sem, dano=0.4 if sem else 0)
    hx, hy = r["cubo2"]
    if sem:
        e = t - tc - 0.2
        for k in range(6):
            an = k * math.pi / 3 + e * 9
            cx = hx + math.cos(k * 1.05 + 0.3) * 420 * e; cy = hy - 120 * e + 260 * e * e + math.sin(k * 1.05) * 140 * e
            d.line(P((cx - 70 * math.cos(an), cy - 12 * math.sin(an)), (cx + 70 * math.cos(an), cy + 12 * math.sin(an))), fill=(36, 38, 40, 255), width=5 * S)
        if e < 0.2: starburst(d, hx, hy, 80, 240, (255, 220, 150), 14)
    if t > tcs:
        e = t - tcs
        for k, dx in enumerate((-18, 22)):
            sx = r["nariz"][0] - 150 + dx; sy = r["nariz"][1] - 40 - 600 * min(1, e / 1.0) * (1 if e < 1.0 else 1) - (0 if e < 1.0 else 0)
            if e < 1.0:
                d.rounded_rectangle(P((sx - 12, sy - 20), (sx + 12, sy + 20)), 4 * S, fill=(60, 64, 60, 255))
                fireball(d, sx, sy + 34, 16, 230)
            else:
                paraquedas(d, sx + dx * 5 * (e - 1), 140 + 40 * (e - 1), 0.8, cor=(230, 230, 230) if k else (220, 120, 40))
    numcard(d, t, tej, 240, 160, "ASSENTO", "EJETÁVEL", 220)
    label(d, 240, 240, "RARÍSSIMO EM HELICÓPTERO", ramp(t, tr), 15, GOLD)
    tag(d, t, tc, 640, 660, "PRIMEIRO AS PÁS SÃO ARRANCADAS", RED)

def i5(im, d, t, Wd):
    tc = Wd("muito mais complicada"); tm = Wd("manobra muito forte"); te = Wd("se encostar"); ts = Wd("sem helice no rabo")
    ang = 22 * math.sin(max(0, t - tm) * 2.2) if t > tm else 0
    r = heli(d, 640, 400 + 4 * math.sin(NOW[0] * 2), 1.4, "ka52", ang=ang)
    if t > tc:
        k = ramp(t, tc); cx, cy = r["cubo"][0], r["cubo"][1] - 14
        d.ellipse(P((cx - 60, cy - 50), (cx + 60, cy + 30)), outline=(255, 220, 120, int(230 * k)), width=3 * S)
        callout(d, t, tc, cx + 50, cy, cx + 240, 160, "CABEÇA DO ROTOR COMPLEXA")
    if t > te:
        for i in range(3): faiscas(d, t, te + i * 0.5, r["cubo"][0] + 90, r["cubo"][1] - 20, 2, 10 + i)
        tag(d, t, te, 640, 90, "AS PÁS PODEM SE ENCOSTAR", RED)
    bigtext(d, t, ts, 640, 660, "SEM HÉLICE NO RABO", 40)

# =============== 10 CONVERTIPLANO ===============
@larga
def j1(im, d, t, Wd):
    tg = Wd("gira os motores"); ta = Wd("voa como aviao")
    yh = solo("osprey", 600, 0.9)
    nac = 90 * ramp(t, tg, 2.0)
    x, y, an = kf(t, [(0, 380, yh), (0.5, 380, yh), (tg, 400, 300), (tg + 2.0, 520, 280), (ta + 3, 1700, 200)], curva=lambda u: u * u if u > 0 else 0)
    heli(d, x, y + 3 * math.sin(NOW[0] * 2), 0.9, "osprey", nacela=nac, ang=0)
    if y > yh - 80: downwash(d, x, 600, 1.0, 1.0)
    label(d, 640, 90, "DECOLA COMO HELICÓPTERO", ramp(t, 0.4) * (1 - ramp(t, ta)), 20, GOLD)
    if t > tg: callout(d, t, tg, x + 20, y - 50, x + 140, 140, "MOTORES GIRAM PARA A FRENTE")
    tag(d, t, ta, 640, 660, "E VOA COMO AVIÃO", (30, 60, 130))

@larga
def j2(im, d, t, Wd):
    td = Wd("o dobro da velocidade"); tl = Wd("fuzileiros muito mais longe")
    t0 = 0.3
    xo = 120 + 300 * max(0, t - t0); xb = 120 + 150 * max(0, t - t0)
    heli(d, min(xo, 1500), 220 + 3 * math.sin(NOW[0] * 2), 0.6, "osprey", nacela=90)
    heli(d, min(xb, 1500), 420 + 3 * math.sin(NOW[0] * 2), 0.55, "blackhawk")
    label(d, 640, 80, "MV-22 OSPREY · EUA", ramp(t, 0.1), 18, GOLD)
    numcard(d, t, td, 1040, 600, "~2X", "MAIS RÁPIDO", 220)
    if t > tl:
        k = ramp(t, tl, 1.2)
        arrow(d, t, tl, 120, 640, 120 + 360 * k, 640, (120, 200, 255), 4); label(d, 300, 610, "BLACK HAWK", k, 14, WHITE)
        arrow(d, t, tl, 120, 680, 120 + 760 * k, 680, GOLD, 5); label(d, 500, 705, "OSPREY: MUITO MAIS LONGE", k, 14, GOLD)

def osprey_topo(d, cx, cy, s, giro_, dobra, a=255):
    c = (110, 114, 118)
    d.rounded_rectangle(P((cx - 160 * s, cy - 22 * s), (cx + 150 * s, cy + 22 * s)), 20 * S, fill=A(c, a), outline=A((20, 20, 20), a), width=2 * S)
    d.polygon(P((cx - 160 * s, cy - 60 * s), (cx - 140 * s, cy - 60 * s), (cx - 130 * s, cy + 60 * s), (cx - 150 * s, cy + 60 * s)), fill=A(c, a))
    th = math.radians(90 - 90 * giro_)
    ux, uy = math.cos(th), math.sin(th); vx, vy = -uy, ux
    L = 190 * s; W = 26 * s
    wc = (cx + 10 * s, cy)
    poly = [(wc[0] + ux * L + vx * W, wc[1] + uy * L + vy * W), (wc[0] + ux * L - vx * W, wc[1] + uy * L - vy * W),
            (wc[0] - ux * L - vx * W, wc[1] - uy * L - vy * W), (wc[0] - ux * L + vx * W, wc[1] - uy * L + vy * W)]
    d.polygon(P(*poly), fill=A((126, 130, 134), a), outline=A((20, 20, 20), a))
    for sg in (-1, 1):
        nx, ny = wc[0] + sg * ux * L, wc[1] + sg * uy * L
        d.ellipse(P((nx - 18 * s, ny - 18 * s), (nx + 18 * s, ny + 18 * s)), fill=A((90, 94, 98), a))
        for k in range(3):
            an = k * 2 * math.pi / 3 + (1 - dobra) * NOW[0] * 0.3
            fold = math.atan2(-sg * uy, -sg * ux)
            an = an * (1 - dobra) + (fold + (k - 1) * 0.12) * dobra
            R = 120 * s * (1 - 0.15 * dobra)
            d.line(P((nx, ny), (nx + R * math.cos(an), ny + R * math.sin(an))), fill=A((40, 42, 44), a), width=max(1, int(5 * s * S)))

@larga
def j3(im, d, t, Wd):
    ta = Wd("a asa inteira gira"); tde = Wd("deitada em cima"); th = Wd("helices dobradas")
    dob = ramp(t, 0.3, 1.8)
    g = ramp(t, ta, 2.4)
    d.rounded_rectangle(P((300, 230), (980, 500)), 10 * S, outline=(255, 220, 120, int(200 * ramp(t, tde))), width=3 * S)
    label(d, 640, 210, "ESPAÇO NO NAVIO", ramp(t, tde), 15, GOLD)
    osprey_topo(d, 640, 365, 0.85, g, dob)
    label(d, 640, 90, "VISTO DE CIMA", ramp(t, 0.1), 18, WHITE)
    tag(d, t, ta, 640, 620, "A ASA INTEIRA GIRA", (30, 60, 130))
    if t > th: check(d, t, th + 0.6, 1060, 360, 30); label(d, 1060, 420, "CABE!", ramp(t, th + 0.6), 20, GOLD)

@larga
def j4(im, d, t, Wd):
    tc = Wd("caro complicado"); ta = Wd("acidentes graves"); tf = Wd("frota inteira no chao"); tm = Wd("metade helicoptero metade aviao")
    if t < tf:
        r = voa(d, t, [(0, -200, 220), (ta + 0.5, 640, 250), (ta + 2.2, 860, 560)], "osprey", 0.6, nacela=60, dano=ramp(t, ta) if t > ta else 0, dang=-25 * ramp(t, ta + 0.5, 1.4))
        if t > ta + 2.2: explosao_chao(d, t, ta + 2.2, 860, 590, 80)
        numcard(d, t, tc, 1060, 120, "US$ ~90 MI", "CARO E COMPLICADO", 260)
        tag(d, t, ta, 400, 120, "VÁRIOS ACIDENTES GRAVES", RED)
    else:
        for i in range(4):
            x = 200 + i * 290; heli(d, x, solo("osprey", 600, 0.45), 0.45, "osprey", rotor=0, nacela=0)
            d.rectangle(P((x - 40, 610), (x + 40, 622)), fill=(220, 60, 60, 220))
        calendario(d, 640, 180, "MESES", 1.0, "A FROTA INTEIRA NO CHÃO")
    bigtext(d, t, tm, 640, 660, "METADE HELICÓPTERO, METADE AVIÃO", 34)

# =============== 11 NÃO TRIPULADO ===============
@larga
def k1(im, d, t, Wd):
    tdc = Wd("decolam e posam"); tv = Wd("vigiam o mar por horas")
    nav = navio_g(d, 820, Y, 1.25, "fragata", anda=0.4)
    oceano(d)
    hx, hy = nav["heli"]; s = 0.55
    yd = hy - BASE["firescout"] * s
    r = voa(d, t, [(0, hx, yd), (tdc, hx, yd), (tdc + 1.6, hx - 80, yd - 130), (tv, 380, 300), (tv + 6, 300, 290)], "firescout", s,
            rotor=ramp(t, tdc - 0.8, 0.6))
    if t > tdc - 0.5: label(d, r["x"], r["y"] - 70, "NINGUÉM A BORDO", ramp(t, tdc - 0.5), 14, GOLD)
    if t > tv:
        sx, sy = r["sensor"]; sw = 0.25 * math.sin(NOW[0] * 0.8)
        d.polygon(P((sx, sy), (sx - 300 + 200 * sw * 4, Y + 60), (sx - 80 + 200 * sw * 4, Y + 80)), fill=(255, 230, 140, 60))
        stopwatch(d, 1120, 130, 50, (t - tv) * 0.5 % 1)
        label(d, 1120, 200, "HORAS NO AR", ramp(t, tv), 15, GOLD)

def k2(im, d, t, Wd):
    tc = Wd("pequeno helicoptero civil"); ts = Wd("sem ninguem dentro")
    k = ramp(t, ts, 1.2)
    y = 360 + 4 * math.sin(NOW[0] * 2)
    if k < 1: heli(d, 640, y, 1.3, "kiowa", cor=(220, 222, 226), a=int(255 * (1 - k)))
    if k > 0: heli(d, 640, y, 1.5, "firescout", a=int(255 * k))
    label(d, 640, 160, "MQ-8 FIRE SCOUT · EUA", ramp(t, 0.1), 20, GOLD)
    tag(d, t, tc, 640, 600, "NASCEU DE UM HELICÓPTERO CIVIL", (30, 60, 130))
    if t > ts: xmark(d, t, ts + 0.5, 760, 330, 24); label(d, 640, 660, "ADAPTADO PARA VOAR SEM NINGUÉM DENTRO", ramp(t, ts), 18, GOLD)

def k3(im, d, t, Wd):
    tp = Wd("perdeu a comunicacao"); tw = Wd("voando sozinho em direcao"); te = Wd("espaco aereo proibido"); tm = Wd("minutos depois")
    painel(d, 640, 380, 1000, 520, 1.0, "TESTE · 2010")
    cx, cy = 900, 300
    d.line(P((140, 560), (300, 470), (420, 500), (560, 380), (700, 420), (820, 300), (1000, 260), (1140, 200)), fill=(120, 180, 140, 200), width=3 * S)
    if t > te:
        k = ramp(t, te, 0.5)
        d.ellipse(P((cx - 110, cy - 110), (cx + 110, cy + 110)), fill=(220, 60, 60, int(60 * k)), outline=(220, 60, 60, int(230 * k)), width=3 * S)
        label(d, cx, cy + 130, "ESPAÇO AÉREO PROIBIDO", k, 15, RED)
    d.polygon(P((cx, cy - 14), (cx + 4, cy - 4), (cx + 14, cy - 4), (cx + 6, cy + 3), (cx + 9, cy + 13), (cx, cy + 7), (cx - 9, cy + 13), (cx - 6, cy + 3), (cx - 14, cy - 4), (cx - 4, cy - 4)), fill=GOLD + (255,))
    label(d, cx, cy - 34, "WASHINGTON", ramp(t, tw), 16, GOLD)
    p0 = (300, 520)
    u = ramp(t, tw, 5.0) * 0.82 if t < tm else 0.82 - 0.5 * ramp(t, tm, 3.0)
    x, y = p0[0] + (cx - p0[0]) * u, p0[1] + (cy - p0[1]) * u
    heli(d, x, y, 0.32, "firescout")
    if t > tp and t < tm:
        k = ramp(t, tp)
        d.line(P((p0[0] - 120, p0[1] + 30), (x, y)), fill=(220, 60, 60, int(160 * k)), width=2 * S)
        xmark(d, t, tp, (p0[0] - 120 + x) / 2, (p0[1] + 30 + y) / 2, 20)
        label(d, 400, 170, "SEM COMUNICAÇÃO", k, 18, RED)
    if t > tm: check(d, t, tm, 400, 170, 26); label(d, 400, 220, "CONTROLE RECUPERADO", ramp(t, tm), 16, (90, 200, 110))

@larga
def k4(im, d, t, Wd):
    tp = Wd("pouca carga"); tl = Wd("link de comunicacao"); tb = Wd("tentar bloquear"); tn = Wd("ninguem na cabine")
    nav = navio_g(d, 200, Y, 0.8, "fragata", anda=0.3)
    oceano(d)
    r = voa(d, t, [(0, 640, 260), (8, 760, 250)], "firescout", 0.8)
    medidor(d, 900, 120, 300, 0.2, "CARGA ÚTIL", RED, int(255 * ramp(t, tp)))
    bloqueado = t > tb + 0.8
    if t > tl:
        topo = nav["topo"]
        for i in range(12):
            u = i / 12
            x0 = topo[0] + (r["x"] - topo[0]) * u; y0 = topo[1] + (r["y"] - topo[1]) * u - 60 * math.sin(u * math.pi)
            if not bloqueado or i % 3: d.ellipse(P((x0 - 3, y0 - 3), (x0 + 3, y0 + 3)), fill=((120, 220, 255) if not bloqueado else (220, 60, 60)) + (255,))
        label(d, 420, 190, "LINK DE COMUNICAÇÃO", ramp(t, tl), 15, (120, 220, 255))
    if t > tb:
        caminhao(d, 1120, 470, 0.5, "carga", vira=-1, cor=(120, 96, 70))
        rings(d, 1110, 420, 4, 200, 200, RED)
        if bloqueado: xmark(d, t, tb + 0.8, 460, 230, 26)
    bigtext(d, t, tn, 640, 660, "NINGUÉM NA CABINE", 40)

# =============== 12 ALTA VELOCIDADE ===============
@larga
def l1(im, d, t, Wd):
    t3 = Wd("300 km por hora")
    x = 100 + 220 * t
    heli(d, (x + 200) % 1700 - 200, 330 + 3 * math.sin(NOW[0] * 2), 0.9, "blackhawk", ang=-10)
    for i in range(10):
        yy = 200 + i * 40; xx = (1400 - (t * 900 + i * 170) % 1500)
        d.line(P((xx, yy), (xx + 80, yy)), fill=(255, 255, 255, 60), width=2 * S)
    v = min(1.0, t / 3.0) * 0.98
    medidor(d, 340, 600, 600, v, "VELOCIDADE", GOLD, 255, limite=1.0)
    label(d, 640, 560, "%d KM/H" % int(300 * v), 1, 22, GOLD)
    tag(d, t, t3, 640, 90, "DIFICILMENTE PASSA DE 300 KM/H", RED)

@larga
def l2(im, d, t, Wd):
    tt = Wd("para tras perde"); tb = Wd("o helicoptero tomba")
    if t < tb:
        cx, cy = 640, 380
        k = ramp(t, tt, 0.6)
        d.pieslice(P((cx - 230, cy - 230), (cx + 230, cy + 230)), 90, 270, fill=(220, 60, 60, int(70 * k)))
        d.pieslice(P((cx - 230, cy - 230), (cx + 230, cy + 230)), -90, 90, fill=(90, 200, 110, 50))
        heli_topo(d, cx, cy, 1.5, 0, -NOW[0] * 4, R=150)
        arrow(d, t, 0.1, cx, 150, cx, 70, WHITE, 4); label(d, cx + 60, 100, "VOO", 1, 16, WHITE)
        arrow(d, t, 0.3, cx + 260, cy + 120, cx + 260, cy - 120, (90, 200, 110), 4)
        label(d, cx + 400, cy, "PÁ QUE AVANÇA", ramp(t, 0.3), 16, (90, 200, 110))
        arrow(d, t, tt, cx - 260, cy - 120, cx - 260, cy + 120, RED, 4)
        label(d, cx - 400, cy, "PÁ QUE VOLTA", k, 16, RED)
        label(d, cx - 400, cy + 30, "PERDE SUSTENTAÇÃO", k, 14, RED)
    else:
        e = t - tb
        heli(d, 640 + 120 * e, 340 + 60 * e * e, 1.2, "blackhawk", ang=-10 - 40 * min(1, e / 1.2))
        tag(d, t, tb, 640, 620, "E O HELICÓPTERO TOMBA", RED)

@larga
def l3(im, d, t, Wd):
    tr = Wd("rotores duplos"); te = Wd("empurrando na cauda"); t10 = Wd("em 2010 o prototipo"); t46 = Wd("460")
    x = mover(t, 0, 1.6, -200, 520) if t < t46 else 520 + 900 * (t - t46) ** 1.6
    r = heli(d, x, 320 + 3 * math.sin(NOW[0] * 2), 1.15, "x2", ang=-6)
    if t > tr and t < t46: callout(d, t, tr, r["cubo2"][0] + 60, r["cubo2"][1], r["cubo2"][0] + 220, 120, "ROTORES DUPLOS")
    if t > te and t < t46: callout(d, t, te, r["helice"][0], r["helice"][1], r["helice"][0] - 40, 520, "HÉLICE EMPURRANDO")
    v = min(1.0, max(0, (t - t10) / 2.5)) if t > t10 else 0
    medidor(d, 340, 610, 600, v, "VELOCIDADE", (90, 200, 110), int(255 * ramp(t, t10)), limite=300 / 460)
    if t > t10: label(d, 640, 570, "%d KM/H" % int(460 * v), 1, 22, GOLD)
    numcard(d, t, t10, 1080, 160, "X2 · 2010", "PROTÓTIPO AMERICANO", 260)
    if t > t46: bigtext(d, t, t46, 640, 450, "460 KM/H", 50)

@larga
def l4(im, d, t, Wd):
    ts = Wd("substituir o blackhawk"); tv = Wd("o valor"); tp = Wd("pode nem ser")
    yb = solo("blackhawk", 600, 0.65)
    heli(d, 300, yb, 0.65, "blackhawk", rotor=0.3)
    if t > ts: label(d, 300, 420, "SUBSTITUTO?", ramp(t, ts), 18, GOLD)
    yv = solo("valor", 600, 0.75)
    if t > tv:
        nac = 90 * ramp(t, tv + 1.6, 1.6)
        x, y, an = kf(t, [(tv, 860, yv), (tv + 1.6, 880, 330), (tv + 3.4, 1000, 300), (tv + 6, 1700, 220)], curva=lambda u: u * u if u > 0 else 0)
        heli(d, x, y, 0.75, "valor", nacela=nac)
        if y > yv - 60: downwash(d, x, 600, 0.8, 1.0)
        numcard(d, t, tv, 1040, 120, "V-280 VALOR", "CONVERTIPLANO ESCOLHIDO", 300)
    bigtext(d, t, tp, 640, 680, "O FUTURO PODE NEM SER UM HELICÓPTERO", 30)

@larga
def l5(im, d, t, Wd):
    tt = Wd("ainda em teste"); tm = Wd("muitos anos"); tb = Wd("a barreira e invisivel")
    heli(d, 380, 320 + 3 * math.sin(NOW[0] * 2), 0.8, "valor", nacela=60)
    heli(d, 900, 330 + 3 * math.sin(NOW[0] * 2 + 1), 0.75, "x2")
    label(d, 640, 110, "NOVAS · CARAS · EM TESTE", ramp(t, tt), 20, GOLD)
    if t > tm:
        voa(d, t, [(tm, -300, 560), (tm + 4.5, 1500, 540)], "blackhawk", 0.6)
        tag(d, t, tm + 0.6, 640, 660, "O BLACK HAWK AINDA VAI VOAR POR MUITOS ANOS", (30, 60, 130))
    bigtext(d, t, tb, 640, 220, "A BARREIRA INVISÍVEL", 40)

ITENS = [
    dict(titulo="ATAQUE", nome="Helicóptero de ataque", st=st1, inicio="helicoptero de ataque o tanque que voa", cenas=[
        ("o helicoptero de ataque foi feito", "campo", "O TANQUE QUE VOA", a1), ("o mais famoso e o americano a pache", "ceu", "APACHE", a2),
        ("o brasil tambem teve o seu", "campo", "NO BRASIL", a3), ("o que quase ninguem sabe no a pache", "ceu", "O CAPACETE", a4),
        ("os limites vem dai ele voa baixo", "campo", "O LIMITE", a5)]),
    dict(titulo="UTILITÁRIO", nome="Helicóptero utilitário", st=st2, inicio="helicoptero utilitario o cavalo de carga", cenas=[
        ("o helicoptero utilitario faz de tudo", "campo", "FAZ DE TUDO", b1), ("o mais conhecido e o americano black hawk", "dusk", "BLACK HAWK", b2),
        ("no brasil o exercito e a forca aerea", "ceu", "NO BRASIL", b3), ("o que quase ninguem sabe o nome", "dusk", "O NOME", b4),
        ("os limites vem dai ele e bem mais lento", "campo", "O LIMITE", b5)]),
    dict(titulo="TRANSPORTE PESADO", nome="Transporte pesado", st=st3, inicio="helicoptero de transporte pesado o guindaste", cenas=[
        ("quando a carga e pesada demais", "campo", "O GUINDASTE", c1), ("o mais famoso e o americano chinook", "ceu", "CHINOOK", c2),
        ("o brasil nao tem um helicoptero", "ceu", "NO BRASIL", c3), ("o que quase ninguem sabe o maior helicoptero", "ceu", "Mi-26", c4),
        ("os limites vem dai ele e um alvo", "campo", "O LIMITE", c5)]),
    dict(titulo="NAVAL", nome="Helicóptero naval", st=st4, inicio="helicoptero naval o cacador que mora", cenas=[
        ("o helicoptero naval vive no conves", "mar", "NO NAVIO", d1), ("o americano seahawk e o mais usado", "navy", "SEAHAWK", d2),
        ("a marinha do brasil usa o seahawk", "mar", "NO BRASIL", d3), ("o que quase ninguem sabe para pousar", "mar", "O CABO", d4),
        ("e para achar submarinos", "mar", "SONAR DE MERGULHO", d5), ("os limites vem dai um navio leva", "mar", "O LIMITE", d6)]),
    dict(titulo="RECONHECIMENTO", nome="Reconhecimento", st=st5, inicio="helicoptero de reconhecimento o olho", cenas=[
        ("antes do ataque alguem precisa", "campo", "O OLHO", e1), ("o americano kayowa tinha", "campo", "KIOWA", e2),
        ("no exercito brasileiro esse papel", "campo", "NO BRASIL", e3), ("o que quase ninguem sabe muitas vezes", "campo", "EM DUPLA", e4),
        ("os limites vem dai ele quase nao tem", "campo", "O LIMITE", e5)]),
    dict(titulo="BUSCA E SALVAMENTO", nome="Busca e salvamento", st=st6, inicio="helicoptero de busca e salvamento", cenas=[
        ("quando um piloto cai", "mar", "O RESGATE", f1), ("o americano pave hawk", "ceu", "PAVE HAWK", f2),
        ("no brasil a forca aerea tem o esquadrao", "mar", "NO BRASIL", f3), ("o que quase ninguem sabe o pave hawk pode", "ceu", "REABASTECER NO AR", f4),
        ("os limites vem dai para tirar alguem", "campo", "O LIMITE", f5), ("qual helicoptero das forcas armadas", "navy", "", f6)]),
    dict(titulo="OPERAÇÕES ESPECIAIS", nome="Operações especiais", st=st7, inicio="helicoptero de operacoes especiais", cenas=[
        ("esse helicoptero leva tropas de elite", "noite", "NO ESCURO", g1), ("nos estados unidos eles sao pilotados", "noite", "NIGHT STALKERS", g2),
        ("o que quase ninguem sabe na missao", "noite", "O SEGREDO", g3), ("os limites vem dai cada um", "noite", "O LIMITE", g4)]),
    dict(titulo="EVACUAÇÃO MÉDICA", nome="Evacuação médica", st=st8, inicio="helicoptero de evacuacao medica", cenas=[
        ("esse helicoptero leva feridos", "campo", "O RESGATE", h1), ("o simbolo dessa missao", "dusk", "HUEY", h2),
        ("a forca aerea brasileira voou", "ceu", "NO BRASIL", h3), ("o que quase ninguem sabe na segunda guerra", "navy", "A HORA DE OURO", h4),
        ("os limites vem dai a cruz vermelha", "campo", "O LIMITE", h5)]),
    dict(titulo="ROTOR COAXIAL", nome="Rotor coaxial", st=st9, inicio="helicoptero de rotor coaxial", cenas=[
        ("quase todo helicoptero tem um pequeno rotor", "ceu", "O ROTOR DE CAUDA", i1), ("o helicoptero coaxial resolve", "ceu", "DOIS ROTORES", i2),
        ("o mais famoso e o russo", "campo", "Ka-52", i3), ("o que quase ninguem sabe ele tem acento", "ceu", "EJEÇÃO", i4),
        ("os limites vem dai a cabeca do rotor", "ceu", "O LIMITE", i5)]),
    dict(titulo="CONVERTIPLANO", nome="Convertiplano", st=st10, inicio="converte plano metade helicoptero", cenas=[
        ("o converte plano decola", "pista", "METADE AVIÃO", j1), ("o americano osprey voa", "ceu", "OSPREY", j2),
        ("o que quase ninguem sabe para caber", "navy", "A ASA QUE GIRA", j3), ("os limites vem dai ele e caro", "pista", "O LIMITE", j4)]),
    dict(titulo="NÃO TRIPULADO", nome="Não tripulado", st=st11, inicio="helicoptero nao tripulado ninguem", cenas=[
        ("tambem existem helicopteros sem piloto", "mar", "SEM PILOTO", k1), ("o americano firescout nasceu", "ceu", "FIRE SCOUT", k2),
        ("o que quase ninguem sabe em 2010", "navy", "O FUJÃO", k3), ("os limites vem dai ele leva pouca", "mar", "O LIMITE", k4)]),
    dict(titulo="ALTA VELOCIDADE", nome="Alta velocidade", st=st12, inicio="helicoptero de alta velocidade", cenas=[
        ("um helicoptero comum dificilmente", "ceu_rapido", "A BARREIRA", l1), ("o problema esta na paz", "navy", "A PÁ QUE VOLTA", l2),
        ("para quebrar essa barreira", "ceu_rapido", "X2", l3), ("o que quase ninguem sabe mesmo assim", "pista", "O FUTURO", l4),
        ("os limites vem dai sao maquinas", "ceu", "O LIMITE", l5)]),
]
