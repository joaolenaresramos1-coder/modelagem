"""Elementos COM AÇÃO para o modelo quadro branco (versão dinâmica).
Cada função devolve um Dyn: fn(tl, marcos) -> (Sprite, dx, dy), desenhado de novo a cada quadro.
  tl     = segundos desde que o elemento entrou
  marcos = tempos (relativos à entrada) de frases extras do storyboard, ex.: o "voltaram" que apaga 35 dos 55 homens
  fim    = depois desse tempo o elemento congela (vira estático, entra no cache). None = nunca congela (fogo, bandeira, vento).
  sons   = [(dt | "m0", nome, ganho)] efeitos sonoros (ver sons.py)
Regra física: quem anda, anda sobre uma linha de chão; paraquedista fica PENDURADO embaixo do velame; jipe roda no chão.
"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
import quadro as Q
from quadro import Pen, Sprite, TINTA, VERM, VERM2, PAPEL, ROT
from kit import NOW

def ease(p): p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3
def ease_io(p): p = min(1.0, max(0.0, p)); return p * p * (3 - 2 * p)

class Dyn:
    def __init__(s, fn, fim=None, kind="obj", sons=(), ref_t=None, pos_marco=1.2):
        """pos_marco = quanto tempo a ação dura depois do último marco (o --check exige que termine antes da página trocar)"""
        s.fn, s.fim, s.kind, s.sons, s.pos_marco = fn, fim, kind, list(sons), pos_marco
        rt = ref_t if ref_t is not None else (fim if fim is not None else 4.0)
        sp, _, _ = fn(rt, [rt - 1.0, rt - 0.5, rt])
        s.ref = sp; s.ref.kind = kind
    def __call__(s, tl, m): return s.fn(tl, m)

def _m(m, i, padrao):
    return m[i] if m and len(m) > i else padrao

# ------------------------------------------------------------------ gente
def marcha(n=4, chapeu="boina", cor=(212, 186, 132), dist=560, dur=2.3, s=0.62, gap=64, rot=None, expr="serio"):
    """n soldados entram andando da esquerda e param. Andam sobre uma linha de chão (âncora = pés do grupo, no fim)."""
    def fn(tl, m):
        u = min(1.0, tl / dur); x0 = -dist * (1 - (u if u < 0.8 else 0.8 + 0.2 * ease((u - 0.8) / 0.2)))
        andando = u < 1.0
        p = Pen(dist + n * gap + 500, 600, dist + 250, 520)
        p.line([(-dist - 220, 2), ((n - 1) * gap / 2 + 90, 2)], 2, (120, 120, 120), cap=False)
        for i in range(n):
            xi = x0 + (i - (n - 1) / 2) * gap
            fase = tl * 10 + i * 1.3 if andando else None
            Q._corpo(p, xi, s, chapeu, cor, expr, "anda" if andando else "pe", fase=fase)
        if rot: p.text(0, 34, rot, "alegi", 22, ROT)
        return p.sprite("grupo"), 0, 0
    return Dyn(fn, dur + 0.05, "grupo", [(0.0, "passos", 0.5)])

def paraquedas_desce(n=3, tempestade=True, s=0.42, gap=170, queda=420, dur=2.6, rot=None):
    """paraquedistas descendo, balançando (forte na tempestade). Âncora = pés do do meio no fim."""
    base = Q.paraquedista(s=s, expr="surpreso" if tempestade else "serio")
    def fn(tl, m):
        p = Pen(n * gap + 600, 1000, (n * gap + 600) / 2, 700)
        for i in range(n):
            atraso = i * 0.35; u = ease_io((tl - atraso) / dur)
            amp = 16 if tempestade else 6
            ang = amp * math.sin(tl * (2.6 if tempestade else 1.4) + i * 1.7)
            x = (i - (n - 1) / 2) * gap + (24 * math.sin(tl * 1.9 + i) if tempestade else 0)
            y = -queda * (1 - u) + (i % 2) * 40
            if tl < atraso: continue
            p.paste(base, x, y, ang)
        if rot: p.text(0, 60, rot, "alegi", 22, ROT)
        return p.sprite("icone"), 0, 0
    return Dyn(fn, None, "icone", [(0.0, "vento", 0.7)], ref_t=dur + 1.0)

def rajadas(w=900, h=260):
    """linhas de vento atravessando a área (loop)"""
    rnd = random.Random(4); L = [(rnd.uniform(0, 1), rnd.uniform(-h / 2, h / 2), rnd.uniform(80, 200), rnd.uniform(0.7, 1.4)) for _ in range(14)]
    def fn(tl, m):
        p = Pen(w + 400, h + 100)
        for f, y, comp, v in L:
            x = ((f + tl * 0.55 * v) % 1.0) * (w + 300) - w / 2 - 150
            yy = y + 8 * math.sin(tl * 3 + f * 9)
            p.line([(x, yy), (x + comp, yy - 6)], 2.2, (150, 160, 175))
            p.arc(x + comp + 8, yy - 14, 8, 8, 270, 450, 2.2, (150, 160, 175))
        return p.sprite("linha"), 0, 0
    return Dyn(fn, None, "linha", ref_t=1.0)

def grade_homens(n=55, vivos=20, cols=11, r=11, cor=(212, 186, 132), rot=None):
    """n cabecinhas de boina; no marco 0 as que não voltaram ficam cinza com X, uma a uma"""
    rnd = random.Random(7); ordem = list(range(n)); rnd.shuffle(ordem); mortos = set(ordem[:n - vivos])
    seq = {k: i for i, k in enumerate(ordem[:n - vivos])}
    def fn(tl, m):
        t_m = _m(m, 0, 9e9); p = Pen(cols * r * 3 + 120, (n // cols + 1) * r * 3 + 160)
        rows = math.ceil(n / cols); W = (cols - 1) * r * 2.8; H = (rows - 1) * r * 3.0
        for k in range(n):
            if tl < k * 0.012: continue
            x = -W / 2 + (k % cols) * r * 2.8; y = -H / 2 + (k // cols) * r * 3.0
            morto = k in mortos and tl > t_m + seq[k] * (1.1 / max(1, n - vivos))
            if morto:
                p.circ(x, y, r, (215, 215, 215), (160, 160, 160), 1.6)
                p.line([(x - 6, y - 6), (x + 6, y + 6)], 2.2, VERM2); p.line([(x - 6, y + 6), (x + 6, y - 6)], 2.2, VERM2)
            else:
                p.circ(x, y, r, (255, 255, 255), TINTA, 1.8)
                p.chord(x + 1, y - r * 0.35, r * 1.15, r * 0.6, 180, 360, cor)
                p.dot(x - 3.5, y + 1, 1.4); p.dot(x + 3.5, y + 1, 1.4)
        if rot: p.rotulo(rot, 10)
        return p.sprite("icone"), 0, 0
    return Dyn(fn, None, "icone", [(0.0, "tique", 0.3), ("m0", "riscos", 0.6)], ref_t=3.0, pos_marco=1.2)

# ------------------------------------------------------------------ números e textos
def contador(a, b, dur=0.9, unidade=None, sub=None, sz=78, fmt="{:.0f}", prefixo=""):
    def fn(tl, m):
        v = a + (b - a) * ease(tl / dur)
        return Q.numero(prefixo + fmt.format(v), unidade, sub, sz), 0, 0
    return Dyn(fn, dur + 0.02, "numero", [(0.0, "contagem", 0.5)])

def digita(txt, sz=34, fn_="alegi", c=TINTA, cps=26):
    def fn(tl, m):
        k = int(tl * cps) + 1
        return Q.texto(txt[:k] if k < len(txt) else txt, sz, c, fn_), 0, 0
    d = Dyn(fn, len(txt) / cps + 0.05, "texto", [(0.0, "digita", 0.35)])
    d.ref = Q.texto(txt, sz, c, fn_); return d

def carimbo(txt, cor=(200, 40, 40), sz=46, ang=-8):
    """carimbo vermelho (entra batendo: anim "carimbo" no render)"""
    p = Pen(900, 300); w = p.tw(txt, "alegb", sz) + 40; h = sz * 1.35
    p.rect(-w / 2, -h / 2, w / 2, h / 2, None, cor, 4, 8); p.rect(-w / 2 + 6, -h / 2 + 6, w / 2 - 6, h / 2 - 6, None, cor, 1.5, 6)
    p.text(0, 2, txt, "alegb", sz, cor)
    sp = p.sprite("carimbo", "carimbo", ang)
    return sp

def setas_pulam(xs=(-170, 170), comp=80):
    def fn(tl, m):
        p = Pen(800, 300); dy = 10 * abs(math.sin(tl * 4.5))
        for x in xs: p.paste(Q.seta(0, comp), x, -40 + dy)
        return p.sprite("linha"), 0, 0
    return Dyn(fn, None, "linha", ref_t=0.3)

# ------------------------------------------------------------------ veículos e fogo
def jipe_chega(dist=650, dur=1.5, s=1.0, rot=None, largura=230):
    from storyboard_cada_helicoptero import jipe
    def desenha(anda, t):
        NOW[0] = t
        return Q.objeto(lambda d: jipe(d, 640, 400, s, anda=anda), largura, None, "surge")
    final = desenha(0.0, 0.0)
    rnd = random.Random(2)
    def fn(tl, m):
        u = min(1.0, tl / dur); x = -dist * (1 - ease(u)); movendo = u < 1
        sp = desenha(1.0 if movendo else 0.0, tl) if movendo else final
        bounce = -3 * abs(math.sin(tl * 22)) if movendo else 2.5 * math.sin(min(1, (tl - dur) / 0.35) * math.pi) * (tl < dur + 0.35)
        p = Pen(dist + sp.w + 500, 400, dist + 250, 260)
        p.line([(-dist - sp.w / 2 - 60, final.h - final.ay - 2), (final.w / 2 + 60, final.h - final.ay - 2)], 2, (120, 120, 120), cap=False)
        if movendo or tl < dur + 0.8:   # poeira atrás
            for i in range(7):
                k = (tl * 3 + i / 7) % 1.0; a = int(150 * (1 - k) * (1 if movendo else max(0, 1 - (tl - dur) / 0.8)))
                p.circ(x - sp.w / 2 - 10 - k * 120, sp.h / 2 - 12 - k * 40 + rnd.uniform(-2, 2), 10 + k * 26, (200, 186, 150, a), None)
        p.paste(sp, x, bounce)
        if rot and not movendo: p.text(0, sp.h / 2 + 26, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    return Dyn(fn, dur + 0.85, "objeto", [(0.0, "motor", 0.8)])

def _fogo(p, x, y, t, k=1.0, seed=0):
    rnd = random.Random(seed)
    for i in range(10):
        ph = rnd.uniform(0, 6.28); r = (14 + 10 * math.sin(t * 9 + ph)) * k
        p.circ(x + rnd.uniform(-34, 34) * k, y - rnd.uniform(0, 34) * k - 6 * math.sin(t * 7 + ph), max(3, r), (240, 110 + int(80 * (0.5 + 0.5 * math.sin(t * 11 + ph))), 30, 230), None)
    for i in range(6):
        f = ((t * 0.5 + i / 6) % 1.0); a = int(170 * (1 - f))
        p.circ(x + 20 * math.sin(f * 5 + i) * k, y - 50 * k - f * 150 * k, (16 + f * 34) * k, (80, 80, 84, a), None)

def avioes_explodem(n=3, gap=230, s=0.85, rot=None, intervalo=0.4):
    """fileira de aviões parados num aeródromo (linha de chão); no marco 0 explodem um a um, depois ficam queimando"""
    av = Q.aviao(False, None, s)
    def fn(tl, m):
        t_m = _m(m, 0, 9e9); p = Pen(n * gap + 600, 700, (n * gap + 600) / 2, 450)
        p.line([(-(n - 1) * gap / 2 - 180, av.h - av.ay + 2), ((n - 1) * gap / 2 + 180, av.h - av.ay + 2)], 2, (120, 120, 120), cap=False)
        for i in range(n):
            x = (i - (n - 1) / 2) * gap; te = t_m + i * intervalo
            p.paste(av, x, 0)
            if tl >= te:
                d = tl - te
                if d < 0.35:
                    r = 40 + 260 * d; a = int(255 * (1 - d / 0.35))
                    p.circ(x, -10, r * 0.6, (255, 240, 170, a), None); p.circ(x, -10, r * 0.35, (255, 255, 230, a), None)
                _fogo(p, x, 10, tl, min(1.0, 0.4 + d * 2), i)
        if rot: p.text(0, av.h - av.ay + 34, rot, "alegi", 22, ROT)
        return p.sprite("objeto"), 0, 0
    sons = [("m0", "boom", 0.9), ("m0+0.4", "boom", 0.75), ("m0+0.8", "boom", 0.7)][:n]
    return Dyn(fn, None, "objeto", sons, ref_t=0.5, pos_marco=intervalo * (n - 1) + 0.6)

def fantasma(sp_fn, alpha=0.4):
    """algo que 'não existe': entra transparente e tracejado; no marco 0 some num puf"""
    sp = sp_fn()
    def fn(tl, m):
        t_m = _m(m, 0, 9e9); a = alpha if tl < t_m else alpha * max(0.12 / alpha, 1 - (tl - t_m) / 0.5)
        im = sp.img.copy(); al = np.asarray(im.getchannel("A")).astype(np.float32) * a
        im.putalpha(Image.fromarray(al.astype(np.uint8)))
        out = Sprite(im, sp.ax, sp.ay, "grupo")
        if t_m <= tl < t_m + 0.7:
            p = Pen(sp.w + 300, sp.h + 300, sp.ax + 150, sp.ay + 150); p.paste(out, 0, 0)
            k = (tl - t_m) / 0.7
            for i in range(8):
                ang = i * math.pi / 4; rr = 30 + k * 110
                p.circ(math.cos(ang) * rr, -sp.ay / 2 + math.sin(ang) * rr * 0.6, 18 + 20 * k, (170, 170, 170, int(160 * (1 - k))), None)
            out = p.sprite("grupo")
        return out, 0, 0
    return Dyn(fn, None, "grupo", [("m0", "puf", 0.6)], ref_t=0.1, pos_marco=0.7)

# ------------------------------------------------------------------ foto real
_FOTOS = {}
def foto_real(path, w=420, h=280, rot=None, crop=None, zoom=(1.0, 1.12), dur=9.0, pan=(0.0, 0.0), sepia=False):
    """foto REAL (Commons, domínio público) em P&B, moldura fina, com zoom lento (Ken Burns) dentro da moldura.
    crop = (x0, y0, x1, y1) em fração da foto original; pan = deslocamento final (fração) do centro."""
    if path not in _FOTOS:
        im = Image.open(path).convert("L"); im = ImageOps.autocontrast(im, cutoff=1)
        _FOTOS[path] = im
    src = _FOTOS[path]
    if crop: src = src.crop(tuple(int(v * (src.width if i % 2 == 0 else src.height)) for i, v in enumerate(crop)))
    r = w / h
    if src.width / src.height > r: nw = int(src.height * r); base = src.crop(((src.width - nw) // 2, 0, (src.width - nw) // 2 + nw, src.height))
    else: nh = int(src.width / r); base = src.crop((0, (src.height - nh) // 2, src.width, (src.height - nh) // 2 + nh))
    rng = np.random.default_rng(3); grao = rng.normal(0, 6, (h, w)).astype(np.float32)
    def quadro(z, px, py):
        bw, bh = base.width / z, base.height / z
        cx = base.width / 2 + px * base.width; cy = base.height / 2 + py * base.height
        cx = min(max(cx, bw / 2), base.width - bw / 2); cy = min(max(cy, bh / 2), base.height - bh / 2)
        g = base.resize((w, h), Image.BICUBIC, box=(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2))
        a = np.asarray(g).astype(np.float32) + grao
        g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        rgb = Image.merge("RGB", (g, g.point(lambda v: v * 0.97), g.point(lambda v: v * 0.9))) if sepia else g.convert("RGB")
        fr = Image.new("RGBA", (w + 6, h + 6), (25, 25, 25, 255)); fr.paste(rgb, (3, 3))
        sp = Sprite(fr, fr.width / 2, fr.height / 2, "foto")
        return Q.com_rotulo(sp, rot) if rot else sp
    def fn(tl, m):
        u = ease_io(tl / dur)
        return quadro(zoom[0] + (zoom[1] - zoom[0]) * u, pan[0] * u, pan[1] * u), 0, 0
    d = Dyn(fn, None, "foto", [(0.0, "foto", 0.5)], ref_t=0.0)
    return d
