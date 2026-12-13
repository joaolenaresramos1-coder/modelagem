"""Storyboard: Cada Tipo de Blindado (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (anda, dispara, abre a rampa, desce a tropa, flutua, estende a ponte...).
Gatilhos escritos como o whisper transcreveu o áudio (ex.: 'caca tanks', 'injesa', 'recor', 'guaikuru', 'taw', 'brindados')."""
import math
from kit import *
from blindados import *
from anim import Ator
from storyboard_cada_caca import larga, tracer, medidor, bandeira
from armas import persegue, explosao_chao, helicoptero, navio, tanque
from jets import turbina, caca, explosao, voo, radar

CHAO = 560

def sold(x, y=CHAO, s=0.7, arma="ia2", farda=OLIVE, cap=True, vira=1):
    return Ator(x, y, s, farda=farda, capacete=cap, arma=arma, vira=vira)

def arbusto(d, x, y, s=1.0, a=255, cor=(58, 82, 48)):
    for dx, dy, r in ((-40, -10, 34), (0, -26, 40), (40, -8, 32), (-10, 0, 36)):
        d.ellipse(P((x + (dx - r) * s, y + (dy - r) * s), (x + (dx + r) * s, y + (dy + r) * s)), fill=A(cor, a))

def mover(t, t0, dur, x0, x1, curva=ease):
    return x0 + (x1 - x0) * curva(max(0.0, min(1.0, (t - t0) / dur))) if dur > 0 else x1

def ricochete(d, t, t0, x, y, n=3, cad=0.35):
    for i in range(n):
        e = t - t0 - i * cad
        if 0 <= e < 0.25: starburst(d, x + (i * 17) % 30 - 15, y + (i * 11) % 20 - 10, 26, int(255 * (1 - e / 0.25)), (255, 230, 160), 8)

def projetil(d, t, t0, x0, y0, x1, y1, dur=0.5):
    if 0 <= t - t0 < dur:
        u = (t - t0) / dur; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
        d.line(P((x - 50 * (1 if x1 > x0 else -1), y), (x, y)), fill=(255, 220, 140, 230), width=4 * S)

def cartao(d, cx, cy, w, h, p, borda=GOLD):
    d.rounded_rectangle(P((cx - w / 2, cy - h / 2 + 20 * (1 - p)), (cx + w / 2, cy + h / 2 + 20 * (1 - p))), 14 * S, fill=A((20, 30, 52), 240 * p), outline=A(borda, 200 * p), width=2 * S)

def ondas_radio(d, x, y, a=1.0):
    for i in range(3):
        r = 10 + ((NOW[0] * 50 + i * 16) % 48)
        d.arc(P((x - r, y - r), (x + r, y + r)), -60, 60, fill=(236, 196, 96, int(220 * a * (1 - r / 58))), width=3 * S)
        d.arc(P((x - r, y - r), (x + r, y + r)), 120, 240, fill=(236, 196, 96, int(220 * a * (1 - r / 58))), width=3 * S)

def jipe(d, x, y, s=1.0, a=255, cor=OD, anda=0.0, vira=1):
    from fuzis import _Pen
    from blindados import _rodas
    p = _Pen(d, x, y, s, 0, vira, 0, a)
    _rodas(p, [-50, 50], 17, NOW[0] * anda)
    p.poly(cor, (-80, -22), (-80, -56), (20, -56), (30, -70), (40, -56), (80, -50), (80, -22))
    p.line((40, 40, 40), 2, (20, -56), (30, -90))

def fogo_canhao(d, t, t0, r, vira=1, s=1.0):
    tiro_canhao(d, t, t0, r["boca"], vira=vira, s=s, chao=CHAO)

def fuel(d, x, y, frac, a=1.0):
    medidor(d, x - 120, y, 240, frac, "", RED if frac < 0.25 else GOLD, int(255 * a))
    label(d, x - 140, y - 2, "COMBUSTÍVEL", a, 12, WHITE, "r")

# ---------------- adesivos ----------------
def _st(m, s=1.3, **k): return lambda d: blindado(d, 640, 380, s, m, **k)
st1 = _st("ft", 1.8); st2 = _st("tiger", 1.4); st3 = _st("leopard", 1.25); st4 = _st("hetzer", 1.5)
st5 = _st("cascavel", 1.6); st6 = _st("m113", 1.7); st7 = _st("bradley", 1.5); st8 = _st("guarani", 1.4)
st9 = _st("gepard", 1.3); st10 = _st("m109", 1.4, elev=20); st11 = _st("mrap", 1.4); st12 = _st("biber", 1.2)

# =============== 01 TANQUE LEVE ===============
def a1(im, d, t, Wd):
    tq = Wd("tanque tem esteira")
    r = blindado(d, 640, 420, 1.3, "leopard", elev=6 * math.sin(NOW[0] * 1.2) if t > Wd("canhao grande") else 0)
    tag(d, t, Wd("nem todo"), 640, 130, "NEM TODO BLINDADO É TANQUE", RED)
    callout(d, t, tq, 520, 400, 380, 520, "ESTEIRA")
    callout(d, t, Wd("torre que gira"), 640, 290, 520, 200, "TORRE QUE GIRA")
    callout(d, t, Wd("canhao grande"), 800, 290, 960, 220, "CANHÃO GRANDE")
    tp = Wd("primos dele")
    for i, m in enumerate(("m113", "guarani", "mrap", "m109")):
        p = pop(ramp(t, tp + i * 0.15, 0.35))
        if p > 0: blindado(d, 200 + i * 290, 660, 0.42 * p, m)
    label(d, 640, 690, "OS PRIMOS", ramp(t, tp), 15, GOLD)

@larga
def a2(im, d, t, Wd):
    x = mover(t, 0, 3.0, -200, 420)
    blindado(d, x, CHAO, 1.3, "ft", anda=1.0 if t < 3.0 else 0.0)
    if t < 3.0: poeira(d, x - 120, CHAO, 1.0)
    numcard(d, t, Wd("1917"), 960, 150, "1917", "RENAULT FT (FRANÇA)", 280)
    tg = Wd("torre girando")
    if t > tg:   # vista de cima: a torre gira para todos os lados
        p = ramp(t, tg); cx, cy = 960, 380
        d.rounded_rectangle(P((cx - 120, cy - 50), (cx + 120, cy + 50)), 12 * S, fill=A((150, 140, 110), 255 * p))
        an = (t - tg) * 2.2
        d.ellipse(P((cx - 34, cy - 34), (cx + 34, cy + 34)), fill=A((120, 112, 88), 255 * p))
        d.line(P((cx, cy), (cx + 80 * math.cos(an), cy + 80 * math.sin(an))), fill=A(ESC, 255 * p), width=6 * S)
        label(d, cx, cy + 70, "VISTA DE CIMA: 360°", p, 13, GOLD)
    callout(d, t, Wd("motor atras"), x - 70, 560, x - 160, 420, "MOTOR ATRÁS")
    callout(d, t, Wd("motorista na frente"), x + 70, 570, x + 200, 440, "MOTORISTA NA FRENTE")

@larga
def a3(im, d, t, Wd):
    for i in range(3):
        x = mover(t, 0.2 + i * 0.4, 2.5, -250 - i * 200, 260 + i * 230)
        blindado(d, x, CHAO, 0.9, "ft", anda=1.0 if t < 2.7 + i * 0.4 else 0)
    numcard(d, t, Wd("1921"), 960, 160, "1921", "EXÉRCITO BRASILEIRO", 260)
    bandeira(d, 960, 250, None, 90, 60, int(255 * ramp(t, Wd("o brasil"))), br=True)
    tag(d, t, Wd("primeiro pais"), 960, 330, "1º DA AMÉRICA DO SUL", (40, 120, 70))

@larga
def a4(im, d, t, Wd):
    tr = Wd("o apelido pegou")
    x = 560 + (0 if t < tr else 200 * ease(ramp(t, tr + 0.4, 2.5)))
    blindado(d, x, CHAO, 1.1, "mark1", anda=1.0 if tr + 0.4 < t < tr + 2.9 else 0)
    k = ramp(t, tr, 0.6)   # a lona sobe
    if k < 1:
        d.polygon(P((x - 240, CHAO - 160 - 200 * k), (x + 230, CHAO - 160 - 200 * k), (x + 250, CHAO), (x - 260, CHAO)), fill=A((120, 110, 90), 255 * (1 - k)))
        label(d, x, CHAO - 90 - 200 * k, "“TANQUE DE ÁGUA”", 1 - k, 26, WHITE)
    for i in range(2):
        a_ = sold(-120 + i * 80, CHAO, 0.7, None, (110, 100, 84), False); a_.acao(0, "walk", ate=220 + i * 80, vel=120); a_.desenhar(d, t)
    numcard(d, t, Wd("1916"), 260, 150, "1916", "REINO UNIDO · EM SEGREDO", 280)
    tag(d, t, Wd("disfarce"), 820, 150, "O NOME ERA UM DISFARCE", RED)

def a5(im, d, t, Wd):
    tp = Wd("pouca blindagem")
    r = blindado(d, 330, 300, 0.9, "ft")
    if t > tp:
        tiro_canhao(d, t, tp, r["boca"], s=0.7)
        projetil(d, t, tp, r["boca"][0], r["boca"][1], 900, 280, 0.4)
    blindado(d, 980, 300, 0.7, "leopard", vira=-1)
    ricochete(d, t, tp + 0.4, 900, 270, 1)
    if t > tp + 0.7: xmark(d, t, tp + 0.7, 640, 210, 26)
    tw = [Wd("aviao"), Wd("navio"), Wd("atravessar")]
    for i, (tt, txt) in enumerate(zip(tw, ("DE AVIÃO", "DE NAVIO", "TERRENO MOLE"))):
        p = ramp(t, tt); cx = 300 + i * 340
        if p <= 0: continue
        cartao(d, cx, 520, 280, 150, p)
        dy = (1 - ramp(t, tt, 2.0)) * -60 if i == 0 else 0
        if i == 0:
            d.chord(P((cx - 50, 430 + dy), (cx + 50, 480 + dy)), 180, 360, fill=A(WHITE, 230 * p)); d.line(P((cx - 45, 455 + dy), (cx, 500 + dy)), fill=A(WHITE, 200 * p), width=S); d.line(P((cx + 45, 455 + dy), (cx, 500 + dy)), fill=A(WHITE, 200 * p), width=S)
        blindado(d, cx, 560 + dy, 0.4, "ft", a=int(255 * p))
        label(d, cx, 575, txt, p, 14, GOLD)
    bigtext(d, t, Wd("pequeno mas"), 640, 130, "PEQUENO, MAS FOI O PRIMEIRO", 40)

# =============== 02 TANQUE PESADO ===============
@larga
def b1(im, d, t, Wd):
    ta = Wd("aguentassem"); td = Wd("destruissem")
    r = blindado(d, 330, CHAO, 1.1, "tiger")
    projetil(d, t, ta - 0.3, 1100, 560, 420, 560, 0.3); ricochete(d, t, ta, 420, 560, 1)
    tanque(d, 1000, CHAO, 0.6, vira=-1, cor=(80, 96, 64), dano=ramp(t, td + 0.4, 0.3))
    tiro_canhao(d, t, td, r["boca"], chao=CHAO); projetil(d, t, td, r["boca"][0], r["boca"][1], 980, 580, 0.35)
    tag(d, t, ta, 640, 150, "AGUENTAR QUALQUER TIRO", (30, 60, 130))
    tag(d, t, td, 640, 210, "DESTRUIR QUALQUER INIMIGO", RED)

def b2(im, d, t, Wd):
    tl = Wd("longa distancia")
    r = blindado(d, 480, 420, 1.4, "tiger", elev=2)
    numcard(d, t, Wd("1942"), 300, 150, "1942", "TIGER (ALEMANHA)", 260)
    numcard(d, t, Wd("57"), 640, 150, "~57 T", "PESO", 200)
    callout(d, t, Wd("88"), r["boca"][0] - 120, r["boca"][1], 980, 180, "CANHÃO DE 88 MM")
    tiro_canhao(d, t, tl, r["boca"]); projetil(d, t, tl, r["boca"][0], r["boca"][1], 1260, 360, 0.4)
    label(d, 640, 620, "DESTRÓI TANQUES A LONGA DISTÂNCIA", ramp(t, tl), 18, GOLD)

@larga
def b3(im, d, t, Wd):
    x = mover(t, 0, 3.0, -200, 520)
    tanque(d, x, CHAO, 1.0, cor=(84, 96, 62), cano=6, anda=1.0 if t < 3 else 0)
    tag(d, t, Wd("serie is"), 900, 180, "SÉRIE IS (URSS)", RED)
    label(d, 900, 240, "CANHÕES AINDA MAIORES", ramp(t, Wd("canhoes ainda")), 18, GOLD)

def b4(im, d, t, Wd):
    tt = Wd("esteiras de transporte"); tv = Wd("trocava de novo")
    larg = 1.0 - 0.45 * ramp(t, tt, 0.8) + 0.45 * ramp(t, tv, 0.8)
    vagao(d, 640, 560, 1.4, 300)
    frente_tiger(d, 640, 515, 1.4, larg)
    lim = 300 / 2 * 1.4
    d.line(P((640 - lim, 300), (640 - lim, 600)), fill=A(RED, 220), width=2 * S); d.line(P((640 + lim, 300), (640 + lim, 600)), fill=A(RED, 220), width=2 * S)
    label(d, 640, 640, "LARGURA DO TREM", ramp(t, 0.3), 14, RED)
    if t > Wd("nao cabia"): (xmark if larg > 0.8 else check)(d, t, Wd("nao cabia") if larg > 0.8 else tt + 0.8, 1020, 300, 30)
    tag(d, t, Wd("nao cabia"), 640, 130, "LARGO DEMAIS PARA O TREM", RED)
    label(d, 640, 190, "ESTEIRAS DE TRANSPORTE, MAIS ESTREITAS", ramp(t, tt), 17, GOLD)

@larga
def b5(im, d, t, Wd):
    tq = Wd("quebrava muito"); tc = Wd("propria tripulacao")
    x = mover(t, 0, max(0.5, tq), 100, 520)
    blindado(d, x, CHAO, 1.0, "tiger", anda=1.0 if t < tq else 0, dano=ramp(t, tc + 1.4, 0.5))
    if tq < t < tc + 1.2: smoke(d, x - 110, CHAO - 120 - 20 * ((t * 2) % 1), 30, 150, col=(80, 80, 84))
    for i in range(2):
        a_ = sold(x - 20 + i * 30, CHAO, 0.6, None, (60, 64, 60), True, vira=-1)
        a_.acao(0, "idle").acao(tc, "run", ate=-100, vel=260)
        if t > tc: a_.desenhar(d, t)
    explosao_chao(d, t, tc + 1.2, x, CHAO - 40, 90)
    fuel(d, 1000, 200, 1 - ramp(t, Wd("combustivel"), 1.0) * 0.95, ramp(t, Wd("combustivel")))
    tag(d, t, tq, 640, 150, "PANE", RED)

@larga
def b6(im, d, t, Wd):
    tp = Wd("pontes")
    x = mover(t, 0, max(0.5, tp + 0.6), -150, 640)
    sag = 70 * ramp(t, tp + 0.6, 0.6) if x > 450 else 0
    d.polygon(P((380, CHAO - 50), (900, CHAO - 50), (900, CHAO - 34), (640, CHAO - 34 + sag), (380, CHAO - 34)), fill=(120, 96, 70, 255))
    for xx in (420, 860): d.rectangle(P((xx - 8, CHAO - 40), (xx + 8, CHAO + 60)), fill=(90, 72, 54, 255))
    rio(d, 380, 900, CHAO + 30, 60)
    blindado(d, x, CHAO - 50 + (sag if 500 < x < 800 else 0), 0.9, "tiger", anda=1.0 if t < tp + 0.6 else 0)
    if t > tp + 0.6: xmark(d, t, tp + 0.9, 640, 400, 36)
    fuel(d, 1050, 140, 1 - ramp(t, Wd("gastava"), 1.5) * 0.9, ramp(t, Wd("gastava")))
    tag(d, t, Wd("caro"), 300, 150, "CARO E DEMORADO DE FABRICAR", STEEL2)
    bigtext(d, t, Wd("forte mas"), 640, 250, "FORTE, MAS QUEBRAVA", 44)

# =============== 03 CARRO DE COMBATE PRINCIPAL ===============
@larga
def c1(im, d, t, Wd):
    tc = Wd("criaram um so")
    k = ramp(t, tc, 1.0)
    for i, (m, sc, nome) in enumerate((("ft", 0.8, "LEVE"), ("hetzer", 0.7, "MÉDIO"), ("tiger", 0.7, "PESADO"))):
        x = (300 + i * 340) * (1 - k) + 640 * k
        if k < 1:
            blindado(d, x, 420, sc, m, a=int(255 * (1 - k)))
            label(d, x, 450, nome, ramp(t, Wd("leve")) * (1 - k), 16, WHITE)
    if k > 0.6: blindado(d, 640, 420, 1.3 * pop(ramp(t, tc + 0.6, 0.4)), "leopard")
    label(d, 640, 520, "UM SÓ: BLINDAGEM E CANHÃO DE PESADO, VELOCIDADE DE MÉDIO", ramp(t, Wd("velocidade")), 16, GOLD)
    tag(d, t, 0.2, 640, 130, "DEPOIS DA SEGUNDA GUERRA", (30, 60, 130))

@larga
def c2(im, d, t, Wd):
    for i, (m, w, txt) in enumerate((("leopard", "leopard", "LEOPARD · ALEMANHA"), ("abrams", "abrams", "ABRAMS · EUA"), ("t90", "t90", "T-90 · RÚSSIA"))):
        tt = Wd(w); y = 360 + i * 140
        x = mover(t, tt - 0.2, 1.2, -260, 420)
        r = blindado(d, x, y, 0.8, m, anda=1.0 if t < tt + 1.0 else 0)
        tiro_canhao(d, t, tt + 1.2, r["boca"], s=0.7)
        label(d, x + 380, y - 60, txt, ramp(t, tt), 16, GOLD, "l")

@larga
def c3(im, d, t, Wd):
    x = mover(t, 0, 2.5, -200, 480)
    r = blindado(d, x, CHAO, 1.1, "leopard", anda=1.0 if t < 2.5 else 0)
    if t < 2.5: poeira(d, x - 150, CHAO, 1.1)
    tiro_canhao(d, t, Wd("principal forca"), r["boca"], chao=CHAO)
    tag(d, t, Wd("1a5"), 960, 160, "LEOPARD 1A5 · EXÉRCITO BRASILEIRO", (30, 60, 130))
    bandeira(d, 960, 240, None, 90, 60, int(255 * ramp(t, 0.3)), br=True)

def c4(im, d, t, Wd):
    r = blindado(d, 640, 420, 1.4, "abrams", anda=0.3)
    tt = Wd("turbina")
    if t > tt:
        turbina(d, 340, 220, 0.8, NOW[0], a=int(255 * ramp(t, tt)))
        arrow(d, t, tt, 380, 280, 520, 360, GOLD)
        for i in range(4):
            u = ((NOW[0] * 1.5 + i / 4) % 1); smoke(d, 420 - 140 * u, 340 - 40 * u, 14 + 20 * u, int(90 * (1 - u)), col=(200, 180, 160))
    label(d, 340, 140, "TURBINA A GÁS, COMO DE HELICÓPTERO", ramp(t, tt), 16, GOLD)
    tb = Wd("bebe combustivel")
    fuel(d, 900, 600, 1 - ((t - tb) * 0.3 % 1) if t > tb else 1, ramp(t, tb))
    tag(d, t, Wd("acelera rapido"), 900, 520, "POTENTE E RÁPIDO", (40, 120, 70))

@larga
def c5(im, d, t, Wd):
    td = Wd("de cima"); hit = td + 1.6
    blindado(d, 640, CHAO, 1.2, "t90", dano=ramp(t, hit, 0.4))
    if t < hit:
        u = max(0, min(1, (t - td + 1.0) / 2.6)); dx = 1200 - 600 * u; dy = 120 + 380 * u * u
        drone_fpv(d, dx, dy, 2.0, ang=-30 * u)
    explosao(d, t, hit, 640, CHAO - 150, 70)
    callout(d, t, Wd("no teto"), 600, CHAO - 150, 380, 260, "TETO: BLINDAGEM MAIS FINA")
    tag(d, t, Wd("ucrania"), 640, 130, "UCRÂNIA · DRONES PEQUENOS E BARATOS", RED)

@larga
def c6(im, d, t, Wd):
    numcard(d, t, Wd("60"), 300, 150, "60+ T", "PESO", 200)
    numcard(d, t, Wd("milhoes"), 600, 150, "MILHÕES", "PREÇO", 220)
    tc = Wd("caminhoes")
    x = mover(t, 0, 4.0, 1500, 900, lambda u: u)
    blindado(d, x, CHAO, 0.8, "leopard", vira=-1, anda=1.0 if t < 4.0 else 0)
    for i, tp in enumerate(("tanque", "municao", "carga", "tanque")):
        if t > tc: caminhao(d, mover(t, tc + i * 0.3, 3.0, 1500 + i * 260, 1180 + i * 260 - 600, lambda u: u), CHAO, 0.8, tp, anda=1.0, vira=-1)
    label(d, 900, 400, "COMBUSTÍVEL · MUNIÇÃO · PEÇAS", ramp(t, tc), 16, GOLD)
    bigtext(d, t, Wd("um tanque para tudo"), 640, 280, "UM TANQUE PARA TUDO", 44)

# =============== 04 CAÇA-TANQUES ===============
@larga
def d1(im, d, t, Wd):
    tf = Wd("destruir tanques")
    r = blindado(d, 260, CHAO, 0.9, "hetzer")
    arbusto(d, 300, CHAO - 30, 1.4)
    x = mover(t, 0, tf + 0.5, 1500, 900, lambda u: u)
    tanque(d, x, CHAO, 0.7, vira=-1, cor=(80, 96, 64), anda=1.0 if t < tf + 0.5 else 0, dano=ramp(t, tf + 0.8, 0.3))
    tiro_canhao(d, t, tf + 0.4, r["boca"], chao=CHAO); projetil(d, t, tf + 0.4, r["boca"][0], r["boca"][1], x - 40, 580, 0.3)
    tag(d, t, 0.3, 640, 150, "UMA ÚNICA MISSÃO: DESTRUIR TANQUES", RED)

@larga
def d2(im, d, t, Wd):
    blindado(d, 380, 470, 1.0, "tiger", a=int(255 * ramp(t, 0.2)))
    blindado(d, 900, 470, 1.0, "hetzer", a=int(255 * ramp(t, Wd("nem tinham"))))
    d.line(P((780, 330), (1060, 330)), fill=A(RED, 200 * ramp(t, Wd("mais baixo"))), width=2 * S)
    d.line(P((260, 318), (560, 318)), fill=A(GREY, 200 * ramp(t, Wd("mais baixo"))), width=2 * S)
    callout(d, t, Wd("nem tinham"), 900, 360, 900, 200, "SEM TORRE")
    for i, (w, txt) in enumerate((("canhao maior", "CANHÃO MAIOR"), ("mais barato", "MAIS BARATO"), ("mais baixo", "MAIS BAIXO"), ("esconder", "FÁCIL DE ESCONDER"))):
        tag(d, t, Wd(w), 220 + i * 280, 600, txt, (30, 60, 130))

@larga
def d3(im, d, t, Wd):
    for i, (w, txt) in enumerate((("procurar", "PROCURAR"), ("atacar", "ATACAR"), ("destruir", "DESTRUIR"))):
        p = pop(ramp(t, Wd(w), 0.4)); cx = 260 + i * 380
        if p <= 0: continue
        cartao(d, cx, 380, 300, 300, p)
        label(d, cx, 470, txt, p, 26, GOLD)
        if i == 0:
            d.ellipse(P((cx - 50, 330), (cx - 10, 370)), outline=A(WHITE, 255), width=4 * S); d.ellipse(P((cx + 10, 330), (cx + 50, 370)), outline=A(WHITE, 255), width=4 * S)
        elif i == 1:
            r = blindado(d, cx, 400, 0.45, "hetzer")
            if int(NOW[0] * 2) % 2 == 0: tiro_canhao(d, NOW[0] % 0.5, 0, r["boca"], s=0.5)
        else:
            tanque(d, cx, 400, 0.4, dano=1.0)
    tag(d, t, 0.2, 640, 140, "O LEMA DOS CAÇA-TANQUES AMERICANOS", (30, 60, 130))

@larga
def d4(im, d, t, Wd):
    x = mover(t, 0, 2.8, -260, 480)
    r = blindado(d, x, CHAO, 1.1, "centauro", anda=1.6 if t < 2.8 else 0)
    if t < 2.8: poeira(d, x - 170, CHAO, 1.1)
    tiro_canhao(d, t, Wd("120"), r["boca"], chao=CHAO)
    tag(d, t, Wd("italiano"), 960, 150, "CENTAURO · ITÁLIA · 8 RODAS", (30, 60, 130))
    numcard(d, t, Wd("120"), 960, 260, "120 MM", "CENTAURO II", 220)
    bandeira(d, 960, 360, None, 90, 60, int(255 * ramp(t, Wd("o brasil"))), br=True)

@larga
def d5(im, d, t, Wd):
    tg = Wd("veiculo inteiro")
    for i, (cx, torre) in enumerate(((380, True), (900, False))):
        cy = 380
        ang = math.radians(-90 * ramp(t, tg, 1.2))
        if torre:
            d.rounded_rectangle(P((cx - 100, cy - 50), (cx + 100, cy + 50)), 10 * S, fill=A(OD, 255))
            d.ellipse(P((cx - 36, cy - 36), (cx + 36, cy + 36)), fill=A(_sh(OD), 255))
            d.line(P((cx, cy), (cx + 130 * math.cos(ang), cy + 130 * math.sin(ang))), fill=A(ESC, 255), width=8 * S)
            label(d, cx, 520, "COM TORRE: SÓ A TORRE GIRA", 1, 15, WHITE)
        else:
            c_, s_ = math.cos(ang), math.sin(ang)
            pts = [(-100, -50), (100, -50), (100, 50), (-100, 50)]
            d.polygon(P(*[(cx + px * c_ - py * s_, cy + px * s_ + py * c_) for px, py in pts]), fill=A(AMAR, 255))
            d.line(P((cx + 60 * c_, cy + 60 * s_), (cx + 190 * c_, cy + 190 * s_)), fill=A(ESC, 255), width=8 * S)
            label(d, cx, 560, "SEM TORRE: O VEÍCULO INTEIRO GIRA", ramp(t, tg), 15, GOLD)
    label(d, 640, 200, "VISTA DE CIMA · INIMIGO DO LADO", ramp(t, 0.2), 16, GREY)
    tag(d, t, Wd("emboscada"), 640, 640, "TRABALHAVA DE EMBOSCADA", RED)

def _sh(c, k=0.8): return tuple(int(v * k) for v in c)

@larga
def d6(im, d, t, Wd):
    tv = Wd("visto primeiro")
    blindado(d, 320, CHAO, 0.9, "hetzer", dano=ramp(t, tv + 0.8, 0.3))
    r = blindado(d, 1000, CHAO, 0.8, "leopard", vira=-1)
    tiro_canhao(d, t, tv + 0.4, r["boca"], vira=-1, chao=CHAO); projetil(d, t, tv + 0.4, r["boca"][0], r["boca"][1], 360, 580, 0.35)
    tag(d, t, Wd("fina"), 640, 150, "BLINDAGEM FINA", STEEL2)
    bigtext(d, t, Wd("escondido atira"), 640, 280, "ESCONDIDO, ATIRA PRIMEIRO", 42)

# =============== 05 RECONHECIMENTO ===============
@larga
def e1(im, d, t, Wd):
    td = Wd("descobrir")
    x = mover(t, 0, 3.0, -200, 640)
    blindado(d, x, CHAO, 0.8, "cascavel", anda=1.4 if t < 3 else 0)
    for i in range(3): blindado(d, mover(t, 0, 3.0, -700 - i * 300, -60 - i * 300), CHAO, 0.6, "leopard", anda=1.0 if t < 3 else 0)
    if t > td:
        d.polygon(P((x + 90, CHAO - 90), (1280, CHAO - 260), (1280, CHAO - 20)), fill=(236, 196, 96, int(50 * ramp(t, td))))
        for ex in (1050, 1180):
            p = pop(ramp(t, td + 0.6, 0.4)); tanque(d, ex, CHAO, 0.45, vira=-1, a=int(255 * min(1, p)))
            label(d, ex, CHAO - 120, "!", p, 30, RED)
    tag(d, t, 0.3, 640, 150, "ALGUÉM PRECISA IR NA FRENTE", (30, 60, 130))

@larga
def e2(im, d, t, Wd):
    x = (t * 300) % 1700 - 200
    blindado(d, x, CHAO, 1.0, "cascavel", anda=2.0); poeira(d, x - 120, CHAO, 1.0)
    for i in range(6):
        yy = 420 + i * 30; xx = (x - 200 - i * 40); d.line(P((xx - 120, yy), (xx, yy)), fill=(255, 255, 255, 90), width=2 * S)
    tag(d, t, Wd("recor"), 640, 150, "“RECON”: RECONHECIMENTO", (30, 60, 130))
    label(d, 640, 210, "RÁPIDO E SEM SER VISTO", ramp(t, Wd("rapido")), 18, GOLD)

@larga
def e3(im, d, t, Wd):
    t4 = Wd("quatro"); tj = Wd("jeeps"); th = Wd("hoje lembram")
    cartao(d, 360, 380, 420, 300, ramp(t, tj)); cartao(d, 920, 380, 420, 300, ramp(t, th))
    if t > tj: jipe(d, 360, 440, 1.3, anda=0.5); label(d, 360, 500, "OS PRIMEIROS: QUASE JIPES", ramp(t, tj), 15, GOLD)
    if t > th: blindado(d, 920, 450, 0.9, "cascavel"); label(d, 920, 500, "HOJE: PEQUENOS TANQUES SOBRE RODAS", ramp(t, th), 14, GOLD)
    tag(d, t, t4, 640, 150, "LEVE · 4 OU 6 RODAS", (30, 60, 130))

def e4(im, d, t, Wd):
    r = blindado(d, 600, 460, 1.6, "cascavel", elev=3 * math.sin(NOW[0]))
    callout(d, t, Wd("canhao e menor"), r["boca"][0] - 60, r["boca"][1], 1000, 200, "CANHÃO MENOR")
    ts = Wd("sensores")
    if t > ts:
        glow(d, 650, 300, 30, int(200 * ramp(t, ts)), (120, 200, 255)); d.ellipse(P((640, 290), (660, 310)), fill=(120, 200, 255, 255))
    callout(d, t, ts, 650, 300, 380, 180, "SENSORES E ÓTICA")
    tr = Wd("radios")
    if t > tr: ondas_radio(d, 450, 200, ramp(t, tr))
    label(d, 450, 120, "RÁDIOS", ramp(t, tr), 18, GOLD)

@larga
def e5(im, d, t, Wd):
    tg = Wd("guaikuru")
    x = mover(t, 0, 2.0, -200, 380)
    blindado(d, x, CHAO, 1.0, "cascavel", anda=1.2 if t < 2 else 0)
    bandeira(d, 380, 200, None, 90, 60, int(255 * ramp(t, 0.3)), br=True)
    tag(d, t, Wd("produzido aqui"), 380, 290, "CASCAVEL · FEITO NO BRASIL", (40, 120, 70))
    label(d, 380, 340, "SUCESSO NO EXTERIOR", ramp(t, Wd("exterior")), 16, GOLD)
    if t > tg:
        x2 = mover(t, tg, 2.0, 1500, 960)
        blindado(d, x2, CHAO, 0.75, "mrap", vira=-1, cor=(92, 104, 70), anda=1.2 if t < tg + 2 else 0)
        tag(d, t, tg + 0.3, 960, 300, "GUAICURUS", (30, 60, 130))
        label(d, 960, 350, "MISSÕES PERIGOSAS", ramp(t, Wd("perigosas")), 16, GOLD)

@larga
def e6(im, d, t, Wd):
    to = Wd("olhos")
    blindado(d, 300, CHAO, 0.8, "cascavel")
    if t > to:
        d.ellipse(P((250, 200), (350, 260)), outline=A(WHITE, 255), width=4 * S); d.ellipse(P((285, 215), (315, 245)), fill=A(WHITE, 255))
        ondas_radio(d, 300, 430, 1.0)
    label(d, 300, 170, "OLHOS E OUVIDOS DO COMANDO", ramp(t, to), 16, GOLD)
    te = Wd("emboscadas")
    for ex in (900, 1040):
        tanque(d, ex, CHAO, 0.45, vira=-1, a=int(255 * ramp(t, te)))
    arbusto(d, 960, CHAO - 20, 1.4, int(255 * (1 - 0.6 * ramp(t, te))))
    if t > te + 0.6:
        pts = [(420, 560), (640, 560), (760, 420), (1250, 420)]
        d.line(P(*pts[:2 + int(2 * ramp(t, te + 0.6, 1.0))]), fill=A(GOLD, 255), width=4 * S)
        label(d, 900, 390, "A COLUNA DESVIA", ramp(t, te + 1.2), 15, GOLD)
    tag(d, t, Wd("mais importante"), 640, 140, "MAIS IMPORTANTE QUE O ATAQUE", RED)

@larga
def e7(im, d, t, Wd):
    tf = Wd("so foge")
    vira = 1 if t < tf else -1
    x = 520 if t < tf else mover(t, tf, 2.5, 520, -300, lambda u: u * u)
    blindado(d, x, CHAO, 0.9, "cascavel", vira=vira, anda=1.6 if t > tf else 0)
    if t > tf: poeira(d, x + 120, CHAO, 0.9, vira=-1)
    r = blindado(d, 1080, CHAO, 0.8, "leopard", vira=-1)
    tiro_canhao(d, t, tf + 0.6, r["boca"], vira=-1, chao=CHAO)
    if t > tf + 1.0: explosao_chao(d, t, tf + 1.0, 600, CHAO, 50)
    tag(d, t, Wd("blindagem e leve"), 640, 150, "BLINDAGEM LEVE", STEEL2)
    label(d, 640, 210, "NÃO LUTA COM TANQUES: FOGE DELES", ramp(t, Wd("nao luta")), 18, GOLD)

@larga
def e8(im, d, t, Wd):
    x = mover(t, 0, 5.0, -200, 900, lambda u: u)
    blindado(d, x, CHAO, 1.0, "cascavel", anda=1.4); poeira(d, x - 120, CHAO, 1.0)
    ondas_radio(d, x - 70, CHAO - 190, ramp(t, Wd("radio")))
    for i, (w, txt) in enumerate((("rapido", "RÁPIDO"), ("silencioso", "SILENCIOSO"), ("radio", "RÁDIO"), ("se defender", "CANHÃO PARA SE DEFENDER"))):
        tag(d, t, Wd(w), 220 + i * 280, 150, txt, (30, 60, 130))

def e9(im, d, t, Wd):
    r = blindado(d, 640, 420, 1.7, "cascavel")
    numcard(d, t, Wd("1970"), 300, 140, "ANOS 1970", "ENGESA", 240)
    callout(d, t, Wd("90"), r["boca"][0] - 60, r["boca"][1], 1000, 200, "CANHÃO DE 90 MM")
    callout(d, t, Wd("seis rodas"), 640, 430, 380, 560, "SEIS RODAS")
    tv = Wd("varios paises")
    cores = [(0, 120, 70), (200, 40, 40), (30, 60, 150), (230, 200, 40), (240, 240, 240), (40, 40, 40)]
    for i in range(12):
        p = pop(ramp(t, tv + i * 0.08, 0.3))
        if p > 0:
            x = 760 + (i % 6) * 70; y = 560 + (i // 6) * 50
            d.rectangle(P((x - 26 * p, y - 16 * p), (x + 26 * p, y + 16 * p)), fill=A(cores[i % 6], 255)); d.rectangle(P((x - 26 * p, y - 4 * p), (x + 26 * p, y + 4 * p)), fill=A(cores[(i + 2) % 6], 255))
    tag(d, t, Wd("maiores sucessos"), 640, 660, "SUCESSO DA INDÚSTRIA BRASILEIRA", (40, 120, 70))

@larga
def e10(im, d, t, Wd):
    for i in range(4):
        x = mover(t, i * 0.4, 4.0, -200 - i * 220, 1000 - i * 220, lambda u: u)
        blindado(d, x, CHAO, 0.6, "cascavel", cor=(176, 160, 116), anda=1.4)
        poeira(d, x - 80, CHAO, 0.6)
    numcard(d, t, Wd("1980"), 360, 160, "ANOS 1980", "GUERRA IRÃ-IRAQUE", 280)
    tag(d, t, Wd("centenas"), 860, 160, "O IRAQUE COMPROU CENTENAS", RED)
    label(d, 640, 260, "BLINDADOS BRASILEIROS NA GUERRA DE VERDADE", ramp(t, Wd("guerra de verdade")), 16, GOLD)

@larga
def e11(im, d, t, Wd):
    ts = Wd("substituido")
    x1 = 440 if t < ts else mover(t, ts, 2.5, 440, -300, lambda u: u * u)
    blindado(d, x1, CHAO, 0.9, "cascavel", vira=1 if t < ts else -1, anda=1.2 if t > ts else 0)
    if t > ts:
        x2 = mover(t, ts + 0.6, 2.5, 1500, 720)
        blindado(d, x2, CHAO, 1.0, "centauro", vira=-1, anda=1.2 if t < ts + 3.1 else 0)
    tag(d, t, 0.3, 640, 150, "DÉCADAS NO EXÉRCITO BRASILEIRO", (40, 120, 70))
    label(d, 640, 210, "SUBSTITUÍDO PELO CENTAURO II", ramp(t, ts), 18, GOLD)

@larga
def e12(im, d, t, Wd):
    for i, (w, txt) in enumerate((("ver", "VER"), ("avisar", "AVISAR"), ("sair", "SAIR"))):
        p = pop(ramp(t, Wd(w), 0.4)); cx = 300 + i * 340
        if p <= 0: continue
        cartao(d, cx, 360, 260, 200, p); label(d, cx, 380, txt, p, 34, GOLD)
    tag(d, t, Wd("nao foi feito"), 640, 150, "NÃO FOI FEITO PARA BRIGAR", STEEL2)
    bigtext(d, t, Wd("ver sem ser visto"), 640, 600, "VER SEM SER VISTO", 46)

# =============== 06 TRANSPORTE BLINDADO DE TROPAS ===============
@larga
def f1(im, d, t, Wd):
    ta = Wd("se abre"); tc = Wd("tiros de fuzil")
    x = mover(t, 0, 2.6, 1500, 700)
    r = blindado(d, x, CHAO, 1.1, "m113", vira=-1, anda=1.0 if t < 2.6 else 0, porta=ramp(t, ta, 0.8))
    for i in range(3): ricochete(d, t, tc + i * 0.5, x - 60 + i * 50, CHAO - 80, 2, 0.15)
    tag(d, t, tc, 640, 150, "PROTEGE DE TIRO DE FUZIL E ESTILHAÇOS", (30, 60, 130))
    td = Wd("tropa desce")
    for i in range(5):
        a_ = sold(r["porta"][0], CHAO, 0.6, "ia2")
        a_.acao(0, "idle").acao(td + i * 0.35, "run", ate=r["porta"][0] + 200 + i * 70, vel=230)
        if t > td + i * 0.35: a_.desenhar(d, t)
    tag(d, t, 0.2, 640, 90, "O TÁXI DA BATALHA", GOLD, ESC)

def f2(im, d, t, Wd):
    r = blindado(d, 640, 400, 1.6, "m113", porta=0.5 + 0.5 * math.sin(NOW[0] * 0.8))
    numcard(d, t, Wd("1960"), 260, 150, "1960", "M113 · EUA", 230)
    numcard(d, t, Wd("80 mil"), 1020, 150, "80.000+", "PRODUZIDOS", 240)
    tp = Wd("dezenas")
    for i in range(24):
        p = pop(ramp(t, tp + i * 0.05, 0.3))
        if p > 0: blindado(d, 120 + (i % 12) * 95, 560 + (i // 12) * 70, 0.18 * p, "m113")
    label(d, 640, 690, "DEZENAS DE PAÍSES", ramp(t, tp), 15, GOLD)

@larga
def f3(im, d, t, Wd):
    for i, (cor, txt, tt) in enumerate((((96, 104, 72), "EXÉRCITO", Wd("exercito brasileiro")), ((70, 84, 100), "FUZILEIROS NAVAIS", Wd("fuzileiros")))):
        x = mover(t, tt, 2.5, -250, 360 + i * 520)
        blindado(d, x, CHAO, 0.85, "m113", cor=cor, anda=1.0 if t < tt + 2.5 else 0)
        label(d, x, CHAO - 170, txt, ramp(t, tt + 1.5), 16, GOLD)
    bandeira(d, 640, 180, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)

@larga
def f4(im, d, t, Wd):
    tn = Wd("nadando")
    rio(d, 380, 980, CHAO + 4, 160)
    x = mover(t, 0.3, max(1.0, tn + 4.5), 140, 1160, lambda u: u)
    yb = CHAO + (40 if 430 < x < 930 else 0) * 1.0
    if 380 < x < 440 or 920 < x < 980: yb = CHAO + 20
    r = blindado(d, x, yb + 2 * math.sin(NOW[0] * 3), 0.8, "m113", anda=1.0)
    if 400 < x < 960:
        for i in range(3):
            u = ((NOW[0] * 1.2 + i / 3) % 1); d.arc(P((x - 90 - 80 * u, CHAO - 6), (x - 50 - 20 * u, CHAO + 14)), 180, 360, fill=(220, 235, 250, int(200 * (1 - u))), width=2 * S)
        starburst(d, x - 90, CHAO + 10, 18, 150, (220, 235, 250), 6)
    tag(d, t, Wd("flutua"), 640, 150, "O M113 FLUTUA", (30, 60, 130))
    label(d, 640, 210, "EMPURRADO PELAS PRÓPRIAS ESTEIRAS", ramp(t, Wd("esteiras")), 17, GOLD)

@larga
def f5(im, d, t, Wd):
    tm = Wd("metralhadora"); tc = Wd("tiro de canhao")
    r = blindado(d, 380, CHAO, 0.9, "m113", dano=ramp(t, tc + 0.9, 0.4))
    if tm < t < tc: tracer(d, t, tm, r["boca"][0] + 10, r["boca"][1], n=8, cad=0.1, ang=-3, alcance=600)
    r2 = blindado(d, 1080, CHAO, 0.8, "leopard", vira=-1)
    tiro_canhao(d, t, tc + 0.5, r2["boca"], vira=-1, chao=CHAO); projetil(d, t, tc + 0.5, r2["boca"][0], r2["boca"][1], 420, 500, 0.35)
    tag(d, t, tm, 640, 150, "SÓ UMA METRALHADORA", STEEL2)
    label(d, 640, 210, "NÃO SEGURA TIRO DE CANHÃO", ramp(t, tc), 18, GOLD)

def f6(im, d, t, Wd):
    tq = Wd("qual blindado")
    for i, (m, w, nome) in enumerate((("cascavel", "cascavel", "CASCAVEL"), ("guarani", "guarani", "GUARANI"), ("leopard", "leopardo", "LEOPARD"))):
        p = pop(ramp(t, Wd(w), 0.4)); cx = 260 + i * 380
        if p <= 0: continue
        cartao(d, cx, 380, 330, 250, p)
        blindado(d, cx, 420, 0.75 * min(1, p), m, anda=0.3)
        label(d, cx, 470, nome, p, 22, GOLD)
    label(d, 640, 150, "QUAL VOCÊ QUER VER NUM VÍDEO SÓ DELE?", ramp(t, tq), 24, WHITE)
    tag(d, t, Wd("comentarios"), 640, 590, "ESCREVE NOS COMENTÁRIOS", RED)
    bigtext(d, t, Wd("leva mas nao briga"), 640, 640, "LEVA, MAS NÃO BRIGA", 40)

# =============== 07 VEÍCULO DE COMBATE DE INFANTARIA ===============
@larga
def g1(im, d, t, Wd):
    ta = Wd("tirando"); tm = Wd("misseis")
    x = mover(t, 0, 2.5, -250, 380)
    r = blindado(d, x, CHAO, 0.9, "bradley", anda=1.0 if t < 2.5 else 0, tow=ramp(t, tm - 0.5, 0.6))
    tracer(d, t, ta, r["boca"][0], r["boca"][1], n=10, cad=0.12, ang=1, alcance=700)
    tanque(d, 1100, CHAO, 0.6, vira=-1, cor=(80, 96, 64), dano=ramp(t, tm + 1.4, 0.3))
    if t > tm: persegue(d, t, tm, 1.4, r["tow"], (1090, CHAO - 50), s=0.5, expl=60)
    tag(d, t, Wd("leva soldados"), 640, 150, "TAMBÉM LEVA SOLDADOS", (30, 60, 130))
    label(d, 640, 210, "CANHÃO AUTOMÁTICO + MÍSSEIS ANTITANQUE", ramp(t, Wd("canhao automatico")), 18, GOLD)

@larga
def g2(im, d, t, Wd):
    for i in range(3):
        x = mover(t, 0.2 + i * 0.5, 6.0, -250 - i * 300, 1300 - i * 300, lambda u: u)
        r = blindado(d, x, CHAO, 0.7, "bmp1", anda=1.0)
        d.line(P((x - 70, CHAO - 90), (x - 70, CHAO - 150)), fill=(60, 60, 60, 255), width=2 * S); d.rectangle(P((x - 70, CHAO - 150), (x - 30, CHAO - 126)), fill=(200, 30, 30, 255))
    numcard(d, t, Wd("1967"), 300, 150, "1967", "DESFILE EM MOSCOU", 260)
    ts = Wd("atirar de dentro")
    if t > ts:
        cx, cy = 900, 280; p = ramp(t, ts)
        cartao(d, cx, cy, 420, 200, p)
        blindado(d, cx, cy + 50, 0.9, "bmp1")
        for k in range(3):
            px = cx - 60 + k * 40
            d.ellipse(P((px - 5, cy + 3), (px + 5, cy + 13)), fill=A((20, 20, 20), 255 * p))
            if t > ts + 0.4 + k * 0.2 and int(NOW[0] * 8 + k) % 2 == 0: starburst(d, px, cy + 8, 14, 230, (255, 220, 140), 6)
        label(d, cx, cy - 75, "ABERTURAS PARA ATIRAR", ramp(t, Wd("aberturas")), 15, GOLD)
    tag(d, t, Wd("assustou"), 300, 260, "ASSUSTOU O OCIDENTE", RED)

@larga
def g3(im, d, t, Wd):
    t25 = Wd("25"); tt = Wd("taw")
    x = mover(t, 0, 2.0, -250, 360)
    r = blindado(d, x, CHAO, 1.0, "bradley", anda=1.0 if t < 2 else 0, tow=ramp(t, tt - 0.3, 0.6), elev=3)
    if t25 < t < tt: tracer(d, t, t25, r["boca"][0], r["boca"][1], n=10, cad=0.14, ang=2, alcance=650)
    tanque(d, 1120, CHAO, 0.6, vira=-1, cor=(80, 96, 64), dano=ramp(t, tt + 1.6, 0.3))
    if t > tt + 0.3: persegue(d, t, tt + 0.3, 1.3, r["tow"], (1110, CHAO - 50), s=0.55, expl=60)
    numcard(d, t, Wd("1981"), 300, 150, "1981", "BRADLEY · EUA", 230)
    tag(d, t, t25, 760, 130, "CANHÃO DE 25 MM", (30, 60, 130))
    tag(d, t, tt, 760, 190, "MÍSSEIS TOW", RED)

@larga
def g4(im, d, t, Wd):
    tp = Wd("portas traseiras"); tc = Wd("combustivel"); ti = Wd("incendio")
    r = blindado(d, 740, CHAO, 1.3, "bmp1", porta=ramp(t, tp, 0.8) * (1 - ramp(t, tc + 0.4, 0.5)))
    for i in range(3):
        a_ = sold(r["porta"][0], CHAO, 0.6, "ak47", vira=-1)
        a_.acao(0, "idle").acao(tp + 0.6 + i * 0.3, "run", ate=r["porta"][0] - 200 - i * 70, vel=220)
        if t > tp + 0.6 + i * 0.3: a_.desenhar(d, t)
    if t > tc:
        p = ramp(t, tc)
        d.rectangle(P((560, CHAO - 104), (600, CHAO - 60)), fill=A((200, 60, 40), 180 * p * (0.7 + 0.3 * math.sin(NOW[0] * 8))))
    callout(d, t, tc, 575, CHAO - 80, 460, 260, "A PORTA É TANQUE DE COMBUSTÍVEL")
    if t > ti - 0.4:
        projetil(d, t, ti - 0.4, 0, CHAO - 120, 570, CHAO - 85, 0.35)
        if t > ti: fireball(d, 580, CHAO - 90, 40 + 30 * ramp(t, ti, 0.6) + 6 * math.sin(NOW[0] * 20), 255); smoke(d, 590, CHAO - 180 - (NOW[0] * 30 % 40), 50, 160)

@larga
def g5(im, d, t, Wd):
    ta = Wd("mais blindado"); tn = Wd("nao aguenta")
    cartao(d, 340, 330, 400, 260, ramp(t, ta)); cartao(d, 940, 330, 400, 260, ramp(t, ta + 0.3))
    blindado(d, 340, 370, 0.7, "m113", a=int(255 * ramp(t, ta)))
    blindado(d, 940, 370, 0.7, "bradley", a=int(255 * ramp(t, ta + 0.3)))
    medidor(d, 240, 420, 200, 0.35, "", STEEL2, int(255 * ramp(t, ta))); medidor(d, 840, 420, 200, 0.6, "", GOLD, int(255 * ramp(t, ta + 0.3)))
    label(d, 340, 220, "TRANSPORTE", ramp(t, ta), 16, WHITE); label(d, 940, 220, "COMBATE DE INFANTARIA", ramp(t, ta), 16, WHITE)
    if t > tn: xmark(d, t, tn, 1060, 300, 26); label(d, 940, 470, "NÃO AGUENTA UM TANQUE", ramp(t, tn), 15, RED)
    for i, (w, txt) in enumerate((("apertado", "APERTADO"), ("pesado", "PESADO"), ("caro", "CARO"))):
        tag(d, t, Wd(w), 330 + i * 310, 560, txt, STEEL2)
    bigtext(d, t, Wd("leva e briga"), 640, 650, "LEVA E BRIGA", 40)

# =============== 08 BLINDADO SOBRE RODAS ===============
@larga
def h1(im, d, t, Wd):
    te = Wd("esteira anda"); tr = Wd("rodas sao")
    d.rectangle(P((0, CHAO + 40), (1280, CHAO + 120)), fill=(60, 62, 66, 255))
    for i in range(10): d.rectangle(P(((i * 160 - NOW[0] * 300) % 1400 - 100, CHAO + 76), ((i * 160 - NOW[0] * 300) % 1400 - 40, CHAO + 82)), fill=(230, 220, 160, 255))
    xt = mover(t, te, 9.0, 100, 500, lambda u: u)
    blindado(d, xt, CHAO + 20, 0.7, "leopard", anda=0.6)
    if tr < t:
        xr = mover(t, tr, 3.0, -200, 1100, lambda u: u)
        blindado(d, xr, CHAO + 100, 0.75, "guarani", anda=2.0); poeira(d, xr - 100, CHAO + 100, 0.7)
    for i, (w, txt, c) in enumerate((("qualquer terreno", "QUALQUER TERRENO", (40, 120, 70)), ("lenta", "LENTA", STEEL2), ("cara", "CARA", STEEL2), ("quebra muito", "QUEBRA MUITO", STEEL2))):
        tag(d, t, Wd(w), 200 + i * 260, 130, txt, c)
    for i, (w, txt) in enumerate((("asfalto", "RÁPIDA NO ASFALTO"), ("mais baratas", "MAIS BARATA"), ("manutencao", "MENOS MANUTENÇÃO"))):
        tag(d, t, Wd(w), 260 + i * 380, 220, txt, (40, 120, 70))
    label(d, 120, 290, "ESTEIRA", ramp(t, te), 16, WHITE, "l"); label(d, 120, 330, "RODAS", ramp(t, tr), 16, GOLD, "l")

@larga
def h2(im, d, t, Wd):
    ts = Wd("substituindo")
    x = mover(t, 0.2, 2.8, -260, 640)
    r = blindado(d, x, CHAO, 1.1, "guarani", anda=1.4 if t < 3.0 else 0)
    if t > ts:
        xo = mover(t, ts, 3.0, 1040, 1500, lambda u: u * u)
        blindado(d, xo, CHAO, 0.7, "cascavel", cor=(110, 110, 90), anda=1.0)
    bandeira(d, 300, 170, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    tag(d, t, Wd("seis rodas"), 640, 130, "GUARANI · 6 RODAS", (30, 60, 130))
    tag(d, t, Wd("minas gerais"), 640, 190, "FEITO EM MINAS GERAIS", (40, 120, 70))
    label(d, 1000, 300, "SUBSTITUINDO OS ANTIGOS", ramp(t, ts), 16, GOLD)

@larga
def h3(im, d, t, Wd):
    for i in range(5):
        x = (NOW[0] * 260 + i * 330) % 1900 - 300
        blindado(d, x, CHAO + (i % 2) * 40, 0.55, "stryker", anda=2.0); poeira(d, x - 90, CHAO + (i % 2) * 40, 0.55)
    tag(d, t, Wd("striker"), 640, 150, "STRYKER · EUA · 8 RODAS", (30, 60, 130))
    label(d, 640, 210, "BRIGADAS INTEIRAS RÁPIDO PELAS ESTRADAS", ramp(t, Wd("brigadas")), 18, GOLD)

def h4(im, d, t, Wd):
    te = Wd("enche"); tv = Wd("esvazia"); tf = Wd("pneu furado")
    k = ramp(t, te, 1.0) - ramp(t, tv, 1.0)      # 1 = cheio, 0/-1 = vazio
    ach = 1.0 - 0.32 * (1 - max(0, k)) if t > te else 0.85
    cx, cy, R = 640, 400, 140
    chao = cy + R * ach
    d.rectangle(P((0, chao), (1280, 720)), fill=(60, 62, 66, 255) if k > 0 or t < tv else (196, 170, 120, 255))
    d.ellipse(P((cx - R * (2 - ach), chao - 2 * R * ach), (cx + R * (2 - ach), chao)), fill=(30, 30, 32, 255))
    rr = R * 0.55 * ach
    d.ellipse(P((cx - rr, chao - R * ach - rr), (cx + rr, chao - R * ach + rr)), fill=(120, 124, 128, 255))
    an = NOW[0] * 3
    for i in range(5):
        a_ = an + i * 1.256; d.ellipse(P((cx + rr * 0.6 * math.cos(a_) - 8, chao - R * ach + rr * 0.6 * math.sin(a_) - 8), (cx + rr * 0.6 * math.cos(a_) + 8, chao - R * ach + rr * 0.6 * math.sin(a_) + 8)), fill=(70, 70, 74, 255))
    # manômetro
    gx, gy = 1040, 220; pr = 0.85 if t < tv else 0.35
    if t > te:
        d.ellipse(P((gx - 70, gy - 70), (gx + 70, gy + 70)), fill=(235, 238, 242, 255), outline=(30, 30, 30, 255), width=4 * S)
        ag = math.radians(220 - 260 * pr * (ach - 0.6) / 0.4 if True else 0)
        d.line(P((gx, gy), (gx + 55 * math.cos(ag), gy - 55 * math.sin(ag))), fill=(200, 40, 40, 255), width=4 * S)
        label(d, gx, gy + 100, "PRESSÃO DO PNEU", 1, 14, WHITE)
    label(d, 640, 110, "ENCHE PARA O ASFALTO" if t < tv else "ESVAZIA PARA AREIA E LAMA", ramp(t, te), 22, GOLD)
    tag(d, t, Wd("sem sair"), 300, 200, "SEM SAIR DO VEÍCULO", (30, 60, 130))
    if t > tf:
        d.polygon(P((cx + 20, chao - 6), (cx + 40, chao - 40), (cx + 50, chao - 6)), fill=(180, 180, 190, 255))
        tag(d, t, Wd("continua rodando"), 640, 660, "PNEU FURADO? CONTINUA RODANDO", (40, 120, 70))

@larga
def h5(im, d, t, Wd):
    tl = Wd("lama funda"); tp = Wd("o peso")
    d.rectangle(P((0, CHAO - 10), (1280, 720)), fill=(92, 70, 46, 255))
    for i in range(12): d.ellipse(P((i * 110, CHAO - 20 + (i % 3) * 8), (i * 110 + 90, CHAO + 6 + (i % 3) * 8)), fill=(110, 84, 56, 255))
    r = blindado(d, 330, CHAO + 30, 0.9, "guarani", anda=4.0)
    for i in range(3):
        u = ((NOW[0] * 2 + i / 3) % 1); d.ellipse(P((250 - 60 * u - 8, CHAO - 30 * u - 8), (250 - 60 * u + 8, CHAO - 30 * u + 8)), fill=(80, 60, 40, int(255 * (1 - u))))
    if t > tl:
        x = mover(t, tl, 6.0, 700, 1150, lambda u: u)
        blindado(d, x, CHAO, 0.8, "leopard", anda=0.8)
    label(d, 330, 420, "ATOLADO", ramp(t, tl), 18, RED)
    tag(d, t, tl, 900, 150, "NA LAMA FUNDA, A ESTEIRA GANHA", (40, 120, 70))
    tag(d, t, tp, 640, 230, "RODAS AGUENTAM MENOS PESO = MENOS BLINDAGEM", STEEL2)
    bigtext(d, t, Wd("corre na estrada"), 640, 320, "CORRE NA ESTRADA, SOFRE NA LAMA", 38)

# =============== 09 ANTIAÉREO AUTOPROPULSADO ===============
@larga
def i1(im, d, t, Wd):
    ta = Wd("avioes"); th = Wd("helicopteros"); td = Wd("drones")
    for i in range(3):
        blindado(d, 160 + i * 260, CHAO, 0.6, "leopard", anda=0.8)
    r = blindado(d, 900, CHAO, 0.7, "gepard", anda=0.8, elev=40 if t > ta else 0)
    if t > ta:
        fx, fy, _ = voo(t, ta, 1.6, (1400, 120), (700, 60))
        if t < ta + 1.6: caca(d, fx, fy, 0.5, "su25" if False else "f15", vira=-1)
        tracer(d, t, ta + 0.3, r["boca"][0], r["boca"][1], n=8, cad=0.1, ang=40, alcance=500)
    if t > th:
        hx = mover(t, th, 1.2, 1400, 1100)
        helicoptero(d, hx, 200, 0.6, vira=-1, a=int(255 * (1 - ramp(t, th + 1.6, 0.2))))
        tracer(d, t, th + 0.6, r["boca"][0], r["boca"][1], n=8, cad=0.1, ang=55, alcance=500)
        explosao(d, t, th + 1.6, hx, 200, 60)
    if t > td:
        dx = mover(t, td, 1.0, 1300, 1050)
        if t < td + 1.6: drone_fpv(d, dx, 300, 1.2)
        explosao(d, t, td + 1.6, dx, 300, 35)
    tag(d, t, 0.3, 640, 110, "O GUARDA-COSTAS DOS TANQUES", (30, 60, 130))

@larga
def i2(im, d, t, Wd):
    tc = Wd("quatro canhoes"); tr = Wd("radar")
    r = blindado(d, 600, 440, 1.5, "shilka", elev=30, giro=2.0)
    if t > tc:
        for k in range(4): tracer(d, t, tc + k * 0.05, r["boca"][0], r["boca"][1] - k * 6, n=6, cad=0.09, ang=30, alcance=600)
    numcard(d, t, Wd("1965"), 260, 150, "1965", "SHILKA · URSS", 230)
    tag(d, t, tc, 980, 140, "4 CANHÕES AUTOMÁTICOS", RED)
    callout(d, t, tr, r["radar"][0], r["radar"][1], 980, 230, "RADAR NO MESMO VEÍCULO")

@larga
def i3(im, d, t, Wd):
    tp = Wd("procurar"); ts = Wd("seguir")
    r = blindado(d, 560, 470, 1.4, "gepard", elev=30 * ramp(t, ts, 1.0), giro=3.0)
    callout(d, t, Wd("35"), r["boca"][0], r["boca"][1], 1000, 470, "2 CANHÕES DE 35 MM")
    callout(d, t, tp, r["radar"][0], r["radar"][1], 260, 180, "RADAR DE BUSCA: PROCURA")
    fx, fy = 1100 - 80 * ((t - ts) % 4 if t > ts else 0), 160
    if t > tp:
        for i in range(3):
            rr = 30 + ((NOW[0] * 120 + i * 50) % 150); d.arc(P((r["radar"][0] - rr, r["radar"][1] - rr), (r["radar"][0] + rr, r["radar"][1] + rr)), 280, 350, fill=(236, 196, 96, int(200 * (1 - rr / 180))), width=3 * S)
    if t > ts:
        d.line(P((r["topo"][0] + 60, r["topo"][1] + 20), (fx, fy)), fill=A(RED, 200 * ramp(t, ts)), width=2 * S)
        d.ellipse(P((fx - 26, fy - 26), (fx + 26, fy + 26)), outline=A(RED, 255), width=3 * S)
        caca(d, fx, fy, 0.4, "f15", vira=-1)
        label(d, 1000, 260, "RADAR DE TIRO: SEGUE O ALVO", ramp(t, ts), 15, GOLD)

def _estadio(d, cx, cy, a=255):
    d.chord(P((cx - 260, cy - 120), (cx + 260, cy + 120)), 180, 360, fill=A((200, 204, 210), a))
    d.rectangle(P((cx - 260, cy), (cx + 260, cy + 40)), fill=A((170, 174, 180), a))
    for i in range(7): d.line(P((cx - 220 + i * 73, cy - 80 + abs(i - 3) * 14), (cx - 220 + i * 73, cy + 30)), fill=A((130, 134, 140), a), width=2 * S)

@larga
def i4(im, d, t, Wd):
    _estadio(d, 860, CHAO - 50, int(255 * ramp(t, Wd("copa"))))
    r = blindado(d, 340, CHAO, 0.9, "gepard", giro=2.5, elev=25)
    bandeira(d, 340, 170, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    numcard(d, t, Wd("2014"), 760, 150, "2014", "COPA DO MUNDO", 220)
    numcard(d, t, Wd("2016"), 1040, 150, "2016", "OLIMPÍADAS", 220)

@larga
def i5(im, d, t, Wd):
    tu = Wd("ucrania"); tb = Wd("contra um drone")
    k = ramp(t, tu, 0.8)
    r = blindado(d, 330, CHAO, 0.9, "gepard", elev=40 * k, giro=2.5, a=int(140 + 115 * k))
    if k < 1: label(d, 330, CHAO - 230, "QUASE APOSENTADO", 1 - k, 18, GREY)
    if t > tu:
        for j in range(3):
            t0 = tu + 0.6 + j * 1.2
            dx = mover(t, t0 - 0.6, 1.2, 1350, 900 - j * 60)
            if t < t0 + 0.6: drone_fpv(d, dx, 180 + j * 60, 1.0)
            tracer(d, t, t0, r["boca"][0], r["boca"][1], n=5, cad=0.08, ang=25, alcance=600)
            explosao(d, t, t0 + 0.6, dx, 180 + j * 60, 30)
    if t > tb:
        bars(d, t, tb, 780, 640, [("PROJÉTIL", 1, GOLD), ("MÍSSIL", 9, RED)], 9, w=90, gap=80, hmax=240)
    tag(d, t, tu, 640, 110, "FAMOSO NA UCRÂNIA", (30, 60, 130))

@larga
def i6(im, d, t, Wd):
    ta = Wd("alcance"); tr = Wd("radar ligado")
    r = blindado(d, 640, CHAO, 0.7, "gepard", giro=3.0)
    if t > ta:
        R = 300 * ramp(t, ta, 0.8)
        d.arc(P((640 - R, CHAO - R), (640 + R, CHAO + R)), 180, 360, fill=A(GOLD, 220), width=3 * S)
        label(d, 640, CHAO - R - 20, "POUCOS QUILÔMETROS", ramp(t, ta), 16, GOLD)
    if t > tr:
        for i in range(4):
            rr = ((NOW[0] * 300 + i * 120) % 560); d.arc(P((640 - rr, CHAO - 150 - rr), (640 + rr, CHAO - 150 + rr)), 300, 360, fill=(255, 120, 120, int(200 * (1 - rr / 560))), width=3 * S)
        if t > tr + 1.0: persegue(d, t, tr + 1.0, 1.6, (1300, 120), (640, CHAO - 80), s=0.5, expl=70)
        tag(d, t, tr, 1000, 220, "O RADAR ENTREGA A POSIÇÃO", RED)
    bigtext(d, t, Wd("barato contra barato"), 640, 110, "BARATO CONTRA BARATO", 42)

# =============== 10 ARTILHARIA AUTOPROPULSADA ===============
def _morro(d, a=255):
    d.polygon(P((700, CHAO), (880, CHAO - 170), (1060, CHAO)), fill=A((54, 72, 60), a))

@larga
def j1(im, d, t, Wd):
    tf = Wd("dispara"); tn = Wd("nem enxerga")
    _morro(d)
    r = blindado(d, 300, CHAO, 0.9, "m109", elev=40 * ramp(t, 0.5, 1.5), recuo=max(0, 1 - (t - tf) * 4) if t > tf else 0)
    tiro_canhao(d, t, tf, r["boca"], ang=40, chao=CHAO, s=0.9)
    trajectory(d, t, tf, r["boca"][0], r["boca"][1], 1240, CHAO - 10, 420, GOLD, 2.0)
    explosao_chao(d, t, tf + 2.0, 1240, CHAO, 50)
    label(d, 1180, CHAO - 210, "?", ramp(t, tn), 40, WHITE)
    tag(d, t, Wd("dezenas"), 640, 130, "DEZENAS DE QUILÔMETROS", (30, 60, 130))
    label(d, 640, 190, "CANHÃO DE ARTILHARIA EM UM BLINDADO", ramp(t, 0.3), 17, GOLD)

@larga
def j2(im, d, t, Wd):
    tb = Wd("exercito brasileiro")
    x = mover(t, 0, 2.5, -250, 400)
    r = blindado(d, x, CHAO, 1.0, "m109", anda=1.0 if t < 2.5 else 0, elev=30 * ramp(t, 2.6, 1.0))
    numcard(d, t, Wd("1960"), 900, 150, "ANOS 1960", "M109 · EUA", 240)
    tag(d, t, Wd("mais usado"), 900, 250, "O MAIS USADO DO MUNDO", RED)
    bandeira(d, 900, 340, None, 90, 60, int(255 * ramp(t, tb)), br=True)
    label(d, 900, 400, "VERSÃO MODERNIZADA", ramp(t, Wd("modernizada")), 16, GOLD)

@larga
def j3(im, d, t, Wd):
    tf = Wd("assim que"); tr = Wd("radar inimigo"); tm = Wd("mudar de lugar")
    x = 360 if t < tm else mover(t, tm, 2.5, 360, -300, lambda u: u * u)
    r = blindado(d, x, CHAO, 0.85, "m109", elev=35 * (1 - ramp(t, tm - 0.6, 0.5)), anda=1.4 if t > tm else 0)
    tiro_canhao(d, t, tf, r["boca"], ang=35, chao=CHAO, s=0.8)
    trajectory(d, t, tf, r["boca"][0], r["boca"][1], 1300, 300, 300, GOLD, 1.4)
    if t > tr:
        radar(d, 1130, CHAO - 40, 0.8, NOW[0], a=255)
        d.line(P((1130, CHAO - 90), (360, CHAO - 120)), fill=A(RED, 160 * ramp(t, tr)), width=2 * S)
        label(d, 1130, CHAO - 170, "RADAR INIMIGO CALCULA", ramp(t, tr), 15, RED)
    tret = tm + 2.4
    if t > tret - 1.2: trajectory(d, t, tret - 1.2, 1100, 300, 360, CHAO - 10, 260, RED, 1.2)
    explosao_chao(d, t, tret, 360, CHAO, 70)
    if t > tret + 0.3: check(d, t, tret + 0.3, 640, 300, 30)
    tag(d, t, 0.2, 640, 130, "O SEGREDO É SAIR RÁPIDO", (40, 120, 70))

@larga
def j4(im, d, t, Wd):
    tv = Wd("varios tiros"); tj = Wd("ao mesmo tempo")
    r = blindado(d, 220, CHAO, 0.85, "pzh2000", elev=0)
    alvo = (1180, CHAO - 10); land = tj + 1.5
    for k in range(5):
        tf = tv + k * 0.55
        dur = land - tf; h = 520 - k * 90
        elev_k = 65 - k * 10
        if tf <= t < tf + 0.2: blindado(d, 220, CHAO, 0.85, "pzh2000", elev=elev_k)
        tiro_canhao(d, t, tf, r["boca"], ang=elev_k, s=0.6)
        if dur > 0: trajectory(d, t, tf, 300, CHAO - 120, alvo[0], alvo[1], h, (255, 200 - k * 30, 100 + k * 30), dur)
    explosao_chao(d, t, land, alvo[0], alvo[1], 110)
    numcard(d, t, Wd("cinco"), 640, 140, "5 TIROS", "CHEGANDO JUNTOS", 240)
    tag(d, t, Wd("alemao"), 640, 240, "PzH 2000 · ALEMANHA", (30, 60, 130))
    label(d, 640, 290, "SEGUNDO O FABRICANTE", ramp(t, Wd("segundo o fabricante")), 14, GREY)

@larga
def j5(im, d, t, Wd):
    tm = Wd("municao e pesada"); tc = Wd("sem caminhoes"); tpara = Wd("ele para")
    r = blindado(d, 420, CHAO, 0.9, "m109", elev=35)
    n = 30
    if t > tm:
        for k in range(6):
            tf = tm + 0.3 + k * 0.5
            if t < tc + 1.0: tiro_canhao(d, t, tf, r["boca"], ang=35, s=0.7)
        n = max(0, 30 - int((t - tm) * 6))
    numcard(d, t, tm, 1000, 150, f"{n}", "PROJÉTEIS", 200)
    tag(d, t, Wd("leve"), 640, 120, "BLINDAGEM LEVE", STEEL2)
    if t > tc:
        x = mover(t, tc, 2.0, 1500, 900)
        caminhao(d, x, CHAO, 0.8, "municao", anda=1.0, vira=-1, a=int(255 * (1 - ramp(t, tpara, 0.4))))
        if t > tpara: xmark(d, t, tpara, 900, CHAO - 100, 30)
    bigtext(d, t, Wd("atira e foge"), 640, 300, "ATIRA E FOGE", 44)

# =============== 11 MRAP ===============
@larga
def k1(im, d, t, Wd):
    x = mover(t, 0, 3.0, -250, 640)
    blindado(d, x, CHAO, 1.0, "mrap", anda=1.2 if t < 3 else 0); poeira(d, x - 120, CHAO, 1.0, k=1 - ramp(t, 3.0))
    tag(d, t, Wd("mrap quer"), 640, 120, "MINE RESISTANT AMBUSH PROTECTED", (30, 60, 130))
    label(d, 640, 180, "RESISTENTE A MINAS E EMBOSCADAS", ramp(t, Wd("resistente")), 20, GOLD)

@larga
def k2(im, d, t, Wd):
    tv = Wd("formato de v"); ta = Wd("fica alto"); tm = Wd("mina explode"); tl = Wd("pros lados")
    r = blindado(d, 360, CHAO, 1.1, "mrap")
    callout(d, t, tv, r["v"][0], r["v"][1] - 10, 200, 260, "CASCO EM V")
    if t > ta:
        d.line(P((520, CHAO), (520, r["v"][1])), fill=A(GOLD, 255), width=3 * S); label(d, 560, CHAO - 20, "ALTO", ramp(t, ta), 15, GOLD, "l")
    blindado(d, 960, CHAO, 0.9, "m113", a=int(255 * ramp(t, tm)), dano=ramp(t, tl + 0.4, 0.3))
    if t > tm - 0.6: mina(d, 360, CHAO + 4, 1.0); mina(d, 960, CHAO + 4, 1.0, a=int(255 * ramp(t, tm)))
    explosao_v(d, t, tl - 0.6, 360, CHAO, 150, v=True)
    explosao_v(d, t, tl - 0.4, 960, CHAO, 130, v=False)
    if t > tl + 0.6: check(d, t, tl + 0.6, 360, 240, 30); xmark(d, t, tl + 0.6, 960, 240, 30)
    label(d, 360, 690, "CASCO EM V: EXPLOSÃO PARA OS LADOS", ramp(t, tl), 15, GOLD)
    label(d, 960, 690, "CASCO RETO: EXPLOSÃO PARA DENTRO", ramp(t, tl + 0.4), 15, RED)

@larga
def k3(im, d, t, Wd):
    te = Wd("cheias de minas")
    d.rectangle(P((0, CHAO), (1280, CHAO + 40)), fill=(150, 120, 80, 255))
    x = mover(t, 0.3, 7.0, -200, 1350, lambda u: u)
    blindado(d, x, CHAO, 0.7, "mrap", cor=(176, 150, 100), anda=1.2)
    if t > te:
        for k, mx in enumerate((300, 650, 1000)):
            tt = te + (mx - mover(te, 0.3, 7.0, -200, 1350, lambda u: u)) / (1550 / 7.0)
            if t < tt: mina(d, mx, CHAO + 4, 0.9)
            explosao_v(d, t, tt, mx, CHAO, 110)
    numcard(d, t, Wd("1970"), 640, 140, "ANOS 1970", "ÁFRICA DO SUL E RODÉSIA", 300)

@larga
def k4(im, d, t, Wd):
    tm = Wd("milhares"); ti = Wd("iraque")
    for i in range(30):
        p = pop(ramp(t, tm + i * 0.05, 0.3))
        if p > 0: blindado(d, 90 + (i % 10) * 122, 330 + (i // 10) * 90, 0.22 * p, "mrap")
    numcard(d, t, Wd("2007"), 360, 140, "2007", "COMPRA ÀS PRESSAS", 240)
    tag(d, t, ti, 860, 120, "IRAQUE E AFEGANISTÃO", RED)
    tb = Wd("beira de estrada")
    if t > tb:
        d.rectangle(P((0, CHAO + 60), (1280, CHAO + 100)), fill=(150, 120, 80, 255))
        explosao_chao(d, t, tb + 0.5, 640, CHAO + 70, 60)
        label(d, 640, 690, "BOMBAS DE BEIRA DE ESTRADA", ramp(t, tb), 16, GOLD)

@larga
def k5(im, d, t, Wd):
    tv = Wd("virar"); tt = Wd("toma"); ts = Wd("cabeca pra baixo")
    d.polygon(P((700, CHAO), (1280, CHAO - 200), (1280, 720), (700, 720)), fill=(66, 84, 56, 255))
    g = lambda x: CHAO - max(0, x - 700) * 200 / 580
    if t < ts:
        k = ramp(t, tt, 1.2)
        x = mover(t, 0, max(0.5, tt), 300, 860) - 120 * k
        sl = min(1, max(0, (x - 700) / 60))
        tilt = -19 * sl * (1 - k) + 180 * k * k
        y = g(x) - 85 * 0.9 * (1 - math.cos(math.radians(tilt)))
        blindado(d, x, y, 0.9, "mrap", ang=tilt, anda=1.0 if t < tt else 0)
        tag(d, t, tv, 640, 120, "O PERIGO É VIRAR", RED)
        label(d, 640, 180, "ALTO E PESADO: TOMBA EM BARRANCOS E CURVAS", ramp(t, tt), 17, GOLD)
    else:
        blindado(d, 520, CHAO - 187, 1.1, "mrap", ang=180)
        a_ = sold(420, CHAO, 0.65, None)
        if t > ts + 0.4: a_.acao(ts + 0.6, "run", ate=160, vel=240).desenhar(d, t)
        tag(d, t, ts, 640, 120, "TREINO: SAIR DE CABEÇA PARA BAIXO", (30, 60, 130))

@larga
def k6(im, d, t, Wd):
    for i in range(8): d.ellipse(P((i * 170 - 40, CHAO - 30 - (i % 3) * 12), (i * 170 + 110, CHAO + 20)), fill=(70, 90, 56, 255))
    x = mover(t, 0, 6.0, 200, 700, lambda u: u)
    blindado(d, x, CHAO - 20 + 14 * math.sin(NOW[0] * 5), 1.0, "mrap", anda=0.6, ang=6 * math.sin(NOW[0] * 4))
    for i, (w, txt) in enumerate((("pesado", "PESADO"), ("alto", "ALTO"), ("facil de ver", "FÁCIL DE VER"), ("fora da estrada", "RUIM FORA DA ESTRADA"))):
        tag(d, t, Wd(w), 200 + i * 290, 130, txt, STEEL2)
    bigtext(d, t, Wd("o v que salva"), 640, 280, "O V QUE SALVA", 46)

# =============== 12 ENGENHARIA ===============
@larga
def l1(im, d, t, Wd):
    rio(d, 560, 1000, CHAO, 160)
    for i in range(3):
        x = mover(t, i * 0.3, 2.0, -300 - i * 260, 450 - i * 230)
        blindado(d, x, CHAO, 0.7, "leopard", anda=1.0 if t < 2 + i * 0.3 else 0)
    if t > 2.4: label(d, 780, CHAO - 80, "?", ramp(t, 2.4), 50, WHITE)
    tag(d, t, Wd("nem todo"), 640, 140, "NEM TODO BLINDADO FOI FEITO PARA ATIRAR", (30, 60, 130))

@larga
def l2(im, d, t, Wd):
    tr = Wd("chega num rio"); tp = Wd("passam por cima")
    rio(d, 460, 860, CHAO, 160)
    xb = mover(t, 0, max(0.6, tr - 0.3), -300, 230)
    if t > tp:
        x = mover(t, tp, 3.0, -300, 1350, lambda u: u)
        blindado(d, x, CHAO - (12 if 440 < x < 880 else 0), 0.7, "leopard", anda=1.0)
    blindado(d, xb, CHAO, 1.0, "biber", ponte=ramp(t, tr, 2.0), anda=1.0 if t < tr - 0.3 else 0, vao=420)
    tag(d, t, Wd("ponte dobrada"), 640, 120, "PONTE DOBRADA NAS COSTAS", (30, 60, 130))
    callout(d, t, tr, 660, CHAO + 60, 760, 260, "RIO OU VALA")
    label(d, 640, 180, "ESTENDE A PONTE", ramp(t, Wd("estende a ponte")), 18, GOLD)

@larga
def l3(im, d, t, Wd):
    rio(d, 400, 900, CHAO, 160)
    blindado(d, 170, CHAO, 1.1, "biber", ponte=ramp(t, 0.3, 4.0), vao=480)
    numcard(d, t, Wd("20 metros"), 640, 140, "~20 M", "DE PONTE", 200)
    tm = Wd("poucos minutos")
    if t > tm: stopwatch(d, 1000, 160, 60, min(1, (t - tm) / 4), int(255 * ramp(t, tm)))
    tag(d, t, Wd("ninguem precisa"), 640, 260, "NINGUÉM SAI DO VEÍCULO", (40, 120, 70))

@larga
def l4(im, d, t, Wd):
    tr = Wd("reboca"); tg = Wd("guindaste"); tmot = Wd("motor")
    g = ramp(t, tg, 1.0)
    x = 300 if t < tg else 300
    off = mover(t, tr, 3.0, 0, 200) if t < tg else 200
    r = blindado(d, x + off, CHAO, 1.0, "berge", guindaste=g)
    tx = x + off + 330
    if t < tg:
        d.line(P((x + off + 140, CHAO - 50), (tx - 130, CHAO - 50)), fill=(30, 30, 30, 255), width=3 * S)
        blindado(d, tx, CHAO, 0.9, "leopard", vira=-1 if False else 1, dano=0.4)
    else:
        blindado(d, tx, CHAO, 0.9, "leopard")
        gx, gy = r["gancho"]
        lift = 60 * ramp(t, tmot, 1.2)
        d.rectangle(P((gx - 30, gy + 8 - lift), (gx + 30, gy + 48 - lift)), fill=(60, 62, 66, 255))
        d.line(P((gx, gy), (gx, gy + 8 - lift)), fill=(30, 30, 30, 255), width=2 * S)
        label(d, gx, gy - 40 - lift, "MOTOR", ramp(t, tmot), 14, GOLD)
    tag(d, t, Wd("socorro"), 640, 110, "BLINDADO DE SOCORRO", (30, 60, 130))
    label(d, 640, 170, "O GUINCHO DA GUERRA", ramp(t, Wd("guincho")), 20, GOLD)

@larga
def l5(im, d, t, Wd):
    for i, (m, nome, w) in enumerate((("leopard", "LEOPARD", "lappard"), ("biber", "LANÇA-PONTE", "engenharia"), ("berge", "SOCORRO", "socorro"))):
        tt = Wd(w); x = mover(t, tt - 0.3, 1.5, -300, 230 + i * 410)
        blindado(d, x, CHAO, 0.65, m, anda=1.0 if t < tt + 1.2 else 0)
        label(d, x, CHAO - 130, nome, ramp(t, tt + 1.0), 15, GOLD)
    bandeira(d, 640, 170, None, 90, 60, int(255 * ramp(t, 0.2)), br=True)
    tag(d, t, Wd("mesma familia"), 640, 260, "A MESMA FAMÍLIA", (40, 120, 70))

@larga
def l6(im, d, t, Wd):
    tv = Wd("volta ao combate"); tm = Wd("mais veiculos")
    r = blindado(d, 640, 360, 1.0, "leopard", dano=1 - ramp(t, 0.3, 2.5), anda=0.8 if t > tv else 0)
    if t < 2.8:
        an = NOW[0] * 6; cx, cy = 740, 250
        d.line(P((cx, cy), (cx + 40 * math.cos(an), cy + 40 * math.sin(an))), fill=(200, 200, 210, 255), width=8 * S)
    tag(d, t, tv, 640, 130, "REBOCADO, CONSERTADO, DE VOLTA AO COMBATE", (40, 120, 70))
    if t > tm:
        bars(d, t, tm, 360, 640, [("POUCO SOCORRO", 4, STEEL2), ("MUITO SOCORRO", 9, (40, 120, 70))], 9, w=110, gap=160, hmax=200)
        label(d, 960, 520, "MAIS TANQUES FUNCIONANDO", ramp(t, Wd("funcionando")), 16, GOLD)

@larga
def l7(im, d, t, Wd):
    rio(d, 560, 1000, CHAO, 160)
    for i in range(3): blindado(d, 450 - i * 230, CHAO, 0.7, "leopard")
    tag(d, t, Wd("nao brigam"), 640, 120, "ELES NÃO BRIGAM", STEEL2)
    label(d, 640, 180, "MAS SEM ELES OS TANQUES PARAM NO PRIMEIRO RIO", ramp(t, Wd("primeiro rio")), 17, GOLD)
    bigtext(d, t, Wd("ninguem passa"), 640, 300, "SEM ELES, NINGUÉM PASSA", 44)

# =============== ITENS ===============
ITENS = [
    dict(titulo="TANQUE LEVE", nome="Tanque leve", st=st1, inicio="o tanque leve onde tudo", cenas=[
        ("primeiro a confusao", "navy", "O QUE É TANQUE", a1), ("em 1917", "campo", "RENAULT FT", a2),
        ("o brasil comprou o renault", "campo", "NO BRASIL", a3), ("o que quase ninguem sabe o nome", "campo", "O DISFARCE", a4),
        ("os limites vem dai o tanque leve", "navy", "O LIMITE", a5)]),
    dict(titulo="TANQUE PESADO", nome="Tanque pesado", st=st2, inicio="tanque pesado a fortaleza", cenas=[
        ("na segunda guerra os exercitos queriam", "campo", "O PEDIDO", b1), ("o mais famoso e o alemao tiger", "navy", "TIGER", b2),
        ("os sovieticos responderam", "campo", "SÉRIE IS", b3), ("o que quase ninguem sabe o tiger", "navy", "NO TREM", b4),
        ("e ele quebrava muito", "campo", "PANE", b5), ("os limites vem dai pesado demais", "campo", "O LIMITE", b6)]),
    dict(titulo="CARRO DE COMBATE PRINCIPAL", nome="Carro de combate principal", st=st3, inicio="carro de combate principal carro de combate", cenas=[
        ("depois da segunda guerra", "navy", "UM SÓ", c1), ("o alemao leopard", "campo", "OS MAIS CONHECIDOS", c2),
        ("o exercito brasileiro usa o leopard", "campo", "NO BRASIL", c3), ("o que quase ninguem sabe o americano", "navy", "TURBINA", c4),
        ("e a ameaca mudou", "campo", "DRONES", c5), ("os limites vem dai um tanque moderno", "campo", "O LIMITE", c6)]),
    dict(titulo="CAÇA-TANQUES", nome="Caça-tanques", st=st4, inicio="caca tanks escondido atira", cenas=[
        ("o caca tanks tem uma", "campo", "A MISSÃO", d1), ("na segunda guerra muitos nem", "navy", "SEM TORRE", d2),
        ("o lema", "navy", "O LEMA", d3), ("hoje a ideia foi para as rodas", "campo", "CENTAURO", d4),
        ("o que quase ninguem sabe sem torre", "navy", "EMBOSCADA", d5), ("os limites vem dai a blindagem e fina", "campo", "O LIMITE", d6)]),
    dict(titulo="RECONHECIMENTO", nome="Carro de reconhecimento", st=st5, inicio="carro de reconhecimento ver sem", cenas=[
        ("antes de qualquer ataque", "campo", "NA FRENTE", e1), ("o carro de reconhecimento ou de recor", "campo", "RECON", e2),
        ("e um tipo de veiculo leve", "navy", "COMO É", e3), ("o canhao e menor", "navy", "SENSORES", e4),
        ("o mais conhecido no brasil", "campo", "NO BRASIL", e5), ("o que quase ninguem sabe para muitos", "campo", "OLHOS E OUVIDOS", e6),
        ("os limites vem dai a blindagem e leve ele", "campo", "O LIMITE", e7), ("esse e o trabalho", "campo", "O TRABALHO", e8),
        ("o brasil e forte nisso", "navy", "CASCAVEL", e9), ("brindados brasileiros", "campo", "NA GUERRA", e10),
        ("o cascavel serviu", "campo", "SUBSTITUTO", e11), ("os limites vem dai a blindagem e leve o carro", "navy", "O LIMITE", e12)]),
    dict(titulo="TRANSPORTE DE TROPAS", nome="Transporte blindado de tropas", st=st6, inicio="transporte blindado de tropas o taxi", cenas=[
        ("ele leva aos soldados", "campo", "A TROPA DESCE", f1), ("o mais famoso e o americano m113", "navy", "M113", f2),
        ("o exercito brasileiro e os fuzileiros", "campo", "NO BRASIL", f3), ("o que quase ninguem sabe o m113", "campo", "ELE FLUTUA", f4),
        ("os limites vem dai ele so tem", "campo", "O LIMITE", f5), ("qual blindado brasileiro", "navy", "", f6)]),
    dict(titulo="COMBATE DE INFANTARIA", nome="Veículo de combate de infantaria", st=st7, inicio="veiculo de combate de infantaria leva", cenas=[
        ("ele tambem leva soldados", "campo", "LEVA E BRIGA", g1), ("o primeiro foi o sovietico", "campo", "BMP-1", g2),
        ("os americanos responderam com o bradley", "campo", "BRADLEY", g3), ("o que quase ninguem sabe no bmp", "campo", "A PORTA", g4),
        ("os limites vem dai ele e mais blindado", "navy", "O LIMITE", g5)]),
    dict(titulo="BLINDADO SOBRE RODAS", nome="Blindado sobre rodas", st=st8, inicio="blindado sobre rodas corre na estrada", cenas=[
        ("esteira anda em qualquer", "campo", "ESTEIRA X RODAS", h1), ("o brasil tem o seu o guarani", "campo", "GUARANI", h2),
        ("os estados unidos usam o striker", "campo", "STRYKER", h3), ("o que quase ninguem sabe muitos blindados", "navy", "O PNEU", h4),
        ("os limites vem dai na lama", "campo", "O LIMITE", h5)]),
    dict(titulo="ANTIAÉREO AUTOPROPULSADO", nome="Antiaéreo autopropulsado", st=st9, inicio="antiaereo autopropulsado o guarda", cenas=[
        ("ele acompanha as colunas", "campo", "GUARDA-COSTAS", i1), ("o sovietico chilka", "navy", "SHILKA", i2),
        ("o alemao gepard tem dois", "navy", "GEPARD", i3), ("o exercito brasileiro comprou gepard", "campo", "NO BRASIL", i4),
        ("o que quase ninguem sabe o gepard", "campo", "UCRÂNIA", i5), ("os limites vem dai o alcance", "campo", "O LIMITE", i6)]),
    dict(titulo="ARTILHARIA AUTOPROPULSADA", nome="Artilharia autopropulsada", st=st10, inicio="artilharia autopropulsada atira e foge", cenas=[
        ("e um canhao de artilharia montado", "campo", "LONGE", j1), ("o americano m109", "campo", "M109", j2),
        ("o segredo e sair rapido", "campo", "ATIRA E FOGE", j3), ("o que quase ninguem sabe o alemao pzh", "campo", "5 DE UMA VEZ", j4),
        ("os limites vem dai a blindagem e leve a municao", "campo", "O LIMITE", j5)]),
    dict(titulo="MRAP", nome="MRAP", st=st11, inicio="mrap o v que salva", cenas=[
        ("mrap quer dizer", "campo", "A SIGLA", k1), ("o segredo esta embaixo", "campo", "CASCO EM V", k2),
        ("a ideia nasceu na africa", "campo", "ORIGEM", k3), ("os estados unidos compraram milhares", "navy", "2007", k4),
        ("o que quase ninguem sabe o perigo", "campo", "TOMBAR", k5), ("os limites vem dai ele e pesado", "campo", "O LIMITE", k6)]),
    dict(titulo="ENGENHARIA", nome="Blindados de engenharia", st=st12, inicio="blindados de engenharia sem eles", cenas=[
        ("nem todo blindado foi feito pra atirar", "campo", "", l1), ("o lanca ponte carrega", "campo", "LANÇA-PONTE", l2),
        ("o alemao bieber", "campo", "BIBER", l3), ("o blindado de socorro", "campo", "SOCORRO", l4),
        ("o brasil recebeu junto", "campo", "NO BRASIL", l5), ("o que quase ninguem sabe um tanque rebocado", "navy", "DE VOLTA", l6),
        ("os limites vem dai eles nao brigam", "campo", "O LIMITE", l7)]),
]
