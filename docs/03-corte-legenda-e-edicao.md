# Corte, legenda e edição de vídeo gravado

> Vídeo filmado (depoimento, bastidor, aula, reel falado). Motion feito do zero está em
> [`04-motion-e-templates.md`](04-motion-e-templates.md).

## Ordem de trabalho

1. **Preparar** — normalize antes de editar: SDR, 1080×1920, 30 fps, orientação correta, e estabilize só se medir
   melhora (detalhe em [Preparar o bruto](#preparar-o-bruto-antes-de-editar), abaixo).
   ```bash
   ffmpeg -i bruto.mov -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -c:a aac preparado.mp4
   ```
2. **Transcrever** — whisper local, com tempo por palavra:
   ```bash
   whisper preparado.mp4 --model small --language pt --word_timestamps True --output_format all
   ```
3. **Cortar silêncio** — sem IA, pela transcrição ou por `silencedetect`: vãos acima de 0,9 s viram 0,22 s; em
   reel falado, pausas acima de 0,45 s viram 0,15 s. Frase regravada: fica só a última tomada.
4. **Ouvir o arquivo inteiro** — inclusive o fim (conversa fora de cena, palavrão).
5. **Enquadrar** — meça a cabeça com detector de rosto local (MediaPipe, OpenCV) e calcule zoom e recorte a partir
   da medida. Nunca corte rosto nem cabeça.
6. **Legendar** — dinâmica, palavra a palavra (ver abaixo), fora das faixas da interface e nunca sobre o rosto.
7. **Gancho e impacto** — frase mais forte no primeiro segundo; um take de impacto no máximo.
8. **B-roll** — da atividade real; gerado por IA só quando faltar cena, sem texto, sem logo e sem pessoas.
9. **Som** — ~-14 LUFS, pico abaixo de -1 dBTP; fala aberta sem música por cima.
10. **Fecho** — logo oficial (nunca o nome escrito) e a ação final.
11. **Revisar o MP4** — folha de quadros do arquivo final, specs e volume (`ferramentas/revisar.py`).

## Preparar o bruto antes de editar

1. **HDR de celular vira SDR antes de tudo.** Celulares recentes gravam em HDR (HLG ou PQ); reencodado sem conversão,
   o vídeo sai lavado e sem cor nas redes. Confira sempre:
   ```bash
   ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 bruto.mp4
   ```
   Se sair `arib-std-b67` (HLG) ou `smpte2084` (PQ), converta primeiro (no PQ, troque `tin=arib-std-b67` por
   `tin=smpte2084` e use `peak` = nits do master / 100; no HLG, 10):
   ```bash
   ffmpeg -i bruto.mp4 -vf "zscale=tin=arib-std-b67:pin=bt2020:min=bt2020nc:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0:peak=10,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 18 -c:a copy bruto-sdr.mp4
   ```
   `npl=100` é a correção que importa: com outro valor nada chega ao branco do SDR. Medido num clipe HLG sintético, a
   cor volta (saturação de 1,5 para 2,2); a luminância só se confere com bruto HDR real: no primeiro que chegar, ponha
   um quadro lado a lado com o original antes de seguir.
2. **Estabilizar só quando o tremor for da mão, e só se a medida cair.** Panorâmica intencional piora: num vídeo real
   de vistoria (tremor de 1,3 px por quadro) a estabilização aumentou o tremor medido. Quando o bruto treme, o que
   funcionou no FFmpeg 8.1 foi o `deshake` (tremor de mão simulado: diferença quadro a quadro de 13,7 para 10,1, com o
   original em 8,8); o `vidstab` de dois passes não reduziu o tremor em nenhum dos testes, com nenhum ajuste.
   ```bash
   ffmpeg -i bruto.mp4 -vf "deshake=rx=32:ry=32" -c:v libx264 -crf 18 -c:a copy bruto-estavel.mp4
   # a medida, antes e depois (menor = mais estável); só fica a versão que baixou
   ffmpeg -i X.mp4 -vf "scale=640:-2,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=d.txt" -f null -
   ```
3. **Conferência de entrega do Reels:** nada de texto, legenda ou logo nas faixas que a interface cobre (13% do topo,
   22% de baixo, 6% da esquerda e 17% da direita), SDR, cerca de −14 LUFS com pico abaixo de −1 dBTP.

*(Princípios do [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill), MIT, reescritos e medidos aqui, sem
instalar a ferramenta.)*

## Legenda dinâmica

- Grupos de até 3 palavras, pop na entrada, a palavra falada acende.
- Palavra de ênfase (número, dinheiro, termo-chave) troca de fonte e cresce, com zoom curto.
- Corpo medido contra a referência (ex.: condensada ~54 px; ênfase ~90 px num quadro 1080×1920).
- Contraste garantido: placa ou sombra, conferido sobre fundo claro.
- Fora das faixas que a plataforma cobre: topo até 250 px, rodapé a partir de 1536 px, coluna direita (x > 950,
  y entre 1100 e 1700).
- Nunca duas cópias do mesmo texto na tela; nunca texto sobre o rosto.

Legenda simples queimada pelo FFmpeg (a partir do `.srt` do whisper):

```bash
ffmpeg -i video.mp4 -vf "subtitles=video.srt:force_style='FontName=Inter,FontSize=16,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=420'" -c:a copy legendado.mp4
```

Para legenda palavra a palavra com animação, desenhe em código (canvas, HTML) a partir dos tempos por palavra do
whisper, renderize em PNG com alfa e componha no FFmpeg (ver "Composição", abaixo).

## Tela dividida

- Painel de cima: b-roll com véu na cor escura da marca, motion e título por cima.
- Painel de baixo: a pessoa, com a cabeça inteira (medida, nunca no olho), abaixo da legenda.
- Quando o fundo é o argumento, o take vai inteiro num cartão arredondado com borda fina.
- Selfie muito de perto: vídeo a ~88% sobre ele mesmo desfocado, título no topo.

## Composição (pessoa + gráficos)

- **Nunca** renderize a pessoa dentro da página de gráficos: fica 10× mais lento.
- Gráficos em sequência PNG com alfa → `.mov` qtrle → overlay no FFmpeg.
- Dois passes: base + pessoa; depois frente + áudio.
- Áudio com `-af` fora do grafo de vídeo (num grafo único o áudio já saiu 1,8 s mais curto).

```bash
ffmpeg -framerate 30 -i graficos/%05d.png -c:v qtrle graficos.mov
ffmpeg -i base.mp4 -i pessoa.mp4 -filter_complex "[0][1]overlay=0:820" -c:v libx264 -crf 16 -an passo1.mp4
ffmpeg -i passo1.mp4 -i graficos.mov -i voz.wav -filter_complex "[0][1]overlay" -map 2:a -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -af "loudnorm=I=-14:TP=-1.5" -movflags +faststart final.mp4
```

## Reel falado (pessoa falando para a câmera, com gráficos)

- **O visual chega uns 4 quadros antes da palavra que o nomeia** (o olho precisa chegar antes do ouvido). Casar no
  início exato da palavra parece atrasado.
- **Cadência:** um visual novo a cada 2–3 s; o formato do rosto (cartão, faixa, janela lateral, bolha, tela cheia) ou
  o fundo muda a cada ~5 s, sempre quando o assunto muda e nunca no meio de uma palavra.
- **Faixas de trabalho no 1080×1920:** gráficos em y 250–800, rosto em y 820–1300, legenda em y ~1360–1480, margens
  laterais de 90 px ou mais; tudo fica acima da faixa de 1536.
- **Som de teclado só enquanto o texto se digita**, com a mesma duração; se a pessoa está falando aquele texto, sem
  teclado.
- **Segmento novo ganha uma ficha de estilo antes da primeira edição**, com estas linhas: cores e fontes (da marca,
  nunca chutadas), fundo (de onde a pessoa fala), dois ou três formatos de rosto e quando trocar, um gráfico por tipo
  de frase (apresentação, explicação, número, erro comum, convite), legenda (faixa e cor da palavra ativa), um exemplo
  de cada efeito (texto que se mexe, forma que vira outra, câmera, 3D, rastro) com a cara do segmento, e o que nunca
  se inventa ali (preço, prazo, resultado, laudo). A ficha se mostra com 2 ou 3 quadros de teste antes do vídeo
  inteiro.
- *(Trazido do [bolo-de-camadas](https://github.com/pcauhi/bolo-de-camadas), MIT, reescrito. O resto dele (as 5
  camadas, a tabela de cenas aprovada antes do código, quadros de teste antes do render, efeito sonoro em cada
  movimento, honestidade de dado) já estava neste método.)*

## Capa de todo vídeo

Todo vídeo que sai para alguém leva capa própria, gerada junto e usada como capa do Reel na hora de postar. Sem ela, a
grade do perfil fica com um quadro qualquer do vídeo.

- Imagem **real** (foto do trabalho ou quadro do próprio vídeo), nunca cena gerada por IA; o assunto inteiro e nítido.
- Título de 2 a 4 linhas curtas, em palavra de senso comum, caixa alta, uma linha na cor clara da marca.
- Local com pino quando houver; logo oficial clara no alto; degradê escuro só onde há texto.
- Tudo dentro da faixa que a grade do perfil mostra (y 240 a 1680 em 1080×1920).
- Sem emoji e sem dado inventado. Entrega em PNG e JPEG ao lado do vídeo (`<vídeo> - capa.jpg`).

```bash
python ferramentas/capa.py --imagem "video.mp4@4.2" --saida "video - capa.png" \
  --linhas "PROJETO|FINALIZADO|HOJE" --destaque 3 --cor "#46C98C" --logo logo-clara.png --local "Bairro · Cidade"
```

## Entrega

| Versão | Tamanho | Qualidade |
|---|---|---|
| Principal | 1080×1920, 30 fps | H.264 CRF 16 (~8 Mbps), AAC 192k |
| Leve | 720×1280 | ~1 Mbps |
| Feed | 1080×1350 | igual à principal |

Antes de publicar: recodifique o áudio (envio com áudio copiado do render já foi recusado de forma intermitente) e
confira duração, fps e áudio com `python ferramentas/revisar.py specs final.mp4`.

Checklist completo: [`05-erros-que-ja-cometemos.md`](05-erros-que-ja-cometemos.md).
