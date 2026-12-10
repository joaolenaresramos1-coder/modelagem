"""Storyboard: Cada Tipo de Caça (Explicação Militar).
Regra do canal: todo verbo da narração vira AÇÃO na tela (avião decola, atira, pousa, sobe, explode...).
Gatilhos escritos como o whisper transcreveu o áudio (ex.: 'elis' = hélice, 'ajato' = a jato, 'me 25' = MiG-25)."""
import math
from kit import *
from jets import *
from anim import Ator

def larga(fn):
    fn.larga = True; return fn

def fly(d, t, t0, dur, p0, p1, modelo, s=1.0, arco=0.0, curva="linear", trilha=True, tcor=(255, 255, 255), **kw):
    """avião voando de p0 a p1 com rastro; devolve (x, y, ang)"""
    f = lambda tt: voo(tt, t0, dur, p0, p1, arco, curva)
    x, y, ang = f(t)
    if trilha and t > t0: rastro(d, f, t, cor=tcor, a0=70, w=4 * s)
    caca(d, x, y, s, modelo, ang=ang, **kw)
    return x, y, ang

def missil_voo(d, t, t0, dur, p0, p1, arco=0.0, s=0.7):
    if t < t0: return None
    f = lambda tt: voo(max(tt, t0), t0, dur, p0, p1, arco, "acelera")
    if t <= t0 + dur:
        rastro(d, f, t, n=30, dt=0.03, cor=(220, 220, 225), a0=120, w=5)
        x, y, ang = f(t); missil(d, x, y, s, ang); return None
    return p1

def tracer(d, t, t0, x0, y0, n=6, cad=0.12, vel=1600, ang=0.0, cor=(255, 220, 120), alcance=900):
    """rajada de traçantes saindo de (x0,y0)"""
    ca, sa = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    for j in range(n):
        k = t - (t0 + j * cad)
        if 0 <= k and k * vel < alcance:
            px, py = x0 + ca * k * vel, y0 + sa * k * vel
            d.line(P((px, py), (px - ca * 34, py - sa * 34)), fill=A(cor, 240), width=3 * S)
        if 0 <= k < 0.05: starburst(d, x0, y0, 16, 220, (255, 230, 150), 8)

def bombardeiro(d, x, y, s=1.0, a=255, vira=-1, cor=(120, 126, 120)):
    tf = lambda pts: [((x + px * s * vira) * S, (y + py * s) * S) for px, py in pts]
    d.polygon(tf([(130, 0), (110, -12), (-120, -12), (-140, -4), (-140, 6), (110, 10)]), fill=A(cor, a))
    d.polygon(tf([(-100, -12), (-128, -50), (-142, -50), (-136, -12)]), fill=A(_sh(cor, 0.8), a))
    d.polygon(tf([(30, 0), (-10, 0), (-20, 14), (24, 14)]), fill=A(_sh(cor, 1.15), a))
    for ex in (16, -6):
        (x0_, y0_), (x1_, y1_) = tf([(ex - 9, 10), (ex + 9, 20)])
        d.ellipse([min(x0_, x1_), y0_, max(x0_, x1_), y1_], fill=A(_sh(cor, 0.7), a))
    d.polygon(tf([(124, -4), (110, -12), (100, -12), (104, -4)]), fill=A((52, 86, 120), a))
    focus(-1, x, y, 300 * s, 80 * s)

def _sh(c, k): return tuple(int(max(0, min(255, v * k))) for v in c[:3])

def fardo(d, x, y, p, a=255):
    """fardo de algodão"""
    if p <= 0: return
    yy = y - (1 - pop(p)) * 40
    d.rounded_rectangle(P((x - 34, yy - 26), (x + 34, yy + 26)), 10 * S, fill=A((240, 236, 222), a * min(1, p * 2)))
    for k in (-14, 14): d.line(P((x + k, yy - 26), (x + k, yy + 26)), fill=A((150, 120, 80), a * min(1, p * 2)), width=3 * S)

def valvula(d, x, y, r=40, a=255):
    d.ellipse(P((x - r * 0.6, y - r * 1.4), (x + r * 0.6, y + r * 0.2)), fill=A((200, 220, 240), 70), outline=A(WHITE, a), width=2 * S)
    g = 0.6 + 0.4 * math.sin(NOW[0] * 9)
    d.line(P((x - r * 0.2, y - r * 0.2), (x, y - r * 0.8), (x + r * 0.2, y - r * 0.2)), fill=A((255, 170, 60), a * g), width=3 * S)
    glow(d, x, y - r * 0.5, r * 0.7, int(120 * g))
    d.rectangle(P((x - r * 0.5, y + r * 0.2), (x + r * 0.5, y + r * 0.6)), fill=A(STEEL2, a))

def bandeira(d, x, y, cores, w=90, h=60, a=255, br=False):
    if br:
        d.rectangle(P((x - w / 2, y - h / 2), (x + w / 2, y + h / 2)), fill=A((0, 150, 70), a))
        d.polygon(P((x - w * 0.42, y), (x, y - h * 0.4), (x + w * 0.42, y), (x, y + h * 0.4)), fill=A((250, 210, 30), a))
        d.ellipse(P((x - h * 0.24, y - h * 0.24), (x + h * 0.24, y + h * 0.24)), fill=A((30, 60, 150), a))
        return
    for i, c in enumerate(cores):
        d.rectangle(P((x - w / 2 + i * w / len(cores), y - h / 2), (x - w / 2 + (i + 1) * w / len(cores), y + h / 2)), fill=A(c, a))

def medidor(d, x, y, w, frac, txt, cor=GOLD, a=255, limite=None):
    """barra horizontal que enche (frac 0..1); limite = posição de uma linha vermelha"""
    d.rounded_rectangle(P((x, y), (x + w, y + 22)), 11 * S, fill=A((30, 40, 60), a), outline=A(LINE, a), width=S)
    d.rounded_rectangle(P((x + 3, y + 3), (x + 3 + max(16, (w - 6) * max(0, min(1, frac))), y + 19)), 8 * S, fill=A(cor, a))
    if limite is not None:
        lx = x + w * limite; d.line(P((lx, y - 10), (lx, y + 32)), fill=A(RED, a), width=3 * S)
    label(d, x, y - 22, txt, a / 255, 14, WHITE, "l")

def relevo(x, off):
    return 520 - 70 * max(0.0, math.sin((x + off) / 170)) - 30 * math.sin((x + off) / 61 + 1) ** 2

def morros(d, off, a=255):
    pts = [(0, 720)] + [(x, relevo(x, off)) for x in range(0, 1281, 16)] + [(1280, 720)]
    d.polygon(P(*pts), fill=A((44, 60, 46), a))

def rampa(d, x, y, a=255):
    d.polygon(P((x, y), (x + 90, y - 28), (x + 90, y)), fill=A((96, 104, 116), a))

# ---------------- adesivos ----------------
def st1(d): NOW[0] = 0.37; caca(d, 640, 300, 2.6, "p47")
def st2(d): caca(d, 640, 300, 2.6, "me262")
def st3(d): caca(d, 640, 300, 2.3, "mig25", chama=0.8)
def st4(d): caca(d, 640, 300, 2.8, "f5", fab=True)
def st5(d): caca(d, 640, 300, 2.6, "amx", fab=True, bombas=2)
def st6(d): caca(d, 640, 300, 2.3, "f15", misseis=2)
def st7(d): caca(d, 640, 300, 2.7, "a4", gancho=True)
def st8(d): caca(d, 640, 300, 2.6, "harrier", bocal=90)
def st9(d): caca(d, 640, 300, 2.6, "gripen", fab=True, misseis=1, bombas=1)
def st10(d): planta(d, 640, 300, 2.0, "f117", rumo=20)
def st11(d): planta(d, 640, 300, 1.9, "sexta", rumo=20)
def st12(d): caca(d, 640, 300, 3.0, "drone")

# =============== 01 CAÇA A HÉLICE ===============
@larga
def a1(im, d, t, Wd):
    x, y, ang = voo(t, 0, 1.6, (-250, 400), (600, 380), curva="freia")
    y += bob(6, 1.4)
    caca(d, x, y, 1.9, "p47")
    label(d, 640, 140, "O AVÔ DE TODOS OS CAÇAS", ramp(t, 0.3), 24, GOLD)
    if t > Wd("puxa o ar"):
        for i in range(22):
            u = ((NOW[0] * 1.3 + i / 22) % 1.0); px = x + 260 - u * 640; py = y - 90 + (i * 41) % 180
            d.line(P((px, py), (px + 30, py)), fill=(200, 225, 255, int(150 * (1 - u))), width=2 * S)
    callout(d, t, Wd("motor a pistao"), x + 150, y, 1000, 560, "MOTOR A PISTÃO")
    callout(d, t, Wd("gira a elis"), x + 205, y - 60, 1040, 220, "HÉLICE")

def a2(im, d, t, Wd):
    caca(d, 420, 380, 2.2, "p47", helice_vel=0.12)
    tf = Wd("metralhadoras")
    if t > tf:
        tracer(d, t, tf, 560, 392, n=40, cad=0.16, alcance=900)
        # bala batendo na pá quando ela passa na frente
        ph = NOW[0] * 30 * 0.12
        for k in range(4):
            yy = 40 * math.cos(ph + k * math.pi / 2) * 2.2
            if abs(380 + yy - 392) < 10 and t > Wd("atirar sem acertar"):
                starburst(d, 655, 392, 22, 240, (255, 200, 80), 10)
    label(d, 640, 150, "METRALHADORAS NA FRENTE DO PILOTO", ramp(t, tf), 20, WHITE)
    tag(d, t, Wd("atirar sem acertar"), 640, 210, "ATIRAR SEM ACERTAR A PRÓPRIA HÉLICE", RED)
    numcard(d, t, Wd("1915"), 330, 600, "1915", "ROLAND GARROS", 250)
    callout(d, t, Wd("chapas de aco"), 655, 400, 980, 600, "CHAPAS DE AÇO NAS PÁS")

def a3(im, d, t, Wd):
    # sincronizador: a arma só dispara quando a pá NÃO está na frente
    cx, cy = 520, 380
    ph = NOW[0] * 2.6
    blades = [math.cos(ph + k * math.pi / 2) for k in range(4)]
    d.ellipse(P((cx - 14, cy - 190), (cx + 14, cy + 190)), fill=(200, 205, 210, 40))
    for b in blades: d.line(P((cx, cy), (cx, cy + 180 * b)), fill=A((40, 40, 44), 255), width=12 * S)
    d.ellipse(P((cx - 18, cy - 18), (cx + 18, cy + 18)), fill=A((70, 70, 74), 255))
    gy = cy - 70
    d.rectangle(P((240, gy - 8), (cx - 40, gy + 8)), fill=A(DARK, 255))
    livre = all(abs(180 * b - (gy - cy)) > 26 for b in blades)
    on = t > Wd("sincronizador")
    lamp = (60, 200, 90) if livre else RED
    if on:
        d.ellipse(P((200, gy - 70), (240, gy - 30)), fill=A(lamp, 255))
        label(d, 260, gy - 50, "FOGO" if livre else "ESPERA", 1, 16, lamp, "l")
        if livre and int(NOW[0] * 8) % 2 == 0:
            d.line(P((cx + 30, gy), (cx + 120 + (NOW[0] * 900) % 500, gy)), fill=A((255, 220, 120), 230), width=3 * S)
    label(d, 900, 160, "FOKKER (ALEMANHA)", ramp(t, Wd("fokker")), 22, GOLD)
    callout(d, t, Wd("sincronizador"), cx - 40, gy, 940, 320, "SINCRONIZADOR")
    bigtext(d, t, Wd("nascimento"), 900, 560, "NASCE O CAÇA", 46)

@larga
def a4(im, d, t, Wd):
    for i, (oy, ox) in enumerate(((0, 0), (-90, -170), (90, -170))):
        x, y, ang = voo(t, 0.2 + i * 0.15, 6.0, (-300 + ox, 380 + oy), (1500 + ox, 330 + oy))
        caca(d, x, y + bob(5, 1.6, i), 0.9, "p47", ang=ang)
    label(d, 640, 140, "1º GRUPO DE AVIAÇÃO DE CAÇA", ramp(t, Wd("primeiro grupo")), 22, WHITE)
    tag(d, t, Wd("italia"), 640, 200, "P-47 THUNDERBOLT · ITÁLIA", (30, 60, 130))
    bigtext(d, t, Wd("senta a pua"), 640, 590, "SENTA A PUA!", 64)
    cocar(d, 1140, 110, 40 * ramp(t, Wd("o brasil tem")))

def a5(im, d, t, Wd):
    cx, cy = 430, 390
    ph = NOW[0] * 6
    d.ellipse(P((cx - 16, cy - 200), (cx + 16, cy + 200)), fill=(200, 205, 210, 40))
    for k in range(4):
        b = math.cos(ph + k * math.pi / 2); d.line(P((cx, cy), (cx, cy + 190 * b)), fill=A((40, 40, 44), 255), width=12 * S)
    k = ramp(t, Wd("quanto mais rapido"), 5.0)
    for sgn in (-1, 1):
        arrow(d, t, Wd("pontas"), cx + 30, cy + sgn * 190, cx + 60 + 160 * k, cy + sgn * 190, GOLD if k < 0.75 else RED)
    medidor(d, 760, 300, 420, k, "VELOCIDADE NA PONTA DA PÁ", GOLD if k < 0.8 else RED, limite=0.85)
    label(d, 1117, 345, "SOM", ramp(t, Wd("velocidade do som")), 14, RED)
    tag(d, t, Wd("perdem a eficiencia"), 970, 420, "PERDE EFICIÊNCIA", RED)
    numcard(d, t, Wd("700"), 970, 560, "700+ KM/H", "TETO DOS CAÇAS A PISTÃO", 300)

def a6(im, d, t, Wd):
    d.polygon(P((360, 560), (920, 560), (1000, 620), (280, 620)), fill=(30, 40, 60, 255))
    sp = 0.5 + 0.5 * math.sin(NOW[0] * 0.7)
    d.polygon(P((560, 0), (720, 0), (980, 600), (300, 600)), fill=(255, 240, 200, int(14 + 8 * sp)))
    caca(d, 640, 440, 1.8, "p47", helice_vel=0.05)
    label(d, 640, 150, "MUSEUS E SHOWS AÉREOS", ramp(t, Wd("museus")), 22, WHITE)
    tag(d, t, Wd("museu aero"), 640, 660, "MUSEU AEROESPACIAL · RIO DE JANEIRO", (30, 60, 130))
    bigtext(d, t, Wd("pistao no limite"), 640, 250, "PISTÃO NO LIMITE", 54)

# =============== 02 JATO 1ª GERAÇÃO ===============
@larga
def j1(im, d, t, Wd):
    x, y, _ = voo(t, 0, 7, (300, 420), (900, 420))
    caca(d, x, y + bob(5), 1.1, "p47")
    jx, jy, ang = voo(t, 0.6, 2.2, (-300, 300), (1600, 330))
    rastro(d, lambda tt: voo(tt, 0.6, 2.2, (-300, 300), (1600, 330)), t, a0=90)
    caca(d, jx, jy, 1.1, "me262", ang=ang, chama=0.8)
    bigtext(d, t, 0.6, 640, 590, "O FIM DA HÉLICE", 52)

def j2(im, d, t, Wd):
    turbina(d, 640, 380, 1.15)
    callout(d, t, Wd("suga"), 340, 330, 300, 210, "ENTRADA DE AR")
    callout(d, t, Wd("comprime"), 470, 300, 540, 210, "COMPRESSOR")
    callout(d, t, Wd("queima"), 700, 340, 800, 210, "COMBUSTÃO")
    callout(d, t, Wd("joga tudo"), 990, 380, 940, 540, "JATO PARA TRÁS")
    tag(d, t, Wd("sem elis"), 640, 620, "SEM HÉLICE = SEM LIMITE DAS PONTAS", (40, 120, 70))

@larga
def j3(im, d, t, Wd):
    x, y, ang = fly(d, t, 0.1, 2.0, (-300, 380), (620, 360), "me262", 1.6, curva="freia", chama=0.8)
    numcard(d, t, Wd("1944"), 330, 590, "1944", "MESSERSCHMITT ME 262", 280)
    numcard(d, t, Wd("850"), 960, 590, "850+ KM/H", "VELOCIDADE", 280)
    tq = Wd("mais rapido que")
    if t > tq:
        k = (t - tq) / 3.0
        caca(d, 560 - 900 * k, 220, 0.8, "spit", a=int(255 * max(0, 1 - k)))
        label(d, 560 - 900 * k, 270, "CAÇAS A HÉLICE FICAM PARA TRÁS", max(0, 1 - k * 1.5), 13, WHITE)

def j4(im, d, t, Wd):
    turbina(d, 520, 330, 0.9)
    numcard(d, t, Wd("10 a 25"), 1060, 260, "10–25 H", "ATÉ A REVISÃO", 260)
    stopwatch(d, 1060, 450, 60, ramp(t, Wd("10 a 25"), 4.0))
    tm = Wd("as vezes menos")
    if t > tm:
        k = t - tm
        smoke(d, 880 + 40 * k, 330 - 30 * k, 50 + 20 * k, int(170 * min(1, k)), seed=int(NOW[0] * 3) % 5)
        for i in range(3):
            if (NOW[0] * 7 + i) % 1 < 0.3: starburst(d, 830, 300 + i * 30, 12, 230, (255, 200, 90), 8)
        tag(d, t, tm, 520, 560, "ÀS VEZES, MENOS", RED)

@larga
def j5(im, d, t, Wd):
    x, y, ang = voo(t, 0.0, 6.0, (180, 585), (900, 520), curva="acelera")
    caca(d, x, y, 1.1, "me262", ang=ang * 0.5, chama=0.5)
    label(d, 640, 150, "DECOLAGEM E POUSO: LENTO E PESADO", ramp(t, 0.2), 20, WHITE)
    ta = Wd("aliados aprenderam")
    if t > ta:
        fx, fy, fang = fly(d, t, ta, 2.2, (-200, 160), (x - 240, y - 120), "spit", 0.9, curva="freia", vira=1)
        tracer(d, t, ta + 1.4, fx + 90, fy + 30, n=8, cad=0.1, ang=-25, alcance=300)
    tag(d, t, Wd("perto da pista"), 640, 220, "CAÇADO PERTO DA PISTA", RED)

@larga
def j6(im, d, t, Wd):
    x, y, ang = fly(d, t, 0, 1.8, (-300, 300), (640, 280), "meteor", 1.4, curva="freia", fab=True, chama=0.4)
    numcard(d, t, Wd("1953"), 230, 140, "1953", "GLOSTER METEOR", 260)
    ta = Wd("algodao")
    for i in range(10):
        fardo(d, 300 + (i % 5) * 84, 620 - (i // 5) * 58, ramp(t, ta + i * 0.12, 0.4))
    tag(d, t, ta, 470, 480, "PAGO EM ALGODÃO", (30, 60, 130))
    numcard(d, t, Wd("milhares"), 970, 590, "MILHARES", "DE TONELADAS", 260)
    bigtext(d, t, Wd("rapido mais fragil"), 640, 140, "RÁPIDO, MAS FRÁGIL", 50)

# =============== 03 INTERCEPTADOR ===============
@larga
def i1(im, d, t, Wd):
    td = Wd("decolar")
    x, y, ang = voo(t, td, 3.0, (120, 590), (1300, -200), arco=-260, curva="acelera")
    if t > td: rastro(d, lambda tt: voo(tt, td, 3.0, (120, 590), (1300, -200), -260, "acelera"), t, a0=80)
    caca(d, x, y, 0.9, "mirage", ang=ang, chama=1 if t > td else 0, fab=True)
    tb = Wd("bombardeiro")
    if t > tb:
        bx = 1350 - (t - tb) * 90; bombardeiro(d, bx, 170, 0.8)
        label(d, bx, 220, "BOMBARDEIRO INIMIGO", ramp(t, tb), 13, RED)
    tag(d, t, Wd("subir muito alto"), 640, 120, "DECOLAR · SUBIR · ALCANÇAR", (30, 60, 130))

def i2(im, d, t, Wd):
    radar(d, 200, 620, 1.0, t, alvo=(900, 200))
    bombardeiro(d, 1000, 170, 0.7)
    caca(d, 560 + 120 * ramp(t, Wd("guiando"), 3), 360 - 90 * ramp(t, Wd("guiando"), 3), 0.8, "mirage", ang=25, chama=1)
    if t > Wd("guiando"):
        k = ramp(t, Wd("guiando"), 1.2)
        for i in range(int(14 * k)):
            u = i / 14; d.line(P((220 + 700 * u, 540 - 340 * u), (230 + 700 * u, 535 - 340 * u)), fill=A(GOLD, 200), width=2 * S)
    for i, (w, txt, ok) in enumerate((("curva fechada", "CURVA FECHADA", False), ("motor", "MOTOR", True), ("velocidade", "VELOCIDADE", True), ("radar em terra", "RADAR EM TERRA", True))):
        tt = Wd(w)
        tag(d, t, tt, 1060, 330 + i * 70, txt, STEEL2 if not ok else (40, 120, 70))
        (check if ok else xmark)(d, t, tt + 0.1, 900, 330 + i * 70, 18)

def i3(im, d, t, Wd):
    t0 = Wd("em 1977"); k = ramp(t, t0, 5.0)
    # régua de altitude rolando
    off = k * 1600
    for i in range(-2, 12):
        yy = 640 - i * 140 + (off % 140) * 0 + off - (off // 140) * 140 * 0
        yy = 640 - (i * 140 - off % 140)
        alt = (int(off // 140) + i) * 4
        if 60 < yy < 690:
            d.line(P((160, yy), (200, yy)), fill=A(LINE, 200), width=2 * S)
            label(d, 215, yy - 9, f"{alt} KM", 0.9, 13, GREY, "l")
    y = 600 - 260 * ramp(t, 0, 1.2)
    caca(d, 640, y + bob(4), 1.5, "mig25", ang=80, chama=1)
    for i in range(16):
        u = ((NOW[0] * 2 + i / 16) % 1); px = 400 + (i * 157) % 500; d.line(P((px, 100 + u * 600), (px, 140 + u * 600)), fill=(200, 220, 255, int(80 * (1 - u))), width=2 * S)
    label(d, 640, 140, "MIG-25 · UNIÃO SOVIÉTICA", ramp(t, 0.2), 20, WHITE)
    numcard(d, t, Wd("37"), 1040, 340, "37.650 M", "RECORDE MUNDIAL · 1977", 300)

@larga
def i4(im, d, t, Wd):
    # mapa simplificado: Anápolis -> Brasília
    ax, ay, bx, by = 380, 470, 900, 330
    d.ellipse(P((ax - 10, ay - 10), (ax + 10, ay + 10)), fill=A(GOLD, 255 * ramp(t, Wd("anapolis"))))
    d.ellipse(P((bx - 12, by - 12), (bx + 12, by + 12)), fill=A(RED, 255 * ramp(t, Wd("brasilia"))))
    label(d, ax, ay + 22, "ANÁPOLIS", ramp(t, Wd("anapolis")), 16, GOLD)
    label(d, bx, by + 24, "BRASÍLIA", ramp(t, Wd("brasilia")), 16, RED)
    tb = Wd("defender")
    if t > tb:
        x, y, ang = fly(d, t, tb, 2.5, (ax, ay), (bx + 220, by - 60), "mirage", 0.7, arco=60, fab=True, chama=1)
        for i in range(3):
            r = ((NOW[0] * 60 + i * 40) % 120) + 20
            d.ellipse(P((bx - r, by - r), (bx + r, by + r)), outline=(236, 196, 96, int(200 * (1 - r / 140))), width=2 * S)
    tag(d, t, Wd("mirage 3"), 640, 140, "MIRAGE III = F-103", (30, 60, 130))
    numcard(d, t, Wd("1972"), 1060, 590, "1972", "FAB · 1º GDA", 230)

@larga
def i5(im, d, t, Wd):
    tm = Wd("medo")
    caca(d, 640, 360 + bob(6), 1.8, "mig25", chama=0.6)
    tag(d, t, Wd("supercaca"), 640, 150, "“SUPERCAÇA”?", RED)
    numcard(d, t, Wd("1976"), 250, 600, "1976", "VIKTOR BELENKO", 250)
    tj = Wd("japao")
    if t > tj:
        x, y, ang = voo(t, tj, 2.5, (640, 360), (1500, 420))
        label(d, 1050, 600, "FUGA PARA O JAPÃO", ramp(t, tj), 20, GOLD)
        arrow(d, t, tj, 760, 470, 1180, 470, GOLD)

def i6(im, d, t, Wd):
    caca(d, 520, 360, 2.2, "mig25")
    p = ramp(t, Wd("abrir o aviao"), 0.6)
    if p > 0:
        d.rectangle(P((420, 330 - 40 * p), (560, 336 - 40 * p)), fill=A((180, 186, 196), 255))
    callout(d, t, Wd("aco"), 420, 360, 360, 560, "AÇO, NÃO TITÂNIO")
    tv = Wd("valvulas")
    if t > tv:
        valvula(d, 1000, 300, 50)
        callout(d, t, tv, 700, 360, 860, 470, "RADAR DE VÁLVULAS")
    label(d, 1000, 150, "AQUELAS DE RÁDIO ANTIGO", ramp(t, Wd("radio antigo")), 16, GREY)

@larga
def i7(im, d, t, Wd):
    x = 640 + 30 * math.sin(NOW[0] * 0.8)
    turn = ramp(t, Wd("pesado demais"), 0.6) * (1 - ramp(t, Wd("pesado demais") + 2.0, 0.6))
    ang = 18 * turn
    hot = ramp(t, Wd("acima de"), 0.8)
    caca(d, x, 380 + bob(3), 1.6, "mig25", ang=ang, chama=1)
    if hot > 0:
        glow(d, x - 160, 380, 70, int(220 * hot), (255, 80, 40))
        smoke(d, x - 260 - 40 * math.sin(NOW[0] * 3), 380, 50, int(150 * hot))
    tag(d, t, Wd("linha reta"), 640, 150, "MUITO RÁPIDO EM LINHA RETA", (40, 120, 70))
    tag(d, t, Wd("pesado demais"), 640, 210, "PESADO DEMAIS PARA BRIGAR DE PERTO", RED)
    numcard(d, t, Wd("acima de"), 1050, 600, "MACH 2,8", "LIMITE DOS MOTORES", 260)
    bigtext(d, t, Wd("sobe rapido"), 520, 600, "SOBE RÁPIDO, VIRA MAL", 44)

# =============== 04 CAÇA LEVE ===============
def l1(im, d, t, Wd):
    caca(d, 380, 300, 1.6, "f15", a=int(255 * ramp(t, 0.2)))
    caca(d, 380 + 60 * ramp(t, Wd("supersonico"), 1.2) * 4, 480, 1.0 * pop(ramp(t, Wd("aviao pequeno"), 0.6)) + 0.001, "f5", fab=True, chama=ramp(t, Wd("supersonico")))
    label(d, 380, 395, "CAÇA GRANDE", ramp(t, 0.2), 13, GREY)
    tag(d, t, Wd("barato de comprar"), 1000, 200, "BARATO DE COMPRAR", (40, 120, 70))
    tag(d, t, Wd("barato de manter"), 1000, 260, "BARATO DE MANTER", (40, 120, 70))
    k = ramp(t, Wd("menos peso"), 1.6)
    for i, txt in enumerate(("PESO", "COMBUSTÍVEL", "MANUTENÇÃO")):
        medidor(d, 850, 360 + i * 70, 300, 1 - 0.55 * ramp(t, Wd("menos peso") + i * 0.8, 0.8), txt, GOLD)
    tag(d, t, Wd("supersonico"), 1000, 610, "E AINDA SUPERSÔNICO", RED)

@larga
def l2(im, d, t, Wd):
    fly(d, t, 0, 1.8, (-300, 380), (640, 360), "f5", 1.9, curva="freia", chama=1)
    tn = Wd("northrop")
    label(d, 640, 140, "NORTHROP F-5", ramp(t, tn), 26, GOLD)
    numcard(d, t, tn + 1.8, 300, 600, "1959", "PRIMEIRO VOO", 240)
    numcard(d, t, tn + 4.3, 980, 600, "MACH 1,6", "F-5E", 240)
    label(d, 980, 670, "+1,5× A VELOCIDADE DO SOM", ramp(t, Wd("vez e meia")), 14, WHITE)

@larga
def l3(im, d, t, Wd):
    for i, (ox, oy) in enumerate(((0, 0), (-200, 100))):
        x, y, ang = voo(t, i * 0.2, 7, (-400 + ox, 330 + oy), (1600 + ox, 300 + oy))
        caca(d, x, y + bob(5, 1.5, i), 1.0, "f5", ang=ang, fab=True)
    numcard(d, t, Wd("1975"), 240, 140, "1975", "CHEGA AO BRASIL", 240)
    tag(d, t, Wd("modernizado"), 640, 600, "MODERNIZADO: F-5EM", (30, 60, 130))
    label(d, 640, 660, "DÉCADAS DEFENDENDO O ESPAÇO AÉREO", ramp(t, Wd("decadas")), 18, WHITE)

def l4(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    te = Wd("eram f 5")
    k = ramp(t, te, 1.0)
    cor = tuple(int(25 + (140 - 25) * k) for _ in range(3))
    x = 640 + 200 * math.sin(NOW[0] * 0.6)
    caca(d, x, 330 + bob(8), 1.5, "f5", ang=6 * math.sin(NOW[0]), cor=cor)
    if k < 1:
        d.polygon(P((x - 40, 325), (x - 34, 335), (x - 46, 335)), fill=A(RED, 255 * (1 - k)))
    tag(d, t, Wd("mig 28"), 640, 470, "“MIG-28”", RED)
    xmark(d, t, Wd("nao existe"), 790, 470, 26)
    tag(d, t, te, 640, 530, "ERA UM F-5 PINTADO DE PRETO", (30, 60, 130))
    label(d, 640, 140, "TOP GUN · 1986", ramp(t, Wd("top gun")), 20, GOLD)

@larga
def l5(im, d, t, Wd):
    # treino de combate: F-5 (agressor) persegue em círculo
    ph = NOW[0] * 0.9
    for i, (mod, cor, lag) in enumerate((("f18", None, 0.0), ("f5", (70, 76, 70), 0.7))):
        a_ = ph - lag
        x = 640 + 330 * math.cos(a_); y = 380 + 150 * math.sin(a_)
        vx = -math.sin(a_); vy = math.cos(a_) * 0.45
        caca(d, x, y, 0.8, mod, ang=math.degrees(math.atan2(-vy, abs(vx))), vira=1 if vx > 0 else -1, cor=cor)
    label(d, 640, 140, "ESCOLA TOP GUN", ramp(t, Wd("escola")), 22, GOLD)
    tag(d, t, Wd("imitar"), 640, 620, "F-5 = O “MIG” DOS TREINOS", RED)

def l6(im, d, t, Wd):
    caca(d, 330, 380, 1.5, "f5", fab=True)
    medidor(d, 160, 540, 360, 1 - ramp(t, Wd("pouco combustivel"), 4.0) * 0.8, "COMBUSTÍVEL", GOLD if t < Wd("pouco combustivel") + 2.5 else RED)
    for i, (w, txt) in enumerate((("pouco combustivel", "POUCO COMBUSTÍVEL"), ("pouco alcance", "POUCO ALCANCE"), ("radar pequeno", "RADAR PEQUENO"), ("menos armas", "MENOS ARMAS"))):
        tag(d, t, Wd(w), 960, 220 + i * 70, txt, STEEL2)
    bigtext(d, t, Wd("pequeno de proposito"), 640, 620, "PEQUENO DE PROPÓSITO", 48)

# =============== 05 CAÇA-BOMBARDEIRO ===============
@larga
def b1(im, d, t, Wd):
    x, y, ang = voo(t, 0, 7, (-250, 250), (1500, 250))
    tb = Wd("bombas")
    caca(d, x, y + bob(4), 1.1, "amx", ang=ang, fab=True, bombas=2 if t < tb + 0.3 else 0, misseis=1)
    if t > tb:
        for i in range(2):
            t0 = tb + 0.3 + i * 0.25; k = t - t0
            if k < 0: continue
            bx0 = x - (t - t0) * 250 + 10 - i * 22
            by = 280 + 160 * k * k
            if by < 560: d.ellipse(P((bx0 - 12, by - 5), (bx0 + 12, by + 5)), fill=(60, 66, 60, 255))
            else:
                th = t0 + math.sqrt(280 / 160); ex0 = voo(th, 0, 7, (-250, 250), (1500, 250))[0] - (th - t0) * 250 + 10 - i * 22; explosao(d, t, th, ex0, 570, 60)
    td = Wd("se defender")
    if t > td: missil_voo(d, t, td, 1.2, (x + 120, y + 30), (x + 900, y - 60))
    label(d, 640, 140, "ATACA NO CHÃO, SE DEFENDE NO AR", ramp(t, td), 20, WHITE)

def b2(im, d, t, Wd):
    tp = Wd("pontos")
    nb = min(4, int(max(0, t - tp) / 0.4) + (1 if t > tp else 0))
    caca(d, 600, 340, 2.4, "amx", fab=True, bombas=0)
    for i in range(nb):
        bx = 600 + (20 - i * 22) * 2.4 + 40; by = 340 + 60
        p = ramp(t, tp + i * 0.4, 0.3)
        d.rounded_rectangle(P((bx - 28, by - 8 + 20 * (1 - p)), (bx + 28, by + 10 + 20 * (1 - p))), 8 * S, fill=A((60, 66, 60), 255 * p))
    callout(d, t, tp, 560, 410, 300, 560, "PONTOS PARA ARMAMENTO")
    tn = Wd("navegacao")
    if t > tn:
        d.rounded_rectangle(P((900, 160), (1160, 300)), 10 * S, fill=(10, 30, 20, 230), outline=(80, 200, 120, 255), width=2 * S)
        for i in range(5):
            xx = 900 + ((NOW[0] * 80 + i * 60) % 260); d.line(P((xx, 290), (xx - 40, 170)), fill=(80, 200, 120, 120), width=S)
        d.line(P((910, 260), (1150, 260)), fill=(80, 200, 120, 255), width=2 * S)
    callout(d, t, tn, 700, 330, 1030, 340, "NAVEGAÇÃO: VOAR BAIXO E ACHAR O ALVO")

@larga
def b3(im, d, t, Wd):
    fly(d, t, 0, 2.0, (-300, 370), (640, 350), "amx", 1.7, curva="freia", fab=True)
    tag(d, t, Wd("a1"), 640, 150, "AMX = A-1 NA FAB", (30, 60, 130))
    te = Wd("embraer")
    bandeira(d, 430, 560, None, a=int(255 * ramp(t, te)), br=True)
    label(d, 430, 610, "EMBRAER", ramp(t, te), 14, WHITE)
    bandeira(d, 610, 560, [(0, 140, 70), (240, 240, 240), (200, 40, 50)], a=int(255 * ramp(t, Wd("italianas"))))
    label(d, 610, 610, "ITÁLIA", ramp(t, Wd("italianas")), 14, WHITE)
    numcard(d, t, Wd("1984"), 960, 580, "1984", "PRIMEIRO VOO", 230)

def b4(im, d, t, Wd):
    k = ramp(t, Wd("mach 0"), 2.0)
    d.line(P((160, 400), (1120, 400)), fill=A(LINE, 255), width=3 * S)
    sx = 160 + 960 * (1 / 1.3)
    d.line(P((sx, 330), (sx, 470)), fill=A(RED, 255), width=3 * S)
    label(d, sx, 300, "VELOCIDADE DO SOM", ramp(t, Wd("velocidade do som")), 15, RED)
    caca(d, 160 + 960 * (0.86 / 1.3) * k, 400, 0.8, "amx", fab=True)
    numcard(d, t, Wd("mach 0"), 640, 590, "MACH 0,86", "AMX", 260)
    tag(d, t, Wd("nao precisa"), 640, 160, "NÃO PRECISA SER SUPERSÔNICO", RED)

@larga
def b5(im, d, t, Wd):
    off = NOW[0] * 260
    morros(d, off)
    # radar inimigo no alto de um morro à direita, raio bloqueado pelo relevo
    rx, ry = 1110, relevo(1110, off) if False else 380
    d.polygon(P((1040, 720), (1110, 380), (1180, 720)), fill=(50, 66, 52, 255))
    radar(d, 1110, 384, 0.55, t, ondas=False)
    tr = Wd("o radar e o")
    if t > tr:
        for i in range(5):
            yy = 470 + i * 14
            d.line(P((1080, 350), (700, yy)), fill=(255, 90, 80, int(120 * ramp(t, tr))), width=2 * S)
    hy = min(relevo(x, off) for x in range(560, 720, 10)) - 40
    caca(d, 640, hy + bob(3), 0.9, "amx", fab=True, ang=0)
    tag(d, t, Wd("voar baixo"), 640, 150, "VOAR BAIXO, COLADO NO RELEVO", (40, 120, 70))
    label(d, 640, 210, "O RADAR NÃO VÊ ATRÁS DA CURVA DA TERRA", ramp(t, Wd("curva da terra")), 16, WHITE)

def b6(im, d, t, Wd):
    sag = ramp(t, Wd("carregado"), 1.0)
    caca(d, 420, 340 + 20 * sag + bob(4), 1.7, "amx", fab=True, bombas=4, misseis=1)
    numcard(d, t, Wd("3 8"), 1000, 230, "3,8 T", "DE ARMAMENTO", 240)
    medidor(d, 820, 380, 360, 1 - 0.7 * ramp(t, Wd("gasta mais"), 2.5), "COMBUSTÍVEL", GOLD)
    tag(d, t, Wd("perde agilidade"), 1000, 470, "PERDE AGILIDADE NUMA BRIGA", RED)
    bigtext(d, t, Wd("baixo e escondido"), 640, 600, "BAIXO E ESCONDIDO", 50)

# =============== 06 SUPERIORIDADE AÉREA ===============
@larga
def s1(im, d, t, Wd):
    ex, ey, _ = voo(t, 0, 8, (500, 300), (1500, 260))
    tm = Wd("derrubar")
    hit = tm + 1.3
    if t < hit: caca(d, ex, ey + bob(8, 2), 0.8, "su27", cor=(150, 90, 80))
    else: explosao(d, t, hit, *voo(hit, 0, 8, (500, 300), (1500, 260))[:2], 70)
    fx, fy, _ = voo(t, 0, 8, (-100, 420), (1000, 340))
    caca(d, fx, fy, 1.0, "f15", chama=0.6, misseis=1 if t < tm else 0)
    if tm < t < hit + 0.05:
        k = (t - tm) / 1.3; tx, ty, _ = voo(hit, 0, 8, (500, 300), (1500, 260))
        mx = fx + 80 + (tx - fx - 80) * k * k; my = fy + 20 + (ty - fy - 20) * k
        missil(d, mx, my, 0.6, math.degrees(math.atan2(-(ty - fy), tx - fx)))
    label(d, 640, 140, "DERRUBAR OUTROS AVIÕES", ramp(t, tm), 22, GOLD)
    tag(d, t, Wd("ceu fique livre"), 640, 620, "CÉU LIVRE PARA O RESTO DA FORÇA", (40, 120, 70))

@larga
def s2(im, d, t, Wd):
    fly(d, t, 0, 1.8, (-300, 360), (640, 340), "f15", 1.7, curva="freia", misseis=2, chama=0.5)
    label(d, 640, 140, "F-15 EAGLE", ramp(t, Wd("f 15")), 26, GOLD)
    numcard(d, t, Wd("1976"), 260, 600, "1976", "ENTRA EM SERVIÇO", 240)
    tl = Wd("lema")
    tag(d, t, tl, 860, 570, "“NEM MEIO QUILO PARA ATAQUE AO SOLO”", (30, 60, 130))
    if t > tl:
        d.ellipse(P((1040, 610), (1080, 630)), fill=(60, 66, 60, 255)); xmark(d, t, tl + 0.3, 1060, 620, 22)

@larga
def s3(im, d, t, Wd):
    tv = Wd("vertical")
    y = 640 - 520 * ramp(t, tv - 0.5, 4.0)
    caca(d, 640, y, 1.2, "f15", ang=90, chama=1)
    for i in range(14):
        u = ((NOW[0] * 2.5 + i / 14) % 1); px = 300 + (i * 173) % 700
        d.line(P((px, 80 + u * 600), (px, 130 + u * 600)), fill=(220, 235, 255, int(90 * (1 - u))), width=2 * S)
    arrow(d, t, Wd("mais forca"), 920, 520, 920, 260, GOLD, 6)
    label(d, 920, 230, "EMPUXO", ramp(t, Wd("mais forca")), 18, GOLD)
    arrow(d, t, Wd("peso do proprio"), 1080, 330, 1080, 470, RED, 6)
    label(d, 1080, 500, "PESO", ramp(t, Wd("peso do proprio")), 18, RED)
    bigtext(d, t, tv, 330, 600, "ACELERA SUBINDO", 40)

@larga
def s4(im, d, t, Wd):
    tc = Wd("levanta o nariz")
    k = ramp(t, tc, 0.7) * (1 - ramp(t, tc + 1.8, 0.7))
    x = 300 + 420 * ramp(t, 0, 3.0, ) - 120 * k
    caca(d, x, 380, 1.4, "su27", ang=100 * k, chama=0.4)
    label(d, 640, 140, "SUKHOI SU-27", ramp(t, Wd("sukhoi")), 24, GOLD)
    tag(d, t, Wd("cobra"), 640, 600, "MANOBRA COBRA", RED)
    label(d, 640, 660, "NARIZ QUASE NA VERTICAL, QUASE PARADO NO AR", ramp(t, Wd("quase para")), 15, WHITE)

def s5(im, d, t, Wd):
    tb = Wd("bateu")
    x = 520 + 100 * ramp(t, 0, 6)
    k = ramp(t, tb, 0.25)
    planta(d, x, 380, 1.5, "f15", rumo=90 + 4 * math.sin(NOW[0] * 3) * k, sem_asa=k)
    if t < tb:
        ax, ay = 1100 - 420 * ramp(t, 0, tb), 200 + 160 * ramp(t, 0, tb)
        planta(d, ax, ay, 0.6, "a4", rumo=150)
    explosao(d, t, tb, x + 110, 400, 60)
    numcard(d, t, Wd("1983"), 260, 140, "1983", "ISRAEL · TREINO", 240)
    tag(d, t, Wd("perdeu quase"), 1000, 600, "PERDEU QUASE UMA ASA INTEIRA", RED)

@larga
def s6(im, d, t, Wd):
    x, y, ang = voo(t, 0, 4.5, (-200, 300), (900, 586), curva="freia")
    planta_like = False
    caca(d, x, y, 1.2, "f15", ang=max(-4, ang * 0.3))
    if y > 580:
        for i in range(4):
            smoke(d, x - 120 - i * 60, 600, 24 + i * 10, int(120 * (1 - i / 4)))
    callout(d, t, Wd("corpo largo"), x - 20, y, 420, 260, "CORPO LARGO = SUSTENTAÇÃO")
    tag(d, t, Wd("dobro"), 900, 160, "QUASE 2× A VELOCIDADE NORMAL", RED)
    bigtext(d, t, 0.2, 640, 660, "E POUSOU.", 34, WHITE, box=False)

def s7(im, d, t, Wd):
    tv = Wd("100")
    n = int(min(100, max(0, t - tv) * 60))
    for i in range(n):
        cx = 180 + (i % 20) * 26; cy = 260 + (i // 20) * 30
        d.regular_polygon((cx * S, cy * S, 9 * S), 5, fill=GOLD + (255,)) if hasattr(d, "regular_polygon") else d.ellipse(P((cx - 7, cy - 7), (cx + 7, cy + 7)), fill=A(GOLD, 255))
    numcard(d, t, tv, 960, 280, "100+", "VITÓRIAS EM COMBATE AÉREO", 300)
    numcard(d, t, Wd("sem nenhuma"), 960, 440, "0", "PERDAS PARA OUTRO CAÇA", 300)
    label(d, 440, 520, "SEGUNDO OS PAÍSES QUE USAM", ramp(t, Wd("segundo os registros")), 14, GREY)
    bigtext(d, t, Wd("feito para vencer"), 640, 620, "FEITO PARA VENCER", 50)

# =============== 07 CAÇA EMBARCADO ===============
def _navio_y(): return 470 + 4 * math.sin(NOW[0] * 0.9)

@larga
def n1(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    caca(d, 360, ny - 24, 0.8, "a4")
    caca(d, 520, ny - 24, 0.8, "f18")
    label(d, 640, 140, "DECOLA E POUSA NO NAVIO", ramp(t, 0.2), 22, WHITE)
    tag(d, t, Wd("curtissima"), 640, 200, "PISTA CURTÍSSIMA, BALANÇANDO NO MAR", (30, 60, 130))

def n2(im, d, t, Wd):
    caca(d, 520, 330, 2.2, "f18", gancho=t > Wd("gancho"))
    callout(d, t, Wd("trem de pouso"), 480, 380, 260, 560, "TREM DE POUSO REFORÇADO")
    # asa dobrando (vista de cima, pequena)
    tf = Wd("asas que dobram")
    if t > tf:
        k = ramp(t, tf + 0.3, 0.8)
        cx, cy = 1040, 560
        planta(d, cx, cy, 0.7, "f18", rumo=90)
        for sg in (-1, 1):
            d.polygon(P((cx + sg * 40, cy + 10), (cx + sg * (40 + 30 * (1 - k)), cy + 10 - 30 * k), (cx + sg * (40 + 30 * (1 - k)), cy + 30 - 30 * k), (cx + sg * 40, cy + 30)), fill=A((170, 176, 184), 255))
        label(d, cx, cy + 80, "ASAS QUE DOBRAM", ramp(t, tf), 15, GOLD)
    callout(d, t, Wd("gancho"), 320, 375, 260, 180, "GANCHO")

@larga
def n3(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    tc = Wd("catapulta"); P_ = 4.2
    if t < tc:
        caca(d, 250, ny - 24, 0.85, "f18", chama=0.2)
    else:
        k = (t - tc) % P_; n = int((t - tc) // P_)
        if k < 2.0: x, y, ang = voo(k, 0, 2.0, (250, ny - 24), (1150, ny - 24), curva="acelera")
        else: x, y, ang = voo(k, 2.0, 1.6, (1150, ny - 24), (1650, ny - 220))
        caca(d, x, y, 0.85, "f18", ang=ang, chama=1)
        smoke(d, 260 + 40 * min(k, 1.5), ny - 30, 40 + 30 * min(1, k), int(170 * max(0, 1 - k / 2.0)), seed=n, col=(230, 230, 235))
        if k > 2.0: caca(d, 250, ny - 24, 0.85, "f18", chama=0.2, a=int(255 * min(1, (k - 2.0) / 0.6)))
    numcard(d, t, Wd("250"), 420, 170, "0 A 250+ KM/H", "CATAPULTA", 300)
    numcard(d, t, Wd("2 segundos"), 860, 170, "~2 S", "TEMPO", 200)

@larga
def n4(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    tg = Wd("gancho pega")
    td = tg - 0.3
    if t < td: x, y, ang = voo(t, td - 3.0, 3.0, (-300, 250), (280, ny - 24))
    else:
        u = min(1, (t - td) / 1.4); u = 1 - (1 - u) ** 3
        x, y, ang = 280 + 260 * u, ny - 24, 0
        # cabo esticado
        hx = x - 85
        d.line(P((246, ny - 6), (hx, ny - 14), (246, ny - 6)), fill=A(GOLD, 255), width=2 * S)
        d.line(P((214, ny - 6), (hx, ny - 14)), fill=A(GOLD, 255), width=2 * S)
    caca(d, x, y, 0.85, "f18", ang=-ang * 0.3 if t < td else 0, gancho=True)
    numcard(d, t, Wd("100 metros"), 960, 170, "~100 M", "PARA PARAR", 230)
    tag(d, t, tg, 420, 170, "GANCHO PEGA O CABO DE AÇO", (30, 60, 130))

@larga
def n5(im, d, t, Wd):
    ny = 470
    d.polygon(P((300, ny), (1100, ny), (1060, ny + 60), (340, ny + 60)), fill=(90, 80, 70, 255))
    d.rectangle(P((500, ny - 10), (1100, ny)), fill=(150, 120, 80, 255))
    tp = Wd("pousou no navio")
    if t < tp: x, y, ang = voo(t, tp - 2.5, 2.5, (-200, 300), (620, ny - 24))
    else:
        u = min(1, (t - tp) / 1.2); u = 1 - (1 - u) ** 2; x, y, ang = 620 + 280 * u, ny - 24, 0
    caca(d, x, y, 0.8, "spit", cor=(200, 180, 110), helice_vel=0.6)
    tc = Wd("cordas")
    for i in range(5):
        cx = 700 + i * 50
        d.line(P((cx, ny - 12), (cx, ny - 4)), fill=A((220, 200, 150), 255 * ramp(t, tc)), width=2 * S)
        d.rounded_rectangle(P((cx - 10, ny - 4), (cx + 10, ny + 10)), 3 * S, fill=A((200, 170, 110), 255 * ramp(t, Wd("sacos de areia"))))
        d.rounded_rectangle(P((cx - 10, ny - 18), (cx + 10, ny - 8)), 3 * S, fill=A((200, 170, 110), 255 * ramp(t, Wd("sacos de areia"))))
    numcard(d, t, 0.2, 260, 140, "1911", "EUGENE ELY", 240)
    tag(d, t, tc, 820, 600, "FREIO: CORDAS + SACOS DE AREIA", (30, 60, 130))

@larga
def n6(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    label(d, 780, ny + 30, "NAe SÃO PAULO", ramp(t, Wd("sao paulo")), 16, WHITE)
    x, y, ang = voo(t, 0.2, 3.5, (-200, 230), (600, ny - 24), curva="freia")
    caca(d, x, y, 0.85, "a4", ang=-abs(ang) * 0.3, gancho=True)
    tag(d, t, Wd("af1"), 640, 140, "A-4 SKYHAWK = AF-1 (MARINHA)", (30, 60, 130))
    numcard(d, t, Wd("2017"), 1040, 170, "2017", "NAVIO DESATIVADO", 240)

@larga
def n7(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    tt = Wd("quando toca")
    if t < tt: x, y, ang = voo(t, tt - 2.5, 2.5, (-250, 250), (300, ny - 24))
    else: x, y, ang = voo(t, tt, 3.2, (300, ny - 24), (1500, ny - 220), arco=-60, curva="acelera")
    caca(d, x, y, 0.85, "f18", ang=ang if t > tt + 1.2 else 0, chama=1 if t > tt else 0, gancho=True)
    tag(d, t, tt, 640, 140, "TOCOU? ACELERA TUDO", RED)
    tag(d, t, Wd("se o gancho"), 640, 200, "SE O GANCHO NÃO PEGAR, DECOLA DE NOVO", (30, 60, 130))

def n8(im, d, t, Wd):
    p1 = ramp(t, 0.1); p2 = ramp(t, Wd("decolar na vertical"))
    d.rounded_rectangle(P((150, 220), (610, 520)), 16 * S, fill=A((20, 30, 52), 255 * p1), outline=A(GOLD, 255 * p1), width=2 * S)
    d.rounded_rectangle(P((670, 220), (1130, 520)), 16 * S, fill=A((20, 30, 52), 255 * p2), outline=A(GOLD, 255 * p2), width=2 * S)
    if p1 > 0:
        d.rectangle(P((200, 420), (560, 440)), fill=A((70, 78, 90), 255 * p1))
        caca(d, 330 + 120 * math.sin(NOW[0]), 400, 0.5, "f18", gancho=True, a=int(255 * p1))
        label(d, 380, 470, "POUSAR NO PORTA-AVIÕES À NOITE", p1, 15, WHITE)
    if p2 > 0:
        caca(d, 900, 360 + 30 * math.sin(NOW[0] * 1.2), 0.7, "harrier", bocal=90, chama=1, a=int(255 * p2))
        label(d, 900, 470, "DECOLAR NA VERTICAL", p2, 15, WHITE)
    label(d, 640, 370, "OU", p2, 30, GOLD)
    tag(d, t, Wd("escreve"), 640, 590, "ESCREVE NOS COMENTÁRIOS", RED)
    bigtext(d, t, Wd("pousa acelerando"), 640, 120, "POUSA ACELERANDO", 46)

# =============== 08 DECOLAGEM VERTICAL ===============
def v1(im, d, t, Wd):
    tg = Wd("gira os bicos"); tl = Wd("levanta")
    bocal = 90 * ramp(t, tg, 1.0)
    y = 420 - 150 * ramp(t, tl, 2.0)
    caca(d, 600, y + bob(3), 2.2, "harrier", bocal=bocal, chama=0.6 + 0.4 * ramp(t, tg))
    if t > tl:
        for i in range(6):
            smoke(d, 420 + i * 70, 640, 30 + 10 * math.sin(NOW[0] * 3 + i), 90, seed=i)
    arrow(d, t, tl, 1020, 520, 1020, 260, GOLD, 6)
    label(d, 1020, 230, "EMPUXO", ramp(t, Wd("empuxo")), 20, GOLD)
    callout(d, t, tg, 640, y + 60, 300, 620, "BICOS GIRAM PARA BAIXO")

@larga
def v2(im, d, t, Wd):
    y = 590 - 260 * ramp(t, 0.3, 3.5)
    caca(d, 640, y + bob(4), 1.2, "harrier", bocal=90, chama=1)
    for i in range(5): smoke(d, 500 + i * 70, 600, 26 + 8 * math.sin(NOW[0] * 4 + i), int(110 * (1 - ramp(t, 3, 2))), seed=i)
    numcard(d, t, Wd("1969"), 250, 150, "1969", "HARRIER · REINO UNIDO", 260)
    tag(d, t, Wd("nao precisa de pista"), 1000, 150, "NÃO PRECISA DE PISTA", (40, 120, 70))
    for i, w in enumerate(("clareira", "estrada", "navio pequeno")):
        tag(d, t, Wd(w), 1060, 230 + i * 60, w.upper(), (30, 60, 130))

@larga
def v3(im, d, t, Wd):
    for i in range(2):
        fx, fy, _ = voo(t, i * 0.3, 7, (-200 - i * 150, 380 + i * 80), (1400, 340 + i * 60))
        caca(d, fx, fy + bob(5, 1.5, i), 0.8, "harrier", cor=(120, 126, 134))
    td = Wd("derrubaram")
    if t > td:
        ex, ey, _ = voo(t, 0, 7, (300, 260), (1500, 220)); hit = td + 1.0
        if t < hit: caca(d, ex, ey, 0.6, "mirage", cor=(170, 150, 110))
        else: explosao(d, t, hit, *voo(hit, 0, 7, (300, 260), (1500, 220))[:2], 50)
    numcard(d, t, Wd("1982"), 250, 140, "1982", "GUERRA DAS MALVINAS", 260)
    numcard(d, t, Wd("cerca de 20"), 760, 600, "~20", "AVIÕES DERRUBADOS", 230)
    numcard(d, t, Wd("sem nenhum"), 1060, 600, "0", "PERDIDOS EM COMBATE AÉREO", 280)

@larga
def v4(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 640, ny, 1.0)
    y = 220 + (ny - 30 - 220) * ramp(t, 0.5, 4.0)
    caca(d, 560, y, 1.05, "f35", chama=0.4)
    for i in range(3):
        r = ((NOW[0] * 60 + i * 25) % 70)
        d.ellipse(P((560 - r, ny - 10 - r * 0.2), (560 + r, ny - 10 + r * 0.2)), outline=(230, 230, 240, int(150 * (1 - r / 70))), width=2 * S)
    tv = Wd("ventilador")
    if t > tv:
        for i in range(6):
            u = ((NOW[0] * 2 + i / 6) % 1); d.line(P((560 + 50, y + 10 + u * 60), (560 + 50, y + 30 + u * 60)), fill=(220, 235, 255, int(200 * (1 - u))), width=3 * S)
    callout(d, t, tv, 610, y - 10, 900, 140, "VENTILADOR QUE EMPURRA AR PARA BAIXO")
    tag(d, t, Wd("f 35b"), 300, 140, "F-35B", (30, 60, 130))
    for i, (w, txt) in enumerate((("britanicos", "REINO UNIDO"), ("americanos", "FUZILEIROS DOS EUA"), ("italia", "ITÁLIA"), ("japao", "JAPÃO"))):
        tag(d, t, Wd(w), 1100, 220 + i * 55, txt, STEEL2)

def v5(im, d, t, Wd):
    caca(d, 420, 330 + bob(6), 1.6, "harrier", bocal=90, chama=1)
    medidor(d, 760, 280, 420, 1 - 0.85 * ramp(t, Wd("gasta combustivel"), 3.0), "COMBUSTÍVEL", GOLD if t < Wd("gasta combustivel") + 2 else RED)
    medidor(d, 760, 380, 420, 1 - 0.5 * ramp(t, Wd("limita"), 1.5), "PESO QUE PODE CARREGAR", GOLD)
    tag(d, t, Wd("gasta combustivel"), 640, 560, "DECOLAR NA VERTICAL GASTA DEMAIS", RED)

@larga
def v6(im, d, t, Wd):
    ny = _navio_y()
    porta_avioes(d, 600, ny, 1.0)
    rampa(d, 1070, ny - 6)
    tc = Wd("corre um pouco")
    if t < tc: x, y, ang = 500, ny - 24, 0
    elif t < tc + 2.0: x, y, ang = voo(t, tc, 2.0, (500, ny - 24), (1120, ny - 40), curva="acelera")
    else: x, y, ang = voo(t, tc + 2.0, 2.5, (1120, ny - 40), (1600, ny - 240))
    caca(d, x, y, 0.85, "harrier", bocal=40 if t > tc else 0, chama=1 if t > tc else 0, ang=ang)
    tag(d, t, Wd("rampa"), 1000, 200, "RAMPA NA PROA", (30, 60, 130))
    tag(d, t, Wd("show"), 400, 140, "VERTICAL DE VERDADE: SÓ NO SHOW", STEEL2)
    tag(d, t, Wd("decolagem curta"), 640, 620, "DECOLAGEM CURTA + POUSO VERTICAL", (40, 120, 70))
    bigtext(d, t, Wd("para no ar"), 640, 300, "PARA NO AR, PAGA EM COMBUSTÍVEL", 40)

# =============== 09 MULTIMISSÃO ===============
def m1(im, d, t, Wd):
    caca(d, 480, 360 + bob(4), 2.0, "gripen", fab=True, misseis=1 if t > Wd("combate aereo") else 0, bombas=1 if t > Wd("ataque ao solo") else 0)
    for i, (w, txt) in enumerate((("combate aereo", "COMBATE AÉREO"), ("ataque ao solo", "ATAQUE AO SOLO"), ("navio", "ATAQUE A NAVIO"), ("reconhecimento", "RECONHECIMENTO"))):
        tag(d, t, Wd(w), 1040, 220 + i * 75, txt, (30, 60, 130))
        check(d, t, Wd(w) + 0.15, 870, 220 + i * 75, 18)
    label(d, 480, 160, "UM AVIÃO SÓ", ramp(t, Wd("um so")), 24, GOLD)

def m2(im, d, t, Wd):
    caca(d, 470, 330, 2.0, "gripen", fab=True)
    tp = Wd("pendurado")
    ph = int(max(0, t - tp) / 1.3) % 3
    k = ((t - tp) % 1.3) / 1.3 if t > tp else 0
    load = ("missil", "bomba", "tanque")[ph]
    yy = 395 + 30 * (1 - ramp(k, 0, 0.3)) if t > tp else 395
    if load == "missil": missil(d, 470, yy, 0.8)
    elif load == "bomba": d.ellipse(P((420, yy - 10), (520, yy + 10)), fill=(60, 66, 60, 255))
    else: d.ellipse(P((400, yy - 14), (540, yy + 14)), fill=(170, 176, 184, 255))
    callout(d, t, tp, 470, 400, 260, 580, "O QUE VAI PENDURADO MUDA")
    ts = Wd("software")
    if t > ts:
        d.rounded_rectangle(P((860, 200), (1180, 420)), 10 * S, fill=(12, 20, 34, 240), outline=A(LINE, 255), width=S)
        for i in range(8):
            w = 60 + ((i * 53 + int(NOW[0] * 4) * 31) % 180)
            d.rectangle(P((880, 220 + i * 24), (880 + w, 230 + i * 24)), fill=A((80, 200, 120) if i % 3 else GOLD, 200))
        label(d, 1020, 450, "SOFTWARE DOS SISTEMAS", ramp(t, ts), 16, GOLD)

@larga
def m3(im, d, t, Wd):
    for i, (mod, oy) in enumerate((("f16", 0), ("f18", 120))):
        x, y, ang = voo(t, i * 0.4, 7, (-300, 300 + oy), (1500, 280 + oy))
        caca(d, x, y + bob(5, 1.5, i), 0.9, mod, ang=ang, misseis=1, bombas=1)
    label(d, 640, 140, "F-16 E F/A-18", ramp(t, Wd("f 16")), 24, GOLD)
    numcard(d, t, Wd("anos 80"), 300, 600, "ANOS 80", "POPULARIZAM A IDEIA", 260)
    tag(d, t, Wd("padrao"), 960, 600, "HOJE É O PADRÃO", (40, 120, 70))

@larga
def m4(im, d, t, Wd):
    fly(d, t, 0, 1.8, (-300, 330), (640, 320), "gripen", 1.6, curva="freia", fab=True, chama=0.5)
    tag(d, t, Wd("f 39"), 640, 140, "SAAB GRIPEN = F-39 NA FAB", (30, 60, 130))
    numcard(d, t, Wd("36"), 240, 590, "36", "AVIÕES · CONTRATO DE 2014", 300)
    numcard(d, t, Wd("2020"), 640, 590, "2020", "CHEGA O PRIMEIRO", 230)
    numcard(d, t, Wd("gaviao"), 1030, 590, "EMBRAER", "GAVIÃO PEIXOTO (SP)", 280)

@larga
def m5(im, d, t, Wd):
    estrada(d, 600, NOW[0], 0)
    tp = Wd("decola e pousa")
    if t < tp: x, y, ang = 1500, 300, 0
    elif t < tp + 2.5: x, y, ang = voo(t, tp, 2.5, (-250, 300), (520, 584), curva="freia")
    else: x, y, ang = 520, 584, 0
    caca(d, x, y, 0.9, "gripen", fab=True, ang=-abs(ang) * 0.2, misseis=min(2, int(max(0, t - Wd("rearma")) / 1.2)))
    crew = []
    te = Wd("equipe pequena")
    for i in range(5):
        a_ = Ator(1300 + i * 50, 600, 0.55, farda=(70, 90, 60) if i else (60, 70, 110), capacete=False, arma=None, vira=-1)
        a_.acao(te + i * 0.15, "run", ate=420 + i * 55).acao(te + 3.5, "crouch")
        a_.desenhar(d, t)
    stopwatch(d, 1100, 220, 55, ramp(t, Wd("10 minutos"), 4.0))
    numcard(d, t, Wd("10 minutos"), 870, 220, "~10 MIN", "REABASTECE E REARMA", 260)
    label(d, 640, 140, "ESTRADA VIRA PISTA", ramp(t, Wd("trechos de estrada")), 22, GOLD)

def m6(im, d, t, Wd):
    bars(d, t, Wd("ganha"), 330, 560, [("CUSTO", 80, (40, 120, 70)), ("FLEXIBILIDADE", 90, GOLD), ("ESPECIALIZAÇÃO", 55, STEEL2)], 100, 110, 140, 300)
    caca(d, 1000, 320, 1.3, "gripen", fab=True, misseis=1, bombas=1)
    tag(d, t, Wd("raramente"), 1000, 470, "RARAMENTE O MELHOR EM CADA COISA", STEEL2)
    bigtext(d, t, Wd("um aviao todas"), 640, 140, "UM AVIÃO, TODAS AS MISSÕES", 44)

# =============== 10 FURTIVO ===============
def f1(im, d, t, Wd):
    radar(d, 160, 600, 0.9, t, ondas=False)
    tf = Wd("caca furtivo e desenhado")
    fur = t > tf
    caca(d, 960, 300, 1.2, "f117" if fur else "f15")
    period = 1.6
    t0 = (int(NOW[0] / period)) * period
    pulso_radar(d, NOW[0], t0, 200, 540, 900, 320, vel=900, eco=0.12 if fur else 1.0)
    label(d, 960, 400, "ECO QUASE NÃO VOLTA" if fur else "ECO FORTE", ramp(t, tf if fur else Wd("eco")), 18, (40, 200, 120) if fur else RED)
    if fur:
        k = (NOW[0] - t0) * 900 - 740
        if k > 0:
            d.arc(P((960 - k * 0.3, 300 - k), (960 + k * 0.3, 300 + k)), 250, 290, fill=A(GOLD, 120), width=2 * S)
    tag(d, t, Wd("mandando uma onda"), 420, 160, "MANDA UMA ONDA, OUVE O ECO", (30, 60, 130))

def f2(im, d, t, Wd):
    planta(d, 560, 380, 2.0, "f22", rumo=90)
    callout(d, t, Wd("planas"), 560, 330, 430, 200, "FACES PLANAS E ANGULADAS")
    tb = Wd("bordas alinhadas")
    if t > tb:
        p = ramp(t, tb, 0.5)
        for dy in (0, 26):
            d.line(P((470, 470 + dy), (470 + 200 * p, 470 + dy - 120 * p)), fill=A(GOLD, 255), width=3 * S)
    callout(d, t, tb, 650, 380, 860, 220, "BORDAS ALINHADAS")
    callout(d, t, Wd("tinta"), 600, 460, 820, 340, "TINTA QUE ABSORVE A ONDA")
    ta = Wd("armas guardadas")
    p = ramp(t, ta, 0.6)
    if p > 0:
        d.rectangle(P((535, 380 - 50 * p), (585, 380 + 50 * p)), fill=A((20, 24, 30), 255))
        for i in range(3):
            if p > 0.7: d.rectangle(P((542 + i * 15, 350), (548 + i * 15, 410)), fill=A((230, 232, 236), 255))
    callout(d, t, ta, 585, 390, 820, 500, "ARMAS DENTRO DO CORPO")

@larga
def f3(im, d, t, Wd):
    x, y, ang = voo(t, 0, 3.0, (-300, 300), (640, 280), curva="freia")
    tv = Wd("depois vieram")
    al = 1 - ramp(t, tv, 0.4)
    if al > 0: caca(d, x, y, 1.6, "f117", ang=ang, a=int(255 * al))
    numcard(d, t, Wd("1983"), 280, 580, "1983", "F-117 OPERACIONAL", 260)
    tag(d, t, Wd("segredo"), 900, 580, "SEGREDO ATÉ 1988", RED)
    for i, (w, mod, txt, cor) in enumerate((("f 22", "f22", "F-22", None), ("f 35", "f35", "F-35", None), ("j 20", "f22", "J-20 · CHINA", (100, 110, 120)), ("sul 57", "su27", "SU-57 · RÚSSIA", (110, 130, 150)))):
        tw = Wd(w); p = ramp(t, tw, 0.5)
        if p > 0:
            cx = 200 + i * 290
            caca(d, cx, 300 - 30 * (1 - pop(p)), 0.75, mod, cor=cor, a=int(255 * p))
            label(d, cx, 370, txt, p, 16, GOLD)

@larga
def f4(im, d, t, Wd):
    td = Wd("derrubado")
    hit = td + 0.6
    x, y, ang = voo(t, 0, 9, (-200, 260), (1500, 230))
    if t < hit: caca(d, x, y, 1.0, "f117")
    else:
        hx, hy, _ = voo(hit, 0, 9, (-200, 260), (1500, 230))
        k = t - hit; explosao(d, t, hit, hx, hy, 60)
        caca(d, hx + 120 * k, hy + 90 * k * k, 1.0, "f117", ang=-30 * min(1, k), a=int(255 * max(0, 1 - k / 3)))
        smoke(d, hx + 100 * k - 40, hy + 80 * k * k - 20, 30, 140)
    if t > td - 1.6:
        hx, hy, _ = voo(hit, 0, 9, (-200, 260), (1500, 230))
        missil_voo(d, t, td - 1.6, 2.2, (hx + 80, 640), (hx, hy), s=0.6)
    tag(d, t, 0.2, 640, 140, "FURTIVO NÃO É INVISÍVEL", RED)
    numcard(d, t, Wd("27 de marco"), 250, 600, "27/03/1999", "SÉRVIA", 260)
    label(d, 960, 620, "MÍSSIL SOVIÉTICO DOS ANOS 60", ramp(t, Wd("anos 60")), 18, WHITE)

def f5(im, d, t, Wd):
    radar(d, 160, 600, 0.9, t, ondas=False)
    planta(d, 960, 330, 1.2, "f117", rumo=180 + 40 * math.sin(NOW[0] * 0.5) if t > Wd("de frente") else 180)
    def onda(y0, lam, amp, col, a):
        pts = [(x, y0 + amp * math.sin((x - NOW[0] * 300) / lam)) for x in range(200, 860, 6)]
        d.line(P(*pts), fill=A(col, a), width=3 * S)
    onda(480, 50, 30, GOLD, 255 * ramp(t, Wd("onda")))
    onda(560, 8, 10, GREY, 160 * ramp(t, Wd("onda")))
    label(d, 330, 420, "ONDA LONGA: ENXERGA MELHOR", ramp(t, Wd("mais longa")), 15, GOLD, "l")
    tag(d, t, Wd("sem tanta precisao"), 600, 650, "MAS SEM TANTA PRECISÃO", STEEL2)
    label(d, 960, 480, "DE FRENTE: DIFÍCIL · DE LADO: MAIS FÁCIL", ramp(t, Wd("de frente")), 15, WHITE)

def f6(im, d, t, Wd):
    tp = Wd("pendurar")
    caca(d, 480, 330, 2.0, "f22", misseis=2 if t > tp else 0)
    tb = Wd("8 missas")
    p = ramp(t, tb, 0.6)
    if p > 0:
        d.rectangle(P((420, 360), (560, 360 + 40 * p)), fill=A((20, 24, 30), 255))
        for i in range(8):
            if t > tb + 0.3 + i * 0.15: d.rectangle(P((428 + i * 16, 366), (436 + i * 16, 396)), fill=A((230, 232, 236), 255))
    numcard(d, t, tb, 940, 250, "8", "MÍSSEIS NA BARRIGA", 240)
    if t > tp:
        pulso_radar(d, NOW[0], int(NOW[0] / 1.2) * 1.2, 1200, 600, 600, 380, vel=900, eco=1.0, eco_cor=RED)
    tag(d, t, tp, 940, 430, "NA ASA? ACABA O DISFARCE", RED)
    bigtext(d, t, Wd("invisivel nao"), 640, 600, "INVISÍVEL NÃO EXISTE", 50)

# =============== 11 SEXTA GERAÇÃO ===============
def x1(im, d, t, Wd):
    planta(d, 560, 380, 2.1, "sexta", rumo=90 + 10 * math.sin(NOW[0] * 0.6))
    label(d, 640, 140, "EM DESENVOLVIMENTO AGORA", ramp(t, Wd("desenvolvendo")), 20, WHITE)
    tc = Wd("sem calda")
    if t > tc:
        caca(d, 1030, 360, 0.8, "f22", a=180)
        xmark(d, t, tc + 0.3, 960, 300, 30)
    callout(d, t, tc, 560, 470, 760, 600, "SEM CAUDA VERTICAL = MENOS RADAR")

@larga
def x2(im, d, t, Wd):
    caca(d, 760, 360 + bob(5), 1.1, "sexta", chama=0.3)
    td = Wd("drones")
    drone_bando(d, t, td, 760, 360, 4, 0.45)
    if t > td + 1.5:
        offs = [(-160, -90), (-160, 90), (-300, -170), (-300, 170)]
        for i, (ox, oy) in enumerate(offs):
            ph = (NOW[0] * 3 + i) % 1
            d.line(P((760, 360), (760 + ox, 360 + oy)), fill=(236, 196, 96, int(60 + 120 * ph)), width=2 * S)
    tag(d, t, Wd("papel do piloto"), 640, 140, "MUDA O PAPEL DO PILOTO", (30, 60, 130))
    label(d, 640, 640, "CHEFE DE ESQUADRILHA COM ROBÔS COMO ALAS", ramp(t, Wd("chefe")), 18, GOLD)

def x3(im, d, t, Wd):
    progs = (("boeing", "F-47", "EUA · BOEING · 2025"), ("g cap", "GCAP", "REINO UNIDO · ITÁLIA · JAPÃO"),
             ("fcas", "FCAS", "FRANÇA · ALEMANHA · ESPANHA"), ("j 36", "“J-36”", "CHINA · IMAGENS EM 2024"))
    for i, (w, big, small) in enumerate(progs):
        tw = Wd(w); p = ramp(t, tw, 0.4)
        if p <= 0: continue
        cx = 340 + (i % 2) * 600; cy = 260 + (i // 2) * 230
        d.rounded_rectangle(P((cx - 260, cy - 90 + 20 * (1 - p)), (cx + 260, cy + 90 + 20 * (1 - p))), 14 * S, fill=A((20, 30, 52), 240 * p), outline=A(GOLD, 200 * p), width=2 * S)
        planta(d, cx - 160, cy, 0.5, "sexta", rumo=90 + 8 * math.sin(NOW[0] + i), a=int(255 * p))
        label(d, cx + 60, cy - 40, big, p, 30, GOLD)
        label(d, cx + 60, cy + 20, small, p, 13, WHITE)

def x4(im, d, t, Wd):
    tc = Wd("centenas")
    n = int(min(12, max(0, t - tc) * 6))
    for i in range(n):
        d.rounded_rectangle(P((180, 600 - i * 26), (360, 620 - i * 26)), 4 * S, fill=A((70, 140, 80), 255), outline=A((40, 90, 50), 255), width=S)
    label(d, 270, 640, "US$", ramp(t, tc), 18, GOLD)
    tag(d, t, tc, 640, 140, "CENTENAS DE MILHÕES DE DÓLARES POR AVIÃO", RED)
    td = Wd("drones entram")
    d.rectangle(P((900, 200), (1280, 560)), fill=(200, 50, 40, int(40 * ramp(t, td))))
    label(d, 1090, 230, "ZONA PERIGOSA", ramp(t, td), 15, RED)
    caca(d, 600, 380, 0.9, "sexta")
    for i in range(3):
        p = ramp(t, td + i * 0.3, 2.0)
        caca(d, 650 + 450 * p, 300 + i * 80, 0.4, "drone")
    bigtext(d, t, Wd("piloto vira"), 640, 620, "O PILOTO VIRA COMANDANTE", 44)

# =============== 12 DRONE DE COMBATE ===============
@larga
def z1(im, d, t, Wd):
    caca(d, 520, 360 + bob(5), 1.0, "f35")
    p = ramp(t, 0.1, 1.2)
    dx, dy = 820 + 200 * (1 - p), 260
    caca(d, dx, dy + bob(5, 1.6, 2), 0.6, "drone", a=int(255 * p))
    caca(d, dx, 470 + bob(5, 1.6, 3), 0.6, "drone", a=int(255 * p))
    callout(d, t, Wd("sensores"), dx, dy, 1000, 140, "SENSORES")
    tm = Wd("misseis")
    if t > tm: missil_voo(d, t, tm, 1.5, (dx + 60, 480), (1500, 400))
    tj = Wd("confundir")
    if t > tj:
        for i in range(4):
            r = ((NOW[0] * 120 + i * 40) % 160)
            d.arc(P((dx - r, 470 - r), (dx + r, 470 + r)), -40, 40, fill=(255, 120, 110, int(220 * (1 - r / 160))), width=3 * S)
        label(d, 1080, 600, "CONFUNDIR O RADAR", ramp(t, tj), 15, RED)
    label(d, 640, 640, "VOA COMO UM ALA DO CAÇA TRIPULADO", ramp(t, Wd("como um ala")), 18, GOLD)

def z2(im, d, t, Wd):
    caca(d, 420, 360 + bob(4), 2.2, "drone")
    for i, (w, txt) in enumerate((("sem cabine", "CABINE"), ("assento", "ASSENTO EJETÁVEL"), ("oxigenio", "OXIGÊNIO"), ("forca g", "LIMITE DE FORÇA G"))):
        tw = Wd(w)
        tag(d, t, tw, 940, 240 + i * 70, txt, STEEL2)
        xmark(d, t, tw + 0.2, 1110, 240 + i * 70, 18)
    tg = Wd("corpo humano")
    if t > tg:
        k = ramp(t, tg, 1.5)
        cx, cy = 480, 600
        d.arc(P((cx - 70, cy - 70), (cx + 70, cy + 70)), 180, 360, fill=A(LINE, 255), width=3 * S)
        a_ = math.radians(180 + 170 * k)
        d.line(P((cx, cy), (cx + 60 * math.cos(a_), cy + 60 * math.sin(a_))), fill=A(RED if k > 0.55 else GOLD, 255), width=4 * S)
        label(d, cx, cy + 20, "SEM LIMITE HUMANO", k, 14, WHITE)

@larga
def z3(im, d, t, Wd):
    x, y, _ = voo(t, 0, 6, (-200, 300), (1500, 280)); caca(d, x, y + bob(4), 0.8, "drone", cor=(90, 100, 110))
    x2, y2, _ = voo(t, Wd("xq 58"), 6, (-200, 450), (1500, 430)); caca(d, x2, y2 + bob(4, 1.5, 2), 0.8, "drone")
    numcard(d, t, Wd("mk 28"), 300, 580, "2021", "MQ-28 GHOST BAT · AUSTRÁLIA", 340)
    numcard(d, t, Wd("xq 58"), 960, 580, "2019", "XQ-58 VALKYRIE · EUA", 300)
    tag(d, t, Wd("ja testam"), 640, 140, "TESTES AO LADO DO F-35 E DO F-47", (30, 60, 130))

def z4(im, d, t, Wd):
    caca(d, 900, 300 + bob(5), 1.2, "drone", misseis=1)
    op = Ator(300, 600, 1.0, farda=(60, 70, 100), capacete=False, arma=None)
    op.acao(0.2, "walk", ate=380).acao(Wd("decisao de disparar"), "point")
    op.desenhar(d, t)
    tag(d, t, Wd("nao e um robo"), 640, 140, "NÃO DECIDE SOZINHO QUEM ATACAR", RED)
    tag(d, t, Wd("decisao de disparar"), 640, 640, "A DECISÃO DE DISPARAR É HUMANA", (40, 120, 70))
    td = Wd("decisao de disparar")
    if t > td:
        for i in range(10):
            u = ((NOW[0] * 1.5 + i / 10) % 1); d.ellipse(P((430 + u * 420 - 3, 470 - u * 160 - 3), (430 + u * 420 + 3, 470 - u * 160 + 3)), fill=A(GOLD, 220))
    label(d, 900, 420, "EXECUTA, VOA E SE ARRISCA", ramp(t, Wd("o drone executa")), 16, WHITE)

@larga
def z5(im, d, t, Wd):
    td = Wd("derrubado")
    x, y, _ = voo(t, 0, 8, (100, 300), (1300, 260))
    if t < td + 0.8: caca(d, x, y, 0.8, "drone")
    if t > td: missil_voo(d, t, td - 0.6, 1.4, (1300, 700), voo(td + 0.8, 0, 8, (100, 300), (1300, 260))[:2], s=0.5)
    explosao(d, t, td + 0.8, *voo(td + 0.8, 0, 8, (100, 300), (1300, 260))[:2], 60)
    tag(d, t, td + 0.8, 640, 140, "NINGUÉM MORRE", (40, 120, 70))
    bars(d, t, Wd("fracao"), 460, 650, [("CAÇA TRIPULADO", 100, RED), ("DRONE", 18, (40, 120, 70))], 100, 120, 220, 190)
    label(d, 640, 210, "A META: CUSTAR UMA FRAÇÃO", ramp(t, Wd("fracao")), 18, GOLD)

def z6(im, d, t, Wd):
    caca(d, 360, 320, 1.0, "f35")
    jam = ramp(t, Wd("interferido"), 0.4)
    wob = 14 * jam * math.sin(NOW[0] * 9)
    caca(d, 920, 380 + wob, 0.8, "drone", ang=wob * 0.6)
    tl = Wd("link")
    if t > tl:
        for i in range(12):
            u = i / 12; ok = jam < 0.5 or (int(NOW[0] * 10 + i) % 3 != 0)
            if ok: d.line(P((460 + 380 * u, 330 + 50 * u), (480 + 380 * u, 334 + 50 * u)), fill=A(RED if jam > 0.5 else GOLD, 230), width=3 * S)
    if jam > 0:
        for i in range(4):
            r = ((NOW[0] * 140 + i * 40) % 160)
            d.arc(P((1100 - r, 560 - r), (1100 + r, 560 + r)), 180, 270, fill=(255, 110, 100, int(220 * (1 - r / 160))), width=3 * S)
        label(d, 1040, 620, "INTERFERÊNCIA", jam, 15, RED)
    label(d, 640, 140, "DEPENDE DO LINK DE COMUNICAÇÃO", ramp(t, tl), 20, WHITE)
    bigtext(d, t, Wd("feito para ser"), 520, 600, "FEITO PARA SER PERDIDO", 46)

# ---------------- itens ----------------
ITENS = [
    dict(titulo="CAÇA A HÉLICE", nome="Caça a hélice", st=st1, inicio="o caca a elis o avo", cenas=[
        ("o avo de todos", "ceu", "COMO FUNCIONA", a1), ("na frente do piloto", "navy", "O PROBLEMA", a2),
        ("pouco depois a fokker", "navy", "O SINCRONIZADOR", a3), ("o brasil tem historia", "ceu", "NO BRASIL", a4),
        ("o que quase ninguem sabe a propria", "navy", "O LIMITE", a5), ("hoje eles estao", "navy", "HOJE", a6)]),
    dict(titulo="JATO DE 1ª GERAÇÃO", nome="Jato de 1ª geração", st=st2, inicio="caca ajato de primeira geracao", cenas=[
        ("o fim da elis", "ceu", "", j1), ("no lugar do pistao", "navy", "COMO FUNCIONA", j2),
        ("o primeiro caca ajato", "ceu", "O PRIMEIRO", j3), ("mas tem um porem as turbinas", "navy", "O PROBLEMA", j4),
        ("e na decolagem", "pista", "PRESA FÁCIL", j5), ("o brasil entrou", "ceu", "NO BRASIL", j6)]),
    dict(titulo="INTERCEPTADOR", nome="Interceptador", st=st3, inicio="interceptador o caca que so", cenas=[
        ("a missao dele", "pista", "A MISSÃO", i1), ("ele nao precisa fazer", "navy", "O QUE ELE PRECISA", i2),
        ("o exemplo mais extremo", "noite", "RECORDE", i3), ("no brasil a", "navy", "NO BRASIL", i4),
        ("o que quase ninguem sabe o ocidente", "ceu", "1976", i5), ("e ai os americanos", "navy", "POR DENTRO", i6),
        ("muito rapido em linha reta", "ceu_rapido", "O LIMITE", i7)]),
    dict(titulo="CAÇA LEVE", nome="Caça leve", st=st4, inicio="caca leve o caca que cabe", cenas=[
        ("a ideia e simples", "navy", "A IDEIA", l1), ("o simbolo dessa ideia", "ceu", "O F-5", l2),
        ("no brasil ele chegou", "ceu", "NO BRASIL", l3), ("aqui o filme mente", "cinema", "", l4),
        ("e isso tem uma explicacao", "ceu", "A ESCOLA TOP GUN", l5), ("os limites vem dai pouco", "navy", "O LIMITE", l6)]),
    dict(titulo="CAÇA-BOMBARDEIRO", nome="Caça-bombardeiro", st=st5, inicio="caca bombardeiro caca bombardeiro", cenas=[
        ("o caca que olha", "campo", "", b1), ("em baixo das asas", "navy", "POR DENTRO", b2),
        ("o brasil construiu", "ceu", "NO BRASIL", b3), ("o que a maioria entende errado", "navy", "O QUE ENTENDEM ERRADO", b4),
        ("porque o maior inimigo", "ceu", "VOO BAIXO", b5), ("segundo a fabricante", "navy", "OS NÚMEROS", b6)]),
    dict(titulo="SUPERIORIDADE AÉREA", nome="Superioridade aérea", st=st6, inicio="caca de superioridade aerea", cenas=[
        ("esse foi feito", "ceu", "", s1), ("o exemplo classico", "ceu", "O F-15", s2),
        ("os motores dele produzem", "ceu_rapido", "EMPUXO > PESO", s3), ("o lado sovietico", "ceu", "O RIVAL", s4),
        ("o que quase ninguem sabe em 1983", "navy", "1983", s5), ("e pousou", "pista", "O POUSO", s6),
        ("em combate aereo o f 15", "navy", "O PLACAR", s7)]),
    dict(titulo="CAÇA EMBARCADO", nome="Caça embarcado", st=st7, inicio="caca embarcado o caca que mora", cenas=[
        ("ele decola e pousa", "mar", "", n1), ("para isso tem trem", "navy", "POR DENTRO", n2),
        ("na decolagem uma catapulta", "mar", "CATAPULTA", n3), ("no poiso o gancho", "mar", "O POUSO", n4),
        ("tudo comecou em 1911", "mar", "1911", n5), ("no brasil a marinha", "mar", "NO BRASIL", n6),
        ("o que quase ninguem sabe quando", "mar", "O SEGREDO", n7), ("pousar em portavioes", "navy", "", n8)]),
    dict(titulo="DECOLAGEM VERTICAL", nome="Decolagem vertical", st=st8, inicio="caca de decolagem vertical", cenas=[
        ("em vez de jogar o jato", "navy", "COMO FUNCIONA", v1), ("o pioneiro foi", "campo", "O HARRIER", v2),
        ("na guerra das malvinas", "ceu", "MALVINAS", v3), ("hoje a ideia continua", "mar", "F-35B", v4),
        ("mas tem um porem decolar", "navy", "O CUSTO", v5), ("por isso na pratica", "mar", "NA PRÁTICA", v6)]),
    dict(titulo="MULTIMISSÃO", nome="Multimissão", st=st9, inicio="caca multimissao o caca que faz", cenas=[
        ("em vez de um aviao", "navy", "", m1), ("o que muda e o que vai", "navy", "A TROCA", m2),
        ("o americano f 16", "ceu", "OS PIONEIROS", m3), ("o brasil escolheu", "ceu", "NO BRASIL", m4),
        ("o que quase ninguem sabe ele foi", "campo", "BASE NA ESTRADA", m5), ("os limites vem dai um aviao", "navy", "O LIMITE", m6)]),
    dict(titulo="CAÇA FURTIVO", nome="Caça furtivo", st=st10, inicio="caca furtivo o caca que o radar", cenas=[
        ("o radar funciona", "navy", "COMO FUNCIONA", f1), ("faceis planas", "navy", "O DESENHO", f2),
        ("o primeiro foi o americano", "noite", "OS FURTIVOS", f3), ("mas tenho porem", "noite", "SÉRVIA, 1999", f4),
        ("a bateria servia", "navy", "ONDA LONGA", f5), ("e para continuar furtivo", "navy", "O LIMITE", f6)]),
    dict(titulo="SEXTA GERAÇÃO", nome="Sexta geração", st=st11, inicio="caca de sexta geracao", cenas=[
        ("e o que os paises", "navy", "", x1), ("a grande mudanca", "ceu", "O NOVO PAPEL", x2),
        ("em marco de 2025", "navy", "OS PROGRAMAS", x3), ("o que quase ninguem sabe o maior", "navy", "O CUSTO", x4)]),
    dict(titulo="DRONE DE COMBATE", nome="Drone de combate", st=st12, inicio="drone de combate o caca sem", cenas=[
        ("ele voa ao lado", "ceu", "", z1), ("sem cabine", "navy", "SEM PILOTO", z2),
        ("o australiano", "ceu", "OS PRIMEIROS", z3), ("o que a maioria entende errado nao", "navy", "QUEM DECIDE", z4),
        ("e a grande vantagem", "ceu", "O PREÇO", z5), ("os limites vem dai ele depende", "navy", "O LIMITE", z6)]),
]
