"""Aviação: caças de perfil e vista de cima (paramétricos), voo com rastro, míssil, radar, porta-aviões, turbina em corte.
Coordenadas em 1280x720 (desenho em 2x pelo P()). Ângulos em graus, positivo = nariz para cima.
Uso típico numa cena:
    x, y, ang = voo(t, 0.3, 3.0, (-200, 420), (1500, 300))
    rastro(d, lambda tt: voo(tt, 0.3, 3.0, (-200, 420), (1500, 300)), t)
    caca(d, x, y, 1.2, "f15", ang=ang, chama=1)
"""
import math
from kit import *

FAB = True
_G = (0, 140, 70); _Y = (250, 210, 30); _B = (30, 70, 160)

MODELOS = {
    "p47":    dict(cor=(92, 100, 66), h=17, nariz="helice", asa="reta", cauda="simples", vel="baixa"),
    "spit":   dict(cor=(110, 118, 84), h=13, nariz="helice", asa="reta", cauda="simples"),
    "me262":  dict(cor=(112, 120, 100), h=12, nariz="tubarao", asa="enflechada", cauda="simples", nacele=True),
    "meteor": dict(cor=(160, 164, 168), h=12, asa="reta", cauda="alta", nacele=True),
    "mig25":  dict(cor=(150, 158, 168), h=14, asa="enflechada", cauda="dupla", entrada="grande", L=1.15),
    "mirage": dict(cor=(176, 160, 124), h=12, asa="delta", cauda="simples", L=1.05),
    "f5":     dict(cor=(140, 150, 160), h=10, nariz="longo", asa="enflechada", cauda="simples", L=0.9),
    "amx":    dict(cor=(104, 116, 100), h=13, asa="enflechada", cauda="simples"),
    "f15":    dict(cor=(150, 160, 172), h=13, asa="enflechada", cauda="dupla", entrada="grande", L=1.1),
    "su27":   dict(cor=(140, 160, 182), h=13, nariz="longo", asa="enflechada", cauda="dupla", L=1.15),
    "a4":     dict(cor=(168, 172, 176), h=12, asa="delta", cauda="simples", corcova=True, L=0.85),
    "harrier": dict(cor=(108, 118, 96), h=14, asa="ombro", cauda="simples", bocais=True, entrada="grande", L=0.95),
    "f35":    dict(cor=(118, 126, 134), h=14, asa="delta", cauda="dupla", entrada="grande"),
    "gripen": dict(cor=(138, 146, 156), h=12, asa="delta", canard=True, cauda="simples"),
    "f16":    dict(cor=(150, 158, 166), h=12, asa="enflechada", cauda="simples"),
    "f18":    dict(cor=(150, 158, 166), h=13, asa="enflechada", cauda="dupla", L=1.05),
    "f117":   dict(cor=(62, 66, 78), h=12, facetado=True, cauda="v"),
    "f22":    dict(cor=(122, 130, 140), h=13, asa="delta", cauda="dupla", entrada="grande", L=1.1),
    "sexta":  dict(cor=(66, 72, 84), h=11, asa="delta", cauda="nenhuma", L=1.15),
    "drone":  dict(cor=(112, 118, 128), h=9, asa="enflechada", cauda="v", cabine=False, L=0.8),
}

def _tf(pts, x, y, s, ang, vira):
    a = math.radians(ang if vira > 0 else -ang); ca, sa = math.cos(a), math.sin(a)
    out = []
    for px, py in pts:
        px *= vira
        rx = px * ca + py * sa; ry = -px * sa + py * ca
        out.append(((x + rx * s) * S, (y + ry * s) * S))
    return out

def _sh(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c[:3])

def caca(d, x, y, s=1.0, modelo="f15", ang=0.0, chama=0.0, vira=1, a=255, fab=False, gancho=False, bocal=0.0,
         helice_vel=1.0, cor=None, sem_asa=False, bombas=0, misseis=0):
    """caça de PERFIL, nariz para a direita (vira=-1 para a esquerda). (x,y)=centro. s≈1 → ~200 px de comprimento.
    chama 0..1 = pós-combustor; bocal 0..90 = bocais do Harrier (90 = para baixo)."""
    m = MODELOS[modelo]; h = m.get("h", 12); L = m.get("L", 1.0); s = s * L
    c = cor or m["cor"]; c1 = _sh(c, 0.78); c2 = _sh(c, 0.6); c3 = _sh(c, 1.15)
    T = NOW[0]
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    poly = lambda pts, col, al=a: d.polygon(tf(pts), fill=A(col, al))
    y0 = h * 0.25
    # --- chama do pós-combustor
    if chama > 0:
        fl = 34 * chama * (0.85 + 0.15 * math.sin(T * 47) + 0.08 * math.sin(T * 31))
        poly([(-104, -h * 0.5), (-104 - fl, 0), (-104, h * 0.5)], (255, 140, 40), a * 0.85)
        poly([(-104, -h * 0.28), (-104 - fl * 0.6, 0), (-104, h * 0.28)], (255, 235, 170), a)
        for i in range(3):
            r = h * (0.7 + i * 0.35); cx = -112 - fl * 0.3 - i * 8
            d.ellipse(_box(tf([(cx, 0)])[0], r * s * S), fill=(255, 170, 70, int(a * 0.10)))
    # --- asa "longe" (do outro lado) e estabilizador
    asa = m.get("asa")
    if m.get("facetado"):
        poly([(30, 2), (-70, 2), (-95, 10), (-60, 10)], c2)
    elif asa:
        if asa == "enflechada": wing = [(28, y0), (-18, y0), (-50, y0 + 17), (-34, y0 + 17)]
        elif asa == "delta": wing = [(44, y0), (-64, y0), (-66, y0 + 19), (-52, y0 + 19)]
        elif asa == "reta": wing = [(22, y0), (-12, y0), (-16, y0 + 20), (10, y0 + 20)]
        else: wing = [(18, -h + 3), (-28, -h + 3), (-48, -h + 22), (-30, -h + 22)]   # ombro, caída (Harrier)
        far = [(px - 6, py - (y0 + 10)) for px, py in wing]
        poly(far, c2)
    # --- fuselagem
    nose = 100
    if m.get("nariz") == "longo": nose = 112
    if m.get("facetado"):
        body = [(104, 4), (40, -9), (8, -18), (-40, -14), (-100, -5), (-100, 6), (-20, 10), (60, 8)]
        poly(body, c)
        for p0, p1 in (((40, -9), (60, 8)), ((8, -18), (-20, 10)), ((-40, -14), (-100, 6))):
            d.line(tf([p0, p1]), fill=A((70, 74, 84), a), width=max(1, int(1.2 * S * s)))
        poly([(48, -9), (30, -15), (14, -16), (24, -9)], (30, 34, 40))
        poly([(-55, -13), (-85, -38), (-97, -38), (-88, -10)], c1); poly([(-62, -12), (-95, -30), (-104, -28), (-92, -8)], c2)
    else:
        up = [(nose, 1), (nose - 22, -h * 0.45), (nose - 48, -h * 0.85), (20, -h), (-70, -h), (-96, -h * 0.75), (-102, -h * 0.6)]
        lo = [(-102, h * 0.6), (-82, h * 0.85), (-20, h), (50, h * 0.85), (nose - 20, h * 0.45)]
        if m.get("nariz") == "helice":
            up = [(92, -h * 0.85), (80, -h), (20, -h), (-70, -h * 0.75), (-96, -h * 0.5), (-102, -h * 0.4)]
            lo = [(-102, h * 0.4), (-80, h * 0.7), (-20, h), (50, h), (92, h * 0.85)]
        if m.get("nariz") == "tubarao":
            up[0] = (nose, 3); lo[-1] = (nose - 14, h * 0.75)
        poly(up + lo, c)
        poly([(nose - 48, h * 0.15), (-90, h * 0.15), (-102, h * 0.6), (-82, h * 0.85), (-20, h), (50, h * 0.85), (nose - 20, h * 0.45)], c1, a * 0.55)
        # entrada de ar
        if m.get("entrada") == "grande":
            poly([(44, -h * 0.55), (44, h * 0.75), (6, h * 0.85), (6, -h * 0.45)], c1); poly([(44, -h * 0.5), (40, -h * 0.5), (40, h * 0.7), (44, h * 0.7)], (25, 28, 34))
        elif not m.get("nacele") and m.get("nariz") != "helice" and m.get("cabine", True):
            poly([(30, -h * 0.2), (30, h * 0.55), (12, h * 0.6), (12, -h * 0.1)], c1); poly([(30, -h * 0.15), (27, -h * 0.15), (27, h * 0.5), (30, h * 0.5)], (25, 28, 34))
        # corcova (A-4)
        if m.get("corcova"): poly([(8, -h), (-2, -h - 7), (-42, -h - 6), (-52, -h)], c)
        # cauda vertical
        cd = m.get("cauda")
        if cd in ("simples", "dupla", "alta"):
            if cd == "dupla": poly([(-50, -h + 1), (-74, -h - 33), (-88, -h - 33), (-86, -h + 1)], c2)
            poly([(-58, -h + 1), (-84, -h - 36), (-99, -h - 36), (-96, -h + 1)], c1)
            if cd == "alta": poly([(-80, -h - 34), (-108, -h - 30), (-112, -h - 26), (-82, -h - 28)], c2)
        elif cd == "v":
            poly([(-58, -h + 1), (-84, -h - 26), (-97, -h - 25), (-94, -h + 1)], c1)
            poly([(-64, -h + 2), (-92, -h - 18), (-102, -h - 16), (-96, -h + 2)], c2)
        # estabilizador horizontal
        if asa in ("enflechada", "reta", "ombro") or modelo in ("f22", "f35"):
            poly([(-74, y0 - 2), (-94, y0 - 2), (-110, y0 + 8), (-98, y0 + 8)], c1)
        # bocal de saída
        if m.get("nariz") != "helice" and not m.get("nacele"):
            poly([(-100, -h * 0.55), (-106, -h * 0.5), (-106, h * 0.5), (-100, h * 0.55)], (55, 58, 64))
    # --- asa "perto"
    if asa and not m.get("facetado"):
        poly(wing, c3 if asa != "ombro" else c1)
        d.line(tf([wing[0], wing[1]]), fill=A(_sh(c, 1.3), a), width=max(1, int(1.2 * S * s)))
    # --- naceles (Me 262 / Meteor)
    if m.get("nacele"):
        poly([(30, y0 + 4), (24, y0 - 2), (-30, y0 - 1), (-38, y0 + 6), (-30, y0 + 15), (24, y0 + 14)], c1)
        e = tf([(30, y0 + 6)])[0]; d.ellipse(_box(e, 4 * s * S), fill=A((25, 28, 34), a))
        if chama > 0: poly([(-38, y0 + 2), (-38 - 26 * chama, y0 + 6), (-38, y0 + 11)], (255, 170, 70), a * 0.8)
    # --- canard (Gripen)
    if m.get("canard"): poly([(52, -h * 0.35), (40, -h * 0.35), (30, -h * 0.35 + 8), (38, -h * 0.35 + 8)], c3)
    # --- cabine
    if m.get("cabine", True) and not m.get("facetado"):
        if modelo == "sexta":
            poly([(62, -h * 0.85), (48, -h - 4), (30, -h - 4), (22, -h)], (40, 60, 90))
        else:
            cx0 = 60 if m.get("nariz") != "helice" else 30
            poly([(cx0, -h * 0.9), (cx0 - 12, -h - 9), (cx0 - 34, -h - 10), (cx0 - 46, -h)], (52, 86, 120))
            d.line(tf([(cx0 - 14, -h - 7), (cx0 - 30, -h - 8)]), fill=A((200, 225, 245), a * 0.8), width=max(1, int(1.5 * S * s)))
    # --- bocais do Harrier
    if m.get("bocais"):
        for bx in (22, -18):
            k = math.radians(bocal)
            p0 = (bx, h * 0.8); dx, dy = -math.cos(k) * 14, math.sin(k) * 14
            d.line(tf([p0, (bx + dx, h * 0.8 + dy)]), fill=A((50, 54, 60), a), width=max(2, int(7 * S * s)))
            if chama > 0:
                poly([(bx + dx - 4 * math.sin(k), h * 0.8 + dy), (bx + dx * 2.6, h * 0.8 + dy * 2.6), (bx + dx + 4 * math.sin(k), h * 0.8 + dy + 3)], (255, 190, 120), a * 0.5 * chama)
    # --- hélice
    if m.get("nariz") == "helice":
        poly([(104, -h * 0.5), (92, -h * 0.9), (92, h * 0.9), (104, h * 0.5)], _sh(c, 0.5))
        sp = tf([(108, 0)])[0]; d.ellipse(_box(sp, 5 * s * S), fill=A((60, 60, 64), a))
        R = 40
        dc = tf([(107, 0)])[0]
        d.ellipse([dc[0] - 4 * s * S, dc[1] - R * s * S, dc[0] + 4 * s * S, dc[1] + R * s * S], fill=(200, 205, 210, int(a * 0.22)))
        ph = T * 30 * helice_vel
        for k in range(4):
            yy = R * math.cos(ph + k * math.pi / 2)
            d.line(tf([(107, 0), (107, yy)]), fill=A((40, 40, 44), a * 0.8), width=max(1, int(3 * S * s)))
    # --- gancho
    if gancho: d.line(tf([(-70, h * 0.9), (-96, h + 14)]), fill=A((60, 60, 60), a), width=max(1, int(2.5 * S * s)))
    # --- cargas
    for i in range(bombas):
        bx = 20 - i * 22; poly([(bx + 9, y0 + 24), (bx + 4, y0 + 20), (bx - 10, y0 + 20), (bx - 14, y0 + 24), (bx - 10, y0 + 28), (bx + 4, y0 + 28)], (60, 66, 60))
    for i in range(misseis):
        bx = 10 - i * 18; poly([(bx + 14, y0 + 22), (bx - 14, y0 + 21), (bx - 14, y0 + 24), (bx + 14, y0 + 24)], (225, 228, 232))
    # --- cocar da FAB
    if fab:
        cc = tf([(-34, 0)])[0]
        for r, col in ((7, _G), (5, _Y), (3.2, _B)): d.ellipse(_box(cc, r * s * S), fill=A(col, a))
        d.ellipse(_box(cc, 1.1 * s * S), fill=A((255, 255, 255), a))
    focus(-1, x, y, 230 * s, 110 * s)

def _box(c, r):
    return [c[0] - r, c[1] - r, c[0] + r, c[1] + r]

def planta(d, x, y, s=1.0, modelo="f15", rumo=0.0, a=255, sem_asa=0.0, cor=None, chama=0.0):
    """caça visto DE CIMA, nariz apontando para 'rumo' (0 = direita, 90 = para cima). sem_asa 0..1 = perde a asa direita."""
    m = MODELOS[modelo]; L = m.get("L", 1.0); s = s * L
    c = cor or m["cor"]; c1 = _sh(c, 0.8); c2 = _sh(c, 0.62)
    tf = lambda pts: _tf(pts, x, y, s, rumo, 1)
    poly = lambda pts, col, al=a: d.polygon(tf(pts), fill=A(col, al))
    asa = m.get("asa", "enflechada"); T = NOW[0]
    def mirror(pts): return pts + [(px, -py) for px, py in reversed(pts)]
    if chama > 0:
        fl = 30 * chama * (0.85 + 0.15 * math.sin(T * 47))
        poly([(-100, -7), (-100 - fl, 0), (-100, 7)], (255, 150, 50), a * 0.85)
    if modelo == "sexta" or m.get("facetado"):
        if modelo == "sexta": shape = [(104, 0), (40, -26), (-38, -96), (-62, -92), (-44, -40), (-84, -24), (-74, 0)]
        else: shape = [(104, 0), (-50, -86), (-76, -64), (-62, -20), (-90, -40), (-100, -30), (-76, 0)]
        poly(mirror(shape), c)
        d.line(tf([(104, 0), (-74, 0)]), fill=A(c1, a), width=max(1, int(1.5 * S * s)))
        poly([(70, -5), (44, -8), (44, 8), (70, 5)], (40, 56, 80))
        focus(-1, x, y, 220 * s, 200 * s); return
    if asa == "enflechada": wing = [(26, -9), (-24, -82), (-44, -82), (-32, -9)]
    elif asa == "delta": wing = [(46, -9), (-66, -78), (-84, -78), (-86, -9)]
    elif asa == "reta": wing = [(16, -9), (12, -90), (-12, -90), (-16, -9)]
    else: wing = [(18, -9), (-12, -70), (-32, -70), (-30, -9)]
    rw = [(px, -py) for px, py in wing]
    if sem_asa > 0:     # asa direita encolhe até sobrar a raiz
        k = 1 - 0.85 * sem_asa
        rw = [(px, 9 + (abs(py) - 9) * k) for px, py in wing]
    poly(wing, c1); poly(rw, c1)
    cd = m.get("cauda")
    if asa != "delta" or modelo in ("f22", "f35"):
        poly([(-72, -8), (-96, -38), (-108, -38), (-104, -8)], c1); poly([(-72, 8), (-96, 38), (-108, 38), (-104, 8)], c1)
    if m.get("canard"):
        poly([(56, -8), (40, -30), (32, -30), (36, -8)], c1); poly([(56, 8), (40, 30), (32, 30), (36, 8)], c1)
    body = [(104, 0), (80, -6), (40, -10), (-100, -10)]
    if m.get("entrada") == "grande": body = [(104, 0), (80, -7), (40, -18), (-60, -16), (-100, -11)]
    poly(mirror(body), c)
    if cd == "dupla":
        for sy in (-12, 12): d.line(tf([(-60, sy), (-98, sy)]), fill=A(c2, a), width=max(1, int(4 * S * s)))
    elif cd in ("simples", "alta", "v"):
        d.line(tf([(-55, 0), (-100, 0)]), fill=A(c2, a), width=max(1, int(4 * S * s)))
    if m.get("nariz") == "helice":
        dc = tf([(106, 0)])[0]; R = 40 * s * S
        ang = math.radians(rumo); ox, oy = -math.sin(ang) * R, -math.cos(ang) * R
        d.line([(dc[0] - ox, dc[1] - oy), (dc[0] + ox, dc[1] + oy)], fill=(200, 205, 210, int(a * 0.35)), width=max(1, int(4 * S * s)))
    if m.get("cabine", True): poly([(72, -5), (46, -7), (40, 0), (46, 7), (72, 5)], (52, 86, 120))
    focus(-1, x, y, 230 * s, 200 * s)

# ---------------- movimento ----------------
def voo(t, t0, dur, p0, p1, arco=0.0, curva="linear"):
    """posição (x, y, ângulo) de um avião indo de p0 a p1 entre t0 e t0+dur; arco>0 = sobe no meio (curva para cima)"""
    def pos(u):
        u = max(0.0, min(1.0, u))
        if curva == "suave": u = u * u * (3 - 2 * u)
        elif curva == "acelera": u = u * u
        elif curva == "freia": u = 1 - (1 - u) ** 2
        x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u - arco * 4 * u * (1 - u)
        return x, y
    u = (t - t0) / dur
    x, y = pos(u); x2, y2 = pos(u + 0.01)
    if (x2, y2) == (x, y): x2, y2 = pos(u - 0.01); x, y, x2, y2 = x2, y2, x, y
    ang = math.degrees(math.atan2(-(y2 - y), abs(x2 - x) + 1e-6)) if x2 != x or y2 != y else 0.0
    if u >= 1: ang = 0.0
    return (*pos(u), ang)

def rastro(d, fn, t, n=26, dt=0.06, cor=(255, 255, 255), a0=90, w=6, dx=0.0):
    """rastro de fumaça/condensação: fn(tt) -> (x, y, ang); desenha as posições passadas"""
    pts = []
    for i in range(n):
        tt = t - i * dt
        x, y, _ = fn(tt); pts.append((x - dx * i, y))
    for i in range(len(pts) - 1):
        k = 1 - i / n
        d.line(P(pts[i], pts[i + 1]), fill=A(cor, a0 * k), width=max(1, int(w * S * (0.6 + 0.6 * (1 - k)))))

def missil(d, x, y, s=1.0, ang=0.0, chama=1.0, a=255, vira=1, cor=(232, 234, 238)):
    tf = lambda pts: _tf(pts, x, y, s, ang, vira)
    if chama > 0:
        fl = 26 * chama * (0.8 + 0.2 * math.sin(NOW[0] * 50))
        d.polygon(tf([(-40, -4), (-40 - fl, 0), (-40, 4)]), fill=A((255, 170, 60), a))
        d.polygon(tf([(-40, -2), (-40 - fl * 0.5, 0), (-40, 2)]), fill=A((255, 245, 200), a))
    d.polygon(tf([(40, 0), (30, -4), (-40, -4), (-40, 4), (30, 4)]), fill=A(cor, a))
    d.polygon(tf([(40, 0), (30, -4), (30, 4)]), fill=A((150, 60, 50), a))
    for sy in (-1, 1):
        d.polygon(tf([(-26, 4 * sy), (-40, 12 * sy), (-42, 12 * sy), (-40, 4 * sy)]), fill=A((150, 150, 158), a))
        d.polygon(tf([(18, 4 * sy), (12, 8 * sy), (8, 8 * sy), (10, 4 * sy)]), fill=A((150, 150, 158), a))
    focus(-1, x, y, 100 * s, 40 * s)

def explosao(d, t, t0, x, y, r=70, a=255):
    """explosão no ar: clarão, bola de fogo, fumaça e destroços"""
    k = t - t0
    if k < 0: return
    if k < 0.25: starburst(d, x, y, r * (0.6 + 2 * k), int(a * (1 - k / 0.25)))
    if k < 1.2: fireball(d, x, y, r * (0.5 + 0.6 * min(1, k / 0.3)), int(a * (1 - k / 1.2)))
    smoke(d, x + 10 * k, y - 20 * k, r * (0.6 + 0.5 * min(1, k / 1.5)), int(150 * min(1, k / 0.3) * max(0, 1 - (k - 2.5) / 1.5)))
    fragments(d, x, y + 40 * k * k, r * (0.4 + 1.4 * min(1, k / 0.8)), int(a * max(0, 1 - k / 1.4)))

def radar(d, x, y, s=1.0, t=0.0, ondas=True, a=255, alvo=None, cor=GOLD):
    """antena de radar em terra girando + ondas saindo; alvo=(x,y) desenha as ondas indo para ele"""
    d.polygon(P((x - 30 * s, y), (x + 30 * s, y), (x + 14 * s, y - 40 * s), (x - 14 * s, y - 40 * s)), fill=A(STEEL, a))
    w = abs(math.cos(NOW[0] * 2.2)) * 46 * s + 6 * s
    d.ellipse(P((x - w, y - 92 * s), (x + w, y - 40 * s)), fill=A((200, 206, 214), a), outline=A(STEEL2, a), width=2 * S)
    d.line(P((x, y - 66 * s), (x + (8 if math.cos(NOW[0] * 2.2) > 0 else -8) * s, y - 66 * s)), fill=A(DARK, a), width=3 * S)
    if ondas:
        ang = 0 if alvo is None else math.degrees(math.atan2(-(alvo[1] - y + 66 * s), alvo[0] - x))
        for i in range(4):
            r = ((NOW[0] * 160 + i * 70) % 280) * s + 30 * s
            al = max(0, 1 - r / (310 * s))
            d.arc(P((x - r, y - 66 * s - r), (x + r, y - 66 * s + r)), -ang - 18, -ang + 18, fill=A(cor, 230 * al), width=3 * S)
    focus(-1, x, y - 50 * s, 120 * s, 120 * s)

def pulso_radar(d, t, t0, x0, y0, x1, y1, vel=500, eco=1.0, cor=GOLD, eco_cor=None):
    """onda que vai do radar até o alvo e volta como eco (eco 0..1 = força do eco)"""
    dist = math.hypot(x1 - x0, y1 - y0); k = (t - t0) * vel
    ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    if 0 <= k <= dist:
        px, py = x0 + (x1 - x0) * k / dist, y0 + (y1 - y0) * k / dist
        for j in range(3):
            r = 18 + j * 9
            d.arc(P((px - r, py - r), (px + r, py + r)), -ang - 35, -ang + 35, fill=A(cor, 220 - j * 60), width=3 * S)
    elif dist < k <= 2 * dist and eco > 0:
        kk = k - dist; px, py = x1 + (x0 - x1) * kk / dist, y1 + (y0 - y1) * kk / dist
        for j in range(3):
            r = 18 + j * 9
            d.arc(P((px - r, py - r), (px + r, py + r)), 180 - ang - 35, 180 - ang + 35, fill=A(eco_cor or cor, (220 - j * 60) * eco), width=3 * S)

def porta_avioes(d, x, y, s=1.0, a=255, cabos=True):
    """porta-aviões de perfil; (x,y) = linha do convés no meio. Convés de x-520s a x+520s."""
    d.polygon(P((x - 520 * s, y), (x + 560 * s, y), (x + 500 * s, y + 70 * s), (x - 480 * s, y + 70 * s)), fill=A((78, 86, 98), a))
    d.rectangle(P((x - 520 * s, y - 6 * s), (x + 560 * s, y)), fill=A((58, 62, 70), a))
    d.rectangle(P((x - 480 * s, y + 56 * s), (x + 500 * s, y + 70 * s)), fill=A((130, 50, 45), a))
    d.polygon(P((x + 80 * s, y - 6 * s), (x + 90 * s, y - 70 * s), (x + 190 * s, y - 70 * s), (x + 200 * s, y - 6 * s)), fill=A((96, 104, 116), a))
    d.rectangle(P((x + 100 * s, y - 60 * s), (x + 186 * s, y - 50 * s)), fill=A((40, 50, 66), a))
    d.line(P((x + 140 * s, y - 70 * s), (x + 140 * s, y - 110 * s)), fill=A((96, 104, 116), a), width=3 * S)
    for i in range(12):
        d.line(P((x - 470 * s + i * 80 * s, y - 3 * s), (x - 440 * s + i * 80 * s, y - 3 * s)), fill=A((230, 230, 230), a * 0.6), width=S)
    if cabos:
        for i in range(3):
            cx = x - 360 * s + i * 34 * s
            d.line(P((cx, y - 8 * s), (cx, y - 2 * s)), fill=A(GOLD, a), width=2 * S)
    focus(-1, x, y, 1080 * s, 160 * s)

def turbina(d, x, y, s=1.0, t=0.0, a=255, rot=True):
    """motor a jato em corte, entrada à esquerda: compressor, câmara de combustão, turbina, bocal. Partículas de ar correndo."""
    T = NOW[0]
    d.polygon(P((x - 300 * s, y - 80 * s), (x + 230 * s, y - 70 * s), (x + 320 * s, y - 45 * s), (x + 320 * s, y + 45 * s), (x + 230 * s, y + 70 * s), (x - 300 * s, y + 80 * s)),
              fill=A((40, 52, 74), a), outline=A(LINE, a), width=2 * S)
    d.rectangle(P((x - 300 * s, y - 14 * s), (x + 260 * s, y + 14 * s)), fill=A((70, 80, 96), a))
    for i in range(9):   # compressor: lâminas que diminuem
        bx = x - 250 * s + i * 28 * s; hh = (70 - i * 4) * s
        off = (math.sin(T * 25 + i) * 0.5 + 0.5) * 6 * s if rot else 0
        d.line(P((bx + off, y - hh), (bx + off, y + hh)), fill=A((170, 180, 196), a), width=4 * S)
    d.rounded_rectangle(P((x, y - 52 * s), (x + 120 * s, y + 52 * s)), int(14 * s * S), fill=A((90, 60, 50), a))
    fl = 0.8 + 0.2 * math.sin(T * 40)
    for sy in (-1, 1):
        d.ellipse(P((x + 15 * s, y + sy * 34 * s - 13 * s * fl), (x + 105 * s, y + sy * 34 * s + 13 * s * fl)), fill=A((255, 160, 60), a))
    for i in range(3):
        bx = x + 150 * s + i * 26 * s; hh = 58 * s
        off = (math.sin(T * 25 + i) * 0.5 + 0.5) * 6 * s if rot else 0
        d.line(P((bx + off, y - hh), (bx + off, y + hh)), fill=A((200, 140, 90), a), width=4 * S)
    # partículas
    for i in range(40):
        u = ((T * 0.9 + i / 40) % 1.0)
        px = x - 380 * s + u * 820 * s
        py = y + ((i * 37) % 120 - 60) * s * (1 - 0.35 * max(0, min(1, (px - (x - 300 * s)) / (300 * s))))
        col = (160, 200, 255) if px < x else ((255, 170, 70) if px < x + 140 * s else (255, 220, 160))
        d.ellipse(P((px - 3, py - 3), (px + 3, py + 3)), fill=A(col, a * 0.9))
    focus(-1, x, y, 700 * s, 180 * s)

def cocar(d, x, y, r=40, a=255):
    for k, col in ((1, _G), (0.72, _Y), (0.46, _B)): d.ellipse(P((x - r * k, y - r * k), (x + r * k, y + r * k)), fill=A(col, a))
    d.ellipse(P((x - r * 0.15, y - r * 0.15), (x + r * 0.15, y + r * 0.15)), fill=A((255, 255, 255), a))

def estrada(d, y, T, vel=0.0, a=255):
    """estrada de perfil (vista de lado) com faixas que correm"""
    d.rectangle(P((0, y), (1280, y + 40)), fill=A((52, 54, 58), a))
    off = (T * vel) % 120
    for i in range(13):
        x = i * 120 - off
        d.rectangle(P((x, y + 18), (x + 60, y + 22)), fill=A((230, 220, 160), a))

def drone_bando(d, t, t0, cx, cy, n=4, s=0.45, modelo="drone"):
    """drones em formação em volta de (cx,cy), entrando um a um"""
    offs = [(-160, -90), (-160, 90), (-300, -170), (-300, 170), (-440, 0)]
    for i in range(n):
        p = ramp(t, t0 + i * 0.35, 0.8)
        if p <= 0: continue
        ox, oy = offs[i % len(offs)]
        bx = cx + ox - (1 - p) * 500; by = cy + oy + math.sin(NOW[0] * 1.5 + i) * 6
        caca(d, bx, by, s, modelo, a=int(255 * p))
