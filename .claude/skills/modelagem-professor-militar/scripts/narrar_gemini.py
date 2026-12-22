"""Gera a narração inteira com o TTS do Gemini (Google AI Studio), em partes, e confere cada parte.
Uso: python3 narrar_gemini.py roteiros/<tema>_narracao.txt <pasta_saida> [voz=Brio] [modelo=gemini-3.8-flash-tts] [estilo.txt]
- divide o roteiro nos blocos separados por linha em branco (um item por bloco) -> o TTS não repete nem pula trechos longos;
- respeita o limite do plano gratuito (tenta de novo após 30 s);
- transcreve cada parte com faster-whisper e compara com o texto (ratio < 0.85 = gera de novo);
- junta com pausas de 1,1 s, normaliza (-16 LUFS) e grava <pasta>/narr.wav e <pasta>/narr.mp3.
A chave da API vem do ambiente (o proxy injeta x-goog-api-key em generativelanguage.googleapis.com).
NÃO coloque instrução de estilo no texto: o modelo lê a instrução em voz alta."""
import sys, os, re, time, wave, subprocess, difflib, unicodedata
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
rot, pasta = sys.argv[1], sys.argv[2]
voz = sys.argv[3] if len(sys.argv) > 3 else "Brio"; modelo = sys.argv[4] if len(sys.argv) > 4 else "gemini-3.8-flash-tts"
estilo = sys.argv[5] if len(sys.argv) > 5 else ""
os.makedirs(pasta, exist_ok=True)
blocos = [b.strip() for b in re.split(r"\n\s*\n", open(rot, encoding="utf-8").read()) if b.strip()]

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", s).split()

_m = []
def _palavras(wav):
    from faster_whisper import WhisperModel
    if not _m: _m.append(WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "16000", wav + ".16.wav"], check=True)
    w = wave.open(wav + ".16.wav"); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    segs = _m[0].transcribe(a, language="pt", word_timestamps=True)[0]
    return [(x.start, x.word) for sg in segs for x in sg.words]

def ouvir(wav):
    return " ".join(w for _, w in _palavras(wav))

def recorta_instrucao(wav, bloco):
    """O TTS às vezes LÊ as notas de estilo antes do texto (dez/2026). Acha onde o texto do bloco começa e corta antes."""
    pw = _palavras(wav); alvo = norm(bloco)[:5]
    toks = [(t, norm(w)) for t, w in pw]; flat = [(t, x) for t, ws in toks for x in ws]
    melhor, t_ini = 0.0, None
    for i in range(len(flat)):
        janela = [x for _, x in flat[i:i + 5]]
        r = difflib.SequenceMatcher(None, alvo, janela).ratio()
        if r > melhor + 1e-6: melhor, t_ini = r, flat[i][0]
        if r >= 0.99: break
    if t_ini is None or t_ini < 0.6 or melhor < 0.6: return 0.0
    w = wave.open(wav); sr = w.getframerate(); a = w.readframes(w.getnframes()); w.close()
    corte = int(max(0.0, t_ini - 0.12) * sr) * 2
    w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a[corte:]); w.close()
    return t_ini

def corta_repeticao(wav, bloco):
    """Às vezes o TTS lê o bloco DUAS vezes seguidas (dez/2026). Acha o recomeço do texto depois do fim e corta ali."""
    pw = _palavras(wav); alvo = norm(bloco)[:5]; n = len(norm(bloco))
    flat = [(t, x) for t, w in pw for x in norm(w)]
    for i in range(max(5, int(n * 0.6)), len(flat) - 3):
        if difflib.SequenceMatcher(None, alvo, [x for _, x in flat[i:i + 5]]).ratio() >= 0.8:
            w = wave.open(wav); sr = w.getframerate(); a = w.readframes(w.getnframes()); w.close()
            # corta no meio do MAIOR silêncio entre a última palavra da 1ª leitura e a 1ª da 2ª (o carimbo do whisper erra uns décimos)
            x = np.abs(np.frombuffer(a, dtype=np.int16).astype(np.float32))
            j0 = int((flat[i - 1][0] + 0.15) * sr); j1 = min(len(x), int((flat[i][0] + 0.6) * sr))
            k = int(0.02 * sr); en = np.convolve(x[j0:j1], np.ones(k) / k, "same"); quieto = en < 0.03 * max(1.0, x.max())
            best, run, ini, bi = 0, 0, 0, None
            for j, q in enumerate(quieto):
                if q:
                    if run == 0: ini = j
                    run += 1
                    if run > best: best, bi = run, ini
                else: run = 0
            corte = j0 + (bi + best // 2 if bi is not None else int(np.argmin(en)))
            w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a[:corte * 2]); w.close()
            return len(x) / sr - corte / sr
    return 0.0

for i, b in enumerate(blocos):
    txt, wav = f"{pasta}/{i:02d}.txt", f"{pasta}/{i:02d}.wav"
    open(txt, "w", encoding="utf-8").write(b)
    for tent in range(8):
        r = subprocess.run(["python3", f"{AQUI}/tts_gemini.py", txt, wav, voz, modelo] + ([estilo] if estilo else []), capture_output=True, text=True)
        if r.returncode != 0: print(f"{i:02d} erro da API, esperando 30 s"); time.sleep(30); continue
        cortou = recorta_instrucao(wav, b)
        if cortou: print(f"{i:02d} cortei {cortou:.1f} s de instrução lida em voz alta", flush=True)
        rep = corta_repeticao(wav, b)
        if rep: print(f"{i:02d} cortei {rep:.1f} s de texto repetido", flush=True)
        ratio = difflib.SequenceMatcher(None, norm(b), norm(ouvir(wav))).ratio()
        print(f"{i:02d} {r.stdout.strip()} conferência={ratio:.2f}", flush=True)
        if ratio >= 0.85: break
    else: sys.exit(f"bloco {i} não passou na conferência")

sr = 24000; out = []
for i in range(len(blocos)):
    w = wave.open(f"{pasta}/{i:02d}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    idx = np.where(np.abs(a) > 300)[0]
    if len(idx): a = a[max(0, idx[0] - int(0.05 * sr)): idx[-1] + int(0.15 * sr)]
    out += [np.zeros(int((0.3 if i == 0 else 1.1) * sr), np.int16), a]
out.append(np.zeros(sr, np.int16))
w = wave.open(f"{pasta}/narr_bruta.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(out).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{pasta}/narr_bruta.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "24000", "-ac", "1", f"{pasta}/narr.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{pasta}/narr.wav", "-b:a", "192k", f"{pasta}/narr.mp3"], check=True)
print("pronto:", f"{pasta}/narr.wav")
