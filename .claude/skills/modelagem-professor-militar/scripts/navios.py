"""Navios de guerra de PERFIL, no nível de detalhe novo (contorno de nanquim, volume, pintura gasta).
navio_g(d, x, y, s, modelo, ...) com (x, y) = linha d'água no meio do navio, proa para a direita (vira=-1 inverte).
Escala de desenho, não real: s=1 deixa os navios entre ~200 px (caça-minas) e ~600 px (porta-aviões).
Coordenadas locais: px ao longo do casco (+ = proa), py negativo = para cima, 0 = linha d'água.
Modelos: encouracado (Minas Geraes, 1910), yamato, porta_avioes, cruzador, destroier, fragata, corveta, patrulha,
submarino, sub_nuclear, anfibio (Atlântico), doca (Bahia, com doca alagável), caca_minas, reabastecimento.
Devolve pontos de tela: proa, popa, topo, chamine, convés e, conforme o modelo, bocas (lista), vls, heli, cat0, cat1,
cabo, doca, sonar, snorkel, mangueira, guindaste."""
import math
from kit import *
from fuzis import _Pen, _shade
from blindados import _cano, _antena

CINZA = (122, 132, 142); CINZA2 = (98, 106, 116); CONVES = (86, 92, 98); ANTI = (128, 46, 40)
PRETO = (34, 36, 40); BRANCO = (226, 230, 234); VIDRO_N = (40, 60, 80); MADEIRA = (150, 112, 70)

# ---------------- peças ----------------
def _casco(p, c, L, fb, cal, proa=10, popa=0.0, bico=0.9, faixa=True):
    """casco com proa lançada; fb = borda livre acima d'água, cal = calado"""
    h = L / 2
    p.poly(ANTI, (-h * 0.97, 0), (h * 0.95, 0), (h * 0.86, cal * 0.6), (h * 0.7, cal), (-h * 0.9, cal), (-h * 0.98, cal * 0.4))
    p.poly(c, (-h, -fb + popa), (h * bico, -fb - proa * 0.6), (h, -fb - proa), (h * 0.95, 0), (-h * 0.97, 0))
    if faixa: p.line(PRETO, 2.2, (-h * 0.97, -1), (h * 0.95, -1))
    p.line(_shade(c, 1.25), 1.4, (-h + 2, -fb + popa + 2), (h * bico, -fb - proa * 0.6 + 2), (h - 3, -fb - proa + 2))
    return -fb

def _vigias(p, x0, x1, y, n, r=1.6):
    for i in range(n): p.circ(PRETO, x0 + (x1 - x0) * i / max(1, n - 1), y, r, 8, ink=False)

def _janelas(p, x0, x1, y, n, h=4):
    w = (x1 - x0) / (n * 1.5)
    for i in range(n):
        xx = x0 + i * w * 1.5; p.rect(VIDRO_N, xx, y - h, xx + w, y, ink=False)
        p.line((120, 150, 180), 0.8, (xx + 1, y - h + 1), (xx + w * 0.6, y - h + 1))

def _bloco(p, c, x0, x1, y0, y1, chanfro=0.0):
    p.poly(c, (x0, y1), (x0 + chanfro, y0), (x1 - chanfro, y0), (x1, y1))

def _spy(p, x, y, r=11):
    p.poly((70, 80, 92), *[(x + r * math.cos(i * math.pi / 4 + math.pi / 8), y + r * math.sin(i * math.pi / 4 + math.pi / 8)) for i in range(8)])
    p.poly((90, 100, 112), *[(x + r * 0.7 * math.cos(i * math.pi / 4 + math.pi / 8), y + r * 0.7 * math.sin(i * math.pi / 4 + math.pi / 8)) for i in range(8)], ink=False)

def _radar_giro(p, x, y, w=22, giro=2.2, cor=PRETO):
    k = abs(math.cos(NOW[0] * giro + x * 0.1))
    p.rect(cor, x - w / 2 * max(0.12, k), y - 3, x + w / 2 * max(0.12, k), y + 1)

def _mastro(p, c, x, y0, h, vergas=2, radar=True, inclina=0):
    p.poly(c, (x - 4, y0), (x - 1 + inclina, y0 - h), (x + 1 + inclina, y0 - h), (x + 4, y0))
    for i in range(vergas):
        yy = y0 - h * (0.55 + 0.2 * i); xx = x + inclina * (0.55 + 0.2 * i)
        p.line(_shade(c, 0.6), 1.4, (xx - 14 + 3 * i, yy), (xx + 14 - 3 * i, yy))
    if radar: _radar_giro(p, x + inclina, y0 - h - 3, 24)
    _antena(p, x + inclina, y0 - h, 22)

def _chamine(p, c, x, y, w=18, h=24, inclina=4):
    p.poly(c, (x - w / 2, y), (x - w / 2 + inclina, y - h), (x + w / 2 + inclina, y - h), (x + w / 2, y))
    p.rect(PRETO, x - w / 2 + inclina, y - h - 3, x + w / 2 + inclina, y - h)
    return (x + inclina, y - h - 3)

def _canhao_naval(p, c, x, y, elev=0.0, comp=34, cal=3.0, w=20, h=10, recuo=0.0, n=1, vira_torre=1):
    """torre de canhão naval moderna/antiga; vira_torre=-1 aponta para trás; devolve a boca"""
    s = vira_torre
    p.poly(c, (x - s * w / 2, y), (x - s * w / 2, y - h * 0.8), (x - s * w / 4, y - h), (x + s * w / 3, y - h), (x + s * w / 2, y - h * 0.3), (x + s * w / 2, y))
    p.line(_shade(c, 0.6), 1, (x - s * w / 3, y - h * 0.4), (x + s * w / 3, y - h * 0.4))
    boca = None
    for k in range(n):
        dy = -h * 0.55 - k * 2.5
        if s > 0: boca = _cano(p, x + w / 3, y + dy, comp, cal, elev, _shade(c, 0.8), recuo)
        else:
            e = 180 - elev; cc, ss = math.cos(math.radians(e)), math.sin(math.radians(e))
            p.line(_shade(c, 0.8), cal, (x - w / 3, y + dy), (x - w / 3 + comp * cc, y + dy - comp * ss)); boca = (x - w / 3 + comp * cc, y + dy - comp * ss)
    return boca

def _vls(p, x0, x1, y, n=6, aberto=-1):
    w = (x1 - x0) / n
    p.rect((88, 94, 100), x0 - 1, y - 2, x1 + 1, y)
    for i in range(n):
        xx = x0 + i * w; p.line(PRETO, 0.8, (xx, y - 2), (xx, y))
        if i == aberto: p.poly((70, 74, 80), (xx, y - 2), (xx + w * 0.2, y - 9), (xx + w * 0.5, y - 9), (xx + w * 0.3, y - 2))
    return ((x0 + x1) / 2, y - 3)

def _ciws(p, x, y):
    p.rect((150, 156, 162), x - 4, y - 6, x + 4, y); p.circ(BRANCO, x, y - 11, 6, 14)
    p.rect(BRANCO, x - 6, y - 11, x + 6, y - 6, ink=False); p.line(PRETO, 1.8, (x + 4, y - 7), (x + 14, y - 7))

def _bote(p, x, y, n=2):
    for i in range(n): p.circ(BRANCO, x + i * 7, y - 3, 3, 10)

def _numero(p, txt, x, y, tam=11, cor=BRANCO):
    tx, ty = p.T(x, y)
    if p.c < 0.98: return
    f = font("osw", max(6, int(tam * p.k * S)))
    p.d.text((tx * S, ty * S), txt, font=f, fill=A(cor, p.a), anchor="mm")

def _ancora(p, x, y):
    p.line(PRETO, 1.2, (x, y), (x, y + 6)); p.line(PRETO, 1.2, (x - 3, y + 6), (x, y + 8), (x + 3, y + 6))

def _corrimao(p, x0, x1, y, n=10):
    p.line(_shade(CINZA, 0.55), 0.8, (x0, y - 4), (x1, y - 4))
    for i in range(n + 1): xx = x0 + (x1 - x0) * i / n; p.line(_shade(CINZA, 0.55), 0.6, (xx, y), (xx, y - 4))

def _aviao_conves(p, x, y, vira_av=1, c=(150, 158, 166)):
    s = vira_av
    p.poly(c, (x - s * 18, y), (x - s * 18, y - 3), (x + s * 14, y - 4), (x + s * 20, y - 2), (x + s * 14, y))
    p.poly(_shade(c, 0.85), (x - s * 16, y - 3), (x - s * 20, y - 11), (x - s * 14, y - 11), (x - s * 8, y - 3))
    p.poly(_shade(c, 0.75), (x - s * 2, y - 2), (x + s * 6, y - 2), (x - s * 4, y + 1), (x - s * 10, y + 1), ink=False)
    p.circ(VIDRO_N, x + s * 9, y - 4.5, 2.4, 8, ink=False)

def _heli_conves(p, x, y, c=(110, 120, 98), rot=0.0):
    p.poly(c, (x - 10, y - 3), (x - 6, y - 10), (x + 8, y - 10), (x + 12, y - 4), (x + 10, y - 1), (x - 8, y - 1))
    p.line(c, 2, (x - 10, y - 6), (x - 26, y - 8)); p.rect(c, x - 28, y - 13, x - 25, y - 6)
    w = 26 * abs(math.cos(rot)) + 4; p.line(PRETO, 1.2, (x - w, y - 12), (x + w, y - 12))

# ---------------- modelos ----------------
def _encouracado(p, o):
    c = o["cor"] or (128, 134, 132); L = 520; e = o["elev"]
    dk = _casco(p, c, L, 30, 26, proa=6)
    _vigias(p, -230, 220, -16, 32)
    p.rect(_shade(c, 0.95), -120, dk - 22, 110, dk); _janelas(p, -110, 100, dk - 10, 12, 3)
    bocas = []
    for x, yy, sv in ((200, dk, 1), (150, dk - 12, 1), (-150, dk - 12, -1), (-200, dk, -1)):
        if yy < dk: p.rect(_shade(c, 0.9), x - 16, yy, x + 16, dk)
        bocas.append(_canhao_naval(p, c, x, yy, e, 54, 3.2, 34, 16, o["recuo"], 2, sv))
    for x in (-60, 40):
        p.rect(_shade(c, 0.9), x - 16, dk - 34, x + 16, dk - 22)
        bocas.append(_canhao_naval(p, c, x, dk - 34, e, 50, 3.0, 30, 14, o["recuo"], 2, 1 if x > 0 else -1))
    ch = [_chamine(p, c, x, dk - 22, 20, 34, 3) for x in (-20, 20)]
    for x, h in ((90, 120), (-110, 104)):                                               # mastros-gaiola
        for k in range(7):
            yy = dk - 22 - h * k / 7; w_ = 10 * (1 - k / 9)
            p.line(_shade(c, 0.55), 1, (x - w_, yy), (x + w_ * 0.8, yy - h / 7)); p.line(_shade(c, 0.55), 1, (x + w_, yy), (x - w_ * 0.8, yy - h / 7))
        p.rect(_shade(c, 0.8), x - 8, dk - 22 - h - 8, x + 8, dk - 22 - h)
    _ancora(p, 236, -22)
    return dict(proa=(260, -36), popa=(-260, -30), topo=(90, dk - 150), chamine=ch[1], conves=(0, dk), bocas=bocas)

def _yamato(p, o):
    c = o["cor"] or (118, 124, 128); L = 560; e = o["elev"]
    dk = _casco(p, c, L, 30, 30, proa=14)
    _vigias(p, -240, 230, -14, 30)
    bocas = []
    for x, yy, sv in ((180, dk, 1), (120, dk - 14, 1), (-170, dk, -1)):
        if yy < dk: p.rect(_shade(c, 0.9), x - 20, yy, x + 20, dk)
        bocas.append(_canhao_naval(p, c, x, yy, e, 70, 4.0, 46, 18, o["recuo"], 3, sv))
    p.poly(_shade(c, 0.96), (-90, dk), (-70, dk - 40), (60, dk - 40), (80, dk))
    for k, (w_, hh) in enumerate(((26, 40), (20, 30), (14, 26), (10, 20))):           # torre-pagode
        y0 = dk - 40 - sum(v for _, v in ((26, 40), (20, 30), (14, 26), (10, 20))[:k])
        p.rect(_shade(c, 1.0 - 0.04 * k), 30 - w_, y0 - hh, 30 + w_, y0); _janelas(p, 30 - w_ + 3, 30 + w_ - 3, y0 - hh + 8, 4, 3)
    ch = _chamine(p, c, -20, dk - 40, 26, 40, 12)
    for x in range(-60, 60, 14): p.line(PRETO, 1.2, (x, dk - 46), (x + 8, dk - 46))
    _ancora(p, 250, -24)
    return dict(proa=(280, -44), popa=(-280, -30), topo=(30, dk - 160), chamine=ch, conves=(0, dk), bocas=bocas)

def _porta_avioes(p, o):
    c = o["cor"] or (116, 124, 134); L = 600
    p.poly(ANTI, (-290, 0), (285, 0), (270, 22), (-280, 22))
    p.poly(c, (-300, -56), (300, -62), (290, 0), (-290, 0))
    p.poly(_shade(c, 0.88), (-310, -62), (318, -68), (300, -56), (-300, -56))         # balanço do convés
    p.poly(CONVES, (-310, -66), (320, -72), (318, -68), (-310, -62))
    p.line(PRETO, 2.2, (-290, -1), (290, -1))
    for i in range(6): p.rect(_shade(c, 0.7), -240 + i * 90, -40, -220 + i * 90, -26)            # aberturas do hangar
    _vigias(p, -270, 270, -14, 40, 1.2)
    p.rect(_shade(c, 0.92), 40, -110, 120, -66); p.rect(_shade(c, 0.95), 52, -150, 108, -110)     # ilha
    _janelas(p, 54, 106, -138, 6, 4); _janelas(p, 44, 116, -96, 8, 3)
    _mastro(p, c, 80, -150, 46, 2); _spy(p, 100, -128, 8)
    _numero(p, "77", 90, -84, 14)
    for x in (-200, -120, 160, 230): _aviao_conves(p, x, -70)
    k = o.get("cat", -1.0)
    return dict(proa=(320, -72), popa=(-310, -66), topo=(80, -200), chamine=(80, -150), conves=(0, -70),
                cat0=(180, -72), cat1=(315, -72), cabo=(-230, -68), heli=(-150, -70))

def _cruzador(p, o):
    c = o["cor"] or CINZA; L = 440; e = o["elev"]
    dk = _casco(p, c, L, 26, 20, proa=12)
    _bloco(p, _shade(c, 0.96), 40, 140, dk - 46, dk, 6); _bloco(p, _shade(c, 0.96), -120, -20, dk - 40, dk, 6)
    _spy(p, 110, dk - 30); _spy(p, -40, dk - 26)
    _janelas(p, 100, 136, dk - 40, 4, 3)
    ch = [_chamine(p, c, x, dk - 40, 16, 18, 2) for x in (0, 30)]
    _mastro(p, c, 70, dk - 46, 60, 2); _mastro(p, c, -80, dk - 40, 44, 1, False)
    b1 = _canhao_naval(p, c, 180, dk, e, 30, 2.4, 20, 9, o["recuo"]); b2 = _canhao_naval(p, c, -170, dk, e, 30, 2.4, 20, 9, o["recuo"], 1, -1)
    v1 = _vls(p, 146, 168, dk, 6, o.get("vls", -1)); _vls(p, -150, -126, dk, 6)
    _ciws(p, 34, dk - 46); _ciws(p, -128, dk - 40); _bote(p, -10, dk); _numero(p, "47", 200, -12, 12)
    return dict(proa=(220, dk - 12), popa=(-220, dk), topo=(70, dk - 120), chamine=ch[0], conves=(0, dk), bocas=[b1, b2], vls=v1, heli=(-200, dk))

def _destroier(p, o):
    c = o["cor"] or CINZA; L = 420; e = o["elev"]
    dk = _casco(p, c, L, 24, 20, proa=14, popa=6)
    _bloco(p, _shade(c, 0.96), -40, 120, dk - 40, dk, 8)
    _bloco(p, _shade(c, 0.94), 60, 116, dk - 60, dk - 40, 6)
    _spy(p, 96, dk - 34, 12); _janelas(p, 70, 112, dk - 50, 5, 3)
    ch = [_chamine(p, c, x, dk - 40, 18, 16, 2) for x in (-10, 30)]
    _mastro(p, c, 70, dk - 60, 58, 2, inclina=-8)
    b = _canhao_naval(p, c, 176, dk, e, 30, 2.4, 20, 9, o["recuo"])
    v = _vls(p, 132, 160, dk, 8, o.get("vls", -1)); _vls(p, -100, -60, dk, 8)
    _ciws(p, 50, dk - 60); _ciws(p, -50, dk - 30)
    _bloco(p, _shade(c, 0.94), -60, -40, dk - 26, dk); p.line(_shade(c, 0.55), 1, (-200, dk - 3), (-110, dk - 3))
    _bote(p, 0, dk); _numero(p, "51", 190, -10, 12); _ancora(p, 196, -18)
    return dict(proa=(210, dk - 14), popa=(-210, dk + 6), topo=(62, dk - 120), chamine=ch[1], conves=(0, dk), bocas=[b], vls=v, heli=(-160, dk + 4))

def _fragata(p, o):
    c = o["cor"] or (128, 136, 144); L = 360; e = o["elev"]
    dk = _casco(p, c, L, 22, 17, proa=12, popa=4)
    p.poly(_shade(c, 0.97), (-90, dk), (-80, dk - 36), (60, dk - 38), (92, dk - 24), (100, dk))        # superestrutura furtiva
    p.poly(_shade(c, 0.95), (30, dk - 38), (38, dk - 56), (80, dk - 56), (90, dk - 38))
    _janelas(p, 44, 84, dk - 46, 5, 3)
    p.poly(_shade(c, 0.92), (40, dk - 56), (50, dk - 100), (64, dk - 100), (74, dk - 56))                # mastro integrado
    p.rect((80, 90, 102), 50, dk - 92, 64, dk - 74, ink=True); _radar_giro(p, 57, dk - 104, 22)
    ch = _chamine(p, c, -20, dk - 36, 22, 12, 2)
    b = _canhao_naval(p, c, 140, dk, e, 26, 2.0, 16, 8, o["recuo"])
    v = _vls(p, 108, 124, dk, 4, o.get("vls", -1))
    p.rect(_shade(c, 0.85), -86, dk - 30, -60, dk - 2); p.line(_shade(c, 0.6), 0.8, (-86, dk - 16), (-60, dk - 16))  # hangar
    _numero(p, o.get("num", "F200"), 150, -12, 11); _bote(p, -40, dk); _ancora(p, 166, -16)
    return dict(proa=(180, dk - 12), popa=(-180, dk + 4), topo=(57, dk - 110), chamine=ch, conves=(0, dk), bocas=[b], vls=v,
                heli=(-130, dk + 2), sonar=(-180, 8))

def _corveta(p, o):
    c = o["cor"] or (126, 134, 142); L = 300; e = o["elev"]
    dk = _casco(p, c, L, 20, 15, proa=10, popa=3)
    _bloco(p, _shade(c, 0.96), -60, 70, dk - 30, dk, 6); _bloco(p, _shade(c, 0.95), 20, 64, dk - 44, dk - 30, 4)
    _janelas(p, 26, 60, dk - 36, 4, 3)
    _mastro(p, c, 30, dk - 44, 52, 2); ch = _chamine(p, c, -20, dk - 30, 18, 14, 3)
    b = _canhao_naval(p, c, 110, dk, e, 26, 2.2, 18, 8, o["recuo"])
    p.rect(_shade(c, 0.8), 74, dk - 10, 90, dk - 2)                                                          # lançador de mísseis
    _numero(p, o.get("num", "V34"), 122, -10, 10); _bote(p, -50, dk); _ancora(p, 136, -14)
    return dict(proa=(150, dk - 10), popa=(-150, dk + 3), topo=(30, dk - 100), chamine=ch, conves=(0, dk), bocas=[b], heli=(-110, dk + 2))

def _patrulha(p, o):
    c = o["cor"] or (130, 138, 146); L = 220; e = o["elev"]
    dk = _casco(p, c, L, 18, 11, proa=8, popa=2)
    _bloco(p, _shade(c, 0.97), -40, 46, dk - 26, dk, 5); _bloco(p, _shade(c, 0.95), 6, 42, dk - 38, dk - 26, 3)
    _janelas(p, 10, 40, dk - 31, 4, 3); _mastro(p, c, 20, dk - 38, 40, 1)
    b = _canhao_naval(p, c, 76, dk, e, 18, 1.6, 12, 6, o["recuo"])
    p.rect((210, 70, 60), -110, dk + 4, -70, dk + 7, ink=False)                                              # faixa
    _numero(p, o.get("num", "P70"), 80, -9, 9); _bote(p, -30, dk); _bote(p, -80, dk, 1)
    return dict(proa=(110, dk - 8), popa=(-110, dk + 2), topo=(20, dk - 80), chamine=(-10, dk - 26), conves=(0, dk), bocas=[b])

def _submarino(p, o, nuclear=False):
    c = o["cor"] or ((40, 42, 46) if nuclear else (44, 48, 52)); L = 480 if nuclear else 380; h = L / 2; r = 22 if nuclear else 18
    pts = [(h, 0)]
    for i in range(1, 9): a = i * math.pi / 16; pts.append((h - r * 1.6 + r * 1.6 * math.cos(a), -r * math.sin(a) * 1.0))
    pts += [(-h * 0.7, -r), (-h, -3), (-h, 3), (-h * 0.7, r)]
    for i in range(8, 0, -1): a = i * math.pi / 16; pts.append((h - r * 1.6 + r * 1.6 * math.cos(a), r * math.sin(a)))
    p.poly(c, *pts)
    p.line(_shade(c, 1.6), 1.2, (-h * 0.7, -r + 2), (h - r * 1.6, -r + 2))
    sx = h * (0.35 if not nuclear else 0.25)
    p.poly(c, (sx - 26, -r + 1), (sx - 20, -r - 34), (sx + 18, -r - 34), (sx + 26, -r + 1))                 # vela
    p.poly(_shade(c, 1.3), (sx + 8, -r - 22), (sx + 28, -r - 22), (sx + 28, -r - 19), (sx + 8, -r - 19))    # leme da vela
    pk, sn = o.get("peri", 0.0), o.get("snorkel", 0.0)
    p.rect((60, 64, 70), sx - 8, -r - 34 - 30 * pk, sx - 5, -r - 34); p.rect((60, 64, 70), sx + 4, -r - 34 - 26 * sn, sx + 9, -r - 34)
    p.poly(_shade(c, 1.2), (-h + 4, -3), (-h - 14, -22), (-h - 6, -22), (-h + 14, -3))                       # lemes de popa
    p.poly(_shade(c, 1.2), (-h + 4, 3), (-h - 14, 22), (-h - 6, 22), (-h + 14, 3))
    hel = NOW[0] * o.get("anda", 0) * 6
    for k in range(3): a = hel + k * 2.09; p.line((90, 84, 60), 3, (-h - 2, 0), (-h - 2 + 3 * math.cos(a), 12 * math.sin(a)))
    if nuclear:
        mk = o.get("tubos", 0.0)
        for i in range(6): p.rect(_shade(c, 1.35), -30 + i * 18, -r - 2 - 6 * mk, -20 + i * 18, -r, ink=False)
    for i in range(4): p.circ(_shade(c, 1.4), h - 30 - i * 8, 4, 2.2, 8, ink=False)                       # tubos de torpedo
    _numero(p, o.get("num", "S40" if not nuclear else "SN10"), sx, -r - 14, 9, (220, 222, 226))
    return dict(proa=(h, 0), popa=(-h, 0), topo=(sx, -r - 34), chamine=(sx + 6, -r - 34 - 26 * sn), conves=(0, -r),
                snorkel=(sx + 6, -r - 34 - 26 * sn), periscopio=(sx - 6, -r - 34 - 30 * pk), torpedo=(h - 10, 4), vls=(0, -r - 2))

def _anfibio(p, o):
    c = o["cor"] or (118, 126, 136); L = 520
    p.poly(ANTI, (-250, 0), (250, 0), (236, 20), (-246, 20))
    p.poly(c, (-260, -52), (240, -56), (262, -60), (250, 0), (-250, 0))
    p.poly(CONVES, (-262, -58), (266, -64), (262, -60), (-260, -54))
    p.line(PRETO, 2.2, (-250, -1), (250, -1))
    for i in range(5): p.rect(_shade(c, 0.75), -200 + i * 80, -34, -176 + i * 80, -22)
    _vigias(p, -230, 230, -12, 34, 1.2)
    p.rect(_shade(c, 0.94), 40, -100, 110, -60); p.rect(_shade(c, 0.96), 54, -130, 100, -100)
    _janelas(p, 56, 98, -116, 5, 4); _janelas(p, 46, 106, -84, 7, 3); _mastro(p, c, 76, -130, 40, 2); _spy(p, 96, -114, 7)
    _numero(p, o.get("num", "A140"), 150, -26, 13)
    rot = NOW[0] * 18
    for x in (-180, -100, 170): _heli_conves(p, x, -62, rot=rot + x)
    return dict(proa=(262, -62), popa=(-262, -56), topo=(76, -176), chamine=(70, -130), conves=(0, -62), heli=(-140, -62))

def _doca(p, o):
    c = o["cor"] or (120, 128, 136); L = 460; dk = -44
    k = o.get("doca", 0.0)
    p.poly(ANTI, (-220, 0), (226, 0), (210, 18), (-216, 18))
    p.poly(c, (-230, dk), (200, dk), (230, dk - 10), (226, 0), (-222, 0))
    p.line(PRETO, 2.2, (-222, -1), (226, -1)); _vigias(p, -200, 200, -14, 28, 1.2)
    p.rect(_shade(c, 0.95), -40, dk - 40, 140, dk); p.rect(_shade(c, 0.96), 70, dk - 70, 130, dk - 40)
    _janelas(p, 74, 126, dk - 54, 6, 4); _janelas(p, -30, 130, dk - 22, 14, 3); _mastro(p, c, 100, dk - 70, 46, 2)
    _chamine(p, c, 20, dk - 40, 22, 20, 3); _numero(p, o.get("num", "G40"), 170, -20, 12)
    an = math.radians(80 * k)                                                                             # comporta de popa
    p.poly(_shade(c, 0.8), (-222, 0), (-222 - 40 * math.sin(an), -40 * math.cos(an) + 0), (-226 - 40 * math.sin(an), -40 * math.cos(an) + 4 * math.sin(an)), (-226, 2))
    if k > 0.05: p.rect((18, 24, 30), -220, dk + 6, -214, 0)
    return dict(proa=(230, dk - 10), popa=(-230, dk), topo=(100, dk - 130), chamine=(23, dk - 63), conves=(0, dk),
                doca=(-226 - 40 * math.sin(an), 0), heli=(-120, dk))

def _caca_minas(p, o):
    madeira = o.get("madeira", 0.0)
    c = o["cor"] or CINZA
    cm = tuple(int(c[i] * (1 - madeira) + MADEIRA[i] * madeira) for i in range(3))
    dk = _casco(p, cm, 200, 16, 10, proa=8, popa=2)
    if madeira > 0.05:
        for i in range(4): p.line(_shade(MADEIRA, 0.7), 0.9, (-96, -3 - i * 4), (92, -3 - i * 4 - 2))
        for x in range(-90, 90, 26): p.line(_shade(MADEIRA, 0.65), 0.7, (x, -2), (x, -16))
    _bloco(p, _shade(c, 0.96), -20, 50, dk - 24, dk, 4); _bloco(p, _shade(c, 0.95), 14, 46, dk - 36, dk - 24, 3)
    _janelas(p, 18, 44, dk - 29, 3, 3); _mastro(p, c, 30, dk - 36, 40, 1)
    b = _canhao_naval(p, c, 72, dk, o["elev"], 14, 1.4, 10, 5, 0)
    g = o.get("guindaste", 0.0); an = math.radians(40 + 50 * g)
    p.line((210, 180, 60), 3, (-60, dk), (-60 - 50 * math.cos(an) * -1 * 0.3 - 40 * math.cos(an), dk - 50 * math.sin(an)))
    gx, gy = -60 - 40 * math.cos(an) - 15 * math.cos(an), dk - 50 * math.sin(an)
    p.rect((240, 190, 40), -96, dk - 8, -80, dk)                                                            # robô submarino
    _numero(p, o.get("num", "M15"), 70, -8, 8)
    return dict(proa=(100, dk - 8), popa=(-100, dk + 2), topo=(30, dk - 80), chamine=(0, dk - 24), conves=(0, dk), bocas=[b],
                guindaste=(gx, gy), sonar=(60, 10))

def _reabastecimento(p, o):
    c = o["cor"] or (126, 132, 138); L = 460
    dk = _casco(p, c, L, 22, 22, proa=8)
    p.rect(_shade(c, 0.96), -220, dk - 50, -140, dk); p.rect(_shade(c, 0.97), -210, dk - 74, -150, dk - 50)
    _janelas(p, -206, -154, dk - 60, 6, 4); _janelas(p, -214, -146, dk - 36, 8, 3); _mastro(p, c, -180, dk - 74, 40, 2)
    ch = _chamine(p, c, -200, dk - 50, 18, 26, 3)
    for x in (-60, 40, 130):                                                                              # pórticos com mangueiras
        p.rect(_shade(c, 0.85), x - 4, dk - 60, x + 4, dk); p.rect(_shade(c, 0.85), x - 18, dk - 62, x + 18, dk - 56)
        p.line(PRETO, 1.4, (x + 16, dk - 58), (x + 26, dk - 30))
    for x in range(-130, 200, 22): p.line(_shade(c, 0.6), 1.2, (x, dk - 4), (x + 14, dk - 4))            # tubulação no convés
    _numero(p, o.get("num", "G23"), 190, -14, 12); _ancora(p, 210, -18)
    return dict(proa=(230, dk - 8), popa=(-230, dk), topo=(-180, dk - 120), chamine=ch, conves=(0, dk),
                mangueira=(40, dk - 58), heli=(170, dk))

MODELOS = {"encouracado": _encouracado, "yamato": _yamato, "porta_avioes": _porta_avioes, "cruzador": _cruzador,
           "destroier": _destroier, "fragata": _fragata, "corveta": _corveta, "patrulha": _patrulha,
           "submarino": _submarino, "sub_nuclear": lambda p, o: _submarino(p, o, True), "anfibio": _anfibio,
           "doca": _doca, "caca_minas": _caca_minas, "reabastecimento": _reabastecimento}
COMPRIMENTO = {"encouracado": 520, "yamato": 560, "porta_avioes": 640, "cruzador": 440, "destroier": 420, "fragata": 360,
               "corveta": 300, "patrulha": 220, "submarino": 420, "sub_nuclear": 520, "anfibio": 540, "doca": 480,
               "caca_minas": 200, "reabastecimento": 460}

def navio_g(d, x, y, s=1.0, modelo="fragata", vira=1, a=255, anda=0.0, elev=0.0, recuo=0.0, cor=None, ang=0.0,
            dano=0.0, balanco=True, **kw):
    """navio de guerra detalhado; (x,y) = linha d'água no meio; anda>0 balança e faz espuma na proa"""
    T = NOW[0]
    sub = modelo in ("submarino", "sub_nuclear")
    if balanco and not sub: ang = ang + 0.8 * math.sin(T * 0.9 + x * 0.01)
    yb = y + (1.5 * math.sin(T * 1.3 + x * 0.02) * s if balanco else 0)
    o = dict(elev=elev, recuo=recuo, cor=cor, anda=anda, **kw)
    Lh = COMPRIMENTO[modelo] / 2 + 40
    box = (x - Lh * s, y - 240 * s, x + Lh * s, y + 60 * s)
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, yb - oy, s, ang, vira, 0, a)
        r = MODELOS[modelo](p, o)
        out = {}
        for k, v in r.items():
            if k == "bocas": out[k] = [(p.T(*b)[0] + ox, p.T(*b)[1] + oy) if b else None for b in v]
            else: out[k] = (p.T(*v)[0] + ox, p.T(*v)[1] + oy)
        return out
    out = ilustrar(d, box, desenha, faixa=(y - 120 * s, y + 20 * s), luz=0.16, sujeira=0.18 if a > 200 else 0, lama=(70, 64, 58))
    if anda and not sub:
        esteira_navio(d, out["proa"], out["popa"], y, s, vira, min(1.0, abs(anda)))
    if dano > 0:
        tx, ty = out["topo"]
        for i in range(4):
            smoke(d, tx - vira * (30 * i) * s - (T * 25 % 30), ty - (20 + 50 * i) * s, (40 + 18 * i) * s, int(180 * dano), seed=i, col=(60, 60, 64))
        fireball(d, tx, ty + 60 * s, 40 * s * (0.85 + 0.15 * math.sin(T * 17)), int(255 * dano))
    focus(-1, x, y - 60 * s, Lh * 2 * s, 200 * s)
    return out

# ---------------- mar e efeitos ----------------
def esteira_navio(d, proa, popa, y, s=1.0, vira=1, k=1.0):
    """onda de proa e espuma da esteira"""
    T = NOW[0]; px = proa[0]
    for i in range(3):
        u = ((T * 1.4 + i / 3) % 1)
        d.arc(P((px - vira * (10 + 40 * u) * s - 20 * s, y - 8 * s), (px - vira * (10 + 40 * u) * s + 20 * s, y + 6 * s)), 180, 360, fill=(235, 242, 248, int(200 * k * (1 - u))), width=max(1, int(2 * S * s)))
    for i in range(6):
        u = ((T * 0.8 + i / 6) % 1); xx = popa[0] - vira * (20 + 260 * u) * s
        d.ellipse(P((xx - (14 + 40 * u) * s, y - 3 * s), (xx + (14 + 40 * u) * s, y + 4 * s)), fill=(235, 242, 248, int(150 * k * (1 - u))))

def mar(d, x0, x1, y, a=215, ondas=True, cor=(30, 70, 104)):
    """água por cima da parte submersa (desenhe DEPOIS do navio); y = superfície"""
    d.rectangle(P((x0, y), (x1, 720)), fill=A(cor, a))
    if ondas:
        T = NOW[0]
        for i in range(int((x1 - x0) / 34) + 1):
            xx = x0 + i * 34 + 8 * math.sin(T * 1.6 + i)
            d.arc(P((xx, y - 4), (xx + 24, y + 6)), 200, 340, fill=(190, 214, 232, 170), width=2 * S)

def fundo_submerso(d, a=255):
    """cena embaixo d'água: degradê azul com raios de luz e bolhas"""
    T = NOW[0]
    for i in range(24):
        y0 = i * 30; c = (int(26 - i * 0.6), int(78 - i * 2.0), int(118 - i * 2.4))
        d.rectangle(P((0, y0), (1280, y0 + 30)), fill=A(c, a))
    for i in range(5):
        xx = 120 + i * 260 + 30 * math.sin(T * 0.3 + i)
        d.polygon(P((xx, 0), (xx + 60, 0), (xx + 180, 720), (xx + 90, 720)), fill=(160, 210, 240, 22))
    for i in range(30):
        u = (T * 0.15 + i * 0.137) % 1
        bx = (i * 97) % 1280 + 8 * math.sin(T * 2 + i); by = 720 - u * 760
        d.ellipse(P((bx - 3, by - 3), (bx + 3, by + 3)), outline=(200, 230, 250, 120), width=S)

def bolhas(d, x, y, s=1.0, n=8, vira=1):
    T = NOW[0]
    for i in range(n):
        u = (T * 1.2 + i / n) % 1
        bx = x - vira * (10 + 80 * u) * s; by = y - 30 * u * s + 6 * math.sin(T * 4 + i)
        d.ellipse(P((bx - 3 * s, by - 3 * s), (bx + 3 * s, by + 3 * s)), outline=(220, 240, 255, int(200 * (1 - u))), width=S)

def torpedo(d, x, y, s=1.0, vira=1, a=255):
    p = _Pen(d, x, y, s, 0, vira, 0, a)
    p.poly((60, 64, 70), (-30, -3), (24, -3), (30, 0), (24, 3), (-30, 3))
    p.poly((90, 84, 60), (-30, -6), (-36, -6), (-36, 6), (-30, 6))
    bolhas(d, x - vira * 30 * s, y, s * 0.6, 6, vira)

def mina_naval(d, x, y, s=1.0, a=255, corrente=60):
    d.line(P((x, y + 22 * s), (x, y + 22 * s + corrente)), fill=A((40, 40, 40), a), width=max(1, int(2 * S * s)))
    p = _Pen(d, x, y, s, 0, 1, 0, a)
    for k in range(8):
        an = k * math.pi / 4; p.line(PRETO, 2.5, (14 * math.cos(an), 14 * math.sin(an)), (28 * math.cos(an), 28 * math.sin(an)))
    p.circ((52, 56, 54), 0, 0, 22, 20); p.circ((80, 86, 82), -6, -6, 6, 10, ink=False)

def sonar(d, x, y, t, a=1.0, cor=(140, 220, 255), vira=1, abre=80):
    """pulsos de sonar saindo de (x, y)"""
    for i in range(3):
        r = 20 + ((NOW[0] * 90 + i * 60) % 180)
        d.arc(P((x - r, y - r), (x + r, y + r)), (0 if vira > 0 else 180) - abre / 2, (0 if vira > 0 else 180) + abre / 2, fill=(cor[0], cor[1], cor[2], int(200 * a * (1 - r / 200))), width=2 * S)

def lancha_desembarque(d, x, y, s=1.0, vira=1, a=255, rampa=0.0, anda=0.0):
    def desenha(dl, ox, oy):
        p = _Pen(dl, x - ox, y - oy + 1.5 * math.sin(NOW[0] * 2 + x) * s, s, 0, vira, 0, a)
        p.poly((110, 118, 100), (-50, -16), (40, -16), (50, -4), (44, 4), (-48, 4))
        p.rect((90, 98, 84), -46, -30, -24, -16); p.rect(VIDRO_N, -42, -27, -28, -22, ink=False)
        an = math.radians(80 * rampa); p.poly((96, 104, 88), (44, 2), (44 + 30 * math.sin(an), 2 - 30 * math.cos(an)), (48 + 30 * math.sin(an), -30 * math.cos(an) + 4), (48, 4))
        return {"rampa": (p.T(44 + 30 * math.sin(an), 2)[0] + ox, p.T(0, 2)[1] + oy)}
    r = ilustrar(d, (x - 90 * s, y - 60 * s, x + 90 * s, y + 20 * s), desenha, luz=0.15, sujeira=0.2)
    if anda: esteira_navio(d, (x + vira * 50 * s, y), (x - vira * 50 * s, y), y, s * 0.6, vira, 0.8)
    return r

def lancamento_vls(d, t, t0, base, alvo=(1300, 80), s=0.6, dur=2.2):
    """míssil sai do tubo vertical, sobe e vira em direção ao alvo"""
    if t < t0: return
    e = t - t0; bx, by = base
    if e < 0.12: starburst(d, bx, by, 40 * s, 240, (255, 230, 160), 10)
    for i in range(10):
        k = e - i * 0.08
        if k > 0: smoke(d, bx + 4 * math.sin(i), by - min(k, 0.5) * 300 * s, (20 + 30 * k) * s, int(140 * max(0, 1 - k / 2.5)), seed=i)
    u = min(1.0, e / dur)
    if u < 1:
        sx, sy = bx, by - 120 * s
        if e < 0.5: x_, y_ = bx, by - e / 0.5 * 120 * s; ang = 90
        else:
            v = (e - 0.5) / (dur - 0.5); x_ = sx + (alvo[0] - sx) * v; y_ = sy + (alvo[1] - sy) * v - 80 * math.sin(v * math.pi) * s
            ang = math.degrees(math.atan2(-(alvo[1] - sy), alvo[0] - sx)) * min(1, v * 3) + 90 * max(0, 1 - v * 3)
        c, s_ = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
        d.line(P((x_ - 26 * s * c, y_ - 26 * s * s_), (x_ + 14 * s * c, y_ + 14 * s * s_)), fill=(230, 232, 236, 255), width=max(2, int(5 * S * s)))
        glow(d, x_ - 30 * s * c, y_ - 30 * s * s_, 16 * s, 230, (255, 200, 120))
