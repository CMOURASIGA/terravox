"""Reconstrucao completa do Guardiao das Raizes V2 (OS-TVX-002 - NC-001 / Secao 11).
ZERO aparencia de robo, boneco modular ou conjunto de esferas/cilindros.
- Criatura ancestral monumental (3.85m) formada por raizes organicas entrelacadas (PBR bark_brown_01 CC0),
  lajes assimetricas de granito musgoso (PBR dark_rock & aerial_grass_rock CC0), bromelias vivas rubras,
  samambaias e galhada ancestral
- Mascara facial esculpida em madeira viva com runas turquesa luminosas
- Nucleo energetico profundo protegido por trançado de raizes no torax
- Bracos assimetricos massivos com garras-raizes articuladas e pernas-raizes firmes
- Rigging completo com 24 ossos + weight painting
- Todas as 14 animacoes obrigatorias (Rest, Awaken, Alert, Move, Windup, AttackMelee, AttackMagic,
  AttackAoE, Defend, Hit, Recover, PhaseChange, Purify, Defeat)

Uso: blender -b -P art/v2/build_guardian_v2.py
"""
import bpy
import bmesh
import math
import random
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
    create_sculpted_rock,
    create_bromeliad_cluster,
    save_and_export,
)

TAU = 2.0 * math.pi


def paint_guardian_mask_textures():
    """Pinta textura de madeira ancestral talhada + mapa de emissao de runas turquesa para a mascara."""
    albedo_path = OUT_TEX_DIR / 'guardian_mask_albedo.png'
    emit_path = OUT_TEX_DIR / 'guardian_mask_emit.png'
    w, h = 1024, 1024
    img = Image.new('RGB', (w, h), (96, 72, 50))
    draw = ImageDraw.Draw(img)
    rng = random.Random(77)
    # Wood grain vertical streaks
    for x in range(0, w, 3):
        v = rng.randint(-18, 18)
        draw.line([(x, 0), (x, h)], fill=(max(30, 94 + v), max(24, 70 + v), max(18, 48 + v)), width=3)
    # Dark carved facial shadows
    draw.ellipse([330, 380, 465, 455], fill=(38, 28, 22))
    draw.ellipse([559, 380, 694, 455], fill=(38, 28, 22))
    draw.rectangle([485, 450, 539, 640], fill=(78, 56, 38))
    draw.rectangle([420, 680, 604, 718], fill=(34, 24, 18))
    img = img.filter(ImageFilter.GaussianBlur(radius=1.5))

    # Glowing ancient turquoise runic fissures & eyes
    em = Image.new('RGB', (w, h), (0, 0, 0))
    ed = ImageDraw.Draw(em)
    # Eyes
    ed.polygon([(352, 412), (446, 396), (452, 434), (370, 440)], fill=(90, 255, 240))
    ed.polygon([(672, 412), (578, 396), (572, 434), (654, 440)], fill=(90, 255, 240))
    # Forehead diamond & tribal Atlantic root lines
    ed.polygon([(512, 210), (548, 275), (512, 345), (476, 275)], outline=(72, 238, 225), width=10)
    ed.line([(455, 315), (415, 355), (370, 350)], fill=(65, 230, 215), width=8)
    ed.line([(569, 315), (609, 355), (654, 350)], fill=(65, 230, 215), width=8)
    # Cheek runes
    for side in (-1, 1):
        cx = 512 + side * 145
        ed.line([(cx, 480), (cx - side * 35, 550), (cx - side * 10, 610)], fill=(65, 225, 210), width=9)
        ed.line([(cx - side * 55, 515), (cx - side * 80, 565)], fill=(65, 225, 210), width=7)
    # Chin vertical runes
    ed.line([(486, 742), (486, 815)], fill=(65, 225, 210), width=8)
    ed.line([(512, 748), (512, 835)], fill=(75, 240, 225), width=10)
    ed.line([(538, 742), (538, 815)], fill=(65, 225, 210), width=8)
    em = em.filter(ImageFilter.GaussianBlur(radius=2.0))

    # Overlay runes softly into albedo too
    img_px = img.load()
    em_px = em.load()
    for y in range(h):
        for x in range(w):
            er, eg, eb = em_px[x, y]
            if eg > 18:
                r, g, b = img_px[x, y]
                img_px[x, y] = (min(255, int(r * 0.4 + er * 0.7)), min(255, int(g * 0.4 + eg * 0.7)), min(255, int(b * 0.4 + eb * 0.7)))

    img.save(albedo_path)
    em.save(emit_path)
    return albedo_path, emit_path


def build_guardian():
    reset_scene()
    mask_albedo, mask_emit = paint_guardian_mask_textures()

    mat_bark = make_pbr_material('Guardian_Bark_PBR', tex_id='bark_brown_01', base_hex='#6C503B', tint_strength=0.35, roughness=0.86, normal_strength=0.95, uv_scale=(2.0, 4.0))
    mat_bark_red = make_pbr_material('Guardian_RedBark_PBR', tex_id='bark_willow', base_hex='#8A4C34', tint_strength=0.45, roughness=0.84, normal_strength=0.9, uv_scale=(2.0, 3.0))
    mat_rock = make_pbr_material('Guardian_Granite_PBR', tex_id='dark_rock', base_hex='#556258', tint_strength=0.35, roughness=0.84, normal_strength=0.9, uv_scale=(1.6, 1.6))
    mat_moss_rock = make_pbr_material('Guardian_MossRock_PBR', tex_id='aerial_grass_rock', base_hex='#5A784C', tint_strength=0.40, roughness=0.88, normal_strength=0.85, uv_scale=(1.8, 1.8))
    mat_mask = make_image_pbr_material('Guardian_Mask_PBR', mask_albedo, roughness=0.78, normal_cc0_id='bark_brown_01', normal_strength=0.6, uv_scale=(2.0, 2.0), emission_image_path=mask_emit, emission_strength=1.45)
    mat_core = make_pbr_material('Guardian_Heart_PBR', base_hex='#44F0DE', roughness=0.18, metallic=0.1, emission_hex='#38E8D8', emission_strength=2.2)
    mat_leaf = make_pbr_material('Guardian_Leaf_PBR', base_hex='#2E663B', roughness=0.62, double_sided=True)
    mat_brom_red = make_pbr_material('Guardian_Bromeliad_PBR', base_hex='#C84536', roughness=0.52, double_sided=True)

    parts_by_bone = []
    rng = random.Random(1024)

    # 1. Intertwined Organic Root Torso (18 braided twisted roots wrapping around the inner heart!)
    for i in range(18):
        ang0 = TAU * i / 18.0
        twist_dir = 1.0 if i % 2 == 0 else -1.0
        pts = []
        rads = []
        for s in range(11):
            t = s / 10.0
            z = 1.15 + 1.80 * t
            # Broad V-shape chest narrowing at waist
            rx = 0.44 + 0.56 * (t ** 1.15)
            ry = 0.36 + 0.24 * math.sin(t * math.pi)
            ang = ang0 + twist_dir * 1.15 * t + 0.18 * math.sin(t * math.pi * 2)
            # Leave dramatic woven opening in front chest for glowing heart!
            x = rx * math.cos(ang)
            y = ry * math.sin(ang)
            if y < -0.15 and 1.85 < z < 2.48 and abs(x) < 0.28:
                x += (0.24 if x >= 0 else -0.24) * math.sin((z - 1.85) / 0.63 * math.pi)
            pts.append((x, y, z))
            rads.append(0.115 * (1.0 - 0.22 * math.sin(t * math.pi)) + rng.uniform(-0.015, 0.018))
        root = create_organic_tube_mesh(
            f'Guardian_TorsoRoot_{i}', pts, rads, segments=9, noise_amp=0.025, noise_freq=4.5, seed=i * 1.3, twist=1.4
        )
        root.data.materials.append(mat_bark)
        parts_by_bone.append((root, 'TORSO_SOFT'))

    # Inner dark wooden spine core so torso reads solid from all angles
    inner_core = create_organic_tube_mesh(
        'Guardian_InnerTrunk',
        [(0, 0.08, 1.25), (0, 0.06, 1.85), (0, 0.04, 2.55), (0, 0.02, 2.95)],
        [0.42, 0.46, 0.54, 0.36],
        segments=14,
        noise_amp=0.04,
        noise_freq=3.0,
    )
    inner_core.data.materials.append(mat_bark)
    parts_by_bone.append((inner_core, 'TORSO_SOFT'))

    # Glowing Ancient Heart nested deep inside woven chest roots
    heart = create_sculpted_rock('Guardian_HeartCore', radius=(0.24, 0.20, 0.27), subdivisions=3, noise_amp=0.16, noise_freq=2.8, seed=9.1, flatten_bottom=False)
    heart.location = Vector((0, -0.34, 2.22))
    heart.data.materials.append(mat_core)
    parts_by_bone.append((heart, 'Core'))

    # 2. Massive Asymmetric Mossy Granite Shoulder Boulders wrapped in living roots + Bromeliads
    sh_l = create_sculpted_rock('Guardian_ShoulderRock_L', radius=(0.54, 0.46, 0.38), subdivisions=3, noise_amp=0.28, noise_freq=2.1, seed=3.1, flatten_bottom=False)
    sh_l.location = Vector((-1.06, 0.04, 2.80))
    sh_l.rotation_euler = Euler((0.12, -0.26, 0.18))
    sh_l.data.materials.append(mat_moss_rock)
    parts_by_bone.append((sh_l, 'ShoulderL'))

    sh_r = create_sculpted_rock('Guardian_ShoulderRock_R', radius=(0.60, 0.48, 0.42), subdivisions=3, noise_amp=0.28, noise_freq=2.0, seed=5.4, flatten_bottom=False)
    sh_r.location = Vector((1.10, 0.02, 2.88))
    sh_r.rotation_euler = Euler((-0.10, 0.30, -0.15))
    sh_r.data.materials.append(mat_moss_rock)
    parts_by_bone.append((sh_r, 'ShoulderR'))

    # Overarching braided roots gripping over shoulder boulders so stone & wood fuse organically!
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for rk in range(3):
            y_off = -0.22 + rk * 0.22
            wrap = create_organic_tube_mesh(
                f'Guardian_ShoulderWrap_{sname}_{rk}',
                [
                    (side * 0.55, y_off - 0.10, 2.65),
                    (side * 0.98, y_off, 3.16),
                    (side * 1.48, y_off + 0.04, 2.86),
                    (side * 1.56, y_off, 2.35),
                ],
                [0.10, 0.09, 0.075, 0.06],
                segments=8,
                noise_amp=0.018,
                noise_freq=5.0,
            )
            wrap.data.materials.append(mat_bark)
            parts_by_bone.append((wrap, f'Shoulder{sname}'))

    # Asymmetric ancient deadwood horn-branch growing out of right shoulder
    sh_branch = create_organic_tube_mesh(
        'Guardian_ShoulderBranch',
        [(1.22, 0.05, 3.05), (1.68, 0.02, 3.34), (2.02, -0.05, 3.74)],
        [0.13, 0.085, 0.028],
        segments=9,
        noise_amp=0.018,
        noise_freq=5.0,
    )
    sh_branch.data.materials.append(mat_bark)
    parts_by_bone.append((sh_branch, 'ShoulderR'))

    # Living Atlantic Forest Bromeliads growing on shoulders and back
    brom_specs = [
        ((-0.92, -0.18, 3.16), 1.25, 'ShoulderL'),
        ((0.68, -0.24, 2.92), 1.40, 'Chest'),
        ((1.16, -0.04, 3.26), 1.20, 'ShoulderR'),
        ((-1.56, -0.06, 2.22), 0.95, 'UpperArmL'),
        ((1.60, -0.12, 2.12), 1.05, 'UpperArmR'),
    ]
    for idx, (loc, sc, bname) in enumerate(brom_specs):
        br = create_bromeliad_cluster(f'Guardian_Bromeliad_{idx}', loc, scale=sc, mat_leaf=mat_leaf, mat_flower=mat_brom_red, seed=idx + 1)
        parts_by_bone.append((br, bname))

    # 3. Sculpted Carved Wooden Mask Head + Branch Antler Crown (aligned UV runes!)
    bm_m = bmesh.new()
    bmesh.ops.create_icosphere(bm_m, subdivisions=3, radius=1.0)
    uv_l = bm_m.loops.layers.uv.verify()
    for v in bm_m.verts:
        p = v.co.copy()
        x = p.x * 0.36
        y = p.y * 0.32
        z = p.z * 0.50
        if z < 0:
            taper = 1.0 + 0.42 * (z / 0.50)
            x *= max(0.50, taper)
        if y < -0.05:
            brow = 0.070 * math.exp(-((z - 0.14) / 0.07) ** 2)
            nose = 0.075 * math.exp(-(x / 0.065) ** 2 - ((z + 0.02) / 0.17) ** 2)
            y -= (brow + nose)
        nv = noise.noise(p * 3.5 + Vector((2.1, 0.7, 4.3))) * 0.024
        v.co = Vector((x + nv, y - 0.14 + nv, 3.28 + z))
    for f in bm_m.faces:
        f.smooth = True
        for loop in f.loops:
            co = loop.vert.co
            u = 0.5 + co.x / 0.80
            # Map mask height (2.78..3.78) cleanly to PIL texture (flipped so forehead rune sits at top!)
            v = (co.z - 2.78) / 0.96
            loop[uv_l].uv = (max(0.02, min(0.98, u)), max(0.02, min(0.98, v)))
    mm = bpy.data.meshes.new('Guardian_MaskHead')
    bm_m.to_mesh(mm)
    bm_m.free()
    head_obj = bpy.data.objects.new('Guardian_MaskHead', mm)
    bpy.context.collection.objects.link(head_obj)
    head_obj.data.materials.append(mat_mask)
    parts_by_bone.append((head_obj, 'Head'))

    # Crown of gnarled tree antlers rising from head
    for side in (-1, 1):
        ant1 = create_organic_tube_mesh(
            f'Guardian_AntlerMain_{side}',
            [
                (side * 0.24, -0.04, 3.58),
                (side * 0.44, 0.02, 3.92),
                (side * 0.54, 0.08, 4.32),
                (side * 0.46, 0.05, 4.58),
            ],
            [0.095, 0.068, 0.042, 0.015],
            segments=9,
            noise_amp=0.015,
            noise_freq=6.0,
            seed=side * 2.2,
        )
        ant1.data.materials.append(mat_bark)
        parts_by_bone.append((ant1, 'AntlerCrown'))

        ant2 = create_organic_tube_mesh(
            f'Guardian_AntlerSub_{side}',
            [(side * 0.36, 0.0, 3.84), (side * 0.18, -0.04, 4.18), (side * 0.16, -0.05, 4.38)],
            [0.052, 0.032, 0.012],
            segments=7,
        )
        ant2.data.materials.append(mat_bark)
        parts_by_bone.append((ant2, 'AntlerCrown'))

    # 4. Massive Asymmetric Root Arms & Clawed Root Hands
    for side, sname in [(-1, 'L'), (1, 'R')]:
        # Right arm features reddish peeling bark (asymmetric natural storytelling like concept!)
        arm_mat = mat_bark_red if side == 1 else mat_bark
        # Upper arm intertwined roots (4 thick strands + rocky core)
        for k in range(4):
            a0 = k * TAU / 4.0
            pts = []
            rads = []
            for s in range(8):
                t = s / 7.0
                cx = side * (1.10 + 0.44 * t)
                cy = 0.02 - 0.08 * t
                cz = 2.75 - 0.88 * t
                rad_off = 0.16 * (1 - 0.15 * t)
                ang = a0 + side * t * 1.8
                pts.append((cx + rad_off * math.cos(ang), cy + rad_off * math.sin(ang), cz))
                rads.append(0.115 * (1 - 0.15 * t))
            ua = create_organic_tube_mesh(f'Guardian_UpperArm_{sname}_{k}', pts, rads, segments=8, noise_amp=0.022, noise_freq=4.5, seed=k + side)
            ua.data.materials.append(arm_mat)
            parts_by_bone.append((ua, f'UpperArm{sname}'))

        # Forearm braided roots + mossy forearm stone guard
        for k in range(4):
            a0 = k * TAU / 4.0 + 0.4
            pts = []
            rads = []
            for s in range(8):
                t = s / 7.0
                cx = side * (1.54 + 0.22 * t)
                cy = -0.06 - 0.16 * t
                cz = 1.87 - 0.78 * t
                rad_off = 0.14 * (1 - 0.12 * t)
                ang = a0 - side * t * 1.9
                pts.append((cx + rad_off * math.cos(ang), cy + rad_off * math.sin(ang), cz))
                rads.append(0.105 * (1 - 0.18 * t))
            fa = create_organic_tube_mesh(f'Guardian_Forearm_{sname}_{k}', pts, rads, segments=8, noise_amp=0.020, noise_freq=5.0, seed=k * 2 + side)
            fa.data.materials.append(arm_mat)
            parts_by_bone.append((fa, f'Forearm{sname}'))

        if side == -1:
            elbow_stone = create_sculpted_rock('Guardian_ElbowStone_L', radius=(0.30, 0.28, 0.34), subdivisions=2, noise_amp=0.22, seed=7.7, flatten_bottom=False)
            elbow_stone.location = Vector((-1.58, 0.06, 2.02))
            elbow_stone.data.materials.append(mat_rock)
            parts_by_bone.append((elbow_stone, 'UpperArmL'))

        # Palm mass + 3 gnarled root fingers + opposable thumb
        wrist = Vector((side * 1.76, -0.22, 1.09))
        palm = create_sculpted_rock(f'Guardian_Palm_{sname}', radius=(0.24, 0.22, 0.20), subdivisions=2, noise_amp=0.18, seed=11 + side, flatten_bottom=False)
        palm.location = wrist + Vector((0, 0, -0.10))
        palm.data.materials.append(mat_bark)
        parts_by_bone.append((palm, f'Hand{sname}'))

        for fi in range(3):
            fy = -0.14 + fi * 0.14
            claw_pts = [
                wrist + Vector((side * 0.05, fy, -0.16)),
                wrist + Vector((side * 0.12, fy - 0.06, -0.40)),
                wrist + Vector((side * -0.08, fy - 0.10, -0.62)),
            ]
            claw = create_organic_tube_mesh(f'Guardian_Claw_{sname}_{fi}', claw_pts, [0.075, 0.056, 0.024], segments=7, noise_amp=0.012, noise_freq=7.0)
            claw.data.materials.append(mat_bark)
            parts_by_bone.append((claw, f'Claw{sname}'))

        thumb_pts = [
            wrist + Vector((side * -0.16, -0.12, -0.12)),
            wrist + Vector((side * -0.32, -0.18, -0.30)),
            wrist + Vector((side * -0.26, -0.24, -0.48)),
        ]
        thumb = create_organic_tube_mesh(f'Guardian_Thumb_{sname}', thumb_pts, [0.078, 0.058, 0.028], segments=7, noise_amp=0.012, noise_freq=7.0)
        thumb.data.materials.append(mat_bark)
        parts_by_bone.append((thumb, f'Hand{sname}'))

    # 5. Heavy Grounded Root Legs + Knee Stones + Buttress Root Feet
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for k in range(5):
            a0 = k * TAU / 5.0
            pts = []
            rads = []
            for s in range(9):
                t = s / 8.0
                cx = side * (0.52 + 0.24 * t)
                cy = 0.02 - 0.06 * math.sin(t * math.pi)
                cz = 1.38 - 1.34 * t
                spread = 0.16 + 0.14 * (t ** 2.4)
                ang = a0 + side * t * 1.4
                pts.append((cx + spread * math.cos(ang), cy + spread * math.sin(ang), max(0.02, cz)))
                rads.append(0.115 * (1.0 - 0.22 * t) + 0.03 * (t ** 3))
            leg = create_organic_tube_mesh(f'Guardian_Leg_{sname}_{k}', pts, rads, segments=8, noise_amp=0.022, noise_freq=4.5, seed=k * 3.3 + side)
            leg.data.materials.append(mat_bark)
            parts_by_bone.append((leg, f'LEG_{sname}'))

        # Granite knee cap
        knee = create_sculpted_rock(f'Guardian_KneeRock_{sname}', radius=(0.24, 0.20, 0.26), subdivisions=2, noise_amp=0.22, seed=19 + side, flatten_bottom=False)
        knee.location = Vector((side * 0.64, -0.24, 0.78))
        knee.data.materials.append(mat_rock)
        parts_by_bone.append((knee, f'Thigh{sname}'))

        # Flared foot buttress toes gripping earth
        for ti in range(4):
            tang = -1.2 + ti * 0.8 + (0.2 if side == 1 else -0.2)
            fx, fy = side * 0.76, 0.0
            toe_pts = [
                (fx, fy, 0.26),
                (fx + 0.34 * math.sin(tang), fy - 0.38 * math.cos(tang), 0.10),
                (fx + 0.62 * math.sin(tang), fy - 0.62 * math.cos(tang), 0.02),
            ]
            toe = create_organic_tube_mesh(f'Guardian_FootRoot_{sname}_{ti}', toe_pts, [0.10, 0.068, 0.022], segments=7, noise_amp=0.015, noise_freq=6.0)
            toe.data.materials.append(mat_bark)
            parts_by_bone.append((toe, f'Foot{sname}'))

    # 6. Full 24-Bone Skeleton
    bones = {
        'Root':        ((0, 0, 0.0),         (0, 0, 0.45),        None),
        'Pelvis':      ((0, 0, 1.32),        (0, 0, 1.65),        'Root'),
        'Spine':       ((0, 0, 1.65),        (0, 0, 2.15),        'Pelvis'),
        'Chest':       ((0, 0, 2.15),        (0, 0, 2.82),        'Spine'),
        'Core':        ((0, -0.34, 2.22),    (0, -0.34, 2.48),    'Chest'),
        'Neck':        ((0, -0.05, 2.82),    (0, -0.08, 3.05),    'Chest'),
        'Head':        ((0, -0.08, 3.05),    (0, -0.10, 3.72),    'Neck'),
        'AntlerCrown': ((0, -0.02, 3.60),    (0, 0.05, 4.45),     'Head'),
        'ShoulderL':   ((-0.45, 0, 2.75),    (-1.12, 0.02, 2.80), 'Chest'),
        'UpperArmL':   ((-1.12, 0.02, 2.80), (-1.54, -0.06, 1.87),'ShoulderL'),
        'ForearmL':    ((-1.54, -0.06, 1.87),(-1.76, -0.22, 1.09),'UpperArmL'),
        'HandL':       ((-1.76, -0.22, 1.09),(-1.78, -0.26, 0.82),'ForearmL'),
        'ClawL':       ((-1.78, -0.26, 0.82),(-1.76, -0.32, 0.48),'HandL'),
        'ShoulderR':   ((0.45, 0, 2.75),     (1.14, 0.02, 2.82),  'Chest'),
        'UpperArmR':   ((1.14, 0.02, 2.82),  (1.54, -0.06, 1.87), 'ShoulderR'),
        'ForearmR':    ((1.54, -0.06, 1.87), (1.76, -0.22, 1.09), 'UpperArmR'),
        'HandR':       ((1.76, -0.22, 1.09), (1.78, -0.26, 0.82), 'ForearmR'),
        'ClawR':       ((1.78, -0.26, 0.82), (1.76, -0.32, 0.48), 'HandR'),
        'ThighL':      ((-0.55, 0, 1.35),    (-0.66, 0, 0.72),    'Pelvis'),
        'ShinL':       ((-0.66, 0, 0.72),    (-0.76, 0, 0.16),    'ThighL'),
        'FootL':       ((-0.76, 0, 0.16),    (-0.76, -0.38, 0.06),'ShinL'),
        'ThighR':      ((0.55, 0, 1.35),     (0.66, 0, 0.72),     'Pelvis'),
        'ShinR':       ((0.66, 0, 0.72),     (0.76, 0, 0.16),     'ThighR'),
        'FootR':       ((0.76, 0, 0.16),     (0.76, -0.38, 0.06), 'ShinR'),
    }

    arm = bpy.data.armatures.new('Guardian_Skeleton')
    rig = bpy.data.objects.new('Guardian_Rig', arm)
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

    for obj, tag in parts_by_bone:
        obj.parent = rig
        mod = obj.modifiers.new('Armature', 'ARMATURE')
        mod.object = rig
        mw = obj.matrix_world.copy()
        if mw != mw.Identity(4):
            obj.data.transform(mw)
            obj.matrix_world = mw.Identity(4)

        if tag == 'TORSO_SOFT':
            for bn in ('Pelvis', 'Spine', 'Chest'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z < 1.60:
                    obj.vertex_groups['Pelvis'].add([v.index], 1.0, 'REPLACE')
                elif z < 2.20:
                    t = (z - 1.60) / 0.60
                    obj.vertex_groups['Spine'].add([v.index], 1.0 - 0.5 * t, 'REPLACE')
                    obj.vertex_groups['Chest'].add([v.index], 0.5 * t, 'REPLACE')
                else:
                    obj.vertex_groups['Chest'].add([v.index], 1.0, 'REPLACE')
        elif tag.startswith('LEG_'):
            s = tag[-1]
            for bn in (f'Thigh{s}', f'Shin{s}', f'Foot{s}'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z > 0.85:
                    obj.vertex_groups[f'Thigh{s}'].add([v.index], 1.0, 'REPLACE')
                elif z > 0.62:
                    t = (z - 0.62) / 0.23
                    obj.vertex_groups[f'Thigh{s}'].add([v.index], t, 'REPLACE')
                    obj.vertex_groups[f'Shin{s}'].add([v.index], 1.0 - t, 'REPLACE')
                elif z > 0.22:
                    obj.vertex_groups[f'Shin{s}'].add([v.index], 1.0, 'REPLACE')
                else:
                    obj.vertex_groups[f'Foot{s}'].add([v.index], 1.0, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=tag)
            vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')

    # 7. All 14 Required Animations (Section 11)
    rig.animation_data_create()
    pb = rig.pose.bones

    def reset_pose():
        for b in pb:
            b.rotation_mode = 'XYZ'
            b.rotation_euler = (0, 0, 0)
            b.location = (0, 0, 0)

    def sr(n, x=0.0, y=0.0, z=0.0):
        if n in pb:
            pb[n].rotation_euler = (x, y, z)

    def sl(n, x=0.0, y=0.0, z=0.0):
        if n in pb:
            pb[n].location = (x, y, z)

    def rec(name, frames, fn, samples=13):
        act = bpy.data.actions.new(name)
        rig.animation_data.action = act
        for s in range(samples):
            t = s / (samples - 1)
            f = 1 + round((frames - 1) * t)
            reset_pose()
            fn(t)
            for b in pb:
                b.keyframe_insert(data_path='rotation_euler', frame=f)
                if b.name in ('Root', 'Pelvis'):
                    b.keyframe_insert(data_path='location', frame=f)
        for fcu in act.fcurves:
            for kp in fcu.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
        tr = rig.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)
        tr.mute = True

    def p_rest(t):
        b = math.sin(t * TAU)
        sl('Pelvis', 0, 0, -0.45 + 0.03 * b)
        sr('Spine', 0.34 + 0.03 * b, 0, 0)
        sr('Head', 0.32, 0, 0)
        sr('ThighL', -0.48, 0, 0); sr('ShinL', 0.85, 0, 0)
        sr('ThighR', -0.48, 0, 0); sr('ShinR', 0.85, 0, 0)
        sr('UpperArmL', -0.25, 0, -0.15); sr('ForearmL', -0.35, 0, 0)
        sr('UpperArmR', -0.25, 0, 0.15); sr('ForearmR', -0.35, 0, 0)

    def p_awaken(t):
        rise = min(1.0, t * 1.25)
        roar = math.sin(max(0, t - 0.55) / 0.45 * math.pi)
        sl('Pelvis', 0, 0, -0.45 * (1 - rise))
        sr('Spine', 0.34 * (1 - rise) - 0.18 * roar, 0, 0)
        sr('Head', 0.32 * (1 - rise) - 0.25 * roar, 0, 0)
        sr('ThighL', -0.48 * (1 - rise), 0, 0); sr('ShinL', 0.85 * (1 - rise), 0, 0)
        sr('ThighR', -0.48 * (1 - rise), 0, 0); sr('ShinR', 0.85 * (1 - rise), 0, 0)
        sr('UpperArmL', -0.25 * (1 - rise) - 0.45 * roar, 0, -0.55 * roar)
        sr('UpperArmR', -0.25 * (1 - rise) - 0.45 * roar, 0, 0.55 * roar)

    def p_alert(t):
        ph = t * TAU
        sr('Spine', 0.06 + 0.04 * math.sin(ph), 0.06 * math.sin(ph * 0.5), 0)
        sr('Head', -0.05, 0.12 * math.sin(ph * 0.5), 0)
        sr('UpperArmL', -0.15 + 0.08 * math.sin(ph), 0, -0.16)
        sr('ForearmL', -0.32, 0, 0)
        sr('UpperArmR', -0.15 - 0.08 * math.sin(ph), 0, 0.16)
        sr('ForearmR', -0.32, 0, 0)
        sr('ClawL', -0.25 - 0.12 * math.sin(ph), 0, 0)
        sr('ClawR', -0.25 + 0.12 * math.sin(ph), 0, 0)

    def p_move(t):
        ph = t * TAU
        s = math.sin(ph)
        c = math.cos(ph)
        sl('Pelvis', 0.08 * s, 0, 0.09 * abs(c) - 0.05)
        sr('Pelvis', 0.08, -0.12 * s, 0.07 * s)
        sr('Spine', 0.12, 0.16 * s, -0.05 * s)
        sr('ThighL', 0.46 * s, 0, 0); sr('ShinL', max(0, -c) * 0.55, 0, 0)
        sr('ThighR', -0.46 * s, 0, 0); sr('ShinR', max(0, c) * 0.55, 0, 0)
        sr('UpperArmL', -0.42 * s, 0, -0.18); sr('ForearmL', -0.38, 0, 0)
        sr('UpperArmR', 0.42 * s, 0, 0.18); sr('ForearmR', -0.38, 0, 0)

    def p_windup(t):
        k = math.sin(t * math.pi * 0.5)
        sl('Pelvis', 0, 0.12 * k, -0.10 * k)
        sr('Spine', -0.24 * k, -0.45 * k, 0)
        sr('UpperArmR', -1.85 * k, 0, 0.42 * k)
        sr('ForearmR', -0.55 * k, 0, 0)
        sr('UpperArmL', 0.25 * k, 0, -0.28 * k)
        sr('ClawR', -0.55 * k, 0, 0)

    def p_attack_melee(t):
        # Heavy sweeping root slam
        if t < 0.35:
            k = t / 0.35
            sr('Spine', -0.22 + 0.58 * k, -0.45 + 1.05 * k, 0)
            sr('UpperArmR', -1.85 + 2.35 * k, 0, 0.42 - 0.95 * k)
            sr('ForearmR', -0.55 + 0.35 * k, 0, 0)
        else:
            k = (t - 0.35) / 0.65
            sr('Spine', 0.36 * (1 - k), 0.60 * (1 - k), 0)
            sr('UpperArmR', 0.50 * (1 - k), 0, -0.53 * (1 - k))
        sl('Pelvis', 0, -0.18 * math.sin(t * math.pi), -0.14 * math.sin(t * math.pi))

    def p_attack_magic(t):
        k = math.sin(t * math.pi)
        sr('Spine', -0.18 * k, 0, 0)
        sr('UpperArmL', -1.25 * k, 0.35 * k, -0.35 * k)
        sr('UpperArmR', -1.25 * k, -0.35 * k, 0.35 * k)
        sr('ForearmL', -0.45 * k, 0, 0)
        sr('ForearmR', -0.45 * k, 0, 0)
        sr('Head', -0.15 * k, 0, 0)

    def p_attack_aoe(t):
        # Both arms lifted high then slammed violently into ground!
        if t < 0.42:
            k = t / 0.42
            sl('Pelvis', 0, 0, 0.14 * k)
            sr('Spine', -0.32 * k, 0, 0)
            sr('UpperArmL', -2.25 * k, 0, -0.35 * k)
            sr('UpperArmR', -2.25 * k, 0, 0.35 * k)
        elif t < 0.62:
            k = (t - 0.42) / 0.20
            sl('Pelvis', 0, -0.15 * k, 0.14 - 0.48 * k)
            sr('Spine', -0.32 + 0.88 * k, 0, 0)
            sr('UpperArmL', -2.25 + 2.65 * k, 0, -0.35 * (1 - k))
            sr('UpperArmR', -2.25 + 2.65 * k, 0, 0.35 * (1 - k))
            sr('ThighL', -0.38 * k, 0, 0); sr('ShinL', 0.65 * k, 0, 0)
            sr('ThighR', -0.38 * k, 0, 0); sr('ShinR', 0.65 * k, 0, 0)
        else:
            k = (t - 0.62) / 0.38
            sl('Pelvis', 0, -0.15 * (1 - k), -0.34 * (1 - k))
            sr('Spine', 0.56 * (1 - k), 0, 0)
            sr('UpperArmL', 0.40 * (1 - k), 0, 0)
            sr('UpperArmR', 0.40 * (1 - k), 0, 0)

    def p_defend(t):
        b = math.sin(t * TAU)
        sl('Pelvis', 0, 0, -0.18)
        sr('Spine', 0.18 + 0.03 * b, 0, 0)
        sr('UpperArmL', -1.10, 0.68, 0.25); sr('ForearmL', -0.85, 0, 0)
        sr('UpperArmR', -1.10, -0.68, -0.25); sr('ForearmR', -0.85, 0, 0)
        sr('Head', 0.22, 0, 0)

    def p_hit(t):
        k = math.sin(t * math.pi)
        sl('Pelvis', 0, 0.20 * k, -0.06 * k)
        sr('Spine', -0.36 * k, 0.22 * k, 0)
        sr('Head', -0.40 * k, -0.18 * k, 0)
        sr('UpperArmL', -0.45 * k, 0, -0.42 * k)
        sr('UpperArmR', -0.45 * k, 0, 0.42 * k)

    def p_recover(t):
        k = 1.0 - t
        sl('Pelvis', 0, 0, -0.24 * k)
        sr('Spine', 0.34 * k, 0, 0)
        sr('Head', 0.25 * k, 0, 0)
        sr('UpperArmL', 0.20 * k, 0, -0.25 * k)
        sr('UpperArmR', 0.20 * k, 0, 0.25 * k)

    def p_phase_change(t):
        pulse = math.sin(t * math.pi)
        shake = math.sin(t * TAU * 4) * 0.08 * pulse
        sl('Pelvis', 0, 0, -0.18 * (1 - pulse) + 0.12 * pulse)
        sr('Spine', -0.38 * pulse, shake, 0)
        sr('Head', -0.48 * pulse, -shake, 0)
        sr('UpperArmL', -1.45 * pulse, 0, -0.78 * pulse)
        sr('UpperArmR', -1.45 * pulse, 0, 0.78 * pulse)
        sr('ClawL', -0.65 * pulse, 0, 0)
        sr('ClawR', -0.65 * pulse, 0, 0)

    def p_purify(t):
        # Majestic serene bow of gratitude as roots bloom into emerald peace
        k = min(1.0, t * 1.15)
        sl('Pelvis', 0, 0, -0.30 * k)
        sr('Spine', 0.42 * k, 0, 0)
        sr('Head', 0.35 * k, 0, 0)
        sr('UpperArmL', -0.55 * k, 0, -0.58 * k)
        sr('UpperArmR', -0.55 * k, 0, 0.58 * k)
        sr('ThighL', -0.35 * k, 0, 0); sr('ShinL', 0.65 * k, 0, 0)
        sr('ThighR', -0.35 * k, 0, 0); sr('ShinR', 0.65 * k, 0, 0)

    def p_defeat(t):
        k = min(1.0, t * 1.1)
        sl('Pelvis', 0, 0, -0.75 * k)
        sr('Spine', 0.65 * k, 0, 0)
        sr('Head', 0.48 * k, 0, 0)
        sr('ThighL', -0.72 * k, 0, 0); sr('ShinL', 1.25 * k, 0, 0)
        sr('ThighR', -0.72 * k, 0, 0); sr('ShinR', 1.25 * k, 0, 0)
        sr('UpperArmL', 0.35 * k, 0, -0.32 * k)
        sr('UpperArmR', 0.35 * k, 0, 0.32 * k)

    rec('Rest', 48, p_rest, 11)
    rec('Awaken', 42, p_awaken, 13)
    rec('Alert', 40, p_alert, 13)
    rec('Move', 32, p_move, 13)
    rec('Windup', 22, p_windup, 11)
    rec('AttackMelee', 26, p_attack_melee, 13)
    rec('AttackMagic', 30, p_attack_magic, 13)
    rec('AttackAoE', 34, p_attack_aoe, 15)
    rec('Defend', 36, p_defend, 11)
    rec('Hit', 16, p_hit, 9)
    rec('Recover', 22, p_recover, 9)
    rec('PhaseChange', 44, p_phase_change, 15)
    rec('Purify', 48, p_purify, 13)
    rec('Defeat', 44, p_defeat, 13)
    rig.animation_data.action = None

    save_and_export('guardian', save_blend=True, export_animations=True)
    print(f'[GUARDIAN V2] Bones: {len(rig.data.bones)} | Clips: {len(rig.animation_data.nla_tracks)}')


if __name__ == '__main__':
    build_guardian()
