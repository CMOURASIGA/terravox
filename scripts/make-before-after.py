#!/usr/bin/env python3
"""Gera painel comparativo lado-a-lado Antes (3abf58d) vs Depois (OS-TVX-002 V2)
a partir de screenshots REAIS do jogo (nunca concept art).
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path.cwd()
OLD_DIR = ROOT / 'docs' / 'validation' / 'antigravity-homologacao'
NEW_DIR = ROOT / 'docs' / 'validation' / 'os-tvx-002' / 'gameplay'
OUT_PATH = ROOT / 'docs' / 'validation' / 'os-tvx-002' / 'comparativo-antes-depois.jpg'

PAIRS = [
    ('Exploracao & HUD', OLD_DIR / '02-entrada-floresta.jpg', NEW_DIR / '01-exploring-3p.jpg'),
    ('Guardiao & Combate', OLD_DIR / '06-guardiao-3d.jpg', NEW_DIR / '06-realtime-combat-phase2.jpg'),
    ('Portal das Aguas', OLD_DIR / 'official-explore' / 'portal.jpg', NEW_DIR / '07-portal-awakened.jpg'),
]


def fit_tile(path: Path, tw=620, th=348):
    if not path.exists():
        img = Image.new('RGB', (tw, th), (24, 32, 34))
        d = ImageDraw.Draw(img)
        d.text((20, th // 2), f'Ausente: {path.name}', fill=(200, 200, 200))
        return img
    return Image.open(path).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)


def main():
    tw, th = 620, 348
    pad = 18
    header_h = 56
    row_label_h = 28
    W = pad * 3 + tw * 2
    H = header_h + len(PAIRS) * (th + row_label_h + pad) + pad

    canvas = Image.new('RGB', (W, H), (11, 22, 22))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 14), 'TERRAVOX - COMPARATIVO REAL ANTES (3abf58d) vs DEPOIS (OS-TVX-002 V2)', fill=(110, 240, 220))
    draw.text((pad, 36), 'ESQUERDA: Entrega anterior (3abf58d - reprovada)', fill=(248, 175, 130))
    draw.text((pad * 2 + tw, 36), 'DIREITA: Reconstrucao V2 (OS-TVX-002 - PBR, Sombras, Camera 360, Combate Real, HUD Jogo)', fill=(134, 239, 172))

    y = header_h
    for title, old_p, new_p in PAIRS:
        draw.text((pad, y + 6), f'{title.upper()}', fill=(235, 245, 240))
        y += row_label_h
        canvas.paste(fit_tile(old_p, tw, th), (pad, y))
        canvas.paste(fit_tile(new_p, tw, th), (pad * 2 + tw, y))
        y += th + pad

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_PATH, quality=90)
    print(f'[COMPARATIVO] Saved {OUT_PATH}')


if __name__ == '__main__':
    main()
