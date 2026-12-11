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
O personagem guarda posição/pose entre ações; transições entre poses são suaves.
"""
import math
from kit import *

def _lerp(a, b, k): return a + (b - a) * k
def _sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# pose = ângulos em graus (0 = apontando para baixo; positivo = para a frente/direita)
#  tronco(inclinação), coxaF, canelaF, coxaT, canelaT, bracoF, anteF, bracoT, anteT, altura(quadril), deitado(0..1)
BASE = dict(tronco=0, coxaF=4, canelaF=0, coxaT=-4, canelaT=0, bracoF=8, anteF=10, bracoT=-6, anteT=8, alt=0.0, deit=0.0, arma=0.0)

def pose_idle(t):
    b = math.sin(t * 2.2)
    return dict(BASE, tronco=1.5 * b, bracoF=8 + 2 * b, bracoT=-6 - 2 * b)

def pose_walk(t, speed=1.0):
    ph = t * 2 * math.pi * 1.6 * speed; s_ = math.sin(ph)
    return dict(BASE, tronco=4, coxaF=26 * s_, canelaF=max(0, -30 * math.sin(ph - 0.9)) + 4,
                coxaT=-26 * s_, canelaT=max(0, 30 * math.sin(ph - 0.9)) + 4,
                bracoF=-22 * s_, anteF=18, bracoT=22 * s_, anteT=18, alt=abs(math.cos(ph)) * 3)

def pose_run(t, speed=1.0):
    ph = t * 2 * math.pi * 2.6 * speed; s_ = math.sin(ph)
    return dict(BASE, tronco=16, coxaF=42 * s_ + 8, canelaF=max(0, -70 * math.sin(ph - 0.8)) + 10,
                coxaT=-42 * s_ + 8, canelaT=max(0, 70 * math.sin(ph - 0.8)) + 10,
                bracoF=-45 * s_, anteF=80, bracoT=45 * s_, anteT=80, alt=abs(math.cos(ph)) * 8)

def pose_aim(t):
    b = math.sin(t * 2.0)
    return dict(BASE, tronco=-3, coxaF=14, canelaF=0, coxaT=-12, canelaT=0, bracoF=82, anteF=92, bracoT=70, anteT=100,
                alt=0.5 * b, arma=1.0)

def pose_crouch(t):
    return dict(BASE, tronco=10, coxaF=80, canelaF=-10, coxaT=20, canelaT=-90, bracoF=80, anteF=92, bracoT=70, anteT=100, alt=-38, arma=1.0)

def pose_throw(k):
    """k 0..1: braço vai de trás (carga) para a frente (soltura)"""
    ang = _lerp(-150, 60, _sm(k))
    return dict(BASE, tronco=_lerp(-10, 18, _sm(k)), coxaF=18, coxaT=-18, bracoF=ang, anteF=ang + 20, bracoT=30, anteT=40)

def pose_point(t):
    return dict(BASE, bracoF=95, anteF=95, bracoT=-5, anteT=10)

def pose_prone(t):
    b = math.sin(t * 2.0)
    return dict(BASE, deit=1.0, arma=1.0, alt=0.3 * b)

def pose_fall(k):
    return dict(BASE, tronco=_lerp(0, 75, _sm(k)), coxaF=_lerp(0, 30, k), coxaT=_lerp(0, -10, k), bracoF=_lerp(8, -60, k), bracoT=_lerp(-6, -80, k), alt=_lerp(0, -60, _sm(k)))

def blend(p1, p2, k):
    return {key: _lerp(p1.get(key, 0.0), p2.get(key, 0.0), k) for key in set(p1) | set(p2)}

class Ator:
    def __init__(self, x, y, s=1.0, farda=OLIVE, capacete=True, arma="fuzil", vira=1, pele=SKIN, a=255):
        self.x0, self.y, self.s, self.farda, self.capacete, self.arma, self.vira, self.pele, self.a = x, y, s, farda, capacete, arma, vira, pele, a
        self.acoes = []          # (t0, tipo, params)
        self.muzzle = (x + vira * 110 * s, y - 160 * s)   # atualizado ao desenhar a arma
        self.efeitos = []        # projéteis/granadas soltos no mundo
    def acao(self, t0, tipo, **kw):
        self.acoes.append((t0, tipo, kw)); self.acoes.sort(key=lambda a: a[0]); return self

    # ---- estado no tempo t: posição x, pose, eventos de tiro ----
    def estado(self, t):
        x = self.x0; pose = pose_idle(t); prev = pose; tprev = -1e9; lado = self.vira; tiros = []; arremesso = None; deitado = False
        for i, (t0, tipo, kw) in enumerate(self.acoes):
            if t < t0: break
            t1 = self.acoes[i + 1][0] if i + 1 < len(self.acoes) else 1e9
            dt = t - t0
            if tipo in ("walk", "run"):
                vel = kw.get("vel", 140 if tipo == "walk" else 330) * self.s
                alvo = kw.get("ate", x + 400 * lado)
                dist = abs(alvo - x); dur = dist / vel if vel else 0
                lado = 1 if alvo >= x else -1
                if dt < dur:
                    x = x + (alvo - x) * (dt / dur); pose = (pose_walk if tipo == "walk" else pose_run)(dt)
                else:
                    x = alvo; pose = blend(pose_walk(dur) if tipo == "walk" else pose_run(dur), pose_idle(t), _sm((dt - dur) / 0.3))
                deitado = False
            elif tipo == "aim":
                pose = blend(prev, pose_aim(t), _sm(dt / 0.35))
            elif tipo == "crouch":
                pose = blend(prev, pose_crouch(t), _sm(dt / 0.35))
            elif tipo == "fire":
                n = kw.get("tiros", 3); cad = kw.get("cad", 0.22)
                base = pose_crouch(t) if kw.get("agachado") else (pose_prone(t) if deitado else pose_aim(t))
                pose = dict(base)
                for j in range(n):
                    tj = t0 + j * cad
                    if t >= tj:
                        tiros.append(tj)
                        r = max(0.0, 1 - (t - tj) / 0.12)
                        pose["tronco"] = pose["tronco"] - 6 * r; pose["recuo"] = pose.get("recuo", 0) + 9 * r
            elif tipo == "prone":
                k = _sm(dt / 0.6); deitado = k >= 1
                pose = blend(pose_fall(min(1, dt / 0.45)), pose_prone(t), _sm((dt - 0.35) / 0.3)) if dt < 0.65 else pose_prone(t)
                if dt < 0.6: x = x + 30 * self.s * lado * k
            elif tipo == "throw":
                k = dt / 0.55
                pose = pose_throw(min(1, k)) if k < 1.3 else blend(pose_throw(1), pose_idle(t), _sm((k - 1.3) / 0.6))
                arremesso = (t0 + 0.4, kw)
            elif tipo == "point":
                pose = blend(prev, pose_point(t), _sm(dt / 0.3))
            elif tipo == "fall":
                pose = pose_fall(min(1, dt / 0.5)) if dt < 0.5 else blend(pose_fall(1), pose_prone(t), _sm((dt - 0.5) / 0.3))
            elif tipo == "idle":
                pose = blend(prev, pose_idle(t), _sm(dt / 0.3))
            prev = pose
        return x, pose, lado, tiros, arremesso

    # ---- desenho ----
    def desenhar(self, d, t):
        x, pose, lado, tiros, arr = self.estado(t)
        s = self.s; a = self.a; y = self.y
        focus(-1, x, y - 110 * s, 220 * s, 240 * s)
        if pose.get("deit", 0) > 0.5:
            self._deitado(d, x, y, pose, lado, t, tiros)
        else:
            self._em_pe(d, x, y, pose, lado, t, tiros)
        if arr:
            self._granada_voando(d, t, x, y, lado, *arr)

    def _seg(self, d, p0, ang, L, w, col):
        x1 = p0[0] + math.sin(math.radians(ang)) * L; y1 = p0[1] + math.cos(math.radians(ang)) * L
        d.line(P(p0, (x1, y1)), fill=A(col, self.a), width=int(w * S)); r = w / 2
        d.ellipse(P((x1 - r, y1 - r), (x1 + r, y1 + r)), fill=A(col, self.a))
        return (x1, y1)

    def _em_pe(self, d, x, y, po, lado, t, tiros):
        s = self.s; L = lambda v: v * s; sg = lado
        hip = (x, y - L(92) - L(po["alt"]))
        dark = tuple(max(0, c - 22) for c in self.farda); boot = (40, 36, 30)
        # perna de trás
        k = self._seg(d, hip, sg * po["coxaT"], L(46), L(15), dark); f = self._seg(d, k, sg * (po["coxaT"] - po["canelaT"]), L(44), L(13), dark)
        d.rounded_rectangle(P((f[0] - L(6), f[1] - L(6)), (f[0] + sg * L(14) if sg > 0 else f[0] + L(6), f[1] + L(4))) if sg > 0 else P((f[0] - L(14), f[1] - L(6)), (f[0] + L(6), f[1] + L(4))), int(L(3) * S), fill=A(boot, self.a))
        # tronco
        ang_t = 180 - sg * po["tronco"]
        neck = (hip[0] + math.sin(math.radians(ang_t)) * L(84), hip[1] + math.cos(math.radians(ang_t)) * L(84))
        sh = (_lerp(hip[0], neck[0], 0.88), _lerp(hip[1], neck[1], 0.88))
        # braço de trás
        e = self._seg(d, sh, sg * po["bracoT"], L(36), L(12), dark); self._seg(d, e, sg * po["anteT"], L(34), L(11), dark)
        d.line(P(hip, neck), fill=A(self.farda, self.a), width=int(L(34) * S))
        # perna da frente
        k = self._seg(d, hip, sg * po["coxaF"], L(46), L(15), self.farda); f = self._seg(d, k, sg * (po["coxaF"] - po["canelaF"]), L(44), L(13), self.farda)
        d.rounded_rectangle(P((f[0] - L(6), f[1] - L(6)), (f[0] + L(14), f[1] + L(4))) if sg > 0 else P((f[0] - L(14), f[1] - L(6)), (f[0] + L(6), f[1] + L(4))), int(L(3) * S), fill=A(boot, self.a))
        # cabeça
        hc = (neck[0] + sg * L(3), neck[1] - L(20))
        d.ellipse(P((hc[0] - L(17), hc[1] - L(17)), (hc[0] + L(17), hc[1] + L(17))), fill=A(self.pele, self.a))
        if self.capacete:
            d.chord(P((hc[0] - L(21), hc[1] - L(25)), (hc[0] + L(21), hc[1] + L(13))), 180, 360, fill=A(OLIVE2, self.a))
            d.rectangle(P((hc[0] - L(23), hc[1] - L(8)), (hc[0] + L(23), hc[1] - L(4))), fill=A(OLIVE2, self.a))
        # braço da frente + arma
        e = self._seg(d, sh, sg * po["bracoF"], L(36), L(12), self.farda); hnd = self._seg(d, e, sg * po["anteF"], L(34), L(11), self.farda)
        d.ellipse(P((hnd[0] - L(6), hnd[1] - L(6)), (hnd[0] + L(6), hnd[1] + L(6))), fill=A(self.pele, self.a))
        if self.arma and po.get("arma", 0) > 0.5:
            rc = po.get("recuo", 0)
            self._fuzil(d, hnd[0] - sg * L(rc) , hnd[1] - L(4), sg, t, tiros)
        elif self.arma:
            # fuzil a tiracolo (diagonal nas costas)
            d.line(P((sh[0] - sg * L(14), sh[1] - L(6)), (hip[0] + sg * L(16), hip[1] + L(10))), fill=A(DARK, self.a), width=int(L(6) * S))

    def _fuzil(self, d, x, y, sg, t, tiros):
        s = self.s; L = lambda v: v * s
        bx = x - sg * L(60)
        pts = lambda *pp: P(*[(bx + sg * px * s, y + py * s) for px, py in pp])
        if self.arma == "tubo":      # lançador no ombro (antitanque / antiaéreo portátil)
            yy = -14
            d.polygon(pts((-10, yy - 9), (150, yy - 9), (150, yy + 9), (-10, yy + 9)), fill=A((76, 90, 56), self.a))
            d.polygon(pts((40, yy - 17), (62, yy - 17), (62, yy - 9), (40, yy - 9)), fill=A(DARK, self.a))
            d.polygon(pts((60, yy + 9), (68, yy + 9), (68, yy + 24), (60, yy + 24)), fill=A(DARK, self.a))
            self.muzzle = (bx + sg * L(150), y + L(yy))
            for tj in tiros:
                age = t - tj
                if 0 <= age < 1.2:   # jato de trás do tubo
                    smoke(d, bx - sg * L(20 + 120 * age), y + L(yy), L(16 + 50 * age), int(170 * (1 - age / 1.2)), seed=int(tj * 100) % 50, col=(200, 200, 205))
                if 0 <= age < 0.12: glow(d, bx - sg * L(14), y + L(yy), L(40), 220)
            return
        import fuzis
        if self.arma in fuzis.MODELOS:     # fuzil de um modelo específico (fuzis.py)
            (mx, my), (ex, ey) = fuzis.fuzil_mao(d, x, y, sg, s, self.arma, self.a)
            ex -= sg * L(10)
        else:
            d.polygon(pts((0, -4), (30, -6), (34, 8), (2, 16)), fill=A((110, 75, 45), self.a))
            d.polygon(pts((30, -8), (90, -8), (90, 6), (30, 6)), fill=A(DARK, self.a))
            d.polygon(pts((90, -3), (150, -3), (150, 2), (90, 2)), fill=A(DARK, self.a))
            d.polygon(pts((55, 6), (66, 6), (70, 26), (60, 27)), fill=A(DARK, self.a))
            mx, my = bx + sg * L(152), y
            ex, ey = bx + sg * L(70), y - L(10)
        for tj in tiros:
            age = t - tj
            if 0 <= age < 0.07:
                starburst(d, mx + sg * L(10), my, L(22), 240, (255, 220, 130), 8); glow(d, mx, my, L(40), 200)
            if 0 <= age < 0.9:   # cápsula ejetada em parábola
                cx = ex - sg * L(60) * age; cy = ey - L(150) * age + L(420) * age * age
                d.rectangle(P((cx - L(3), cy - L(1.5)), (cx + L(3), cy + L(1.5))), fill=A(BRASS, 255))
            if 0 <= age < 0.6:   # fumaça na boca do cano
                smoke(d, mx + sg * L(20 + 40 * age), my - L(10 + 30 * age), L(10 + 25 * age), int(120 * (1 - age / 0.6)), seed=int(tj * 100) % 50)
        self.muzzle = (mx, my)

    def _deitado(self, d, x, y, po, lado, t, tiros):
        s = self.s; L = lambda v: v * s; sg = lado; b = po["alt"]
        d.rounded_rectangle(P((x - sg * L(150) if sg > 0 else x - L(40), y - L(26) + b), (x - L(40) if sg > 0 else x + L(150), y + b)), int(L(10) * S), fill=A(self.farda, self.a))
        lx0, lx1 = (x - L(215), x - L(150)) if sg > 0 else (x + L(150), x + L(215))
        d.rounded_rectangle(P((lx0, y - L(18)), (lx1, y - L(2))), int(L(7) * S), fill=A(tuple(max(0, c - 22) for c in self.farda), self.a))
        hc = (x - sg * L(27), y - L(29) + b)
        d.ellipse(P((hc[0] - L(17), hc[1] - L(17)), (hc[0] + L(17), hc[1] + L(17))), fill=A(self.pele, self.a))
        if self.capacete: d.chord(P((hc[0] - L(21), hc[1] - L(23)), (hc[0] + L(21), hc[1] + L(15))), 180, 360, fill=A(OLIVE2, self.a))
        if self.arma: self._fuzil(d, x + sg * L(20), y - L(22) + b, sg, t, tiros)

    def _granada_voando(self, d, t, x, y, lado, t_solta, kw):
        dt = t - t_solta
        if dt < 0: return
        alvo = kw.get("ate", x + 420 * lado); dur = kw.get("dur", 1.1); s = self.s
        k = min(1.0, dt / dur)
        gx = _lerp(x + lado * 30 * s, alvo, k); gy = _lerp(y - 210 * s, y - 10, k) - 260 * s * 4 * k * (1 - k)
        if k < 1:
            d.ellipse(P((gx - 9 * s, gy - 11 * s), (gx + 9 * s, gy + 11 * s)), fill=A((84, 96, 60), 255))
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
