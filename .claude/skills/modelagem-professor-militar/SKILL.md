---
name: modelagem-professor-militar
description: Modelar vídeos no formato do canal "Professor Militar" (vídeos-lista explicativos sobre armas, calibres, miras e mitos, com narração TTS calma e animação flat azul-marinho ou quadro branco). Use para criar títulos, roteiros, narração, storyboard sincronizado e renderizar vídeos (longos ou de teste/Shorts) nesse estilo.
---

# Modelagem do canal "Professor Militar"

> **MODELO ATUAL: QUADRO BRANCO.** Desde o vídeo "Cada tipo de tropa especial", todo vídeo novo segue `references/modelo_quadro_branco.md`:
> - página off-white, câmera parada, cabeçalho fixo por item;
> - um elemento novo a cada ~1,5 s, que entra com um movimento curto e depois fica parado;
> - página limpa a cada ~8 s;
> - VERSÃO DINÂMICA (padrão a partir da prévia do SAS): câmera viva, chicote entre páginas, elementos com ação (`quadro_acao.py`), fotos reais de domínio público (`fotos_commons.py`), efeitos e trilha (`sons.py`), voz com prompt de estilo e pausas apertadas (`apertar_pausas.py`).
>
> - PRÓXIMOS VÍDEOS (pedido do usuário): MAIS MOVIMENTO DOS PERSONAGENS e IMAGENS MAIS PRECISAS.
>   - Metas: >= 50 % dos elementos com ação e >= 70 % dos bonecos se mexendo (o `--check` mede).
>   - Cada foto mostra exatamente o que a frase diz, conferida a olho antes de usar.
>   - Ver a seção 6 do modelo.
>   - Personagens = `atores.py` (boneco articulado que anda, corre, aponta, leva susto, cai, fala e pisca). Exemplo completo: `scripts/storyboard_farsas_guerra.py`.
>   - Fotos: se o Commons der 429, use a Library of Congress (loc.gov), domínio público, com o link do item no crédito.
>   - Voz Gemini (dez/2026): às vezes LÊ as notas de estilo em voz alta ou lê o bloco duas vezes. O `narrar_gemini.py` corta as duas coisas sozinho e confere o texto (>= 0,85). A cota grátis é de 10 pedidos por dia por modelo: não gaste com testes.
>
> Motor: `scripts/quadro.py` + `scripts/render_quadro.py`, sempre com `--check` dando erros 0 e avisos 0. Exemplo: `scripts/storyboard_tropas_especiais.py`. O fluxo antigo, azul-marinho com câmera (`render_longo.py`), continua disponível só para os vídeos já feitos nele.

Antes de escrever qualquer coisa, leia `references/relatorio-completo.md` (análise de 3 vídeos do canal: formato, storytelling, narração, visual, retenção e CTAs). Use `references/template-roteiro.md` como molde do roteiro.

## Passo a passo

### 1. Tema e título
1. Escolha um tema que vire **lista de 12 itens ordenáveis numa escada** (do simples/fraco ao complexo/extremo). Ex.: tipos de coronha, tipos de ação (ferrolho, semi, auto), munições especiais, mitos de filme, coletes por nível.
2. Título num destes padrões:
   - `Cada [Coisa] Explicado em N Minutos`
   - `[Coisas] (do X ao Y) em N Minutos`
   - `[Coisas] Que Todo Mundo Acha Verdade`
3. Para um teste/Short: 1 item só, 30–60 s, mantendo o HUD `01 / 12`.

### 2. Roteiro (o storytelling)
1. **Sem introdução.** A primeira frase é o item 1: `"[Nome], [apelido]."`
2. Cada item segue os 7 passos: **nome+apelido → como funciona → origem com data → onde está hoje (com exemplo brasileiro) → virada → limites+números com fonte → aforismo de 2–5 palavras.**
3. Frases de 3–12 palavras, ~170 palavras/min. Termos técnicos explicados entre vírgulas. Paralelismos ("pouca energia, não pouca capacidade de ferir").
4. Uma frase-gatilho de virada por item: "O que quase ninguém sabe", "Mas tem um porém", "Aqui o filme mente", "O que a maioria entende errado", "Parece igual, não é?".
5. Números sempre com unidade e fonte. Se não tiver certeza de um número, **não invente**: corte o número ou diga que é estimativa. Lei: cite o ano e diga "vale conferir a norma em vigor".
6. Uma pergunta para comentários no meio do vídeo. Encerramento ≤ 6 s ("Por hoje é só… se inscreve e ativa o sininho… até a próxima").
7. Tom: professor neutro e calmo. Educativo e de segurança; nada de instrução para fabricar/modificar armas, burlar lei ou machucar alguém.

### 3. Storyboard sincronizado
Para cada frase, defina a **palavra-gatilho** e o **elemento** que entra nela (tabela do template). Regra de ouro: algo novo na tela a cada 1–2 s, exatamente quando a palavra é falada.

Elementos do kit (estilo azul-marinho):
- HUD fixo `0X / 12 NOME` + 12 pontinhos (canto sup. esq.); rótulo de seção cinza espaçado (canto sup. dir.).
- Chamada: ponto dourado + linha que se desenha + rótulo branco caixa alta.
- Cartão de número: caixa escura, número dourado grande, legenda pequena.
- Cenários: cinema "NO FILME" (cortina vermelha), mural verde com documento, estande de tiro, campo ao entardecer, vitrine de museu.
- Adesivo branco com nome em fonte Comic antes de cada item.
- Paleta: navy `#0E1626`/`#16223A`, dourado `#ECC460`, branco gelo `#EBEEF2`, vermelho `#CD2D2D`.

**Regra obrigatória — todo verbo da narração vira AÇÃO na tela** (pedido do dono do canal: só mexer a câmera não basta).
Se a frase diz "o soldado se aproxima", ele anda; "outro corre", ele corre; "se joga no chão", ele deita; "mira/atira", ele mira e atira (recuo, clarão, cápsulas, fumaça); "arremessa a granada", o braço gira e a granada voa e explode; "cai/é atingido", ele cai. Objetos também agem: projétil voa, porta abre, estilhaços saem, fumaça sobe.
Use `scripts/anim.py` dentro da função da cena, disparando a ação no tempo da palavra (o `t` da cena já começa no gatilho):
```python
from anim import Ator, projetil_voando, mover
def cena(im, d, t, Wd):
    a = Ator(-80, 600, 1.15)                       # x, y do pé, escala (farda=, capacete=, arma="fuzil"/None, vira=1/-1)
    a.acao(0.2, "walk", ate=430).acao(2.6, "aim").acao(3.3, "fire", tiros=4, cad=0.18)
    b = Ator(1380, 640, 1.0, farda=(110, 100, 70))
    b.acao(1.5, "run", ate=820).acao(3.0, "prone").acao(4.6, "fire", tiros=3)
    c = Ator(150, 610); c.acao(6.0, "throw", ate=1220, dur=1.0).acao(9.0, "crouch")
    for at in (b, a, c): at.desenhar(d, t)
    projetil_voando(d, t, 3.3, 620, 520, 1300)     # bala com rastro
```
Ações: `walk`/`run` (`ate=` destino x, `vel=`), `aim`, `crouch`, `fire` (`tiros`, `cad`, `agachado`), `prone`, `throw` (`ate=` alvo, `dur=` voo), `point`, `fall`, `idle`. Para descobrir o tempo de uma palavra dentro da cena, use os `words.json` (tempo da palavra − tempo do gatilho da cena). Exemplo pronto: `scripts/demo_acao.py` (gera `videos/demo_acao.mp4`).
**Movimento natural (obrigatório):** o esqueleto do `Ator` usa cinemática inversa — o pé de apoio fica plantado no chão enquanto o corpo passa (a passada vem da distância percorrida, nunca do relógio), o joelho dobra para a frente, as duas mãos seguram a arma (mão do gatilho no punho, mão de apoio no guarda-mão, coronha no ombro) e, andando ou parado, o soldado leva o fuzil baixo, apontado para o chão à frente. Por isso:
- **nunca** use `walk` com `vel` < 70 nem `run` com `vel` < 180 (fica "andando parado"); para mostrar alguém quase parado use `idle`/`aim`;
- uma ação nova interrompe a caminhada no ponto em que ele estiver (não desliza mais); marque `ate=` onde ele deve parar;
- `fire` logo depois de andar primeiro levanta a arma (0,25 s) e só depois dispara.
**Antes de todo render rode `python3 scripts/checar_cenas.py storyboard_<tema>`**: executa todas as cenas em vários `t`, lista exceções e avisos (ex.: "andando parado") e sai com erro se houver qualquer um. Só renderize com `erros 0  avisos 0`.

**Física e lógica, sempre** (o usuário cobrou: "nunca deixa isso acontecer"): gente só pisa em chão, cais, convés, areia ou rampa. Ninguém anda em cima da água nem fica de pé no céu; na água a pessoa nada, boia ou está num barco; no ar, está dentro da aeronave, pendurada num cabo/corda ou de paraquedas. Veículos rodam no chão, navios flutuam na linha d'água, helicóptero pousado apoia as rodas/esquis no chão (`solo()` no storyboard de helicópteros). O `checar_cenas.py` desenha cada cena no fundo real e acusa `FÍSICA` quando há água/céu embaixo dos pés de um personagem: a correção é pôr o chão (ex.: `cais_concreto`, `praia`) ou mudar o y/fundo, nunca ignorar o aviso.
Para temas de **aviação** use `scripts/jets.py`: `caca(d, x, y, s, modelo, ang=, chama=, fab=, gancho=, bocal=, misseis=, bombas=)` (perfil; modelos p47, spit, me262, meteor, mig25, mirage, f5, amx, f15, su27, a4, harrier, f35, gripen, f16, f18, f117, f22, sexta, drone), `planta(...)` (vista de cima, `sem_asa=`), `voo(t, t0, dur, p0, p1, arco, curva)` + `rastro(...)` (avião cruzando a tela), `missil`, `explosao`, `radar`, `pulso_radar` (onda e eco), `porta_avioes`, `turbina` (motor em corte com o ar correndo), `cocar` (FAB), `drone_bando`. Fundos extras: `ceu`, `ceu_rapido` (nuvens correndo), `mar`, `pista`, `campo`, `noite`. Exemplo completo: `scripts/storyboard_cada_caca.py`.

Para **mísseis, artilharia, blindados e navios** use `scripts/armas.py`: `foguete`, `lancador` (caminhão tipo Astros; devolve a boca `(x, y, elev)`), `salva(d, t, t0, boca, alvo, n=)` (disparo em salva com impactos), `persegue(d, t, t0, dur, p0, alvo)` (míssil guiado que segue um ponto ou uma função `tt -> (x, y)` e explode ao chegar), `cruzeiro` (tipo Tomahawk, `asas=` abre as asas), `tanque` (`dano=` pega fogo, `anda=`), `helicoptero`, `navio` (`fogo=`; y = linha d'água), `flares`, `v1`, `v2`, `terra` + `arco_terra_y(x)` (curvatura da Terra, fundo `espaco`), `cidade`, `explosao_chao`, `satelite`, `medidor_g`. Soldado com lançador no ombro: `Ator(..., arma="tubo")` + `acao(t, "fire", tiros=1)`; a boca fica em `ator.muzzle`. Exemplo completo: `scripts/storyboard_cada_missil.py`. Antes do render, rode todas as cenas com um `Wd` falso em vários `t` para pegar erros de uma vez.

Para **armas portáteis (fuzis)** use `scripts/fuzis.py`: `fuzil(d, x, y, s, modelo, ang=, vira=, ferrolho=0..1, pente=, cor=)` desenha o fuzil centrado (modelos mosquete, minie, mauser, garand, fal, stg44, ak47, ia2, m4, aug, sa80, precisao, dragunov, barrett, xm7) e devolve os pontos `boca`, `porta`, `mao`, `luneta`, `fecho`. O mesmo modelo vai na mão do soldado com `Ator(..., arma="fal")` (o cartucho sai da janela certa; no bullpup sai perto do rosto). Acessórios: `cartucho(d, x, y, s_px_por_mm, tipo)` em escala real (bola, minie, pistola, 762x39, 556, 762x51, 68, 50), `bala_girando`, `cano_corte` (raiado x liso), `alvo(furos=)`, `pente_garand`, `bandeirola` (vento), `colete`, `cavalo` (galope), `fumaca_salva` (pólvora negra). Exemplo completo: `scripts/storyboard_cada_fuzil.py`.

Para **blindados** use `scripts/blindados.py`: `blindado(d, x, y, s, modelo, vira=, anda=, elev=, recuo=, porta=0..1, ponte=0..1, guindaste=0..1, cor=, ang=, dano=0..1)` desenha o veículo de lado com (x, y) no chão, no meio do veículo, frente para a direita (~40 px por metro em s=1). Modelos: ft, mark1, tiger, leopard, abrams, t90, hetzer, centauro, cascavel, m113 (rampa traseira), bmp1 (portas traseiras), bradley (`tow=` levanta o lançador), guarani, stryker, gepard e shilka (radar girando, `giro=`), m109, pzh2000, mrap (casco em V), biber (`ponte` desliza e baixa a ponte, `vao=`), berge (guindaste). Devolve `boca`, `porta`, `topo` e, conforme o modelo, `radar`, `tow`, `ponta`, `gancho`, `v`. Efeitos: `tiro_canhao` (clarão, fumaça e poeira do chão), `poeira`, `drone_fpv`, `mina`, `explosao_v` (com `v=True` a explosão vai para os lados), `rio`, `caminhao` (carga, tanque, municao), `frente_tiger` (vista de frente com largura de esteira) e `vagao`. Com `vira=-1` use retângulos com coordenadas ordenadas. Exemplo completo: `scripts/storyboard_cada_blindado.py`.

**Nível de detalhe (padrão a partir dos blindados):** todo veículo, arma ou navio é desenhado numa camada própria com `kit.ilustrar(d, box, desenha, faixa=, luz=, sujeira=)`, que aplica volume (luz em cima, sombra embaixo), pintura gasta, sujeira na parte de baixo e contorno grosso de nanquim. Cada polígono do `_Pen` também ganha contorno, filete de luz nas arestas de cima e de sombra nas de baixo (`kit.relevo`; desligue tudo com `kit.DETALHE[0] = False` para comparar). Modelos novos devem seguir o padrão: silhueta + peças pequenas (escotilhas, parafusos, faróis, vigias, janelas, antenas, ferramentas), `sombra_chao` embaixo e nada de polígono liso sem acabamento.

Para **navios** use `scripts/navios.py`: `navio_g(d, x, y, s, modelo, vira=, anda=, elev=, recuo=, dano=, ...)` com (x, y) na linha d'água no meio do navio, proa para a direita. Modelos: encouracado (Minas Geraes), yamato, porta_avioes (devolve `cat0`, `cat1`, `cabo`), cruzador e destroier (`vls=` abre uma célula), fragata (`num=`, devolve `sonar`), corveta, patrulha, submarino e sub_nuclear (`peri=`, `snorkel=`, `tubos=`), anfibio (Atlântico, helicópteros no convés), doca (Bahia, `doca=` abre a comporta), caca_minas (`madeira=` mostra o casco de madeira, `guindaste=`), reabastecimento (devolve `mangueira`). Desenhe `mar(d, x0, x1, y)` DEPOIS do navio para cobrir a parte submersa. Efeitos: `esteira_navio`, `fundo_submerso` (cena embaixo d'água), `bolhas`, `torpedo`, `mina_naval`, `sonar`, `lancha_desembarque`, `lancamento_vls`.
Cenas com algo cruzando a tela levam o decorador `@larga` (câmera aberta, só deriva) para a câmera não cortar a ação. Para revisar mais de 60 cenas: `PREVIEW_PAG=1 python3 render_longo.py ... --preview p2.jpg`.
Meta por cena: **pelo menos 1 ação de personagem ou objeto a cada frase**, além da câmera. Cenário vazio com câmera andando = cena reprovada.

### 4. Narração (voz)
- Edge TTS, voz `pt-BR-AntonioNeural`, `rate=+10%`, `pitch=-3Hz` (soa próxima da do canal).
- **Voz do canal (Gemini TTS, voz `Brio`)**: `python3 scripts/narrar_gemini.py roteiros/<tema>_narracao.txt <pasta>` gera a narração pela API do Google AI Studio (chave já salva no ambiente; o proxy injeta `x-goog-api-key`). Gera um bloco por item (o TTS longo repete trechos), confere cada bloco com o whisper, junta com pausas e normaliza (-16 LUFS). Não ponha instrução de estilo no texto: ela é lida em voz alta. Uma frase avulsa: `scripts/tts_gemini.py texto.txt saida.wav Brio`. Depois transcreva o `narr.wav` em 16 kHz para o `words.json`.
- `scripts/tts.py` gera o MP3 **e os tempos de cada palavra** (`.words.json`) — é isso que permite sincronizar a animação com a fala.
- No container com proxy, o script já força o certificado `/root/.ccr/ca-bundle.crt`.

### 5. Renderização (vídeo de exemplo incluído)
```bash
pip install edge-tts numpy pillow   # ffmpeg precisa estar instalado
python3 scripts/gerar_voz.py saida/voz          # lê CENAS de scripts/roteiro.py
python3 scripts/render.py saida/voz saida/video.mp4
python3 scripts/render.py saida/voz x out/preview.jpg preview   # só uma prévia em grade
```
- `scripts/roteiro.py`: lista `CENAS = [(nome_da_cena, texto_narrado), ...]`.
- `scripts/render.py`: cada cena é uma função `sc_<nome>(im, d, t, T, Wd)`; `Wd("palavra")` devolve o instante em que a palavra é falada naquela cena → use como gatilho de entrada dos elementos. Já tem: fundo navy com grade/poeira/push-in, HUD, chamadas, cartões de número, pílula NO FILME, pistola, cartucho em corte, figura flat, mural com documento, botão de inscrição, trilha sintetizada e whoosh nos cortes.
- Para um tema novo: escreva o roteiro em `roteiro.py`, crie/adapte as funções `sc_*` e registre em `SCENES`.
- Saída: 1280×720, 30 fps, H.264 + AAC.
- **Canal: "Explicação Militar"** (constante `CANAL` em `render.py`). O chip de inscrição mostra logo + nome + botão INSCREVER-SE (vira INSCRITO) + botão LIKE (fica azul). Coloque o logo em `assets/logo.png` (quadrado); sem o arquivo, aparecem as iniciais "EM".

### 5b. Vídeo longo a partir de um áudio pronto (fluxo usado em "Mitos de Filme de Guerra")
1. O usuário manda a narração já gravada/gerada (WAV/MP3).
2. Transcrever com tempo por palavra:
   `ffmpeg -i narracao.wav -ac 1 -ar 16000 narr16k.wav && python3 -I scripts/tr_words.py narr16k.wav saida/narr` → `saida/narr.words.json`
3. Escrever o storyboard (`scripts/storyboard_<tema>.py`, modelo: `storyboard_mitos_guerra.py`): para cada item, `inicio` (frase que abre o item, mostra o adesivo), `st` (ícone do adesivo) e `cenas` = `(frase que inicia a cena, fundo, rótulo de seção, função)`. Fundos: `navy`, `dusk`, `cinema`, `mural`. Desenhos e textos vêm de `scripts/kit.py`.
4. Conferir gatilhos: `python3 scripts/render_longo.py storyboard_<tema> narracao.wav saida/narr.words.json saida/video.mp4 --check` — lista as cenas com o tempo e os gatilhos não achados ou aproximados (a transcrição erra nomes: ajuste a frase para como ela foi transcrita).
5. Prévia de todas as cenas: mesmo comando com `--preview saida/prev.jpg`.
6. Render: sem `--check`/`--preview` (24 fps, `--jobs 4` em paralelo). Inclui HUD 0X/12, adesivo branco por item, chip de inscrição + like (início do item 2 e do 7, e no encerramento), cartão final com a logo, trilha discreta e whoosh nos cortes.

### 6. Entrega — SEMPRE com título e descrição
Todo vídeo entregue vai junto com um arquivo `roteiros/<tema>_titulo-descricao.md` contendo:
1. **Título** no padrão do canal + 2–3 alternativas para teste A/B.
2. **Descrição** do YouTube:
   - Gancho em 2–3 perguntas ("Porta de carro segura bala?…") e uma frase com o que o vídeo entrega.
   - **Capítulos** com o tempo de início de cada item (o `render_longo.py --check` imprime a lista pronta).
   - A pergunta para os comentários, igual à do vídeo.
   - CTA: like, inscrição no **Explicação Militar** e sininho.
   - Fontes resumidas e o aviso de conteúdo educativo/segurança.
   - De 5 a 10 hashtags.
3. **Tags**: de 15 a 25 termos separados por vírgula.

### 7. Checagem final
- [ ] Primeira frase já é conteúdo? Gancho de quebra de expectativa em ≤ 5 s?
- [ ] Todos os itens têm apelido, virada e aforismo?
- [ ] Todo número tem fonte? Nada inventado?
- [ ] Algo entra na tela a cada 1–2 s, na palavra certa?
- [ ] Cada verbo de ação da narração (aproxima, corre, atira, joga, cai, explode…) aparece ACONTECENDO na tela, não só um boneco parado?
- [ ] HUD e rótulo de seção corretos em toda cena?
- [ ] Duração e CTA (comentário no meio, outro curto) ok?
