"""Storyboard: Mitos de Filme de Guerra (Explicação Militar).
ITENS = lista de itens; cada item tem 'titulo', 'sticker' (função de ícone) e 'cenas':
(frase_que_inicia_a_cena, fundo, rótulo_de_seção, função_desenho).
A função recebe (im, d, t, Wd) — t = segundos desde o início da cena, Wd("frase") = instante da frase na cena."""
import math
from kit import *

# ---------------- ícones dos adesivos (desenhados em tela branca, centro 640x300) ----------------
def st_baioneta(d): rifle(d, 330, 300, 1.05, bayonet=True)
def st_bala(d): bullet(d, 520, 300, 5.0)
def st_porta(d): car(d, 640, 400, 1.15)
def st_capacete(d): helmet(d, 640, 330, 1.3)
def st_sniper(d): soldier(d, 760, 360, 1.25, pose="prone"); soldier(d, 1010, 360, 1.25, pose="prone"); rifle(d, 720, 300, 0.75, mag=False)
def st_m60(d): m60(d, 410, 290, 1.05)
def st_cano(d): barrel_heat(d, 400, 300, 480, 0.9)
def st_rpg(d): rpg(d, 380, 300, 1.15)
def st_flash(d): flashbang(d, 640, 310, 1.6)
def st_pino(d): frag_grenade(d, 640, 320, 1.7)
def st_fogo(d): fireball(d, 640, 300, 140)
def st_geladeira(d):
    lay = fridge(d, 0, 0, 0.75); return lay

# ---------------- cenas ----------------
# 01 BAIONETA
def b1(im, d, t, Wd):
    trench(d)
    for i, x in enumerate((260, 520, 780)):
        p = ramp(t, Wd("soldado") + i * 0.15, 0.4)
        soldier(d, x + 40 * p, 545, 1.2, int(255 * p), pose="charge")
    pill(d, t, 0, 640, 80, "NO FILME")
    label(d, 640, 140, "CORPO A CORPO", ramp(t, Wd("corpo a corpo")), 22, GOLD)
def b2(im, d, t, Wd):
    rifle(d, 240, 360, 1.25, bayonet=t >= Wd("lamina presa"))
    callout(d, t, Wd("lamina presa"), 1000, 372, 1040, 230, "BAIONETA")
    numcard(d, t, Wd("nasceu"), 330, 560, "SÉC. XVII", "FRANÇA · MOSQUETE", 260)
    label(d, 900, 560, "IA2 (IMBEL) · M4", ramp(t, Wd("ainda existe")), 20, WHITE)
def b3(im, d, t, Wd):
    bars(d, t, Wd("registros"), 420, 560, [("BAIONETA", 1, RED), ("TIRO", 30, STEEL2), ("ARTILHARIA", 58, GOLD)], 60, 90, 90, 330)
    numcard(d, t, Wd("menos de"), 1030, 300, "< 1%", "DOS FERIMENTOS", 220)
    label(d, 640, 120, "1ª GUERRA MUNDIAL · REGISTROS BRITÂNICOS", ramp(t, Wd("primeira guerra")), 16, (180, 190, 210))
    tag(d, t, Wd("estilhaco"), 1030, 440, "ESTILHAÇO, DE LONGE", RED)
def b4(im, d, t, Wd):
    soldier(d, 420, 560, 1.4, pose="charge")
    p = ramp(t, Wd("muita gente"), 0.6)
    soldier(d, 900 + 120 * p, 560, 1.4, int(255 * (1 - 0.5 * p)), pose="stand", uni=(110, 100, 80))
    bigtext(d, t, Wd("assustar"), 640, 150, "ASSUSTAR", 60, GOLD)
    label(d, 640, 640, "FACA DE USO GERAL", ramp(t, Wd("hoje ela")), 18, WHITE)
def b5(im, d, t, Wd):
    rifle(d, 200, 330, 1.1, bayonet=True)
    p = ramp(t, Wd("um braco"), 0.5)
    d.line(P((870, 420), (870 + 300 * p, 420)), fill=A(GOLD, 255), width=3 * S)
    label(d, 1020, 450, "UM BRAÇO", p, 18, GOLD)
    bigtext(d, t, Wd("mais medo"), 640, 580, "MAIS MEDO DO QUE CORTE", 48)

# 02 DESVIAR DA BALA
def d1(im, d, t, Wd):
    soldier(d, 360, 520, 1.3, pose="aim", helmet=False, uni=(150, 60, 50))
    lean = ramp(t, Wd("inclina"), 0.4)
    soldier(d, 900 - 20 * lean, 520, 1.3, pose="stand", helmet=False, uni=(60, 90, 140), gun=False)
    if t >= Wd("projetil passa"):
        k = min(1, (t - Wd("projetil passa")) / 3.0); bullet(d, 470 + 400 * k, 330, 1.5, trail=0.6)
    pill(d, t, 0, 640, 85, "NO FILME")
    label(d, 640, 140, "CÂMERA LENTA", ramp(t, Wd("camera lenta")), 18, GOLD)
def d2(im, d, t, Wd):
    y1, y2 = 300, 450
    p1 = ramp(t, Wd("o som"), 2.5); p2 = ramp(t, Wd("um projetil"), 1.0)
    d.line(P((160, y1), (1120, y1)), fill=(120, 150, 190, 90), width=2 * S); d.line(P((160, y2), (1120, y2)), fill=(120, 150, 190, 90), width=2 * S)
    rings(d, 160 + 340 * p1, y1, 3, 30, 220, WHITE, arc=(-60, 60))
    bullet(d, 160 + 900 * p2, y2, 1.6, trail=0.5)
    label(d, 160, y1 - 40, "SOM", ramp(t, Wd("o som")), 16, WHITE, "l")
    label(d, 160, y2 - 40, "PROJÉTIL 5,56", ramp(t, Wd("um projetil")), 16, GOLD, "l")
    numcard(d, t, Wd("340"), 330, 600, "340 M/S", "SOM", 220)
    numcard(d, t, Wd("940"), 640, 600, "940 M/S", "PROJÉTIL", 220)
    numcard(d, t, Wd("tres vezes"), 950, 600, "~ 3×", "MAIS RÁPIDO", 220)
def d3(im, d, t, Wd):
    numcard(d, t, Wd("300"), 420, 330, "300 M", "DISTÂNCIA", 240)
    numcard(d, t, Wd("meio segundo"), 860, 330, "< 0,5 S", "TEMPO DE VOO", 240)
    stopwatch(d, 640, 540, 70, ramp(t, Wd("tempo de reacao"), 1.5))
    label(d, 640, 650, "REAÇÃO HUMANA", ramp(t, Wd("tempo de reacao")), 16, WHITE)
def d4(im, d, t, Wd):
    ear(d, 330, 360, 2.0)
    tE = Wd("estalo"); tS = Wd("estampido")
    if t >= tE:
        bullet(d, 450 + min(1, (t - tE) / 0.6) * 700, 300, 1.3, trail=0.5)
        rings(d, 520, 300, 4, 90 * ramp(t, tE, 0.5), 230, GOLD, arc=(-50, 50))
        tag(d, t, tE, 640, 180, "1º  ESTALO", GOLD, (20, 20, 20))
    label(d, 640, 230, "ESTRONDO SÔNICO DO PROJÉTIL", ramp(t, Wd("supersonico")), 15, WHITE)
    if t >= tS:
        rings(d, 1150, 470, 4, 110 * ramp(t, tS, 0.6), 200, WHITE, arc=(130, 230))
        tag(d, t, tS, 900, 560, "2º  ESTAMPIDO", STEEL2)
    label(d, 640, 650, "DE ONDE E DE QUÃO LONGE", ramp(t, Wd("soldados aprendem")), 16, (180, 190, 210))
def d5(im, d, t, Wd):
    bigtext(d, t, Wd("ou seja"), 640, 250, "OUVIU O TIRO?  JÁ PASSOU.", 50)
    label(d, 640, 380, "ABRIGO, NÃO REFLEXO", ramp(t, Wd("abrigo")), 26, GOLD)
    bigtext(d, t, Wd("ninguem ve"), 640, 520, "NINGUÉM VÊ A BALA CHEGAR", 46, WHITE)

# 03 PORTA DE CARRO
def c1(im, d, t, Wd):
    car(d, 640, 520, 1.35)
    soldier(d, 760, 540, 0.9, pose="stand", helmet=False, uni=(40, 50, 90), gun=False)
    pill(d, t, 0, 640, 85, "NO FILME")
    if t >= Wd("balas batem"):
        for i in range(4):
            if t > Wd("balas batem") + i * 0.3: starburst(d, 640 + 70 + (i % 2) * 20, 400 + i * 22, 12, 230, (255, 220, 120), 8)
    label(d, 640, 150, "“COMO SE FOSSE UMA PAREDE”", ramp(t, Wd("parede")), 18, GOLD)
def c2(im, d, t, Wd):
    x0, y0 = 460, 160
    p = ramp(t, 0.1, 0.4)
    d.polygon(P((x0, y0), (x0 + 260, y0 - 60), (x0 + 260, y0 + 420), (x0, y0 + 440)), outline=A(LINE, 255 * p), width=3 * S)
    d.polygon(P((x0 + 20, y0 + 10), (x0 + 240, y0 - 40), (x0 + 240, y0 + 140), (x0 + 20, y0 + 180)), outline=A(LINE, 180 * p), width=2 * S)
    callout(d, t, Wd("chapa fina"), x0 + 10, y0 + 300, 300, 300, "CHAPA FINA DE AÇO")
    callout(d, t, Wd("moldura"), x0 + 250, y0 + 380, 980, 560, "MOLDURA")
    callout(d, t, Wd("vidro"), x0 + 130, y0 + 60, 960, 150, "VIDRO")
    callout(d, t, Wd("mecanismo"), x0 + 130, y0 + 230, 980, 320, "MECANISMO DA JANELA")
    callout(d, t, Wd("plastico"), x0 + 60, y0 + 400, 300, 470, "PLÁSTICO")
    tag(d, t, Wd("batida de carro"), 640, 650, "FEITA PARA BATIDA, NÃO PARA TIRO", STEEL2)
def c3(im, d, t, Wd):
    car(d, 640, 560, 1.15, highlight="porta")
    tF = Wd("projetil de fuzil")
    if t >= tF:
        k = min(1, (t - tF) / 0.8); bullet(d, 150 + k * 1000, 440, 1.4, trail=0.6)
    label(d, 640, 150, "FUZIL: ATRAVESSA", ramp(t, tF), 24, (255, 120, 110))
    label(d, 640, 200, "PISTOLA: PODE PASSAR", ramp(t, Wd("ate municao")), 20, WHITE)
    label(d, 640, 250, "DEPENDE DO ÂNGULO E DO PONTO", ramp(t, Wd("depende")), 16, (180, 190, 210))
    tag(d, t, Wd("as vezes segura"), 640, 660, "ÀS VEZES SEGURA, ÀS VEZES NÃO", RED)
def c4(im, d, t, Wd):
    car(d, 640, 520, 1.15, door_open=False, highlight="motor" if t >= Wd("bloco") else None)
    callout(d, t, Wd("bloco"), 900, 440, 1040, 230, "BLOCO DO MOTOR")
    callout(d, t, Wd("rodas"), 455, 470, 300, 250, "RODAS E ARO")
    tag(d, t, Wd("cobertura"), 430, 640, "COBERTURA = PARA O PROJÉTIL", (40, 120, 70))
    tag(d, t, Wd("ocultacao"), 870, 640, "OCULTAÇÃO = SÓ ESCONDE", STEEL2)
def c5(im, d, t, Wd):
    car(d, 640, 470, 1.0, highlight="porta")
    bigtext(d, t, Wd("esconde mas"), 640, 600, "ESCONDE, MAS NÃO PROTEGE", 48)
    label(d, 640, 140, "A PORTA É SÓ OCULTAÇÃO", ramp(t, Wd("quase sempre")), 20, GOLD)

# 04 CAPACETE
def h1(im, d, t, Wd):
    helmet(d, 640, 420, 1.3)
    pill(d, t, 0, 640, 85, "NO FILME")
    if t >= Wd("bate no capacete"):
        tb = Wd("bate no capacete"); k = min(1, (t - tb) / 0.4)
        bullet(d, 150 + 330 * k, 330, 1.4, trail=0.6)
        if k >= 1: starburst(d, 520, 330, 26, 230, (255, 230, 150), 10); label(d, 520, 270, "CLANG!", ramp(t, tb + 0.4), 22, GOLD)
def h2(im, d, t, Wd):
    helmet(d, 520, 430, 1.25)
    callout(d, t, Wd("fibras"), 520, 330, 900, 200, "ARAMIDA EM CAMADAS")
    callout(d, t, Wd("espalha"), 600, 380, 920, 330, "ESPALHA A ENERGIA")
    callout(d, t, Wd("forro"), 470, 420, 200, 560, "FORRO AMORTECE")
def h3(im, d, t, Wd):
    paper(im, t, Wd("voltou"), 470, 380, "Primeira Guerra", 6, "ESTILHAÇOS", -3, 460, 520)
    d2 = ImageDraw.Draw(im, "RGBA")
    numcard(d2, t, Wd("1915"), 900, 230, "1915", "CAPACETE VOLTA", 230)
    tag(d2, t, Wd("adrian"), 900, 380, "FRANÇA: ADRIAN", (30, 60, 130))
    tag(d2, t, Wd("brodie"), 900, 440, "REINO UNIDO: BRODIE", (130, 30, 40))
def h4(im, d, t, Wd):
    helmet(d, 640, 430, 1.1)
    fragments(d, 640, 330, 260 * (1 - 0.6 * ramp(t, Wd("estilhacos"), 0.8)), 255 * ramp(t, Wd("estilhacos")), 30)
    check(d, t, Wd("estilhacos"), 300, 170); label(d, 300, 230, "ESTILHAÇO", ramp(t, Wd("estilhacos")), 16)
    check(d, t, Wd("pistola"), 640, 170); label(d, 640, 230, "PISTOLA", ramp(t, Wd("pistola")), 16)
    xmark(d, t, Wd("fuzil em regra"), 980, 180); label(d, 980, 230, "FUZIL", ramp(t, Wd("fuzil em regra")), 16, (255, 120, 110))
    tag(d, t, Wd("pancada"), 640, 640, "A PANCADA AINDA CHEGA AO CRÂNIO", RED)
def h5(im, d, t, Wd):
    helmet(d, 640, 380, 1.0)
    numcard(d, t, Wd("placas"), 330, 300, "+ PLACAS", "RESISTE A FUZIL", 230)
    numcard(d, t, Wd("cada grama"), 950, 300, "+ PESO", "CANSA O PESCOÇO", 230)
    bigtext(d, t, Wd("feito para"), 640, 600, "FEITO PARA ESTILHAÇO, NÃO PARA FUZIL", 40)

# 05 ATIRADOR DE ELITE
def s1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    d.rectangle(P((150, 400), (550, 560)), fill=(30, 36, 60, 255))
    soldier(d, 450, 400, 1.0, pose="prone", uni=(50, 50, 60))
    rifle(d, 380, 375, 0.5, mag=False)
    numcard(d, t, Wd("dois quilometros"), 900, 300, "2 KM", "DE PRIMEIRA?", 230)
    label(d, 340, 360, "SOZINHO", ramp(t, Wd("sozinho")), 18, GOLD)
def s2(im, d, t, Wd):
    soldier(d, 480, 500, 1.3, pose="prone"); rifle(d, 410, 455, 0.6, mag=False)
    p = ramp(t, Wd("em dupla"), 0.4)
    soldier(d, 820, 500, 1.3, int(255 * p), pose="prone")
    d.rectangle(P((800, 455), (870, 470)), fill=A(DARK, 255 * p))
    callout(d, t, Wd("observador"), 760, 460, 900, 250, "OBSERVADOR")
    callout(d, t, Wd("o atirador cuida"), 420, 460, 300, 250, "ATIRADOR")
    label(d, 900, 300, "DISTÂNCIA · VENTO · IMPACTO", ramp(t, Wd("acompanha")), 14, (180, 190, 210), "l")
def s3(im, d, t, Wd):
    trajectory(d, t, Wd("demora"), 160, 470, 1120, 470, 160)
    numcard(d, t, Wd("mil metros"), 640, 580, "1.000 M", "> 1 S NO AR", 230)
    tv = Wd("vento")
    if t >= tv:
        for i in range(3): arrow(d, t, tv + i * 0.1, 500 + i * 60, 200 + i * 30, 620 + i * 60, 200 + i * 30, (170, 200, 230), 3)
        label(d, 600, 160, "VENTO", ramp(t, tv), 16, WHITE)
    arrow(d, t, Wd("gravidade"), 900, 200, 900, 300, (255, 120, 110), 3); label(d, 960, 250, "GRAVIDADE", ramp(t, Wd("gravidade")), 14, WHITE, "l")
def s4(im, d, t, Wd):
    paper(im, t, Wd("recorde"), 420, 380, "Recorde Confirmado", 6, "IRAQUE · 2017", -2, 460, 520)
    d2 = ImageDraw.Draw(im, "RGBA")
    numcard(d2, t, Wd("3 540"), 900, 230, "3.540 M", "ATIRADOR CANADENSE", 250)
    numcard(d2, t, Wd("10 segundos"), 900, 400, "~ 10 S", "NO AR", 250)
    tag(d2, t, Wd("horas de preparo"), 900, 540, "HORAS DE PREPARO", STEEL2)
def s5(im, d, t, Wd):
    scope_view(d, 640, 330, 170)
    label(d, 640, 560, "VENTO · TEMPERATURA · ALTITUDE", ramp(t, Wd("quanto mais longe")), 18, WHITE)
    bigtext(d, t, Wd("dois olhos"), 640, 640, "DOIS OLHOS, UM TIRO", 44)

# 06 METRALHADORA NO QUADRIL
def m1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    soldier(d, 450, 520, 1.3, pose="stand", helmet=False, uni=(70, 80, 50), gun=False)
    m60(d, 380, 350, 0.45)
    numcard(d, t, Wd("1985"), 900, 300, "1985", "RAMBO · M60", 230)
    if t >= Wd("atira da cintura"):
        for i in range(5):
            if (t * 12 + i) % 3 < 1.5: starburst(d, 600, 360, 20 + i * 2, 200, (255, 210, 120), 8)
def m2(im, d, t, Wd):
    m60(d, 200, 330, 1.6)
    numcard(d, t, Wd("10 5 kg"), 380, 560, "10,5 KG", "VAZIA", 220)
    numcard(d, t, Wd("fita de 100"), 680, 560, "~ 3 KG", "100 CARTUCHOS", 220)
    callout(d, t, Wd("alimentada"), 420, 400, 460, 210, "FITA 7,62 MM")
def m3(im, d, t, Wd):
    soldier(d, 520, 520, 1.3, pose="prone", uni=OLIVE); m60(d, 470, 470, 0.5)
    p = ramp(t, Wd("arma de equipe"), 0.4)
    soldier(d, 860, 520, 1.3, int(255 * p), pose="prone")
    label(d, 640, 180, "ARMA DE EQUIPE", p, 24, GOLD)
    callout(d, t, Wd("bipe"), 690, 505, 820, 300, "BIPÉ / TRIPÉ")
def m4(im, d, t, Wd):
    tr = Wd("recuo")
    for i in range(14):
        if t >= tr + i * 0.12:
            ang = -0.05 * i - 0.04 * math.sin(i * 1.7)
            x1, y1 = 320 + 860 * math.cos(ang), 420 + 860 * math.sin(ang) * 0.6
            d.line(P((320, 420), (x1, y1)), fill=(255, 200, 100, 90), width=2 * S)
    label(d, 640, 180, "SEM APOIO: O CANO SOBE", ramp(t, tr), 22, (255, 120, 110))
    bigtext(d, t, Wd("muito barulho"), 640, 600, "MUITO BARULHO, POUCO ACERTO", 44)
    m60(d, 120, 440, 0.7)
def m5(im, d, t, Wd):
    # pergunta para os comentários
    tq = Wd("qual filme")
    p = ramp(t, tq, 0.4)
    d.rounded_rectangle(P((240, 190), (1040, 470)), 18 * S, fill=A((245, 245, 245), 250 * p))
    d.text((640 * S, 250 * S), "COMENTA AÍ", font=font("osw", 44 * S), fill=A(RED, 255 * p), anchor="mm")
    d.text((640 * S, 330 * S), "Qual filme de guerra mais exagera?", font=font("mon8", 26 * S), fill=A((30, 30, 30), 255 * p), anchor="mm")
    tag(d, t, Wd("rambo"), 500, 410, "RAMBO", (40, 40, 40))
    tag(d, t, Wd("comando"), 780, 410, "COMANDO PARA MATAR", (40, 40, 40))
    bigtext(d, t, Wd("forca bruta"), 640, 590, "FORÇA BRUTA NÃO SEGURA O CANO", 40)

# 07 RAJADA SEM FIM
def r1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    m60(d, 200, 360, 1.3)
    if t >= Wd("segura o gatilho"):
        if int(t * 14) % 2 == 0: starburst(d, 820, 360, 40, 230, (255, 210, 120), 10)
    stopwatch(d, 1050, 520, 60, ramp(t, Wd("1 minuto"), 3.0))
    label(d, 1050, 610, "1 MINUTO", ramp(t, Wd("1 minuto")), 16)
def r2(im, d, t, Wd):
    heat = ramp(t, Wd("cada explosao"), 6.0)
    barrel_heat(d, 240, 360, 800, heat)
    thermometer(d, 1120, 470, heat)
    label(d, 640, 250, "CADA TIRO DEIXA CALOR", ramp(t, Wd("deixa calor")), 22, GOLD)
    label(d, 640, 480, "PODE FICAR VERMELHO", ramp(t, Wd("vermelho")), 20, (255, 140, 110))
def r3(im, d, t, Wd):
    tt = Wd("troca rapida"); k = ramp(t, tt + 0.8, 0.8)
    barrel_heat(d, 240, 300 - 120 * k, 800, 0.9, int(255 * (1 - k)))
    barrel_heat(d, 240, 300 + 120 * (1 - k), 800, 0.0, int(255 * k))
    label(d, 640, 160, "CANO DE TROCA RÁPIDA · M240 / MAG", ramp(t, tt), 18, GOLD)
    numcard(d, t, Wd("100 disparos"), 400, 560, "~ 100/MIN", "TIRO SUSTENTADO", 240)
    numcard(d, t, Wd("10 minutos"), 700, 560, "10 MIN", "TROCA DE CANO", 220)
    numcard(d, t, Wd("600"), 990, 560, "> 600/MIN", "CADÊNCIA MÁXIMA", 240)
def r4(im, d, t, Wd):
    barrel_heat(d, 200, 360, 860, 0.95)
    tc = Wd("cartucho parado")
    if t >= tc:
        d.rectangle(P((240, 346), (330, 374)), fill=A(BRASS, 255))
        if t >= Wd("acender"): glow(d, 290, 360, 70, 255 * ramp(t, Wd("acender"), 0.3))
    bigtext(d, t, Wd("disparo por aquecimento"), 640, 200, "DISPARO POR AQUECIMENTO", 44)
    label(d, 640, 260, "COOK-OFF", ramp(t, Wd("cook off")), 18, (180, 190, 210))
    label(d, 640, 500, "DESGASTA E ESPALHA OS TIROS", ramp(t, Wd("desgasta")), 18, WHITE)
def r5(im, d, t, Wd):
    tr = Wd("rajadas curtas")
    for i in range(3):
        for j in range(4):
            if t >= tr + i * 0.6 + j * 0.08: d.rectangle(P((330 + i * 230 + j * 30, 300), (350 + i * 230 + j * 30, 360)), fill=A(GOLD, 255))
    label(d, 640, 230, "RAJADAS CURTAS", ramp(t, tr), 24, GOLD)
    bigtext(d, t, Wd("rajada curta cano"), 640, 560, "RAJADA CURTA, CANO VIVO", 48)

# 08 RPG
def g1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    soldier(d, 400, 540, 1.2, pose="stand", gun=False)
    bigtext(d, t, Wd("grita"), 800, 300, "“RPG!”", 70, RED, box=False)
    for i, x in enumerate((700, 900, 1050)):
        if t >= Wd("joga no chao"): soldier(d, x, 560, 0.9, pose="prone")
def g2(im, d, t, Wd):
    bigtext(d, t, Wd("rocket"), 640, 230, "ROCKET PROPELLED GRENADE?", 46, WHITE)
    xmark(d, t, Wd("so que"), 640, 230, 60)
    bigtext(d, t, Wd("russa"), 640, 420, "SIGLA RUSSA", 52)
def g3(im, d, t, Wd):
    bigtext(d, t, Wd("protivotankov"), 640, 240, "RUCHNOY PROTIVOTANKOVIY GRANATOMYOT", 34, GOLD)
    bigtext(d, t, Wd("lanca granadas"), 640, 400, "LANÇA-GRANADAS ANTITANQUE DE MÃO", 34, WHITE, box=False)
    numcard(d, t, Wd("1961"), 640, 570, "1961", "RPG-7 · URSS", 230)
def g4(im, d, t, Wd):
    fly = 0
    tf = Wd("acelera")
    if t >= tf: fly = 500 * ramp(t, tf, 1.5)
    rpg(d, 160, 360, 1.25, fly=fly)
    callout(d, t, Wd("tubo reutilizavel"), 300, 345, 300, 200, "TUBO REUTILIZÁVEL")
    callout(d, t, Wd("municao vai"), 650, 340, 760, 200, "GRANADA FORA DO TUBO")
    tag(d, t, Wd("primeiro empurrao"), 380, 560, "1. CARGA DE LANÇAMENTO", STEEL2)
    tag(d, t, Wd("motor foguete"), 860, 560, "2. MOTOR-FOGUETE EM VOO", (180, 90, 30))
def g5(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    tc = Wd("teleguiado")
    if t >= tc:
        pts = [(200 + i * 40, 400 - 120 * math.sin(i / 6)) for i in range(int(22 * ramp(t, tc, 1.0)))]
        for a_, b_ in zip(pts, pts[1:]): d.line(P(a_, b_), fill=(255, 120, 110, 200), width=3 * S)
        label(d, 640, 170, "TELEGUIADO?", ramp(t, tc), 22, (255, 120, 110))
    tn = Wd("nao e guiado")
    xmark(d, t, tn, 640, 300, 50)
    if t >= tn:
        d.line(P((200, 520), (200 + 900 * ramp(t, tn, 1.0), 520)), fill=A(GOLD, 255), width=3 * S)
        label(d, 640, 480, "VAI RETO · O VENTO DESVIA", ramp(t, tn), 18, GOLD)
    numcard(d, t, Wd("900 metros"), 1000, 610, "~ 900 M", "AUTODESTRUIÇÃO", 230)
    bigtext(d, t, Wd("russo nao"), 420, 620, "RUSSO, NÃO INGLÊS", 40)

# 09 LUZ E SOM
def f1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    flashbang(d, 640, 420, 1.2)
    if t >= Wd("tonto"): starburst(d, 640, 420, 140 * ramp(t, Wd("tonto"), 0.3), 200)
    label(d, 640, 620, "“NINGUÉM SE FERE”", ramp(t, Wd("ninguem se fere")), 20, GOLD)
def f2(im, d, t, Wd):
    flashbang(d, 320, 380, 1.6)
    bigtext(d, t, Wd("atordoamento"), 820, 200, "GRANADA DE ATORDOAMENTO", 36)
    label(d, 820, 260, "FLASHBANG", ramp(t, Wd("flashbang")), 18, (180, 190, 210))
    tag(d, t, Wd("nao espalha"), 820, 380, "SEM ESTILHAÇOS", (40, 120, 70))
    label(d, 820, 450, "SÓ LUZ E PRESSÃO", ramp(t, Wd("luz e pressao")), 18, WHITE)
def f3(im, d, t, Wd):
    starburst(d, 640, 300, 170 * ramp(t, Wd("clarao"), 0.4), 220)
    ear(d, 240, 330, 1.6)
    numcard(d, t, Wd("170"), 380, 580, "170–180 DB", "A 1,5 M · M84", 260)
    numcard(d, t, Wd("milhoes"), 900, 580, "6–8 MI", "CANDELAS", 240)
    label(d, 640, 120, "CEGA E SURDA POR SEGUNDOS", ramp(t, Wd("cega")), 20, GOLD)
def f4(im, d, t, Wd):
    flashbang(d, 640, 380, 1.3)
    glow(d, 640, 380, 200, 255 * ramp(t, Wd("muito quente")))
    tag(d, t, Wd("queimaduras"), 330, 600, "QUEIMADURAS", RED)
    tag(d, t, Wd("incendio"), 640, 600, "INCÊNDIO", RED)
    tag(d, t, Wd("ferir quem"), 950, 600, "FERE DE PERTO", RED)
    label(d, 640, 140, "USO CONTROLADO, EQUIPE TREINADA", ramp(t, Wd("controlado")), 18, WHITE)
def f5(im, d, t, Wd):
    label(d, 360, 280, "LONGE", ramp(t, Wd("longe atordoa")), 26, WHITE); label(d, 360, 330, "ATORDOA", ramp(t, Wd("longe atordoa")), 20, GOLD)
    label(d, 920, 280, "ENCOSTADA", ramp(t, Wd("encostada")), 26, WHITE); label(d, 920, 330, "MACHUCA", ramp(t, Wd("encostada")), 20, (255, 120, 110))
    bigtext(d, t, Wd("nao letal"), 640, 560, "NÃO LETAL ≠ INOFENSIVA".replace("≠", "NÃO É"), 40)

# 10 PINO NOS DENTES
def p1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    frag_grenade(d, 640, 380, 1.8, pin=t < Wd("puxa com a boca"))
    tooth(d, 400, 330, 1.0)
def p2(im, d, t, Wd):
    frag_grenade(d, 520, 400, 2.4)
    callout(d, t, Wd("o pino"), 395, 225, 230, 160, "PINO")
    callout(d, t, Wd("a alavanca"), 655, 300, 900, 200, "ALAVANCA")
    callout(d, t, Wd("espoleta com retardo"), 520, 260, 900, 330, "ESPOLETA COM RETARDO")
    label(d, 900, 470, "TRAVA DOBRADA", ramp(t, Wd("trava dobrada")), 18, GOLD, "l")
    tooth(d, 1050, 580, 0.9, broken=t >= Wd("quebrar o dente"))
def p3(im, d, t, Wd):
    frag_grenade(d, 640, 400, 2.2, pin=False)
    bigtext(d, t, Wd("tirar o pino"), 640, 140, "SEM PINO ≠ EXPLOSÃO".replace("≠", "NÃO É"), 40)
    tag(d, t, Wd("enquanto a mao"), 640, 640, "A MÃO SEGURA A ALAVANCA", (40, 120, 70))
def p4(im, d, t, Wd):
    ts = Wd("soltar a alavanca")
    frag_grenade(d, 500, 400, 2.2, pin=False, lever=t < ts + 0.3)
    if t >= ts + 0.3:
        k = ramp(t, ts + 0.3, 0.6)
        d.line(P((540 + 120 * k, 260 - 100 * k), (620 + 140 * k, 230 - 120 * k)), fill=(150, 150, 158, 255), width=9 * S)
    stopwatch(d, 960, 380, 110, ramp(t, Wd("4 a 5"), 4.5))
    numcard(d, t, Wd("4 a 5"), 960, 590, "4–5 S", "RETARDO · M67", 220)
    label(d, 500, 650, "SEGURE ATÉ LANÇAR", ramp(t, Wd("segurar a alavanca")), 18, GOLD)
def p5(im, d, t, Wd):
    stopwatch(d, 640, 300, 120, 1.0)
    label(d, 640, 470, "POUCO PARA PENSAR, MUITO PARA SEGURAR", ramp(t, Wd("cinco segundos")), 18, WHITE)
    bigtext(d, t, Wd("a alavanca manda"), 640, 590, "A ALAVANCA MANDA, NÃO O PINO", 44)

# 11 BOLA DE FOGO
def o1(im, d, t, Wd):
    if t >= Wd("explosao laranja"): fireball(d, 640, 400, 170 * ramp(t, Wd("explosao laranja"), 0.5))
    else: frag_grenade(d, 640, 420, 1.0)
    pill(d, t, 0, 640, 85, "NO FILME")
def o2(im, d, t, Wd):
    frag_grenade(d, 480, 400, 2.4)
    callout(d, t, Wd("corpo de aco"), 560, 420, 860, 250, "CORPO DE AÇO")
    numcard(d, t, Wd("180 gramas"), 950, 470, "~ 180 G", "EXPLOSIVO · M67", 230)
    if t >= Wd("se rompe"):
        fragments(d, 480, 400, 80 + 300 * ramp(t, Wd("se rompe"), 1.0), 255, 34)
def o3(im, d, t, Wd):
    tc = Wd("clarao rapido")
    if t >= tc and t < tc + 0.4: starburst(d, 640, 380, 120, 230)
    smoke(d, 640, 400, 160 * ramp(t, Wd("fumaca cinza"), 0.8), 220)
    label(d, 640, 140, "CLARÃO · ESTRONDO · FUMAÇA CINZA", ramp(t, tc), 20, WHITE)
    xmark(d, t, Wd("efeito especial"), 1050, 300, 40); label(d, 1050, 360, "BOLA DE FOGO = COMBUSTÍVEL", ramp(t, Wd("efeito especial")), 13, (255, 120, 110))
def o4(im, d, t, Wd):
    cx, cy = 640, 400
    for r, lab, col, w in ((70, "5 M · LETAL", RED, "raio letal"), (190, "15 M · FERIMENTO", GOLD, "15"), (300, "> 200 M · FRAGMENTOS", WHITE, "200 metros")):
        p = ramp(t, Wd(w), 0.5)
        if p > 0:
            d.ellipse(P((cx - r * p, cy - r * p * 0.6), (cx + r * p, cy + r * p * 0.6)), outline=A(col, 230), width=3 * S)
            label(d, cx, cy - r * 0.6 - 16, lab, p, 14, col)
    frag_grenade(d, cx, cy, 0.4)
    tag(d, t, Wd("estilhaco"), 640, 120, "O PERIGO É O ESTILHAÇO", RED)
    tag(d, t, Wd("se jogar"), 640, 660, "CHÃO E ABRIGO", (40, 120, 70))
def o5(im, d, t, Wd):
    label(d, 360, 300, "PERTO", ramp(t, Wd("perto mata")), 26); label(d, 360, 350, "MATA", ramp(t, Wd("perto mata")), 20, (255, 120, 110))
    label(d, 920, 300, "LONGE", ramp(t, Wd("longe ainda")), 26); label(d, 920, 350, "AINDA FERE", ramp(t, Wd("longe ainda")), 20, GOLD)
    bigtext(d, t, Wd("pouco fogo"), 640, 560, "POUCO FOGO, MUITO AÇO", 50)

# 12 GELADEIRA NUCLEAR
def n1(im, d, t, Wd):
    pill(d, t, 0, 640, 85, "NO FILME")
    numcard(d, t, Wd("2008"), 1000, 230, "2008", "INDIANA JONES", 230)
    tb = Wd("a bomba explode")
    ang = 0; ox = 0
    if t >= tb: k = ramp(t, tb, 1.2); ang = -40 * k; ox = 300 * k
    lay = fridge(d, 0, 0, 0.9, ang=ang)
    im.paste(lay, (int((420 + ox) * S - lay.width / 2), int(390 * S - lay.height / 2)), lay)
    d2 = ImageDraw.Draw(im, "RGBA")
    label(d2, 420, 600, "FORRADA DE CHUMBO", ramp(t, Wd("chumbo")), 16, GOLD)
    tag(d2, t, Wd("nuke the fridge"), 1000, 420, "NUKE THE FRIDGE", (40, 40, 40))
def n2(im, d, t, Wd):
    mushroom(d, 640, 600, 1.0, grow=ramp(t, 0, 2.5))
    tag(d, t, Wd("pulso de calor"), 250, 220, "1. CALOR E LUZ", (200, 110, 30))
    tag(d, t, Wd("onda de choque"), 250, 300, "2. ONDA DE CHOQUE", STEEL2)
    tag(d, t, Wd("irradiacao"), 250, 380, "3. RADIAÇÃO", (40, 120, 70))
    numcard(d, t, Wd("hiroshima"), 1030, 300, "~ 15 KT", "HIROSHIMA · 1945", 230)
    label(d, 1030, 400, "15 MIL TONELADAS DE TNT", ramp(t, Wd("15 mil")), 13, WHITE)
def n3(im, d, t, Wd):
    lay = fridge(d, 0, 0, 0.8)
    im.paste(lay, (int(640 * S - lay.width / 2), int(380 * S - lay.height / 2)), lay)
    d2 = ImageDraw.Draw(im, "RGBA")
    xmark(d2, t, Wd("nenhuma geladeira"), 640, 380, 90)
    tag(d2, t, Wd("derrete"), 260, 230, "CALOR DERRETE", RED)
    tag(d2, t, Wd("arremessa"), 260, 310, "ONDA ARREMESSA", RED)
    tag(d2, t, Wd("chumbo nao"), 1020, 230, "CHUMBO FINO NÃO PARA", RED)
    tag(d2, t, Wd("sem ar"), 1020, 310, "SEM AR: ARMADILHA", RED)
def n4(im, d, t, Wd):
    building(d, 640, 560, 1.0)
    tag(d, t, Wd("concreto distancia"), 640, 120, "CONCRETO · DISTÂNCIA · ABRIGO", (40, 120, 70))
    for i, (w, txt) in enumerate((("entre", "ENTRE"), ("fique dentro", "FIQUE DENTRO"), ("informado", "SE INFORME"))):
        tag(d, t, Wd(w), 1060, 300 + i * 70, f"{i + 1}. {txt}", (30, 60, 130))
    label(d, 640, 660, "MEIO DO PRÉDIO OU SUBSOLO", ramp(t, Wd("subsolo")), 18, WHITE)
    bigtext(d, t, Wd("concreto nao geladeira"), 300, 420, "CONCRETO, NÃO GELADEIRA", 30)

# ---------------- itens ----------------
ITENS = [
    dict(titulo="BAIONETA", nome="Carga de baioneta", st=st_baioneta, inicio="carga de baioneta", cenas=[
        ("no filme o", "dusk", "", b1), ("a baioneta e real", "navy", "COMO FUNCIONA", b2),
        ("mas aqui", "navy", "OS NÚMEROS", b3), ("o soldado que chegava", "dusk", "NA PRÁTICA", b4),
        ("os limites", "navy", "O LIMITE", b5)]),
    dict(titulo="DESVIAR DA BALA", nome="Desviar da bala", st=st_bala, inicio="desviar da bala", cenas=[
        ("no filme o personagem", "cinema", "", d1), ("a conta nao fecha", "navy", "A CONTA", d2),
        ("a 300", "navy", "TEMPO DE VOO", d3), ("o que quase ninguem sabe quem", "navy", "OS DOIS SONS", d4),
        ("ou seja quando", "navy", "NA PRÁTICA", d5)]),
    dict(titulo="PORTA DE CARRO", nome="Porta de carro", st=st_porta, inicio="porta de carro o escudo", cenas=[
        ("o policial", "cinema", "", c1), ("por dentro uma porta", "navy", "POR DENTRO", c2),
        ("mas tem um porem projetil", "navy", "O TESTE", c3), ("o que segura", "navy", "COBERTURA", c4),
        ("a porta do carro quase", "navy", "CONCLUSÃO", c5)]),
    dict(titulo="CAPACETE", nome="Capacete", st=st_capacete, inicio="capacete a protecao", cenas=[
        ("no filme o projetil bate", "cinema", "", h1), ("o capacete militar moderno", "navy", "COMO FUNCIONA", h2),
        ("o que a maioria", "mural", "", h3), ("hoje continua", "navy", "PARA O QUÊ SERVE", h4),
        ("existem modelos", "navy", "O LIMITE", h5)]),
    dict(titulo="ATIRADOR DE ELITE", nome="Atirador de elite", st=st_sniper, inicio="atirador de elite o lobo", cenas=[
        ("no filme ele sobe", "cinema", "", s1), ("na vida real", "dusk", "A DUPLA", s2),
        ("o que quase ninguem sabe a longa", "navy", "TEMPO DE VOO", s3), ("o recorde", "mural", "", s4),
        ("os limites vem dai quanto", "navy", "O LIMITE", s5)]),
    dict(titulo="METRALHADORA NO QUADRIL", nome="Metralhadora no quadril", st=st_m60, inicio="metralhadora no quadril", cenas=[
        ("no filme o personagem carrega", "cinema", "", m1), ("a m60 pesa", "navy", "O PESO", m2),
        ("na tropa", "dusk", "NA TROPA", m3), ("mas tem um porem atirando", "navy", "O RECUO", m4),
        ("ate aqui", "navy", "", m5)]),
    dict(titulo="RAJADA SEM FIM", nome="Rajada sem fim", st=st_cano, inicio="rajada sem fim", cenas=[
        ("no filme o atirador segura", "cinema", "", r1), ("cada disparo", "navy", "O CALOR", r2),
        ("por isso metralhadoras", "navy", "TROCA DE CANO", r3), ("o que quase ninguem sabe o calor", "navy", "COOK-OFF", r4),
        ("por isso a regra", "navy", "A REGRA", r5)]),
    dict(titulo="O QUE SIGNIFICA RPG", nome="RPG", st=st_rpg, inicio="rpg o nome", cenas=[
        ("no filme e no jogo", "cinema", "", g1), ("a maioria acha", "navy", "A SIGLA", g2),
        ("rpg vende", "navy", "EM RUSSO", g3), ("o lancador", "navy", "COMO FUNCIONA", g4),
        ("de novo no cinema", "navy", "NA TELA x NA REAL", g5)]),
    dict(titulo="LUZ E SOM", nome="Granada de luz e som", st=st_flash, inicio="granada de luz e som a bomba", cenas=[
        ("no filme a equipe", "cinema", "", f1), ("o nome tecnico", "navy", "O QUE É", f2),
        ("a americana", "navy", "OS NÚMEROS", f3), ("mas tem um porem nao lesa", "navy", "O RISCO", f4),
        ("os limites estao na distancia", "navy", "CONCLUSÃO", f5)]),
    dict(titulo="PINO NOS DENTES", nome="Pino nos dentes", st=st_pino, inicio="pino nos dentes", cenas=[
        ("no filme o heroi morde", "cinema", "", p1), ("uma granada de fragmentacao tem", "navy", "AS PEÇAS", p2),
        ("o que quase ninguem sabe tirar", "navy", "O PINO", p3), ("o que inicia", "navy", "O RETARDO", p4),
        ("os limites estao no tempo", "navy", "CONCLUSÃO", p5)]),
    dict(titulo="BOLA DE FOGO", nome="Bola de fogo", st=st_fogo, inicio="bola de fogo a granada", cenas=[
        ("no filme a granada cai", "cinema", "", o1), ("a granada de fragmentacao e", "navy", "POR DENTRO", o2),
        ("aqui o filme mente o que", "navy", "NA REAL", o3), ("o perigo real", "navy", "O ALCANCE", o4),
        ("os limites estao no alcance", "navy", "CONCLUSÃO", o5)]),
    dict(titulo="GELADEIRA NUCLEAR", nome="Geladeira x bomba nuclear", st=st_geladeira, inicio="geladeira contra bomba", cenas=[
        ("no filme indiana", "cinema", "", n1), ("uma arma nuclear", "navy", "A ENERGIA", n2),
        ("o que quase ninguem sabe perto", "navy", "PERTO DO CENTRO", n3), ("longe do centro", "navy", "COMO SOBREVIVER", n4)]),
]
