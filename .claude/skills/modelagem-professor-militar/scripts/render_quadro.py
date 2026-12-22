"""Renderiza um vídeo no modelo QUADRO BRANCO (references/modelo_quadro_branco.md) — versão DINÂMICA.
Uso:
  python3 render_quadro.py <storyboard_modulo> <narracao.wav> <palavras.json> <saida.mp4> [--check] [--preview p.jpg] [--jobs 4] [--trecho T0 T1]
--check   : lista páginas/elementos com o tempo e confere layout (sobreposição, margens, cabeçalho) e ritmo. Tem que dar "erros 0".
--preview : folha com cada página no seu último instante.

Storyboard (módulo python):
  ABERTURA = dict(inicio=, paginas=[...])          # gancho antes do 1º item (sem cabeçalho) — opcional
  ITENS = [dict(titulo=, apelido=, inicio=, icone=lambda: Sprite, paginas=[...]), ...]
  FIM = dict(inicio=, paginas=[...], cartao="frase que abre o cartão final")
  INSCREVA = ["frase", ...]                         # pílula de inscrição
  TRILHA = 0.22 (volume da trilha; 0 = sem trilha) ; SONS = True (efeitos)
  página = [ (frase, lambda: Sprite|Dyn, {x, y, anim, dt, foco, tremor, som, marcos}) , ... ]
    foco=True   -> a câmera dá um "soco" de zoom nesse elemento (1,5 s)
    tremor=k    -> a tela treme (explosão, carimbo)
    marcos=[frase, ...] -> tempos extras passados para o Dyn (ex.: quando os aviões explodem)
Dinâmica: câmera sempre viva (empurra devagar em cada página), transição em chicote entre páginas, elementos com ação
(quadro_acao.py), efeitos sonoros e trilha com ducking (sons.py).
"""
import sys, os, json, math, importlib, argparse, subprocess, random
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quadro as Q
from render_longo import Align

FPS = 24; W, H = 1280, 720
DUR = {"pop": 0.34, "cai": 0.38, "desliza": 0.38, "gira": 0.45, "desenha": 0.3, "surge": 0.0, "carimbo": 0.18, "dyn": 0.0}
SOM = {"pop": "pop", "cai": "tum", "desliza": "whoosh", "gira": "pop", "desenha": "risco", "carimbo": "carimbo"}
Y_PADRAO = {"boneco": 652, "grupo": 640}
WHIP = 0.24          # duração da transição em chicote

def ease_out(p): return 1 - (1 - p) ** 3
def ease_io(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def ease_back(p, k=1.70158): p -= 1; return 1 + (k + 1) * p ** 3 + k * p ** 2

class El:
    def __init__(s, t0, sp, x, y, anim, dyn=None, op=None):
        s.t0, s.sp, s.x, s.y, s.dyn = t0, sp, x, y, dyn; s.op = op or {}
        s.anim = "dyn" if dyn is not None else (anim or sp.anim or "pop")
        s.dur = (dyn.fim if dyn.fim is not None else 1e9) if dyn is not None else DUR.get(s.anim, 0.4)
        s._proj = None; s.marcos = []; s._final = None; s.frase = ""
    def caixa(s): return s.sp.caixa(s.x, s.y)

# ------------------------------------------------------------------ linha do tempo
def _blocos_fonte(sb):
    f = []
    if getattr(sb, "ABERTURA", None): f.append(("abertura", sb.ABERTURA))
    f += list(enumerate(sb.ITENS))
    if getattr(sb, "FIM", None): f.append(("fim", sb.FIM))
    return f

def montar(sb, al, total, construir=True):
    blocos = []; cur = 0
    for n, it in _blocos_fonte(sb):
        i0, sc = al.find(it["inicio"], cur, cur + 800)
        if i0 is None: raise SystemExit(f"início não encontrado: {it['inicio']} ({sc:.2f})")
        t_it = max(0.0, al.t[i0] - 0.08); cur = i0
        bl = dict(t0=t_it, item=n, header=[], paginas=[])
        if n not in ("fim", "abertura"):
            cur = i0 + 1
            hd = Q.cabecalho(it["titulo"]); bl["header"].append(El(t_it, hd, 640, 40, "surge"))
            ic = it["icone"]()
            k = min(230 / ic.w, 84 / ic.h, 1.0)
            if k < 1: ic = Q.Sprite(ic.img.resize((max(1, int(ic.w * k)), max(1, int(ic.h * k))), Image.LANCZOS), ic.ax * k, ic.ay * k, ic.kind, ic.anim)
            bl["header"].append(El(t_it, ic, 640, 132, "cai"))
            if it.get("apelido"):
                bw = max(150, min(300, ic.w + 20))
                p0 = [El(t_it + 0.45, Q.colchete(bw), 640, 188, "desenha"), El(t_it + 0.7, Q.apelido(it["apelido"]), 640, 214, "surge")]
                bl["paginas"].append(dict(t0=t_it, els=p0, nome="apelido"))
        for pi, pg in enumerate(it["paginas"]):
            els = []
            for b in pg:
                frase, fn = b[0], b[1]; op = dict(b[2]) if len(b) > 2 else {}
                j, sc = al.find(frase, cur, cur + 220)
                if j is None: raise SystemExit(f"frase não encontrada ({n}, página {pi + 1}): '{frase}' ({sc:.2f})")
                cur = j + 1; t = al.t[j] - 0.05 + op.get("dt", 0.0)
                obj = fn() if construir else None
                dyn = obj if (obj is not None and hasattr(obj, "fn") and hasattr(obj, "ref")) else None
                sp = dyn.ref if dyn else obj
                marcos = []
                for mf in op.get("marcos", []):
                    jm, scm = al.find(mf, cur, cur + 220)
                    if jm is None: raise SystemExit(f"marco não encontrado: '{mf}' ({scm:.2f})")
                    marcos.append(al.t[jm] - 0.05 - t)
                els.append(dict(t=t, sp=sp, dyn=dyn, op=op, frase=frase, marcos=marcos))
            livres = [e for e in els if "x" not in e["op"]]
            if livres:
                ws = [e["sp"].w for e in livres]; folga = (1200 - 80) - sum(ws); g = folga / (len(livres) + 1)
                x = 80 + max(g, 10)
                for e, w in zip(livres, ws): e["op"]["x"] = x + e["sp"].ax; x += w + max(g, 10)
            pel = []
            for e in els:
                sp = e["sp"]; y = e["op"].get("y", Y_PADRAO.get(sp.kind, 450))
                el = El(e["t"], sp, e["op"]["x"], y, e["op"].get("anim"), e["dyn"], e["op"]); el.frase = e["frase"]; el.marcos = e["marcos"]
                pel.append(el)
            bl["paginas"].append(dict(t0=min(e.t0 for e in pel), els=pel, nome=f"p{pi + 1}"))
        blocos.append(bl)
    cart = None
    if getattr(sb, "FIM", None) and sb.FIM.get("cartao") == "__fim__":
        cart = total + 0.15
    elif getattr(sb, "FIM", None) and sb.FIM.get("cartao"):
        j, sc = al.find(sb.FIM["cartao"], cur, cur + 200)
        if j is None: raise SystemExit(f"frase do cartão final não encontrada ({sc:.2f})")
        cart = al.t[j] - 0.1
    todas = []
    for bi, bl in enumerate(blocos):
        bl["t1"] = blocos[bi + 1]["t0"] if bi + 1 < len(blocos) else (cart if cart else total)
        for pi, pg in enumerate(bl["paginas"]):
            pg["t1"] = bl["paginas"][pi + 1]["t0"] if pi + 1 < len(bl["paginas"]) else bl["t1"]
            pg["bloco"] = bl; todas.append(pg)
    for i, pg in enumerate(todas): pg["ant"] = todas[i - 1] if i > 0 else None; pg["idx"] = i
    insc = []
    for fr in getattr(sb, "INSCREVA", []):
        j, sc = al.find(fr, 0)
        if j is not None: insc.append(al.t[j] + 0.4)
    return blocos, cart, insc

# ------------------------------------------------------------------ desenho
def _alpha(img, a):
    if a >= 0.999: return img
    im = img.copy(); al = np.asarray(im.getchannel("A")).astype(np.float32) * a
    im.putalpha(Image.fromarray(al.astype(np.uint8))); return im

def _cola(fr, img, x, y): fr.paste(img, (int(round(x)), int(round(y))), img)

def desenhar_el(fr, e, T):
    tl = T - e.t0
    if e.dyn is not None:
        if e.dyn.fim is not None and tl >= e.dyn.fim:
            if e._final is None: e._final = e.dyn(e.dyn.fim, e.marcos)
            sp, dx, dy = e._final
        else:
            sp, dx, dy = e.dyn(max(0.0, tl), e.marcos)
        a = min(1.0, tl / 0.12) if tl < 0.12 else 1.0
        _cola(fr, _alpha(sp.img, a), e.x + dx - sp.ax, e.y + dy - sp.ay); return
    sp = e.sp; p = 1.0 if e.dur <= 0 else min(1.0, max(0.0, tl / e.dur))
    if p >= 1.0 or e.anim == "surge":
        _cola(fr, sp.img, e.x - sp.ax, e.y - sp.ay); return
    a = e.anim
    if a == "desenha":
        if e._proj is None:
            dx, dy = getattr(sp, "dir", (1, 0)); L = math.hypot(dx, dy) or 1
            yy, xx = np.mgrid[0:sp.h, 0:sp.w]; pr = ((xx - sp.ax) * dx + (yy - sp.ay) * dy) / L
            e._proj = (pr - pr.min()) / max(1e-6, pr.max() - pr.min())
        m = (e._proj <= ease_out(p)).astype(np.float32)
        im = sp.img.copy(); al = np.asarray(im.getchannel("A")).astype(np.float32) * m
        im.putalpha(Image.fromarray(al.astype(np.uint8))); _cola(fr, im, e.x - sp.ax, e.y - sp.ay); return
    if a == "cai":
        q = ease_out(p); dy = -90 * (1 - q) + 7 * math.sin(p * math.pi) * (p > 0.6)
        _cola(fr, _alpha(sp.img, min(1, p * 3)), e.x - sp.ax, e.y - sp.ay + dy); return
    if a == "desliza":
        q = ease_out(p); _cola(fr, _alpha(sp.img, min(1, p * 3)), e.x - sp.ax - 140 * (1 - q), e.y - sp.ay); return
    if a in ("pop", "gira", "carimbo"):
        if a == "pop": k = 0.5 + 0.5 * ease_back(p, 2.4)
        elif a == "gira": k = 0.6 + 0.4 * ease_out(p)
        else: k = 2.3 - 1.3 * ease_out(p)
        w, h = max(1, int(sp.w * k)), max(1, int(sp.h * k)); im = sp.img.resize((w, h), Image.BILINEAR); ax, ay = sp.ax * k, sp.ay * k
        if a == "gira":
            ang = 50 * (1 - ease_back(p, 2.2))
            big = Image.new("RGBA", (w * 2 + 40, h * 2 + 40), (0, 0, 0, 0)); ox, oy = w // 2 + 20, h // 2 + 20
            big.paste(im, (ox, oy)); big = big.rotate(ang, Image.BICUBIC, center=(ox + ax, oy + ay)); im = big; ax, ay = ox + ax, oy + ay
        _cola(fr, _alpha(im, min(1, p * (6 if a == "carimbo" else 3))), e.x - ax, e.y - ay); return
    _cola(fr, sp.img, e.x - sp.ax, e.y - sp.ay)

G = {}
def _pagina_em(T):
    pg = G["todas"][0]
    for p_ in G["todas"]:
        if p_["t0"] <= T: pg = p_
    return pg

def _camera(pg, T):
    """zoom lento contínuo + soco de zoom nos elementos com foco + tremor"""
    d = max(1.0, pg["t1"] - pg["t0"]); u = (T - pg["t0"]) / d
    z = 1.0 + 0.045 * ease_io(u); cx, cy = 640.0, 400.0
    for e in pg["els"]:
        f = e.op.get("foco")
        if f and T >= e.t0:
            tl = T - e.t0; k = ease_io(tl / 0.35) * (1 - ease_io((tl - 1.4) / 0.5))
            if k > 0:
                zf = 1.0 + (0.22 if f is True else float(f))
                b = e.caixa(); fx, fy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                z = z + (zf - z) * k; cx = cx + (fx - cx) * k; cy = cy + (fy - cy) * k
    sx = sy = 0.0
    for e in pg["els"]:
        tr = e.op.get("tremor") or (0.6 if e.anim == "carimbo" else 0)
        if tr:
            ts = [e.t0] + [e.t0 + m + i * 0.4 for m in e.marcos[:1] for i in range(3)] if e.dyn is not None else [e.t0 + e.dur]
            for t_ in ts:
                if 0 <= T - t_ < 0.4:
                    a = 9 * tr * (1 - (T - t_) / 0.4); r = random.Random(int(T * 240)); sx += r.uniform(-a, a); sy += r.uniform(-a, a)
    return z, cx, cy, sx, sy

def _aplica_camera(im, z, cx, cy, sx, sy):
    if sx or sy: z = max(z, 1.0 + 2.2 * max(abs(sx), abs(sy)) / W)
    bw, bh = W / z, H / z
    cx = min(max(cx + sx / z, bw / 2), W - bw / 2); cy = min(max(cy + sy / z, bh / 2), H - bh / 2)
    if abs(z - 1) < 1e-4 and not sx and not sy: return im
    return im.resize((W, H), Image.BICUBIC, box=(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2))

def _conteudo(pg, T):
    """papel + elementos da página (sem cabeçalho), já com a câmera"""
    els = [e for e in pg["els"] if e.t0 <= T]
    feitos = tuple(id(e) for e in els if T >= e.t0 + e.dur)
    key = (id(pg), feitos)
    if G.get("ck") != key:
        base = Image.new("RGB", (W, H), Q.PAPEL)
        for e in els:
            if id(e) in feitos: desenhar_el(base, e, 1e9 if e.dyn is None else e.t0 + e.dur + 1)
        G["ck"], G["cimg"] = key, base
    fr = G["cimg"].copy()
    for e in els:
        if id(e) not in feitos: desenhar_el(fr, e, T)
    return _aplica_camera(fr, *_camera(pg, T))

_FAIXA = None
def _faixa_cabecalho():
    global _FAIXA
    if _FAIXA is None:
        a = np.zeros((H, W), np.uint8); a[:168] = 255
        for y in range(168, 192): a[y] = int(255 * (1 - (y - 168) / 24))
        im = Image.new("RGBA", (W, H), Q.PAPEL + (255,)); im.putalpha(Image.fromarray(a)); _FAIXA = im
    return _FAIXA

def frame_at(T):
    cart = G["cart"]
    if cart is not None and T >= cart: return Q.cartao_final(T - cart)
    pg = _pagina_em(T); bl = pg["bloco"]
    fr = _conteudo(pg, T)
    ant = pg["ant"]
    if ant is not None and T - pg["t0"] < WHIP:
        u = ease_io((T - pg["t0"]) / WHIP)
        if G.get("ant_key") != id(ant):
            G["ant_key"] = id(ant); t_ant = ant["t1"] - 0.01
            G["ant_img"] = _conteudo(ant, t_ant)
            if ant["bloco"]["header"] and ant["bloco"] is bl:
                pass
        old = G["ant_img"]
        def borra(im): return im.resize((W // 6, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
        comp = Image.new("RGB", (W, H), Q.PAPEL)
        comp.paste(borra(old) if 0.15 < u < 0.85 else old, (int(-u * W), 0))
        comp.paste(borra(fr) if 0.15 < u < 0.85 else fr, (int((1 - u) * W), 0))
        fr = comp
    if bl["header"]:
        fr.paste(_faixa_cabecalho(), (0, 0), _faixa_cabecalho())
        for e in bl["header"]:
            if e.t0 <= T: desenhar_el(fr, e, T)
    for ti in G["insc"]:
        if ti <= T <= ti + 4.7: Q.pilula(fr, T - ti)
    return fr

def init_worker(args):
    sb = importlib.import_module(args["sb"]); al = Align(json.load(open(args["words"])))
    blocos, cart, insc = montar(sb, al, args["total"])
    todas = [pg for bl in blocos for pg in bl["paginas"]]
    G.update(blocos=blocos, cart=cart, insc=insc, todas=todas, sb=sb)

def render_chunk(job):
    f0, f1, path = job
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(f0, f1): ff.stdin.write(frame_at(fi / FPS).convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); return path

# ------------------------------------------------------------------ áudio
def eventos_som(blocos, cart, insc):
    ev = []
    todas = [pg for bl in blocos for pg in bl["paginas"]]
    for i, pg in enumerate(todas):
        if i > 0: ev.append((pg["t0"] - 0.12, "whoosh", 0.8))
        for e in pg["els"]:
            som = e.op.get("som", None)
            if som is False: continue
            if e.dyn is not None:
                for dt, nome, g in e.dyn.sons:
                    if isinstance(dt, str):
                        base, _, extra = dt.partition("+"); k = int(base[1:])
                        if k >= len(e.marcos): continue
                        dt = e.marcos[k] + (float(extra) if extra else 0.0)
                    ev.append((e.t0 + dt, nome, g))
            else:
                nome = som or SOM.get(e.anim)
                if nome: ev.append((e.t0 + (e.dur if e.anim == "carimbo" else 0.0), nome, 0.55 if nome != "carimbo" else 0.9))
    for bl in blocos:
        if bl["header"]: ev.append((bl["t0"] + 0.1, "tum", 0.6))
    for ti in insc: ev.append((ti + 2.05, "clique", 0.8))
    if cart is not None: ev += [(cart, "whoosh", 0.8), (cart + 1.95, "clique", 0.8)]
    return ev

# ------------------------------------------------------------------ conferência
def _inter(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

def _area_tinta(e, cx):
    x0, y0 = int(cx[0] - (e.x - e.sp.ax)), int(cx[1] - (e.y - e.sp.ay)); x1, y1 = int(cx[2] - (e.x - e.sp.ax)), int(cx[3] - (e.y - e.sp.ay))
    a = np.asarray(e.sp.img.getchannel("A"))[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    return a > 60

def fim_da_acao(e):
    """quando a ação do elemento termina (o --check e o esticar_pausas usam a mesma conta)"""
    if e.dyn is None: return e.t0 + e.dur
    d = e.dyn; fins = []
    if d.fim is not None: fins.append(d.fim)
    if getattr(d, "acao_fim", None) is not None: fins.append(d.acao_fim)
    if e.marcos: fins.append(e.marcos[-1] + d.pos_marco)
    return e.t0 + (max(fins) if fins else 0.8)

def conferir(blocos, cart, insc, total):
    erros = avisos = 0; durs = []; nels = []
    def msg(tipo, s):
        nonlocal erros, avisos
        if tipo == "ERRO": erros += 1
        else: avisos += 1
        print(f"  {tipo} {s}")
    todos = []
    for bl in blocos:
        print(f"== {bl['item'] if isinstance(bl['item'], str) else bl['item'] + 1}  {bl['t0']:7.2f}–{bl['t1']:7.2f}")
        for pg in bl["paginas"]:
            d = pg["t1"] - pg["t0"]; durs.append(d); nels.append(len(pg["els"]))
            print(f"   [{pg['nome']}] {pg['t0']:7.2f} ({d:4.1f} s, {len(pg['els'])} el.)  " + " | ".join(f"{e.t0:6.2f} {e.frase[:22]}" for e in pg["els"]))
            if d > 14: msg("AVISO", f"página longa ({d:.1f} s) em {pg['t0']:.1f}")
            if pg["nome"] != "apelido" and d > 3 and len(pg["els"]) < 2: msg("AVISO", f"página com 1 elemento só em {pg['t0']:.1f}")
            # dar tempo de VER: cada elemento fica >= 1,5 s na tela e a ação dele acaba >= 0,9 s antes da página trocar
            for e in pg["els"]:
                fim_acao = fim_da_acao(e)
                if pg["t1"] - e.t0 < 1.5: msg("ERRO", f"'{e.frase}' fica só {pg['t1'] - e.t0:.1f} s na tela (mín. 1,5 s)")
                elif pg["t1"] - fim_acao < 0.9: msg("ERRO", f"a ação de '{e.frase}' termina {pg['t1'] - fim_acao:.1f} s antes da página trocar (mín. 0,9 s)")
            todos += [e.t0 for e in pg["els"]]
            cxs = [(e, e.caixa()) for e in pg["els"]]
            for e, c in cxs:
                if e.op.get("borda"): pass
                elif c[0] < 6 or c[2] > W - 6 or c[3] > H - 4 or c[1] < 4: msg("ERRO", f"fora da tela: '{e.frase}' caixa={tuple(int(v) for v in c)}")
                if pg["nome"] != "apelido" and bl["header"] and c[1] < 172: msg("ERRO", f"invade o cabeçalho: '{e.frase}' topo={c[1]:.0f}")
                for ti in insc:
                    if pg["t0"] < ti + 4.6 and pg["t1"] > ti and c[3] > 615 and c[2] > 380 and c[0] < 900 and e.t0 < ti + 4.6:
                        msg("AVISO", f"'{e.frase}' embaixo da pílula de inscrição (t={ti:.1f})")
            for i in range(len(cxs)):
                for j in range(i + 1, len(cxs)):
                    (e1, c1), (e2, c2) = cxs[i], cxs[j]
                    if e1.sp.kind in ("linha", "carimbo") or e2.sp.kind in ("linha", "carimbo"): continue
                    if e1.op.get("sobre") or e2.op.get("sobre"): continue
                    if _inter(c1, c2) <= 0: continue
                    cx = (max(c1[0], c2[0]), max(c1[1], c2[1]), min(c1[2], c2[2]), min(c1[3], c2[3]))
                    m1, m2 = _area_tinta(e1, cx), _area_tinta(e2, cx)
                    if m1.shape == m2.shape and m1.size and (m1 & m2).sum() > 60:
                        msg("ERRO", f"sobreposição: '{e1.frase}' x '{e2.frase}' ({(m1 & m2).sum()} px)")
    # MOVIMENTO (pedido do usuário: "o vídeo de referência tem mais movimento dos personagens")
    els = [e for bl in blocos for pg in bl["paginas"] if pg["nome"] != "apelido" for e in pg["els"]]
    acao = [e for e in els if e.dyn is not None and not getattr(e.dyn, "parado", False)]
    gente = [e for e in els if e.sp.kind in ("boneco", "grupo")]; gente_mov = [e for e in gente if e.dyn is not None and not getattr(e.dyn, "parado", False)]
    p_acao = len(acao) / max(1, len(els)); p_gente = len(gente_mov) / max(1, len(gente))
    print(f"\nmovimento: {len(acao)}/{len(els)} elementos com ação ({p_acao:.0%}; meta >= 50%)  |  "
          f"personagens se mexendo: {len(gente_mov)}/{len(gente)} ({p_gente:.0%}; meta >= 70%)")
    if p_acao < 0.5: msg("AVISO", f"pouca ação: só {p_acao:.0%} dos elementos se mexem (meta >= 50%)")
    if gente and p_gente < 0.7: msg("AVISO", f"personagens parados: só {p_gente:.0%} se mexem (meta >= 70%); use as ações de quadro_acao")
    todos.sort(); gaps = np.diff(todos) if len(todos) > 1 else np.array([0])
    for a, b in zip(todos, todos[1:]):
        if b - a > 4.0: msg("AVISO", f"{b - a:.1f} s sem nada entrar ({a:.1f}–{b:.1f})")
    print(f"\nelementos {len(todos)}  páginas {len(durs)}  intervalo médio {np.mean(gaps):.2f} s (mediana {np.median(gaps):.2f})  "
          f"página média {np.mean(durs):.1f} s  el./página {np.mean(nels):.1f}   [referência: 1,5 s | 8 s | 5,4]")
    print(f"erros {erros}  avisos {avisos}")
    return erros

def preview(blocos, out, frame_fn):
    ts = []
    for bl in blocos:
        for pg in bl["paginas"]:
            fins = [e.t0 + min(e.dur, 2.5) for e in pg["els"] + bl["header"]] + [min(fim_da_acao(e), e.t0 + 6) for e in pg["els"]]
            ts.append(min(pg["t1"] - 0.05, max(fins) + 0.02))
    pag = int(os.environ.get("PREVIEW_PAG", "0")); ts = ts[pag * 20:(pag + 1) * 20]
    cols = 4; rows = math.ceil(len(ts) / cols); tw, th = 480, 270
    sh = Image.new("RGB", (cols * tw, rows * (th + 22)), (40, 40, 40)); d = ImageDraw.Draw(sh)
    for i, t in enumerate(ts):
        im = frame_fn(t).resize((tw - 6, th - 6), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 22); sh.paste(im, (x + 3, y + 3)); d.text((x + 6, y + th), f"{t:.1f}s", fill=(255, 255, 0))
    sh.save(out); print("preview", out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sb"); ap.add_argument("wav"); ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--preview"); ap.add_argument("--check", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--trecho", type=float, nargs=2)
    a = ap.parse_args()
    narr = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.wav]))
    args = dict(sb=a.sb, words=a.words, total=narr)
    init_worker(args); blocos, cart, insc, sb = G["blocos"], G["cart"], G["insc"], G["sb"]
    total = narr + 3.2
    if a.check:
        conferir(blocos, cart, insc, total)
        if a.preview: preview(blocos, a.preview, frame_at)
        return
    if a.preview: preview(blocos, a.preview, frame_at); return
    f_ini, f_fim = (int(a.trecho[0] * FPS), int(a.trecho[1] * FPS)) if a.trecho else (0, int(total * FPS))
    n = a.jobs; step = math.ceil((f_fim - f_ini) / n)
    tmp = a.out + "_parts"; os.makedirs(tmp, exist_ok=True)
    jobs = [(f_ini + i * step, min(f_fim, f_ini + (i + 1) * step), f"{tmp}/p{i:02d}.mp4") for i in range(n)]
    with Pool(n, initializer=init_worker, initargs=(args,)) as pool:
        for pth in pool.imap(render_chunk, jobs): print("ok", pth, flush=True)
    with open(f"{tmp}/list.txt", "w") as f:
        for _, _, p in jobs: f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", f"{tmp}/video.mp4"], check=True)
    # áudio: narração + efeitos + trilha (com ducking)
    import sons
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", a.wav, "-f", "f32le", "-ac", "1", "-ar", str(sons.SR), "-"])
    v = np.frombuffer(raw, np.float32)
    ev = eventos_som(blocos, cart, insc) if getattr(sb, "SONS", True) else []
    mix = sons.mixar(v, ev, total, getattr(sb, "TRILHA", 0.22))
    t0s = f_ini / FPS; dur = (f_fim - f_ini) / FPS
    mix = mix[int(t0s * sons.SR):int((t0s + dur) * sons.SR)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sons.SR), "-ac", "1", "-i", "-", f"{tmp}/audio.wav"], input=mix.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-shortest", a.out], check=True)
    print("ok", a.out)

if __name__ == "__main__":
    main()
