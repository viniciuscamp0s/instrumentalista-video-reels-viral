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
| Motion (animação em HTML) | `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`, `gsap-plugins`, `gsap-utils`, `gsap-react`, `gsap-performance`, `gsap-frameworks` | GreenSock | [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | MIT (a biblioteca GSAP tem licença própria, gratuita inclusive para uso comercial) |
| Motion 3D | `threejs-fundamentals`, `-geometry`, `-materials`, `-lighting`, `-textures`, `-animation`, `-loaders`, `-shaders`, `-postprocessing`, `-interaction` | CloudAI-X | [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) | MIT |
| Motion 3D (integração) | `web3d-integration-patterns` | freshtechbro | [freshtechbro/claudedesignskills](https://github.com/freshtechbro/claudedesignskills) | MIT |
| Render em HTML, motion, áudio, estúdio | `hyperframes`, `hyperframes-core`, `-animation`, `-audio`, `-cli`, `-creative`, `-keyframes`, `-registry`, `-studio` | HeyGen | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 |
| Mídia (trilha, efeito, voz, legenda, recorte) | `media-use` | HeyGen | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 (alguns recursos dependem de conta e de material com licença própria, como efeitos do Pixabay) |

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
