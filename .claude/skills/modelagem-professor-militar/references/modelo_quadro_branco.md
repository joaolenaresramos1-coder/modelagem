# Modelo QUADRO BRANCO (padrão atual do canal)

> **Versão DINÂMICA (pedido do dono do canal: "muito monótono, não prende").** Mantém o visual de quadro branco da referência, mas:
> - **Ritmo:** um elemento a cada ~1 s e uma página a cada 3–5 s. A referência usa 1,5 s e 8 s.
> - **Câmera viva:** empurra devagar a cada página e dá um "soco" de zoom (`foco`) nos números, nas revelações e nos carimbos. A tela treme (`tremor`) nas explosões e nos carimbos.
> - **Transição em chicote** entre as páginas: deslizam para o lado com desfoque de movimento e um whoosh.
> - **Ação de verdade** (`quadro_acao.py`):
>   - soldados entrando a pé sobre a linha de chão;
>   - paraquedistas pendurados embaixo do velame, balançando na tempestade;
>   - jipe chegando com poeira;
>   - aviões explodindo em sequência e ficando em chamas;
>   - contadores que rodam (0 → 55, 55 → 20) e uma grade de 55 cabeças em que 35 viram X;
>   - carimbos ("MENTIRA", "FARSA") e texto que se digita;
>   - algo que "nunca existiu" sumindo num puf;
>   - setas pulando.
> - **Fotos REAIS de domínio público** (Wikimedia Commons, `fotos_commons.py`): preto e branco, com zoom lento dentro da moldura. O crédito vai na descrição.
> - **Áudio** (`sons.py`, tudo gerado por código, sem direitos de terceiros):
>   - efeitos para cada entrada: pop, tum, whoosh, risco, carimbo, boom, motor, vento, contagem, digitação, clique;
>   - trilha tensa e discreta (volume `TRILHA`), que abaixa sozinha quando a voz fala.
> - **Narração com conexão:**
>   - roteiro começa por um GANCHO e fala com "você";
>   - prompt de estilo da voz em `roteiros/estilo_voz_aistudio.txt` (vai no bloco DIRECTOR'S NOTES do `tts_gemini.py`, ou na aba Style do AI Studio);
>   - pausas apertadas na edição com `apertar_pausas.py` (a referência tem 6 % de silêncio; o TTS sai com 25–30 %).
>   - A referência fala a ~175 palavras/min, com voz de tom médio por volta de 230 Hz (feminina).
> - Exemplo completo: `scripts/storyboard_previa_sas.py`.

Análise quadro a quadro do vídeo de referência "Cada Tipo de Faca Explicado em 22 Minutos" (22:40, 1280x720, 24 fps).
O canal passa a produzir neste formato. Motor: `scripts/quadro.py` + `scripts/render_quadro.py`.
Exemplo completo: `scripts/storyboard_tropas_especiais.py` (prévia "Cada tipo de tropa especial").

## 1. Como o vídeo é construído

| Aspecto | Referência (medido) | No nosso motor |
|---|---|---|
| Fundo | página off-white (252,252,247), sem textura | `Q.PAPEL` |
| Câmera | **parada**. Nunca dá zoom e nunca anda. | sem câmera |
| Cabeçalho | título do item em itálico humanista (y≈38) + ícone do objeto (≈220 px, y≈130). Fica o item inteiro. | `cabecalho()` + `icone` do item |
| Abertura do item | colchete vermelho fino sob o ícone + apelido entre aspas, em itálico. Some na 1ª página de conteúdo. | automático (`apelido=`) |
| Troca de item | corte seco para a página limpa com o cabeçalho novo | automático |
| Página | elementos entram da esquerda para a direita na faixa y≈250–700. A página **limpa toda de uma vez** quando o assunto muda. | `paginas=[[...], [...]]` |
| Ritmo | 163 páginas em 22:40: **página média 8,3 s**; **1 elemento novo a cada ~1,5 s** (mediana 1,2 s; 90 % < 2,8 s); **5,4 elementos por página** | o `--check` compara com isso |
| Entrada | 0,3–0,5 s: cai de cima com freio, gira e assenta, desliza de lado, "pop". Linhas e setas se **desenham** em ~4 quadros. Texto aparece seco. | `anim=` cai, gira, desliza, pop, desenha, surge |
| Depois de entrar | **tudo fica parado**. 68 % dos quadros do vídeo não mudam nada. | cache de página: render ~8x mais rápido |
| Áudio | só a narração. **Sem música e sem efeito** (silêncio digital entre as frases). | `render_quadro` não mixa trilha |
| Introdução | nenhuma: começa direto no item 1 ("Cabar. O padrão da categoria.") | idem |

## 2. Vocabulário de elementos (o que entra na página)

- **Objeto recortado** (foto sem fundo na referência). No canal: nossas ilustrações coloridas recortadas (`objeto(fn)` aceita qualquer desenho de fuzis.py, helis.py, navios.py, jipe...).
- **Foto antiga P&B** com moldura preta fina e legenda embaixo: `foto(cena)`. A cena é desenhada com a nossa biblioteca e vira P&B com grão e vinheta.
- **Boneco de palito** com cabeça grande e redonda, rosto expressivo (sobrancelha + boca): `boneco(chapeu, expr, pose)`.
  - Chapéus: capacete, tático (óculos de visão noturna levantado), boina (cor), balaclava, máscara de mergulho, quepe.
  - Poses: em pé, placa de papelão (texto à mão), varinha apontando, segurando objeto, comemorando, mãos no quadril, continência, braços erguidos.
  - Caído: `morto()`, com olhos em X.
- **Grupo** de 3–4 soldados sobre um pedaço de areia ou grama, com legenda: `grupo()`.
- **Etiqueta** de papel kraft, torta, com texto: `etiqueta()`.
- **Número grande** em vermelho-escuro + unidade + legenda vermelha ("0,28 % das baixas de combate"): `numero()`.
- **Palavra-chave escrita à mão** em vermelho ("símbolo", "desastre"): `mao()`.
- **Texto riscado** em vermelho, com a correção embaixo: `riscado()`.
- **Ícones**:
  - calendário (topo vermelho com argolas e ano à mão);
  - cronômetro, sino, livro, lua, nuvem de vento, prédio, paraquedista, avião, bote, tridente, boina;
  - bandeiras tremulando: uk, eua, brasil, irã, paquistão, alemanha, urss;
  - ✓ / ✗ e o sinal de proibido.
- **Linhas**: seta vermelha, linha de chamada (do texto até um ponto do objeto), colchete, divisor vertical para comparação.
- **Legenda** em itálico pequeno (22 px, cinza-escuro) embaixo de quase tudo.

## 3. Roteiro (o mesmo esqueleto, frases mais curtas)

1. Abre com nome e apelido: "SAS. O molde de todas as outras." / "Baioneta, a faca que vira lança."
2. Como funciona, em frases declarativas de 6–15 palavras.
3. História com **data exata e número**, sempre dizendo a fonte ou a dúvida:
   - "na data mais citada", "segundo os registros britânicos";
   - "as estimativas mais citadas", "a ligação nunca foi provada".
4. Virada, com o marcador variando entre os itens:
   - "Agora, o que quase ninguém sabe."
   - "Mas tem um porém."
   - "Aqui o filme mente."
   - "O que a maioria entende errado."
   - "A parte que ninguém conta."
5. Comparação ou limites. Depois, o **aforismo final** de 3–6 palavras: "Nome falso, método verdadeiro." / "Ferramenta de roça com farda."
6. Ângulo brasileiro sempre que existir (CIGS, GRUMEC, BOPE, Kids Pretos).
7. Pergunta para comentar no meio do vídeo (ou no fim da prévia), com setas vermelhas para baixo: "SAS ou SEAL: qual te impressionou mais? Comenta aí embaixo."

## 4. Chamadas e marca (sempre a NOSSA)

- **Pílula de inscrição** "Explicação Militar" (logo + botão vermelho): o cursor clica e o botão vira "Inscrito". Entra embaixo, no centro, algumas vezes por vídeo (`INSCREVA = [...]`).
- **Cartão final**: "INSCREVA-SE" escrito à mão, soldado de capacete apontando com a varinha para o botão e clique.
- **Nunca** copiar a marca da referência: nada do nome dela, do QR code ou da propaganda de e-books.

## 5. Como montar um vídeo

1. Escreva a narração em `roteiros/<tema>_narracao.txt`, com um bloco por item e linha em branco entre os blocos. Comece com um gancho de 3 frases curtas.
2. Gere a voz com o estilo:
   ```
   narrar_gemini.py roteiros/<tema>_narracao.txt <pasta> Brio gemini-3.8-flash-tts roteiros/estilo_voz_aistudio.txt
   ```
3. Aperte as pausas:
   ```
   apertar_pausas.py narr.wav narr_apertada.wav          # padrão: pausas até 0,4 s; 0,7 s entre blocos
   ```
   Depois converta para 16 kHz e rode `tr_words.py` NO ÁUDIO APERTADO.
3. Storyboard `storyboard_<tema>.py`:
   - `ITENS` com `titulo`, `apelido`, `inicio` e `icone`;
   - `paginas` = listas de `(frase-gatilho, lambda: elemento, {x, y, anim, dt})`;
   - `FIM` (pergunta + `cartao`) e `INSCREVA`.
   - Sem `x`, o motor distribui os elementos da esquerda para a direita. Bonecos têm os pés em y=652; o resto fica centrado em y=450.
4. Rode a conferência:
   ```
   python3 render_quadro.py storyboard_<tema> narr.wav words.json saida.mp4 --check --preview folha.jpg
   ```
   - Precisa dar **erros 0 avisos 0**.
   - O que ela verifica:
     - elemento fora da tela;
     - elemento invadindo o cabeçalho;
     - sobreposição real de tinta entre elementos;
     - elemento embaixo da pílula de inscrição;
     - página longa (> 14 s) ou com um elemento só;
     - mais de 4 s sem nada entrar.
   - Olhe a folha (`PREVIEW_PAG=1` mostra a 2ª folha).
   - Também confere o TEMPO DE VER: cada elemento fica >= 1,5 s na tela e a ação dele (X na grade, explosões, contador,
     carimbo) termina >= 0,9 s antes da página trocar. Pedido do usuário: "deixar um pouco mais lento, só o tempo de a pessoa conseguir ver".
4b. Onde a narração corre demais, NÃO corte a ação: estique a pausa ali mesmo:
   ```
   python3 esticar_pausas.py storyboard_<tema> narr_apertada.wav words.json narr_final.wav words_final.json
   ```
   Ele insere o silêncio que falta no meio da pausa antes da página seguinte e empurra as palavras. Depois use
   `narr_final.wav` + `words_final.json` no `--check` e no render. Sempre que mudar o storyboard, rode de novo a partir
   do áudio apertado.
5. Renderize sem `--check`. Um vídeo de 3,5 min leva cerca de 30 s com 4 processos.
6. Entregue sempre com `roteiros/<tema>_titulo-descricao.md`, com os capítulos reais.

## 6. Movimento e imagens precisas (pedido do usuário depois de "Cada tipo de tropa especial")

O vídeo completo de tropas especiais foi aprovado ("não tá ruim"), mas com dois pontos a melhorar em TODOS os próximos:

**Mais movimento dos personagens.** Lá, só 17 % dos elementos tinham ação, e só 3 de 30 bonecos se mexiam.
- Meta: >= 50 % dos elementos com ação e >= 70 % dos personagens se mexendo. O `--check` mede e avisa.
- Boneco não entra só "deslizando e parando". Ele FAZ a frase:
  - anda até o lugar;
  - corre, pula, cai, levanta;
  - aponta, acena, coça a cabeça, se assusta (pulinho);
  - carrega peso, mira, nada, rema, sobe em corda;
  - comemora; desiste e toca o sino.
- Grupos marcham, correm em fila, carregam o bote.
- O que estiver parado na página respira:
  - piscada;
  - balanço leve;
  - olhar que acompanha o elemento novo.
- Antes de escrever o storyboard, crie em `quadro_acao.py` as ações de personagem que o roteiro pede, se ainda não existirem.
- **Use `atores.py` (boneco articulado, com braços e pernas por cinemática inversa) para TODO personagem:**
  - `AT.ator(chapeu, cor, expr, acoes=[(pose, quando)], entra=("anda"|"corre", dist, dur), fala=(quando, dur), rot=..., vira=-1)`;
  - poses: aponta, acena, susto, maos_cabeca, coca, pensa, bracos_cruzados, maos_quadril, comemora, levanta, agacha, binoculo, escreve, continencia, fala, empurra, pula, ri, nega, sim, cai;
  - `quando` em segundos depois de chegar ou `"m0"` / `"m1+0.3"` (marcos do storyboard: a pose acontece na palavra certa);
  - respira e pisca sozinho; `AT.turma(n, ...)` faz um grupo com as ações defasadas;
  - chapéus: capacete, boina, quepe, fedora (espião), coco (civil britânico).
- Objetos com ação própria ficam num `desenhos_<tema>.py` (ex.: `desenhos_farsas.py`: tanque inflando, soldados levantando o tanque, navio sendo pintado, periscópio, corpo à deriva até a praia, túmulo que ganha o nome).
- Dyn que nunca congela (`fim=None`) deve declarar `acao_fim` (quando a ação termina) e `parado=False`; o `--check` e o `esticar_pausas.py` usam isso. No vídeo das farsas: 50 % dos elementos com ação e 93 % dos personagens se mexendo.

**Imagens mais precisas.**
- Para cada foto, busque a cena EXATA da frase: o evento, a unidade, o lugar, o equipamento e o ano. Não serve "um soldado qualquer".
- Comece pelas categorias específicas do Commons (a operação, a unidade, a pessoa) e só depois as genéricas.
- ABRA e OLHE cada foto antes de usar:
  - a legenda tem que dizer o que a imagem mostra de verdade;
  - se for reconstituição, ilustração ou cena de filme, a legenda diz isso.
- Se nada bate com a frase, desenhe. Foto que "quase combina" engana quem assiste. Exemplos do vídeo de tropas:
  - a foto de "BOPE" era um barco num lago e foi descartada;
  - a de Tabas mostrava autoridades no local, não os destroços.
- Mire 1 a 2 fotos reais por item, e mais quando existirem boas.
- **Quando o Commons bloquear (erro 429, comum), use a Library of Congress** (loc.gov), que tem milhares de fotos de domínio público das duas guerras (Bain News Service, Office of War Information, U.S. Army Signal Corps):
  - busca: `https://www.loc.gov/photos/?q=<termo>&fo=json`;
  - o item: `https://www.loc.gov/item/<id>/?fo=json` (campo `resources[0].files`);
  - o crédito vai na descrição com o link do item. Foi daí que vieram os navios zebra de 1918, Montgomery de boina, o Dia D, Churchill e Patton na Sicília.
- Pessoa sem foto livre (ex.: Clifton James, Juan Pujol García) vira boneco desenhado, e a descrição avisa.

## 7. Física e lógica também valem aqui

- Ninguém fica em pé na água ou no ar.
- No mar, a pessoa está **num bote**, **nadando** (só a cabeça para fora) ou **mergulhando**.
- Grupo no chão usa o pedaço de areia ou grama.
- O que cai, cai com freio e assenta. Nada flutua sem motivo.
