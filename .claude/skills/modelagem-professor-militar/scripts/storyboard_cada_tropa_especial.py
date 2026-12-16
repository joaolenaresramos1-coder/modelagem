"""VÍDEO COMPLETO (dinâmico): Cada tipo de tropa especial — gancho + 9 tropas + fim.
Narração: roteiros/cada-tipo-de-tropa-especial_narracao.txt (Gemini, voz Brio, estilo roteiros/estilo_voz_aistudio.txt, pausas apertadas).
Regra de ritmo: cada ação termina >= 0,9 s antes da troca de página (o --check confere)."""
import math, os
import quadro as Q
import quadro_acao as A
import desenhos_tropas as D
from quadro import Pen, boneco, grupo, etiqueta, calendario, mao, texto, rotulo, riscado, bandeira, proibido, lua, paraquedista
from quadro import boina_icone, com_rotulo, relogio, sino, tridente, check, predio, livro, VERM, VERM2, TINTA, ROT
import helis
from storyboard_tropas_especiais import ourico, explosao, grupo_bote, complexo, fuzil_obj

FOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fotos")
def F(pasta, nome): return os.path.join(FOT, pasta, nome)
def existe(path): return os.path.exists(path) and os.path.getsize(path) > 2000

JIPES = F("sas", "Special_Air_Service_in_North_Africa_E_21337.jpg")
STIRLING = F("sas", "Colonel_David_Stirling__founder_of_the_Special_Air_Service__with_an_SAS_jeep_patrol_in_North_Africa__18_January_1943._E21338.jpg")
SEALS = F("seal", "2_Seals_aiming_with_their_weapons.jpg")
RH53 = F("delta", "RH-53Ds_fly_over_USS_Nimitz_April_1980.JPEG")
TABAS = F("delta", "Iranian_authorities_visiting_wreckage_of_U.S._aircraft_in_Tabas_desert__1_.jpg")
ALFA = F("spetsnaz", "Fsb_alpha_group.jpg")
AF8969 = F("gign", "Air_France_Flight_8969.png")
CIGS = F("fe", "CIGS_-_Manaus.jpg")

BEGE = (212, 186, 132); AZUL = (50, 80, 140); VERDE = (60, 110, 60); PRETO = (40, 40, 44); VERDE_OK = (40, 130, 60)

def foto(path, w, h, rot, reserva, **kw):
    """foto real se baixou; se não, o desenho de reserva"""
    if existe(path): return A.foto_real(path, w, h, rot, **kw)
    return reserva()

# ------------------------------------------------------------------ desenhos deste vídeo
def linha_inimiga(h=400):
    p = Pen(300, h + 120)
    for y in range(-h // 2, h // 2, 26): p.line([(0, y), (0, y + 14)], 4, VERM2)
    p.text(0, h // 2 + 28, "linhas inimigas", "alegi", 24, VERM)
    s = p.sprite("linha", "desenha"); s.dir = (0, 1); return s

def estrelas(txt="de noite"):
    p = Pen(400, 400)
    p.paste(lua(), 0, 0)
    for x, y in ((-90, -30), (80, -50), (-60, 50), (110, 30), (40, 70)):
        p.line([(x - 6, y), (x + 6, y)], 2, (200, 170, 70)); p.line([(x, y - 6), (x, y + 6)], 2, (200, 170, 70))
    p.text(0, 100, txt, "alegi", 22, ROT)
    return p.sprite("icone", "cai")

def heli_negado():
    return proibido(Q.objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0), 130), 70)

def seta_h(comp=150, cor=VERM2):
    p = Pen(comp + 80, 120); p.paste(Q.seta(comp, 0, cor, 5), -comp / 2, 0)
    s = p.sprite("linha", "desenha"); s.dir = (1, 0); return s

def bote_mar(n=4, rot=None):
    """bote com a equipe, boiando sobre o mar (linha d'água desenhada)"""
    p = Pen(760, 360, 380, 240)
    p.paste(Q.bote(None, n), 0, -6)
    ond = [(-300 + i * 12, 14 + 5 * math.sin(i * 0.9)) for i in range(51)]
    p.poly(ond + [(300, 70), (-300, 70)], (120, 160, 200, 200))
    p.line(ond, 2, (60, 100, 150), cap=False)
    if rot: p.text(0, 100, rot, "alegi", 22, ROT)
    return p.sprite("objeto", "desliza")

def terminal(rot=None):
    return predio(rot, ((0, 0, 0), (250, 210, 0), (210, 30, 30)))

def equipe12():
    return A.grade_homens(12, 12, cols=6, r=30, cor=VERDE, rot="uma equipe")

def boina_verde(): return boina_icone(VERDE, (230, 200, 80))
def boina_preta(): return boina_icone(PRETO, (200, 200, 200))
def boina_marrom(): return boina_icone((120, 90, 60), (230, 200, 80))
def caveira(): return D.caveira_faca(None, 0.8)

def delta_icone():
    p = Pen(200, 200); p.poly([(0, -46), (52, 40), (-52, 40)], (60, 60, 64), TINTA, 3); p.poly([(0, -20), (28, 26), (-28, 26)], (240, 236, 226))
    return p.sprite("icone", "cai")

EUA_COR = ((190, 30, 45), (255, 255, 255), (30, 45, 110)); CINZA3 = ((150, 150, 150),) * 3

def especialista(obj_fn, txt):
    return com_rotulo(obj_fn(), txt)

def morro(rot=None):
    """morro com casinhas coladas, beco e escadaria (área urbana)"""
    import random
    p = Pen(560, 420); rnd = random.Random(4)
    p.poly([(-230, 150), (-150, -60), (-20, -130), (120, -90), (230, 20), (230, 150)], (214, 200, 170), TINTA, 2)
    cores = [(214, 120, 90), (230, 200, 120), (150, 180, 200), (200, 200, 190), (180, 130, 160), (140, 170, 120)]
    for r_ in range(4):
        for c in range(6):
            x = -190 + c * 72 + (r_ % 2) * 20; y = 110 - r_ * 58 - (40 if abs(c - 2.5) < 2 else 0)
            if y < -120 or (c == 3): continue
            p.rect(x - 30, y - 40, x + 30, y + 10, cores[(r_ * 6 + c) % 6], TINTA, 1.6)
            p.rect(x - 10, y - 26, x + 6, y - 10, (70, 80, 90), None)
    for k in range(12):
        y = 140 - k * 18; x = 26 + k * 2
        p.line([(x - 16, y), (x + 16, y)], 2.2, (110, 100, 90), cap=False)
    s = p.sprite("objeto", "cai")
    return com_rotulo(s, rot) if rot else s

def pistas_reserva():
    return D.airliner("Air France 8969, Marselha", 0.55)

# ------------------------------------------------------------------ roteiro visual
ABERTURA = dict(inicio="um aviao sequestrado", paginas=[
    [("um aviao sequestrado", lambda: D.airliner("avião sequestrado", 0.6), dict(x=470, y=330)),
     ("mais de 200 pessoas", lambda: A.contador(0, 200, 0.9, "pessoas", sub="a bordo", prefixo="+"), dict(x=1020, y=330, foco=0.1))],
    [("um resgate a", lambda: D.mapa_rota("Israel", "Entebbe", "~4.000 km", "um resgate longe de casa"), dict(x=640, y=380)),
     ("de casa", lambda: bandeira("israel"), dict(x=200, y=560, dt=0.2))],
    [("uma tropa que usa", lambda: etiqueta("Special Air Service", 40), dict(x=480, y=330)),
     ("um nome falso", lambda: A.carimbo("NOME FALSO", sz=40, ang=-8), dict(x=520, y=420, sobre=True, tremor=0.6)),
     ("desde 1941", lambda: calendario(1941), dict(x=1010, y=380))],
    [("cada tipo de tropa especial", lambda: A.marcha(5, "tatico", PRETO, dist=640), dict(x=640, y=560, borda=True)),
     ("quase ninguem sabe", lambda: mao("o que quase ninguém sabe", 52), dict(x=640, y=290))],
])

ITENS = [
# ================================================================== SAS
dict(titulo="SAS", apelido="a tropa que o mundo inteiro copiou", inicio="sas a tropa que", icone=lambda: boina_icone(BEGE, AZUL),
     paginas=[
    [("4 homens", lambda: A.marcha(4, "boina", BEGE, dist=640), dict(x=820, y=640, borda=True)),
     ("atras das linhas", lambda: linha_inimiga(), dict(x=440, y=430)),
     ("sem apoio nenhum", lambda: com_rotulo(heli_negado(), "sem apoio"), dict(x=200, y=330)),
     ("esse e o metodo", lambda: mao("o método", 50), dict(x=1080, y=300))],
    [("e o mais curioso", lambda: boneco(None, None, "surpreso"), dict(x=200)),
     ("o nome dela", lambda: etiqueta("Special Air Service", 40), dict(x=680, y=400)),
     ("uma mentira", lambda: A.carimbo("MENTIRA", sz=44, ang=-9), dict(x=800, y=470, sobre=True, tremor=0.6))],
    [("special air service", lambda: A.digita("Special Air Service", 54, "alegb"), dict(x=640, y=290, foco=0.08)),
     ("servico aereo especial", lambda: A.digita("Serviço Aéreo Especial", 36, "alegi", ROT), dict(x=640, y=370)),
     ("exercito britanico", lambda: bandeira("uk", "Exército britânico", 190, 120), dict(x=640, y=550))],
    [("nasceu em 1941", lambda: calendario(1941, "nasceu"), dict(x=200, y=430)),
     ("deserto do norte", lambda: A.foto_real(JIPES, 560, 380, "SAS no norte da África", zoom=(1.0, 1.18), pan=(0.1, 0.05), dur=8), dict(x=760, y=440))],
    [("a primeira missao", lambda: rotulo("1ª missão", 34, TINTA), dict(x=230, y=300)),
     ("um desastre", lambda: A.carimbo("DESASTRE", sz=40, ang=-7), dict(x=230, y=380, tremor=0.8)),
     ("saltaram de paraquedas", lambda: A.paraquedas_desce(3, True, queda=220, dur=1.5), dict(x=780, y=620)),
     ("no meio de uma tempestade", lambda: A.rajadas(700, 300), dict(x=780, y=380, sobre=True, borda=True)),
     ("tempestade", lambda: Q.vento("tempestade"), dict(x=230, y=560, dt=0.2))],
    [("dos 55 homens", lambda: A.grade_homens(55, 20, rot="os 55 que saltaram"), dict(x=380, y=440, marcos=["cerca de 20"])),
     ("homens", lambda: A.contador(0, 55, 0.8, "homens", sz=84), dict(x=920, y=330)),
     ("cerca de 20 voltaram", lambda: A.contador(55, 20, 0.9, sub="voltaram", sz=84, prefixo="~"), dict(x=920, y=530, foco=0.15))],
    [("ai veio a virada", lambda: A.foto_real(STIRLING, 380, 380, "Stirling e a patrulha de jipes", zoom=(1.05, 1.25), pan=(0.12, 0.08), dur=7), dict(x=1010, y=430)),
     ("virada", lambda: mao("a virada", 60), dict(x=560, y=250, dt=0.2)),
     ("trocaram paraquedas", lambda: proibido(paraquedista(s=0.3), 78), dict(x=170, y=470)),
     ("pelo jeep", lambda: A.jipe_chega(560, 1.3, rot="jipe com metralhadoras", largura=250), dict(x=540, y=560, borda=True))],
    [("de noite", lambda: estrelas(), dict(x=1130, y=270)),
     ("invadiam aerodromos", lambda: A.avioes_explodem(3, 250, 0.85, "aeródromos inimigos"), dict(x=560, y=400, marcos=["destruiam"], tremor=1.0)),
     ("inimigos", lambda: A.jipe_chega(700, 1.6, largura=220), dict(x=900, y=600, sobre=True, borda=True))],
    [("e o nome", lambda: etiqueta("Special Air Service", 40), dict(x=640, y=270, foco=0.08)),
     ("brigada de paraquedistas", lambda: A.fantasma(lambda: Q.grupo(4, "capacete", rot="brigada de paraquedistas"), 0.55), dict(x=430, y=620, marcos=["nunca existiu"])),
     ("nunca existiu", lambda: check(False), dict(x=800, y=500, dt=0.2))],
    [("uma farsa", lambda: A.carimbo("FARSA", sz=64, ang=-10), dict(x=330, y=330, foco=0.2)),
     ("enganar os alemaes", lambda: boneco("capacete", (120, 124, 128), "surpreso", placa="??"), dict(x=760)),
     ("alemaes", lambda: bandeira("alemanha", "alemães"), dict(x=1110, y=400, dt=0.3))],
    [("pegou o nome falso", lambda: boneco("boina", BEGE, "orgulho", placa="SAS"), dict(x=260)),
     ("e ficou com ele", lambda: calendario("hoje", None, ang=3), dict(x=780, y=420)),
     ("ate hoje", lambda: check(True), dict(x=1020, y=430))],
    [("nome falso", lambda: riscado("nome falso", 62), dict(x=640, y=320, foco=0.12)),
     ("metodo verdadeiro", lambda: A.carimbo("MÉTODO VERDADEIRO", VERDE_OK, 48, -4), dict(x=640, y=480, foco=0.18, tremor=0.8))],
]),
# ================================================================== NAVY SEAL
dict(titulo="NAVY SEAL", apelido="o soldado que vem do mar", inicio="navy seal o soldado", icone=lambda: tridente(0.8),
     paginas=[
    [("seal junta tres palavras", lambda: etiqueta("Sea", 40, -3, "mar"), dict(x=330, y=330)),
     ("mar ar e", lambda: etiqueta("Air", 40, 2, "ar"), dict(x=640, y=330, dt=0.25)),
     ("e terra", lambda: etiqueta("Land", 40, -2, "terra"), dict(x=950, y=330)),
     ("a forca especial", lambda: tridente(1.0), dict(x=500, y=560)),
     ("marinha dos estados unidos", lambda: bandeira("eua", "Marinha dos EUA"), dict(x=790, y=560))],
    [("a origem sao os homens", lambda: boneco("mergulho", None, "serio", rot="homens-rã"), dict(x=200)),
     ("nadadores que explodiam", lambda: ourico("obstáculo na praia"), dict(x=640, y=500)),
     ("obstaculos nas praias", lambda: explosao(80), dict(x=640, y=430, sobre=True, tremor=0.9)),
     ("antes dos desembarques", lambda: rotulo("2ª Guerra Mundial", 30, TINTA), dict(x=1030, y=330))],
    [("os seals nasceram", lambda: foto(SEALS, 520, 340, "SEALs da Marinha dos EUA", lambda: grupo(3, "tatico", PRETO), zoom=(1.0, 1.15), pan=(0.08, 0.0)), dict(x=820, y=440)),
     ("janeiro de 1962", lambda: calendario("jan 1962", "nasceram"), dict(x=240, y=430, foco=0.08))],
    [("o curso tem uma fase", lambda: boneco("capacete", None, "triste", "levanta"), dict(x=170)),
     ("a semana do", lambda: mao("Semana do Inferno", 60), dict(x=680, y=270, tremor=0.5)),
     ("cinco dias e meio", lambda: A.contador(0, 5.5, 0.9, "dias", fmt="{:.1f}", sz=72), dict(x=560, y=470)),
     ("quatro horas de sono", lambda: A.contador(0, 4, 0.8, "horas", sub="de sono na semana", sz=72), dict(x=980, y=470))],
    [("frio agua areia", lambda: Q.vento("frio"), dict(x=200, y=330)),
     ("areia", lambda: rotulo("água, areia", 30, TINTA), dict(x=200, y=470)),
     ("um bote de borracha", lambda: grupo_bote("bote na cabeça"), dict(x=760, y=640))],
    [("quem quer desistir", lambda: sino("o sino"), dict(x=260, y=430)),
     ("toca o sino tres vezes", lambda: A.digita("dim... dim... dim", 46, "alegb", VERM), dict(x=760, y=330)),
     ("e a maioria toca", lambda: A.carimbo("A MAIORIA DESISTE", sz=40, ang=-5), dict(x=760, y=500, tremor=0.6))],
    [("mas tem um porem", lambda: boneco("tatico", PRETO, "surpreso"), dict(x=200)),
     ("o famoso team", lambda: A.contador(1, 6, 0.6, sub="o Time Seis", sz=120), dict(x=700, y=420, foco=0.15))],
    [("quando ele foi criado em 1980", lambda: calendario(1980), dict(x=190, y=430)),
     ("so existiam dois times", lambda: etiqueta("Time 1", 34, -3), dict(x=480, y=330)),
     ("dois team", lambda: etiqueta("Time 2", 34, 3), dict(x=720, y=330, dt=0.3)),
     ("o numero 6", lambda: etiqueta("Time 6", 40, -2), dict(x=600, y=500)),
     ("os sovieticos", lambda: com_rotulo(bandeira("urss"), "seis times?"), dict(x=1040, y=420))],
    [("em 2011", lambda: calendario(2011), dict(x=180, y=420)),
     ("esconderijo de osama", lambda: complexo("esconderijo de bin Laden"), dict(x=760, y=540)),
     ("osama milada", lambda: D.heli_noite("de noite"), dict(x=470, y=360, dt=0.2)),
     ("no paquistao", lambda: bandeira("paquistao", "Paquistão"), dict(x=1060, y=430))],
    [("quem nao toca o sino", lambda: proibido(sino(), 70), dict(x=260, y=420)),
     ("chega pelo mar", lambda: bote_mar(4, "chega pelo mar"), dict(x=780, y=470, foco=0.1))],
]),
# ================================================================== DELTA
dict(titulo="FORÇA DELTA", apelido="a unidade que o governo quase não comenta", inicio="forca delta a unidade", icone=lambda: delta_icone(),
     paginas=[
    [("criada em 1977", lambda: calendario(1977, "criada"), dict(x=180, y=430)),
     ("charles beckwith", lambda: boneco("quepe", (90, 100, 70), "serio", rot="cel. Charles Beckwith"), dict(x=560)),
     ("tinha servido no", lambda: boina_icone(BEGE, AZUL), dict(x=900, y=330)),
     ("britanico", lambda: bandeira("uk", "serviu no SAS"), dict(x=900, y=520, dt=0.3))],
    [("a ideia era copiar", lambda: etiqueta("SAS", 44, -3), dict(x=250, y=300)),
     ("copiar o modelo", lambda: seta_h(170), dict(x=470, y=300)),
     ("o modelo", lambda: etiqueta("Delta", 44, 3), dict(x=700, y=300, dt=0.4)),
     ("grupos pequenos", lambda: grupo(3, "tatico", PRETO, rot="grupos pequenos"), dict(x=860, y=640)),
     ("selecao durissima", lambda: rotulo("seleção duríssima", 30, TINTA), dict(x=250, y=450)),
     ("resgate de refens", lambda: rotulo("resgate de reféns", 30, TINTA), dict(x=250, y=540))],
    [("abril de 1980", lambda: calendario("abr 1980"), dict(x=180, y=420)),
     ("na embaixada", lambda: predio("embaixada dos EUA em Teerã", CINZA3), dict(x=640, y=460)),
     ("estados unidos inteira", lambda: bandeira("ira", "Irã"), dict(x=1060, y=420))],
    [("deu tudo errado", lambda: A.carimbo("DEU TUDO ERRADO", sz=44, ang=-6), dict(x=640, y=270, tremor=0.8)),
     ("deserto 1", lambda: foto(RH53, 470, 300, "helicópteros RH-53D da missão, 1980", lambda: D.heli_quebrado("Deserto Um"), zoom=(1.0, 1.15)), dict(x=430, y=500)),
     ("tempestade de areia", lambda: A.rajadas(380, 260), dict(x=1000, y=500, borda=True)),
     ("apresentaram defeito", lambda: D.heli_quebrado("defeito"), dict(x=1000, y=500, sobre=True, dt=0.2))],
    [("a missao foi cancelada", lambda: foto(TABAS, 470, 320, "no deserto de Tabas, Irã, depois da missão", lambda: D.heli_quebrado(), zoom=(1.0, 1.12)), dict(x=400, y=450)),
     ("foi cancelada", lambda: A.carimbo("CANCELADA", sz=56, ang=-8), dict(x=930, y=430, foco=0.1, tremor=0.8, dt=0.3))],
    [("na retirada", lambda: Q.objeto(lambda d: helis.heli(d, 640, 360, 1.0, "blackhawk", rotor=0.0), 220, None, "desliza"), dict(x=330, y=380)),
     ("bateu num aviao de transporte", lambda: D.c130("avião de transporte", 0.55), dict(x=760, y=420)),
     ("de transporte", lambda: explosao(90), dict(x=560, y=400, sobre=True, tremor=1.0, dt=0.3)),
     ("oito militares", lambda: A.contador(0, 8, 0.6, sub="militares mortos", sz=84), dict(x=640, y=600, borda=True))],
    [("o que quase ninguem sabe", lambda: mao("o que quase ninguém sabe", 54), dict(x=640, y=300)),
     ("esse fracasso mudou tudo", lambda: A.carimbo("O FRACASSO MUDOU TUDO", sz=46, ang=-5), dict(x=640, y=470, foco=0.12, tremor=0.6))],
    [("um comando so para operacoes especiais", lambda: etiqueta("comando de operações especiais", 32, -2), dict(x=430, y=330)),
     ("unidade de helicopteros", lambda: D.heli_noite("helicópteros que voam à noite"), dict(x=900, y=500))],
    [("nasceu do erro", lambda: riscado("erro", 70), dict(x=400, y=380)),
     ("virou referencia", lambda: A.carimbo("REFERÊNCIA", VERDE_OK, 56, -6), dict(x=860, y=400, foco=0.15, tremor=0.7))],
]),
# ================================================================== SPETSNAZ
dict(titulo="SPETSNAZ", apelido="o nome que assusta no Ocidente", inicio="spetsnaz o nome que", icone=lambda: bandeira("russia", w=120, h=78),
     paginas=[
    [("a maioria entende errado", lambda: boneco(None, None, "surpreso", placa="1 unidade?"), dict(x=220)),
     ("nao e uma unidade", lambda: riscado("uma unidade", 56), dict(x=760, y=380, foco=0.1)),
     ("uma unidade", lambda: A.carimbo("ERRADO", sz=44, ang=-8), dict(x=760, y=500, dt=0.3))],
    [("a palavra e uma abreviacao", lambda: A.digita("spets + naz", 60, "alegb"), dict(x=640, y=300)),
     ("em russo", lambda: bandeira("russia", "em russo"), dict(x=640, y=570)),
     ("designacao especial", lambda: mao("“designação especial”", 52), dict(x=640, y=420))],
    [("dezenas de unidades", lambda: grupos_sp(), dict(x=640, y=600, borda=True)),
     ("do exercito da inteligencia", lambda: rotulo("dezenas de unidades", 32, TINTA), dict(x=640, y=270))],
    [("o grupo alfa", lambda: foto(ALFA, 520, 340, "Grupo Alfa (FSB)", lambda: grupo(3, "balaclava"), zoom=(1.0, 1.15), pan=(0.05, 0.03)), dict(x=820, y=440)),
     ("criado em 1974", lambda: calendario(1974, "criado"), dict(x=230, y=330)),
     ("dentro da kgb", lambda: etiqueta("KGB", 44, -4), dict(x=230, y=540))],
    [("dezembro de 1979", lambda: calendario("dez 1979"), dict(x=180, y=420)),
     ("palacio do presidente", lambda: D.palacio("palácio presidencial"), dict(x=600, y=460)),
     ("em kabul", lambda: bandeira("afeganistao", "Cabul, Afeganistão"), dict(x=1040, y=380)),
     ("o presidente foi morto", lambda: Q.morto("presidente morto"), dict(x=1040, y=600, sobre=True))],
    [("nem toda operacao deu certo", lambda: A.carimbo("NEM TUDO DEU CERTO", sz=40, ang=-5), dict(x=640, y=270)),
     ("em 2002", lambda: calendario(2002), dict(x=180, y=460)),
     ("teatro e moscou", lambda: D.teatro("teatro em Moscou"), dict(x=600, y=500)),
     ("usaram um gas", lambda: D.gas(380, 200), dict(x=600, y=430, sobre=True, borda=True))],
    [("cerca de 130 refens", lambda: A.contador(0, 130, 1.0, sub="reféns morreram", prefixo="~", sz=96), dict(x=640, y=380, foco=0.12)),
     ("a maioria por causa do gas", lambda: rotulo("a maioria pelo gás", 32, VERM), dict(x=640, y=560))],
    [("spetsnaz nao e um time", lambda: riscado("um time", 64), dict(x=400, y=380)),
     ("e uma categoria", lambda: A.carimbo("CATEGORIA", VERDE_OK, 56, -6), dict(x=860, y=400, foco=0.15, tremor=0.7))],
]),
# ================================================================== GIGN
dict(titulo="GIGN", apelido="a tropa de elite que usa revólver", inicio="gign a tropa de elite", icone=lambda: bandeira("franca", w=120, h=78),
     paginas=[
    [("o grupo de intervencao", lambda: boneco("balaclava", None, "serio", rot="GIGN"), dict(x=200)),
     ("armaria francesa", lambda: bandeira("franca", "Gendarmaria"), dict(x=560, y=360)),
     ("uma forca policial", lambda: etiqueta("polícia", 36, -3), dict(x=880, y=330)),
     ("status militar", lambda: etiqueta("+ status militar", 36, 3), dict(x=880, y=460))],
    [("nasceu em 1974", lambda: calendario(1974, "nasceu"), dict(x=180, y=420)),
     ("massacre dos atletas", lambda: etiqueta("Munique, 1972", 38, -3), dict(x=620, y=330)),
     ("a franca percebeu", lambda: boneco("quepe", (40, 50, 110), "triste", placa="??"), dict(x=1030)),
     ("nao tinha uma equipe", lambda: rotulo("sem equipe para crises", 28, TINTA), dict(x=620, y=470))],
    [("o momento mais famoso", lambda: mao("o momento mais famoso", 50), dict(x=640, y=290)),
     ("dezembro de 1994", lambda: calendario("dez 1994"), dict(x=430, y=480)),
     ("em marcelha", lambda: rotulo("Marselha", 40, TINTA), dict(x=860, y=480))],
    [("quatro terroristas", lambda: grupo(4, "balaclava", (120, 40, 40), rot="4 sequestradores"), dict(x=230, y=640)),
     ("um aviao da air france", lambda: D.airliner("voo 8969 da Air France", 0.55), dict(x=860, y=360)),
     ("mais de 200 pessoas", lambda: A.contador(0, 200, 0.8, sub="pessoas a bordo", prefixo="+", sz=66), dict(x=860, y=610))],
    [("o plano era jogar", lambda: D.airliner(None, 0.45), dict(x=400, y=300)),
     ("sobre paris", lambda: D.torre_eiffel("Paris"), dict(x=900, y=480)),
     ("paris", lambda: Q.seta(300, 120, VERM2, 5, -60), dict(x=560, y=360, dt=0.3))],
    [("o gign invadiu o aviao", lambda: foto(AF8969, 500, 340, "reconstituição em 3D do assalto", pistas_reserva, zoom=(1.0, 1.15), pan=(0.06, 0.0)), dict(x=420, y=440)),
     ("os quatro sequestradores morreram", lambda: rotulo("4 sequestradores mortos", 30, VERM), dict(x=1020, y=400)),
     ("nenhum passageiro morreu", lambda: A.carimbo("0 PASSAGEIROS MORTOS", VERDE_OK, 30, -4), dict(x=1020, y=500, tremor=0.5))],
    [("o detalhe que pouca gente sabe", lambda: mao("o detalhe", 54), dict(x=640, y=260)),
     ("a arma simbolo", lambda: D.revolver("Manurhin MR73", 1.4), dict(x=640, y=470, foco=0.15)),
     ("um revolver frances", lambda: bandeira("franca", "francês"), dict(x=1060, y=470))],
    [("arma antiga", lambda: riscado("arma antiga", 54), dict(x=400, y=330)),
     ("trabalha moderna", lambda: rotulo("trabalha moderna", 40, TINTA), dict(x=880, y=330)),
     ("vale a precisao", lambda: A.carimbo("PRECISÃO", VERDE_OK, 60, -6), dict(x=640, y=500, foco=0.15, tremor=0.7))],
]),
# ================================================================== SAYERET MATKAL
dict(titulo="SAYERET MATKAL", apelido="o resgate mais longe de casa", inicio="sairet mattical o resgate", icone=lambda: bandeira("israel", w=120, h=86),
     paginas=[
    [("e unidade de reconhecimento", lambda: etiqueta("reconhecimento", 38, -3), dict(x=640, y=300)),
     ("do estado maior", lambda: bandeira("israel", "Estado-Maior de Israel"), dict(x=420, y=500)),
     ("criada em 1957", lambda: calendario(1957, "criada"), dict(x=880, y=500))],
    [("junho de 1976", lambda: calendario("jun 1976"), dict(x=180, y=420)),
     ("foi sequestrado", lambda: D.airliner("Air France sequestrado", 0.5), dict(x=630, y=340)),
     ("entebbe em uganda", lambda: bandeira("uganda", "Entebbe, Uganda"), dict(x=1060, y=370))],
    [("mais de cem refens", lambda: A.contador(0, 100, 0.9, sub="reféns", prefixo="+", sz=90), dict(x=330, y=420, foco=0.1)),
     ("velho terminal", lambda: terminal("o velho terminal"), dict(x=860, y=470))],
    [("israel estava cerca de", lambda: D.mapa_rota("Israel", "Entebbe", "~4.000 km"), dict(x=640, y=420, foco=0.1)),
     ("4 mil quilometros", lambda: bandeira("israel"), dict(x=380, y=600, dt=0.2))],
    [("na noite de 3 para 4 de julho", lambda: estrelas("noite de 3 para 4 de julho"), dict(x=1080, y=290)),
     ("avioes de transporte pousaram", lambda: D.c130("aviões de transporte", 0.65), dict(x=530, y=430)),
     ("no escuro", lambda: rotulo("pouso no escuro", 30, TINTA), dict(x=530, y=600))],
    [("o que quase ninguem sabe", lambda: mao("o que quase ninguém sabe", 48), dict(x=640, y=260)),
     ("o mercedes preto", lambda: D.mercedes("Mercedes preto", 1.1), dict(x=470, y=470)),
     ("carro do ditador", lambda: boneco("quepe", (70, 100, 60), "serio", rot="Idi Amin"), dict(x=1000)),
     ("e de amin", lambda: A.carimbo("FALSO", sz=44, ang=-8), dict(x=470, y=440, sobre=True, tremor=0.6, dt=0.3))],
    [("durou poucos minutos", lambda: relogio("poucos minutos"), dict(x=200, y=430)),
     ("102 refens", lambda: A.contador(0, 102, 0.9, sub="reféns resgatados", sz=84), dict(x=640, y=380, foco=0.1)),
     ("tres morreram", lambda: A.contador(0, 3, 0.5, sub="morreram na troca de tiros", sz=64), dict(x=1010, y=550))],
    [("o unico soldado de", lambda: boneco("boina", (120, 90, 60), "serio"), dict(x=380)),
     ("ioni netanyahu", lambda: etiqueta("Yoni Netanyahu", 40, -3, "o comandante"), dict(x=820, y=400, foco=0.08))],
    [("um carro falso", lambda: riscado("carro falso", 56), dict(x=400, y=360)),
     ("um resgate verdadeiro", lambda: A.carimbo("RESGATE VERDADEIRO", VERDE_OK, 44, -5), dict(x=820, y=480, foco=0.15, tremor=0.7))],
]),
# ================================================================== BOINAS VERDES
dict(titulo="BOINAS VERDES", apelido="os professores da guerra", inicio="boinas verdes os professores", icone=boina_verde,
     paginas=[
    [("forcas especiais do exercito", lambda: bandeira("eua", "Exército dos EUA"), dict(x=400, y=380)),
     ("criadas em 1952", lambda: calendario(1952, "criadas"), dict(x=860, y=400))],
    [("e aqui o filme mente", lambda: D.claquete("o filme"), dict(x=200, y=380)),
     ("mente", lambda: A.carimbo("MENTE", sz=44, ang=-8), dict(x=200, y=470, dt=0.2, tremor=0.6)),
     ("um homem sozinho", lambda: boneco("tatico", None, "bravo", rot="um homem sozinho"), dict(x=640)),
     ("e o contrario", lambda: mao("é o contrário", 50), dict(x=1010, y=350))],
    [("nao e invadir predio", lambda: proibido(predio(None, CINZA3), 80), dict(x=230, y=420)),
     ("e ensinar", lambda: boneco("boina", VERDE, "feliz", "aponta"), dict(x=520)),
     ("treinar organizar", lambda: grupo(3, None, (150, 130, 90), rot="forças locais"), dict(x=900, y=640))],
    [("eles trabalham em equipes", lambda: equipe12(), dict(x=440, y=450, foco=0.1)),
     ("12 homens", lambda: A.contador(0, 12, 0.7, "homens", sub="por equipe", sz=90), dict(x=960, y=420))],
    [("especialistas em armas", lambda: com_rotulo(fuzil_obj("m4", 170), "armas"), dict(x=200, y=400)),
     ("engenharia", lambda: D.chave("engenharia"), dict(x=480, y=400)),
     ("comunicacao", lambda: D.radio("comunicação"), dict(x=760, y=400)),
     ("e medicina", lambda: D.cruz_medica("medicina"), dict(x=1060, y=400)),
     ("dois de cada", lambda: mao("dois de cada", 54), dict(x=640, y=580))],
    [("boina verde nao era permitida", lambda: proibido(boina_verde(), 70), dict(x=230, y=420)),
     ("oficial em 1961", lambda: calendario(1961), dict(x=560, y=420)),
     ("kennedy aprovou", lambda: etiqueta("Kennedy aprovou", 36, -3), dict(x=920, y=360)),
     ("aprovou o uso", lambda: check(True), dict(x=920, y=500, dt=0.2))],
    [("o lema e em latim", lambda: A.digita("De Oppresso Liber", 58, "alegb"), dict(x=640, y=330, foco=0.08)),
     ("libertar os oprimidos", lambda: mao("libertar os oprimidos", 50), dict(x=640, y=470))],
    [("12 homens que", lambda: grupo(6, "boina", VERDE, s=0.56, gap=70), dict(x=420, y=640)),
     ("valem um batalhao", lambda: A.carimbo("= 1 BATALHÃO", VERDE_OK, 44, -6), dict(x=960, y=420, foco=0.12, tremor=0.6))],
]),
# ================================================================== BOPE
dict(titulo="BOPE", apelido="a caveira do Rio de Janeiro", inicio="bop a caveira do rio", icone=caveira,
     paginas=[
    [("batalhao de operacoes", lambda: A.digita("Batalhão de Operações Policiais Especiais", 40, "alegb"), dict(x=640, y=300)),
     ("policia militar do rio", lambda: bandeira("brasil", "PM do Rio de Janeiro"), dict(x=640, y=500))],
    [("o primeiro erro comum", lambda: boneco(None, None, "surpreso"), dict(x=200)),
     ("nao e do exercito", lambda: riscado("Exército", 60, novo="Polícia"), dict(x=700, y=400, foco=0.1)),
     ("e policia", lambda: check(True), dict(x=1050, y=400))],
    [("comecou em 1978", lambda: calendario(1978, "núcleo"), dict(x=300, y=420)),
     ("virou batalhao em 1991", lambda: seta_h(180), dict(x=640, y=420)),
     ("1991", lambda: calendario(1991, "batalhão"), dict(x=980, y=420, dt=0.2))],
    [("combate em area urbana", lambda: morro("área urbana"), dict(x=420, y=450)),
     ("becos escadarias", lambda: rotulo("becos", 34, TINTA), dict(x=950, y=300)),
     ("ruas estreitas", lambda: rotulo("escadarias e ruas estreitas", 28, TINTA), dict(x=950, y=400)),
     ("e refens", lambda: rotulo("reféns", 34, VERM), dict(x=950, y=500))],
    [("o simbolo e uma caveira", lambda: D.caveira_faca("o símbolo", 1.3), dict(x=330, y=430, foco=0.1)),
     ("com o filme tropa de elite", lambda: D.claquete("Tropa de Elite (2007)"), dict(x=900, y=420))],
    [("o filme veio de um livro", lambda: livro("Elite da Tropa", rot="o livro"), dict(x=400, y=420)),
     ("ex oficiais", lambda: grupo(2, "boina", PRETO, rot="ex-oficiais do BOPE"), dict(x=860, y=640))],
    [("fada preta", lambda: boneco("boina", PRETO, "serio", rot="fada preta"), dict(x=380)),
     ("oficio de policia", lambda: A.carimbo("OFÍCIO DE POLÍCIA", sz=44, ang=-5), dict(x=850, y=420, foco=0.12, tremor=0.6))],
]),
# ================================================================== FE BRASIL
dict(titulo="FORÇAS ESPECIAIS (BRASIL)", apelido="os kids pretos", inicio="forcas especiais do exercito brasileiro", icone=boina_preta,
     paginas=[
    [("brigada de operacoes especiais", lambda: etiqueta("Brigada de Operações Especiais", 34, -2), dict(x=640, y=310)),
     ("em goiania", lambda: bandeira("brasil", "Goiânia"), dict(x=640, y=500))],
    [("lembra o dos boinas verdes", lambda: boina_verde(), dict(x=200, y=330)),
     ("grupos pequenos", lambda: grupo(3, "boina", PRETO, rot="grupos pequenos"), dict(x=520, y=640)),
     ("longe de qualquer apoio", lambda: com_rotulo(heli_negado(), "sem apoio"), dict(x=200, y=540)),
     ("atras das linhas inimigas", lambda: linha_inimiga(330), dict(x=880, y=430))],
    [("acoes de comandos", lambda: etiqueta("Ações de Comandos", 36, -3, "1º curso"), dict(x=300, y=400)),
     ("so depois tenta", lambda: seta_h(140), dict(x=640, y=400)),
     ("o curso de forcas especiais", lambda: etiqueta("Forças Especiais", 36, 3, "depois"), dict(x=970, y=400))],
    [("o terreno que poucos", lambda: D.selva(None, 420, 260), dict(x=640, y=460, foco=0.1)),
     ("a amazonia", lambda: mao("a Amazônia", 60), dict(x=640, y=640, borda=True))],
    [("centro de instrucao de guerra na selva", lambda: foto(CIGS, 520, 340, "CIGS, em Manaus", lambda: D.selva("CIGS"), zoom=(1.0, 1.15)), dict(x=440, y=440)),
     ("em manaus", lambda: rotulo("Manaus", 36, TINTA), dict(x=980, y=330)),
     ("criado em 1964", lambda: calendario(1964, "criado"), dict(x=980, y=500))],
    [("a tecnologia ajuda pouco", lambda: proibido(D.radio(), 70), dict(x=300, y=420)),
     ("quem conhece o terreno", lambda: boneco("boina", PRETO, "orgulho", rot="conhece o terreno"), dict(x=820))],
    [("treinados para onde", lambda: D.selva(None, 300, 200), dict(x=330, y=430)),
     ("o mapa nao ajuda", lambda: A.carimbo("SEM MAPA", sz=50, ang=-6), dict(x=860, y=430, foco=0.12, tremor=0.6))],
]),
]

def grupos_sp(): return D.grupos_spetsnaz()

FIM = dict(inicio="agora me conta aqui", cartao="__fim__", paginas=[
    [("agora me conta", lambda: boneco("boina", BEGE, "feliz", "aponta"), dict(x=130)),
     ("qual dessas tropas", lambda: A.digita("qual tropa te impressionou mais?", 42), dict(x=700, y=300)),
     ("se voce aprendeu", lambda: mao("comenta aí", 60), dict(x=700, y=400)),
     ("ate o proximo video", lambda: A.setas_pulam((-120, 120), 70), dict(x=700, y=520, sobre=True))],
])

INSCREVA = ["se inscreve no canal"]
TRILHA = 0.13
