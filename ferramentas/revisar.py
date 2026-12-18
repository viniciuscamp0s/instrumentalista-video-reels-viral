#!/usr/bin/env python3
"""revisar.py — conferências de vídeo, sem abrir editor de vídeo.

Cada subcomando existe porque pegou um defeito real num vídeo real.

  specs   <video>                               duração, tamanho, fps, codec, áudio
  folha   <video> [--fps 1] [--de s --ate s]    folha de quadros (mapa da gravação ou revisão do MP4)
  volume  <audio|video> [--passo 0.5]           volume a cada passo + integrado + pico + alertas
  recorte <video> --t T --caixa x0,y0,x1,y1     recorte ampliado de um quadro (privacidade)
  vaos    <imagem> --y0 --y1                    vãos entre palavras numa linha de texto (borrões)
  pixel   <pasta> --de i0 --ate i1 --x --y      cor de um ponto quadro a quadro (troca de tela exata)
  grade   <imagem>                              quadro com grade numerada (medir toques e campos)
  cor     <imagem> --rgb r,g,b                  caixa dos pixels de uma cor (alvo do fio na logo)
  juntar  <imagens...> --saida X.png            junta PNGs lado a lado para revisar de uma vez
  parados <video> [--limiar 0.35] [--cta 2.5]   tempo congelado (trecho sem movimento) e quadro escuro isolado
                                                (técnica do motion-video-kit, echris6, MIT; reescrita)
  saltos  <video> [--fator 3] [--janela 2]      quadro intruso: 1 ou 2 quadros que diferem dos vizinhos enquanto os
                                                vizinhos são iguais entre si (quadro velho ou de outra cena no render)
                                                (ideia do short_qa do claude-animated-shorts, mromidev, MIT; reescrita)
  ritmo   <video> [--ref <referência>]          batidas visuais por segundo e maior vão sem batida; com --ref, o
                                                intervalo médio contra o da referência (até 20% de diferença)
                                                (princípio do pace.py do contentskills, blotato, MIT, antes AGPL; reescrito)
  decodifica <video> [--tol 0.1]                decodifica o arquivo entregue inteiro e compara a duração da imagem
                                                com a do som (arquivo truncado, pacote corrompido, descompasso no fim)
                                                (princípio do make-the-film, JamesDimachkie, Apache-2.0; reescrito)
  tom     <video|imagem> --ref <referência>     cor e contraste contra a referência modelada: preto, meio, branco,
                                                saturação e o quente/frio das sombras e das luzes
                                                (princípio do threejs-cinematic-skill, michaelheina, MIT; reescrito)

Precisa de ffmpeg/ffprobe no PATH e de Pillow.
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageStat

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(cmd[:4])}…\n{r.stderr[-1500:]}")
    return r


def duracao(arq):
    r = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq])
    return float(r.stdout.strip())


# --------------------------------------------------------------------- specs
def cmd_specs(a):
    r = rodar(["ffprobe", "-v", "error", "-show_entries",
               "format=duration,size,bit_rate:stream=codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels",
               "-of", "json", a.video])
    d = json.loads(r.stdout)
    f = d["format"]
    print(f"{a.video}\n  duração {float(f['duration']):.2f} s · {int(f['size']) / 1048576:.1f} MB · {int(f['bit_rate']) / 1e6:.1f} Mbps")
    for s in d["streams"]:
        if s["codec_type"] == "video":
            print(f"  vídeo  {s['codec_name']} {s.get('profile', '')} {s['width']}×{s['height']} {s['r_frame_rate']} fps {s.get('pix_fmt', '')}")
        elif s["codec_type"] == "audio":
            print(f"  áudio  {s['codec_name']} {s.get('sample_rate')} Hz {s.get('channels')} canais")


# --------------------------------------------------------------------- folha
def cmd_folha(a):
    saida = a.saida or os.path.splitext(a.video)[0] + (f"-folha-{a.de:g}-{a.ate:g}" if a.ate else "-folha") + ".png"
    corte = []
    if a.de:
        corte += ["-ss", str(a.de)]
    if a.ate:
        corte += ["-to", str(a.ate)]
    dur = (a.ate or duracao(a.video)) - (a.de or 0)
    n = max(1, int(dur * a.fps + 0.999))
    linhas = max(1, -(-n // a.colunas))
    rodar(["ffmpeg", "-v", "error", "-y", *corte, "-i", a.video, "-vf",
           f"fps={a.fps},scale={a.largura}:-1,tile={a.colunas}x{linhas}:padding=4:color=black", "-frames:v", "1", saida])
    print(f"{saida}  ({n} quadros, {a.colunas} por linha; quadro k = {a.de or 0:g} s + k/{a.fps:g})")


# -------------------------------------------------------------------- volume
def cmd_volume(a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.arquivo, "-af",
                        "ebur128=peak=true:metadata=1,ametadata=print:key=lavfi.r128.M:file=-", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    momentos, t = [], None
    for linha in r.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", linha)
        if m:
            t = float(m.group(1))
        m = re.search(r"lavfi\.r128\.M=(-?[\d.]+|-inf)", linha)
        if m and t is not None:
            momentos.append((t, float(m.group(1)) if m.group(1) != "-inf" else -120.0))
    integrado = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pico = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    if not momentos:
        sys.exit("não consegui medir: o arquivo tem áudio?")
    dur = duracao(a.arquivo)
    janelas = {}
    for t, m in momentos:
        k = round(int(t / a.passo) * a.passo, 3)
        janelas.setdefault(k, m)
    print(f"{a.arquivo}  ({dur:.1f} s)")
    itens = sorted(janelas.items())
    for i in range(0, len(itens), 8):
        print("  " + " | ".join(f"{k:5.1f}s {v:6.1f}" for k, v in itens[i:i + 8]))
    I = float(integrado[-1]) if integrado else None
    P = float(pico[-1]) if pico else None
    print(f"\n  integrado {I} LUFS · pico {P} dBTP")

    # alertas: os 4 defeitos do primeiro vídeo
    corpo = [v for k, v in itens if 0.2 * dur <= k <= 0.8 * dur and v > -70]
    alertas = []
    if corpo:
        ref = statistics.median(corpo)
        inicio = [v for k, v in itens if 0.4 <= k <= 0.8]
        if inicio and max(inicio) < -35:
            alertas.append(f"começo mudo: {max(inicio):.1f} LUFS no primeiro meio segundo (o Reels não pode começar calado)")
        baixos, grupo = [], []
        for k, v in itens:
            if 0.5 <= k <= dur - 1.3 and v < ref - 8:
                grupo.append(k)
            else:
                if len(grupo) * a.passo >= 1.0:
                    baixos.append((grupo[0], grupo[-1] + a.passo))
                grupo = []
        if len(grupo) * a.passo >= 1.0:
            baixos.append((grupo[0], grupo[-1] + a.passo))
        for x, y in baixos:
            alertas.append(f"trecho baixo {x:.1f}–{y:.1f} s: mais de 8 LU abaixo do corpo ({ref:.1f} LUFS). No celular, soa como silêncio")
        fim = [v for k, v in itens if dur - 4.0 <= k <= dur - 1.3]
        if fim and statistics.median(fim) < ref - 8:
            alertas.append(f"final despenca: {statistics.median(fim):.1f} LUFS contra {ref:.1f} no corpo (o cartão final perde força)")
    if P is not None and P > -1.0:
        alertas.append(f"pico {P} dBTP: acima de -1 (o Instagram pede -1 ou menos)")
    if I is not None and not -16.5 <= I <= -12.0:
        alertas.append(f"integrado {I} LUFS: longe de -14 (o Instagram normaliza em torno disso)")
    print("\n  " + ("\n  ".join("⚠ " + x for x in alertas) if alertas else "OK: nenhum dos 4 defeitos conhecidos"))


# ------------------------------------------------------------------- recorte
def cmd_recorte(a):
    x0, y0, x1, y1 = (int(v) for v in a.caixa.split(","))
    saida = a.saida or os.path.splitext(a.video)[0] + f"-recorte-{a.t:g}.png"
    with tempfile.TemporaryDirectory() as tmp:
        q = os.path.join(tmp, "q.png")
        rodar(["ffmpeg", "-v", "error", "-y", "-ss", str(a.t), "-i", a.video, "-frames:v", "1", q])
        im = Image.open(q).crop((x0, y0, x1, y1))
        im = im.resize((int(im.width * a.zoom), int(im.height * a.zoom)), Image.LANCZOS)
        im.save(saida)
    print(saida)


# ---------------------------------------------------------------------- vaos
def cmd_vaos(a):
    fator = 4
    im = Image.open(a.imagem).convert("L").resize((a.largura * fator, a.altura * fator), Image.LANCZOS)
    x0, x1 = a.x0 * fator, a.x1 * fator
    tinta = [min(im.getpixel((x, y)) for y in range(a.y0 * fator, a.y1 * fator)) < a.limiar for x in range(x0, x1)]
    vaos, x = [], 0
    while x < len(tinta):
        if not tinta[x]:
            ini = x
            while x < len(tinta) and not tinta[x]:
                x += 1
            if (x - ini) / fator >= a.min and ini > 0 and x < len(tinta):
                vaos.append((a.x0 + ini / fator, a.x0 + x / fator))
        x += 1
    print(f"vãos ≥ {a.min} px na faixa y {a.y0}–{a.y1} (px da tela {a.largura}×{a.altura}):")
    for i, (p, q) in enumerate(vaos):
        print(f"  [{p:6.1f} – {q:6.1f}]  largura {q - p:4.1f}")
    print("O vão entre palavras é o mais largo depois da palavra; o borrão começa no meio dele.")


# --------------------------------------------------------------------- pixel
def cmd_pixel(a):
    for i in range(a.de, a.ate + 1):
        arq = os.path.join(a.pasta, f"f_{i:05d}.jpg")
        if not os.path.exists(arq):
            continue
        im = Image.open(arq).convert("RGB").resize((a.largura, a.altura))
        print(f"  {i}  {i / a.fps:7.3f} s  {im.getpixel((a.x, a.y))}")


# --------------------------------------------------------------------- grade
def cmd_grade(a):
    im = Image.open(a.imagem).convert("RGB").resize((a.largura, a.altura))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, a.largura, 16):
        d.line([(x, 0), (x, a.altura)], fill=(255, 0, 0, 110 if x % 64 == 0 else 30))
        if x % 64 == 0:
            d.text((x + 2, 2), str(x), fill=(0, 0, 255, 255))
    for y in range(0, a.altura, 16):
        d.line([(0, y), (a.largura, y)], fill=(255, 0, 0, 110 if y % 64 == 0 else 30))
        if y % 64 == 0:
            d.text((2, y + 2), str(y), fill=(0, 0, 255, 255))
    saida = a.saida or os.path.splitext(a.imagem)[0] + "-grade.png"
    im.save(saida)
    print(saida)


# ----------------------------------------------------------------------- cor
def cmd_cor(a):
    alvo = [int(v) for v in a.rgb.split(",")]
    im = Image.open(a.imagem).convert("RGBA")
    px = im.load()
    xs, ys = [], []
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al > 200 and abs(r - alvo[0]) + abs(g - alvo[1]) + abs(b - alvo[2]) <= a.tol:
                xs.append(x); ys.append(y)
    if not xs:
        sys.exit("nenhum pixel dessa cor (aumente --tol)")
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    print(f"{a.imagem} ({im.width}×{im.height}): caixa x {x0}–{x1}, y {y0}–{y1}")
    print(f"  logoAlvo: {{ cx: {(x0 + x1) / 2:.0f}, cy: {(y0 + y1) / 2:.0f}, r: {max(x1 - x0, y1 - y0) / 2:.0f} }}")


# -------------------------------------------------------------------- juntar
def cmd_juntar(a):
    ims = [Image.open(p).convert("RGB") for p in a.imagens]
    ims = [im.resize((a.largura, int(im.height * a.largura / im.width)), Image.LANCZOS) for im in ims]
    altura = max(im.height for im in ims)
    folha = Image.new("RGB", (a.largura * len(ims) + 4 * (len(ims) - 1), altura), (20, 20, 20))
    for i, im in enumerate(ims):
        folha.paste(im, (i * (a.largura + 4), 0))
    folha.save(a.saida)
    print(a.saida)


# --------------------------------------------------------------------- parados
def _yavg_por_quadro(video, filtro):
    """Roda o ffmpeg com signalstats e devolve [(t, yavg)] na ordem dos quadros."""
    r = rodar(["ffmpeg", "-hide_banner", "-i", video, "-vf",
               filtro + ",signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-an", "-f", "null", "-"])
    pares, t = [], None
    for linha in r.stderr.splitlines():
        m = re.search(r"pts_time:([0-9.]+)", linha)
        if m:
            t = float(m.group(1))
            continue
        m = re.search(r"YAVG=([0-9.]+)", linha)
        if m and t is not None:
            pares.append((t, float(m.group(1))))
            t = None
    return pares


def cmd_parados(a):
    """Tempo congelado: diferença de luma entre amostras seguidas (10 por s) abaixo do limiar.
    Régua: no máximo ~1 s parado a cada 30 s e nenhum trecho acima de 0,6 s, exceto o cartão final.
    Quadro escuro isolado: um quadro, na taxa nativa, muito mais escuro que os vizinhos (clarão ao contrário)."""
    dur = duracao(a.video)
    passo = 1 / a.fps
    difs = _yavg_por_quadro(a.video, f"fps={a.fps:g},scale=320:-1,format=gray,tblend=all_mode=difference")
    trechos, ini, ult = [], None, None
    for t, d in difs:
        if d < a.limiar:
            ini = t if ini is None else ini
            ult = t
        elif ini is not None:
            trechos.append((ini - passo, ult)); ini = None
    if ini is not None:
        trechos.append((ini - passo, ult))
    if len(difs) < dur * a.fps * 0.5:
        sys.exit(f"leitura incompleta do ffmpeg ({len(difs)} amostras para {dur:.1f} s)")
    corpo = [(i, f) for i, f in trechos if i < dur - a.cta]
    total = sum(f - i for i, f in corpo)
    teto = dur / 30
    print(f"{a.video}\n  duração {dur:.2f} s · parado fora do cartão final {total:.1f} s (teto ~{teto:.1f} s) · limiar {a.limiar}")
    longos = []
    for i, f in trechos:
        n = f - i
        no_cta = (i, f) not in corpo
        marca = ""
        if n > 0.6 and not no_cta:
            marca = "  << acima de 0,6 s"; longos.append((i, f))
        elif no_cta:
            marca = "  (cartão final)"
        if n >= 0.3:
            print(f"  {max(i, 0):6.1f} a {f:6.1f} s  ({n:.1f} s){marca}")
    luz = _yavg_por_quadro(a.video, "scale=160:-1,format=gray")
    escuros = [luz[k][0] for k in range(1, len(luz) - 1)
               if luz[k][1] < 24 and luz[k - 1][1] > luz[k][1] + 30 and luz[k + 1][1] > luz[k][1] + 30]
    for t in escuros:
        print(f"  quadro escuro isolado em {t:.3f} s  << conferir")
    alertas = (["parado acima do teto"] if total > teto else []) + \
              ([f"{len(longos)} trecho(s) acima de 0,6 s fora do cartão final"] if longos else []) + \
              ([f"{len(escuros)} quadro(s) escuro(s) isolado(s)"] if escuros else [])
    print("  ALERTA: " + "; ".join(alertas) if alertas else "  ok")


# --------------------------------------------------------------------- saltos
def cmd_saltos(a):
    """Quadro intruso: o trecho k..k+m-1 (m até --janela) entra e sai com diferença acima do piso (fator x a
    mediana, nunca abaixo de --piso) e o quadro antes dele é parecido com o depois (menos da metade das duas).
    Corte seco planejado não acusa (o que vem depois continua diferente do anterior); 1 ou 2 quadros de outra
    cena, ou repetidos de antes, acusam. Diferença = média do |luma| com o
    quadro reduzido a 64 px de largura, na taxa nativa."""
    r = rodar(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
               "-of", "csv=p=0", a.video])
    w0, h0 = (int(x) for x in r.stdout.strip().split(",")[:2])
    w = 64
    h = max(2, round(h0 * w / w0 / 2) * 2)
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"scale={w}:{h},format=gray",
                            "-f", "rawvideo", "-"], capture_output=True).stdout
    n = w * h
    q = [bruto[i:i + n] for i in range(0, len(bruto) - n + 1, n)]
    if len(q) < 3:
        sys.exit("vídeo curto demais ou leitura do ffmpeg falhou")
    dif = lambda x, y: sum(abs(p - r) for p, r in zip(x, y)) / n
    d = [dif(q[k - 1], q[k]) for k in range(1, len(q))]  # d[k-1] = diferença entre os quadros k-1 e k
    med = statistics.median(d)
    piso = max(a.fator * med, a.piso)
    fps = len(q) / duracao(a.video)
    achados, k = [], 1
    while k < len(q) - 1:
        achou = False
        for m in range(1, a.janela + 1):  # trecho intruso de m quadros: k .. k+m-1
            if k + m >= len(q):
                break
            ida, volta = d[k - 1], d[k + m - 1]
            if ida > piso and volta > piso:
                vizinhos = dif(q[k - 1], q[k + m])
                if vizinhos < 0.5 * min(ida, volta):
                    achados.append((k / fps, m, ida, volta, vizinhos)); k += m; achou = True
                    break
        k += 0 if achou else 1
    print(f"{a.video}\n  {len(q)} quadros · mediana da diferença {med:.2f} · piso {piso:.2f}")
    for t, m, ida, volta, viz in achados:
        print(f"  {m} quadro(s) intruso(s) em {t:.3f} s (entra {ida:.1f}, sai {volta:.1f}, vizinhos entre si {viz:.1f})"
              "  << conferir")
    print(f"  ALERTA: {len(achados)} quadro(s) intruso(s)" if achados else "  ok")


# --------------------------------------------------------------------- ritmo
def _batidas(video, fps, piso, sep):
    """Batidas visuais: picos da diferença de luma entre amostras seguidas acima de max(piso, p80), com pelo menos
    `sep` s entre uma e outra (corte, troca de cena, entrada forte de elemento)."""
    difs = _yavg_por_quadro(video, f"fps={fps:g},scale=320:-1,format=gray,tblend=all_mode=difference")
    if len(difs) < 3:
        sys.exit(f"leitura incompleta do ffmpeg em {video}")
    valores = sorted(d for _, d in difs)
    corte = max(piso, valores[int(0.8 * (len(valores) - 1))])
    batidas = []
    for k in range(1, len(difs) - 1):
        t, d = difs[k]
        if d >= corte and d >= difs[k - 1][1] and d >= difs[k + 1][1] and (not batidas or t - batidas[-1] >= sep):
            batidas.append(t)
    return duracao(video), batidas, corte


def _resumo_ritmo(video, dur, batidas):
    vaos = [b - a for a, b in zip([0.0] + batidas, batidas + [dur])]
    media = dur / max(len(batidas), 1)
    print(f"{video}\n  duração {dur:.1f} s · {len(batidas)} batidas · 1 a cada {media:.2f} s · maior vão {max(vaos):.1f} s")
    return media, vaos


def cmd_ritmo(a):
    """Ritmo visual: batidas por segundo, contra a régua (1 a cada 1 a 1,5 s; nenhum vão acima de ~3 s fora do cartão
    final) e, com --ref, contra o vídeo de referência (diferença de até 20% no intervalo médio). Princípio do
    pace.py do contentskills (blotato, MIT desde 03/12/2026, antes AGPL-3.0), reescrito do zero sem código dele."""
    dur, bat, corte = _batidas(a.video, a.fps, a.piso, a.sep)
    media, vaos = _resumo_ritmo(a.video, dur, bat)
    alertas = []
    corpo = [v for v, ini in zip(vaos, [0.0] + bat) if ini < dur - a.cta]
    longos = [v for v in corpo if v > a.vao]
    for v, ini in zip(vaos, [0.0] + bat):
        if v > a.vao and ini < dur - a.cta:
            print(f"  {ini:6.1f} a {ini + v:6.1f} s sem batida ({v:.1f} s)  << conferir")
    if longos:
        alertas.append(f"{len(longos)} vão(s) acima de {a.vao:g} s sem batida")
    if a.ref:
        rdur, rbat, _ = _batidas(a.ref, a.fps, a.piso, a.sep)
        rmedia, _ = _resumo_ritmo(a.ref, rdur, rbat)
        desvio = (media - rmedia) / rmedia
        print(f"  contra a referência: {desvio:+.0%} no intervalo médio ({media:.2f} s contra {rmedia:.2f} s)")
        if abs(desvio) > a.tol:
            alertas.append(("mais lento" if desvio > 0 else "mais picado") + f" que a referência além de {a.tol:.0%}")
    elif not (a.min <= media <= a.max):
        alertas.append(f"intervalo médio fora de {a.min:g} a {a.max:g} s")
    print("  ALERTA: " + "; ".join(alertas) if alertas else "  ok")


# --------------------------------------------------------------------- tom
IMAGENS = (".png", ".jpg", ".jpeg", ".webp")
# (chave, nome, diferença que acusa, se ficou acima da referência, se ficou abaixo)
MEDIDAS_TOM = [
    ("p1", "preto (p1)", 15, "preto lavado: desça o ponto preto", "sombra fechada: abra as sombras"),
    ("p50", "meio (p50)", 25, "imagem mais clara", "imagem mais escura"),
    ("p99", "branco (p99)", 20, "luz mais estourada", "luz apagada: abra os claros"),
    ("sat", "saturação %", 10, "cor mais forte", "cor mais morta"),
    ("frio_sombra", "sombra R-B", 15, "sombra mais quente", "sombra mais fria"),
    ("quente_luz", "luz R-B", 15, "luz mais quente", "luz mais fria"),
]


def medir_tom(imagens):
    """Percentis de luma (0-255), saturação média (%) e R-B médio das sombras e das luzes, no conjunto dos quadros."""
    hist, sat, n = [0] * 256, 0.0, 0
    faixas = {"frio_sombra": [0.0, 0], "quente_luz": [0.0, 0]}
    for im in imagens:
        im = im.convert("RGB")
        luma = im.convert("L")
        h = luma.histogram()
        hist = [x + y for x, y in zip(hist, h)]
        sat += ImageStat.Stat(im.convert("HSV")).sum[1]
        n += im.width * im.height
        for chave, dentro in (("frio_sombra", lambda v: 255 if v < 64 else 0), ("quente_luz", lambda v: 255 if v > 178 else 0)):
            s = ImageStat.Stat(im, luma.point(dentro))
            if s.count[0]:
                faixas[chave][0] += s.sum[0] - s.sum[2]
                faixas[chave][1] += s.count[0]
    r, soma, alvo = {}, 0, [("p1", 0.01), ("p50", 0.50), ("p99", 0.99)]
    for v, q in enumerate(hist):
        soma += q
        while alvo and soma >= alvo[0][1] * n:
            r[alvo.pop(0)[0]] = v
    r["sat"] = sat / n / 2.55
    for chave, (s, q) in faixas.items():
        r[chave] = s / q if q >= 0.005 * n else None   # faixa com menos de 0,5% dos pixels não diz nada
    return r


def comparar_tom(meu, ref):
    """Lista de (nome, meu, ref, aviso ou vazio)."""
    linhas = []
    for chave, nome, tol, acima, abaixo in MEDIDAS_TOM:
        x, y = meu[chave], ref[chave]
        aviso = "" if x is None or y is None or abs(x - y) <= tol else (acima if x > y else abaixo)
        linhas.append((nome, x, y, aviso))
    return linhas


def _quadros_tom(arq, de=0, ate=None):
    if arq.lower().endswith(IMAGENS):
        im = Image.open(arq).convert("RGB")
        im.thumbnail((320, 320))
        return [im]
    with tempfile.TemporaryDirectory() as d:
        corte = (["-ss", str(de)] if de else []) + (["-t", str(ate - de)] if ate else [])
        rodar(["ffmpeg", "-v", "error", "-y", *corte, "-i", arq, "-vf", "fps=2,scale=180:-2", os.path.join(d, "q%05d.png")])
        return [Image.open(os.path.join(d, f)).convert("RGB") for f in sorted(os.listdir(d))]


def cmd_tom(a):
    meus, refs = _quadros_tom(a.video, a.de, a.ate), _quadros_tom(a.ref, a.ref_de, a.ref_ate)
    if not meus or not refs:
        sys.exit("nenhum quadro lido (confira --de/--ate)")
    linhas = comparar_tom(medir_tom(meus), medir_tom(refs))
    print(f"{a.video} ({len(meus)} quadros) contra {a.ref} ({len(refs)} quadros)")
    for nome, x, y, aviso in linhas:
        f = lambda v: "   -" if v is None else f"{v:4.0f}"
        print(f"  {nome:<14} meu {f(x)} · ref {f(y)}{'   <- ' + aviso if aviso else ''}")
    n = sum(1 for l in linhas if l[3])
    print(f"  {n} medida(s) longe da referência" if n else "  cor e contraste dentro da referência")


# --------------------------------------------------------------------- decodifica
def cmd_decodifica(a):
    """O ffprobe lê só o cabeçalho: MP4 truncado ou com pacote corrompido passa no specs e trava no celular.
    Aqui o arquivo entregue é decodificado inteiro (-xerror para no primeiro erro) e a duração da imagem é
    comparada com a do som, que é o descompasso que aparece no fim do vídeo."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", a.video, "-map", "0:v:0", "-map", "0:a:0?",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    alertas = []
    if r.returncode != 0 or r.stderr.strip():
        alertas.append("não decodifica limpo: " + (r.stderr.strip().splitlines() or ["código " + str(r.returncode)])[-1][:300])
    d = json.loads(rodar(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration:format=duration",
                          "-of", "json", a.video]).stdout)
    dur = {s["codec_type"]: float(s["duration"]) for s in d["streams"] if s.get("duration") not in (None, "N/A")}
    v, au = dur.get("video"), dur.get("audio")
    print(f"{a.video}\n  imagem {v if v is None else round(v, 3)} s · som {au if au is None else round(au, 3)} s")
    if v is None:
        alertas.append("sem faixa de imagem")
    if au is None:
        alertas.append("sem faixa de som (se o vídeo devia ter som, falhou)")
    elif v is not None and abs(v - au) > a.tol:
        alertas.append(f"imagem e som diferem {abs(v - au):.2f} s (tolerância {a.tol:g} s)")
    print("  ALERTA: " + "; ".join(alertas) if alertas else "  ok: decodifica inteiro, imagem e som do mesmo tamanho")
    if alertas:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("specs"); x.add_argument("video")
    x = s.add_parser("folha"); x.add_argument("video"); x.add_argument("--fps", type=float, default=1)
    x.add_argument("--de", type=float, default=0); x.add_argument("--ate", type=float, default=None)
    x.add_argument("--largura", type=int, default=216); x.add_argument("--colunas", type=int, default=12); x.add_argument("--saida")
    x = s.add_parser("volume"); x.add_argument("arquivo"); x.add_argument("--passo", type=float, default=0.5)
    x = s.add_parser("recorte"); x.add_argument("video"); x.add_argument("--t", type=float, required=True)
    x.add_argument("--caixa", required=True); x.add_argument("--zoom", type=float, default=2); x.add_argument("--saida")
    x = s.add_parser("vaos"); x.add_argument("imagem"); x.add_argument("--y0", type=int, required=True); x.add_argument("--y1", type=int, required=True)
    x.add_argument("--x0", type=int, default=55); x.add_argument("--x1", type=int, default=200)
    x.add_argument("--largura", type=int, default=384); x.add_argument("--altura", type=int, default=832)
    x.add_argument("--limiar", type=int, default=150); x.add_argument("--min", type=float, default=1.5)
    x = s.add_parser("pixel"); x.add_argument("pasta"); x.add_argument("--de", type=int, required=True); x.add_argument("--ate", type=int, required=True)
    x.add_argument("--x", type=int, required=True); x.add_argument("--y", type=int, required=True)
    x.add_argument("--largura", type=int, default=384); x.add_argument("--altura", type=int, default=832); x.add_argument("--fps", type=float, default=30)
    x = s.add_parser("grade"); x.add_argument("imagem"); x.add_argument("--largura", type=int, default=384)
    x.add_argument("--altura", type=int, default=832); x.add_argument("--saida")
    x = s.add_parser("cor"); x.add_argument("imagem"); x.add_argument("--rgb", required=True); x.add_argument("--tol", type=int, default=90)
    x = s.add_parser("juntar"); x.add_argument("imagens", nargs="+"); x.add_argument("--largura", type=int, default=300)
    x.add_argument("--saida", required=True)
    x = s.add_parser("parados"); x.add_argument("video"); x.add_argument("--limiar", type=float, default=0.35)
    x.add_argument("--fps", type=float, default=10); x.add_argument("--cta", type=float, default=2.5)
    x = s.add_parser("saltos"); x.add_argument("video"); x.add_argument("--fator", type=float, default=3)
    x.add_argument("--piso", type=float, default=6); x.add_argument("--janela", type=int, default=2)
    x = s.add_parser("ritmo"); x.add_argument("video"); x.add_argument("--ref")
    x.add_argument("--fps", type=float, default=10); x.add_argument("--piso", type=float, default=2.0)
    x.add_argument("--sep", type=float, default=0.5); x.add_argument("--vao", type=float, default=3.0)
    x.add_argument("--min", type=float, default=1.0); x.add_argument("--max", type=float, default=1.5)
    x.add_argument("--tol", type=float, default=0.2); x.add_argument("--cta", type=float, default=2.5)
    x = s.add_parser("tom"); x.add_argument("video"); x.add_argument("--ref", required=True)
    x.add_argument("--de", type=float, default=0); x.add_argument("--ate", type=float)
    x.add_argument("--ref-de", type=float, default=0); x.add_argument("--ref-ate", type=float)
    x = s.add_parser("decodifica"); x.add_argument("video"); x.add_argument("--tol", type=float, default=0.1)
    a = p.parse_args()
    {"specs": cmd_specs, "folha": cmd_folha, "volume": cmd_volume, "recorte": cmd_recorte, "vaos": cmd_vaos,
     "pixel": cmd_pixel, "grade": cmd_grade, "cor": cmd_cor, "juntar": cmd_juntar, "parados": cmd_parados,
     "saltos": cmd_saltos, "ritmo": cmd_ritmo, "decodifica": cmd_decodifica, "tom": cmd_tom}[a.cmd](a)


if __name__ == "__main__":
    main()
