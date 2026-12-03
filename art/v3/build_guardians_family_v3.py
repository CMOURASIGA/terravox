"""Familia Artistica de 6 Guardioes V3 (OS-TVX-003 - Secao 7 + Ref 02).
Cada arquetipo possui silhueta, anatomia fantastica, cabeca/coroa, nucleo e materiais PBR proprios,
com esqueleto compativel de 24 ossos, todas as 14 animacoes obrigatorias e malha unificada (~7-9 draw calls!).

1. roots    -> Guardiao das Raizes V3 (Ref 02: galhada monumental de cervo, rosto arboreo solene,
               olhos ambar incandescentes, orelhas luminosas, cristal esmeralda + gema ambar no peito!)
2. sunstone -> Colosso Solar / Esfinge de Arenito (Mexico, Egito, Peru, Grecia, India, Marrocos, Outback, Turquia)
3. wind     -> Espirito dos Ventos / Guardiao Cerimonial (Japao, China, Tailandia, Italia, Franca, Escocia, Holanda, Argentina)
4. coral    -> Tita Abissal dos Corais (Pacifico, Galapagos, Nova Zelandia, Indonesia, Portugal)
5. frost    -> Sentinela Glacial / Vulcanico (Andes, Canada, Russia, Noruega, Antartida, Islandia, Suica, Alasca, Havai)
6. astral   -> Arconte Estelar / Guardiao do Saber (Estacao Estelar, EUA, Coreia, Chile, Base Lunar, Templo Final)

Uso: blender -b -P art/v3/build_guardians_family_v3.py
"""
import bpy
import bmesh
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Euler

sys.path.insert(0, str(Path.cwd() / 'art' / 'v3'))
from common_v3 import (
    OUT_FOREST_V2,
    OUT_V3_ROOT,
    reset_scene_v3,
    make_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    create_sculpted_rock,
    create_bromeliad_cluster,
    join_meshes,
    export_v3,
)

TAU = 2.0 * math.pi


def make_faceted_gem(name, location, scale_xyz, mat):
    bm = bmesh.new()
    # Octahedral diamond crystal
    top = bm.verts.new(Vector((0, 0, scale_xyz[2])))
    bot = bm.verts.new(Vector((0, 0, -scale_xyz[2])))
    ring = []
    for i in range(6):
        a = TAU * i / 6.0
        ring.append(bm.verts.new(Vector((math.cos(a) * scale_xyz[0], math.sin(a) * scale_xyz[1], 0.0))))
    for i in range(6):
        ni = (i + 1) % 6
        bm.faces.new((ring[i], ring[ni], top))
        bm.faces.new((ring[ni], ring[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def make_ring_torus(name, center, major_r, minor_r, tilt_euler, mat, segs=28):
    pts = []
    for i in range(segs + 1):
        a = TAU * i / segs
        v = Vector((math.cos(a) * major_r, math.sin(a) * major_r, 0.0))
        v.rotate(Euler(tilt_euler))
        pts.append(Vector(center) + v)
    obj = create_organic_tube_mesh(name, pts, [minor_r] * len(pts), segments=8, cap_ends=False)
    obj.data.materials.append(mat)
    return obj


def build_guardian_rig_and_anims(parts_by_bone):
    """Rig oficial de 24 ossos + 14 animacoes obrigatorias + unificacao em 1 malha skinned."""
    bones = {
        'Root':        ((0, 0, 0),              (0, 0, 0.35),           None),
        'Pelvis':      ((0, 0, 1.15),           (0, 0, 1.45),           'Root'),
        'Spine':       ((0, 0, 1.45),           (0, 0, 2.05),           'Pelvis'),
        'Chest':       ((0, 0, 2.05),           (0, 0, 2.82),           'Spine'),
        'Core':        ((0, -0.35, 2.28),       (0, -0.62, 2.28),       'Chest'),
        'Neck':        ((0, 0, 2.82),           (0, 0, 3.12),           'Chest'),
        'Head':        ((0, 0, 3.12),           (0, -0.10, 3.72),       'Neck'),
        'Crown':       ((0, 0, 3.65),           (0, 0.05, 4.45),        'Head'),
        'ShoulderL':   ((-0.38, 0, 2.74),       (-1.02, 0.04, 2.74),    'Chest'),
        'UpperArmL':   ((-1.02, 0.04, 2.74),    (-1.42, -0.10, 2.02),   'ShoulderL'),
        'ForearmL':    ((-1.42, -0.10, 2.02),   (-1.50, -0.34, 1.24),   'UpperArmL'),
        'HandL':       ((-1.50, -0.34, 1.24),   (-1.52, -0.50, 0.90),   'ForearmL'),
        'ShoulderR':   ((0.38, 0, 2.74),        (1.02, 0.04, 2.74),     'Chest'),
        'UpperArmR':   ((1.02, 0.04, 2.74),     (1.42, -0.10, 2.02),    'ShoulderR'),
        'ForearmR':    ((1.42, -0.10, 2.02),    (1.50, -0.34, 1.24),    'UpperArmR'),
        'HandR':       ((1.50, -0.34, 1.24),    (1.52, -0.50, 0.90),    'ForearmR'),
        'ThighL':      ((-0.44, 0, 1.18),       (-0.52, -0.05, 0.62),   'Pelvis'),
        'ShinL':       ((-0.52, -0.05, 0.62),   (-0.56, 0.02, 0.14),    'ThighL'),
        'FootL':       ((-0.56, 0.02, 0.14),    (-0.58, -0.34, 0.06),   'ShinL'),
        'ThighR':      ((0.44, 0, 1.18),        (0.52, -0.05, 0.62),    'Pelvis'),
        'ShinR':       ((0.52, -0.05, 0.62),    (0.56, 0.02, 0.14),     'ThighR'),
        'FootR':       ((0.56, 0.02, 0.14),     (0.58, -0.34, 0.06),    'ShinR'),
        'BackCrestL':  ((-0.52, 0.34, 2.55),    (-0.98, 0.56, 3.28),    'Chest'),
        'BackCrestR':  ((0.52, 0.34, 2.55),     (0.98, 0.56, 3.28),     'Chest'),
    }

    arm_data = bpy.data.armatures.new('GuardianRig')
    rig = bpy.data.objects.new('GuardianRig', arm_data)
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

    all_meshes = []
    for obj, rule in parts_by_bone:
        all_meshes.append(obj)
        if rule == 'TORSO_SOFT':
            for bn in ('Pelvis', 'Spine', 'Chest'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                z = v.co.z
                if z < 1.55:
                    obj.vertex_groups['Pelvis'].add([v.index], 0.75, 'REPLACE')
                    obj.vertex_groups['Spine'].add([v.index], 0.25, 'REPLACE')
                elif z < 2.15:
                    t = (z - 1.55) / 0.60
                    obj.vertex_groups['Spine'].add([v.index], 1.0 - t * 0.55, 'REPLACE')
                    obj.vertex_groups['Chest'].add([v.index], t * 0.55, 'REPLACE')
                else:
                    obj.vertex_groups['Chest'].add([v.index], 1.0, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=rule)
            vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')

    join_meshes(all_meshes, 'Guardian_V3_Mesh', rig_obj=rig)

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
        act = bpy.data.actions.new(name)
        rig.animation_data.action = act
        for f in range(1, frames + 1):
            t = (f - 1) / float(frames)
            clear_pose()
            fn(t)
            for pb in rig.pose.bones:
                pb.keyframe_insert('rotation_euler', frame=f)
                if pb.name in ('Root', 'Pelvis', 'Core'):
                    pb.keyframe_insert('location', frame=f)
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 1, act)
        strip.action_frame_start = 1
        strip.action_frame_end = frames

    bake('Rest', 36, lambda t: (
        sb('Pelvis', (0.14, 0, 0), (0, 0, -0.22 + 0.03 * math.sin(TAU * t))),
        sb('Chest', (0.12 + 0.03 * math.sin(TAU * t), 0, 0)),
        sb('Head', (0.20, 0, 0.05 * math.sin(TAU * t))),
        sb('UpperArmL', (0.15, 0, 0.14)),
        sb('UpperArmR', (0.15, 0, -0.14)),
    ))
    bake('Awaken', 30, lambda t: (
        sb('Pelvis', (0.14 * (1 - t), 0, 0), (0, 0, -0.22 * (1 - t))),
        sb('Chest', (0.12 * (1 - t) - 0.12 * math.sin(math.pi * t), 0, 0)),
        sb('Head', (0.20 * (1 - t) - 0.18 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-0.75 * math.sin(math.pi * t), 0, 0.45 * math.sin(math.pi * t))),
        sb('UpperArmR', (-0.75 * math.sin(math.pi * t), 0, -0.45 * math.sin(math.pi * t))),
    ))
    bake('Alert', 32, lambda t: (
        sb('Pelvis', (0, 0, 0.05 * math.sin(TAU * t)), (0, 0, 0.04 * math.sin(TAU * t))),
        sb('Chest', (0.04 * math.sin(TAU * t), 0, -0.05 * math.sin(TAU * t))),
        sb('Head', (0.03 * math.cos(TAU * t), 0, 0.10 * math.sin(TAU * t))),
        sb('UpperArmL', (-0.22, 0, 0.18 + 0.05 * math.sin(TAU * t))),
        sb('UpperArmR', (-0.22, 0, -0.18 - 0.05 * math.sin(TAU * t))),
        sb('ForearmL', (-0.38, 0, 0)),
        sb('ForearmR', (-0.38, 0, 0)),
    ))
    bake('Move', 28, lambda t: (
        sb('Pelvis', (0.08, 0, 0.10 * math.sin(TAU * t)), (0, 0, 0.08 * abs(math.sin(TAU * t)))),
        sb('Chest', (0.08, 0, -0.10 * math.sin(TAU * t))),
        sb('ThighL', (0.45 * math.sin(TAU * t), 0, 0)),
        sb('ShinL', (max(0.0, -0.55 * math.cos(TAU * t)), 0, 0)),
        sb('ThighR', (-0.45 * math.sin(TAU * t), 0, 0)),
        sb('ShinR', (max(0.0, 0.55 * math.cos(TAU * t)), 0, 0)),
        sb('UpperArmL', (-0.38 * math.sin(TAU * t), 0, 0.20)),
        sb('UpperArmR', (0.38 * math.sin(TAU * t), 0, -0.20)),
    ))
    bake('Windup', 22, lambda t: (
        sb('Chest', (-0.28 * math.sin(math.pi * t), 0, 0.25 * t)),
        sb('UpperArmL', (-1.55 * t, 0, 0.45 * t)),
        sb('UpperArmR', (-1.65 * t, 0, -0.45 * t)),
        sb('Head', (-0.20 * t, 0, 0)),
    ))
    bake('AttackMelee', 20, lambda t: (
        sb('Chest', (-0.25 + 0.72 * math.sin(math.pi * t), 0, -0.45 + 0.95 * t)),
        sb('UpperArmR', (-1.55 + 2.35 * math.sin(math.pi * t), 0, -0.35)),
        sb('ForearmR', (-0.40, 0, 0)),
        sb('UpperArmL', (-0.45, 0, 0.30)),
    ))
    bake('AttackMagic', 24, lambda t: (
        sb('Chest', (-0.20 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-1.25 * math.sin(math.pi * t), 0, 0.55 * math.sin(math.pi * t))),
        sb('UpperArmR', (-1.25 * math.sin(math.pi * t), 0, -0.55 * math.sin(math.pi * t))),
        sb('Core', (0, 0, 0), (0, -0.14 * math.sin(math.pi * t), 0)),
    ))
    bake('AttackAoE', 26, lambda t: (
        sb('Pelvis', (0.28 * math.sin(math.pi * t), 0, 0), (0, 0, -0.28 * math.sin(math.pi * t))),
        sb('Chest', (0.48 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-1.75 * (1 - t) + 0.75 * t, 0, 0.35)),
        sb('UpperArmR', (-1.75 * (1 - t) + 0.75 * t, 0, -0.35)),
    ))
    bake('Defend', 22, lambda t: (
        sb('Chest', (0.14, 0, 0)),
        sb('UpperArmL', (-0.85, 0.45, 0.10)),
        sb('ForearmL', (-0.95, 0, 0)),
        sb('UpperArmR', (-0.85, -0.45, -0.10)),
        sb('ForearmR', (-0.95, 0, 0)),
    ))
    bake('Hit', 14, lambda t: (
        sb('Chest', (-0.34 * math.sin(math.pi * t), 0, 0.16 * math.sin(math.pi * t))),
        sb('Head', (-0.32 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-0.35 * math.sin(math.pi * t), 0, 0.45 * math.sin(math.pi * t))),
        sb('UpperArmR', (-0.35 * math.sin(math.pi * t), 0, -0.45 * math.sin(math.pi * t))),
    ))
    bake('Recover', 20, lambda t: (
        sb('Chest', (0.28 * (1 - t), 0, 0)),
        sb('Pelvis', (0.12 * (1 - t), 0, 0), (0, 0, -0.16 * (1 - t))),
    ))
    bake('PhaseChange', 30, lambda t: (
        sb('Pelvis', (0, 0, 0), (0, 0, 0.12 * math.sin(math.pi * t))),
        sb('Chest', (-0.32 * math.sin(math.pi * t), 0, 0)),
        sb('Head', (-0.35 * math.sin(math.pi * t), 0, 0)),
        sb('UpperArmL', (-1.65 * math.sin(math.pi * t), 0, 0.75 * math.sin(math.pi * t))),
        sb('UpperArmR', (-1.65 * math.sin(math.pi * t), 0, -0.75 * math.sin(math.pi * t))),
        sb('BackCrestL', (0, 0, -0.35 * math.sin(math.pi * t))),
        sb('BackCrestR', (0, 0, 0.35 * math.sin(math.pi * t))),
    ))
    bake('Purify', 34, lambda t: (
        sb('Pelvis', (0.10 * t, 0, 0), (0, 0, -0.18 * t)),
        sb('Chest', (-0.12 * math.sin(math.pi * t) + 0.10 * t, 0, 0)),
        sb('Head', (-0.15 * math.sin(math.pi * t) + 0.12 * t, 0, 0)),
        sb('UpperArmL', (-0.35 * math.sin(math.pi * t), 0, 0.35)),
        sb('UpperArmR', (-0.35 * math.sin(math.pi * t), 0, -0.35)),
    ))
    bake('Defeat', 30, lambda t: (
        sb('Pelvis', (0.45 * t, 0, 0), (0, 0, -0.55 * t)),
        sb('Chest', (0.35 * t, 0, 0)),
        sb('Head', (0.42 * t, 0, 0)),
    ))

    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action = None
    return rig


def build_shared_limbs(parts, mat_primary, mat_secondary, mat_accent, style='roots'):
    """Bracos, pernas e cintura/pelve organicos continuos (zero cortes retos de tubo!)."""
    # Sculpted Pelvis & Tasset Belt uniting torso smoothly into hips (eliminates boxy hip cut!)
    pelvis = create_sculpted_rock('G_PelvisCore', radius=(0.64, 0.44, 0.36), subdivisions=2, noise_amp=0.14 if style != 'astral' else 0.04, seed=8.2, flatten_bottom=False)
    pelvis.location = Vector((0, 0, 1.18))
    pelvis.data.materials.append(mat_primary)
    parts.append((pelvis, 'Pelvis'))

    # Organic hip tasset drapes/plates around waist
    for ti in range(6):
        ang = TAU * ti / 6.0
        tx, ty = math.cos(ang) * 0.56, math.sin(ang) * 0.40
        tasset = create_organic_tube_mesh(
            f'G_HipTasset_{ti}',
            [(tx * 0.85, ty * 0.85, 1.38), (tx * 1.05, ty * 1.05, 1.08), (tx * 1.12, ty * 1.12, 0.78)],
            [0.18, 0.16, 0.06], segments=8, noise_amp=0.018 if style != 'astral' else 0.004,
        )
        tasset.data.materials.append(mat_secondary if ti % 2 == 0 else mat_primary)
        parts.append((tasset, 'Pelvis'))

    for side, sname in [(-1, 'L'), (1, 'R')]:
        sh = Vector((side * 0.96, 0.04, 2.74))
        el = Vector((side * 1.40, -0.10, 2.02))
        wr = Vector((side * 1.50, -0.34, 1.24))
        r_arm = (0.28, 0.25, 0.21) if style in ('roots', 'sunstone', 'frost') else (0.23, 0.20, 0.17)
        u_arm = create_organic_tube_mesh(
            f'G_UpArm_{sname}', [sh.lerp(Vector((0, 0, 2.74)), 0.16), sh, sh.lerp(el, 0.5), el], [r_arm[0] * 0.72, r_arm[0], r_arm[1], r_arm[2]],
            segments=12, noise_amp=0.026 if style != 'astral' else 0.004, noise_freq=3.5, seed=side * 2.1
        )
        u_arm.data.materials.append(mat_primary)
        parts.append((u_arm, f'UpperArm{sname}'))

        # Integrated organic elbow joint boss
        elb_j = create_sculpted_rock(f'G_ElbowJoint_{sname}', radius=(0.24, 0.22, 0.22), subdivisions=2, noise_amp=0.10, seed=side * 3.3, flatten_bottom=False)
        elb_j.location = el
        elb_j.data.materials.append(mat_secondary)
        parts.append((elb_j, f'Forearm{sname}'))

        f_arm = create_organic_tube_mesh(
            f'G_Forearm_{sname}', [el, el.lerp(wr, 0.45), el.lerp(wr, 0.82), wr], [r_arm[2] * 1.08, r_arm[1] * 0.98, 0.20, 0.15],
            segments=12, noise_amp=0.024 if style != 'astral' else 0.004, noise_freq=4.0, seed=side * 4.7
        )
        f_arm.data.materials.append(mat_secondary)
        parts.append((f_arm, f'Forearm{sname}'))

        for fi in range(3):
            foff = (fi - 1) * 0.10
            claw = create_organic_tube_mesh(
                f'G_Claw_{sname}_{fi}',
                [wr + Vector((foff * 0.8, 0, 0.04)), wr + Vector((foff * 1.2, -0.14, -0.22)), wr + Vector((foff * 1.0, -0.26, -0.44))],
                [0.068, 0.048, 0.016], segments=8,
            )
            claw.data.materials.append(mat_accent if fi == 1 else mat_primary)
            parts.append((claw, f'Hand{sname}'))

        # Tapered organic thighs integrated into pelvis + knee joint boss + tapered shins
        hp = Vector((side * 0.44, 0.0, 1.24))
        kn = Vector((side * 0.52, -0.05, 0.62))
        an = Vector((side * 0.56, 0.02, 0.14))
        th = create_organic_tube_mesh(f'G_Thigh_{sname}', [hp + Vector((0, 0, 0.14)), hp, hp.lerp(kn, 0.5), kn], [0.22, 0.30, 0.26, 0.22], segments=12, noise_amp=0.022, noise_freq=3.0)
        th.data.materials.append(mat_primary)
        parts.append((th, f'Thigh{sname}'))

        kn_j = create_sculpted_rock(f'G_KneeJoint_{sname}', radius=(0.24, 0.24, 0.20), subdivisions=2, noise_amp=0.10, seed=side * 5.1, flatten_bottom=False)
        kn_j.location = kn
        kn_j.data.materials.append(mat_secondary)
        parts.append((kn_j, f'Shin{sname}'))

        shn = create_organic_tube_mesh(f'G_Shin_{sname}', [kn, kn.lerp(an, 0.5), an], [0.23, 0.21, 0.25], segments=12, noise_amp=0.022, noise_freq=3.5)
        shn.data.materials.append(mat_secondary)
        parts.append((shn, f'Shin{sname}'))
        ft = create_sculpted_rock(f'G_Foot_{sname}', radius=(0.25, 0.35, 0.13), subdivisions=2, noise_amp=0.14, noise_freq=2.5, seed=side * 7.0)
        ft.location = Vector((side * 0.57, -0.14, 0.10))
        ft.data.materials.append(mat_primary)
        parts.append((ft, f'Foot{sname}'))


def build_guardian_roots():
    """Ref 02: Guardiao das Raizes — rosto arboreo solene, olhos ambar incandescentes,
    galhada monumental de cervo em raizes retorcidas, orelhas-folhas luminosas,
    cristal esmeralda lapidado + gema ambar presos por malha de raizes sobre musgo!
    """
    reset_scene_v3()
    mat_bark = make_pbr_material('GRoots_Bark_PBR', tex_id='bark_brown_01', base_hex='#5D4430', tint_strength=0.45, roughness=0.86, normal_strength=0.95, uv_scale=(2.2, 4.0))
    mat_vine = make_pbr_material('GRoots_GoldVine_PBR', tex_id='bark_willow', base_hex='#8A6A42', tint_strength=0.45, roughness=0.72, normal_strength=0.85, uv_scale=(2.0, 3.0))
    mat_moss = make_pbr_material('GRoots_Moss_PBR', tex_id='aerial_grass_rock', base_hex='#446B38', tint_strength=0.42, roughness=0.88, normal_strength=0.85, uv_scale=(2.0, 2.0))
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#18E6A8', roughness=0.14, metallic=0.12, emission_hex='#10D998', emission_strength=2.6)
    mat_amber = make_pbr_material('Guardian_Mask_PBR', base_hex='#FFAA1D', roughness=0.14, metallic=0.08, emission_hex='#FF9912', emission_strength=3.2)
    mat_leaf = make_pbr_material('GRoots_Leaf_PBR', base_hex='#2D6A3E', roughness=0.58, double_sided=True)
    mat_brom = make_pbr_material('GRoots_Brom_PBR', base_hex='#CC4636', roughness=0.50, double_sided=True)

    parts = []
    rng = random.Random(2031)

    # Intertwined living root torso (16 twisted roots wrapping around chest gems!)
    for i in range(16):
        ang0 = TAU * i / 16.0
        tdir = 1.0 if i % 2 == 0 else -1.0
        pts, rads = [], []
        for s in range(10):
            t = s / 9.0
            z = 1.15 + 1.82 * t
            rx = 0.44 + 0.54 * (t ** 1.1)
            ry = 0.36 + 0.22 * math.sin(t * math.pi)
            ang = ang0 + tdir * 1.05 * t
            x, y = rx * math.cos(ang), ry * math.sin(ang)
            if y < -0.14 and 1.75 < z < 2.60 and abs(x) < 0.30:
                x += (0.26 if x >= 0 else -0.26) * math.sin((z - 1.75) / 0.85 * math.pi)
            pts.append((x, y, z))
            rads.append(0.115 * (1.0 - 0.18 * math.sin(t * math.pi)) + rng.uniform(-0.012, 0.014))
        rt = create_organic_tube_mesh(f'GR_Root_{i}', pts, rads, segments=8, noise_amp=0.022, noise_freq=4.5, seed=i * 1.7, twist=1.2)
        rt.data.materials.append(mat_bark if i % 3 != 0 else mat_vine)
        parts.append((rt, 'TORSO_SOFT'))

    core_trunk = create_organic_tube_mesh('GR_Trunk', [(0, 0.06, 1.22), (0, 0.04, 2.05), (0, 0.02, 2.88)], [0.42, 0.50, 0.38], segments=12, noise_amp=0.03)
    core_trunk.data.materials.append(mat_bark)
    parts.append((core_trunk, 'TORSO_SOFT'))

    # Ref 02: Faceted Emerald Chest Gem + Lower Amber Gem cradled in golden-brown vine tendrils!
    em_gem = make_faceted_gem('GR_EmeraldHeart', (0, -0.44, 2.38), (0.20, 0.14, 0.28), mat_heart)
    parts.append((em_gem, 'Core'))
    am_gem = make_faceted_gem('GR_AmberHeart', (0, -0.42, 1.84), (0.12, 0.10, 0.17), mat_amber)
    parts.append((am_gem, 'Core'))

    # Fine braided vine cradle framing both gems (Ref 02 signature!)
    for side in (-1, 1):
        cradle = create_organic_tube_mesh(
            f'GR_GemVine_{side}',
            [(side * 0.04, -0.44, 2.75), (side * 0.24, -0.48, 2.38), (side * 0.08, -0.45, 2.04), (side * 0.18, -0.45, 1.84), (side * 0.04, -0.42, 1.56)],
            [0.036, 0.042, 0.034, 0.036, 0.026], segments=7,
        )
        cradle.data.materials.append(mat_vine)
        parts.append((cradle, 'Chest'))

    # Mossy organic shoulders + bromeliads
    for side, sname in [(-1, 'L'), (1, 'R')]:
        sh = create_sculpted_rock(f'GR_Shoulder_{sname}', radius=(0.48, 0.40, 0.32), subdivisions=2, noise_amp=0.22, noise_freq=2.2, seed=3.4 * side, flatten_bottom=False)
        sh.location = Vector((side * 0.96, 0.04, 2.78))
        sh.data.materials.append(mat_moss)
        parts.append((sh, f'Shoulder{sname}'))
        br = create_bromeliad_cluster(f'GR_Brom_{sname}', (side * 0.95, 0.02, 3.04), scale=0.85, mat_leaf=mat_leaf, mat_flower=mat_brom, seed=side * 2.0)
        parts.append((br, f'Shoulder{sname}'))

    # Ref 02: Solemn Sculpted Arboreal Head (3D brow ridge, wooden snout, root beard, glowing amber eyes, luminous pointed ears!)
    head_base = create_organic_tube_mesh(
        'GR_HeadBark',
        [(0, 0.0, 2.96), (0, -0.05, 3.28), (0, -0.08, 3.58), (0, -0.02, 3.84)],
        [0.32, 0.35, 0.38, 0.26], segments=14, noise_amp=0.035, noise_freq=5.0, seed=11.0
    )
    head_base.data.materials.append(mat_bark)
    parts.append((head_base, 'Head'))

    # Deep sculpted brow ridge & wooden nose bridge
    brow = create_organic_tube_mesh('GR_Brow', [(-0.32, -0.34, 3.60), (0, -0.44, 3.52), (0.32, -0.34, 3.60)], [0.07, 0.09, 0.07], segments=8)
    brow.data.materials.append(mat_bark)
    parts.append((brow, 'Head'))
    snout = create_organic_tube_mesh('GR_Snout', [(0, -0.40, 3.52), (0, -0.49, 3.36), (0, -0.44, 3.24)], [0.08, 0.11, 0.08], segments=8)
    snout.data.materials.append(mat_bark)
    parts.append((snout, 'Head'))

    # Flowing wooden beard roots
    for bi in range(7):
        bx = (bi - 3) * 0.075
        beard = create_organic_tube_mesh(
            f'GR_Beard_{bi}',
            [(bx, -0.34, 3.24), (bx * 1.1, -0.37, 3.02), (bx * 0.9, -0.32, 2.80 - abs(bi - 3) * 0.03)],
            [0.042, 0.032, 0.012], segments=6,
        )
        beard.data.materials.append(mat_bark if bi % 2 == 0 else mat_vine)
        parts.append((beard, 'Head'))

    # Incandescent Amber Eyes + Forehead Emerald Crown Jewel + Luminous Leaf-Ears (Ref 02!)
    for side in (-1, 1):
        eye = make_faceted_gem(f'GR_AmberEye_{side}', (side * 0.16, -0.39, 3.48), (0.072, 0.048, 0.044), mat_amber)
        parts.append((eye, 'Head'))
        ear = create_organic_tube_mesh(
            f'GR_Ear_{side}',
            [(side * 0.34, -0.08, 3.56), (side * 0.56, -0.02, 3.66), (side * 0.72, 0.04, 3.74)],
            [0.085, 0.060, 0.014], segments=7,
        )
        ear.data.materials.append(mat_amber)
        parts.append((ear, 'Head'))

    forehead_gem = make_faceted_gem('GR_ForeheadGem', (0, -0.36, 3.72), (0.068, 0.055, 0.11), mat_heart)
    parts.append((forehead_gem, 'Head'))

    # Monumental Multi-Branched Stag Antlers of Twisted Living Roots (Ref 02 signature!)
    for side in (-1, 1):
        # Main sweeping antler beam
        main_beam = create_organic_tube_mesh(
            f'GR_AntlerMain_{side}',
            [
                (side * 0.18, -0.04, 3.74),
                (side * 0.44, 0.02, 4.02),
                (side * 0.78, 0.06, 4.38),
                (side * 0.96, 0.02, 4.78),
                (side * 0.88, -0.04, 5.12),
            ],
            [0.095, 0.078, 0.060, 0.040, 0.014], segments=8, noise_amp=0.014, noise_freq=5.0, seed=side * 5.0
        )
        main_beam.data.materials.append(mat_bark)
        parts.append((main_beam, 'Crown'))

        # 4 organic upward tines per antler
        tine_specs = [
            ([(side * 0.38, 0.0, 3.96), (side * 0.32, -0.10, 4.36), (side * 0.24, -0.14, 4.64)], [0.052, 0.032, 0.010]),
            ([(side * 0.62, 0.04, 4.22), (side * 0.56, -0.04, 4.62), (side * 0.48, -0.06, 4.96)], [0.048, 0.028, 0.010]),
            ([(side * 0.84, 0.05, 4.52), (side * 1.12, 0.06, 4.78), (side * 1.24, 0.04, 5.02)], [0.042, 0.026, 0.010]),
            ([(side * 0.92, 0.02, 4.72), (side * 0.72, 0.04, 5.00), (side * 0.64, 0.02, 5.22)], [0.036, 0.022, 0.008]),
        ]
        for ti, (tpts, trads) in enumerate(tine_specs):
            tine = create_organic_tube_mesh(f'GR_Tine_{side}_{ti}', tpts, trads, segments=7, noise_amp=0.008, noise_freq=6.0)
            tine.data.materials.append(mat_vine if ti % 2 else mat_bark)
            parts.append((tine, 'Crown'))

    # Back root crest arcs
    for side, sname in [(-1, 'L'), (1, 'R')]:
        bc = create_organic_tube_mesh(
            f'GR_BackCrest_{sname}',
            [(side * 0.45, 0.34, 2.52), (side * 0.82, 0.50, 2.98), (side * 0.96, 0.56, 3.38)],
            [0.095, 0.065, 0.024], segments=7,
        )
        bc.data.materials.append(mat_vine)
        parts.append((bc, f'BackCrest{sname}'))

    build_shared_limbs(parts, mat_bark, mat_moss, mat_vine, style='roots')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_roots_v3', [OUT_FOREST_V2 / 'guardian.glb', OUT_V3_ROOT / 'guardians' / 'guardian-roots.glb'])


def build_guardian_sunstone():
    """Colosso Solar / Esfinge de Arenito (Mexico, Egito, Peru, Grecia, India, Marrocos, Outback, Turquia)."""
    reset_scene_v3()
    mat_sand = make_pbr_material('GSun_Sandstone_PBR', base_hex='#D8A662', roughness=0.72, normal_strength=0.6)
    mat_gold = make_pbr_material('GSun_Gold_PBR', base_hex='#F0C44C', roughness=0.24, metallic=0.82)
    mat_turq = make_pbr_material('GSun_Turquoise_PBR', base_hex='#22B8A6', roughness=0.32, metallic=0.18, emission_hex='#18A89A', emission_strength=0.75)
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#FFBA34', roughness=0.14, emission_hex='#FF8C1A', emission_strength=2.8)
    mat_mask = make_pbr_material('Guardian_Mask_PBR', base_hex='#38E8D8', roughness=0.14, emission_hex='#2DD4BF', emission_strength=2.5)

    parts = []
    # Stepped monolithic sandstone torso + golden pectoral armor
    torso = create_organic_tube_mesh('GS_Torso', [(0, 0, 1.15), (0, 0, 1.85), (0, 0, 2.55), (0, 0, 2.95)], [0.46, 0.58, 0.72, 0.52], segments=8, noise_amp=0.025)
    torso.data.materials.append(mat_sand)
    parts.append((torso, 'TORSO_SOFT'))

    pectoral = create_sculpted_rock('GS_Pectoral', radius=(0.66, 0.38, 0.34), subdivisions=2, noise_amp=0.06, noise_freq=2.0, flatten_bottom=False)
    pectoral.location = Vector((0, -0.34, 2.50))
    pectoral.data.materials.append(mat_gold)
    parts.append((pectoral, 'Chest'))

    sun_core = make_faceted_gem('GS_SunCore', (0, -0.68, 2.34), (0.28, 0.18, 0.30), mat_heart)
    parts.append((sun_core, 'Core'))

    # Stepped pyramid shoulder pauldrons with turquoise inlays
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for lv, (sc, dz) in enumerate([((0.52, 0.42, 0.20), 2.78), ((0.38, 0.32, 0.16), 3.02)]):
            p = create_sculpted_rock(f'GS_Pauldron_{sname}_{lv}', radius=sc, subdivisions=1, noise_amp=0.04, flatten_bottom=False)
            p.location = Vector((side * 1.02, 0.02, dz))
            p.data.materials.append(mat_sand if lv == 0 else mat_gold)
            parts.append((p, f'Shoulder{sname}'))

    # Sculpted Pharaoh/Aztec Stone Mask Head + Radial Sunburst Crown!
    head = create_sculpted_rock('GS_Head', radius=(0.34, 0.36, 0.42), subdivisions=2, noise_amp=0.05, flatten_bottom=False)
    head.location = Vector((0, -0.05, 3.46))
    head.data.materials.append(mat_sand)
    parts.append((head, 'Head'))

    for side in (-1, 1):
        eye = make_faceted_gem(f'GS_Eye_{side}', (side * 0.14, -0.38, 3.52), (0.068, 0.04, 0.036), mat_mask)
        parts.append((eye, 'Head'))
        nemes = create_organic_tube_mesh(
            f'GS_Nemes_{side}',
            [(side * 0.18, 0.02, 3.82), (side * 0.48, -0.02, 3.45), (side * 0.40, -0.10, 3.00)],
            [0.14, 0.18, 0.10], segments=6,
        )
        nemes.data.materials.append(mat_gold if side < 0 else mat_turq)
        parts.append((nemes, 'Head'))

    # 9 Radial Golden Sun Rays Crown
    for i in range(9):
        ang = -1.25 + (2.50 * i / 8.0)
        ray = create_organic_tube_mesh(
            f'GS_SunRay_{i}',
            [(math.sin(ang) * 0.28, 0.04, 3.74), (math.sin(ang) * 0.65, 0.06, 4.18 + math.cos(ang) * 0.45), (math.sin(ang) * 0.82, 0.06, 4.46 + math.cos(ang) * 0.62)],
            [0.065, 0.045, 0.012], segments=6,
        )
        ray.data.materials.append(mat_gold if i % 2 == 0 else mat_turq)
        parts.append((ray, 'Crown'))

    # Solar Disk behind head
    disk = make_ring_torus('GS_SolarDisk', (0, 0.24, 3.68), 0.72, 0.055, (math.pi / 2, 0, 0), mat_gold)
    parts.append((disk, 'Crown'))

    build_shared_limbs(parts, mat_sand, mat_gold, mat_turq, style='sunstone')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_sunstone_v3', [OUT_V3_ROOT / 'guardians' / 'guardian-sunstone.glb'])


def build_guardian_wind():
    """Espirito dos Ventos / Guardiao Cerimonial (Japao, China, Tailandia, Italia, Franca, Escocia, Holanda, Argentina)."""
    reset_scene_v3()
    mat_lacquer = make_pbr_material('GWind_Crimson_PBR', base_hex='#B82828', roughness=0.28, metallic=0.25)
    mat_gold = make_pbr_material('GWind_Gold_PBR', base_hex='#E8C152', roughness=0.24, metallic=0.80)
    mat_stone = make_pbr_material('GWind_Obsidian_PBR', tex_id='dark_rock', base_hex='#343B46', tint_strength=0.45, roughness=0.62, normal_strength=0.7)
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#55F2E6', roughness=0.14, emission_hex='#2DD4BF', emission_strength=2.6)
    mat_mask = make_pbr_material('Guardian_Mask_PBR', base_hex='#FDE047', roughness=0.14, emission_hex='#FACC15', emission_strength=2.6)

    parts = []
    torso = create_organic_tube_mesh('GW_Torso', [(0, 0, 1.15), (0, 0, 1.95), (0, 0, 2.75), (0, 0, 3.0)], [0.38, 0.52, 0.64, 0.42], segments=10)
    torso.data.materials.append(mat_stone)
    parts.append((torso, 'TORSO_SOFT'))

    # Layered lacquered samurai/dragon chest plates
    for zi, z in enumerate([1.75, 2.15, 2.55]):
        plate = make_ring_torus(f'GW_Plate_{zi}', (0, 0, z), 0.52 + zi * 0.08, 0.11, (0, 0, 0), mat_lacquer if zi != 1 else mat_gold, segs=18)
        parts.append((plate, 'Chest'))

    core = make_faceted_gem('GW_WindCore', (0, -0.52, 2.32), (0.20, 0.14, 0.26), mat_heart)
    parts.append((core, 'Core'))

    # Curved pagoda-eave shoulder plates
    for side, sname in [(-1, 'L'), (1, 'R')]:
        eave = create_organic_tube_mesh(
            f'GW_ShoulderEave_{sname}',
            [(side * 0.55, 0, 2.86), (side * 1.05, 0, 2.84), (side * 1.48, 0.04, 3.06)],
            [0.18, 0.22, 0.06], segments=8,
        )
        eave.data.materials.append(mat_lacquer)
        parts.append((eave, f'Shoulder{sname}'))

    # Expressive Wind-Spirit Dragon/Kitsune Mask + Swept Golden Horns
    head = create_sculpted_rock('GW_Head', radius=(0.30, 0.38, 0.36), subdivisions=2, noise_amp=0.06, flatten_bottom=False)
    head.location = Vector((0, -0.06, 3.44))
    head.data.materials.append(mat_lacquer)
    parts.append((head, 'Head'))

    for side in (-1, 1):
        eye = make_faceted_gem(f'GW_Eye_{side}', (side * 0.13, -0.40, 3.50), (0.072, 0.036, 0.032), mat_mask)
        parts.append((eye, 'Head'))
        horn = create_organic_tube_mesh(
            f'GW_Horn_{side}',
            [(side * 0.18, -0.08, 3.68), (side * 0.56, 0.14, 4.10), (side * 0.88, 0.36, 4.46)],
            [0.08, 0.055, 0.015], segments=8,
        )
        horn.data.materials.append(mat_gold)
        parts.append((horn, 'Crown'))

    # Sweeping Wind Halo Ring behind back (Raijin/Wind-spirit inspired silhouette!)
    halo = make_ring_torus('GW_WindHalo', (0, 0.44, 2.85), 1.15, 0.055, (math.pi / 2, 0, 0), mat_gold, segs=30)
    parts.append((halo, 'Chest'))
    for i in range(6):
        a = TAU * i / 6.0
        orb = make_faceted_gem(f'GW_HaloOrb_{i}', (math.cos(a) * 1.15, 0.44, 2.85 + math.sin(a) * 1.15), (0.11, 0.09, 0.11), mat_heart if i % 2 == 0 else mat_lacquer)
        parts.append((orb, 'BackCrestL' if math.cos(a) < 0 else 'BackCrestR'))

    build_shared_limbs(parts, mat_stone, mat_lacquer, mat_gold, style='wind')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_wind_v3', [OUT_V3_ROOT / 'guardians' / 'guardian-wind.glb'])


def build_guardian_coral():
    """Tita Abissal dos Corais (Ref 09: Recifes do Pacifico, Galapagos, Nova Zelandia, Indonesia, Portugal)."""
    reset_scene_v3()
    mat_reef = make_pbr_material('GCoral_Stone_PBR', base_hex='#2C8A9E', roughness=0.62)
    mat_coral_gold = make_pbr_material('GCoral_Gold_PBR', base_hex='#F2B830', roughness=0.45, emission_hex='#D49418', emission_strength=0.35)
    mat_coral_mag = make_pbr_material('GCoral_Magenta_PBR', base_hex='#E03E78', roughness=0.42, emission_hex='#C82864', emission_strength=0.45)
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#67F5FF', roughness=0.12, emission_hex='#22D3EE', emission_strength=2.8)
    mat_mask = make_pbr_material('Guardian_Mask_PBR', base_hex='#A5F3FC', roughness=0.12, emission_hex='#38BDF8', emission_strength=2.8)

    parts = []
    torso = create_organic_tube_mesh('GC_Torso', [(0, 0, 1.15), (0, 0, 1.95), (0, 0, 2.68), (0, 0, 3.0)], [0.44, 0.56, 0.68, 0.46], segments=12, noise_amp=0.05)
    torso.data.materials.append(mat_reef)
    parts.append((torso, 'TORSO_SOFT'))

    core = make_faceted_gem('GC_PearlHeart', (0, -0.50, 2.34), (0.24, 0.18, 0.26), mat_heart)
    parts.append((core, 'Core'))

    # Vibrant layered plate-corals & sea-fans bursting from shoulders (Ref 09!)
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for ci in range(4):
            disc = create_sculpted_rock(f'GC_Plate_{sname}_{ci}', radius=(0.42 - ci * 0.05, 0.36 - ci * 0.04, 0.07), subdivisions=2, noise_amp=0.12, seed=ci * 3.1 + side, flatten_bottom=False)
            disc.location = Vector((side * (0.85 + ci * 0.14), 0.05 - ci * 0.04, 2.68 + ci * 0.16))
            disc.data.materials.append(mat_coral_gold if ci % 2 == 0 else mat_coral_mag)
            parts.append((disc, f'Shoulder{sname}'))

    # Jellyfish-bell translucent crown & coral antlers!
    head = create_sculpted_rock('GC_Head', radius=(0.34, 0.34, 0.38), subdivisions=2, noise_amp=0.12, flatten_bottom=False)
    head.location = Vector((0, -0.04, 3.44))
    head.data.materials.append(mat_reef)
    parts.append((head, 'Head'))

    for side in (-1, 1):
        eye = make_faceted_gem(f'GC_Eye_{side}', (side * 0.15, -0.35, 3.50), (0.068, 0.048, 0.048), mat_mask)
        parts.append((eye, 'Head'))

    # Branching coral crown
    for k in range(7):
        ang = -1.1 + (2.2 * k / 6.0)
        branch = create_organic_tube_mesh(
            f'GC_CrownBranch_{k}',
            [(math.sin(ang) * 0.18, 0, 3.74), (math.sin(ang) * 0.45, 0.04, 4.18), (math.sin(ang) * 0.62, 0.06, 4.52)],
            [0.075, 0.055, 0.028], segments=7, noise_amp=0.015,
        )
        branch.data.materials.append(mat_coral_mag if k % 2 == 0 else mat_coral_gold)
        parts.append((branch, 'Crown'))

    # Flowing jellyfish bioluminescent tendrils down back
    for k in range(6):
        kx = (k - 2.5) * 0.24
        tend = create_organic_tube_mesh(
            f'GC_Tendril_{k}',
            [(kx, 0.36, 2.85), (kx * 1.2, 0.56, 2.25), (kx * 1.1, 0.64, 1.55)],
            [0.045, 0.030, 0.012], segments=6,
        )
        tend.data.materials.append(mat_heart)
        parts.append((tend, 'BackCrestL' if kx < 0 else 'BackCrestR'))

    build_shared_limbs(parts, mat_reef, mat_coral_gold, mat_coral_mag, style='coral')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_coral_v3', [OUT_V3_ROOT / 'guardians' / 'guardian-coral.glb'])


def build_guardian_frost():
    """Sentinela Glacial / Vulcanico (Andes, Canada, Russia, Noruega, Antartida, Islandia, Suica, Alasca, Havai)."""
    reset_scene_v3()
    mat_basalt = make_pbr_material('GFrost_Basalt_PBR', tex_id='dark_rock', base_hex='#384658', tint_strength=0.45, roughness=0.78, normal_strength=0.92)
    mat_ice = make_pbr_material('GFrost_Crystal_PBR', base_hex='#9CEBFF', roughness=0.14, metallic=0.18, emission_hex='#38BDF8', emission_strength=0.65)
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#7CF6FF', roughness=0.10, emission_hex='#38BDF8', emission_strength=3.0)
    mat_mask = make_pbr_material('Guardian_Mask_PBR', base_hex='#E0F2FE', roughness=0.10, emission_hex='#7DD3FC', emission_strength=3.0)

    parts = []
    torso = create_sculpted_rock('GF_Torso', radius=(0.68, 0.50, 0.94), subdivisions=2, noise_amp=0.24, noise_freq=2.1, seed=14.0, flatten_bottom=False)
    torso.location = Vector((0, 0, 2.10))
    torso.data.materials.append(mat_basalt)
    parts.append((torso, 'TORSO_SOFT'))

    core = make_faceted_gem('GF_GlacialCore', (0, -0.48, 2.26), (0.24, 0.16, 0.34), mat_heart)
    parts.append((core, 'Core'))

    # Jagged crystal glacier spires jutting from shoulders & back
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for si in range(3):
            spire = create_organic_tube_mesh(
                f'GF_Spire_{sname}_{si}',
                [(side * (0.76 + si * 0.18), 0.04 + si * 0.06, 2.70), (side * (0.96 + si * 0.24), 0.08 + si * 0.08, 3.35 + (2 - si) * 0.22)],
                [0.20, 0.02], segments=5,
            )
            spire.data.materials.append(mat_ice if si != 1 else mat_basalt)
            parts.append((spire, f'Shoulder{sname}'))

    # Monolithic Faceted Head + Ice Crown Spires
    head = create_sculpted_rock('GF_Head', radius=(0.34, 0.34, 0.42), subdivisions=1, noise_amp=0.14, flatten_bottom=False)
    head.location = Vector((0, -0.04, 3.44))
    head.data.materials.append(mat_basalt)
    parts.append((head, 'Head'))

    for side in (-1, 1):
        eye = make_faceted_gem(f'GF_Eye_{side}', (side * 0.14, -0.34, 3.50), (0.072, 0.04, 0.036), mat_mask)
        parts.append((eye, 'Head'))
        horn = create_organic_tube_mesh(
            f'GF_IceHorn_{side}',
            [(side * 0.18, 0, 3.72), (side * 0.44, 0.06, 4.38), (side * 0.56, 0.08, 4.82)],
            [0.12, 0.065, 0.014], segments=5,
        )
        horn.data.materials.append(mat_ice)
        parts.append((horn, 'Crown'))

    center_spire = create_organic_tube_mesh('GF_CenterSpire', [(0, 0.02, 3.78), (0, 0.04, 4.68)], [0.11, 0.015], segments=5)
    center_spire.data.materials.append(mat_ice)
    parts.append((center_spire, 'Crown'))

    build_shared_limbs(parts, mat_basalt, mat_ice, mat_ice, style='frost')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_frost_v3', [OUT_V3_ROOT / 'guardians' / 'guardian-frost.glb'])


def build_guardian_astral():
    """Arconte Estelar / Guardiao do Saber (Ref 10: Estacao Estelar, EUA, Coreia, Chile, Base Lunar, Templo Final)."""
    reset_scene_v3()
    mat_alloy = make_pbr_material('GAst_CobaltAlloy_PBR', base_hex='#273B66', roughness=0.26, metallic=0.82)
    mat_gold = make_pbr_material('GAst_AstralGold_PBR', base_hex='#F0C454', roughness=0.22, metallic=0.88)
    mat_heart = make_pbr_material('Guardian_Heart_PBR', base_hex='#67F5FF', roughness=0.10, emission_hex='#38BDF8', emission_strength=3.2)
    mat_mask = make_pbr_material('Guardian_Mask_PBR', base_hex='#FBBF24', roughness=0.10, emission_hex='#F59E0B', emission_strength=3.2)

    parts = []
    torso = create_organic_tube_mesh('GA_Torso', [(0, 0, 1.18), (0, 0, 1.95), (0, 0, 2.70), (0, 0, 2.98)], [0.34, 0.46, 0.62, 0.38], segments=12)
    torso.data.materials.append(mat_alloy)
    parts.append((torso, 'TORSO_SOFT'))

    core = make_faceted_gem('GA_StarCore', (0, -0.44, 2.34), (0.24, 0.24, 0.34), mat_heart)
    parts.append((core, 'Core'))

    # Two sweeping orbital astrolabe rings encircling the guardian!
    r1 = make_ring_torus('GA_Ring1', (0, 0.08, 2.55), 1.38, 0.048, (0.45, 0.35, 0.0), mat_gold, segs=36)
    parts.append((r1, 'BackCrestL'))
    r2 = make_ring_torus('GA_Ring2', (0, 0.08, 2.55), 1.18, 0.038, (-0.52, -0.40, 0.2), mat_heart, segs=32)
    parts.append((r2, 'BackCrestR'))

    for side, sname in [(-1, 'L'), (1, 'R')]:
        sh = create_sculpted_rock(f'GA_Shoulder_{sname}', radius=(0.44, 0.34, 0.24), subdivisions=2, noise_amp=0.04, flatten_bottom=False)
        sh.location = Vector((side * 0.96, 0, 2.82))
        sh.data.materials.append(mat_gold)
        parts.append((sh, f'Shoulder{sname}'))

    # Sleek Celestial Helm + Luminous Star Visor + Crown Arc
    head = create_sculpted_rock('GA_Helm', radius=(0.28, 0.32, 0.40), subdivisions=2, noise_amp=0.03, flatten_bottom=False)
    head.location = Vector((0, -0.02, 3.46))
    head.data.materials.append(mat_alloy)
    parts.append((head, 'Head'))

    visor = create_organic_tube_mesh('GA_Visor', [(-0.22, -0.26, 3.50), (0, -0.35, 3.52), (0.22, -0.26, 3.50)], [0.045, 0.068, 0.045], segments=8)
    visor.data.materials.append(mat_mask)
    parts.append((visor, 'Head'))

    crown_ring = make_ring_torus('GA_CrownHalo', (0, 0, 4.02), 0.46, 0.042, (0.18, 0, 0), mat_gold, segs=24)
    parts.append((crown_ring, 'Crown'))

    build_shared_limbs(parts, mat_alloy, mat_gold, mat_heart, style='astral')
    build_guardian_rig_and_anims(parts)
    export_v3('guardian_astral_v3', [OUT_V3_ROOT / 'guardians' / 'guardian-astral.glb'])


def main():
    build_guardian_roots()
    build_guardian_sunstone()
    build_guardian_wind()
    build_guardian_coral()
    build_guardian_frost()
    build_guardian_astral()
    print('[GUARDIANS FAMILY V3] All 6 distinct Guardian archetypes exported!')


if __name__ == '__main__':
    main()
