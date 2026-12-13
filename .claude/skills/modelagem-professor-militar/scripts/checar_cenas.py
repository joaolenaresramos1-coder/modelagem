"""Verifica um storyboard ANTES de renderizar: roda cada cena em vários instantes e acusa
  * erros de código (exceções);
  * personagens com movimento estranho (anim.AVISOS): andar/correr devagar demais = "andando parado".
Uso: python3 checar_cenas.py storyboard_cada_xxx      (sai com código 1 se houver problema)"""
import sys, os, random, traceback, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kit, anim

def checar(nome_mod):
    sb = importlib.import_module(nome_mod)
    erros, avisos = 0, 0
    for it in sb.ITENS:
        for frase, bg, sec, fn in it["cenas"]:
            rnd = random.Random(fn.__name__); offs = {}
            def Wd(w):
                if w not in offs: offs[w] = rnd.uniform(0.3, 4.0)
                return offs[w]
            anim.AVISOS.clear()
            for t in (0, 0.5, 1, 2, 3, 4, 5, 6, 7, 9, 12):
                kit.NOW[0] = 100 + t
                im = Image.new("RGB", (1280 * kit.S, 720 * kit.S)); d = ImageDraw.Draw(im, "RGBA")
                try: fn(im, d, t, Wd)
                except Exception as e:
                    erros += 1; print(f"ERRO  {it['titulo']} / {fn.__name__} t={t}: {e!r}"); traceback.print_exc(limit=-2); break
            for a in sorted(set(anim.AVISOS)):
                avisos += 1; print(f"AVISO {it['titulo']} / {fn.__name__}: {a}")
        im = Image.new("RGB", (1280 * kit.S, 720 * kit.S)); d = ImageDraw.Draw(im, "RGBA")
        try: it["st"](d)
        except Exception as e: erros += 1; print(f"ERRO  adesivo {it['titulo']}: {e!r}")
    print(f"erros {erros}  avisos {avisos}")
    return erros + avisos

if __name__ == "__main__":
    sys.exit(1 if checar(sys.argv[1]) else 0)
