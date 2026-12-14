"""Personagens ARTICULADOS e AÇÕES ao longo do tempo (andar, correr, mirar, atirar, deitar, arremessar, cair, apontar).

Regra do canal: todo VERBO da narração vira AÇÃO na tela, na palavra em que é dito.
  "o soldado se aproxima"  -> walk até perto
  "outro corre"            -> run atravessando
  "atira"                  -> aim + fire (recuo, clarão, cápsulas voando)
  "se joga no chão"        -> prone (transição em pé -> deitado)
  "joga a granada"         -> throw (braço em arco + granada em parábola)

Uso dentro de uma cena:
    from anim import Ator
    a = Ator(x=150, y=560, s=1.2, farda=OLIVE)
    a.acao(Wd("aproxima"), "walk", ate=520)     # anda até x=520
    a.acao(Wd("mira"), "aim")
    a.acao(Wd("dispara"), "fire", tiros=3)
    a.desenhar(d, t)                            # t = tempo da cena

Movimento (regras que evitam o erro de "andar parado"):
  * o passo das pernas vem da DISTÂNCIA percorrida, não do relógio: se o corpo não sai do lugar, as pernas não andam;
  * o personagem acelera ao sair e freia ao chegar (sem começar/parar no tranco) e sempre olha para onde anda;
  * velocidades naturais em s=1: andar 110..170 px/s, correr 260..380 px/s. Abaixo de 70 (andar) / 180 (correr)
    o personagem parece parado: o Ator registra o aviso em anim.AVISOS e o checar_cenas.py acusa.
"""
import math
from kit import *

AVISOS = []                       # avisos de movimento estranho (lidos por checar_cenas.py)
PES = None                        # checar_cenas.py liga (lista) para conferir o que há embaixo dos pés: água/céu = erro de física
PASSADA = {"walk": 150.0, "run": 270.0}   # px por ciclo completo (2 passos) em s=1
VEL_PADRAO = {"walk": 140.0, "run": 320.0}
VEL_MIN = {"walk": 70.0, "run": 180.0}

def _lerp(a, b, k): return a + (b - a) * k
def _sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- esqueleto (s = 1): medidas em px ----------
COXA, CANELA, TORNOZ = 46.0, 44.0, 6.0
BRACO, ANTEB = 36.0, 34.0
TRONCO = 78.0

# pose = números que se misturam suavemente entre ações:
#  tr (inclinação do tronco, graus, + = para a frente), hy (altura do quadril), fFx/fFl e fTx/fTl (pé da frente/de trás:
#  posição à frente do quadril e altura do chão), aF/eF e aT/eT (braço e antebraço, graus a partir de "para baixo",
#  + = para a frente, usados quando a mão não está na arma), mira (0..1 arma no ombro), recuo, cab (cabeça), deit.
BASE = dict(tr=2.0, hy=88.0, fFx=9.0, fFl=0.0, fTx=-9.0, fTl=0.0, aF=6.0, eF=14.0, aT=-4.0, eT=10.0, mira=0.0, recuo=0.0,
            cab=0.0, deit=0.0, solta=0.0)

def pose_idle(t, seed=0.0):
    b = math.sin(t * 2.2 + seed); w = 2.5 * math.sin(t * 0.55 + seed * 3)
    return dict(BASE, tr=2 + 1.2 * b, hy=88 + 0.8 * b, fFx=9 - w, fTx=-9 - w, aF=6 + 2 * b, aT=-4 - 2 * b,
                cab=4 * math.sin(t * 0.7 + seed * 5))

def pose_gait(tipo, D, k=1.0):
    """passo procedural: D = distância já percorrida (px em s=1). O pé de apoio fica PARADO no chão enquanto o corpo passa."""
    walk = tipo == "walk"
    Ls = 68.0 if walk else 118.0; st = 0.62 if walk else 0.36; H = 13.0 if walk else 30.0
    u = D / (2 * Ls)
    pes = []
    for off in (0.0, 0.5):
        q = (u + off) % 1.0
        if q < st: rel = Ls * st - q * 2 * Ls; lift = 0.0
        else:
            w = (q - st) / (1 - st); rel = -Ls * st + 2 * Ls * st * _sm(w); lift = math.sin(math.pi * w) * H * min(1.0, 0.4 + k)
        pes.append((rel, lift))
    ph = 2 * math.pi * u
    if walk:
        hy = 86 + 2.5 * math.cos(4 * math.pi * (u - 0.31)); tr = 3 + 3 * k; amp = 22 * k; cot = 16 + 8 * k
    else:
        hy = 80 + 6 * math.cos(4 * math.pi * (u - 0.45)); tr = 6 + 12 * k; amp = 48 * k; cot = 50 + 40 * k
    return dict(BASE, tr=tr, hy=hy, fFx=pes[0][0], fFl=pes[0][1], fTx=pes[1][0], fTl=pes[1][1],
                aF=-amp * math.cos(ph) + 4, eF=-amp * math.cos(ph) + 4 + cot, aT=amp * math.cos(ph) - 4, eT=amp * math.cos(ph) - 4 + cot,
                cab=(-2 if walk else -5) * k + 1.5 * math.sin(2 * ph) * k)

def pose_walk(D, k=1.0): return pose_gait("walk", D, k)
def pose_run(D, k=1.0): return pose_gait("run", D, k)

def pose_aim(t):
    b = math.sin(t * 2.0)
    return dict(BASE, tr=6 + 0.6 * b, hy=86 + 0.5 * b, fFx=26, fTx=-22, mira=1.0, cab=9)

def pose_crouch(t):
    b = math.sin(t * 2.0)
    return dict(BASE, tr=12 + b, hy=48, fFx=36, fTx=-56, mira=1.0, cab=9)

def pose_throw(k):
    """k 0..1: carrega para trás (antecipação), solta à frente e acompanha"""
    if k < 0.45: u = _sm(k / 0.45); ang = _lerp(10, -150, u); tr = _lerp(2, -12, u); hy = _lerp(88, 82, u)
    else: u = _sm((k - 0.45) / 0.55); ang = _lerp(210, 62, u); tr = _lerp(-12, 24, u); hy = _lerp(82, 84, u)
    cot = 40 if k < 0.45 else _lerp(-40, 10, u)          # cotovelo dobrado para trás e chicote por cima da cabeça
    return dict(BASE, tr=tr, hy=hy, fFx=_lerp(10, 30, min(1, k * 2)), fTx=_lerp(-10, -32, min(1, k * 2)),
                aF=ang, eF=ang + cot, aT=_lerp(30, -30, u if k >= 0.45 else 0), eT=50, solta=1.0, cab=6)

def pose_point(t):
    return dict(pose_idle(t), aF=92 + 2 * math.sin(t * 3), eF=92, solta=1.0, cab=4)

def pose_prone(t):
    return dict(BASE, deit=1.0, mira=1.0, hy=0.3 * math.sin(t * 2.0))

def pose_fall(k):
    u = _sm(k)
    return dict(BASE, tr=_lerp(2, 78, u), hy=_lerp(88, 34, u), fFx=_lerp(9, 30, k), fTx=_lerp(-9, -26, k),
                aF=_lerp(6, 70, k), eF=_lerp(14, 110, k), aT=_lerp(-4, 60, k), eT=_lerp(10, 90, k), solta=1.0, cab=_lerp(0, -20, k))

def blend(p1, p2, k):
    return {key: _lerp(p1.get(key, 0.0), p2.get(key, 0.0), k) for key in set(p1) | set(p2)}

def _trapezio(dt, D, v):
    """posição e velocidade relativa ao longo de um deslocamento D com aceleração/frenagem suaves"""
    if D <= 0 or v <= 0: return D, 0.0, 0.0
    ta = min(0.28, 0.5 * D / v); dur = D / v + ta
    if dt <= 0: return 0.0, 0.0, dur
    if dt < ta: return 0.5 * v / ta * dt * dt, dt / ta, dur
    if dt < dur - ta: return 0.5 * v * ta + v * (dt - ta), 1.0, dur
    if dt < dur: rem = dur - dt; return D - 0.5 * v / ta * rem * rem, rem / ta, dur
    return D, 0.0, dur

def _ik(p0, p1, L1, L2, prefere):
    """cinemática inversa de 2 ossos: devolve (articulação, ponta). prefere(ponto) -> nota; escolhe a maior"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; dd = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    if dd >= L1 + L2 - 0.01:
        j = (p0[0] + math.cos(base) * L1, p0[1] + math.sin(base) * L1)
        return j, (p0[0] + math.cos(base) * (L1 + L2), p0[1] + math.sin(base) * (L1 + L2))
    dd = max(dd, abs(L1 - L2) + 0.01)
    a = math.acos(max(-1.0, min(1.0, (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd))))
    cands = [(p0[0] + math.cos(base + sgn * a) * L1, p0[1] + math.sin(base + sgn * a) * L1) for sgn in (1, -1)]
    return max(cands, key=prefere), p1

def _fk(p0, ang, L):
    return (p0[0] + math.sin(math.radians(ang)) * L, p0[1] + math.cos(math.radians(ang)) * L)

class Ator:
    def __init__(self, x, y, s=1.0, farda=OLIVE, capacete=True, arma="fuzil", vira=1, pele=SKIN, a=255, mochila=None,
                 colete=None, poeira=True):
        self.x0, self.y, self.s, self.farda, self.capacete, self.vira, self.pele, self.a = x, y, s, farda, capacete, vira, pele, a
        self.arma = "ia2" if arma == "fuzil" else arma
        self.mochila = capacete if mochila is None else mochila
        self.colete = capacete if colete is None else colete
        self.poeira = poeira
        self.seed = (x * 0.013 + y * 0.007) % 6.28
        self.acoes = []
        self.muzzle = (x + vira * 110 * s, y - 160 * s)
        self.efeitos = []
    def acao(self, t0, tipo, **kw):
        if tipo in ("walk", "run"):
            v = kw.get("vel", VEL_PADRAO[tipo])
            if v < VEL_MIN[tipo]:
                AVISOS.append(f"Ator {tipo} lento demais (vel={v:.0f} < {VEL_MIN[tipo]:.0f}): parece andar parado; aumente vel ou use idle")
        self.acoes.append((t0, tipo, kw)); self.acoes.sort(key=lambda a: a[0]); return self

    # ---- estado no tempo t ----
    def estado(self, t):
        x = self.x0; pose = pose_idle(t, self.seed); prev = pose; lado = self.vira; tiros = []; arremesso = None
        deitado = False; andou = 0.0; mov = None
        for i, (t0, tipo, kw) in enumerate(self.acoes):
            if t < t0: break
            dt = t - t0
            mov = None
            if tipo in ("walk", "run"):
                v = kw.get("vel", VEL_PADRAO[tipo]) * self.s
                alvo = kw.get("ate", x + 400 * lado * self.s)
                D = abs(alvo - x); sg = 1 if alvo >= x else -1
                if D > 1: lado = sg
                pos, k, dur = _trapezio(dt, D, v)
                t_prox = self.acoes[i + 1][0] if i + 1 < len(self.acoes) else None
                if t_prox is not None and t >= t_prox and t_prox - t0 < dur:      # outra ação interrompe: para onde estava
                    pos, _, _ = _trapezio(t_prox - t0, D, v)
                    x = x + sg * pos; andou += pos
                    pose = pose_gait(tipo, andou / self.s, 0.25); prev = pose; deitado = False
                    continue
                gait = pose_gait(tipo, (andou + pos) / self.s, max(k, 0.25) if dt < dur else 0.25)
                if dt < dur:
                    x = x + sg * pos
                    pose = blend(prev, gait, _sm(dt / 0.18)) if dt < 0.18 else gait
                    mov = (tipo, (andou + pos) / self.s, k)
                else:
                    x = alvo; e = dt - dur
                    assenta = dict(pose_idle(t, self.seed))
                    assenta["hy"] -= (6 if tipo == "run" else 2.5) * math.sin(min(1, e / 0.4) * math.pi)
                    assenta["tr"] += (10 if tipo == "run" else 3) * max(0, 1 - e / 0.4)
                    pose = blend(gait, assenta, _sm(e / 0.35))
                andou += pos
                deitado = False
            elif tipo == "aim":
                pose = blend(prev, pose_aim(t), _sm(dt / 0.4))
            elif tipo == "crouch":
                pose = blend(prev, pose_crouch(t), _sm(dt / 0.4))
            elif tipo == "fire":
                n = kw.get("tiros", 3); cad = kw.get("cad", 0.22)
                t_ini = t0 + (0.25 if prev.get("mira", 0) < 0.9 and not kw.get("agachado") and not deitado else 0.0)   # primeiro levanta a arma
                base = pose_crouch(t) if kw.get("agachado") else (pose_prone(t) if deitado else pose_aim(t))
                pose = blend(prev, base, _sm(dt / 0.25)) if dt < 0.25 and not deitado else dict(base)
                for j in range(n):
                    tj = t_ini + j * cad
                    if t >= tj:
                        tiros.append(tj)
                        r = max(0.0, 1 - (t - tj) / 0.15)
                        pose["tr"] -= 5 * r; pose["recuo"] = pose.get("recuo", 0) + 9 * r; pose["cab"] = pose.get("cab", 0) - 3 * r
            elif tipo == "prone":
                k = _sm(dt / 0.6); deitado = k >= 1
                if dt < 0.5: pose = pose_fall(dt / 0.5)
                else: pose = pose_prone(t)
                if dt < 0.6: x = x + 30 * self.s * lado * k
            elif tipo == "throw":
                k = dt / 0.7
                pose = pose_throw(min(1, k)) if k < 1.2 else blend(pose_throw(1), pose_idle(t, self.seed), _sm((k - 1.2) / 0.6))
                arremesso = (t0 + 0.5, kw)
            elif tipo == "point":
                pose = blend(prev, pose_point(t), _sm(dt / 0.3))
            elif tipo == "fall":
                pose = pose_fall(min(1, dt / 0.5)) if dt < 0.5 else pose_prone(t)
                if dt >= 0.5: pose = dict(pose, mira=0.0)
            elif tipo == "idle":
                pose = blend(prev, pose_idle(t, self.seed), _sm(dt / 0.3))
            prev = pose
        return x, pose, lado, tiros, arremesso, mov

    # ---- desenho ----
    def desenhar(self, d, t):
        x, pose, lado, tiros, arr, mov = self.estado(t)
        s = self.s; y = self.y
        if PES is not None and self.a > 60: PES.append((x, y, s))
        focus(-1, x, y - 110 * s, 220 * s, 240 * s)
        deit = pose.get("deit", 0) > 0.5
        if self.a > 60: sombra_chao(d, x - (lado * 50 * s if deit else 0), y + 2 * s, (90 if not deit else 260) * s, 10 * s, 60 * self.a / 255)
        fx = {}
        def desenha(dl, ox, oy):
            r = self._deitado(dl, x - ox, y - oy, pose, lado, t) if deit else self._em_pe(dl, x - ox, y - oy, pose, lado, t)
            for k, v in r.items(): fx[k] = (v[0] + ox, v[1] + oy)
            return None
        ilustrar(d, (x - 280 * s, y - 300 * s, x + 280 * s, y + 30 * s), desenha, luz=0.14, sujeira=0.12 if self.a > 200 else 0.0)
        if "boca" in fx: self.muzzle = fx["boca"]
        self._efeitos_tiro(d, t, tiros, fx, lado)
        if mov and mov[0] == "run" and self.poeira and self.a > 120:      # poeira quando o pé toca o chão
            u = mov[1] / (2 * 118.0)
            for off in (0.0, 0.5):
                q = (u + off) % 1.0
                if q < 0.12:
                    smoke(d, x + lado * (118 * 0.36 - q * 236) * s, y - 4 * s, (8 + 40 * q) * s, int(90 * (1 - q / 0.12) * mov[2]), seed=int(off * 10) + 21, col=(176, 156, 120))
        if arr:
            self._granada_voando(d, t, x, y, lado, *arr)

    # peças de desenho
    def _membro(self, d, p0, p1, w0, w1, col):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        d.polygon(P((p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                    (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)), fill=A(col, self.a))
        for (px, py), w in ((p0, w0), (p1, w1)):
            d.ellipse(P((px - w / 2, py - w / 2), (px + w / 2, py + w / 2)), fill=A(col, self.a))

    def _bota(self, d, f, sg, L, ang=0.0):
        pts = [(-7, -9), (6, -9), (8, -3), (17, -1), (18, 4), (-8, 4)]
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        rot = lambda px, py: (f[0] + sg * L(px * c - py * s_), f[1] + L(px * s_ * sg * sg + py * c))
        d.polygon(P(*[rot(*q) for q in pts]), fill=A((44, 38, 32), self.a))
        d.polygon(P(*[rot(*q) for q in ((-8, 2), (18, 2), (18, 5), (-8, 5))]), fill=A((22, 20, 18), self.a))

    def _mao(self, d, h, L):
        d.ellipse(P((h[0] - L(6), h[1] - L(6)), (h[0] + L(6), h[1] + L(6))), fill=A(self.pele, self.a))

    def _em_pe(self, d, x, y, po, lado, t):
        s = self.s; L = lambda v: v * s; sg = lado; a = self.a
        dark = tuple(max(0, c - 26) for c in self.farda); escuro2 = tuple(max(0, c - 42) for c in self.farda)
        hip = (x, y - L(po["hy"]))
        frente = lambda p: sg * p[0]
        # pernas (pé plantado + joelho por cinemática inversa)
        pernas = {}
        for nome, fxk, flk in (("T", "fTx", "fTl"), ("F", "fFx", "fFl")):
            foot = (x + sg * L(po[fxk]), y - L(TORNOZ) - L(po[flk]))
            k, f = _ik(hip, foot, L(COXA), L(CANELA), frente)
            pernas[nome] = (k, f, -min(25, po[flk] * 1.2))
        # tronco
        ang_t = 180 - sg * po["tr"]; ux, uy = math.sin(math.radians(ang_t)), math.cos(math.radians(ang_t))
        neck = (hip[0] + ux * L(TRONCO), hip[1] + uy * L(TRONCO))
        nx, ny = -uy * sg, ux * sg
        sh = (_lerp(hip[0], neck[0], 0.86) + nx * L(2), _lerp(hip[1], neck[1], 0.86) + ny * L(2))
        shT = (sh[0] - nx * L(5), sh[1] - ny * L(5))
        # arma: coronha no ombro (mira) ou baixa à frente do corpo (porte)
        arma_pts = None; mira = po.get("mira", 0.0)
        tem_arma = self.arma and self.arma != "tubo" and po.get("solta", 0) < 0.5
        tubo = self.arma == "tubo" and mira > 0.5
        if tem_arma:
            import fuzis
            ang = _lerp(-34, 0, mira) + 0.6 * po.get("recuo", 0)
            cx_ = sh[0] + sg * L(_lerp(8, 2, mira)) - sg * L(po.get("recuo", 0)); cy_ = sh[1] + L(_lerp(16, 3, mira))
            arma_pts = ("fz", cx_, cy_, ang)
        maoF = maoT = None
        if arma_pts:
            _, fp = fuzis.fuzil_pontos(arma_pts[1], arma_pts[2], sg, s, self.arma, arma_pts[3])
            maoF, maoT = fp["punho"], fp["guarda"]
            shT = (sh[0] + sg * L(7), sh[1] + L(2))      # ombro de apoio gira para a frente ao segurar a arma
        elif tubo:
            tc = (sh[0] + sg * L(6), sh[1] - L(2))
            maoF = (tc[0] + sg * L(34), tc[1] + L(20)); maoT = (tc[0] + sg * L(62), tc[1] + L(10))
        baixo = lambda p: p[1] - sg * p[0] * 0.15
        # 1) perna de trás
        k, f, ab = pernas["T"]
        self._membro(d, hip, k, L(17), L(13), dark); self._membro(d, k, f, L(13), L(10), dark); self._bota(d, f, sg, L, ab)
        # 2) mochila
        if self.mochila:
            c0 = (_lerp(hip[0], neck[0], 0.55) - nx * L(21), _lerp(hip[1], neck[1], 0.55) - ny * L(21))
            pts = [(c0[0] + ux * L(dy) + nx * L(dx), c0[1] + uy * L(dy) + ny * L(dx)) for dx, dy in ((-11, -27), (9, -27), (9, 25), (-11, 25))]
            d.polygon(P(*pts), fill=A((92, 84, 60), a))
            d.line(P(pts[0], pts[1]), fill=A((70, 64, 46), a), width=max(1, int(L(4) * S)))
            d.rectangle(P((pts[0][0] + (pts[3][0] - pts[0][0]) * 0.55 - L(4), pts[0][1] + (pts[3][1] - pts[0][1]) * 0.55 - L(4)),
                          (pts[0][0] + (pts[3][0] - pts[0][0]) * 0.55 + L(4), pts[0][1] + (pts[3][1] - pts[0][1]) * 0.55 + L(4))), fill=A((70, 64, 46), a))
        # 3) braço de trás
        if maoT: e, hT = _ik(shT, maoT, L(BRACO), L(ANTEB), baixo)
        else: e = _fk(shT, sg * po["aT"], L(BRACO)); hT = _fk(e, sg * po["eT"], L(ANTEB))
        self._membro(d, shT, e, L(12), L(10), dark); self._membro(d, e, hT, L(10), L(8), dark); self._mao(d, hT, L)
        # 4) tronco
        tor = [(hip[0] - nx * L(14), hip[1] - ny * L(14)), (hip[0] + nx * L(13), hip[1] + ny * L(13)),
               (neck[0] + nx * L(14), neck[1] + ny * L(14)), (neck[0] - nx * L(16), neck[1] - ny * L(16))]
        d.polygon(P(*tor), fill=A(self.farda, a))
        if self.colete:
            ves = [(_lerp(tor[0][0], tor[3][0], 0.22), _lerp(tor[0][1], tor[3][1], 0.22)), (_lerp(tor[1][0], tor[2][0], 0.22), _lerp(tor[1][1], tor[2][1], 0.22)),
                   (_lerp(tor[1][0], tor[2][0], 0.9), _lerp(tor[1][1], tor[2][1], 0.9)), (_lerp(tor[0][0], tor[3][0], 0.9), _lerp(tor[0][1], tor[3][1], 0.9))]
            d.polygon(P(*ves), fill=A(escuro2, a))
            for j in range(2):
                c = (_lerp(hip[0], neck[0], 0.32) + nx * L(9) + ux * L(j * 12), _lerp(hip[1], neck[1], 0.32) + ny * L(9) + uy * L(j * 12))
                d.rectangle(P((c[0] - L(5), c[1] - L(6)), (c[0] + L(5), c[1] + L(6))), fill=A(dark, a))
        bc = (_lerp(hip[0], neck[0], 0.08), _lerp(hip[1], neck[1], 0.08))
        d.line(P((bc[0] - nx * L(14), bc[1] - ny * L(14)), (bc[0] + nx * L(13), bc[1] + ny * L(13))), fill=A((48, 44, 36), a), width=max(1, int(L(5) * S)))
        # 5) perna da frente
        k, f, ab = pernas["F"]
        self._membro(d, hip, k, L(17), L(13), self.farda); self._membro(d, k, f, L(13), L(10), self.farda); self._bota(d, f, sg, L, ab)
        # 6) cabeça
        cab = po.get("cab", 0.0)
        hc = (neck[0] + sg * L(4) + sg * L(cab * 0.25), neck[1] - L(18) + L(abs(cab) * 0.15))
        d.line(P(neck, hc), fill=A(self.pele, a), width=max(1, int(L(11) * S)))
        d.ellipse(P((hc[0] - L(15), hc[1] - L(17)), (hc[0] + L(16), hc[1] + L(15))), fill=A(self.pele, a))
        d.ellipse(P((hc[0] - sg * L(4) - L(3.5), hc[1] - L(2)), (hc[0] - sg * L(4) + L(3.5), hc[1] + L(5))), fill=A(tuple(int(v * 0.85) for v in self.pele), a))
        d.polygon(P((hc[0] + sg * L(15), hc[1] - L(2)), (hc[0] + sg * L(20), hc[1] + L(4)), (hc[0] + sg * L(15), hc[1] + L(6))), fill=A(self.pele, a))
        ex_, ey_ = hc[0] + sg * L(9), hc[1] - L(3) + L(cab * 0.12)
        d.ellipse(P((ex_ - L(2.2), ey_ - L(2.2)), (ex_ + L(2.2), ey_ + L(2.2))), fill=A((30, 26, 24), a))
        d.line(P((ex_ - sg * L(3), ey_ - L(5)), (ex_ + sg * L(4), ey_ - L(6))), fill=A((60, 44, 34), a), width=max(1, int(L(2) * S)))
        if self.capacete:
            d.chord(P((hc[0] - L(21), hc[1] - L(26)), (hc[0] + L(21), hc[1] + L(12))), 180, 360, fill=A(OLIVE2, a))
            d.rectangle(P((hc[0] - L(23), hc[1] - L(9)), (hc[0] + L(23), hc[1] - L(5))), fill=A(OLIVE2, a))
            d.line(P((hc[0] - L(17), hc[1] - L(14)), (hc[0] + L(17), hc[1] - L(14))), fill=A((60, 70, 44), a), width=max(1, int(L(3) * S)))
        else:
            d.chord(P((hc[0] - L(16), hc[1] - L(19)), (hc[0] + L(17), hc[1] + L(4))), 180, 360, fill=A((54, 40, 30), a))
        out = {}
        # 7) arma
        if arma_pts:
            import fuzis
            r = fuzis.fuzil_pose(d, arma_pts[1], arma_pts[2], sg, s, self.arma, arma_pts[3], a)
            out = {"boca": r["boca"], "porta": r["porta"]}
            self._mao(d, hT, L)
        elif tubo:
            pts = lambda *pp: P(*[(tc[0] + sg * L(px), tc[1] + L(py)) for px, py in pp])
            d.polygon(pts((-70, -9), (90, -9), (90, 9), (-70, 9)), fill=A((76, 90, 56), a))
            d.polygon(pts((10, -17), (32, -17), (32, -9), (10, -9)), fill=A(DARK, a))
            d.polygon(pts((30, 9), (38, 9), (38, 24), (30, 24)), fill=A(DARK, a))
            for px in (-72, 82): d.polygon(pts((px, -10), (px + 10, -10), (px + 10, 10), (px, 10)), fill=A((60, 72, 44), a))
            d.polygon(pts((58, 9), (64, 9), (64, 18), (58, 18)), fill=A(DARK, a))
            out = {"boca": (tc[0] + sg * L(90), tc[1]), "tras": (tc[0] - sg * L(70), tc[1])}
            self._mao(d, hT, L)
        elif self.arma:            # tubo nas costas / arma a tiracolo
            d.line(P((sh[0] - sg * L(18), sh[1] - L(8)), (hip[0] + sg * L(14), hip[1] + L(12))), fill=A(DARK, a), width=max(1, int(L(6) * S)))
        # 8) braço da frente (por cima da arma)
        if maoF: e, hF = _ik(sh, maoF, L(BRACO), L(ANTEB), baixo)
        else: e = _fk(sh, sg * po["aF"], L(BRACO)); hF = _fk(e, sg * po["eF"], L(ANTEB))
        self._membro(d, sh, e, L(13), L(11), self.farda); self._membro(d, e, hF, L(11), L(9), self.farda); self._mao(d, hF, L)
        out["mao"] = hF
        return out

    def _efeitos_tiro(self, d, t, tiros, fx, sg):
        s = self.s; L = lambda v: v * s
        if "boca" not in fx: return
        mx, my = fx["boca"]
        for tj in tiros:
            age = t - tj
            if self.arma == "tubo":
                bx, by = fx.get("tras", (mx, my))
                if 0 <= age < 1.2:
                    smoke(d, bx - sg * L(20 + 120 * age), by, L(16 + 50 * age), int(170 * (1 - age / 1.2)), seed=int(tj * 100) % 50, col=(200, 200, 205))
                if 0 <= age < 0.12: glow(d, bx, by, L(40), 220)
                continue
            if 0 <= age < 0.07:
                starburst(d, mx + sg * L(10), my, L(24), 240, (255, 220, 130), 8); glow(d, mx, my, L(44), 210)
            if 0 <= age < 0.9 and "porta" in fx:
                ex, ey = fx["porta"]
                cx = ex - sg * L(70) * age; cy = ey - L(160) * age + L(440) * age * age
                ang = age * 25; ca, sa = math.cos(ang), math.sin(ang)
                d.polygon(P(*[(cx + L(px) * ca - L(py) * sa, cy + L(px) * sa + L(py) * ca) for px, py in ((-3.5, -1.5), (3.5, -1.5), (3.5, 1.5), (-3.5, 1.5))]), fill=A(BRASS, 255))
            if 0 <= age < 0.6:
                smoke(d, mx + sg * L(20 + 40 * age), my - L(10 + 30 * age), L(10 + 25 * age), int(120 * (1 - age / 0.6)), seed=int(tj * 100) % 50)

    def _deitado(self, d, x, y, po, lado, t):
        """deitado atirando: corpo no chão, cotovelos apoiados, coronha no ombro"""
        s = self.s; L = lambda v: v * s; sg = lado; b = po.get("hy", 0.0); a = self.a
        dark = tuple(max(0, c - 26) for c in self.farda); escuro2 = tuple(max(0, c - 42) for c in self.farda)
        hip = (x - sg * L(70), y - L(14)); sh = (x + sg * L(18), y - L(24) + b)
        # pernas abertas para trás (a de trás mais escura)
        for col, dy, ab in ((dark, -2, 6), (self.farda, 0, -4)):
            kn = (hip[0] - sg * L(44), y - L(9) + L(dy)); ft = (kn[0] - sg * L(42), y - L(8) + L(ab))
            self._membro(d, hip, kn, L(17), L(14), col); self._membro(d, kn, ft, L(13), L(11), col)
            d.polygon(P((ft[0], ft[1] - L(7)), (ft[0] - sg * L(8), ft[1] - L(16)), (ft[0] - sg * L(14), ft[1] - L(12)), (ft[0] - sg * L(8), ft[1] + L(3))), fill=A((44, 38, 32), a))
        if self.mochila:
            c0 = _lerp(hip[0], sh[0], 0.45)
            d.rounded_rectangle(P((min(c0 - sg * L(30), c0 + sg * L(26)), y - L(46) + b), (max(c0 - sg * L(30), c0 + sg * L(26)), y - L(26) + b)), int(L(6) * S), fill=A((92, 84, 60), a))
        self._membro(d, hip, sh, L(28), L(32), self.farda)
        mid = (_lerp(hip[0], sh[0], 0.55), _lerp(hip[1], sh[1], 0.55))
        d.ellipse(P((mid[0] - L(16), mid[1] - L(14)), (mid[0] + L(16), mid[1] + L(12))), fill=A(escuro2, a))
        hc = (sh[0] + sg * L(20), y - L(40) + b)
        d.line(P(sh, hc), fill=A(self.pele, a), width=max(1, int(L(11) * S)))
        d.ellipse(P((hc[0] - L(15), hc[1] - L(16)), (hc[0] + L(16), hc[1] + L(15))), fill=A(self.pele, a))
        ex_, ey_ = hc[0] + sg * L(9), hc[1] - L(2)
        d.ellipse(P((ex_ - L(2.2), ey_ - L(2.2)), (ex_ + L(2.2), ey_ + L(2.2))), fill=A((30, 26, 24), a))
        if self.capacete:
            d.chord(P((hc[0] - L(21), hc[1] - L(25)), (hc[0] + L(21), hc[1] + L(13))), 180, 360, fill=A(OLIVE2, a))
            d.rectangle(P((hc[0] - L(23), hc[1] - L(8)), (hc[0] + L(23), hc[1] - L(4))), fill=A(OLIVE2, a))
        out = {}
        cot = (sh[0] + sg * L(26), y - L(4)); cot2 = (sh[0] + sg * L(46), y - L(4))
        if self.arma and self.arma in __import__("fuzis").MODELOS:
            import fuzis
            r = fuzis.fuzil_pose(d, sh[0] + sg * L(4), sh[1] - L(10) - L(po.get("recuo", 0) * 0.3), sg, s, self.arma, 2 + 0.5 * po.get("recuo", 0), a)
            for c_, mao in ((cot2, r["guarda"]), (cot, r["punho"])):
                self._membro(d, sh, c_, L(12), L(10), self.farda); self._membro(d, c_, mao, L(10), L(8), self.farda); self._mao(d, mao, L)
            out = {"boca": r["boca"], "porta": r["porta"]}
        else:
            self._membro(d, sh, cot, L(12), L(10), self.farda); self._membro(d, cot, (cot[0] + sg * L(26), y - L(10)), L(10), L(8), self.farda)
        return out

    def _granada_voando(self, d, t, x, y, lado, t_solta, kw):
        dt = t - t_solta
        if dt < 0: return
        alvo = kw.get("ate", x + 420 * lado); dur = kw.get("dur", 1.1); s = self.s
        k = min(1.0, dt / dur)
        gx = _lerp(x + lado * 30 * s, alvo, k); gy = _lerp(y - 210 * s, y - 10, k) - 260 * s * 4 * k * (1 - k)
        if k < 1:
            p = dt * 12
            d.ellipse(P((gx - 9 * s, gy - 11 * s), (gx + 9 * s, gy + 11 * s)), fill=A((84, 96, 60), 255))
            d.line(P((gx, gy - 11 * s), (gx + 8 * s * math.cos(p), gy - 11 * s + 8 * s * math.sin(p))), fill=A((150, 150, 150), 255), width=max(1, int(2 * S * s)))
        elif kw.get("explode", True):
            e = dt - dur
            if e < 0.15: starburst(d, alvo, y - 20, 80 * s, 240)
            if e < 2.5: smoke(d, alvo, y - 40 - 30 * e, (50 + 60 * min(1, e)) * s, int(200 * max(0, 1 - e / 2.5)), seed=9)
            if e < 0.5: fragments(d, alvo, y - 30, (60 + 500 * e) * s, int(255 * (1 - e / 0.5)), 26)

# ---------- objetos em movimento ----------
def mover(t, t0, dur, a, b, curva=_sm):
    """interpola posição (x,y) de a até b entre t0 e t0+dur"""
    k = curva((t - t0) / dur) if dur > 0 else float(t >= t0)
    return (_lerp(a[0], b[0], k), _lerp(a[1], b[1], k))

def projetil_voando(d, t, t0, x0, y, x1, vel=1400, s=1.0):
    """projétil saindo de x0 até x1 a 'vel' px/s, com rastro"""
    if t < t0: return
    x = x0 + (t - t0) * vel * (1 if x1 > x0 else -1)
    if (x1 > x0 and x > x1 + 50) or (x1 < x0 and x < x1 - 50): return
    bullet(d, x, y, s, trail=0.7)
