"""Cada tipo de tropa especial — PRÉVIA (SAS + Navy SEAL) no modelo quadro branco.
Render: python3 render_quadro.py storyboard_tropas_especiais narr.wav words.json saida.mp4 [--check --preview p.jpg]"""
import math, random
import quadro as Q
from quadro import Pen, boneco, grupo, etiqueta, numero, calendario, mao, texto, rotulo, riscado, bandeira, foto, objeto
from quadro import relogio, sino, tridente, boina_icone, livro, check, proibido, lua, vento, predio, paraquedista, aviao, bote
from quadro import seta, chamada, divisor, com_rotulo, VERM, VERM2, TINTA, AREIA, AREIA2
from kit import P, A, bg_ceu, bg_mar
import helis

BEGE = (212, 186, 132); AZUL_FRIO = (60, 110, 170)

# ------------------------------------------------------------------ desenhos próprios deste vídeo
def _dunas(im, d, jipes=0, piramides=False):
    d.rectangle(P((0, 0), (1280, 720)), fill=(214, 222, 232))
    for i, (y0, c) in enumerate(((430, (214, 190, 140)), (500, (200, 172, 120)), (580, (186, 158, 106)))):
        pts = [(x, y0 + 30 * math.sin(x / (170 + 40 * i) + i)) for x in range(0, 1300, 20)] + [(1280, 720), (0, 720)]
        d.polygon(P(*pts), fill=c)
    if piramides:
        for x, h in ((460, 230), (760, 180), (980, 120)):
            d.polygon(P((x - h * 1.05, 470), (x, 470 - h), (x + h * 1.05, 470)), fill=(190, 160, 110))
            d.polygon(P((x, 470 - h), (x + h * 1.05, 470), (x + 10, 470)), fill=(160, 130, 86))
    from storyboard_cada_helicoptero import jipe
    for i in range(jipes): jipe(d, 380 + i * 330, 600 - i * 40, 1.3 - i * 0.2, vira=1)

def foto_deserto(rot, jipes=2, piramides=False):
    return foto(lambda im, d: _dunas(im, d, jipes, piramides), rot, bg=None)

def foto_praia(rot):
    def cena(im, d):
        d.rectangle(P((0, 0), (1280, 720)), fill=(200, 210, 220))
        d.rectangle(P((0, 300), (1280, 440)), fill=(110, 130, 150))
        for k in range(8): d.line(P((0, 320 + k * 16), (1280, 316 + k * 16)), fill=(150, 170, 190), width=4)
        d.polygon(P((0, 430), (1280, 400), (1280, 720), (0, 720)), fill=(206, 190, 150))
        for i in range(9):
            x = 80 + i * 140 + (i % 2) * 40; y = 470 + (i % 3) * 70; s = 1.2 + (i % 3) * 0.3
            for a in (-0.7, 0.7, 0.0):
                d.line(P((x - 40 * s * math.cos(a), y + 30 * s), (x + 40 * s * math.cos(a), y - 30 * s * (1 if a else -0.2))), fill=(50, 50, 50), width=int(10 * s))
    return foto(cena, rot, bg=None)

def foto_londres(rot):
    def cena(im, d):
        d.rectangle(P((0, 0), (1280, 720)), fill=(200, 205, 212))
        x = 0
        for i in range(9):
            w = 140; h = 300 + (i * 37 % 90)
            d.rectangle(P((x, 560 - h), (x + w - 6, 600)), fill=(150 + (i % 3) * 20,) * 3)
            for r in range(4):
                for c in range(3): d.rectangle(P((x + 18 + c * 40, 600 - h + 30 + r * 60), (x + 40 + c * 40, 600 - h + 70 + r * 60)), fill=(80, 84, 92))
            x += w
        d.rectangle(P((0, 600), (1280, 720)), fill=(90, 90, 96))
    return foto(cena, rot, bg=None)

def tv(rot=None):
    p = Pen(500, 400)
    p.rect(-110, -80, 110, 70, (60, 60, 64), TINTA, 3, 12); p.rect(-94, -66, 70, 56, (200, 214, 226), TINTA, 2, 8)
    p.circ(90, -40, 7, (150, 150, 150), TINTA, 1.5); p.circ(90, -10, 7, (150, 150, 150), TINTA, 1.5)
    p.line([(-40, -80), (-70, -130)], 3); p.line([(40, -80), (70, -130)], 3)
    p.line([(-60, 70), (-70, 96)], 4); p.line([(60, 70), (70, 96)], 4)
    p.rect(-84, -58, -8, -36, (210, 40, 40), None, 4); p.text(-46, -47, "AO VIVO", "alegb", 15, (255, 255, 255))
    for i in range(3): p.rect(-60 + i * 40, 0, -40 + i * 40, 46, (120, 128, 140), None)
    s = p.sprite("icone", "cai")
    return com_rotulo(s, rot) if rot else s

def operador_rapel(rot=None):
    """fachada da embaixada com dois operadores de preto descendo de rapel do telhado até as janelas"""
    p = Pen(700, 700)
    p.paste(predio(None), 0, 0)
    op = boneco("balaclava", None, "serio", "levanta", s=0.3)
    for x, y in ((-84, -40), (28, -94)):
        p.line([(x, -152), (x, y - 92)], 1.6, (50, 50, 50), cap=False)
        p.paste(op, x, y)
    if rot: p.rotulo(rot, 12)
    return p.sprite("objeto", "cai")

def ourico(rot=None):
    """obstáculo de praia (ouriço tcheco): três vigas cruzadas"""
    p = Pen(300, 300)
    for a, b in (((-52, 40), (52, -40)), ((-52, -40), (52, 40)), ((-10, 52), (10, -56))):
        p.line([a, b], 11, (70, 70, 74)); p.line([a, b], 5, (110, 110, 116))
    s = p.sprite("objeto", "gira")
    return com_rotulo(s, rot) if rot else s

def explosao(r=70):
    p = Pen(400, 400); rnd = random.Random(5)
    pts = [(math.cos(i * math.pi / 9) * r * (1 if i % 2 == 0 else 0.55), math.sin(i * math.pi / 9) * r * (1 if i % 2 == 0 else 0.55)) for i in range(18)]
    p.poly(pts, (245, 170, 40), (200, 60, 30), 3)
    p.poly([(x * 0.55, y * 0.55) for x, y in pts], (255, 230, 120))
    return p.sprite("icone", "pop")

def grupo_bote(rot=None):
    p = Pen(900, 600, 450, 420); s = 0.62; n = 4; gap = 62
    for i in range(n): Q._corpo(p, (i - (n - 1) / 2) * gap, s, "capacete", None, "triste", "levanta")
    y = -286 * s
    p.rect(-140, y - 34, 140, y + 2, (44, 46, 50), TINTA, 2, 16); p.rect(-130, y - 22, 128, y - 10, (70, 72, 78), None, r=6)
    p.poly([(140, y - 34), (168, y - 48), (174, y - 34), (140, y + 2)], (44, 46, 50), TINTA, 2)
    top = [(-180 + i * 15, -6 + 5 * math.sin(i * 1.7)) for i in range(25)]; bot = [(180 - i * 15, 30 + 4 * math.sin(i * 2.3)) for i in range(25)]
    p.poly(top + bot, AREIA); p.line(top + bot + [top[0]], 1.6, AREIA2, cap=False)
    # redesenha os pés por cima da areia não é preciso: a areia vem depois dos corpos só no polígono de baixo
    if rot: p.rotulo(rot, 12)
    return p.sprite("grupo", "desliza")

def complexo(rot=None):
    """esconderijo murado: muro alto, casa de três andares"""
    p = Pen(600, 400)
    p.rect(-60, -130, 90, 40, (214, 206, 190), TINTA, 2.5)
    p.rect(-70, -140, 100, -128, (180, 172, 160), TINTA, 2)
    for r_ in range(3):
        for c in range(2): p.rect(-34 + c * 70, -110 + r_ * 48, -10 + c * 70, -84 + r_ * 48, (70, 76, 84), TINTA, 1.4)
    p.rect(-170, -30, 170, 50, (196, 184, 160), TINTA, 2.5)
    for i in range(12): p.line([(-170 + i * 30, -30), (-170 + i * 30, 50)], 1, (170, 158, 134), cap=False)
    s = p.sprite("objeto", "cai")
    return com_rotulo(s, rot) if rot else s

def heli_caido(rot=None):
    return objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", ang=-14, rotor=0.0, dano=0.5), 300, rot, "cai")

def jipe_obj(rot=None):
    from storyboard_cada_helicoptero import jipe
    return objeto(lambda d: jipe(d, 640, 400, 1.0), 220, rot, "desliza")

def fuzil_obj(modelo="m4", w=150):
    import fuzis
    return objeto(lambda d: fuzis.fuzil(d, 640, 360, 1.0, modelo, vivo=False), w)

def trio_letras(letra, pal):
    return etiqueta(letra, 34, ang=-2.0 if letra == "Air" else 3.0, rot=pal)

def duas_setas():
    p = Pen(800, 300)
    for x in (-170, 170): p.paste(seta(0, 80), x, -40)
    s = p.sprite("linha", "desenha"); s.dir = (0, 1); return s

def palavra_azul(t):
    return mao(t, 50, AZUL_FRIO)

# ------------------------------------------------------------------ roteiro visual
ITENS = [
dict(titulo="SAS", apelido="o molde de todas as outras", inicio="SAS o molde", icone=lambda: boina_icone(BEGE, (50, 80, 140)),
     paginas=[
    [("special air service", lambda: etiqueta("Special Air Service", 32), dict(x=250, y=330)),
     ("servico aereo especial", lambda: rotulo("Serviço Aéreo Especial", 26), dict(x=250, y=400)),
     ("exercito britanico", lambda: bandeira("uk", "Exército britânico"), dict(x=640, y=370)),
     ("o metodo e simples", lambda: boneco("boina", BEGE, "serio", placa="simples"), dict(x=980))],
    [("grupos pequenos", lambda: grupo(4, "boina", BEGE, rot="grupos pequenos")),
     ("de quatro homens", lambda: numero("4", "homens"), dict(y=430)),
     ("longe de qualquer apoio", lambda: proibido(objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0), 120), 64), dict(y=420)),
     ("eles entram escondidos", lambda: boneco("tatico", None, "serio", rot="entram escondidos")),
     ("fazem o estrago", lambda: aviao(True, "fazem o estrago", 0.8), dict(y=440))],
    [("e somem antes da resposta", lambda: seta(170, 0), dict(x=120, y=330)),
     ("deserto do norte", lambda: foto_deserto("norte da África", 1)),
     ("julho de 1941", lambda: calendario(1941, "julho")),
     ("o idealizador", lambda: boneco("quepe", (90, 80, 60), "orgulho", rot="David Stirling", s=1.12)),
     ("quase dois metros", lambda: numero("quase 2", "metros", "de altura", 60))],
    [("a primeira missao", lambda: calendario(1941, "novembro")),
     ("foi um desastre", lambda: mao("desastre"), dict(y=330)),
     ("saltaram de paraquedas", lambda: paraquedista(rot="salto")),
     ("tempestade de vento", lambda: vento("tempestade")),
     ("dos 55", lambda: numero("55", sub="saltaram")),
     ("so cerca de 20", lambda: numero("~20", sub="voltaram"))],
    [("sterling mudou o metodo", lambda: boneco("quepe", (90, 80, 60), "bravo", placa="novo método"), dict(x=90)),
     ("trocou paraquedas", lambda: proibido(paraquedista(), 74), dict(x=480, y=420)),
     ("pelo jeep", lambda: jipe_obj("jipe"), dict(x=730, y=470)),
     ("carregados de metralhadoras", lambda: com_rotulo(fuzil_obj("m4", 120), "metralhadoras"), dict(x=730, y=330)),
     ("aerodromos inimigos", lambda: bandeira("alemanha", "aeródromos inimigos", 110, 70), dict(x=960, y=440)),
     ("a noite", lambda: lua("à noite"), dict(x=1160, y=330))],
    [("segundo os registros", lambda: livro("SAS", rot="registros britânicos")),
     ("centenas de avioes", lambda: mao("centenas"), dict(y=360)),
     ("destruidos no chao", lambda: aviao(True, "destruídos no chão", 0.9)),
     ("o que quase ninguem sabe", lambda: boneco(None, None, "surpreso", placa="ninguém sabe"))],
    [("o nome e uma farsa", lambda: riscado("Special Air Service", 40), dict(x=330, y=320)),
     ("farsa", lambda: mao("farsa", 64), dict(x=330, y=420, dt=0.25)),
     ("brigada de paraquedistas", lambda: grupo(3, "capacete", rot="brigada de paraquedistas"), dict(x=800)),
     ("que nao existia", lambda: Q.check(False), dict(x=1060, y=560))],
    [("para os alemaes", lambda: bandeira("alemanha", "para enganar os alemães")),
     ("aerotransportadas", lambda: paraquedista(rot="tropas aerotransportadas")),
     ("no egito", lambda: foto_deserto("Egito", 0, True)),
     ("pegou o nome falso", lambda: boneco("quepe", (90, 80, 60), "feliz", placa="SAS")),
     ("e o nome ficou", lambda: Q.check(True), dict(y=420))],
    [("maio de 1980", lambda: calendario(1980, "maio")),
     ("em londres", lambda: foto_londres("Londres")),
     ("seis homens armados", lambda: numero("6", "homens armados")),
     ("a embaixada do ira", lambda: predio("embaixada do Irã")),
     ("26 refens", lambda: numero("26", "reféns"))],
    [("no sexto dia", lambda: calendario("6º dia", None, ang=2.0)),
     ("pelas janelas e pelo telhado", lambda: operador_rapel("janelas e telhado")),
     ("ao vivo na televisao", lambda: tv("ao vivo")),
     ("17 minutos", lambda: relogio("17 min"))],
    [("cinco dos seis", lambda: numero("5 de 6", sub="sequestradores mortos")),
     ("um refem foi morto", lambda: Q.morto("1 refém morto"), dict(y=600)),
     ("e o mundo copiou", lambda: mao("o mundo copiou", 54), dict(y=330))],
    [("a forca delta americana", lambda: bandeira("eua", "Força Delta")),
     ("por um oficial", lambda: boneco("quepe", (70, 80, 60), "serio", rot="serviu no SAS")),
     ("o lema da unidade", lambda: etiqueta("Quem ousa, vence", 32, -2.5), dict(y=330)),
     ("nome falso", lambda: riscado("nome", 40, novo="falso"), dict(y=500)),
     ("metodo verdadeiro", lambda: com_rotulo(Q.check(True), "método verdadeiro"), dict(y=500))],
]),
dict(titulo="Navy SEAL", apelido="o soldado que vem do mar", inicio="navy seal o soldado", icone=lambda: tridente(),
     paginas=[
    [("tres palavras em ingles", lambda: rotulo("três palavras em inglês", 26), dict(x=640, y=270)),
     ("mar", lambda: trio_letras("SEa", "mar"), dict(x=330, y=420)),
     ("ar", lambda: trio_letras("Air", "ar"), dict(x=640, y=420, dt=0.1)),
     ("terra", lambda: trio_letras("Land", "terra"), dict(x=950, y=420))],
    [("forca especial da marinha", lambda: bandeira("eua", "Marinha dos EUA")),
     ("chegam pela agua", lambda: bote("pela água", 3)),
     ("saltam de aviao", lambda: paraquedista(rot="pelo ar")),
     ("terra firme", lambda: boneco("tatico", None, "serio", segura=fuzil_obj("m4", 130), rot="em terra"))],
    [("os homens ras", lambda: boneco("mergulho", None, "serio", rot="homens-rã")),
     ("explodiam obstaculos", lambda: ourico("obstáculos"), dict(y=470)),
     ("nas praias", lambda: explosao(50), dict(y=380)),
     ("na normandia", lambda: foto_praia("Normandia")),
     ("em 1944", lambda: calendario(1944))],
    [("nasceram oficialmente", lambda: calendario(1962, "janeiro")),
     ("no governo kennedy", lambda: boneco(None, None, "feliz", rot="governo Kennedy")),
     ("curso de formacao", lambda: livro("BUD/S", (40, 60, 110), "curso de formação")),
     ("semana do inferno", lambda: mao("Semana do\nInferno", 54), dict(y=430))],
    [("cinco dias e meio", lambda: numero("5,5", "dias", "quase sem parar"), dict(x=160, y=420)),
     ("quatro horas de sono", lambda: numero("~4 h", sub="de sono na semana"), dict(x=420, y=420)),
     ("frio", lambda: palavra_azul("frio"), dict(x=660, y=300)),
     ("agua", lambda: palavra_azul("água"), dict(x=660, y=390)),
     ("areia", lambda: mao("areia", 50, (176, 134, 70)), dict(x=660, y=480)),
     ("bote de borracha", lambda: grupo_bote("bote na cabeça"), dict(x=1000, y=625))],
    [("quem quer desistir", lambda: boneco(None, None, "triste", rot="quer desistir")),
     ("toca um sino de latao", lambda: sino("sino de latão")),
     ("tres vezes", lambda: mao("3 vezes", 54), dict(y=360)),
     ("a maioria toca", lambda: mao("a maioria toca", 44), dict(y=480)),
     ("as estimativas", lambda: numero("70 a 80 %", sub="desistem", sz=60)),
     ("de desistencia", lambda: seta(0, 70), dict(y=560))],
    [("mas tem", lambda: boneco(None, None, "surpreso", placa="um porém"), dict(x=330)),
     ("o famoso", lambda: etiqueta("Time Seis", 40), dict(x=860, y=420))],
    [("em 1980", lambda: calendario(1980), dict(x=180)),
     ("so existiam dois", lambda: numero("2", sub="times SEAL existiam"), dict(x=450)),
     ("richard marcinko", lambda: boneco("quepe", (240, 240, 240), "orgulho", rot="Richard Marcinko"), dict(x=760)),
     ("de proposito", lambda: mao("6 de propósito", 46), dict(x=1060, y=400))],
    [("os sovieticos", lambda: bandeira("urss", "soviéticos")),
     ("outros times", lambda: mao("Time 3? 4? 5?", 46), dict(y=330)),
     ("maio de 2011", lambda: calendario(2011, "maio")),
     ("esconderijo de osama", lambda: complexo("esconderijo de Bin Laden")),
     ("no paquistao", lambda: bandeira("paquistao", "Paquistão", 120, 78))],
    [("cerca de 40 minutos", lambda: relogio("40 min")),
     ("caiu no patio", lambda: heli_caido("caiu no pátio")),
     ("mesmo assim", lambda: com_rotulo(Q.check(True), "a missão seguiu"))],
    [("comparado ao", lambda: com_rotulo(boina_icone(BEGE, (50, 80, 140)), "SAS"), dict(x=200, y=300)),
     ("o raciocinio e o mesmo", lambda: com_rotulo(tridente(0.8), "SEAL"), dict(x=1080, y=310)),
     ("grupo pequeno", lambda: rotulo("= grupo pequeno", 32, TINTA), dict(x=640, y=270)),
     ("surpresa", lambda: rotulo("= surpresa", 32, TINTA), dict(x=640, y=340)),
     ("saida rapida", lambda: rotulo("= saída rápida", 32, TINTA), dict(x=640, y=410)),
     ("a diferenca e o caminho", lambda: mao("o caminho", 50), dict(x=640, y=540)),
     ("chega pela agua", lambda: bote("pela água"), dict(x=1060, y=540))],
    [("quem nao toca o sino", lambda: proibido(sino(), 80), dict(x=420)),
     ("chega pelo mar", lambda: boneco("mergulho", None, "orgulho", placa="pelo mar"), dict(x=780))],
]),
]

FIM = dict(inicio="ses ou seal", cartao="se inscreve no canal", paginas=[
    [("ou seal", lambda: com_rotulo(boina_icone(BEGE, (50, 80, 140)), "SAS"), dict(x=360, y=250)),
     ("seal qual", lambda: mao("ou", 60), dict(x=640, y=250, dt=0.3)),
     ("qual te impressionou", lambda: com_rotulo(tridente(0.9), "SEAL"), dict(x=920, y=250)),
     ("impressionou mais", lambda: texto("qual te impressionou mais?", 38), dict(x=640, y=420)),
     ("comenta ai", lambda: mao("comenta aí", 64), dict(x=640, y=520)),
     ("embaixo", lambda: duas_setas(), dict(x=640, y=640))],
])

INSCREVA = ["navy seal o soldado"]
