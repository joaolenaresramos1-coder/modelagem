"""Busca e baixa fotos REAIS livres (domínio público / CC) do Wikimedia Commons, com a licença e o autor anotados.
Uso:
  python3 fotos_commons.py buscar "SAS jeep 1943" [n]          -> lista arquivos com licença (a busca às vezes fica "too busy")
  python3 fotos_commons.py categoria "Special Air Service"       -> lista arquivos e subcategorias de uma categoria
  python3 fotos_commons.py baixar "File:Nome.jpg" pasta [larg]  -> baixa (largura 1280) e grava pasta/creditos.json
Só use arquivos com licença "Public domain", "CC0", "CC BY" ou "CC BY-SA" e ponha o crédito na descrição do vídeo.
O Commons limita requisições: o script espera entre chamadas e tenta de novo depois de um 429."""
import sys, os, json, time, re, urllib.request, urllib.parse
UA = "video-research-script/1.0 (educational use)"
API = "https://commons.wikimedia.org/w/api.php"
LIVRES = ("public domain", "pd", "cc0", "cc by", "cc-by")

def get(url, binario=False):
    for tent in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40)
            d = r.read(); time.sleep(1.5)
            return d if binario else json.loads(d)
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(20 * (tent + 1)); continue
            raise
    raise SystemExit("Commons recusou (429) várias vezes; tente mais tarde")

def info(titulos, larg=1280):
    q = dict(action="query", titles="|".join(titulos), prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=larg, format="json")
    d = get(API + "?" + urllib.parse.urlencode(q)); out = []
    for p in d["query"]["pages"].values():
        if "imageinfo" not in p: continue
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "?")
        autor = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()
        out.append(dict(titulo=p["title"], licenca=lic, autor=autor, url=ii.get("thumburl") or ii["url"], w=ii["width"], h=ii["height"],
                        pagina=ii.get("descriptionurl", ""), livre=any(lic.lower().startswith(x) for x in LIVRES)))
    return out

def categoria(cat, n=60):
    q = dict(action="query", list="categorymembers", cmtitle="Category:" + cat, cmtype="file|subcat", cmlimit=n, format="json")
    ms = get(API + "?" + urllib.parse.urlencode(q))["query"]["categorymembers"]
    subs = [m["title"] for m in ms if m["title"].startswith("Category:")]
    fs = [m["title"] for m in ms if m["title"].startswith("File:")]
    out = []
    for i in range(0, len(fs), 20): out += info(fs[i:i + 20])
    return out, subs

def buscar(termo, n=12):
    q = dict(action="query", list="search", srnamespace=6, srsearch=termo + " filetype:bitmap", srlimit=n, format="json")
    tit = [x["title"] for x in get(API + "?" + urllib.parse.urlencode(q))["query"]["search"]]
    return info(tit) if tit else []

def baixar(titulo, pasta, larg=1280):
    os.makedirs(pasta, exist_ok=True)
    i = info([titulo], larg)[0]
    if not i["livre"]: raise SystemExit(f"licença não livre: {i['licenca']}")
    nome = re.sub(r"[^A-Za-z0-9._-]", "_", titulo.split(":", 1)[1])
    dados = get(i["url"], True)
    if len(dados) < 2000: raise SystemExit("download veio vazio/cortado; tente de novo")
    open(os.path.join(pasta, nome), "wb").write(dados)
    cj = os.path.join(pasta, "creditos.json"); cr = json.load(open(cj)) if os.path.exists(cj) else {}
    cr[nome] = dict(titulo=titulo, licenca=i["licenca"], autor=i["autor"], pagina=i["pagina"]); json.dump(cr, open(cj, "w"), indent=1, ensure_ascii=False)
    print("ok", nome, i["licenca"], "|", i["autor"][:60]); return os.path.join(pasta, nome)

if __name__ == "__main__":
    if sys.argv[1] == "categoria":
        fs, subs = categoria(sys.argv[2])
        for c in subs: print("  [sub]", c)
        for r in fs: print(("LIVRE " if r["livre"] else "  -   ") + f"{r['w']}x{r['h']}  {r['licenca'][:18]:18s} {r['titulo']}")
    elif sys.argv[1] == "buscar":
        for r in buscar(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12):
            print(("LIVRE " if r["livre"] else "  -   ") + f"{r['w']}x{r['h']}  {r['licenca'][:18]:18s} {r['titulo']}")
    else:
        baixar(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1280)
