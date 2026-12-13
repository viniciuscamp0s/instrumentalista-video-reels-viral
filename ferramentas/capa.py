"""Capa de vídeo (cover do Reel) gerada a partir de imagem real.

Régua: foto ou quadro do próprio vídeo (nunca cena gerada por IA), assunto inteiro e nítido, título de 2 a 4 linhas
curtas em caixa alta, cada linha no maior tamanho que cabe na largura, uma linha na cor da marca, local com pino quando
houver, logo oficial clara no alto, tudo dentro da faixa que a grade do perfil mostra (3:4 central, y 240 a 1680) sobre
degradê escuro só onde há texto. Sem emoji, sem enfeite, sem dado inventado.

Uso (precisa de Pillow; ffmpeg quando a imagem vem de um vídeo):
  python ferramentas/capa.py --imagem <foto.jpg | video.mp4@segundos> --saida <capa.png>
     --linhas "PROJETO|FINALIZADO|HOJE" --destaque 3 --cor "#46C98C" --logo <logo-clara.png>
     [--local "BAIRRO · CIDADE"] [--foco 0.5,0.4] [--alvo-y 640] [--zoom 1.15] [--escuro "#0A0A0A"]
     [--fonte-titulo <ttf>] [--fonte-local <ttf>]
`--foco` é o ponto da imagem (fração) que vai para o centro horizontal e para `--alvo-y`. Sai o arquivo pedido e um
JPEG `.jpg` ao lado. Nome sugerido: `<vídeo> - capa.jpg`, na mesma pasta do vídeo.
"""
import argparse, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FAIXA = (240, 1680)
MARGEM = 70
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "..", "templates", "motion-exemplo", "fonts")
TITULO = os.path.join(FONTES, "Anton-Regular.ttf")  # OFL; troque por --fonte-titulo
LOCAL = TITULO


def hexa(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def carregar(origem):
    if "@" in origem and origem.lower().split("@")[0].endswith((".mp4", ".mov")):
        video, t = origem.rsplit("@", 1)
        tmp = os.path.join(tempfile.mkdtemp(), "q.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1", tmp], check=True)
        return Image.open(tmp).convert("RGB")
    return Image.open(origem).convert("RGB")


def base(img, foco, alvo_y, zoom):
    s = max(W / img.width, H / img.height) * zoom
    im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    ox = min(0, max(W - im.width, round(W / 2 - foco[0] * im.width)))
    oy = min(0, max(H - im.height, round(alvo_y - foco[1] * im.height)))
    tela = Image.new("RGB", (W, H))
    tela.paste(im, (ox, oy))
    return tela


def anton(tam):
    return ImageFont.truetype(TITULO, tam)


def caber(texto, largura, maximo=260):
    tam = maximo
    while tam > 40:
        f = anton(tam)
        x0, y0, x1, y1 = f.getbbox(texto)
        if x1 - x0 <= largura:
            return f, (x0, y0, x1, y1)
        tam -= 2
    f = anton(tam)
    return f, f.getbbox(texto)


def degrade(tela, y_ini, escuro, topo=0):
    """Escurece de y_ini até o fim (0 a 88%), o alto até `topo` (onde fica a logo) e uma vinheta leve nas bordas."""
    camada = Image.new("RGBA", (W, H), escuro + (0,))
    px = camada.load()
    for y in range(H):
        if y < y_ini:
            a = 0.0
        else:
            t = min(1.0, (y - y_ini) / 520)
            a = 0.88 * (t * t * (3 - 2 * t))
        if topo and y < topo:
            t = 1 - y / topo
            a = max(a, 0.82 * (t * t * (3 - 2 * t)))
        for x in range(W):
            px[x, y] = escuro + (round(a * 255),)
    tela = Image.alpha_composite(tela.convert("RGBA"), camada)
    vin = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vin).ellipse((-W * 0.35, -H * 0.15, W * 1.35, H * 1.15), fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(180))
    preto = Image.new("RGBA", (W, H), escuro + (255,))
    mascara = vin.point(lambda v: round((255 - v) * 0.55))
    return Image.composite(preto, tela, mascara)


def sombra_texto(tela, xy, texto, fonte, cor, raio=18, alfa=150):
    sombra = Image.new("RGBA", tela.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).text((xy[0], xy[1] + 8), texto, font=fonte, fill=(0, 0, 0, alfa))
    sombra = sombra.filter(ImageFilter.GaussianBlur(raio))
    tela.alpha_composite(sombra)
    ImageDraw.Draw(tela).text(xy, texto, font=fonte, fill=cor)


def main():
    global TITULO, LOCAL
    ap = argparse.ArgumentParser()
    ap.add_argument("--imagem", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--linhas", required=True)
    ap.add_argument("--destaque", type=int, default=0, help="número da linha na cor da marca (1 = primeira; 0 = nenhuma)")
    ap.add_argument("--cor", required=True)
    ap.add_argument("--logo", required=True)
    ap.add_argument("--local", default="")
    ap.add_argument("--foco", default="0.5,0.4")
    ap.add_argument("--alvo-y", type=int, default=640)
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--escuro", default="#0A0A0A")
    ap.add_argument("--largura-logo", type=int, default=230)
    ap.add_argument("--tam-max", type=int, default=260, help="teto do corpo do título (px)")
    ap.add_argument("--fonte-titulo", default=os.path.join(FONTES, "Anton-Regular.ttf"))
    ap.add_argument("--fonte-local", default="")
    a = ap.parse_args()
    TITULO = a.fonte_titulo
    LOCAL = a.fonte_local or TITULO

    if any(ord(c) > 0x2FFF for c in a.linhas + a.local):
        sys.exit("capa sem emoji (régua de criativo)")
    cor, escuro = hexa(a.cor), hexa(a.escuro)
    foco = tuple(float(v) for v in a.foco.split(","))
    linhas = [l.strip().upper() for l in a.linhas.split("|") if l.strip()]
    larg = W - 2 * MARGEM

    # bloco de texto, de baixo para cima, terminando dentro da faixa 3:4
    fundo_bloco = FAIXA[1] - 40
    pecas = []
    y = fundo_bloco
    if a.local:
        fl = ImageFont.truetype(LOCAL, 34)
        txt = " ".join(a.local.upper())
        x0, y0, x1, y1 = fl.getbbox(txt)
        alt = 64
        y -= alt
        pecas.append(("local", txt, fl, y, alt, x1 - x0))
        y -= 34
    medidas = [caber(l, larg, a.tam_max) for l in linhas]
    gap = 14
    for k in range(len(linhas) - 1, -1, -1):
        f, (x0, y0, x1, y1) = medidas[k]
        alt = y1 - y0
        y -= alt
        pecas.append(("linha", linhas[k], f, y - y0, alt, x1 - x0, x0, k))
        y -= gap
    topo_texto = y

    tela = base(carregar(a.imagem), foco, a.alvo_y, a.zoom)
    tela = degrade(tela, max(FAIXA[0], topo_texto - 380), escuro, topo=FAIXA[0] + 420)

    for p in pecas:
        if p[0] == "linha":
            _, txt, f, yy, alt, w, x0, k = p
            c = cor if a.destaque == k + 1 else (255, 255, 255)
            sombra_texto(tela, (W / 2 - w / 2 - x0, yy), txt, f, c + (255,))
        else:
            _, txt, f, yy, alt, w = p
            camada = Image.new("RGBA", tela.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(camada)
            larg_pilula = w + 78 + 46
            x = W / 2 - larg_pilula / 2
            d.rounded_rectangle((x, yy, x + larg_pilula, yy + alt), radius=alt / 2, fill=(255, 255, 255, 34),
                                outline=cor + (200,), width=2)
            cx, cy = x + 40, yy + alt / 2
            d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=cor + (255,))
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=escuro + (255,))
            bx0, by0, bx1, by1 = f.getbbox(txt)
            d.text((x + 78, cy - (by0 + by1) / 2), txt, font=f, fill=(255, 255, 255, 255))
            tela.alpha_composite(camada)

    logo = Image.open(a.logo).convert("RGBA")
    lw = a.largura_logo
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    sombra = Image.new("RGBA", tela.size, (0, 0, 0, 0))
    pos = (round(W / 2 - lw / 2), FAIXA[0] + 40)
    sombra.paste((0, 0, 0, 140), (pos[0], pos[1] + 6), logo)
    tela.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
    tela.alpha_composite(logo, pos)

    tela = tela.convert("RGB")
    tela.save(a.saida)
    tela.save(os.path.splitext(a.saida)[0] + ".jpg", quality=92)
    print(f"capa: {a.saida} (texto de y {topo_texto} a {fundo_bloco})")


if __name__ == "__main__":
    main()
