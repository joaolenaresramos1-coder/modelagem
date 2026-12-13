"""Storyboard: Cada Tipo de Míssil (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (dispara, persegue, mergulha, intercepta, explode...).
Gatilhos escritos como o whisper transcreveu o áudio (ex.: 'missil', 'ojiva', 'stenger', 'amram', 'anti navil')."""
import math
from kit import *
from jets import *
from armas import *
from anim import Ator
from jets import _sh, _tf
from storyboard_cada_caca import larga, fly, tracer, medidor, bandeira, relevo, morros

SAND = (176, 160, 124)

def lanca_salva(d, t, t0, x=230, y=640, s=0.9, alvo=(1050, 640), n=10, elev=38, cor=(96, 104, 72), espalha=120, **kw):
    e = elev * ramp(t, t0 - 1.2, 1.0) if t0 > 1.2 else elev
    b = lancador(d, x, y, s, e, cor=cor, caixa=_sh(cor, 0.85))
    salva(d, t, t0, b, alvo, n=n, espalha=espalha, **kw)
    return b

def atirador(d, t, x, y, s, t_mira, t_fogo, vira=1, esconde=None):
    a_ = Ator(x, y, s, arma="tubo", vira=vira)
    a_.acao(t_mira, "aim").acao(t_fogo, "fire", tiros=1)
    if esconde is not None: a_.acao(esconde, "run", ate=x - vira * 400)
    a_.desenhar(d, t)
    return getattr(a_, "muzzle", (x + vira * 90 * s, y - 120 * s))

def bip(d, t, t0, x, y):
    if t < t0: return
    for i in range(3):
        r = ((NOW[0] * 90 + i * 25) % 75) + 8
        d.arc(P((x - r, y - r), (x + r, y + r)), -40, 40, fill=(236, 196, 96, int(230 * (1 - r / 83))), width=3 * S)
    label(d, x + 60, y - 40, "BIP!", ramp(t, t0), 18, GOLD)

def alvo_chao(d, x, y, a=255, r=46):
    for k, col in ((1, RED), (0.6, WHITE), (0.25, RED)):
        d.ellipse(P((x - r * k, y - r * k * 0.3), (x + r * k, y + r * k * 0.3)), outline=A(col, a), width=3 * S)

def laser(d, x0, y0, x1, y1, a=255):
    d.line(P((x0, y0), (x1, y1)), fill=A((255, 60, 60), a * 0.35), width=6 * S)
    d.line(P((x0, y0), (x1, y1)), fill=A((255, 120, 120), a), width=2 * S)

# ---------------- adesivos ----------------
def st1(d): foguete(d, 640, 300, 5.0, 25)
def st2(d): missil(d, 640, 300, 4.5, 0, cor=(96, 104, 72))
def st3(d): missil(d, 640, 300, 4.5, 30)
def st4(d): missil(d, 640, 300, 5.0, 0)
def st5(d): missil(d, 640, 300, 5.5, 0, cor=(200, 206, 214))
def st6(d): missil(d, 640, 300, 5.0, 0, cor=(220, 220, 214))
def st7(d): cruzeiro(d, 640, 300, 3.0)
def st8(d): missil(d, 640, 300, 5.0, 10, cor=(190, 196, 160))
def st9(d): missil(d, 640, 300, 4.0, 70, cor=(220, 224, 228))
def st10(d): v2(d, 640, 300, 1.8, 70)
def st11(d): missil(d, 640, 300, 5.0, -10, cor=(60, 64, 72))
def st12(d): missil(d, 640, 300, 4.5, 50, cor=(230, 232, 236))

# =============== 01 FOGUETE NÃO GUIADO ===============
@larga
def r1(im, d, t, Wd):
    tf = Wd("foguete e o motor"); tm = Wd("se guia sozinho")
    alvo1 = lambda tt: (1000, 250 + 50 * math.sin(tt * 1.6))
    alvo2 = lambda tt: (1000, 500 + 60 * math.sin(tt * 1.6))
    for af in (alvo1, alvo2):
        x, y = af(t)
        alvo_chao(d, x, y, r=40)
    if t > tf:
        k = (t - tf) / 1.6
        if k < 1.2: foguete(d, 150 + 1100 * k, 250, 1.0, 0)
    label(d, 150, 190, "FOGUETE: MOTOR QUE EMPURRA", ramp(t, tf), 16, WHITE, "l")
    persegue(d, t, tm, 1.8, (150, 500), alvo2, s=0.8, expl=50)
    label(d, 150, 440, "MÍSSIL: SE GUIA SOZINHO ATÉ O ALVO", ramp(t, tm), 16, GOLD, "l")
    label(d, 640, 130, "A DIFERENÇA QUE TODO MUNDO CONFUNDE", ramp(t, 0.2), 20, GOLD)

def r2(im, d, t, Wd):
    tv = Wd("depois que sai"); kx = 400 * ramp(t, tv, 1.0, ) ** 2 * 3
    x0 = 300 + kx; y0 = 380
    d.polygon(P((x0, y0 - 40), (x0 + 420, y0 - 40), (x0 + 420, y0 + 40), (x0, y0 + 40)), fill=A((210, 214, 220), 255))
    d.polygon(P((x0 + 420, y0 - 40), (x0 + 560, y0), (x0 + 420, y0 + 40)), fill=A(RED, 255))
    d.rectangle(P((x0 + 120, y0 - 34), (x0 + 400, y0 + 34)), fill=A((230, 150, 70), 255 * ramp(t, Wd("combustivel"))))
    d.rectangle(P((x0, y0 - 34), (x0 + 110, y0 + 34)), fill=A(STEEL2, 255 * ramp(t, Wd("motor"))))
    for sy in (-1, 1): d.polygon(P((x0 + 80, y0 + 40 * sy), (x0 - 20, y0 + 100 * sy), (x0 - 40, y0 + 100 * sy), (x0, y0 + 40 * sy)), fill=A(STEEL, 255))
    if t > tv:
        fl = 90 * (0.8 + 0.2 * math.sin(NOW[0] * 40))
        d.polygon(P((x0, y0 - 30), (x0 - fl, y0), (x0, y0 + 30)), fill=A((255, 170, 60), 255))
    if t < tv:
        callout(d, t, Wd("motor"), x0 + 55, y0, 260, 560, "MOTOR")
        callout(d, t, Wd("combustivel"), x0 + 260, y0, 560, 560, "COMBUSTÍVEL")
        callout(d, t, Wd("ojiva"), x0 + 480, y0, 900, 220, "OGIVA (CARGA EXPLOSIVA)")
    tag(d, t, Wd("ninguem corrige"), 640, 640, "NINGUÉM CORRIGE MAIS NADA", RED)

@larga
def r3(im, d, t, Wd):
    lanca_salva(d, t, Wd("dispararam"), 260, 640, 0.95, (1080, 630), n=16, elev=40, espalha=140)
    label(d, 640, 140, "SEGUNDA GUERRA · LANÇADORES EM CAMINHÕES", ramp(t, 0.2), 20, WHITE)
    tag(d, t, Wd("orgao de stalin"), 640, 200, "“ÓRGÃO DE STÁLIN”", RED)
    if t > Wd("barulho"):
        for i in range(3):
            r = ((NOW[0] * 120 + i * 40) % 120) + 20
            d.ellipse(P((300 - r, 520 - r), (300 + r, 520 + r)), outline=(236, 196, 96, int(200 * (1 - r / 140))), width=3 * S)

@larga
def r4(im, d, t, Wd):
    x = -200 + 560 * ramp(t, 0.1, 2.5)
    lancador(d, x, 640, 1.1, 40 * ramp(t, Wd("lancador"), 1.2), cor=SAND, caixa=(150, 136, 104))
    tag(d, t, Wd("astros"), 900, 200, "ASTROS · AVIBRAS", (30, 60, 130))
    bandeira(d, 1120, 200, None, br=True, a=int(255 * ramp(t, Wd("o brasil"))))
    label(d, 900, 270, "VENDIDO PARA VÁRIOS PAÍSES", ramp(t, Wd("vendido")), 16, WHITE)
    label(d, 900, 310, "USADO PELO EXÉRCITO ATÉ HOJE", ramp(t, Wd("exercito brasileiro")), 16, GOLD)

@larga
def r5(im, d, t, Wd):
    ax, ay = 1000, 640
    alvo_chao(d, ax, ay, r=60)
    b = lancador(d, 200, 640, 0.8, 40, cor=SAND, caixa=(150, 136, 104))
    t1 = Wd("um foguete sozinho")
    salva(d, t, t1, b, (ax + 230, ay), n=1, espalha=0, seed=1)
    if t > t1 + 2.3:
        arrow(d, t, t1 + 2.3, ax + 20, ay - 40, ax + 220, ay - 40, RED)
        label(d, ax + 120, ay - 80, "DEZENAS OU CENTENAS DE METROS", ramp(t, t1 + 2.3), 13, RED)
    ts = Wd("salva")
    salva(d, t, ts, b, (ax, ay), n=14, cad=0.1, espalha=150, seed=7)
    if t > Wd("area inteira"):
        d.ellipse(P((ax - 190, ay - 40), (ax + 190, ay + 30)), outline=A(GOLD, 255 * ramp(t, Wd("area inteira"))), width=3 * S)
    tag(d, t, Wd("errar faz parte"), 640, 150, "ERRAR FAZ PARTE DO PLANO", RED)
    tag(d, t, ts, 640, 210, "DISPARO EM SALVA: COBRE UMA ÁREA", (30, 60, 130))

def r6(im, d, t, Wd):
    d.line(P((140, 520), (1140, 520)), fill=A(LINE, 255), width=3 * S)
    for i in range(0, 10):
        x = 140 + i * 111; d.line(P((x, 512), (x, 528)), fill=A(LINE, 255), width=2 * S)
        label(d, x, 540, f"{i * 10}", 0.8, 12, GREY)
    label(d, 1160, 540, "KM", 0.8, 12, GREY, "l")
    tn = Wd("30")
    trajectory(d, t, tn, 140, 510, 140 + 333, 510, 160, GOLD, 1.0)
    trajectory(d, t, Wd("mais de 80"), 140, 510, 140 + 950, 510, 300, RED, 1.4)
    numcard(d, t, tn, 420, 640, "~30 KM", "MODELO MENOR", 230)
    numcard(d, t, Wd("mais de 80"), 900, 640, "80+ KM", "MODELO MAIOR", 230)
    tag(d, t, Wd("barato"), 640, 150, "BARATO E ASSUSTA", (40, 120, 70))
    bigtext(d, t, Wd("quantidade"), 640, 300, "QUANTIDADE, NÃO PRECISÃO", 48)

# =============== 02 ANTITANQUE ===============
@larga
def t1(im, d, t, Wd):
    tf = Wd("disparado"); hit = tf + 1.4
    tanque(d, 1000, 640, 0.9, vira=-1, anda=0.8 if t < hit else 0, dano=ramp(t, hit, 0.3))
    m = atirador(d, t, 260, 640, 1.0, 0.2, tf)
    persegue(d, t, tf, 1.4, m, (900, 570), s=0.6, expl=60)
    tag(d, t, Wd("furar a blindagem"), 640, 150, "OGIVA FEITA PARA FURAR A BLINDAGEM", RED)

@larga
def t2(im, d, t, Wd):
    tf = Wd("guiados por fio"); dur = 5.0
    tanque(d, 1050 - 60 * ramp(t, 0, 8), 640, 0.8, vira=-1, anda=0.6 if t < tf + dur else 0, dano=ramp(t, tf + dur, 0.3))
    op = Ator(200, 640, 0.9, arma=None); op.acao(0, "crouch"); op.desenhar(d, t)
    d.rectangle(P((250, 590), (300, 615)), fill=A((76, 90, 56), 255))
    if t > tf:
        f = lambda tt: (300 + (tt - tf) / dur * 650, 570 + 40 * math.sin((tt - tf) * 2.5) * (1 - (tt - tf) / dur))
        pts = [(300, 600)] + [f(tf + k * 0.05) for k in range(int(min(t - tf, dur) / 0.05) + 1)]
        if len(pts) > 1: d.line(P(*pts), fill=(220, 220, 220, 160), width=S)
        if t < tf + dur:
            x, y = f(t); x2, y2 = f(t + 0.02)
            missil(d, x, y, 0.5, math.degrees(math.atan2(-(y2 - y), x2 - x)), cor=(96, 104, 72))
        else: explosao(d, t, tf + dur, 950, 580, 50)
    callout(d, t, Wd("carretel"), 300, 600, 420, 420, "CARRETEL SOLTA O FIO")
    label(d, 640, 150, "O ATIRADOR CORRIGE O VOO VENDO O ALVO", ramp(t, Wd("corrigia")), 18, GOLD)

@larga
def t3(im, d, t, Wd):
    td = Wd("destruiram")
    for i, x in enumerate((640, 860, 1080)):
        hit = td + i * 0.8
        tanque(d, x, 640, 0.55, vira=-1, dano=ramp(t, hit, 0.3))
        if t > hit - 1.2: persegue(d, t, hit - 1.2, 1.2, (120, 600 - i * 20), (x - 40, 600), s=0.4, expl=40)
    numcard(d, t, Wd("1973"), 250, 150, "1973", "GUERRA DO YOM KIPPUR", 280)
    tag(d, t, td, 820, 160, "DEZENAS DE TANQUES DESTRUÍDOS", RED)
    label(d, 640, 690, "UM SOLDADO A PÉ PODIA PARAR UM TANQUE", ramp(t, Wd("o mundo percebeu")), 18, GOLD)

@larga
def t4(im, d, t, Wd):
    tl = Wd("laser")
    tanque(d, 1050, 640, 0.8, vira=-1, dano=ramp(t, tl + 2.0, 0.3))
    d.line(P((200, 640), (230, 580), (260, 640)), fill=A(DARK, 255), width=4 * S)
    d.rectangle(P((190, 560), (290, 590)), fill=A((96, 104, 72), 255))
    if t > tl:
        laser(d, 290, 575, 990, 590, 255 * ramp(t, tl, 0.3))
        if t < tl + 2.0:
            k = (t - tl) / 2.0; missil(d, 300 + 680 * k * k, 575 + 15 * k, 0.5, 0, cor=(96, 104, 72))
        else: explosao(d, t, tl + 2.0, 990, 590, 55)
    tag(d, t, 0.2, 640, 150, "MSS-1.2", (30, 60, 130))
    bandeira(d, 790, 150, None, 60, 40, int(255 * ramp(t, 0.2)), br=True)
    label(d, 640, 210, "GUIADO POR LASER", ramp(t, tl), 20, GOLD)

@larga
def t5(im, d, t, Wd):
    ts = Wd("sobe depois"); dur = 2.6; hit = ts + dur
    tanque(d, 1000, 640, 0.9, vira=-1, dano=ramp(t, hit, 0.3))
    m = atirador(d, t, 240, 640, 1.0, 0.1, ts, esconde=Wd("se esconder"))
    if t > ts:
        if t < hit:
            f = lambda tt: voo(tt, ts, dur, m, (1000, 560), arco=420, curva="suave")
            rastro(d, f, t, n=30, dt=0.04, cor=(225, 225, 230), a0=120, w=5)
            x, y, ang = f(t); x2, y2, _ = f(t + 0.02)
            missil(d, x, y, 0.6, math.degrees(math.atan2(-(y2 - y), x2 - x)), cor=(96, 104, 72))
        else: explosao(d, t, hit, 1000, 560, 60)
    callout(d, t, Wd("teto"), 1000, 545, 760, 260, "TETO: BLINDAGEM MAIS FINA")
    tag(d, t, Wd("trava o alvo"), 640, 150, "TRAVA, DISPARA E SE ESCONDE", (40, 120, 70))

def t6(im, d, t, Wd):
    numcard(d, t, Wd("200 mil"), 360, 300, "~US$ 200 MIL", "CADA JAVELIN", 300)
    missil(d, 360, 450, 1.6, 0, chama=0, cor=(96, 104, 72))
    tanque(d, 920, 470, 0.9, vira=-1)
    tag(d, t, Wd("mais que o alvo"), 920, 300, "ÀS VEZES MAIS QUE O ALVO", RED)
    label(d, 360, 210, "SEGUNDO ESTIMATIVAS AMERICANAS", ramp(t, Wd("estimativas")), 14, GREY)
    bigtext(d, t, Wd("por cima"), 640, 620, "POR CIMA, ONDE É FINO", 48)

# =============== 03 ANTIAÉREO PORTÁTIL ===============
@larga
def p1(im, d, t, Wd):
    tf = Wd("e dispara"); hit = tf + 1.6
    hx = lambda tt: (1200 - 60 * tt, 260 + 10 * math.sin(tt * 2))
    if t < hit + 0.1: helicoptero(d, *hx(t), 0.7, vira=-1)
    m = atirador(d, t, 260, 640, 1.0, 0.2, tf)
    bip(d, t, Wd("sinal sonoro"), m[0] + 20, m[1] - 30)
    persegue(d, t, tf, 1.6, m, hx, s=0.55, expl=60, curva=60)
    label(d, 640, 140, "UM SOLDADO SOZINHO", ramp(t, 0.2), 20, WHITE)

def p2(im, d, t, Wd):
    d.rounded_rectangle(P((240, 160), (1040, 600)), 16 * S, fill=(8, 10, 14, 255), outline=A(LINE, 255), width=2 * S)
    x = 640 + 120 * math.sin(NOW[0] * 0.7); y = 380 + 40 * math.sin(NOW[0] * 1.1)
    caca(d, x, y, 1.3, "f16", cor=(70, 74, 80))
    hot = ramp(t, Wd("mais quente"), 0.6)
    glow(d, x - 140, y, 70, int(255 * hot), (255, 255, 230)); glow(d, x - 140, y, 120, int(180 * hot), (255, 150, 60))
    if t > Wd("sensor"):
        k = ramp(t, Wd("procura"), 1.5); cx = 400 + (x - 140 - 400) * k; cy = 250 + (y - 250) * k
        d.ellipse(P((cx - 30, cy - 30), (cx + 30, cy + 30)), outline=A((120, 255, 120), 255), width=2 * S)
        d.line(P((cx - 44, cy), (cx + 44, cy)), fill=A((120, 255, 120), 255), width=S); d.line(P((cx, cy - 44), (cx, cy + 44)), fill=A((120, 255, 120), 255), width=S)
    label(d, 640, 130, "SENSOR INFRAVERMELHO: ENXERGA O CALOR", ramp(t, Wd("sensor")), 18, GOLD)
    tag(d, t, Wd("o motor do aviao"), 640, 640, "O MAIS QUENTE: O MOTOR", RED)

@larga
def p3(im, d, t, Wd):
    td = Wd("derrubando"); hit = td + 1.4
    hx = lambda tt: (1250 - 70 * tt, 250 + 8 * math.sin(tt * 2))
    if t < hit: helicoptero(d, *hx(t), 0.7, vira=-1, cor=(110, 120, 96))
    else:
        k = t - hit; px, py = hx(hit)
        helicoptero(d, px - 40 * k, py + 120 * k * k, 0.7, ang=-25 * min(1, k), vira=-1, cor=(110, 120, 96), a=int(255 * max(0, 1 - k / 3)))
        smoke(d, px - 40 * k + 20, py + 120 * k * k - 30, 30, 150)
    persegue(d, t, td, 1.4, (200, 620), hx, s=0.5, expl=55, curva=80)
    numcard(d, t, Wd("1981"), 240, 140, "1981", "STINGER (EUA)", 230)
    tag(d, t, Wd("afganistao"), 900, 600, "AFEGANISTÃO · ANOS 80", RED)

def p4(im, d, t, Wd):
    for i, (w, txt, sub) in enumerate((("igla", "IGLA", "RÚSSIA · GUIADO PELO CALOR"), ("rbs 70", "RBS 70", "SUÉCIA · GUIADO POR LASER"))):
        p = ramp(t, Wd(w), 0.4); cx = 400 + i * 480
        if p <= 0: continue
        d.rounded_rectangle(P((cx - 200, 200 + 20 * (1 - p)), (cx + 200, 480 + 20 * (1 - p))), 14 * S, fill=A((20, 30, 52), 240 * p), outline=A(GOLD, 200 * p), width=2 * S)
        a_ = Ator(cx - 60, 430, 0.8, arma="tubo"); a_.acao(0, "aim"); a_.a = int(255 * p); a_.desenhar(d, t)
        label(d, cx + 90, 260, txt, p, 26, GOLD); label(d, cx, 500, sub, p, 13, WHITE)
    bandeira(d, 640, 140, None, 70, 46, int(255 * ramp(t, 0.2)), br=True)
    label(d, 640, 600, "EXÉRCITO BRASILEIRO", ramp(t, 0.2), 20, WHITE)

@larga
def p5(im, d, t, Wd):
    jx = lambda tt: (900 + 60 * math.sin(tt * 0.6), 240 + 30 * math.sin(tt * 0.9))
    x, y = jx(t); caca(d, x, y, 1.0, "su27", chama=0.5)
    tfl = Wd("solta os flares")
    flares(d, t, tfl, x - 100, y + 20, 8, vira=-1)
    t0 = max(0.0, tfl - 1.5)
    def alvo(tt):
        if tt < tfl + 0.4: return jx(tt)[0] - 120, jx(tt)[1]
        k = tt - tfl - 0.4; fx, fy = jx(tfl)
        return fx - 100 - 80 * k, fy + 20 + 60 * k + 90 * k * k
    persegue(d, t, t0, 4.0, (150, 650), alvo, s=0.55, expl=30, curva=40)
    tag(d, t, Wd("o aviao se defende"), 400, 150, "O AVIÃO SE DEFENDE", (30, 60, 130))
    label(d, 400, 210, "CADA FLARE É MAIS QUENTE QUE O MOTOR", ramp(t, Wd("mais quente")), 16, GOLD)
    tag(d, t, Wd("trocar de alvo"), 400, 620, "O MÍSSIL TROCA DE ALVO", RED)

@larga
def p6(im, d, t, Wd):
    jx = lambda tt: (1000 - 40 * tt, 230 + 20 * math.sin(tt))
    tl = Wd("feixe de laser"); hit = tl + 2.4
    x, y = jx(t)
    if t < hit: caca(d, x, y, 0.9, "su27", vira=-1, chama=0.4)
    flares(d, t, tl + 0.5, x + 60, y + 20, 8, vira=1)
    a_ = Ator(200, 640, 1.0, arma="tubo"); a_.acao(0, "aim").acao(tl, "fire", tiros=1); a_.desenhar(d, t)
    m = getattr(a_, "muzzle", (300, 520))
    if Wd("rbs 70") < t < hit: laser(d, m[0], m[1], *jx(t))
    persegue(d, t, tl, 2.4, m, jx, s=0.5, expl=60)
    tag(d, t, Wd("rbs 70"), 640, 140, "RBS 70: SEGUE O LASER, NÃO O CALOR", (30, 60, 130))
    tag(d, t, Wd("flair nao"), 640, 620, "O FLARE NÃO ENGANA", (40, 120, 70))

@larga
def p7(im, d, t, Wd):
    d.line(P((0, 300), (1280, 300)), fill=A(RED, 200 * ramp(t, Wd("alcanca"))), width=2 * S)
    label(d, 1100, 270, "LIMITE: POUCOS KM", ramp(t, Wd("alcanca")), 14, RED)
    x, y, _ = voo(t, 0, 9, (-200, 160), (1500, 150))
    caca(d, x, y, 0.8, "f15")
    persegue(d, t, Wd("poucos quilometros"), 1.6, (300, 640), (500, 330), s=0.5, expl=30)
    tag(d, t, Wd("voando alto"), 640, 620, "AVIÃO ALTO = FORA DO ALCANCE", STEEL2)
    bigtext(d, t, Wd("calor atrai"), 640, 470, "CALOR ATRAI", 52)

# =============== 04 AR-AR CURTO ===============
@larga
def q1(im, d, t, Wd):
    ex = lambda tt: (1000 + 80 * math.sin(tt * 0.8), 260 + 50 * math.sin(tt * 1.3))
    tf = Wd("dispara contra"); hit = tf + 1.6
    if t < hit: caca(d, *ex(t), 0.8, "su27", cor=(150, 90, 80), chama=0.5)
    x, y = 360 + 30 * math.sin(NOW[0] * 0.7), 420 + 20 * math.sin(NOW[0])
    caca(d, x, y, 1.0, "gripen", fab=True, misseis=1 if t < tf else 0)
    persegue(d, t, tf, 1.6, (x + 40, y + 30), lambda tt: (ex(tt)[0] - 100, ex(tt)[1]), s=0.6, expl=60)
    label(d, 640, 640, "GUIADO PELO CALOR DO MOTOR DO INIMIGO", ramp(t, Wd("calor do motor")), 18, GOLD)

def q2(im, d, t, Wd):
    missil(d, 560, 330, 4.0, 0, chama=ramp(t, Wd("1956")) * 0.8)
    callout(d, t, Wd("sidewinder"), 700, 330, 900, 180, "SENSOR DE CALOR NA PONTA")
    numcard(d, t, Wd("1956"), 300, 560, "1956", "SIDEWINDER (EUA)", 250)
    numcard(d, t, Wd("1958"), 700, 560, "1958", "TAIWAN", 220)
    tag(d, t, Wd("primeiras vitorias"), 1040, 560, "1ªS VITÓRIAS AR-AR", RED)

@larga
def q3(im, d, t, Wd):
    fly(d, t, 0, 1.8, (-300, 340), (620, 330), "gripen", 1.6, curva="freia", fab=True, misseis=2, chama=0.5)
    tag(d, t, Wd("darter"), 640, 150, "A-DARTER · BRASIL + ÁFRICA DO SUL", (30, 60, 130))
    label(d, 640, 620, "PARA EQUIPAR O GRIPEN", ramp(t, Wd("gripen")), 20, GOLD)

def q4(im, d, t, Wd):
    planta(d, 520, 480, 1.0, "gripen", rumo=90)
    ex, ey = 1040, 470 + 20 * math.sin(NOW[0])
    planta(d, ex, ey, 0.7, "su27", rumo=200)
    to = Wd("olha para o inimigo")
    if t > to:
        p = ramp(t, to, 0.6)
        for i in range(int(16 * p)):
            u = i / 16; d.line(P((560 + (ex - 560) * u, 420 + (ey - 420) * u), (566 + (ex - 560) * u, 420 + (ey - 420) * u)), fill=A(GOLD, 220), width=2 * S)
        label(d, 800, 400, "O OLHAR DO PILOTO", p, 14, GOLD)
    tv = Wd("vira para la")
    if t > tv:
        def path(tt):
            u = max(0, min(1, (tt - tv) / 1.6))
            if u < 0.35: return 520, 400 - 300 * u
            k = (u - 0.35) / 0.65; cx, cy = 520 + (ex - 520) * k, 295 + (ey - 295) * k * k
            return cx, cy
        if t < tv + 1.6:
            rastro(d, lambda tt: (*path(max(tt, tv)), 0), t, n=26, dt=0.035, cor=(225, 225, 230), a0=120, w=5)
            x, y = path(t); x2, y2 = path(t + 0.02)
            missil(d, x, y, 0.6, math.degrees(math.atan2(-(y2 - y), x2 - x + 1e-6)))
        else: explosao(d, t, tv + 1.6, ex, ey, 55)
    tag(d, t, Wd("visor no capacete"), 640, 140, "VISOR NO CAPACETE", (30, 60, 130))
    label(d, 640, 660, "ALVO DO LADO, LONGE DO NARIZ DO CAÇA", ramp(t, Wd("do lado")), 16, WHITE)

def q5(im, d, t, Wd):
    k = ramp(t, Wd("dezenas de g"), 2.0)
    fr = 0.15 * ramp(t, 0.2, 1.0) + 0.75 * k
    medidor_g(d, 640, 470, 220, fr, [(0.15, "9 G: PILOTO", RED), (0.9, "MÍSSIL", GOLD)])
    tag(d, t, Wd("desmaia"), 640, 170, "O PILOTO DESMAIA PERTO DE 9 G", RED)
    tag(d, t, Wd("feito para perto"), 640, 600, "FEITO PARA PERTO", STEEL2)
    bigtext(d, t, Wd("onde o piloto olha"), 640, 300, "ONDE O PILOTO OLHA", 46)

# =============== 05 AR-AR LONGO ===============
@larga
def w1(im, d, t, Wd):
    tf = Wd("disparado"); x, y = 260, 380 + bob(5)
    caca(d, x, y, 0.9, "gripen", fab=True)
    for i in range(3):
        r = ((NOW[0] * 200 + i * 120) % 360) + 60
        d.arc(P((x + 60 - r, y - r), (x + 60 + r, y + r)), -14, 14, fill=(236, 196, 96, int(160 * (1 - r / 420))), width=2 * S)
    planta_x = 1220
    caca(d, planta_x, 300, 0.35, "su27", cor=(150, 90, 80))
    persegue(d, t, tf, 3.5, (x + 60, y + 20), (planta_x - 40, 300), s=0.5, expl=40)
    d.line(P((x, 470), (planta_x, 470)), fill=A(GREY, 150), width=S)
    label(d, 760, 485, "DEZENAS OU CENTENAS DE KM", ramp(t, Wd("dezenas")), 15, WHITE)
    tag(d, t, Wd("nem consegue ver"), 640, 140, "ALVO QUE O PILOTO NEM VÊ", RED)
    label(d, 640, 620, "RADAR DO CAÇA + RADAR DO MÍSSIL", ramp(t, Wd("radar do caca")), 18, GOLD)

@larga
def w2(im, d, t, Wd):
    tr = Wd("reta final")
    ex = lambda tt: (1100 + 40 * math.sin(tt), 260 + 60 * math.sin(tt * 0.8))
    caca(d, *ex(t), 0.6, "su27", cor=(150, 90, 80))
    caca(d, 200, 460, 0.8, "f15")
    tm = 0.6
    if t > tm and t < tr + 1.2:
        k = min(1, (t - tm) / (tr + 1.2 - tm)); mx = 280 + (ex(t)[0] - 380) * k; my = 470 + (ex(t)[1] - 470) * k
        if t > tr:
            for i in range(3):
                r = ((NOW[0] * 200 + i * 40) % 120) + 20
                d.arc(P((mx - r, my - r), (mx + r, my + r)), -25, 25, fill=(255, 120, 110, int(220 * (1 - r / 140))), width=3 * S)
        else:
            for i in range(10):
                u = i / 10; d.line(P((280 + (mx - 280) * u, 460 + (my - 460) * u), (286 + (mx - 280) * u, 460 + (my - 460) * u)), fill=A(GOLD, 160), width=2 * S)
        missil(d, mx, my, 0.6, math.degrees(math.atan2(-(ex(t)[1] - 470), ex(t)[0] - 380)))
    if t > tr + 1.2: explosao(d, t, tr + 1.2, *ex(tr + 1.2), 55)
    numcard(d, t, Wd("1991"), 260, 150, "1991", "AMRAAM (EUA)", 240)
    tag(d, t, Wd("dispara e esquece"), 760, 150, "DISPARA E ESQUECE", (30, 60, 130))
    label(d, 640, 640, "NA RETA FINAL, O MÍSSIL LIGA O PRÓPRIO RADAR", ramp(t, tr), 17, GOLD)

def w3(im, d, t, Wd):
    missil(d, 560, 300, 5.0, 0, chama=0.6, cor=(200, 206, 214))
    te = Wd("estado reator")
    if t > te:
        for i in range(18):
            u = ((NOW[0] * 1.2 + i / 18) % 1); px = 420 + u * 360; py = 340 + (i * 13) % 20
            d.ellipse(P((px - 3, py - 3), (px + 3, py + 3)), fill=(160, 200, 255, 220))
    callout(d, t, te, 560, 330, 460, 470, "ESTATORREATOR: RESPIRA O AR")
    # gráfico de força ao longo do voo
    gx, gy, gw, gh = 760, 640, 400, 160
    d.line(P((gx, gy), (gx + gw, gy)), fill=A(LINE, 255), width=2 * S); d.line(P((gx, gy), (gx, gy - gh)), fill=A(LINE, 255), width=2 * S)
    p = ramp(t, Wd("forca ate o fim"), 1.5)
    pts1 = [(gx + u * gw * p, gy - gh * (0.9 if u < 0.2 else max(0.05, 0.9 - (u - 0.2) * 3))) for u in [i / 30 for i in range(31)]]
    pts2 = [(gx + u * gw * p, gy - gh * 0.75) for u in [i / 30 for i in range(31)]]
    if p > 0:
        d.line(P(*pts1), fill=A(STEEL2, 255), width=3 * S); d.line(P(*pts2), fill=A(GOLD, 255), width=3 * S)
        label(d, gx + gw, gy - gh * 0.75 - 24, "METEOR", p, 13, GOLD, "r"); label(d, gx + 80, gy - 20, "FOGUETE COMUM", p, 12, GREY, "l")
    label(d, 640, 140, "METEOR (EUROPA)", ramp(t, Wd("meteor")), 22, GOLD)

@larga
def w4(im, d, t, Wd):
    fly(d, t, 0, 1.8, (-300, 340), (620, 330), "gripen", 1.6, curva="freia", fab=True, misseis=2, chama=0.5)
    tag(d, t, 0.3, 640, 150, "METEOR NO GRIPEN DA FAB", (30, 60, 130))
    numcard(d, t, Wd("100"), 640, 600, "100+ KM", "ALCANCE · SEGUNDO A FABRICANTE", 340)

def w5(im, d, t, Wd):
    ts = Wd("sparrow")
    for i in range(10):
        cx = 220 + i * 92; p = ramp(t, ts + i * 0.12, 0.3)
        if p <= 0: continue
        missil(d, cx, 330 - 30 * (1 - p), 0.6, 90, chama=0, cor=(230, 232, 236), a=int(255 * p))
        if t > Wd("menos de 10") + 0.2:
            (check if i == 4 else xmark)(d, t, Wd("menos de 10") + 0.2 + i * 0.06, cx, 440, 20)
    numcard(d, t, Wd("menos de 10"), 640, 590, "< 10%", "ACERTOS DO SPARROW NO VIETNÃ", 340)
    tag(d, t, Wd("quase nao funcionava"), 640, 160, "NO COMEÇO, QUASE NÃO FUNCIONAVA", RED)

@larga
def w6(im, d, t, Wd):
    caca(d, 300, 380, 0.9, "f15")
    k = ramp(t, Wd("proprios olhos"), 2.5)
    caca(d, 1100 - 400 * k, 300, 0.4 + 0.4 * k, "f16", vira=-1, cor=(120, 120, 130))
    label(d, 1100 - 400 * k, 240, "AMIGO OU INIMIGO?", ramp(t, 0.2) * (1 - ramp(t, Wd("certeza de quem") + 1.5)), 16, RED)
    tag(d, t, Wd("as regras"), 640, 140, "REGRA: VER COM OS PRÓPRIOS OLHOS", (30, 60, 130))
    label(d, 640, 200, "PARA NÃO DERRUBAR UM AVIÃO AMIGO", ramp(t, Wd("aviao amigo")), 16, WHITE)
    bigtext(d, t, Wd("longe mas"), 640, 600, "LONGE, MAS COM CERTEZA", 46)

# =============== 06 ANTINAVIO ===============
def _mar_y(): return 520 + 3 * math.sin(NOW[0] * 0.9)

@larga
def h1(im, d, t, Wd):
    ny = _mar_y(); tl = Wd("e lancado"); hit = tl + 3.0
    navio(d, 1000, ny, 0.8, vira=-1, fogo=ramp(t, hit, 0.4))
    caca(d, 220, 230, 0.8, "mirage")
    if t > tl:
        def f(tt):
            u = max(0, min(1, (tt - tl) / 3.0))
            x = 260 + (880 - 260) * u; y = 260 + (ny - 20 - 260) * min(1, u * 3) if u < 0.34 else ny - 20
            return x, y, 0
        if t < hit:
            rastro(d, f, t, n=24, dt=0.04, cor=(225, 225, 230), a0=110, w=4)
            x, y, _ = f(t); missil(d, x, y, 0.5, -30 if (t - tl) < 1.0 else 0)
        else: explosao(d, t, hit, 900, ny - 30, 60)
    tag(d, t, Wd("furar o casco"), 640, 150, "FURA O CASCO ACIMA DA LINHA D'ÁGUA", RED)

@larga
def h2(im, d, t, Wd):
    ny = _mar_y()
    navio(d, 1050, ny, 0.7, vira=-1)
    d.line(P((1060, ny - 130), (0, ny - 90)), fill=(255, 120, 110, int(160 * ramp(t, Wd("horizonte do radar")))), width=2 * S)
    label(d, 300, ny - 120, "FEIXE DO RADAR", ramp(t, Wd("horizonte do radar")), 13, RED)
    x = -100 + 1000 * ((t * 0.18) % 1.0)
    missil(d, x, ny - 10, 0.5, 0)
    for i in range(10):
        d.ellipse(P((x - 60 - i * 18, ny - 6), (x - 50 - i * 18, ny + 2)), fill=(230, 240, 250, 120 - i * 10))
    tag(d, t, Wd("bem baixo"), 640, 150, "A POUCOS METROS DAS ONDAS", (30, 60, 130))
    label(d, 640, 210, "ESCONDIDO ABAIXO DO HORIZONTE DO RADAR", ramp(t, Wd("escondido")), 17, GOLD)

@larga
def h3(im, d, t, Wd):
    ny = _mar_y(); td = Wd("disparou"); hit = td + 2.6
    fundo = ramp(t, Wd("afundou"), 3.0)
    navio(d, 1000, ny + 80 * fundo, 0.8, vira=-1, fogo=ramp(t, hit, 0.4), a=int(255 * (1 - 0.6 * fundo)))
    jx, jy, _ = voo(t, 0, 6, (-200, 220), (900, 180))
    caca(d, jx, jy, 0.7, "mirage", cor=(140, 140, 130))
    if t > td:
        f = lambda tt: voo(tt, td, 2.6, (jx if False else voo(td, 0, 6, (-200, 220), (900, 180))[0], 240), (880, ny - 30))
        if t < hit:
            rastro(d, f, t, n=24, dt=0.04, cor=(225, 225, 230), a0=110, w=4)
            x, y, ang = f(t); missil(d, x, y, 0.5, ang)
        else: explosao(d, t, hit, 880, ny - 30, 60)
    tag(d, t, Wd("exocet"), 300, 150, "EXOCET (FRANÇA)", (30, 60, 130))
    numcard(d, t, Wd("4 de maio"), 900, 150, "04/05/1982", "MALVINAS", 260)
    label(d, 1000, ny + 50, "HMS SHEFFIELD", ramp(t, Wd("sheffield")), 15, WHITE)

@larga
def h4(im, d, t, Wd):
    ny = _mar_y(); tl = Wd("mansup")
    navio(d, 380, ny, 0.8, cor=(120, 128, 136))
    if t > tl:
        f = lambda tt: (lambda u: (440 + 900 * u, (ny - 120 - 200 * min(1, u * 4)) if u < 0.25 else ny - 320 + (300) * min(1, (u - 0.25) * 3), 0))(max(0, min(1, (tt - tl) / 3.5)))
        x, y, _ = f(t); x2, y2, _ = f(t + 0.03)
        rastro(d, f, t, n=24, dt=0.04, cor=(225, 225, 230), a0=110, w=4)
        missil(d, x, y, 0.5, math.degrees(math.atan2(-(y2 - y), x2 - x + 1e-6)))
    bandeira(d, 1060, 160, None, 70, 46, int(255 * ramp(t, 0.2)), br=True)
    tag(d, t, tl, 760, 160, "MANSUP · MARINHA DO BRASIL", (30, 60, 130))
    label(d, 760, 220, "COM EMPRESAS NACIONAIS", ramp(t, Wd("empresas nacionais")), 16, WHITE)

def h5(im, d, t, Wd):
    navio(d, 640, 500, 1.1, vira=-1, fogo=ramp(t, Wd("incendio"), 0.6))
    p = ramp(t, Wd("discute"), 0.5)
    if p > 0: bigtext(d, t, Wd("discute"), 640, 160, "A OGIVA EXPLODIU?", 44, GOLD)
    tag(d, t, Wd("combustivel que sobrou"), 640, 640, "COMBUSTÍVEL QUE SOBROU NO MÍSSIL → INCÊNDIO".replace("→", "="), RED)

@larga
def h6(im, d, t, Wd):
    ny = _mar_y(); tc = Wd("canhoes")
    navio(d, 1000, ny, 0.8, vira=-1)
    hit = tc + 1.6
    if t < hit:
        x = 100 + (800 - 100) * ramp(t, 0, hit, ); missil(d, x, ny - 12, 0.5, 0)
    else: explosao(d, t, hit, 800, ny - 12, 45)
    if t > tc - 0.4: tracer(d, t, tc - 0.4, 840, ny - 40, n=16, cad=0.08, ang=172, alcance=200)
    tag(d, t, Wd("subsonico"), 400, 150, "RÁPIDO E BAIXO, MAS SUBSÔNICO", STEEL2)
    label(d, 640, 210, "CANHÕES E MÍSSEIS SÓ PARA ISSO", ramp(t, tc), 16, WHITE)
    bigtext(d, t, Wd("rente"), 640, 640, "RENTE À ÁGUA", 48)

# =============== 07 CRUZEIRO ===============
@larga
def c1(im, d, t, Wd):
    off = NOW[0] * 260
    morros(d, off)
    hy = min(relevo(x, off) for x in range(560, 720, 10)) - 30
    cruzeiro(d, 640, hy + bob(3), 1.0)
    callout(d, t, Wd("asas"), 640, hy + 6, 420, 220, "ASAS + MOTOR A JATO")
    tag(d, t, Wd("colado no chao"), 640, 140, "COLADO NO CHÃO, DESVIANDO DE MORROS", (30, 60, 130))
    label(d, 900, 220, "CENTENAS OU MILHARES DE KM", ramp(t, Wd("centenas")), 15, WHITE)

@larga
def c2(im, d, t, Wd):
    cidade(d, 640, 255, 700, 1280, cor=(50, 60, 80))
    td = Wd("caiu sobre"); hit = td + 1.4
    if t < td: x, y, ang = voo(t, 0, td, (-200, 200), (800, 260))
    else: x, y, ang = voo(t, td, 1.4, (800, 260), (980, 600), curva="acelera"); ang = -40
    if t < hit: v1(d, x, y, 0.9, ang)
    explosao_chao(d, t, hit, 980, 620, 70)
    numcard(d, t, Wd("1944"), 250, 140, "1944", "V-1 · “BOMBA VOADORA”", 280)
    label(d, 1000, 680, "LONDRES", ramp(t, Wd("londres")), 16, WHITE)

@larga
def c3(im, d, t, Wd):
    ny = _mar_y(); tl = Wd("tomahawk")
    navio(d, 360, ny, 0.8)
    if t > tl:
        k = t - tl
        if k < 1.2: x, y, ang, asas = 360, ny - 60 - 200 * k, 90, 0.0
        else:
            u = min(1, (k - 1.2) / 3.0); x, y = 360 + 1100 * u, ny - 300 + 80 * u; ang, asas = 90 * max(0, 1 - (k - 1.2) / 0.6), ramp(k, 1.2, 0.5)
        cruzeiro(d, x, y, 0.7, ang, asas=asas, chama=1)
        if k < 1.5: smoke(d, 360, ny - 50, 40 + 30 * k, int(160 * (1 - k / 1.5)), col=(220, 220, 225))
    numcard(d, t, Wd("1991"), 960, 150, "1991", "GUERRA DO GOLFO", 240)
    tag(d, t, Wd("centenas deles"), 960, 260, "CENTENAS DISPARADOS", (30, 60, 130))
    label(d, 960, 310, "DE NAVIOS E SUBMARINOS", ramp(t, Wd("submarinos")), 16, WHITE)

@larga
def c4(im, d, t, Wd):
    tl = Wd("lancado pelo astros")
    b = lancador(d, 250, 640, 0.9, 40, cor=SAND, caixa=(150, 136, 104))
    if t > tl:
        k = t - tl
        if k < 0.9: x, y, ang = b[0] + 120 * k, b[1] - 120 * k, 40
        else:
            u = min(1, (k - 0.9) / 3.0); x, y, ang = b[0] + 108 + 1100 * u, b[1] - 108 - 60 * u, 40 * max(0, 1 - (k - 0.9) / 0.5)
        cruzeiro(d, x, y, 0.6, ang, asas=ramp(k, 0.9, 0.4), chama=1)
    tag(d, t, Wd("avtm"), 900, 150, "AV-TM 300", (30, 60, 130))
    bandeira(d, 1110, 150, None, 60, 40, int(255 * ramp(t, Wd("avtm"))), br=True)
    numcard(d, t, Wd("300 quilometros"), 900, 300, "~300 KM", "ALCANCE", 220)

def c5(im, d, t, Wd):
    off = NOW[0] * 120
    pts = [(160, 640)] + [(x, 560 - 60 * math.sin((x + off) / 90) ** 2) for x in range(160, 1121, 10)] + [(1120, 640)]
    d.polygon(P(*pts), fill=A((44, 60, 46), 255))
    cruzeiro(d, 640, 360, 0.9)
    for i in range(4):
        u = ((NOW[0] * 2 + i / 4) % 1); d.line(P((640, 380 + u * 150), (640, 395 + u * 150)), fill=A(GOLD, 220 * (1 - u)), width=3 * S)
    tm = Wd("mapa guardado")
    if t > tm:
        d.rounded_rectangle(P((240, 150), (560, 260)), 10 * S, fill=(12, 20, 34, 235), outline=A(LINE, 255), width=S)
        mp = [(250 + i * 6, 240 - 50 * math.sin((640 - 160 + i * 6 * 1.6 + off) / 90) ** 2) for i in range(50)]
        d.line(P(*mp), fill=A((80, 200, 120), 255), width=2 * S)
        label(d, 400, 280, "MAPA NA MEMÓRIA", ramp(t, tm), 14, GOLD)
    tg = Wd("gps")
    if t > tg:
        satelite(d, 1000, 170, 1.0)
        for i in range(8):
            u = ((NOW[0] * 1.5 + i / 8) % 1); d.ellipse(P((1000 - 3 - 360 * u, 180 - 3 + 180 * u), (1000 + 3 - 360 * u, 180 + 3 + 180 * u)), fill=A(GOLD, 220))
        label(d, 1000, 230, "+ GPS", ramp(t, tg), 18, GOLD)
    label(d, 640, 680, "COMPARA O RELEVO EMBAIXO COM O MAPA", ramp(t, Wd("comparava")), 16, WHITE)

@larga
def c6(im, d, t, Wd):
    tp = Wd("ponta da asa"); k = ramp(t, tp + 0.3, 0.6)
    vx, vy = 560, 320
    if t < tp + 0.9: v1(d, vx, vy + bob(3), 0.9)
    else:
        u = t - tp - 0.9; v1(d, vx + 120 * u, vy + 150 * u * u, 0.9, ang=-60 * min(1, u * 2))
        if vy + 150 * u * u > 600: explosao_chao(d, t, tp + 0.9 + math.sqrt(280 / 150), vx + 120 * math.sqrt(280 / 150), 620, 50)
    sx = vx - 40 + 30 * k
    caca(d, sx, vy + 46 - 20 * k, 0.9, "spit", ang=-12 * k * (1 - ramp(t, tp + 1.2, 0.5)), cor=(110, 118, 84))
    tag(d, t, Wd("tao lenta"), 640, 150, "A V-1 ERA LENTA", STEEL2)
    label(d, 640, 210, "A PONTA DA ASA DESEQUILIBRAVA A BOMBA", ramp(t, tp), 18, GOLD)

@larga
def c7(im, d, t, Wd):
    x, y, _ = voo(t, 0, 6, (-200, 330), (1100, 320))
    hit = Wd("pode ser derrubada") + 0.6
    if t < hit: cruzeiro(d, x, y, 0.8)
    persegue(d, t, hit - 1.6, 1.6, (1100, 680), lambda tt: voo(tt, 0, 6, (-200, 330), (1100, 320))[:2], s=0.5, expl=55)
    tag(d, t, Wd("subsonica"), 640, 150, "A MAIORIA É SUBSÔNICA", STEEL2)

def c8(im, d, t, Wd):
    p1 = ramp(t, 0.1); p2 = ramp(t, Wd("hipersonico"))
    for i, (p, txt) in enumerate(((p1, "UM CAÇA MANOBRANDO"), (p2, "UM MÍSSIL HIPERSÔNICO"))):
        cx = 380 + i * 520
        d.rounded_rectangle(P((cx - 230, 220), (cx + 230, 500)), 16 * S, fill=A((20, 30, 52), 255 * p), outline=A(GOLD, 255 * p), width=2 * S)
        if p > 0:
            if i == 0: caca(d, cx + 60 * math.sin(NOW[0] * 2), 340 + 30 * math.sin(NOW[0] * 3), 0.7, "f16", ang=20 * math.sin(NOW[0] * 2), a=int(255 * p))
            else: missil(d, cx - 100 + ((NOW[0] * 300) % 200), 340, 0.9, 0, a=int(255 * p))
            label(d, cx, 450, txt, p, 16, WHITE)
    label(d, 640, 360, "OU", p2, 30, GOLD)
    tag(d, t, Wd("escreve"), 640, 600, "ESCREVE NOS COMENTÁRIOS", RED)
    bigtext(d, t, Wd("devagar"), 640, 130, "DEVAGAR, MAS ESCONDIDO", 44)

# =============== 08 ANTIRRADAR ===============
@larga
def x1(im, d, t, Wd):
    tv = Wd("voa direto"); hit = tv + 2.0
    if t < hit: radar(d, 1000, 640, 1.0, t)
    explosao_chao(d, t, hit, 1000, 640, 70)
    tr = Wd("receptor")
    m = persegue(d, t, tv, 2.0, (150, 220), (1000, 590), s=0.7, expl=0, curva=-40, explode=False)
    if t < tv:
        missil(d, 300, 260, 1.4, 0, chama=0)
        if t > Wd("ouvidas"):
            for i in range(3):
                r = 20 + ((NOW[0] * 50 + i * 15) % 45)
                d.arc(P((356 - r, 260 - r), (356 + r, 260 + r)), 150, 210, fill=(236, 196, 96, int(220 * (1 - r / 65))), width=3 * S)
    callout(d, t, tr, 356, 260, 520, 140, "RECEPTOR NA PONTA")
    label(d, 640, 680, "ESCUTA O SINAL E VOA ATÉ A ANTENA", ramp(t, Wd("escuta")), 16, GOLD)

@larga
def x2(im, d, t, Wd):
    tr = Wd("ligarem o radar")
    radar(d, 1050, 640, 0.9, t, ondas=t > tr, alvo=(500, 250))
    x, y, ang = voo(t, 0, 7, (-200, 260), (1100, 200))
    caca(d, x, y, 0.8, "f5", cor=(110, 118, 100))
    if t > tr + 0.8: persegue(d, t, tr + 0.8, 2.0, voo(tr + 0.8, 0, 7, (-200, 260), (1100, 200))[:2], (1050, 590), s=0.5, expl=60)
    numcard(d, t, Wd("vietna"), 260, 150, "ANOS 60", "VIETNÃ", 220)
    tag(d, t, Wd("missao perigosa"), 760, 150, "MISSÃO: PROVOCAR AS DEFESAS", RED)

def x3(im, d, t, Wd):
    missil(d, 600, 340, 4.5, 0, chama=0.8, cor=(190, 196, 160))
    label(d, 640, 150, "HARM (EUA)", ramp(t, Wd("harman")), 26, GOLD)
    numcard(d, t, Wd("duas vezes"), 640, 560, "MACH 2+", "MAIS DE 2× A VELOCIDADE DO SOM", 340)

@larga
def x4(im, d, t, Wd):
    td = Wd("desligar")
    radar(d, 1000, 640, 1.0, t, ondas=t < td)
    if t > td: label(d, 1000, 500, "DESLIGADO", ramp(t, td), 15, RED)
    def f(tt):
        u = max(0, min(1, tt / 7.0))
        x = 100 + 900 * u; y = 200 + 300 * u
        if tt > td: y += 80 * math.sin((tt - td) * 2) ; x += 60 * (tt - td)
        return x, y, 0
    if t < 7.0:
        rastro(d, f, t, n=24, dt=0.05, cor=(225, 225, 230), a0=110, w=4)
        x, y, _ = f(t); x2, y2, _ = f(t + 0.03); missil(d, x, y, 0.6, math.degrees(math.atan2(-(y2 - y), x2 - x + 1e-6)), cor=(190, 196, 160))
    tag(d, t, td, 640, 150, "DEFESA SIMPLES: DESLIGAR", (30, 60, 130))
    label(d, 640, 210, "O MÍSSIL ANTIGO PERDE O ALVO", ramp(t, Wd("perdi o alvo")), 18, GOLD)

@larga
def x5(im, d, t, Wd):
    tm = Wd("memoria"); toff = tm + 0.6; hit = toff + 2.8
    radar(d, 1000, 640, 1.0, t, ondas=t < toff)
    d.line(P((1000, 560), (1000, 600)), fill=A(RED, 255 * ramp(t, tm)), width=3 * S)
    d.ellipse(P((988, 540), (1012, 564)), fill=A(RED, 255 * ramp(t, tm)))
    label(d, 1000, 500, "PONTO GUARDADO", ramp(t, tm), 14, RED)
    persegue(d, t, 0.2, hit - 0.2, (100, 200), (1000, 600), s=0.6, expl=70, cor=(190, 196, 160))
    tg = Wd("gps")
    if t > tg: satelite(d, 640, 140, 0.9); label(d, 640, 190, "GPS", ramp(t, tg), 16, GOLD)
    tag(d, t, Wd("os novos"), 640, 660, "OS NOVOS SEGUEM ATÉ O PONTO, MESMO COM O RADAR APAGADO", (30, 60, 130))

def x6(im, d, t, Wd):
    for i, (w, txt, on) in enumerate((("nunca ligar", "RADAR DESLIGADO: NÃO VÊ NADA", False), ("desligado tambem", "RADAR LIGADO: VIRA ALVO", True))):
        cx = 380 + i * 520; p = ramp(t, Wd(w) if i == 0 else Wd("enxerga nada") + 0.3)
        d.rounded_rectangle(P((cx - 230, 200), (cx + 230, 520)), 16 * S, fill=A((20, 30, 52), 255 * p), outline=A(GOLD, 200 * p), width=2 * S)
        if p > 0:
            radar(d, cx, 460, 0.8, t, ondas=on)
            label(d, cx, 490, txt, p, 13, RED if on else GREY)
            if on: missil(d, cx - 160 + 40 * math.sin(NOW[0]), 260, 0.5, -30, cor=(190, 196, 160))
    bigtext(d, t, Wd("ligou"), 640, 620, "LIGOU, VIROU ALVO", 50)

# =============== 09 ANTIAÉREO DE LONGO ALCANCE ===============
@larga
def y1(im, d, t, Wd):
    tr = Wd("radar enorme"); tc = Wd("centro de comando"); tl = Wd("caminhoes lancadores")
    if t > tr: radar(d, 260, 640, 1.2 * pop(ramp(t, tr, 0.5)) + 0.01, t)
    if t > tc:
        p = pop(ramp(t, tc, 0.5)); d.rectangle(P((480, 640 - 80 * p), (640, 640)), fill=A((96, 104, 72), 255)); label(d, 560, 660, "COMANDO", p, 13, WHITE)
    for i in range(3):
        if t > tl + i * 0.3: lancador(d, 820 + i * 170, 640, 0.45, 50 * ramp(t, tl + i * 0.3, 0.6), cor=(96, 104, 72), caixa=(84, 92, 64))
    if t > tl + 1.2:
        for x in (560, 820, 990, 1160):
            for j in range(8):
                u = j / 8; d.line(P((260 + (x - 260) * u, 560), (266 + (x - 260) * u, 560)), fill=A(GOLD, 160), width=2 * S)
    tag(d, t, 0.2, 640, 150, "UM SISTEMA INTEIRO", (30, 60, 130))

@larga
def y2(im, d, t, Wd):
    jt = lambda tt: (1250 - 70 * tt, 170 + 10 * math.sin(tt))
    td = Wd("o missil e disparado")
    hit = td + 2.6
    if t < hit: caca(d, *jt(t), 0.6, "su27", vira=-1, cor=(150, 90, 80))
    radar(d, 200, 640, 0.9, t, alvo=jt(t))
    b = lancador(d, 600, 640, 0.5, 60, cor=(96, 104, 72), caixa=(84, 92, 64))
    if t > Wd("calcula"):
        ix, iy = jt(hit)
        for j in range(14):
            u = j / 14; d.line(P((b[0] + (ix - b[0]) * u, b[1] + (iy - b[1]) * u), (b[0] + 6 + (ix - b[0]) * u, b[1] + (iy - b[1]) * u)), fill=A(GOLD, 140), width=2 * S)
        label(d, ix, iy + 50, "PONTO DE ENCONTRO", ramp(t, Wd("calcula")), 13, GOLD)
    persegue(d, t, td, 2.6, (b[0], b[1]), jt, s=0.55, expl=60, curva=60)
    label(d, 640, 690, "O RADAR ENCONTRA O ALVO A CENTENAS DE KM", ramp(t, 0.2), 16, WHITE)

@larga
def y3(im, d, t, Wd):
    ts = Wd("skud"); hit = ts + 2.4
    sx = lambda tt: (200 + 300 * (tt - ts + 1.5), 80 + 160 * (tt - ts + 1.5))
    if t < hit: v2(d, *sx(t), 0.5, -30, chama=0)
    b = lancador(d, 1050, 640, 0.6, 55, vira=-1, cor=(160, 150, 120), caixa=(140, 130, 104))
    persegue(d, t, ts, 2.4, (b[0], b[1]), sx, s=0.5, expl=60, curva=40)
    numcard(d, t, Wd("1991"), 260, 600, "1991", "GUERRA DO GOLFO", 240)
    tag(d, t, Wd("patriot"), 900, 150, "PATRIOT (EUA)", (30, 60, 130))
    label(d, 400, 150, "SCUDS DO IRAQUE", ramp(t, ts), 16, RED)

def y4(im, d, t, Wd):
    cx, cy = 640, 400
    lancador(d, cx, cy + 40, 0.35, 50, cor=(96, 104, 72), caixa=(84, 92, 64))
    k = ramp(t, Wd("400"), 2.0)
    for i in range(1, 5):
        r = 70 * i * k
        d.ellipse(P((cx - r, cy - r * 0.55), (cx + r, cy + r * 0.55)), outline=A(GOLD, 220 - 40 * i), width=2 * S)
        label(d, cx + r, cy - 10, f"{i * 100} KM", k, 12, GOLD, "l")
    numcard(d, t, Wd("400"), 640, 620, "ATÉ 400 KM", "S-400 · SEGUNDO A FABRICANTE", 340)
    label(d, 640, 140, "S-400 (RÚSSIA)", ramp(t, Wd("russo s")), 24, GOLD)

def y5(im, d, t, Wd):
    numcard(d, t, Wd("quase todos"), 360, 300, "QUASE TODOS", "ANUNCIADO EM 1991", 300)
    xmark(d, t, Wd("analises") + 0.6, 510, 260, 26)
    paper(im, t, Wd("analises"), 900, 380, "RELATÓRIO", lines=6, sub="CONGRESSO DOS EUA", rot=-3, w=380, h=430)
    numcard(d, t, Wd("bem menor"), 900, 630, "BEM MENOS", "ANÁLISES POSTERIORES", 280)
    tag(d, t, Wd("a licao"), 360, 520, "ANUNCIADO ≠ COMPROVADO".replace("≠", "É DIFERENTE DE"), RED)

@larga
def y6(im, d, t, Wd):
    tl = Wd("ligado e alvo"); hit = tl + 2.2
    if t < hit: radar(d, 900, 640, 1.0, t)
    explosao_chao(d, t, hit, 900, 640, 70)
    persegue(d, t, tl, 2.2, (100, 150), (900, 590), s=0.6, expl=0, explode=False, cor=(190, 196, 160))
    tag(d, t, Wd("precisa ficar ligado"), 640, 150, "O RADAR PRECISA FICAR LIGADO", STEEL2)
    bigtext(d, t, Wd("alcancia enorme"), 640, 300, "ALCANCE ENORME, ALVO ENORME", 42)

# =============== 10 BALÍSTICO ===============
def _arco_bal(tt, t0, dur, x0=200, x1=1080, h=480):
    u = max(0.0, min(1.0, (tt - t0) / dur))
    x = x0 + (x1 - x0) * u; yb = arco_terra_y(x0) + (arco_terra_y(x1) - arco_terra_y(x0)) * u
    return x, yb - h * 4 * u * (1 - u), u

def k1(im, d, t, Wd):
    terra(d)
    tl = 0.3; dur = 9.0; toff = Wd("o motor apaga")
    x, y, u = _arco_bal(t, tl, dur); x2, y2, _ = _arco_bal(t + 0.05, tl, dur)
    pts = [_arco_bal(tl + dur * i / 40, tl, dur)[:2] for i in range(41)]
    for i in range(0, 40, 2):
        d.line(P(pts[i], pts[i + 1]), fill=A(GOLD, 120 * ramp(t, Wd("curva"))), width=2 * S)
    if u < 1: v2(d, x, y, 0.45, math.degrees(math.atan2(-(y2 - y), x2 - x)), chama=1 if t < toff else 0)
    else: explosao(d, t, tl + dur, x, y, 50)
    tag(d, t, Wd("so no comeco"), 640, 140, "MOTOR SÓ NO COMEÇO", (40, 120, 70))
    tag(d, t, toff, 640, 200, "DEPOIS: QUEDA, COMO UMA PEDRA", STEEL2)
    label(d, 640, 260, "ÀS VEZES PARA FORA DA ATMOSFERA", ramp(t, Wd("atmosfera")), 15, WHITE)

@larga
def k2(im, d, t, Wd):
    cidade(d, 600, 255, 760, 1280, cor=(40, 50, 70))
    d.rectangle(P((0, 600), (1280, 720)), fill=(14, 18, 24, 255))
    ts = 0.3; tq = Wd("caia sobre")
    if t < tq:
        y = 600 - 700 * ramp(t, ts, tq - ts) ** 1.5; v2(d, 220, y, 0.6, 90)
    else:
        k = (t - tq) / 1.4
        if k < 1: v2(d, 900 + 60 * k, -100 + 690 * k, 0.6, -80, chama=0)
        else: explosao_chao(d, t, tq + 1.4, 960, 600, 80)
    numcard(d, t, Wd("1944"), 260, 150, "1944", "V-2 (ALEMANHA)", 240)
    numcard(d, t, Wd("80"), 640, 150, "80+ KM", "DE ALTITUDE", 230)
    tag(d, t, Wd("sem aviso"), 1000, 150, "SEM AVISO NENHUM", RED)

def k3(im, d, t, Wd):
    terra(d)
    ti = Wd("intercontinentais"); dur = 6.0
    x, y, u = _arco_bal(t, ti, dur, 60, 1220, 520); x2, y2, _ = _arco_bal(t + 0.05, ti, dur, 60, 1220, 520)
    if t > ti and u < 1: v2(d, x, y, 0.35, math.degrees(math.atan2(-(y2 - y), x2 - x)), chama=1 if u < 0.2 else 0)
    if t > ti:
        pts = [_arco_bal(ti + dur * i / 40, ti, dur, 60, 1220, 520)[:2] for i in range(int(40 * min(1, u)) + 1)]
        if len(pts) > 1: d.line(P(*pts), fill=A(GOLD, 160), width=2 * S)
    stopwatch(d, 1120, 160, 50, ramp(t, ti, 6.0))
    numcard(d, t, Wd("meia hora"), 900, 160, "~30 MIN", "ATRAVESSA O PLANETA", 260)

def k4(im, d, t, Wd):
    d.polygon(P((140, 620), (140, 360), (640, 230), (1140, 360), (1140, 620)), fill=(30, 34, 40, 255))
    for i in range(3): v2(d, 300 + i * 120, 470, 0.5, 90, chama=0, a=200)
    for i in range(5):
        a_ = Ator(700 + i * 85, 610, 0.85, farda=(150, 140, 120), capacete=False, arma=None, vira=-1)
        a_.acao(0.2 + i * 0.3, "walk", ate=640 + i * 85 - 150, vel=110); a_.desenhar(d, t)
    tag(d, t, Wd("fabricas"), 640, 150, "FÁBRICAS SUBTERRÂNEAS · TRABALHO FORÇADO", RED)
    label(d, 640, 680, "MAIS MORTES NA FABRICAÇÃO DO QUE NOS ATAQUES", ramp(t, Wd("mais do que")), 18, GOLD)

def k5(im, d, t, Wd):
    terra(d)
    tl = 0.0; dur = 7.0; tp = Wd("previsivel"); hit = Wd("interceptado") + 0.8
    x, y, u = _arco_bal(t, tl, dur); x2, y2, _ = _arco_bal(t + 0.05, tl, dur)
    if t > tp:
        pts = [_arco_bal(tl + dur * i / 40, tl, dur)[:2] for i in range(41)]
        for i in range(int(40 * min(1, u)), 40, 2): d.line(P(pts[i], pts[i + 1]), fill=A(GOLD, 200), width=2 * S)
        label(d, 900, 180, "CURVA CALCULADA", ramp(t, tp), 15, GOLD)
    if t < hit: v2(d, x, y, 0.4, math.degrees(math.atan2(-(y2 - y), x2 - x)), chama=0)
    else: explosao(d, t, hit, *_arco_bal(hit, tl, dur)[:2], 50)
    if t > hit - 1.6: persegue(d, t, hit - 1.6, 1.6, (1100, arco_terra_y(1100)), _arco_bal(hit, tl, dur)[:2], s=0.4, explode=False)
    tag(d, t, Wd("rapidissimo"), 400, 140, "RAPIDÍSSIMO NA DESCIDA", STEEL2)
    bigtext(d, t, Wd("sobe e"), 640, 300, "SOBE, E SÓ CAI", 50)

# =============== 11 HIPERSÔNICO ===============
def u1(im, d, t, Wd):
    for mk, xx in ((1, 300), (5, 1000)):
        d.line(P((xx, 420), (xx, 520)), fill=A(GOLD if mk == 5 else LINE, 255), width=3 * S)
        label(d, xx, 540, f"MACH {mk}", 1, 15, GOLD if mk == 5 else GREY)
    k = (NOW[0] * 1.3) % 1.0
    missil(d, -100 + 1500 * k, 470, 0.8, 0)
    d.line(P((-100 + 1500 * k - 50, 470), (-100 + 1500 * k - 400, 470)), fill=(255, 255, 255, 90), width=4 * S)
    numcard(d, t, Wd("cinco vezes"), 640, 200, "MACH 5+", "5× A VELOCIDADE DO SOM", 300)
    numcard(d, t, Wd("6 mil"), 640, 640, "~6.000 KM/H", "", 260)

def u2(im, d, t, Wd):
    terra(d)
    tn = Wd("novidade e manobrar")
    x, y, u = _arco_bal(t, 0, 3.0); x2, y2, _ = _arco_bal(t + 0.05, 0, 3.0)
    if t < 3.0: v2(d, x, y, 0.35, math.degrees(math.atan2(-(y2 - y), x2 - x)), chama=0)
    label(d, 900, 160, "O BALÍSTICO JÁ PASSA DE MACH 5 NA DESCIDA", ramp(t, Wd("ja passa")), 15, WHITE)
    if t > tn:
        k = (t - tn) / 6.0
        gx = 150 + 1000 * min(1, k); gy = 380 + 60 * math.sin(k * 14) * min(1, k * 3)
        missil(d, gx, gy, 1.1, 20 * math.cos(k * 14), chama=0, cor=(60, 64, 72))
        glow(d, gx + 40, gy, 40, 200, (255, 160, 90))
        tag(d, t, tn, 640, 230, "A NOVIDADE É MANOBRAR", RED)
    label(d, 640, 290, "PLANA NA BEIRA DA ATMOSFERA E MUDA DE DIREÇÃO", ramp(t, Wd("planando")), 15, GOLD)

def u3(im, d, t, Wd):
    terra(d)
    pts = [_arco_bal(i / 40, 0, 1, 150, 1150, 380)[:2] for i in range(41)]
    for i in range(0, 40, 2): d.line(P(pts[i], pts[i + 1]), fill=A(GOLD, 150), width=2 * S)
    label(d, 300, 220, "O QUE O RADAR ESPERA", 1, 14, GOLD, "l")
    k = min(1, t / 6.0)
    real = [(150 + 1000 * kk, _arco_bal(kk, 0, 1, 150, 1150, 380)[1] + 90 * math.sin(kk * 9)) for kk in [i / 60 * k for i in range(61)]]
    if len(real) > 1: d.line(P(*real), fill=A(RED, 230), width=3 * S)
    gx, gy = real[-1]; missil(d, gx, gy, 0.5, 0, chama=0, cor=(60, 64, 72))
    tag(d, t, Wd("nao sabe"), 640, 150, "O RADAR NÃO SABE ONDE ELE VAI CAIR", RED)

def u4(im, d, t, Wd):
    numcard(d, t, Wd("2019"), 360, 330, "2019", "AVANGARD · RÚSSIA", 280)
    tag(d, t, Wd("china"), 860, 290, "CHINA", STEEL2)
    tag(d, t, Wd("estados unidos"), 860, 360, "ESTADOS UNIDOS", STEEL2)
    label(d, 860, 430, "DESENVOLVEM OS SEUS", ramp(t, Wd("desenvolvem")), 15, WHITE)
    planta(d, 640, 560, 0.5, "sexta", rumo=0, a=int(255 * ramp(t, 0.2)), cor=(60, 64, 72))

@larga
def u5(im, d, t, Wd):
    tl = Wd("lancado de aviao")
    jx, jy, _ = voo(t, 0, 8, (-200, 200), (1400, 180))
    caca(d, jx, jy, 0.8, "mig25")
    tp = Wd("patriot")
    kf = lambda tt: (voo(tl, 0, 8, (-200, 200), (1400, 180))[0] + 300 * (tt - tl), 230 + 80 * (tt - tl) ** 2)
    hit = tp + 1.0
    if tl < t < hit:
        x, y = kf(t); missil(d, x, y, 0.6, -20 * min(1, t - tl), cor=(60, 64, 72))
    if t > hit - 1.6: persegue(d, t, hit - 1.6, 1.6, (1150, 650), kf, s=0.5, expl=60)
    tag(d, t, Wd("quinza"), 640, 140, "KINZHAL · LANÇADO DE AVIÃO", (30, 60, 130))
    numcard(d, t, Wd("2023"), 260, 600, "2023", "UCRÂNIA ANUNCIA ABATE", 270)

def u6(im, d, t, Wd):
    h = ramp(t, Wd("esquenta"), 2.5)
    missil(d, 560, 350, 4.0, 0, chama=0, cor=(60, 64, 72))
    glow(d, 720, 350, 120 * h + 10, int(230 * h), (255, int(200 - 120 * h), 80))
    d.arc(P((700 - 60, 350 - 90), (700 + 120, 350 + 90)), 110, 250, fill=A((255, 180, 120), 200 * h), width=4 * S)
    thermometer(d, 1080, 400, h)
    label(d, 1080, 600, "MILHARES DE GRAUS", h, 16, RED)
    label(d, 560, 520, "PRECISA SOBREVIVER AO PRÓPRIO VOO", ramp(t, Wd("sobreviver")), 16, WHITE)
    bigtext(d, t, Wd("rapido nao basta"), 640, 150, "RÁPIDO NÃO BASTA. TEM QUE DESVIAR.", 40)

# =============== 12 INTERCEPTADOR ===============
def _bateria(d, x=1040, y=620, s=0.55): return lancador(d, x, y, s, 55, vira=-1, cor=(150, 140, 110), caixa=(130, 120, 96))

def d1(im, d, t, Wd):
    cidade(d, 620, 255, 760, 1280)
    d.rectangle(P((0, 620), (1280, 720)), fill=(14, 18, 24, 255))
    b = _bateria(d, 640, 640)
    fx = lambda tt: (60 + 180 * tt, 120 + 100 * tt)
    hit = 3.2
    if t < hit: foguete(d, *fx(t), 0.8, -30, chama=0.6)
    persegue(d, t, 1.4, 1.8, (b[0], b[1]), fx, s=0.5, expl=55)
    tag(d, t, 0.3, 640, 140, "DERRUBA MÍSSEIS E FOGUETES EM PLENO AR", (30, 60, 130))

def d2(im, d, t, Wd):
    cidade(d, 620, 255, 700, 1280)
    d.rectangle(P((0, 620), (1280, 720)), fill=(14, 18, 24, 255))
    b = _bateria(d, 1000, 640)
    for i in range(5):
        t0 = 0.3 + i * 1.1; dur = 3.0
        fx = lambda tt, t0=t0, i=i: (-60 + 300 * (tt - t0), 140 + i * 30 + 60 * (tt - t0) + 20 * (tt - t0) ** 2)
        hit = t0 + 2.4
        if t0 < t < hit: foguete(d, *fx(t), 0.6, -20, chama=0.5); rastro(d, lambda tt: (*fx(max(tt, t0)), 0), t, n=12, dt=0.05, cor=(200, 200, 200), a0=80, w=3)
        if t > hit - 1.3: persegue(d, t, hit - 1.3, 1.3, (b[0], b[1]), fx, s=0.4, expl=45)
    numcard(d, t, Wd("2011"), 260, 600, "2011", "DOMO DE FERRO · ISRAEL", 280)
    label(d, 640, 140, "CONTRA FOGUETES DE CURTO ALCANCE", ramp(t, Wd("curto alcance")), 18, GOLD)

def d3(im, d, t, Wd):
    terra(d)
    tb = Wd("batendo de frente"); hit = tb + 0.3
    wx = lambda tt: (300 + 120 * tt, 120 + 60 * tt)
    ix = lambda tt: (1100 - 230 * (tt - (hit - 2.0)), 520 - 180 * (tt - (hit - 2.0)))
    if t < hit:
        v2(d, *wx(t), 0.35, -30, chama=0)
        if t > hit - 2.0: missil(d, *ix(t), 0.6, 140, cor=(230, 232, 236))
    else:
        k = t - hit; px, py = wx(hit)
        starburst(d, px, py, 80 * min(1, k * 4) + 10, int(255 * max(0, 1 - k)))
        fragments(d, px, py, 40 + 160 * min(1, k), int(255 * max(0, 1 - k / 2)))
    tag(d, t, Wd("nem levam"), 640, 140, "SEM EXPLOSIVO: DESTRÓI PELO CHOQUE", RED)
    label(d, 640, 200, "THAAD (EUA) · ARROW 3 (ISRAEL)", ramp(t, Wd("thaad")), 16, GOLD)
    label(d, 640, 250, "ÀS VEZES FORA DA ATMOSFERA", ramp(t, Wd("fora da atmosfera")), 15, WHITE)

def d4(im, d, t, Wd):
    cidade(d, 620, 255, 760, 1280)
    d.rectangle(P((0, 620), (1280, 720)), fill=(14, 18, 24, 255))
    d.rectangle(P((60, 618), (560, 622)), fill=(60, 80, 50, 255)); label(d, 300, 650, "CAMPO VAZIO", 1, 13, GREY)
    b = _bateria(d, 680, 640, 0.45)
    tr = Wd("radar calcula")
    f1 = lambda tt: (100 + 150 * tt, 100 + 110 * tt * 1.0 + 8 * tt * tt)
    f2 = lambda tt: (60 + 140 * tt, 140 + 70 * tt + 14 * tt * tt)
    hit1 = tr + 3.0
    if t < hit1: foguete(d, *f1(t), 0.6, -35, chama=0.4)
    if t > tr:
        pts = [f1(tr + i * 0.3) for i in range(20)]; pts = [p for p in pts if p[1] < 620]
        for i in range(0, len(pts) - 1, 2): d.line(P(pts[i], pts[i + 1]), fill=A(RED, 180), width=2 * S)
        pts = [f2(tr + i * 0.3) for i in range(20)]; pts = [p for p in pts if p[1] < 620]
        for i in range(0, len(pts) - 1, 2): d.line(P(pts[i], pts[i + 1]), fill=A(GREY, 180), width=2 * S)
    persegue(d, t, hit1 - 1.4, 1.4, (b[0], b[1]), f1, s=0.4, expl=45)
    y2 = f2(t)[1]
    if y2 < 620: foguete(d, *f2(t), 0.6, -35, chama=0.4)
    else:
        tt = 0
        while f2(tt)[1] < 620: tt += 0.02
        explosao_chao(d, t, tt, f2(tt)[0], 620, 30)
    tag(d, t, Wd("campo vazio"), 300, 150, "CAMPO VAZIO: DEIXA CAIR", STEEL2)
    tag(d, t, Wd("nao dispara"), 960, 150, "CIDADE: INTERCEPTA", (40, 120, 70))

def d5(im, d, t, Wd):
    bars(d, t, Wd("dezenas de milhares"), 260, 600, [("INTERCEPTADOR", 100, RED), ("FOGUETE INIMIGO", 2, (40, 120, 70))], 100, 120, 160, 300)
    numcard(d, t, Wd("dezenas de milhares"), 1000, 300, "DEZENAS DE MIL", "US$ POR INTERCEPTADOR", 300)
    numcard(d, t, Wd("algumas centenas"), 1000, 460, "CENTENAS", "US$ POR FOGUETE", 260)

def d6(im, d, t, Wd):
    cidade(d, 620, 255, 700, 1280)
    d.rectangle(P((0, 620), (1280, 720)), fill=(14, 18, 24, 255))
    b = _bateria(d, 1000, 640)
    n_int = 6
    for i in range(12):
        t0 = 0.2 + i * 0.45
        fx = lambda tt, t0=t0, i=i: (-60 + 260 * (tt - t0), 100 + (i % 5) * 30 + 80 * (tt - t0) + 18 * (tt - t0) ** 2)
        hit = t0 + 2.4
        if i < n_int:
            if t0 < t < hit: foguete(d, *fx(t), 0.5, -25, chama=0.5)
            if t > hit - 1.2: persegue(d, t, hit - 1.2, 1.2, (b[0], b[1]), fx, s=0.35, expl=40)
        else:
            land = t0 + 3.2
            if t0 < t < land: foguete(d, *fx(t), 0.5, -30, chama=0.5)
            elif t >= land: explosao_chao(d, t, land, fx(land)[0], 620, 40)
    left = max(0, n_int - int(max(0, t - 1.4) / 0.45))
    numcard(d, t, 0.2, 260, 150, f"{left}", "INTERCEPTADORES", 220)
    tag(d, t, Wd("guerra de custo"), 760, 150, "UMA GUERRA DE CUSTO", RED)
    bigtext(d, t, Wd("acertar uma bala"), 640, 300, "ACERTAR UMA BALA COM OUTRA", 44)

# ---------------- itens ----------------
ITENS = [
    dict(titulo="FOGUETE NÃO GUIADO", nome="Foguete não guiado", st=st1, inicio="foguete nao guiado o avo", cenas=[
        ("primeiro a diferenca", "navy", "A DIFERENÇA", r1), ("o foguete nao guiado so", "navy", "POR DENTRO", r2),
        ("na segunda guerra", "campo", "SEGUNDA GUERRA", r3), ("o brasil e forte", "campo", "NO BRASIL", r4),
        ("que quase ninguem sabe errar", "campo", "EM SALVA", r5), ("segundo a fabricante", "navy", "OS NÚMEROS", r6)]),
    dict(titulo="ANTITANQUE", nome="Míssil antitanque", st=st2, inicio="tank o cacador de blindados", cenas=[
        ("ele e disparado por um soldado", "campo", "", t1), ("os primeiros eram", "campo", "GUIADO POR FIO", t2),
        ("em 1973", "dusk", "YOM KIPPUR", t3), ("o brasil tem o seu", "campo", "NO BRASIL", t4),
        ("o que quase ninguem sabe os modernos", "campo", "ATAQUE POR CIMA", t5), ("os limites vem dai cada", "navy", "O CUSTO", t6)]),
    dict(titulo="ANTIAÉREO PORTÁTIL", nome="Antiaéreo portátil", st=st3, inicio="anti aereo portatil o missil que cabe", cenas=[
        ("um soldado sozinho", "campo", "", p1), ("a maioria se guia", "navy", "COMO SE GUIA", p2),
        ("o americano stenger", "campo", "STINGER", p3), ("o exercito brasileiro usa", "navy", "NO BRASIL", p4),
        ("mas tem um porem o aviao", "ceu", "FLARES", p5), ("e por isso que o rbs", "campo", "RBS 70", p6),
        ("os limites vem dai ele alcanca", "ceu", "O LIMITE", p7)]),
    dict(titulo="AR-AR DE CURTO ALCANCE", nome="Ar-ar de curto alcance", st=st4, inicio="ar ar de curto alcance a arma", cenas=[
        ("e o missil que um caca", "ceu", "", q1), ("o mais famoso americano", "navy", "SIDEWINDER", q2),
        ("o brasil desenvolveu", "ceu", "NO BRASIL", q3), ("o que quase ninguem sabe o piloto", "navy", "VISOR NO CAPACETE", q4),
        ("e o missil aguenta", "navy", "FORÇA G", q5)]),
    dict(titulo="AR-AR DE LONGO ALCANCE", nome="Ar-ar de longo alcance", st=st5, inicio="ar ar de longo alcance o tiro", cenas=[
        ("ele e disparado contra", "ceu", "", w1), ("o americano amram", "ceu", "DISPARA E ESQUECE", w2),
        ("o europeu meteor", "navy", "METEOR", w3), ("e esse o missil", "ceu", "NO BRASIL", w4),
        ("no comeco isso", "navy", "VIETNÃ", w5), ("e muitas vezes o piloto", "ceu", "IDENTIFICAÇÃO", w6)]),
    dict(titulo="ANTINAVIO", nome="Míssil antinavio", st=st6, inicio="anti navil o pesadelo", cenas=[
        ("ele e lancado de um aviao", "mar", "", h1), ("o segredo e voar", "mar", "VOO RASANTE", h2),
        ("o mais famoso e o frances", "mar", "MALVINAS", h3), ("o brasil desenvolve", "mar", "NO BRASIL", h4),
        ("ate hoje se discute", "navy", "A DÚVIDA", h5), ("ele e rapido e baixo", "mar", "O LIMITE", h6)]),
    dict(titulo="MÍSSIL DE CRUZEIRO", nome="Míssil de cruzeiro", st=st7, inicio="missil de cruzeiro o aviao", cenas=[
        ("ele tem asas", "ceu", "COMO FUNCIONA", c1), ("o avo dele e a v1", "noite", "V-1", c2),
        ("o exemplo moderno", "mar", "TOMAHAWK", c3), ("o brasil tem o seu o avtm", "campo", "NO BRASIL", c4),
        ("o que quase ninguem sabe para nao", "navy", "COMO NÃO SE PERDE", c5), ("e a v1 era tao lenta", "ceu", "A PONTA DA ASA", c6),
        ("os limites vem dai a maioria", "ceu", "O LIMITE", c7), ("qual e o mais dificil", "navy", "", c8)]),
    dict(titulo="ANTIRRADAR", nome="Míssil antirradar", st=st8, inicio="missil anti radar o missil que caca", cenas=[
        ("todo radar funciona", "campo", "COMO FUNCIONA", x1), ("os americanos comecaram", "campo", "VIETNÃ", x2),
        ("hoje o mais conhecido", "navy", "HARM", x3), ("o operador do radar", "campo", "A DEFESA", x4),
        ("os novos guardam", "campo", "MEMÓRIA + GPS", x5), ("os limites vem dai se o radar", "navy", "O LIMITE", x6)]),
    dict(titulo="ANTIAÉREO DE LONGO ALCANCE", nome="Antiaéreo de longo alcance", st=st9, inicio="anti aereo de longo alcance o escudo", cenas=[
        ("ele nao e um missil sozinho", "campo", "UM SISTEMA", y1), ("o radar encontra o alvo", "ceu", "O ENCONTRO", y2),
        ("o americano patriot", "noite", "PATRIOT", y3), ("o russo s", "navy", "S-400", y4),
        ("mas tem um porem os numeros", "navy", "O PLACAR", y5), ("os limites vem dai o radar precisa", "campo", "O LIMITE", y6)]),
    dict(titulo="MÍSSIL BALÍSTICO", nome="Míssil balístico", st=st10, inicio="balistico o missil que vai ao espaco", cenas=[
        ("o motor queima", "espaco", "COMO FUNCIONA", k1), ("o primeiro foi a v2", "noite", "V-2", k2),
        ("depois vieram os intercontinentais", "espaco", "INTERCONTINENTAL", k3), ("o que quase ninguem sabe a v2", "navy", "A FÁBRICA", k4),
        ("os limites vem dai ele e rapidissimo", "espaco", "O LIMITE", k5)]),
    dict(titulo="MÍSSIL HIPERSÔNICO", nome="Míssil hipersônico", st=st11, inicio="missil hipersonico o missil que muda", cenas=[
        ("hipersonico quer dizer", "navy", "MACH 5", u1), ("o que a maioria entende", "espaco", "A NOVIDADE", u2),
        ("assim a curva deixa", "espaco", "IMPREVISÍVEL", u3), ("a russia declarou", "navy", "QUEM TEM", u4),
        ("e o russo quinza", "ceu", "KINZHAL", u5), ("os limites vem dai a esta velocidade", "navy", "O LIMITE", u6)]),
    dict(titulo="INTERCEPTADOR", nome="Míssil interceptador", st=st12, inicio="interceptador a bala que acerta", cenas=[
        ("e o missil feito para derrubar", "noite", "", d1), ("o mais famoso e o israelense", "noite", "DOMO DE FERRO", d2),
        ("os maiores como", "espaco", "PELO CHOQUE", d3), ("o que quase ninguem sabe o domo", "noite", "DE PROPÓSITO", d4),
        ("porque cada interceptador", "navy", "O CUSTO", d5), ("os limites vem dai e uma guerra", "noite", "O LIMITE", d6)]),
]
