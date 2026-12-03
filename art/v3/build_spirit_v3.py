"""Beija-luz V3 (OS-TVX-003 - Ref 03: corpo dourado luminoso, asas verde-esmeralda
com pontas douradas e longa cauda plumada turquesa bioluminescente).
Unificado em 1 malha skinned multi-material (7 materiais = 7 draw calls).
10 ossos + 6 animacoes (Hover, Dart, Alert, Guide, Celebrate, MagicAssist).

Uso: blender -b -P art/v3/build_spirit_v3.py
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path.cwd() / 'art' / 'v3'))
from common_v3 import (
    OUT_FOREST_V2,
    reset_scene_v3,
    make_pbr_material,
    create_organic_tube_mesh,
    apply_box_uv,
    join_meshes,
    export_v3,
)

TAU = 2.0 * math.pi


def make_feather_blade(name, points, widths, mat):
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    pts = [Vector(p) for p in points]
    prev = None
    n = len(pts)
    for idx, (p, w) in enumerate(zip(pts, widths)):
        t = idx / max(1, n - 1)
        if idx == 0:
            tan = (pts[1] - pts[0]).normalized()
        elif idx == n - 1:
            tan = (pts[-1] - pts[-2]).normalized()
        else:
            tan = (pts[idx + 1] - pts[idx - 1]).normalized()
        lat = tan.cross(Vector((0, 0, 1)))
        if lat.length < 1e-4:
            lat = Vector((1, 0, 0))
        lat.normalize()
        up = lat.cross(tan).normalized()
        vl = bm.verts.new(p + lat * w)
        vm = bm.verts.new(p + up * (w * 0.26))
        vr = bm.verts.new(p - lat * w)
        row = (vl, vm, vr)
        if prev:
            f1 = bm.faces.new((prev[0], prev[1], row[1], row[0]))
            f2 = bm.faces.new((prev[1], prev[2], row[2], row[1]))
            for f in (f1, f2):
                f.smooth = True
                for loop in f.loops:
                    loop[uv_l].uv = (t, 0.5)
        prev = row
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def build_spirit_v3():
    reset_scene_v3()

    # Ref 03 Palette: Luminous golden body, warm cream belly, emerald covert feathers,
    # golden primary wing tips, and long shimmering turquoise-emerald tail plumes!
    mat_gold = make_pbr_material('BeijaLuz_GoldBody_PBR', base_hex='#E8B844', roughness=0.26, metallic=0.42, emission_hex='#D89E28', emission_strength=0.42)
    mat_belly = make_pbr_material('BeijaLuz_CreamBelly_PBR', base_hex='#F7E6B5', roughness=0.32, metallic=0.14, emission_hex='#F5D88A', emission_strength=0.32)
    mat_emerald = make_pbr_material('BeijaLuz_EmeraldWing_PBR', base_hex='#1FB685', roughness=0.28, metallic=0.24, emission_hex='#18A878', emission_strength=0.52, double_sided=True)
    mat_gold_tip = make_pbr_material('BeijaLuz_GoldFeather_PBR', base_hex='#F7D97C', roughness=0.24, metallic=0.30, emission_hex='#F0C454', emission_strength=0.72, double_sided=True)
    mat_tail = make_pbr_material('BeijaLuz_TurquoiseTail_PBR', base_hex='#34E8D2', roughness=0.22, metallic=0.18, emission_hex='#2AD8C6', emission_strength=1.18, double_sided=True)
    mat_eye_dark = make_pbr_material('BeijaLuz_EyePupil_PBR', base_hex='#091318', roughness=0.05)
    mat_beak = make_pbr_material('BeijaLuz_Beak_PBR', base_hex='#38271E', roughness=0.30, metallic=0.18)

    parts_by_bone = []

    # Sculpted aerodynamic golden body (smooth 8-point teardrop facing -Y forward)
    body = create_organic_tube_mesh(
        'BL_Body',
        [
            (0, 0.20, -0.012),
            (0, 0.14, 0.002),
            (0, 0.08, 0.018),
            (0, 0.02, 0.032),
            (0, -0.04, 0.042),
            (0, -0.09, 0.062),
            (0, -0.14, 0.088),
        ],
        [0.016, 0.052, 0.078, 0.094, 0.092, 0.074, 0.052],
        segments=24,
    )
    body.data.materials.append(mat_gold)
    parts_by_bone.append((body, 'Body'))

    # Smooth warm cream-gold breast
    belly = create_organic_tube_mesh(
        'BL_Belly',
        [
            (0, 0.09, -0.024),
            (0, 0.02, -0.026),
            (0, -0.04, -0.016),
            (0, -0.09, 0.008),
            (0, -0.13, 0.042),
        ],
        [0.028, 0.064, 0.072, 0.058, 0.034],
        segments=20,
    )
    belly.data.materials.append(mat_belly)
    parts_by_bone.append((belly, 'Body'))

    rump = create_organic_tube_mesh(
        'BL_EmeraldRump',
        [(0, 0.21, -0.012), (0, 0.12, 0.035), (0, 0.03, 0.058)],
        [0.030, 0.064, 0.054],
        segments=14,
    )
    rump.data.materials.append(mat_emerald)
    parts_by_bone.append((rump, 'Body'))

    # Sculpted golden head
    bm_h = bmesh.new()
    bmesh.ops.create_icosphere(bm_h, subdivisions=3, radius=1.0)
    for v in bm_h.verts:
        v.co.x *= 0.066
        v.co.y *= 0.078
        v.co.z *= 0.064
    for f in bm_h.faces:
        f.smooth = True
    mh = bpy.data.meshes.new('BL_Head')
    bm_h.to_mesh(mh)
    bm_h.free()
    head = bpy.data.objects.new('BL_Head', mh)
    head.location = Vector((0, -0.165, 0.125))
    bpy.context.collection.objects.link(head)
    head.data.materials.append(mat_gold)
    apply_box_uv(head, 4.0)
    parts_by_bone.append((head, 'Head'))

    # Delicate slender curved hummingbird beak
    beak = create_organic_tube_mesh(
        'BL_Beak',
        [(0, -0.228, 0.126), (0, -0.33, 0.122), (0, -0.44, 0.110)],
        [0.013, 0.006, 0.0012],
        segments=10,
    )
    beak.data.materials.append(mat_beak)
    parts_by_bone.append((beak, 'Head'))

    # Expressive dark glossy eyes with golden ring + crisp catchlight
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for suf, rad, x_off, y_off, z_off, mat in [
            ('Ring', 0.021, 0.0, 0.0, 0.0, mat_gold_tip),
            ('Pupil', 0.016, 0.009, -0.004, 0.0, mat_eye_dark),
            ('Catch', 0.005, 0.019, -0.008, 0.006, mat_belly),
        ]:
            bm_e = bmesh.new()
            bmesh.ops.create_uvsphere(bm_e, u_segments=14, v_segments=10, radius=rad)
            for f in bm_e.faces:
                f.smooth = True
            me = bpy.data.meshes.new(f'BL_Eye_{sname}_{suf}')
            bm_e.to_mesh(me)
            bm_e.free()
            eo = bpy.data.objects.new(f'BL_Eye_{sname}_{suf}', me)
            eo.location = Vector((side * (0.055 + x_off), -0.188 + y_off, 0.136 + z_off))
            bpy.context.collection.objects.link(eo)
            eo.data.materials.append(mat)
            parts_by_bone.append((eo, 'Head'))

    # Layered Ref-03 wings: emerald inner coverts + glowing golden primary feathers!
    for side, sname in [(-1, 'L'), (1, 'R')]:
        # Outer long golden primaries (10 feathers)
        for k in range(10):
            frac = k / 9.0
            length = 0.42 - 0.16 * frac
            sweep_y = -0.03 + 0.17 * frac
            z_tip = 0.24 - 0.11 * frac
            pts = [
                (side * 0.055, -0.02 + 0.025 * frac, 0.055),
                (side * (0.055 + length * 0.56), sweep_y * 0.48, 0.055 + z_tip * 0.65),
                (side * (0.055 + length), sweep_y, 0.055 + z_tip),
            ]
            f_obj = make_feather_blade(f'BL_WingGold_{sname}_{k}', pts, [0.013, 0.028, 0.007], mat_gold_tip)
            parts_by_bone.append((f_obj, f'WING_{sname}'))
        # Inner emerald covert layer (7 feathers overlapping the golden base)
        for k in range(7):
            frac = k / 6.0
            length = 0.26 - 0.09 * frac
            sweep_y = -0.02 + 0.12 * frac
            z_tip = 0.16 - 0.07 * frac
            pts = [
                (side * 0.058, -0.018 + 0.022 * frac, 0.064),
                (side * (0.058 + length * 0.58), sweep_y * 0.5, 0.064 + z_tip * 0.65),
                (side * (0.058 + length), sweep_y, 0.064 + z_tip),
            ]
            f_obj = make_feather_blade(f'BL_WingEm_{sname}_{k}', pts, [0.012, 0.024, 0.006], mat_emerald)
            parts_by_bone.append((f_obj, f'WING_{sname}'))

    # Long shimmering turquoise-emerald tail plumes (7 layered feathers, curling gracefully)
    for k in range(7):
        frac = (k - 3) / 3.0
        side_off = frac * 0.052
        curl = math.sin(k * 1.1) * 0.048
        length_mult = 1.0 - 0.22 * abs(frac)
        pts = [
            (side_off * 0.4, 0.18, -0.005),
            (side_off * 1.3, 0.36 * length_mult + 0.06, -0.06),
            (side_off * 2.1 + curl * 0.5, 0.58 * length_mult + 0.08, -0.14 + 0.025 * (k % 2)),
            (side_off * 2.6 + curl, 0.78 * length_mult + 0.08, -0.10),
            (side_off * 2.3 + curl * 1.3, 0.92 * length_mult + 0.06, -0.02),
        ]
        mat = mat_tail if k % 2 == 0 else mat_emerald
        rib = make_feather_blade(f'BL_TailPlume_{k}', pts, [0.012, 0.032, 0.034, 0.024, 0.005], mat)
        parts_by_bone.append((rib, 'TAIL_SOFT'))

    # 10-Bone Skeleton (exact names preserved for AnimationController compatibility)
    bones = {
        'Root':   ((0, 0, 0),             (0, 0, 0.08),        None),
        'Body':   ((0, 0.05, 0.03),       (0, -0.11, 0.07),    'Root'),
        'Head':   ((0, -0.11, 0.07),      (0, -0.25, 0.13),    'Body'),
        'WingL1': ((-0.055, -0.01, 0.055),(-0.22, 0.03, 0.14), 'Body'),
        'WingL2': ((-0.22, 0.03, 0.14),   (-0.44, 0.08, 0.22), 'WingL1'),
        'WingR1': ((0.055, -0.01, 0.055), (0.22, 0.03, 0.14),  'Body'),
        'WingR2': ((0.22, 0.03, 0.14),    (0.44, 0.08, 0.22),  'WingR1'),
        'Tail1':  ((0, 0.18, -0.01),      (0, 0.42, -0.08),    'Body'),
        'Tail2':  ((0, 0.42, -0.08),      (0, 0.68, -0.12),    'Tail1'),
        'Tail3':  ((0, 0.68, -0.12),      (0, 0.94, -0.03),    'Tail2'),
    }

    arm_data = bpy.data.armatures.new('BeijaLuzRig')
    rig = bpy.data.objects.new('BeijaLuzRig', arm_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bname, (head_p, tail_p, _) in bones.items():
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(head_p)
        b.tail = Vector(tail_p)
        eb[bname] = b
    for bname, (_, _, parent) in bones.items():
        if parent:
            eb[bname].parent = eb[parent]
    bpy.ops.object.mode_set(mode='OBJECT')

    # Assign vertex groups before joining into 1 unified skinned mesh!
    all_meshes = []
    for obj, rule in parts_by_bone:
        all_meshes.append(obj)
        if rule == 'WING_L':
            for bn in ('WingL1', 'WingL2'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                x = abs(v.co.x)
                t = max(0.0, min(1.0, (x - 0.14) / 0.24))
                if 1.0 - t > 0.02:
                    obj.vertex_groups['WingL1'].add([v.index], 1.0 - t, 'REPLACE')
                if t > 0.02:
                    obj.vertex_groups['WingL2'].add([v.index], t, 'REPLACE')
        elif rule == 'WING_R':
            for bn in ('WingR1', 'WingR2'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                x = abs(v.co.x)
                t = max(0.0, min(1.0, (x - 0.14) / 0.24))
                if 1.0 - t > 0.02:
                    obj.vertex_groups['WingR1'].add([v.index], 1.0 - t, 'REPLACE')
                if t > 0.02:
                    obj.vertex_groups['WingR2'].add([v.index], t, 'REPLACE')
        elif rule == 'TAIL_SOFT':
            for bn in ('Tail1', 'Tail2', 'Tail3'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                y = v.co.y
                w1 = max(0.0, 1.0 - abs(y - 0.30) / 0.28)
                w2 = max(0.0, 1.0 - abs(y - 0.56) / 0.28)
                w3 = max(0.0, 1.0 - abs(y - 0.84) / 0.28)
                s = w1 + w2 + w3 or 1.0
                obj.vertex_groups['Tail1'].add([v.index], w1 / s, 'REPLACE')
                obj.vertex_groups['Tail2'].add([v.index], w2 / s, 'REPLACE')
                obj.vertex_groups['Tail3'].add([v.index], w3 / s, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=rule)
            vg.add([v.index for v in obj.data.vertices], 1.0, 'REPLACE')

    join_meshes(all_meshes, 'BeijaLuz_V3_Mesh', rig_obj=rig)

    # 6 Contextual Animations
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
    rig.animation_data_create()

    def clear_pose():
        for pb in rig.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)

    def set_b(bn, rot=None, loc=None):
        pb = rig.pose.bones[bn]
        if rot is not None:
            pb.rotation_euler = rot
        if loc is not None:
            pb.location = loc

    def bake(name, frames, pose_fn):
        act = bpy.data.actions.new(name)
        rig.animation_data.action = act
        for f in range(1, frames + 1):
            t = (f - 1) / float(frames)
            clear_pose()
            pose_fn(t)
            for pb in rig.pose.bones:
                pb.keyframe_insert('rotation_euler', frame=f)
                if pb.name in ('Root', 'Body'):
                    pb.keyframe_insert('location', frame=f)
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 1, act)
        strip.action_frame_start = 1
        strip.action_frame_end = frames

    def flap(t, freq=4.0, amp=0.88):
        fl = math.sin(TAU * t * freq)
        set_b('WingL1', (0.15, fl * amp, -0.12))
        set_b('WingL2', (0.0, fl * amp * 0.55, 0.0))
        set_b('WingR1', (0.15, -fl * amp, 0.12))
        set_b('WingR2', (0.0, -fl * amp * 0.55, 0.0))
        set_b('Tail1', (0.12 * math.sin(TAU * t), 0, 0.10 * math.cos(TAU * t)))
        set_b('Tail2', (0.16 * math.sin(TAU * t - 0.6), 0, 0.16 * math.cos(TAU * t - 0.6)))
        set_b('Tail3', (0.22 * math.sin(TAU * t - 1.2), 0, 0.22 * math.cos(TAU * t - 1.2)))

    bake('Hover', 24, lambda t: (
        set_b('Root', (0, 0, 0), (0, 0, 0.05 * math.sin(TAU * t))),
        set_b('Head', (0.06 * math.sin(TAU * t), 0, 0.08 * math.cos(TAU * t))),
        flap(t, 4.0, 0.85),
    ))
    bake('Dart', 16, lambda t: (
        set_b('Root', (-0.28, 0, 0), (0, -0.06 * math.sin(TAU * t), 0.03 * math.cos(TAU * t))),
        flap(t, 5.0, 1.05),
    ))
    bake('Alert', 20, lambda t: (
        set_b('Root', (0.10, 0, 0.25 * math.sin(TAU * t)), (0, 0, 0.07 * math.sin(TAU * t * 2))),
        set_b('Head', (-0.12, 0, 0.35 * math.sin(TAU * t * 2))),
        flap(t, 5.0, 1.0),
    ))
    bake('Guide', 28, lambda t: (
        set_b('Root', (-0.18, 0, 0.22 * math.sin(TAU * t)), (0.08 * math.sin(TAU * t), -0.04, 0.06 * math.cos(TAU * t))),
        flap(t, 4.0, 0.88),
    ))
    bake('Celebrate', 32, lambda t: (
        set_b('Root', (0.12 * math.sin(TAU * t), 0, TAU * t), (0, 0, 0.12 * math.sin(TAU * t * 2))),
        flap(t, 6.0, 1.05),
    ))
    bake('MagicAssist', 20, lambda t: (
        set_b('Root', (-0.22 * math.sin(math.pi * t), 0, 0), (0, -0.10 * math.sin(math.pi * t), 0.08 * math.sin(math.pi * t))),
        flap(t, 6.0, 1.12),
    ))

    bpy.ops.object.mode_set(mode='OBJECT')
    rig.animation_data.action = None
    export_v3('spirit_v3', [OUT_FOREST_V2 / 'spirit.glb'], save_blend=True, export_animations=True)


if __name__ == '__main__':
    build_spirit_v3()
