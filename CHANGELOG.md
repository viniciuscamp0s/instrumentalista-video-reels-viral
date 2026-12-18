# Changelog

## 2026-12-18

- **`revisar.py tom`** (`docs/07`): compara cor e contraste do seu vídeo ou arte com a referência modelada, em número
  (preto, meio, branco, saturação, calor das sombras e das luzes) e diz só o que está longe. Compare cenas do mesmo
  tipo e leia como indicação, não reprovação. Entra no checklist de entrega. Princípio do
  [threejs-cinematic-skill](https://github.com/michaelheina/threejs-cinematic-skill-for-agents) (MIT), reescrito.

## 2026-12-16

- **`node render.mjs --textos`** (template de motion, `docs/07`, skill de motion): lista, em segundos e sem IA, os
  momentos em que um texto cai sobre outro ou é cortado pela borda e dá o comando `--quadros` para olhar. Princípio do
  [explainer-video](https://github.com/doorlessai/explainer-video) (MIT), reescrito para este motor.
- O template deixa de criar a pasta `_preview/` quando o comando não grava prévia.

## 2026-12-13

- **Capa de todo vídeo** (`docs/03`, checklist em `docs/07`, skill de edição): régua da capa (imagem real, título curto,
  logo, faixa que a grade do perfil mostra) e o gerador `ferramentas/capa.py`.

## 2026-12-12

- **Voz padrão por linha de vídeo** (`docs/06`): escolher por comparação dentro de um vídeo real, fixar motor, voz,
  velocidade e volume, e não reabrir a cada peça.
- **Efeitos sonoros com o [lumina-sfx](https://github.com/LuminaBench/lumina-sfx)** (`docs/06`): quando usar, como
  baixar e rodar, a licença dos sons e as armadilhas (volume baixo, busca em vocabulário de jogo).
- **Retrospectiva do ano** (`docs/04`): tipos de cena de um vídeo feito de números, só com dado real. Gramática
  adaptada do [wrap-anything](https://github.com/Butter-Creatives/wrap-anything) (MIT).

## 2026-12-07

- **`revisar.py decodifica`**: decodifica o arquivo entregue inteiro e compara a duração da imagem com a do som. Pega
  o MP4 truncado ou corrompido que passava no `specs`, que lê só o cabeçalho. Roda no principal e no leve.
- **Som medido, não ouvido** (`docs/07`): medir no arquivo entregue, não no WAV, e afirmar na entrega só o que foi
  medido. Checklist e skills de motion e de edição atualizados.
- Princípio do [make-the-film](https://github.com/JamesDimachkie/make-the-film) (Apache-2.0), reescrito; nos créditos.

## 2026-12-05

- **Licença do contentskills corrigida** nos créditos, em `docs/07` e no `revisar.py`: o
  [repositório original](https://github.com/blotato/contentskills) passou de AGPL-3.0 para MIT em 03/12/2026. O
  `revisar.py ritmo` continua sendo a nossa reescrita do princípio, sem código dele. Nenhuma mudança de comportamento.

## 2026-12-04

- **Radar de salvos** (`captura/raspa-colecao.mjs`, `docs/09-radar-de-salvos.md`, skill `radar-de-salvos`): lê uma
  coleção de salvos do Instagram pelo Chrome logado num perfil dedicado, só leitura, com pausa entre posts e parada em
  login, desafio ou 429. Marca os novos desde a varredura anterior e gera a lista para baixar e transcrever; o
  catálogo do estilo sai em lote. Funções puras em `captura/colecao-lib.mjs`, com teste.

## 2026-12-03

- **`revisar.py ritmo`**: novo subcomando que conta as batidas visuais do vídeo, mostra todo vão de mais de 3 s sem
  batida fora do cartão final e, com `--ref`, acusa quando o intervalo médio difere mais de 20% do vídeo de referência
  modelado. Sem referência, a faixa de 1 batida a cada 1 a 1,5 s é só indicação. Princípio do
  [contentskills](https://github.com/blotato/contentskills) (AGPL-3.0), reescrito do zero sem código dele.
- Revisão (`docs/07`), prompt do juiz, checklist de entrega e skill `motion-em-codigo` passam a pedir o `ritmo`;
  crédito novo em `CREDITOS.md`.

## 2026-12-01

- **`revisar.py saltos`**: novo subcomando que acha 1 ou 2 quadros intrusos (quadro velho ou de outra cena que o
  render pôs fora do lugar) sem acusar corte seco. Ideia do `short_qa.py` do
  [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT), reescrita.
- **Juiz independente** (`docs/07`): passa a rodar `saltos` e a procurar objeto que se lê como outra coisa no tamanho
  do celular (forma ou símbolo ambíguo, marca de terceiro, objeto colado na lente ou cortado na borda).
- **Preparar o bruto antes de editar** (`docs/03`): conferir HDR com `ffprobe` e converter para SDR com a cadeia
  corrigida (`npl=100`); estabilizar só quando o tremor é da mão e só se a medida cair (`deshake` sim, `vidstab` não
  reduziu em nenhum teste); conferência de faixas, SDR e volume do Reels. Princípios do
  [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) (MIT), medidos.
- **Reel falado** (`docs/03`): visual 4 quadros antes da palavra, cadência de 2–3 s, faixas de trabalho no 1080×1920,
  teclado só enquanto o texto se digita e ficha de estilo por segmento antes da primeira edição. Do
  [bolo-de-camadas](https://github.com/pcauhi/bolo-de-camadas) (MIT), reescrito.
- **Traço desenhado à mão** (`docs/04`): a linha que "ferve", determinística, que cresce e encolhe em vez de sumir.
  Ideia do [line-animation](https://github.com/0reki/line-animation) (sem licença: só a técnica, sem código).
- Checklist de entrega e skill `motion-em-codigo` pedem também o `saltos`; quatro créditos novos em `CREDITOS.md`.

## 2026-11-30

- **`revisar.py parados`**: novo subcomando que mede tempo congelado (trecho sem movimento; no máximo ~1 s a cada
  30 s, nenhum acima de 0,6 s fora do cartão final) e quadro escuro solto numa troca de cena. Técnica do
  [motion-video-kit](https://github.com/echris6/motion-video-kit) (MIT), reescrita.
- **Juiz independente** em `docs/07-revisao-e-entrega.md`: um subagente novo, que não construiu o vídeo, julga o MP4
  com prompt-base pronto e roda de verificação até dizer ENTREGAR.
- **Gramática de movimento** na régua de `docs/04-motion-e-templates.md`: toda ação produz resultado visível,
  velocidade muda, destaque ocupa 60% a 85% do quadro, título sai antes do deslize, quadro 0 já composto.
- Checklist de entrega e skill `motion-em-codigo` passam a pedir `parados` e o juiz independente.
- `motion-video-kit` entra em `CREDITOS.md`.

## 2026-11-24

- Versão 1.0.0: roteiro, captura por link, edição, motion em templates sem IA, os erros que já corrigimos e
  automação de postagens opcional.
