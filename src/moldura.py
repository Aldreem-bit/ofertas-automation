#!/usr/bin/env python3
"""Moldura do canal: aplica identidade visual à foto do produto.
Uso: python3 moldura.py foto_produto.jpg saida.jpg --desconto 28 --preco "R$ 161,10"
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

NAVY = (10, 25, 47)
ORANGE = (255, 122, 26)
WHITE = (255, 255, 255)
W, H = 1080, 1080

def font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()

def moldura(produto_path, saida, desconto=None, preco=None):
    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)
    # faixa superior navy
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.rectangle([0, 84, W, 94], fill=ORANGE)
    d.text((32, 14), "GRUPO DE", font=font(36), fill=WHITE)
    d.text((32, 52), "OFERTAS", font=font(24), fill=ORANGE)
    # foto do produto em destaque máximo
    prod = Image.open(produto_path).convert("RGB")
    box = (16, 104, W - 16, H - 164)
    bw, bh = box[2] - box[0], box[3] - box[1]
    escala = min(bw / prod.width, bh / prod.height)
    prod = prod.resize((int(prod.width * escala), int(prod.height * escala)), Image.LANCZOS)
    x = box[0] + (box[2] - box[0] - prod.width) // 2
    y = box[1] + (box[3] - box[1] - prod.height) // 2
    canvas.paste(prod, (x, y))
    d = ImageDraw.Draw(canvas)
    # selo de desconto
    if desconto:
        cx, cy, r = W - 140, 215, 110
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE)
        txt = f"-{desconto}%"
        f = font(64)
        tw = d.textlength(txt, font=f)
        d.text((cx - tw / 2, cy - 42), txt, font=f, fill=WHITE)
        f2 = font(28)
        tw2 = d.textlength("OFF", font=f2)
        d.text((cx - tw2 / 2, cy + 28), "OFF", font=f2, fill=WHITE)
    # faixa inferior com preço
    d.rectangle([0, H - 150, W, H], fill=NAVY)
    if preco:
        d.text((40, H - 118), "POR APENAS", font=font(30), fill=ORANGE)
        d.text((40, H - 82), preco, font=font(64), fill=WHITE)
    d.text((W - 420, H - 70), "link na mensagem", font=font(30, bold=False), fill=WHITE)
    canvas.save(saida, quality=92)
    return saida

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("produto")
    ap.add_argument("saida")
    ap.add_argument("--desconto", type=int)
    ap.add_argument("--preco")
    a = ap.parse_args()
    print(moldura(a.produto, a.saida, a.desconto, a.preco))
