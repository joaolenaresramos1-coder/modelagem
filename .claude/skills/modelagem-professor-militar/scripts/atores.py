"""PERSONAGENS COM MOVIMENTO (pedido do usuário: "o vídeo de referência tem mais movimento dos personagens").

ator(...) devolve um Dyn: boneco de palito ARTICULADO. Braços e pernas usam IK de dois ossos, então:
  - os pés ficam plantados no chão quando ele agacha (física: ninguém flutua);
  - a mão vai exatamente aonde a pose manda (na cabeça, no queixo, no objeto).
Ele respira e pisca sozinho. As ações entram por tempo ou sincronizadas com a narração (marcos):

  ator("boina", cor, acoes=[("aponta", 0.4), ("susto", "m0"), ("comemora", "m1+0.2")],
       entra=("anda", 420, 1.4), segura=objeto, vira=1, fala="m0")

  entra : None | ("anda", dist, dur) | ("corre", dist, dur)   -> chega andando/correndo pela linha de chão
  acoes : [(pose, quando)] ; quando = segundos depois da chegada, ou "m0", "m1+0.3"... (marcos do storyboard)
  poses : pe aponta acena susto maos_cabeca coca pensa bracos_cruzados maos_quadril comemora levanta agacha
          segura_frente binoculo escreve continencia fala empurra pula cai ri nega sim
  fala  : quando começa a "falar" (boca mexe + gesto) e por quanto tempo: ("m0", 2.0) ou (0.5, 2.0)
Use no storyboard como qualquer elemento: (frase, lambda: ator(...), dict(x=..., marcos=[...])).
"""
import math, random
import quadro as Q
from quadro import Pen, Sprite, TINTA, ROT, PELE
from quadro_acao import Dyn, ease, ease_io

U, F, CX, CANELA = 44, 42, 50, 50          # braço, antebraço, coxa, canela (unidades do boneco s=1)
NECK, SH, HIP, HEAD = -182, -158, -96, -228

# me/md = mão esquerda/direita relativa ao ombro (x positivo = para o lado de 'vira'); pe/pd = pés no chão;
# by = quadril (- sobe, + desce); inc = tronco inclinado (graus, + para frente)
BASE = dict(me=(-30, 66), md=(30, 66), pe=(-26, 0), pd=(26, 0), by=0.0, inc=0.0, cab=0.0, braco=1.0)
POSES = {
    "pe": {},
    "aponta": dict(md=(74, -26)),
    "acena": dict(md=(62, -60)),
    "susto": dict(me=(-60, -50), md=(60, -50)),
    "maos_cabeca": dict(me=(-50, -70), md=(50, -70)),
    "coca": dict(md=(56, -72)),
    "pensa": dict(me=(14, 46), md=(10, -34), cab=6),
    "bracos_cruzados": dict(me=(24, 38), md=(-24, 38)),
    "maos_quadril": dict(me=(-14, 62), md=(14, 62)),
    "comemora": dict(me=(-64, -58), md=(64, -58)),
    "levanta": dict(me=(-34, -124), md=(34, -124), braco=1.6),
    "agacha": dict(me=(-36, 46), md=(36, 46), by=34, pe=(-36, 0), pd=(36, 0)),
    "segura_frente": dict(me=(-16, 36), md=(16, 36)),
    "binoculo": dict(me=(-30, -64), md=(30, -64)),
    "escreve": dict(me=(8, 48), md=(40, 46), inc=6),
    "continencia": dict(md=(30, -84)),
    "fala": dict(md=(54, 14)),
    "empurra": dict(me=(54, -4), md=(64, 2), inc=12, pe=(-40, 0), pd=(16, 0)),
    "pula": dict(me=(-64, -58), md=(64, -58)),
    "ri": dict(me=(-20, 50), md=(20, 50), inc=4),
    "nega": {}, "sim": {}, "cai": {},
}
FRENTE = {"binoculo", "continencia", "pensa"}   # braços desenhados por cima da cabeça
LOOPS = {"acena", "coca", "escreve", "comemora", "ri", "nega", "sim"}

def _ik(root, alvo, L1, L2, fora):
    """2 ossos: devolve o cotovelo/joelho. fora = sinal do lado para onde a junta dobra"""
    dx, dy = alvo[0] - root[0], alvo[1] - root[1]; d = math.hypot(dx, dy)
    d = min(max(d, 1e-3), L1 + L2 - 0.5); dx, dy = (dx / max(1e-3, math.hypot(dx, dy))) * d, (dy / max(1e-3, math.hypot(dx, dy))) * d
    alvo = (root[0] + dx, root[1] + dy)
    a = math.atan2(dy, dx); c = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d); b = math.acos(max(-1, min(1, c)))
    j1 = (root[0] + L1 * math.cos(a + b), root[1] + L1 * math.sin(a + b))
    j2 = (root[0] + L1 * math.cos(a - b), root[1] + L1 * math.sin(a - b))
    j = j1 if (j1[0] - root[0]) * fora >= (j2[0] - root[0]) * fora else j2
    return j, alvo

def _mix(a, b, u):
    if isinstance(a, tuple): return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u

def _pose(nome):
    d = dict(BASE); d.update(POSES.get(nome, {})); return d

def desenha(p, x0, s, chapeu, cor, expr, ps, vira=1, olhar=0, pisca=False, boca=False, segura=None, segura_em="md", frente=False):
    """desenha o boneco articulado com a pose ps (dict já interpolado). Pés no chão em y=0."""
    v = vira
    def P(x, y): return (x0 + x * s * v, y * s)
    hip = (0, HIP + ps["by"]); inc = math.radians(ps["inc"]); L = NECK - HIP
    neck = (hip[0] + math.sin(inc) * -L, hip[1] + math.cos(inc) * L)
    sh = (hip[0] + (neck[0] - hip[0]) * (SH - HIP) / L, hip[1] + (neck[1] - hip[1]) * (SH - HIP) / L)
    no_ar = min(0.0, ps["by"])
    # pernas
    for k, (fx, fy) in (("e", ps["pe"]), ("d", ps["pd"])):
        pe = (fx, fy + no_ar); fora = -1 if fx < 0 else 1
        joelho, pe = _ik(hip, pe, CX, CANELA, fora)
        p.line([P(*hip), P(*joelho), P(*pe)], 3 * s)
    p.line([P(*hip), P(*neck)], 3 * s)
    maos = {}; bracos = []
    for k, (mx, my) in (("me", ps["me"]), ("md", ps["md"])):
        alvo = (sh[0] + mx, sh[1] + my); fora = -1 if k == "me" else 1
        cot, mao = _ik(sh, alvo, U * ps["braco"], F * ps["braco"], fora)
        bracos.append([P(*sh), P(*cot), P(*mao)]); maos[k] = P(*mao)
    def bracos_mao():
        for b in bracos: p.line(b, 3 * s)
        for k in maos: p.dot(*maos[k], 4 * s)
    if not frente: bracos_mao()
    # cabeça (segue o pescoço; 'cab' inclina)
    r = 46 * s; cab = math.radians(ps["cab"] * v)
    hx, hy = P(neck[0] + math.sin(inc + cab) * 46, neck[1] - math.cos(inc + cab) * 46)
    p.circ(hx, hy, r, PELE, TINTA, 3 * s)
    if chapeu in ("balaclava", "mergulho"): Q._chapeu(p, hx, hy, r, chapeu, cor)
    Q._rosto(p, hx + olhar * 6 * s, hy, r, expr)
    if pisca and chapeu not in ("balaclava",):
        ey = hy - r * 0.08; ex = r * 0.34
        for sx in (-1, 1):
            p.circ(hx + olhar * 6 * s + sx * ex, ey, 6 * s, PELE, None)
            p.line([(hx + olhar * 6 * s + sx * ex - 6 * s, ey), (hx + olhar * 6 * s + sx * ex + 6 * s, ey)], 2.2 * s)
    if boca:
        my = hy + r * 0.45
        p.rect(hx - 14 * s, my - 7 * s, hx + 14 * s, my + 9 * s, PELE, None)
        p.ell(hx - 8 * s, my - 6 * s, hx + 8 * s, my + 7 * s, (90, 40, 40), TINTA, 2 * s)
    if chapeu and chapeu not in ("balaclava", "mergulho"): Q._chapeu(p, hx, hy, r, chapeu, cor)
    if frente: bracos_mao()
    if segura is not None:
        if segura_em == "meio":
            mx, my = (maos["me"][0] + maos["md"][0]) / 2, (maos["me"][1] + maos["md"][1]) / 2
        else: mx, my = maos[segura_em]
        p.paste(segura, mx, my)
        for k in maos: p.dot(*maos[k], 4.5 * s)
    return maos

def _quando(q, m, chegada):
    """número = segundos depois da chegada; 'm0', 'm1+0.4' = marco do storyboard (+ atraso)"""
    if isinstance(q, (int, float)): return chegada + q
    base, _, extra = q.partition("+"); i = int(base[1:])
    t = m[i] if m and len(m) > i else 9e9
    return t + (float(extra) if extra else 0.0)

def ator(chapeu=None, cor=None, expr="serio", acoes=(), entra=None, s=1.0, vira=1, olhar=0, rot=None,
         segura=None, segura_em="md", fala=None, chao=True, seed=0, trans=0.3, expr_acao=None):
    """boneco que respira, pisca e faz as ações. Âncora = pés (y do chão). Ver o topo do arquivo."""
    rnd = random.Random(seed); fase0 = rnd.uniform(0, 6.28); pisca_p = rnd.uniform(2.6, 3.6)
    modo, dist, dur_e = (entra if entra else (None, 0, 0.0))
    exprs = expr_acao or {"susto": "surpreso", "maos_cabeca": "surpreso", "comemora": "feliz", "ri": "feliz", "pula": "feliz", "cai": "surpreso"}
    W, H = 560 * s + 120, 560 * s
    cache = {}

    def estado(tl, m):
        """pose interpolada no tempo tl"""
        lst = sorted(((_quando(q, m, dur_e), nome) for nome, q in acoes), key=lambda a: a[0])
        atual, ant, t_ini = "pe", "pe", 0.0
        for t, nome in lst:
            if tl >= t: ant, atual, t_ini = atual, nome, t
        u = ease_io((tl - t_ini) / trans) if t_ini > 0 else 1.0
        ps = {k: _mix(_pose(ant)[k], _pose(atual)[k], u) for k in BASE}
        return ps, atual, tl - t_ini, lst

    def fn(tl, m):
        ps, atual, dt, lst = estado(tl, m)
        x = 0.0; ang = 0.0; ex = exprs.get(atual, expr) if dt >= 0 else expr
        andando = modo and tl < dur_e
        # entrada andando/correndo
        if andando:
            u = tl / dur_e; xx = -dist * (1 - (u if u < 0.75 else 0.75 + 0.25 * ease((u - 0.75) / 0.25)))
            x = xx * vira
            corre = modo == "corre"; passo = 40 if corre else 26; lift = 26 if corre else 13
            fi = (dist + xx) / (passo * 1.25) * math.pi + fase0
            sw = math.sin(fi)
            ps = dict(BASE)
            ps["pe"] = (-8 + passo * sw, -lift * max(0, math.cos(fi))); ps["pd"] = (8 - passo * sw, -lift * max(0, -math.cos(fi)))
            if corre:
                ps.update(me=(-26 * sw - 4, 34), md=(26 * sw + 4, 34), inc=12, by=-4 * abs(math.sin(fi)))
            else:
                ps.update(me=(-24 * sw - 10, 64), md=(24 * sw + 10, 64), by=-3 * abs(math.sin(fi)))
            ex = expr
        else:
            # respiração e balanço leve
            b = math.sin(tl * 2 * math.pi / 3.2 + fase0)
            ps = dict(ps); ps["by"] = ps["by"] + 1.6 * b
            ps["me"] = (ps["me"][0] - 1.2 * b, ps["me"][1] + 1.0 * b); ps["md"] = (ps["md"][0] + 1.2 * b, ps["md"][1] + 1.0 * b)
            # ações em loop
            if atual == "acena": ps["md"] = (ps["md"][0] + 18 * math.sin(dt * 11), ps["md"][1])
            elif atual == "coca": ps["md"] = (ps["md"][0] + 5 * math.sin(dt * 18), ps["md"][1] + 4 * math.cos(dt * 18))
            elif atual == "escreve": ps["md"] = (ps["md"][0] + 8 * math.sin(dt * 14), ps["md"][1] + 3 * abs(math.sin(dt * 7)))
            elif atual == "comemora": ps["by"] -= 26 * abs(math.sin(dt * 6.5))
            elif atual == "ri": ps["by"] += 4 * abs(math.sin(dt * 14)); ps["inc"] = 4 + 4 * math.sin(dt * 7)
            elif atual == "nega": ps["cab"] = 10 * math.sin(dt * 12) * max(0, 1 - dt / 1.6)
            elif atual == "sim": ps["cab"] = 0; ps["by"] += 0
            elif atual in ("susto", "pula") and dt < 0.55:
                ps["by"] -= 48 * math.sin(math.pi * min(1, dt / 0.55))
            elif atual == "cai":
                q = min(1, dt / 0.55); ang = 86 * q * q * vira
                if 0.55 <= dt < 0.8: ang -= 5 * math.sin((dt - 0.55) / 0.25 * math.pi) * vira
            if atual == "sim": pass
        # fala (boca abre e fecha + gesto)
        boca = False
        if fala and not andando:
            t_f = _quando(fala[0], m, dur_e); d_f = fala[1]
            if t_f <= tl < t_f + d_f:
                boca = math.sin((tl - t_f) * 17) > 0
                if atual == "pe": ps["md"] = (54 + 10 * math.sin((tl - t_f) * 4), 14 - 8 * math.sin((tl - t_f) * 4))
        pis = ((tl + fase0) % pisca_p) < 0.13 and atual not in ("cai",)
        # cache quando parado (respiração em 24 fases)
        loop = atual in LOOPS or andando or boca or (atual in ("susto", "pula", "cai") and dt < 0.9) or (dt < trans + 0.05)
        chave = None
        if not loop:
            chave = (atual, int(((tl * 2 * math.pi / 3.2 + fase0) % (2 * math.pi)) / (2 * math.pi) * 24), pis)
            if chave in cache: sp = cache[chave]; return sp, x, 0
        p = Pen(W, H, W / 2, H - 70)
        if chao: p.line([(-150 * s, 2), (150 * s, 2)], 2, (130, 130, 130), cap=False)
        q = Pen(W, H, W / 2, H - 70) if ang else p
        desenha(q, 0, s, chapeu, cor, ex, ps, vira, olhar, pis, boca, segura, segura_em, atual in FRENTE and not andando)
        if ang: p.paste(q.sprite("boneco"), 0, 0, ang)
        if rot: p.text(0, 30, rot, "alegi", 22, ROT)
        sp = p.sprite("boneco")
        if chave is not None: cache[chave] = sp
        return sp, x, 0

    fim_acao = dur_e
    for nome, q in acoes:
        if isinstance(q, (int, float)): fim_acao = max(fim_acao, dur_e + q + (0.9 if nome in ("susto", "pula", "cai") else trans + 0.2))
    if fala and isinstance(fala[0], (int, float)): fim_acao = max(fim_acao, dur_e + fala[0] + fala[1])
    d = Dyn(fn, None, "boneco", [(0.0, "passos", 0.4)] if modo else [], ref_t=dur_e + 6.0, pos_marco=1.0)
    d.acao_fim = fim_acao
    d.parado = not (modo or acoes or fala)
    return d

def turma(n=4, chapeu="capacete", cor=None, acoes=(), entra=None, s=0.62, gap=70, rot=None, defasagem=0.08, expr="serio", **kw):
    """n atores lado a lado fazendo a mesma coisa (cada um um pouco defasado). Âncora = pés."""
    atores = []
    for i in range(n):
        ac = [(nome, (q + i * defasagem) if isinstance(q, (int, float)) else (q + f"+{i * defasagem:.2f}" if "+" not in q else q)) for nome, q in acoes]
        atores.append(ator(chapeu, cor, expr, ac, entra, s, seed=i + 3, chao=False, **kw))
    def fn(tl, m):
        p = Pen(n * gap + 700 * s + 200, 640 * s + 100, (n * gap + 700 * s + 200) / 2, 560 * s)
        p.line([(-(n - 1) * gap / 2 - 110 * s, 2), ((n - 1) * gap / 2 + 110 * s, 2)], 2, (130, 130, 130), cap=False)
        for i, a in enumerate(atores):
            sp, dx, _ = a(tl, m); p.paste(sp, (i - (n - 1) / 2) * gap + dx, 0)
        if rot: p.text(0, 30, rot, "alegi", 22, ROT)
        return p.sprite("grupo"), 0, 0
    d = Dyn(fn, None, "grupo", atores[0].sons, ref_t=(entra[2] if entra else 0) + 6.0, pos_marco=1.0)
    d.acao_fim = max(a.acao_fim for a in atores) + 0.0
    d.parado = atores[0].parado
    return d
