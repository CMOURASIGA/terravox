#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 2: EGITO (REF 07)
Esfinge Guardiã (Sentinela das Areias Douradas) -> public/assets/v3/guardians/guardian-sphinx.glb
100% EXCLUSIVA DO EGITO (sem recolor nem reaproveitamento do Guardiao do Sol do Mexico!):
- Base anatomica continua MPFB2 CC0-1.0 (53 ossos, 14 clipes, postura real egipcia).
- Pele de arenito dourado e bronze-obsidiana com gravacoes hieroglificas douradas (Poly Haven CC0 old_sandstone_02).
- Iconico Nemes Faraonico listrado em lapis-lazuli e ouro polido caindo sobre ambos os ombros,
  coroado pela serpente Uraeus dourada e Disco Solar Alado!
- Colar peitoral Usekh largo em ouro/lapis/turquesa abrigando o Coracao Escaravelho Solar (Guardian_HeartCrystal),
  olhos solares incandescentes (Guardian_EyesMask), saiote real Shendyt plissado e bracadeiras faraonicas.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardian_common as gc

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_TEX = ROOT / 'art/phase2/cc0/textures'
TEX_OUT = ROOT / 'art/phase2/textures/egypt_guardian'
OUT_GLB = ROOT / 'public/assets/v3/guardians/guardian-sphinx.glb'
OUT_BLEND = ROOT / 'art/phase2/sources/guardian_sphinx_v5.blend'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase2/egito/guardian'
for d in (TEX_OUT, OUT_GLB.parent, OUT_BLEND.parent, OUT_RENDERS):
    d.mkdir(parents=True, exist_ok=True)


def find_tex(slug: str, kw: str):
    tdir = CC0_TEX / slug
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def generate_egypt_guardian_textures():
    S = 1024
    def load_tiled(p, mode='RGB', tiles=2):
        im = Image.open(p).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * (S // tiles), ty * (S // tiles)))
        return np.array(out, dtype=np.float32) / 255.0

    sand_st = load_tiled(find_tex('old_sandstone_02', 'diff'), 'RGB', 2)
    sand_nor = load_tiled(find_tex('old_sandstone_02', 'nor'), 'RGB', 2)
    sand_rgh = load_tiled(find_tex('old_sandstone_02', 'rough'), 'L', 2)

    lum = sand_st.mean(axis=-1)
    crevice = np.clip((0.45 - lum) / 0.30, 0.0, 1.0)
    # Regal dark golden-sandstone & burnished desert bronze (distinct from Mexico ochre-brown!)
    body = np.stack([
        np.clip(sand_st[..., 0] * 1.08 + 0.06, 0, 1),
        np.clip(sand_st[..., 1] * 0.84 + 0.02, 0, 1),
        np.clip(sand_st[..., 2] * 0.48, 0, 1),
    ], axis=-1)
    body *= (1.0 - 0.32 * crevice[..., None])

    mh_tex = gc.MPFB_DATA / 'textures'
    def load_mask(name):
        p = mh_tex / name
        if p.exists():
            return np.array(Image.open(p).convert('L').resize((S, S)), dtype=np.float32) / 255.0
        return np.zeros((S, S), dtype=np.float32)

    m_eyelids = load_mask('mpfb_eyelids.jpg')
    m_lips = load_mask('mpfb_lips.jpg')
    m_face = load_mask('mpfb_face.jpg')

    # Royal Egyptian Kohl eyeliner darkness + subtle golden hieroglyph shimmer on limbs!
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    hiero = ((np.abs(np.sin(yy * 56.0)) > 0.82) & (np.cos(xx * 38.0) > 0.35)).astype(np.float32) * (1.0 - 0.88 * m_face)
    gold_rgb = np.array([0.98, 0.78, 0.24], dtype=np.float32)
    lapis_rgb = np.array([0.08, 0.22, 0.56], dtype=np.float32)

    albedo = body * (1.0 - hiero[..., None] * 0.55) + gold_rgb * (hiero[..., None] * 0.55)
    albedo *= (1.0 - 0.62 * m_eyelids[..., None])  # Iconic Egyptian kohl eyes!
    albedo *= (1.0 - 0.28 * m_lips[..., None])
    emissive = gold_rgb * (hiero[..., None] * 0.32)

    # Striped Gold & Royal Lapis-Lazuli Nemes Texture (horizontal pharaoh bands!)
    stripe_v = (np.sin(yy * math.tau * 22.0) > 0.0).astype(np.float32)
    nemes = lapis_rgb[None, None, :] * (1.0 - stripe_v[..., None]) + gold_rgb[None, None, :] * stripe_v[..., None]
    nemes *= (0.86 + 0.22 * lum[..., None])

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sphinx_body_albedo.png')
    Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(1.5)).save(TEX_OUT / 'sphinx_body_emissive.png')
    Image.fromarray(np.clip(sand_nor * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sphinx_normal.png')
    Image.fromarray(np.clip((sand_rgh * 0.80 + 0.08) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'sphinx_rough.png')
    Image.fromarray(np.clip(nemes * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sphinx_nemes.png')
    print('[EGY-GD] Generated Royal Egyptian Sandstone, Gold & Lapis-Lazuli Nemes PBR maps')


def add_slab(bm, uv_l, center, size, rot=(0.0, 0.0, 0.0), uv_s=1.8):
    mat_r = Euler(rot, 'XYZ').to_matrix().to_4x4()
    sx, sy, sz = size
    res = bmesh.ops.create_cube(bm, size=1.0)
    c = Vector(center)
    for v in res['verts']:
        v.co = (mat_r @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))) + c
    vset = set(res['verts'])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.smooth = True
            for lp in f.loops:
                lp[uv_l].uv = (lp.vert.co.x * uv_s, lp.vert.co.z * uv_s)


def build_royal_nemes_and_uraeus(joints, mat_nemes, mat_gold, mat_lapis):
    """Iconic Pharaonic Striped Nemes Headdress framing brow & shoulders + Golden Uraeus Cobra & Smooth Solar Disk!"""
    hc = joints['joint-head']
    crown_z = hc.z + 0.22

    # 1. Sculpted Nemes Headcloth wrapping cleanly across forehead + flaring royal cobra-hood wings + chest lappets
    bm_n = bmesh.new()
    uv_n = bm_n.loops.layers.uv.verify()

    # Smooth domed Nemes forehead cap wrapping smoothly over skull crown & brows (no bare forehead!)
    cap_rows = []
    for ri in range(6):
        t = ri / 5.0
        z_r = hc.z + 0.10 + t * 0.22
        r_x = 0.215 * math.sin(0.35 + (1.0 - t) * 1.15)
        r_y = 0.235 * math.sin(0.35 + (1.0 - t) * 1.15)
        row = []
        for si in range(17):
            a = -math.pi * 0.62 + (math.pi * 1.24) * (si / 16.0)
            row.append(bm_n.verts.new(Vector((math.sin(a) * r_x, hc.y - math.cos(a) * r_y, z_r))))
        cap_rows.append(row)
    for ri in range(len(cap_rows) - 1):
        for si in range(len(cap_rows[ri]) - 1):
            f = bm_n.faces.new((cap_rows[ri][si], cap_rows[ri][si + 1], cap_rows[ri + 1][si + 1], cap_rows[ri + 1][si]))
            f.smooth = True
            for lp in f.loops:
                lp[uv_n].uv = (lp.vert.co.x * 1.6 + 0.5, (lp.vert.co.z - hc.z) * 2.2)

    for side in (-1, 1):
        # Sweeping royal Nemes hood wings flaring beside temples and cascading down onto collarbones
        for k in range(5):
            t = k / 4.0
            wing_w = 0.22 + t * 0.27
            pts = [
                (side * (0.04 + t * 0.13), hc.y - 0.17 + t * 0.08, crown_z + 0.08 - t * 0.02),
                (side * (wing_w * 0.90), hc.y - 0.06 + t * 0.09, hc.z + 0.08),
                (side * (wing_w * 1.02), hc.y + 0.00 + t * 0.08, hc.z - 0.15),
                (side * (0.20 + t * 0.06), hc.y - 0.15 + t * 0.04, hc.z - 0.44),
                (side * (0.18 + t * 0.04), hc.y - 0.21 + t * 0.02, hc.z - 0.66),
            ]
            gc.add_curved_tube(bm_n, uv_n, pts, [0.064, 0.076, 0.072, 0.052, 0.022], seg=7, smooth_steps=4, flat_aspect=0.45)

    # Rear Nemes tail tapering down the upper spine
    rear_pts = [
        (0.0, hc.y + 0.14, crown_z + 0.06),
        (0.0, hc.y + 0.22, hc.z - 0.04),
        (0.0, hc.y + 0.24, hc.z - 0.34),
        (0.0, hc.y + 0.20, hc.z - 0.62),
    ]
    gc.add_curved_tube(bm_n, uv_n, rear_pts, [0.16, 0.15, 0.10, 0.03], seg=8, smooth_steps=4, flat_aspect=0.6)

    bmesh.ops.recalc_face_normals(bm_n, faces=bm_n.faces)
    mn = bpy.data.meshes.new('Sphinx_Nemes_Mesh')
    bm_n.to_mesh(mn)
    bm_n.free()
    nemes_obj = bpy.data.objects.new('Sphinx_Nemes', mn)
    bpy.context.collection.objects.link(nemes_obj)
    nemes_obj.data.materials.append(mat_nemes)

    # 2. Golden Pharaonic Brow Band, Raised Uraeus Cobra, Smooth Solar Disk & Ceremonial Curved Pharaoh Beard!
    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.verify()

    # Golden brow fillet hugging forehead cleanly
    brow_pts = []
    for i in range(15):
        a = -math.pi * 0.48 + (math.pi * 0.96) * (i / 14.0)
        brow_pts.append((math.sin(a) * 0.205, hc.y - math.cos(a) * 0.225, hc.z + 0.11))
    gc.add_curved_tube(bm_g, uv_g, brow_pts, [0.025] * len(brow_pts), seg=7, smooth_steps=2)

    # Rising Golden Uraeus Cobra arching proudly from the forehead browband!
    cobra_pts = [
        (0.0, hc.y - 0.23, hc.z + 0.12),
        (0.0, hc.y - 0.28, crown_z + 0.05),
        (0.0, hc.y - 0.29, crown_z + 0.20),
        (0.0, hc.y - 0.24, crown_z + 0.28),
        (0.0, hc.y - 0.30, crown_z + 0.26),
    ]
    gc.add_curved_tube(bm_g, uv_g, cobra_pts, [0.028, 0.042, 0.046, 0.030, 0.014], seg=8, smooth_steps=4)

    # Royal Smooth-Shaded Solar Disk + Twin Curved Hathor Horns crowning the Nemes!
    res_d = bmesh.ops.create_icosphere(bm_g, subdivisions=4, radius=0.165)
    d_set = set(res_d['verts'])
    for v in res_d['verts']:
        v.co = Vector((v.co.x, v.co.y * 0.38, v.co.z)) + Vector((0.0, hc.y - 0.04, crown_z + 0.42))
    for f in bm_g.faces:
        if all(v in d_set for v in f.verts):
            f.smooth = True
    for side in (-1, 1):
        horn_pts = [
            (side * 0.07, hc.y - 0.04, crown_z + 0.14),
            (side * 0.25, hc.y - 0.05, crown_z + 0.28),
            (side * 0.29, hc.y - 0.04, crown_z + 0.56),
            (side * 0.15, hc.y - 0.03, crown_z + 0.78),
        ]
        gc.add_curved_tube(bm_g, uv_g, horn_pts, [0.036, 0.028, 0.020, 0.006], seg=8, smooth_steps=4)

    # Iconic sculpted ceremonial braided Pharaonic Chin Beard
    beard_pts = [
        (0.0, hc.y - 0.18, hc.z - 0.16),
        (0.0, hc.y - 0.19, hc.z - 0.31),
        (0.0, hc.y - 0.22, hc.z - 0.42),
    ]
    gc.add_curved_tube(bm_g, uv_g, beard_pts, [0.038, 0.030, 0.022], seg=8, smooth_steps=3)

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    mg = bpy.data.meshes.new('Sphinx_CrownGold_Mesh')
    bm_g.to_mesh(mg)
    bm_g.free()
    gold_crown = bpy.data.objects.new('Sphinx_CrownGold', mg)
    bpy.context.collection.objects.link(gold_crown)
    gold_crown.data.materials.append(mat_gold)

    return [nemes_obj, gold_crown]


def build_pharaoh_regalia(joints, mat_gold, mat_lapis, mat_nemes):
    """Hugging Usekh Golden Collar, Soaring Horus Wings, Waist-Down Royal Shendyt Kilt + Gold Belt & Trimmed Armor!"""
    sh_l, sh_r = joints['joint-l-shoulder'], joints['joint-r-shoulder']
    chest_c = joints['joint-spine-3']
    pelvis_c = joints['joint-pelvis']
    sternum_z = sh_l.z - 0.22
    heart_pos = Vector((0.0, chest_c.y - 0.27, sternum_z))

    # 1. Sleek Body-Hugging Usekh Collar + Wide Soaring Horus-Falcon Wings arching heroically outward (±X)!
    bm_c = bmesh.new(); uv_c = bm_c.loops.layers.uv.verify()
    for rad_x, rad_y, z_off, th in [
        (0.24, 0.21, 0.08, 0.026),
        (0.30, 0.24, 0.01, 0.028),
        (0.36, 0.26, -0.06, 0.026),
    ]:
        pts = []
        for i in range(19):
            a = -math.pi * 0.65 + (math.pi * 1.30) * (i / 18.0)
            pts.append((math.sin(a) * rad_x, chest_c.y - math.cos(a) * rad_y, sh_l.z + z_off))
        gc.add_curved_tube(bm_c, uv_c, pts, [th] * len(pts), seg=8, smooth_steps=2, flat_aspect=0.65)

    # Majestic Wide-Spreading Horus-Falcon Golden Wings fanning outward in ±X (unmistakable Egyptian Sphinx silhouette!)
    for side in (-1, 1):
        sh = sh_l if side < 0 else sh_r
        # Upper primary wing arch
        for wi in range(7):
            t = wi / 6.0
            span = 1.28 - t * 0.42
            lift = 0.62 - t * 0.78
            pts_w = [
                Vector((side * 0.16, chest_c.y + 0.18, sh.z + 0.04 - t * 0.28)),
                Vector((side * (0.48 + span * 0.26), chest_c.y + 0.24, sh.z + 0.22 + lift * 0.35)),
                Vector((side * (0.72 + span * 0.46), chest_c.y + 0.30, sh.z + 0.26 + lift * 0.75)),
                Vector((side * (0.86 + span * 0.60), chest_c.y + 0.36, sh.z + 0.08 + lift)),
            ]
            gc.add_curved_tube(bm_c, uv_c, pts_w, [0.056, 0.072, 0.058, 0.012], seg=6, smooth_steps=4, flat_aspect=0.28)

    # Golden Royal Belt & Ceremonial Waist Apron Frame attached to pelvis separately below
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    mc = bpy.data.meshes.new('Sphinx_GoldWingsCollar_Mesh')
    bm_c.to_mesh(mc)
    bm_c.free()
    collar_obj = bpy.data.objects.new('Sphinx_GoldWingsCollar', mc)
    bpy.context.collection.objects.link(collar_obj)
    collar_obj.data.materials.append(mat_gold)

    # 2. Waist-Down Royal Striped Shendyt Kilt (starts RIGHT at waist pelvis_c.z + 0.16, exposing sculpted chest!)
    bm_k = bmesh.new(); uv_k = bm_k.loops.layers.uv.verify()
    segs = 24
    r_top_x, r_top_y = 0.34, 0.25
    r_bot_x, r_bot_y = 0.46, 0.33
    z_top, z_bot = pelvis_c.z + 0.16, pelvis_c.z - 0.68
    top_v = [bm_k.verts.new(Vector((math.sin(gc.TAU * i / segs) * r_top_x, pelvis_c.y - math.cos(gc.TAU * i / segs) * r_top_y, z_top))) for i in range(segs)]
    bot_v = [bm_k.verts.new(Vector((math.sin(gc.TAU * i / segs) * r_bot_x, pelvis_c.y - math.cos(gc.TAU * i / segs) * r_bot_y, z_bot))) for i in range(segs)]
    for i in range(segs):
        ni = (i + 1) % segs
        f = bm_k.faces.new((top_v[i], top_v[ni], bot_v[ni], bot_v[i]))
        f.smooth = True
        for lp, uv in zip(f.loops, [(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, 0.65), (i / segs, 0.65)]):
            lp[uv_k].uv = uv
    bmesh.ops.recalc_face_normals(bm_k, faces=bm_k.faces)
    mk = bpy.data.meshes.new('Sphinx_ShendytKilt_Mesh')
    bm_k.to_mesh(mk)
    bm_k.free()
    kilt_obj = bpy.data.objects.new('Sphinx_ShendytKilt', mk)
    bpy.context.collection.objects.link(kilt_obj)
    kilt_obj.data.materials.append(mat_nemes)

    # Sculpted Golden Pharaoh Belt & Front Apron Tab (parented to pelvis!)
    bm_belt = bmesh.new(); uv_belt = bm_belt.loops.layers.uv.verify()
    belt_pts = [
        (math.sin(gc.TAU * i / 20.0) * 0.36, pelvis_c.y - math.cos(gc.TAU * i / 20.0) * 0.27, z_top + 0.02)
        for i in range(21)
    ]
    gc.add_curved_tube(bm_belt, uv_belt, belt_pts, [0.058] * len(belt_pts), seg=8, smooth_steps=2, flat_aspect=0.72)
    # Central ceremonial front royal apron hanging between knees
    apron_pts = [
        (0.0, pelvis_c.y - 0.29, z_top + 0.01),
        (0.0, pelvis_c.y - 0.34, z_top - 0.30),
        (0.0, pelvis_c.y - 0.38, z_bot - 0.10),
    ]
    gc.add_curved_tube(bm_belt, uv_belt, apron_pts, [0.105, 0.125, 0.145], seg=6, smooth_steps=3, flat_aspect=0.25)
    bmesh.ops.recalc_face_normals(bm_belt, faces=bm_belt.faces)
    mbelt = bpy.data.meshes.new('Sphinx_GoldBelt_Mesh')
    bm_belt.to_mesh(mbelt); bm_belt.free()
    belt_obj = bpy.data.objects.new('Sphinx_GoldBelt', mbelt)
    bpy.context.collection.objects.link(belt_obj)
    belt_obj.data.materials.append(mat_gold)

    # 3. Rigid Golden Bracers & Gold-Trimmed Lapis Shin Greaves attached per-limb bone!
    limb_parts = [(belt_obj, 'pelvis')]
    for side, side_s in [(-1, 'l'), (1, 'r')]:
        el = joints[f'joint-{side_s}-elbow']
        ha = joints[f'joint-{side_s}-hand']
        kn = joints[f'joint-{side_s}-knee']
        an = joints[f'joint-{side_s}-ankle']

        bm_b = bmesh.new(); uv_b = bm_b.loops.layers.uv.verify()
        gc.add_curved_tube(bm_b, uv_b, [el.lerp(ha, 0.36), el.lerp(ha, 0.64), el.lerp(ha, 0.88)], [0.118, 0.106, 0.094], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
        mb = bpy.data.meshes.new(f'Sphinx_Bracer_{side_s}_Mesh')
        bm_b.to_mesh(mb); bm_b.free()
        ob_b = bpy.data.objects.new(f'Sphinx_Bracer_{side_s}', mb)
        bpy.context.collection.objects.link(ob_b)
        ob_b.data.materials.append(mat_gold)
        limb_parts.append((ob_b, f'lowerarm_{side_s}'))

        # Lapis shin greaves with ornate gold top/bottom armor bands
        bm_g = bmesh.new(); uv_g = bm_g.loops.layers.uv.verify()
        gc.add_curved_tube(bm_g, uv_g, [kn.lerp(an, 0.28), kn.lerp(an, 0.58), kn.lerp(an, 0.88)], [0.132, 0.118, 0.104], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        mg = bpy.data.meshes.new(f'Sphinx_Greave_{side_s}_Mesh')
        bm_g.to_mesh(mg); bm_g.free()
        ob_g = bpy.data.objects.new(f'Sphinx_Greave_{side_s}', mg)
        bpy.context.collection.objects.link(ob_g)
        ob_g.data.materials.append(mat_lapis)
        limb_parts.append((ob_g, f'calf_{side_s}'))

        bm_gt = bmesh.new(); uv_gt = bm_gt.loops.layers.uv.verify()
        for frac, rad in [(0.26, 0.140), (0.58, 0.124), (0.89, 0.112)]:
            p0 = kn.lerp(an, frac - 0.03)
            p1 = kn.lerp(an, frac + 0.03)
            gc.add_curved_tube(bm_gt, uv_gt, [p0, p1], [rad, rad * 0.96], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_gt, faces=bm_gt.faces)
        mgt = bpy.data.meshes.new(f'Sphinx_GreaveGold_{side_s}_Mesh')
        bm_gt.to_mesh(mgt); bm_gt.free()
        ob_gt = bpy.data.objects.new(f'Sphinx_GreaveGold_{side_s}', mgt)
        bpy.context.collection.objects.link(ob_gt)
        ob_gt.data.materials.append(mat_gold)
        limb_parts.append((ob_gt, f'calf_{side_s}'))

    return collar_obj, kilt_obj, limb_parts, heart_pos


def main():
    gc.clear_scene()
    generate_egypt_guardian_textures()

    # Regal, tall, athletic Pharaonic Sentinel proportions (3.52m tall!)
    morphs = [
        ('macrodetails-universal/Male.target', 0.45),
        ('macrodetails-universal/Muscle.target', 0.58),
        ('head/head-oval.target', 0.45),
        ('torso/torso-vshape-incr.target', 0.45),
    ]
    body_obj, verts_bl, joints, old_to_new, scale, z_shift = gc.load_sculpted_mpfb_base(
        morphs, target_height=3.52, body_name='Sphinx_SandstoneBody'
    )

    mat_body = gc.make_pbr_mat(
        'Sphinx_SandstoneSkin',
        al=gc.load_packed_image(TEX_OUT / 'sphinx_body_albedo.png', 'sRGB'),
        no=gc.load_packed_image(TEX_OUT / 'sphinx_normal.png', 'Non-Color'),
        ro=gc.load_packed_image(TEX_OUT / 'sphinx_rough.png', 'Non-Color'),
        em=gc.load_packed_image(TEX_OUT / 'sphinx_body_emissive.png', 'sRGB'),
        em_str=0.85,
        rough=0.68,
        met=0.14,
        n_str=1.0,
    )
    mat_nemes = gc.make_pbr_mat(
        'Sphinx_RoyalNemes',
        al=gc.load_packed_image(TEX_OUT / 'sphinx_nemes.png', 'sRGB'),
        rough=0.38,
        met=0.45,
        coat=0.30,
    )
    mat_gold = gc.make_pbr_mat(
        'Sphinx_BurnishedGold',
        base=(0.96, 0.74, 0.22, 1.0),
        rough=0.24,
        met=0.88,
        coat=0.45,
    )
    mat_lapis = gc.make_pbr_mat(
        'Sphinx_LapisLazuli',
        base=(0.08, 0.22, 0.58, 1.0),
        rough=0.26,
        met=0.22,
        em_col=(0.12, 0.34, 0.78, 1.0),
        em_str=0.35,
        coat=0.55,
    )
    mat_heart = gc.make_pbr_mat(
        'Guardian_HeartCrystal',
        base=(0.24, 0.94, 0.88, 1.0),
        rough=0.10,
        met=0.18,
        em_col=(0.22, 0.96, 0.86, 1.0),
        em_str=2.8,
        coat=0.88,
    )
    mat_eyes = gc.make_pbr_mat(
        'Guardian_EyesMask',
        base=(1.0, 0.88, 0.34, 1.0),
        rough=0.08,
        met=0.05,
        em_col=(1.0, 0.82, 0.20, 1.0),
        em_str=3.4,
    )

    body_obj.data.materials.append(mat_body)
    eyes_obj = gc.load_fitted_mhclo_eyes(verts_bl, mat_eyes)
    head_parts = build_royal_nemes_and_uraeus(joints, mat_nemes, mat_gold, mat_lapis)
    collar_obj, kilt_obj, limb_parts, heart_pos = build_pharaoh_regalia(joints, mat_gold, mat_lapis, mat_nemes)
    heart_obj = gc.make_faceted_crystal('Guardian_HeartCrystal', heart_pos, 0.16, 0.11, 0.22, mat_heart)

    arm = gc.build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift, rig_name='Sphinx_Rig')
    gc.attach_to_bone(eyes_obj, arm, 'head')
    for hp in head_parts:
        gc.attach_to_bone(hp, arm, 'head')
    gc.attach_to_bone(collar_obj, arm, 'spine_03')
    gc.attach_to_bone(heart_obj, arm, 'spine_03')
    gc.attach_to_bone(kilt_obj, arm, 'pelvis')
    for ob, bname in limb_parts:
        gc.attach_to_bone(ob, arm, bname)

    gc.bake_14_guardian_animations(arm, stance_style='regal')

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        export_materials='EXPORT',
        export_animations=True,
        export_nla_strips=True,
        export_image_format='JPEG',
        export_jpeg_quality=85,
        export_yup=True,
    )
    print(f'[EGY-GD] Exported {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')
    gc.render_guardian_studio(arm, joints, OUT_RENDERS, 'egypt-sphinx', bg_color=(0.10, 0.06, 0.03, 1.0), rim_color=(1.0, 0.72, 0.26))
    print(f'[EGY-GD] Rendered 4 studio views in {OUT_RENDERS}')


if __name__ == '__main__':
    main()
