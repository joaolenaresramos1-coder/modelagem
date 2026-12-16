"""Efeitos sonoros e trilha de fundo gerados por código (sem arquivos de terceiros, sem direitos autorais).
efeito(nome) -> np.float32 mono 44,1 kHz ; trilha(dur, bpm) -> cama musical tensa e discreta (documentário).
mixar(narr, eventos, dur) -> narração + efeitos + trilha com ducking (a trilha abaixa quando a voz fala)."""
import numpy as np
SR = 44100
_rng = np.random.default_rng(11)

def _env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4)); return e.astype(np.float32)

def _ruido(n): return _rng.standard_normal(n).astype(np.float32)

def _passa_baixa(x, k):
    """média móvel simples (k amostras) — passa-baixa barato"""
    if k <= 1: return x
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)

def _seno(f, n, f1=None):
    t = np.arange(n) / SR
    if f1 is None: return np.sin(2 * np.pi * f * t).astype(np.float32)
    fr = f * (f1 / f) ** (t / t[-1]); return np.sin(2 * np.pi * np.cumsum(fr) / SR).astype(np.float32)

def efeito(nome):
    if nome == "whoosh":
        n = int(0.38 * SR); x = _ruido(n); t = np.linspace(0, 1, n)
        lo = _passa_baixa(x, 6); hi = x - _passa_baixa(x, 40)
        mix = lo * (1 - t) + hi * t * 0.6
        return (mix * np.sin(np.pi * t) ** 1.6 * 0.5).astype(np.float32)
    if nome == "pop":
        n = int(0.09 * SR); return (_seno(900, n, 420) * _env(n, 0.002, 0.03) * 0.45).astype(np.float32)
    if nome == "tum":
        n = int(0.22 * SR); return (_seno(150, n, 70) * _env(n, 0.002, 0.06) * 0.6 + _passa_baixa(_ruido(n), 8) * _env(n, 0.001, 0.02) * 0.2).astype(np.float32)
    if nome == "risco":
        n = int(0.28 * SR); x = _ruido(n) - _passa_baixa(_ruido(n), 30); t = np.linspace(0, 1, n)
        return (x * (0.6 + 0.4 * np.sin(t * 60)) * np.sin(np.pi * t) * 0.12).astype(np.float32)
    if nome == "carimbo":
        n = int(0.35 * SR); return (_seno(110, n, 50) * _env(n, 0.001, 0.08) * 0.9 + _passa_baixa(_ruido(n), 3) * _env(n, 0.0005, 0.015) * 0.5).astype(np.float32)
    if nome == "tique":
        n = int(0.03 * SR); return (_ruido(n) * _env(n, 0.0005, 0.004) * 0.3).astype(np.float32)
    if nome == "contagem":
        n = int(0.9 * SR); out = np.zeros(n, np.float32); k = efeito("tique")
        for i in range(14):
            p = int(n * (1 - (1 - i / 14) ** 0.5))
            if p + len(k) < n: out[p:p + len(k)] += k
        return out
    if nome == "digita":
        n = int(1.2 * SR); out = np.zeros(n, np.float32); k = efeito("tique") * 0.8
        for i in range(30):
            p = int(i * SR / 26 + _rng.uniform(0, 400))
            if p + len(k) < n: out[p:p + len(k)] += k
        return out
    if nome == "riscos":
        n = int(1.3 * SR); out = np.zeros(n, np.float32); k = efeito("tique") * 1.5
        for i in range(20):
            p = int(i * n / 22)
            if p + len(k) < n: out[p:p + len(k)] += k
        return out
    if nome == "boom":
        n = int(1.6 * SR); t = np.arange(n) / SR
        rumble = _passa_baixa(_ruido(n), 60) * 6 * np.exp(-t / 0.5)
        crack = _passa_baixa(_ruido(n), 3) * np.exp(-t / 0.05)
        sub = _seno(60, n, 30) * np.exp(-t / 0.35)
        return ((rumble + crack * 0.6 + sub) * 0.55).astype(np.float32)
    if nome == "motor":
        n = int(1.7 * SR); t = np.arange(n) / SR; f = 38 + 10 * np.minimum(1, t / 0.6)
        saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
        x = _passa_baixa(saw.astype(np.float32), 25) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
        return (x * np.minimum(1, t / 0.15) * np.clip((1.7 - t) / 0.5, 0, 1) * 0.35).astype(np.float32)
    if nome == "vento":
        n = int(3.0 * SR); t = np.arange(n) / SR
        x = _passa_baixa(_ruido(n), 18) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t) ** 2)
        return (x * np.minimum(1, t / 0.5) * np.clip((3.0 - t) / 0.8, 0, 1) * 0.5).astype(np.float32)
    if nome == "passos":
        n = int(2.3 * SR); out = np.zeros(n, np.float32); k = efeito("tum") * 0.35
        for i in range(9):
            p = int(i * 0.25 * SR)
            if p + len(k) < n: out[p:p + len(k)] += k
        return out
    if nome == "puf":
        n = int(0.5 * SR); t = np.linspace(0, 1, n)
        return (_passa_baixa(_ruido(n), 12) * np.exp(-t * 6) * 0.7).astype(np.float32)
    if nome == "foto":
        n = int(0.16 * SR); x = _ruido(n) * _env(n, 0.0005, 0.01); y = np.zeros(n, np.float32); m = int(0.07 * SR)
        y[m:] = (_ruido(n - m) * _env(n - m, 0.0005, 0.012)); return ((x + y) * 0.25).astype(np.float32)
    if nome == "clique":
        n = int(0.05 * SR); return (_seno(2400, n, 1800) * _env(n, 0.0005, 0.008) * 0.3).astype(np.float32)
    raise KeyError(nome)

def trilha(dur, bpm=96):
    """cama tensa: drone grave + pulso de bumbo abafado + chimbal leve + arpejo de cordas (Am F C G), bem baixinha"""
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    beat = 60 / bpm; acordes = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    compasso = 4 * beat
    root = np.array([acordes[int(x // (2 * compasso)) % 4][0] for x in t[::SR // 50]])
    root = np.repeat(root, SR // 50)[:n]
    if len(root) < n: root = np.concatenate([root, np.full(n - len(root), root[-1])])
    ph = np.cumsum(root / 4) / SR
    drone = (np.sin(2 * np.pi * ph) + 0.4 * np.sin(2 * np.pi * ph * 1.5)) * 0.18
    out += drone * (0.85 + 0.15 * np.sin(2 * np.pi * t / (4 * compasso)))
    # bumbo abafado nos tempos 1 e 3, chimbal nas colcheias, arpejo nas semicolcheias
    k = efeito("tum") * 0.55; h = efeito("tique") * 0.35
    i = 0
    while i * beat / 4 < dur:
        p = int(i * beat / 4 * SR)
        if i % 8 == 0: out[p:p + len(k)] += k[: max(0, n - p)]
        if i % 2 == 1: out[p:p + len(h)] += h[: max(0, n - p)] * (0.6 if i % 4 == 1 else 1.0)
        ac = acordes[int((i * beat / 4) // (2 * compasso)) % 4]; f = ac[[0, 1, 2, 1][i % 4]] * 2
        m = int(0.18 * SR); nota = _seno(f, m) * _env(m, 0.004, 0.07) * 0.10 + _seno(f * 2, m) * _env(m, 0.002, 0.04) * 0.03
        out[p:p + m] += nota[: max(0, n - p)]
        i += 1
    fade = np.minimum(1, t / 1.5) * np.clip((dur - t) / 2.0, 0, 1)
    return (out * fade).astype(np.float32)

def mixar(narr, eventos, dur, musica=0.22, bpm=96):
    """narr: np.float32 44,1k; eventos: [(t, nome, ganho)]; devolve mix normalizado"""
    n = int(dur * SR); mix = np.zeros(n, np.float32); mix[:min(n, len(narr))] += narr[:n]
    # envelope da voz -> ducking da trilha
    w = int(0.05 * SR); env = np.sqrt(np.convolve(np.pad(narr[:n] ** 2, (0, max(0, n - len(narr)))), np.ones(w) / w, mode="same"))
    voz = np.clip(env / (env.max() + 1e-9) * 6, 0, 1); voz = np.convolve(voz, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    tr = trilha(dur, bpm) * (1 - 0.6 * voz) * musica / 0.2
    mix += tr.astype(np.float32)
    cache = {}
    for t0, nome, g in eventos:
        if nome not in cache: cache[nome] = efeito(nome)
        e = cache[nome]; e = e / (np.abs(e).max() + 1e-9); p = int(t0 * SR)
        if p < 0 or p >= n: continue
        L = min(len(e), n - p); mix[p:p + L] += e[:L] * g * 0.32
    # limitador suave: só achata o que passa de 0,85 (a voz fica intacta)
    a = np.abs(mix); acima = a > 0.85
    mix[acima] = np.sign(mix[acima]) * (0.85 + 0.15 * np.tanh((a[acima] - 0.85) / 0.15))
    return mix
