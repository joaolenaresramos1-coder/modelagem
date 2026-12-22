"""TTS do Gemini (Google AI Studio). Uso: python3 tts_gemini.py texto.txt saida.wav [voz] [modelo] [estilo.txt|texto]
O estilo vai num bloco "DIRECTOR'S NOTES" separado do "TRANSCRIPT" (o modelo só fala o transcript).
O mesmo texto de estilo pode ser colado na aba Style do AI Studio."""
import sys, json, base64, wave, urllib.request
txt = open(sys.argv[1], encoding="utf-8").read().strip()
out = sys.argv[2]; voz = sys.argv[3] if len(sys.argv) > 3 else "Brio"
modelo = sys.argv[4] if len(sys.argv) > 4 else "gemini-3.8-flash-tts"
estilo = sys.argv[5] if len(sys.argv) > 5 else ""
if estilo and __import__("os").path.isfile(estilo): estilo = open(estilo, encoding="utf-8").read().strip()
MODO = __import__("os").environ.get("TTS_ESTILO", "notas")   # notas | curto | perfil (o narrar_gemini corta a instrução se ela for lida)
if estilo and MODO == "perfil":
    # modelo completo do guia de TTS do Gemini: perfil + cena + notas + transcrição
    conteudo = (f"# AUDIO PROFILE: Narrador brasileiro\n## THE SCENE: estúdio de um canal do YouTube\n"
                f"### DIRECTOR'S NOTES\n{estilo}\n\n#### TRANSCRIPT\n{txt}")
elif estilo and MODO == "curto":
    # uma linha de estilo antes do texto (o guia usa "Say cheerfully: ...")
    conteudo = f"Diga em português do Brasil, com energia, ritmo rápido e tom de quem conta um segredo para um amigo:\n{txt}"
else:
    conteudo = (f"### DIRECTOR'S NOTES\n{estilo}\n\n#### TRANSCRIPT\n{txt}") if estilo else txt
body = {"contents": [{"role": "user", "parts": [{"text": conteudo}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "dummy"})
try: r = json.load(urllib.request.urlopen(req, timeout=600))
except urllib.error.HTTPError as e: print("ERRO", e.code, e.read().decode()[:1500]); sys.exit(1)
part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"]); rate = 24000
if pcm[:4] == b"RIFF":      # a API já devolveu um WAV completo
    import io
    wi = wave.open(io.BytesIO(pcm)); rate = wi.getframerate(); pcm = wi.readframes(wi.getnframes())
if "rate=" in part.get("mimeType", ""): rate = int(part["mimeType"].split("rate=")[1].split(";")[0])
w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm); w.close()
print("ok", out, round(len(pcm) / 2 / rate, 2), "s", part.get("mimeType"))
