"""VÍDEO: As maiores farsas da guerra — gancho + 5 farsas + fim (quadro branco dinâmico, PERSONAGENS EM MOVIMENTO).
Narração: roteiros/maiores-farsas-da-guerra_narracao.txt (Gemini, voz Brio, estilo roteiros/estilo_voz_aistudio.txt).
Todo personagem é um ator (atores.py): entra andando/correndo, aponta, leva susto, fala, comemora, cai..."""
import os
import quadro as Q
import quadro_acao as A
import atores as AT
import desenhos_farsas as DF
import desenhos_tropas as DT
from quadro import Pen, etiqueta, calendario, mao, texto, rotulo, riscado, bandeira, proibido, check, relogio, com_rotulo
from quadro import VERM, VERM2, TINTA, ROT

FOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fotos", "farsas")
def F(nome): return os.path.join(FOT, nome)
def foto(nome, w, h, rot, reserva, **kw):
    path = F(nome) if nome else ""
    if nome and os.path.exists(path) and os.path.getsize(path) > 2000: return A.foto_real(path, w, h, rot, **kw)
    return reserva()

PRETO = (36, 36, 40); CINZA_AL = (120, 124, 128); VERDE_OK = (40, 130, 60); CAQUI = (150, 130, 90)
def ator(*a, **k): return AT.ator(*a, **k)
def alemao(acoes=(), rot=None, **k): return ator("quepe", CINZA_AL, "serio", acoes, rot=rot, **k)
def monty(acoes=(), rot=None, **k): return ator("boina", PRETO, "serio", acoes, rot=rot, **k)
def espiao(acoes=(), rot=None, **k): return ator("fedora", None, "serio", acoes, rot=rot, **k)

ABERTURA = dict(inicio="quatro soldados levantaram", paginas=[
    [("quatro soldados levantaram", lambda: DF.levantam_tanque(t_lev=0.9), dict(x=640, y=620, foco=0.1)),
     ("um tanque de guerra", lambda: mao("com as mãos?", 50), dict(x=640, y=250, dt=0.3))],
    [("um cadaver", lambda: Q.morto("um cadáver"), dict(x=330, y=560)),
     ("enganou hitler", lambda: alemao([("coca", 0.1)], "o comando alemão", vira=-1), dict(x=880))],
    [("espiao inventou 27", lambda: espiao([("escreve", 0.0)], entra=("anda", 300, 1.0)), dict(x=230)),
     ("27 espioes", lambda: DF.rede_27(rot="que nunca existiram", cps=20), dict(x=780, y=440))],
    [("hoje voce vai conhecer", lambda: mao("as maiores farsas da guerra", 54), dict(x=640, y=280)),
     ("aconteceram de verdade", lambda: A.carimbo("TUDO VERDADE", VERDE_OK, 50, -6), dict(x=640, y=460, tremor=0.6))],
])

ITENS = [
# ================================================================== 1. EXÉRCITO FANTASMA
dict(titulo="O EXÉRCITO FANTASMA", apelido="a tropa que lutava com balões", inicio="o exercito fantasma a tropa", icone=lambda: DF.tanque(None, 0.45),
     paginas=[
    [("em 1944", lambda: calendario(1944), dict(x=170, y=420)),
     ("uma unidade secreta", lambda: AT.turma(4, "capacete", None, entra=("anda", 460, 1.6), rot="~1.100 homens", s=0.6), dict(x=640, y=640, borda=True)),
     ("fingir ser um exercito", lambda: mao("fingir ser um exército inteiro", 46), dict(x=700, y=280))],
    [("muitos deles eram artistas", lambda: ator(None, None, "feliz", [("escreve", 0.0)], entra=("anda", 300, 1.2), rot="pintores"), dict(x=260)),
     ("pintores", lambda: DF.cavalete(), dict(x=440, y=640, dt=0.6)),
     ("desenhistas", lambda: ator("capacete", None, "feliz", [("aponta", 0.1)], rot="desenhistas"), dict(x=760)),
     ("estudantes de arte", lambda: ator(None, None, "orgulho", [("acena", 0.1)], vira=-1, rot="estudantes de arte"), dict(x=1050))],
    [("era de borracha", lambda: DF.infla_tanque(0.9, 1.8, rot="tanque inflável"), dict(x=480, y=520, foco=0.08)),
     ("cerca de 40 quilos", lambda: A.contador(0, 40, 0.8, "kg", sub="um tanque de mentira", sz=86), dict(x=1020, y=420))],
    [("visto de um aviao", lambda: DF.aviao_passa(1000, 2.0, s=0.7), dict(x=640, y=250, borda=True, sobre=True)),
     ("parecia uma divisao", lambda: DF.fileira_tanques(4, 0.42, "uma divisão blindada?"), dict(x=640, y=560))],
    [("caminhoes com alto falantes", lambda: DF.caminhao_som("alto-falante"), dict(x=300, y=520)),
     ("sons gravados", lambda: DF.ondas(txt="BRRRUM"), dict(x=300, y=380, sobre=True, borda=True)),
     ("operadores de radio", lambda: ator("capacete", None, "serio", [("escreve", 0.0)], rot="operador de rádio"), dict(x=800)),
     ("imitavam unidades", lambda: DF.radio_mesa(), dict(x=960, y=600)),
     ("nem estavam ali", lambda: DF.ondas(cor=(60, 90, 160)), dict(x=990, y=420, sobre=True, borda=True))],
    [("dois franceses de bicicleta", lambda: DF.ciclistas(420, 1.8, "dois franceses"), dict(x=330, y=640, borda=True)),
     ("quatro soldados levantarem", lambda: DF.levantam_tanque(t_lev=0.8, s=0.46, gap=74), dict(x=990, y=640, borda=True)),
     ("de mais de 30 toneladas", lambda: A.contador(0, 30, 0.8, "toneladas", prefixo="+", sz=70), dict(x=640, y=290))],
    [("um soldado so respondeu", lambda: ator("capacete", None, "feliz", [("comemora", "m0")], fala=(0.0, 2.0), rot="soldado americano"), dict(x=300, marcos=["muito fortes"])),
     ("os americanos sao muito fortes", lambda: A.digita("“os americanos são muito fortes”", 40), dict(x=780, y=360))],
    [("a unidade ficou", lambda: A.carimbo("SECRETO", sz=64, ang=-8), dict(x=420, y=420, tremor=0.6)),
     ("ate 1996", lambda: calendario(1996, "revelado só em"), dict(x=900, y=430))],
    [("exercito de borracha", lambda: riscado("exército de borracha", 54), dict(x=640, y=330)),
     ("resultado de verdade", lambda: A.carimbo("RESULTADO DE VERDADE", VERDE_OK, 46, -5), dict(x=640, y=480, foco=0.15, tremor=0.7))],
]),
# ================================================================== 2. NAVIOS ZEBRA
dict(titulo="NAVIOS ZEBRA", apelido="a camuflagem que não escondia nada", inicio="navios zebra a camuflagem", icone=lambda: DF.navio(None, 0.35, mar=False),
     paginas=[
    [("primeira guerra mundial", lambda: etiqueta("1ª Guerra Mundial", 40, -3), dict(x=640, y=270)),
     ("os submarinos alemaes", lambda: DF.submarino_torpedo(1.4, rot="submarino alemão"), dict(x=640, y=480, borda=True)),
     ("um atras do outro", lambda: rotulo("um navio afundado atrás do outro", 30, VERM), dict(x=640, y=640))],
    [("nao dava pra esconder", lambda: DF.navio("navio cinza", 0.7, 0.0), dict(x=330, y=450)),
     ("pintor britanico norman", lambda: ator(None, None, "serio", [("pensa", 0.0), ("aponta", "m0")], entra=("anda", 260, 1.0), vira=-1, rot="Norman Wilkinson, pintor"), dict(x=850, marcos=["ideia contraria"])),
     ("impossivel de entender", lambda: mao("impossível de entender", 46), dict(x=850, y=280))],
    [("listras curvas e manchas", lambda: DF.pinta_navio(1.0, 1.6, rot="pintura “dazzle”"), dict(x=380, y=480, foco=0.12)),
     ("em preto e branco", lambda: foto("dazzle_lake_winooski_1919.jpg", 400, 300, "navio americano pintado, 1919 (foto real)", lambda: DF.navio()), dict(x=960, y=440))],
    [("pra acertar o torpedo", lambda: DF.periscopio(True, 160, "pelo periscópio"), dict(x=380, y=440)),
     ("o comandante do submarino", lambda: alemao([("binoculo", 0.0), ("coca", "m0")], "comandante do submarino", vira=-1), dict(x=900, marcos=["com as listras"])),
     ("a direcao e a velocidade", lambda: rotulo("direção? velocidade?", 30, VERM), dict(x=380, y=695))],
    [("milhares de navios", lambda: foto("dazzle_mauretania_1918.jpg", 420, 290, "o transatlântico Mauretania, 1918 (foto real)", lambda: DF.fileira_navios(), crop=(0.0, 0.08, 1.0, 1.0)), dict(x=380, y=450)),
     ("na gra bretanha", lambda: bandeira("uk"), dict(x=900, y=330)),
     ("e nos estados unidos", lambda: bandeira("eua"), dict(x=900, y=500))],
    [("o que quase ninguem sabe", lambda: mao("o que quase ninguém sabe", 50), dict(x=640, y=270)),
     ("nao se sabe se funcionou", lambda: ator("quepe", (40, 50, 90), "serio", [("nega", 0.1), ("coca", 1.4)], rot="a Marinha"), dict(x=330)),
     ("nunca aprovaram", lambda: A.carimbo("NUNCA PROVADO", sz=48, ang=-6), dict(x=820, y=470, tremor=0.6))],
    [("e conta se que picasso", lambda: ator(None, None, "feliz", [("aponta", "m0")], entra=("anda", 260, 1.0), fala=("m1", 2.0), rot="Picasso (desenho)"), dict(x=260, marcos=["camuflado", "fomos nos"])),
     ("um canhao camuflado", lambda: DF.canhao_camuflado("canhão camuflado"), dict(x=640, y=540)),
     ("fomos nos que fizemos isso", lambda: A.digita("“fomos nós que fizemos isso”", 36), dict(x=850, y=300)),
     ("era cubismo", lambda: etiqueta("cubismo", 40, 4), dict(x=1050, y=420))],
    [("nao escondia", lambda: riscado("escondia", 60), dict(x=420, y=380)),
     ("confundia", lambda: A.carimbo("CONFUNDIA", VERDE_OK, 58, -6), dict(x=860, y=400, foco=0.15, tremor=0.7))],
]),
# ================================================================== 3. O FALSO GENERAL
dict(titulo="O FALSO GENERAL", apelido="o sósia de Montgomery", inicio="o falso general o sosia", icone=lambda: Q.boina_icone(PRETO, (220, 200, 120)),
     paginas=[
    [("maio de 1944", lambda: calendario("mai 1944"), dict(x=170, y=420)),
     ("para o dia d", lambda: etiqueta("faltam dias para o Dia D", 26, -3), dict(x=230, y=600)),
     ("os alemaes vigiavam", lambda: alemao([("binoculo", 0.0)], "espiões alemães", vira=-1, entra=("anda", 200, 0.9)), dict(x=1060)),
     ("bernard montgomery", lambda: foto("montgomery_boina.jpg", 300, 380, "o general Montgomery (foto real)", lambda: monty([("continencia", 0.3)], "gen. Montgomery"), crop=(0.42, 0.05, 0.88, 0.55)), dict(x=640, y=440))],
    [("acharam um ator", lambda: ator("boina", PRETO, "feliz", [("acena", 0.2)], entra=("anda", 260, 1.0), rot="o ator: Clifton James"), dict(x=830)),
     ("muito parecido com ele", lambda: monty([("susto", 0.2)], "Montgomery", vira=1), dict(x=420)),
     ("tenente no proprio exercito", lambda: rotulo("era tenente do próprio exército", 28, TINTA), dict(x=640, y=280))],
    [("ele passou dias imitando", lambda: ator("boina", PRETO, "serio", [("fala", "m0"), ("continencia", "m1")], entra=("anda", 420, 1.6), rot="o treino"), dict(x=380, marcos=["de falar", "bater continencia"])),
     ("o jeito de andar", lambda: rotulo("andar", 34, VERM), dict(x=850, y=330)),
     ("de falar", lambda: rotulo("falar", 34, VERM), dict(x=850, y=420)),
     ("bater continencia", lambda: rotulo("bater continência", 34, VERM), dict(x=850, y=510))],
    [("voou pra gibraltar", lambda: DF.rota_aviao([(-300, 40), (-60, -60), (260, 30)], ["Londres", "Gibraltar", "Argel"], 2.0), dict(x=640, y=330)),
     ("desfilando como se fosse", lambda: monty([("acena", 0.1)], "o falso Montgomery", entra=("anda", 380, 1.4)), dict(x=640, borda=True))],
    [("a ideia era fazer os alemaes", lambda: alemao([("pensa", 0.0)], "comando alemão"), dict(x=330)),
     ("a invasao ainda ia demorar", lambda: relogio("ainda vai demorar?"), dict(x=820, y=420))],
    [("agora o detalhe", lambda: mao("o detalhe", 54), dict(x=640, y=270)),
     ("tinha perdido um dedo", lambda: DF.dedo_falso("perdeu um dedo na 1ª Guerra"), dict(x=430, y=470, marcos=["um dedo falso"])),
     ("fizeram um dedo falso", lambda: A.carimbo("DEDO FALSO", sz=40, ang=-6), dict(x=880, y=460))],
    [("nao bebia nem fumava", lambda: proibido(DF.cigarro_copo(), 100), dict(x=380, y=430)),
     ("o sosia tambem teve que parar", lambda: ator("boina", PRETO, "triste", [("nega", 0.1)], rot="o sósia"), dict(x=860))],
    [("ninguem sabe ao certo", lambda: alemao([("coca", 0.0)], "caíram?"), dict(x=175)),
     ("a historia virou filme", lambda: DT.claquete("virou filme (1958)"), dict(x=420, y=420)),
     ("fez os dois papeis", lambda: ator("boina", PRETO, "feliz", [("acena", 0.1)], rot="ele mesmo"), dict(x=730)),
     ("o de montgomery", lambda: monty([("continencia", 0.1)], "Montgomery", vira=-1), dict(x=1110))],
    [("mesma cara", lambda: rotulo("mesma cara", 50, TINTA), dict(x=420, y=380)),
     ("outro homem", lambda: A.carimbo("OUTRO HOMEM", sz=52, ang=-6), dict(x=860, y=400, foco=0.15, tremor=0.7))],
]),
# ================================================================== 4. GARBO
dict(titulo="GARBO", apelido="o espião que inventou 27 espiões", inicio="o espiao que inventou", icone=lambda: DF.maquina_escrever(),
     paginas=[
    [("juan pujol garcia", lambda: espiao([("maos_quadril", 0.1)], "Juan Pujol García", entra=("anda", 300, 1.2)), dict(x=230)),
     ("odiava os nazistas", lambda: proibido(bandeira("alemanha"), 70), dict(x=530, y=400)),
     ("se ofereceu aos britanicos", lambda: bandeira("uk", "britânicos"), dict(x=870, y=380)),
     ("foi recusado", lambda: A.carimbo("RECUSADO", sz=44, ang=-8), dict(x=870, y=545, tremor=0.6))],
    [("fez o contrario", lambda: mao("fez o contrário", 54), dict(x=640, y=270)),
     ("espiao dos alemaes", lambda: alemao([("aponta", 0.2)], "os alemães", vira=-1), dict(x=980)),
     ("por conta propria", lambda: espiao([("acena", 0.0)], "Garbo", entra=("anda", 300, 1.0)), dict(x=330))],
    [("de lisboa", lambda: DT.mapa_rota("Lisboa", "Londres", "fingia estar em Londres"), dict(x=640, y=330)),
     ("um guia turistico", lambda: DF.guia_londres(), dict(x=300, y=560)),
     ("mapas e revistas", lambda: espiao([("escreve", 0.0)]), dict(x=640, y=700, borda=True)),
     ("acreditaram em tudo", lambda: check(True), dict(x=980, y=560))],
    [("os britanicos perceberam", lambda: ator("coco", None, "surpreso", [("susto", 0.0), ("aponta", 0.8)], rot="espionagem britânica"), dict(x=300)),
     ("o nome de codigo", lambda: A.carimbo("GARBO", sz=70, ang=-8), dict(x=800, y=420, foco=0.12, tremor=0.7))],
    [("uma rede de cerca de 27", lambda: DF.rede_27(rot="27 agentes que não existiam"), dict(x=430, y=430)),
     ("ate salario", lambda: DF.dinheiro_voa(rot="salário pago pelos alemães"), dict(x=1040, y=430))],
    [("ai veio a maior missao", lambda: calendario("jun 1944", "Dia D: 6 de junho"), dict(x=330, y=420)),
     ("o dia d", lambda: foto("dia_d_omaha_1944.jpg", 460, 330, "Dia D, praia de Omaha (foto real)", lambda: A.marcha(4, "capacete", None, dist=520)), dict(x=860, y=440))],
    [("exercito inteiro no sudeste", lambda: DF.mapa_mancha(0.8), dict(x=480, y=440, foco=0.08)),
     ("general patton", lambda: foto("patton_1943.jpg", 230, 290, "gen. Patton (foto real)", lambda: ator("capacete", (90, 100, 70), "orgulho", [("aponta", 0.2)]), crop=(0.0, 0.0, 1.0, 0.75)), dict(x=1070, y=380)),
     ("barcos de mentira", lambda: DF.fileira_tanques(2, 0.3, "tanques de borracha"), dict(x=1070, y=640)),
     ("nao existia", lambda: A.carimbo("NÃO EXISTIA", sz=40, ang=-6), dict(x=470, y=330, tremor=0.6))],
    [("garbo avisou os alemaes", lambda: espiao([("escreve", 0.0)], "Garbo"), dict(x=200)),
     ("a normandia era so", lambda: foto("normandia_praia_1944.jpg", 380, 280, "Normandia, junho de 1944 (foto real)", lambda: DF.maquina_escrever()), dict(x=580, y=380)),
     ("uma distracao", lambda: etiqueta("“só distração”", 30, -4), dict(x=580, y=640)),
     ("o ataque de verdade", lambda: A.digita("“o ataque real: Calais”", 38, "alegb", VERM), dict(x=1010, y=420))],
    [("hitler acreditou", lambda: AT.turma(4, "quepe", CINZA_AL, acoes=[("binoculo", 0.0)], rot="tropas alemãs em Calais", s=0.56), dict(x=560, y=640)),
     ("por semanas", lambda: relogio("semanas"), dict(x=1060, y=420))],
    [("parece piada", lambda: ator("fedora", None, "feliz", [("ri", 0.0)], rot="Garbo"), dict(x=270)),
     ("cruz de ferro", lambda: DF.medalhas(), dict(x=760, y=430, foco=0.1))],
    [("um espiao", lambda: rotulo("um espião", 50, TINTA), dict(x=400, y=380)),
     ("27 mentiras", lambda: A.carimbo("27 MENTIRAS", sz=54, ang=-6), dict(x=860, y=400, foco=0.15, tremor=0.7))],
]),
# ================================================================== 5. MINCEMEAT
dict(titulo="OPERAÇÃO MINCEMEAT", apelido="o morto que enganou Hitler", inicio="o morto que enganou hitler", icone=lambda: DF.pasta_corrente(None),
     paginas=[
    [("1943", lambda: calendario(1943), dict(x=170, y=420)),
     ("invadir a sicilia", lambda: etiqueta("alvo: Sicília", 40, -3), dict(x=560, y=300)),
     ("obvio demais", lambda: A.carimbo("ÓBVIO DEMAIS", sz=44, ang=-6), dict(x=560, y=420, tremor=0.6)),
     ("ate churchill disse", lambda: foto("churchill_1943.jpg", 260, 320, "Churchill, 1943 (foto real)", lambda: ator("coco", None, "bravo", [("aponta", 0.1)]), crop=(0.12, 0.1, 0.92, 0.75)), dict(x=1000, y=400)),
     ("so um tolo", lambda: A.digita("“só um tolo não perceberia”", 30), dict(x=1000, y=620))],
    [("uma ideia macabra", lambda: ator("quepe", (40, 50, 90), "serio", [("pensa", 0.0), ("aponta", "m0")], rot="oficiais britânicos"), dict(x=280, marcos=["usaram morto"])),
     ("usaram morto", lambda: Q.morto(), dict(x=800, y=600))],
    [("corpo de glendor michael", lambda: Q.morto("Glyndwr Michael, galês sem-teto"), dict(x=330, y=560)),
     ("morrido em londres", lambda: rotulo("morreu em Londres", 26, TINTA), dict(x=330, y=680)),
     ("criaram para ele uma vida", lambda: DF.identidade(), dict(x=860, y=400, foco=0.1))],
    [("no bolso", lambda: DF.bolso(), dict(x=640, y=420, foco=0.08)),
     ("cobranca do banco", lambda: ator(None, None, "surpreso", [("maos_cabeca", 0.0)], s=0.7), dict(x=1110, y=652))],
    [("presa o corpo", lambda: DF.pasta_corrente("cartas secretas"), dict(x=190, y=430)),
     ("na grecia e na sardanha", lambda: DF.mapa_med(0.2), dict(x=860, y=440))],
    [("um submarino britanico", lambda: DF.corpo_deriva(3.0, "o corpo foi solto no mar"), dict(x=560, y=470, borda=True)),
     ("a praia de melva", lambda: ator(None, None, "serio", [("susto", "m0")], entra=("anda", 220, 1.0), vira=-1, rot="pescador", s=0.7), dict(x=1150, y=560, marcos=["a espanha era neutra"]))],
    [("cheia de espioes alemaes", lambda: espiao([("escreve", 0.0)], "espiões alemães copiam"), dict(x=300)),
     ("as cartas foram copiadas", lambda: bandeira("espanha", "Espanha neutra"), dict(x=640, y=330)),
     ("chegaram ate hitler", lambda: etiqueta("até Hitler", 40, 3), dict(x=980, y=420))],
    [("reforcos para grecia", lambda: A.marcha(4, "capacete", CINZA_AL, dist=520, rot="reforços alemães para a Grécia"), dict(x=420, y=640, borda=True)),
     ("em julho de 1943", lambda: calendario("jul 1943"), dict(x=980, y=420))],
    [("os aliados desembarcaram", lambda: DF.mapa_med(0.0), dict(x=430, y=420, marcos=["na sicilia"])),
     ("na sicilia", lambda: foto("patton_sicilia_1943.jpg", 330, 260, "Patton na Sicília, 11 jul 1943 (foto real)", lambda: check(True)), dict(x=1020, y=420))],
    [("o tumulo em melva", lambda: DF.lapide(), dict(x=500, y=620, marcos=["acrescentaram o nome"])),
     ("so em 1998", lambda: calendario(1998), dict(x=950, y=420))],
    [("um homem que ninguem conhecia", lambda: rotulo("um homem que ninguém conhecia", 40, TINTA), dict(x=640, y=330)),
     ("milhares de vidas", lambda: A.carimbo("MILHARES DE VIDAS", VERDE_OK, 46, -5), dict(x=640, y=470, foco=0.15, tremor=0.7))],
]),
]

FIM = dict(inicio="agora me conta aqui", cartao="__fim__", paginas=[
    [("agora me conta", lambda: ator("capacete", None, "feliz", [("aponta", 0.2)], entra=("anda", 260, 1.0)), dict(x=175)),
     ("qual dessas farsas", lambda: A.digita("qual farsa foi a mais genial?", 44), dict(x=700, y=300)),
     ("se voce gostou", lambda: mao("comenta aí", 60), dict(x=700, y=400)),
     ("ate o proximo video", lambda: A.setas_pulam((-120, 120), 70), dict(x=700, y=520, sobre=True))],
])

INSCREVA = ["se inscreve no canal"]
TRILHA = 0.13
