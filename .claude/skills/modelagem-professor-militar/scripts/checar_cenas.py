"""Verifica um storyboard ANTES de renderizar: roda cada cena em vários instantes e acusa
  * erros de código (exceções);
  * personagens com movimento estranho (anim.AVISOS): andar/correr devagar demais = "andando parado";
  * caracteres que as fontes do vídeo não têm (viram um quadradinho na tela, ex.: "→", "≈", "₂").
Uso: python3 checar_cenas.py storyboard_cada_xxx      (sai com código 1 se houver problema)"""
import sys, os, random, traceback, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import kit, anim

def glifos_faltando(mod):
    """textos do storyboard com caracteres que as fontes não desenham"""
    import ast
    src = open(mod.__file__, encoding="utf-8").read()
    arv = ast.parse(src); trocados = set()
    for c in ast.walk(arv):     # "TEXTO →".replace("→", ">") já é corrigido antes de ir para a tela
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "replace":
            trocados |= {id(x) for x in [c.func.value] + list(c.args)}
    textos = [n.value for n in ast.walk(arv) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in trocados]
    chars = sorted(set(c for txt in textos for c in txt if ord(c) > 127))
    falta = set()
    for nome in ("mon8", "osw", "comic"):
        try: f = kit.font(nome, 40)
        except Exception: continue
        sig = lambda c: (f.getmask(c).size, bytes(f.getmask(c)))
        nd = sig("\U0010FFFD")
        falta |= {c for c in chars if sig(c) == nd}
    return [(c, [t for t in textos if c in t][0]) for c in sorted(falta)]

def checar(nome_mod):
    sb = importlib.import_module(nome_mod)
    erros, avisos = 0, 0
    for c, txt in glifos_faltando(sb):
        avisos += 1; print(f"AVISO caractere sem fonte {c!r} em: {txt!r} (troque por texto simples)")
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
