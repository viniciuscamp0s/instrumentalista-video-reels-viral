# Créditos

Este repositório junta a inteligência que usamos para editar vídeo. Uma parte é nossa (os documentos, as skills em
[`skills/`](skills/), o motor de motion e as ferramentas). A outra parte são skills e ferramentas abertas de
terceiros que usamos todos os dias: **elas não são redistribuídas aqui**. Apontamos para o repositório original,
com autor e licença, e a instalação baixa de lá. Todo o mérito delas é de quem as fez.

## Skills de terceiros que usamos, por função

| Função | Skill | Autor | Repositório original | Licença |
|---|---|---|---|---|
| Roteiro | `copywriting-hooks` | Samuel Berthe (samber) | [samber/cc-skills](https://github.com/samber/cc-skills) | MIT |
| Captura e pesquisa | `agent-reach` (leitura de 15 plataformas: YouTube, Instagram, Reddit, X, web...) | Panniantong | [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | MIT |
| Decupagem de referência | `rea-video` (engenharia reversa plano a plano; em chinês) | JuneYaooo | [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) | Apache-2.0 |
| Motion (princípios) | `motion-design` | LottieFiles | [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | MIT |
| Motion (gramática e revisão) | `motion-video-kit` (gramática de movimento e o método do juiz independente; trechos reescritos em `docs/04` e `docs/07`, técnica do `revisar.py parados`) | echris6 | [echris6/motion-video-kit](https://github.com/echris6/motion-video-kit) | MIT |
| Motion (revisão) | `claude-animated-shorts` (ideia do `short_qa.py`, que virou o `revisar.py saltos`, e as armadilhas de leitura no prompt do juiz; reescritos em `docs/07`) | mromidev | [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | MIT |
| Motion (ritmo) | `contentskills` (só o princípio do `pace.py`, que virou o `revisar.py ritmo`; reescrito do zero, nenhum código copiado) | Blotato | [blotato/contentskills](https://github.com/blotato/contentskills) | MIT desde 03/12/2026 (era AGPL-3.0 quando reescrevemos, por isso só a ideia) |
| Motion (revisão do arquivo entregue) | `make-the-film` (só o princípio: decodificar o arquivo final, imagem contra som, som medido e não ouvido; virou o `revisar.py decodifica` e uma seção de `docs/07`; nenhum código copiado) | JamesDimachkie | [JamesDimachkie/make-the-film](https://github.com/JamesDimachkie/make-the-film) | Apache-2.0 |
| Motion (cor e contraste) | `threejs-cinematic-skill` (só o princípio: comparar com a referência por medida, não por impressão; virou o `revisar.py tom` e uma seção de `docs/07`; nenhum código copiado) | michaelheina | [michaelheina/threejs-cinematic-skill-for-agents](https://github.com/michaelheina/threejs-cinematic-skill-for-agents) | MIT |
| Motion (traço à mão) | `line-animation` (só a ideia da linha que "ferve", descrita em `docs/04`; nenhum código copiado) | 0reki | [0reki/line-animation](https://github.com/0reki/line-animation) | sem licença declarada (por isso só a técnica, reescrita) |
| Reel falado | `bolo-de-camadas` (cadência, faixas de trabalho e ficha de estilo por segmento, reescritas em `docs/03`) | pcauhi (@cauhi) | [pcauhi/bolo-de-camadas](https://github.com/pcauhi/bolo-de-camadas) | MIT |
| Preparação do bruto | `ffmpeg-skill` (HDR para SDR com `npl=100`, estabilização só se a medida cair, conferência de entrega; reescritos e medidos em `docs/03`) | kajisho5 | [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | MIT |
| Motion (animação em HTML) | `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`, `gsap-utils`, `gsap-react`, `gsap-performance`, `gsap-frameworks` | GreenSock | [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | MIT (a biblioteca GSAP tem licença própria, gratuita inclusive para uso comercial) |
| Motion 3D | `threejs-fundamentals`, `-geometry`, `-materials`, `-lighting`, `-textures`, `-animation`, `-loaders`, `-shaders`, `-postprocessing`, `-interaction` | CloudAI-X | [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) | MIT |
| Motion 3D (integração) | `web3d-integration-patterns` | freshtechbro | [freshtechbro/claudedesignskills](https://github.com/freshtechbro/claudedesignskills) | MIT |
| Render em HTML, motion, áudio, estúdio | `hyperframes`, `hyperframes-core`, `-animation`, `-audio`, `-cli`, `-creative`, `-keyframes`, `-registry`, `-studio` | HeyGen | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 |
| Mídia (trilha, efeito, voz, legenda, recorte) | `media-use` | HeyGen | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 (alguns recursos dependem de conta e de material com licença própria, como efeitos do Pixabay) |
| Efeito sonoro | `lumina-sfx` (efeitos editáveis de gravações CC0, offline; usado direto do original, nada do acervo vem aqui; `docs/06`) | LuminaBench | [LuminaBench/lumina-sfx](https://github.com/LuminaBench/lumina-sfx) | dividida: código MIT; sons pela Lumina Open Game Audio License 1.0 (uso comercial liberado, sem crédito obrigatório, proibido redistribuir o acervo) |
| Motion (retrospectiva do ano) | `wrap-anything` (só a gramática das cenas, reescrita em `docs/04`; nenhum código copiado) | Butter | [Butter-Creatives/wrap-anything](https://github.com/Butter-Creatives/wrap-anything) | MIT |
| Motion (conferência de texto) | `explainer-video` (só o princípio do `readcheck`, que virou o `render.mjs --textos`; reescrito para o nosso motor, nenhum código copiado) | Crazy Mei (@CrazyKaomei) | [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) | MIT |

Se você é autor de uma delas e quer outra forma de crédito, abra uma issue.

## Ferramentas abertas

| Ferramenta | Licença | Uso aqui |
|---|---|---|
| [FFmpeg](https://ffmpeg.org) | LGPL/GPL | montar, cortar, legendar, medir |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | captura por link |
| [gallery-dl](https://codeberg.org/mikf/gallery-dl) | GPL-2.0 | carrossel de imagens |
| [instaloader](https://github.com/instaloader/instaloader) | MIT | salvos da própria conta |
| [openai-whisper](https://github.com/openai/whisper) / [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | transcrição local |
| [Kokoro](https://github.com/hexgrad/kokoro), [Piper](https://github.com/rhasspy/piper), [Chatterbox](https://github.com/resemble-ai/chatterbox) | conferir a licença do código e a dos pesos de cada um | voz local (opcional) |
| Google Chrome / Chromium (headless) | — | render quadro a quadro |

## Fontes incluídas no template

`templates/motion-exemplo/fonts/`: **Anton** (The Anton Project Authors), **Inter** (The Inter Project Authors,
Rasmus Andersson) e **Newsreader** (The Newsreader Project Authors, Production Type), todas sob a
[SIL Open Font License 1.1](templates/motion-exemplo/fonts/OFL.txt).

## O que é nosso

Documentos de [`docs/`](docs/), skills de [`skills/`](skills/), o motor de motion de
[`templates/motion-exemplo/`](templates/motion-exemplo/), [`captura/`](captura/), [`postagens/`](postagens/) e
[`ferramentas/`](ferramentas/): MIT, por Vinicius Campos
([@viniciuscamp0s_](https://www.instagram.com/viniciuscamp0s_/) no Instagram).
