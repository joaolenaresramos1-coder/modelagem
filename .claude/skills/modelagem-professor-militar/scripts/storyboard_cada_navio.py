"""Storyboard: Cada Tipo de Navio de Guerra (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (navega, atira, lança, afunda, mergulha, decola, reabastece...).
Fundo 'mar': horizonte em y=470; a linha d'água dos navios fica em Y. Desenhe os navios e DEPOIS oceano(d) (cobre o casco submerso)."""
import math
from kit import *
from navios import *
from navios import _janelas
from anim import Ator
from storyboard_cada_caca import larga, bandeira, medidor, fly
from armas import persegue, explosao_chao, helicoptero, cidade, salva
from jets import caca, explosao, voo, missil, pulso_radar

Y = 548

def mover(t, t0, dur, x0, x1, curva=ease):
    return x0 + (x1 - x0) * curva(max(0.0, min(1.0, (t - t0) / dur))) if dur > 0 else x1

def oceano(d, y=Y, a=215, x0=0, x1=1280):
    mar(d, x0, x1, y, a=a)

def faixa_mar(d, x0, x1, y, h=46):
    """faixa de água baixa (para fundos escuros): não vira caixa até o fim da tela"""
    d.rectangle(P((x0, y), (x1, y + h)), fill=(30, 70, 104, 215))
    for i in range(int((x1 - x0) / 34) + 1):
        xx = x0 + i * 34 + 8 * math.sin(NOW[0] * 1.6 + i)
        d.arc(P((xx, y - 4), (xx + 24, y + 6)), 200, 340, fill=(190, 214, 232, 170), width=2 * S)

def marinheiro(x, y=Y + 120, s=0.62, vira=1):
    return Ator(x, y, s, farda=(232, 234, 238), capacete=False, arma=None, vira=vira, mochila=False, colete=False)

def fuzileiro(x, y, s=0.5, vira=1):
    return Ator(x, y, s, farda=(80, 92, 70), arma="ia2", vira=vira)

def disparo(d, t, t0, boca, vira=1, s=1.0):
    """clarão e fumaça na boca de um canhão naval"""
    if boca is None or t < t0: return
    e = t - t0; bx, by = boca
    if e < 0.1: starburst(d, bx + vira * 14 * s, by, 40 * s, 240, (255, 225, 150), 10); glow(d, bx, by, 60 * s, 220)
    if e < 1.6: smoke(d, bx + vira * (20 + 60 * e) * s, by - 20 * e * s, (16 + 40 * e) * s, int(170 * (1 - e / 1.6)), seed=int(t0 * 10) % 40, col=(190, 190, 196))

def granada_naval(d, t, t0, p0, p1, h=160, dur=1.1):
    """projétil de canhão em arco; explode na água/alvo"""
    if t < t0: return
    u = (t - t0) / dur
    if u < 1:
        x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u - h * 4 * u * (1 - u)
        d.ellipse(P((x - 4, y - 4), (x + 4, y + 4)), fill=(255, 220, 150, 255)); glow(d, x, y, 14, 160)
    else:
        coluna_agua(d, t, t0 + dur, p1[0], p1[1])

def coluna_agua(d, t, t0, x, y, s=1.0):
    e = t - t0
    if 0 <= e < 1.6:
        h = 140 * s * min(1, e / 0.3) * (1 - max(0, e - 0.8) / 0.8 * 0.7)
        d.polygon(P((x - 18 * s, y), (x - 8 * s, y - h), (x + 8 * s, y - h), (x + 18 * s, y)), fill=(225, 238, 248, int(230 * (1 - e / 1.6))))
        for i in range(5):
            a = i * 1.3; d.ellipse(P((x + math.cos(a) * 20 * s - 6, y - h + math.sin(a) * 10 - 6), (x + math.cos(a) * 20 * s + 6, y - h + math.sin(a) * 10 + 6)), fill=(235, 244, 250, int(200 * (1 - e / 1.6))))

def costa(d, x0, x1, y=Y, h=60, cor=(70, 88, 66), lado=1, a=255):
    """faixa de terra (praia/costa) no horizonte; lado=1 sobe para a direita"""
    if lado > 0: d.polygon(P((x0, y), (x0 + 80, y - h * 0.5), (x0 + 200, y - h), (x1, y - h * 1.1), (x1, y + 4), (x0, y + 4)), fill=A(cor, a))
    else: d.polygon(P((x1, y), (x1 - 80, y - h * 0.5), (x1 - 200, y - h), (x0, y - h * 1.1), (x0, y + 4), (x1, y + 4)), fill=A(cor, a))

def praia(d, x0, y=Y, a=255):
    """praia em primeiro plano à direita (areia + vegetação)"""
    d.polygon(P((x0, y + 6), (x0 + 140, y - 10), (1280, y - 24), (1280, 720), (x0 + 60, 720)), fill=A((206, 186, 130), a))
    d.polygon(P((x0 + 180, y - 14), (x0 + 260, y - 70), (1280, y - 90), (1280, y - 22)), fill=A((62, 92, 58), a))

def barco_pesca(d, x, y, s=1.0, vira=1, a=255, cor=(170, 70, 56)):
    from fuzis import _Pen
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy + 1.5 * math.sin(NOW[0] * 2 + x) * s, s, 1.5 * math.sin(NOW[0] * 1.4 + x), vira, 0, a)
        p.poly(cor, (-60, -14), (52, -18), (64, -26), (56, 2), (-54, 2))
        p.poly((230, 228, 220), (-40, -14), (-40, -40), (-4, -40), (0, -14))
        p.rect((40, 60, 80), -34, -34, -26, -26, ink=False); p.rect((40, 60, 80), -18, -34, -8, -26, ink=False)
        p.line((60, 50, 40), 2, (20, -16), (20, -70)); p.line((60, 50, 40), 1.4, (20, -70), (60, -18))
        return {}
    ilustrar(d, (x - 90 * s, y - 90 * s, x + 90 * s, y + 20 * s), desenha, luz=0.15, sujeira=0.25)

def mercante(d, x, y, s=1.0, vira=1, a=255, cor=(160, 60, 50), anda=0.0):
    from fuzis import _Pen
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy + 1.2 * math.sin(NOW[0] * 1.3 + x) * s, s, 0.6 * math.sin(NOW[0] + x), vira, 0, a)
        p.poly((128, 46, 40), (-200, 0), (196, 0), (186, 14), (-190, 14))
        p.poly((40, 44, 52), (-210, -40), (200, -46), (214, -54), (204, 0), (-200, 0))
        for i in range(7): p.rect([(196, 80, 60), (60, 110, 160), (200, 170, 70), (90, 130, 90)][i % 4], -150 + i * 44, -74, -110 + i * 44, -40)
        p.rect((226, 228, 230), -200, -96, -160, -40); _janelas(p, -196, -164, -84, 4, 4)
        return {"popa": (p.T(-200, -40)[0] + ox, p.T(0, -40)[1] + oy)}
    r = ilustrar(d, (x - 240 * s, y - 120 * s, x + 240 * s, y + 30 * s), desenha, luz=0.15, sujeira=0.2)
    if anda: esteira_navio(d, (x + vira * 210 * s, y), (x - vira * 200 * s, y), y, s, vira, anda)
    return r

def cais_concreto(d, x0, x1, y, a=255):
    """cais em primeiro plano (do y até o fim da tela), com borda, defensas e cabeços de amarração"""
    d.rectangle(P((x0, y), (x1, 720)), fill=A((128, 126, 120), a))
    d.rectangle(P((x0, y), (x1, y + 10)), fill=A((160, 158, 150), a))
    d.rectangle(P((x1 - 14, y), (x1, 720)), fill=A((96, 94, 90), a))
    for xx in range(int(x0) + 60, int(x1) - 30, 180):
        d.rounded_rectangle(P((xx - 10, y - 16), (xx + 10, y + 2)), 4 * S, fill=A((50, 52, 56), a))
        d.rectangle(P((xx - 18, y + 20), (xx + 18, y + 44)), fill=A((40, 40, 42), a))

def plataforma(d, x, y, s=1.0, a=255, fundo=None):
    c = (196, 170, 70); e = (80, 84, 90)
    for dx in (-70, 70):
        d.rectangle(P((x + (dx - 8) * s, y - 60 * s), (x + (dx + 8) * s, (fundo or y + 120 * s))), fill=A(e, a))
    d.rectangle(P((x - 110 * s, y - 92 * s), (x + 110 * s, y - 60 * s)), fill=A(c, a))
    d.rectangle(P((x - 90 * s, y - 132 * s), (x + 20 * s, y - 92 * s)), fill=A((226, 228, 230), a))
    d.polygon(P((x + 40 * s, y - 92 * s), (x + 56 * s, y - 230 * s), (x + 72 * s, y - 92 * s)), outline=A(e, a), width=max(1, int(3 * S * s)))
    d.line(P((x - 110 * s, y - 100 * s), (x - 190 * s, y - 170 * s)), fill=A(e, a), width=max(1, int(5 * S * s)))
    fl = 1 + 0.2 * math.sin(NOW[0] * 13)
    fireball(d, x - 190 * s, y - 180 * s, 14 * s * fl, int(a * 0.9))

def chibata(d, x, y, s=1.0, a=255):
    d.line(P((x - 30 * s, y + 30 * s), (x, y)), fill=A((110, 74, 40), a), width=max(1, int(8 * S * s)))
    pts = [(x + 34 * s * math.sin(u * 2.2) + u * 40 * s, y - 50 * s * u + 10 * s * math.sin(u * 7)) for u in [i / 10 for i in range(11)]]
    d.line(P(*pts), fill=A((90, 60, 36), a), width=max(1, int(3 * S * s)))

def bateria(d, x, y, frac, a=1.0, w=120):
    c = (90, 200, 110) if frac > 0.5 else ((230, 190, 60) if frac > 0.2 else RED)
    d.rounded_rectangle(P((x - w / 2, y - 26), (x + w / 2, y + 26)), 8 * S, outline=A(WHITE, 230 * a), width=3 * S)
    d.rectangle(P((x + w / 2, y - 10), (x + w / 2 + 10, y + 10)), fill=A(WHITE, 230 * a))
    d.rectangle(P((x - w / 2 + 6, y - 20), (x - w / 2 + 6 + (w - 12) * max(0, frac), y + 20)), fill=A(c, 240 * a))
    focus(-1, x, y, w + 30, 60)

def calendario(d, x, y, txt, a=1.0, sub=""):
    d.rounded_rectangle(P((x - 60, y - 60), (x + 60, y + 60)), 10 * S, fill=A(WHITE, 240 * a))
    d.rectangle(P((x - 60, y - 60), (x + 60, y - 30)), fill=A(RED, 240 * a))
    d.text((x * S, (y + 14) * S), txt, font=font("osw", 46 * S), fill=A((30, 30, 30), 255 * a), anchor="mm")
    label(d, x, y + 80, sub, a, 14, GOLD)

def cartao(d, cx, cy, w, h, p, borda=GOLD):
    d.rounded_rectangle(P((cx - w / 2, cy - h / 2 + 20 * (1 - p)), (cx + w / 2, cy + h / 2 + 20 * (1 - p))), 14 * S, fill=A((20, 30, 52), 240 * p), outline=A(borda, 200 * p), width=2 * S)

def afunda(t, t0, dur=4.0):
    """(dy, ang) de um navio afundando a partir de t0"""
    k = max(0.0, min(1.0, (t - t0) / dur)) if t0 is not None else 0
    return 160 * k * k, -14 * k

BAND = {"eua": [(60, 60, 140), (230, 230, 230), (180, 40, 50)], "russia": [(240, 240, 240), (40, 70, 160), (200, 40, 40)],
        "china": [(210, 40, 40)], "uk": [(30, 50, 120), (230, 230, 230), (200, 40, 50)], "franca": [(40, 70, 160), (240, 240, 240), (210, 40, 50)],
        "india": [(240, 150, 50), (240, 240, 240), (40, 140, 70)], "japao": [(240, 240, 240)]}

def flag(d, x, y, pais, w=90, h=60, a=255):
    if pais == "br": return bandeira(d, x, y, None, w, h, a, br=True)
    cores = BAND[pais]
    if pais in ("eua", "uk"): pass
    elif pais in ("russia", "india"):
        for i, c in enumerate(cores): d.rectangle(P((x - w / 2, y - h / 2 + i * h / 3), (x + w / 2, y - h / 2 + (i + 1) * h / 3)), fill=A(c, a))
    else: bandeira(d, x, y, cores, w, h, a)
    if pais == "japao": d.ellipse(P((x - h * 0.22, y - h * 0.22), (x + h * 0.22, y + h * 0.22)), fill=A((200, 30, 40), a))
    if pais == "china": d.ellipse(P((x - w * 0.4, y - h * 0.4), (x - w * 0.25, y - h * 0.18)), fill=A((250, 220, 40), a))
    if pais == "eua":
        for i in range(7): d.rectangle(P((x - w / 2, y - h / 2 + i * h / 7), (x + w / 2, y - h / 2 + (i + 1) * h / 7)), fill=A((190, 40, 50) if i % 2 == 0 else (240, 240, 240), a))
        d.rectangle(P((x - w / 2, y - h / 2), (x - w * 0.08, y + h / 14)), fill=A((40, 50, 120), a))
    if pais == "uk":
        d.rectangle(P((x - w / 2, y - h / 2), (x + w / 2, y + h / 2)), fill=A((30, 50, 120), a))
        for sx in (-1, 1): d.line(P((x - w / 2, y - sx * h / 2), (x + w / 2, y + sx * h / 2)), fill=A((240, 240, 240), a), width=max(1, int(h * 0.16 * S)))
        d.rectangle(P((x - w / 2, y - h * 0.16), (x + w / 2, y + h * 0.16)), fill=A((240, 240, 240), a)); d.rectangle(P((x - w * 0.1, y - h / 2), (x + w * 0.1, y + h / 2)), fill=A((240, 240, 240), a))
        d.rectangle(P((x - w / 2, y - h * 0.09), (x + w / 2, y + h * 0.09)), fill=A((200, 40, 50), a)); d.rectangle(P((x - w * 0.055, y - h / 2), (x + w * 0.055, y + h / 2)), fill=A((200, 40, 50), a))

# ---------------- adesivos ----------------
def _st(m, s=1.0, **k):
    def f(d):
        NOW[0] = 0.5; navio_g(d, 640, 420, s, m, balanco=False, **k)
    return f
st1 = _st("encouracado", 1.6); st2 = _st("porta_avioes", 1.35); st3 = _st("cruzador", 1.8); st4 = _st("destroier", 1.9)
st5 = _st("fragata", 2.1); st6 = _st("corveta", 2.4); st7 = _st("patrulha", 3.0); st8 = _st("submarino", 2.0, peri=1)
st9 = _st("sub_nuclear", 1.6); st10 = _st("anfibio", 1.5); st11 = _st("caca_minas", 3.4, madeira=1); st12 = _st("reabastecimento", 1.7)

# =============== 01 ENCOURAÇADO ===============
@larga
def a1(im, d, t, Wd):
    ta = Wd("afundar")
    x = mover(t, 0, 3.5, -300, 520)
    elev = 14 * ramp(t, ta - 0.8, 0.8)
    r = navio_g(d, x, Y, 1.15, "encouracado", anda=1.0 if t < 3.5 else 0.3, elev=elev)
    alvo = (1180, Y - 10)
    dy, ang = afunda(t, ta + 2.2 if t > ta + 2.2 else None, 5)
    navio_g(d, 1180, Y + dy, 0.35, "cruzador", vira=-1, ang=-ang, dano=ramp(t, ta + 1.4, 0.5) if t > ta + 1.3 else 0)
    oceano(d)
    for i, b in enumerate(r["bocas"]):
        disparo(d, t, ta + i * 0.12, b, 1, 0.9)
        if b: granada_naval(d, t, ta + i * 0.12, b, (alvo[0] - 40 + i * 25, alvo[1]), 180, 1.3)
    if t > ta + 1.3: explosao(d, t, ta + 1.4, 1180, Y - 30, 50)
    callout(d, t, Wd("aco grosso"), r["proa"][0] - 140, Y - 20, r["proa"][0] - 60, 640, "AÇO GROSSO", WHITE)
    callout(d, t, Wd("torres que giram"), r["bocas"][0][0] - 30, r["bocas"][0][1], r["bocas"][0][0] + 40, 330, "TORRES QUE GIRAM")
    tag(d, t, Wd("50 anos"), 640, 100, "QUASE 50 ANOS NO TOPO DO MAR", (30, 60, 130))
    label(d, 1180, Y + 60, "DE LONGE", ramp(t, ta + 1.3), 16, GOLD)

def a2(im, d, t, Wd):
    t10 = Wd("10 canhoes"); tv = Wd("velhos")
    for i in range(3):
        xo = 220 + i * 420; p = ramp(t, tv, 0.5)
        if p > 0: navio_g(d, xo, 690, 0.42, "cruzador", cor=(140, 120, 96), a=int(200 * p))
    r = navio_g(d, 640, 420, 1.25, "encouracado", anda=0.5, elev=6 * math.sin(NOW[0] * 1.5))
    oceano(d, 420, 190, 0, 1280)
    numcard(d, t, Wd("dreadnought"), 200, 140, "1906", "HMS DREADNOUGHT", 260)
    for i in range(10):
        p = pop(ramp(t, t10 + i * 0.1, 0.3))
        if p > 0:
            cx = 640 + (i - 4.5) * 52; d.ellipse(P((cx - 14 * p, 160 - 14 * p), (cx + 14 * p, 160 + 14 * p)), fill=A(GOLD, 255))
    label(d, 640, 200, "10 CANHÕES GRANDES DO MESMO CALIBRE", ramp(t, t10 + 0.8), 16, WHITE)
    for b in r["bocas"]:
        if b: disparo(d, t, t10 + 1.0, b, 1, 1.0)
    for i in range(3):
        if t > tv + 0.6: xmark(d, t, tv + 0.6 + i * 0.2, 220 + i * 420, 630, 24)
    tag(d, t, tv, 640, 560, "TODOS OS OUTROS FICARAM VELHOS", RED)

@larga
def a3(im, d, t, Wd):
    tb = Wd("1910")
    for i, (nome, yy) in enumerate((("MINAS GERAES", Y - 40), ("SÃO PAULO", Y))):
        x = mover(t, 0.3 + i * 0.6, 4.0, -400 - i * 200, 380 + i * 480)
        r = navio_g(d, x, yy, 0.8 - 0.1 * (1 - i), "encouracado", anda=1.0 if t < 4.6 else 0.3, elev=5)
        label(d, x, yy - 190, nome, ramp(t, tb + 0.5 + i * 0.4), 16, GOLD)
        if i == 0: oceano(d, Y - 40, 120)
    oceano(d)
    numcard(d, t, tb, 640, 130, "1910", "CHEGAM AO BRASIL", 260)
    bandeira(d, 1120, 120, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    label(d, 640, 230, "CONSTRUÍDOS NA INGLATERRA", ramp(t, Wd("inglaterra")), 18, WHITE)
    tag(d, t, Wd("mais poderosos"), 640, 680, "ENTRE OS MAIS PODEROSOS DO PLANETA", (40, 120, 70))

@larga
def a4(im, d, t, Wd):
    tr = Wd("se revoltaram"); tap = Wd("apentaram"); tab = Wd("abolidos")
    cidade(d, 470, 255, 0, 420, 5, (60, 72, 96))
    costa(d, 0, 430, 480, 30, (64, 80, 70), -1)
    elev = 10 * ramp(t, tap, 1.0)
    r = navio_g(d, 860, 500, 0.9, "encouracado", vira=-1, elev=elev)
    oceano(d, 500)
    d.rectangle(P((0, 640), (1280, 720)), fill=(84, 70, 56, 255))            # cais em primeiro plano
    for i in range(4):
        m = marinheiro(-80 - i * 70, 650, 0.62)
        m.acao(tr, "walk", ate=360 + i * 90, vel=130).acao(tr + 3.6 + i * 0.1, "point"); m.desenhar(d, t)
    tag(d, t, tr, 640, 90, "REVOLTA DA CHIBATA · 1910", RED)
    numcard(d, t, Wd("joao candido"), 1100, 200, "JOÃO", "CÂNDIDO", 220)
    if t > tap: label(d, 200, 400, "RIO DE JANEIRO", ramp(t, tap), 16, GOLD)
    p = ramp(t, Wd("castigos"), 0.4)
    if p > 0:
        chibata(d, 640, 230, 1.2, int(255 * p))
        if t > tab: xmark(d, t, tab, 640, 210, 50)
    label(d, 640, 320, "CASTIGOS ABOLIDOS", ramp(t, tab + 0.3), 20, GOLD)

@larga
def a5(im, d, t, Wd):
    tav = Wd("afundado por avioes"); te = Wd("era do canhao")
    dy, ang = afunda(t, tav + 3.0 if t > tav + 3.0 else None, 5)
    r = navio_g(d, 600, Y + dy, 1.15, "yamato", ang=ang, elev=8, dano=ramp(t, tav + 1.5, 0.8) if t > tav + 1.4 else 0)
    oceano(d)
    numcard(d, t, Wd("460"), 1080, 140, "460 MM", "YAMATO · JAPÃO", 260)
    flag(d, 1080, 260, "japao", 70, 46, int(255 * ramp(t, 0.3)))
    for i in range(4):
        t0 = tav - 0.2 + i * 0.35
        x, y, an = fly(d, t, t0, 3.0, (1400, 140 + i * 40), (-200, 260 + i * 30), "p47", 0.45, vira=-1, trilha=False) if t > t0 else (0, 0, 0)
        if t0 + 1.1 < t < t0 + 1.9:
            u = (t - t0 - 1.1) / 0.8; bx = 1400 - 1600 * ((t0 + 1.1 - t0) / 3.0) - 120 * u; by = 160 + i * 40 + (Y - 120 - i * 40) * u * u
            d.ellipse(P((bx - 5, by - 5), (bx + 5, by + 5)), fill=(40, 40, 40, 255))
        if t > t0 + 1.9: explosao(d, t, t0 + 1.9, 520 + i * 60, Y - 70, 45)
    numcard(d, t, Wd("1945"), 200, 140, "1945", "AFUNDADO POR AVIÕES", 260)
    bigtext(d, t, te, 640, 650, "A ERA DO CANHÃO GIGANTE ACABOU", 40)

# =============== 02 PORTA-AVIÕES ===============
@larga
def b1(im, d, t, Wd):
    ta = Wd("ele leva avioes")
    r = navio_g(d, 560, Y, 1.0, "porta_avioes", anda=0.6)
    navio_g(d, 1150, Y - 20, 0.3, "encouracado", a=int(255 * (1 - ramp(t, 0.4, 0.8))))
    oceano(d)
    xmark(d, t, 0.6, 1150, Y - 70, 30)
    for i in range(3):
        t0 = ta + i * 0.7
        if t > t0: fly(d, t, t0, 2.4, r["cat0"], (1500, 120 + i * 30), "f18", 0.45, arco=0, curva="acelera", chama=1)
    arrow(d, t, Wd("centenas"), 700, 200, 1220, 200)
    label(d, 960, 170, "CENTENAS DE KM", ramp(t, Wd("centenas")), 18, GOLD)
    tag(d, t, 0.3, 640, 90, "EM VEZ DE CANHÕES, AVIÕES", (30, 60, 130))

def b2(im, d, t, Wd):
    r = navio_g(d, 640, 470, 1.25, "porta_avioes", anda=0.4)
    oceano(d, 470, 200)
    tag(d, t, Wd("nimitz"), 640, 90, "CLASSE NIMITZ · NOVO FORD", (30, 60, 130))
    numcard(d, t, Wd("100 mil"), 250, 600, "100.000 t", "DESLOCAMENTO", 260)
    numcard(d, t, Wd("60 aeronaves"), 640, 600, "~60", "AERONAVES", 220)
    numcard(d, t, Wd("5 mil"), 1030, 600, "~5.000", "TRIPULANTES", 240)
    bigtext(d, t, Wd("uma cidade"), 640, 190, "UMA CIDADE NO MEIO DO OCEANO", 40)

@larga
def b3(im, d, t, Wd):
    taf = Wd("afundado pela")
    navio_g(d, 330, Y - 30, 0.62, "porta_avioes", cor=(126, 130, 136)); oceano(d, Y - 30, 120)
    dy, ang = afunda(t, taf if t > taf else None, 4.5)
    navio_g(d, 960, Y + dy, 0.62, "porta_avioes", ang=ang, cor=(132, 134, 138))
    oceano(d)
    bandeira(d, 640, 110, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    label(d, 330, Y + 60, "MINAS GERAIS · 1960–2001", ramp(t, Wd("minas gerais")), 16, GOLD)
    label(d, 960, Y + 60, "SÃO PAULO · EX-FRANCÊS", ramp(t, Wd("sao paulo")), 16, GOLD)
    flag(d, 1100, 200, "franca", 60, 40, int(255 * ramp(t, Wd("franca"))))
    numcard(d, t, taf, 960, 260, "2023", "AFUNDADO PELA MARINHA", 260)

@larga
def b4(im, d, t, Wd):
    tc = Wd("catapulta"); tp = Wd("no pouso"); ta = Wd("acelera tudo"); te = Wd("errar o cabo")
    r = navio_g(d, 560, Y, 1.25, "porta_avioes", anda=0.4, cat=1)
    oceano(d)
    cx0, cy0 = r["cat0"]; cx1, cy1 = r["cat1"]
    # decolagem pela catapulta
    if t < tc: caca(d, cx0, cy0 - 14, 0.42, "f18")
    elif t < tc + 3.5:
        u = (t - tc) / 1.2
        if u < 1: x = cx0 + (cx1 - cx0) * u * u; y = cy0 - 14; an = 0
        else: v = (t - tc - 1.2); x = cx1 + 420 * v; y = cy1 - 14 - 90 * v * v; an = 14
        caca(d, x, y, 0.42, "f18", ang=an, chama=1)
        if u < 1: smoke(d, cx0 + 20, cy0 - 6, 24, 120, seed=3, col=(230, 230, 235))
    numcard(d, t, Wd("240"), 1080, 130, "240 KM/H", "EM ~2 SEGUNDOS", 260)
    # pouso: gancho agarra o cabo e o piloto acelera tudo
    if t > tp - 1.5:
        kx, ky = r["cabo"]
        u = min(1.0, (t - tp + 1.5) / 1.5)
        x = -200 + (kx + 40 - (-200)) * u; y = 200 + (ky - 14 - 200) * u
        if u >= 1: x = kx + 40 + 90 * (1 - math.exp(-(t - tp) * 3)); y = ky - 14
        if t < te: caca(d, x, y, 0.42, "f18", ang=-6 * (1 - u), gancho=True, chama=1 if t > ta else 0)
        if u >= 1 and t < te: d.line(P((kx, ky), (x - 30, y + 8)), fill=(30, 30, 30, 255), width=2 * S)
    callout(d, t, Wd("gancho"), r["cabo"][0], r["cabo"][1], r["cabo"][0] - 60, 330, "GANCHO NO CABO")
    tag(d, t, ta, 640, 90, "NO TOQUE: POTÊNCIA MÁXIMA", RED)
    if t > te:   # errou o cabo: arremete
        v = t - te; caca(d, r["cabo"][0] + 200 + 520 * v, r["cabo"][1] - 14 - 60 * v * v, 0.42, "f18", ang=12, chama=1, gancho=True)
        label(d, 640, 150, "ERROU? DECOLA DE NOVO", ramp(t, te), 18, GOLD)

@larga
def b5(im, d, t, Wd):
    ts = Wd("nunca anda sozinho"); ta = Wd("alvo mais")
    r = navio_g(d, 640, Y - 30, 0.9, "porta_avioes", anda=0.4); oceano(d, Y - 30, 150)
    for i, (m, x, y, s) in enumerate((("cruzador", 220, Y + 40, 0.45), ("destroier", 1080, Y + 40, 0.45), ("fragata", 640, Y + 90, 0.42))):
        p = ramp(t, ts + i * 0.3, 0.6)
        if p > 0: navio_g(d, x + (1 - p) * (-400 if x < 640 else 400), y, s, m, anda=0.6, a=int(255 * p))
    oceano(d, Y + 40, 120)
    if t > ta:
        d.ellipse(P((640 - 90, Y - 130), (640 + 90, Y + 10)), outline=(220, 60, 60, int(220 * ramp(t, ta))), width=3 * S)
        d.line(P((640 - 110, Y - 60), (640 + 110, Y - 60)), fill=(220, 60, 60, int(220 * ramp(t, ta))), width=2 * S)
    tag(d, t, Wd("enorme"), 640, 90, "ENORME · CARO", (30, 60, 130))
    tag(d, t, ta, 640, 150, "O ALVO MAIS DESEJADO", RED)
    label(d, 640, 680, "SEMPRE COM ESCOLTA", ramp(t, ts + 0.5), 20, GOLD)

# =============== 03 CRUZADOR ===============
@larga
def c1(im, d, t, Wd):
    tr = Wd("rapido bastante"); tf = Wd("forte o bastante")
    navio_g(d, 260, Y - 50, 0.55, "encouracado")
    navio_g(d, 1050, Y - 50, 0.55, "destroier"); oceano(d, Y - 50, 140)
    x = 640 if t < tr else mover(t, tr, 3.0, 640, 1500)
    r = navio_g(d, x, Y + 40, 0.75, "cruzador", anda=1.0 if t > tr else 0.2, elev=8 * ramp(t, tf))
    oceano(d, Y + 40)
    label(d, 260, Y - 170, "MAIOR", ramp(t, Wd("menor que")), 15, WHITE)
    label(d, 1050, Y - 150, "MENOR", ramp(t, Wd("maior que")), 15, WHITE)
    tag(d, t, tr, 640, 100, "RÁPIDO", (30, 60, 130))
    tag(d, t, tf, 640, 150, "FORTE", RED)
    if t > tf:
        for i, b in enumerate(r["bocas"]): disparo(d, t, tf + 0.3 + i * 0.2, b, 1, 0.8)

@larga
def c2(im, d, t, Wd):
    tr = Wd("radares"); tm = Wd("misseis em tubos")
    navio_g(d, 300, Y - 40, 0.55, "porta_avioes"); oceano(d, Y - 40, 140)
    r = navio_g(d, 760, Y + 30, 0.95, "cruzador", anda=0.5, vls=ramp(t, tm, 0.4) if t > tm else -1)
    oceano(d, Y + 30)
    if t > tr: pulso_radar(d, t, tr, r["topo"][0], r["topo"][1], 1200, 150, 600)
    for i in range(3): lancamento_vls(d, t, tm + 0.4 + i * 0.6, r["vls"], (1300, 80 + i * 60), 0.6)
    tag(d, t, Wd("ticonderoga"), 760, 90, "TICONDEROGA (EUA)", (30, 60, 130))
    numcard(d, t, Wd("100 misseis"), 1100, 640, "100+", "MÍSSEIS", 200)
    label(d, 300, Y + 40, "PROTEGE O PORTA-AVIÕES", ramp(t, 0.3), 15, GOLD)

@larga
def c3(im, d, t, Wd):
    for i, nome in enumerate(("BARROSO", "TAMANDARÉ")):
        x = mover(t, 0.4 + i * 0.6, 3.5, -300, 380 + i * 520)
        navio_g(d, x, Y - 20 + i * 50, 0.7, "cruzador", cor=(128, 136, 142), anda=1 if t < 4 + i * 0.6 else 0.2, num=["C11", "C12"][i])
        label(d, x, Y - 150 + i * 50, nome, ramp(t, Wd(nome.lower().replace("é", "e")) + 0.2), 16, GOLD)
        if i == 0: oceano(d, Y - 20, 140)
    oceano(d, Y + 30)
    flag(d, 520, 130, "eua", 90, 60, int(255 * ramp(t, Wd("estados unidos"))))
    arrow(d, t, Wd("estados unidos") + 0.3, 590, 130, 690, 130)
    bandeira(d, 760, 130, None, 90, 60, int(255 * ramp(t, Wd("estados unidos") + 0.6)), br=True)
    tag(d, t, Wd("segunda guerra"), 640, 210, "DEPOIS DA 2ª GUERRA", (30, 60, 130))

@larga
def c4(im, d, t, Wd):
    tm = Wd("misseis netuno"); taf = Wd("afundou")
    costa(d, 0, 380, 500, 40, (70, 84, 64), -1)
    hit = tm + 2.4
    dy, ang = afunda(t, hit + 1.5 if t > hit + 1.5 else None, 6)
    r = navio_g(d, 900, Y + dy, 0.95, "cruzador", vira=-1, ang=-ang, cor=(110, 118, 126), dano=ramp(t, hit, 0.6) if t > hit else 0, num="121")
    oceano(d)
    for i in range(2):
        persegue(d, t, tm + i * 0.4, 2.0, (200, 470), (900 + i * 40, Y - 60), 0.5, 60)
    numcard(d, t, Wd("2022"), 200, 140, "2022", "MOSKVA (RÚSSIA)", 260)
    flag(d, 900, 160, "russia", 70, 46, int(255 * ramp(t, Wd("moskva"))))
    label(d, 200, 440, "COSTA", ramp(t, Wd("costa")), 15, GOLD)
    tag(d, t, Wd("segundo a ucrania"), 640, 660, "SEGUNDO UCRÂNIA E EUA: MÍSSEIS NETUNO", (40, 70, 130))

def c5(im, d, t, Wd):
    tn = Wd("quase nenhum")
    navio_g(d, 400, 380, 1.0, "cruzador")
    faixa_mar(d, 100, 700, 380)
    bars(d, t, Wd("caro"), 860, 520, [("TAMANHO", 8, STEEL2), ("CUSTO", 9, RED), ("TRIPULAÇÃO", 7, GOLD)], 10, w=70, gap=60, hmax=260)
    tag(d, t, Wd("grande"), 400, 120, "GRANDE · CARO · MUITA GENTE", (30, 60, 130))
    if t > tn: xmark(d, t, tn, 400, 300, 60)
    label(d, 400, 640, "QUASE NINGUÉM AINDA CONSTRÓI", ramp(t, tn), 20, GOLD)

# =============== 04 DESTRÓIER ===============
@larga
def d1(im, d, t, Wd):
    tt = Wd("lancavam torpedos"); tc = Wd("para cacar"); tn = Wd("encurtou")
    r = navio_g(d, 1020, Y - 30, 0.75, "encouracado", vira=-1, dano=ramp(t, tt + 1.6, 0.5) if t > tt + 1.5 else 0)
    oceano(d, Y - 30, 150)
    boats = []
    for i in range(3):
        x = mover(t, 0.2 + i * 0.3, 3.0, -200 - i * 100, 420 + i * 70)
        if t > tc + 1.6 + i * 0.4:
            explosao(d, t, tc + 1.6 + i * 0.4, x, Y + 30 + i * 20, 40); continue
        navio_g(d, x, Y + 30 + i * 20, 0.32, "patrulha", anda=1.0, num="")
        boats.append((x, Y + 30 + i * 20))
    for i, (bx, by) in enumerate(boats):
        if t > tt + i * 0.2:
            u = min(1.0, (t - tt - i * 0.2) / 1.6); torpedo(d, bx + 60 + (880 - bx) * u, by + 6, 0.6)
    if t > tc:
        x = mover(t, tc, 2.0, -400, 220)
        dr = navio_g(d, x, Y + 70, 0.6, "destroier", anda=1.0)
        for i in range(3): disparo(d, t, tc + 1.2 + i * 0.4, dr["bocas"][0], 1, 0.6)
    oceano(d, Y + 30, 140)
    tag(d, t, Wd("barcos pequenos"), 640, 90, "TORPEDEIROS: PEQUENOS E RÁPIDOS", RED)
    bigtext(d, t, tc + 0.4, 640, 170, "DESTRUIDOR DE TORPEDEIROS", 34)
    tag(d, t, tn, 640, 250, "O NOME VIROU: DESTRÓIER", (30, 60, 130))

@larga
def d2(im, d, t, Wd):
    ta = Wd("derruba avioes"); ts = Wd("caca submarinos"); tt = Wd("alvos em terra")
    costa(d, 980, 1280, 480, 50, (70, 86, 64))
    r = navio_g(d, 520, Y, 0.95, "destroier", anda=0.6, vls=1 if t > ta else -1)
    sx = mover(t, ts - 1, 4, 1400, 900)
    navio_g(d, sx, Y + 120, 0.35, "submarino", vira=-1, anda=1)
    oceano(d)
    if t > ta - 1: x, y, _ = fly(d, t, ta - 1.0, 3.0, (-100, 120), (1400, 160), "mig25", 0.4) if t < ta + 1.2 else (0, 0, 0)
    persegue(d, t, ta, 1.2, r["vls"], lambda tt_: voo(tt_, ta - 1.0, 3.0, (-100, 120), (1400, 160))[:2], 0.5, 50)
    if t > ts: sonar(d, r["sonar"][0] if "sonar" in r else r["proa"][0] - 80, Y + 20, t, 1.0, vira=1, abre=60)
    if t > ts + 1.0: explosao(d, t, ts + 1.8, sx, Y + 110, 40)
    lancamento_vls(d, t, tt, r["vls"], (1120, 450), 0.6, 2.0)
    if t > tt + 2.0: explosao_chao(d, t, tt + 2.0, 1120, 450, 50)
    tag(d, t, Wd("arleigh burke"), 640, 90, "ARLEIGH BURKE (EUA)", (30, 60, 130))
    tag(d, t, Wd("mais comum"), 640, 150, "O MAIS COMUM DAS GRANDES MARINHAS", (60, 70, 90))

def d3(im, d, t, Wd):
    tc = Wd("contra torpedeiro")
    navio_g(d, 640, 470, 1.2, "destroier", anda=0.3, num="D27")
    oceano(d, 470, 200)
    bandeira(d, 640, 110, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    p = 1 - ramp(t, tc - 0.3, 0.3)
    if p > 0: bigtext(d, t, 0.6, 640, 600, "DESTRÓIER", 50, WHITE)
    bigtext(d, t, tc, 640, 600, "CONTRATORPEDEIRO", 50)
    label(d, 640, 670, "CONTRA + TORPEDEIRO: O QUE ELE FOI CRIADO PARA FAZER", ramp(t, Wd("exatamente")), 15, WHITE)

def d4(im, d, t, Wd):
    tc = Wd("centenas")
    navio_g(d, 640, 330, 0.95, "destroier")
    faixa_mar(d, 300, 980, 330)
    numcard(d, t, Wd("bilhoes"), 1050, 140, "US$ BILHÕES", "POR NAVIO", 300)
    for i in range(7):
        m = marinheiro(-60 - i * 60, 640, 0.5); m.acao(tc + i * 0.08, "walk", ate=300 + i * 95, vel=150); m.desenhar(d, t)
    label(d, 640, 690, "CENTENAS DE TRIPULANTES", ramp(t, tc), 18, GOLD)
    tag(d, t, Wd("poucos paises"), 640, 90, "POUCOS PAÍSES CONSEGUEM MANTER", RED)

# =============== 05 FRAGATA ===============
@larga
def e1(im, d, t, Wd):
    ts = Wd("cacar submarinos"); te = Wd("escutar outros")
    navio_g(d, 330, Y - 60, 0.6, "destroier"); label(d, 330, Y - 170, "DESTRÓIER", ramp(t, 0.3), 14, WHITE)
    r = navio_g(d, 900, Y - 60, 0.6, "fragata", num="F40"); label(d, 900, Y - 160, "FRAGATA", ramp(t, 0.6), 14, GOLD)
    oceano(d, Y - 60, 150)
    sx = mover(t, ts, 4, 1400, 1000)
    navio_g(d, sx, Y + 90, 0.32, "submarino", vira=-1, anda=1)
    if t > te: mercante(d, mover(t, te, 3, -400, 420), Y + 40, 0.5, anda=1)
    oceano(d, Y + 40, 120)
    if t > ts: sonar(d, 900, Y - 40, t, 1.0, vira=1, abre=70)
    tag(d, t, Wd("mais barata"), 640, 90, "MENOR E MAIS BARATA", (30, 60, 130))
    tag(d, t, ts, 640, 150, "CAÇA SUBMARINOS · ESCOLTA", RED)

@larga
def e2(im, d, t, Wd):
    x = mover(t, 0, 5.0, -300, 700)
    navio_g(d, x, Y, 1.0, "fragata", num="F40", anda=1.0 if t < 5 else 0.3, elev=5)
    oceano(d)
    tag(d, t, Wd("niteroi"), 640, 90, "CLASSE NITERÓI", (30, 60, 130))
    numcard(d, t, Wd("1970"), 1080, 200, "1970", "ANOS 70", 220)
    bigtext(d, t, Wd("espinha dorsal"), 640, 650, "A ESPINHA DORSAL DA ESQUADRA", 36)

@larga
def e3(im, d, t, Wd):
    ti = Wd("itajai"); tq = Wd("quatro fragatas")
    d.rectangle(P((0, 600), (1280, 720)), fill=(90, 90, 96, 255))
    for gx in (200, 980):     # guindastes do estaleiro
        d.rectangle(P((gx - 8, 240), (gx + 8, 600)), fill=(220, 170, 50, 255))
        d.line(P((gx, 250), (gx + 260, 250)), fill=(220, 170, 50, 255), width=8 * S)
        hx = gx + 120 + 60 * math.sin(NOW[0] * 0.7 + gx); d.line(P((hx, 250), (hx, 330 + 20 * math.sin(NOW[0] + gx))), fill=(40, 40, 40, 255), width=2 * S)
    k = ramp(t, 0.2, 3.0)
    navio_g(d, 640, 560, 1.1, "fragata", num="F200", a=int(120 + 135 * k), balanco=False)
    for i in range(5):
        if t > 0.4 + i * 0.5 and t < 0.6 + i * 0.5: starburst(d, 480 + i * 70, 500, 18, 220, (255, 230, 160), 8)
    tag(d, t, Wd("tamandare"), 640, 90, "CLASSE TAMANDARÉ", (40, 120, 70))
    label(d, 640, 150, "ITAJAÍ · SANTA CATARINA", ramp(t, ti), 18, GOLD)
    for i in range(4):
        p = pop(ramp(t, tq + i * 0.25, 0.35))
        if p > 0:
            cx = 250 + i * 260; cartao(d, cx, 660, 230, 90, p)
            navio_g(d, cx, 660, 0.42 * p, "fragata", num="F20" + str(i), balanco=False)
    bandeira(d, 1160, 150, None, 80, 54, int(255 * ramp(t, Wd("feitas no brasil"))), br=True)

@larga
def e4(im, d, t, Wd):
    tc = Wd("preso em um cabo"); tb = Wd("barulho")
    x = mover(t, 0, 8, 820, 980)
    r = navio_g(d, x, Y - 30, 0.85, "fragata", anda=0.8)
    oceano(d, Y - 30, 230)
    px, py = r["sonar"]
    k = ramp(t, tc, 1.5); ex, ey = px - 700 * k, py + 140 * k
    if k > 0:
        d.line(P((px, py), ((px + ex) / 2, (py + ey) / 2 + 30), (ex, ey)), fill=(30, 30, 30, 255), width=2 * S)
        d.rounded_rectangle(P((ex - 40, ey - 6), (ex + 40, ey + 6)), 6 * S, fill=(240, 160, 50, 255))
        if t > tc + 1.5: sonar(d, ex, ey, t, 1.0, (140, 220, 255), -1, 100)
    if t > tb:
        for i in range(3):
            r_ = 20 + ((NOW[0] * 60 + i * 20) % 60)
            d.arc(P((px - r_, py - r_), (px + r_, py + r_)), 0, 360, fill=(255, 120, 100, int(200 * (1 - r_ / 80))), width=2 * S)
        label(d, px + 40, py + 70, "BARULHO DO MOTOR", ramp(t, tb), 14, (255, 150, 130))
    label(d, ex, ey + 40, "SONAR REBOCADO", ramp(t, tc + 1.0), 15, GOLD)
    sx = mover(t, tc + 1.5, 6, -200, 140); navio_g(d, sx, 670, 0.3, "submarino", anda=1)
    tag(d, t, Wd("centenas de metros"), 640, 90, "CENTENAS DE METROS ATRÁS", (30, 60, 130))

@larga
def e5(im, d, t, Wd):
    ts = Wd("sozinha")
    r = navio_g(d, 640, Y, 0.9, "fragata", vls=1 if t > ts else -1)
    oceano(d)
    bars(d, t, Wd("menos misseis"), 920, 300, [("DESTRÓIER", 9, STEEL2), ("FRAGATA", 4, GOLD)], 10, w=70, gap=60, hmax=200)
    for i in range(5):
        t0 = ts + i * 0.3
        hit = persegue(d, t, t0, 2.4, (100 + i * 40, -40), (640 + (i - 2) * 30, Y - 50), 0.45, 45)
    for i in range(2): lancamento_vls(d, t, ts + 0.6 + i * 0.4, r["vls"], (200 + i * 80, 80), 0.5, 1.2)
    tag(d, t, ts + 1.0, 640, 90, "SOZINHA NÃO SEGURA UM ATAQUE GRANDE", RED)

# =============== 06 CORVETA ===============
@larga
def f1(im, d, t, Wd):
    tl = Wd("litoral")
    navio_g(d, 300, Y - 60, 0.6, "fragata"); label(d, 300, Y - 160, "FRAGATA", ramp(t, 0.3), 14, WHITE)
    costa(d, 820, 1280, 490, 50, (70, 88, 66)); oceano(d, Y - 60, 150)
    x = mover(t, tl, 5, 520, 760) if t > tl else 520
    r = navio_g(d, x, Y + 30, 0.95, "corveta", anda=0.7 if t > tl else 0.2, elev=8)
    oceano(d, Y + 30)
    label(d, 1060, 420, "LITORAL", ramp(t, tl), 16, GOLD)
    callout(d, t, Wd("canhao"), r["bocas"][0][0], r["bocas"][0][1], r["bocas"][0][0] + 80, 340, "CANHÃO")
    callout(d, t, Wd("misseis e sonar"), r["topo"][0] - 30, r["topo"][1] + 60, r["topo"][0] - 120, 300, "MÍSSEIS")
    callout(d, t, Wd("sonar"), r["proa"][0] - 40, Y + 26, r["proa"][0] + 40, 660, "SONAR")
    tag(d, t, Wd("mais barato"), 640, 90, "CASCO BEM MAIS BARATO", (40, 120, 70))
    disparo(d, t, Wd("canhao") + 0.5, r["bocas"][0], 1, 0.7)

@larga
def f2(im, d, t, Wd):
    tb = Wd("corveta barroso")
    x1 = mover(t, 0.2, 4, -300, 380)
    navio_g(d, x1, Y - 40, 0.75, "corveta", num="V30", anda=1 if t < 4.2 else 0.2)
    oceano(d, Y - 40, 150)
    label(d, x1, Y - 150, "CLASSE INHAÚMA", ramp(t, Wd("em auma")), 15, GOLD)
    if t > tb - 0.5:
        x2 = mover(t, tb - 0.5, 3, 1500, 900)
        navio_g(d, x2, Y + 40, 0.85, "corveta", num="V34", vira=-1, anda=1 if t < tb + 2.5 else 0.2)
        label(d, x2, Y - 70, "BARROSO", ramp(t, tb), 15, GOLD)
    oceano(d, Y + 40)
    tag(d, t, Wd("projetou"), 640, 90, "PROJETO E CONSTRUÇÃO BRASILEIROS", (40, 120, 70))
    bandeira(d, 640, 170, None, 80, 54, int(255 * ramp(t, 0.3)), br=True)
    label(d, 640, 680, "ARSENAL DE MARINHA DO RIO DE JANEIRO", ramp(t, Wd("arsenal")), 16, WHITE)

@larga
def f3(im, d, t, Wd):
    tb = Wd("pesca de baleias"); tc = Wd("comboios"); tsub = Wd("submarinos alemaes")
    off = t * 30
    for i in range(3): mercante(d, 300 + i * 360 - off, Y - 20, 0.45, anda=0.8)
    oceano(d, Y - 20, 160)
    for i in range(4):
        p = ramp(t, Wd("centenas") + i * 0.2, 0.5)
        if p > 0: navio_g(d, 140 + i * 360 - off, Y + 50, 0.35, "corveta", cor=(140, 150, 156), anda=1, num="K" + str(10 + i), a=int(255 * p))
    if t > tsub:
        sx = mover(t, tsub, 3, 1300, 1050); navio_g(d, sx, Y + 140, 0.3, "submarino", vira=-1, cor=(70, 74, 70), anda=1)
        for i in range(3):   # cargas de profundidade
            coluna_agua(d, t, tsub + 1.8 + i * 0.4, 1000 + i * 40, Y + 50, 0.8)
    oceano(d, Y + 50, 150)
    flag(d, 1140, 130, "uk", 90, 60, int(255 * ramp(t, 0.2)))
    tag(d, t, 0.3, 640, 90, "2ª GUERRA MUNDIAL", (60, 70, 90))
    p = ramp(t, tb, 0.5) * (1 - ramp(t, tc - 0.4, 0.4))
    if p > 0:
        cartao(d, 640, 290, 420, 220, p)
        barco_pesca(d, 640, 320, 1.2, a=int(255 * p), cor=(60, 70, 80))
        label(d, 640, 370, "DE BARCO BALEEIRO A CORVETA", p, 16, GOLD)
    numcard(d, t, Wd("centenas"), 220, 150, "CENTENAS", "CORVETAS FLOWER", 260)
    tag(d, t, tc, 640, 150, "PROTEGER OS COMBOIOS", (30, 60, 130))

@larga
def f4(im, d, t, Wd):
    tb = Wd("balanca muito"); tc = Wd("menos combustivel"); tl = Wd("perto da costa")
    k = ramp(t, tb, 0.8)
    ang = 9 * k * math.sin(NOW[0] * 2.2); yb = 14 * k * math.sin(NOW[0] * 1.6)
    navio_g(d, 640, Y + yb, 1.0, "corveta", ang=ang, anda=0.6)
    oceano(d, Y)
    for i in range(8):   # ondas grandes
        xx = (i * 190 + NOW[0] * 80) % 1480 - 100; hh = 40 * k
        d.polygon(P((xx - 90, Y + 10), (xx, Y - hh), (xx + 90, Y + 10)), fill=(40, 84, 120, int(220 * k)))
    if t > tc: medidor(d, 900, 150, 280, 1 - 0.8 * ramp(t, tc, 3.0), "COMBUSTÍVEL", GOLD if t < tc + 2 else RED, int(255 * ramp(t, tc)))
    tag(d, t, tb, 300, 140, "BALANÇA MUITO EM MAR ABERTO", RED)
    bigtext(d, t, tl, 640, 660, "O LUGAR DELA É PERTO DA COSTA", 34)

def f5(im, d, t, Wd):
    tc = Wd("comentarios")
    for i, (m, nome, w, kw) in enumerate((("anfibio", "ATLÂNTICO", "atlantico", {}), ("submarino", "RIACHUELO", "riachuelo", {"peri": 1}),
                                           ("fragata", "TAMANDARÉ", "fragata tamandare", {"num": "F200"}))):
        tt = Wd(w); p = ramp(t, tt, 0.4); cx = 250 + i * 390
        if p <= 0: continue
        cartao(d, cx, 380, 340, 260, p)
        navio_g(d, cx, 420, (0.5 if m == "anfibio" else 0.62) * (0.8 + 0.2 * p), m, a=int(255 * p), **kw)
        label(d, cx, 480, nome, p, 20, GOLD)
    tag(d, t, 0.2, 640, 140, "QUAL NAVIO DA MARINHA DO BRASIL?", (40, 120, 70))
    bigtext(d, t, tc, 640, 620, "ESCREVE NOS COMENTÁRIOS", 40)

# =============== 07 NAVIO-PATRULHA ===============
@larga
def g1(im, d, t, Wd):
    tp = Wd("pesca ilegal"); tr = Wd("resgates")
    bx = 900 - 30 * ramp(t, tp + 1.5, 3)
    barco_pesca(d, bx, Y - 10, 0.9)
    x = mover(t, 0, 3.5, -300, 520)
    r = navio_g(d, x, Y + 20, 0.95, "patrulha", anda=1 if t < 3.5 else 0.3)
    oceano(d)
    if t > tp:
        for i in range(3):
            rr = 20 + ((NOW[0] * 60 + i * 25) % 75)
            d.ellipse(P((x + 60 - rr, Y - 80 - rr), (x + 60 + rr, Y - 80 + rr)), outline=(255, 200, 80, int(200 * (1 - rr / 95))), width=2 * S)
    for i, (w, txt) in enumerate((("pesca ilegal", "PESCA ILEGAL"), ("contrabando", "CONTRABANDO"), ("trafico", "TRÁFICO"))):
        pill(d, t, Wd(w), 260 + i * 380, 110, txt, RED)
    if t > tr:   # resgate: boia jogada para alguém na água
        u = min(1, (t - tr) / 0.8); px = 1100
        bx2, by2 = x + (px - x) * u, Y - 60 - 80 * math.sin(u * math.pi) + 50 * u
        d.ellipse(P((bx2 - 16, by2 - 16), (bx2 + 16, by2 + 16)), outline=(240, 100, 60, 255), width=6 * S)
        d.ellipse(P((px - 12, Y + 6), (px + 12, Y + 30)), fill=A(SKIN, 255))
        d.line(P((px + 10, Y + 14), (px + 30, Y - 14 + 6 * math.sin(NOW[0] * 8))), fill=A(SKIN, 255), width=5 * S)
        tag(d, t, tr, 1000, 200, "RESGATE", (40, 120, 70))
    tag(d, t, Wd("vigia o mar"), 640, 190, "VIGIA O MAR DO PAÍS", (30, 60, 130))

def g2(im, d, t, Wd):
    ta = Wd("amazonia azul"); tm = Wd("tamanho da amazonia"); tmc = Wd("macae")
    def blob(cx, cy, r, cor, a):
        pts = [(cx + r * (1 + 0.18 * math.sin(k * 3 + cx)) * math.cos(k), cy + r * (1 + 0.15 * math.cos(k * 4)) * math.sin(k)) for k in [i * math.pi / 18 for i in range(36)]]
        d.polygon(P(*pts), fill=A(cor, a))
    p1 = ramp(t, ta, 0.6); p2 = ramp(t, tm, 0.6)
    if p1 > 0: blob(450, 330, 170 * pop(p1), (40, 110, 180), 255); label(d, 450, 330, "AMAZÔNIA AZUL", p1, 22, WHITE)
    if p2 > 0: blob(850, 330, 170 * pop(p2), (50, 130, 70), 255); label(d, 850, 330, "AMAZÔNIA", p2, 22, WHITE)
    label(d, 650, 330, "=", p2, 40, GOLD)
    numcard(d, t, Wd("milhoes"), 640, 110, "MILHÕES", "DE KM² DE MAR", 260)
    x = mover(t, 0, 12, -150, 900)
    navio_g(d, x, 620, 0.75, "patrulha", num="P70", anda=1); faixa_mar(d, 0, 1280, 620, 100)
    label(d, 640, 560, "O MAR DO BRASIL", ramp(t, 0.2) * (1 - ramp(t, ta, 0.3)), 22, GOLD)
    label(d, x, 690, "CLASSE MACAÉ · FEITA NO BRASIL", ramp(t, tmc + 0.5), 15, GOLD)

@larga
def g3(im, d, t, Wd):
    tp = Wd("plataformas")
    plataforma(d, 900, Y, 1.0, fundo=720)
    x = 380 + 220 * math.sin((t - 0.0) * 0.5)
    navio_g(d, x, Y + 40, 0.75, "patrulha", vira=1 if math.cos(t * 0.5) > 0 else -1, anda=1)
    oceano(d)
    d.rectangle(P((862, Y + 4), (878, 720)), fill=(60, 64, 70, 200)); d.rectangle(P((922, Y + 4), (938, 720)), fill=(60, 64, 70, 200))
    tag(d, t, Wd("petroleo"), 640, 90, "PETRÓLEO NO FUNDO DO MAR", (30, 60, 130))
    label(d, 900, 300, "PROTEGER AS PLATAFORMAS", ramp(t, tp), 18, GOLD)

@larga
def g4(im, d, t, Wd):
    tl = Wd("armas leves"); tg = Wd("navio de guerra de verdade"); tc = Wd("nao tem chance")
    xp = 520 if t < tg else mover(t, tg + 0.5, 3, 520, -300)
    vira = 1 if t < tg + 0.4 else -1
    r = navio_g(d, xp, Y + 20, 0.9, "patrulha", vira=vira, anda=0.4 if t < tg else 1)
    if t > tg: navio_g(d, mover(t, tg, 2.5, 1600, 1000), Y - 20, 1.0, "destroier", vira=-1, anda=1, elev=10)
    oceano(d)
    if tl < t < tg:
        for i in range(4): disparo(d, t, tl + 0.4 + i * 0.5, r["bocas"][0], 1, 0.5)
    tag(d, t, tl, 640, 90, "ARMAS LEVES: CANHÃO PEQUENO E METRALHADORAS", (60, 70, 90))
    if t > tc: xmark(d, t, tc, 640, 220, 50)
    label(d, 640, 300, "SEM CHANCE", ramp(t, tc), 22, GOLD)

# =============== 08 SUBMARINO CONVENCIONAL ===============
@larga
def h1(im, d, t, Wd):
    tm = Wd("quando mergulha")
    k = ramp(t, tm, 2.5)
    x = mover(t, 0, 9, 300, 900)
    navio_g(d, x, Y - 2 + 150 * k, 1.0, "submarino", anda=1, ang=-4 * math.sin(k * math.pi))
    oceano(d, Y, 150 + 60 * (1 - k))
    if k < 0.3:
        for i in range(4): smoke(d, x + 60 - i * 26, Y - 70 - i * 14, 14 + i * 6, int(110 * (1 - k / 0.3)), seed=i, col=(90, 90, 96))
    tag(d, t, Wd("diesel"), 340, 110, "SUPERFÍCIE: MOTOR A DIESEL", (120, 80, 40))
    if t > tm: bateria(d, 1000, 120, 1.0 - 0.1 * ramp(t, tm, 6), ramp(t, tm)); label(d, 1000, 175, "SUBMERSO: BATERIAS", ramp(t, tm), 16, GOLD)
    if k > 0.6: bolhas(d, x - 190, Y + 150 * k, 1.2, 10)

@larga
def h2(im, d, t, Wd):
    x = mover(t, 0, 5, -300, 640)
    navio_g(d, x, Y - 2, 1.1, "submarino", anda=1 if t < 5 else 0.2, peri=ramp(t, 4, 1), num="S40")
    oceano(d, Y, 180)
    tag(d, t, Wd("itaguai"), 640, 90, "ITAGUAÍ · RIO DE JANEIRO", (40, 120, 70))
    tag(d, t, Wd("riachuelo"), 640, 150, "CLASSE RIACHUELO", (30, 60, 130))
    flag(d, 1080, 260, "franca", 70, 46, int(255 * ramp(t, Wd("francesa"))))
    label(d, 1080, 310, "ORIGEM FRANCESA", ramp(t, Wd("francesa")), 14, WHITE)
    numcard(d, t, Wd("2022"), 220, 260, "2022", "EM SERVIÇO", 220)

@larga
def h3(im, d, t, Wd):
    tn = Wd("o reator nuclear nunca"); tb = Wd("bombas que resfriam")
    fundo_submerso(d)
    xc = mover(t, 0, 10, 160, 420); xn = mover(t, 0, 10, 760, 1000)
    navio_g(d, xc, 300, 0.7, "submarino", anda=1); label(d, xc, 380, "BATERIAS", ramp(t, 0.4), 16, GOLD)
    navio_g(d, xn, 560, 0.62, "sub_nuclear", anda=1); label(d, xn, 640, "NUCLEAR", ramp(t, 0.8), 16, WHITE)
    if t > tn:
        glow(d, xn - 40, 560, 26 + 4 * math.sin(NOW[0] * 6), 200, (120, 240, 160))
    if t > tb:
        for i in range(4):
            r_ = 20 + ((NOW[0] * 80 + i * 30) % 120)
            d.ellipse(P((xn - 60 - r_, 560 - r_), (xn - 60 + r_, 560 + r_)), outline=(255, 140, 110, int(200 * (1 - r_ / 140))), width=2 * S)
        label(d, xn, 470, "BOMBAS = BARULHO", ramp(t, tb), 16, (255, 150, 130))
    tag(d, t, Wd("mais silencioso"), 640, 90, "SÓ NAS BATERIAS: MAIS SILENCIOSO", (40, 120, 70))
    label(d, xc, 250, "SILÊNCIO", ramp(t, Wd("mais silencioso") + 0.4), 18, (140, 220, 255))

@larga
def h4(im, d, t, Wd):
    ts = Wd("snorkel"); tf = Wd("mais facil")
    k = ramp(t, Wd("sobe perto"), 2.0)
    navio_g(d, 560, Y + 150 - 110 * k, 1.0, "submarino", anda=1, snorkel=ramp(t, ts, 0.8))
    oceano(d, Y, 140)
    bateria(d, 1060, 130, 1 - 0.85 * ramp(t, 0.3, 2.5) + 0.6 * ramp(t, ts + 1.0, 4))
    label(d, 1060, 185, "BATERIA", 1, 14, WHITE)
    if t > ts + 0.5:
        for i in range(4): smoke(d, 560 + 70 + i * 6, Y - 40 - i * 22 - 10 * ((NOW[0] * 2 + i) % 1), 10 + i * 5, 140, seed=i, col=(110, 110, 116))
        label(d, 560 + 70, Y - 140, "SNORKEL: O DIESEL RESPIRA", ramp(t, ts + 0.5), 15, GOLD)
    if t > tf - 1:
        x, y, _ = fly(d, t, tf - 1, 5, (-150, 160), (1450, 140), "drone", 0.5, trilha=False)
        pulso_radar(d, t, tf - 0.2, x, y, 630, Y - 30, 700)
    tag(d, t, tf, 640, 90, "NESSA HORA FICA MAIS FÁCIL DE ACHAR", RED)

# =============== 09 SUBMARINO NUCLEAR ===============
@larga
def i1(im, d, t, Wd):
    tr = Wd("reator"); tm = Wd("meses")
    fundo_submerso(d)
    x = mover(t, 0, 12, 200, 900)
    r = navio_g(d, x, 400, 1.1, "sub_nuclear", anda=1)
    bolhas(d, x - 280, 400, 1.3, 12)
    if t > tr:
        glow(d, x - 40, 400, 34 + 5 * math.sin(NOW[0] * 5), 220, (120, 240, 160))
        callout(d, t, tr, x - 40, 400, x - 160, 250, "REATOR")
    tag(d, t, Wd("nao precisa de ar"), 640, 90, "NÃO PRECISA DE AR", (30, 60, 130))
    if t > tm:
        n = 1 + int(min(5, (t - tm) * 2)); calendario(d, 1100, 600, f"{n}", ramp(t, tm), "MESES DEBAIXO D'ÁGUA")

def i2(im, d, t, Wd):
    tp = Wd("alguns paises")
    navio_g(d, 640, 300, 0.9, "sub_nuclear", num="571")
    faixa_mar(d, 300, 980, 300)
    numcard(d, t, Wd("1954"), 640, 120, "1954", "USS NAUTILUS (EUA)", 280)
    for i, (pais, w) in enumerate((("eua", "estados unidos"), ("russia", "russia"), ("china", "china"), ("uk", "reino unido"), ("franca", "franca"), ("india", "india"))):
        p = pop(ramp(t, Wd(w), 0.35))
        if p > 0: flag(d, 190 + i * 180, 480, pais, 110 * p, 72 * p)
    label(d, 640, 560, "SÓ ALGUNS PAÍSES", ramp(t, tp), 18, GOLD)

@larga
def i3(im, d, t, Wd):
    tg = Wd("nesse grupo")
    d.rectangle(P((0, 600), (1280, 720)), fill=(90, 90, 96, 255))
    k = ramp(t, 0.2, 4.0)
    navio_g(d, 640, 520, 1.0, "sub_nuclear", num="SN10", a=int(110 + 145 * k), balanco=False)
    for xx in range(260, 1040, 70):      # andaime
        d.line(P((xx, 420), (xx, 600)), fill=(200, 170, 60, int(220 * (1 - k * 0.6))), width=2 * S)
    d.line(P((260, 440), (1040, 440)), fill=(200, 170, 60, int(220 * (1 - k * 0.6))), width=2 * S)
    for i in range(6):
        if 0 < t - 0.3 - i * 0.6 < 0.15: starburst(d, 400 + i * 80, 500, 18, 220, (255, 230, 160), 8)
    tag(d, t, Wd("alvaro alberto"), 640, 90, "ÁLVARO ALBERTO (EM CONSTRUÇÃO)", (40, 120, 70))
    for i, pais in enumerate(("eua", "russia", "china", "uk", "franca", "india")): flag(d, 230 + i * 120, 200, pais, 70, 46, int(200 * ramp(t, tg - 0.6)))
    p = pop(ramp(t, tg, 0.5))
    if p > 0: flag(d, 230 + 6 * 120, 200, "br", 80 * p, 54 * p)

@larga
def i4(im, d, t, Wd):
    to = Wd("oxigenio"); ta = Wd("agua doce"); tc = Wd("comida")
    fundo_submerso(d)
    navio_g(d, 520, 420, 1.0, "sub_nuclear", anda=1)
    for i, (tt, txt, cor) in enumerate(((to, "O2", (140, 220, 255)), (ta, "H2O", (120, 200, 240)))):
        if t > tt:
            for j in range(5):
                u = (NOW[0] * 0.6 + j / 5) % 1; bx = 420 + i * 200 + 20 * math.sin(j + NOW[0]); by = 360 - 200 * u
                d.ellipse(P((bx - 22, by - 22), (bx + 22, by + 22)), outline=A(cor, 220 * (1 - u)), width=2 * S)
                label(d, bx, by, txt, 1 - u, 13, WHITE)
    label(d, 520, 520, "FEITOS DA ÁGUA DO MAR", ramp(t, to + 0.5), 16, GOLD)
    if t > tc:
        medidor(d, 900, 180, 300, 1 - 0.85 * ramp(t, tc, 3.0), "COMIDA DA TRIPULAÇÃO", GOLD if t < tc + 2 else RED, int(255 * ramp(t, tc)))
    tag(d, t, Wd("nao e o combustivel"), 640, 90, "O LIMITE NÃO É O COMBUSTÍVEL", (30, 60, 130))
    bigtext(d, t, tc + 0.3, 640, 650, "É A COMIDA", 44)

def i5(im, d, t, Wd):
    tm = Wd("muito maior")
    fundo_submerso(d)
    navio_g(d, 640, 300, 1.0, "sub_nuclear", anda=1)
    navio_g(d, 640, 470, 1.0, "submarino", a=int(255 * ramp(t, tm - 0.3)), anda=1)
    label(d, 640, 380, "NUCLEAR", 1, 16, WHITE); label(d, 640, 540, "CONVENCIONAL", ramp(t, tm), 16, GOLD)
    numcard(d, t, Wd("carissimo"), 230, 130, "$$$", "CARÍSSIMO", 220)
    tag(d, t, Wd("industria nuclear"), 640, 640, "EXIGE UMA INDÚSTRIA NUCLEAR INTEIRA", RED)

# =============== 10 NAVIO ANFÍBIO ===============
@larga
def j1(im, d, t, Wd):
    th = Wd("helicopteros"); tv = Wd("veiculos"); tdes = Wd("desembarque")
    praia(d, 860)
    r = navio_g(d, 360, Y - 20, 0.85, "anfibio")
    oceano(d, Y - 20, 215, 0, 900)
    for i in range(2):
        t0 = th + i * 0.5
        if t > t0:
            u = min(1, (t - t0) / 3.0); hx = 220 + i * 90 + (1050 - 220 - i * 90) * ease(u); hy = Y - 90 - 160 * math.sin(u * math.pi) + (u > 0.95) * 0
            helicoptero(d, hx, hy, 0.35, ang=-6 if u < 1 else 0)
            for k in range(2): d.line(P((hx - 70 * math.cos(NOW[0] * 30 + k), hy - 20), (hx + 70 * math.cos(NOW[0] * 30 + k), hy - 20)), fill=(40, 40, 40, 200), width=2 * S)
    for i in range(2):
        t0 = tv + i * 0.6
        if t > t0:
            x = mover(t, t0, 3.0, 560, 900 + i * 40)
            lancha_desembarque(d, x, Y + 40 + i * 30, 0.8, rampa=ramp(t, t0 + 3.0, 0.5), anda=1 if t < t0 + 3 else 0)
    for i in range(5):
        s_ = fuzileiro(940 + i * 10, Y + 70 + (i % 2) * 30, 0.42)
        s_.acao(tv + 3.6 + i * 0.25, "run", ate=1060 + i * 45, vel=240); s_.desenhar(d, t) if t > tv + 3.6 + i * 0.25 else None
    tag(d, t, Wd("tropas"), 640, 90, "TROPAS · VEÍCULOS · HELICÓPTEROS", (30, 60, 130))
    bigtext(d, t, tdes, 640, 170, "O DESEMBARQUE", 38)

@larga
def j2(im, d, t, Wd):
    tf = Wd("fuzileiros")
    r = navio_g(d, 640, Y, 1.05, "anfibio", num="A140", anda=0.5)
    oceano(d)
    hx, hy = r["heli"]
    for i in range(2):
        t0 = Wd("helicopteros") + i * 0.8; u = max(0, min(1, (t - t0) / 3.0))
        helicoptero(d, hx + i * 90 + 300 * u, hy - 18 - 260 * u * u, 0.3)
        d.line(P((hx + i * 90 + 300 * u - 60 * math.cos(NOW[0] * 30), hy - 34 - 260 * u * u), (hx + i * 90 + 300 * u + 60 * math.cos(NOW[0] * 30), hy - 34 - 260 * u * u)), fill=(40, 40, 40, 200), width=2 * S)
    tag(d, t, Wd("atlantico"), 640, 90, "PHM ATLÂNTICO · O MAIOR DA MARINHA", (40, 120, 70))
    flag(d, 140, 200, "uk", 80, 54, int(255 * ramp(t, Wd("reino unido"))))
    arrow(d, t, Wd("reino unido") + 0.3, 200, 200, 290, 200)
    flag(d, 350, 200, "br", 80, 54, int(255 * ramp(t, Wd("reino unido") + 0.6)))
    tag(d, t, Wd("capitania"), 1060, 200, "NAVIO CAPITÂNIA", (30, 60, 130))
    cais_concreto(d, 0, 760, 650)                       # os fuzileiros andam no cais, nunca em cima da água
    for i in range(5):
        f = fuzileiro(-60 - i * 50, 690, 0.48); f.acao(tf, "walk", ate=280 + i * 80, vel=150); f.desenhar(d, t)
    label(d, 640, 690, "FUZILEIROS NAVAIS", ramp(t, tf + 0.5), 16, GOLD)

@larga
def j3(im, d, t, Wd):
    ta = Wd("afundam a popa"); te = Wd("enchem uma doca"); tl = Wd("lanchas de desembarque"); tb = Wd("baia da marinha")
    k = ramp(t, ta, 2.0)
    r = navio_g(d, 720, Y + 14 * k, 1.1, "doca", ang=4 * k, doca=ramp(t, te, 1.2), num="G40")
    dx, dy = r["doca"]
    for i in range(3):
        t0 = tl + i * 0.9
        if t > t0:
            x = mover(t, t0, 3.0, dx + 30, 120 - i * 120, ease)
            lancha_desembarque(d, x, Y + 20 + i * 18, 0.7, vira=-1, anda=1)
    oceano(d)
    if t > te:
        for j in range(4):
            u = (NOW[0] * 0.8 + j / 4) % 1; d.arc(P((dx - 20 - 40 * u, Y - 10 - 10 * u), (dx + 20 + 40 * u, Y + 10 + 10 * u)), 180, 360, fill=(230, 240, 250, int(200 * (1 - u))), width=2 * S)
    callout(d, t, te, dx, Y - 20, dx + 60, 320, "DOCA ALAGADA")
    tag(d, t, ta, 640, 90, "A POPA AFUNDA DE PROPÓSITO", (30, 60, 130))
    tag(d, t, tb, 1040, 200, "NDM BAHIA · MARINHA DO BRASIL", (40, 120, 70))

@larga
def j4(im, d, t, Wd):
    tm = Wd("misseis e artilharia"); td = Wd("nao se defende")
    praia(d, 980)
    r = navio_g(d, 620, Y - 10, 0.9, "anfibio", dano=ramp(t, tm + 2.4, 0.6) if t > tm + 2.3 else 0)
    oceano(d, Y - 10, 215, 0, 1020)
    salva(d, t, tm, (1180, Y - 90, 30), (620, Y - 40), n=6, cad=0.2, dur=2.0, arco=180, espalha=160)
    persegue(d, t, tm + 0.6, 1.8, (1240, Y - 110), (680, Y - 70), 0.5, 55)
    tag(d, t, Wd("perto da costa"), 640, 90, "PRECISA CHEGAR PERTO DA COSTA", (30, 60, 130))
    tag(d, t, tm, 640, 150, "AO ALCANCE DE MÍSSEIS E ARTILHARIA", RED)
    bigtext(d, t, td, 640, 660, "QUASE NÃO SE DEFENDE SOZINHO", 34)

# =============== 11 CAÇA-MINAS ===============
@larga
def k1(im, d, t, Wd):
    tm = Wd("pelo metal"); te = Wd("explode quando")
    x = mover(t, 0.3, 6, -300, 900)
    boom = te + 2.5 if t > te + 2.5 and x > 560 else None
    if boom is None and x >= 560 and t > te: boom = te + 2.5
    tb = 0.3 + 6 * 0.55
    hit = t > tb
    dy, ang = afunda(t, tb + 0.6 if t > tb + 0.6 else None, 5)
    mercante(d, x if not hit else mover(tb, 0.3, 6, -300, 900), Y + dy, 0.8, anda=0 if hit else 1)
    mina_naval(d, 640, Y + 110, 1.2, corrente=80)
    oceano(d, Y, 170)
    if t > tm and not hit:
        for i in range(3):
            r_ = 30 + i * 30 + 10 * math.sin(NOW[0] * 4)
            d.arc(P((640 - r_, Y + 110 - r_), (640 + r_, Y + 110 + r_)), 200, 340, fill=(240, 120, 110, 180), width=2 * S)
        label(d, 760, Y + 150, "SENTE O METAL", ramp(t, tm), 15, (255, 160, 140))
    if hit: coluna_agua(d, t, tb, 640, Y, 2.0); explosao(d, t, tb, 640, Y - 10, 60)
    tag(d, t, 0.3, 640, 90, "MINA NAVAL", RED)

@larga
def k2(im, d, t, Wd):
    ts = Wd("sonares"); tr = Wd("robos submarinos"); te = Wd("explodem ela")
    r = navio_g(d, 420, Y, 1.4, "caca_minas", guindaste=ramp(t, tr - 0.5, 1.0))
    mina_naval(d, 900, Y + 120, 1.0, corrente=60)
    if t > tr:
        u = min(1, (t - tr) / 2.5); rx = 300 + (900 - 300 - 40) * u; ry = Y + 10 + (Y + 120 - Y - 10) * u
        if t < te + 0.5:
            d.rounded_rectangle(P((rx - 22, ry - 12), (rx + 22, ry + 12)), 5 * S, fill=(240, 190, 40, 255))
            d.line(P((r["guindaste"][0], r["guindaste"][1]), (rx, ry)), fill=(30, 30, 30, 160), width=S)
    oceano(d, Y, 160)
    if t > ts: sonar(d, r["sonar"][0], r["sonar"][1], t, 1.0, vira=1, abre=50)
    if t > te + 0.5: coluna_agua(d, t, te + 0.5, 900, Y, 1.6); starburst(d, 900, Y + 120, 50, int(255 * max(0, 1 - (t - te - 0.5) / 0.3)))
    tag(d, t, Wd("procura e destroi"), 640, 90, "PROCURA E DESTRÓI MINAS", (30, 60, 130))
    label(d, 640, 690, "ROBÔ SUBMARINO", ramp(t, tr), 16, GOLD)

@larga
def k3(im, d, t, Wd):
    tm = Wd("madeira ou de fibra"); ta = Wd("aratu")
    r = navio_g(d, 640, Y, 1.7, "caca_minas", madeira=ramp(t, tm, 1.0), num="M15")
    oceano(d)
    mina_naval(d, 1080, Y + 110, 0.9, corrente=60)
    # ímã que não puxa
    p = ramp(t, Wd("magneticas"), 0.4)
    if p > 0:
        d.arc(P((180, 160), (300, 280)), 180, 360, fill=A(RED, 255 * p), width=16 * S)
        d.rectangle(P((180, 220), (196, 260)), fill=A(RED, 255 * p)); d.rectangle(P((284, 220), (300, 260)), fill=A(RED, 255 * p))
        xmark(d, t, Wd("magneticas") + 0.5, 240, 220, 50)
    tag(d, t, tm, 640, 90, "CASCO DE MADEIRA OU FIBRA DE VIDRO", (120, 80, 40))
    tag(d, t, ta, 640, 150, "CLASSE ARATU · CASCO DE MADEIRA", (40, 120, 70))

@larga
def k4(im, d, t, Wd):
    td = Wd("dias")
    x = mover(t, 0, 12, 180, 520)
    navio_g(d, x, Y, 0.9, "caca_minas", anda=0.3)
    for i in range(5):
        mx = 600 + i * 140
        if x + 120 < mx: mina_naval(d, mx, Y + 100 + (i % 2) * 30, 0.6, corrente=50)
    oceano(d, Y, 170)
    tag(d, t, Wd("lento"), 640, 90, "LENTO · POUCA ARMA", (60, 70, 90))
    if t > td: calendario(d, 1120, 230, str(1 + int(min(6, (t - td) * 2.5))), ramp(t, td), "DIAS PARA LIMPAR UM CANAL")

# =============== 12 REABASTECIMENTO ===============
@larga
def l1(im, d, t, Wd):
    tl = Wd("leva combustivel")
    for i, (m, x) in enumerate((("destroier", 260), ("fragata", 640), ("corveta", 1000))):
        navio_g(d, x, Y - 40, 0.5, m, anda=0.5)
    oceano(d, Y - 40, 150)
    for i in range(3): medidor(d, (260, 640, 1000)[i] - 70, Y - 170, 140, 0.8 - 0.65 * ramp(t, 0.2, 3.0) + 0.75 * ramp(t, tl + 1.0, 2.0), "", RED if t < tl + 1 else GOLD)
    x = mover(t, tl - 1.0, 3, -500, 640)
    navio_g(d, x, Y + 60, 0.8, "reabastecimento", anda=1)
    oceano(d, Y + 60)
    for i, (w, txt, cor) in enumerate((("combustivel", "COMBUSTÍVEL", GOLD), ("comida", "COMIDA", (40, 120, 70)), ("municao", "MUNIÇÃO", RED))):
        pill(d, t, Wd(w), 330 + i * 310, 110, txt, cor)
    label(d, 640, 180, "SEM COMBUSTÍVEL, NENHUMA ESQUADRA VAI LONGE", ramp(t, 0.3), 17, WHITE)

@larga
def l2(im, d, t, Wd):
    tl = Wd("lado a lado"); tm = Wd("mangueiras"); tg = Wd("gastao motta")
    ra = navio_g(d, 640, Y - 40, 0.95, "reabastecimento", anda=1, num="G23")
    oceano(d, Y - 40, 150)
    rb = navio_g(d, 640 + 30 * math.sin(NOW[0] * 0.4), Y + 60, 0.8, "fragata", anda=1)
    oceano(d, Y + 60)
    if t > tm:
        k = ramp(t, tm, 1.2)
        for j, dx in enumerate((-60, 40, 130)):
            x0 = ra["conves"][0] + dx * 0.95; y0 = ra["conves"][1] - 55
            x1 = rb["conves"][0] - 60 + j * 60; y1 = rb["conves"][1]
            xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
            d.line(P((x0, y0), ((x0 + xe) / 2, (y0 + ye) / 2 + 26 * k), (xe, ye)), fill=(30, 30, 30, 255), width=3 * S)
            if k >= 1:   # combustível correndo pela mangueira
                u = (NOW[0] * 1.2 + j * 0.3) % 1
                d.ellipse(P((x0 + (x1 - x0) * u - 4, y0 + (y1 - y0) * u + 26 * 4 * u * (1 - u) - 4), (x0 + (x1 - x0) * u + 4, y0 + (y1 - y0) * u + 26 * 4 * u * (1 - u) + 4)), fill=(250, 200, 60, 255))
    tag(d, t, tl, 640, 90, "LADO A LADO, SEM PARAR", (30, 60, 130))
    label(d, 640, 150, "A POUCAS DEZENAS DE METROS", ramp(t, Wd("dezenas")), 17, GOLD)
    tag(d, t, tg, 640, 680, "NT ALMIRANTE GASTÃO MOTTA", (40, 120, 70))

@larga
def l3(im, d, t, Wd):
    ta = Wd("alvos preferidos"); tv = Wd("volta para casa")
    r = navio_g(d, 520, Y, 0.95, "reabastecimento", dano=ramp(t, ta + 2.2, 0.6) if t > ta + 2.1 else 0)
    if t > tv:
        for i, m in enumerate(("destroier", "fragata")):
            navio_g(d, mover(t, tv, 4, 1000 + i * 120, 1600), Y + 50 + i * 40, 0.4, m, vira=1, anda=1)
    oceano(d)
    persegue(d, t, ta, 2.0, (1350, 120), (560, Y - 60), 0.5, 60)
    tag(d, t, Wd("grande lento"), 640, 90, "GRANDE · LENTO · QUASE SEM ARMAS", (60, 70, 90))
    tag(d, t, ta, 640, 150, "UM DOS ALVOS PREFERIDOS", RED)
    bigtext(d, t, tv, 640, 650, "SEM ELE, A ESQUADRA VOLTA PARA CASA", 32)

# =============== ITENS ===============
ITENS = [
    dict(titulo="ENCOURAÇADO", nome="Encouraçado", st=st1, inicio="encouracado o rei que perdeu", cenas=[
        ("por quase cinquenta anos", "mar", "O REI DO MAR", a1), ("os britanicos lancaram", "mar", "DREADNOUGHT", a2),
        ("e o brasil entrou", "mar", "NO BRASIL", a3), ("o que quase ninguem sabe no mesmo ano", "dusk", "A REVOLTA", a4),
        ("os limites vem dai o maior", "mar", "O LIMITE", a5)]),
    dict(titulo="PORTA-AVIÕES", nome="Porta-aviões", st=st2, inicio="porta avioes o aeroporto", cenas=[
        ("foi ele que tomou", "mar", "O SUCESSOR", b1), ("o maior da atualidade", "mar", "NIMITZ", b2),
        ("o brasil ja teve dois", "mar", "NO BRASIL", b3), ("o que quase ninguem sabe a pista", "mar", "CATAPULTA E CABO", b4),
        ("os limites vem dai ele e enorme", "mar", "O LIMITE", b5)]),
    dict(titulo="CRUZADOR", nome="Cruzador", st=st3, inicio="cruzador o meio termo", cenas=[
        ("o cruzador nasceu", "mar", "O MEIO-TERMO", c1), ("hoje ele protege", "mar", "ESCUDO", c2),
        ("o brasil tambem teve cruzadores", "mar", "NO BRASIL", c3), ("o que quase ninguem sabe em 2022", "mar", "MOSKVA", c4),
        ("os limites vem dai e grande", "navy", "O LIMITE", c5)]),
    dict(titulo="DESTRÓIER", nome="Destróier", st=st4, inicio="o cacador de torpedeiros", cenas=[
        ("no fim do seculo", "mar", "A ORIGEM", d1), ("hoje ele e o navio", "mar", "ARLEIGH BURKE", d2),
        ("o que quase ninguem sabe aqui no brasil", "mar", "CONTRATORPEDEIRO", d3), ("os limites vem dai um destroier", "navy", "O LIMITE", d4)]),
    dict(titulo="FRAGATA", nome="Fragata", st=st5, inicio="fragata a operaria", cenas=[
        ("a fragata e um pouco menor", "mar", "A OPERÁRIA", e1), ("no brasil a classe niteroi", "mar", "NITERÓI", e2),
        ("e agora vem a nova classe", "campo", "TAMANDARÉ", e3), ("o que quase ninguem sabe para ouvir", "mar", "SONAR REBOCADO", e4),
        ("os limites vem dai ela tem menos", "mar", "O LIMITE", e5)]),
    dict(titulo="CORVETA", nome="Corveta", st=st6, inicio="corveta pequena mas com dente", cenas=[
        ("a corveta e menor", "mar", "O LITORAL", f1), ("o brasil projetou", "mar", "NO BRASIL", f2),
        ("o que quase ninguem sabe na segunda guerra", "mar", "COMBOIOS", f3), ("os limites vem dai com casco pequeno", "mar", "O LIMITE", f4),
        ("qual navio da marinha", "navy", "", f5)]),
    dict(titulo="NAVIO-PATRULHA", nome="Navio-patrulha", st=st7, inicio="navio patrulha o guarda do mar", cenas=[
        ("nem todo navio de guerra", "mar", "A VIGIA", g1), ("o brasil chama o seu mar", "navy", "AMAZÔNIA AZUL", g2),
        ("o que quase ninguem sabe boa parte", "mar", "PETRÓLEO", g3), ("os limites vem dai ele tem armas leves", "mar", "O LIMITE", g4)]),
    dict(titulo="SUBMARINO CONVENCIONAL", nome="Submarino convencional", st=st8, inicio="submarino convencional o silencio", cenas=[
        ("o submarino convencional anda", "mar", "DIESEL E BATERIA", h1), ("o brasil fabrica", "mar", "RIACHUELO", h2),
        ("o que quase ninguem sabe andando", "navy", "O SILÊNCIO", h3), ("os limites vem dai as baterias", "mar", "O LIMITE", h4)]),
    dict(titulo="SUBMARINO NUCLEAR", nome="Submarino nuclear", st=st9, inicio="submarino nuclear fica meses", cenas=[
        ("o submarino nuclear tem", "navy", "O REATOR", i1), ("o primeiro foi", "navy", "NAUTILUS", i2),
        ("o brasil esta construindo", "campo", "ÁLVARO ALBERTO", i3), ("o que quase ninguem sabe ele fabrica", "navy", "O LIMITE REAL", i4),
        ("os limites vem dai ele e carissimo", "navy", "O LIMITE", i5)]),
    dict(titulo="NAVIO ANFÍBIO", nome="Navio anfíbio", st=st10, inicio="navio anfibio a ponte", cenas=[
        ("o navio anfibio leva", "mar", "DESEMBARQUE", j1), ("o maior navio da marinha", "mar", "ATLÂNTICO", j2),
        ("o que quase ninguem sabe alguns", "mar", "A DOCA", j3), ("os limites vem dai para desembarcar", "mar", "O LIMITE", j4)]),
    dict(titulo="CAÇA-MINAS", nome="Caça-minas", st=st11, inicio="caca minas o casco", cenas=[
        ("uma mina naval explode", "mar", "A MINA", k1), ("o caca minas procura", "mar", "CAÇADA", k2),
        ("o que quase ninguem sabe muitos", "mar", "CASCO DE MADEIRA", k3), ("os limites vem dai ele e lento", "mar", "O LIMITE", k4)]),
    dict(titulo="REABASTECIMENTO", nome="Navio de reabastecimento", st=st12, inicio="navio de reabastecimento o posto", cenas=[
        ("sem combustivel nenhuma", "mar", "O POSTO", l1), ("o que quase ninguem sabe o abastecimento", "mar", "LADO A LADO", l2),
        ("os limites vem dai ele e grande", "mar", "O LIMITE", l3)]),
]
