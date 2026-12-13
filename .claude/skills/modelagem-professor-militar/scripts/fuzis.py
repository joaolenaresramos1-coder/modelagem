"""Fuzis de perfil (paramétricos) e acessórios para vídeos de armas portáteis.
fuzil(d, x, y, s, modelo, ang=, vira=, ferrolho=, baioneta=) desenha o fuzil CENTRADO em (x, y) na linha do cano;
com s=1 o fuzil tem MODELOS[m]["L"] px de comprimento. Devolve um dict com pontos na tela:
  boca (saída do cano), porta (janela de ejeção), mao (empunhadura), fecho (pederneira/espoleta), luneta.
Ator(..., arma="ak47") usa os mesmos desenhos na mão do soldado (veja anim._fuzil).
Também: cartucho, bala_girando, cano_corte, alvo, pente_garand, bandeirola, colete, cavalo, fumaca_salva, voo_bala.
"""
import math
from kit import *

WOOD = (128, 84, 46); WOOD2 = (98, 62, 34); STEELC = (52, 58, 68); BLK = (30, 32, 36); BLK2 = (46, 50, 56)
TAN = (176, 160, 124); TAN2 = (150, 134, 100); OD = (92, 104, 70); OD2 = (72, 84, 54); BRASSC = (214, 170, 80)

class _Pen:
    def __init__(self, d, x, y, k, ang, vira, ox, a):
        self.d, self.x, self.y, self.k, self.vira, self.ox, self.a = d, x, y, k, vira, ox, a
        self.c, self.s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def T(self, px, py):
        lu, lv = (px - self.ox) * self.k, -py * self.k
        ru, rv = lu * self.c - lv * self.s, lu * self.s + lv * self.c
        return (self.x + self.vira * ru, self.y - rv)
    def poly(self, col, *pts, ink=True):
        dp = P(*[self.T(*p) for p in pts]); self.d.polygon(dp, fill=A(col, self.a))
        if ink: relevo(self.d, dp, col, self.a, min(1.2, max(0.45, self.k)))
    def rect(self, col, x0, y0, x1, y1, ink=True): self.poly(col, (x0, y0), (x1, y0), (x1, y1), (x0, y1), ink=ink)
    def circ(self, col, cx, cy, r, n=14, ink=True):
        self.poly(col, *[(cx + r * math.cos(i * 2 * math.pi / n), cy + r * math.sin(i * 2 * math.pi / n)) for i in range(n)], ink=ink)
    def line(self, col, w, *pts): self.d.line(P(*[self.T(*p) for p in pts]), fill=A(col, self.a), width=max(1, int(w * self.k * S)))

# ---------------- peças reaproveitadas ----------------
def _guarda(p, x0, x1, y0=12, y1=26, col=STEELC):
    p.line(col, 3, (x0, y0), (x0 + 4, y1), (x1 - 4, y1), (x1, y0))
    p.poly(col, ((x0 + x1) / 2 - 2, y0), ((x0 + x1) / 2 + 2, y0), ((x0 + x1) / 2 - 2, y1 - 4))

def _coronha_antiga(p, xf, cor=WOOD):
    """coronha inteiriça de madeira (mosquete/ferrolho), do talão até xf"""
    p.poly(cor, (0, -4), (110, 2), (150, 0), (xf, 0), (xf, 11), (190, 13), (165, 18), (130, 24), (0, 48))
    p.poly(_shade(cor), (0, 30), (0, 48), (40, 41))

def _shade(c, k=0.78): return tuple(int(v * k) for v in c[:3])

def _trilho(p, x0, x1, y, col=BLK2):
    p.rect(col, x0, y - 5, x1, y)
    for xx in range(int(x0) + 3, int(x1) - 2, 9): p.rect(_shade(col, 0.7), xx, y - 7, xx + 5, y - 5)

def _quebra_chama(p, x0, x1, h=5, col=BLK):
    p.rect(col, x0, -h, x1, h - 1)
    for xx in range(int(x0) + 4, int(x1) - 2, 7): p.rect((10, 10, 12), xx, -h + 1, xx + 2, -1)

def _luneta(p, x0, x1, y, r=7, col=BLK):
    p.rect(col, x0 + 14, y - r * 0.7, x1 - 18, y + r * 0.7)
    p.poly(col, (x0, y - r), (x0 + 16, y - r * 0.7), (x0 + 16, y + r * 0.7), (x0, y + r))
    p.poly(col, (x1, y - r * 1.25), (x1 - 20, y - r * 0.7), (x1 - 20, y + r * 0.7), (x1, y + r * 1.25))
    p.rect((120, 170, 220), x1 - 2, y - r * 1.1, x1 + 1, y + r * 1.1)
    p.rect(_shade(col, 1.3), (x0 + x1) / 2 - 6, y - r - 4, (x0 + x1) / 2 + 6, y - r * 0.7)
    for mx in (x0 + 30, x1 - 34): p.rect(col, mx - 4, y + r * 0.6, mx + 4, -6)

def _bipe(p, x, col=BLK, aberto=1.0):
    for dx in (-1, 1):
        p.line(col, 4, (x, 6), (x + dx * 16 * aberto, 70))

# ---------------- modelos ----------------
def _mosquete(p, o):
    _coronha_antiga(p, 560)
    p.rect(STEELC, 150, -7, 600, 1)
    for bx in (330, 460, 555): p.rect((150, 150, 160), bx, -8, bx + 7, 12)
    p.line((90, 90, 96), 2, (200, 16), (560, 16))
    p.rect(STEELC, 172, -2, 222, 9)                       # placa do fecho
    p.poly(STEELC, (176, -3), (168, -20), (176, -24), (184, -6))   # cão com a pedra
    p.rect((150, 150, 140), 166, -24, 176, -19)
    p.rect(STEELC, 202, -18, 206, -3)                     # fuzil (a peça de aço que solta faísca)
    _guarda(p, 190, 224)
    if o.get("baioneta"):
        p.rect((60, 60, 60), 588, 1, 606, 6); p.poly((205, 210, 220), (600, 5), (720, 3), (740, 4), (720, 7), (600, 9))

def _minie(p, o):
    _coronha_antiga(p, 520)
    p.rect(STEELC, 150, -6, 560, 1)
    for bx in (300, 420, 515): p.rect((70, 80, 100), bx, -7, bx + 7, 11)
    p.line((90, 90, 96), 2, (200, 15), (520, 15))
    p.rect(STEELC, 170, -2, 218, 9)
    p.poly(STEELC, (174, -2), (162, -16), (170, -19), (184, -4))  # cão de percussão
    p.rect(STEELC, 196, -10, 200, -6)                    # chaminé (espoleta)
    p.rect(STEELC, 255, -12, 262, -6)                    # alça de mira
    p.rect(STEELC, 552, -10, 556, -6)
    _guarda(p, 188, 220)

def _mauser(p, o):
    f = o.get("ferrolho", 0.0)
    _coronha_antiga(p, 440)
    p.rect(STEELC, 150, -9, 245, 3)
    p.rect(STEELC, 245, -5, 500, 1)
    p.rect(WOOD, 255, -9, 400, -4)                       # guarda-mão de cima
    p.rect((150, 150, 160), 420, -6, 428, 11)
    p.rect(STEELC, 262, -13, 272, -8); p.rect(STEELC, 494, -11, 498, -5)
    if f > 0: p.rect((140, 146, 156), 150 - 64 * f, -7, 160, 0)   # corpo do ferrolho aparecendo atrás
    bx = 228 - 64 * f
    p.line((140, 146, 156), 3, (bx, -3), (bx + 4, 12)); p.circ((120, 126, 136), bx + 5, 14, 4)
    p.rect(STEELC, 178, 11, 222, 18)
    _guarda(p, 175, 210, 13, 27)

def _garand(p, o):
    _coronha_antiga(p, 380, WOOD)
    p.rect(STEELC, 135, -9, 220, 4)
    p.rect(STEELC, 140, -17, 150, -9)                    # alça
    p.rect(STEELC, 215, -5, 440, 1)
    p.rect(WOOD, 222, -10, 330, -4)
    p.rect(STEELC, 330, -9, 380, 3)                      # haste de operação
    p.rect(STEELC, 400, -9, 432, 2); p.rect(STEELC, 428, -14, 432, -9)
    p.rect((150, 150, 160), 340, -9, 346, 12)
    if o.get("pente", 1): p.rect(BRASSC, 160, -12, 196, -9)
    _guarda(p, 168, 200)

def _fal(p, o):
    c = o.get("cor") or BLK
    p.poly(c, (0, -6), (100, -2), (112, 0), (112, 22), (40, 34), (0, 42))
    p.poly(_shade(c), (0, 28), (0, 42), (24, 38))
    p.rect(STEELC, 105, -11, 240, 6)
    p.rect(c, 150, -21, 210, -15); p.rect(c, 158, -15, 164, -11); p.rect(c, 198, -15, 204, -11)   # alça de transporte
    p.poly(c, (128, 6), (146, 6), (140, 46), (124, 44))  # empunhadura
    p.poly(STEELC, (170, 6), (200, 6), (206, 64), (178, 66))   # carregador de 20
    _guarda(p, 146, 170, 6, 22)
    p.rect(c, 240, -9, 345, 8)
    for xx in range(252, 340, 12): p.rect((14, 14, 16), xx, -6, xx + 6, -3)
    p.rect(STEELC, 345, -4, 410, 1)
    p.rect(STEELC, 376, -16, 382, -4)
    _quebra_chama(p, 405, 436)

def _stg44(p, o):
    p.poly(WOOD, (0, -4), (96, -3), (96, 10), (30, 30), (0, 38))
    p.rect(STEELC, 96, -11, 262, 6)
    for xx in range(110, 250, 22): p.rect(_shade(STEELC, 0.8), xx, -6, xx + 12, 2)
    p.poly(WOOD2, (118, 6), (134, 6), (130, 44), (114, 42))
    p.poly(STEELC, (160, 6), (186, 6), (198, 60), (172, 64))   # curvo leve
    _guarda(p, 134, 158, 6, 20)
    p.rect(STEELC, 230, -13, 330, -7)
    p.rect(STEELC, 262, -4, 376, 1)
    p.rect(STEELC, 364, -12, 368, -4)

def _ak47(p, o):
    p.poly(WOOD, (0, -6), (86, -2), (86, 9), (66, 12), (0, 40))
    p.poly(WOOD2, (0, 24), (0, 40), (24, 31))
    p.rect(STEELC, 86, -10, 216, 6)
    p.poly(STEELC, (86, -10), (180, -13), (216, -10))    # tampa
    p.rect((90, 96, 106), 196, -8, 210, -4)              # alavanca de manejo
    p.poly(WOOD2, (110, 6), (124, 6), (116, 42), (102, 40))
    p.poly(STEELC, (150, 6), (178, 6), (192, 34), (190, 58), (176, 72), (160, 66), (172, 50), (170, 30))   # banana
    _guarda(p, 124, 148, 6, 20)
    p.rect(WOOD, 216, -2, 286, 10)
    p.rect(WOOD, 216, -14, 272, -5); p.rect(STEELC, 272, -13, 290, -5)
    p.rect(STEELC, 286, -4, 344, 1)
    p.rect(STEELC, 326, -18, 332, -4)
    p.poly(STEELC, (340, -5), (352, -5), (350, 2), (340, 2))

def _ia2(p, o):
    c = o.get("cor") or BLK
    p.line(c, 5, (0, -2), (80, -4)); p.line(c, 5, (4, -2), (4, 34)); p.line(c, 5, (4, 34), (76, 8))
    p.rect(c, 76, -11, 212, 6)
    _trilho(p, 84, 205, -11)
    p.poly(c, (100, 6), (116, 6), (110, 44), (96, 42))
    p.poly(BLK2, (140, 6), (164, 6), (172, 56), (150, 58))
    _guarda(p, 116, 138, 6, 20, c)
    p.rect(c, 212, -10, 292, 8)
    _trilho(p, 214, 290, -10)
    p.rect(STEELC, 292, -4, 326, 1)
    _quebra_chama(p, 318, 340, 4, c)

def _m4(p, o):
    c = o.get("cor") or BLK
    p.rect(c, 30, -8, 92, 2)
    p.poly(c, (0, -12), (50, -12), (50, 20), (10, 30), (0, 30))
    p.rect(c, 90, -12, 200, 6)
    _trilho(p, 96, 196, -12)
    p.rect(c, 130, -28, 162, -16); p.rect((200, 60, 60), 160, -25, 163, -19); p.rect(c, 140, -17, 152, -12)   # mira holográfica
    p.poly(c, (106, 6), (120, 6), (114, 44), (100, 42))
    p.poly(BLK2, (138, 6), (160, 6), (166, 52), (144, 54))
    _guarda(p, 120, 136, 6, 20, c)
    p.rect(c, 200, -10, 278, 8)
    for xx in range(206, 272, 11): p.rect((14, 14, 16), xx, -7, xx + 5, 5)
    p.poly(c, (278, -4), (282, -20), (288, -20), (290, -4))
    p.rect(STEELC, 278, -3, 318, 1)
    _quebra_chama(p, 316, 330, 4, c)

def _aug(p, o):
    c = o.get("cor") or OD
    p.poly(c, (0, -10), (150, -10), (204, -4), (204, 12), (152, 12), (128, 30), (0, 30))
    p.poly(_shade(c), (0, 12), (0, 30), (60, 30))
    p.poly((150, 170, 160) if c == OD else BLK2, (70, 26), (98, 26), (104, 64), (76, 66))   # carregador atrás do gatilho
    p.poly(c, (136, 12), (152, 12), (148, 48), (132, 46))
    p.line(c, 4, (152, 30), (196, 30), (204, 12))
    if o.get("luneta", True):
        p.rect(c, 96, -14, 196, -10); _luneta(p, 100, 196, -22, 6, BLK2)
    else:
        p.rect(c, 110, -22, 190, -10)
    p.rect(STEELC, 204, -4, 298, 1)
    p.poly(c, (226, 1), (234, 1), (232, 40), (222, 40))
    _quebra_chama(p, 296, 316, 4, BLK)

def _precisao(p, o):
    c = o.get("cor") or OD
    p.poly(c, (0, -6), (120, -4), (150, 0), (300, 0), (300, 10), (150, 14), (128, 34), (110, 36), (96, 18), (40, 30), (0, 46))
    p.rect(_shade(c), 0, -6, 6, 46)
    p.rect(STEELC, 140, -9, 252, 2)
    p.line((140, 146, 156), 3, (236, -2), (240, 12)); p.circ((40, 42, 46), 241, 14, 5)
    _luneta(p, 150, 286, -24, 9)
    p.rect(STEELC, 252, -5, 468, 2)
    p.rect(BLK, 466, -7, 482, 4)
    _guarda(p, 160, 188, 10, 26)
    if o.get("bipe", True): _bipe(p, 292)

def _dragunov(p, o):
    p.line(WOOD, 7, (2, -2), (110, 0)); p.line(WOOD, 7, (4, -2), (4, 36)); p.line(WOOD, 7, (4, 36), (110, 12))
    p.poly(WOOD, (90, 0), (112, 0), (112, 14), (96, 40), (84, 36))
    p.rect(STEELC, 112, -10, 244, 6)
    _luneta(p, 140, 238, -26, 6)
    p.poly(STEELC, (168, 6), (190, 6), (196, 38), (176, 42))
    _guarda(p, 120, 160, 6, 22)
    p.rect(WOOD, 244, -9, 344, 8)
    for xx in range(256, 338, 14): p.rect(WOOD2, xx, -6, xx + 8, 4)
    p.rect(STEELC, 344, -4, 472, 1)
    p.rect(STEELC, 452, -14, 456, -4)
    _quebra_chama(p, 470, 490, 4, STEELC)

def _barrett(p, o):
    p.poly(BLK, (0, -12), (70, -10), (78, 10), (40, 30), (0, 38))
    p.rect(BLK2, 0, -12, 10, 38)
    p.rect(BLK, 72, -16, 332, 10)
    p.rect(BLK2, 72, -20, 332, -16)
    _luneta(p, 110, 270, -36, 12)
    p.poly(BLK, (148, 10), (166, 10), (160, 50), (142, 48))
    p.rect(BLK2, 190, 10, 230, 46)
    _guarda(p, 166, 190, 10, 26, BLK)
    p.rect(STEELC, 332, -6, 540, 3)
    p.rect(BLK, 536, -11, 560, 8); p.rect(BLK, 562, -11, 582, 8)
    p.rect((14, 14, 16), 556, -8, 564, 5)
    if o.get("bipe", True): _bipe(p, 326)

def _xm7(p, o):
    c = o.get("cor") or TAN
    p.poly(c, (0, -12), (60, -10), (76, -8), (76, 10), (20, 32), (0, 32))
    p.rect(c, 74, -12, 206, 6)
    _trilho(p, 80, 200, -12, TAN2)
    p.rect(BLK2, 108, -40, 176, -16); p.rect((120, 170, 220), 174, -36, 178, -20); p.rect((200, 60, 60), 112, -36, 118, -32)  # mira com laser
    p.rect(BLK2, 132, -17, 150, -12)
    p.poly(c, (96, 6), (112, 6), (106, 44), (92, 42))
    p.poly(TAN2, (136, 6), (162, 6), (164, 56), (138, 56))
    _guarda(p, 112, 134, 6, 20, c)
    p.rect(c, 206, -11, 292, 8)
    _trilho(p, 208, 290, -11, TAN2)
    p.rect(BLK2, 290, -9, 362, 7)
    for xx in range(298, 356, 12): p.rect(BLK, xx, -9, xx + 3, 7)

MODELOS = {
    "mosquete": dict(L=600, g=165, port=196, fecho=(196, -14), fn=_mosquete),
    "minie": dict(L=560, g=160, port=198, fecho=(198, -10), fn=_minie),
    "mauser": dict(L=500, g=160, port=210, fn=_mauser),
    "garand": dict(L=440, g=150, port=178, fn=_garand),
    "fal": dict(L=436, g=136, port=200, fn=_fal),
    "stg44": dict(L=376, g=126, port=190, fn=_stg44),
    "ak47": dict(L=352, g=114, port=180, fn=_ak47),
    "ia2": dict(L=340, g=106, port=170, fn=_ia2),
    "m4": dict(L=330, g=112, port=170, fn=_m4),
    "aug": dict(L=316, g=142, port=86, fn=_aug),
    "sa80": dict(L=316, g=142, port=86, fn=lambda p, o: _aug(p, dict(o, cor=o.get("cor") or BLK))),
    "precisao": dict(L=482, g=150, port=220, luneta=(218, -24), fn=_precisao),
    "dragunov": dict(L=490, g=126, port=200, luneta=(189, -26), fn=_dragunov),
    "barrett": dict(L=582, g=156, port=230, luneta=(190, -36), fn=_barrett),
    "xm7": dict(L=362, g=104, port=180, luneta=(142, -28), fn=_xm7),
}

def fuzil(d, x, y, s=1.0, modelo="ak47", ang=0.0, a=255, vira=1, vivo=True, **o):
    m = MODELOS[modelo]; L = m["L"]
    if vivo and s >= 0.7:   # close: o fuzil "respira" (flutua de leve) para a tela nunca congelar
        y += 4 * math.sin(NOW[0] * 1.3 + x * 0.01); ang += 0.8 * math.sin(NOW[0] * 0.9 + x * 0.02)
    p = _Pen(d, x, y, s, ang, vira, L / 2, a)
    m["fn"](p, o)
    focus(-1, x, y, L * s * 1.05, 90 * s)
    pts = dict(boca=p.T(L, -2), porta=p.T(m["port"], -6), mao=p.T(m["g"], 20))
    if "fecho" in m: pts["fecho"] = p.T(*m["fecho"])
    if "luneta" in m: pts["luneta"] = p.T(*m["luneta"])
    return pts

def fuzil_pontos(sx, sy, sg, s, modelo, ang=0.0):
    """só os pontos (sem desenhar) do fuzil com coronha em (sx, sy) e inclinação 'ang' (graus, + = cano para cima)"""
    m = MODELOS[modelo]; k = 0.3 * s; g = m["g"]; L = m["L"]
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    p = _Pen(None, sx + sg * g * k * c, sy - g * k * sn, k, ang, sg, g, 255)
    hg = g + (L - g) * (0.46 if modelo not in ("aug", "sa80") else 0.55)
    return p, dict(boca=p.T(L, -2), porta=p.T(m["port"], -6), punho=p.T(g + 2, 26), guarda=p.T(hg, 6), coronha=p.T(0, 12))

def fuzil_pose(d, sx, sy, sg, s, modelo, ang=0.0, a=255):
    """fuzil apoiado: coronha em (sx, sy), inclinado 'ang' graus (positivo = cano para cima).
    Devolve pontos de tela: boca, porta (janela de ejeção), punho (mão do gatilho), guarda (mão de apoio), coronha."""
    p, pts = fuzil_pontos(sx, sy, sg, s, modelo, ang)
    p.d, p.a = d, a
    MODELOS[modelo]["fn"](p, {})
    return pts

def fuzil_mao(d, hx, hy, sg, s, modelo, a=255):
    """desenho na mão do Ator: empunhadura em (hx, hy); devolve a boca do cano"""
    m = MODELOS[modelo]; k = 0.3 * s
    p = _Pen(d, hx, hy - 6 * s, k, 0, sg, m["g"], a)
    m["fn"](p, {})
    return p.T(m["L"], -2), p.T(m["port"], -6)

# ---------------- munição ----------------
CART = {   # comprimento total (mm), diâmetro do estojo, comprimento do projétil exposto, diâmetro da bala, cor do projétil
    "pistola": (29, 9.9, 9, 9.0, (200, 120, 70)),
    "762x39": (56, 11.3, 18, 7.9, (200, 120, 70)),
    "556": (57, 9.6, 15, 5.7, (200, 120, 70)),
    "762x51": (71, 11.9, 20, 7.8, (200, 120, 70)),
    "68": (71, 11.9, 21, 7.0, (90, 96, 110)),
    "50": (138, 20.4, 40, 13.0, (200, 120, 70)),
}
def cartucho(d, x, y, s=3.0, tipo="762x51", a=255, ang=90.0, rot=None):
    """cartucho em pé (ang=90) com a base em (x, y); s = px por mm"""
    if tipo == "bola":
        d.ellipse(P((x - 9 * s, y - 18 * s), (x + 9 * s, y)), fill=A((120, 124, 132), a)); return
    if tipo == "minie":
        p = _Pen(d, x, y, s, ang, 1, 0, a)
        p.poly((120, 124, 132), (0, -7.3), (14, -7.3), (22, -5), (27, 0), (22, 5), (14, 7.3), (0, 7.3))
        for xx in (4, 8): p.rect((96, 100, 108), xx, -7.3, xx + 1.3, 7.3)
        p.poly((70, 74, 80), (0, -5), (6, -3), (6, 3), (0, 5)); return
    L, dc, bl, db, cb = CART[tipo]
    p = _Pen(d, x, y, s, ang, 1, 0, a)
    cl = L - bl
    p.rect(_shade(BRASSC, 0.85), 0, -dc / 2, 2, dc / 2)
    p.rect(_shade(BRASSC, 0.7), 2, -dc / 2 + 1, 3.2, dc / 2 - 1)
    p.poly(BRASSC, (3.2, -dc / 2), (cl * 0.8, -dc / 2), (cl * 0.88, -db / 2 - 0.4), (cl, -db / 2 - 0.4), (cl, db / 2 + 0.4), (cl * 0.88, db / 2 + 0.4), (cl * 0.8, dc / 2), (3.2, dc / 2))
    p.poly(cb, (cl - 2, -db / 2), (cl + bl * 0.45, -db / 2), (L, 0), (cl + bl * 0.45, db / 2), (cl - 2, db / 2))
    p.rect((255, 255, 255), 4, -dc / 2 + 1, cl * 0.78, -dc / 2 + 2.2)

def bala_girando(d, x, y, s=1.0, giro=True, a=255, tipo="ponta"):
    """bala de perfil (para a direita) com faixas que correm = rotação"""
    p = _Pen(d, x, y, s, 0, 1, 0, a)
    p.poly((200, 120, 70), (-30, -10), (10, -10), (30, -5), (40, 0), (30, 5), (10, 10), (-30, 10))
    if giro:
        ph = (NOW[0] * 9) % 1.0
        for i in range(4):
            xx = -28 + ((i / 4 + ph) % 1.0) * 38
            p.line((240, 180, 120), 2, (xx, -10), (xx + 8, 10))
        for i in range(3):
            r = 18 + i * 6
            d.arc(P((x - 46 * s, y - r * s), (x - 26 * s, y + r * s)), 100 + (NOW[0] * 900 + i * 50) % 360, 160 + (NOW[0] * 900 + i * 50) % 360, fill=A(GOLD, 200 * a / 255), width=2 * S)

def cano_corte(d, t, x0, x1, y, h=40, raiado=True, t0=0.0, dur=1.2, a=255):
    """cano em corte (horizontal). raiado: faixas em espiral e bala girando reto; liso: bola quicando e saindo torta.
    t0 = disparo. Devolve (x, y) do projétil quando sai."""
    d.rectangle(P((x0, y - h - 14), (x1, y - h)), fill=A(STEELC, a)); d.rectangle(P((x0, y + h), (x1, y + h + 14)), fill=A(STEELC, a))
    d.rectangle(P((x0, y - h), (x1, y + h)), fill=A((18, 20, 24), a))
    if raiado:
        for xx in range(int(x0), int(x1) - 20, 36):
            d.line(P((xx, y - h), (xx + 30, y + h)), fill=A((70, 76, 86), a), width=3 * S)
    if t < t0: return None
    u = (t - t0) / dur; bx = x0 + 40 + (x1 - x0 + 200) * u
    if raiado:
        by = y
        if bx < x1 + 600: bala_girando(d, bx, by, h / 12, True, a)
    else:
        by = y + (h - 16) * math.sin(u * 22) * (1 if bx < x1 else 0) + (0 if bx < x1 else (bx - x1) * 0.35)
        if bx < x1 + 700:
            d.ellipse(P((bx - 16, by - 16), (bx + 16, by + 16)), fill=A((120, 124, 132), a))
    return bx, by

def voo_bala(t, t0, dur, p0, p1, queda=0.0, deriva=0.0):
    """posição da bala: queda = quanto ela cai no fim (px), deriva = vento (px, vertical na tela)"""
    u = max(0.0, min(1.0, (t - t0) / dur))
    return p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + queda * u * u + deriva * u * u

# ---------------- cenário e acessórios ----------------
def alvo(d, x, y, r=60, a=255, furos=(), pe=True):
    if pe: d.rectangle(P((x - 4, y + r), (x + 4, y + r + 120)), fill=A(WOOD2, a))
    for k, col in ((1.0, WHITE), (0.8, (30, 30, 34)), (0.6, WHITE), (0.4, (30, 30, 34)), (0.2, RED)):
        d.ellipse(P((x - r * k, y - r * k), (x + r * k, y + r * k)), fill=A(col, a))
    for fx, fy in furos: d.ellipse(P((x + fx - 4, y + fy - 4), (x + fx + 4, y + fy + 4)), fill=A((10, 10, 10), a))
    focus(-1, x, y, 2 * r, 2 * r)

def pente_garand(d, x, y, s=1.0, ang=0.0, a=255, cheio=0):
    p = _Pen(d, x, y, s, ang, 1, 0, a)
    p.rect((160, 164, 170), -18, -4, 18, 4)
    for i in range(cheio): cartucho(d, x - 15 * s + i * 4.4 * s, y - 4 * s, 0.9 * s, "762x51", a)

def bandeirola(d, x, y, t, forca=1.0, a=255, cor=RED):
    d.line(P((x, y), (x, y - 150)), fill=A((200, 200, 205), a), width=3 * S)
    pts = [(x, y - 150)]
    for i in range(1, 7):
        u = i / 6; pts.append((x + 70 * u * (0.3 + 0.7 * forca), y - 150 + 30 * u * (1 - forca) + 6 * math.sin(NOW[0] * 9 + i) * forca))
    pts += [(px, py + 24 * (1 - i / 9)) for i, (px, py) in enumerate(reversed(pts))]
    d.polygon(P(*pts), fill=A(cor, a))

def colete(d, x, y, s=1.0, a=255, cor=OD):
    d.rounded_rectangle(P((x - 50 * s, y - 70 * s), (x + 50 * s, y + 70 * s)), int(12 * s * S), fill=A(cor, a))
    d.rounded_rectangle(P((x - 36 * s, y - 52 * s), (x + 36 * s, y + 44 * s)), int(8 * s * S), fill=A((150, 156, 164), a))
    for i in range(3): d.rectangle(P((x - 40 * s + i * 28 * s, y + 46 * s), (x - 18 * s + i * 28 * s, y + 66 * s)), fill=A(_shade(cor), a))

def cavalo(d, x, y, s=1.0, t=0.0, galope=1.0, a=255, vira=1, cor=(120, 82, 54)):
    """cavalo de perfil; (x, y) = chão sob a barriga; galope 0..1"""
    ph = NOW[0] * 9 * galope; b = -6 * abs(math.sin(ph)) * galope * s
    p = _Pen(d, x, y + b, s, 0, vira, 0, a)
    for i, (hx, sg) in enumerate(((-55, 1), (-40, -1), (45, 1), (60, -1))):
        sw = math.sin(ph + i * 1.3) * 0.55 * galope
        kx, ky = hx + 30 * math.sin(sw), -40 + 30 * math.cos(sw)
        p.line(_shade(cor, 0.8 if sg < 0 else 1), 9, (hx, -70), (kx, ky), (kx + 10 * math.sin(sw * 1.5), 0))
    p.poly(cor, (-75, -110), (70, -112), (85, -80), (60, -62), (-60, -60), (-82, -80))
    p.poly(cor, (55, -108), (95, -160), (118, -160), (140, -130), (132, -120), (100, -128), (80, -90))
    p.poly(_shade(cor, 0.55), (60, -110), (92, -162), (80, -165), (52, -116))
    p.poly(_shade(cor, 0.55), (-75, -105), (-110, -70 + 10 * math.sin(ph)), (-100, -66 + 10 * math.sin(ph)), (-72, -92))
    p.circ((20, 20, 20), 116, -150, 3)
    focus(-1, x, y - 90 * s, 260 * s, 190 * s)

def fumaca_salva(d, t, t0, pts, a0=210):
    """nuvem branca de pólvora negra saindo de vários canos ao mesmo tempo"""
    if t < t0: return
    e = t - t0
    for i, (mx, my) in enumerate(pts):
        if e < 0.08: starburst(d, mx + 8, my, 20, 240, (255, 230, 150), 8)
        k = min(1.0, e / 1.5)
        smoke(d, mx + 30 + 60 * k, my - 10 * k, 18 + 55 * k, int(a0 * max(0.35, 1 - e / 8)), seed=(i * 7) % 40, col=(222, 222, 226))
