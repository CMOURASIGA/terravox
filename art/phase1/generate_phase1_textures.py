#!/usr/bin/env python3
"""Gera texturas PBR artesanais de alta resolucao (100% offline, CC0 + autoral TerraVox)
para a Fase 1 da OS-TVX-004:
  1. Beija-luz (Ref 03): plumagem dourada iridescente, penas de asa esmeralda->ouro, cauda turquesa estrelada
  2. Guardiao das Raizes (Ref 02): casca nodoso-musgosa baseada em Poly Haven CC0 bark_willow/bark_brown_01,
     musgo aveludado, cristais esmeralda/ambar
  3. Floresta do Brasil (Ref 04 & 05): terreno 2048x2048 continuo sem bordas retangulares, pedra ancestral
     com relevos e musgo, copa tropical exuberante, palmeira tropical e cachoeira espumante.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_DIR = ROOT / 'art/phase1/textures'
TEX_DIR.mkdir(parents=True, exist_ok=True)
CC0_TEX = ROOT / 'art/v2/textures-cc0'


def fbm2d(h, w, freqs=(4, 8, 16, 32, 64), seed=42):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    norm = 0.0
    yy = np.linspace(0, 1, h, endpoint=False, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, w, endpoint=False, dtype=np.float32)[None, :]
    for f in freqs:
        gh = max(2, int(f))
        gw = max(2, int(f))
        grid = rng.random((gh, gw), dtype=np.float32)
        gy = (yy * gh) % gh
        gx = (xx * gw) % gw
        y0 = np.floor(gy).astype(np.int32)
        x0 = np.floor(gx).astype(np.int32)
        y1 = (y0 + 1) % gh
        x1 = (x0 + 1) % gw
        fy = gy - y0
        fx = gx - x0
        fy = fy * fy * (3.0 - 2.0 * fy)
        fx = fx * fx * (3.0 - 2.0 * fx)
        v00 = grid[y0, x0]
        v10 = grid[y0, x1]
        v01 = grid[y1, x0]
        v11 = grid[y1, x1]
        val = (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy
        acc += val * amp
        norm += amp
        amp *= 0.52
    return acc / max(1e-6, norm)


def height_to_normal(height: np.ndarray, strength: float = 2.6) -> Image.Image:
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    nx = -dx
    ny = -dy
    nz = np.ones_like(height)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv * 0.5 + 0.5), (ny * inv * 0.5 + 0.5), (nz * inv * 0.5 + 0.5)], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), 'RGB')


def save_gray(arr: np.ndarray, path: Path):
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), 'L').save(path)


# ==============================================================================
# 1. BEIJA-LUZ TEXTURES (Ref 03: Iridescent Gold, Emerald Wings, Turquoise Tail)
# ==============================================================================
def gen_beijaluz_textures():
    # A. Body micro-feathered iridescent plumage (1024x1024)
    # U = azimuth around body (0.5 = belly, 0/1 = back), V = 0 (tail) -> 1 (crown/beak)
    S = 1024
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    v = 1.0 - yy  # V=1 top/head, V=0 rump
    u = xx

    # Scalloped overlapping micro-feather pattern
    row_f = v * 58.0
    col_f = u * 44.0 + (np.floor(row_f) % 2) * 0.5
    rf = row_f - np.floor(row_f)
    cf = (col_f - np.floor(col_f)) - 0.5
    scallop = np.clip(1.0 - (cf * cf * 3.2 + (rf - 0.35) ** 2 * 1.4), 0.0, 1.0)
    barbs = 0.5 + 0.5 * np.sin((cf * 26.0 + rf * 14.0) * math.pi)
    feather_h = scallop * (0.72 + 0.28 * barbs)

    noise = fbm2d(S, S, (6, 14, 32), seed=101)
    # Regional color masks:
    # Head/throat/chest (v > 0.45): rich sunlit iridescent gold
    # Belly (around u=0.5, v in 0.18..0.60): warm luminous cream-gold
    # Lower back/rump (v < 0.38): deep shimmering emerald-turquoise
    belly_mask = np.exp(-((u - 0.5) / 0.23) ** 2) * np.clip((v - 0.12) / 0.22, 0, 1) * np.clip((0.72 - v) / 0.22, 0, 1)
    rump_mask = np.clip((0.40 - v) / 0.26, 0, 1) * (1.0 - 0.55 * belly_mask)
    back_tint = (1.0 - np.exp(-((u - 0.5) / 0.32) ** 2)) * np.clip((0.68 - v) / 0.35, 0, 1) * 0.42

    col_gold = np.array([0.92, 0.72, 0.22], dtype=np.float32)
    col_gold_hi = np.array([1.00, 0.88, 0.48], dtype=np.float32)
    col_cream = np.array([0.98, 0.92, 0.74], dtype=np.float32)
    col_emerald = np.array([0.11, 0.68, 0.52], dtype=np.float32)
    col_turq = np.array([0.18, 0.86, 0.76], dtype=np.float32)

    base = col_gold * (1.0 - feather_h[..., None] * 0.35) + col_gold_hi * (feather_h[..., None] * 0.35)
    base = base * (1.0 - belly_mask[..., None]) + col_cream * belly_mask[..., None]
    em_mix = np.clip(rump_mask + back_tint, 0, 1)[..., None]
    em_col = col_emerald * (1.0 - 0.45 * feather_h[..., None]) + col_turq * (0.45 * feather_h[..., None])
    albedo = base * (1.0 - em_mix) + em_col * em_mix
    albedo *= (0.86 + 0.24 * noise[..., None])

    # Delicate magical stardust sparkles along the emerald-gold transition!
    rng = np.random.default_rng(77)
    emissive = albedo * 0.16
    emissive += em_col * (em_mix * 0.22)
    img_em = Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), 'RGB')
    draw_em = ImageDraw.Draw(img_em)
    img_al = Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB')
    draw_al = ImageDraw.Draw(img_al)
    for _ in range(180):
        px = int(rng.integers(0, S))
        py = int(rng.integers(int(S * 0.45), int(S * 0.96)))
        r = int(rng.integers(1, 4))
        c = (255, 245, 190) if rng.random() > 0.35 else (140, 255, 240)
        draw_em.ellipse((px - r, py - r, px + r, py + r), fill=c)
        draw_al.ellipse((px - r, py - r, px + r, py + r), fill=c)

    img_al.save(TEX_DIR / 'beijaluz_body_albedo.png')
    img_em.filter(ImageFilter.GaussianBlur(1.2)).save(TEX_DIR / 'beijaluz_body_emissive.png')
    height_to_normal(feather_h * 0.7 + noise * 0.3, 2.2).save(TEX_DIR / 'beijaluz_body_normal.png')
    save_gray(0.32 - 0.14 * feather_h + 0.08 * noise, TEX_DIR / 'beijaluz_body_rough.png')

    # B. Individual sculpted wing feather texture (RGBA 512x1024: V=0 base -> V=1 tip, U=0..1 width)
    W, H = 512, 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = 1.0 - yy / H  # 0 at root, 1 at feather tip

    # Organic feather silhouette envelope
    cx = 0.5 + 0.04 * np.sin(v * math.pi)
    half_w = 0.44 * np.maximum(0.0, np.sin(np.clip(v, 0.0, 1.0) ** 0.72 * math.pi)) ** 0.55
    half_w = np.maximum(half_w, 0.06 * (1.0 - v))
    dx = np.abs(u - cx)
    # Fine diagonal feather barb notches along edge
    barb_angle = (v * 82.0 - dx * 52.0)
    barb_tex = 0.5 + 0.5 * np.sin(barb_angle * math.pi * 2.0)
    fine_barb = 0.5 + 0.5 * np.sin((v * 195.0 - dx * 120.0) * math.pi * 2.0)
    edge_notch = 0.025 * (np.sin(v * 34.0 * math.pi) > 0.78).astype(np.float32) * (1.0 - v * 0.4)
    alpha = np.clip((half_w - edge_notch - dx) / 0.032, 0.0, 1.0)
    alpha *= np.clip(v / 0.03, 0.0, 1.0)

    # Central glowing rachis (quill shaft)
    shaft = np.exp(-((u - cx) / (0.022 * (1.0 - 0.65 * v))) ** 2)

    # Wing primary feather color: rich emerald-teal base transitioning to luminous sunlit cream-gold outer tip (Ref 03!)
    t_tip = np.clip((v - 0.34) / 0.42, 0.0, 1.0)
    c_em = np.array([0.09, 0.72, 0.54], dtype=np.float32)
    c_te = np.array([0.16, 0.88, 0.72], dtype=np.float32)
    c_gd = np.array([0.99, 0.89, 0.56], dtype=np.float32)
    c_cr = np.array([1.00, 0.96, 0.80], dtype=np.float32)

    inner = c_em * (0.75 + 0.25 * barb_tex[..., None]) + c_te * (0.25 * fine_barb[..., None])
    outer = c_gd * (0.72 + 0.28 * barb_tex[..., None]) + c_cr * (0.28 * fine_barb[..., None])
    rgb = inner * (1.0 - t_tip[..., None]) + outer * t_tip[..., None]
    rgb = rgb * (1.0 - shaft[..., None] * 0.55) + np.array([1.0, 0.95, 0.78]) * (shaft[..., None] * 0.55)

    rgba = np.concatenate([np.clip(rgb * 255, 0, 255), np.clip(alpha[..., None] * 255, 0, 255)], axis=-1).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(TEX_DIR / 'beijaluz_wing_rgba.png')
    # Emissive map: soft sunlit glow strongest on outer gold vane & emerald speckles
    em_w = rgb * (0.24 + 0.38 * t_tip[..., None] + 0.25 * shaft[..., None]) * alpha[..., None]
    Image.fromarray(np.clip(em_w * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_DIR / 'beijaluz_wing_emissive.png')
    height_to_normal(barb_tex * 0.55 + fine_barb * 0.25 + shaft * 0.5, 2.0).save(TEX_DIR / 'beijaluz_wing_normal.png')

    # C. Flowing luminous turquoise tail plume texture (RGBA 512x1024 — Ref 03!)
    cx_t = 0.5 + 0.05 * np.sin(v * math.pi * 1.4)
    hw_t = 0.43 * np.maximum(0.0, np.sin(np.clip(v, 0.0, 1.0) ** 0.65 * math.pi)) ** 0.62
    hw_t = np.where(v > 0.72, hw_t * (1.0 + 0.22 * np.sin((v - 0.72) / 0.28 * math.pi)), hw_t)
    dx_t = np.abs(u - cx_t)
    t_barb = 0.5 + 0.5 * np.sin((v * 95.0 - dx_t * 60.0) * math.pi * 2.0)
    t_notch = 0.045 * (np.sin(v * 28.0 * math.pi) > 0.72).astype(np.float32) * (0.3 + 0.7 * v)
    alpha_t = np.clip((hw_t - t_notch - dx_t) / 0.045, 0.0, 1.0) * np.clip(v / 0.03, 0.0, 1.0)
    shaft_t = np.exp(-((u - cx_t) / (0.018 * (1.0 - 0.5 * v))) ** 2)

    c_deep = np.array([0.05, 0.58, 0.56], dtype=np.float32)
    c_mid = np.array([0.14, 0.86, 0.80], dtype=np.float32)
    c_glow = np.array([0.52, 0.99, 0.93], dtype=np.float32)
    rgb_t = c_deep * (1.0 - v[..., None] * 0.55) + c_mid * (v[..., None] * 0.55)
    rgb_t = rgb_t * (0.76 + 0.24 * t_barb[..., None]) + c_glow * (shaft_t[..., None] * 0.45 + np.clip((v - 0.75) / 0.25, 0, 1)[..., None] * 0.25)

    # Golden starlight speckles along the luminous tail plume (Ref 03 signature!)
    img_t = Image.fromarray(np.clip(rgb_t * 255, 0, 255).astype(np.uint8), 'RGB')
    img_te = Image.fromarray(np.clip(rgb_t * (0.45 + 0.45 * v[..., None]) * alpha_t[..., None] * 255, 0, 255).astype(np.uint8), 'RGB')
    dt_al = ImageDraw.Draw(img_t)
    dt_em = ImageDraw.Draw(img_te)
    for _ in range(95):
        px = int(rng.integers(int(W * 0.18), int(W * 0.82)))
        py = int(rng.integers(int(H * 0.06), int(H * 0.90)))
        if alpha_t[py, px] > 0.4:
            r = int(rng.integers(2, 6))
            dt_al.ellipse((px - r, py - r, px + r, py + r), fill=(255, 246, 195))
            dt_em.ellipse((px - r - 1, py - r - 1, px + r + 1, py + r + 1), fill=(255, 240, 165))
    arr_t = np.array(img_t, dtype=np.uint8)
    rgba_t = np.concatenate([arr_t, np.clip(alpha_t[..., None] * 255, 0, 255).astype(np.uint8)], axis=-1)
    Image.fromarray(rgba_t, 'RGBA').save(TEX_DIR / 'beijaluz_tail_rgba.png')
    img_te.filter(ImageFilter.GaussianBlur(1.5)).save(TEX_DIR / 'beijaluz_tail_emissive.png')
    height_to_normal(t_barb * 0.6 + shaft_t * 0.5, 2.0).save(TEX_DIR / 'beijaluz_tail_normal.png')
    print('[TEX] Beija-luz PBR textures generated')


# ==============================================================================
# 2. GUARDIAO DAS RAIZES TEXTURES (Ref 02: Ancient Bark + Velvety Moss + Gems)
# ==============================================================================
def gen_guardian_textures():
    S = 1024
    # Load Poly Haven CC0 bark_willow as real photogrammetric foundation!
    willow_diff = CC0_TEX / 'bark_willow/bark_willow_diff_1k.jpg'
    willow_nor = CC0_TEX / 'bark_willow/bark_willow_nor_gl_1k.jpg'
    willow_rough = CC0_TEX / 'bark_willow/bark_willow_rough_1k.jpg'
    if willow_diff.exists():
        al = np.array(Image.open(willow_diff).convert('RGB').resize((S, S)), dtype=np.float32) / 255.0
        # Deepen into rich ancient dark walnut-umber bark with warm bronze edge highlights & mossy crevices (Ref 02)
        n_moss = fbm2d(S, S, (4, 10, 24), seed=202)
        lum = al.mean(axis=-1)
        crevice = np.clip((0.36 - lum) / 0.25, 0.0, 1.0)
        moss_mask = np.clip((n_moss - 0.54) * 3.2, 0.0, 1.0) * (0.4 + 0.6 * crevice)
        bark_graded = np.stack([al[..., 0] * 0.82 + 0.03, al[..., 1] * 0.70 + 0.02, al[..., 2] * 0.54 + 0.01], axis=-1)
        moss_col = np.array([0.14, 0.34, 0.13], dtype=np.float32)
        out = bark_graded * (1.0 - moss_mask[..., None] * 0.62) + moss_col * (moss_mask[..., None] * 0.62)
        Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_DIR / 'guardian_bark_albedo.png')
        if willow_nor.exists():
            Image.open(willow_nor).convert('RGB').resize((S, S)).save(TEX_DIR / 'guardian_bark_normal.png')
        if willow_rough.exists():
            r_arr = np.array(Image.open(willow_rough).convert('L').resize((S, S)), dtype=np.float32) / 255.0
            save_gray(np.clip(r_arr * 0.92 + 0.06, 0.45, 0.96), TEX_DIR / 'guardian_bark_rough.png')
    else:
        n = fbm2d(S, S, (6, 16, 40), seed=202)
        rgb = np.stack([0.18 + 0.22 * n, 0.13 + 0.15 * n, 0.09 + 0.10 * n], axis=-1)
        Image.fromarray(np.clip(rgb * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_DIR / 'guardian_bark_albedo.png')
        height_to_normal(n, 3.2).save(TEX_DIR / 'guardian_bark_normal.png')
        save_gray(0.75 + 0.18 * (1 - n), TEX_DIR / 'guardian_bark_rough.png')

    # Rich velvety Atlantic-forest moss texture (512x512)
    M = 512
    n1 = fbm2d(M, M, (6, 14, 32, 64), seed=211)
    n2 = fbm2d(M, M, (12, 28, 64), seed=212)
    moss = np.stack([
        0.13 + 0.18 * n1 + 0.05 * n2,
        0.34 + 0.28 * n1 + 0.08 * n2,
        0.11 + 0.12 * n1,
    ], axis=-1)
    Image.fromarray(np.clip(moss * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_DIR / 'guardian_moss_albedo.png')
    height_to_normal(n1 * 0.6 + n2 * 0.4, 2.8).save(TEX_DIR / 'guardian_moss_normal.png')
    save_gray(0.84 - 0.14 * n2, TEX_DIR / 'guardian_moss_rough.png')
    print('[TEX] Guardiao das Raizes PBR textures generated')


# ==============================================================================
# 3. FLORESTA DO BRASIL TEXTURES (Ref 04 & 05: Organic Terrain, Mossy Ruins, Foliage)
# ==============================================================================
def gen_brazil_forest_textures():
    # A. 2048x2048 World-Space Continuous Organic Ground Map (x in [-38, 38], z in [-43, 33])
    # Zero sharp rectangular patches — lush mossy grass, dappled forest floor, organic sunlit dirt path,
    # flagstone accents, wet pebble creek bed & cliff margins!
    S = 2048
    xs = np.linspace(-38.0, 38.0, S, dtype=np.float32)[None, :]
    zs = np.linspace(-43.0, 33.0, S, dtype=np.float32)[:, None]

    n_macro = fbm2d(S, S, (4, 8, 16), seed=301)
    n_med = fbm2d(S, S, (16, 32, 64), seed=302)
    n_fine = fbm2d(S, S, (48, 96, 160), seed=303)

    # Organic winding main explorer path + arena clearing + spur to Compromised Spring (10.5, 4.5)
    path_cx = 1.4 * np.sin(zs * 0.16) + 0.85 * (n_macro - 0.5)
    dist_main = np.abs(xs - path_cx)
    main_mask = np.clip((2.75 + 0.9 * (n_med - 0.5) - dist_main) / 1.55, 0.0, 1.0)
    main_mask *= np.clip((zs + 31.0) / 3.5, 0.0, 1.0) * np.clip((23.0 - zs) / 4.0, 0.0, 1.0)

    # Spur path toward Nascente (10.5, 4.5)
    t_spur = np.clip((xs - 1.0) / 9.5, 0.0, 1.0)
    spur_z = 9.0 * (1.0 - t_spur) + 4.5 * t_spur + 1.1 * np.sin(t_spur * math.pi)
    dist_spur = np.abs(zs - spur_z)
    spur_mask = np.clip((1.95 + 0.6 * (n_med - 0.5) - dist_spur) / 1.25, 0.0, 1.0)
    spur_mask *= np.clip((xs - 0.0) / 1.5, 0.0, 1.0) * np.clip((11.5 - xs) / 1.8, 0.0, 1.0)

    # Ancient Sanctuary Clearing / Guardian Arena around (0, -16.5)
    arena_r = np.hypot(xs, zs + 16.5) + 1.2 * (n_macro - 0.5)
    arena_mask = np.clip((9.8 - arena_r) / 2.6, 0.0, 1.0)
    # Concentric mossy flagstone ring around arena
    stone_ring = np.exp(-((arena_r - 7.8) / 1.25) ** 2) * (0.45 + 0.55 * n_med)

    # Turquoise Creek / Lagoon channel along x ~ 11.2, z in [-12, 16]
    creek_cx = 11.2 + 1.3 * np.sin(zs * 0.22) + 0.5 * (n_macro - 0.5)
    creek_d = np.abs(xs - creek_cx)
    creek_mask = np.clip((3.6 - creek_d) / 1.6, 0.0, 1.0) * np.clip((zs + 14.0) / 3.0, 0.0, 1.0) * np.clip((17.0 - zs) / 3.5, 0.0, 1.0)

    # Perimeter cliff slope mask
    rim_r = np.hypot(xs / 30.0, (zs + 5.0) / 32.0) + 0.14 * (n_macro - 0.5)
    cliff_mask = np.clip((rim_r - 0.78) / 0.22, 0.0, 1.0)

    trail_mask = np.clip(np.maximum.reduce([main_mask, spur_mask, arena_mask * 0.85]), 0.0, 1.0)

    # Rich sunlit Kena/Ref-05 color palette!
    c_grass_sun = np.array([0.28, 0.48, 0.18], dtype=np.float32)
    c_grass_deep = np.array([0.14, 0.31, 0.13], dtype=np.float32)
    c_moss_bright = np.array([0.34, 0.56, 0.20], dtype=np.float32)
    c_dirt_warm = np.array([0.52, 0.37, 0.22], dtype=np.float32)
    c_dirt_dark = np.array([0.32, 0.23, 0.14], dtype=np.float32)
    c_pebble = np.array([0.24, 0.32, 0.30], dtype=np.float32)
    c_stone = np.array([0.48, 0.47, 0.40], dtype=np.float32)
    c_cliff = np.array([0.32, 0.30, 0.24], dtype=np.float32)

    meadow = c_grass_deep * (1.0 - n_macro[..., None]) + c_grass_sun * n_macro[..., None]
    meadow = meadow * (1.0 - 0.42 * n_med[..., None]) + c_moss_bright * (0.42 * n_med[..., None])
    meadow *= (0.86 + 0.26 * n_fine[..., None])

    dirt = c_dirt_dark * (1.0 - n_med[..., None]) + c_dirt_warm * n_med[..., None]
    dirt *= (0.88 + 0.24 * n_fine[..., None])

    ground = meadow * (1.0 - trail_mask[..., None]) + dirt * trail_mask[..., None]
    ground = ground * (1.0 - stone_ring[..., None] * 0.72) + c_stone * (stone_ring[..., None] * 0.72)
    ground = ground * (1.0 - creek_mask[..., None] * 0.85) + (c_pebble * (0.75 + 0.45 * n_fine[..., None])) * (creek_mask[..., None] * 0.85)
    ground = ground * (1.0 - cliff_mask[..., None] * 0.78) + (c_cliff * (0.75 + 0.45 * n_med[..., None])) * (cliff_mask[..., None] * 0.78)

    # Scattered mossy paving stones along main path for explorer charm (Ref 05!)
    img_g = Image.fromarray(np.clip(ground * 255, 0, 255).astype(np.uint8), 'RGB')
    draw_g = ImageDraw.Draw(img_g)
    rng = np.random.default_rng(305)
    for z_step in np.linspace(-10.0, 18.0, 36):
        cx_w = 1.4 * math.sin(z_step * 0.16) + float(rng.uniform(-0.8, 0.8))
        px = int((cx_w + 38.0) / 76.0 * S)
        py = int((z_step + 43.0) / 76.0 * S)
        rx = int(rng.integers(10, 22))
        ry = int(rng.integers(8, 16))
        shade = int(rng.integers(118, 148))
        draw_g.ellipse((px - rx, py - ry, px + rx, py + ry), fill=(shade, shade - 4, shade - 16))
    img_g = img_g.filter(ImageFilter.GaussianBlur(1.2))
    img_g.save(TEX_DIR / 'brazil_terrain_albedo.png')

    h_terr = n_fine * 0.45 + n_med * 0.35 + stone_ring * 0.25 + cliff_mask * 0.4
    height_to_normal(h_terr, 2.4).resize((1024, 1024)).save(TEX_DIR / 'brazil_terrain_normal.png')
    rough_t = 0.86 - 0.12 * trail_mask - 0.46 * creek_mask + 0.08 * n_fine
    Image.fromarray(np.clip(rough_t * 255, 0, 255).astype(np.uint8), 'L').resize((1024, 1024)).save(TEX_DIR / 'brazil_terrain_rough.png')

    # B. Ancient Sunlit Mossy Sanctuary Sandstone/Granite (1024x1024 — Ref 04 & 05!)
    R = 1024
    n_s = fbm2d(R, R, (6, 16, 36, 80), seed=310)
    n_m = fbm2d(R, R, (4, 10, 24), seed=311)
    yy, xx = np.mgrid[0:R, 0:R].astype(np.float32) / R
    # Weathered ashlar stone courses with slight organic mortar grooves
    row = (yy * 8.0)
    col = (xx * 4.0 + (np.floor(row) % 2) * 0.5)
    ry = np.abs((row - np.floor(row)) - 0.5)
    cx_b = np.abs((col - np.floor(col)) - 0.5)
    mortar = np.clip((np.maximum(ry, cx_b) - 0.455) / 0.035, 0.0, 1.0)
    # Carved subtle geometric botanical frieze bands on alternate courses
    carve = (np.sin(xx * 24.0 * math.pi) * np.sin(yy * 16.0 * math.pi) > 0.35).astype(np.float32) * 0.14 * (1.0 - mortar)

    stone_warm = np.stack([0.56 + 0.18 * n_s, 0.52 + 0.16 * n_s, 0.42 + 0.12 * n_s], axis=-1)
    stone_warm *= (1.0 - mortar[..., None] * 0.45 - carve[..., None] * 0.35)
    # Lush top-draping moss growing out of stone joints!
    moss_s = np.clip((n_m - 0.46) * 2.6 + mortar * 0.55 - yy * 0.25, 0.0, 1.0)
    moss_rgb = np.array([0.18, 0.42, 0.15], dtype=np.float32)
    stone_final = stone_warm * (1.0 - moss_s[..., None] * 0.72) + moss_rgb * (moss_s[..., None] * 0.72)
    Image.fromarray(np.clip(stone_final * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_DIR / 'brazil_stone_albedo.png')
    height_to_normal(n_s * 0.55 - mortar * 0.65 - carve * 0.4 + moss_s * 0.25, 3.0).save(TEX_DIR / 'brazil_stone_normal.png')
    save_gray(0.84 - 0.12 * n_s + 0.10 * mortar, TEX_DIR / 'brazil_stone_rough.png')

    # C. Painterly Sunlit Tropical Canopy Foliage Cluster (RGBA 1024x1024 — Kena/Ref 05 style!)
    C = 1024
    img_leaf = Image.new('RGBA', (C, C), (0, 0, 0, 0))
    dl = ImageDraw.Draw(img_leaf)
    rng_l = np.random.default_rng(320)
    # Draw branching twigs from bottom center
    dl.line((C // 2, C - 40, C // 2, C // 3), fill=(76, 56, 36, 255), width=16)
    for ang, ln in [(-0.75, 340), (0.72, 330), (-0.42, 380), (0.45, 370), (-1.1, 260), (1.05, 250)]:
        x2 = int(C // 2 + math.sin(ang) * ln)
        y2 = int(C * 0.62 - math.cos(ang) * ln)
        dl.line((C // 2, int(C * 0.68), x2, y2), fill=(72, 54, 34, 255), width=10)

    # Layer 160 rich painterly broadleaf leaves (deep emerald inner -> warm sunlit lime-gold outer!)
    for i in range(175):
        ang = rng_l.uniform(0, math.tau)
        rad = (rng_l.random() ** 0.58) * (C * 0.37)
        cx_l = C * 0.5 + math.cos(ang) * rad
        cy_l = C * 0.47 + math.sin(ang) * rad * 0.88
        sun_t = np.clip(1.0 - (cy_l / C) * 0.95 + rng_l.uniform(-0.15, 0.25), 0.0, 1.0)
        lw = rng_l.uniform(44, 88)
        ll = rng_l.uniform(76, 138)
        rot = ang + rng_l.uniform(-0.45, 0.45)
        r = int(34 + 88 * sun_t)
        g = int(88 + 96 * sun_t)
        b = int(30 + 36 * sun_t)
        pts = []
        for s_i in range(12):
            t_s = s_i / 12.0 * math.tau
            px0 = math.cos(t_s) * ll * 0.5
            py0 = math.sin(t_s) * lw * 0.5 * (1.0 - 0.35 * math.cos(t_s))
            rx = cx_l + px0 * math.cos(rot) - py0 * math.sin(rot)
            ry = cy_l + px0 * math.sin(rot) + py0 * math.cos(rot)
            pts.append((rx, ry))
        dl.polygon(pts, fill=(r, g, b, 255))
        # Subtle sunlit center vein
        vx1 = cx_l - math.cos(rot) * ll * 0.38
        vy1 = cy_l - math.sin(rot) * ll * 0.38
        vx2 = cx_l + math.cos(rot) * ll * 0.38
        vy2 = cy_l + math.sin(rot) * ll * 0.38
        dl.line((vx1, vy1, vx2, vy2), fill=(min(255, r + 32), min(255, g + 34), min(255, b + 14), 255), width=3)
    img_leaf.save(TEX_DIR / 'brazil_canopy_rgba.png')

    # D. Tropical Palm Frond (RGBA 512x1024 — Ref 05 palms!)
    PW, PH = 512, 1024
    img_p = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
    dp = ImageDraw.Draw(img_p)
    # Central petiole spine
    dp.line((PW // 2, PH - 10, PW // 2, 36), fill=(98, 128, 42, 255), width=12)
    for side in (-1, 1):
        for i in range(22):
            t_f = i / 21.0
            y0 = int(PH * (0.92 - t_f * 0.86))
            flen = (PW * 0.44) * math.sin(max(0.08, t_f) * math.pi) ** 0.58 + 26
            ang_f = side * (0.95 - 0.45 * t_f)
            x1 = PW // 2 + math.sin(ang_f) * flen
            y1 = y0 - math.cos(ang_f) * flen * 0.52
            w_f = 16 * (1.0 - 0.35 * t_f)
            sun = 0.3 + 0.7 * t_f
            col = (int(48 + 86 * sun), int(112 + 82 * sun), int(34 + 28 * sun), 255)
            poly = [
                (PW // 2, y0 - w_f * 0.45),
                (PW // 2 + (x1 - PW // 2) * 0.55, y0 + (y1 - y0) * 0.45 - w_f * 0.55),
                (x1, y1),
                (PW // 2 + (x1 - PW // 2) * 0.55, y0 + (y1 - y0) * 0.45 + w_f * 0.45),
                (PW // 2, y0 + w_f * 0.45),
            ]
            dp.polygon(poly, fill=col)
    img_p.save(TEX_DIR / 'brazil_palm_rgba.png')

    # E. Cascading Waterfall Curtain Texture (RGBA 512x1024 — Ref 04 & 05!)
    WW, WH = 512, 1024
    ny = fbm2d(WH, WW, (4, 8, 20), seed=330)
    # Vertical cascading streaks!
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    u = xx / WW
    v = yy / WH
    streaks = 0.5 + 0.5 * np.sin((u * 18.0 + 0.35 * ny) * math.tau)
    fine_s = 0.5 + 0.5 * np.sin((u * 44.0 - 0.4 * ny) * math.tau)
    foam_bot = np.clip((v - 0.72) / 0.28, 0.0, 1.0)
    foam_top = np.clip((0.14 - v) / 0.14, 0.0, 1.0)
    edge_fade = np.sin(np.clip(u, 0, 1) * math.pi) ** 0.55
    intensity = np.clip(0.45 * streaks + 0.30 * fine_s + 0.35 * ny + 0.55 * foam_bot + 0.30 * foam_top, 0.0, 1.0)
    alpha_w = np.clip(edge_fade * (0.48 + 0.52 * intensity), 0.0, 0.94)
    c_water = np.array([0.42, 0.92, 0.92], dtype=np.float32)
    c_foam = np.array([0.94, 0.99, 1.00], dtype=np.float32)
    w_rgb = c_water * (1.0 - intensity[..., None] * 0.75) + c_foam * (intensity[..., None] * 0.75)
    w_rgba = np.concatenate([np.clip(w_rgb * 255, 0, 255), np.clip(alpha_w[..., None] * 255, 0, 255)], axis=-1).astype(np.uint8)
    Image.fromarray(w_rgba, 'RGBA').save(TEX_DIR / 'brazil_waterfall_rgba.png')
    print('[TEX] Floresta do Brasil PBR textures generated')


if __name__ == '__main__':
    gen_beijaluz_textures()
    gen_guardian_textures()
    gen_brazil_forest_textures()
    print('[TEX] ALL Phase 1 textures ready in', TEX_DIR)
