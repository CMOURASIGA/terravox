#!/usr/bin/env python3
"""Gera paineis comparativos oficiais da OS-TVX-003 (100% imagens reais):
1. docs/validation/os-tvx-003/comparativo-v1-v2-v3.jpg (V1 3abf58d x V2 b642f36 x V3)
2. docs/validation/os-tvx-003/comparativo-referencias-v3.jpg (10 referencias anexadas x renders/gameplay reais V3)
3. docs/validation/os-tvx-003/renders/guardian_family_sheet.jpg (montagem dos 6 arquetipos de Guardiao V3)
4. docs/validation/os-tvx-003/mosaico-40-territorios.jpg (grade 8x5 com screenshots reais dos 40 territorios)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/validation/os-tvx-003'
REFS = Path('/home/antigravity')


def load_font(size: int):
    for cand in (
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    ):
        if Path(cand).exists():
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def fit_tile(path: Path, size: tuple[int, int], contain=False) -> Image.Image:
    if not path.exists():
        img = Image.new('RGB', size, (22, 34, 38))
        d = ImageDraw.Draw(img)
        d.text((16, size[1] // 2 - 8), f'Ausente: {path.name}', fill=(220, 140, 120), font=load_font(16))
        return img
    with Image.open(path) as im:
        rgb = im.convert('RGB')
        if contain:
            return ImageOps.pad(rgb, size, color=(15, 24, 28), method=Image.Resampling.LANCZOS)
        return ImageOps.fit(rgb, size, method=Image.Resampling.LANCZOS)


def build_grid(title: str, subtitle: str, rows: list[list[tuple[str, Path, bool]]], tile_w: int, tile_h: int, out_path: Path):
    cols = max(len(r) for r in rows)
    pad = 18
    header_h = 84
    label_h = 30
    w = pad + cols * (tile_w + pad)
    h = header_h + pad + len(rows) * (tile_h + label_h + pad)

    canvas = Image.new('RGB', (w, h), (9, 18, 22))
    draw = ImageDraw.Draw(canvas)
    f_title = load_font(26)
    f_sub = load_font(15)
    f_lbl = load_font(15)

    draw.rectangle([0, 0, w, header_h], fill=(13, 30, 34))
    draw.line([0, header_h - 1, w, header_h - 1], fill=(52, 211, 153), width=2)
    draw.text((pad, 16), title, fill=(248, 250, 252), font=f_title)
    draw.text((pad, 50), subtitle, fill=(167, 243, 208), font=f_sub)

    for r_idx, row in enumerate(rows):
        y0 = header_h + pad + r_idx * (tile_h + label_h + pad)
        for c_idx, (label, path, contain) in enumerate(row):
            x0 = pad + c_idx * (tile_w + pad)
            tile = fit_tile(path, (tile_w, tile_h), contain=contain)
            canvas.paste(tile, (x0, y0))
            draw.rectangle([x0, y0, x0 + tile_w - 1, y0 + tile_h - 1], outline=(45, 95, 92), width=2)
            draw.rectangle([x0, y0 + tile_h, x0 + tile_w, y0 + tile_h + label_h], fill=(15, 29, 33))
            draw.text((x0 + 8, y0 + tile_h + 6), label, fill=(226, 232, 240), font=f_lbl)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format='JPEG', quality=88)
    print(f'Saved {out_path} ({w}x{h})')


def main():
    # 1. Comparativo V1 x V2 x V3 (screenshots reais de gameplay!)
    v1_dir = ROOT / 'docs/validation/antigravity-homologacao'
    v2_dir = ROOT / 'docs/validation/os-tvx-002/gameplay'
    v3_br = OUT / 'gameplay/brasil'
    v3_ui = OUT / 'ui'

    build_grid(
        'TERRAVOX — COMPARATIVO REAL V1 (3abf58d) × V2 (b642f36) × V3 (OS-TVX-003)',
        'Evolucao comprovada com screenshots reais capturados em navegador (sem arte conceitual IA)',
        [
            [
                ('V1 — Mapa (com Laboratorio 3D)', v1_dir / '01-mapa.jpg', False),
                ('V2 — Pausa / Perfis Graficos', v2_dir / '08-pause-graphics-profiles.jpg', False),
                ('V3 — Mapa Unificado 40 Territorios (sem Lab 3D)', v3_ui / '02-map-level1.jpg', False),
            ],
            [
                ('V1 — Entrada Floresta (camera fixa)', v1_dir / '02-entrada-floresta.jpg', False),
                ('V2 — Exploracao 3a Pessoa (1.216 draw calls)', v2_dir / '01-exploring-3p.jpg', False),
                ('V3 — Floresta PBR + Ruinas + InstancedMesh', v3_br / '01-entry.jpg', False),
            ],
            [
                ('V1 — Combate por Turnos (Quiz)', v1_dir / '07-guardiao-fase2-combate.jpg', False),
                ('V2 — Combate Tempo Real Fase 2', v2_dir / '06-realtime-combat-phase2.jpg', False),
                ('V3 — Guardiao das Raizes V3 em Combate Real', v3_br / '04-combat.jpg', False),
            ],
        ],
        tile_w=520,
        tile_h=292,
        out_path=OUT / 'comparativo-v1-v2-v3.jpg',
    )

    # 2. Comparativo Referencias Anexadas (10 imagens) x Renders/Gameplay Reais V3
    rnd = OUT / 'renders'
    build_grid(
        'TERRAVOX V3 — REFERÊNCIAS VISUAIS ANEXADAS × EXECUÇÃO REAL V3 (BLENDER PBR & GAMEPLAY)',
        'Esquerda: referencia visual fornecida pelo Product Owner | Direita: render Cycles real ou gameplay real V3',
        [
            [
                ('Ref 01 — Protagonista Referencia', REFS / 'Screenshot_20261202_203128_ChatGPT.jpg', True),
                ('V3 Real — Iara V3 (Blender Cycles PBR)', rnd / 'iara_v3_front.jpg', True),
                ('Ref 02 — Guardiao Referencia', REFS / 'Screenshot_20261202_203134_ChatGPT.jpg', True),
                ('V3 Real — Guardiao das Raizes V3 (Cycles)', rnd / 'guardian_roots_v3_front.jpg', True),
            ],
            [
                ('Ref 03 — Beija-flor Espiritual Ref', REFS / 'Screenshot_20261202_203142_ChatGPT.jpg', True),
                ('V3 Real — Beija-luz V3 (Blender Cycles)', rnd / 'beijaluz_v3_studio.jpg', True),
                ('Ref 04/05 — Floresta e Cachoeiras Ref', REFS / 'Screenshot_20261202_203155_ChatGPT.jpg', True),
                ('V3 Real — Floresta do Brasil (Gameplay 3D)', OUT / 'gameplay/brasil/01-entry.jpg', False),
            ],
            [
                ('Ref 06 — Piramide Mesoamericana Ref', REFS / 'Screenshot_20261202_204411_ChatGPT.jpg', True),
                ('V3 Real — Vale do Mexico (Gameplay 3D)', OUT / 'gameplay/mexico/01-entry.jpg', False),
                ('Ref 07 — Templo Egipcio e Esfinge Ref', REFS / 'Screenshot_20261202_204417_ChatGPT.jpg', True),
                ('V3 Real — Areias do Egito (Gameplay 3D)', OUT / 'gameplay/egito/01-entry.jpg', False),
            ],
            [
                ('Ref 08 — Pagode Japones Outono Ref', REFS / 'Screenshot_20261202_204424_ChatGPT.jpg', True),
                ('V3 Real — Ilhas do Japao (Gameplay 3D)', OUT / 'gameplay/japao/01-entry.jpg', False),
                ('Ref 09 — Recifes Subaquaticos Ref', REFS / 'Screenshot_20261202_204433_ChatGPT.jpg', True),
                ('V3 Real — Oceano Pacifico (Gameplay 3D)', OUT / 'gameplay/oceano/01-entry.jpg', False),
            ],
            [
                ('Ref 10 — Base Lunar & Planeta Ref', REFS / 'Screenshot_20261202_204442_ChatGPT.jpg', True),
                ('V3 Real — Estacao Lunar (Gameplay 3D)', OUT / 'gameplay/estacaolunar/01-entry.jpg', False),
                ('V3 Real — Close Rosto & Cabelo Iara V3', rnd / 'iara_v3_face_close.jpg', True),
                ('V3 Real — Grand Finale Templo do Saber', OUT / 'gameplay/templodosaber/05-victory-credits.jpg', False),
            ],
        ],
        tile_w=390,
        tile_h=240,
        out_path=OUT / 'comparativo-referencias-v3.jpg',
    )

    # 3. Familia de 6 Guardioes V3 (Cycles Studio Renders)
    build_grid(
        'TERRAVOX V3 — FAMÍLIA DE 6 ARQUÉTIPOS DE GUARDIÕES (BLENDER 4.0.2 CYCLES PBR)',
        'Cada arquetipo possui geometria esculpida propria, 24 bones, 14 animacoes e identidade visual coerente aos 40 territorios',
        [
            [
                ('1. Guardiao das Raizes (Florestas/Selvas)', rnd / 'guardian_roots_v3_front.jpg', True),
                ('2. Guardiao da Pedra Solar (Desertos/Ruinas)', rnd / 'guardian_sunstone_v3.jpg', True),
                ('3. Guardiao dos Ventos (Templos/Serras)', rnd / 'guardian_wind_v3.jpg', True),
            ],
            [
                ('4. Guardiao dos Corais (Oceanos/Ilhas)', rnd / 'guardian_coral_v3.jpg', True),
                ('5. Guardiao Glacial (Artico/Neve/Fiordes)', rnd / 'guardian_frost_v3.jpg', True),
                ('6. Guardiao Astral (Espaco/Lua/Templo Final)', rnd / 'guardian_astral_v3.jpg', True),
            ],
        ],
        tile_w=460,
        tile_h=460,
        out_path=rnd / 'guardian_family_sheet.jpg',
    )

    # 4. Mosaico dos 40 Territorios (grade 8x5 de screenshots reais in-game)
    terr_dir = OUT / 'territories'
    terr_files = sorted(terr_dir.glob('*.jpg'))
    if len(terr_files) == 40:
        rows40 = []
        for r in range(5):
            row = []
            for c in range(8):
                fp = terr_files[r * 8 + c]
                lbl = fp.stem.replace('-', ' · ').upper()
                row.append((lbl, fp, False))
            rows40.append(row)
        build_grid(
            'TERRAVOX V3 — MOSAICO DE HOMOLOGAÇÃO DOS 40 TERRITÓRIOS (NÍVEIS 1 A 10)',
            'Screenshots reais capturados em navegador (Playwright + servidor dist/server.cjs 100% offline)',
            rows40,
            tile_w=240,
            tile_h=135,
            out_path=OUT / 'mosaico-40-territorios.jpg',
        )


if __name__ == '__main__':
    main()
