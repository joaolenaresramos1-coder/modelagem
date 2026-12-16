"""PRÉVIA DINÂMICA (< 1 min): SAS — gancho + história + virada, no quadro branco com ação, fotos reais, sons e trilha.
Narração: roteiros/previa-sas_narracao.txt (Gemini, voz Brio, estilo roteiros/estilo_voz_aistudio.txt, pausas apertadas)."""
import os
import quadro as Q
import quadro_acao as A
from quadro import Pen, boneco, etiqueta, calendario, mao, texto, rotulo, riscado, bandeira, proibido, lua, paraquedista
from quadro import boina_icone, com_rotulo, VERM, VERM2, TINTA
import helis

FOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fotos", "sas")
JIPES = os.path.join(FOT, "Special_Air_Service_in_North_Africa_E_21337.jpg")
STIRLING = os.path.join(FOT, "Colonel_David_Stirling__founder_of_the_Special_Air_Service__with_an_SAS_jeep_patrol_in_North_Africa__18_January_1943._E21338.jpg")
BEGE = (212, 186, 132); AZUL = (50, 80, 140)

def linha_inimiga():
    p = Pen(300, 520)
    for y in range(-200, 200, 26): p.line([(0, y), (0, y + 14)], 4, VERM2)
    p.text(0, 228, "linhas inimigas", "alegi", 24, VERM)
    s = p.sprite("linha", "desenha"); s.dir = (0, 1); return s

def estrelas():
    p = Pen(400, 400)
    p.paste(lua(), 0, 0)
    for x, y in ((-90, -30), (80, -50), (-60, 50), (110, 30), (40, 70)):
        p.line([(x - 6, y), (x + 6, y)], 2, (200, 170, 70)); p.line([(x, y - 6), (x, y + 6)], 2, (200, 170, 70))
    p.text(0, 100, "de noite", "alegi", 22, Q.ROT)
    return p.sprite("icone", "cai")

def heli_negado():
    return proibido(Q.objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0), 130), 70)

ABERTURA = dict(inicio="quatro homens", paginas=[
    [("quatro homens", lambda: A.marcha(4, "boina", BEGE, dist=640), dict(x=820, y=640, borda=True)),
     ("atras das linhas", lambda: linha_inimiga(), dict(x=500, y=400)),
     ("inimigas", lambda: bandeira("alemanha", "território inimigo"), dict(x=1120, y=250, dt=0.3)),
     ("sem apoio nenhum", lambda: com_rotulo(heli_negado(), "sem apoio"), dict(x=230, y=300))],
])

ITENS = [
dict(titulo="SAS", apelido="a tropa que o mundo inteiro copiou", inicio="e assim que trabalha", icone=lambda: boina_icone(BEGE, AZUL),
     paginas=[
    [("mundo inteiro", lambda: bandeira("eua", "EUA"), dict(x=380, y=330)),
     ("inteiro copiou", lambda: bandeira("franca", "França"), dict(x=640, y=330, dt=0.15)),
     ("copiou", lambda: bandeira("brasil", "Brasil"), dict(x=900, y=330, dt=0.35)),
     ("e o mais curioso", lambda: boneco(None, None, "surpreso"), dict(x=200)),
     ("o nome deles", lambda: etiqueta("Special Air Service", 40), dict(x=640, y=560)),
     ("uma mentira", lambda: A.carimbo("MENTIRA", sz=44, ang=-9), dict(x=780, y=600, sobre=True, tremor=0.6))],
    [("special air service", lambda: A.digita("Special Air Service", 54, "alegb"), dict(x=640, y=300, foco=0.08)),
     ("servico aereo especial", lambda: A.digita("Serviço Aéreo Especial", 36, "alegi", Q.ROT), dict(x=640, y=380)),
     ("exercito britanico", lambda: bandeira("uk", "Exército britânico", 190, 120), dict(x=640, y=560))],
    [("nasceu em 1941", lambda: calendario(1941, "nasceu"), dict(x=200, y=430)),
     ("deserto do norte", lambda: A.foto_real(JIPES, 560, 380, "norte da África, 1943", zoom=(1.0, 1.18), pan=(0.1, 0.05), dur=8), dict(x=760, y=440))],
    [("a primeira missao", lambda: rotulo("1ª missão", 34, TINTA), dict(x=230, y=300)),
     ("um desastre", lambda: A.carimbo("DESASTRE", sz=40, ang=-7), dict(x=230, y=380, tremor=0.8)),
     ("saltaram de paraquedas", lambda: A.paraquedas_desce(3, True, queda=220, dur=1.5), dict(x=780, y=620)),
     ("no meio de uma tempestade", lambda: A.rajadas(700, 300), dict(x=780, y=380, sobre=True, borda=True)),
     ("tempestade", lambda: Q.vento("tempestade"), dict(x=230, y=560, dt=0.2))],
    [("dos 55", lambda: A.grade_homens(55, 20, rot="os 55 que saltaram"), dict(x=380, y=440, marcos=["voltaram"])),
     ("homens", lambda: A.contador(0, 55, 0.8, "homens", sz=84), dict(x=920, y=330)),
     ("so cerca de 20", lambda: A.contador(55, 20, 0.9, sub="voltaram", sz=84, prefixo="~"), dict(x=920, y=530, foco=0.15))],
    [("ai veio a virada", lambda: A.foto_real(STIRLING, 380, 380, "Stirling e a patrulha de jipes, 1943", zoom=(1.05, 1.25), pan=(0.12, 0.08), dur=6), dict(x=1000, y=430)),
     ("virada", lambda: mao("a virada", 60), dict(x=560, y=250, dt=0.2)),
     ("trocaram o paraquedas", lambda: proibido(paraquedista(s=0.3), 78), dict(x=170, y=470)),
     ("pelo jeep", lambda: A.jipe_chega(560, 1.3, rot="jipe com metralhadoras", largura=250), dict(x=540, y=560, borda=True))],
    [("de noite", lambda: estrelas(), dict(x=1130, y=270)),
     ("invadiam aerodromos", lambda: A.avioes_explodem(3, 250, 0.85, "aeródromos inimigos"), dict(x=560, y=400, marcos=["destruiam"], tremor=1.0)),
     ("inimigos", lambda: A.jipe_chega(700, 1.6, largura=220), dict(x=900, y=600, sobre=True, borda=True))],
    [("e o nome", lambda: etiqueta("Special Air Service", 40), dict(x=640, y=270, foco=0.08)),
     ("brigada de paraquedistas", lambda: A.fantasma(lambda: Q.grupo(4, "capacete", rot="brigada de paraquedistas"), 0.55), dict(x=430, y=620, marcos=["nunca existiu"])),
     ("nunca existiu", lambda: Q.check(False), dict(x=760, y=520, dt=0.2))],
    [("uma farsa", lambda: A.carimbo("FARSA", sz=64, ang=-10), dict(x=330, y=330, foco=0.2)),
     ("enganar os alemaes", lambda: boneco("capacete", (120, 124, 128), "surpreso", placa="??"), dict(x=760)),
     ("alemaes", lambda: bandeira("alemanha", "alemães"), dict(x=1110, y=400, dt=0.3))],
    [("pegou o nome falso", lambda: boneco("boina", BEGE, "orgulho", placa="SAS"), dict(x=260)),
     ("ficou com ele", lambda: calendario("hoje", None, ang=3), dict(x=780, y=420)),
     ("ate hoje", lambda: Q.check(True), dict(x=1020, y=430))],
    [("nome falso", lambda: riscado("nome falso", 62), dict(x=640, y=320, foco=0.12)),
     ("metodo verdadeiro", lambda: A.carimbo("MÉTODO VERDADEIRO", (40, 130, 60), 48, -4), dict(x=640, y=480, foco=0.18, tremor=0.8))],
]),
]

FIM = dict(inicio="e agora me conta", cartao="__fim__", paginas=[
    [("e agora me conta", lambda: boneco("boina", BEGE, "feliz", "aponta"), dict(x=130)),
     ("qual tropa especial", lambda: A.digita("qual tropa especial você quer ver?", 42), dict(x=700, y=300)),
     ("proximo video", lambda: mao("comenta aí", 60), dict(x=700, y=400)),
     ("video", lambda: A.setas_pulam((-120, 120), 70), dict(x=700, y=520, dt=0.2, sobre=True))],
])

INSCREVA = ["qual tropa especial"]
TRILHA = 0.13
