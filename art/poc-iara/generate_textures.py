#!/usr/bin/env python3
"""Gera texturas PBR de alta fidelidade para o refinamento artistico da Iara (PoC v2 — direcao Kena / Ref 01).
Todos os mapas sao alinhados 1:1 ao UV oficial CC0 do MakeHuman (`base.obj` e `high-poly.obj`)."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
TEX_DIR = ROOT / 'textures'
TEX_DIR.mkdir(parents=True, exist_ok=True)

MPFB_MASKS = Path('/home/antigravity/.cache/mpfb2/repo/src/mpfb/data/textures')
MH_EYE_TEX = Path('/home/antigravity/.cache/mpfb2/mh_assets/makehuman/data/eyes/materials/brown_eye.png')


def load_mask(name: str, size=(2048, 2048), blur=0.0) -> np.ndarray:
    im = Image.open(MPFB_MASKS / name).convert('L').resize(size, Image.Resampling.BILINEAR)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur))
    return np.asarray(im, dtype=np.float32) / 255.0


def height_to_normal(h: np.ndarray, strength: float = 2.5) -> Image.Image:
    gy, gx = np.gradient(h)
    nx = -gx * strength
    ny = -gy * strength
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    r = np.clip((nx / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    g = np.clip((-ny / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    b = np.clip((nz / norm * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([r, g, b], axis=-1), mode='RGB')


def generate_skin_textures():
    """Pele estilizada quente brasileira (2048x2048) com rubor organico, sardas sutis, AO facial
    pictorico e sobrancelhas naturais confiantes (Ref 01 / direcao Kena — zero aspecto de boneca!)."""
    W = H = 2048
    rng = np.random.default_rng(42)

    # Tom base caloroso brasileiro (dourado-oliva suave sob sol da mata, nunca porcelana palida!)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 204.0 / 255.0
    base[..., 1] = 143.0 / 255.0
    base[..., 2] = 108.0 / 255.0

    # Variacao pictorica suave de pigmentacao (quebra totalmente o aspecto plastico/uniforme de boneca)
    low = rng.normal(0.0, 1.0, (96, 96)).astype(np.float32)
    low_im = Image.fromarray(np.clip((low * 0.25 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    low_im = low_im.filter(ImageFilter.GaussianBlur(radius=16))
    mottle = (np.asarray(low_im, dtype=np.float32) / 255.0 - 0.5) * 2.0
    base[..., 0] += mottle * 0.030
    base[..., 1] += mottle * 0.022
    base[..., 2] += mottle * 0.017

    m_face = load_mask('mpfb_face.jpg', (W, H), blur=12.0)
    m_eyelids = load_mask('mpfb_eyelids.jpg', (W, H), blur=1.8)
    m_lips = load_mask('mpfb_lips.jpg', (W, H), blur=2.8)
    m_lips_core = load_mask('mpfb_lips.jpg', (W, H), blur=0.8)
    m_ears = load_mask('mpfb_ears.jpg', (W, H), blur=6.0)
    m_nails = load_mask('mpfb_fingernails.jpg', (W, H), blur=1.5)
    m_mouth_in = load_mask('mpfb_inside-mouth.jpg', (W, H), blur=2.0)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Iluminacao suave no centro do rosto (testa, ponte nasal, macas superiores, queixo)
    g_forehead = np.exp(-(((xx - 1630.0) / 80.0) ** 2 + ((yy - 1058.0) / 115.0) ** 2)) * m_face
    g_nose_bridge = np.exp(-(((xx - 1758.0) / 48.0) ** 2 + ((yy - 1058.0) / 20.0) ** 2)) * m_face
    g_chin_hi = np.exp(-(((xx - 1938.0) / 36.0) ** 2 + ((yy - 1058.0) / 44.0) ** 2)) * m_face
    lit = np.clip(g_forehead * 0.65 + g_nose_bridge * 0.85 + g_chin_hi * 0.55, 0.0, 1.0)
    base[..., 0] += lit * 0.042
    base[..., 1] += lit * 0.032
    base[..., 2] += lit * 0.022

    # Rubor quente estilizado nas macas do rosto, ponte do nariz e queixo (vitalidade Kena / Ref 01!)
    g_cheek_l = np.exp(-(((xx - 1782.0) / 52.0) ** 2 + ((yy - 970.0) / 60.0) ** 2)) * m_face
    g_cheek_r = np.exp(-(((xx - 1782.0) / 52.0) ** 2 + ((yy - 1146.0) / 60.0) ** 2)) * m_face
    g_nose_tip = np.exp(-(((xx - 1786.0) / 25.0) ** 2 + ((yy - 1058.0) / 26.0) ** 2)) * m_face
    blush = np.clip(g_cheek_l + g_cheek_r + g_nose_tip * 0.72, 0.0, 1.0)
    blush_col = np.array([198.0 / 255.0, 96.0 / 255.0, 74.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - blush[..., None] * 0.44) + blush_col * (blush[..., None] * 0.44)

    # Sardas sutis e organicas sobre a ponte do nariz e macas superiores (personalidade aventureira natural!)
    freckle_layer = Image.new('L', (W, H), 0)
    fd = ImageDraw.Draw(freckle_layer)
    for _ in range(95):
        fx = float(rng.normal(1778.0, 24.0))
        fy = float(rng.normal(1058.0, 82.0))
        if 1735 < fx < 1820 and 920 < fy < 1196:
            r_px = float(rng.uniform(1.6, 3.4))
            val = int(rng.uniform(45, 115))
            fd.ellipse([fx - r_px, fy - r_px, fx + r_px, fy + r_px], fill=val)
    freckle_layer = freckle_layer.filter(ImageFilter.GaussianBlur(radius=1.1))
    freck = (np.asarray(freckle_layer, dtype=np.float32) / 255.0) * m_face
    freck_col = np.array([124.0 / 255.0, 72.0 / 255.0, 46.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - freck[..., None] * 0.48) + freck_col * (freck[..., None] * 0.48)

    # Profundidade pictorica de orbita ocular, concavo da palpebra superior, narinas e cantos da boca (AO quente!)
    g_orb_l = np.exp(-(((xx - 1708.0) / 24.0) ** 2 + ((yy - 1002.0) / 40.0) ** 2))
    g_orb_r = np.exp(-(((xx - 1708.0) / 24.0) ** 2 + ((yy - 1114.0) / 40.0) ** 2))
    # Concavo da palpebra superior (da profundidade real ao olhar estilizado!)
    g_crease_l = np.exp(-(((xx - 1696.0) / 7.5) ** 2 + ((yy - 1002.0) / 34.0) ** 2))
    g_crease_r = np.exp(-(((xx - 1696.0) / 7.5) ** 2 + ((yy - 1114.0) / 34.0) ** 2))
    # Sombra quente sob o nariz / narinas
    g_nostril = np.exp(-(((xx - 1812.0) / 14.0) ** 2 + ((yy - 1058.0) / 26.0) ** 2))
    # Sombra suave abaixo do labio inferior (realca o volume esculpido do queixo e labio!)
    g_underlip = np.exp(-(((xx - 1898.0) / 15.0) ** 2 + ((yy - 1058.0) / 34.0) ** 2))
    # Cantos do sorriso (suave profundidade expressiva)
    g_corner_l = np.exp(-(((xx - 1860.0) / 10.0) ** 2 + ((yy - 1012.0) / 11.0) ** 2))
    g_corner_r = np.exp(-(((xx - 1860.0) / 10.0) ** 2 + ((yy - 1104.0) / 11.0) ** 2))
    ao_face = np.clip(
        (g_orb_l + g_orb_r) * 0.46
        + (g_crease_l + g_crease_r) * 0.55
        + g_nostril * 0.42
        + g_underlip * 0.34
        + (g_corner_l + g_corner_r) * 0.35,
        0.0,
        1.0,
    )
    ao_col = np.array([112.0 / 255.0, 62.0 / 255.0, 44.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - ao_face[..., None] * 0.62) + ao_col * (ao_face[..., None] * 0.62)

    # Sombra quente na base do pescoco / clavicula (ancora a cabeca ao corpo sob qualquer luz!)
    g_neck_ao = np.exp(-(((xx - 2015.0) / 55.0) ** 2 + ((yy - 1058.0) / 180.0) ** 2))
    base = base * (1.0 - g_neck_ao[..., None] * 0.20) + ao_col * (g_neck_ao[..., None] * 0.20)

    # Delineado natural de raiz dos cilios sobre mpfb_eyelids.jpg (integra olhos as palpebras com calor!)
    lid_col = np.array([38.0 / 255.0, 20.0 / 255.0, 14.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_eyelids[..., None] * 0.80) + lid_col * (m_eyelids[..., None] * 0.80)

    # Sobrancelhas naturais, expressivas e cheias (Ref 01: mais retas e determinadas, fios inclinados reais!)
    # L-brow: y=948..1030, R-brow: y=1086..1168; x menor = mais alto na testa!
    brow_img = Image.new('L', (W, H), 0)
    bd = ImageDraw.Draw(brow_img)
    for side_sign in (-1.0, 1.0):
        y_inner = 1058.0 + side_sign * 27.0
        y_outer = 1058.0 + side_sign * 108.0
        # 1. Base difusa suave da sobrancelha (formato limpo e elegante da Ref 01)
        pts_top = []
        pts_bot = []
        for i in range(20):
            t = i / 19.0
            yp = y_inner + (y_outer - y_inner) * t
            xc = 1685.0 - 6.8 * math.sin((t ** 0.9) * math.pi * 0.88) + 4.5 * max(0.0, (t - 0.62) / 0.38) ** 1.3
            hw = 5.4 * (1.0 - 0.66 * (t ** 1.70)) * min(1.0, 0.45 + t * 5.0)
            pts_top.append((xc - hw, yp))
            pts_bot.append((xc + hw, yp))
        bd.polygon(pts_top + list(reversed(pts_bot)), fill=165)

        # 2. 95 fios delicados inclinados de sobrancelha (acabamento natural sem aspecto arrepiado!)
        for k in range(95):
            t = k / 94.0
            yp = y_inner + (y_outer - y_inner) * t
            xc = 1685.0 - 6.8 * math.sin((t ** 0.9) * math.pi * 0.88) + 4.5 * max(0.0, (t - 0.62) / 0.38) ** 1.3
            hw = 5.6 * (1.0 - 0.66 * (t ** 1.70)) * min(1.0, 0.50 + t * 4.5)
            x0 = xc + float(rng.uniform(-0.35, 0.60)) * hw
            y0 = yp + float(rng.uniform(-1.0, 1.0))
            dx = -hw * float(rng.uniform(0.65, 1.05))
            dy = side_sign * float(rng.uniform(4.0, 8.0)) * (0.45 + 0.75 * t)
            w_stroke = max(1, int(round(2.0 - 0.8 * t)))
            alpha_s = int(rng.uniform(190, 248) * min(1.0, 0.50 + t * 4.0) * min(1.0, (1.0 - t) * 5.5 + 0.15))
            bd.line([(x0, y0), (x0 + dx, y0 + dy)], fill=alpha_s, width=w_stroke)

    brow_img = brow_img.filter(ImageFilter.GaussianBlur(radius=1.05))
    brow_mask = np.asarray(brow_img, dtype=np.float32) / 255.0
    brow_col = np.array([52.0 / 255.0, 28.0 / 255.0, 16.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - brow_mask[..., None] * 0.88) + brow_col * (brow_mask[..., None] * 0.88)

    # Labios esculpidos naturais com gradiente terracota-rosado quente e sombra central suave (Ref 01!)
    lip_col = np.array([178.0 / 255.0, 88.0 / 255.0, 74.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_lips[..., None] * 0.76) + lip_col * (m_lips[..., None] * 0.76)
    lip_seam = np.exp(-(((xx - 1861.0) / 5.5) ** 2)) * m_lips_core
    base *= (1.0 - lip_seam[..., None] * 0.34)
    lip_hi = np.exp(-(((xx - 1877.0) / 10.0) ** 2 + ((yy - 1058.0) / 24.0) ** 2)) * m_lips_core
    base += lip_hi[..., None] * np.array([0.075, 0.048, 0.040], dtype=np.float32)

    mouth_col = np.array([58.0 / 255.0, 22.0 / 255.0, 20.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_mouth_in[..., None] * 0.90) + mouth_col * (m_mouth_in[..., None] * 0.90)

    ear_col = np.array([192.0 / 255.0, 118.0 / 255.0, 92.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_ears[..., None] * 0.28) + ear_col * (m_ears[..., None] * 0.28)

    nail_col = np.array([222.0 / 255.0, 182.0 / 255.0, 166.0 / 255.0], dtype=np.float32)
    base = base * (1.0 - m_nails[..., None] * 0.55) + nail_col * (m_nails[..., None] * 0.55)

    Image.fromarray(np.clip(base * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_skin_albedo.png')

    # Roughness aveludada natural (0.60 pele, 0.34 labios, 0.46 ponta nariz — ZERO plastico!)
    rough = np.full((H, W), 0.60, dtype=np.float32) + mottle * 0.04
    rough = rough * (1.0 - m_lips * 0.44) + 0.34 * (m_lips * 0.44)
    rough = rough * (1.0 - g_nose_tip * 0.22) + 0.46 * (g_nose_tip * 0.22)
    rough = rough * (1.0 - m_nails * 0.50) + 0.25 * (m_nails * 0.50)
    Image.fromarray(np.clip(rough * 255.0, 0, 255).astype(np.uint8), mode='L').resize((1024, 1024), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_skin_rough.png')

    pores = rng.normal(0.0, 1.0, (512, 512)).astype(np.float32)
    pores_im = Image.fromarray(np.clip((pores * 0.18 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.Resampling.BILINEAR)
    pores_im = pores_im.filter(ImageFilter.GaussianBlur(radius=0.9))
    height_to_normal(np.asarray(pores_im, dtype=np.float32) / 255.0, strength=0.30).save(TEX_DIR / 'iara_skin_normal.png')
    print('[TEX] Stylized skin PBR textures saved (with warm freckles, AO & feathered Ref-01 brows)')


def generate_eye_texture():
    """Textura estilizada de olhos Kena/Pixar (1024x1024 -> 512x512) alinhada 1:1 aos 2 globos de `high-poly.obj`:
    - Esclera marfim limpa + sombra suave da palpebra superior (elimina olhar rigido de boneca!)
    - Iris castanho-mel quente profundo (Ref 01: calor humano rico, nao amarelo-claro!) com anel limbal e brilho inferior."""
    W = H = 1024
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rgb = np.zeros((H, W, 3), dtype=np.float32)
    rgb[..., 0] = 0.86
    rgb[..., 1] = 0.83
    rgb[..., 2] = 0.80

    for cx, cy in ((298.0, 725.0), (724.0, 298.0)):
        dx = xx - cx
        dy = yy - cy
        dist = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)

        eye_mask = np.clip((260.0 - dist) / 30.0, 0.0, 1.0)
        sclera_ao = np.clip((dist - 140.0) / 130.0, 0.0, 1.0)
        lid_shadow = np.clip((-dy - 28.0) / 115.0, 0.0, 1.0) * eye_mask
        rgb[..., 0] = rgb[..., 0] * (1.0 - sclera_ao * 0.16 * eye_mask - lid_shadow * 0.34)
        rgb[..., 1] = rgb[..., 1] * (1.0 - sclera_ao * 0.20 * eye_mask - lid_shadow * 0.38)
        rgb[..., 2] = rgb[..., 2] * (1.0 - sclera_ao * 0.22 * eye_mask - lid_shadow * 0.36)

        r_iris = 144.0
        r_norm = dist / r_iris
        iris_m = np.clip((1.03 - r_norm) / 0.06, 0.0, 1.0)

        fib = (
            np.sin(ang * 38.0 + r_norm * 5.0) * 0.35
            + np.sin(ang * 73.0 - r_norm * 8.0) * 0.25
            + np.cos(ang * 19.0 + r_norm * 3.0) * 0.25
            + np.sin(ang * 115.0) * 0.15
        ) * 0.5 + 0.5

        lower_glow = np.clip((dy / r_iris + 0.22) / 1.15, 0.0, 1.0)
        inner_ring = np.exp(-(((r_norm - 0.44) / 0.14) ** 2))
        limbal = np.clip((r_norm - 0.76) / 0.24, 0.0, 1.0)

        # Castanho-avela profundo e quente (Ref 01: calor humano expressivo, sem amarelo excessivo!)
        ir_r = (0.18 + 0.17 * fib + 0.16 * lower_glow + 0.11 * inner_ring) * (1.0 - 0.72 * limbal)
        ir_g = (0.088 + 0.092 * fib + 0.095 * lower_glow + 0.065 * inner_ring) * (1.0 - 0.75 * limbal)
        ir_b = (0.040 + 0.040 * fib + 0.036 * lower_glow + 0.025 * inner_ring) * (1.0 - 0.78 * limbal)

        iris_top_sh = np.clip((-dy / r_iris - 0.10) / 0.85, 0.0, 1.0)
        ir_r *= (1.0 - 0.52 * iris_top_sh)
        ir_g *= (1.0 - 0.54 * iris_top_sh)
        ir_b *= (1.0 - 0.52 * iris_top_sh)

        pupil_m = np.clip((0.36 - r_norm) / 0.05, 0.0, 1.0)
        ir_r = ir_r * (1.0 - pupil_m) + 0.015 * pupil_m
        ir_g = ir_g * (1.0 - pupil_m) + 0.012 * pupil_m
        ir_b = ir_b * (1.0 - pupil_m) + 0.012 * pupil_m

        c1 = np.exp(-((((dx + 44.0) / 14.0) ** 2) + (((dy + 42.0) / 12.0) ** 2)))
        c2 = np.exp(-((((dx - 38.0) / 7.0) ** 2) + (((dy - 46.0) / 7.0) ** 2))) * 0.42
        catch = np.clip(c1 * 0.90 + c2, 0.0, 1.0)
        ir_r = ir_r * (1.0 - catch) + 0.98 * catch
        ir_g = ir_g * (1.0 - catch) + 0.96 * catch
        ir_b = ir_b * (1.0 - catch) + 0.92 * catch

        rgb[..., 0] = rgb[..., 0] * (1.0 - iris_m) + ir_r * iris_m
        rgb[..., 1] = rgb[..., 1] * (1.0 - iris_m) + ir_g * iris_m
        rgb[..., 2] = rgb[..., 2] * (1.0 - iris_m) + ir_b * iris_m

    out_im = Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode='RGB').resize((512, 512), Image.Resampling.LANCZOS)
    out_im.save(TEX_DIR / 'iara_eye_albedo.png')
    print('[TEX] Rich warm chestnut-hazel stylized eyes saved')


def generate_hair_and_lash_textures():
    """Gera texturas PBR para o novo sistema hibrido de cabelo estilo Kena:
    1. `iara_hair_sculpt_*` (1024x1024): mapa continuo de fios esculpidos para o volume 3D + mechas 3D onduladas
       (raiz castanho-cafe profunda -> mechas castanho-avela ricas -> reflexo quente mel nas ondas).
    2. `iara_hair_wisp_rgba.png` (512x512): fios soltos delicados com alfa para acabamento suave da silhueta.
    3. `iara_lash_rgba.png` (512x128): cilios delicados e cheios."""
    W = H = 1024
    rng = np.random.default_rng(2027)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)  # 0..1 ao redor da mecha
    v = yy / (H - 1)  # 0=raiz (topo) -> 1=ponta (base)

    # 1. Textura continua de fios pintados/esculpidos (ZERO gaps, ZERO efeito de fita!)
    strand_h = np.zeros((H, W), dtype=np.float32)
    tone_map = np.zeros((H, W), dtype=np.float32)
    # 160 ranhuras longitudinais organicas ondulantes com multiplas escalas
    for freq, amp, ph, wt in (
        (14.0, 0.015, 0.3, 0.30),
        (29.0, 0.010, 1.7, 0.25),
        (58.0, 0.006, 2.9, 0.22),
        (115.0, 0.003, 0.8, 0.15),
        (210.0, 0.0015, 4.1, 0.08),
    ):
        wave_u = u + np.sin(v * math.pi * (1.8 + freq * 0.012) + ph) * amp
        val = np.sin(wave_u * freq * math.pi * 2.0 + ph) * 0.5 + 0.5
        strand_h += val * wt
        tone_map += (np.cos(wave_u * freq * math.pi * 2.0 + ph * 1.4) * 0.5 + 0.5) * wt

    # Variacao organica suave por mechas
    m_noise = rng.normal(0.0, 1.0, (128, 32)).astype(np.float32)
    m_im = Image.fromarray(np.clip((m_noise * 0.25 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    m_arr = np.asarray(m_im, dtype=np.float32) / 255.0 - 0.5

    # Gradiente natural da raiz (castanho profundo) -> comprimento (castanho quente) -> pontas iluminadas (mel/avela)
    root_dark = np.clip(v / 0.22, 0.0, 1.0)
    tip_warm = np.clip((v - 0.45) / 0.55, 0.0, 1.0)
    # Faixa suave de brilho anisotropico (da aspecto sedoso Kena sem precisar de especular branco duro!)
    aniso = np.exp(-(((v - 0.36 - 0.08 * np.sin(u * math.pi * 4.0)) / 0.14) ** 2)) * 0.095
    aniso += np.exp(-(((v - 0.72 + 0.06 * np.cos(u * math.pi * 6.0)) / 0.16) ** 2)) * 0.065

    albedo = np.zeros((H, W, 3), dtype=np.float32)
    albedo[..., 0] = (0.145 + 0.145 * root_dark + 0.095 * strand_h + 0.060 * tip_warm + 0.045 * m_arr + aniso)
    albedo[..., 1] = (0.072 + 0.082 * root_dark + 0.056 * strand_h + 0.036 * tip_warm + 0.028 * m_arr + aniso * 0.72)
    albedo[..., 2] = (0.036 + 0.042 * root_dark + 0.028 * strand_h + 0.018 * tip_warm + 0.016 * m_arr + aniso * 0.42)
    # Escurece levemente os sulcos entre fios (AO pictorico!)
    albedo *= (0.72 + 0.28 * strand_h)[..., None]

    Image.fromarray(np.clip(albedo * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_hair_sculpt_albedo.png')
    height_to_normal(strand_h * 0.82 + m_arr * 0.18, strength=3.0).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_hair_sculpt_normal.png')
    rough = np.clip(0.62 - strand_h * 0.14 - aniso * 0.5, 0.42, 0.72)
    Image.fromarray((rough * 255.0).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_hair_sculpt_rough.png')

    # 2. Fios soltos delicados (wisps RGBA 512x512) para suavizar a linha da testa e pontas dos cachos
    WW = WH = 512
    wyy, wxx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    wu = wxx / (WW - 1)
    wv = wyy / (WH - 1)
    w_alb = np.zeros((WH, WW, 3), dtype=np.float32)
    w_alp = np.zeros((WH, WW), dtype=np.float32)
    for _ in range(90):
        cx = rng.uniform(0.12, 0.88)
        edge = abs(cx - 0.5) * 2.0
        mlen = rng.uniform(0.65, 0.98) - edge * 0.25
        w_s = rng.uniform(0.010, 0.024)
        sx = cx + np.sin(wv * rng.uniform(1.6, 3.2) * math.pi + rng.uniform(0, 6.28)) * rng.uniform(0.008, 0.026) * wv
        taper = np.clip((mlen - wv) / 0.28, 0.0, 1.0)
        dist = np.abs(wu - sx) / (w_s * (0.25 + 0.75 * taper) + 1e-5)
        prof = np.clip(1.0 - dist * dist, 0.0, 1.0)
        lmask = np.clip((mlen - wv) / 0.08, 0.0, 1.0) * np.clip(wv / 0.08, 0.0, 1.0)
        sa = prof * lmask
        tone = rng.uniform(0.0, 1.0)
        col = np.array([0.21 + 0.13 * tone, 0.11 + 0.08 * tone, 0.055 + 0.04 * tone], dtype=np.float32)
        m = sa > w_alp
        w_alb[m] = col
        w_alp = np.maximum(w_alp, np.clip(sa * 1.4, 0.0, 1.0))
    empty = w_alp < 0.01
    w_alb[empty] = np.array([0.22, 0.115, 0.06], dtype=np.float32)
    w_rgba = np.concatenate([w_alb, w_alp[..., None]], axis=-1)
    Image.fromarray(np.clip(w_rgba * 255.0, 0, 255).astype(np.uint8), mode='RGBA').save(TEX_DIR / 'iara_hair_wisp_rgba.png')

    # 3. Cilios delicados e naturais (RGBA 512x128)
    lw, lh = 512, 128
    l_alpha = Image.new('L', (lw, lh), 0)
    ld = ImageDraw.Draw(l_alpha)
    for i in range(88):
        t = i / 87.0
        x0 = int(14 + t * (lw - 28))
        length = int((0.46 + 0.54 * math.sin(t * math.pi)) * (lh * 0.86))
        lean = int((t - 0.42) * 28)
        ld.line([(x0, lh - 4), (x0 + lean, lh - 4 - length)], fill=245, width=3)
    l_alpha = l_alpha.filter(ImageFilter.GaussianBlur(radius=0.85))
    l_a_arr = np.asarray(l_alpha, dtype=np.uint8)
    l_rgba = np.zeros((lh, lw, 4), dtype=np.uint8)
    l_rgba[..., 0] = 22
    l_rgba[..., 1] = 12
    l_rgba[..., 2] = 8
    l_rgba[..., 3] = l_a_arr
    Image.fromarray(l_rgba, mode='RGBA').save(TEX_DIR / 'iara_lash_rgba.png')
    print('[TEX] Sculpted Kena-style hair PBR, wisps & lash textures saved')


def generate_fabric_and_leather_textures():
    """Gera texturas PBR ricas para vestuario artesanal (sarja esmeralda com bordado botanico dourado,
    linho creme tramado com dobras sutis, couro envelhecido com costuras, couro escuro de bota e casca viva com musgo)."""
    W = H = 1024
    rng = np.random.default_rng(77)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)
    v = yy / (H - 1)

    weave = (
        np.sin((xx + yy) * 0.48) * 0.34
        + np.sin((xx - yy) * 0.48) * 0.18
        + np.sin(xx * 0.92) * 0.24
        + np.sin(yy * 0.92) * 0.24
    ) * 0.5 + 0.5
    macro = rng.normal(0.0, 1.0, (64, 64)).astype(np.float32)
    macro_im = Image.fromarray(np.clip((macro * 0.26 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    m_arr = np.asarray(macro_im, dtype=np.float32) / 255.0 - 0.5

    # 1. Tecido verde-esmeralda florestal artesanal com costura dupla + padrao botanico dourado sutil na barra!
    em = np.zeros((H, W, 3), dtype=np.float32)
    em[..., 0] = 0.125 + 0.032 * weave + 0.048 * m_arr
    em[..., 1] = 0.345 + 0.058 * weave + 0.068 * m_arr
    em[..., 2] = 0.235 + 0.042 * weave + 0.046 * m_arr

    # Costuras verticais discretas + barra artesanal com padrao de folhas estilizadas douradas (v = 0.89..0.97)
    seam_line = ((np.abs(u - 0.04) < 0.004) | (np.abs(u - 0.96) < 0.004))
    em[seam_line] *= 0.72
    trim1 = ((v > 0.895) & (v < 0.906)) | ((v > 0.958) & (v < 0.968))
    # Padrao botanico ondulado de vinhas/folhas douradas entre as duas linhas da barra!
    vine_wave = np.abs(v - (0.932 + 0.012 * np.sin(u * math.pi * 24.0))) < 0.0045
    leaf_dots = (
        (np.abs(v - (0.932 + 0.015 * np.sin(u * math.pi * 24.0 + 0.6))) < 0.007)
        & (np.cos(u * math.pi * 24.0) > 0.55)
    )
    gold_mask = trim1 | vine_wave | leaf_dots
    em[gold_mask] = np.array([0.56, 0.50, 0.27], dtype=np.float32)

    # Patina natural de terra/sombra florestal na extremidade inferior
    hem_ao = np.clip((v - 0.80) / 0.20, 0.0, 1.0)
    em *= (1.0 - hem_ao[..., None] * 0.22)

    em_h = weave * 0.65 + m_arr * 0.25 + gold_mask.astype(np.float32) * 0.35
    Image.fromarray(np.clip(em * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_emerald_albedo.png')
    height_to_normal(em_h, strength=1.8).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_emerald_normal.png')
    em_rough = np.clip(0.86 - 0.08 * weave + 0.06 * m_arr - gold_mask.astype(np.float32) * 0.25, 0.55, 0.96)
    Image.fromarray((em_rough * 255.0).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_emerald_rough.png')

    # 2. Linho creme natural artesanal com textura de urdidura e costura delicada na barra
    cr = np.zeros((H, W, 3), dtype=np.float32)
    cr[..., 0] = 0.83 + 0.048 * weave + 0.055 * m_arr
    cr[..., 1] = 0.775 + 0.044 * weave + 0.052 * m_arr
    cr[..., 2] = 0.665 + 0.040 * weave + 0.048 * m_arr
    # Costura sutil bege-dourada na barra do linho
    cr_stitch = ((v > 0.935) & (v < 0.946)) & ((np.sin(u * math.pi * 120.0)) > 0.0)
    cr[cr_stitch] = np.array([0.62, 0.54, 0.42], dtype=np.float32)
    cr *= (1.0 - np.clip((v - 0.84) / 0.16, 0.0, 1.0)[..., None] * 0.14)
    Image.fromarray(np.clip(cr * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_cream_albedo.png')
    height_to_normal(weave * 0.70 + m_arr * 0.30, strength=1.5).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_cream_normal.png')
    cr_rough = np.clip(0.88 - 0.06 * weave + 0.05 * m_arr, 0.76, 0.96)
    Image.fromarray((cr_rough * 255.0).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_cream_rough.png')

    # 3. Couro castanho artesanal envelhecido com pespontos nas bordas (cinto, alca, bolsa, bracadeiras)
    grain = rng.normal(0.0, 1.0, (256, 256)).astype(np.float32)
    grain_im = Image.fromarray(np.clip((grain * 0.28 + 0.5) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.Resampling.BICUBIC)
    grain_im = grain_im.filter(ImageFilter.GaussianBlur(radius=1.0))
    g_arr = np.asarray(grain_im, dtype=np.float32) / 255.0

    le = np.zeros((H, W, 3), dtype=np.float32)
    le[..., 0] = 0.35 + 0.075 * g_arr + 0.075 * m_arr
    le[..., 1] = 0.20 + 0.048 * g_arr + 0.048 * m_arr
    le[..., 2] = 0.115 + 0.030 * g_arr + 0.032 * m_arr
    # Pesponto artesanal claro proximo as bordas de U
    stitch_u = ((np.abs(u - 0.08) < 0.008) | (np.abs(u - 0.92) < 0.008)) & (np.sin(v * math.pi * 64.0) > 0.15)
    le[stitch_u] = np.array([0.62, 0.48, 0.33], dtype=np.float32)
    # Bordas levemente brunidas/escurecidas
    edge_burn = np.clip((np.abs(u - 0.5) - 0.42) / 0.08, 0.0, 1.0)
    le *= (1.0 - edge_burn[..., None] * 0.32)

    Image.fromarray(np.clip(le * 255.0, 0, 255).astype(np.uint8), mode='RGB').save(TEX_DIR / 'iara_leather_albedo.png')
    height_to_normal(g_arr * 0.78 + m_arr * 0.18 + stitch_u.astype(np.float32) * 0.3, strength=2.4).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_leather_normal.png')
    le_rough = np.clip(0.54 + 0.16 * (1.0 - g_arr) + 0.08 * m_arr, 0.38, 0.76)
    Image.fromarray((le_rough * 255.0).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_leather_rough.png')

    # 4. Couro escuro desgastado para botas altas (com sujeira sutil da trilha na base!)
    bt = np.zeros((H, W, 3), dtype=np.float32)
    bt[..., 0] = 0.24 + 0.06 * g_arr + 0.055 * m_arr
    bt[..., 1] = 0.145 + 0.038 * g_arr + 0.036 * m_arr
    bt[..., 2] = 0.088 + 0.025 * g_arr + 0.024 * m_arr
    Image.fromarray(np.clip(bt * 255.0, 0, 255).astype(np.uint8), mode='RGB').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_boots_albedo.png')

    # 5. Casca viva retorcida com musgo natural nos sulcos para o cajado da Iara!
    bark_fib = np.sin(xx * 0.16 + np.sin(yy * 0.032) * 5.5) * 0.5 + 0.5
    bark_knots = np.sin(yy * 0.085 + np.cos(xx * 0.055) * 3.0) * 0.5 + 0.5
    bark_h = bark_fib * 0.65 + bark_knots * 0.20 + g_arr * 0.15
    bk = np.zeros((H, W, 3), dtype=np.float32)
    bk[..., 0] = 0.24 + 0.14 * bark_h + 0.05 * m_arr
    bk[..., 1] = 0.165 + 0.095 * bark_h + 0.04 * m_arr
    bk[..., 2] = 0.095 + 0.055 * bark_h + 0.025 * m_arr
    # Musgo verde-floresta organico nos sulcos profundos da casca!
    moss_m = np.clip((0.36 - bark_h) / 0.18, 0.0, 1.0) * np.clip(m_arr + 0.45, 0.0, 1.0)
    moss_col = np.array([0.15, 0.29, 0.13], dtype=np.float32)
    bk = bk * (1.0 - moss_m[..., None] * 0.65) + moss_col * (moss_m[..., None] * 0.65)

    Image.fromarray(np.clip(bk * 255.0, 0, 255).astype(np.uint8), mode='RGB').resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_bark_albedo.png')
    height_to_normal(bark_h, strength=3.4).resize((512, 512), Image.Resampling.BILINEAR).save(TEX_DIR / 'iara_bark_normal.png')
    print('[TEX] Artisan fabric, leather, boot & mossy bark PBR textures saved')


if __name__ == '__main__':
    generate_skin_textures()
    generate_eye_texture()
    generate_hair_and_lash_textures()
    generate_fabric_and_leather_textures()
