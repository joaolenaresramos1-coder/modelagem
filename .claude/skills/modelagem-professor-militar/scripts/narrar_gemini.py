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
def ouvir(wav):
    from faster_whisper import WhisperModel
    if not _m: _m.append(WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "16000", wav + ".16.wav"], check=True)
    w = wave.open(wav + ".16.wav"); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return " ".join(x.text for x in _m[0].transcribe(a, language="pt")[0])

for i, b in enumerate(blocos):
    txt, wav = f"{pasta}/{i:02d}.txt", f"{pasta}/{i:02d}.wav"
    open(txt, "w", encoding="utf-8").write(b)
    for tent in range(8):
        r = subprocess.run(["python3", f"{AQUI}/tts_gemini.py", txt, wav, voz, modelo] + ([estilo] if estilo else []), capture_output=True, text=True)
        if r.returncode != 0: print(f"{i:02d} erro da API, esperando 30 s"); time.sleep(30); continue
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
