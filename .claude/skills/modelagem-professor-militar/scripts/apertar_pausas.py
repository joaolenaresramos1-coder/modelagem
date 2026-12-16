"""Encurta as pausas longas da narração, como o corte de edição de canal de YouTube: o fluxo fica contínuo.
Uso: python3 apertar_pausas.py entrada.wav saida.wav [pausa_max=0.4] [pausa_nova=0.3] [respiro=0.7]
Pausas maiores que 0,9 s (troca de item) viram 'respiro' segundos, para o cabeçalho novo ter tempo de entrar.
Toda pausa (trecho abaixo de -38 dB do pico) maior que pausa_max vira pausa_nova, com cross-fade de 15 ms.
A referência tem ~6 % de silêncio; a voz do TTS sai com 25-30 %. Transcreva (tr_words.py) DEPOIS de apertar."""
import sys, subprocess, numpy as np
ent, sai = sys.argv[1], sys.argv[2]
pmax = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4; pnova = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
respiro = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7
sr = 24000
y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", ent, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]), np.float32)
hop = 240; n = len(y) // hop
db = 20 * np.log10(np.sqrt(np.mean(y[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12))
sil = db < db.max() - 38
cortes = []; i = 0
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        L = (j - i) * hop / sr
        if L > pmax and i > 0 and j < n:
            alvo = respiro if L > 0.9 else pnova
            if L > alvo:
                meio = int(alvo * sr / 2); cortes.append((i * hop + meio, j * hop - meio))
        i = j
    else: i += 1
xf = int(0.015 * sr); rampa = np.linspace(0, 1, xf, dtype=np.float32)
out = y[:cortes[0][0]].copy() if cortes else y.copy()
for k, (a, b) in enumerate(cortes):
    fim = cortes[k + 1][0] if k + 1 < len(cortes) else len(y)
    seg = y[b:fim].copy()
    out[-xf:] = out[-xf:] * (1 - rampa) + seg[:xf] * rampa
    out = np.concatenate([out, seg[xf:]])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", sai], input=out.astype(np.float32).tobytes(), check=True)
print(f"{len(cortes)} pausas encurtadas: {len(y) / sr:.1f} s -> {len(out) / sr:.1f} s")
