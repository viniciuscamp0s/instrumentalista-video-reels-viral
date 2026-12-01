# Changelog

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
