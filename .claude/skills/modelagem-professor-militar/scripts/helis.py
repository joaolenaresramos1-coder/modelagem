"""Helicópteros militares de PERFIL, no nível de detalhe novo (contorno de nanquim, volume, pintura gasta).
heli(d, x, y, s, modelo, ...) com (x, y) = centro da fuselagem; nariz para a direita (vira=-1 inverte).
Escala: s=1 deixa um Black Hawk com ~300 px. ang>0 = nariz para cima (em voo para a frente o nariz baixa: ang≈-8).
Rotor girando (desenhado fora da camada de ilustração, com borrão de movimento): rotor=0 parado, 1 girando.
Modelos: apache, sabre (Mi-35/AH-2), blackhawk, seahawk, pavehawk, chinook, mi26, caracal, kiowa, fennec, huey,
         ka52, osprey (nacela=0 helicóptero .. 90 avião), firescout, x2, valor.
Opções: canhao (graus, só apache/sabre), portas 0..1, rampa 0..1 (chinook/mi26), cruz (cruz vermelha), sonda (vara de REVO),
        dobra 0..1 (seahawk: pás e cauda dobradas), num (texto na cauda), cor,
        sem_rotor=True (não desenha pás: pás arrancadas / fora de cena).
Devolve pontos de tela: nariz, cauda, cubo, rotor_cauda, porta, gancho (carga), guincho, canhao (boca), trilho (míssil),
        sonda, rampa, base (esqui/roda)."""
import math
from kit import *
from fuzis import _Pen, _shade

VERDE = (88, 98, 70); CINZA = (118, 126, 134); ESCURO = (52, 56, 60); PRETO = (30, 32, 34); VIDRO = (64, 92, 118)
AREIA = (176, 160, 120); BRANCO = (230, 232, 234); VERM = (196, 40, 40)

# ---------------- peças ----------------
def _vidro(p, *pts):
    p.poly(VIDRO, *pts)
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    p.line((170, 200, 220), 1.4, (min(xs) + 3, min(ys) + 3), (min(xs) + (max(xs) - min(xs)) * 0.45, min(ys) + 3))

def _roda(p, x, y, r=6, perna=14, xp=None):
    p.line(PRETO, 3, (xp if xp is not None else x, y - perna), (x, y))
    p.circ((40, 40, 42), x, y, r, 12); p.circ((120, 120, 120), x, y, r * 0.4, 8, ink=False)

def _esqui(p, x0, x1, y, h=14):
    for xx in (x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75): p.line(PRETO, 3, (xx, y - h), (xx - 4, y))
    p.line(PRETO, 3.5, (x0, y), (x1, y), (x1 + 8, y - 6))

def _rebites(p, x0, x1, y, n):
    for i in range(n): p.circ(_shade(p.cor_base, 0.7), x0 + (x1 - x0) * i / max(1, n - 1), y, 1.1, 6, ink=False)

def _costuras(p, c, xs, y0, y1, estria=None):
    """emendas de painel (linhas finas) e escape com fuligem"""
    for x in xs: p.line(_shade(c, 0.72), 0.9, (x, y0), (x, y1))
    if estria: p.line(_shade(c, 1.18), 1.2, (estria[0], estria[2]), (estria[1], estria[2]))

def _escape(p, x, y):
    p.circ((28, 28, 30), x, y, 4, 10, ink=False)
    p.poly((40, 40, 42, 90) if False else (60, 58, 56), (x - 4, y - 2), (x - 26, y - 6), (x - 26, y + 1), (x - 4, y + 3))

def _antena_h(p, x, y, h=12):
    p.line(PRETO, 1.4, (x, y), (x - 6, y - h))

def _mastro(p, x, y0, y1):
    p.rect(ESCURO, x - 4, y1, x + 4, y0); p.rect(_shade(ESCURO, 1.2), x - 9, y1 - 3, x + 9, y1 + 3)

def _misseis(p, x0, x1, y, n=2):
    for i in range(n):
        yy = y + i * 6
        p.poly((200, 202, 196), (x0, yy), (x1 - 6, yy), (x1, yy + 2.5), (x1 - 6, yy + 5), (x0, yy + 5))

def _casulo(p, x0, x1, y):
    p.poly((86, 92, 76), (x0, y), (x1 - 6, y), (x1, y + 6), (x1 - 6, y + 12), (x0, y + 12))
    for i in range(3): p.circ(PRETO, x1 - 2, y + 3 + i * 3, 1.2, 6, ink=False)

# ---------------- modelos ----------------
def _apache(p, o):
    c = o["cor"] or (78, 86, 66)
    p.poly(c, (-190, -18), (-70, -24), (-70, 8), (-190, -6))                                           # cone de cauda
    p.poly(_shade(c, 0.9), (-178, -16), (-200, -78), (-186, -80), (-166, -18))                         # deriva
    p.poly(_shade(c, 0.85), (-192, -8), (-160, -8), (-160, -2), (-192, -2))                            # estabilizador
    p.poly(c, (-80, -30), (-40, -46), (30, -50), (58, -40), (84, -26), (118, -6), (124, 4), (112, 12), (40, 18), (-60, 14), (-84, 4))
    _vidro(p, (36, -46), (60, -38), (64, -24), (34, -24))                                              # piloto (atrás, mais alto)
    _vidro(p, (70, -26), (92, -18), (112, -6), (72, -8))                                               # atirador (frente)
    p.poly(_shade(c, 0.8), (-40, -46), (-36, -60), (20, -60), (26, -48))                               # motores
    p.circ(PRETO, -30, -52, 5, 10)
    p.rect(_shade(c, 0.85), -10, -4, 34, 4)                                                            # asa toco
    _costuras(p, c, (-50, -20, 10, 30), -40, 12, (-60, 30, -30)); _escape(p, -40, -52); _antena_h(p, -90, -26)
    _misseis(p, -14, 26, 6, 2); _casulo(p, 4, 38, 4) if o.get("foguetes") else None
    p.circ(PRETO, 100, 16, 7, 12)                                                                      # torre do canhão
    an = math.radians(o.get("canhao", -10)); bx, by = 100 + 34 * math.cos(an), 16 - 34 * math.sin(an)
    p.line(PRETO, 3.5, (100, 16), (bx, by))
    _roda(p, 50, 34, 6, 18); _roda(p, -176, 2, 4, 8)
    if o.get("radar"): p.circ((96, 100, 84), 0, -72, 10, 14)
    _mastro(p, 0, -60, -66 if not o.get("radar") else -62)
    return dict(nariz=(124, 0), cauda=(-196, -40), cubo=(0, -64), rotor_cauda=(-196, -54), rc_r=19, pas=4, R=150,
                canhao=(bx, by), trilho=(26, 8), base=(50, 40), porta=(40, 0))

def _sabre(p, o):
    c = o["cor"] or (112, 106, 76)
    p.poly(c, (-200, -22), (-80, -30), (-80, 10), (-200, -6))
    p.poly(_shade(c, 0.9), (-188, -20), (-212, -82), (-198, -84), (-176, -22))
    p.poly(c, (-90, -38), (-50, -54), (40, -54), (70, -44), (96, -28), (126, -8), (130, 6), (110, 16), (-60, 18), (-96, 6))
    _vidro(p, (54, -48), (76, -40), (82, -26), (52, -26)); _vidro(p, (88, -26), (108, -18), (124, -6), (90, -8))
    p.rect(_shade(c, 0.85), -40, -26, 10, -4); _vidro(p, (-34, -22), (-22, -22), (-22, -12), (-34, -12))   # cabine de tropa
    p.poly(_shade(c, 0.8), (-50, -54), (-44, -70), (34, -70), (40, -56)); p.circ(PRETO, -40, -62, 6, 10)
    p.poly(_shade(c, 0.85), (-20, 0), (40, 0), (44, 6), (-16, 8))
    _costuras(p, c, (-70, -46, 20, 44), -46, 14, (-80, 40, -40)); _escape(p, -50, -62)
    _casulo(p, -10, 30, 8)
    p.circ(PRETO, 118, 16, 7, 12)
    an = math.radians(o.get("canhao", -10)); bx, by = 118 + 30 * math.cos(an), 16 - 30 * math.sin(an)
    p.line(PRETO, 4, (118, 16), (bx, by))
    _roda(p, 70, 36, 6, 18); _roda(p, -40, 36, 6, 18)
    _mastro(p, 0, -70, -76)
    return dict(nariz=(130, 0), cauda=(-206, -40), cubo=(0, -74), rotor_cauda=(-208, -58), rc_r=20, pas=5, R=160,
                canhao=(bx, by), trilho=(30, 12), base=(0, 42), porta=(-14, -10))

def _blackhawk(p, o, naval=False, resgate=False):
    c = o["cor"] or (CINZA if naval else ((60, 64, 62) if resgate else (70, 78, 62)))
    dob = o.get("dobra", 0.0)
    cx = -170 + 70 * dob                                                                              # cauda dobrando
    p.poly(c, (cx, -16), (-60, -26), (-60, 10), (cx, -4))
    p.poly(_shade(c, 0.9), (cx + 10, -14), (cx - 14, -74), (cx, -76), (cx + 22, -16))
    p.poly(_shade(c, 0.85), (cx - 4, -12), (cx + 26, -12), (cx + 26, -6), (cx - 4, -6))
    p.poly(c, (-70, -34), (60, -36), (88, -28), (112, -12), (124, 4), (116, 16), (70, 22), (-50, 22), (-74, 10))
    p.poly(_shade(c, 0.8), (-34, -36), (-26, -50), (52, -50), (60, -36))                              # motores
    p.circ(PRETO, -24, -43, 5, 10); _escape(p, -34, -42)
    _costuras(p, c, (-50, -30, 46, 64), -32, 20, (-66, 60, -30)); _antena_h(p, -60, -30)
    _vidro(p, (72, -28), (96, -22), (112, -6), (78, -6))
    _vidro(p, (54, -26), (66, -26), (66, -8), (54, -8))
    k = o.get("portas", 0.0)
    p.rect(_shade(c, 0.75), -16, -26, 38, 14)                                                         # vão da porta
    p.rect(_shade(c, 1.08), -16 - 46 * k, -26, 38 - 46 * k, 14)                                       # porta corrediça
    _vidro(p, (-6 - 46 * k, -22), (18 - 46 * k, -22), (18 - 46 * k, -8), (-6 - 46 * k, -8))
    if o.get("cruz"):
        p.rect(BRANCO, -60, -20, -30, 10); p.rect(VERM, -50, -18, -40, 8); p.rect(VERM, -58, -10, -32, 0)
    if naval:
        p.poly((70, 74, 80), (20, 22), (60, 22), (54, 30), (26, 30))                                  # radar de baixo
        p.poly((200, 120, 40), (-40, 24), (10, 24), (14, 28), (10, 32), (-40, 32))                     # torpedo
    if resgate or o.get("sonda"):
        p.line(PRETO, 3, (110, -12), (196, -40)); p.circ(PRETO, 198, -41, 3, 8)                        # vara de reabastecimento
    if resgate: p.rect((150, 150, 150), 40, -44, 48, -36); p.line(PRETO, 2, (48, -40), (60, -40))     # guincho
    _roda(p, 64, 36, 6, 16); _roda(p, cx + 18, 6 if not naval else 4, 4, 10)
    if naval: _roda(p, -30, 36, 6, 14)
    num = o.get("num")
    if num: label_pen(p, num, -110, -12)
    _mastro(p, 12, -50, -56)
    return dict(nariz=(124, 0), cauda=(cx - 10, -40), cubo=(12, -58), rotor_cauda=(cx - 12, -56), rc_r=20, pas=4, R=150,
                porta=(10, -6), gancho=(10, 24), guincho=(60, -40), sonda=(198, -41), base=(64, 42), trilho=(-10, 26),
                dobra=dob)

def _chinook(p, o):
    c = o["cor"] or (78, 86, 66)
    p.poly(c, (-170, -40), (130, -40), (156, -30), (176, -10), (178, 10), (160, 26), (-150, 26), (-176, 10))
    p.poly(_shade(c, 0.85), (-176, -40), (-170, -96), (-110, -96), (-96, -40))                         # pilone traseiro
    p.poly(_shade(c, 0.85), (110, -40), (126, -66), (160, -66), (162, -40))                            # pilone dianteiro
    _vidro(p, (140, -32), (162, -24), (172, -8), (144, -8))
    for i in range(7): _vidro(p, (-110 + i * 30, -26), (-96 + i * 30, -26), (-96 + i * 30, -14), (-110 + i * 30, -14))
    p.rect(_shade(c, 0.8), -150, 14, 150, 30)                                                          # carenagem lateral
    _costuras(p, c, (-140, -60, 30, 100), -38, 12, (-160, 130, -36)); _escape(p, -112, -70)
    p.rect(_shade(c, 0.75), -30, -28, 0, 10)                                                           # porta
    k = o.get("rampa", 0.0); an = math.radians(-70 * k)
    rx, ry = -176 + 0, 26
    p.poly(_shade(c, 0.95), (rx, ry - 34 * (1 - k)), (rx, ry), (rx - 50 * math.cos(an) * k, ry - 50 * math.sin(an) * k + 0))
    _roda(p, 110, 44, 7, 14); _roda(p, 70, 44, 7, 14); _roda(p, -120, 44, 7, 14)
    _mastro(p, -140, -96, -102); _mastro(p, 142, -66, -72)
    return dict(nariz=(178, 0), cauda=(-176, -10), cubo=(-140, -104), cubo2=(142, -74), pas=3, R=150,
                porta=(-14, -10), gancho=(0, 30), rampa=(rx - 50 * k, ry + 10 * k), base=(0, 52))

def _mi26(p, o):
    c = o["cor"] or (120, 118, 96)
    p.poly(c, (-250, -22), (-120, -40), (-120, 26), (-250, -6))
    p.poly(_shade(c, 0.9), (-236, -20), (-262, -96), (-246, -98), (-222, -22))
    p.poly(c, (-140, -52), (110, -56), (150, -44), (178, -20), (186, 4), (170, 30), (-120, 36), (-150, 20))
    p.poly(_shade(c, 0.8), (-60, -56), (-50, -80), (70, -80), (80, -56)); p.circ(PRETO, -50, -68, 7, 10)
    _vidro(p, (140, -38), (166, -26), (178, -6), (146, -8)); _vidro(p, (118, -40), (136, -40), (136, -24), (118, -24))
    for i in range(6): _vidro(p, (-100 + i * 30, -30), (-88 + i * 30, -30), (-88 + i * 30, -18), (-100 + i * 30, -18))
    _costuras(p, c, (-120, -20, 60, 110), -48, 30, (-130, 110, -46)); _escape(p, -60, -66)
    _roda(p, 120, 52, 9, 16); _roda(p, -40, 52, 9, 16); _roda(p, -80, 52, 9, 16)
    _mastro(p, 0, -80, -88)
    return dict(nariz=(186, 0), cauda=(-256, -50), cubo=(0, -90), rotor_cauda=(-258, -70), rc_r=28, pas=8, R=200,
                porta=(-60, 0), gancho=(0, 40), base=(0, 62))

def _caracal(p, o):
    c = o["cor"] or (74, 80, 70)
    p.poly(c, (-180, -18), (-70, -26), (-70, 12), (-180, -4))
    p.poly(_shade(c, 0.9), (-168, -16), (-192, -74), (-178, -76), (-156, -18))
    p.poly(c, (-80, -36), (64, -40), (96, -30), (122, -12), (130, 6), (114, 22), (-60, 24), (-86, 10))
    p.poly(_shade(c, 0.8), (-40, -40), (-30, -56), (60, -56), (68, -40)); p.circ(PRETO, -30, -48, 6, 10)
    _vidro(p, (78, -30), (102, -22), (120, -6), (82, -6))
    for i in range(3): _vidro(p, (-50 + i * 30, -26), (-38 + i * 30, -26), (-38 + i * 30, -14), (-50 + i * 30, -14))
    p.poly(_shade(c, 0.85), (-10, 10), (50, 10), (54, 26), (-6, 26))                                   # sponson
    _costuras(p, c, (-60, 40, 70), -34, 22, (-76, 60, -32)); _escape(p, -40, -48); _antena_h(p, -70, -32)
    if o.get("sonda"): p.line(PRETO, 3, (118, -12), (200, -34))
    _roda(p, 30, 38, 7, 12); _roda(p, 96, 38, 6, 14)
    _mastro(p, 10, -56, -62)
    return dict(nariz=(130, 0), cauda=(-186, -40), cubo=(10, -64), rotor_cauda=(-190, -58), rc_r=20, pas=5, R=160,
                porta=(-20, -6), gancho=(10, 26), guincho=(60, -44), base=(30, 46), sonda=(200, -34))

def _kiowa(p, o, fennec=False):
    c = o["cor"] or ((84, 92, 70) if not fennec else (92, 98, 78))
    p.poly(c, (-170, -22), (-40, -26), (-40, -6), (-170, -14))
    p.poly(_shade(c, 0.9), (-160, -20), (-178, -62), (-166, -64), (-150, -20))
    p.poly(_shade(c, 0.85), (-150, -14), (-126, -14), (-126, -9), (-150, -9))
    p.poly(c, (-50, -30), (10, -40), (50, -34), (76, -14), (80, 2), (60, 14), (-30, 14), (-56, 0))
    _vidro(p, (12, -36), (48, -30), (72, -10), (24, -10)); _vidro(p, (-16, -30), (8, -32), (8, -12), (-16, -12))
    p.poly(_shade(c, 0.8), (-36, -32), (-30, -44), (6, -44), (10, -36))
    if fennec: _casulo(p, -6, 30, 12)
    _esqui(p, -40, 60, 30)
    _mastro(p, -10, -44, -50)
    if not fennec:
        p.line(ESCURO, 4, (-10, -56), (-10, -80)); p.circ((70, 74, 66), -10, -86, 10, 14); _vidro(p, (-6, -92), (4, -92), (4, -82), (-6, -82))
    return dict(nariz=(80, 0), cauda=(-176, -40), cubo=(-10, -52), rotor_cauda=(-178, -50), rc_r=14, pas=4 if not fennec else 3, R=110,
                bola=(-10, -86), base=(10, 30), porta=(0, -10), trilho=(28, 18))

def _huey(p, o):
    c = o["cor"] or (90, 96, 70)
    p.poly(c, (-180, -18), (-50, -24), (-50, 2), (-180, -8))
    p.poly(_shade(c, 0.9), (-170, -16), (-190, -66), (-176, -68), (-158, -16))
    p.poly(_shade(c, 0.85), (-120, -12), (-100, -12), (-100, -6), (-120, -6))
    p.poly(c, (-60, -34), (40, -38), (74, -30), (96, -10), (98, 6), (80, 16), (-50, 16), (-66, 4))
    _vidro(p, (44, -34), (72, -26), (92, -8), (52, -8)); _vidro(p, (60, 2), (84, 2), (90, 12), (62, 12))
    k = o.get("portas", 1.0)
    p.rect(_shade(c, 0.7), -30, -28, 30, 12)
    p.rect(_shade(c, 1.06), -30 - 50 * k, -28, 30 - 50 * k, 12)
    if o.get("cruz", True):
        p.rect(BRANCO, -24 - 50 * k, -20, 6 - 50 * k, 6); p.rect(VERM, -14 - 50 * k, -18, -4 - 50 * k, 4); p.rect(VERM, -22 - 50 * k, -12, 4 - 50 * k, -2)
    p.poly(_shade(c, 0.8), (-34, -36), (-28, -48), (24, -48), (30, -38)); p.circ(PRETO, -28, -42, 5, 10)
    _costuras(p, c, (-50, 36), -32, 14, (-60, 40, -30)); _escape(p, -36, -42); _antena_h(p, -66, -26)
    _esqui(p, -50, 70, 34)
    _mastro(p, 0, -48, -54)
    return dict(nariz=(98, 0), cauda=(-186, -40), cubo=(0, -56), rotor_cauda=(-188, -52), rc_r=16, pas=2, R=140,
                porta=(0, -8), base=(10, 34), guincho=(30, -36))

def _ka52(p, o):
    c = o["cor"] or (70, 74, 78)
    p.poly(c, (-170, -20), (-60, -28), (-60, 8), (-170, -6))
    for dx in (0, 10): p.poly(_shade(c, 0.9 - dx * 0.01), (-170 + dx, -18), (-184 + dx, -64), (-170 + dx, -66), (-156 + dx, -18))
    p.poly(_shade(c, 0.85), (-176, -8), (-150, -8), (-150, -2), (-176, -2))
    p.poly(c, (-70, -36), (40, -46), (70, -38), (100, -20), (120, 0), (104, 14), (-50, 16), (-76, 4))
    _vidro(p, (40, -42), (68, -34), (96, -16), (46, -16))
    p.poly(_shade(c, 0.8), (-40, -46), (-34, -60), (20, -60), (26, -46)); p.circ(PRETO, -34, -52, 5, 10)
    p.rect(_shade(c, 0.85), -20, -2, 30, 6); _misseis(p, -20, 24, 8, 2)
    p.line(PRETO, 4, (20, 14), (60, 14))
    _roda(p, 70, 32, 6, 16); _roda(p, -40, 32, 6, 16)
    p.rect(ESCURO, -4, -94, 4, -60); p.rect(_shade(ESCURO, 1.2), -8, -70, 8, -64); p.rect(_shade(ESCURO, 1.2), -8, -98, 8, -92)
    return dict(nariz=(120, 0), cauda=(-180, -40), cubo=(0, -68), cubo2=(0, -96), pas=3, R=140, coaxial=True,
                trilho=(24, 10), base=(0, 38), canhao=(60, 14))

def _osprey(p, o, valor=False):
    c = o["cor"] or ((96, 100, 104) if not valor else (90, 96, 80))
    p.poly(c, (-170, -20), (110, -26), (146, -16), (166, 0), (150, 14), (-110, 18), (-180, -6))
    if valor:
        p.poly(_shade(c, 0.9), (-170, -20), (-196, -66), (-182, -66), (-150, -22))
    else:
        p.poly(_shade(c, 0.9), (-176, -18), (-196, -76), (-184, -78), (-160, -20))
        p.poly(_shade(c, 0.85), (-196, -50), (-170, -50), (-170, -44), (-196, -44))
    _vidro(p, (118, -24), (144, -16), (160, -2), (122, -4))
    _vidro(p, (-20, -18), (-8, -18), (-8, -6), (-20, -6))
    p.rect(_shade(c, 0.85), -40, -34, 40, -26)                                                       # asa (vista de lado)
    nac = math.radians(o.get("nacela", 0.0))                                                          # 0 = para cima (helicóptero)
    nx, ny = 0, -30
    tip = (nx + 60 * math.sin(nac), ny - 60 * math.cos(nac))
    w = 12; px_, py_ = math.cos(nac) * w, math.sin(nac) * w
    p.poly(_shade(c, 0.9), (nx - px_, ny - py_), (tip[0] - px_, tip[1] - py_), (tip[0] + px_, tip[1] + py_), (nx + px_, ny + py_))
    if not valor:
        k = o.get("rampa", 0.0); p.poly(_shade(c, 0.9), (-180, -6), (-180, -6 + 20 * (1 - k)), (-180 - 40 * k, 14))
    _roda(p, 100, 32, 6, 18); _roda(p, -40, 34, 7, 16)
    return dict(nariz=(166, 0), cauda=(-190, -40), cubo=tip, pas=3, R=95, nacela=o.get("nacela", 0.0), base=(0, 40),
                porta=(-60, 0), rampa=(-200, 14))

def _firescout(p, o):
    c = o["cor"] or (128, 134, 140)
    p.poly(c, (-140, -16), (-30, -22), (-30, 0), (-140, -8))
    p.poly(_shade(c, 0.9), (-132, -14), (-148, -56), (-136, -58), (-120, -14))
    p.poly(c, (-40, -28), (30, -34), (64, -20), (74, 0), (60, 14), (-30, 14), (-50, 0))
    p.poly(_shade(c, 0.85), (20, -30), (56, -20), (64, -6), (24, -6))                                 # sem janela: sensores
    p.circ((50, 54, 60), 58, 20, 8, 12); p.circ((30, 40, 60), 62, 22, 3, 8, ink=False)
    p.poly(_shade(c, 0.8), (-30, -30), (-24, -40), (10, -40), (14, -32))
    _esqui(p, -30, 50, 32)
    _mastro(p, -6, -40, -46)
    return dict(nariz=(74, 0), cauda=(-146, -36), cubo=(-6, -48), rotor_cauda=(-148, -44), rc_r=12, pas=4, R=100,
                sensor=(58, 20), base=(10, 32))

def _x2(p, o):
    c = o["cor"] or (220, 222, 226)
    p.poly(c, (-150, -14), (-40, -22), (-40, 6), (-150, -2))
    p.poly(_shade(c, 0.9), (-140, -12), (-156, -50), (-144, -52), (-128, -12))
    p.poly(c, (-50, -28), (30, -36), (70, -24), (90, 0), (70, 12), (-30, 14), (-56, 2))
    _vidro(p, (30, -32), (66, -20), (80, -4), (36, -4))
    p.rect(ESCURO, -4, -80, 4, -36); p.rect(_shade(ESCURO, 1.2), -8, -60, 8, -54); p.rect(_shade(ESCURO, 1.2), -8, -84, 8, -78)
    p.line(PRETO, 3, (-150, -8), (-162, -8))
    _roda(p, 40, 30, 5, 14)
    return dict(nariz=(90, 0), cauda=(-150, -30), cubo=(0, -57), cubo2=(0, -81), pas=4, R=110, coaxial=True,
                helice=(-164, -8), base=(0, 36))

def label_pen(p, txt, x, y):
    tx, ty = p.T(x, y)
    f = font("mon8", max(6, int(9 * p.k * S)))
    p.d.text((tx * S, ty * S), txt, font=f, fill=(230, 232, 236, p.a), anchor="mm")

MODELOS = {"apache": _apache, "sabre": _sabre, "blackhawk": _blackhawk, "seahawk": lambda p, o: _blackhawk(p, o, naval=True),
           "pavehawk": lambda p, o: _blackhawk(p, o, resgate=True), "chinook": _chinook, "mi26": _mi26, "caracal": _caracal,
           "kiowa": _kiowa, "fennec": lambda p, o: _kiowa(p, o, True), "huey": _huey, "ka52": _ka52, "osprey": _osprey,
           "firescout": _firescout, "x2": _x2, "valor": lambda p, o: _osprey(p, o, True)}
TAM = {"apache": 220, "sabre": 230, "blackhawk": 210, "seahawk": 210, "pavehawk": 230, "chinook": 200, "mi26": 280,
       "caracal": 220, "kiowa": 190, "fennec": 190, "huey": 200, "ka52": 200, "osprey": 210, "firescout": 160, "x2": 180, "valor": 210}

# ---------------- rotores (fora da camada de ilustração) ----------------
def _rotor_principal(d, hub, R, pas, fase, ang, vira, s, a, gira, cor=(36, 38, 40)):
    hx, hy = hub; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ux, uy = vira * ca, -sa                                                                           # direção do eixo longitudinal
    if gira > 0.05:                                                                                    # disco borrado
        n = 18
        pts = [(hx + ux * R * s * math.cos(2 * math.pi * i / n) + uy * 0 , hy + uy * R * s * math.cos(2 * math.pi * i / n) - 4 * s * math.sin(2 * math.pi * i / n)) for i in range(n)]
        d.polygon(P(*pts), fill=(40, 44, 48, int(70 * gira * a / 255)))
    for k in range(pas):
        th = fase + k * 2 * math.pi / pas
        L = R * s * math.cos(th); z = 4 * s * math.sin(th)
        ex, ey = hx + ux * L, hy + uy * L - z
        al = int(a * (0.55 + 0.45 * (1 - gira * 0.6)))
        d.line(P((hx, hy), (ex, ey)), fill=A(cor, al), width=max(1, int(4.2 * s * S)))
        d.line(P((ex - ux * 10 * s, ey - uy * 10 * s), (ex, ey)), fill=A((220, 200, 80), int(al * 0.8)), width=max(1, int(4.2 * s * S)))
    d.ellipse(P((hx - 5 * s, hy - 4 * s), (hx + 5 * s, hy + 4 * s)), fill=A((60, 62, 64), a))

def _rotor_cauda(d, c, r, fase, s, a, gira):
    cx, cy = c
    if gira > 0.05: d.ellipse(P((cx - r * s, cy - r * s), (cx + r * s, cy + r * s)), fill=(40, 44, 48, int(90 * gira * a / 255)))
    for k in range(2):
        th = fase * 1.7 + k * math.pi
        d.line(P((cx - r * s * math.cos(th), cy - r * s * math.sin(th)), (cx + r * s * math.cos(th), cy + r * s * math.sin(th))), fill=A((36, 38, 40), a), width=max(1, int(3 * s * S)))
    d.ellipse(P((cx - 3 * s, cy - 3 * s), (cx + 3 * s, cy + 3 * s)), fill=A((60, 62, 64), a))

def _rotor_prop(d, hub, R, nac, ang, vira, fase, s, a, gira):
    """rotor do convertiplano: disco perpendicular à nacela"""
    hx, hy = hub; th = math.radians(nac + ang * (-1))                                               # nacela 0 = disco horizontal
    ux, uy = vira * math.cos(math.radians(nac)) , math.sin(math.radians(nac))
    ux, uy = vira * math.cos(math.radians(nac - ang)), math.sin(math.radians(nac - ang))
    if gira > 0.05:
        n = 18
        pts = [(hx + ux * R * s * math.cos(2 * math.pi * i / n) - 0, hy + uy * R * s * math.cos(2 * math.pi * i / n) - 4 * s * math.sin(2 * math.pi * i / n)) for i in range(n)]
        d.polygon(P(*pts), fill=(40, 44, 48, int(50 * gira * a / 255)))
    for k in range(3):
        t = fase + k * 2 * math.pi / 3; L = R * s * math.cos(t)
        d.line(P((hx, hy), (hx + ux * L, hy + uy * L)), fill=A((36, 38, 40), a), width=max(1, int(3 * s * S)))

def _pas_dobradas(d, hub, R, dob, ang, vira, s, a):
    """pás do rotor girando para trás até ficarem paralelas à cauda (dob 0..1)"""
    hx, hy = hub; ux, uy = vira * math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    for k in range(4):
        th = math.radians(k * 90 + (180 + (k - 1.5) * 5 - k * 90) * min(1.0, dob))
        L = R * s * math.cos(th); z = 4 * s * math.sin(th)
        d.line(P((hx, hy), (hx + ux * L, hy + uy * L - z)), fill=A((36, 38, 40), a), width=max(1, int(4.2 * s * S)))
    d.ellipse(P((hx - 5 * s, hy - 4 * s), (hx + 5 * s, hy + 4 * s)), fill=A((60, 62, 64), a))

def heli(d, x, y, s=1.0, modelo="blackhawk", vira=1, a=255, ang=0.0, rotor=1.0, cor=None, dano=0.0, **kw):
    """helicóptero detalhado; (x,y) = centro da fuselagem. Devolve pontos de tela (ver docstring do módulo)."""
    T = NOW[0]
    o = dict(cor=cor, **kw)
    Lh = TAM[modelo] + 40
    box = (x - Lh * s, y - 170 * s, x + Lh * s, y + 90 * s)
    info = {}
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy, s, ang, vira, 0, a); p.cor_base = cor or CINZA
        r = MODELOS[modelo](p, o)
        out = {}
        for k, v in r.items():
            if isinstance(v, tuple) and len(v) == 2 and all(isinstance(q, (int, float)) for q in v):
                tx, ty = p.T(*v); out[k] = (tx + ox, ty + oy)
            else: out[k] = v
        return out
    out = ilustrar(d, box, desenha, luz=0.18, sujeira=0.14 if a > 200 else 0, lama=(70, 66, 56))
    gira = max(0.0, min(1.0, rotor)); fase = T * 2 * math.pi * 3.1 * gira + x * 0.01
    dob = out.get("dobra", 0.0) or 0.0
    if kw.get("sem_rotor"):
        pass
    elif dob > 0.02:
        _pas_dobradas(d, out["cubo"], out["R"], dob, ang, vira, s, a)
        if "rotor_cauda" in out: _rotor_cauda(d, out["rotor_cauda"], out["rc_r"], 0.4, s, a, 0)
    elif modelo in ("osprey", "valor"):
        _rotor_prop(d, out["cubo"], out["R"], out["nacela"], ang, vira, fase, s, a, gira)
    else:
        _rotor_principal(d, out["cubo"], out["R"], out["pas"], fase, ang, vira, s, a, gira)
        if "cubo2" in out: _rotor_principal(d, out["cubo2"], out["R"], out["pas"], -fase + 0.5, ang, vira, s, a, gira)
        if "rotor_cauda" in out: _rotor_cauda(d, out["rotor_cauda"], out["rc_r"], fase, s, a, gira)
    if "helice" in out and not kw.get("sem_rotor"): _rotor_cauda(d, out["helice"], 18, fase, s, a, gira)
    if dano > 0:
        tx, ty = out["cubo"]
        for i in range(4): smoke(d, tx - vira * (30 * i) * s - (T * 30 % 30), ty - (10 + 40 * i) * s, (26 + 14 * i) * s, int(170 * dano), seed=i, col=(56, 56, 60))
        fireball(d, tx - vira * 30 * s, ty + 26 * s, 24 * s * (0.85 + 0.15 * math.sin(T * 17)), int(255 * dano))
    focus(-1, x, y - 20 * s, Lh * 2 * s, 200 * s)
    return out

# ---------------- efeitos ----------------
def downwash(d, x, y, s=1.0, k=1.0, agua=False):
    """vento do rotor no chão (poeira) ou na água (anéis de espuma); (x, y) = ponto no chão/água embaixo"""
    T = NOW[0]
    if k <= 0: return
    for i in range(5):
        u = (T * 1.3 + i / 5) % 1; r = (40 + 160 * u) * s
        if agua:
            d.ellipse(P((x - r, y - r * 0.12), (x + r, y + r * 0.12)), outline=(235, 242, 248, int(170 * k * (1 - u))), width=max(1, int(2 * S)))
        else:
            for sg in (-1, 1): smoke(d, x + sg * r, y - 8 * s - 10 * u * s, (12 + 24 * u) * s, int(120 * k * (1 - u)), seed=i + (sg > 0) * 7, col=(170, 150, 116))

def cabo(d, p0, comp, s=1.0, a=255, balanco=0.0):
    """cabo pendurado (guincho, carga, sonar): devolve a ponta"""
    x0, y0 = p0; x1 = x0 + balanco * math.sin(NOW[0] * 1.3) * 10 * s; y1 = y0 + comp
    d.line(P((x0, y0), (x1, y1)), fill=A((30, 30, 30), a), width=max(1, int(2 * S)))
    return (x1, y1)

def tanque_voador(d, x, y, s=1.0, a=255, mangueira=0.0, vira=1):
    """avião-tanque (KC-390 genérico) com mangueira de reabastecimento; devolve a cesta"""
    from fuzis import _Pen
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy, s, 0, vira, 0, a)
        p.poly((150, 156, 160), (-220, -10), (160, -14), (200, -4), (206, 6), (180, 14), (-200, 12), (-240, 0))
        p.poly((136, 142, 146), (-230, -6), (-260, -70), (-240, -72), (-200, -8))
        p.poly((126, 132, 136), (-60, -16), (40, -16), (20, -30), (-40, -30))
        p.poly((110, 116, 120), (-20, -22), (30, -22), (34, -12), (-16, -12))
        _vidro(p, (170, -10), (196, -4), (200, 2), (172, 2))
        return {"saida": (p.T(-10, -12)[0] + ox, p.T(-10, -12)[1] + oy)}
    r = ilustrar(d, (x - 280 * s, y - 100 * s, x + 230 * s, y + 40 * s), desenha, luz=0.18, sujeira=0.1)
    sx, sy = r["saida"]; L = 200 * s * mangueira
    cx, cy = sx - vira * L * 0.95, sy + L * 0.3
    if mangueira > 0:
        d.line(P((sx, sy), ((sx + cx) / 2, (sy + cy) / 2 + 14 * s), (cx, cy)), fill=A((30, 30, 30), a), width=max(1, int(2.5 * S)))
        d.polygon(P((cx, cy - 8 * s), (cx - vira * 14 * s, cy - 12 * s), (cx - vira * 14 * s, cy + 12 * s), (cx, cy + 8 * s)), fill=A((200, 200, 200), a))
    return (cx - vira * 7 * s, cy)

def soldado_corda(d, x, y, s=0.5, farda=(80, 92, 70), a=255):
    """soldado pendurado numa corda/guincho, pernas soltas"""
    T = NOW[0]
    L = lambda v: v * s
    d.line(P((x, y - L(40)), (x, y + L(70))), fill=A(farda, a), width=max(1, int(L(20) * S)))
    d.ellipse(P((x - L(16), y - L(74)), (x + L(16), y - L(42))), fill=A(SKIN, a))
    d.chord(P((x - L(20), y - L(82)), (x + L(20), y - L(50))), 180, 360, fill=A(OLIVE2, a))
    sw = 6 * math.sin(T * 2)
    d.line(P((x - L(4), y + L(66)), (x - L(10) + sw, y + L(130))), fill=A(farda, a), width=max(1, int(L(12) * S)))
    d.line(P((x + L(4), y + L(66)), (x + L(12) - sw, y + L(126))), fill=A(farda, a), width=max(1, int(L(12) * S)))
    d.line(P((x - L(8), y - L(30)), (x, y - L(90))), fill=A(farda, a), width=max(1, int(L(9) * S)))
