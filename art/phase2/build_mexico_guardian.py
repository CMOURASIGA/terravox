#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 1: MEXICO (REF 06)
Guardião do Sol (Colosso Escalonado de Teotihuacán) -> public/assets/v3/guardians/guardian-sunstone.glb
Escultura continua sobre base anatomica MPFB2 CC0-1.0 (53 ossos, 14 clipes):
- Pele de pedra vulcânica/arenito mesoamericano (Poly Haven CC0 mossy_sandstone + red_sandstone_tiles)
  com glifos turquesa-jade gravados e juntas de obsidiana.
- Coroa-Resplendor Solar Maia em arco com raios dourados, medalhoes de jade e plumas curvas de Quetzal.
- Peitoral circular do Calendario Solar abrigando o Coracao Solar Ambar facetado (Guardian_HeartCrystal)
  e olhos solares incandescentes (Guardian_EyesMask) em orbitas esculpidas.
- Ombreiras escalonadas de terracota/ouro, bracadeiras de jade e saiote cerimonial maia.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardian_common as gc

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_TEX = ROOT / 'art/phase2/cc0/textures'
TEX_OUT = ROOT / 'art/phase2/textures/mexico_guardian'
OUT_GLB = ROOT / 'public/assets/v3/guardians/guardian-sunstone.glb'
OUT_BLEND = ROOT / 'art/phase2/sources/guardian_sunstone_v5.blend'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase2/mexico/guardian'
for d in (TEX_OUT, OUT_GLB.parent, OUT_BLEND.parent, OUT_RENDERS):
    d.mkdir(parents=True, exist_ok=True)


def find_tex(slug: str, kw: str):
    tdir = CC0_TEX / slug
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def generate_sunstone_textures():
    S = 1024
    def load_tiled(p, mode='RGB', tiles=2):
        im = Image.open(p).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * (S // tiles), ty * (S // tiles)))
        return np.array(out, dtype=np.float32) / 255.0

    st_diff = load_tiled(find_tex('mossy_sandstone', 'diff'), 'RGB', 2)
    st_nor = load_tiled(find_tex('mossy_sandstone', 'nor'), 'RGB', 2)
    st_rgh = load_tiled(find_tex('mossy_sandstone', 'rough'), 'L', 2)
    red_diff = load_tiled(find_tex('red_sandstone_tiles', 'diff'), 'RGB', 2)

    # Warm carved mesoamerican limestone-ochre + terracotta-bronze stone body (Ref 06!)
    lum = st_diff.mean(axis=-1)
    crevice = np.clip((0.42 - lum) / 0.28, 0.0, 1.0)
    stone_body = np.stack([
        np.clip(st_diff[..., 0] * 0.96 + 0.08, 0, 1),
        np.clip(st_diff[..., 1] * 0.80 + 0.04, 0, 1),
        np.clip(st_diff[..., 2] * 0.56 + 0.01, 0, 1),
    ], axis=-1)
    stone_body *= (1.0 - 0.36 * crevice[..., None])

    # Load MakeHuman UV masks for sculptural facial contrast & turquoise jade glyph markings!
    mh_tex = gc.MPFB_DATA / 'textures'
    def load_mask(name):
        p = mh_tex / name
        if p.exists():
            return np.array(Image.open(p).convert('L').resize((S, S)), dtype=np.float32) / 255.0
        return np.zeros((S, S), dtype=np.float32)

    m_eyelids = load_mask('mpfb_eyelids.jpg')
    m_lips = load_mask('mpfb_lips.jpg')
    m_face = load_mask('mpfb_face.jpg')

    # Add geometric Mesoamerican turquoise-jade ritual glyph veins across shoulders/arms/chest!
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    step_pattern = ((np.sin(xx * 42.0) > 0.72) & (np.cos(yy * 42.0) > 0.55)).astype(np.float32)
    glyph_band = step_pattern * (1.0 - 0.85 * m_face) * (0.25 + 0.75 * crevice)
    jade_rgb = np.array([0.14, 0.82, 0.72], dtype=np.float32)
    gold_rgb = np.array([0.92, 0.68, 0.22], dtype=np.float32)

    albedo = stone_body * (1.0 - glyph_band[..., None] * 0.65) + jade_rgb * (glyph_band[..., None] * 0.65)
    # Ceremonial gold brow/cheek lines on carved stone face
    albedo *= (1.0 - 0.50 * m_eyelids[..., None])
    albedo *= (1.0 - 0.32 * m_lips[..., None])
    emissive = jade_rgb * (glyph_band[..., None] * 0.45)

    # Terracotta-gold carved armor texture (Ref 06 temple terracotta!)
    terracotta = np.stack([
        np.clip(red_diff[..., 0] * 1.08 + 0.08, 0, 1),
        np.clip(red_diff[..., 1] * 0.72 + 0.03, 0, 1),
        np.clip(red_diff[..., 2] * 0.42, 0, 1),
    ], axis=-1)
    # Hammered mesoamerican gold texture
    gold_tex = np.clip(gold_rgb[None, None, :] * (0.82 + 0.28 * lum[..., None]), 0, 1)

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sun_body_albedo.png')
    Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(1.5)).save(TEX_OUT / 'sun_body_emissive.png')
    Image.fromarray(np.clip(st_nor * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sun_normal.png')
    Image.fromarray(np.clip((st_rgh * 0.85 + 0.08) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'sun_rough.png')
    Image.fromarray(np.clip(terracotta * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sun_terracotta.png')
    Image.fromarray(np.clip(gold_tex * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sun_gold.png')
    print('[MEX-GD] Generated Mesoamerican carved sunstone, terracotta & gold PBR maps')


def add_box(bm, uv_l, center, size, rot_z=0.0, rot_y=0.0, rot_x=0.0):
    from mathutils import Euler
    mat_r = Euler((rot_x, rot_y, rot_z), 'XYZ').to_matrix().to_4x4()
    sx, sy, sz = size
    res = bmesh.ops.create_cube(bm, size=1.0)
    c = Vector(center)
    for v in res['verts']:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        v.co = (mat_r @ p) + c
    for f in bm.faces:
        if all(v in res['verts'] for v in f.verts):
            for lp in f.loops:
                lp[uv_l].uv = (lp.vert.co.x * 1.4, lp.vert.co.z * 1.4)


def build_mayan_headdress(joints, mat_gold, mat_terracotta, mat_jade, mat_plume):
    """Iconic Mesoamerican Sun-Calendar Fan Crown + Emerald Quetzal Feathers (100% unique silhouette!)."""
    hc = joints['joint-head']
    crown_z = hc.z + 0.24

    # 1. Stepped Terracotta & Gold Mayan Diadem + 13 Radiating Solar Rays!
    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.verify()

    # Ornate carved crown band hugging brow & temples
    for i in range(18):
        a0 = -math.pi * 0.78 + (math.pi * 1.56) * (i / 17.0)
        cx = math.sin(a0) * 0.21
        cy = hc.y - math.cos(a0) * 0.23
        add_box(bm_g, uv_g, (cx, cy, crown_z - 0.04), (0.085, 0.055, 0.11), rot_z=a0)

    # Grand Sun-Disk Radiating Halo Rays rising behind the crown!
    for i in range(15):
        t = (i / 14.0) - 0.5  # -0.5 .. +0.5
        ang = t * math.pi * 1.12
        is_major = (i % 2 == 0)
        r_in = 0.26
        r_out = 1.06 if is_major else 0.78
        w_base = 0.078 if is_major else 0.052
        dx, dz = math.sin(ang), math.cos(ang)
        p0 = Vector((dx * r_in, hc.y + 0.08, crown_z + 0.08 + dz * r_in))
        p1 = Vector((dx * (r_in + (r_out - r_in) * 0.55), hc.y + 0.12, crown_z + 0.08 + dz * (r_in + (r_out - r_in) * 0.55)))
        p2 = Vector((dx * r_out, hc.y + 0.16, crown_z + 0.08 + dz * r_out))
        gc.add_curved_tube(bm_g, uv_g, [p0, p1, p2], [w_base, w_base * 0.65, 0.010], seg=6, smooth_steps=3, flat_aspect=0.35)

    # Concentric carved golden sun-calendar inner ring
    ring_pts = []
    for i in range(25):
        a = -math.pi * 0.65 + (math.pi * 1.30) * (i / 24.0)
        ring_pts.append((math.sin(a) * 0.54, hc.y + 0.10, crown_z + 0.08 + math.cos(a) * 0.54))
    gc.add_curved_tube(bm_g, uv_g, ring_pts, [0.048] * len(ring_pts), seg=8, smooth_steps=2)

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    mg = bpy.data.meshes.new('SunGuardian_CrownGold_Mesh')
    bm_g.to_mesh(mg)
    bm_g.free()
    crown_gold = bpy.data.objects.new('SunGuardian_CrownGold', mg)
    bpy.context.collection.objects.link(crown_gold)
    crown_gold.data.materials.append(mat_gold)

    # 2. Sweeping Iridescent Emerald Quetzal Tail Plumes fanning dramatically beyond the Sun Disk!
    bm_p = bmesh.new()
    uv_p = bm_p.loops.layers.uv.verify()
    for side in (-1, 1):
        for k in range(5):
            spread = 0.24 + k * 0.20
            pts = [
                (side * (0.14 + k * 0.06), hc.y + 0.14, crown_z + 0.24 + k * 0.04),
                (side * (0.48 + k * 0.16), hc.y + 0.20, crown_z + 0.72 + (4 - k) * 0.08),
                (side * (0.86 + k * 0.20), hc.y + 0.28, crown_z + 1.12 + (4 - k) * 0.06),
                (side * (1.12 + k * 0.18), hc.y + 0.38, crown_z + 1.02 - k * 0.10),
            ]
            gc.add_curved_tube(bm_p, uv_p, pts, [0.055, 0.072, 0.052, 0.008], seg=6, smooth_steps=4, flat_aspect=0.28)
    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    mp = bpy.data.meshes.new('SunGuardian_QuetzalPlumes_Mesh')
    bm_p.to_mesh(mp)
    bm_p.free()
    plumes_obj = bpy.data.objects.new('SunGuardian_QuetzalPlumes', mp)
    bpy.context.collection.objects.link(plumes_obj)
    plumes_obj.data.materials.append(mat_plume)

    # 3. Sculpted Turquoise Jade Brow Medallion & Ear-Spools (iconic Mayan jade jewelry!)
    bm_j = bmesh.new()
    uv_j = bm_j.loops.layers.uv.verify()
    res = bmesh.ops.create_icosphere(bm_j, subdivisions=2, radius=0.075)
    for v in res['verts']:
        v.co = Vector((v.co.x * 0.9, v.co.y * 0.45, v.co.z * 1.15)) + Vector((0.0, hc.y - 0.25, crown_z - 0.02))
    for side in (-1, 1):
        res_e = bmesh.ops.create_icosphere(bm_j, subdivisions=2, radius=0.068)
        for v in res_e['verts']:
            v.co = Vector((v.co.x * 0.45, v.co.y * 1.0, v.co.z * 1.0)) + Vector((side * 0.21, hc.y - 0.02, hc.z - 0.05))
    bmesh.ops.recalc_face_normals(bm_j, faces=bm_j.faces)
    mj = bpy.data.meshes.new('SunGuardian_JadeJewelry_Mesh')
    bm_j.to_mesh(mj)
    bm_j.free()
    jade_obj = bpy.data.objects.new('SunGuardian_JadeJewelry', mj)
    bpy.context.collection.objects.link(jade_obj)
    jade_obj.data.materials.append(mat_jade)

    return [crown_gold, plumes_obj, jade_obj]


def build_mesoamerican_armor(joints, mat_terracotta, mat_gold, mat_jade):
    """Stepped Mesoamerican Terracotta & Gold Shoulder Pauldrons, Sun-Calendar Pectoral Frame, Belt, Loincloth & Bracers."""
    sh_l, sh_r = joints['joint-l-shoulder'], joints['joint-r-shoulder']
    chest_c = joints['joint-spine-3']
    waist_c = joints['joint-spine-1']
    pelvis_c = joints['joint-pelvis']
    sternum_z = sh_l.z - 0.22
    heart_pos = Vector((0.0, chest_c.y - 0.31, sternum_z))

    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.verify()
    bm_g = bmesh.new()
    uv_g = bm_g.loops.layers.uv.verify()

    # 1. Stepped Mayan Pyramid-Tier Shoulder Pauldrons (terracotta stone + gold rim!)
    for side in (-1, 1):
        sh = sh_l if side < 0 else sh_r
        # 3 stepped stone tiers arching over each shoulder
        add_box(bm_t, uv_t, sh + Vector((side * 0.08, 0.0, 0.14)), (0.44, 0.42, 0.12), rot_y=side * -0.25)
        add_box(bm_t, uv_t, sh + Vector((side * 0.14, 0.0, 0.24)), (0.32, 0.32, 0.09), rot_y=side * -0.22)
        add_box(bm_g, uv_g, sh + Vector((side * 0.18, 0.0, 0.31)), (0.20, 0.22, 0.06), rot_y=side * -0.18)

        # Carved golden-stone forearm bracers & ankle greaves
        el = joints['joint-l-elbow'] if side < 0 else joints['joint-r-elbow']
        ha = joints['joint-l-hand'] if side < 0 else joints['joint-r-hand']
        bracer_c = el.lerp(ha, 0.62)
        add_box(bm_g, uv_g, bracer_c, (0.22, 0.22, 0.26))
        kn = joints['joint-l-knee'] if side < 0 else joints['joint-r-knee']
        an = joints['joint-l-ankle'] if side < 0 else joints['joint-r-ankle']
        greave_c = kn.lerp(an, 0.55)
        add_box(bm_t, uv_t, greave_c + Vector((0, -0.04, 0)), (0.24, 0.26, 0.46))
        add_box(bm_g, uv_g, greave_c + Vector((0, -0.08, 0.18)), (0.26, 0.28, 0.07))

    # 2. Ornate Aztec Sun-Calendar Pectoral Ring framing the Solar Heart Crystal!
    n_seg = 16
    for i in range(n_seg):
        a = gc.TAU * i / n_seg
        rx = math.cos(a) * 0.28
        rz = math.sin(a) * 0.28
        add_box(bm_g, uv_g, heart_pos + Vector((rx, 0.03, rz)), (0.09, 0.07, 0.09), rot_y=a)
    # Collarband wrapping shoulders to pectoral
    for i in range(13):
        t = (i / 12.0) - 0.5
        ang = t * math.pi * 0.95
        cx = math.sin(ang) * 0.42
        cy = chest_c.y - math.cos(ang) * 0.28
        add_box(bm_t, uv_t, (cx, cy, sh_l.z - 0.04), (0.14, 0.08, 0.12), rot_z=ang)

    # 3. Carved Mesoamerican Ceremonial Belt & Stepped Front/Back Loincloth (Maxtlatl)
    for i in range(14):
        a = gc.TAU * i / 14
        cx = math.sin(a) * 0.35
        cy = waist_c.y - math.cos(a) * 0.27
        add_box(bm_g, uv_g, (cx, cy, waist_c.z - 0.04), (0.16, 0.10, 0.16), rot_z=a)
    # Front & back ceremonial terracotta stone apron panels with gold border
    add_box(bm_t, uv_t, (0.0, pelvis_c.y - 0.27, pelvis_c.z - 0.28), (0.34, 0.07, 0.58))
    add_box(bm_g, uv_g, (0.0, pelvis_c.y - 0.30, pelvis_c.z - 0.54), (0.38, 0.08, 0.09))
    add_box(bm_t, uv_t, (0.0, pelvis_c.y + 0.25, pelvis_c.z - 0.30), (0.38, 0.07, 0.62))

    for bm, name, mat in [(bm_t, 'SunGuardian_TerracottaArmor', mat_terracotta), (bm_g, 'SunGuardian_GoldArmor', mat_gold)]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(name + '_Mesh')
        bm.to_mesh(m)
        bm.free()
        ob = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        if name.endswith('TerracottaArmor'):
            ob_t = ob
        else:
            ob_g = ob

    return ob_t, ob_g, heart_pos


def main():
    gc.clear_scene()
    generate_sunstone_textures()

    # Muscular heroic mesoamerican stone-colossus anatomical morphs (3.55m tall!)
    morphs = [
        ('macrodetails/universal-male-averagemuscle-averageweight.target', 0.45),
        ('macrodetails-universal/Male.target', 0.85),
        ('macrodetails-universal/Muscle.target', 0.72),
        ('head/head-age-incr.target', 0.45),
        ('armslegs/l-upperarm-muscle-incr.target', 0.65),
        ('armslegs/r-upperarm-muscle-incr.target', 0.65),
        ('torso/torso-vshape-incr.target', 0.55),
    ]
    body_obj, verts_bl, joints, old_to_new, scale, z_shift = gc.load_sculpted_mpfb_base(
        morphs, target_height=3.55, body_name='SunGuardian_CarvedBody'
    )

    # Subtle carved-stone chiseled relief on body (keeping sculpted face crisp!)
    neck_z = joints['joint-neck'].z
    hy = joints['joint-head'].y
    for v in body_obj.data.vertices:
        p = v.co
        is_face = (p.z > neck_z + 0.06 and p.y < hy - 0.02 and abs(p.x) < 0.24)
        amp = 0.004 if is_face else 0.016
        chisel = math.sin(p.z * 14.0 + p.x * 8.0) * math.cos(p.y * 12.0) * amp
        v.co += v.normal * chisel
    body_obj.data.update()

    # Materials (Guardian_HeartCrystal & Guardian_EyesMask hooks preserved for live combat glow!)
    mat_body = gc.make_pbr_mat(
        'SunGuardian_StoneBody',
        al=gc.load_packed_image(TEX_OUT / 'sun_body_albedo.png', 'sRGB'),
        no=gc.load_packed_image(TEX_OUT / 'sun_normal.png', 'Non-Color'),
        ro=gc.load_packed_image(TEX_OUT / 'sun_rough.png', 'Non-Color'),
        em=gc.load_packed_image(TEX_OUT / 'sun_body_emissive.png', 'sRGB'),
        em_str=1.0,
        rough=0.78,
        met=0.06,
        n_str=1.15,
    )
    mat_terracotta = gc.make_pbr_mat(
        'SunGuardian_Terracotta',
        al=gc.load_packed_image(TEX_OUT / 'sun_terracotta.png', 'sRGB'),
        no=gc.load_packed_image(TEX_OUT / 'sun_normal.png', 'Non-Color'),
        ro=gc.load_packed_image(TEX_OUT / 'sun_rough.png', 'Non-Color'),
        rough=0.68,
        met=0.08,
        n_str=1.0,
    )
    mat_gold = gc.make_pbr_mat(
        'SunGuardian_Gold',
        al=gc.load_packed_image(TEX_OUT / 'sun_gold.png', 'sRGB'),
        rough=0.28,
        met=0.82,
        coat=0.35,
    )
    mat_jade = gc.make_pbr_mat(
        'SunGuardian_TurquoiseJade',
        base=(0.12, 0.78, 0.68, 1.0),
        rough=0.22,
        met=0.12,
        em_col=(0.14, 0.90, 0.78, 1.0),
        em_str=0.85,
        coat=0.5,
    )
    mat_plume = gc.make_pbr_mat(
        'SunGuardian_QuetzalPlume',
        base=(0.03, 0.36, 0.20, 1.0),
        rough=0.38,
        met=0.18,
        em_col=(0.04, 0.45, 0.26, 1.0),
        em_str=0.12,
        coat=0.35,
    )
    mat_heart = gc.make_pbr_mat(
        'Guardian_HeartCrystal',
        base=(1.0, 0.72, 0.18, 1.0),
        rough=0.12,
        met=0.15,
        em_col=(1.0, 0.66, 0.10, 1.0),
        em_str=2.6,
        coat=0.85,
    )
    mat_eyes = gc.make_pbr_mat(
        'Guardian_EyesMask',
        base=(1.0, 0.86, 0.28, 1.0),
        rough=0.10,
        met=0.05,
        em_col=(1.0, 0.78, 0.16, 1.0),
        em_str=3.2,
    )

    body_obj.data.materials.append(mat_body)
    eyes_obj = gc.load_fitted_mhclo_eyes(verts_bl, mat_eyes)
    head_parts = build_mayan_headdress(joints, mat_gold, mat_terracotta, mat_jade, mat_plume)
    armor_t, armor_g, heart_pos = build_mesoamerican_armor(joints, mat_terracotta, mat_gold, mat_jade)
    heart_obj = gc.make_faceted_crystal('Guardian_HeartCrystal', heart_pos, 0.17, 0.12, 0.22, mat_heart)

    arm = gc.build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift, rig_name='SunGuardian_Rig')
    gc.attach_to_bone(eyes_obj, arm, 'head')
    for hp in head_parts:
        gc.attach_to_bone(hp, arm, 'head')
    gc.attach_to_bone(heart_obj, arm, 'spine_03')
    gc.transfer_skin_weights(armor_t, body_obj, arm)
    gc.transfer_skin_weights(armor_g, body_obj, arm)

    gc.bake_14_guardian_animations(arm, stance_style='sentinel')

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
    print(f'[MEX-GD] Exported {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')
    gc.render_guardian_studio(arm, joints, OUT_RENDERS, 'mexico-sunstone', bg_color=(0.04, 0.11, 0.11, 1.0), rim_color=(1.0, 0.78, 0.30))
    print(f'[MEX-GD] Rendered 4 studio views in {OUT_RENDERS}')


if __name__ == '__main__':
    main()
