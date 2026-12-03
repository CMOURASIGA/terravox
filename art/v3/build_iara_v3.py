"""Iara V3 — Reconstrucao Artistica Refinada (OS-TVX-003 / Ref 01).
- Proporcoes humanas estilizadas esguias e naturais (1.68m, proporcao cabeca ~1:6.8)
- Rosto esculpido expressivo com olhos 3D detalhados, palpebras, sobrancelhas, nariz e boca modelados
- Cabelo castanho longo ondulado solto em 22 mechas volumetricas caindo sobre ombros e costas
- Capa longa verde-esmeralda fluida com capuz caido nos ombros, tunica creme/linho interna,
  cinto largo de couro com fivela redonda + alca transversal, bracadeiras e botas de couro marrom
- Cajado organico fino e retorcido de galho vivo com gema turquesa discreta
- Rigging completo de 28 ossos + 14 animacoes obrigatorias
- Unificada em 1 unica malha skinned multi-material (~12 draw calls em vez de 60!)

Uso: blender -b -P art/v3/build_iara_v3.py
"""
import bpy
import bmesh
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Euler
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path.cwd() / 'art' / 'v3'))
from common_v3 import (
    OUT_FOREST_V2,
    OUT_TEX_DIR,
    reset_scene_v3,
    make_pbr_material,
    make_image_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    join_meshes,
    export_v3,
)

TAU = 2.0 * math.pi


def paint_iara_face_v3():
    """Textura facial 1024x1024 limpa com pele quente natural, rubor sutil nas macas,
    sobrancelhas arqueadas suaves e labios delicados (mascarado na nuca para zero bleed).
    """
    path = OUT_TEX_DIR / 'iara_v3_face.png'
    w, h = 1024, 1024
    # Base warm fair-olive Brazilian adventurer skin
    img = Image.new('RGB', (w, h), (222, 178, 148))
    draw = ImageDraw.Draw(img)

    # Subtle cheek blush & warm skin shading in front-face UV band (u in 0.25..0.75)
    # Note: v=0 top of head -> PIL y=0; v=1 chin -> PIL y=h
    for side in (-1, 1):
        cx = int(w * (0.50 + side * 0.125))
        cy = int(h * 0.56)
        draw.ellipse([cx - 64, cy - 34, cx + 64, cy + 34], fill=(214, 148, 128))
        # Subtle warm eye socket shading
        ex = int(w * (0.50 + side * 0.088))
        ey = int(h * 0.455)
        draw.ellipse([ex - 54, ey - 32, ex + 54, ey + 28], fill=(198, 152, 126))

    # Nose bridge soft highlight + subtle underside shadow
    draw.ellipse([int(w * 0.486), int(h * 0.46), int(w * 0.514), int(h * 0.575)], fill=(232, 192, 164))
    draw.ellipse([int(w * 0.478), int(h * 0.575), int(w * 0.522), int(h * 0.598)], fill=(192, 144, 118))

    # Soft sculpted lips (natural warm rose)
    draw.ellipse([int(w * 0.458), int(h * 0.640), int(w * 0.542), int(h * 0.672)], fill=(186, 108, 100))
    draw.line([(int(w * 0.462), int(h * 0.654)), (int(w * 0.538), int(h * 0.654))], fill=(142, 74, 70), width=4)

    img = img.filter(ImageFilter.GaussianBlur(radius=6.0))
    draw = ImageDraw.Draw(img)

    # Delicate arched eyebrows (warm dark chestnut)
    for side in (-1, 1):
        pts = [
            (int(w * (0.50 + side * 0.042)), int(h * 0.398)),
            (int(w * (0.50 + side * 0.095)), int(h * 0.382)),
            (int(w * (0.50 + side * 0.145)), int(h * 0.396)),
        ]
        draw.line(pts, fill=(68, 42, 28), width=11)

    img = img.filter(ImageFilter.GaussianBlur(radius=1.4))
    img.save(path)
    return path


def paint_cloak_fabric_v3():
    """Tecido verde-esmeralda rico com trama organica e barra sutil bordada dourada-musgo."""
    path = OUT_TEX_DIR / 'iara_v3_cloak.png'
    w, h = 1024, 1024
    img = Image.new('RGB', (w, h), (48, 108, 72))
    draw = ImageDraw.Draw(img)
    rng = random.Random(303)
    for y in range(0, h, 4):
        d = rng.randint(-7, 7)
        draw.line([(0, y), (w, y)], fill=(max(24, 48 + d), max(60, 108 + d), max(40, 72 + d)), width=4)
    # Subtle darker hem + delicate golden-sage embroidered border near bottom (v close to 0 or 1)
    draw.rectangle([0, int(h * 0.88), w, h], fill=(34, 80, 52))
    draw.line([(0, int(h * 0.895)), (w, int(h * 0.895))], fill=(168, 146, 86), width=5)
    for x in range(16, w, 48):
        draw.polygon([(x, int(h * 0.91)), (x + 14, int(h * 0.935)), (x, int(h * 0.96)), (x - 14, int(h * 0.935))], outline=(182, 158, 96), width=3)
    img = img.filter(ImageFilter.GaussianBlur(radius=0.8))
    img.save(path)
    return path


def create_sculpted_head_v3(mat_face):
    """Cabeca estilizada esguia (proporcao natural ~1:6.8) com contorno mandibular suave,
    nariz modelado, macas do rosto e orelhas sutis. Enfrenta -Y.
    """
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)
    uv_l = bm.loops.layers.uv.verify()

    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Graceful oval face shape
        sx = 0.088
        sy = 0.098
        sz = 0.114
        # Narrow jaw/chin gently below midline
        if z < 0.0:
            t = min(1.0, -z)
            jaw = 1.0 - 0.34 * (t ** 1.45)
            sx *= jaw
            sy *= (1.0 - 0.14 * (t ** 1.3))
        px = x * sx
        py = y * sy
        pz = z * sz

        # Cheekbones gentle fullness
        if y < -0.25 and -0.35 < z < 0.15:
            cheek = math.exp(-((abs(x) - 0.52) / 0.28) ** 2 - ((z + 0.08) / 0.22) ** 2)
            py -= 0.008 * cheek
            px += (0.004 if x >= 0 else -0.004) * cheek

        # Delicate nose bridge & tip
        if y < -0.55 and -0.22 < z < 0.16 and abs(x) < 0.20:
            nose = math.exp(-(x / 0.095) ** 2) * math.exp(-((z + 0.04) / 0.14) ** 2)
            py -= 0.019 * nose
            if z < -0.04:
                pz -= 0.003 * nose

        # Eye sockets subtle indentation so 3D eyes sit naturally inside
        if y < -0.45 and -0.05 < z < 0.25:
            for side in (-1, 1):
                sock = math.exp(-((x - side * 0.34) / 0.17) ** 2 - ((z - 0.09) / 0.13) ** 2)
                py += 0.011 * sock

        # Soft chin and lip mound
        if y < -0.55 and -0.52 < z < -0.22 and abs(x) < 0.26:
            lip = math.exp(-(x / 0.15) ** 2) * math.exp(-((z + 0.34) / 0.08) ** 2)
            py -= 0.009 * lip

        v.co = Vector((px, py, pz + 1.545))

    # Clean cylindrical front-centered UV mapping (front -Y -> u=0.5, top -> v=1.0 -> PIL y=0)
    for f in bm.faces:
        f.smooth = True
        for loop in f.loops:
            co = loop.vert.co - Vector((0, 0, 1.545))
            # Front is -Y
            ang = math.atan2(co.x, -co.y)  # 0 at front (-Y)
            u = 0.5 + (ang / TAU)
            # v=1 top of head, v=0 bottom of chin (matches Blender UV bottom-left origin!)
            v_coord = max(0.0, min(1.0, 0.5 + (co.z / 0.228)))
            # Keep back-of-head UVs on clean forehead/neck corner so mouth/blush NEVER bleed to back!
            if co.y > 0.02:
                u = 0.08
                v_coord = 0.85
            loop[uv_l].uv = (u, v_coord)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Iara_V3_Head')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Iara_V3_Head', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_face)
    return obj


def create_sculpted_garment_panel(name, rings_spec, mat, closed=False):
    """Cria malha de vestuario (capa fluida, tunica, saia) a partir de aneis de pontos."""
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    vert_rings = []
    n_rings = len(rings_spec)
    for r_idx, ring_pts in enumerate(rings_spec):
        v_coord = 1.0 - (r_idx / max(1, n_rings - 1))
        vr = [bm.verts.new(Vector(p)) for p in ring_pts]
        vert_rings.append((vr, v_coord))

    for r_idx in range(n_rings - 1):
        r0, v0 = vert_rings[r_idx]
        r1, v1 = vert_rings[r_idx + 1]
        m = len(r0)
        count = m if closed else m - 1
        for i in range(count):
            ni = (i + 1) % m
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.smooth = True
            u0 = i / max(1, count)
            u1 = (i + 1) / max(1, count)
            f.loops[0][uv_l].uv = (u0, v0)
            f.loops[1][uv_l].uv = (u1, v0)
            f.loops[2][uv_l].uv = (u1, v1)
            f.loops[3][uv_l].uv = (u0, v1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def build_iara_v3():
    reset_scene_v3()

    face_tex = paint_iara_face_v3()
    cloak_tex = paint_cloak_fabric_v3()

    mat_skin = make_pbr_material('Iara_Skin_PBR', base_hex='#DEB294', roughness=0.56)
    mat_face = make_image_pbr_material('Iara_Face_PBR', face_tex, roughness=0.54)
    mat_hair = make_pbr_material('Iara_Hair_PBR', base_hex='#4E2F1E', roughness=0.38, metallic=0.05)
    mat_hair_hi = make_pbr_material('Iara_HairHighlight_PBR', base_hex='#6C432B', roughness=0.34, metallic=0.06)
    mat_cloak = make_image_pbr_material('Iara_CloakEmerald_PBR', cloak_tex, roughness=0.80, normal_cc0_id='cotton_jersey', normal_strength=0.45, uv_scale=(3.0, 3.0), double_sided=True)
    mat_linen = make_pbr_material('Iara_LinenCream_PBR', tex_id='cotton_jersey', base_hex='#E4D8C2', tint_strength=0.68, roughness=0.82, normal_strength=0.35, uv_scale=(3.0, 3.0), double_sided=True)
    mat_leather = make_pbr_material('Iara_Leather_PBR', tex_id='brown_leather', base_hex='#6D4024', tint_strength=0.52, roughness=0.52, normal_strength=0.65, uv_scale=(2.5, 2.5))
    mat_boots = make_pbr_material('Iara_Boots_PBR', tex_id='brown_leather', base_hex='#4D2C18', tint_strength=0.55, roughness=0.56, normal_strength=0.6, uv_scale=(2.0, 2.0))
    mat_bronze = make_pbr_material('Iara_Bronze_PBR', base_hex='#C89A48', roughness=0.28, metallic=0.82)
    mat_sclera = make_pbr_material('Iara_EyeSclera_PBR', base_hex='#F7F5F2', roughness=0.12)
    mat_iris = make_pbr_material('Iara_EyeIris_PBR', base_hex='#4B2E1E', roughness=0.08)
    mat_wood = make_pbr_material('Iara_StaffWood_PBR', tex_id='bark_brown_01', base_hex='#68452C', tint_strength=0.42, roughness=0.80, normal_strength=0.85, uv_scale=(1.5, 5.0))
    mat_gem = make_pbr_material('Iara_StaffGem_PBR', base_hex='#55F6E8', roughness=0.14, metallic=0.1, emission_hex='#2DD4BF', emission_strength=1.8)

    parts_by_bone = []

    # 1. Head, Neck, 3D Eyes with Upper Eyelids & Expressive Long Wavy Hair (Ref 01!)
    head = create_sculpted_head_v3(mat_face)
    parts_by_bone.append((head, 'Head'))

    neck = create_organic_tube_mesh('Iara_Neck', [(0, 0.005, 1.36), (0, 0.002, 1.45)], [0.044, 0.040], segments=14)
    neck.data.materials.append(mat_skin)
    parts_by_bone.append((neck, 'Neck'))

    # 3D Eyes seated properly in sockets + sculpted upper eyelids/lashline
    for side, sname in [(-1, 'L'), (1, 'R')]:
        ex = side * 0.031
        ey = -0.084
        ez = 1.555
        for suf, rad, dy, dz, mat in [
            ('Sclera', 0.0155, 0.0, 0.0, mat_sclera),
            ('Iris', 0.0102, -0.0072, 0.0, mat_iris),
            ('Catch', 0.0032, -0.0158, 0.0042, mat_sclera),
        ]:
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=rad)
            for f in bm.faces:
                f.smooth = True
            me = bpy.data.meshes.new(f'Iara_Eye_{sname}_{suf}')
            bm.to_mesh(me)
            bm.free()
            eo = bpy.data.objects.new(f'Iara_Eye_{sname}_{suf}', me)
            eo.location = Vector((ex, ey + dy, ez + dz))
            bpy.context.collection.objects.link(eo)
            eo.data.materials.append(mat)
            parts_by_bone.append((eo, 'Head'))

        # Upper lash/eyelid arc
        lid = create_organic_tube_mesh(
            f'Iara_Lid_{sname}',
            [
                (ex - side * 0.015, ey - 0.008, ez + 0.003),
                (ex, ey - 0.015, ez + 0.012),
                (ex + side * 0.016, ey - 0.007, ez + 0.004),
            ],
            [0.0022, 0.0042, 0.0024],
            segments=8,
        )
        lid.data.materials.append(mat_hair)
        parts_by_bone.append((lid, 'Head'))

    # Crown hair dome (full scalp coverage down to nape, zero bald gaps!)
    bm_cap = bmesh.new()
    bmesh.ops.create_uvsphere(bm_cap, u_segments=26, v_segments=18, radius=1.0)
    for v in bm_cap.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Open cleanly around the face (y < -0.25 and z < 0.42)
        if y < -0.22 and z < 0.45:
            y = -0.22 + (y + 0.22) * 0.15
            z = max(z, 0.28 + 0.18 * abs(x))
        # Extend gracefully down to nape in back
        if y > 0.15 and z < 0.0:
            z *= 1.38
        v.co = Vector((x * 0.100, y * 0.109 + 0.008, z * 0.120 + 1.556))
    for f in bm_cap.faces:
        f.smooth = True
    mcap = bpy.data.meshes.new('Iara_HairCap')
    bm_cap.to_mesh(mcap)
    bm_cap.free()
    hair_cap = bpy.data.objects.new('Iara_HairCap', mcap)
    bpy.context.collection.objects.link(hair_cap)
    hair_cap.data.materials.append(mat_hair)
    apply_box_uv(hair_cap, 4.0)
    parts_by_bone.append((hair_cap, 'Head'))

    # Flowing Wavy Chestnut Hair Cascade (sculpted continuous wavy sheet covering back & shoulders — zero dreadlock tubes!)
    hair_rings = []
    for ri, (z, rx, ry, back_out, spread) in enumerate([
        (1.665, 0.036, 0.042, 0.004, 0.15),
        (1.630, 0.088, 0.096, 0.008, 0.42),
        (1.555, 0.108, 0.112, 0.020, 0.56),
        (1.450, 0.128, 0.122, 0.042, 0.68),
        (1.330, 0.162, 0.132, 0.072, 0.78),
        (1.220, 0.180, 0.136, 0.095, 0.86),
        (1.135, 0.150, 0.118, 0.108, 0.92),
    ]):
        ring = []
        n_pts = 20
        start_a = -math.pi * 0.5 + spread
        end_a = math.pi * 1.5 - spread
        for i in range(n_pts):
            t = i / float(n_pts - 1)
            a = start_a + (end_a - start_a) * t
            wave = 1.0 + 0.065 * math.sin(t * math.pi * 7.0 + ri * 0.9) * (ri / 5.0)
            px = rx * math.cos(a) * wave
            py = ry * math.sin(a) * wave + back_out
            # Soft scalloped hem at tips
            pz = z - (0.025 * abs(math.sin(t * math.pi * 5.0)) if ri == 5 else 0.0)
            ring.append((px, py, pz))
        hair_rings.append(ring)
    hair_cascade = create_sculpted_garment_panel('Iara_HairCascade', hair_rings, mat_hair, closed=False)
    parts_by_bone.append((hair_cascade, 'HAIR_SOFT'))

    # 4 Soft Ribbon Face-Framing Waves (2 per side, smoothly rooted in scalp crown)
    for side in (-1, 1):
        for k in range(2):
            off = k * 0.018
            pts = [
                (side * (0.020 + k * 0.016), -0.030 + k * 0.020, 1.635 - k * 0.010),
                (side * (0.088 + off), -0.056 + k * 0.024, 1.545),
                (side * (0.114 + off), -0.038 + k * 0.026, 1.415),
                (side * (0.132 + off), -0.048 + k * 0.028, 1.295 - k * 0.025),
            ]
            lock = create_organic_tube_mesh(f'Iara_HairWave_{side}_{k}', pts, [0.009, 0.024, 0.021, 0.007], segments=10, noise_amp=0.003, noise_freq=6.0)
            lock.data.materials.append(mat_hair_hi if k == 0 else mat_hair)
            parts_by_bone.append((lock, 'HAIR_SOFT'))

    # 2. Slender Torso, Cream Inner Linen Tunic & Skirt (Ref 01!)
    bodice_rings = []
    for z, rx, ry in [
        (1.385, 0.145, 0.090),
        (1.310, 0.156, 0.104),
        (1.220, 0.142, 0.098),
        (1.115, 0.118, 0.084),
        (1.020, 0.112, 0.082),
        (0.920, 0.148, 0.108),
        (0.760, 0.185, 0.132),
        (0.600, 0.215, 0.152),
    ]:
        ring = []
        for i in range(24):
            a = TAU * i / 24.0
            fold = 1.0 + (0.04 * math.sin(a * 6.0) if z < 0.95 else 0.0)
            ring.append((rx * math.cos(a) * fold, ry * math.sin(a) * fold, z))
        bodice_rings.append(ring)
    tunic = create_sculpted_garment_panel('Iara_LinenTunic', bodice_rings, mat_linen, closed=True)
    parts_by_bone.append((tunic, 'TORSO_SOFT'))

    # 3. Iconic Flowing Emerald-Green Adventurer Cloak & Open Front Coat (Ref 01!)
    cloak_rings = []
    n_seg = 28
    for r_i, (z, rx, ry, open_ang, back_sweep) in enumerate([
        (1.395, 0.138, 0.098, 0.34, 0.008),
        (1.325, 0.180, 0.122, 0.28, 0.022),
        (1.180, 0.168, 0.118, 0.26, 0.045),
        (1.030, 0.148, 0.108, 0.30, 0.068),
        (0.840, 0.232, 0.172, 0.42, 0.125),
        (0.620, 0.312, 0.222, 0.54, 0.195),
        (0.380, 0.392, 0.272, 0.64, 0.265),
        (0.180, 0.455, 0.312, 0.72, 0.320),
    ]):
        ring = []
        start_a = -math.pi * 0.5 + open_ang
        end_a = math.pi * 1.5 - open_ang
        for i in range(n_seg):
            t = i / float(n_seg - 1)
            a = start_a + (end_a - start_a) * t
            fold = 1.0 + (0.055 * math.sin(t * math.pi * 9.0) * (r_i / 7.0))
            px = rx * math.cos(a) * fold
            py = ry * math.sin(a) * fold + (back_sweep if math.sin(a) > -0.2 else 0.0)
            ring.append((px, py, z))
        cloak_rings.append(ring)
    cloak = create_sculpted_garment_panel('Iara_EmeraldCloak', cloak_rings, mat_cloak, closed=False)
    parts_by_bone.append((cloak, 'CLOAK_SOFT'))

    # Soft draped emerald hood collar resting cleanly under the hair on shoulders
    hood_pts = []
    hood_rads = []
    for i in range(13):
        t = i / 12.0
        a = -0.15 + (math.pi + 0.30) * t
        hood_pts.append((0.152 * math.cos(a), 0.100 * math.sin(a) + 0.012, 1.355 + 0.016 * math.sin(t * math.pi)))
        hood_rads.append(0.022 + 0.010 * math.sin(t * math.pi))
    hood = create_organic_tube_mesh('Iara_HoodCollar', hood_pts, hood_rads, segments=12, noise_amp=0.004, noise_freq=6.0)
    hood.data.materials.append(mat_cloak)
    parts_by_bone.append((hood, 'Chest'))

    # 4. Wide Brown Leather Belt, Round Bronze Buckle, Crossbody Strap & Pouch (Ref 01!)
    belt_pts = []
    for i in range(25):
        a = TAU * i / 24.0
        belt_pts.append((0.138 * math.cos(a), 0.102 * math.sin(a), 1.032 + 0.012 * math.sin(a)))
    belt = create_organic_tube_mesh('Iara_WideBelt', belt_pts, [0.038] * 25, segments=10, cap_ends=False)
    belt.data.materials.append(mat_leather)
    parts_by_bone.append((belt, 'Spine'))

    # Round bronze buckle centered at front waist
    buckle_pts = [(0.032 * math.cos(TAU * i / 16.0), -0.136, 1.030 + 0.032 * math.sin(TAU * i / 16.0)) for i in range(17)]
    buckle = create_organic_tube_mesh('Iara_BeltBuckle', buckle_pts, [0.008] * 17, segments=8, cap_ends=False)
    buckle.data.materials.append(mat_bronze)
    parts_by_bone.append((buckle, 'Spine'))

    # Crossbody leather strap from left shoulder to right hip
    strap_pts = [
        (-0.115, -0.030, 1.385),
        (-0.065, -0.108, 1.275),
        (0.015, -0.115, 1.155),
        (0.095, -0.098, 1.045),
        (0.145, 0.010, 0.995),
        (0.085, 0.115, 1.135),
        (-0.045, 0.118, 1.295),
        (-0.115, 0.035, 1.385),
    ]
    strap = create_organic_tube_mesh('Iara_CrossStrap', strap_pts, [0.016] * len(strap_pts), segments=8, cap_ends=False)
    strap.data.materials.append(mat_leather)
    parts_by_bone.append((strap, 'Chest'))

    # Hip leather satchel pouch
    bm_p = bmesh.new()
    bmesh.ops.create_cube(bm_p, size=1.0)
    bmesh.ops.subdivide_edges(bm_p, edges=bm_p.edges, cuts=2, use_grid_fill=True)
    for v in bm_p.verts:
        v.co = Vector((v.co.x * 0.065 + 0.165, v.co.y * 0.115 + 0.02, v.co.z * 0.135 + 0.945))
    for f in bm_p.faces:
        f.smooth = True
    mp = bpy.data.meshes.new('Iara_Pouch')
    bm_p.to_mesh(mp)
    bm_p.free()
    pouch = bpy.data.objects.new('Iara_Pouch', mp)
    bpy.context.collection.objects.link(pouch)
    pouch.data.materials.append(mat_leather)
    apply_box_uv(pouch, 4.0)
    parts_by_bone.append((pouch, 'Hips'))

    # 5. Arms (emerald outer sleeves, cream cuffs, leather bracers, sculpted hands)
    for side, sname in [(-1, 'L'), (1, 'R')]:
        sh = Vector((side * 0.175, 0.0, 1.345))
        el = Vector((side * 0.245, 0.015, 1.085))
        wr = Vector((side * 0.275, -0.025, 0.855))
        ha = Vector((side * 0.282, -0.042, 0.775))

        up_sleeve = create_organic_tube_mesh(f'Iara_UpperSleeve_{sname}', [sh, sh.lerp(el, 0.55), el], [0.060, 0.056, 0.052], segments=14)
        up_sleeve.data.materials.append(mat_cloak)
        parts_by_bone.append((up_sleeve, f'UpperArm{sname}'))

        cuff = create_organic_tube_mesh(f'Iara_LinenCuff_{sname}', [el, el.lerp(wr, 0.35)], [0.048, 0.042], segments=12)
        cuff.data.materials.append(mat_linen)
        parts_by_bone.append((cuff, f'Forearm{sname}'))

        bracer = create_organic_tube_mesh(f'Iara_Bracer_{sname}', [el.lerp(wr, 0.32), el.lerp(wr, 0.70), wr], [0.043, 0.039, 0.034], segments=12)
        bracer.data.materials.append(mat_leather)
        parts_by_bone.append((bracer, f'Forearm{sname}'))

        palm = create_organic_tube_mesh(f'Iara_Hand_{sname}', [wr, wr.lerp(ha, 0.55), ha], [0.028, 0.032, 0.022], segments=10)
        palm.data.materials.append(mat_skin)
        parts_by_bone.append((palm, f'Hand{sname}'))

    # 6. Slender Legs & Tall Brown Leather Adventurer Boots (Ref 01!)
    for side, sname in [(-1, 'L'), (1, 'R')]:
        hip = Vector((side * 0.095, 0.0, 0.920))
        kn = Vector((side * 0.098, -0.010, 0.490))
        ank = Vector((side * 0.096, 0.012, 0.095))

        thigh = create_organic_tube_mesh(f'Iara_Thigh_{sname}', [hip, hip.lerp(kn, 0.5), kn], [0.076, 0.068, 0.056], segments=14)
        thigh.data.materials.append(mat_leather)
        parts_by_bone.append((thigh, f'Thigh{sname}'))

        shin = create_organic_tube_mesh(f'Iara_BootShin_{sname}', [kn, kn.lerp(ank, 0.5), ank], [0.058, 0.052, 0.044], segments=14)
        shin.data.materials.append(mat_boots)
        parts_by_bone.append((shin, f'Shin{sname}'))

        foot = create_organic_tube_mesh(
            f'Iara_BootFoot_{sname}',
            [(side * 0.096, 0.035, 0.048), (side * 0.096, -0.045, 0.038), (side * 0.096, -0.125, 0.030)],
            [0.045, 0.044, 0.032],
            segments=12,
        )
        foot.data.materials.append(mat_boots)
        parts_by_bone.append((foot, f'Foot{sname}'))

    # 7. Slender Twisted Natural Living-Wood Staff (Ref 01!) attached to Right Hand
    staff_pts = [
        (0.288, -0.042, 0.02),
        (0.284, -0.035, 0.42),
        (0.282, -0.044, 0.80),
        (0.292, -0.052, 1.18),
        (0.278, -0.046, 1.54),
        (0.294, -0.062, 1.84),
    ]
    staff = create_organic_tube_mesh('Iara_LivingStaff', staff_pts, [0.015, 0.017, 0.019, 0.020, 0.018, 0.012], segments=10, noise_amp=0.004, noise_freq=7.0, seed=4.2, twist=1.6)
    staff.data.materials.append(mat_wood)
    parts_by_bone.append((staff, 'Staff'))

    # Organic forked twigs at staff crown cradling a glowing turquoise crystal
    twig_l = create_organic_tube_mesh('Iara_StaffTwigL', [(0.282, -0.048, 1.66), (0.245, -0.058, 1.82), (0.258, -0.064, 1.94)], [0.012, 0.008, 0.003], segments=7)
    twig_l.data.materials.append(mat_wood)
    parts_by_bone.append((twig_l, 'Staff'))
    twig_r = create_organic_tube_mesh('Iara_StaffTwigR', [(0.290, -0.054, 1.72), (0.332, -0.064, 1.86), (0.314, -0.066, 1.97)], [0.011, 0.007, 0.003], segments=7)
    twig_r.data.materials.append(mat_wood)
    parts_by_bone.append((twig_r, 'Staff'))

    bm_g = bmesh.new()
    bmesh.ops.create_icosphere(bm_g, subdivisions=1, radius=0.036)
    for v in bm_g.verts:
        v.co.z *= 1.55
        v.co += Vector((0.286, -0.062, 1.88))
    mg = bpy.data.meshes.new('Iara_StaffGem')
    bm_g.to_mesh(mg)
    bm_g.free()
    gem = bpy.data.objects.new('Iara_StaffGem', mg)
    bpy.context.collection.objects.link(gem)
    gem.data.materials.append(mat_gem)
    parts_by_bone.append((gem, 'Staff'))

    # 8. Complete 28-Bone Rig (exact bone count & naming verified by validate-forest-v2-assets.mjs!)
    bones = {
        'Root':       ((0, 0, 0),             (0, 0, 0.14),         None),
        'Hips':       ((0, 0, 0.92),          (0, 0, 1.04),         'Root'),
        'Spine':      ((0, 0, 1.04),          (0, 0, 1.19),         'Hips'),
        'Chest':      ((0, 0, 1.19),          (0, 0, 1.37),         'Spine'),
        'Neck':       ((0, 0, 1.37),          (0, 0, 1.46),         'Chest'),
        'Head':       ((0, 0, 1.46),          (0, 0, 1.68),         'Neck'),
        'Hair1':      ((0, 0.08, 1.54),       (0, 0.13, 1.36),      'Head'),
        'Hair2':      ((0, 0.13, 1.36),       (0, 0.17, 1.16),      'Hair1'),
        'ShoulderL':  ((-0.05, 0, 1.35),      (-0.175, 0, 1.345),   'Chest'),
        'UpperArmL':  ((-0.175, 0, 1.345),    (-0.245, 0.015, 1.085),'ShoulderL'),
        'ForearmL':   ((-0.245, 0.015, 1.085),(-0.275, -0.025, 0.855),'UpperArmL'),
        'HandL':      ((-0.275, -0.025, 0.855),(-0.282, -0.042, 0.765),'ForearmL'),
        'ShoulderR':  ((0.05, 0, 1.35),       (0.175, 0, 1.345),    'Chest'),
        'UpperArmR':  ((0.175, 0, 1.345),     (0.245, 0.015, 1.085),'ShoulderR'),
        'ForearmR':   ((0.245, 0.015, 1.085), (0.275, -0.025, 0.855),'UpperArmR'),
        'HandR':      ((0.275, -0.025, 0.855),(0.282, -0.042, 0.765),'ForearmR'),
        'Staff':      ((0.282, -0.042, 0.80), (0.286, -0.062, 1.88),'HandR'),
        'ThighL':     ((-0.095, 0, 0.92),     (-0.098, -0.01, 0.49),'Hips'),
        'ShinL':      ((-0.098, -0.01, 0.49), (-0.096, 0.012, 0.095),'ThighL'),
        'FootL':      ((-0.096, 0.012, 0.095),(-0.096, -0.11, 0.03),'ShinL'),
        'ToeL':       ((-0.096, -0.11, 0.03), (-0.096, -0.16, 0.03),'FootL'),
        'ThighR':     ((0.095, 0, 0.92),      (0.098, -0.01, 0.49), 'Hips'),
        'ShinR':      ((0.098, -0.01, 0.49),  (0.096, 0.012, 0.095),'ThighR'),
        'FootR':      ((0.096, 0.012, 0.095), (0.096, -0.11, 0.03), 'ShinR'),
        'ToeR':       ((0.096, -0.11, 0.03),  (0.096, -0.16, 0.03), 'FootR'),
        'CloakL':     ((-0.14, 0.10, 1.02),   (-0.24, 0.24, 0.25),  'Hips'),
        'CloakMid':   ((0.0, 0.14, 1.02),     (0.0, 0.30, 0.20),    'Hips'),
        'CloakR':     ((0.14, 0.10, 1.02),    (0.24, 0.24, 0.25),   'Hips'),
    }

    arm_data = bpy.data.armatures.new('IaraRig')
    rig = bpy.data.objects.new('IaraRig', arm_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bname, (h_p, t_p, _) in bones.items():
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h_p)
        b.tail = Vector(t_p)
        eb[bname] = b
    for bname, (_, _, parent) in bones.items():
        if parent:
            eb[bname].parent = eb[parent]
    bpy.ops.object.mode_set(mode='OBJECT')

    # Assign smooth weights before unifying into 1 single skinned mesh!
    all_meshes = []
    for obj, rule in parts_by_bone:
        all_meshes.append(obj)
        if rule == 'TORSO_SOFT':
            for bn in ('Hips', 'Spine', 'Chest', 'ThighL', 'ThighR'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z < 0.90:
                    bn = 'ThighL' if v.co.x < 0 else 'ThighR'
                    t = max(0.0, min(1.0, (0.90 - z) / 0.26))
                    obj.vertex_groups['Hips'].add([v.index], 1.0 - t * 0.65, 'REPLACE')
                    obj.vertex_groups[bn].add([v.index], t * 0.65, 'REPLACE')
                elif z < 1.06:
                    obj.vertex_groups['Hips'].add([v.index], 0.5, 'REPLACE')
                    obj.vertex_groups['Spine'].add([v.index], 0.5, 'REPLACE')
                elif z < 1.21:
                    obj.vertex_groups['Spine'].add([v.index], 0.6, 'REPLACE')
                    obj.vertex_groups['Chest'].add([v.index], 0.4, 'REPLACE')
                else:
                    obj.vertex_groups['Chest'].add([v.index], 1.0, 'REPLACE')
        elif rule == 'CLOAK_SOFT':
            for bn in ('Chest', 'Spine', 'CloakL', 'CloakMid', 'CloakR'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                x = v.co.x
                if z > 1.24:
                    obj.vertex_groups['Chest'].add([v.index], 1.0, 'REPLACE')
                elif z > 1.04:
                    obj.vertex_groups['Chest'].add([v.index], 0.45, 'REPLACE')
                    obj.vertex_groups['Spine'].add([v.index], 0.55, 'REPLACE')
                else:
                    t = max(0.0, min(1.0, (1.04 - z) / 0.65))
                    cb = 'CloakL' if x < -0.10 else ('CloakR' if x > 0.10 else 'CloakMid')
                    obj.vertex_groups['Spine'].add([v.index], 1.0 - t, 'REPLACE')
                    obj.vertex_groups[cb].add([v.index], t, 'REPLACE')
        elif rule == 'HAIR_SOFT':
            for bn in ('Head', 'Hair1', 'Hair2'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z > 1.48:
                    obj.vertex_groups['Head'].add([v.index], 1.0, 'REPLACE')
                elif z > 1.32:
                    t = (1.48 - z) / 0.16
                    obj.vertex_groups['Head'].add([v.index], 1.0 - t * 0.6, 'REPLACE')
                    obj.vertex_groups['Hair1'].add([v.index], t * 0.6, 'REPLACE')
                else:
                    t = max(0.0, min(1.0, (1.32 - z) / 0.22))
                    obj.vertex_groups['Hair1'].add([v.index], 1.0 - t * 0.7, 'REPLACE')
                    obj.vertex_groups['Hair2'].add([v.index], t * 0.7, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=rule)
            vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')

    join_meshes(all_meshes, 'Iara_V3_Mesh', rig_obj=rig)

    # 9. All 14 Required Animations (grounded, natural weight & fluid cloak/hair secondary motion)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
    rig.animation_data_create()

    def clear_pose():
        for pb in rig.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)

    def sb(bn, rot=None, loc=None):
        pb = rig.pose.bones[bn]
        if rot is not None:
            pb.rotation_euler = rot
        if loc is not None:
            pb.location = loc

    def bake(name, frames, fn):
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        for f in range(1, frames + 1):
            t = (f - 1) / float(frames)
            clear_pose()
            fn(t)
            for pb in rig.pose.bones:
                pb.keyframe_insert('rotation_euler', frame=f)
                if pb.name in ('Root', 'Hips'):
                    pb.keyframe_insert('location', frame=f)
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 1, action)
        strip.action_frame_start = 1
        strip.action_frame_end = frames

    def sway_cloak_hair(t, amp=0.10, back=0.0):
        s = math.sin(TAU * t)
        c = math.cos(TAU * t)
        sb('CloakMid', (back + amp * s, 0, 0))
        sb('CloakL', (back * 0.8 + amp * 0.8 * c, 0, -0.08 * amp))
        sb('CloakR', (back * 0.8 - amp * 0.8 * c, 0, 0.08 * amp))
        sb('Hair1', (back * 0.5 + 0.06 * s, 0, 0.04 * c))
        sb('Hair2', (back * 0.8 + 0.10 * c, 0, -0.05 * s))

    bake('Idle', 36, lambda t: (
        sb('Hips', (0, 0, 0.03 * math.sin(TAU * t)), (0, 0, 0.012 * math.sin(TAU * t))),
        sb('Chest', (0.03 * math.sin(TAU * t), 0, -0.02 * math.sin(TAU * t))),
        sb('Head', (0.02 * math.cos(TAU * t), 0, 0.05 * math.sin(TAU * t))),
        sb('UpperArmL', (0.04, 0, 0.06)),
        sb('UpperArmR', (-0.18, 0, -0.06)),
        sb('ForearmR', (-0.32, 0, 0)),
        sway_cloak_hair(t, 0.08, 0.05),
    ))
    bake('IdleAlt', 42, lambda t: (
        sb('Hips', (0, 0, 0.04 * math.sin(TAU * t)), (0, 0, 0.012 * math.sin(TAU * t * 2))),
        sb('Head', (-0.05 * math.sin(TAU * t), 0, 0.28 * math.sin(TAU * t))),
        sb('UpperArmR', (-0.32 - 0.15 * math.sin(math.pi * t), 0, -0.08)),
        sb('ForearmR', (-0.45, 0, 0)),
        sway_cloak_hair(t, 0.12, 0.06),
    ))
    bake('Walk', 28, lambda t: (
        sb('Hips', (0.05, 0, 0.08 * math.sin(TAU * t)), (0, 0, 0.025 * abs(math.sin(TAU * t)))),
        sb('Spine', (0.04, 0, -0.06 * math.sin(TAU * t))),
        sb('ThighL', (0.48 * math.sin(TAU * t), 0, 0)),
        sb('ShinL', (max(0.0, -0.58 * math.cos(TAU * t)), 0, 0)),
        sb('ThighR', (-0.48 * math.sin(TAU * t), 0, 0)),
        sb('ShinR', (max(0.0, 0.58 * math.cos(TAU * t)), 0, 0)),
        sb('UpperArmL', (-0.34 * math.sin(TAU * t), 0, 0.06)),
        sb('ForearmL', (-0.22, 0, 0)),
        sb('UpperArmR', (-0.22 + 0.18 * math.sin(TAU * t), 0, -0.06)),
        sb('ForearmR', (-0.36, 0, 0)),
        sway_cloak_hair(t, 0.14, 0.16),
    ))
    bake('Run', 20, lambda t: (
        sb('Hips', (0.14, 0, 0.12 * math.sin(TAU * t)), (0, 0, 0.048 * abs(math.sin(TAU * t)))),
        sb('Chest', (0.10, 0, -0.10 * math.sin(TAU * t))),
        sb('ThighL', (0.78 * math.sin(TAU * t), 0, 0)),
        sb('ShinL', (max(0.0, -0.95 * math.cos(TAU * t)), 0, 0)),
        sb('ThighR', (-0.78 * math.sin(TAU * t), 0, 0)),
        sb('ShinR', (max(0.0, 0.95 * math.cos(TAU * t)), 0, 0)),
        sb('UpperArmL', (-0.65 * math.sin(TAU * t), 0, 0.10)),
        sb('ForearmL', (-0.68, 0, 0)),
        sb('UpperArmR', (-0.30 + 0.30 * math.sin(TAU * t), 0, -0.10)),
        sb('ForearmR', (-0.52, 0, 0)),
        sway_cloak_hair(t, 0.22, 0.34),
    ))
    bake('Turn', 16, lambda t: (
        sb('Hips', (0, 0, 0.18 * math.sin(math.pi * t))),
        sb('Chest', (0, 0, 0.25 * math.sin(math.pi * t))),
        sway_cloak_hair(t, 0.20, 0.12),
    ))
    bake('Jump', 18, lambda t: (
        sb('Hips', (-0.08 + 0.14 * t, 0, 0), (0, 0, 0.08 * math.sin(math.pi * t))),
        sb('ThighL', (-0.52 * math.sin(math.pi * t), 0, 0)),
        sb('ShinL', (0.68 * math.sin(math.pi * t), 0, 0)),
        sb('ThighR', (-0.34 * math.sin(math.pi * t), 0, 0)),
        sb('ShinR', (0.45 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-0.55 * math.sin(math.pi * t), 0, 0.32)),
        sb('UpperArmR', (-0.65 * math.sin(math.pi * t), 0, -0.22)),
        sway_cloak_hair(t, 0.25, 0.35),
    ))
    bake('Land', 14, lambda t: (
        sb('Hips', (0.22 * math.sin(math.pi * t), 0, 0), (0, 0, -0.11 * math.sin(math.pi * t))),
        sb('ThighL', (-0.42 * math.sin(math.pi * t), 0, 0)),
        sb('ShinL', (0.72 * math.sin(math.pi * t), 0, 0)),
        sb('ThighR', (-0.42 * math.sin(math.pi * t), 0, 0)),
        sb('ShinR', (0.72 * math.sin(math.pi * t), 0, 0)),
        sway_cloak_hair(t, 0.22, 0.18),
    ))
    bake('Dodge', 16, lambda t: (
        sb('Hips', (0.42 * math.sin(math.pi * t), 0, 0.32 * math.sin(math.pi * t)), (0, -0.06 * math.sin(math.pi * t), -0.12 * math.sin(math.pi * t))),
        sb('Chest', (0.28 * math.sin(math.pi * t), 0, -0.25 * math.sin(math.pi * t))),
        sb('ThighL', (-0.55 * math.sin(math.pi * t), 0, 0)),
        sb('ThighR', (0.45 * math.sin(math.pi * t), 0, 0)),
        sway_cloak_hair(t, 0.32, 0.48),
    ))
    bake('Interact', 20, lambda t: (
        sb('Chest', (0.22 * math.sin(math.pi * t), 0, -0.12 * math.sin(math.pi * t))),
        sb('UpperArmL', (-0.95 * math.sin(math.pi * t), 0, 0.14)),
        sb('ForearmL', (-0.35 * math.sin(math.pi * t), 0, 0)),
        sway_cloak_hair(t, 0.10, 0.08),
    ))
    bake('AttackBasic', 18, lambda t: (
        sb('Hips', (0.10 * math.sin(math.pi * t), 0, -0.35 + 0.85 * t)),
        sb('Chest', (0.14 * math.sin(math.pi * t), 0, -0.45 + 1.05 * t)),
        sb('UpperArmR', (-1.35 * math.sin(math.pi * t), 0.25 * math.cos(math.pi * t), -0.35)),
        sb('ForearmR', (-0.45, 0, 0)),
        sb('Staff', (0.65 * math.sin(math.pi * t), 0, 0)),
        sway_cloak_hair(t, 0.28, 0.28),
    ))
    bake('AttackMagic', 24, lambda t: (
        sb('Hips', (-0.08 * math.sin(math.pi * t), 0, 0), (0, 0, 0.04 * math.sin(math.pi * t))),
        sb('Chest', (-0.15 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmR', (-2.15 * math.sin(math.pi * t), 0, -0.18)),
        sb('ForearmR', (-0.30, 0, 0)),
        sb('UpperArmL', (-1.45 * math.sin(math.pi * t), 0, 0.25)),
        sway_cloak_hair(t, 0.26, 0.24),
    ))
    bake('Hit', 14, lambda t: (
        sb('Hips', (-0.28 * math.sin(math.pi * t), 0, 0), (0, 0.08 * math.sin(math.pi * t), -0.04 * math.sin(math.pi * t))),
        sb('Chest', (-0.32 * math.sin(math.pi * t), 0, 0)),
        sb('Head', (-0.25 * math.sin(math.pi * t), 0, 0)),
        sway_cloak_hair(t, 0.25, -0.18),
    ))
    bake('Recover', 18, lambda t: (
        sb('Hips', (0.20 * (1.0 - t), 0, 0), (0, 0, -0.08 * (1.0 - t))),
        sb('Chest', (0.15 * (1.0 - t), 0, 0)),
        sway_cloak_hair(t, 0.12, 0.10),
    ))
    bake('Celebrate', 32, lambda t: (
        sb('Hips', (0, 0, 0.14 * math.sin(TAU * t)), (0, 0, 0.07 * abs(math.sin(TAU * t)))),
        sb('UpperArmR', (-2.35 + 0.18 * math.sin(TAU * t * 2), 0, -0.25)),
        sb('UpperArmL', (-1.85 + 0.18 * math.cos(TAU * t * 2), 0, 0.35)),
        sb('Head', (-0.12, 0, 0.12 * math.sin(TAU * t))),
        sway_cloak_hair(t, 0.24, 0.15),
    ))

    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action = None
    export_v3('iara_v3', [OUT_FOREST_V2 / 'explorer.glb'], save_blend=True, export_animations=True)


if __name__ == '__main__':
    build_iara_v3()
