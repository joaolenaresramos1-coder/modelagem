import sys, subprocess, json, os
sys.path.insert(0, os.path.dirname(__file__))
from roteiro import CENAS
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for i,(nome,txt) in enumerate(CENAS):
    open(f"{out}/{i:02d}.txt","w").write(txt)
    subprocess.run(["python3", os.path.dirname(__file__)+"/tts.py", f"{out}/{i:02d}.txt", f"{out}/{i:02d}.mp3", "pt-BR-AntonioNeural", "+10%", "-3Hz"], check=True)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{out}/{i:02d}.mp3"]))
    print(i, nome, round(d,2))
