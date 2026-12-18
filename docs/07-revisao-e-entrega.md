# Revisão e entrega

> Revise o **MP4**, não a prévia. Os defeitos aparecem no arquivo final, ampliado, quadro a quadro.

## Texto sobre texto: a máquina aponta, o olho decide

**Comece por `node render.mjs --textos`** (no template de motion), que diz quais quadros olhar em vez de você
adivinhar: mede a caixa de cada texto a cada 0,1 s do vídeo inteiro (cerca de 5 s para um vídeo de 30 s, sem IA),
lista os momentos em que um texto cai sobre outro ou fica cortado pela borda e já dá o comando `--quadros` pronto.

- É lista para olhar, não reprovação: texto de cena já coberta por outra também aparece. Olhe os quadros indicados
  um a um.
- Ele não mede texto desenhado em canvas auxiliar nem dentro do 3D (o resumo diz quantos ficaram de fora): as viradas
  com esse tipo de texto seguem no olho.
- Caso real: em 3 motions já revisados, 4 momentos acusados e 1 defeito de verdade (a frase seguinte entrava por cima
  da anterior) que tinha passado na revisão.
- `--passo` muda o intervalo da medida (padrão 0,1 s); `--ate` limita a um trecho do começo.

*(Princípio do `readcheck` do [explainer-video](https://github.com/doorlessai/explainer-video), MIT; reescrito para
este motor.)*

## As conferências (sem abrir editor)

`ferramentas/revisar.py` (Python 3 + Pillow + FFmpeg):

| Comando | Para quê |
|---|---|
| `python ferramentas/revisar.py specs final.mp4` | duração, tamanho, fps, codec, áudio |
| `python ferramentas/revisar.py folha final.mp4 --fps 1` | folha de quadros do vídeo inteiro (inclusive o fim) |
| `python ferramentas/revisar.py folha final.mp4 --fps 8 --de 10 --ate 14` | instante exato de um trecho |
| `python ferramentas/revisar.py volume final.mp4 --passo 0.5` | volume a cada meio segundo, integrado, pico e alertas |
| `python ferramentas/revisar.py recorte final.mp4 --t 12.3 --caixa 0,800,1080,1100` | ampliar um pedaço (dado pessoal borrado?) |
| `python ferramentas/revisar.py parados final.mp4` | tempo congelado (trecho sem movimento) e quadro escuro solto numa troca de cena |
| `python ferramentas/revisar.py saltos final.mp4` | 1 ou 2 quadros intrusos (quadro velho ou de outra cena que o render pôs fora do lugar) |
| `python ferramentas/revisar.py ritmo final.mp4 --ref referencia.mp4` | batidas visuais contra o vídeo de referência que o modelo copia, e vãos sem batida |
| `python ferramentas/revisar.py tom final.mp4 --ref referencia.mp4` | cor e contraste contra a referência modelada (vale para imagem também) |
| `python ferramentas/revisar.py decodifica final.mp4` | decodifica o arquivo entregue inteiro e compara a duração da imagem com a do som |
| `python ferramentas/revisar.py grade quadro.png` | grade numerada para medir posição de toque, texto, borrão |

No template de motion: `node render.mjs --quadros 1,5.2,11` (PNGs soltos) `--textos` (texto sobreposto ou
cortado) e `--guia` (desenha as faixas que a interface do Reels cobre).

`parados` mede o que o olho não pega numa folha de 1 quadro por segundo: trecho sem movimento (no máximo ~1 s
parado a cada 30 s, nenhum acima de 0,6 s fora do cartão final) e um quadro solto muito mais escuro que os vizinhos
(piscada preta numa troca de cena). Num caso real do motion-video-kit, 10 de 36 s estavam congelados e nenhuma
conferência de quem construiu acusou. Ajustes: `--limiar` (sensibilidade, padrão 0.35), `--cta` (segundos do cartão
final que podem ficar parados, padrão 2.5).

`tom` troca o "parece mais lavado que a referência" por número: preto (p1), meio (p50), branco (p99), saturação e o
quente ou frio das sombras e das luzes, do seu vídeo ou arte contra a referência, e diz só o que está longe. **Compare
cena do mesmo tipo** (dia com dia, sem cartão nem tela de impacto) com `--de/--ate` e `--ref-de/--ref-ate`: a noite da
referência puxa o meio para baixo e acusa à toa. O que fazer com o aviso: preto lavado pede ponto preto mais baixo,
nunca mais contraste geral; tudo amarelado pede calor só nas luzes com sombra fria, nunca filtro quente na imagem
inteira; ao fechar a sombra, confira de novo o meio, que afunda junto. É indicação para olhar, não reprovação: a cor da
marca pode afastar a medida de propósito. No teste, 4 vídeos 3D contra um reel modelado levaram cerca de 10 s por
comparação, e um deles saiu com a sombra fechada (preto 4 contra 20, dia com dia). As tolerâncias vêm da variação entre
as duas metades de 4 reels da referência. *(Princípio do
[threejs-cinematic-skill](https://github.com/michaelheina/threejs-cinematic-skill-for-agents), MIT, reescrito sem código
dele. Para cena 3D realista, com nuvem, céu e lente de cinema, leia as `references/` dele antes de construir.)*

`saltos` acha o quadro que o render pôs fora do lugar: ele entra e sai com diferença grande e o quadro de antes é
igual ao de depois. Corte seco não acusa (o que vem depois continua diferente do anterior); clarão planejado que volta
à mesma cena acusa, então confira o tempo apontado contra o roteiro antes de mexer. No teste, acusou um intruso de
2 quadros num vídeo sintético e ficou calado num corte seco e em 5 reels reais já publicados, em cerca de 2 s por
vídeo. Ajustes: `--fator` (quantas vezes a diferença mediana conta como salto, padrão 3), `--piso` (diferença mínima,
padrão 6) e `--janela` (tamanho máximo do intruso em quadros, padrão 2).

`ritmo` conta as batidas visuais (corte, troca de cena, entrada forte de elemento: picos da diferença de luma a 10
amostras por segundo, no mínimo 0,5 s entre uma e outra), mostra cada vão de mais de 3 s sem batida fora do cartão
final e, com `--ref`, compara o intervalo médio com o do vídeo de referência que o modelo copia: mais de 20% de
diferença acusa (mais lento ou mais picado que a referência). O uso principal é com `--ref`; sem ela, a régua de 1
batida a cada 1 a 1,5 s é a do autor do princípio, não medida por nós: leia como indicação. Palavra que entra digitada
não conta como batida, de propósito. No teste, num post vertical em motion, acusou as duas telas de texto paradas por
3,3 s, conferidas numa folha de 2 quadros por segundo; cerca de 2,5 s por vídeo. Ajustes: `--tol` (diferença aceita
contra a referência, padrão 0.2), `--vao` (vão máximo em segundos, 3), `--min` e `--max` (faixa sem referência),
`--sep` (distância mínima entre batidas), `--piso` (diferença mínima de luma) e `--cta` (cartão final, 2.5).
*(Princípio do `pace.py` do [contentskills](https://github.com/blotato/contentskills), MIT desde 03/12/2026 (antes AGPL-3.0), reescrito
do zero sem código dele.)*

`decodifica` roda no arquivo que vai ser entregue (o principal **e** o leve), nunca no intermediário. O `specs` lê só o
cabeçalho: num teste nosso, um MP4 cortado a 60% do tamanho passou nele com a duração cheia (7,31 s) e só o
`decodifica` acusou; dois reels reais saíram limpos. Ele para no primeiro erro de leitura, acusa vídeo sem faixa de
som e diferença acima de `--tol` (padrão 0,1 s) entre imagem e som, e sai com código 1 quando há alerta.
*(Princípio do [make-the-film](https://github.com/JamesDimachkie/make-the-film), Apache-2.0, reescrito sem código
dele.)*

## Som: afirme só o que foi medido

O som também se mede no **arquivo entregue**, nunca no WAV de origem: o AAC codificado pode passar do pico do WAV.
Quem revisa é uma IA que não ouve: o que saiu medido (volume, pico, som caindo no evento da tela) pode ser afirmado na
entrega; equilíbrio e sensação vão escritos como "não ouvidos por mim", para uma pessoa ouvir.

## Juiz independente, antes de mostrar a quem aprova

Quem construiu não julga o próprio vídeo. Depois das conferências acima, um **subagente novo** (um modelo que lê
imagem; nunca a mesma sessão que construiu) recebe só:

- o caminho do MP4 (ele extrai os quadros sozinho, nunca os que você escolheu);
- o pedido e as palavras de quem pediu, literais, e a régua da marca (texto aprovado, logo, cores);
- o relatório do juiz anterior, quando for rodada de verificação.

Nunca recebe o seu raciocínio nem a lista do que você acha que consertou. Prompt-base:

```
Você é juiz independente de um vídeo em motion; você NÃO o construiu. Julgue pixels e áudio medidos, não intenção.
Vídeo: <caminho> (<duração> s, 1080x1920). Pedido e palavras de quem pediu: <literal>. Régua da marca: <texto, logo, cores>.
Método: python ferramentas/revisar.py folha <vídeo> --fps 5, mais folhas a 30 fps de 0,5 s em volta de cada troca
de cena (<tempos>); revisar.py parados, revisar.py saltos, revisar.py ritmo (com --ref quando houver referência), revisar.py volume e revisar.py decodifica.
Procure: texto sobre texto em QUALQUER quadro de transição (não só nos assentados); título que se emenda com outro no
deslize; rótulo que contradiz o número; quadro 0 que não é composição pronta; área morta; peça que ocupa menos de
60% do quadro no momento de destaque; mais de 2 alvos de leitura ao mesmo tempo; som que não cai no evento da tela;
objeto que se lê como outra coisa no tamanho do celular (forma, cor ou símbolo que lembra algo ruim, bandeira ou
marca de terceiro, objeto colado na lente que vira mancha, objeto cortado na borda que vira bolha sem forma).
Relatório (até 500 palavras): defeitos por gravidade, com tempo e região da tela; as 3 correções de maior valor.
<Na verificação:> para cada item do relatório anterior: CORRIGIDO / PARCIAL / AINDA LÁ, mais os defeitos novos;
feche com ENTREGAR ou MAIS UMA PASSADA (no máximo 3 correções).
```

Pare de rodar quando o juiz disser ENTREGAR, quando o que sobra é cosmético ou sub-quadro, ou quando quem aprova
mandar parar; nunca por número fixo de rodadas. Correção costuma criar defeito novo, por isso a verificação é sempre
um juiz novo. *(Método "Gauntlet" do [motion-video-kit](https://github.com/echris6/motion-video-kit), MIT, reescrito
com as ferramentas deste repositório. O `saltos` e o item do objeto que se lê como outra coisa vêm do `short_qa.py` e
das armadilhas de leitura do [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts), MIT,
reescritos.)*

## Checklist antes de dizer pronto

- [ ] Rosto e cabeça inteiros em todo quadro; nenhum texto sobre o rosto.
- [ ] Quadro 0 não está vazio; gancho nos 3 primeiros segundos.
- [ ] Cada texto fica o tempo de leitura (~0,3 s por palavra + 0,5 s).
- [ ] Nada importante nas faixas da interface.
- [ ] Nenhum texto duplicado na tela; nenhuma sobreposição nas viradas.
- [ ] Número na tela só se a fala disse e se tem fonte.
- [ ] Fecho com a logo oficial (proporção certa, tamanho legível) e a ação final.
- [ ] Nenhum dado pessoal legível (conferido ampliado).
- [ ] Volume: ~-14 LUFS, pico < -1 dBTP, começo não mudo, fim não despenca.
- [ ] Fala aberta sem música por cima; música só livre ou da biblioteca da plataforma.
- [ ] Ouviu o fim do arquivo.
- [ ] Sem tempo congelado nem quadro escuro solto (`revisar.py parados`), sem quadro intruso (`revisar.py saltos`),
  ritmo de batidas dentro de 20% da referência modelada (`revisar.py ritmo --ref`), cor e contraste conferidos contra
  ela (`revisar.py tom --ref`);
  em motion, juiz independente com ENTREGAR.
- [ ] Capa gerada ao lado do vídeo (imagem real, título curto, logo, tudo entre y 240 e 1680), conferida aberta.
- [ ] Specs: 1080×1920, 30 fps, áudio presente, duração dentro do limite do canal.
- [ ] Áudio recodificado antes do envio.
- [ ] Principal e leve decodificam inteiros, com imagem e som da mesma duração (`revisar.py decodifica`).
- [ ] A mensagem de entrega afirma do som só o que foi medido; o resto vai como "não ouvido por mim".
- [ ] Os itens de [`05-erros-que-ja-cometemos.md`](05-erros-que-ja-cometemos.md) que se aplicam a este formato.

## Prova antes do lote

Uma peça de prova (8 a 12 s) revisada por quem aprova antes de produzir as variações. Sem modelo aprovado, 4
provas de direção de arte bem diferentes. Lote produzido antes da primeira revisão é lote no lixo.

## Entrega

Principal 1080×1920 (CRF 16) + versão leve 720×1280, numa pasta com o nome do vídeo. Entrega a cliente nunca de
madrugada (00h–06h): agende.
