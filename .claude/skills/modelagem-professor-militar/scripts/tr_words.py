import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
w = wave.open(src); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(a, language="pt", word_timestamps=True, vad_filter=False)
words = []
with open(out + ".txt", "w") as f:
    for s in segs:
        f.write(f"[{int(s.start//60):02d}:{s.start%60:05.2f}] {s.text.strip()}\n"); f.flush()
        for x in s.words: words.append((x.start, x.end, x.word.strip()))
json.dump(words, open(out + ".words.json", "w"), ensure_ascii=False)
print("done", len(words))
