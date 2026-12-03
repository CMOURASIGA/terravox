#!/usr/bin/env python3
"""Gera o conjunto de texturas PBR de alta resolucao (2048/1024px) para a Prova de Conceito
da Iara (work/terravox-art-direction-reset), alinhado 1:1 ao mapa UV oficial CC0 do MakeHuman/MPFB2.
"""
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent
TEX_DIR = ROOT / 'textures'
TEX_DIR.mkdir(parents=True, exist_ok=True)

MPFB_TEX = Path('/home/antigravity/.cache/mpfb2/repo/src/mpfb/data/textures')
MH_EYE_TEX = Path('/home/antigravity/.cache/mpfb2/mh_assets/makehuman/data/eyes/materials/brown_eye.png')


def load_mask(name: str, size=(2048, 2048), blur: float = 0.0) -> np.ndarray:
    im = Image.open(MPFB_TEX / name).convert('L').resize(size, Image.Resampling.BILINEAR)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur))
    return np.asarray(im, dtype=np.float32) / 255.0


def height_to_normal(h: np.ndarray, strength: float = 2.0) -> Image.Image:
    gy, gx = np.gradient(h)
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    r = np.clip((nx / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip((ny / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    b = np.clip((nz / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([r, g, b], axis=-1), mode='RGB')


def generate_skin_textures():
    """Textura de pele estilizada quente (2048x2048) alinhada 1:1 ao UV CC0 MakeHuman/MPFB2."""
    W = H = 2048
    rng = np.random.default_rng(42)

    # Base quente brasileira/solar estilizada (Ref 01: pele calorosa e rica sob iluminacao de estudio/floresta)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 208.0 / 255.0
    base[..., 1] = 148.0 / 255.0
    base[..., 2] = 114.0 / 255.0

    # Variacao organica sutil de tom de pele (mottling suave, nao uniforme plastico)
    low = rng.normal(0.0, 1.0, (128, 128)).astype(np.float32)
    low_im = Image.fromarray(np.clip((low * 0.25 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    low_im = low_im.filter(ImageFilter.GaussianBlur(radius=14))
    mottle = (np.asarray(low_im, dtype=np.float32) / 255.0 - 0.5) * 2.0
    base[..., 0] += mottle * 0.025
    base[..., 1] += mottle * 0.018
    base[..., 2] += mottle * 0.015

    # Mascaras anatomicas exatas do MakeHuman UV (face orientada com testa em x=1530 e queixo em x=1999, centro y=1058)
    m_face = load_mask('mpfb_face.jpg', (W, H), blur=12.0)
    m_eyelids = load_mask('mpfb_eyelids.jpg', (W, H), blur=2.0)
    m_lips = load_mask('mpfb_lips.jpg', (W, H), blur=3.0)
    m_lips_core = load_mask('mpfb_lips.jpg', (W, H), blur=1.0)
    m_ears = load_mask('mpfb_ears.jpg', (W, H), blur=6.0)
    m_nails = load_mask('mpfb_fingernails.jpg', (W, H), blur=1.5)
    m_mouth_in = load_mask('mpfb_inside-mouth.jpg', (W, H), blur=2.0)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Luminosidade suave no centro do rosto (testa, ponte nasal, queixo)
    g_face_lit = np.exp(-(((xx - 1755.0) / 145.0) ** 2 + ((yy - 1058.0) / 155.0) ** 2)) * m_face
    base[..., 0] += g_face_lit * 0.032
    base[..., 1] += g_face_lit * 0.022
    base[..., 2] += g_face_lit * 0.016

    # Rubor quente e natural nas macas do rosto e ponta do nariz (Ref 01)
    g_cheek_l = np.exp(-(((xx - 1785.0) / 48.0) ** 2 + ((yy - 975.0) / 54.0) ** 2)) * m_face
    g_cheek_r = np.exp(-(((xx - 1785.0) / 48.0) ** 2 + ((yy - 1142.0) / 54.0) ** 2)) * m_face
    g_nose_tip = np.exp(-(((xx - 1788.0) / 22.0) ** 2 + ((yy - 1058.0) / 22.0) ** 2)) * m_face
    blush = np.clip(g_cheek_l + g_cheek_r + g_nose_tip * 0.55, 0.0, 1.0)
    blush_col = np.array([202.0 / 255.0, 104.0 / 255.0, 82.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - blush[..., None] * 0.42) + blush_col * (blush[..., None] * 0.42)

    # Sombra delicada de orbita ocular e concavo das palpebras (profundidade cinematografica Kena)
    g_orb_l = np.exp(-(((xx - 1712.0) / 24.0) ** 2 + ((yy - 1004.0) / 38.0) ** 2))
    g_orb_r = np.exp(-(((xx - 1712.0) / 24.0) ** 2 + ((yy - 1112.0) / 38.0) ** 2))
    orb = np.clip(g_orb_l + g_orb_r, 0.0, 1.0)
    orb_col = np.array([128.0 / 255.0, 78.0 / 255.0, 60.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - orb[..., None] * 0.44) + orb_col * (orb[..., None] * 0.44)

    # Delineado natural de raiz dos cilios sobre mpfb_eyelids.jpg (integra olhos as palpebras!)
    lid_col = np.array([46.0 / 255.0, 24.0 / 255.0, 16.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_eyelids[..., None] * 0.72) + lid_col * (m_eyelids[..., None] * 0.72)

    # Sobrancelhas cheias, arqueadas e com textura de fios pintadas diretamente sobre o arco superciliar UV 2048x2048
    # (ZERO clipping de malha, 100% nitidez em Cycles e WebGL2! L-brow: y=950..1030, R-brow: y=1086..1166)
    brow_mask = np.zeros((H, W), dtype=np.float32)
    for side_sign in (-1.0, 1.0):
        # t=0 interno (perto da ponte nasal y=1030 / 1086) -> t=1 externo (tempora y=950 / 1166)
        y_inner = 1058.0 + side_sign * 28.0
        y_outer = 1058.0 + side_sign * 106.0
        t_y = (yy - y_inner) / (y_outer - y_inner)
        in_range = (t_y >= 0.0) & (t_y <= 1.0)
        tc = np.clip(t_y, 0.0, 1.0)
        # Arqueamento natural suave (menor x = mais alto na testa!)
        x_center = 1682.0 - 11.5 * np.sin((tc ** 0.85) * math.pi) + 4.5 * np.clip((tc - 0.65) / 0.35, 0.0, 1.0)
        # Espessura cheia natural no inicio/meio, afinando elegantemente na cauda
        half_w = 6.8 * (1.0 - 0.62 * (tc ** 1.6)) * np.clip(tc / 0.08, 0.35, 1.0) * np.clip((1.0 - tc) / 0.14, 0.0, 1.0)
        dx_norm = np.abs(xx - x_center) / (half_w + 1e-4)
        # Micro-fios naturais inclinados
        hairs = 0.78 + 0.22 * np.sin((tc * 68.0 + (xx - x_center) * 0.55) * math.pi)
        bm_side = np.where(in_range, np.clip((1.0 - dx_norm ** 2.2) * hairs, 0.0, 1.0), 0.0)
        brow_mask = np.maximum(brow_mask, bm_side)
    # Suaviza levemente as bordas dos fios (1px)
    bm_img = Image.fromarray(np.clip(brow_mask * 255.0, 0, 255).astype(np.uint8), mode='L').filter(ImageFilter.GaussianBlur(radius=1.1))
    brow_mask = np.asarray(bm_img, dtype=np.float32) / 255.0
    brow_col = np.array([58.0 / 255.0, 32.0 / 255.0, 18.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - brow_mask[..., None] * 0.88) + brow_col * (brow_mask[..., None] * 0.88)

    # Labios naturais esculpidos (tom terracota-rosado natural da Ref 01 com centro suave e destaque inferior)
    lip_col = np.array([182.0 / 255.0, 96.0 / 255.0, 84.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_lips[..., None] * 0.78) + lip_col * (m_lips[..., None] * 0.78)
    lip_seam = np.exp(-(((xx - 1861.0) / 6.0) ** 2)) * m_lips_core
    base *= (1.0 - lip_seam[..., None] * 0.28)
    lip_hi = np.exp(-(((xx - 1876.0) / 11.0) ** 2 + ((yy - 1058.0) / 26.0) ** 2)) * m_lips_core
    base += lip_hi[..., None] * np.array([0.06, 0.04, 0.035], dtype=np.float32)

    # Interior da boca escuro quente
    mouth_col = np.array([64.0 / 255.0, 24.0 / 255.0, 22.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_mouth_in[..., None] * 0.88) + mouth_col * (m_mouth_in[..., None] * 0.88)

    # Orelhas levemente mais rosadas/quentes
    ear_col = np.array([196.0 / 255.0, 124.0 / 255.0, 98.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_ears[..., None] * 0.26) + ear_col * (m_ears[..., None] * 0.26)

    # Unhas naturais limpas
    nail_col = np.array([224.0 / 255.0, 186.0 / 255.0, 170.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_nails[..., None] * 0.55) + nail_col * (m_nails[..., None] * 0.55)

    albedo_img = Image.fromarray(np.clip(base * 255.0, 0, 255).astype(np.uint8), mode='RGB')
    albedo_img.save(TEX_DIR / 'iara_skin_albedo.png')

    # Mapa de Roughness (aveludado 0.58 na pele, 0.34 nos labios — ZERO plastico!)
    rough = np.full((H, W), 0.58, dtype=np.float32) + mottle * 0.04
    rough = rough * (1.0 - m_lips * 0.42) + 0.34 * (m_lips * 0.42)
    rough = rough * (1.0 - g_nose_tip * 0.22) + 0.44 * (g_nose_tip * 0.22)
    rough = rough * (1.0 - m_nails * 0.50) + 0.25 * (m_nails * 0.50)
    rough_img = Image.fromarray(np.clip(rough * 255.0, 0, 255).astype(np.uint8), mode='L').resize((1024, 1024), Image.Resampling.BILINEAR)
    rough_img.save(TEX_DIR / 'iara_skin_rough.png')

    # Micro-textura sutil de poros/pele para normal map (1024x1024)
    pores = rng.normal(0.0, 1.0, (512, 512)).astype(np.float32)
    pores_im = Image.fromarray(np.clip((pores * 0.2 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.Resampling.BILINEAR)
    pores_im = pores_im.filter(ImageFilter.GaussianBlur(radius=0.8))
    h_skin = np.asarray(pores_im, dtype=np.float32) / 255.0
    height_to_normal(h_skin, strength=0.35).save(TEX_DIR / 'iara_skin_normal.png')
    print('[TEX] Skin PBR textures saved')


def generate_eye_texture():
    """Aprimora a textura CC0 brown_eye.png para castanho-ambar natural rico (sem puxar para vermelho)."""
    im = Image.open(MH_EYE_TEX).convert('RGBA').resize((512, 512), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32) / 255.0
    rgb = arr[..., :3]
    a = arr[..., 3:4]
    # Identifica pixels da iris (nao-esclera: mais escuros e coloridos que o branco do olho)
    lum = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
    iris_mask = np.clip((0.68 - lum) / 0.25, 0.0, 1.0)[..., None]
    # Corrige o tom castanho para ambar-chocolate quente natural (reduz vermelho excessivo, aprofunda anel limbal)
    warm_brown = np.stack([
        rgb[..., 0] * 0.68,
        rgb[..., 1] * 0.72,
        rgb[..., 2] * 0.58,
    ], axis=-1)
    rgb = rgb * (1.0 - iris_mask) + warm_brown * iris_mask
    rgb = np.clip((rgb - 0.5) * 1.12 + 0.5, 0.0, 1.0)
    out = np.concatenate([rgb, a], axis=-1)
    Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), mode='RGBA').save(TEX_DIR / 'iara_eye_albedo.png')
    print('[TEX] Eye RGBA albedo saved (warm chestnut-brown)')


def generate_hair_card_textures():
    """Texturas 1024x1024 RGBA combinadas de Hair Cards, Sobrancelhas cheias naturais e Cilios (100% compativeis com glTF 2.0!)."""
    W = H = 1024
    rng = np.random.default_rng(108)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)  # 0..1 largura do card
    v = yy / (H - 1)  # 0=raiz (topo) -> 1=ponta (base)

    albedo = np.zeros((H, W, 3), dtype=np.float32)
    alpha = np.zeros((H, W), dtype=np.float32)
    height = np.zeros((H, W), dtype=np.float32)

    num_strands = 240
    for _ in range(num_strands):
        cx = rng.uniform(0.06, 0.94)
        edge_dist = abs(cx - 0.5) * 2.0
        max_len = rng.uniform(0.72, 0.99) - edge_dist * rng.uniform(0.08, 0.28)
        width = rng.uniform(0.009, 0.022)
        wave_amp = rng.uniform(0.005, 0.020)
        wave_freq = rng.uniform(1.4, 3.0) * math.pi
        wave_ph = rng.uniform(0.0, math.pi * 2.0)

        strand_x = cx + np.sin(v * wave_freq + wave_ph) * wave_amp * (0.25 + 0.75 * v)
        taper = np.clip((max_len - v) / 0.24, 0.0, 1.0)
        w_cur = width * (0.38 + 0.62 * taper)
        dist = np.abs(u - strand_x) / (w_cur + 1e-5)
        prof = np.clip(1.0 - dist * dist, 0.0, 1.0)
        len_mask = np.clip((max_len - v) / 0.06, 0.0, 1.0) * np.clip(v / 0.025, 0.0, 1.0)
        s_a = prof * len_mask

        # Paleta castanho-mel natural rico (Ref 01: raiz castanho profundo -> pontas levemente iluminadas)
        tone = rng.uniform(0.0, 1.0)
        r_col = 0.22 + 0.16 * tone + 0.05 * v
        g_col = 0.115 + 0.095 * tone + 0.03 * v
        b_col = 0.060 + 0.050 * tone + 0.015 * v
        sheen = np.exp(-(((v - (0.34 + 0.14 * np.sin(cx * 8.0))) / 0.16) ** 2)) * 0.06
        col = np.stack([r_col + sheen, g_col + sheen * 0.75, b_col + sheen * 0.45], axis=-1)

        s_h = s_a * rng.uniform(0.55, 1.0)
        mask = s_h > height
        albedo[mask] = col[mask]
        height = np.maximum(height, s_h)
        alpha = np.maximum(alpha, np.clip(s_a * 1.55, 0.0, 1.0))

    root_fill = np.clip((0.26 - v) / 0.14, 0.0, 1.0) * np.clip(1.0 - ((u - 0.5) / 0.47) ** 6, 0.0, 1.0)
    alpha = np.maximum(alpha, root_fill * 0.94)
    empty = (albedo.sum(axis=-1) < 0.01)
    albedo[empty] = np.array([0.20, 0.105, 0.055], dtype=np.float32)

    hair_rgba = np.concatenate([albedo, alpha[..., None]], axis=-1)
    Image.fromarray(np.clip(hair_rgba * 255.0, 0, 255).astype(np.uint8), mode='RGBA').save(TEX_DIR / 'iara_hair_rgba.png')
    height_to_normal(height, strength=2.4).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_hair_normal.png')
    # Roughness natural suave (0.52..0.72 -> sem reflexos brancos duros de plastico!)
    rough = np.clip(0.68 - height * 0.14, 0.50, 0.74)
    Image.fromarray((rough * 255.0).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_hair_rough.png')

    # Sobrancelha cheia, macia e natural (Ref 01 — RGBA 512x256, preenchimento central continuo + bordas em fios!)
    bw, bh = 512, 256
    byy, bxx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    bu = bxx / (bw - 1)  # 0=interno (nariz) -> 1=externo (tempora)
    bv = byy / (bh - 1)  # 0=topo -> 1=base
    # Centro vertical limpo com leve arqueamento interno e afinamento suave na cauda
    center_v = 0.54 - 0.12 * np.sin(bu * math.pi) + 0.08 * np.clip((bu - 0.62) / 0.38, 0.0, 1.0)
    half_band = 0.28 * (1.0 - 0.62 * (bu ** 1.7)) * np.clip(bu / 0.08, 0.25, 1.0) * np.clip((1.0 - bu) / 0.12, 0.0, 1.0)
    dist_v = np.abs(bv - center_v) / (half_band + 1e-4)
    # Nucleo macio + textura de pelinhos finos inclinados
    hair_fib = 0.80 + 0.20 * np.sin((bu * 95.0 + bv * 32.0) * math.pi)
    b_alpha = np.clip((1.0 - dist_v ** 2.2) * hair_fib, 0.0, 1.0)
    b_rgb = np.zeros((bh, bw, 3), dtype=np.float32)
    b_rgb[..., 0] = 0.21 + 0.05 * hair_fib
    b_rgb[..., 1] = 0.115 + 0.03 * hair_fib
    b_rgb[..., 2] = 0.062 + 0.018 * hair_fib
    b_rgba = np.concatenate([b_rgb, b_alpha[..., None]], axis=-1)
    Image.fromarray(np.clip(b_rgba * 255.0, 0, 255).astype(np.uint8), mode='RGBA').save(TEX_DIR / 'iara_brow_rgba.png')

    # Cilios suaves em RGBA unico (512x128)
    lw, lh = 512, 128
    l_alpha = Image.new('L', (lw, lh), 0)
    ld = ImageDraw.Draw(l_alpha)
    for i in range(74):
        t = i / 73.0
        x0 = int(16 + t * (lw - 32))
        length = int((0.48 + 0.52 * math.sin(t * math.pi)) * (lh * 0.84))
        lean = int((t - 0.45) * 26)
        ld.line([(x0, lh - 4), (x0 + lean, lh - 4 - length)], fill=240, width=3)
    l_alpha = l_alpha.filter(ImageFilter.GaussianBlur(radius=0.8))
    l_a_arr = np.asarray(l_alpha, dtype=np.uint8)
    l_rgba = np.zeros((lh, lw, 4), dtype=np.uint8)
    l_rgba[..., 0] = 24
    l_rgba[..., 1] = 14
    l_rgba[..., 2] = 9
    l_rgba[..., 3] = l_a_arr
    Image.fromarray(l_rgba, mode='RGBA').save(TEX_DIR / 'iara_lash_rgba.png')
    print('[TEX] Hair card, brow & eyelash RGBA textures saved')


def generate_fabric_and_leather_textures():
    """Gera texturas PBR 1024x1024 de la/linho verde-esmeralda, linho creme e couro castanho costurado."""
    W = H = 1024
    rng = np.random.default_rng(77)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # 1. Tecido verde-esmeralda tramado (sarja/linho fosco organico da Ref 01 — ZERO plastico!)
    weave = (
        np.sin((xx + yy) * 0.42) * 0.35
        + np.sin((xx - yy) * 0.42) * 0.20
        + np.sin(xx * 0.85) * 0.22
        + np.sin(yy * 0.85) * 0.22
    ) * 0.5 + 0.5
    macro = rng.normal(0.0, 1.0, (64, 64)).astype(np.float32)
    macro_im = Image.fromarray(np.clip((macro * 0.25 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    m_arr = np.asarray(macro_im, dtype=np.float32) / 255.0 - 0.5

    em = np.zeros((H, W, 3), dtype=np.float32)
    em[..., 0] = 0.145 + 0.032 * weave + 0.045 * m_arr
    em[..., 1] = 0.365 + 0.055 * weave + 0.065 * m_arr
    em[..., 2] = 0.255 + 0.042 * weave + 0.045 * m_arr
    # Barra delicada com costura dupla verde-dourada suave na base (v > 0.90)
    v = yy / (H - 1)
    trim = ((v > 0.915) & (v < 0.928)) | ((v > 0.952) & (v < 0.964))
    em[trim] = np.array([0.46, 0.44, 0.26], dtype=np.float32)
    # Escurecimento sutil na borda inferior (terra/sombra natural de roupa de exploradora)
    hem_ao = np.clip((v - 0.82) / 0.18, 0.0, 1.0)
    em *= (1.0 - hem_ao[..., None] * 0.18)

    Image.fromarray(np.clip(em * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_emerald_albedo.png')
    height_to_normal(weave * 0.7 + m_arr * 0.3, strength=1.6).save(TEX_DIR / 'iara_emerald_normal.png')
    em_rough = np.clip(0.84 - 0.08 * weave + 0.06 * m_arr, 0.72, 0.95)
    Image.fromarray((em_rough * 255.0).astype(np.uint8), mode='L').save(TEX_DIR / 'iara_emerald_rough.png')

    # 2. Linho creme natural (tunica interna e mangas fofas)
    cr = np.zeros((H, W, 3), dtype=np.float32)
    cr[..., 0] = 0.84 + 0.045 * weave + 0.05 * m_arr
    cr[..., 1] = 0.79 + 0.042 * weave + 0.05 * m_arr
    cr[..., 2] = 0.69 + 0.038 * weave + 0.045 * m_arr
    Image.fromarray(np.clip(cr * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_cream_albedo.png')
    height_to_normal(weave * 0.65 + m_arr * 0.35, strength=1.35).save(TEX_DIR / 'iara_cream_normal.png')
    cr_rough = np.clip(0.86 - 0.06 * weave + 0.05 * m_arr, 0.76, 0.95)
    Image.fromarray((cr_rough * 255.0).astype(np.uint8), mode='L').save(TEX_DIR / 'iara_cream_rough.png')

    # 3. Couro castanho envelhecido com granulado organico e costura (cinto, alca, bracadeiras, botas)
    grain = rng.normal(0.0, 1.0, (256, 256)).astype(np.float32)
    grain_im = Image.fromarray(np.clip((grain * 0.28 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    grain_im = grain_im.filter(ImageFilter.GaussianBlur(radius=1.1))
    g_arr = np.asarray(grain_im, dtype=np.float32) / 255.0

    le = np.zeros((H, W, 3), dtype=np.float32)
    le[..., 0] = 0.36 + 0.07 * g_arr + 0.07 * m_arr
    le[..., 1] = 0.21 + 0.045 * g_arr + 0.045 * m_arr
    le[..., 2] = 0.125 + 0.028 * g_arr + 0.03 * m_arr
    Image.fromarray(np.clip(le * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_leather_albedo.png')
    height_to_normal(g_arr * 0.8 + m_arr * 0.2, strength=2.2).save(TEX_DIR / 'iara_leather_normal.png')
    le_rough = np.clip(0.56 + 0.14 * (1.0 - g_arr) + 0.08 * m_arr, 0.42, 0.76)
    Image.fromarray((le_rough * 255.0).astype(np.uint8), mode='L').save(TEX_DIR / 'iara_leather_rough.png')

    # 4. Casca organica viva para o cajado (reaproveita textura CC0 ou gera fibra lenhosa)
    bark_fib = np.sin(xx * 0.18 + np.sin(yy * 0.035) * 5.0) * 0.5 + 0.5
    bk = np.zeros((H, W, 3), dtype=np.float32)
    bk[..., 0] = 0.26 + 0.10 * bark_fib + 0.06 * m_arr
    bk[..., 1] = 0.18 + 0.07 * bark_fib + 0.045 * m_arr
    bk[..., 2] = 0.11 + 0.04 * bark_fib + 0.03 * m_arr
    Image.fromarray(np.clip(bk * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_bark_albedo.png')
    height_to_normal(bark_fib * 0.7 + g_arr * 0.3, strength=3.0).save(TEX_DIR / 'iara_bark_normal.png')
    print('[TEX] Fabric, leather & bark PBR textures saved')


if __name__ == '__main__':
    generate_skin_textures()
    generate_eye_texture()
    generate_hair_card_textures()
    generate_fabric_and_leather_textures()
    print('[TEX] ALL Iara PoC PBR textures generated in', TEX_DIR)
