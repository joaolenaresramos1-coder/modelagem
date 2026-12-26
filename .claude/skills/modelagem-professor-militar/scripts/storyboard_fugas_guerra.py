"""VÍDEO: As fugas mais impossíveis da guerra — gancho + 5 fugas + fim (quadro branco dinâmico, PERSONAGENS EM MOVIMENTO).
Narração: roteiros/fugas-impossiveis-da-guerra_narracao.txt (Gemini, voz Brio, estilo roteiros/estilo_voz_aistudio.txt).
Física: túnel debaixo do chão, quem anda pisa em algo, barco flutua, planador desce planando."""
import os
import quadro as Q
import quadro_acao as A
import atores as AT
import desenhos_fugas as DG
import desenhos_tropas as DT
from quadro import etiqueta, calendario, mao, rotulo, riscado, bandeira, check, relogio, com_rotulo
from quadro import VERM, VERM2, TINTA, ROT

FOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fotos", "fugas")
def F(nome): return os.path.join(FOT, nome)
def foto(nome, w, h, rot, reserva, **kw):
    path = F(nome) if nome else ""
    if nome and os.path.exists(path) and os.path.getsize(path) > 2000: return A.foto_real(path, w, h, rot, **kw)
    return reserva()

CINZA_AL = (120, 124, 128); VERDE_OK = (40, 130, 60)
def ator(*a, **k): return AT.ator(*a, **k)
def guarda(acoes=(), rot=None, **k): return ator("quepe", CINZA_AL, "serio", acoes, rot=rot, **k)

ABERTURA = dict(inicio="prisioneiros cavaram um tunel", paginas=[
    [("prisioneiros cavaram um tunel", lambda: DG.tunel_corte(), dict(x=330, y=330, foco=0.1)),
     ("de 100 metros", lambda: mao("100 metros", 50), dict(x=640, y=100))],
    [("esconderam a terra", lambda: DG.pinguim(460, 3.0, "a terra saía pela calça"), dict(x=900, y=600))],
    [("um alemao pulou de um trem", lambda: DG.trem_pulo(3.6, 0.9), dict(x=640, y=560)),
     ("atravessou um rio congelado", lambda: rotulo("e atravessou um rio congelado", 30, VERM), dict(x=640, y=230))],
    [("construiram um aviao", lambda: DG.castelo("um avião… dentro de um castelo", 0.8, planador_no_teto=True), dict(x=640, y=520))],
    [("hoje voce vai conhecer", lambda: mao("as fugas mais impossíveis da guerra", 52), dict(x=640, y=280)),
     ("aconteceram de verdade", lambda: A.carimbo("TUDO VERDADE", VERDE_OK, 50, -6), dict(x=640, y=460, tremor=0.6))],
])

ITENS = [
# ================================================================== 1. CAVALO DE MADEIRA
dict(titulo="O CAVALO DE MADEIRA", apelido="o túnel que ninguém viu", inicio="o cavalo de madeira o tunel", icone=lambda: DG.cavalo(),
     paginas=[
    [("1943 stalag luft", lambda: calendario(1943), dict(x=170, y=420)),
     ("um campo alemao para aviadores", lambda: DG.campo("Stalag Luft III, campo para aviadores aliados"), dict(x=760, y=560))],
    [("os guardas vigiavam tudo", lambda: guarda([("binoculo", 0.0)], "guarda alemão", entra=("anda", 240, 1.0)), dict(x=300)),
     ("perto da cerca era descoberto", lambda: A.carimbo("DESCOBERTO", sz=52, ang=-6), dict(x=860, y=420, tremor=0.6))],
    [("tres prisioneiros tiveram uma ideia", lambda: AT.turma(3, None, None, acoes=[("pensa", 0.0)], rot="três prisioneiros", s=0.6), dict(x=330, y=640)),
     ("montaram um cavalo de ginastica", lambda: DG.cavalo(), dict(x=880, y=600)),
     ("madeira de caixotes", lambda: A.digita("feito com madeira de caixotes", 26), dict(x=880, y=660))],
    [("todo dia os colegas levavam", lambda: DG.saltos_cavalo(2.4, corte=False, cerca=True), dict(x=600, y=450)),
     ("perto da cerca", lambda: A.digita("sempre no mesmo lugar, perto da cerca", 26), dict(x=380, y=215)),
     ("horas a fio", lambda: A.digita("horas a fio", 30, "mao", VERM), dict(x=980, y=215))],
    [("so que dentro do cavalo", lambda: DG.saltos_cavalo(2.4, corte=True, cerca=True, rot="por dentro: um homem cavando"), dict(x=600, y=430, foco=0.1))],
    [("ele fechava o buraco", lambda: DG.fecha_buraco(2.2), dict(x=380, y=420)),
     ("voltava escondido dentro do cavalo", lambda: DG.cavalo("e voltava dentro do cavalo"), dict(x=950, y=380)),
     ("junto com o saco de terra", lambda: DG.sacos(rot="junto com a terra, em sacos"), dict(x=950, y=620))],
    [("foram mais de tres meses", lambda: relogio("mais de 3 meses"), dict(x=330, y=420)),
     ("cerca de 30 metros", lambda: A.contador(0, 30, 0.8, "metros de túnel"), dict(x=900, y=420))],
    [("em outubro de 1943", lambda: calendario("out 1943"), dict(x=170, y=420)),
     ("os tres fugiram por ele", lambda: AT.turma(3, None, None, entra=("corre", 420, 1.4), s=0.55), dict(x=680, y=640))],
    [("e os tres chegaram a suecia", lambda: DG.rota([(-60, 120), (-110, -10), (60, -130)], ["Sagan", "Stettin", "Suécia"], 2.0, w=420, h=320, rotulos_pos={2: -26}), dict(x=480, y=420)),
     ("chegaram a suecia", lambda: AT.turma(3, None, None, acoes=[("comemora", 0.3)], s=0.5), dict(x=1000, y=620))],
    [("os guardas vigiavam o chao", lambda: mao("vigiavam o chão", 48), dict(x=640, y=280)),
     ("ninguem vigiava a ginastica", lambda: A.carimbo("NINGUÉM VIGIAVA A GINÁSTICA", VERDE_OK, 34, -4), dict(x=640, y=440, foco=0.15, tremor=0.7))],
]),
# ================================================================== 2. VON WERRA
dict(titulo="O ALEMÃO QUE FUGIU", apelido="Franz von Werra", inicio="o alemao que fugiu", icone=lambda: bandeira("alemanha", w=120, h=78),
     paginas=[
    [("von werra era um piloto", lambda: ator("aviador", None, "orgulho", [("bracos_cruzados", 0.2)], entra=("anda", 220, 1.0), rot="Franz von Werra (desenho)"), dict(x=200)),
     ("derrubado sobre a inglaterra", lambda: DG.aviao_pousa_barriga(2.6, "Inglaterra, 1940: pouso de barriga"), dict(x=800, y=560))],
    [("ele tentou fugir duas vezes", lambda: mao("tentou fugir 2 vezes", 46), dict(x=640, y=230)),
     ("se disse piloto holandes", lambda: ator("aviador", None, "feliz", [("fala", 0.0)], fala=(0.0, 1.6), rot="“sou holandês!”"), dict(x=200)),
     ("um caca britanico", lambda: DG.caca_cabine(), dict(x=690, y=520)),
     ("foi preso na cabine", lambda: guarda([("aponta", 0.0)], "guarda britânico", entra=("corre", 260, 0.9), vira=-1), dict(x=1110))],
    [("mandaram ele para o canada", lambda: DG.rota([(250, -20), (-250, 30)], ["Inglaterra", "Canadá"], 1.8, rot="longe de tudo", w=640, h=240), dict(x=640, y=400))],
    [("em janeiro de 1941", lambda: calendario("jan 1941"), dict(x=640, y=280)),
     ("ele pulou pela janela do trem", lambda: DG.trem_pulo(3.6, 0.8), dict(x=640, y=600))],
    [("andou ate o rio sao lourenco", lambda: DG.travessia_gelo(5.0, "rio São Lourenço"), dict(x=640, y=470)),
     ("parte a pe", lambda: A.digita("parte a pé, no gelo…", 30, "mao", VERM), dict(x=380, y=220)),
     ("parte num barco", lambda: A.digita("…parte de barco", 30, "mao", VERM), dict(x=900, y=220))],
    [("que ainda nao estavam na guerra", lambda: bandeira("eua", "EUA: ainda fora da guerra"), dict(x=300, y=400)),
     ("passou pelo mexico", lambda: DG.rota([(-280, -80), (-300, 10), (-200, 120), (260, -90)], ["EUA", "México", "América do Sul", "Alemanha"], 2.6, w=700, h=320), dict(x=820, y=420))],
    [("o alemao que escapou", lambda: etiqueta("“o alemão que escapou”", 36, -3), dict(x=640, y=260)),
     ("um dos rarissimos", lambda: ator("aviador", None, "orgulho", [("continencia", 0.2)]), dict(x=330)),
     ("voltar para casa", lambda: A.digita("um dos raríssimos que voltaram para casa", 28), dict(x=840, y=450))],
]),
# ================================================================== 3. LINHA COMETA
dict(titulo="A LINHA COMETA", apelido="a jovem que atravessava montanhas", inicio="a linha cometa a jovem", icone=lambda: DG.documento_falso(),
     paginas=[
    [("aviadores aliados derrubados", lambda: AT.turma(3, "aviador", None, entra=("anda", 360, 1.6), rot="aviadores derrubados", s=0.55), dict(x=400, y=640)),
     ("sem ser vistos", lambda: guarda([("binoculo", 0.0)], "patrulha alemã", vira=-1), dict(x=1050))],
    [("andre de jong", lambda: ator("cabelo", None, "feliz", [("acena", 0.2)], entra=("anda", 260, 1.0), rot="Andrée de Jongh (desenho)"), dict(x=230)),
     ("uma belga de 24 anos", lambda: rotulo("belga, 24 anos", 32, TINTA), dict(x=560, y=260)),
     ("criou uma rota de fuga", lambda: DG.rota([(200, -130), (90, -40), (-140, 110), (-210, 130)], ["Bruxelas", "Paris", "fronteira", "Espanha"], 2.4, w=520, h=330, rotulos_pos={3: -24}), dict(x=900, y=430))],
    [("ganhavam roupa de civil", lambda: DG.documento_falso("documento falso"), dict(x=380, y=420)),
     ("de casa em casa de trem", lambda: ator("coco", None, "serio", [("acena", 0.1)], entra=("anda", 300, 1.2), rot="aviador disfarçado de civil"), dict(x=950))],
    [("a ultima parte era a pe", lambda: DG.pirineus(5.5, 4, "Pirineus, à noite"), dict(x=640, y=540, foco=0.08)),
     ("com um guia basco", lambda: rotulo("na frente, o guia basco", 24, (236, 236, 242)), dict(x=330, y=240, sobre=True)),
     ("atravessando um rio gelado", lambda: rotulo("e ainda um rio gelado no caminho", 24, (236, 236, 242)), dict(x=820, y=290, sobre=True))],
    [("mais de 100 homens", lambda: A.contador(0, 100, 0.8, "homens", prefixo="+", sub="levados por ela"), dict(x=380, y=420)),
     ("cerca de 800 soldados", lambda: A.contador(0, 800, 1.0, "soldados", sub="ajudados pela Linha Cometa"), dict(x=900, y=420))],
    [("em 1943 andre foi presa", lambda: calendario(1943), dict(x=170, y=420)),
     ("campo de concentracao", lambda: ator("cabelo", None, "triste", [("bracos_cruzados", 0.1)], rot="presa e mandada para os campos"), dict(x=560)),
     ("e sobreviveu", lambda: A.carimbo("SOBREVIVEU", VERDE_OK, 52, -6), dict(x=980, y=420, tremor=0.6))],
]),
# ================================================================== 4. COLDITZ
dict(titulo="O PLANADOR DE COLDITZ", apelido="o avião feito de camas", inicio="o planador de kouditz", icone=lambda: DG.planador_lado(0.4),
     paginas=[
    [("era um castelo no alto de um morro", lambda: foto("colditz_1945.jpg", 420, 300, "castelo de Colditz, 1945 (foto real)", lambda: DG.castelo("castelo de Colditz", 0.75)), dict(x=400, y=440)),
     ("os prisioneiros que mais fugiam", lambda: guarda([("aponta", 0.1)], "os alemães", vira=-1), dict(x=1050)),
     ("a prova de fuga", lambda: A.carimbo("À PROVA DE FUGA", sz=40, ang=-6), dict(x=860, y=260, tremor=0.6))],
    [("dois prisioneiros britanicos", lambda: AT.turma(2, None, None, acoes=[("pensa", 0.0), ("aponta", "m0")], rot="dois prisioneiros britânicos", s=0.6), dict(x=330, y=640, marcos=["um planador"])),
     ("um planador", lambda: com_rotulo(DG.planador_lado(0.95), "um planador!"), dict(x=880, y=430))],
    [("construiram em segredo no sotao", lambda: DG.parede_falsa(1.3, "no sótão, atrás de uma parede falsa"), dict(x=640, y=540))],
    [("as asas eram de tabuas de cama", lambda: DG.cama_tabuas(), dict(x=250, y=420)),
     ("cobertas com lencois", lambda: DG.planador_cima(), dict(x=820, y=420)),
     ("fiacao eletrica do castelo", lambda: rotulo("fios: da fiação elétrica do castelo", 24, TINTA), dict(x=820, y=620))],
    [("o plano lancado telhado", lambda: DG.lancamento(4.4, True, "o plano: a banheira cai e puxa o planador"), dict(x=640, y=500)),
     ("caindo como contrapeso", lambda: rotulo("banheira com cimento = contrapeso", 24, VERM), dict(x=900, y=250, sobre=True))],
    [("em abril de 1945", lambda: calendario("abr 1945"), dict(x=170, y=400)),
     ("os americanos chegaram", lambda: AT.turma(3, "capacete", None, entra=("corre", 420, 1.6), s=0.55, rot="soldados americanos"), dict(x=600, y=640)),
     ("libertaram o castelo", lambda: ator("aviador", None, "feliz", [("comemora", 0.1)], rot="prisioneiros livres"), dict(x=1060))],
    [("o planador nunca voou", lambda: foto("colditz_planador_1945.jpg", 420, 300, "o planador, encontrado em 1945 (foto real)", lambda: com_rotulo(DG.planador_lado(0.8), "o planador")), dict(x=420, y=430)),
     ("nunca voou", lambda: A.carimbo("NUNCA VOOU", sz=50, ang=-6), dict(x=960, y=420, tremor=0.6))],
    [("em 2012 construiram uma replica", lambda: DG.lancamento(4.6, False, "a réplica de 2012, controlada por rádio"), dict(x=640, y=500)),
     ("e ela voou", lambda: A.carimbo("ELA VOOU!", VERDE_OK, 46, -6), dict(x=930, y=240, sobre=True, tremor=0.6))],
]),
# ================================================================== 5. GRANDE FUGA
dict(titulo="A GRANDE FUGA", apelido="600 homens e 3 túneis", inicio="a grande fuga", icone=lambda: DG.pa(),
     paginas=[
    [("voltando ao stallag", lambda: DG.campo("de volta ao Stalag Luft III"), dict(x=760, y=560)),
     ("centenas de prisioneiros", lambda: AT.turma(3, None, None, acoes=[("agacha", 0.0), ("levanta", 1.0)], s=0.55, rot="centenas de prisioneiros"), dict(x=200, y=640))],
    [("tom dick e harry", lambda: DG.tres_tuneis(3.0), dict(x=560, y=420))],
    [("os alemaes tinham microfones", lambda: DG.tunel_corte(mic=True, carrinho=False, bomba=False, luz=False, cotas=True, rot="fundo demais para os microfones"), dict(x=330, y=345))],
    [("usaram cerca de 4 mil", lambda: DG.cama_tabuas(), dict(x=330, y=440)),
     ("para escorar as paredes", lambda: A.contador(0, 4, 0.6, "mil tábuas de cama"), dict(x=900, y=420))],
    [("tinha trilho carrinho", lambda: DG.tunel_corte(rot="trilho, carrinho, luz e bomba de ar"), dict(x=330, y=345, foco=0.08))],
    [("e a terra", lambda: mao("e a terra?", 60), dict(x=640, y=250)),
     ("a areia de baixo era amarela", lambda: DG.cores_solo(), dict(x=640, y=460))],
    [("escondiam a areia em sacos", lambda: DG.pinguim(460, 3.4, "areia saindo pela barra da calça"), dict(x=900, y=600)),
     ("eram chamados de pinguins", lambda: etiqueta("os “pinguins”", 40, -4), dict(x=640, y=260))],
    [("o tunel harry tinha cerca de 100", lambda: A.contador(0, 100, 0.8, "metros", sub="túnel Harry"), dict(x=380, y=420)),
     ("24 de marco de 1944", lambda: calendario("mar 1944", "noite de 24 de março"), dict(x=900, y=420))],
    [("os homens comecaram a sair", lambda: DG.saida_tunel(5, 1.0), dict(x=640, y=520, marcos=["a saida ficou a vista"])),
     ("acabou antes da floresta", lambda: rotulo("o túnel acabou ANTES da floresta", 26, (236, 236, 242)), dict(x=780, y=230, sobre=True))],
    [("76 homens escaparam", lambda: A.contador(0, 76, 1.0, "escaparam"), dict(x=380, y=420)),
     ("so tres chegaram a liberdade", lambda: A.contador(0, 3, 0.5, "chegaram à liberdade"), dict(x=900, y=420))],
    [("50 foram executados", lambda: DG.memorial("50", "executados por ordem de Hitler"), dict(x=640, y=560))],
    [("a historia virou um dos filmes", lambda: DT.claquete("virou filme (1963)"), dict(x=640, y=420))],
]),
]

FIM = dict(inicio="agora me conta aqui", cartao="__fim__", paginas=[
    [("agora me conta", lambda: ator("capacete", None, "feliz", [("aponta", 0.2)], entra=("anda", 260, 1.0)), dict(x=175)),
     ("qual dessas fugas", lambda: A.digita("qual fuga foi a mais impossível?", 42), dict(x=700, y=300)),
     ("se voce gostou", lambda: mao("comenta aí", 60), dict(x=700, y=400)),
     ("ate o proximo video", lambda: A.setas_pulam((-120, 120), 70), dict(x=700, y=520, sobre=True))],
])

INSCREVA = ["se inscreve no canal"]
TRILHA = 0.13
