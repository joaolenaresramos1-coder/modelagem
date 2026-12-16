# Modelo QUADRO BRANCO (padrão atual do canal)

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

1. Escreva a narração em `roteiros/<tema>_narracao.txt`, com um bloco por item e linha em branco entre os blocos.
2. Gere a voz:
   ```
   narrar_gemini.py roteiros/<tema>_narracao.txt <pasta>
   ```
   (voz Brio). Converta para 16 kHz e rode `tr_words.py`.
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
5. Renderize sem `--check`. Um vídeo de 3,5 min leva cerca de 30 s com 4 processos.
6. Entregue sempre com `roteiros/<tema>_titulo-descricao.md`, com os capítulos reais.

## 6. Física e lógica também valem aqui

- Ninguém fica em pé na água ou no ar.
- No mar, a pessoa está **num bote**, **nadando** (só a cabeça para fora) ou **mergulhando**.
- Grupo no chão usa o pedaço de areia ou grama.
- O que cai, cai com freio e assenta. Nada flutua sem motivo.
