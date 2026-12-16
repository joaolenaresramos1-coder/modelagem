"""Desenhos extras do vídeo "Cada tipo de tropa especial" (quadro branco)."""
import math, random
import quadro as Q
import quadro_acao as A
from quadro import Pen, Sprite, TINTA, VERM, VERM2, ROT, com_rotulo, PAPEL

def _r(sp, rot): return com_rotulo(sp, rot) if rot else sp

def c130(rot=None, s=1.0, cor=(150, 156, 150)):
    """avião de transporte de asa alta e 4 hélices (perfil)"""
    p = Pen(700, 300); k = s
    c2 = tuple(v * 8 // 10 for v in cor)
    p.poly([(-210 * k, -10 * k), (-190 * k, -34 * k), (150 * k, -34 * k), (200 * k, -60 * k), (232 * k, -96 * k), (250 * k, -96 * k),
            (244 * k, -30 * k), (228 * k, 0), (180 * k, 14 * k), (-190 * k, 14 * k)], cor, TINTA, 2)
    p.rect(-212 * k, -30 * k, -186 * k, -6 * k, (170, 200, 220), TINTA, 1.4, 6)
    p.rect(-60 * k, -46 * k, 90 * k, -34 * k, c2, TINTA, 1.6, 4)
    for x in (-40, 0, 40, 76): p.rect(x * k - 6, -58 * k, x * k + 14, -44 * k, c2, None, r=3)
    p.rect(-70 * k, 14 * k, -20 * k, 26 * k, c2, None, r=4); p.rect(20 * k, 14 * k, 70 * k, 26 * k, c2, None, r=4)
    p.circ(-40 * k, 30 * k, 8 * k, (40, 40, 40), None); p.circ(40 * k, 30 * k, 8 * k, (40, 40, 40), None)
    return _r(p.sprite("objeto", "desliza"), rot)

def airliner(rot=None, s=1.0, faixa=(30, 60, 140)):
    """avião de passageiros (perfil)"""
    p = Pen(800, 300); k = s
    p.poly([(-260 * k, -4 * k), (-236 * k, -28 * k), (210 * k, -28 * k), (250 * k, -80 * k), (274 * k, -80 * k), (266 * k, -24 * k), (240 * k, 6 * k), (-236 * k, 10 * k)], (240, 240, 244), TINTA, 2)
    p.rect(-236 * k, -12 * k, 240 * k, -4 * k, faixa, None)
    for i in range(18): p.rect(-190 * k + i * 22 * k, -22 * k, -182 * k + i * 22 * k, -14 * k, (90, 110, 140), None, r=2)
    p.poly([(-30 * k, 0), (80 * k, 0), (130 * k, 34 * k), (90 * k, 34 * k)], (200, 200, 206), TINTA, 1.6)
    p.rect(40 * k, 18 * k, 84 * k, 34 * k, (150, 150, 156), TINTA, 1.4, 6)
    p.line([(-160 * k, 10 * k), (-160 * k, 30 * k)], 3); p.circ(-160 * k, 34 * k, 6 * k, (40, 40, 40), None)
    p.line([(40 * k, 10 * k), (40 * k, 36 * k)], 3); p.circ(40 * k, 40 * k, 7 * k, (40, 40, 40), None)
    return _r(p.sprite("objeto", "desliza"), rot)

def revolver(rot=None, s=1.0):
    p = Pen(500, 300); k = s; aco = (70, 74, 82); aco2 = (110, 116, 126)
    p.rect(-10 * k, -40 * k, 110 * k, -18 * k, aco, TINTA, 2, 3)          # cano
    p.rect(100 * k, -48 * k, 108 * k, -40 * k, aco, None)                   # massa de mira
    p.rect(-60 * k, -50 * k, 0, -2 * k, aco2, TINTA, 2, 6)                  # armação
    p.rect(-52 * k, -44 * k, -8 * k, -8 * k, (90, 96, 104), TINTA, 1.6, 8)   # tambor
    for y in (-36, -26, -16): p.line([(-48 * k, y * k), (-12 * k, y * k)], 1.2, (60, 60, 66), cap=False)
    p.poly([(-60 * k, -6 * k), (-20 * k, -6 * k), (-34 * k, 70 * k), (-80 * k, 66 * k), (-74 * k, 10 * k)], (96, 62, 40), TINTA, 2)  # cabo
    p.arc(-18 * k, 4 * k, 16 * k, 14 * k, 0, 180, 2.4)                       # guarda-mato
    p.line([(-62 * k, -50 * k), (-76 * k, -62 * k)], 4 * k)                   # cão
    return _r(p.sprite("objeto", "gira"), rot)

def mercedes(rot=None, s=1.0, cor=(30, 30, 34)):
    p = Pen(600, 300); k = s
    p.poly([(-150 * k, -10 * k), (-140 * k, -40 * k), (-70 * k, -44 * k), (-40 * k, -80 * k), (60 * k, -80 * k), (96 * k, -44 * k),
            (150 * k, -38 * k), (158 * k, -10 * k), (150 * k, 10 * k), (-150 * k, 10 * k)], cor, TINTA, 2)
    p.poly([(-30 * k, -74 * k), (8 * k, -74 * k), (8 * k, -46 * k), (-58 * k, -46 * k)], (150, 170, 190))
    p.poly([(18 * k, -74 * k), (54 * k, -74 * k), (84 * k, -46 * k), (18 * k, -46 * k)], (150, 170, 190))
    p.rect(-150 * k, -20 * k, 158 * k, -14 * k, (200, 200, 206), None)
    for x in (-94, 98): p.circ(x * k, 10 * k, 24 * k, (30, 30, 30), TINTA, 2); p.circ(x * k, 10 * k, 10 * k, (180, 180, 186), None)
    return _r(p.sprite("objeto", "desliza"), rot)

def caveira_faca(rot=None, s=1.0):
    """símbolo de caveira atravessada por faca (estilizado)"""
    p = Pen(400, 400); k = s
    p.line([(-90 * k, 80 * k), (70 * k, -80 * k)], 10 * k, (190, 196, 204)); p.line([(-90 * k, 80 * k), (-50 * k, 40 * k)], 12 * k, (60, 50, 40))
    p.circ(0, -10 * k, 62 * k, (245, 245, 240), TINTA, 3)
    p.rect(-34 * k, 30 * k, 34 * k, 70 * k, (245, 245, 240), TINTA, 3, 10)
    for x in (-22, 22): p.circ(x * k, -10 * k, 16 * k, (30, 30, 30), None)
    p.poly([(0, 10 * k), (-8 * k, 26 * k), (8 * k, 26 * k)], (30, 30, 30))
    for x in (-18, -6, 6, 18): p.line([(x * k, 50 * k), (x * k, 68 * k)], 2)
    p.line([(30 * k, -40 * k), (90 * k, -100 * k)], 10 * k, (190, 196, 204))
    p.poly([(84 * k, -108 * k), (104 * k, -118 * k), (96 * k, -96 * k)], (190, 196, 204))
    return _r(p.sprite("icone", "cai"), rot)

def claquete(rot=None):
    p = Pen(300, 300)
    p.rect(-70, -20, 70, 70, (40, 40, 44), TINTA, 2, 4)
    p.poly([(-72, -24), (68, -54), (72, -40), (-68, -10)], (40, 40, 44), TINTA, 2)
    for i in range(5): x = -60 + i * 28; p.poly([(x, -14 - i * 6), (x + 12, -17 - i * 6), (x + 22, -30 - i * 6), (x + 10, -27 - i * 6)], (240, 240, 240))
    p.line([(-60, 20), (60, 20)], 2, (200, 200, 200)); p.line([(-60, 44), (60, 44)], 2, (200, 200, 200))
    return _r(p.sprite("icone", "gira"), rot)

def radio(rot=None):
    p = Pen(300, 300); p.rect(-40, -40, 40, 60, (84, 96, 70), TINTA, 2.5, 6); p.line([(24, -40), (40, -120)], 3)
    p.rect(-26, -26, 26, 4, (40, 40, 40), None, 3); p.circ(-14, 30, 7, (30, 30, 30), None); p.circ(14, 30, 7, (30, 30, 30), None)
    return _r(p.sprite("icone", "pop"), rot)

def cruz_medica(rot=None):
    p = Pen(300, 300); p.rect(-50, -50, 50, 50, (255, 255, 255), TINTA, 2.5, 10)
    p.rect(-14, -36, 14, 36, (210, 45, 45), None); p.rect(-36, -14, 36, 14, (210, 45, 45), None)
    return _r(p.sprite("icone", "pop"), rot)

def chave(rot=None):
    p = Pen(300, 300); p.line([(-50, 50), (30, -30)], 14, (120, 126, 136))
    p.circ(42, -42, 26, (120, 126, 136), None); p.circ(52, -52, 12, PAPEL, None); p.circ(-52, 52, 10, (120, 126, 136), None)
    return _r(p.sprite("icone", "pop"), rot)

def torre_eiffel(rot=None):
    p = Pen(300, 400); c = (90, 80, 70)
    p.line([(-70, 150), (-8, -130), (0, -170), (8, -130), (70, 150)], 4, c, cap=False)
    for y, w in ((60, 46), (-30, 24), (-90, 12)): p.line([(-w, y), (w, y)], 4, c)
    p.arc(0, 150, 40, 40, 180, 360, 3, c)
    return _r(p.sprite("icone", "cai"), rot)

def palacio(rot=None):
    p = Pen(500, 400)
    p.rect(-160, -60, 160, 80, (230, 220, 196), TINTA, 2.5)
    p.poly([(-170, -60), (0, -130), (170, -60)], (200, 186, 160), TINTA, 2.5)
    for i in range(6): x = -130 + i * 52; p.rect(x - 8, -40, x + 8, 80, (210, 200, 176), TINTA, 1.4)
    p.rect(-22, 20, 22, 80, (120, 80, 50), TINTA, 2)
    return _r(p.sprite("objeto", "cai"), rot)

def teatro(rot=None):
    p = Pen(500, 400)
    p.rect(-150, -80, 150, 80, (214, 200, 186), TINTA, 2.5)
    p.rect(-160, -100, 160, -80, (180, 160, 150), TINTA, 2)
    p.text(0, -90, "TEATRO", "alegb", 18, (60, 40, 40))
    for i in range(5): x = -110 + i * 55; p.rect(x - 14, -60, x + 14, -20, (110, 120, 136), TINTA, 1.4, 12)
    p.rect(-40, 20, 40, 80, (100, 40, 40), TINTA, 2)
    return _r(p.sprite("objeto", "cai"), rot)

def gas(w=420, h=220):
    """nuvem de gás esverdeada que cresce e ondula (Dyn em loop)"""
    rnd = random.Random(9); bolhas = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.5, 1.0), rnd.uniform(0, 6)) for _ in range(22)]
    def fn(tl, m):
        g = min(1.0, tl / 1.6); p = Pen(w + 200, h + 200)
        for bx, by, br, ph in bolhas:
            r = (30 + 40 * br) * (0.4 + 0.6 * g); x = bx * w / 2 * g + 10 * math.sin(tl * 1.3 + ph); y = by * h / 2 * g + 6 * math.cos(tl + ph)
            p.circ(x, y, r, (150, 190, 120, 70), None)
        return p.sprite("icone"), 0, 0
    return A.Dyn(fn, None, "icone", [(0.0, "vento", 0.4)], ref_t=2.0)

def mapa_rota(txt0, txt1, km, rot=None, curva=-0.35):
    """duas cidades ligadas por uma seta curva com a distância"""
    p = Pen(800, 300)
    p.circ(-260, 40, 9, VERM2, None); p.text(-260, 74, txt0, "alegi", 24, ROT)
    p.circ(260, 40, 9, VERM2, None); p.text(260, 74, txt1, "alegi", 24, ROT)
    p.paste(Q.seta(500, 0, VERM2, 4, curva * 400), -250, 40)
    p.text(0, -60, km, "mao", 44, VERM)
    s = p.sprite("linha", "desenha"); s.dir = (1, 0)
    return _r(s, rot)

def selva(rot=None, w=360, h=230):
    """recorte de mata fechada (árvores) com rio — para a Amazônia"""
    p = Pen(w + 60, h + 80)
    p.rect(-w / 2, -h / 2, w / 2, h / 2, (210, 226, 214), TINTA, 2, 6)
    p.poly([(-w / 2, h / 2 - 50), (-40, h / 2 - 30), (w / 2, h / 2 - 60), (w / 2, h / 2), (-w / 2, h / 2)], (120, 160, 190))
    rnd = random.Random(5)
    for i in range(26):
        x = rnd.uniform(-w / 2 + 20, w / 2 - 20); y = rnd.uniform(-h / 2 + 30, h / 2 - 70); r = rnd.uniform(16, 32)
        p.line([(x, y), (x, y + r * 1.4)], 3, (90, 70, 50)); p.circ(x, y, r, (46 + rnd.randint(0, 40), 110 + rnd.randint(0, 40), 60, 240), None)
    p.rect(-w / 2, -h / 2, w / 2, h / 2, None, TINTA, 2, 6)
    return _r(p.sprite("foto", "cai"), rot)

def heli_quebrado(rot=None):
    import helis
    return Q.objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0, dano=0.6), 260, rot, "cai")

def heli_noite(rot=None):
    import helis
    p = Pen(500, 400)
    p.paste(Q.objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0, cor=(50, 56, 60)), 260), 0, 20)
    p.paste(Q.lua(), 170, -110)
    return _r(p.sprite("objeto", "cai"), rot)

def grupos_spetsnaz():
    """quatro bonecos com chapéus diferentes: exército, inteligência, polícia, segurança"""
    p = Pen(1100, 500, 550, 420)
    for i, (ch, cor, nome) in enumerate((("capacete", None, "exército"), ("boina", (60, 110, 170), "inteligência militar"),
                                          ("quepe", (40, 50, 80), "polícia"), ("balaclava", None, "segurança"))):
        x = -330 + i * 220
        Q._corpo(p, x, 0.7, ch, cor, "serio", "pe"); p.text(x, 30, nome, "alegi", 22, ROT)
    return p.sprite("grupo", "desliza")
