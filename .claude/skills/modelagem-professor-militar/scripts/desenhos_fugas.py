"""Desenhos e ações do vídeo "As fugas mais impossíveis da guerra" (quadro branco dinâmico).
Física: túnel fica DEBAIXO da linha do chão; quem anda pisa no chão, no gelo ou no morro; barco flutua na água;
o planador desce planando (nunca sobe sozinho); quem pula do trem cai no chão e rola."""
import math, random
from PIL import Image
import quadro as Q
from quadro import Pen, Sprite, TINTA, VERM, VERM2, ROT, PELE, com_rotulo
from quadro_acao import Dyn, ease, ease_io
import atores as AT

TERRA = (150, 150, 140); AREIA = (226, 196, 110); MADEIRA = (160, 112, 64); MAD2 = (120, 82, 46)
CEU_NOITE = (40, 48, 82); AGUA = (120, 160, 200, 230); AGUA2 = (60, 100, 150); GELO = (232, 242, 250); NEVE = (246, 248, 252)
CLARO = (236, 236, 242)

def _r(sp, rot): return com_rotulo(sp, rot) if rot else sp

def _claro(sp, cor=CLARO):
    """boneco preto vira silhueta clara (para cenas de noite)"""
    a = sp.img.getchannel("A"); novo = Image.new("RGBA", sp.img.size, cor + (255,)); novo.putalpha(a)
    return Sprite(novo, sp.ax, sp.ay, sp.kind)

def _anda_ps(fi, corre=False):
    """pose do ciclo de caminhada (mesma conta do atores.ator)"""
    passo = 40 if corre else 26; lift = 26 if corre else 13; sw = math.sin(fi)
    ps = dict(AT.BASE)
    ps["pe"] = (-8 + passo * sw, -lift * max(0, math.cos(fi))); ps["pd"] = (8 - passo * sw, -lift * max(0, -math.cos(fi)))
    if corre: ps.update(me=(-26 * sw - 4, 34), md=(26 * sw + 4, 34), inc=12, by=-4 * abs(math.sin(fi)))
    else: ps.update(me=(-24 * sw - 10, 64), md=(24 * sw + 10, 64), by=-3 * abs(math.sin(fi)))
    return ps

def _boneco(ps, s=0.5, chapeu=None, cor=None, expr="serio", vira=1, ang=0.0):
    q = Pen(560 * s + 160, 560 * s + 80, (560 * s + 160) / 2, 560 * s - 10)
    AT.desenha(q, 0, s, chapeu, cor, expr, ps, vira)
    sp = q.sprite("boneco")
    if ang:
        r = Pen(560 * s + 300, 560 * s + 300, (560 * s + 300) / 2, (560 * s + 300) / 2 + 60); r.paste(sp, 0, 0, ang); sp = r.sprite("boneco")
    return sp

def _solo(p, x0, x1, prof=300, topo=26):
    """chão em corte: faixa cinza (terra da superfície) e areia amarela por baixo"""
    p.rect(x0, 0, x1, topo, TERRA, None); p.rect(x0, topo, x1, prof, AREIA, None)
    p.line([(x0, 0), (x1, 0)], 2.4, (90, 90, 84), cap=False)

def _cerca(p, x, h=120, n=1):
    for k in range(n):
        xx = x + k * 26; p.line([(xx, 0), (xx, -h)], 3, MAD2)
    for j in range(5):
        y = -16 - j * (h - 20) / 4
        p.line([(x - 40, y), (x + 40 + (n - 1) * 26, y)], 1.4, (80, 80, 80))
        for i in range(6):
            xx = x - 34 + i * 14 + (n - 1) * 26 * i / 6; p.line([(xx - 4, y - 4), (xx + 4, y + 4)], 1.2, (80, 80, 80)); p.line([(xx - 4, y + 4), (xx + 4, y - 4)], 1.2, (80, 80, 80))

def _barracao(p, x, w=150):
    """barracão sobre estacas (os alemães olhavam por baixo)"""
    p.rect(x - w / 2, -118, x + w / 2, -38, (196, 170, 130), TINTA, 2)
    p.poly([(x - w / 2 - 12, -118), (x, -160), (x + w / 2 + 12, -118)], (130, 90, 70), TINTA, 2)
    for xx in (x - w / 2 + 8, x - w / 6, x + w / 6, x + w / 2 - 8): p.line([(xx, -38), (xx, 0)], 3, MAD2)
    p.rect(x - 22, -96, x + 2, -70, (190, 220, 235), TINTA, 1.4)

def _arvore(p, x, h=110, cor=(70, 120, 70)):
    p.line([(x, 0), (x, -h * 0.4)], 4, MAD2)
    p.poly([(x - h * 0.3, -h * 0.3), (x, -h), (x + h * 0.3, -h * 0.3)], cor, TINTA, 1.6)

# ------------------------------------------------------------------ túnel em corte (com carrinho, luz e bomba de ar)
def tunel_corte(rot=None, prof=230, comp=620, carrinho=True, bomba=True, luz=True, mic=False, cotas=False, per=3.2):
    def fn(tl, m):
        p = Pen(comp + 320, prof + 310, 150, 190)
        _solo(p, -140, comp + 160, prof + 50)
        _barracao(p, 0)
        # poço e túnel
        p.rect(-16, 0, 16, prof + 30, (70, 54, 36), None)
        p.rect(-16, prof - 10, comp, prof + 30, (70, 54, 36), None)
        for x in range(10, comp, 38): p.line([(x, prof - 10), (x, prof + 30)], 3, MADEIRA)          # tábuas de cama escorando
        p.line([(-16, prof - 10), (comp, prof - 10)], 3, MADEIRA, cap=False)
        p.line([(0, prof + 26), (comp - 6, prof + 26)], 1.6, (200, 200, 200), cap=False)            # trilho
        for y in range(10, prof - 10, 26): p.line([(-12, y), (12, y)], 2, MADEIRA)                    # escada
        if luz:
            p.line([(0, prof - 6), (comp, prof - 6)], 1, (40, 40, 40), cap=False)
            for x in range(60, comp, 120): p.circ(x, prof - 2, 4, (255, 230, 120), (120, 100, 40), 1)
        if bomba:
            k = 0.5 + 0.5 * math.sin(tl * 7)
            p.rect(26, prof + 10 - 22 * k, 60, prof + 28, (130, 150, 170), TINTA, 1.4, 3)           # fole feito de saco de roupa
            for j in range(3): p.line([(26, prof + 26 - j * 7 * k), (60, prof + 26 - j * 7 * k)], 1, (60, 60, 60))
            p.line([(60, prof + 28), (comp, prof + 28)], 1.4, (90, 110, 130), cap=False)
            if mic is False and tl % 1 < 0.5: p.text(44, prof - 36, "ar", "alegi", 18, (60, 90, 120))
        if carrinho:
            f = (tl / per) % 1.0; u = f * 2 if f < 0.5 else 2 - f * 2; x = 80 + (comp - 160) * ease_io(u)
            p.rect(x - 34, prof + 8, x + 34, prof + 20, MADEIRA, TINTA, 1.4)
            for wx in (-24, 24): p.circ(x + wx, prof + 23, 4, (60, 60, 60), None)
            p.circ(x - 30, prof + 0, 8, PELE, TINTA, 1.6); p.line([(x - 22, prof + 4), (x + 30, prof + 6)], 2.4)  # homem deitado
        if mic:
            mx = comp * 0.55; p.rect(mx - 8, -30, mx + 8, -6, (80, 80, 84), TINTA, 1.4, 6); p.line([(mx, -6), (mx, 0)], 2)
            for i in range(3):
                g = ((tl * 1.2) + i / 3) % 1.0; r_ = 20 + g * (prof * 0.55)
                p.arc(mx, 0, r_ * 1.4, r_, 20, 160, 2.4, (200, 50, 50, int(220 * (1 - g))))
            p.text(mx + 70, -30, "microfones", "alegi", 20, ROT)
        if cotas:
            cx = comp + 70; p.line([(cx, 2), (cx, prof + 26)], 2, VERM2); p.line([(cx - 8, 2), (cx + 8, 2)], 2, VERM2); p.line([(cx - 8, prof + 26), (cx + 8, prof + 26)], 2, VERM2)
            p.text(cx + 40, prof / 2, "9 m", "mao", 40, VERM)
        if rot: p.text(comp / 2, prof + 74, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [(0.0, "riscos", 0.4)], ref_t=0.5); d.acao_fim = 1.2; d.parado = False
    return d

def pinguim(dist=460, dur=3.2, rot=None, chapeu=None):
    """prisioneiro andando pelo pátio e soltando areia amarela pela barra da calça (os 'pinguins')"""
    a = AT.ator(chapeu, None, "serio", [("maos_quadril", 0.2)], entra=("anda", dist, dur), s=0.62, chao=False, seed=3)
    rnd = random.Random(5); pts = [rnd.uniform(0, 1) for _ in range(70)]
    def fn(tl, m):
        p = Pen(dist + 420, 520, dist + 210, 440)
        p.rect(-dist - 200, 0, 210, 16, TERRA, None); p.line([(-dist - 200, 0), (210, 0)], 2, (90, 90, 84), cap=False)
        sp, dx, _ = a(tl, m)
        andando = tl < dur
        for f in pts:                                                  # rastro amarelo no chão cinza
            x = -dist + f * dist
            if x <= dx - 8: p.circ(x, 3 + (f * 97 % 1) * 6, 2.4, (214, 176, 70), None)
        if andando:
            for i in range(6):
                g = ((tl * 3) + i / 6) % 1.0
                for sx in (-10, 10): p.circ(dx + sx - g * 6, -44 + g * 44, 2.2, (214, 176, 70), None)
        p.paste(sp, dx, 0)
        if rot: p.text(-dist / 2, 46, rot, "alegi", 22, ROT)
        return p.sprite("boneco"), 0, 0
    d = Dyn(fn, None, "boneco", [(0.0, "passos", 0.4)], ref_t=dur + 1); d.acao_fim = dur + 0.4; d.parado = False
    return d

def cores_solo(rot=None):
    p = Pen(420, 300, 210, 90)
    _solo(p, -180, 180, 170, 46)
    p.text(-100, 24, "cinza", "alegb", 22, (60, 60, 60)); p.text(-100, 110, "amarela", "alegb", 22, (130, 90, 20))
    p.paste(Q.seta(0, -70, VERM2, 4), 40, 120); p.text(120, 100, "dá para ver!", "mao", 24, VERM)
    return _r(p.sprite("objeto", "desenha"), rot)

# ------------------------------------------------------------------ cavalo de ginástica
def _cavalo(p, x=0, k=1.0, corte=False, homem_t=None):
    pts = [(x - 100 * k, 0), (x - 76 * k, -118 * k), (x + 76 * k, -118 * k), (x + 100 * k, 0)]
    if corte:
        p.poly(pts, (230, 205, 160), TINTA, 2.4)
        for j in range(1, 4): p.line([(x - 100 * k + 8 * j * k, -30 * j * k), (x + 100 * k - 8 * j * k, -30 * j * k)], 1, (200, 170, 120))
        if homem_t is not None:                                      # homem agachado cavando dentro
            ps = dict(AT._pose("agacha"))
            cav = math.sin(homem_t * 9)
            ps["md"] = (36, 60 + 18 * cav); ps["me"] = (20, 64 + 18 * cav)
            sp = _boneco(ps, 0.36)
            p.paste(sp, x - 10 * k, 30 * k)
            p.line([(x + 14 * k, -10 * k + 10 * cav), (x + 26 * k, 34 * k + 10 * cav)], 3, (90, 90, 90))      # pá
    else:
        p.poly(pts, MADEIRA, TINTA, 2.4)
        for j in range(1, 4): p.line([(x - 100 * k + 8 * j * k, -30 * j * k), (x + 100 * k - 8 * j * k, -30 * j * k)], 1.4, MAD2)
        for sx in (-1, 1): p.ell(x + sx * 40 * k - 14 * k, -70 * k, x + sx * 40 * k + 14 * k, -60 * k, (70, 50, 30), None)
    p.rect(x - 80 * k, -130 * k, x + 80 * k, -116 * k, (110, 70, 50), TINTA, 2, 6)              # estofado

def cavalo(rot=None):
    p = Pen(300, 220, 150, 170); _cavalo(p)
    p.line([(-140, 2), (140, 2)], 2, (130, 130, 130), cap=False)
    return _r(p.sprite("objeto", "cai"), rot)

def saltos_cavalo(per=2.4, corte=True, cerca=True, rot=None):
    """colegas correm e saltam por cima do cavalo; dentro dele (em corte) um homem cava; o túnel vai até a cerca"""
    def fn(tl, m):
        p = Pen(1040, 600, 470, 330)
        _solo(p, -470, 560, 250)
        if corte:
            p.rect(-28, 0, 28, 150, (70, 54, 36), None); p.rect(-28, 120, 330 if cerca else 160, 150, (70, 54, 36), None)
            p.paste(Q.seta(90, 0, (250, 250, 250), 3), 230, 135)
        if cerca:
            _cerca(p, 420, 130)
            p.line([(470, 0), (470, -200)], 3, MAD2); p.rect(440, -240, 500, -200, (150, 120, 90), TINTA, 2)
        _cavalo(p, 0, 1.0, corte, tl if corte else None)
        for j, (ch, off) in enumerate(((None, 0.0), ("aviador", 0.5))):
            f = ((tl / per) + off) % 1.0
            if f < 0.45:
                x = -400 + (290) * (f / 0.45); y = 0; ps = _anda_ps(f * 22, True); ang = 0
            elif f < 0.72:
                g = (f - 0.45) / 0.27; x = -110 + 230 * g; y = -190 * math.sin(math.pi * g); ps = dict(AT._pose("pula")); ps["inc"] = 18
            else:
                g = (f - 0.72) / 0.28; x = 120 + 140 * g; y = 0; ps = _anda_ps(g * 9, True)
            sp = _boneco(ps, 0.5, ch)
            p.paste(sp, x, y)
        if rot: p.text(0, 290, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [(0.0, "passos", 0.4)], ref_t=0.5); d.acao_fim = 1.0; d.parado = False
    return d

def fecha_buraco(dur=2.2, rot=None):
    """a tampa cobre o buraco e a areia cobre a tampa: do alto, ninguém vê nada"""
    rnd = random.Random(8); graos = [(rnd.uniform(-60, 60), rnd.uniform(0, 0.6)) for _ in range(60)]
    def fn(tl, m):
        p = Pen(520, 360, 260, 150)
        _solo(p, -240, 240, 190)
        u = ease_io(min(1, tl / 0.8))
        p.rect(-40, 0, 40, 190, (70, 54, 36), None)
        x0 = -170 + 130 * u; p.rect(x0, -10, x0 + 80, 2, MADEIRA, TINTA, 2)
        p.text(x0 + 40, -30, "tampa", "alegi", 18, ROT)
        for gx, at in graos:
            g = (tl - 0.9 - at) / 0.5
            if g < 0: continue
            y = -80 + 76 * min(1, g); p.circ(gx, y - 10 if g < 1 else -12, 3, TERRA, None)
        if tl > 2.0: p.rect(-44, -14, 44, 0, TERRA, None)
        if rot: p.text(0, 220, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur, "objeto", [(0.9, "riscos", 0.4)]); d.acao_fim = dur
    return d

def sacos(n=3, rot=None):
    p = Pen(320, 180, 160, 120)
    for i in range(n):
        x = -80 + i * 80; p.poly([(x - 28, 0), (x - 32, -50), (x - 12, -66), (x + 12, -66), (x + 32, -50), (x + 28, 0)], (200, 180, 130), TINTA, 2)
        p.line([(x - 12, -60), (x + 12, -60)], 2, MAD2)
    return _r(p.sprite("objeto", "cai"), rot)

# ------------------------------------------------------------------ rotas e mapas
def rota(pontos, nomes, dur=2.4, rot=None, w=760, h=300, terra=None, rotulos_pos=None):
    """pontos ligados por tracejado vermelho que avança; um pontinho percorre a rota"""
    def fn(tl, m):
        p = Pen(w + 140, h + 150)
        if terra:
            for poly in terra: p.poly(poly, (226, 220, 196), (150, 140, 120), 1.6)
        n = len(pontos) - 1; u = min(1.0, tl / dur) * n; seg = min(int(u), n - 1); f = u - seg
        for i in range(n):
            (x0, y0), (x1, y1) = pontos[i], pontos[i + 1]; lim = 1.0 if i < seg else (f if i == seg else 0.0)
            for j in range(int(lim * 16)):
                a0, a1 = j / 16, j / 16 + 0.04
                p.line([(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * a0), (x0 + (x1 - x0) * a1, y0 + (y1 - y0) * a1)], 3, VERM2)
        for i, ((x, y), nome) in enumerate(zip(pontos, nomes)):
            p.circ(x, y, 8, VERM2 if i <= u + 0.01 else (190, 190, 190), None)
            dy = (rotulos_pos or {}).get(i, 28); p.text(x, y + dy, nome, "alegi", 22, ROT)
        (x0, y0), (x1, y1) = pontos[seg], pontos[seg + 1]
        p.circ(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 10, (250, 250, 250), VERM, 3)
        if rot: p.text(0, h / 2 + 60, rot, "alegi", 22, ROT)
        return p.sprite("linha"), 0, 0
    d = Dyn(fn, dur + 0.05, "linha", [(0.0, "whoosh", 0.4)]); d.acao_fim = dur
    return d

# ------------------------------------------------------------------ von Werra
def aviao_pousa_barriga(dur=2.6, rot=None):
    """caça alemão atingido desce soltando fumaça e pousa de barriga num campo (foi assim com von Werra)"""
    av = Q.aviao(True, None, 0.55)
    def fn(tl, m):
        p = Pen(840, 420, 420, 330)
        p.line([(-400, 2), (400, 2)], 2.4, (110, 140, 90), cap=False); p.rect(-400, 2, 400, 20, (170, 200, 140), None)
        for x in (-360, 330, 380): _arvore(p, x, 80)
        u = min(1.0, tl / dur)
        if u < 0.7:
            g = u / 0.7; x = -360 + 520 * g; y = -260 + 250 * ease_io(g); ang = -12 * (1 - g)
        else:
            g = (u - 0.7) / 0.3; x = 160 + 110 * (1 - (1 - g) ** 2); y = -10; ang = 0
            for i in range(5): p.circ(x - 60 - i * 26, -6 - (i % 2) * 6, 10 + i * 3, (200, 190, 160, int(170 * (1 - g))), None)
        for i in range(8):                                         # fumaça
            k = i / 8; xx = x - 60 - i * 34; yy = y - 10 - (0 if u >= 0.7 else 30 * k)
            if u < 0.7 or i < 3: p.circ(xx, yy, 10 + i * 3, (120, 120, 120, int(160 * (1 - k))), None)
        p.paste(av, x, y - 20, ang)
        if rot: p.text(0, 60, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "motor", 0.5), (dur * 0.7, "tum", 0.6)]); d.acao_fim = dur
    return d

def caca_cabine(rot=None, cocar=True):
    """caça britânico de perfil com um homem sentado na cabine"""
    p = Pen(540, 260, 270, 170)
    p.ell(-220, -70, 200, -10, (150, 160, 140), TINTA, 2.4)
    p.poly([(-230, -60), (-270, -120), (-240, -120), (-190, -60)], (150, 160, 140), TINTA, 2)
    p.poly([(-40, -34), (120, -34), (100, -14), (-30, -14)], (130, 140, 120), TINTA, 2)
    p.rect(196, -66, 214, -14, (80, 80, 80), TINTA, 1.6, 4); p.line([(214, -100), (214, 20)], 4, (60, 60, 60))
    p.chord(10, -66, 56, 40, 180, 360, (200, 225, 240)); p.arc(10, -66, 56, 40, 180, 360, 2)
    p.circ(14, -84, 15, PELE, TINTA, 2); p.chord(14, -88, 16, 13, 180, 360, (110, 80, 50))
    if cocar:
        for r_, c in ((24, (30, 60, 140)), (16, (250, 250, 250)), (8, (200, 40, 40))): p.circ(-120, -40, r_, c, None)
    p.line([(-60, -10), (-60, 30)], 3); p.circ(-60, 34, 9, (50, 50, 50), None); p.line([(120, -10), (120, 30)], 3); p.circ(120, 34, 9, (50, 50, 50), None)
    p.line([(-280, 44), (280, 44)], 2, (130, 130, 130), cap=False)
    return _r(p.sprite("objeto", "desliza"), rot)

def trem_pulo(dur=3.6, t_pulo=1.3, rot=None):
    """trem passando na neve; um prisioneiro pula pela janela, cai na neve, rola e se levanta"""
    rnd = random.Random(1); flocos = [(rnd.uniform(-560, 560), rnd.uniform(-200, 0), rnd.uniform(0.5, 1.2)) for _ in range(40)]
    v = 300.0
    def fn(tl, m):
        p = Pen(1160, 440, 580, 330)
        p.rect(-580, 0, 580, 40, NEVE, None); p.line([(-580, 0), (580, 0)], 2, (170, 180, 190), cap=False)
        p.line([(-580, -8), (580, -8)], 2.4, (110, 110, 110), cap=False)
        for x in range(-580, 580, 30): p.line([(x, -6), (x + 14, -6)], 3, MAD2)
        x0 = -700 + v * tl
        def vagao(x, loco=False):
            p.rect(x - 110, -110, x + 110, -26, (150, 70, 60) if not loco else (60, 60, 64), TINTA, 2.4, 6)
            if loco:
                p.rect(x + 60, -150, x + 86, -110, (60, 60, 64), TINTA, 2)
                for i in range(4): p.circ(x + 60 - i * 40 - (tl * 80) % 40, -170 - i * 22, 14 + i * 5, (210, 210, 210, 180 - i * 35), None)
            else:
                for wx in (-70, -20, 30, 80): p.rect(x + wx - 16, -96, x + wx + 16, -66, (190, 220, 235), TINTA, 1.4)
            for wx in (-70, 70):
                p.circ(x + wx, -20, 14, (50, 50, 50), TINTA, 2)
        vagao(x0 + 250, True); vagao(x0); vagao(x0 - 240)
        if tl >= t_pulo:
            xs = -700 + v * t_pulo - 240 + 30; g = tl - t_pulo
            if g < 0.6:                                               # voo da janela até o chão
                x = xs + v * 0.5 * g; y = -80 + 0.5 * 600 * g * g - 120 * g; y = min(0, y)
                sp = _boneco(dict(AT._pose("pula")), 0.42, None, None, "surpreso", 1, 20 + 120 * g)
            elif g < 1.4:                                             # rola na neve
                k = (g - 0.6) / 0.8; x = xs + v * 0.3 + 90 * ease(k); y = 0
                sp = _boneco(dict(AT.BASE), 0.42, None, None, "surpreso", 1, 90 + 360 * ease(k))
            else:                                                     # levanta e corre para longe
                k = g - 1.4; x = xs + v * 0.3 + 90 - 90 * k; y = 0
                sp = _boneco(_anda_ps(k * 14, True), 0.42, None, None, "serio", -1)
            p.paste(sp, x, y)
        for fx, fy, sp_ in flocos:
            yy = (fy + tl * 60 * sp_) % 210 - 200; p.circ(fx, yy, 2.4, (200, 210, 225), None)
        if rot: p.text(0, 70, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "motor", 0.5), (t_pulo + 0.6, "tum", 0.5)]); d.acao_fim = dur
    return d

def travessia_gelo(dur=4.4, rot=None):
    """rio São Lourenço: anda sobre o gelo até a água aberta, entra num barco e rema até os EUA"""
    def fn(tl, m):
        p = Pen(1120, 460, 560, 220)
        p.rect(-560, 0, -400, 120, (226, 220, 196), TINTA, 2); p.rect(400, 0, 560, 120, (226, 220, 196), TINTA, 2)   # margens
        ond = [(-400 + i * 20, 10 + 3 * math.sin(i * 0.8 + tl * 2)) for i in range(41)]
        p.poly(ond + [(400, 120), (-400, 120)], AGUA); p.line(ond, 2, AGUA2, cap=False)
        p.poly([(-400, -4), (40, -4), (56, 14), (40, 20), (-400, 20)], GELO, (150, 170, 190), 2)                      # placa de gelo
        p.text(-480, 160, "Canadá", "alegi", 24, ROT); p.text(480, 160, "EUA", "alegi", 24, ROT); p.text(-180, 52, "gelo", "alegi", 20, (90, 110, 130))
        u = tl / dur
        bx = 70 if u < 0.5 else 70 + 300 * ease_io(min(1, (u - 0.5) / 0.45))
        p.poly([(bx - 50, 0), (bx + 50, 0), (bx + 38, 18), (bx - 38, 18)], MADEIRA, TINTA, 2)                         # barco flutua
        if u < 0.45:
            x = -470 + 500 * (u / 0.45); y = -4 if x > -400 else 0
            sp = _boneco(_anda_ps(u * 40), 0.42, "aviador")
            p.paste(sp, x, y)
        else:
            k = (tl - 0.5 * dur) * 6
            ps = dict(AT.BASE); ps["by"] = 46; ps["pe"] = (-30, -6); ps["pd"] = (30, -6); ps["me"] = (40 + 16 * math.sin(k), 44); ps["md"] = (50 + 16 * math.sin(k), 40)
            sp = _boneco(ps, 0.42, "aviador")
            p.paste(sp, bx, -2)
            p.line([(bx + 20 + 14 * math.sin(k), -28), (bx + 50 + 24 * math.sin(k), 22)], 3, MAD2)
            if u >= 0.97:
                p.text(440, -140, "chegou!", "mao", 30, VERM)
        if rot: p.text(0, 210, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "passos", 0.4), (dur * 0.5, "puf", 0.4)]); d.acao_fim = dur
    return d

# ------------------------------------------------------------------ Linha Cometa
def documento_falso(rot=None):
    p = Pen(420, 260)
    p.rect(-170, -100, 170, 100, (236, 230, 214), TINTA, 2.4, 8)
    p.rect(-150, -74, -66, 26, (200, 200, 196), TINTA, 1.6); p.circ(-108, -38, 20, PELE, TINTA, 2); p.chord(-108, 16, 36, 24, 180, 360, (70, 70, 80))
    p.text(50, -64, "CARTE D'IDENTITÉ", "alegb", 18, ROT); p.text(50, -28, "Nom: Jean Dubois", "alegi", 18, TINTA)
    p.text(50, 0, "Profession: ouvrier", "alegi", 16, ROT); p.text(50, 26, "Bruxelles", "alegi", 16, ROT)
    p.circ(110, 64, 26, None, (60, 80, 160), 2.4); p.text(110, 64, "★", "alegb", 20, (60, 80, 160))
    return _r(p.sprite("icone", "cai"), rot)

def pirineus(dur=5.0, n=4, rot=None):
    """à noite, o guia basco, Andrée e os aviadores sobem a montanha em fila (pés no caminho)"""
    rnd = random.Random(3); estrelas = [(rnd.uniform(-500, 500), rnd.uniform(-330, -120)) for _ in range(40)]
    trilha = [(-480, 40), (-300, -10), (-120, -80), (40, -150), (180, -200), (300, -170), (480, -100)]
    def y_de(x):
        for (x0, y0), (x1, y1) in zip(trilha, trilha[1:]):
            if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return trilha[-1][1]
    quem = [("boina", (30, 30, 34)), ("cabelo", None)] + [(None, None)] * (n - 2)
    def fn(tl, m):
        p = Pen(1060, 440, 530, 360)
        p.rect(-530, -360, 530, 80, CEU_NOITE, None)
        for sx, sy in estrelas: p.circ(sx, sy, 1.6, (240, 240, 200), None)
        p.circ(380, -300, 26, (245, 240, 210), None); p.circ(392, -306, 22, CEU_NOITE, None)
        p.poly([(-530, 80)] + [(x, y + 6) for x, y in trilha] + [(530, 80)], (96, 104, 130), (150, 160, 190), 2)
        p.poly([(-200, 80), (60, -230), (160, -280), (330, -220), (530, -260), (530, 80)], (78, 86, 112), None)
        p.poly([(-530, 80)] + [(x, y + 6) for x, y in trilha] + [(530, 80)], (110, 118, 146), (150, 160, 190), 2)
        u = min(1.0, tl / dur)
        for i, (ch, cor) in enumerate(quem):
            x = -470 + 620 * ease_io(u) - i * 70
            if x < -500: continue
            y = y_de(x) + 4
            sp = _claro(_boneco(_anda_ps(tl * 6 + i, False), 0.34, ch, cor))
            p.paste(sp, x, y)
        p.text(-330, 50, "França", "alegi", 22, CLARO); p.text(430, -40, "Espanha", "alegi", 22, CLARO)
        if rot: p.text(0, 120, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [(0.0, "passos", 0.5)], ref_t=dur); d.acao_fim = dur; d.parado = False
    return d

# ------------------------------------------------------------------ Colditz
def _castelo(p, x=0, k=1.0, planador_no_teto=False):
    p.poly([(x - 330 * k, 120 * k), (x - 220 * k, 0), (x + 200 * k, -10 * k), (x + 300 * k, 120 * k)], (150, 170, 120), TINTA, 2)
    p.rect(x - 200 * k, -170 * k, x + 180 * k, 0, (236, 232, 220), TINTA, 2.4)
    p.poly([(x - 210 * k, -170 * k), (x - 180 * k, -230 * k), (x + 160 * k, -230 * k), (x + 190 * k, -170 * k)], (170, 90, 70), TINTA, 2)
    p.rect(x + 60 * k, -290 * k, x + 120 * k, -170 * k, (236, 232, 220), TINTA, 2.4)
    p.poly([(x + 54 * k, -290 * k), (x + 90 * k, -340 * k), (x + 126 * k, -290 * k)], (170, 90, 70), TINTA, 2)
    for r_ in range(3):
        for c in range(9): p.rect(x - 180 * k + c * 38 * k, -150 * k + r_ * 46 * k, x - 166 * k + c * 38 * k, -128 * k + r_ * 46 * k, (90, 100, 110), None)
    if planador_no_teto:
        sp = planador_lado(0.32); p.paste(sp, x - 40 * k, -238 * k)

def castelo(rot=None, k=1.0, rio=True, planador_no_teto=False):
    p = Pen(760 * k, 520 * k, 380 * k, 380 * k)
    if rio:
        p.poly([(-380 * k, 120 * k), (380 * k, 120 * k), (380 * k, 140 * k), (-380 * k, 140 * k)], AGUA)
        p.line([(-380 * k, 120 * k), (380 * k, 120 * k)], 2, AGUA2, cap=False)
    _castelo(p, 0, k, planador_no_teto)
    return _r(p.sprite("objeto", "desliza"), rot)

def planador_lado(k=1.0, cor=(200, 210, 230), fantasma=False):
    """planador de perfil: fuselagem fina, asa alta, cauda"""
    p = Pen(520 * k + 20, 200 * k + 20, (520 * k + 20) / 2, (200 * k + 20) / 2)
    c = TINTA if not fantasma else (150, 150, 150)
    p.poly([(-220 * k, -10 * k), (-120 * k, -24 * k), (170 * k, -20 * k), (220 * k, -2 * k), (170 * k, 14 * k), (-120 * k, 8 * k)], cor, c, 2)
    p.poly([(-190 * k, -14 * k), (-230 * k, -70 * k), (-206 * k, -70 * k), (-160 * k, -18 * k)], cor, c, 2)
    p.rect(-40 * k, -40 * k, 110 * k, -24 * k, (120, 150, 200), c, 2, 4)
    p.chord(150 * k, -14 * k, 34 * k, 16 * k, 180, 360, (210, 230, 240))
    return p.sprite("objeto")

def planador_cima(rot=None, cota=True):
    """vista de cima: asas de quase 10 m, cobertas com lençol xadrez azul e branco"""
    p = Pen(760, 320, 380, 150)
    p.rect(-340, -30, 340, 30, (250, 250, 250), TINTA, 2.4, 10)
    for i in range(-34, 34):
        for j in range(-3, 3):
            if (i + j) % 2 == 0: p.rect(i * 10, j * 10, i * 10 + 10, j * 10 + 10, (110, 140, 200), None)
    p.rect(-340, -30, 340, 30, None, TINTA, 2.4, 10)
    p.rect(-14, -90, 14, 130, (200, 190, 160), TINTA, 2, 8); p.rect(-70, 110, 70, 130, (250, 250, 250), TINTA, 2, 6)
    for x in range(-320, 330, 50): p.line([(x, -30), (x, 30)], 1, (130, 110, 80))
    if cota:
        p.line([(-340, -60), (340, -60)], 2, VERM2); p.line([(-340, -70), (-340, -50)], 2, VERM2); p.line([(340, -70), (340, -50)], 2, VERM2)
        p.text(160, -84, "quase 10 m", "mao", 32, VERM)
    return _r(p.sprite("objeto", "desenha"), rot)

def parede_falsa(t_abre=0.4, rot=None):
    """sótão: a parede falsa desliza e aparece o planador em construção"""
    def fn(tl, m):
        p = Pen(760, 380, 380, 260)
        p.poly([(-360, 0), (0, -240), (360, 0)], (205, 190, 165), TINTA, 2.4)
        for x in range(-300, 320, 60): p.line([(x, 0), (x * 0.96, -abs(240 - abs(x) * 240 / 360) + 4)], 1.4, MAD2)
        p.paste(planador_lado(0.55), 0, -50)
        for x in range(-150, 160, 50): p.line([(x, -8), (x, -26)], 2, MADEIRA)                                # tábuas em volta
        u = ease_io((tl - t_abre) / 0.9); dx = -320 * u
        al = int(255 * (1 - u))
        if al > 4:
            p.rect(-250 + dx * 0.4, -150, 250 + dx * 0.4, 0, (190, 175, 150, al), (0, 0, 0, al), 2.4)
            for y in range(-130, 0, 22): p.line([(-250 + dx * 0.4, y), (250 + dx * 0.4, y)], 1, (160, 145, 120, al))
        if u < 0.3: p.text(dx, -70, "parede", "alegi", 22, ROT)
        if rot: p.text(0, 40, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, t_abre + 0.95, "objeto", [(t_abre, "whoosh", 0.4)]); d.acao_fim = t_abre + 0.95
    return d

def banheira(rot=None):
    p = Pen(300, 200, 150, 140)
    p.poly([(-110, -70), (110, -70), (96, 0), (-96, 0)], (240, 240, 244), TINTA, 2.4)
    p.rect(-100, -76, 100, -60, (150, 150, 146), TINTA, 1.6)
    for x in (-80, 80): p.line([(x, 0), (x - 8 * (1 if x < 0 else -1), 20)], 4, (90, 90, 90))
    p.text(0, -36, "cimento", "alegi", 20, ROT)
    return _r(p.sprite("objeto", "cai"), rot)

def lancamento(dur=4.4, fantasma=False, rot=None):
    """a banheira cai pelo vão e puxa o planador pela rampa do telhado; ele sai e PLANA, descendo, até o outro lado do rio"""
    gl = planador_lado(0.34, fantasma=fantasma)
    if fantasma: gl = Sprite(Image.blend(Image.new("RGBA", gl.img.size, (0, 0, 0, 0)), gl.img, 0.55), gl.ax, gl.ay, gl.kind)
    def fn(tl, m):
        p = Pen(1180, 520, 590, 330)
        p.rect(-590, 80, 590, 110, AGUA); p.line([(-590, 80), (590, 80)], 2, AGUA2, cap=False)
        p.poly([(140, 80), (240, 20), (590, 20), (590, 80)], (150, 190, 120), TINTA, 2)                         # prado do outro lado
        p.text(430, 60, "outro lado do rio", "alegi", 20, ROT)
        p.poly([(-590, 80), (-590, -40), (-300, -40), (-140, 80)], (150, 170, 120), TINTA, 2)                    # morro
        p.rect(-560, -250, -300, -40, (236, 232, 220), TINTA, 2.4)                                               # prédio
        p.line([(-560, -250), (-280, -250)], 5, MAD2)                                                             # rampa
        p.circ(-280, -250, 8, (120, 120, 120), TINTA, 2)                                                          # roldana
        u1 = ease(min(1.0, tl / 0.9))
        yb = -230 + 170 * u1
        p.rect(-300, -250, -270, -40, (200, 196, 186), None)                                                      # vão
        p.line([(-280, -250), (-285, yb - 16)], 1.6, (60, 60, 60))
        p.poly([(-300, yb - 16), (-270, yb - 16), (-274, yb), (-296, yb)], (240, 240, 244), TINTA, 1.6)
        if tl < 0.9:
            x = -500 + 200 * u1; y = -266; ang = 0
            p.line([(x + 60, -258), (-280, -258)], 1.6, (60, 60, 60))
        else:
            g = min(1.0, (tl - 0.9) / (dur - 0.9)); x = -300 + 640 * g; y = -266 + 270 * (g ** 1.25) - 20 * math.sin(g * math.pi) * 0.4; ang = -6
            if g >= 1: ang = 0
            if fantasma:
                for j in range(14):
                    a0 = j / 14; a1 = a0 + 0.04
                    p.line([(-300 + 640 * a0, -266 + 270 * a0 ** 1.25), (-300 + 640 * a1, -266 + 270 * a1 ** 1.25)], 2, (150, 150, 150))
        p.paste(gl, x, y, ang)
        if rot: p.text(0, 150, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "tum", 0.4), (0.9, "whoosh", 0.5)]); d.acao_fim = dur
    return d

# ------------------------------------------------------------------ Grande Fuga
def tres_tuneis(dur=3.0, rot=None):
    def fn(tl, m):
        p = Pen(1060, 440, 430, 150)
        _solo(p, -420, 620, 260)
        _cerca(p, 300, 120); p.text(300, -150, "cerca", "alegi", 18, ROT)
        for x in (420, 480, 540, 600): _arvore(p, x, 100)
        for i, (nome, x, alvo, prof) in enumerate((("Tom", -330, 0.45, 180), ("Dick", -160, 0.35, 210), ("Harry", 20, 1.0, 240))):
            _barracao(p, x, 120)
            u = ease(min(1.0, tl / dur)) * alvo
            p.rect(x - 10, 0, x + 10, prof, (70, 54, 36), None)
            xe = x + (560 - x) * u if nome == "Harry" else x + 300 * u
            p.rect(x, prof - 16, xe, prof + 4, (70, 54, 36), None)
            p.text(x, -180, nome, "alegb", 26, VERM if nome == "Harry" else TINTA)
        if rot: p.text(100, 300, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, dur + 0.05, "objeto", [(0.0, "riscos", 0.5)]); d.acao_fim = dur
    return d

def cama_tabuas(rot=None):
    p = Pen(360, 220, 180, 150)
    p.rect(-140, -60, 140, -46, MADEIRA, TINTA, 2)
    for x in (-140, 130): p.rect(x, -90, x + 10, 30, MAD2, TINTA, 1.6)
    for i, x in enumerate(range(-120, 130, 34)):
        if i % 3 != 1: p.rect(x, -70, x + 22, -60, (200, 160, 110), TINTA, 1.4)
    p.text(0, 60, "faltando tábuas", "alegi", 20, VERM)
    return _r(p.sprite("objeto", "cai"), rot)

def saida_tunel(n=5, per=1.0, t_visto="m0", rot=None):
    """noite de março: o túnel sai ANTES da floresta; os homens saem do buraco e correm para as árvores; um guarda vê"""
    def fn(tl, m):
        p = Pen(1120, 480, 560, 340)
        p.rect(-560, -340, 560, 0, CEU_NOITE, None)
        p.rect(-560, 0, 560, 120, (90, 96, 100), None); p.line([(-560, 0), (560, 0)], 2.4, (60, 60, 64), cap=False)
        for x in range(180, 560, 60): _arvore(p, x, 150, (40, 80, 50))
        _cerca(p, -260, 130)
        p.line([(-420, 0), (-420, -230)], 4, MAD2); p.line([(-380, 0), (-380, -230)], 4, MAD2); p.rect(-440, -280, -360, -230, (120, 100, 80), TINTA, 2)
        t_v = (m[0] if m else 9e9) if t_visto == "m0" else t_visto
        visto = tl >= t_v
        ang = -30 + 12 * math.sin(tl * 0.9) if not visto else -30 + min(1, (tl - t_v) / 0.5) * 22
        a = math.radians(ang); L = 900
        q = Pen(1120, 480, 560, 340)
        q.poly([(-380, -262), (-380 + L * math.cos(a - 0.06), -262 - L * math.sin(a - 0.06)), (-380 + L * math.cos(a + 0.06), -262 - L * math.sin(a + 0.06))], (255, 250, 200))
        lay = q.im; lay.putalpha(lay.getchannel("A").point(lambda v: v * 60 // 255))
        lay.paste((0, 0, 0, 0), (0, int(340 * Q.K), lay.width, lay.height)); p.im.alpha_composite(lay)          # a luz não entra no chão
        p.ell(20, -6, 64, 8, (20, 20, 20), None)                                                                 # buraco da saída
        p.text(42, 30, "saída", "alegi", 20, CLARO); p.text(260, 30, "floresta", "alegi", 20, CLARO)
        for i in range(n):
            t0 = i * per
            if tl < t0 or (visto and t0 > t_v): continue
            g = tl - t0
            if g < 0.4: x = 42; y = 20 - 60 * g / 0.4; sp = _claro(_boneco(dict(AT._pose("levanta")), 0.34))
            elif g < 1.6: k = (g - 0.4) / 1.2; x = 42 + 200 * k; y = 0; sp = _claro(_boneco(_anda_ps(g * 16, True), 0.34))
            else: continue
            p.paste(sp, x, min(0, y) if g >= 0.4 else y)
        if visto:
            p.text(-400, -310, "!", "mao", 60, (255, 90, 90))
        if rot: p.text(0, 100, rot, "alegi", 22, CLARO)
        return p.sprite("objeto"), 0, 0
    d = Dyn(fn, None, "objeto", [("m0", "tique", 0.6)], ref_t=0.5, pos_marco=1.0); d.acao_fim = n * per + 1.6; d.parado = False
    return d

def memorial(txt="50", rot=None):
    p = Pen(300, 320, 150, 260)
    p.poly([(-90, 0), (-80, -190), (80, -190), (90, 0)], (190, 190, 186), TINTA, 2.4)
    p.text(0, -120, txt, "alegb", 64, (70, 70, 70))
    for x in (-60, -36, 40, 64):
        p.line([(x, 0), (x, -24)], 2, (70, 120, 70)); p.circ(x, -28, 7, (200, 60, 70), None)
    p.line([(-140, 2), (140, 2)], 2, (130, 130, 130), cap=False)
    return _r(p.sprite("objeto", "surge"), rot)

def campo(rot=None):
    """campo de prisioneiros: barracões sobre estacas, cerca dupla de arame farpado e torre de vigia"""
    p = Pen(760, 340, 380, 260)
    p.line([(-370, 2), (370, 2)], 2.4, (120, 120, 114), cap=False); p.rect(-370, 2, 370, 22, TERRA, None)
    _barracao(p, -250, 140); _barracao(p, -70, 140)
    _cerca(p, 120, 120); _cerca(p, 190, 120)
    p.line([(280, 0), (280, -210)], 4, MAD2); p.line([(340, 0), (340, -210)], 4, MAD2); p.line([(280, -100), (340, -170)], 2, MAD2)
    p.rect(266, -250, 354, -206, (150, 120, 90), TINTA, 2); p.poly([(258, -250), (310, -280), (362, -250)], (110, 80, 60), TINTA, 2)
    p.circ(310, -224, 9, PELE, TINTA, 1.6); p.rect(300, -238, 320, -232, (100, 104, 108), None)
    return _r(p.sprite("objeto", "desliza"), rot)

def pa(rot=None):
    p = Pen(160, 220, 80, 150)
    p.line([(0, -130), (0, 10)], 5, MAD2); p.line([(-14, -130), (14, -130)], 5, MAD2)
    p.poly([(-22, 10), (22, 10), (16, 50), (0, 60), (-16, 50)], (150, 150, 150), TINTA, 2)
    return _r(p.sprite("icone", "cai"), rot)
