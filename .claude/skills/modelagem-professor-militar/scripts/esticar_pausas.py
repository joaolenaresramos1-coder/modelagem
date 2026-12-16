"""Dá tempo de VER: onde uma página troca antes de a ação terminar, insere silêncio na narração bem ali.
Regra (a mesma do --check): cada elemento fica >= 1,5 s na tela e a ação dele acaba >= 0,9 s antes da página trocar.
Uso: python3 esticar_pausas.py storyboard narr.wav words.json saida.wav saida_words.json [--folga 0.12]
O silêncio entra no meio da pausa entre a última palavra da página e a primeira da seguinte; as palavras depois dele
são empurradas. Rode depois o --check com os arquivos novos (deve dar 0 erros de tempo)."""
import argparse, json, subprocess
import numpy as np
import render_quadro as R

def necessidades(blocos, folga):
    """[(t_troca, segundos a mais)] para cada página que troca cedo demais"""
    out = []
    todas = [pg for bl in blocos for pg in bl["paginas"]]
    for pg in todas:
        falta = 0.0
        for e in pg["els"]:
            if e.dyn is not None:
                fim = e.t0 + (e.marcos[-1] + e.dyn.pos_marco if e.marcos else (e.dyn.fim if e.dyn.fim is not None else 0.8))
            else: fim = e.t0 + e.dur
            falta = max(falta, 1.5 - (pg["t1"] - e.t0), 0.9 - (pg["t1"] - fim))
        if falta > 0: out.append((pg["t1"], round(falta + folga, 2)))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sb"); ap.add_argument("wav"); ap.add_argument("words"); ap.add_argument("out_wav"); ap.add_argument("out_words")
    ap.add_argument("--folga", type=float, default=0.12)
    a = ap.parse_args()
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.wav]))
    R.init_worker(dict(sb=a.sb, words=a.words, total=total))
    nec = necessidades(R.G["blocos"], a.folga)
    words = json.load(open(a.words))
    sr = 24000
    v = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", a.wav, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]), np.float32).copy()
    pontos = []
    for t1, extra in nec:
        # palavra que abre a próxima página = a primeira que começa em >= t1; o silêncio entra no meio da pausa antes dela
        k = next((i for i, w in enumerate(words) if w[0] >= t1 - 0.02), None)
        if k is None: continue
        ini = words[k][0]; fim_ant = words[k - 1][1] if k > 0 else 0.0
        t_ins = (fim_ant + ini) / 2 if ini - fim_ant > 0.06 else max(0.0, ini - 0.03)
        pontos.append((t_ins, extra))
    pontos.sort()
    partes = []; ant = 0; desloc = 0.0
    for t_ins, extra in pontos:
        i = int(t_ins * sr); partes += [v[ant:i], np.zeros(int(extra * sr), np.float32)]; ant = i
    partes.append(v[ant:])
    nv = np.concatenate(partes)
    for w in words:
        d = sum(e for t, e in pontos if t <= w[0])
        w[0] = round(w[0] + d, 3); w[1] = round(w[1] + d, 3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", a.out_wav], input=nv.tobytes(), check=True)
    json.dump(words, open(a.out_words, "w"))
    print(f"{len(pontos)} pausas inseridas, +{sum(e for _, e in pontos):.1f} s  ({len(v) / sr:.1f} s -> {len(nv) / sr:.1f} s)")
    for t, e in pontos: print(f"  {t:7.2f}  +{e:.2f} s")

if __name__ == "__main__":
    main()
