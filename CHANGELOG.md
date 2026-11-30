# Changelog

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
