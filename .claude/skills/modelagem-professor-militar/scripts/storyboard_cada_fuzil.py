"""Storyboard: Cada Tipo de Fuzil (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (dispara, puxa o ferrolho, ejeta, cai, corre, recarrega...).
Gatilhos escritos como o whisper transcreveu o áudio (ex.: 'ferrolio', 'fuziu', 'minier', 'embel', 'drago 9', 'steyer')."""
import math
from kit import *
from fuzis import *
from anim import Ator
from storyboard_cada_caca import larga, tracer, medidor, bandeira
from armas import tanque, helicoptero, explosao_chao
from jets import radar, caca, explosao

AZUL = (44, 62, 120); VERM = (150, 42, 42); CINZ = (120, 120, 126); FEB = (112, 104, 74); NEVE = (232, 238, 244)
BRANCO = (226, 230, 236)

def sold(x, y, s=1.0, arma="ak47", farda=OLIVE, cap=True, vira=1):
    return Ator(x, y, s, farda=farda, capacete=cap, arma=arma, vira=vira)

def neve(d):
    d.rectangle(P((0, 560), (1280, 720)), fill=A(NEVE, 255))
    for i in range(40):
        u = ((NOW[0] * 0.08 + i * 0.137) % 1.0); x = (i * 197) % 1280 + 20 * math.sin(NOW[0] + i)
        d.ellipse(P((x - 2, u * 720 - 2), (x + 2, u * 720 + 2)), fill=(255, 255, 255, 200))

def arbusto(d, x, y, s=1.0, a=255, cor=(58, 82, 48)):
    for dx, dy, r in ((-40, -10, 34), (0, -26, 40), (40, -8, 32), (-10, 0, 36)):
        d.ellipse(P((x + (dx - r) * s, y + (dy - r) * s), (x + (dx + r) * s, y + (dy + r) * s)), fill=A(cor, a))

def contador(d, t, t0, x, y, n, txt, a=255, dur=None, cor=GOLD):
    p = ramp(t, t0)
    if p <= 0: return
    d.rounded_rectangle(P((x - 90, y - 46), (x + 90, y + 46)), 12 * S, fill=A((16, 24, 40), 235 * p), outline=A(cor, 200 * p), width=2 * S)
    label(d, x, y - 28, f"{n}", p, 34, cor); label(d, x, y + 20, txt, p, 12, WHITE)

def faixa(d, x0, x1, y, frac, txt, cor=GOLD, a=1.0):
    d.rectangle(P((x0, y - 12), (x0 + (x1 - x0) * frac, y + 12)), fill=A(cor, 255 * a))
    label(d, x0 - 14, y - 9, txt, a, 13, WHITE, "r")

def miras_volta(d, t, t0, x, y, r=40, a=1.0):
    if t < t0: return
    k = ramp(t, t0, 0.5)
    d.ellipse(P((x - r * (2 - k), y - r * (2 - k)), (x + r * (2 - k), y + r * (2 - k))), outline=A(RED, 230 * k * a), width=3 * S)

def balas_voando(d, t, t0, x0, y0, x1, y1, n=1, cad=0.5, dur=0.5, a=255):
    for i in range(n):
        tt = t - t0 - i * cad
        if 0 <= tt < dur:
            u = tt / dur; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
            d.line(P((x - 40, y - (y1 - y0) / max(1, x1 - x0) * 40), (x, y)), fill=(255, 230, 160, 220), width=3 * S)

# ---------------- adesivos ----------------
def st1(d): fuzil(d, 640, 300, 0.95, "mosquete")
def st2(d): fuzil(d, 640, 300, 1.0, "minie")
def st3(d): fuzil(d, 640, 300, 1.1, "mauser", ferrolho=0.6)
def st4(d): fuzil(d, 640, 300, 1.25, "garand")
def st5(d): fuzil(d, 640, 300, 1.3, "fal")
def st6(d): fuzil(d, 640, 300, 1.5, "ak47")
def st7(d): fuzil(d, 640, 300, 1.6, "m4")
def st8(d): fuzil(d, 640, 300, 1.7, "aug")
def st9(d): fuzil(d, 640, 300, 1.15, "precisao")
def st10(d): fuzil(d, 640, 300, 1.1, "dragunov")
def st11(d): fuzil(d, 640, 300, 0.95, "barrett")
def st12(d): fuzil(d, 640, 300, 1.5, "xm7")

# =============== 01 MOSQUETE ===============
def a1(im, d, t, Wd):
    tb = Wd("bola de chumbo"); tp = Wd("polvora"); tc = Wd("pela boca")
    q = fuzil(d, 600, 430, 1.6, "mosquete", ang=8)
    bx, by = q["boca"]
    if t > tb:   # a bola cai dentro do cano
        k = ramp(t, tb, 0.8); d.ellipse(P((bx - 10, by - 150 + 140 * k - 10), (bx + 10, by - 150 + 140 * k + 10)), fill=A((130, 134, 142), 255 * (1 - ramp(t, tb + 0.8, 0.2))))
    if t > tp:   # pólvora caindo
        for i in range(10):
            u = ((t - tp) * 1.5 + i / 10) % 1.0
            if t - tp < 2.5: d.ellipse(P((bx - 3 + (i % 3) * 3, by - 120 + 110 * u - 2), (bx + 1 + (i % 3) * 3, by - 120 + 110 * u + 2)), fill=(30, 30, 30, 230))
    if t > tc:   # vareta empurrando
        k = 0.5 + 0.5 * math.sin((t - tc) * 7); vx, vy = bx + 160 * k * math.cos(math.radians(8)), by - 160 * k * math.sin(math.radians(8))
        d.line(P((vx - 230, vy + 32), (vx + 40, vy - 6)), fill=A((180, 180, 186), 255 * ramp(t, tc)), width=4 * S)
    callout(d, t, 0.3, 600, 424, 520, 230, "CANO LISO POR DENTRO")
    callout(d, t, tb, bx - 20, by, 1000, 250, "BOLA DE CHUMBO")
    tag(d, t, tc, 640, 640, "TUDO PELA BOCA DO CANO", (30, 60, 130))

@larga
def a2(im, d, t, Wd):
    t0 = Wd("a bola sai") + 0.3
    pos = cano_corte(d, t, 120, 620, 330, 40, False, t0, 1.1)
    alvo(d, 1080, 330, 70, pe=False)
    tag(d, t, Wd("quicando"), 370, 220, "QUICA NAS PAREDES DO CANO", RED)
    if t > t0 + 2.0: xmark(d, t, t0 + 2.0, 1080, 470, 30)
    numcard(d, t, Wd("50 metros"), 640, 600, "50 M", "ACIMA DISSO, SORTE", 240)

@larga
def a3(im, d, t, Wd):
    tv = Wd("disparavam juntos")
    boc = []
    for i in range(5):
        a_ = sold(80 + i * 70, 640 - (i % 2) * 14, 0.8, "mosquete", AZUL, False)
        a_.acao(0, "aim").acao(tv, "fire", tiros=1); a_.desenhar(d, t); boc.append(a_.muzzle)
    for i in range(5):
        a_ = sold(1220 - i * 70, 640 - (i % 2) * 14, 0.8, "mosquete", VERM, False, vira=-1)
        a_.acao(0, "aim")
        if i in (1, 3): a_.acao(tv + 0.45 + i * 0.15, "fall")
        a_.desenhar(d, t)
    fumaca_salva(d, t, tv, boc)
    label(d, 640, 140, "OS EXÉRCITOS LUTAVAM EM LINHA", ramp(t, 0.2), 20, WHITE)
    tag(d, t, Wd("ao mesmo comando"), 640, 200, "FOGO! TODOS AO MESMO COMANDO", RED)

@larga
def a4(im, d, t, Wd):
    tf = Wd("lutava")
    a_ = sold(420, 640, 1.0, "mosquete", (60, 80, 60), False); a_.acao(0, "aim").acao(tf, "fire", tiros=1); a_.desenhar(d, t)
    fumaca_salva(d, t, tf, [a_.muzzle])
    numcard(d, t, Wd("1822"), 900, 220, "1822–1823", "INDEPENDÊNCIA DO BRASIL", 320)
    label(d, 900, 300, "MOSQUETE DE PEDERNEIRA", ramp(t, Wd("pederneira")), 18, GOLD)

@larga
def a5(im, d, t, Wd):
    tb = Wd("batia na pedra"); ok = tb + 0.35
    cx, cy = 520, 430
    d.rounded_rectangle(P((330, 400), (820, 470)), 14 * S, fill=A(STEEL, 255))         # placa do fecho
    d.rectangle(P((560, 360), (820, 400)), fill=A((90, 96, 108), 255))                # cano por cima
    ang = -70 + 62 * ease(ramp(t, tb, 0.3)) if t < tb + 2.5 else -70 + 62 * (1 - ramp(t, tb + 2.5, 0.8))
    ex, ey = cx + 150 * math.cos(math.radians(ang)), cy + 150 * math.sin(math.radians(ang))
    d.line(P((cx, cy), (ex, ey)), fill=A(STEEL2, 255), width=18 * S)
    d.ellipse(P((cx - 20, cy - 20), (cx + 20, cy + 20)), fill=A(STEEL2, 255))
    d.polygon(P((ex - 14, ey - 18), (ex + 18, ey - 8), (ex + 10, ey + 16), (ex - 16, ey + 8)), fill=A((150, 150, 140), 255))   # a pedra
    fx = 690; d.rectangle(P((fx, 300), (fx + 16, 400)), fill=A((170, 176, 186), 255))  # o "fuzil" (peça de aço)
    d.rectangle(P((fx - 30, 396), (fx + 40, 408)), fill=A((150, 156, 166), 255))       # caçoleta
    if t > ok:
        e = t - ok
        if e < 0.6:
            for i in range(14):
                an = math.radians(200 + i * 11); r = 30 + 160 * e
                d.ellipse(P((fx + r * math.cos(an) * 0.6 - 3, 370 + r * math.sin(an) * -0.4 + 200 * e * e - 3), (fx + r * math.cos(an) * 0.6 + 3, 370 + r * math.sin(an) * -0.4 + 200 * e * e + 3)), fill=(255, 220, 120, int(255 * (1 - e / 0.6))))
            glow(d, fx, 370, 60, int(220 * (1 - e / 0.6)))
        if 0.2 < e < 2.5: smoke(d, fx + 10, 380 - 60 * (e - 0.2), 20 + 40 * (e - 0.2), int(180 * (1 - (e - 0.2) / 2.3)), col=(220, 220, 224))
    callout(d, t, Wd("pequena peca"), fx + 8, 320, 950, 220, "O FUZIL: PEÇA DE AÇO")
    callout(d, t, Wd("pederneira"), ex, ey, 300, 250, "A PEDERNEIRA")
    tag(d, t, Wd("faisca"), 640, 600, "A FAÍSCA ACENDE A PÓLVORA", RED)
    bigtext(d, t, Wd("o nome da peca"), 640, 140, "A PEÇA DEU NOME À ARMA", 40)

@larga
def a6(im, d, t, Wd):
    t0 = Wd("tres tiros")
    a_ = sold(260, 640, 1.0, "mosquete", AZUL, False); a_.acao(0, "aim")
    tiros = [t0 + 0.2, t0 + 1.6, t0 + 3.0]
    for tt in tiros: a_.acao(tt, "fire", tiros=1).acao(tt + 0.4, "idle").acao(tt + 1.0, "aim")
    a_.desenhar(d, t)
    for tt in tiros: fumaca_salva(d, t, tt, [a_.muzzle], 230)
    fog = ramp(t, Wd("fumaca"), 2.0)
    if fog > 0: d.rectangle(P((0, 0), (1280, 720)), fill=(214, 214, 218, int(150 * fog)))
    stopwatch(d, 1000, 300, 70, ramp(t, t0, 6.0))
    contador(d, t, t0, 1000, 460, sum(1 for tt in tiros if t > tt), "TIROS POR MINUTO")
    bigtext(d, t, Wd("muitos juntos"), 640, 150, "MUITOS JUNTOS, QUASE NENHUM ACERTO", 36)

# =============== 02 FUZIL RAIADO ===============
def b1(im, d, t, Wd):
    t0 = Wd("fazem a bala")
    pos = cano_corte(d, t, 100, 620, 320, 44, True, t0, 1.3)
    alvo(d, 1100, 320, 70, pe=False, furos=[(0, 0)] if t > t0 + 2.0 else [])
    if t > t0 + 2.0: check(d, t, t0 + 2.0, 1100, 450)
    callout(d, t, Wd("raias"), 300, 290, 300, 170, "RAIAS: SULCOS EM ESPIRAL")
    tag(d, t, Wd("voa reto"), 640, 600, "A BALA QUE GIRA VOA RETO", (40, 120, 70))

def b2(im, d, t, Wd):
    tm = Wd("marteladas")
    q = fuzil(d, 560, 420, 0.75, "minie", ang=72)
    bx, by = q["boca"]
    hit = 0 if t < tm else (0.5 + 0.5 * math.cos((t - tm) * 9))
    d.line(P((bx, by - 10 - 40 * hit), (bx, by - 150 - 40 * hit)), fill=A((190, 190, 196), 255), width=5 * S)
    mx, my = bx + 40, by - 210 + 30 * (1 - hit) if t > tm else by - 260
    if t > Wd("justa"):
        d.rectangle(P((mx - 40, my - 18), (mx + 40, my + 18)), fill=A(WOOD2, 255)); d.line(P((mx + 30, my), (mx + 120, my - 30)), fill=A(WOOD, 255), width=8 * S)
    if t > tm and hit > 0.9: label(d, bx - 90, by - 170, "TOC!", 1, 22, GOLD)
    stopwatch(d, 1060, 230, 60, ramp(t, Wd("demorava"), 3.0))
    tag(d, t, Wd("demorava"), 1060, 340, "CARREGAR DEMORAVA DEMAIS", RED)
    tag(d, t, Wd("cacadores"), 280, 600, "SÓ CAÇADORES E ATIRADORES DE ELITE", STEEL2)

def b3(im, d, t, Wd):
    tg = Wd("pressao dos gases"); x0 = 380
    gap = 1 - ramp(t, tg, 0.5)
    for sy in (-1, 1):
        d.rectangle(P((180, 360 + sy * 70 - (10 if sy < 0 else -10)), (1100, 360 + sy * 70)), fill=A(STEEL, 255)) if False else None
    d.rectangle(P((180, 270), (1100, 290)), fill=A(STEEL, 255)); d.rectangle(P((180, 430), (1100, 450)), fill=A(STEEL, 255))
    for xx in range(190, 1090, 40): d.rectangle(P((xx, 290), (xx + 18, 296)), fill=A(STEEL2, 255)); d.rectangle(P((xx, 424), (xx + 18, 430)), fill=A(STEEL2, 255))
    mv = ramp(t, tg + 0.6, 1.6) ** 2 * 900
    bx = x0 + mv; r = 58 + 6 * (1 - gap)
    d.polygon(P((bx - 80, 360 - r), (bx + 40, 360 - r + 4), (bx + 110, 360), (bx + 40, 360 + r - 4), (bx - 80, 360 + r)), fill=A((130, 134, 142), 255))
    d.polygon(P((bx - 80, 360 - r + 18), (bx - 30, 360 - 14), (bx - 30, 360 + 14), (bx - 80, 360 + r - 18)), fill=A((70, 74, 80), 255))
    if mv > 0:
        ph = (NOW[0] * 8) % 1
        for i in range(3):
            xx = bx - 70 + ((i / 3 + ph) % 1) * 160; d.line(P((xx, 360 - r + 6), (xx + 16, 360 + r - 6)), fill=A((170, 174, 180), 255), width=3 * S)
    if t > tg and mv < 200:
        for i in range(5):
            u = ((NOW[0] * 2 + i / 5) % 1); d.line(P((180 + 120 * u, 330 + i * 15), (210 + 120 * u, 330 + i * 15)), fill=A((255, 180, 90), 220), width=3 * S)
    numcard(d, t, Wd("1849"), 360, 140, "1849", "CLAUDE MINIÉ (FRANÇA)", 300)
    callout(d, t, Wd("menor que o cano"), x0 + 40, 360 - 58, 760, 160, "MENOR QUE O CANO: ENTRA FÁCIL")
    tag(d, t, Wd("agarrava as raias"), 640, 600, "A BASE SE ABRE E AGARRA AS RAIAS", RED)

@larga
def b4(im, d, t, Wd):
    tf = Wd("matou como nunca")
    for i in range(5):
        a_ = sold(60 + i * 60, 640 - (i % 2) * 14, 0.75, "minie", AZUL, False)
        a_.acao(0, "walk", ate=360 + i * 60, vel=110)
        if i in (0, 2, 4): a_.acao(tf + 0.5 + i * 0.4, "fall")
        a_.desenhar(d, t)
    d.polygon(P((900, 640), (1280, 640), (1280, 600), (920, 610)), fill=(96, 80, 56, 255))
    boc = []
    for i in range(3):
        a_ = sold(1000 + i * 90, 640, 0.75, "minie", CINZ, False, vira=-1); a_.acao(0, "crouch").acao(tf, "fire", tiros=2, cad=1.6, agachado=True); a_.desenhar(d, t); boc.append(a_.muzzle)
    fumaca_salva(d, t, tf, boc, 150)
    numcard(d, t, Wd("guerra civil"), 640, 150, "1861–1865", "GUERRA CIVIL AMERICANA", 320)
    label(d, 640, 230, "ATAQUE EM LINHA, COMO NO MOSQUETE", ramp(t, Wd("atacar em linha")), 17, GOLD)

@larga
def b5(im, d, t, Wd):
    tf = Wd("guerra do paraguai")
    a_ = sold(380, 640, 1.0, "minie", (50, 70, 110), False); a_.acao(0, "aim").acao(tf, "fire", tiros=1); a_.desenhar(d, t)
    fumaca_salva(d, t, tf, [a_.muzzle])
    numcard(d, t, tf, 900, 220, "1864–1870", "GUERRA DO PARAGUAI", 300)
    tag(d, t, 0.2, 900, 320, "EXÉRCITO BRASILEIRO", (40, 120, 70))
    label(d, 900, 370, "FUZIS RAIADOS DE ANTECARGA", ramp(t, Wd("raiados")), 16, WHITE)

def b6(im, d, t, Wd):
    td = Wd("quase dobrou")
    faixa(d, 400, 1100, 260, 0.45 * ramp(t, 0.2, 0.6), "MOSQUETE", STEEL2)
    faixa(d, 400, 1100, 330, 0.45 * ramp(t, 0.2, 0.6) + 0.43 * ramp(t, td, 1.2), "FUZIL RAIADO", GOLD)
    label(d, 950, 290, "QUASE O DOBRO", ramp(t, td + 1.0), 16, GOLD)
    tag(d, t, Wd("a tatica"), 640, 450, "A TÁTICA DEMOROU ANOS PARA MUDAR", RED)
    for i in range(12):
        p = ramp(t, Wd("muita gente") + i * 0.12)
        if p > 0: helmet(d, 330 + i * 56, 560, 0.5, int(200 * p), col=CINZ)

@larga
def b7(im, d, t, Wd):
    a_ = sold(500, 640, 1.0, "minie", AZUL, False); a_.acao(0, "idle"); a_.desenhar(d, t)
    bx, by = a_.muzzle
    k = 0.5 + 0.5 * math.sin(NOW[0] * 4)
    d.line(P((560, 420 - 80 * k), (560, 560 - 80 * k)), fill=A((190, 190, 196), 255), width=4 * S)
    for i in range(4):
        tt = (t * 1.3 + i * 0.27) % 1.0; y = 360 + i * 40; d.line(P((1280 - 1500 * tt, y), (1240 - 1500 * tt, y)), fill=(255, 230, 160, 200), width=2 * S)
    tag(d, t, Wd("pela boca"), 640, 150, "AINDA CARREGADO PELA BOCA", STEEL2)
    label(d, 900, 300, "EM PÉ PARA CARREGAR", ramp(t, Wd("em pe")), 18, RED)
    bigtext(d, t, Wd("precisao chegou"), 640, 600, "PRECISÃO CHEGOU ANTES DA TÁTICA", 38)

# =============== 03 FERROLHO ===============
def c1(im, d, t, Wd):
    tp = Wd("puxa para tras"); te = Wd("empurra para frente")
    f = ramp(t, tp, 0.5) * (1 - ramp(t, te, 0.5))
    q = fuzil(d, 640, 420, 2.0, "mauser", ferrolho=f)
    px, py = q["porta"]
    if t > tp + 0.3:
        e = t - tp - 0.3
        if e < 1.2: cartucho(d, px - 40 - 160 * e, py - 300 * e + 500 * e * e, 2.2, "762x51", ang=150 + 400 * e)
    if t > te - 0.6:
        k = ramp(t, te - 0.6, 0.6); cartucho(d, px - 60 + 40 * k, py - 90 * (1 - k), 2.2, "762x51", ang=0, a=int(255 * (1 - ramp(t, te + 0.2, 0.2))))
    if tp < t < te: arrow(d, t, tp, px + 40, py + 70, px - 110, py + 70, GOLD, 6)
    elif t >= te: arrow(d, t, te, px - 110, py + 70, px + 40, py + 70, GOLD, 6)
    label(d, px - 120, 260, "PUXA", ramp(t, tp) * (1 - ramp(t, te)), 30, GOLD)
    label(d, px + 60, 260, "EMPURRA", ramp(t, te), 30, GOLD)
    callout(d, t, 0.3, px + 30, py + 30, 900, 600, "FERROLHO: ALAVANCA NA LATERAL")

def c2(im, d, t, Wd):
    tm = Wd("uma peca so")
    j = 1 - ramp(t, tm, 0.8)
    cx, cy = 640, 400
    d.polygon(P((cx - 260 - 0 * j, cy - 34), (cx + 40, cy - 34), (cx + 70, cy - 22), (cx + 70, cy + 22), (cx + 40, cy + 34), (cx - 260, cy + 34)), fill=A(BRASSC, 255 * ramp(t, Wd("cartucho metalico"))))
    bx = cx + 70 + 160 * j
    d.polygon(P((bx - 10, cy - 20), (bx + 70, cy - 20), (bx + 140, cy), (bx + 70, cy + 20), (bx - 10, cy + 20)), fill=A((200, 120, 70), 255 * ramp(t, Wd("bala"))))
    for i in range(26):
        u = (i * 37) % 100 / 100; gx = cx - 240 + u * 260; gy = cy - 24 + (i * 13) % 48 - 90 * j
        d.ellipse(P((gx - 4, gy - 4), (gx + 4, gy + 4)), fill=A((30, 30, 30), 255 * ramp(t, Wd("polvora"))))
    ex = cx - 270 - 140 * j
    d.ellipse(P((ex - 14, cy - 14), (ex + 14, cy + 14)), fill=A((190, 190, 196), 255 * ramp(t, Wd("espoleta"))))
    label(d, bx + 60, cy - 60, "BALA", ramp(t, Wd("bala")) * j, 15, WHITE)
    label(d, cx - 110, cy - 150, "PÓLVORA", ramp(t, Wd("polvora")) * j, 15, WHITE)
    label(d, ex, cy + 50, "ESPOLETA", ramp(t, Wd("espoleta")) * j, 15, WHITE)
    tag(d, t, tm, 640, 560, "TUDO NUMA PEÇA SÓ", (30, 60, 130))
    arrow(d, t, Wd("por tras"), 160, 640, 400, 640, GOLD)
    label(d, 600, 630, "CARREGADO POR TRÁS", ramp(t, Wd("por tras")), 18, GOLD)

def c3(im, d, t, Wd):
    fuzil(d, 640, 330, 1.4, "mauser")
    numcard(d, t, Wd("1898"), 640, 160, "1898", "MAUSER (ALEMANHA)", 280)
    tc = Wd("copiado")
    for i in range(8):
        p = pop(ramp(t, tc + i * 0.18, 0.35))
        if p > 0: fuzil(d, 200 + (i % 4) * 290, 500 + (i // 4) * 80, 0.42 * p, "mauser", a=230)
    tag(d, t, Wd("mundo inteiro"), 640, 680, "COPIADO E VENDIDO PARA O MUNDO INTEIRO", (30, 60, 130))

@larga
def c4(im, d, t, Wd):
    for i in range(3):
        a_ = sold(-100 + i * 110, 640, 0.9, "mauser", (110, 106, 80), True); a_.acao(0, "walk", ate=560 + i * 110, vel=110); a_.desenhar(d, t)
    numcard(d, t, Wd("1908"), 960, 200, "1908", "MAUSER MODELO 1908", 300)
    bandeira(d, 960, 300, None, 90, 60, int(255 * ramp(t, Wd("o brasil"))), br=True)
    label(d, 960, 370, "DÉCADAS NO EXÉRCITO BRASILEIRO", ramp(t, Wd("decadas")), 16, WHITE)

@larga
def c5(im, d, t, Wd):
    t0 = Wd("minuto louco"); cad = max(0.5, (Wd("alguns alemaes") - t0) / 15)
    a_ = sold(260, 640, 1.0, "mauser", KHAKI, True); a_.acao(0, "prone").acao(t0, "fire", tiros=15, cad=cad); a_.desenhar(d, t)
    n = 0 if t < t0 else min(15, int((t - t0) / cad) + 1)
    fur = [((i * 37) % 30 - 15, (i * 23) % 30 - 15) for i in range(n)]
    alvo(d, 1040, 420, 70, furos=fur)
    contador(d, t, t0, 700, 200, n, "TIROS MIRADOS")
    stopwatch(d, 880, 200, 44, ramp(t, t0, 15 * cad))
    tag(d, t, t0, 400, 150, "O MINUTO LOUCO", (30, 60, 130))
    label(d, 1040, 560, "300 M", ramp(t, Wd("300")), 16, GOLD)
    tag(d, t, Wd("metralhadoras"), 640, 680, "“SÃO METRALHADORAS?”", RED)

def c6(im, d, t, Wd):
    tm = Wd("movimento da mao")
    f = 0 if t < tm else (0.5 - 0.5 * math.cos((t - tm) * 3.5)) if t < tm + 3.6 else 0
    q = fuzil(d, 640, 330, 1.5, "mauser", ferrolho=f)
    to = Wd("tira o olho")
    if t > to:
        d.line(P((200, 250), (500, 250)), fill=A(GOLD, 255), width=3 * S)
        d.line(P((500, 250), (980, 250)), fill=A(GOLD, 255 * (1 - ramp(t, to + 0.3, 0.3))), width=3 * S)
        xmark(d, t, to + 0.5, 980, 250, 24)
    tc = Wd("cinco cartuchos")
    for i in range(5): cartucho(d, 520 + i * 60, 620, 1.6, "762x51", a=int(255 * ramp(t, tc + i * 0.12)))
    bigtext(d, t, Wd("puxa empurra"), 640, 140, "PUXA, EMPURRA, ATIRA", 44)

# =============== 04 SEMIAUTOMÁTICO ===============
def d1(im, d, t, Wd):
    tg = Wd("parte do gas")
    q = fuzil(d, 640, 380, 2.0, "garand")
    bx, by = q["boca"]; px, py = q["porta"]
    period = 1.1
    if t > tg:
        e = (t - tg) % period; n = int((t - tg) / period)
        if e < 0.08: starburst(d, bx + 14, by, 40, 240, (255, 220, 130), 8)
        if e < 0.6:
            for i in range(4):
                u = e / 0.6 + i * 0.1; xx = bx - 220 - 380 * min(1, u); d.polygon(P((xx, by - 30), (xx - 24, by - 22), (xx, by - 14)), fill=A((255, 180, 90), 230))
        if 0.3 < e < 1.1:
            k = e - 0.3; cartucho(d, px - 80 * k, py - 260 * k + 420 * k * k, 2.0, "762x51", ang=120 + 500 * k)
    tag(d, t, tg, 640, 160, "O GÁS DO PRÓPRIO TIRO EMPURRA O MECANISMO", (30, 60, 130))
    label(d, 640, 600, "TIRA O VAZIO E COLOCA OUTRO SOZINHO", ramp(t, Wd("cartucho vazio")), 18, GOLD)

@larga
def d2(im, d, t, Wd):
    t8 = Wd("oito tiros")
    a_ = sold(300, 640, 1.0, "garand", OLIVE, True); a_.acao(0, "aim").acao(t8, "fire", tiros=8, cad=0.35); a_.desenhar(d, t)
    n = 8 if t < t8 else max(0, 8 - int((t - t8) / 0.35) - 1)
    contador(d, t, t8, 900, 420, n, "NO PENTE")
    numcard(d, t, Wd("1936"), 900, 200, "1936", "M1 GARAND (EUA)", 260)

def d3(im, d, t, Wd):
    k = ramp(t, 0.1, 1.0)
    fuzil(d, 640, 460 + 60 * (1 - k), 1.6, "garand", a=int(255 * k))
    bigtext(d, t, Wd("chamou"), 640, 200, "“A MAIOR ARMA DE COMBATE JÁ INVENTADA”", 34)
    label(d, 640, 270, "GENERAL PATTON", ramp(t, Wd("patton")), 18, WHITE)

@larga
def d4(im, d, t, Wd):
    neve(d)
    for i in range(4):
        a_ = sold(-80 + i * 120, 640, 0.85, "garand", FEB, True); a_.acao(0, "walk", ate=520 + i * 120, vel=110); a_.desenhar(d, t)
    tag(d, t, 0.2, 900, 180, "FEB · ITÁLIA", (40, 120, 70))
    bandeira(d, 900, 260, None, 90, 60, int(255 * ramp(t, 0.4)), br=True)
    label(d, 900, 330, "ARMAMENTO AMERICANO", ramp(t, Wd("armamento")), 18, WHITE)

def d5(im, d, t, Wd):
    tp = Wd("expulso")
    q = fuzil(d, 520, 420, 1.8, "garand", pente=t < tp)
    px, py = q["porta"]
    if t > tp:
        e = t - tp
        if e < 1.6: pente_garand(d, px - 20 * e, py - 500 * e + 500 * e * e, 2.0, ang=40 + 500 * e)
        if e < 1.5: bigtext(d, t, tp, px + 60, 200, "PING!", 50)
    ti = Wd("o inimigo ouvia")
    if t > ti:
        a_ = sold(1080, 640, 0.9, "mauser", CINZ, True, vira=-1); a_.acao(0, "crouch"); a_.desenhar(d, t)
        for i in range(3):
            r = 16 + ((NOW[0] * 60 + i * 18) % 50)
            d.arc(P((1040 - r, 470 - r), (1040 + r, 470 + r)), 150, 210, fill=(236, 196, 96, int(220 * (1 - r / 66))), width=3 * S)
    tl = Wd("mais lenda")
    if t > tl - 1.5:
        for i in range(6):
            tt = tl - 1.5 + i * 0.4
            if t > tt and t - tt < 0.4: starburst(d, 200 + i * 170, 160 + (i % 2) * 80, 50, 200)
        tag(d, t, tl, 640, 660, "MAIS LENDA DO QUE FATO", STEEL2)

def d6(im, d, t, Wd):
    pente_garand(d, 420, 380, 3.5, cheio=8, a=int(255 * ramp(t, 0.1)))
    label(d, 420, 460, "SÓ COM PENTE CHEIO DE 8", ramp(t, Wd("cheio")), 16, GOLD)
    tc = Wd("completar")
    for i in range(3): cartucho(d, 840 + i * 34, 420, 2.2, "762x51", a=int(255 * ramp(t, tc)))
    if t > tc + 0.6: xmark(d, t, tc + 0.6, 875, 360, 40)
    tag(d, t, Wd("pesado"), 640, 160, "PESADO", STEEL2)
    bigtext(d, t, Wd("mais tiros"), 640, 600, "MAIS TIROS, MESMO SOLDADO", 44)

# =============== 05 FUZIL DE BATALHA ===============
@larga
def e1(im, d, t, Wd):
    t1 = Wd("atirasse sozinho"); t2 = Wd("20 tiros"); t3 = Wd("municao grande")
    for i, (tt, txt) in enumerate(((t1, "ATIRA SOZINHO"), (t2, "CARREGADOR DE 20"), (t3, "MUNIÇÃO GRANDE"))):
        p = pop(ramp(t, tt, 0.4)); cx = 300 + i * 340
        if p <= 0: continue
        d.rounded_rectangle(P((cx - 140, 230), (cx + 140, 520)), 16 * S, fill=A((20, 30, 52), 240), outline=A(GOLD, 200), width=2 * S)
        label(d, cx, 470, txt, p, 16, GOLD)
        if i == 0:
            q = fuzil(d, cx, 360, 0.55, "fal")
            if int(NOW[0] * 8) % 2 == 0: starburst(d, q["boca"][0] + 8, q["boca"][1], 18, 230, (255, 220, 130), 8)
        elif i == 1:
            n = min(20, int(max(0, t - tt) * 10))
            for j in range(n): d.rectangle(P((cx - 60 + (j % 10) * 12, 300 + (j // 10) * 60), (cx - 52 + (j % 10) * 12, 350 + (j // 10) * 60)), fill=A(BRASSC, 255))
        else: cartucho(d, cx, 430, 2.6 * p, "762x51")
    label(d, 640, 150, "DEPOIS DA SEGUNDA GUERRA", ramp(t, 0.1), 20, WHITE)

@larga
def e2(im, d, t, Wd):
    k = ramp(t, 0.1, 0.8)
    fuzil(d, 640, 300 + 40 * (1 - k), 1.6, "fal", a=int(255 * k))
    numcard(d, t, Wd("1950"), 360, 520, "ANOS 1950", "FAL (BÉLGICA)", 260)
    tp = Wd("tantos paises")
    cores = [(0, 120, 70), (200, 40, 40), (30, 60, 150), (230, 200, 40), (240, 240, 240), (40, 40, 40)]
    for i in range(18):
        p = pop(ramp(t, tp + i * 0.06, 0.3))
        if p > 0:
            x = 760 + (i % 6) * 70; y = 480 + (i // 6) * 50
            d.rectangle(P((x - 26 * p, y - 16 * p), (x + 26 * p, y + 16 * p)), fill=A(cores[i % 6], 255)); d.rectangle(P((x - 26 * p, y - 4 * p), (x + 26 * p, y + 4 * p)), fill=A(cores[(i + 2) % 6], 255))
    tag(d, t, Wd("braco direito"), 640, 140, "“BRAÇO DIREITO DO MUNDO LIVRE”", (30, 60, 130))

@larga
def e3(im, d, t, Wd):
    tf = Wd("arma do soldado")
    a_ = sold(380, 640, 1.0, "fal", OLIVE, True); a_.acao(0, "walk", ate=440, vel=100).acao(tf, "aim").acao(tf + 0.8, "fire", tiros=2, cad=0.5); a_.desenhar(d, t)
    tag(d, t, Wd("embel"), 900, 200, "FABRICADO PELA IMBEL", (30, 60, 130))
    bandeira(d, 900, 280, None, 90, 60, int(255 * ramp(t, Wd("o brasil"))), br=True)
    label(d, 900, 350, "A ARMA DO SOLDADO POR DÉCADAS", ramp(t, Wd("decadas")), 16, WHITE)

@larga
def e4(im, d, t, Wd):
    cartucho(d, 330, 520, 4.2, "762x51")
    label(d, 330, 560, "7,62 × 51 MM", ramp(t, 0.2), 22, GOLD)
    ta = Wd("alcance e poder")
    alvo(d, 1100, 330, 60, pe=False, furos=[(0, 0)] if t > ta + 0.7 else [])
    balas_voando(d, t, ta, 450, 330, 1100, 330, 1, dur=0.7)
    tag(d, t, ta, 780, 600, "ALCANCE E PODER DE SOBRA", (40, 120, 70))

@larga
def e5(im, d, t, Wd):
    ta = Wd("modo automatico")
    n = 0 if t < ta else int((t - ta) / 0.1)
    sobe = min(35, n * 3) if t < ta + 2.4 else 0
    a_ = sold(260, 640, 1.0, None, OLIVE, True); a_.acao(0, "aim"); a_.desenhar(d, t)
    q = fuzil(d, 330, 470, 0.42, "fal", ang=sobe)
    if ta < t < ta + 2.4:
        if int(t * 20) % 2 == 0: starburst(d, q["boca"][0] + 8, q["boca"][1], 22, 240, (255, 220, 130), 8)
        tracer(d, t, ta, q["boca"][0], q["boca"][1], n=24, cad=0.1, ang=sobe, alcance=900)
    label(d, 640, 150, "A ARMA SOBE A CADA TIRO", ramp(t, Wd("sobe")), 20, RED)
    ts = Wd("praticamente so")
    d.rounded_rectangle(P((880, 300), (1140, 380)), 12 * S, fill=A((20, 30, 52), 240 * ramp(t, ts)))
    for i, txt in enumerate(("SEMI", "AUTO")):
        on = (i == 0) if t > ts else (i == 1)
        label(d, 940 + i * 140, 325, txt, ramp(t, ts), 22, GOLD if on else GREY)
    tag(d, t, Wd("britanicos"), 1010, 440, "OS BRITÂNICOS TIRARAM O AUTOMÁTICO", (30, 60, 130))

def e6(im, d, t, Wd):
    tm = Wd("mesmo peso")
    d.line(P((640, 230), (640, 470)), fill=A(LINE, 255), width=4 * S); d.line(P((360, 260), (920, 260)), fill=A(LINE, 255), width=4 * S)
    for x in (400, 880): d.line(P((x, 260), (x, 330)), fill=A(LINE, 200), width=2 * S); d.rectangle(P((x - 120, 330), (x + 120, 340)), fill=A(LINE, 255))
    for i in range(int(10 * ramp(t, 0.2, 1.0))): cartucho(d, 300 + i * 22, 328, 1.0, "762x51")
    for i in range(int(20 * ramp(t, tm, 1.0))): cartucho(d, 770 + (i % 10) * 22, 328 - (i // 10) * 60 * 0 - (i // 10) * 2, 1.0, "556") if i < 10 else cartucho(d, 770 + (i % 10) * 22, 268, 1.0, "556")
    label(d, 400, 380, "7,62 · MENOS TIROS", ramp(t, 0.2), 15, RED)
    label(d, 880, 380, "MUNIÇÃO MENOR · MAIS TIROS", ramp(t, tm), 15, GOLD)
    tag(d, t, Wd("pesada"), 640, 160, "A MUNIÇÃO É PESADA", STEEL2)
    bigtext(d, t, Wd("pesado mas"), 640, 570, "PESADO, MAS CHEGA LONGE", 44)

# =============== 06 FUZIL DE ASSALTO ===============
def f1(im, d, t, Wd):
    hs = [0.9, 1.0, 0.75, 0.5, 0.25, 0.12, 0.06, 0.03]
    for i, h in enumerate(hs):
        p = ramp(t, 0.3 + i * 0.15, 0.6); x = 260 + i * 100
        col = GOLD if i < 3 else STEEL2
        d.rectangle(P((x, 560 - 300 * h * p), (x + 70, 560)), fill=A(col, 255))
        label(d, x + 35, 580, f"{(i + 1) * 100}", ramp(t, 0.3), 12, GREY)
    label(d, 1100, 578, "METROS", ramp(t, 0.3), 12, GREY, "l")
    tl = Wd("menos de 300")
    d.line(P((560, 200), (560, 580)), fill=A(RED, 255 * ramp(t, tl)), width=3 * S)
    label(d, 420, 220, "A MAIORIA DOS COMBATES", ramp(t, tl), 16, GOLD)
    tag(d, t, Wd("nao precisava"), 860, 200, "NÃO PRECISAVA DE MUNIÇÃO TÃO GRANDE", RED)

def f2(im, d, t, Wd):
    tm = Wd("menor que a de fuzil"); tp = Wd("maior que a de pistola")
    cartucho(d, 300, 470, 3.6, "pistola", a=int(255 * ramp(t, tp)))
    cartucho(d, 520, 470, 3.6, "762x39", a=int(255 * ramp(t, 0.3)))
    cartucho(d, 740, 470, 3.6, "762x51", a=int(255 * ramp(t, tm)))
    label(d, 300, 510, "PISTOLA", ramp(t, tp), 14, WHITE); label(d, 520, 510, "INTERMEDIÁRIA", ramp(t, 0.3), 14, GOLD); label(d, 740, 510, "FUZIL", ramp(t, tm), 14, WHITE)
    ts = Wd("semi automatico e no")
    if t > ts:
        m = int((t - ts) / 1.2) % 2
        d.rounded_rectangle(P((920, 300), (1180, 380)), 12 * S, fill=(20, 30, 52, 240))
        for i, txt in enumerate(("SEMI", "AUTO")): label(d, 980 + i * 140, 325, txt, 1, 22, GOLD if i == m else GREY)
        e = (t - ts) % 1.2
        q = fuzil(d, 1050, 450, 0.5, "stg44")
        if (m == 0 and e < 0.08) or (m == 1 and int(e * 12) % 2 == 0 and e < 0.6): starburst(d, q["boca"][0] + 8, q["boca"][1], 18, 230, (255, 220, 130), 8)

def f3(im, d, t, Wd):
    k = ramp(t, 0.1, 0.8)
    fuzil(d, 640, 330 + 30 * (1 - k), 1.8, "stg44", a=int(255 * k))
    numcard(d, t, 0.4, 330, 560, "1944", "StG 44 (ALEMANHA)", 260)
    tag(d, t, Wd("o nome quer dizer"), 860, 540, "STURMGEWEHR = FUZIL DE ASSALTO", (30, 60, 130))
    label(d, 860, 600, "NOME DE PROPAGANDA", ramp(t, Wd("propaganda")), 16, RED)

def f4(im, d, t, Wd):
    fuzil(d, 330, 250, 0.9, "stg44")
    arrow(d, t, Wd("copiada"), 520, 250, 700, 250, GOLD)
    k = pop(ramp(t, Wd("ak"), 0.4))
    if k > 0: fuzil(d, 930, 250, 1.0 * k, "ak47")
    tm = Wd("dezenas de milhoes")
    for i in range(30):
        p = ramp(t, tm + i * 0.04, 0.2)
        if p > 0: fuzil(d, 180 + (i % 10) * 102, 400 + (i // 10) * 50, 0.26, "ak47", a=int(255 * p))
    tag(d, t, Wd("mais fabricado"), 640, 140, "O FUZIL MAIS FABRICADO DA HISTÓRIA", RED)
    numcard(d, t, Wd("o 47"), 640, 640, "47 = 1947", "O ANO DO PROJETO", 260)

@larga
def f5(im, d, t, Wd):
    ts = Wd("substituindo")
    a1_ = sold(520, 640, 0.95, "fal", OLIVE, True); a1_.acao(0, "idle").acao(ts, "walk", ate=-200, vel=120); a1_.vira = -1 if t > ts else 1; a1_.desenhar(d, t)
    a2_ = sold(1400, 640, 0.95, "ia2", OLIVE, True); a2_.acao(0, "idle").acao(ts, "walk", ate=640, vel=140).acao(ts + 6.0, "aim"); a2_.desenhar(d, t) if t > ts else None
    tag(d, t, Wd("ia"), 900, 180, "IA2 · IMBEL", (30, 60, 130))
    bandeira(d, 1080, 180, None, 80, 54, int(255 * ramp(t, 0.3)), br=True)
    label(d, 900, 250, "SUBSTITUINDO O FAL", ramp(t, ts), 18, GOLD)

@larga
def f6(im, d, t, Wd):
    td = Wd("o dobro")
    for i in range(int(10 * ramp(t, 0.2, 0.8))): cartucho(d, 200 + i * 40, 330, 1.7, "762x51")
    for i in range(int(20 * ramp(t, td, 1.0))): cartucho(d, 700 + (i % 10) * 40, 330 if i < 10 else 450, 1.7, "556")
    label(d, 380, 370, "FUZIL DE BATALHA", ramp(t, 0.2), 15, WHITE); label(d, 880, 490, "O DOBRO, MESMO PESO", ramp(t, td), 15, GOLD)
    tc = Wd("controlar a arma")
    if t > tc:
        q = fuzil(d, 640, 620, 0.8, "ia2", ang=3 * math.sin(NOW[0] * 30))
        if int(t * 18) % 2 == 0: starburst(d, q["boca"][0] + 8, q["boca"][1], 20, 230, (255, 220, 130), 8)
        tag(d, t, tc, 1000, 620, "CONTROLÁVEL NO AUTOMÁTICO", (40, 120, 70))

def f7(im, d, t, Wd):
    faixa(d, 420, 1100, 300, 0.85 * ramp(t, 0.2, 1.0), "FUZIL DE BATALHA", STEEL2)
    faixa(d, 420, 1100, 380, 0.6 * ramp(t, Wd("alcanca menos"), 1.0), "FUZIL DE ASSALTO", GOLD)
    tag(d, t, Wd("perde forca"), 640, 520, "A MUNIÇÃO PERDE FORÇA MAIS CEDO", RED)

def f8(im, d, t, Wd):
    tq = Wd("qual voce")
    for i, (m, txt, w) in enumerate((("fal", "FAL", "fal"), ("ak47", "AK-47", "ak 47"))):
        p = ramp(t, tq + i * 0.4); cx = 380 + i * 520
        d.rounded_rectangle(P((cx - 230, 220), (cx + 230, 480)), 16 * S, fill=A((20, 30, 52), 240 * p), outline=A(GOLD, 220 * p), width=2 * S)
        if p > 0: fuzil(d, cx, 330 + 6 * math.sin(NOW[0] * 2 + i), 0.85, m, a=int(255 * p)); label(d, cx, 420, txt, p, 26, GOLD)
    label(d, 640, 330, "OU", ramp(t, tq + 0.4), 30, WHITE)
    tag(d, t, Wd("escreve"), 640, 560, "ESCREVE NOS COMENTÁRIOS", RED)
    bigtext(d, t, Wd("o meio termo"), 640, 140, "O MEIO-TERMO QUE VENCEU", 44)

# =============== 07 CARABINA ===============
@larga
def g1(im, d, t, Wd):
    k = ramp(t, Wd("cano mais curto"), 1.0)
    fuzil(d, 640, 250, 1.3, "fal")
    fuzil(d, 640 - 60 * k, 450, 1.3, "m4", a=int(255 * ramp(t, 0.3)))
    d.line(P((640 - 283, 540), (640 + 283, 540)), fill=A(STEEL2, 200), width=3 * S)
    d.line(P((640 - 60 * k - 215, 560), (640 - 60 * k + 215, 560)), fill=A(GOLD, 255 * ramp(t, 0.3)), width=3 * S)
    label(d, 640, 150, "A VERSÃO CURTA DE UM FUZIL", ramp(t, 0.1), 20, WHITE)
    tag(d, t, Wd("mais leve"), 640, 640, "MAIS LEVE, MAIS FÁCIL DE MANEJAR", (40, 120, 70))

@larga
def g2(im, d, t, Wd):
    tf = Wd("forcas especiais")
    a_ = sold(320, 640, 1.0, "m4", (70, 74, 70), True); a_.acao(0, "aim").acao(tf, "fire", tiros=4, cad=0.3); a_.desenhar(d, t)
    numcard(d, t, Wd("1990"), 900, 200, "ANOS 1990", "M4 (EUA)", 240)
    tag(d, t, tf, 900, 300, "FORÇAS ESPECIAIS DO MUNDO TODO", (30, 60, 130))

@larga
def g3(im, d, t, Wd):
    d.rectangle(P((0, 600), (1280, 720)), fill=(40, 44, 52, 255))
    for x in (0, 1280): pass
    d.rectangle(P((80, 300), (1200, 600)), fill=(70, 66, 60, 255))
    d.rectangle(P((80, 300), (1200, 312)), fill=(50, 46, 42, 255))
    for i in range(6): d.rectangle(P((700 + i * 70, 600 - (i + 1) * 40), (770 + i * 70, 600)), fill=(90, 84, 76, 255))   # escada
    d.rectangle(P((1080, 380), (1160, 600)), fill=(40, 30, 24, 255))                                                  # porta
    d.rounded_rectangle(P((-60, 470), (200, 600)), 14 * S, fill=(86, 96, 70, 255))                                    # veículo
    te = Wd("corredores")
    a_ = sold(120, 600, 0.75, "m4", (70, 74, 70), True)
    a_.acao(0, "idle").acao(Wd("veiculos"), "run", ate=640, vel=260).acao(te + 1.0, "run", ate=1120, vel=260); a_.desenhar(d, t)
    for w, x, txt in (("veiculos", 160, "VEÍCULOS"), ("escadas", 760, "ESCADAS"), ("corredores", 460, "CORREDORES"), ("casas", 1120, "CASAS")):
        tag(d, t, Wd(w), x, 250, txt, (30, 60, 130))

@larga
def g4(im, d, t, Wd):
    off = NOW[0] * 400
    for i in range(12):
        x = (i * 140 - off) % 1400 - 60; d.line(P((x, 640), (x + 40, 640)), fill=(80, 100, 60, 255), width=4 * S)
    cavalo(d, 560, 640, 1.2)
    b = -6 * abs(math.sin(NOW[0] * 9))
    d.polygon(P((540, 504 + b), (590, 504 + b), (585, 404 + b), (545, 404 + b)), fill=A(AZUL, 255))
    d.ellipse(P((548, 364 + b), (584, 400 + b)), fill=A(SKIN, 255))
    longo = t > Wd("cumprido") and t < Wd("montar") + 1.2
    q = fuzil(d, 610, 444 + b, 0.32 if longo else 0.22, "minie" if longo else "mauser", ang=8)
    if longo: xmark(d, t, Wd("cumprido") + 0.4, 760, 330, 30)
    elif t > Wd("montar") + 1.2: check(d, t, Wd("montar") + 1.2, 760, 330)
    tag(d, t, Wd("nasceu a cavalo"), 640, 140, "A CARABINA NASCEU A CAVALO", (30, 60, 130))
    label(d, 640, 200, "FEITA PARA A CAVALARIA", ramp(t, Wd("cavalaria")), 18, GOLD)

@larga
def g5(im, d, t, Wd):
    tl = Wd("helicopteros")
    k = ramp(t, 0, max(0.5, tl))
    helicoptero(d, 860, 200 + 330 * ease(k), 1.4, vira=-1)
    for i in range(3):
        a_ = sold(900 + i * 40, 640, 0.8, "m4", (70, 74, 70), True, vira=-1)
        a_.acao(0, "idle").acao(tl + 0.6 + i * 0.4, "run", ate=200 + i * 90, vel=280); a_.desenhar(d, t) if t > tl + 0.6 + i * 0.4 else None
    tag(d, t, Wd("blindados"), 400, 160, "HELICÓPTEROS E BLINDADOS O TEMPO TODO", (30, 60, 130))
    label(d, 400, 220, "VIROU A ARMA PRINCIPAL", ramp(t, Wd("arma principal")), 18, GOLD)

def g6(im, d, t, Wd):
    t0 = Wd("sai mais devagar")
    for i, (m, y, dur) in enumerate((("fal", 260, 0.9), ("m4", 460, 1.4))):
        q = fuzil(d, 300, y, 0.8, m)
        if t > t0:
            u = ((t - t0) % 2.4) / dur
            if u < 1: bala_girando(d, q["boca"][0] + 40 + 700 * u, y - 2, 0.5, True)
            if (t - t0) % 2.4 < 0.1: starburst(d, q["boca"][0] + 10, y, 26 if i == 0 else 60, 240, (255, 220, 130), 10)
    label(d, 1100, 220, "FUZIL", ramp(t, t0), 15, WHITE); label(d, 1100, 420, "CARABINA", ramp(t, t0), 15, GOLD)
    tag(d, t, Wd("clarao"), 640, 580, "CLARÃO E BARULHO MAIORES", RED)
    bigtext(d, t, Wd("curta para caber"), 640, 130, "CURTA PARA CABER. CURTA NO ALCANCE.", 34)

# =============== 08 BULLPUP ===============
def h1(im, d, t, Wd):
    ta = Wd("atras do gatilho")
    q = fuzil(d, 640, 280, 1.8, "aug")
    if t > ta:
        p = ramp(t, ta)
        d.rounded_rectangle(P((640 - 284, 240), (640 - 284 + 260, 410)), 10 * S, outline=A(GOLD, 255 * p), width=3 * S)
        label(d, 640 - 150, 430, "CARREGADOR E MECANISMO", p, 15, GOLD)
    tc = Wd("assim a arma")
    if t > tc:
        p = ramp(t, tc)
        fuzil(d, 640 + 64, 560, 1.8, "m4", a=int(230 * p))
        d.line(P((640 - 284, 650), (640 + 284, 650)), fill=A(GOLD, 255 * p), width=4 * S)
        d.line(P((640 + 64 - 297, 680), (640 + 64 + 297, 680)), fill=A(STEEL2, 255 * p), width=4 * S)
        label(d, 640, 140, "MESMO CANO, ARMA MAIS CURTA", ramp(t, Wd("cano continua")), 20, WHITE)

def h2(im, d, t, Wd):
    fuzil(d, 640, 280, 1.6, "aug", ang=4 * math.sin(NOW[0] * 1.2))
    numcard(d, t, Wd("1977"), 640, 130, "1977", "STEYR AUG (ÁUSTRIA)", 300)
    for i, (w, txt, m, c) in enumerate((("famas", "FAMAS · FRANÇA", "aug", (60, 70, 60)), ("tavor", "TAVOR · ISRAEL", "sa80", (150, 134, 100)), ("sa80", "SA80 · REINO UNIDO", "sa80", None))):
        p = pop(ramp(t, Wd(w), 0.4)); cx = 260 + i * 380
        if p <= 0: continue
        d.rounded_rectangle(P((cx - 170, 470), (cx + 170, 640)), 14 * S, fill=A((20, 30, 52), 240), outline=A(GOLD, 200), width=2 * S)
        fuzil(d, cx, 540, 0.8 * p, m, cor=c); label(d, cx, 610, txt, p, 14, GOLD)

def h3(im, d, t, Wd):
    te = Wd("ombro esquerdo")
    for i, (lado, ok) in enumerate(((1, True), (-1, False))):
        cx = 380 + i * 520; p = ramp(t, 0.2 if i == 0 else Wd("canhoto"))
        if p <= 0: continue
        d.ellipse(P((cx - 50, 330), (cx + 50, 430)), fill=A(SKIN, 255 * p))                       # cabeça vista de cima
        d.ellipse(P((cx - 120, 400), (cx + 120, 470)), fill=A(OLIVE, 255 * p))                    # ombros
        rx = cx + lado * 70
        d.rectangle(P((rx - 14, 150), (rx + 14, 470)), fill=A(BLK, 255 * p))                       # a arma, cano para cima
        d.rectangle(P((rx + 14, 380), (rx + 24, 420)), fill=A(GOLD, 255 * p))  # janela de ejeção (sempre à direita da arma)
        ts = 0.6 if i == 0 else te
        if t > ts:
            e = (t - ts) % 1.2
            ex = rx + 20 + 300 * e if lado > 0 else rx - 20 - 0 * e
            if lado > 0: cartucho(d, ex, 400 - 60 * e, 1.6, "556", ang=300 * e)
            else:
                x2 = rx + 24 + 120 * e; cartucho(d, x2, 400 - 20 * e, 1.6, "556", ang=300 * e)
                if e > 0.3: glow(d, cx + 20, 380, 40, 180, (255, 120, 80))
        label(d, cx, 520, "OMBRO DIREITO" if ok else "OMBRO ESQUERDO", p, 18, (120, 220, 140) if ok else RED)
    tag(d, t, Wd("lado do rosto"), 640, 120, "O CARTUCHO SAI AO LADO DO ROSTO", RED)
    tag(d, t, Wd("so pode ser usado"), 640, 620, "SA80: SÓ NO OMBRO DIREITO", (30, 60, 130))

@larga
def h4(im, d, t, Wd):
    tm = Wd("troca de carregador")
    a_ = sold(400, 640, 1.1, "aug", (70, 74, 70), True); a_.acao(0, "aim"); a_.desenhar(d, t)
    if t > tm:
        e = (t - tm) % 2.4
        mx, my = 370, 500 + (e * 260 if e < 0.8 else 0)
        if e < 0.8 or e > 1.6: d.rectangle(P((mx - 10, my), (mx + 10, my + 40)), fill=A((150, 170, 160), 255))
    stopwatch(d, 900, 260, 56, ramp(t, tm, 4.0))
    tag(d, t, tm, 900, 360, "TROCA DE CARREGADOR MAIS LENTA", RED)
    label(d, 900, 420, "GATILHO MAIS DURO", ramp(t, Wd("mais duro")), 17, GOLD)
    bigtext(d, t, Wd("tudo atras"), 640, 140, "TUDO ATRÁS DO GATILHO", 44)

# =============== 09 FUZIL DE PRECISÃO ===============
@larga
def i1(im, d, t, Wd):
    tf = Wd("feito para acertar")
    a_ = sold(260, 640, 1.0, "precisao", (80, 92, 60), True); a_.acao(0, "prone").acao(tf, "fire", tiros=1); a_.desenhar(d, t)
    arbusto(d, 300, 640, 0.8)
    alvo(d, 1150, 560, 18, furos=[(0, 0)] if t > tf + 0.8 else [])
    balas_voando(d, t, tf, a_.muzzle[0], a_.muzzle[1], 1150, 560, 1, dur=0.8)
    tag(d, t, Wd("luneta"), 640, 150, "LUNETA E CANO PESADO", (30, 60, 130))
    label(d, 760, 520, "CENTENAS DE METROS", ramp(t, Wd("centenas")), 17, GOLD)
    tag(d, t, Wd("ferrulho"), 640, 220, "MUITOS AINDA USAM FERROLHO", STEEL2)

@larga
def i2(im, d, t, Wd):
    neve(d)
    tf = Wd("guerra de inverno")
    a_ = sold(380, 640, 1.0, "mauser", BRANCO, False); a_.acao(0, "prone").acao(tf, "fire", tiros=3, cad=2.5); a_.desenhar(d, t)
    numcard(d, t, Wd("1939"), 900, 200, "1939–1940", "GUERRA DE INVERNO", 280)
    label(d, 900, 280, "SIMO HÄYHÄ · FINLÂNDIA", ramp(t, Wd("simo")), 18, WHITE)
    numcard(d, t, Wd("500"), 900, 420, "500+", "SEGUNDO REGISTROS FINLANDESES", 300)

def i3(im, d, t, Wd):
    tb = Wd("brilhar no sol")
    q = fuzil(d, 420, 330, 1.2, "precisao", bipe=False)
    lx, ly = q["luneta"]
    lx += 80 * 1.2
    if t > tb:
        if int(t * 3) % 2 == 0: starburst(d, lx, ly, 50, 255, (255, 255, 230), 12)
        glow(d, lx, ly, 60, 200, (255, 255, 220))
        arrow(d, t, tb + 0.5, lx + 40, ly, 1000, ly, RED)
        label(d, 1080, ly - 30, "POSIÇÃO ENTREGUE", ramp(t, tb + 0.5), 15, RED)
    tc = Wd("levantar a cabeca")
    d.ellipse(P((280, 280 - 40 * ramp(t, tc, 0.6)), (330, 330 - 40 * ramp(t, tc, 0.6))), fill=A(SKIN, 255 * ramp(t, 0.2)))
    if t > tc: arrow(d, t, tc, 250, 320, 250, 240, GOLD)
    tag(d, t, Wd("nao usava"), 640, 150, "ELE NÃO USAVA LUNETA", (30, 60, 130))
    tag(d, t, tc, 640, 600, "A LUNETA OBRIGA A LEVANTAR A CABEÇA", RED)

@larga
def i4(im, d, t, Wd):
    a_ = sold(260, 640, 1.0, "precisao", (80, 92, 60), True); a_.acao(0, "prone"); a_.desenhar(d, t)
    o_ = sold(470, 650, 1.0, None, (80, 92, 60), True); o_.acao(0, "prone"); o_.desenhar(d, t)
    d.rectangle(P((420, 600), (448, 616)), fill=A(BLK, 255))   # binóculo
    te = Wd("encontra o alvo")
    alvo(d, 1080, 560, 22, pe=True)
    miras_volta(d, t, te, 1080, 560, 40)
    tm = Wd("mede a distancia")
    if t > tm:
        d.line(P((450, 608), (1060, 560)), fill=(255, 80, 80, int(160 * ramp(t, tm))), width=2 * S)
        contador(d, t, tm, 800, 400, int(820 * ramp(t, tm, 1.2)), "METROS")
    bandeirola(d, 900, 640, t, forca=ramp(t, Wd("le o vento"), 0.8), a=int(255 * ramp(t, Wd("le o vento"))))
    tag(d, t, Wd("em dupla"), 640, 140, "ATIRADOR + OBSERVADOR", (30, 60, 130))

def i5(im, d, t, Wd):
    scope_view(d, 640, 380, 230)
    alvo(d, 640, 380, 40, pe=False)
    tv = Wd("vento empurra"); tg = Wd("gravidade")
    ix = 640 + 70 * ramp(t, tv, 0.8); iy = 380 + 80 * ramp(t, tg, 0.8)
    if t > tv:
        d.ellipse(P((ix - 9, iy - 9), (ix + 9, iy + 9)), fill=A(RED, 255))
        arrow(d, t, tv, 640, 380, ix, 380, GOLD) if t < tg else arrow(d, t, tg, ix, 380, ix, iy, GOLD)
    label(d, 1000, 300, "VENTO →".replace("→", ">"), ramp(t, tv), 18, GOLD)
    label(d, 1000, 470, "GRAVIDADE", ramp(t, tg), 18, GOLD)
    tag(d, t, Wd("errar leitura"), 640, 660, "ERRAR A LEITURA É ERRAR O TIRO", RED)

@larga
def i6(im, d, t, Wd):
    k = (t * 0.12) % 1.0
    sx = 100 + 1080 * k; sy = 300 - 200 * math.sin(math.pi * k)
    glow(d, sx, sy, 60, 220, (255, 220, 140)); d.ellipse(P((sx - 26, sy - 26), (sx + 26, sy + 26)), fill=(255, 230, 150, 255))
    a_ = sold(560, 650, 1.0, "precisao", (80, 92, 60), True); a_.acao(0, "prone"); a_.desenhar(d, t)
    arbusto(d, 600, 650, 1.0)
    tag(d, t, Wd("lento"), 640, 150, "LENTO · TEMPO · PACIÊNCIA", STEEL2)
    label(d, 640, 210, "UMA POSIÇÃO ESCONDIDA", ramp(t, Wd("escondida")), 18, GOLD)
    bigtext(d, t, Wd("um tiro uma dupla"), 640, 420, "UM TIRO, UMA DUPLA", 46)

# =============== 10 ATIRADOR DESIGNADO ===============
@larga
def j1(im, d, t, Wd):
    tc = Wd("cobre as distancias")
    boc = []
    for i, m in enumerate(("ia2", "ia2", "dragunov", "ia2")):
        a_ = sold(120 + i * 90, 640, 0.75, m, OLIVE, True); a_.acao(0, "aim")
        if m == "dragunov": a_.acao(tc, "fire", tiros=2, cad=1.2)
        a_.desenhar(d, t); boc.append(a_.muzzle)
    for x in (700, 1150):
        alvo(d, x, 540, 26, pe=True, furos=[(0, 0)] if (x == 1150 and t > tc + 0.7) else [])
    d.line(P((640, 200), (640, 660)), fill=A(GREY, 160), width=2 * S); label(d, 480, 220, "ALCANCE DO GRUPO", ramp(t, 0.3), 14, GREY)
    balas_voando(d, t, tc, boc[2][0], boc[2][1], 1150, 540, 2, cad=1.2, dur=0.6)
    tag(d, t, Wd("meio termo"), 900, 160, "ENTRE O ASSALTO E A PRECISÃO", (30, 60, 130))

def j2(im, d, t, Wd):
    k = ramp(t, 0.1, 0.8)
    fuzil(d, 640, 300 + 30 * (1 - k), 1.4, "dragunov", a=int(255 * k))
    numcard(d, t, Wd("1963"), 640, 140, "1963", "DRAGUNOV (URSS)", 260)
    for i, (w, txt) in enumerate((("semi", "SEMIAUTOMÁTICO"), ("com luneta", "LUNETA"), ("um por grupo", "UM POR GRUPO"))):
        tag(d, t, Wd(w), 300 + i * 340, 560, txt, (30, 60, 130))

@larga
def j3(im, d, t, Wd):
    for i, m in enumerate(("ia2", "ia2", "dragunov", "ia2", "ia2")):
        a_ = sold(-300 + i * 120, 640, 0.75, m, OLIVE, True); a_.acao(0, "walk", ate=360 + i * 120, vel=70); a_.desenhar(d, t)
        if m == "dragunov":
            x = min(360 + i * 120, -300 + i * 120 + 70 * 0.75 * t)
            d.polygon(P((x - 12, 400), (x + 12, 400), (x, 418)), fill=A(GOLD, 255 * ramp(t, Wd("esse atirador"))))
    tag(d, t, Wd("pelotao"), 900, 180, "UM EM CADA PELOTÃO", (30, 60, 130))

@larga
def j4(im, d, t, Wd):
    tn = Wd("ele nao e")
    noite = 0.5 + 0.5 * math.sin(NOW[0] * 0.9)
    d.rectangle(P((0, 0), (640, 720)), fill=(10, 14, 30, int(150 * noite * ramp(t, Wd("por dias")))))
    a_ = sold(260, 650, 0.8, "precisao", (80, 92, 60), True); a_.acao(0, "prone"); a_.desenhar(d, t); arbusto(d, 290, 650, 0.8)
    label(d, 320, 200, "ATIRADOR DE ELITE: ESCONDIDO, LONGE, POR DIAS", ramp(t, Wd("escondido")), 13, WHITE)
    d.line(P((640, 120), (640, 700)), fill=A(LINE, 200), width=2 * S)
    for i, m in enumerate(("ia2", "dragunov", "ia2")):
        b = sold(760 + i * 120, 640, 0.65, m, OLIVE, True); b.acao(0, "walk", ate=820 + i * 120, vel=100).acao(Wd("luta junto"), "fire", tiros=2, cad=0.6); b.desenhar(d, t)
    label(d, 960, 200, "DESIGNADO: JUNTO COM O GRUPO", ramp(t, Wd("anda junto")), 13, GOLD)
    tag(d, t, tn, 640, 120, "NÃO É O ATIRADOR DE ELITE", RED)

def j5(im, d, t, Wd):
    faixa(d, 420, 1100, 260, 0.35 * ramp(t, 0.2, 0.8), "ASSALTO", STEEL2)
    faixa(d, 420, 1100, 330, 0.6 * ramp(t, Wd("alcanca mais"), 0.8), "DESIGNADO", GOLD)
    faixa(d, 420, 1100, 400, 0.9 * ramp(t, Wd("precisao de verdade"), 0.8), "PRECISÃO", STEEL2)
    bigtext(d, t, Wd("perto do grupo"), 640, 560, "PERTO DO GRUPO, LONGE DO ALVO", 40)

# =============== 11 ANTIMATERIAL ===============
@larga
def k1(im, d, t, Wd):
    fuzil(d, 640, 230, 1.5, "barrett")
    fuzil(d, 420, 400, 1.5, "ak47", a=int(255 * ramp(t, Wd("gigante"))))
    label(d, 420, 460, "AK-47 NA MESMA ESCALA", ramp(t, Wd("gigante")), 13, GREY)
    tm = Wd("metralhadora pesada")
    cartucho(d, 860, 650, 1.6, "556", a=int(255 * ramp(t, tm))); cartucho(d, 920, 650, 1.6, "762x51", a=int(255 * ramp(t, tm)))
    cartucho(d, 1010, 650, 1.6, "50", a=int(255 * ramp(t, tm)))
    numcard(d, t, Wd("12"), 1120, 420, ".50", "12,7 MM", 200)

@larga
def k2(im, d, t, Wd):
    a_ = sold(170, 640, 0.9, "barrett", (80, 92, 60), True); a_.acao(0, "prone")
    alvos = [("veiculos", lambda dd, x: car(dd, x, 640, 0.55)), ("radares", lambda dd, x: radar(dd, x, 640, 0.7, NOW[0])),
             ("antenas", lambda dd, x: (dd.line(P((x, 640), (x, 440)), fill=(200, 200, 205, 255), width=4 * S), dd.line(P((x - 40, 480), (x + 40, 480)), fill=(200, 200, 205, 255), width=3 * S))),
             ("avioes parados", lambda dd, x: caca(dd, x, 610, 0.6, "mig25")), ("bombas", lambda dd, x: dd.ellipse(P((x - 40, 610), (x + 40, 640)), fill=(70, 80, 60, 255)))]
    tw = [Wd(w) for w, _ in alvos] + [99]
    for i, (w, fn) in enumerate(alvos):
        if tw[i] <= t < tw[i + 1] + 0.4:
            fn(d, 950)
            if t > tw[i] + 0.9: starburst(d, 950, 600, 40, int(255 * max(0, 1 - (t - tw[i] - 0.9) * 3)))
            label(d, 950, 380, w.upper().replace("AVIOES", "AVIÕES"), ramp(t, tw[i]), 18, GOLD)
    for i in range(len(alvos)): a_.acao(tw[i] + 0.4, "fire", tiros=1)
    a_.desenhar(d, t)
    tag(d, t, Wd("nao e uma pessoa"), 640, 150, "O ALVO É EQUIPAMENTO", (30, 60, 130))

@larga
def k3(im, d, t, Wd):
    trench(d)
    tf = Wd("criado para furar")
    tanque(d, 1050, 560, 0.8, vira=-1, cor=(110, 110, 100), anda=0.4, dano=ramp(t, tf + 0.8, 0.3) * 0.6)
    a_ = sold(260, 600, 1.0, None, CINZ, True); a_.acao(0, "aim"); a_.desenhar(d, t)
    q = fuzil(d, 360, 430, 0.55, "mauser")
    if tf < t < tf + 0.1: starburst(d, q["boca"][0] + 10, q["boca"][1], 30, 240)
    balas_voando(d, t, tf, q["boca"][0], q["boca"][1], 980, 520, 1, dur=0.6)
    numcard(d, t, Wd("1918"), 640, 150, "1918", "FUZIL ANTITANQUE ALEMÃO", 300)

def k4(im, d, t, Wd):
    k = ramp(t, 0.1, 0.8)
    fuzil(d, 640, 280 + 30 * (1 - k), 1.6, "barrett", a=int(255 * k))
    numcard(d, t, Wd("barrett"), 380, 560, "ANOS 1980", "BARRETT M82 (EUA)", 260)
    numcard(d, t, Wd("14"), 900, 560, "~14 KG", "PESO", 200)

@larga
def k5(im, d, t, Wd):
    t0 = Wd("2017"); dur = 10.0
    # chão: encosta do atirador e morro do alvo (ninguém deita no céu)
    d.polygon(P((0, 522), (250, 522), (330, 600), (360, 720), (0, 720)), fill=(104, 92, 70, 255))
    d.polygon(P((0, 522), (250, 522), (262, 530), (0, 530)), fill=(128, 114, 86, 255))
    d.polygon(P((1060, 560), (1150, 520), (1280, 512), (1280, 720), (1020, 720)), fill=(96, 86, 66, 255))
    a_ = sold(110, 520, 0.6, "barrett", KHAKI, True); a_.acao(0, "prone").acao(t0, "fire", tiros=1); a_.desenhar(d, t)
    alvo(d, 1200, 500, 14)
    for i in range(0, 1100, 160): d.line(P((120 + i, 560), (120 + i, 572)), fill=A(LINE, 200), width=2 * S)
    if t > t0:
        u = min(1.0, (t - t0) / dur)
        x = 170 + 1030 * u; y = 500 - 180 * 4 * u * (1 - u)
        pts = [(170 + 1030 * v, 500 - 180 * 4 * v * (1 - v)) for v in [i / 40 * u for i in range(41)]]
        if len(pts) > 1: d.line(P(*pts), fill=A(GOLD, 120), width=2 * S)
        if u < 1: bala_girando(d, x, y, 0.3, True)
        else: check(d, t, t0 + dur, 1200, 420)
        contador(d, t, t0, 640, 640, int(3540 * u), "METROS")
        stopwatch(d, 1100, 160, 46, u)
        label(d, 1100, 230, f"{min(10.0, t - t0):.1f} S", 1, 18, GOLD)
    tag(d, t, Wd("iraque"), 400, 150, "IRAQUE · SEGUNDO AS FORÇAS CANADENSES", (30, 60, 130))

@larga
def k6(im, d, t, Wd):
    tc = Wd("coice")
    rec = 0 if t < tc else 40 * math.exp(-(t - tc) * 3) * min(1, (t - tc) * 20)
    a_ = sold(380 - rec, 640, 1.0, "barrett", (80, 92, 60), True); a_.acao(0, "prone").acao(tc, "fire", tiros=1); a_.desenhar(d, t)
    if t > tc and t - tc < 1.5: smoke(d, 300, 640, 30 + 60 * (t - tc), int(150 * (1 - (t - tc) / 1.5)), col=(170, 150, 120))
    tm = Wd("municao cara")
    for i in range(int(8 * ramp(t, tm, 1.0))): d.ellipse(P((940 - 30, 600 - i * 12 - 8), (940 + 30, 600 - i * 12 + 8)), fill=(236, 196, 96, 255), outline=(170, 125, 50, 255))
    tag(d, t, Wd("grande pesado"), 640, 150, "GRANDE E PESADO", STEEL2)
    label(d, 940, 480, "MUNIÇÃO CARA", ramp(t, tm), 16, GOLD)
    bigtext(d, t, Wd("feito para"), 640, 300, "FEITO PARA MÁQUINAS", 46)

# =============== 12 NOVA GERAÇÃO ===============
@larga
def l1(im, d, t, Wd):
    tp = Wd("placas")
    b = sold(980, 640, 1.0, None, (90, 96, 80), True, vira=-1); b.acao(0, "idle"); b.desenhar(d, t)
    colete(d, 980, 500, 0.75, a=int(255 * ramp(t, Wd("colete"))))
    a_ = sold(240, 640, 1.0, "m4", OLIVE, True); a_.acao(0, "aim").acao(tp, "fire", tiros=3, cad=0.4); a_.desenhar(d, t)
    for i in range(3):
        tt = tp + i * 0.4 + 0.25
        if tt < t < tt + 0.25: starburst(d, 960, 480 + i * 14, 22, 240, (255, 230, 160), 8)
    cartucho(d, 640, 300, 2.4, "556", a=int(255 * ramp(t, 0.2)))
    label(d, 640, 330, "MUNIÇÃO PEQUENA HÁ DÉCADAS", ramp(t, 0.2), 15, WHITE)
    tag(d, t, Wd("o inimigo mudou"), 640, 150, "O INIMIGO MUDOU", RED)

def l2(im, d, t, Wd):
    k = ramp(t, 0.1, 0.8)
    fuzil(d, 640, 280 + 30 * (1 - k), 1.8, "xm7", a=int(255 * k))
    numcard(d, t, Wd("2022"), 330, 560, "2022", "XM7 (EUA)", 240)
    tm = Wd("6")
    cartucho(d, 840, 620, 2.2, "556", a=int(255 * ramp(t, tm))); cartucho(d, 960, 620, 2.2, "68", a=int(255 * ramp(t, tm)))
    label(d, 840, 650, "5,56", ramp(t, tm), 14, GREY); label(d, 960, 650, "6,8 MM", ramp(t, tm), 14, GOLD)
    tag(d, t, Wd("maior e mais forte"), 1080, 470, "MAIOR E MAIS FORTE", (40, 120, 70))

def l3(im, d, t, Wd):
    q = fuzil(d, 360, 420, 1.3, "xm7")
    lx, ly = q["luneta"]; lx += 50
    tl = Wd("laser")
    alvo(d, 1120, 360, 30, pe=False)
    if t > tl:
        d.line(P((lx, ly), (1100, 360)), fill=(255, 70, 70, int(200 * ramp(t, tl))), width=2 * S)
        contador(d, t, tl, 800, 200, int(512 * ramp(t, tl, 1.0)), "METROS")
    tc = Wd("calcula onde")
    if t > tc:
        scope_view(d, 1000, 560, 110)
        yy = 560 + 40 * ramp(t, tc, 0.8)
        d.ellipse(P((990, yy - 10), (1010, yy + 10)), fill=A(RED, 255))
        label(d, 840, 640, "ONDE A BALA VAI CAIR", ramp(t, tc), 14, GOLD, "r")
    tag(d, t, Wd("mira computadorizada"), 400, 150, "MIRA COMPUTADORIZADA", (30, 60, 130))

def l4(im, d, t, Wd):
    tv = Wd("um lado para o outro")
    pts = [("fal", "ANOS 1950", "MUNIÇÃO GRANDE"), ("ia2", "DÉCADAS", "MUNIÇÃO PEQUENA"), ("xm7", "2022", "GRANDE DE NOVO")]
    tw = [Wd("municao grande"), Wd("municao pequena"), Wd("agora estao")]
    for i, (m, era, txt) in enumerate(pts):
        p = ramp(t, tw[i]); cx = 250 + i * 390
        if p <= 0: continue
        fuzil(d, cx, 380, 0.75, m, a=int(255 * p)); label(d, cx, 300, era, p, 18, GOLD); label(d, cx, 450, txt, p, 14, WHITE)
    if t > tv:
        sw = math.sin((t - tv) * 2.2)
        d.line(P((640, 160), (640 + 300 * sw, 230)), fill=A(GOLD, 255), width=4 * S)
        d.ellipse(P((640 + 300 * sw - 14, 216), (640 + 300 * sw + 14, 244)), fill=A(GOLD, 255))
    numcard(d, t, Wd("70 anos"), 640, 600, "70 ANOS", "A MESMA DISCUSSÃO", 260)

@larga
def l5(im, d, t, Wd):
    tp = Wd("mais pesadas")
    a_ = sold(400, 640, 1.0, "xm7", OLIVE, True); a_.acao(0, "walk", ate=520, vel=100); a_.desenhar(d, t)
    for i in range(int(9 * ramp(t, Wd("menos tiros"), 0.8))): cartucho(d, 840 + i * 34, 340, 1.5, "556", a=150)
    for i in range(int(6 * ramp(t, Wd("menos tiros"), 0.8))): cartucho(d, 840 + i * 34, 500, 1.5, "68")
    label(d, 1000, 356, "ANTES", ramp(t, Wd("menos tiros")), 13, GREY); label(d, 1000, 516, "AGORA", ramp(t, Wd("menos tiros")), 13, GOLD)
    tag(d, t, tp, 640, 140, "ARMA E MUNIÇÃO MAIS PESADAS", STEEL2)
    label(d, 640, 200, "A TROCA VALE A PENA? NINGUÉM SABE AINDA", ramp(t, Wd("ninguem sabe")), 17, GOLD)
    bigtext(d, t, Wd("a historia"), 640, 620, "A HISTÓRIA DÁ A VOLTA", 46)

# ---------------- itens ----------------
ITENS = [
    dict(titulo="MOSQUETE", nome="Mosquete", st=st1, inicio="mosquete o avo do fuzil", cenas=[
        ("antes de qualquer fuzil", "navy", "COMO ERA", a1), ("a bola sai solta", "navy", "CANO LISO", a2),
        ("por isso os exercitos", "campo", "EM LINHA", a3), ("nas guerras da independencia", "campo", "NO BRASIL", a4),
        ("o que quase ninguem sabe a palavra", "navy", "O NOME", a5), ("os limites vem dai um soldado", "campo", "O LIMITE", a6)]),
    dict(titulo="FUZIL RAIADO", nome="Fuzil raiado", st=st2, inicio="fuzil raiado a bala que gira", cenas=[
        ("raias sao", "navy", "AS RAIAS", b1), ("o problema e que a bala", "navy", "O PROBLEMA", b2),
        ("em 1849", "navy", "MINIÉ", b3), ("na guerra civil", "dusk", "GUERRA CIVIL", b4),
        ("o exercito brasileiro tambem", "campo", "NO BRASIL", b5), ("o que quase ninguem sabe o alcance", "navy", "O ATRASO", b6),
        ("os limites vem dai ainda", "campo", "O LIMITE", b7)]),
    dict(titulo="FUZIL DE FERROLHO", nome="Fuzil de ferrolho", st=st3, inicio="fuzil de ferrolio puxa empurra", cenas=[
        ("o ferrolio e uma alavanca", "navy", "COMO FUNCIONA", c1), ("tudo isso so foi possivel", "navy", "O CARTUCHO", c2),
        ("o mais famoso e o alemao", "navy", "MAUSER", c3), ("o brasil adotou", "campo", "NO BRASIL", c4),
        ("o que quase ninguem sabe um soldado treinado", "campo", "MINUTO LOUCO", c5), ("os limites vem dai cada tiro", "navy", "O LIMITE", c6)]),
    dict(titulo="SEMIAUTOMÁTICO", nome="Fuzil semiautomático", st=st4, inicio="semiautomatico um aperto um tiro", cenas=[
        ("no semiautomatico o soldado", "navy", "COMO FUNCIONA", d1), ("o primeiro a virar", "campo", "M1 GARAND", d2),
        ("na segunda guerra o general", "navy", "PATTON", d3), ("a forca expedicionaria", "campo", "FEB", d4),
        ("o que quase ninguem sabe quando", "navy", "O PING", d5), ("os limites vem dai ele era pesado", "navy", "O LIMITE", d6)]),
    dict(titulo="FUZIL DE BATALHA", nome="Fuzil de batalha", st=st5, inicio="de batalha pesado mas chega", cenas=[
        ("depois da segunda guerra os exercitos", "navy", "O PEDIDO", e1), ("o mais famoso e o belga", "navy", "FAL", e2),
        ("o brasil fabricou", "campo", "NO BRASIL", e3), ("o calibre e o", "navy", "7,62", e4),
        ("o que quase ninguem sabe no modo", "campo", "NO AUTOMÁTICO", e5), ("os limites vem dai a municao", "navy", "O LIMITE", e6)]),
    dict(titulo="FUZIL DE ASSALTO", nome="Fuzil de assalto", st=st6, inicio="de assalto o meio termo que venceu", cenas=[
        ("os alemaes perceberam", "navy", "A DESCOBERTA", f1), ("entao criaram", "navy", "MUNIÇÃO INTERMEDIÁRIA", f2),
        ("o stg", "navy", "StG 44", f3), ("a ideia foi copiada", "navy", "AK-47", f4),
        ("o brasil tem o seu", "campo", "NO BRASIL", f5), ("o que quase ninguem sabe com a municao", "navy", "O DOBRO", f6),
        ("os limites vem dai ele alcanca", "navy", "O LIMITE", f7), ("qual voce levaria", "navy", "", f8)]),
    dict(titulo="CARABINA", nome="Carabina", st=st7, inicio="carabina curta para caber", cenas=[
        ("a carabina e a versao", "navy", "VERSÃO CURTA", g1), ("o exemplo moderno", "campo", "M4", g2),
        ("ela brilha dentro", "navy", "ONDE BRILHA", g3), ("o que quase ninguem sabe a carabina", "campo", "A CAVALO", g4),
        ("hoje o soldado entra", "campo", "HOJE", g5), ("os limites vem dai com o cano", "navy", "O LIMITE", g6)]),
    dict(titulo="BULLPUP", nome="Bullpup", st=st8, inicio="bullpup tudo atras do gatilho", cenas=[
        ("no bullpup o carregador", "navy", "COMO É", h1), ("o austriaco", "navy", "QUEM USA", h2),
        ("o que quase ninguem sabe o canhoto", "navy", "O CANHOTO", h3), ("os limites vem dai a troca", "campo", "O LIMITE", h4)]),
    dict(titulo="FUZIL DE PRECISÃO", nome="Fuzil de precisão", st=st9, inicio="fuzil de precisao um tiro uma dupla", cenas=[
        ("e o fuzil do atirador", "campo", "", i1), ("o atirador mais famoso", "ceu", "GUERRA DE INVERNO", i2),
        ("e ele nao usava", "navy", "SEM LUNETA", i3), ("o que quase ninguem sabe o atirador", "campo", "A DUPLA", i4),
        ("a essas distancias", "navy", "VENTO E GRAVIDADE", i5), ("os limites vem dai e lento", "campo", "O LIMITE", i6)]),
    dict(titulo="ATIRADOR DESIGNADO", nome="Atirador designado", st=st10, inicio="fuzil de atirador designado o olho", cenas=[
        ("entre o fuzil de assalto", "campo", "", j1), ("o sovietico", "navy", "DRAGUNOV", j2),
        ("hoje a maioria", "campo", "NO PELOTÃO", j3), ("o que quase ninguem sabe ele nao", "campo", "NÃO É O SNIPER", j4),
        ("os limites vem dai ele alcanca mais", "navy", "O LIMITE", j5)]),
    dict(titulo="ANTIMATERIAL", nome="Fuzil antimaterial", st=st11, inicio="fuzil antimaterial feito para maquinas", cenas=[
        ("e um fuzil gigante", "navy", ".50", k1), ("o alvo principal", "campo", "O ALVO", k2),
        ("o avo dele", "dusk", "1918", k3), ("o mais famoso moderno", "navy", "BARRETT", k4),
        ("o que quase ninguem sabe o tiro", "ceu", "O RECORDE", k5), ("os limites vem dai e grande", "campo", "O LIMITE", k6)]),
    dict(titulo="NOVA GERAÇÃO", nome="Fuzil de nova geração", st=st12, inicio="fuzil de nova geracao a historia", cenas=[
        ("os fuzis de assalto usam", "campo", "", l1), ("em 2022", "navy", "XM7", l2),
        ("junto vem uma mira", "navy", "A MIRA", l3), ("o que quase ninguem sabe e quase", "navy", "70 ANOS", l4),
        ("os limites vem dai a arma", "campo", "O LIMITE", l5)]),
]
