"""Renderiza um vídeo no modelo QUADRO BRANCO (references/modelo_quadro_branco.md).
Uso:
  python3 render_quadro.py <storyboard_modulo> <narracao.wav> <palavras.json> <saida.mp4> [--check] [--preview p.jpg] [--jobs 4] [--trecho T0 T1]
--check   : lista páginas/elementos com o tempo, e confere layout (sobreposição, margens, cabeçalho) e ritmo (intervalo entre
            entradas, duração das páginas). Tem que dar "erros 0" antes de renderizar.
--preview : uma folha com cada página no seu último instante (o que o espectador vê antes da página limpar).

Storyboard (módulo python):
  ITENS = [dict(titulo=, apelido=, inicio="primeiras palavras do item", icone=lambda: Sprite,
                paginas=[ [ (frase, lambda: Sprite, {x:, y:, anim:, dt:}), ... ], ... ]), ...]
  FIM = dict(inicio=, paginas=[...], cartao="frase que abre o cartão final")
  INSCREVA = ["frase", ...]   # onde a pílula de inscrição aparece (4,6 s)
Sem x: os elementos da página são distribuídos da esquerda para a direita. Sem y: boneco/grupo com os pés em 690, o resto em 450.
"""
import sys, os, json, math, importlib, argparse, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quadro as Q
from render_longo import Align

FPS = 24; W, H = 1280, 720
DUR = {"pop": 0.38, "cai": 0.42, "desliza": 0.42, "gira": 0.5, "desenha": 0.3, "surge": 0.0}
Y_PADRAO = {"boneco": 652, "grupo": 640}

def ease_out(p): return 1 - (1 - p) ** 3
def ease_back(p, k=1.70158): p -= 1; return 1 + (k + 1) * p ** 3 + k * p ** 2

class El:
    def __init__(s, t0, sp, x, y, anim):
        s.t0, s.sp, s.x, s.y = t0, sp, x, y; s.anim = anim or sp.anim or "pop"; s.dur = DUR.get(s.anim, 0.4)
        s._proj = None
    def caixa(s): return s.sp.caixa(s.x, s.y)

# ------------------------------------------------------------------ linha do tempo
def montar(sb, al, total, construir=True):
    """devolve lista de blocos: dict(t0, t1, item, header=[El], paginas=[dict(t0, t1, els=[El])])"""
    blocos = []; cur = 0; avisos = []
    fontes = list(enumerate(sb.ITENS)) + ([("fim", sb.FIM)] if getattr(sb, "FIM", None) else [])
    for n, it in fontes:
        i0, sc = al.find(it["inicio"], cur, cur + 800)
        if i0 is None: raise SystemExit(f"início não encontrado: {it['inicio']} ({sc:.2f})")
        t_it = max(0.0, al.t[i0] - 0.08); cur = i0 + 1
        bl = dict(t0=t_it, item=n, header=[], paginas=[])
        if n != "fim":
            hd = Q.cabecalho(it["titulo"]); bl["header"].append(El(t_it, hd, 640, 40, "surge"))
            ic = it["icone"]()
            k = min(230 / ic.w, 84 / ic.h, 1.0)
            if k < 1:
                ic = Q.Sprite(ic.img.resize((max(1, int(ic.w * k)), max(1, int(ic.h * k))), Image.LANCZOS), ic.ax * k, ic.ay * k, ic.kind, ic.anim)
            bl["header"].append(El(t_it, ic, 640, 132, "cai"))
            bw = max(150, min(300, ic.w + 20))
            p0 = [El(t_it + 0.55, Q.colchete(bw), 640, 188, "desenha"), El(t_it + 0.85, Q.apelido(it["apelido"]), 640, 214, "surge")]
            bl["paginas"].append(dict(t0=t_it, els=p0, nome="apelido"))
        for pi, pg in enumerate(it["paginas"]):
            els = []
            for b in pg:
                frase, fn = b[0], b[1]; op = b[2] if len(b) > 2 else {}
                j, sc = al.find(frase, cur, cur + 220)
                if j is None: raise SystemExit(f"frase não encontrada (item {n}, página {pi + 1}): '{frase}' ({sc:.2f})")
                cur = j + 1
                t = al.t[j] - 0.05 + op.get("dt", 0.0)
                sp = fn() if construir else None
                els.append(dict(t=t, sp=sp, op=op, frase=frase))
            # layout esquerda -> direita para quem não tem x
            livres = [e for e in els if "x" not in e["op"]]
            if livres:
                ws = [e["sp"].w for e in livres]; folga = (1200 - 80) - sum(ws); g = folga / (len(livres) + 1)
                x = 80 + max(g, 10)
                for e, w in zip(livres, ws):
                    e["op"] = dict(e["op"]); e["op"]["x"] = x + e["sp"].ax; x += w + max(g, 10)
            pel = []
            for e in els:
                sp = e["sp"]; y = e["op"].get("y", Y_PADRAO.get(sp.kind, 450))
                el = El(e["t"], sp, e["op"]["x"], y, e["op"].get("anim")); el.frase = e["frase"]; pel.append(el)
            bl["paginas"].append(dict(t0=min(e.t0 for e in pel), els=pel, nome=f"p{pi + 1}"))
        blocos.append(bl)
    cart = None
    if getattr(sb, "FIM", None) and sb.FIM.get("cartao"):
        j, sc = al.find(sb.FIM["cartao"], cur, cur + 200)
        if j is None: raise SystemExit(f"frase do cartão final não encontrada ({sc:.2f})")
        cart = al.t[j] - 0.1
    # fim de cada página/bloco
    for bi, bl in enumerate(blocos):
        bl["t1"] = blocos[bi + 1]["t0"] if bi + 1 < len(blocos) else (cart if cart else total)
        for pi, pg in enumerate(bl["paginas"]):
            pg["t1"] = bl["paginas"][pi + 1]["t0"] if pi + 1 < len(bl["paginas"]) else bl["t1"]
    insc = []
    for fr in getattr(sb, "INSCREVA", []):
        j, sc = al.find(fr, 0)
        if j is not None: insc.append(al.t[j] + 0.4)
    return blocos, cart, insc

# ------------------------------------------------------------------ desenho de um quadro
def _alpha(img, a):
    if a >= 0.999: return img
    im = img.copy(); al = np.asarray(im.getchannel("A")).astype(np.float32) * a
    im.putalpha(Image.fromarray(al.astype(np.uint8))); return im

def _cola(fr, img, x, y):
    fr.paste(img, (int(round(x)), int(round(y))), img)

def desenhar_el(fr, e, T):
    sp = e.sp; p = 1.0 if e.dur <= 0 else min(1.0, max(0.0, (T - e.t0) / e.dur))
    if p >= 1.0 or e.anim == "surge":
        _cola(fr, sp.img, e.x - sp.ax, e.y - sp.ay); return
    a = e.anim
    if a == "desenha":
        if e._proj is None:
            dx, dy = getattr(sp, "dir", (1, 0)); L = math.hypot(dx, dy) or 1
            yy, xx = np.mgrid[0:sp.h, 0:sp.w]
            pr = ((xx - sp.ax) * dx + (yy - sp.ay) * dy) / L
            e._proj = (pr - pr.min()) / max(1e-6, pr.max() - pr.min())
        m = (e._proj <= ease_out(p)).astype(np.float32)
        im = sp.img.copy(); al = np.asarray(im.getchannel("A")).astype(np.float32) * m
        im.putalpha(Image.fromarray(al.astype(np.uint8))); _cola(fr, im, e.x - sp.ax, e.y - sp.ay); return
    if a == "cai":
        q = ease_out(p); dy = -80 * (1 - q) + 6 * math.sin(p * math.pi) * (p > 0.6)
        _cola(fr, _alpha(sp.img, min(1, p * 3)), e.x - sp.ax, e.y - sp.ay + dy); return
    if a == "desliza":
        q = ease_out(p); _cola(fr, _alpha(sp.img, min(1, p * 3)), e.x - sp.ax - 110 * (1 - q), e.y - sp.ay); return
    if a in ("pop", "gira"):
        k = 0.55 + 0.45 * ease_back(p) if a == "pop" else 0.7 + 0.3 * ease_out(p)
        w, h = max(1, int(sp.w * k)), max(1, int(sp.h * k)); im = sp.img.resize((w, h), Image.BILINEAR)
        ax, ay = sp.ax * k, sp.ay * k
        if a == "gira":
            ang = 38 * (1 - ease_back(p, 2.2))
            big = Image.new("RGBA", (w * 2 + 40, h * 2 + 40), (0, 0, 0, 0)); ox, oy = w // 2 + 20, h // 2 + 20
            big.paste(im, (ox, oy)); big = big.rotate(ang, Image.BICUBIC, center=(ox + ax, oy + ay))
            im = big; ax, ay = ox + ax, oy + ay
        _cola(fr, _alpha(im, min(1, p * 3)), e.x - ax, e.y - ay); return
    _cola(fr, sp.img, e.x - sp.ax, e.y - sp.ay)

G = {}
def frame_at(T):
    blocos, cart = G["blocos"], G["cart"]
    if cart is not None and T >= cart: return Q.cartao_final(T - cart)
    bl = blocos[0]
    for b in blocos:
        if b["t0"] <= T: bl = b
    pg = bl["paginas"][0]
    for p_ in bl["paginas"]:
        if p_["t0"] <= T: pg = p_
    els = [e for e in bl["header"] + pg["els"] if e.t0 <= T]
    feitos = tuple(id(e) for e in els if T >= e.t0 + e.dur)
    key = (id(pg), feitos)
    if G.get("ck") != key:
        base = Image.new("RGB", (W, H), Q.PAPEL)
        for e in els:
            if id(e) in feitos: desenhar_el(base, e, 1e9)
        G["ck"], G["cimg"] = key, base
    fr = G["cimg"].copy() if len(feitos) < len(els) or G["insc"] else G["cimg"]
    for e in els:
        if id(e) not in feitos: desenhar_el(fr, e, T)
    for ti in G["insc"]:
        if ti <= T <= ti + 4.7:
            if fr is G["cimg"]: fr = fr.copy()
            Q.pilula(fr, T - ti)
    return fr

def init_worker(args):
    sb = importlib.import_module(args["sb"]); al = Align(json.load(open(args["words"])))
    blocos, cart, insc = montar(sb, al, args["total"])
    G.update(blocos=blocos, cart=cart, insc=insc)

def render_chunk(job):
    f0, f1, path = job
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "animation", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(f0, f1): ff.stdin.write(frame_at(fi / FPS).convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); return path

# ------------------------------------------------------------------ conferência
def _inter(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

def _area_tinta(e, cx):
    """área de pixels opacos do elemento dentro da caixa cx (para não acusar caixas vazias que só se tocam)"""
    x0, y0 = int(cx[0] - (e.x - e.sp.ax)), int(cx[1] - (e.y - e.sp.ay)); x1, y1 = int(cx[2] - (e.x - e.sp.ax)), int(cx[3] - (e.y - e.sp.ay))
    a = np.asarray(e.sp.img.getchannel("A"))[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    return a > 60

def conferir(blocos, cart, insc, total):
    erros = avisos = 0; gaps = []; durs = []; nels = []
    def msg(tipo, s):
        nonlocal erros, avisos
        if tipo == "ERRO": erros += 1
        else: avisos += 1
        print(f"  {tipo} {s}")
    todos = []
    for bl in blocos:
        print(f"== {bl['item'] if bl['item'] == 'fim' else bl['item'] + 1}  {bl['t0']:7.2f}–{bl['t1']:7.2f}")
        for pg in bl["paginas"]:
            d = pg["t1"] - pg["t0"]; durs.append(d); nels.append(len(pg["els"]))
            print(f"   [{pg['nome']}] {pg['t0']:7.2f} ({d:4.1f} s, {len(pg['els'])} el.)  " + " | ".join(f"{e.t0:6.2f} {getattr(e, 'frase', '')[:22]}" for e in pg["els"]))
            if d > 14: msg("AVISO", f"página longa ({d:.1f} s) em {pg['t0']:.1f} — divida ou ponha mais elementos")
            if pg["nome"] != "apelido" and d > 3 and len(pg["els"]) < 2: msg("AVISO", f"página com 1 elemento só em {pg['t0']:.1f}")
            todos += [e.t0 for e in pg["els"]]
            cxs = [(e, e.caixa()) for e in pg["els"]]
            for e, c in cxs:
                if c[0] < 6 or c[2] > W - 6 or c[3] > H - 4 or c[1] < 4: msg("ERRO", f"fora da tela: '{getattr(e, 'frase', '')}' caixa={tuple(int(v) for v in c)}")
                if pg["nome"] != "apelido" and bl["item"] != "fim" and c[1] < 172: msg("ERRO", f"invade o cabeçalho: '{getattr(e, 'frase', '')}' topo={c[1]:.0f}")
                for ti in insc:
                    if pg["t0"] < ti + 4.6 and pg["t1"] > ti and c[3] > 615 and c[2] > 380 and c[0] < 900 and e.t0 < ti + 4.6:
                        msg("AVISO", f"'{getattr(e, 'frase', '')}' embaixo da pílula de inscrição (t={ti:.1f})")
            for i in range(len(cxs)):
                for j in range(i + 1, len(cxs)):
                    (e1, c1), (e2, c2) = cxs[i], cxs[j]
                    if e1.sp.kind == "linha" or e2.sp.kind == "linha": continue
                    if _inter(c1, c2) <= 0: continue
                    cx = (max(c1[0], c2[0]), max(c1[1], c2[1]), min(c1[2], c2[2]), min(c1[3], c2[3]))
                    m1, m2 = _area_tinta(e1, cx), _area_tinta(e2, cx)
                    if m1.shape == m2.shape and m1.size:
                        sob = (m1 & m2).sum()
                        if sob > 60: msg("ERRO", f"sobreposição: '{getattr(e1, 'frase', '')}' x '{getattr(e2, 'frase', '')}' ({sob} px)")
    todos.sort()
    gaps = np.diff(todos) if len(todos) > 1 else np.array([0])
    for a, b in zip(todos, todos[1:]):
        if b - a > 4.0: msg("AVISO", f"{b - a:.1f} s sem nada entrar ({a:.1f}–{b:.1f})")
    print(f"\nelementos {len(todos)}  páginas {len(durs)}  intervalo médio {np.mean(gaps):.2f} s (mediana {np.median(gaps):.2f})  "
          f"página média {np.mean(durs):.1f} s  el./página {np.mean(nels):.1f}   [referência: 1,5 s | 8 s | 5,4]")
    print(f"erros {erros}  avisos {avisos}")
    return erros

def preview(blocos, out, frame_fn):
    ts = []
    for bl in blocos:
        for pg in bl["paginas"]: ts.append(min(pg["t1"] - 0.05, max(e.t0 + e.dur for e in pg["els"] + bl["header"]) + 0.02))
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
    init_worker(args); blocos, cart, insc = G["blocos"], G["cart"], G["insc"]
    total = narr + 3.5
    if a.check:
        e = conferir(blocos, cart, insc, total)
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
    # áudio: só a narração (o modelo não tem trilha nem efeitos), com o silêncio do cartão final no fim
    t0s = f_ini / FPS; dur = (f_fim - f_ini) / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/video.mp4", "-ss", f"{t0s:.3f}", "-t", f"{dur:.3f}", "-i", a.wav,
                    "-filter_complex", f"[1:a]apad=whole_dur={dur:.3f}[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", a.out], check=True)
    print("ok", a.out)

if __name__ == "__main__":
    main()
