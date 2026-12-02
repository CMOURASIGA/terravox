"""Reconstrucao completa da personagem Iara V2 (OS-TVX-002 - NC-002 / Secao 10).
- Anatomia estilizada coerente (1.68m, proporcao ~1:5.8)
- Rosto esculpido com orbitas, olhos 3D detalhados, sobrancelhas, labios e orelhas
- Cabelo volumoso em camadas com tranca lateral articulada e fecho dourado
- Tunica esmeralda PBR (cotton_jersey CC0) com bordado brasileiro original
- Cinto, alca diagonal, bolsa de cartografa, mochila, bussola, mapa, bracadeiras e botas PBR (brown_leather CC0)
- Cajado organico de madeira PBR (bark_brown_01 CC0) com cristal de agua turquesa
- Rigging completo com 28 ossos + weight painting suave
- Todas as 14 animacoes obrigatorias (Idle, IdleAlt, Walk, Run, Turn, Jump, Land, Dodge,
  Interact, AttackBasic, AttackMagic, Hit, Recover, Celebrate)

Uso: blender -b -P art/v2/build_iara_v2.py
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector, Euler, noise
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from common_pbr import (
    reset_scene,
    OUT_TEX_DIR,
    make_pbr_material,
    make_image_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    set_smooth,
    save_and_export,
)

TAU = 2.0 * math.pi


def paint_iara_textures():
    """Gera texturas estilizadas pintadas de alta definicao para rosto, olhos, tunica bordada e bussola."""
    # 1. Textura da Tunica Esmeralda com bordado geometrico brasileiro na barra, mangas e gola
    tunic_path = OUT_TEX_DIR / 'iara_tunic_v2.png'
    w, h = 1024, 1024
    img = Image.new('RGB', (w, h), (30, 107, 99))
    draw = ImageDraw.Draw(img)
    # Subtle vertical linen weave + warm top-to-bottom shading
    for y in range(h):
        t = y / h
        r = int(24 + 14 * (1 - abs(t - 0.5) * 1.4))
        g = int(92 + 24 * (1 - abs(t - 0.5) * 1.3))
        b = int(85 + 22 * (1 - abs(t - 0.5) * 1.3))
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    # Subtle woven texture threads
    for x in range(0, w, 4):
        shade = 6 if (x // 4) % 2 == 0 else -5
        draw.line([(x, 0), (x, h)], fill=(max(0, 30 + shade), max(0, 108 + shade), max(0, 100 + shade)))
    # Lower decorative trim band (v near 0.08..0.19 -> y near 830..940 in PIL top-down)
    band_y0, band_y1 = 835, 935
    draw.rectangle([0, band_y0, w, band_y1], fill=(21, 74, 70))
    draw.rectangle([0, band_y0, w, band_y0 + 8], fill=(198, 158, 86))
    draw.rectangle([0, band_y1 - 8, w, band_y1], fill=(198, 158, 86))
    # Geometric Brazilian diamond/wave embroidery motif
    step = 64
    for x in range(0, w + step, step):
        cy = (band_y0 + band_y1) // 2
        pts = [(x, cy - 26), (x + 28, cy), (x, cy + 26), (x - 28, cy)]
        draw.polygon(pts, outline=(126, 224, 206), fill=(28, 98, 92))
        pts_in = [(x, cy - 12), (x + 12, cy), (x, cy + 12), (x - 12, cy)]
        draw.polygon(pts_in, fill=(218, 178, 96))
    # Upper collar embroidery band (near top of tunic UV)
    draw.rectangle([0, 70, w, 130], fill=(22, 80, 74))
    draw.rectangle([0, 124, w, 132], fill=(208, 168, 90))
    for x in range(16, w, 48):
        draw.polygon([(x, 82), (x + 16, 100), (x, 118), (x - 16, 100)], outline=(140, 232, 212))
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    img.save(tunic_path)

    # 2. Textura do Rosto (alinhada exatamente ao UV v=(z-1.43)/0.252 -> PIL y = (1-v)*1024)
    # z=1.580 (sobrancelha) -> v=0.595 -> y=414; z=1.555 (olho) -> v=0.496 -> y=516
    # z=1.520 (nariz) -> v=0.357 -> y=658; z=1.488 (labios) -> v=0.230 -> y=788
    face_path = OUT_TEX_DIR / 'iara_skin_face_v2.png'
    fw, fh = 1024, 1024
    fimg = Image.new('RGB', (fw, fh), (190, 134, 98))
    fd = ImageDraw.Draw(fimg)
    for y in range(fh):
        t = y / fh
        r = int(196 - 18 * abs(t - 0.50))
        g = int(138 - 18 * abs(t - 0.50))
        b = int(102 - 16 * abs(t - 0.50))
        fd.line([(0, y), (fw, y)], fill=(r, g, b))
    cheeks = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cheeks)
    # Soft rosy cheeks (around y=600..690)
    cd.ellipse([300, 585, 435, 685], fill=(198, 96, 80, 62))
    cd.ellipse([589, 585, 724, 685], fill=(198, 96, 80, 62))
    # Nose bridge highlight & nostrils (y=520..665)
    cd.ellipse([496, 525, 528, 650], fill=(224, 170, 134, 52))
    cd.ellipse([486, 652, 507, 670], fill=(122, 76, 54, 72))
    cd.ellipse([517, 652, 538, 670], fill=(122, 76, 54, 72))
    # Expressive arched eyebrows aligned over 3D eyes (u=0.5 +- 0.036/0.255 = 0.359 & 0.641 -> x=368 & 656; y=428)
    cd.polygon([(308, 434), (376, 412), (434, 428), (378, 434), (314, 448)], fill=(48, 30, 22, 240))
    cd.polygon([(716, 434), (648, 412), (590, 428), (646, 434), (710, 448)], fill=(48, 30, 22, 240))
    # Soft eyelid crease & lashes around 3D eye sockets (x=368 & 656, y=516)
    cd.ellipse([322, 476, 424, 554], fill=(128, 82, 60, 68))
    cd.ellipse([600, 476, 702, 554], fill=(128, 82, 60, 68))
    cd.arc([324, 478, 422, 548], start=195, end=348, fill=(32, 18, 14, 245), width=8)
    cd.arc([602, 478, 700, 548], start=192, end=345, fill=(32, 18, 14, 245), width=8)
    # Warm smiling natural lips aligned at y=785
    cd.polygon([(448, 782), (488, 766), (512, 774), (536, 766), (576, 782), (512, 796)], fill=(158, 72, 66, 225))
    cd.polygon([(454, 786), (512, 794), (570, 786), (546, 816), (478, 816)], fill=(176, 88, 80, 220))
    cd.line([(452, 784), (512, 790), (572, 784)], fill=(104, 44, 40, 210), width=4)
    cheeks = cheeks.filter(ImageFilter.GaussianBlur(radius=3.5))
    fimg = Image.alpha_composite(fimg.convert('RGBA'), cheeks).convert('RGB')
    fimg.save(face_path)

    # 3. Textura do Olho 3D (iris castanho-ambar rica com anel limbal e reflexo vivo)
    eye_path = OUT_TEX_DIR / 'iara_eye_v2.png'
    ew, eh = 512, 512
    eimg = Image.new('RGB', (ew, eh), (242, 238, 234))
    ed = ImageDraw.Draw(eimg)
    cx, cy = ew // 2, eh // 2
    ed.ellipse([cx - 135, cy - 135, cx + 135, cy + 135], fill=(42, 24, 16))
    ed.ellipse([cx - 122, cy - 122, cx + 122, cy + 122], fill=(116, 68, 30))
    ed.ellipse([cx - 104, cy - 104, cx + 104, cy + 104], fill=(156, 94, 40))
    ed.ellipse([cx - 82, cy - 82, cx + 82, cy + 82], fill=(184, 118, 48))
    for i in range(48):
        ang = TAU * i / 48.0
        ed.line(
            [(cx + 42 * math.cos(ang), cy + 42 * math.sin(ang)), (cx + 118 * math.cos(ang), cy + 118 * math.sin(ang))],
            fill=(78, 44, 20),
            width=2,
        )
    ed.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(14, 10, 12))
    ed.ellipse([cx - 66, cy - 70, cx - 22, cy - 26], fill=(255, 252, 244))
    ed.ellipse([cx + 30, cy + 28, cx + 50, cy + 48], fill=(255, 246, 224))
    eimg.save(eye_path)

    return tunic_path, face_path, eye_path


def create_loft_part(name, rings, u_scale=1.0, v_scale=1.0, close_bottom=True, close_top=True):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    b_rings = []
    n_rings = len(rings)
    for j, ring in enumerate(rings):
        b_rings.append([bm.verts.new(Vector(pt)) for pt in ring])
    bm.verts.ensure_lookup_table()
    n = len(rings[0])
    for j in range(n_rings - 1):
        v0 = (j / max(1, n_rings - 1)) * v_scale
        v1 = ((j + 1) / max(1, n_rings - 1)) * v_scale
        for i in range(n):
            ni = (i + 1) % n
            u0 = (i / n) * u_scale
            u1 = ((i + 1) / n) * u_scale
            f = bm.faces.new((b_rings[j][i], b_rings[j][ni], b_rings[j + 1][ni], b_rings[j + 1][i]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv
    if close_bottom:
        f = bm.faces.new(list(reversed(b_rings[0])))
        f.smooth = True
    if close_top:
        f = bm.faces.new(b_rings[-1])
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def build_sculpted_head(mat_face, mat_eye, mat_skin):
    """Constroi cabeca estilizada com feicoes esculpidas em 3D + olhos 3D bem visiveis + orelhas."""
    profile = [
        (1.430, 0.046, 0.050, 0.008),
        (1.456, 0.068, 0.084, -0.010),
        (1.488, 0.089, 0.098, -0.006),
        (1.522, 0.104, 0.108, -0.003),
        (1.558, 0.108, 0.112, 0.000),
        (1.592, 0.106, 0.112, 0.004),
        (1.630, 0.096, 0.104, 0.008),
        (1.662, 0.068, 0.078, 0.008),
        (1.682, 0.018, 0.020, 0.006),
    ]
    n_u = 48
    n_v = 36
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    for j in range(n_v):
        t_all = j / (n_v - 1)
        z = profile[0][0] + (profile[-1][0] - profile[0][0]) * t_all
        k = next((idx for idx in range(1, len(profile)) if profile[idx][0] >= z), len(profile) - 1)
        p0, p1 = profile[k - 1], profile[k]
        lt = (z - p0[0]) / max(1e-5, p1[0] - p0[0])
        rx = p0[1] * (1 - lt) + p1[1] * lt
        ry = p0[2] * (1 - lt) + p1[2] * lt
        yc = p0[3] * (1 - lt) + p1[3] * lt

        ring = []
        for i in range(n_u):
            a = TAU * i / n_u
            x = rx * math.cos(a)
            y = yc + ry * math.sin(a)
            front = max(0.0, -math.sin(a))
            if front > 0.05:
                eye_l = math.exp(-((x + 0.036) / 0.023) ** 2 - ((z - 1.555) / 0.018) ** 2)
                eye_r = math.exp(-((x - 0.036) / 0.023) ** 2 - ((z - 1.555) / 0.018) ** 2)
                orbit = 0.018 * (eye_l + eye_r)
                brow = 0.007 * (
                    math.exp(-((x + 0.036) / 0.028) ** 2 - ((z - 1.580) / 0.010) ** 2)
                    + math.exp(-((x - 0.036) / 0.028) ** 2 - ((z - 1.580) / 0.010) ** 2)
                )
                nose_bridge = 0.015 * math.exp(-(x / 0.013) ** 2 - ((z - 1.538) / 0.025) ** 2)
                nose_tip = 0.014 * math.exp(-(x / 0.015) ** 2 - ((z - 1.520) / 0.011) ** 2)
                cheeks = 0.008 * (
                    math.exp(-((x + 0.056) / 0.028) ** 2 - ((z - 1.522) / 0.022) ** 2)
                    + math.exp(-((x - 0.056) / 0.028) ** 2 - ((z - 1.522) / 0.022) ** 2)
                )
                lip_up = 0.009 * math.exp(-(x / 0.024) ** 2 - ((z - 1.494) / 0.0065) ** 2)
                lip_dn = 0.008 * math.exp(-(x / 0.021) ** 2 - ((z - 1.482) / 0.0065) ** 2)
                chin = 0.007 * math.exp(-(x / 0.024) ** 2 - ((z - 1.456) / 0.014) ** 2)
                y -= (brow + nose_bridge + nose_tip + cheeks + lip_up + lip_dn + chin - orbit) * (front ** 0.7)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    for j in range(n_v - 1):
        for i in range(n_u):
            ni = (i + 1) % n_u
            f = bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
            f.smooth = True
            for loop in f.loops:
                co = loop.vert.co
                if co.y > 0.015:
                    # Back of head maps cleanly to plain skin corner (never mirrors facial features!)
                    loop[uv_layer].uv = (0.06, 0.06)
                else:
                    u = 0.5 + co.x / 0.255
                    v = (co.z - 1.430) / 0.252
                    loop[uv_layer].uv = (max(0.02, min(0.98, u)), max(0.02, min(0.98, v)))
    bm.faces.new(list(reversed(rings[0]))).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Iara_Head')
    bm.to_mesh(mesh)
    bm.free()
    head_obj = bpy.data.objects.new('Iara_Head', mesh)
    bpy.context.collection.objects.link(head_obj)
    head_obj.data.materials.append(mat_face)

    # 3D Eyes naturally seated inside orbits + alert warm sculpted upper eyelids/lashes
    eye_objs = []
    mat_lash = make_pbr_material('Iara_Lash_PBR', base_hex='#2A1A14', roughness=0.45)
    for side, sname in [(-1, 'L'), (1, 'R')]:
        bm_e = bmesh.new()
        bmesh.ops.create_uvsphere(bm_e, u_segments=20, v_segments=14, radius=0.0175)
        uv_l = bm_e.loops.layers.uv.verify()
        for f in bm_e.faces:
            f.smooth = True
            for loop in f.loops:
                co = loop.vert.co
                u = 0.5 + co.x / 0.026
                v = 0.5 + co.z / 0.026
                if co.y > 0.002:
                    u, v = 0.05, 0.05
                loop[uv_l].uv = (max(0.01, min(0.99, u)), max(0.01, min(0.99, v)))
        em = bpy.data.meshes.new(f'Iara_Eye_{sname}')
        bm_e.to_mesh(em)
        bm_e.free()
        eo = bpy.data.objects.new(f'Iara_Eye_{sname}', em)
        eo.location = Vector((side * 0.036, -0.090, 1.553))
        bpy.context.collection.objects.link(eo)
        eo.data.materials.append(mat_eye)
        eye_objs.append(eo)

        lid_pts = [
            (side * 0.018, -0.101, 1.559),
            (side * 0.036, -0.106, 1.569),
            (side * 0.054, -0.097, 1.560),
        ]
        lid = create_organic_tube_mesh(f'Iara_Eyelid_{sname}', lid_pts, [0.0040, 0.0062, 0.0040], segments=10)
        lid.data.materials.append(mat_skin)
        eye_objs.append(lid)

        lash_pts = [
            (side * 0.019, -0.103, 1.558),
            (side * 0.036, -0.108, 1.566),
            (side * 0.055, -0.099, 1.559),
        ]
        lash = create_organic_tube_mesh(f'Iara_Lash_{sname}', lash_pts, [0.0020, 0.0028, 0.0024], segments=8)
        lash.data.materials.append(mat_lash)
        eye_objs.append(lash)

    ear_objs = []
    for side, sname in [(-1, 'L'), (1, 'R')]:
        bm_ear = bmesh.new()
        bmesh.ops.create_icosphere(bm_ear, subdivisions=2, radius=1.0)
        for v in bm_ear.verts:
            v.co.x *= 0.013
            v.co.y *= 0.018
            v.co.z *= 0.028
            if v.co.x * side < 0:
                v.co.y -= 0.004
        for f in bm_ear.faces:
            f.smooth = True
        mesh_ear = bpy.data.meshes.new(f'Iara_Ear_{sname}')
        bm_ear.to_mesh(mesh_ear)
        bm_ear.free()
        eo = bpy.data.objects.new(f'Iara_Ear_{sname}', mesh_ear)
        eo.location = Vector((side * 0.107, 0.004, 1.542))
        eo.rotation_euler = Euler((0.0, side * 0.15, side * -0.22))
        bpy.context.collection.objects.link(eo)
        eo.data.materials.append(mat_skin)
        apply_box_uv(eo, 4.0)
        ear_objs.append(eo)

    return [head_obj] + eye_objs + ear_objs


def build_iara_hair(mat_hair, mat_brass):
    """Constroi cabelo ondulado cobrindo 100% da nuca atras e emoldurando rosto aberto na frente."""
    hair_objs = []
    rings = []
    n_u = 40
    n_v = 20
    for j in range(n_v):
        t = j / (n_v - 1)
        row = []
        for i in range(n_u):
            a = TAU * i / n_u
            front = max(0.0, -math.sin(a))
            back = max(0.0, math.sin(a))
            part = 0.14 * math.exp(-((math.cos(a)) / 0.28) ** 2) * front
            # Sweeps low down to the nape on the back (-0.78 rad) while staying cleanly open over forehead!
            lat_min = -0.26 - 0.56 * back + 0.80 * front + part
            lat = lat_min + (math.pi * 0.495 - lat_min) * t
            wave = 0.007 * math.sin(10 * a + 4 * t) * (1 - t * 0.65)
            rx = (0.123 + wave) * math.cos(lat)
            ry = (0.126 + wave) * math.cos(lat)
            z = 1.564 + (0.132 + wave) * math.sin(lat)
            row.append((rx * math.cos(a), 0.012 + ry * math.sin(a), z))
        rings.append(row)
    cap = create_loft_part('Iara_Hair_Cap', rings, u_scale=2.0, v_scale=2.0, close_bottom=False, close_top=True)
    cap.data.materials.append(mat_hair)
    hair_objs.append(cap)

    # Soft swept curtain bangs framing temples naturally (leaving eyes & brows clear)
    for side in (-1, 1):
        for k in range(4):
            ang_start = -math.pi / 2 + side * (0.20 + k * 0.24)
            pts = []
            rads = []
            for s in range(9):
                t = s / 8.0
                ang = ang_start + side * (0.78 * t + 0.10 * math.sin(t * math.pi))
                rad = 0.114 + 0.015 * math.sin(t * math.pi)
                z = 1.648 - 0.145 * t - 0.015 * k
                pts.append((rad * math.cos(ang), 0.014 + rad * math.sin(ang), z))
                rads.append(0.020 * math.sin(math.pi * (0.15 + 0.78 * t)) + 0.005)
            lock = create_organic_tube_mesh(
                f'Iara_Hair_Lock_{side}_{k}', pts, rads, segments=8, noise_amp=0.0015, noise_freq=18.0, seed=k + side
            )
            lock.data.materials.append(mat_hair)
            hair_objs.append(lock)

    # Practical braid draped cleanly over back-left shoulder (clear of chest mesh!)
    braid_pts_a, braid_pts_b = [], []
    braid_r = []
    for s in range(18):
        t = s / 17.0
        cx = -0.04 - 0.095 * math.sin(t * math.pi * 0.75)
        cy = 0.125 * (1 - t) - 0.045 * t + 0.045 * math.sin(t * math.pi)
        cz = 1.49 - 0.26 * t
        twist_ang = t * 5.5 * math.pi
        off = 0.013 * (1 - 0.35 * t)
        braid_pts_a.append((cx + off * math.cos(twist_ang), cy + off * math.sin(twist_ang), cz))
        braid_pts_b.append((cx - off * math.cos(twist_ang), cy - off * math.sin(twist_ang), cz))
        braid_r.append(0.019 * (1 - 0.40 * t) + 0.005)

    for idx, bpts in enumerate((braid_pts_a, braid_pts_b)):
        strand = create_organic_tube_mesh(f'Iara_Braid_{idx}', bpts, braid_r, segments=10, noise_amp=0.0015, noise_freq=22.0, seed=idx * 3.1)
        strand.data.materials.append(mat_hair)
        hair_objs.append(strand)

    clasp_pos = Vector(braid_pts_a[13]) * 0.5 + Vector(braid_pts_b[13]) * 0.5
    clasp = create_organic_tube_mesh(
        'Iara_Braid_Clasp',
        [clasp_pos + Vector((0, 0, 0.014)), clasp_pos, clasp_pos + Vector((0, 0, -0.014))],
        [0.019, 0.021, 0.019],
        segments=14,
    )
    clasp.data.materials.append(mat_brass)
    hair_objs.append(clasp)

    return hair_objs


def build_body_and_outfit(mat_skin, mat_tunic, mat_leather, mat_leather_dark, mat_pants, mat_brass, mat_parchment):
    """Constroi anatomia estilizada, tunica em camadas, cinto, bolsa, mochila, maos com 5 dedos e botas."""
    parts = []

    # Neck
    neck = create_organic_tube_mesh(
        'Iara_Neck',
        [(0, 0.004, 1.345), (0, 0.002, 1.395), (0, 0.0, 1.445)],
        [0.052, 0.044, 0.045],
        segments=16,
    )
    neck.data.materials.append(mat_skin)
    parts.append(neck)

    # Layered Emerald Explorer Tunic (asymmetric pointed hem front/back, soft waist cinch, fabric folds)
    tunic_levels = [
        (0.66, 0.215, 0.145, 0.018),
        (0.76, 0.195, 0.132, 0.014),
        (0.88, 0.162, 0.112, 0.009),
        (0.98, 0.132, 0.095, 0.005),  # waist
        (1.10, 0.148, 0.105, 0.004),
        (1.23, 0.168, 0.114, 0.004),  # chest
        (1.33, 0.164, 0.098, 0.003),  # shoulders
        (1.375, 0.072, 0.064, 0.002), # collar
    ]
    tunic_rings = []
    n_u = 44
    for idx, (z, rx, ry, fold) in enumerate(tunic_levels):
        ring = []
        v_hem = 1.0 - idx / (len(tunic_levels) - 1)
        for i in range(n_u):
            a = TAU * i / n_u
            pleat = 1.0 + fold * (math.sin(6 * a + 0.5 * z) + 0.5 * math.cos(10 * a))
            # Pointed front & back tunic tail drop
            tail_drop = -0.065 * (math.sin(a) ** 2) * (v_hem ** 2.2)
            ring.append((rx * pleat * math.cos(a), ry * pleat * math.sin(a), z + tail_drop))
        tunic_rings.append(ring)
    tunic = create_loft_part('Iara_Tunic', tunic_rings, u_scale=1.0, v_scale=1.0, close_bottom=False, close_top=True)
    tunic.data.materials.append(mat_tunic)
    parts.append(tunic)

    # Waist leather belt + brass buckle
    belt_rings = []
    for z in (0.955, 0.995):
        belt_rings.append([(0.142 * math.cos(TAU * i / 32), 0.103 * math.sin(TAU * i / 32), z) for i in range(32)])
    belt = create_loft_part('Iara_Belt', belt_rings, u_scale=3.0, v_scale=0.35)
    belt.data.materials.append(mat_leather)
    parts.append(belt)

    # Cross-body cartographer strap
    strap_pts = [
        (-0.115, -0.088, 1.345),
        (-0.04, -0.118, 1.21),
        (0.06, -0.115, 1.05),
        (0.165, -0.070, 0.91),
        (0.185, 0.045, 0.89),
        (0.08, 0.130, 1.08),
        (-0.08, 0.125, 1.29),
        (-0.115, 0.055, 1.355),
    ]
    strap = create_organic_tube_mesh('Iara_CrossStrap', strap_pts, [0.019] * len(strap_pts), segments=10)
    strap.data.materials.append(mat_leather)
    parts.append(strap)

    # Side leather map satchel (left/right hip) + flap + brass buckle
    bm_sat = bmesh.new()
    bmesh.ops.create_cube(bm_sat, size=1.0)
    bmesh.ops.subdivide_edges(bm_sat, edges=bm_sat.edges, cuts=2, use_grid_fill=True)
    for v in bm_sat.verts:
        v.co.x *= 0.14
        v.co.y *= 0.085
        v.co.z *= 0.165
        # Soft pillowed satchel shape
        r2 = (v.co.x / 0.07) ** 2 + (v.co.z / 0.085) ** 2
        v.co.y *= (1.15 - 0.2 * min(1.0, r2))
    for f in bm_sat.faces:
        f.smooth = True
    msat = bpy.data.meshes.new('Iara_Satchel')
    bm_sat.to_mesh(msat)
    bm_sat.free()
    satchel = bpy.data.objects.new('Iara_Satchel', msat)
    satchel.location = Vector((0.185, 0.005, 0.84))
    satchel.rotation_euler = Euler((0.0, 0.12, -0.25))
    bpy.context.collection.objects.link(satchel)
    satchel.data.materials.append(mat_leather)
    apply_box_uv(satchel, 3.0)
    parts.append(satchel)

    # Explorer Backpack (back)
    bm_bp = bmesh.new()
    bmesh.ops.create_cube(bm_bp, size=1.0)
    bmesh.ops.subdivide_edges(bm_bp, edges=bm_bp.edges, cuts=2, use_grid_fill=True)
    for v in bm_bp.verts:
        v.co.x *= 0.21
        v.co.y *= 0.115
        v.co.z *= 0.27
        if v.co.z > 0.05:
            v.co.x *= 0.92
    for f in bm_bp.faces:
        f.smooth = True
    mbp = bpy.data.meshes.new('Iara_Backpack')
    bm_bp.to_mesh(mbp)
    bm_bp.free()
    bp = bpy.data.objects.new('Iara_Backpack', mbp)
    bp.location = Vector((0.0, 0.155, 1.15))
    bpy.context.collection.objects.link(bp)
    bp.data.materials.append(mat_leather)
    apply_box_uv(bp, 2.5)
    parts.append(bp)

    # Rolled parchment map on hip
    scroll = create_organic_tube_mesh(
        'Iara_MapScroll',
        [(-0.175, -0.02, 0.91), (-0.195, 0.02, 1.04)],
        [0.024, 0.024],
        segments=12,
    )
    scroll.data.materials.append(mat_parchment)
    parts.append(scroll)

    # Brass compass hanging on front hip
    compass = create_organic_tube_mesh(
        'Iara_Compass',
        [(0.095, -0.125, 0.87), (0.095, -0.145, 0.87)],
        [0.036, 0.036],
        segments=18,
    )
    compass.data.materials.append(mat_brass)
    parts.append(compass)

    # Arms, short sleeves, leather bracers, hands with thumb + 4 fingers!
    for side, sname in [(-1, 'L'), (1, 'R')]:
        # Tunic short sleeve
        sleeve = create_organic_tube_mesh(
            f'Iara_Sleeve_{sname}',
            [(side * 0.155, 0.0, 1.31), (side * 0.225, 0.0, 1.24), (side * 0.255, 0.0, 1.16)],
            [0.068, 0.060, 0.054],
            segments=16,
        )
        sleeve.data.materials.append(mat_tunic)
        parts.append(sleeve)

        # Bare upper/mid arm
        arm = create_organic_tube_mesh(
            f'Iara_Arm_{sname}',
            [
                (side * 0.245, 0.0, 1.18),
                (side * 0.268, 0.008, 1.07),
                (side * 0.278, -0.012, 0.96),
                (side * 0.282, -0.032, 0.865),
            ],
            [0.044, 0.040, 0.036, 0.029],
            segments=14,
        )
        arm.data.materials.append(mat_skin)
        parts.append(arm)

        # Leather forearm bracer
        bracer = create_organic_tube_mesh(
            f'Iara_Bracer_{sname}',
            [(side * 0.272, 0.0, 1.02), (side * 0.280, -0.025, 0.895)],
            [0.042, 0.034],
            segments=14,
        )
        bracer.data.materials.append(mat_leather_dark)
        parts.append(bracer)

        # Sculpted Hand (palm + thumb + 4 fingers)
        palm_center = Vector((side * 0.284, -0.038, 0.835))
        bm_h = bmesh.new()
        bmesh.ops.create_cube(bm_h, size=1.0)
        bmesh.ops.subdivide_edges(bm_h, edges=bm_h.edges, cuts=2, use_grid_fill=True)
        for v in bm_h.verts:
            v.co.x *= 0.028
            v.co.y *= 0.052
            v.co.z *= 0.064
        for f in bm_h.faces:
            f.smooth = True
        mh = bpy.data.meshes.new(f'Iara_Palm_{sname}')
        bm_h.to_mesh(mh)
        bm_h.free()
        palm = bpy.data.objects.new(f'Iara_Palm_{sname}', mh)
        palm.location = palm_center
        bpy.context.collection.objects.link(palm)
        palm.data.materials.append(mat_skin)
        apply_box_uv(palm, 5.0)
        parts.append(palm)

        # 4 articulated fingers + thumb
        for fi in range(4):
            fy = -0.022 + fi * 0.0145
            # Right hand curls gently to grip staff
            curl = -0.018 if side == 1 else -0.008
            f_pts = [
                palm_center + Vector((0, fy, -0.030)),
                palm_center + Vector((side * curl, fy - 0.004, -0.054)),
                palm_center + Vector((side * curl * 1.9, fy - 0.006, -0.072)),
            ]
            finger = create_organic_tube_mesh(f'Iara_Finger_{sname}_{fi}', f_pts, [0.0075, 0.0065, 0.0045], segments=7)
            finger.data.materials.append(mat_skin)
            parts.append(finger)
        thumb_pts = [
            palm_center + Vector((side * -0.010, -0.025, -0.005)),
            palm_center + Vector((side * -0.022, -0.042, -0.025)),
            palm_center + Vector((side * -0.020, -0.052, -0.042)),
        ]
        thumb = create_organic_tube_mesh(f'Iara_Thumb_{sname}', thumb_pts, [0.0085, 0.0072, 0.0055], segments=7)
        thumb.data.materials.append(mat_skin)
        parts.append(thumb)

        # Legs: cropped explorer trousers + calf + detailed hiking boots
        lx = side * 0.095
        thigh = create_organic_tube_mesh(
            f'Iara_Trouser_{sname}',
            [(lx, 0.0, 0.86), (lx, -0.005, 0.64), (lx, 0.004, 0.44)],
            [0.088, 0.074, 0.062],
            segments=16,
        )
        thigh.data.materials.append(mat_pants)
        parts.append(thigh)

        calf = create_organic_tube_mesh(
            f'Iara_Calf_{sname}',
            [(lx, 0.004, 0.45), (lx, 0.008, 0.28)],
            [0.052, 0.045],
            segments=14,
        )
        calf.data.materials.append(mat_skin)
        parts.append(calf)

        # Boot shaft + cuff
        boot_shaft = create_organic_tube_mesh(
            f'Iara_BootShaft_{sname}',
            [(lx, 0.005, 0.295), (lx, 0.004, 0.17), (lx, -0.005, 0.075)],
            [0.056, 0.050, 0.052],
            segments=16,
        )
        boot_shaft.data.materials.append(mat_leather_dark)
        parts.append(boot_shaft)

        # Boot foot & rugged sole
        bm_f = bmesh.new()
        bmesh.ops.create_cube(bm_f, size=1.0)
        bmesh.ops.subdivide_edges(bm_f, edges=bm_f.edges, cuts=2, use_grid_fill=True)
        for v in bm_f.verts:
            v.co.x *= 0.096
            v.co.y *= 0.215
            v.co.z *= 0.082
            if v.co.y < -0.04 and v.co.z > 0.0:
                v.co.z *= 0.68  # Tapered toe box
        for f in bm_f.faces:
            f.smooth = True
        mf = bpy.data.meshes.new(f'Iara_BootFoot_{sname}')
        bm_f.to_mesh(mf)
        bm_f.free()
        boot_foot = bpy.data.objects.new(f'Iara_BootFoot_{sname}', mf)
        boot_foot.location = Vector((lx, -0.048, 0.044))
        bpy.context.collection.objects.link(boot_foot)
        boot_foot.data.materials.append(mat_leather_dark)
        apply_box_uv(boot_foot, 4.0)
        parts.append(boot_foot)

    return parts


def build_explorer_staff(mat_wood, mat_crystal, mat_brass):
    """Constroi o cajado organico de madeira retorcida com cristal de agua turquesa (alinhado a mao direita)."""
    objs = []
    # Staff centered in right hand grip (x=0.285, y=-0.055, z=0.81)
    sx, sy = 0.295, -0.065
    pts = []
    rads = []
    for i in range(18):
        t = i / 17.0
        z = 0.04 + 1.72 * t
        sway_x = 0.024 * math.sin(t * math.pi * 2.3) + (0.03 * (t ** 3))
        sway_y = 0.016 * math.cos(t * math.pi * 1.9)
        pts.append((sx + sway_x, sy + sway_y, z))
        r = 0.017 + 0.008 * (t ** 1.5)
        rads.append(r)
    shaft = create_organic_tube_mesh('Iara_Staff_Shaft', pts, rads, segments=12, noise_amp=0.003, noise_freq=9.0, seed=4.2, twist=2.2)
    shaft.data.materials.append(mat_wood)
    objs.append(shaft)

    # Organic twisted cradle prongs holding the turquoise water crystal at top
    top = Vector(pts[-1])
    for side in (-1, 1):
        prong_pts = [
            top + Vector((0, 0, -0.06)),
            top + Vector((side * 0.058, side * 0.018, 0.04)),
            top + Vector((side * 0.042, side * -0.015, 0.145)),
            top + Vector((side * 0.012, 0.0, 0.185)),
        ]
        prong = create_organic_tube_mesh(f'Iara_Staff_Prong_{side}', prong_pts, [0.019, 0.015, 0.010, 0.005], segments=8, noise_amp=0.002, noise_freq=14.0)
        prong.data.materials.append(mat_wood)
        objs.append(prong)

    # Faceted glowing turquoise water crystal
    bm_c = bmesh.new()
    v_bot = bm_c.verts.new((0, 0, -0.075))
    v_top = bm_c.verts.new((0, 0, 0.095))
    mid_lo = [bm_c.verts.new((0.032 * math.cos(TAU * i / 6), 0.028 * math.sin(TAU * i / 6), -0.015)) for i in range(6)]
    mid_hi = [bm_c.verts.new((0.038 * math.cos(TAU * (i + 0.5) / 6), 0.032 * math.sin(TAU * (i + 0.5) / 6), 0.035)) for i in range(6)]
    for i in range(6):
        ni = (i + 1) % 6
        bm_c.faces.new((v_bot, mid_lo[ni], mid_lo[i]))
        bm_c.faces.new((mid_lo[i], mid_lo[ni], mid_hi[i]))
        bm_c.faces.new((mid_lo[ni], mid_hi[ni], mid_hi[i]))
        bm_c.faces.new((mid_hi[i], mid_hi[ni], v_top))
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    mc = bpy.data.meshes.new('Iara_Staff_Crystal')
    bm_c.to_mesh(mc)
    bm_c.free()
    crys = bpy.data.objects.new('Iara_Staff_Crystal', mc)
    crys.location = top + Vector((0, 0, 0.075))
    bpy.context.collection.objects.link(crys)
    crys.data.materials.append(mat_crystal)
    objs.append(crys)

    # Brass binding ring below crystal
    ring = create_organic_tube_mesh('Iara_Staff_Band', [top + Vector((0, 0, -0.07)), top + Vector((0, 0, -0.035))], [0.027, 0.027], segments=14)
    ring.data.materials.append(mat_brass)
    objs.append(ring)

    return objs


def create_iara_rig(parts_by_bone):
    """Cria esqueleto completo com 28 ossos e aplica pesos suaves."""
    # Bone specs: name -> (head, tail, parent)
    bones = {
        'Root':       ((0, 0, 0.0),      (0, 0, 0.25),      None),
        'Pelvis':     ((0, 0, 0.86),     (0, 0, 1.00),      'Root'),
        'Spine':      ((0, 0, 1.00),     (0, 0, 1.16),      'Pelvis'),
        'Chest':      ((0, 0, 1.16),     (0, 0, 1.35),      'Spine'),
        'Neck':       ((0, 0, 1.35),     (0, 0, 1.44),      'Chest'),
        'Head':       ((0, 0, 1.44),     (0, 0, 1.67),      'Neck'),
        'HairRoot':   ((-0.07, 0.06, 1.48), (-0.09, -0.02, 1.34), 'Head'),
        'HairTip':    ((-0.09, -0.02, 1.34), (-0.07, -0.08, 1.18), 'HairRoot'),
        'ShoulderL':  ((-0.05, 0, 1.31), (-0.17, 0, 1.30),  'Chest'),
        'UpperArmL':  ((-0.17, 0, 1.30), (-0.26, 0, 1.08),  'ShoulderL'),
        'ForearmL':   ((-0.26, 0, 1.08), (-0.28, -0.03, 0.88), 'UpperArmL'),
        'HandL':      ((-0.28, -0.03, 0.88), (-0.285, -0.04, 0.77), 'ForearmL'),
        'ShoulderR':  ((0.05, 0, 1.31),  (0.17, 0, 1.30),   'Chest'),
        'UpperArmR':  ((0.17, 0, 1.30),  (0.26, 0, 1.08),   'ShoulderR'),
        'ForearmR':   ((0.26, 0, 1.08),  (0.28, -0.03, 0.88), 'UpperArmR'),
        'HandR':      ((0.28, -0.03, 0.88), (0.285, -0.04, 0.77), 'ForearmR'),
        'Staff':      ((0.295, -0.065, 0.84), (0.295, -0.065, 1.65), 'HandR'),
        'ThighL':     ((-0.095, 0, 0.86), (-0.095, 0, 0.46), 'Pelvis'),
        'ShinL':      ((-0.095, 0, 0.46), (-0.095, 0, 0.09), 'ThighL'),
        'FootL':      ((-0.095, 0, 0.09), (-0.095, -0.10, 0.04), 'ShinL'),
        'ToeL':       ((-0.095, -0.10, 0.04), (-0.095, -0.16, 0.03), 'FootL'),
        'ThighR':     ((0.095, 0, 0.86),  (0.095, 0, 0.46),  'Pelvis'),
        'ShinR':      ((0.095, 0, 0.46),  (0.095, 0, 0.09),  'ThighR'),
        'FootR':      ((0.095, 0, 0.09),  (0.095, -0.10, 0.04), 'ShinR'),
        'ToeR':       ((0.095, -0.10, 0.04), (0.095, -0.16, 0.03), 'FootR'),
        'CapeL':      ((-0.12, 0.09, 0.90), (-0.15, 0.12, 0.66), 'Pelvis'),
        'CapeR':      ((0.12, 0.09, 0.90),  (0.15, 0.12, 0.66),  'Pelvis'),
        'Satchel':    ((0.185, 0.01, 0.90), (0.19, 0.01, 0.76),  'Pelvis'),
    }

    arm = bpy.data.armatures.new('Iara_Skeleton')
    rig = bpy.data.objects.new('Iara_Rig', arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bname, (head, tail, parent) in bones.items():
        eb = arm.edit_bones.new(bname)
        eb.head = Vector(head)
        eb.tail = Vector(tail)
        if parent:
            eb.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')

    # Assign vertex weights cleanly per anatomical part with smooth joint falloffs
    for obj, primary_bone in parts_by_bone:
        obj.parent = rig
        mod = obj.modifiers.new('Armature', 'ARMATURE')
        mod.object = rig
        # Apply object transform into mesh before weighting so all vertices are in world/rig space
        mat_w = obj.matrix_world.copy()
        if mat_w != mat_w.Identity(4):
            obj.data.transform(mat_w)
            obj.matrix_world = mat_w.Identity(4)

        if primary_bone == 'TUNIC_SOFT':
            for bn in ('Pelvis', 'Spine', 'Chest', 'ThighL', 'ThighR'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                x = v.co.x
                if z >= 1.16:
                    obj.vertex_groups['Chest'].add([v.index], 1.0, 'REPLACE')
                elif z >= 0.96:
                    t = (z - 0.96) / 0.20
                    obj.vertex_groups['Chest'].add([v.index], t * 0.6, 'REPLACE')
                    obj.vertex_groups['Spine'].add([v.index], 1.0 - t * 0.6, 'REPLACE')
                elif z >= 0.84:
                    t = (z - 0.84) / 0.12
                    obj.vertex_groups['Spine'].add([v.index], t * 0.5, 'REPLACE')
                    obj.vertex_groups['Pelvis'].add([v.index], 1.0 - t * 0.5, 'REPLACE')
                else:
                    # Skirt follows thighs gently without clipping
                    leg = 'ThighL' if x < 0 else 'ThighR'
                    leg_w = min(0.55, (0.84 - z) * 2.2) * min(1.0, abs(x) / 0.11)
                    obj.vertex_groups[leg].add([v.index], leg_w, 'REPLACE')
                    obj.vertex_groups['Pelvis'].add([v.index], 1.0 - leg_w, 'REPLACE')
        elif primary_bone.startswith('ARM_'):
            side = primary_bone[-1]
            ua, fa, ha = f'UpperArm{side}', f'Forearm{side}', f'Hand{side}'
            for bn in (ua, fa, ha):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z > 1.12:
                    obj.vertex_groups[ua].add([v.index], 1.0, 'REPLACE')
                elif z > 1.02:
                    t = (z - 1.02) / 0.10
                    obj.vertex_groups[ua].add([v.index], t, 'REPLACE')
                    obj.vertex_groups[fa].add([v.index], 1.0 - t, 'REPLACE')
                elif z > 0.89:
                    obj.vertex_groups[fa].add([v.index], 1.0, 'REPLACE')
                else:
                    obj.vertex_groups[ha].add([v.index], 1.0, 'REPLACE')
        elif primary_bone == 'BRAID_SOFT':
            obj.vertex_groups.new(name='HairRoot')
            obj.vertex_groups.new(name='HairTip')
            for v in obj.data.vertices:
                t = max(0.0, min(1.0, (1.46 - v.co.z) / 0.24))
                obj.vertex_groups['HairRoot'].add([v.index], 1.0 - t, 'REPLACE')
                obj.vertex_groups['HairTip'].add([v.index], t, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=primary_bone)
            vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')

    return rig


def animate_iara(rig):
    """Cria todas as 14 animacoes obrigatorias da Secao 10 com curvas organicas suaves."""
    rig.animation_data_create()
    p_bones = rig.pose.bones

    def reset_pose():
        for pb in p_bones:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.location = (0.0, 0.0, 0.0)

    def set_rot(name, x=0.0, y=0.0, z=0.0):
        if name in p_bones:
            p_bones[name].rotation_euler = (x, y, z)

    def set_loc(name, x=0.0, y=0.0, z=0.0):
        if name in p_bones:
            p_bones[name].location = (x, y, z)

    def record_clip(name, total_frames, pose_fn, samples=13):
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        for s in range(samples):
            t = s / (samples - 1)
            frame = 1 + round((total_frames - 1) * t)
            reset_pose()
            pose_fn(t)
            for pb in p_bones:
                pb.keyframe_insert(data_path='rotation_euler', frame=frame)
                if pb.name in ('Root', 'Pelvis'):
                    pb.keyframe_insert(data_path='location', frame=frame)
        # Smooth Bezier interpolation
        for fcu in action.fcurves:
            for kp in fcu.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)
        track.mute = True

    def pose_idle(t):
        ph = t * TAU
        breath = math.sin(ph)
        set_loc('Pelvis', 0, 0, 0.010 * breath)
        set_rot('Spine', 0.025 * breath, 0, 0.02 * math.sin(ph * 0.5))
        set_rot('Chest', 0.03 * breath, 0, 0)
        set_rot('Head', -0.02 * breath, 0.06 * math.sin(ph * 0.5), 0)
        set_rot('UpperArmL', 0.05 + 0.04 * breath, 0, -0.08)
        set_rot('ForearmL', -0.18 - 0.04 * breath, 0, 0)
        set_rot('UpperArmR', -0.18 + 0.03 * breath, 0, 0.08)
        set_rot('ForearmR', -0.32, 0, 0)
        set_rot('HairRoot', 0.04 * math.sin(ph - 0.6), 0, 0.03 * math.cos(ph))
        set_rot('HairTip', 0.06 * math.sin(ph - 1.1), 0, 0)

    def pose_idle_alt(t):
        ph = t * TAU
        s = math.sin(ph)
        set_loc('Pelvis', 0, 0, 0.012 * math.sin(ph * 2))
        set_rot('Spine', 0.03, 0.14 * s, 0)
        set_rot('Head', -0.06 * math.sin(ph), 0.28 * s, 0.05 * s)
        set_rot('UpperArmL', -0.35 * max(0, s), 0, -0.12)
        set_rot('ForearmL', -0.55 * max(0, s), 0, 0)
        set_rot('UpperArmR', -0.22 - 0.14 * s, 0, 0.10)
        set_rot('ForearmR', -0.38, 0, 0)
        set_rot('HairTip', 0.10 * s, 0, 0.08 * math.cos(ph))

    def pose_locomotion(t, stride, lean, bounce):
        ph = t * TAU
        s = math.sin(ph)
        c = math.cos(ph)
        set_loc('Pelvis', 0.018 * s, 0, bounce * abs(math.cos(ph)) - bounce * 0.5)
        set_rot('Pelvis', lean * 0.25, -0.10 * s, 0.04 * s)
        set_rot('Spine', lean * 0.45, 0.14 * s, 0)
        set_rot('Chest', lean * 0.30, 0.16 * s, 0)
        set_rot('Head', -lean * 0.45, -0.08 * s, 0)
        # Legs with proper knee bend on swing & push-off
        set_rot('ThighL', stride * s, 0, 0)
        set_rot('ShinL', max(0.0, -c) * stride * 1.15 + max(0.0, -s) * stride * 0.35, 0, 0)
        set_rot('FootL', -0.22 * s, 0, 0)
        set_rot('ThighR', -stride * s, 0, 0)
        set_rot('ShinR', max(0.0, c) * stride * 1.15 + max(0.0, s) * stride * 0.35, 0, 0)
        set_rot('FootR', 0.22 * s, 0, 0)
        # Counter-swinging arms (right holds staff naturally)
        set_rot('UpperArmL', -stride * 0.72 * s, 0, -0.08)
        set_rot('ForearmL', -0.25 - 0.35 * max(0.0, s), 0, 0)
        set_rot('UpperArmR', -0.20 + stride * 0.42 * s, 0, 0.10)
        set_rot('ForearmR', -0.40 - 0.20 * max(0.0, -s), 0, 0)
        set_rot('HairRoot', 0.14 + 0.12 * abs(s), 0, 0.08 * s)
        set_rot('HairTip', 0.22 + 0.16 * math.sin(ph * 2 - 0.5), 0, 0.12 * s)

    def pose_turn(t):
        s = math.sin(t * math.pi)
        set_rot('Pelvis', 0.04 * s, 0.22 * s, 0)
        set_rot('Spine', 0.04 * s, 0.32 * s, 0)
        set_rot('Head', 0, 0.42 * s, 0)
        set_rot('ThighL', 0.18 * s, 0, 0)
        set_rot('ShinL', 0.28 * s, 0, 0)
        set_rot('UpperArmR', -0.25, 0, 0.12)
        set_rot('ForearmR', -0.35, 0, 0)

    def pose_jump(t):
        # Anticipation -> launch -> airborne tuck
        arch = math.sin(t * math.pi)
        set_loc('Pelvis', 0, 0, -0.08 * (1 - t) + 0.12 * arch)
        set_rot('Spine', 0.16 * (1 - arch) - 0.10 * arch, 0, 0)
        set_rot('ThighL', -0.68 * arch, 0, 0)
        set_rot('ShinL', 0.95 * arch, 0, 0)
        set_rot('ThighR', -0.35 * arch, 0, 0)
        set_rot('ShinR', 0.55 * arch, 0, 0)
        set_rot('UpperArmL', -0.65 * arch, 0, -0.30 * arch)
        set_rot('UpperArmR', -0.55 * arch, 0, 0.25 * arch)
        set_rot('HairRoot', 0.35 * arch, 0, 0)
        set_rot('HairTip', 0.45 * arch, 0, 0)

    def pose_land(t):
        crouch = math.sin(t * math.pi)
        set_loc('Pelvis', 0, 0, -0.18 * crouch)
        set_rot('Spine', 0.28 * crouch, 0, 0)
        set_rot('Head', -0.15 * crouch, 0, 0)
        set_rot('ThighL', -0.58 * crouch, 0, 0)
        set_rot('ShinL', 1.05 * crouch, 0, 0)
        set_rot('ThighR', -0.48 * crouch, 0, 0)
        set_rot('ShinR', 0.95 * crouch, 0, 0)
        set_rot('UpperArmL', 0.35 * crouch, 0, -0.25 * crouch)
        set_rot('UpperArmR', -0.25 * crouch, 0, 0.22 * crouch)

    def pose_dodge(t):
        dash = math.sin(t * math.pi)
        set_loc('Pelvis', 0, -0.10 * dash, -0.22 * dash)
        set_rot('Pelvis', 0.35 * dash, -0.45 * dash, 0.18 * dash)
        set_rot('Spine', 0.42 * dash, 0.35 * dash, 0)
        set_rot('Head', -0.25 * dash, 0, 0)
        set_rot('ThighL', -0.75 * dash, 0, 0)
        set_rot('ShinL', 1.15 * dash, 0, 0)
        set_rot('ThighR', 0.45 * dash, 0, 0)
        set_rot('ShinR', 0.55 * dash, 0, 0)
        set_rot('UpperArmL', 0.55 * dash, 0, -0.45 * dash)
        set_rot('UpperArmR', 0.35 * dash, 0, 0.45 * dash)
        set_rot('HairRoot', 0.45 * dash, 0, 0.30 * dash)

    def pose_interact(t):
        reach = math.sin(t * math.pi)
        set_loc('Pelvis', 0, 0, -0.06 * reach)
        set_rot('Spine', 0.26 * reach, -0.12 * reach, 0)
        set_rot('Head', 0.18 * reach, 0, 0)
        set_rot('UpperArmL', -0.88 * reach, 0.22 * reach, -0.12)
        set_rot('ForearmL', -0.35 * reach, 0, 0)
        set_rot('UpperArmR', -0.45 * reach, 0, 0.15)
        set_rot('ForearmR', -0.40 * reach, 0, 0)

    def pose_attack_basic(t):
        # Windup (0..0.32) -> fast staff arc swing (0.32..0.68) -> follow-through (0.68..1)
        if t < 0.32:
            k = t / 0.32
            twist = -0.58 * k
            arm_x = -0.55 * k
            arm_z = 0.55 * k
        elif t < 0.68:
            k = (t - 0.32) / 0.36
            twist = -0.58 + 1.38 * k
            arm_x = -0.55 - 0.85 * math.sin(k * math.pi)
            arm_z = 0.55 - 1.25 * k
        else:
            k = (t - 0.68) / 0.32
            twist = 0.80 * (1 - k)
            arm_x = -0.18 * (1 - k)
            arm_z = -0.70 * (1 - k)
        set_loc('Pelvis', 0, -0.08 * math.sin(t * math.pi), -0.05 * math.sin(t * math.pi))
        set_rot('Spine', 0.14 * math.sin(t * math.pi), twist * 0.55, 0)
        set_rot('Chest', 0.10 * math.sin(t * math.pi), twist * 0.65, 0)
        set_rot('UpperArmR', arm_x, 0, arm_z)
        set_rot('ForearmR', -0.45, 0, 0)
        set_rot('Staff', 0.65 * math.sin(t * math.pi), 0, 0)
        set_rot('UpperArmL', 0.25 * math.sin(t * math.pi), 0, -0.35 * math.sin(t * math.pi))
        set_rot('ThighL', -0.28 * math.sin(t * math.pi), 0, 0)
        set_rot('ShinL', 0.35 * math.sin(t * math.pi), 0, 0)

    def pose_attack_magic(t):
        # Raise staff high -> slam down channeling Water Pulse!
        if t < 0.45:
            k = t / 0.45
            lift = k
            slam = 0.0
        elif t < 0.68:
            k = (t - 0.45) / 0.23
            lift = 1.0 - k
            slam = k
        else:
            k = (t - 0.68) / 0.32
            lift = 0.0
            slam = 1.0 - k
        set_loc('Pelvis', 0, 0, 0.04 * lift - 0.12 * slam)
        set_rot('Spine', -0.18 * lift + 0.28 * slam, 0, 0)
        set_rot('Head', -0.22 * lift + 0.12 * slam, 0, 0)
        set_rot('UpperArmR', -1.85 * lift - 0.55 * slam, 0, 0.28 * lift)
        set_rot('ForearmR', -0.45 * lift - 0.25 * slam, 0, 0)
        set_rot('UpperArmL', -1.25 * lift - 0.35 * slam, 0, -0.35 * lift)
        set_rot('ThighL', -0.35 * slam, 0, 0)
        set_rot('ShinL', 0.55 * slam, 0, 0)
        set_rot('HairRoot', 0.35 * slam, 0, 0)

    def pose_hit(t):
        k = math.sin(t * math.pi)
        set_loc('Pelvis', 0, 0.10 * k, -0.05 * k)
        set_rot('Spine', -0.32 * k, -0.18 * k, 0.10 * k)
        set_rot('Head', -0.35 * k, 0.15 * k, 0)
        set_rot('UpperArmL', -0.65 * k, 0.45 * k, -0.25 * k)
        set_rot('ForearmL', -0.95 * k, 0, 0)
        set_rot('UpperArmR', 0.25 * k, 0, 0.35 * k)

    def pose_recover(t):
        k = 1.0 - t
        set_loc('Pelvis', 0, 0, -0.10 * k)
        set_rot('Spine', 0.22 * k, 0, 0)
        set_rot('ThighL', -0.25 * k, 0, 0)
        set_rot('ShinL', 0.42 * k, 0, 0)
        set_rot('UpperArmR', -0.25, 0, 0.10)

    def pose_celebrate(t):
        k = math.sin(t * math.pi)
        hop = math.sin(t * TAU) * 0.04
        set_loc('Pelvis', 0, 0, max(0, hop))
        set_rot('Spine', -0.12 * k, 0.12 * math.sin(t * TAU), 0)
        set_rot('Head', -0.20 * k, 0.15 * math.sin(t * TAU), 0)
        set_rot('UpperArmR', -2.05 * k, 0, 0.22 * k)
        set_rot('ForearmR', -0.18 * k, 0, 0)
        set_rot('UpperArmL', -1.25 * k, 0, -0.45 * k)
        set_rot('HairTip', 0.28 * k, 0, 0.15 * math.sin(t * TAU))

    record_clip('Idle', 48, pose_idle, 13)
    record_clip('IdleAlt', 60, pose_idle_alt, 15)
    record_clip('Walk', 28, lambda t: pose_locomotion(t, 0.56, 0.10, 0.032), 13)
    record_clip('Run', 18, lambda t: pose_locomotion(t, 0.92, 0.28, 0.062), 13)
    record_clip('Turn', 18, pose_turn, 9)
    record_clip('Jump', 20, pose_jump, 11)
    record_clip('Land', 14, pose_land, 9)
    record_clip('Dodge', 18, pose_dodge, 11)
    record_clip('Interact', 28, pose_interact, 11)
    record_clip('AttackBasic', 20, pose_attack_basic, 13)
    record_clip('AttackMagic', 28, pose_attack_magic, 13)
    record_clip('Hit', 16, pose_hit, 9)
    record_clip('Recover', 18, pose_recover, 9)
    record_clip('Celebrate', 42, pose_celebrate, 13)
    rig.animation_data.action = None


def build_iara():
    reset_scene()
    tunic_tex, face_tex, eye_tex = paint_iara_textures()

    mat_face = make_image_pbr_material('Iara_Face_PBR', face_tex, roughness=0.56)
    mat_eye = make_image_pbr_material('Iara_Eye_PBR', eye_tex, roughness=0.08)
    mat_skin = make_pbr_material('Iara_Skin_PBR', base_hex='#BA805E', roughness=0.58)
    mat_hair = make_pbr_material('Iara_Hair_PBR', base_hex='#34241E', roughness=0.46)
    mat_tunic = make_image_pbr_material('Iara_Tunic_PBR', tunic_tex, roughness=0.86, normal_cc0_id='cotton_jersey', normal_strength=0.45, uv_scale=(4.0, 4.0), double_sided=True)
    mat_leather = make_pbr_material('Iara_Leather_PBR', tex_id='brown_leather', base_hex='#8A5636', tint_strength=0.45, roughness=0.60, normal_strength=0.75, uv_scale=(2.0, 2.0))
    mat_leather_dark = make_pbr_material('Iara_LeatherDark_PBR', tex_id='brown_leather', base_hex='#4E3224', tint_strength=0.65, roughness=0.62, normal_strength=0.7, uv_scale=(2.5, 2.5))
    mat_pants = make_pbr_material('Iara_Pants_PBR', tex_id='cotton_jersey', base_hex='#5A4C3C', tint_strength=0.82, roughness=0.88, normal_strength=0.4, uv_scale=(3.0, 3.0))
    mat_brass = make_pbr_material('Iara_Brass_PBR', base_hex='#D6A954', roughness=0.30, metallic=0.84)
    mat_parchment = make_pbr_material('Iara_Parchment_PBR', base_hex='#DEC89C', roughness=0.85)
    mat_wood = make_pbr_material('Iara_StaffWood_PBR', tex_id='bark_brown_01', base_hex='#6E4A32', tint_strength=0.50, roughness=0.76, normal_strength=0.8, uv_scale=(2.0, 4.0))
    mat_crystal = make_pbr_material('Iara_WaterCrystal_PBR', base_hex='#44EFE0', roughness=0.14, metallic=0.08, emission_hex='#2CD6C8', emission_strength=1.35)

    head_parts = build_sculpted_head(mat_face, mat_eye, mat_skin)
    hair_parts = build_iara_hair(mat_hair, mat_brass)
    outfit_parts = build_body_and_outfit(mat_skin, mat_tunic, mat_leather, mat_leather_dark, mat_pants, mat_brass, mat_parchment)
    staff_parts = build_explorer_staff(mat_wood, mat_crystal, mat_brass)

    parts_by_bone = []
    for o in head_parts:
        parts_by_bone.append((o, 'Head'))
    for o in hair_parts:
        if 'Braid' in o.name:
            parts_by_bone.append((o, 'BRAID_SOFT'))
        else:
            parts_by_bone.append((o, 'Head'))
    for o in outfit_parts:
        n = o.name
        if n == 'Iara_Neck':
            parts_by_bone.append((o, 'Neck'))
        elif n == 'Iara_Tunic':
            parts_by_bone.append((o, 'TUNIC_SOFT'))
        elif n in ('Iara_Belt', 'Iara_MapScroll', 'Iara_Compass'):
            parts_by_bone.append((o, 'Pelvis'))
        elif n == 'Iara_Satchel':
            parts_by_bone.append((o, 'Satchel'))
        elif n in ('Iara_CrossStrap', 'Iara_Backpack'):
            parts_by_bone.append((o, 'Chest'))
        elif 'Sleeve_L' in n or 'Arm_L' in n or 'Bracer_L' in n:
            parts_by_bone.append((o, 'ARM_L'))
        elif 'Sleeve_R' in n or 'Arm_R' in n or 'Bracer_R' in n:
            parts_by_bone.append((o, 'ARM_R'))
        elif 'Palm_L' in n or 'Finger_L' in n or 'Thumb_L' in n:
            parts_by_bone.append((o, 'HandL'))
        elif 'Palm_R' in n or 'Finger_R' in n or 'Thumb_R' in n:
            parts_by_bone.append((o, 'HandR'))
        elif 'Trouser_L' in n:
            parts_by_bone.append((o, 'ThighL'))
        elif 'Trouser_R' in n:
            parts_by_bone.append((o, 'ThighR'))
        elif 'Calf_L' in n or 'BootShaft_L' in n:
            parts_by_bone.append((o, 'ShinL'))
        elif 'Calf_R' in n or 'BootShaft_R' in n:
            parts_by_bone.append((o, 'ShinR'))
        elif 'BootFoot_L' in n:
            parts_by_bone.append((o, 'FootL'))
        elif 'BootFoot_R' in n:
            parts_by_bone.append((o, 'FootR'))
        else:
            parts_by_bone.append((o, 'Spine'))
    for o in staff_parts:
        parts_by_bone.append((o, 'Staff'))

    rig = create_iara_rig(parts_by_bone)
    animate_iara(rig)
    save_and_export('explorer', save_blend=True, export_animations=True)
    print(f'[IARA V2] Bones: {len(rig.data.bones)} | Clips: {len(rig.animation_data.nla_tracks)}')


if __name__ == '__main__':
    build_iara()
