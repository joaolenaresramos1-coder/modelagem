"""Demo do motor de ação (anim.py): cada verbo da narração vira uma ação na tela.
Uso: python3 demo_acao.py saida.mp4"""
import sys, subprocess
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from anim import Ator, projetil_voando
from PIL import Image, ImageDraw
out = sys.argv[1]; FPS = 24; DUR = 11.0
def cena(t):
    im = bg_dusk(); ambient(im, "dusk", t); NOW[0] = t; d = ImageDraw.Draw(im, "RGBA")
    a = Ator(-80, 600, 1.15)                               # "o soldado se aproxima... mira... atira"
    a.acao(0.2, "walk", ate=430).acao(2.6, "aim").acao(3.3, "fire", tiros=4, cad=0.18)
    b = Ator(1380, 640, 1.0, farda=(110, 100, 70))         # "outro corre... e se joga no chão"
    b.acao(1.5, "run", ate=820).acao(3.0, "prone").acao(4.6, "fire", tiros=3, cad=0.25)
    c = Ator(150, 610, 1.05)                               # "o terceiro arremessa a granada"
    c.acao(6.0, "throw", ate=1220, dur=1.0)
    c.acao(9.0, "crouch")
    for at in (b, a, c): at.desenhar(d, t)
    projetil_voando(d, t, 3.3, 620, 520, 1300)
    label(d, 640, 120, "O SOLDADO SE APROXIMA", ramp(t, 0.2) * (1 - ramp(t, 1.25, 0.25)), 22, GOLD)
    label(d, 640, 120, "OUTRO CORRE E SE JOGA NO CHÃO", ramp(t, 1.5) * (1 - ramp(t, 2.95, 0.25)), 22, GOLD)
    label(d, 640, 120, "MIRA E ATIRA", ramp(t, 3.2) * (1 - ramp(t, 5.75, 0.25)), 22, GOLD)
    label(d, 640, 120, "ARREMESSA A GRANADA", ramp(t, 6.0) * (1 - ramp(t, 8.75, 0.25)), 22, GOLD)
    label(d, 640, 120, "E SE ABRIGA", ramp(t, 9.0), 22, GOLD)
    return im.resize((W, H), Image.LANCZOS)
ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","19","-pix_fmt","yuv420p",out], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): ff.stdin.write(cena(i / FPS).convert("RGB").tobytes())
ff.stdin.close(); ff.wait(); print("ok")
