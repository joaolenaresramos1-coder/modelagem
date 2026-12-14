"""Renderiza um vídeo longo a partir de: áudio de narração pronto + transcrição com tempo por palavra + storyboard.
Uso:
  python3 render_longo.py <storyboard_modulo> <narracao.wav> <palavras.json> <saida.mp4> [--preview prev.jpg] [--check]
<palavras.json> = [[inicio, fim, "palavra"], ...] (gerado por tr_words.py / faster-whisper com word_timestamps).
"""
import sys, os, json, re, math, unicodedata, difflib, subprocess, importlib, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

FPS = 24
CANAL = "Explicação Militar"

def norm(w):
    w = unicodedata.normalize("NFKD", w.lower()); w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)

class Align:
    def __init__(self, words):
        self.t = []; self.w = []
        # candidatos a corte: início da palavra seguinte a um fim de frase/vírgula
        self.cuts_strong, self.cuts_soft = [], []
        for (a0, b0, x0), (a1, b1, x1) in zip(words, words[1:]):
            if re.search(r"[.!?:;]$", x0.strip()): self.cuts_strong.append(a1 - 0.04)
            elif x0.strip().endswith(","): self.cuts_soft.append(a1 - 0.04)
        for a, b, x in words:
            for part in re.split(r"[\s\-]+", x):
                n = norm(part)
                if n: self.t.append(a); self.w.append(n)
    def find(self, phrase, lo=0, hi=None):
        toks = [norm(x) for x in re.split(r"[\s\-]+", phrase) if norm(x)]
        hi = len(self.w) if hi is None else min(hi, len(self.w))
        best, bi = 0, None; k = len(toks)
        for i in range(lo, max(lo, hi - k + 1)):
            sc = sum(difflib.SequenceMatcher(None, toks[j], self.w[i + j]).ratio() for j in range(k)) / k
            if sc > best + 1e-9: best, bi = sc, i
            if sc == 1.0: break
        # tentativa com tokens juntos (números como "3 540" -> "3540")
        joined = "".join(toks)
        for i in range(lo, hi):
            if self.w[i] == joined and best < 1.0: best, bi = 1.0, i; break
        return (bi, best) if best >= 0.72 else (None, best)

# ---------------- linha do tempo ----------------
def build_timeline(sb, al, total):
    segs = []; cur = 0; warn = []
    for n, it in enumerate(sb.ITENS):
        i0, sc = al.find(it["inicio"], cur, cur + 600)
        if i0 is None: raise SystemExit(f"início do item {n+1} não encontrado: {it['inicio']} ({sc:.2f})")
        segs.append(dict(item=n, kind="sticker", wi=i0, start=al.t[i0] - 0.05)); cur = i0 + 1
        for frase, bg, sec, fn in it["cenas"]:
            j, sc = al.find(frase, cur, cur + 400)
            if j is None: raise SystemExit(f"cena não encontrada (item {n+1}): {frase} ({sc:.2f})")
            segs.append(dict(item=n, kind="cena", bg=bg, sec=sec, fn=fn, wi=j, start=al.t[j] - 0.05)); cur = j + 1
    fim, _ = al.find("por hoje e so", cur)
    segs.append(dict(item=len(sb.ITENS) - 1, kind="outro", wi=fim, start=al.t[fim] - 0.05))
    for a, b in zip(segs, segs[1:]): a["end"] = b["start"]; a["wj"] = b["wi"]
    segs[-1]["end"] = total; segs[-1]["wj"] = len(al.w)
    return segs, warn

class SceneWords:
    """Wd("frase") -> segundos desde o início da cena (busca só dentro da cena)"""
    def __init__(self, al, seg, log):
        self.al, self.seg, self.log, self.c = al, seg, log, {}
    def __call__(self, phrase):
        if phrase not in self.c:
            i, sc = self.al.find(phrase, self.seg["wi"], self.seg["wj"])
            if i is None:
                self.log.append(f"  gatilho não achado: '{phrase}' (melhor {sc:.2f}) item {self.seg['item']+1}")
                self.c[phrase] = 0.6
            else:
                self.c[phrase] = self.al.t[i] - self.seg["start"] - 0.05
                if sc < 0.9: self.log.append(f"  gatilho aproximado: '{phrase}' ~ '{' '.join(self.al.w[i:i+3])}' ({sc:.2f}) item {self.seg['item']+1}")
        return self.c[phrase]

# ---------------- planos (shots) e câmera ----------------
def make_shots(seg, al, mn=1.9, mx=3.6):
    """divide a cena em planos de ~2-3,5 s nos fins de frase (como o canal: um plano por ideia)"""
    s0, s1 = seg["start"], seg["end"]
    cuts = [s0]
    strong = [c for c in al.cuts_strong if s0 + mn <= c <= s1 - 1.2]
    soft = [c for c in al.cuts_soft if s0 + mn <= c <= s1 - 1.2]
    for c in sorted(strong + soft):
        last = cuts[-1]
        if c - last < mn: continue
        if c in soft and c - last < 2.8: continue
        cuts.append(c)
    # plano longo demais sem pausa: corta no meio
    out = [cuts[0]]
    for c in cuts[1:] + [s1]:
        while c - out[-1] > mx + 1.0: out.append(out[-1] + (c - out[-1]) / math.ceil((c - out[-1]) / mx))
        if c < s1: out.append(c)
    return out

def plan_camera(seg, k, shots, sb):
    """enquadramento do plano k: abre largo no 1º plano; depois enquadra o que entra nesse plano"""
    st = shots[k]; en = shots[k + 1] if k + 1 < len(shots) else seg["end"]
    rel0, rel1 = st - seg["start"], en - seg["start"]
    rnd = __import__("random").Random(int(st * 1000))
    if k == 0:
        return (640, 360, 1.0), (640 + rnd.uniform(-20, 20), 360, 1.07)
    if getattr(seg["fn"], "larga", False):     # cena com avião/personagem cruzando a tela: câmera aberta, só deriva
        dx = rnd.choice((-1, 1)) * rnd.uniform(15, 30); z = rnd.uniform(1.02, 1.08)
        return (640 - dx, 360, z), (640 + dx, 360 + rnd.uniform(-8, 8), z * rnd.choice((0.96, 1.04)))
    FOCUS.clear(); NOW[0] = en
    im = BGS[seg["bg"]](); d = ImageDraw.Draw(im, "RGBA")
    seg["fn"](im, d, rel1 - 0.02, seg["wd"])
    new = [f for f in FOCUS if f[0] >= 0 and rel0 - 0.25 <= f[0] <= rel1 - 0.3]
    objs = [f for f in FOCUS if f[0] < 0]
    vis = [f for f in FOCUS if f[0] < rel0 - 0.25]
    detail = (k % 2 == 1) and new          # planos alternados: detalhe no que entrou / geral com tudo
    group = new if detail else (new + objs + vis)
    if not group:
        z = rnd.uniform(1.06, 1.12); dx = rnd.choice((-1, 1)) * 35
        return (640 - dx, 360, z), (640 + dx, 360, z * 1.03)
    x0 = min(f[1] - f[3] / 2 for f in group); x1 = max(f[1] + f[3] / 2 for f in group)
    y0 = min(f[2] - f[4] / 2 for f in group); y1 = max(f[2] + f[4] / 2 for f in group)
    pad_x, pad_y = (300, 220) if detail else (160, 160)
    z = min(W / (x1 - x0 + pad_x), H / (y1 - y0 + pad_y))
    z = max(1.04, min(1.5 if detail else 1.22, z))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 12
    if not detail: cx = 640 + (cx - 640) * 0.6; cy = 360 + (cy - 360) * 0.6
    dx, dy = rnd.choice((-1, 1)) * rnd.uniform(18, 40), rnd.uniform(-10, 10)
    if rnd.random() < 0.5:   # metade aproxima, metade afasta
        return (cx + dx, cy + dy, z * 0.94), (cx, cy, z * 1.02)
    return (cx, cy, z * 1.03), (cx - dx, cy - dy, z * 0.95)

def cam_box(c, z):
    cx, cy, _ = c
    z = max(1.0, z)
    cw, ch = W / z, H / z
    cx = min(max(cx, cw / 2), W - cw / 2); cy = min(max(cy, ch / 2), H - ch / 2)
    return ((cx - cw / 2) * S, (cy - ch / 2) * S, (cx + cw / 2) * S, (cy + ch / 2) * S)

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------------- adesivo ----------------
_stk = {}
def sticker_layer(sb, n):
    if n in _stk: return _stk[n]
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay, "RGBA")
    r = sb.ITENS[n]["st"](ld)
    if isinstance(r, Image.Image):
        lay.paste(r, (W * S // 2 - r.width // 2, 300 * S - r.height // 2), r)
    bb = lay.getbbox(); lay = lay.crop((bb[0] - 40 * S, bb[1] - 40 * S, bb[2] + 40 * S, bb[3] + 40 * S))
    small = lay.resize((lay.width // 4, lay.height // 4), Image.LANCZOS)
    al = small.split()[3]
    outline = al.filter(ImageFilter.MaxFilter(7)).resize(lay.size, Image.BILINEAR)
    ring = al.filter(ImageFilter.MaxFilter(9)).resize(lay.size, Image.BILINEAR)
    shadow = ring.filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    out.paste((0, 0, 0, 55), (6 * S, 8 * S), shadow); out.paste((190, 190, 190, 255), (0, 0), ring)
    out.paste((255, 255, 255, 255), (0, 0), outline); out.alpha_composite(lay)
    # cabe em 760x330
    k = min(760 * S / out.width, 330 * S / out.height, 1.0)
    out = out.resize((int(out.width * k), int(out.height * k)), Image.LANCZOS)
    _stk[n] = out; return out

# ---------------- HUD / chip / cartão final ----------------
def hud(fr, n, title, sec, t):
    d = ImageDraw.Draw(fr, "RGBA")
    f1 = font("osw", 22); txt = f"{n:02d} / 12"
    wbox = 62 + f1.getlength(txt) + 10 + f1.getlength(title) + 18
    d.rounded_rectangle([46, 22, max(300, wbox), 78], 9, fill=(10, 16, 30, 170), outline=(255, 255, 255, 40), width=1)
    d.text((62, 42), txt, font=f1, fill=GOLD, anchor="lm")
    d.text((62 + f1.getlength(txt) + 10, 42), title, font=f1, fill=WHITE, anchor="lm")
    for i in range(12):
        cx = 66 + i * 18; r = 4 if i == n - 1 else 2.5
        d.ellipse([cx - r, 64 - r, cx + r, 64 + r], fill=GOLD if i < n else (120, 130, 150))
    if sec:
        a = ramp(t, 0.15, 0.4); f = font("mon", 15)
        text_spaced(d, (W - 60, 52), sec, f, (170, 185, 205, int(200 * a)), 1.5, "r")

_logo = {}
def logo(sz, full=False):
    k = (sz, full)
    if k not in _logo:
        p = os.path.join(ASSETS, "logo_completo.png" if full else "logo.png")
        im = Image.open(p).convert("RGBA").resize((sz, sz), Image.LANCZOS)
        if not full:
            m = Image.new("L", (sz, sz), 0); ImageDraw.Draw(m).ellipse([0, 0, sz - 1, sz - 1], fill=255); im.putalpha(m)
        _logo[k] = im
    return _logo[k]

def thumbs_up(d, x, y, s, col):
    d.rounded_rectangle([x, y + 9 * s, x + 6 * s, y + 22 * s], int(1.5 * s), fill=col)
    d.polygon([(x + 8 * s, y + 10 * s), (x + 13 * s, y + 2 * s), (x + 15 * s, y + 1 * s), (x + 16 * s, y + 4 * s), (x + 14 * s, y + 9 * s),
               (x + 21 * s, y + 9 * s), (x + 22 * s, y + 12 * s), (x + 19 * s, y + 22 * s), (x + 8 * s, y + 22 * s)], fill=col)

def chip(fr, t, t0, dur=None):
    p = ramp(t, t0, 0.35)
    if dur is not None: p = min(p, 1 - ramp(t, t0 + dur, 0.35))
    if p <= 0: return
    d = ImageDraw.Draw(fr, "RGBA"); Aa = int(255 * p)
    x, y = 70 - int((1 - p) * 40), 618
    d.rounded_rectangle([x, y, x + 300, y + 64], 32, fill=(255, 255, 255, int(245 * p)))
    if p > 0.5: lg = logo(50); fr.paste(lg, (x + 7, y + 7), lg)
    d.text((x + 68, y + 21), CANAL, font=font("mon8", 16), fill=(20, 20, 20, Aa), anchor="lm")
    clicked = t > t0 + 1.2; liked = t > t0 + 1.8
    d.rounded_rectangle([x + 68, y + 35, x + 196, y + 56], 10, fill=(120, 120, 120, Aa) if clicked else (220, 30, 30, Aa))
    d.text((x + 132, y + 45.5), "INSCRITO" if clicked else "INSCREVER-SE", font=font("mon8", 11), fill=(255, 255, 255, Aa), anchor="mm")
    lx = x + 206
    d.rounded_rectangle([lx, y + 33, lx + 80, y + 58], 12, fill=(30, 110, 230, Aa) if liked else (235, 235, 235, Aa))
    thumbs_up(d, lx + 10, y + 34, 1.0, (255, 255, 255, Aa) if liked else (40, 40, 40, Aa))
    d.text((lx + 56, y + 45.5), "LIKE", font=font("mon8", 11), fill=(255, 255, 255, Aa) if liked else (40, 40, 40, Aa), anchor="mm")

def end_card(t):
    fr = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(fr, "RGBA")
    p = ramp(t, 0, 0.5)
    lg = logo(380, True); fr.paste(lg, (130, 170 - int((1 - p) * 30)), lg)
    d.text((880, 230), "INSCREVA-SE", font=font("osw", 64), fill=(25, 25, 25, int(255 * p)), anchor="mm")
    d.text((880, 300), "um vídeo novo explicando o mundo militar", font=font("mon", 18), fill=(90, 90, 90, int(255 * p)), anchor="mm")
    d.rounded_rectangle([740, 360, 1020, 420], 30, fill=(220, 30, 30, int(255 * ramp(t, 0.4))))
    d.text((880, 390), "INSCREVER-SE", font=font("mon8", 20), fill=(255, 255, 255, int(255 * ramp(t, 0.4))), anchor="mm")
    d.rounded_rectangle([790, 440, 970, 490], 25, fill=(30, 110, 230, int(255 * ramp(t, 0.8))))
    thumbs_up(d, 815, 452, 1.1, (255, 255, 255, int(255 * ramp(t, 0.8))))
    d.text((905, 465), "LIKE", font=font("mon8", 18), fill=(255, 255, 255, int(255 * ramp(t, 0.8))), anchor="mm")
    return fr

# ---------------- render de um quadro ----------------
G = {}
def frame_at(T):
    sb, segs, al, log, ITENS = G["sb"], G["segs"], G["al"], G["log"], G["sb"].ITENS
    if T >= G["narr_end"]:
        return end_card(T - G["narr_end"])
    seg = segs[0]
    for s_ in segs:
        if s_["start"] <= T: seg = s_
        else: break
    t = max(0.0, T - seg["start"]); it = ITENS[seg["item"]]
    NOW[0] = T; FOCUS.clear()
    cam = None
    if seg["kind"] in ("sticker",):
        im = bg_white(); spr = sticker_layer(sb, seg["item"])
        p = ramp(t, 0, 0.45); sc = 0.75 + 0.25 * p
        sp = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.LANCZOS)
        im.paste(sp, (W * S // 2 - sp.width // 2, 300 * S - sp.height // 2), sp)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((W / 2 * S, 560 * S), it["nome"], font=font("comic", 74 * S), fill=(25, 25, 25, int(255 * ramp(t, 0.15, 0.3))), anchor="mm")
        kind = "white"
    elif seg["kind"] == "outro":
        im = bg_navy(); ambient(im, "navy", T); d = ImageDraw.Draw(im, "RGBA")
        bigtext(d, t, 0.2, 640, 300, "POR HOJE É SÓ", 64, GOLD)
        label(d, 640, 410, "DEIXA O LIKE E SE INSCREVE", ramp(t, 1.0), 22, WHITE)
        kind = "outro"
    else:
        if "wd" not in seg: seg["wd"] = SceneWords(al, seg, log)
        if "shots" not in seg:
            seg["shots"] = make_shots(seg, al); seg["cams"] = [plan_camera(seg, k, seg["shots"], sb) for k in range(len(seg["shots"]))]
            NOW[0] = T; FOCUS.clear()
        k = max(i for i, c in enumerate(seg["shots"]) if c <= T + 1e-6)
        st = seg["shots"][k]; en = seg["shots"][k + 1] if k + 1 < len(seg["shots"]) else seg["end"]
        u = smooth((T - st) / max(0.5, en - st)); (a0, a1) = seg["cams"][k]
        cam = (a0[0] + (a1[0] - a0[0]) * u, a0[1] + (a1[1] - a0[1]) * u, a0[2] + (a1[2] - a0[2]) * u)
        seg["_cut"] = (k > 0 and T - st < 1 / FPS + 1e-6)
        im = BGS[seg["bg"]](); ambient(im, seg["bg"], T); d = ImageDraw.Draw(im, "RGBA")
        seg["fn"](im, d, t, seg["wd"])
        kind = seg["bg"]
    dur = max(0.5, seg["end"] - seg["start"])
    if cam is None:
        z = 1.0 + 0.10 * smooth(t / dur); cam = (640, 360, z)
    fr = im.resize((W, H), Image.LANCZOS, box=cam_box(cam, cam[2]))
    if kind not in ("white", "outro"): hud(fr, seg["item"] + 1, it["titulo"], seg.get("sec", ""), t)
    for c0, cd in G["chips"]: chip(fr, T, c0, cd)
    if t < 0.08 and seg["start"] > 0: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), 0.12 * (1 - t / 0.08))
    return fr

def init_worker(args):
    sb = importlib.import_module(args["sb"])
    words = json.load(open(args["words"]))
    al = Align(words); segs, _ = build_timeline(sb, al, args["total"])
    G.update(sb=sb, al=al, segs=segs, log=[], narr_end=args["narr_end"], chips=args["chips"])

def render_chunk(job):
    f0, f1, path = job
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        ff.stdin.write(frame_at(fi / FPS).convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    return path, G["log"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sb"); ap.add_argument("wav"); ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--preview"); ap.add_argument("--check", action="store_true"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--trecho", type=float, nargs=2, metavar=("INICIO", "FIM"))
    a = ap.parse_args()
    narr = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.wav]))
    total = narr + 4.0
    sb = importlib.import_module(a.sb); al = Align(json.load(open(a.words)))
    segs, _ = build_timeline(sb, al, narr)
    # chips de inscrição: começo do item 2 e do item 7 (6 s), e o encerramento até o fim
    chips = [(segs[[s["item"] for s in segs].index(1)]["start"] + 3, 6.0), (segs[[s["item"] for s in segs].index(6)]["start"] + 3, 6.0),
             (segs[-1]["start"] + 0.5, None)]
    args = dict(sb=a.sb, words=a.words, total=narr, narr_end=narr + 0.3, chips=chips)
    init_worker(args)
    # checagem: todos os gatilhos de todas as cenas
    for s in segs:
        if s["kind"] == "cena":
            wd = SceneWords(al, s, G["log"])
            src = s["fn"].__code__
            import inspect, ast
            for node in ast.walk(ast.parse(inspect.getsource(s["fn"]))):
                if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Wd" and node.args and isinstance(node.args[0], ast.Constant):
                    wd(node.args[0].value)
    for s in segs: print(f"{s['start']:7.2f}  {s['item']+1:02d} {s['kind']:7s} {s.get('sec','')}")
    print("\n".join(G["log"]) or "todos os gatilhos encontrados")
    print("\nCapítulos para a descrição:")
    for s in segs:
        if s["kind"] == "sticker":
            st = max(0, int(s["start"])); print(f"{st // 60}:{st % 60:02d} {sb.ITENS[s['item']]['nome']}")
    if a.check: return
    if a.trecho:
        t0, t1 = a.trecho
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-ss", str(t0), "-t", str(t1 - t0), "-i", a.wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", a.out], stdin=subprocess.PIPE)
        for fi in range(int(t0 * FPS), int(t1 * FPS)): ff.stdin.write(frame_at(fi / FPS).convert("RGB").tobytes())
        ff.stdin.close(); ff.wait(); print("trecho ok", a.out); return
    if a.preview:
        times = []
        for s in segs:
            if s["kind"] == "cena": times.append(s["start"] + float(os.environ.get("PREVIEW_FRAC", "0.85")) * (s["end"] - s["start"]))   # PREVIEW_FRAC=0.05 confere o começo das cenas
        pg = int(os.environ.get("PREVIEW_PAG", "0"))   # PREVIEW_PAG=1 mostra as cenas 60 em diante
        times = ([segs[0]["start"] + 0.6] + times)[pg * 60:(pg + 1) * 60]
        tiles = [frame_at(T) for T in times]
        cols = 6; rows = math.ceil(len(tiles) / cols)
        sheet = Image.new("RGB", (cols * 426, rows * 240))
        for k, tl in enumerate(tiles): sheet.paste(tl.resize((426, 240)), ((k % cols) * 426, (k // cols) * 240))
        sheet.save(a.preview); print("preview", a.preview); return
    nfr = int(total * FPS); n = a.jobs; step = math.ceil(nfr / n)
    tmp = a.out + "_parts"; os.makedirs(tmp, exist_ok=True)
    jobs = [(i * step, min(nfr, (i + 1) * step), f"{tmp}/p{i:02d}.mp4") for i in range(n)]
    with Pool(n, initializer=init_worker, initargs=(args,)) as pool:
        for path, lg in pool.imap(render_chunk, jobs): print("ok", path, flush=True)
    with open(f"{tmp}/list.txt", "w") as f:
        for _, _, p in jobs: f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy", f"{tmp}/video.mp4"], check=True)
    # áudio: narração + trilha discreta + whoosh nos cortes
    sr = 44100
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", a.wav, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"])
    v = np.frombuffer(raw, np.float32); N = int(total * sr) + sr; mix = np.zeros(N, np.float32); mix[:len(v)] += v
    tt = np.arange(N) / sr
    pad = 0.5 * np.sin(2 * np.pi * 55 * tt) + 0.3 * np.sin(2 * np.pi * 82.4 * tt) + 0.2 * np.sin(2 * np.pi * 110 * tt + np.sin(tt * 0.3))
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * (96 / 60) * tt) ** 8
    fade = np.minimum(1, tt / 2.0) * np.clip((total - tt) / 3.0, 0, 1)
    mix += pad * (0.6 + 0.4 * pulse) * fade * 0.035
    rng = np.random.default_rng(1)
    for s in segs[1:]:
        i0 = int((s["start"] - 0.12) * sr); L = int(0.3 * sr)
        if i0 < 0 or i0 + L > N: continue
        nz = np.convolve(rng.standard_normal(L).astype(np.float32), np.ones(30) / 30, mode="same")
        mix[i0:i0 + L] += nz * np.sin(np.linspace(0, np.pi, L)) ** 2 * (0.22 if s["kind"] == "sticker" else 0.12)
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", f"{tmp}/audio.wav"], input=mix.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
    print("ok", a.out)

if __name__ == "__main__":
    main()
