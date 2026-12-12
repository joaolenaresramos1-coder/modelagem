"""Blindados de perfil (paramétricos) para vídeos sobre veículos de combate.
blindado(d, x, y, s, modelo, vira=1, anda=0, elev=0, recuo=0, porta=0, ponte=0, guindaste=0, cor=, a=, ang=)
  (x, y) = ponto no CHÃO no meio do veículo; frente para a direita (vira=-1 inverte). ~40 px por metro com s=1.
  anda = velocidade (gira rodas/esteiras e balança o casco); elev = elevação do canhão em graus;
  recuo 0..1 = canhão recuando no tiro; porta 0..1 = rampa/porta traseira abrindo;
  ponte 0..1 = lança-ponte estendendo (biber); guindaste 0..1 = braço do socorro (berge).
Devolve dict com pontos na tela: boca (saída do canhão), porta (traseira), topo, radar.
Modelos: ft, mark1, tiger, leopard, abrams, t90, hetzer, centauro, cascavel, m113, bmp1, bradley,
         guarani, stryker, gepard, shilka, m109, pzh2000, mrap, biber, berge.
Também: tiro_canhao, poeira, drone_fpv, mina, explosao_v, rio, caminhao, frente_tiger, vagao.
"""
import math
from kit import *
from fuzis import _Pen, _shade

OD = (96, 104, 72); TANC = (186, 170, 128); AMAR = (184, 164, 108); VERDE2 = (84, 98, 62)
ESC = (38, 40, 42); RODA = (66, 68, 70); BORR = (30, 30, 32); VIDRO = (90, 130, 160)

# ---------------- rodagem ----------------
def _esteira(p, xr, xf, r, n, fase, cor=ESC, ergue=0.0, intercala=False):
    """esteira do chão (0) até 2r+6; xr..xf = trás..frente; n rodas de apoio"""
    top = -2 * r - 6
    pts = [(xr + r, 0), (xf - r, 0)]
    for i in range(9):
        a = -math.pi / 2 + i * math.pi / 8; pts.append((xf - r + (r + 3) * math.cos(a) + ergue * 0.3, -r - 3 + (r + 3) * -math.sin(a) * -1 - ergue * (i / 8)))
    pts += [(xf - r, top - ergue), (xr + r, top)]
    for i in range(9):
        a = math.pi / 2 + i * math.pi / 8; pts.append((xr + r + (r + 3) * math.cos(a), -r - 3 - (r + 3) * math.sin(a)))
    p.poly(cor, *pts)
    # elos correndo
    for i in range(int((xf - xr) / 14) + 1):
        u = ((i * 14 - fase * 60) % (xf - xr)); p.rect(_shade(cor, 1.5), xr + r + u * (xf - xr - 2 * r) / (xf - xr) - 1, -4, xr + r + u * (xf - xr - 2 * r) / (xf - xr) + 2, 0)
    rw = (xf - xr - 2 * r) / max(1, n - 1)
    for i in range(n):
        cx = xr + r + i * rw; cy = -r - 2 + (4 if intercala and i % 2 else 0)
        p.circ(RODA, cx, cy, r * (1.05 if intercala else 0.86), 16); p.circ(_shade(RODA, 0.75), cx, cy, r * 0.35, 10)
        a = fase * 4 + i; p.line(_shade(RODA, 0.6), 2, (cx - r * 0.6 * math.cos(a), cy - r * 0.6 * math.sin(a)), (cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a)))
    p.circ(_shade(RODA, 0.8), xf - r, -r - 3 - ergue, r * 0.7, 12); p.circ(_shade(RODA, 0.8), xr + r, -r - 3, r * 0.6, 12)

def _rodas(p, xs, r, fase, susp=0.0):
    for i, cx in enumerate(xs):
        cy = -r
        p.circ(BORR, cx, cy, r, 20); p.circ((96, 98, 100), cx, cy, r * 0.55, 14); p.circ(_shade(RODA, 0.6), cx, cy, r * 0.2, 8)
        for k in range(3):
            a = fase * 5 + k * 2.09; p.line(_shade(RODA, 0.5), 2, (cx, cy), (cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a)))

def _cano(p, gx, gy, comp, cal, elev, cor, recuo=0.0, freio=False, luva=0):
    c, s_ = math.cos(math.radians(elev)), math.sin(math.radians(elev))
    gx -= recuo * 18 * c; gy += recuo * 18 * s_
    ex, ey = gx + comp * c, gy - comp * s_
    nx, ny = s_ * cal / 2, c * cal / 2
    p.poly(cor, (gx - nx, gy - ny), (ex - nx, ey - ny), (ex + nx, ey + ny), (gx + nx, gy + ny))
    if luva: # evacuador de gases no meio do cano
        mx, my = gx + comp * 0.6 * c, gy - comp * 0.6 * s_
        p.poly(cor, (mx - nx * 1.6, my - ny * 1.6), (mx + 14 * c - nx * 1.6, my - 14 * s_ - ny * 1.6), (mx + 14 * c + nx * 1.6, my - 14 * s_ + ny * 1.6), (mx + nx * 1.6, my + ny * 1.6))
    if freio:
        p.poly(_shade(cor, 0.8), (ex - 14 * c - nx * 1.7, ey + 14 * s_ - ny * 1.7), (ex - nx * 1.7, ey - ny * 1.7), (ex + nx * 1.7, ey + ny * 1.7), (ex - 14 * c + nx * 1.7, ey + 14 * s_ + ny * 1.7))
    return (ex, ey)

def _antena(p, x, y, h=70, cor=(30, 30, 30)):
    sw = 6 * math.sin(NOW[0] * 3 + x)
    p.line(cor, 1.5, (x, y), (x + sw * 0.5, y - h * 0.5), (x + sw, y - h))

# ---------------- modelos ----------------
def _ft(p, o):
    c = o["cor"] or (150, 140, 110)
    _esteira(p, -90, 92, 14, 5, o["fase"], ergue=22)
    p.poly(c, (-96, -40), (-80, -78), (40, -80), (70, -66), (98, -52), (92, -38))
    p.poly(_shade(c), (-96, -40), (-150, -20), (-148, -12), (-92, -30))        # cauda
    p.poly(c, (-30, -80), (-26, -118), (30, -120), (36, -80))                   # torre
    p.circ(_shade(c, 0.85), 2, -122, 10, 10)
    b = _cano(p, 30, -102, 34, 7, o["elev"], ESC, o["recuo"])
    return dict(boca=b, porta=(-90, -50), topo=(0, -132))

def _mark1(p, o):
    c = o["cor"] or (122, 106, 80)
    out = [(-170, -30), (-120, -132), (120, -132), (176, -10), (150, 0), (-140, 0)]
    p.poly(ESC, *out)
    p.poly(c, (-150, -32), (-112, -118), (112, -118), (158, -14), (140, -10), (-126, -12))
    for i in range(int(o["fase"] * 3) % 3, 40, 3):
        u = i / 40; x = -140 + 290 * u; p.rect(_shade(ESC, 1.6), x, -4, x + 3, 0)
    p.rect(_shade(c, 0.85), -40, -92, 50, -40)                                  # sponson
    b = _cano(p, 40, -70, 46, 8, o["elev"], ESC, o["recuo"])
    p.poly(ESC, (-170, -26), (-216, -10), (-206, 0), (-160, -14)); p.circ(RODA, -206, -14, 14, 12)
    return dict(boca=b, porta=(-150, -40), topo=(0, -140))

def _tiger(p, o):
    c = o["cor"] or AMAR
    _esteira(p, -128, 132, 22, 8, o["fase"], intercala=True)
    p.poly(c, (-136, -50), (-130, -88), (110, -88), (130, -80), (136, -50))
    p.rect(_shade(c), -136, -54, 136, -48)
    p.poly(c, (-70, -88), (-74, -138), (54, -140), (62, -88))
    p.poly(_shade(c, 0.88), (-68, -140), (-64, -148), (-20, -148), (-16, -140))
    b = _cano(p, 58, -116, 170, 9, o["elev"], _shade(c, 0.85), o["recuo"], freio=True)
    _antena(p, -110, -88)
    return dict(boca=b, porta=(-136, -70), topo=(-40, -150))

def _mbt(p, o, estilo):
    c = o["cor"] or (OD if estilo != "abrams" else TANC)
    if estilo == "t90": c = o["cor"] or (88, 100, 62)
    _esteira(p, -136, 140, 17, 7 if estilo != "t90" else 6, o["fase"])
    p.rect(_shade(c, 0.9), -136, -54, 140, -38)                                 # saia lateral
    if estilo == "leopard":
        p.poly(c, (-140, -54), (-136, -84), (96, -84), (150, -64), (146, -54))
        p.poly(c, (-90, -84), (-80, -122), (20, -132), (66, -118), (78, -84))
        b = _cano(p, 66, -104, 186, 8, o["elev"], _shade(c, 0.85), o["recuo"], luva=1)
    elif estilo == "abrams":
        p.poly(c, (-140, -54), (-140, -82), (90, -82), (158, -62), (150, -54))
        p.poly(c, (-118, -82), (-118, -120), (40, -124), (96, -104), (96, -82))
        p.rect(_shade(c, 0.85), -30, -132, 10, -124)
        b = _cano(p, 90, -100, 200, 9, o["elev"], _shade(c, 0.85), o["recuo"], luva=1)
    else:   # t90
        p.poly(c, (-140, -54), (-138, -78), (90, -78), (152, -60), (146, -54))
        p.poly(c, (-70, -78), (-58, -114), (10, -122), (60, -108), (72, -78))
        for i in range(5): p.rect(_shade(c, 0.8), -50 + i * 22, -110 - (2 if i % 2 else 0), -34 + i * 22, -96)
        b = _cano(p, 66, -96, 196, 8, o["elev"], _shade(c, 0.8), o["recuo"], luva=1)
    _antena(p, -100, -84)
    return dict(boca=b, porta=(-140, -70), topo=(-10, -140))

def _hetzer(p, o):
    c = o["cor"] or AMAR
    _esteira(p, -108, 110, 22, 4, o["fase"])
    p.poly(c, (-116, -50), (-104, -104), (40, -110), (124, -56), (116, -46))
    p.rect(_shade(c, 0.88), -30, -118, 0, -110)
    b = _cano(p, 64, -86, 120, 8, o["elev"], _shade(c, 0.8), o["recuo"], freio=True)
    return dict(boca=b, porta=(-116, -70), topo=(-20, -120))

def _rodado(p, o, n, L, h, cor, r=19):
    xs = [(-L / 2 + 40) + i * (L - 80) / (n - 1) for i in range(n)] if n > 1 else [0]
    _rodas(p, xs, r, o["fase"])
    return xs

def _centauro(p, o):
    c = o["cor"] or (92, 100, 66)
    xs = [-112, -64, 40, 92]; _rodas(p, xs, 20, o["fase"])
    p.poly(c, (-150, -26), (-148, -76), (100, -76), (150, -50), (146, -26))
    p.poly(c, (-80, -76), (-74, -114), (30, -118), (70, -104), (78, -76))
    b = _cano(p, 70, -98, 210, 8, o["elev"], _shade(c, 0.85), o["recuo"], luva=1)
    _antena(p, -120, -76)
    return dict(boca=b, porta=(-150, -50), topo=(-20, -124))

def _cascavel(p, o):
    c = o["cor"] or (100, 108, 74)
    _rodas(p, [-74, -30, 70], 20, o["fase"])
    p.poly(c, (-104, -26), (-100, -70), (60, -72), (110, -46), (104, -26))
    p.poly(c, (-50, -72), (-44, -104), (24, -108), (50, -94), (56, -72))
    b = _cano(p, 50, -90, 96, 7, o["elev"], _shade(c, 0.85), o["recuo"], freio=True)
    _antena(p, -80, -72)
    return dict(boca=b, porta=(-104, -50), topo=(0, -110))

def _m113(p, o):
    c = o["cor"] or OD
    _esteira(p, -96, 100, 15, 5, o["fase"])
    p.poly(c, (-100, -40), (-98, -100), (54, -100), (104, -66), (104, -40))
    p.rect(_shade(c, 0.85), -10, -108, 20, -100)
    p.line(ESC, 3, (6, -110), (40, -112))                                        # metralhadora .50
    pa = o["porta"]                                                              # rampa traseira (dobradiça embaixo)
    ang = math.radians(90 * pa)
    hx, hy = -100, -34
    p.poly(_shade(c, 0.9), (hx, hy), (hx - 62 * math.sin(ang), hy - 62 * math.cos(ang) + 0), (hx - 62 * math.sin(ang) - 6 * math.cos(ang), hy - 62 * math.cos(ang) + 6 * math.sin(ang)), (hx - 6, hy))
    if pa > 0.05: p.rect((20, 22, 24), -98, -96, -92, -36)
    _antena(p, -80, -100)
    return dict(boca=(40, -112), porta=(hx - 62 * math.sin(ang), -6), topo=(0, -110))

def _bmp1(p, o):
    c = o["cor"] or (88, 100, 62)
    _esteira(p, -128, 128, 16, 6, o["fase"])
    p.poly(c, (-132, -40), (-130, -84), (-10, -88), (140, -54), (132, -40))
    p.poly(c, (-30, -88), (-24, -112), (20, -112), (30, -88))
    b = _cano(p, 20, -102, 60, 6, o["elev"], ESC, o["recuo"])
    p.rect(ESC, -8, -122, 40, -116)                                              # trilho do míssil
    pa = o["porta"]
    p.poly(_shade(c, 0.85), (-132, -42), (-132 - 50 * pa, -42 + 8 * pa), (-132 - 50 * pa, -82 + 8 * pa), (-130, -82))
    return dict(boca=b, porta=(-140, -60), topo=(0, -124))

def _bradley(p, o):
    c = o["cor"] or TANC
    _esteira(p, -120, 124, 17, 6, o["fase"])
    p.poly(c, (-124, -40), (-124, -106), (60, -106), (130, -66), (128, -40))
    p.poly(c, (-36, -106), (-32, -140), (40, -140), (56, -106))
    b = _cano(p, 50, -124, 84, 5, o["elev"], ESC, o["recuo"])
    tw = o.get("tow", 0.0)
    p.poly(_shade(c, 0.85), (-50, -124 - 30 * tw), (6, -124 - 30 * tw), (6, -106 - 30 * tw), (-50, -106 - 30 * tw))
    pa = o["porta"]; ang = math.radians(90 * pa)
    p.poly(_shade(c, 0.9), (-124, -36), (-124 - 66 * math.sin(ang), -36 - 66 * math.cos(ang)), (-130 - 66 * math.sin(ang), -36 - 66 * math.cos(ang) + 6 * math.sin(ang)), (-130, -36))
    _antena(p, -100, -106)
    return dict(boca=b, porta=(-124 - 66 * math.sin(ang), -6), topo=(0, -144), tow=(-22, -116 - 30 * tw))

def _guarani(p, o):
    c = o["cor"] or (92, 104, 70)
    _rodas(p, [-96, -14, 76], 22, o["fase"])
    p.poly(c, (-136, -28), (-134, -112), (64, -112), (138, -66), (136, -28))
    p.rect(VIDRO, 70, -100, 98, -86)
    p.rect(_shade(c, 0.8), -30, -126, 20, -112); b = _cano(p, 14, -120, 50, 4, o["elev"], ESC, o["recuo"])
    pa = o["porta"]; ang = math.radians(90 * pa)
    p.poly(_shade(c, 0.9), (-136, -30), (-136 - 74 * math.sin(ang), -30 - 74 * math.cos(ang)), (-142 - 74 * math.sin(ang), -30 - 74 * math.cos(ang) + 6 * math.sin(ang)), (-142, -30))
    _antena(p, -110, -112)
    return dict(boca=b, porta=(-136 - 74 * math.sin(ang), -6), topo=(0, -130))

def _stryker(p, o):
    c = o["cor"] or (90, 98, 70)
    _rodas(p, [-120, -64, 40, 96], 20, o["fase"])
    p.poly(c, (-156, -26), (-154, -108), (80, -108), (158, -64), (152, -26))
    p.rect(_shade(c, 0.8), -20, -122, 20, -108); b = _cano(p, 16, -116, 46, 4, o["elev"], ESC, o["recuo"])
    _antena(p, -130, -108)
    return dict(boca=b, porta=(-156, -50), topo=(0, -126))

def _gepard(p, o):
    c = o["cor"] or (92, 102, 70)
    _esteira(p, -140, 144, 17, 7, o["fase"])
    p.poly(c, (-146, -54), (-140, -84), (96, -84), (152, -64), (148, -54))
    p.poly(c, (-70, -84), (-70, -150), (60, -150), (70, -84))
    b = _cano(p, 40, -124, 130, 5, o["elev"], ESC, o["recuo"])
    p.rect(ESC, 20, -132, 46, -116)
    rx, ry = -40, -172; k = abs(math.cos(NOW[0] * o.get("giro", 2.5)))           # radar de busca girando
    p.line(ESC, 3, (rx, -150), (rx, ry))
    p.poly((200, 204, 210), (rx - 40 * k, ry - 8), (rx + 40 * k, ry - 8), (rx + 40 * k, ry + 4), (rx - 40 * k, ry + 4))
    p.circ(_shade(c, 0.8), 70, -134, 14, 14)                                     # radar de tiro (frente)
    return dict(boca=b, porta=(-146, -70), topo=(0, -180), radar=(rx, ry))

def _shilka(p, o):
    c = o["cor"] or (88, 100, 62)
    _esteira(p, -118, 120, 16, 6, o["fase"])
    p.poly(c, (-124, -40), (-120, -74), (90, -74), (128, -52), (124, -40))
    p.poly(c, (-90, -74), (-86, -110), (60, -110), (74, -74))
    for i, dy in enumerate((-100, -86)): _cano(p, 60, dy, 74, 3.5, o["elev"], ESC, o["recuo"])
    rx, ry = -60, -128; k = abs(math.cos(NOW[0] * 2.5))
    p.line(ESC, 3, (rx, -110), (rx, ry))
    p.poly((200, 204, 210), (rx - 30 * k, ry - 6), (rx + 30 * k, ry - 6), (rx + 30 * k, ry + 3), (rx - 30 * k, ry + 3))
    b = p.T(60 + 74 * math.cos(math.radians(o["elev"])), -100 - 74 * math.sin(math.radians(o["elev"])))
    return dict(boca=(60 + 74 * math.cos(math.radians(o["elev"])), -100 - 74 * math.sin(math.radians(o["elev"]))), porta=(-124, -60), topo=(0, -130), radar=(rx, ry))

def _m109(p, o, pzh=False):
    c = o["cor"] or (OD if not pzh else (96, 106, 74))
    _esteira(p, -128, 128, 16, 7, o["fase"])
    p.poly(c, (-132, -40), (-130, -82), (80, -82), (136, -56), (132, -40))
    if pzh: p.poly(c, (-130, -82), (-130, -150), (30, -150), (70, -120), (70, -82))
    else: p.poly(c, (-128, -82), (-126, -140), (20, -140), (50, -110), (56, -82))
    gy = -114 if pzh else -106
    b = _cano(p, 50 if pzh else 40, gy, 250 if pzh else 200, 8, o["elev"], _shade(c, 0.85), o["recuo"], freio=True, luva=1)
    _antena(p, -110, -140 if not pzh else -150)
    return dict(boca=b, porta=(-132, -60), topo=(-40, -156))

def _mrap(p, o):
    c = o["cor"] or TANC
    _rodas(p, [-80, 84], 30, o["fase"])
    p.poly(_shade(c, 0.75), (-120, -56), (110, -56), (0, -30))                   # casco em V
    p.poly(c, (-128, -56), (-126, -170), (40, -170), (90, -128), (130, -120), (132, -56))
    p.rect(VIDRO, 44, -158, 80, -132); p.rect(VIDRO, -40, -152, 0, -128); p.rect(VIDRO, -100, -152, -60, -128)
    p.rect(_shade(c, 0.8), -40, -186, 10, -170); p.line(ESC, 3, (0, -180), (40, -184))
    _antena(p, -110, -170)
    return dict(boca=(40, -184), porta=(-128, -100), topo=(0, -190), v=(0, -30))

def _biber(p, o):
    c = o["cor"] or OD
    _esteira(p, -136, 140, 17, 7, o["fase"])
    p.poly(c, (-140, -54), (-136, -88), (96, -88), (150, -64), (146, -54))
    u = o["ponte"]; Lp = o.get("vao", 420)
    k1 = min(1.0, u / 0.6); k2 = max(0.0, (u - 0.6) / 0.4)
    base_y = -100 + 100 * k2
    # duas metades: a de baixo fica, a de cima desliza para a frente e depois tudo baixa
    x0 = -130 + (Lp * 0.5 + 150) * k2
    p.rect((150, 150, 140), x0, base_y - 12, x0 + Lp / 2, base_y)
    xs = x0 + Lp / 2 * k1
    p.rect((170, 170, 160), xs, base_y - 24 + 12 * k1, xs + Lp / 2, base_y - 12 + 12 * k1)
    p.rect(_shade(c, 0.85), 120, -110 + 60 * k2, 150, -54)                       # pá de apoio
    return dict(boca=(150, -100), porta=(-140, -70), topo=(0, -126), ponta=(xs + Lp / 2, base_y))

def _berge(p, o):
    c = o["cor"] or OD
    _esteira(p, -136, 140, 17, 7, o["fase"])
    p.poly(c, (-140, -54), (-136, -104), (60, -104), (150, -64), (146, -54))
    p.rect(_shade(c, 0.85), 140, -80, 168, -10)                                  # lâmina
    g = o["guindaste"]; an = math.radians(20 + 60 * g)
    bx, by = 40, -104; ex, ey = bx + 150 * math.cos(an), by - 150 * math.sin(an)
    p.line((210, 180, 60), 7, (bx, by), (ex, ey))
    hk = 60 + 40 * (1 - g)
    p.line((60, 60, 60), 1.5, (ex, ey), (ex, ey + hk)); p.rect((60, 60, 60), ex - 6, ey + hk, ex + 6, ey + hk + 10)
    return dict(boca=(ex, ey + hk + 10), porta=(-140, -70), topo=(0, -110), gancho=(ex, ey + hk + 10))

MODELOS = {"ft": _ft, "mark1": _mark1, "tiger": _tiger,
           "leopard": lambda p, o: _mbt(p, o, "leopard"), "abrams": lambda p, o: _mbt(p, o, "abrams"), "t90": lambda p, o: _mbt(p, o, "t90"),
           "hetzer": _hetzer, "centauro": _centauro, "cascavel": _cascavel, "m113": _m113, "bmp1": _bmp1, "bradley": _bradley,
           "guarani": _guarani, "stryker": _stryker, "gepard": _gepard, "shilka": _shilka,
           "m109": _m109, "pzh2000": lambda p, o: _m109(p, o, True), "mrap": _mrap, "biber": _biber, "berge": _berge}

def blindado(d, x, y, s=1.0, modelo="leopard", vira=1, a=255, anda=0.0, elev=0.0, recuo=0.0, porta=0.0,
             ponte=0.0, guindaste=0.0, cor=None, ang=0.0, dano=0.0, **kw):
    bob = 1.5 * math.sin(NOW[0] * 14) * min(1.0, abs(anda)) if anda else 0.0
    p = _Pen(d, x, y + bob * s, s, ang, vira, 0, a)
    o = dict(fase=NOW[0] * anda, elev=elev, recuo=recuo, porta=porta, ponte=ponte, guindaste=guindaste, cor=cor, **kw)
    r = MODELOS[modelo](p, o)
    out = {k: p.T(*v) for k, v in r.items()}
    if dano > 0:
        tx, ty = out["topo"]
        for i in range(3):
            smoke(d, tx + (20 * i - 20) * s + 10 * math.sin(NOW[0] + i), ty - (40 + 60 * i) * s - (NOW[0] * 30 % 40), (40 + 20 * i) * s, int(170 * dano), seed=i)
        fireball(d, tx, ty + 10 * s, 45 * s * (0.8 + 0.2 * math.sin(NOW[0] * 20)), int(255 * dano))
    focus(-1, x, y - 70 * s, 340 * s, 170 * s)
    return out

# ---------------- efeitos e cenário ----------------
def tiro_canhao(d, t, t0, boca, ang=0.0, vira=1, s=1.0, chao=None):
    """clarão + fumaça na boca do canhão; chao = y do chão para levantar poeira"""
    if t < t0: return
    e = t - t0; bx, by = boca
    if e < 0.09:
        starburst(d, bx + vira * 20 * s, by, 60 * s, 250, (255, 225, 140), 12); glow(d, bx, by, 90 * s, 230)
    if e < 1.6:
        smoke(d, bx + vira * (30 + 60 * e) * s, by - 20 * e * s, (20 + 60 * e) * s, int(190 * (1 - e / 1.6)), seed=int(t0 * 10) % 40, col=(200, 196, 186))
    if chao is not None and e < 1.2:
        smoke(d, bx - vira * 60 * s, chao - 20 * s, (30 + 80 * e) * s, int(150 * (1 - e / 1.2)), seed=7, col=(170, 150, 120))

def poeira(d, x, y, s=1.0, vira=1, k=1.0):
    """poeira atrás de um veículo andando"""
    for i in range(3):
        u = ((NOW[0] * 1.5 + i / 3) % 1)
        smoke(d, x - vira * (40 + 140 * u) * s, y - (10 + 30 * u) * s, (16 + 40 * u) * s, int(120 * k * (1 - u)), seed=i + 3, col=(176, 156, 120))

def drone_fpv(d, x, y, s=1.0, a=255, ang=0.0):
    p = _Pen(d, x, y, s, ang, 1, 0, a)
    p.rect((40, 42, 46), -14, -5, 14, 5); p.rect((120, 60, 50), 10, -3, 24, 3)
    for dx in (-18, 18):
        p.line((40, 42, 46), 2, (0, 0), (dx, -8))
        w = 14 * abs(math.cos(NOW[0] * 60 + dx))
        p.poly((200, 205, 210), (dx - w, -10), (dx + w, -10), (dx + w, -8), (dx - w, -8))

def mina(d, x, y, s=1.0, a=255):
    d.ellipse(P((x - 26 * s, y - 8 * s), (x + 26 * s, y + 6 * s)), fill=A((70, 76, 60), a))
    d.ellipse(P((x - 8 * s, y - 12 * s), (x + 8 * s, y - 4 * s)), fill=A((50, 52, 46), a))

def explosao_v(d, t, t0, x, y, r=120, v=True):
    """explosão de mina embaixo de um veículo: com v=True a força é jogada para os lados"""
    if t < t0: return
    e = t - t0
    if e < 0.15: starburst(d, x, y, r * 0.8, 250)
    if e < 1.2:
        k = e / 1.2
        if v:
            for sg in (-1, 1):
                d.polygon(P((x, y), (x + sg * r * (0.4 + 1.6 * k), y - r * 0.5 * k - 20), (x + sg * r * (0.2 + 1.2 * k), y + 10)), fill=(255, 190, 90, int(230 * (1 - k))))
        else:
            d.polygon(P((x - 30, y), (x, y - r * (0.5 + 1.5 * k)), (x + 30, y)), fill=(255, 190, 90, int(230 * (1 - k))))
    if e < 3: smoke(d, x, y - 30 - 40 * e, 40 + 60 * min(1, e), int(170 * max(0, 1 - e / 3)), seed=11, col=(120, 110, 96))

def rio(d, x0, x1, y, prof=90, a=255):
    """rio/vala: água do y até o fundo, com ondinhas"""
    d.rectangle(P((x0, y), (x1, y + prof)), fill=A((44, 90, 140), a))
    for i in range(int((x1 - x0) / 40)):
        xx = x0 + i * 40 + 10 * math.sin(NOW[0] * 2 + i); d.line(P((xx, y + 8), (xx + 18, y + 8)), fill=A((180, 210, 240), 160), width=2 * S)

def caminhao(d, x, y, s=1.0, tipo="carga", a=255, anda=0.0, vira=1, cor=OD):
    p = _Pen(d, x, y, s, 0, vira, 0, a)
    _rodas(p, [-60, -20, 70], 18, NOW[0] * anda)
    p.poly(cor, (40, -26), (40, -96), (80, -96), (100, -60), (100, -26)); p.rect(VIDRO, 66, -90, 84, -66)
    if tipo == "tanque": p.poly((150, 150, 140), (-110, -40), (-110, -80), (30, -84), (34, -40))
    elif tipo == "municao":
        p.rect(_shade(cor, 0.85), -110, -90, 34, -30)
        for i in range(4): p.rect((200, 170, 90), -100 + i * 32, -64, -78 + i * 32, -40)
    else: p.rect(_shade(cor, 0.85), -110, -90, 34, -30)
    focus(-1, x, y - 50 * s, 220 * s, 110 * s)

def frente_tiger(d, x, y, s=1.0, larg=1.0, a=255, cor=AMAR):
    """Tiger visto de frente; larg 1 = esteiras de combate, ~0.6 = esteiras de transporte"""
    w = 70 * larg
    for sg in (-1, 1):
        xa, xb = sorted((x + sg * 100 * s, x + sg * (100 + w) * s)); d.rectangle(P((xa, y - 60 * s), (xb, y)), fill=A(ESC, a))
    d.rectangle(P((x - 110 * s, y - 100 * s), (x + 110 * s, y - 40 * s)), fill=A(cor, a))
    d.rectangle(P((x - 70 * s, y - 150 * s), (x + 70 * s, y - 100 * s)), fill=A(cor, a))
    d.ellipse(P((x - 12 * s, y - 136 * s), (x + 12 * s, y - 112 * s)), fill=A(ESC, a))
    focus(-1, x, y - 80 * s, 360 * s, 170 * s)

def vagao(d, x, y, s=1.0, w=300, a=255):
    d.rectangle(P((x - w / 2 * s, y - 34 * s), (x + w / 2 * s, y - 20 * s)), fill=A((70, 60, 50), a))
    for dx in (-0.35, 0.35):
        d.ellipse(P((x + dx * w * s - 16 * s, y - 32 * s), (x + dx * w * s + 16 * s, y)), fill=A(ESC, a))
    d.line(P((x - w * 0.7 * s, y), (x + w * 0.7 * s, y)), fill=A((150, 150, 156), a), width=3 * S)
