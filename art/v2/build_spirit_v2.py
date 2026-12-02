"""Reconstrucao completa do Beija-luz V2 (OS-TVX-002 - NC-002 / Secao 12).
- Criatura espiritual brasileira inspirada no beija-flor da Mata Atlantica
- Corpo aerodinamico esculpido, crista de penas luminosas, olhos turquesa-dourados expressivos
- Asas articuladas em camadas de penas e cauda longa em 4 fitas fluidas bioluminescentes
- 10 ossos + 6 animacoes contextuais (Hover, Dart, Alert, Guide, Celebrate, MagicAssist)

Uso: blender -b -P art/v2/build_spirit_v2.py
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from common_pbr import (
    reset_scene,
    make_pbr_material,
    create_organic_tube_mesh,
    apply_box_uv,
    save_and_export,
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
        vm = bm.verts.new(p + up * (w * 0.22))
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


def build_spirit():
    reset_scene()

    mat_body = make_pbr_material('BeijaLuz_Plumage_PBR', base_hex='#1E9D8A', roughness=0.34, metallic=0.18, emission_hex='#18786C', emission_strength=0.35)
    mat_chest = make_pbr_material('BeijaLuz_Chest_PBR', base_hex='#55E2C8', roughness=0.28, metallic=0.12, emission_hex='#38E8D8', emission_strength=0.65)
    mat_wing = make_pbr_material('BeijaLuz_Wing_PBR', base_hex='#2EC0B0', roughness=0.30, metallic=0.15, emission_hex='#28D8C8', emission_strength=0.55, double_sided=True)
    mat_ribbon = make_pbr_material('BeijaLuz_Ribbon_PBR', base_hex='#84FFF2', roughness=0.18, emission_hex='#52F6E4', emission_strength=1.55, double_sided=True)
    mat_eye_dark = make_pbr_material('BeijaLuz_EyePupil_PBR', base_hex='#0E1C22', roughness=0.06)
    mat_eye_ring = make_pbr_material('BeijaLuz_EyeGlow_PBR', base_hex='#FDE68A', roughness=0.10, emission_hex='#67F5E4', emission_strength=1.8)
    mat_beak = make_pbr_material('BeijaLuz_Beak_PBR', base_hex='#3D2C26', roughness=0.35, metallic=0.1)

    parts_by_bone = []

    # Sculpted aerodynamic teardrop body (faces -Y forward!)
    body = create_organic_tube_mesh(
        'BeijaLuz_Body',
        [(0, 0.16, 0.0), (0, 0.06, 0.01), (0, -0.04, 0.025), (0, -0.13, 0.055)],
        [0.018, 0.072, 0.088, 0.055],
        segments=18,
    )
    body.data.materials.append(mat_body)
    parts_by_bone.append((body, 'Body'))

    # Iridescent luminous chest breast
    chest = create_organic_tube_mesh(
        'BeijaLuz_Chest',
        [(0, 0.03, -0.02), (0, -0.05, -0.01), (0, -0.12, 0.025)],
        [0.045, 0.068, 0.042],
        segments=16,
    )
    chest.data.materials.append(mat_chest)
    parts_by_bone.append((chest, 'Body'))

    # Expressive Head + delicate curved beak + glowing crest plumes
    bm_h = bmesh.new()
    bmesh.ops.create_icosphere(bm_h, subdivisions=3, radius=1.0)
    for v in bm_h.verts:
        v.co.x *= 0.068
        v.co.y *= 0.076
        v.co.z *= 0.066
    for f in bm_h.faces:
        f.smooth = True
    mh = bpy.data.meshes.new('BeijaLuz_Head')
    bm_h.to_mesh(mh)
    bm_h.free()
    head = bpy.data.objects.new('BeijaLuz_Head', mh)
    head.location = Vector((0, -0.155, 0.085))
    bpy.context.collection.objects.link(head)
    head.data.materials.append(mat_body)
    apply_box_uv(head, 4.0)
    parts_by_bone.append((head, 'Head'))

    beak = create_organic_tube_mesh(
        'BeijaLuz_Beak',
        [(0, -0.215, 0.085), (0, -0.30, 0.082), (0, -0.39, 0.070)],
        [0.014, 0.007, 0.0012],
        segments=10,
    )
    beak.data.materials.append(mat_beak)
    parts_by_bone.append((beak, 'Head'))

    # Expressive luminous eyes with visible dark pupil + specular catchlight from side profile!
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for name_suf, rad, x_off, y_off, z_off, mat in [
            ('Ring', 0.021, 0.0, 0.0, 0.0, mat_eye_ring),
            ('Pupil', 0.0145, 0.010, -0.004, 0.0, mat_eye_dark),
            ('Catch', 0.0045, 0.019, -0.008, 0.006, mat_ribbon),
        ]:
            bm_e = bmesh.new()
            bmesh.ops.create_uvsphere(bm_e, u_segments=14, v_segments=10, radius=rad)
            for f in bm_e.faces:
                f.smooth = True
            me = bpy.data.meshes.new(f'BeijaLuz_Eye_{sname}_{name_suf}')
            bm_e.to_mesh(me)
            bm_e.free()
            eo = bpy.data.objects.new(f'BeijaLuz_Eye_{sname}_{name_suf}', me)
            eo.location = Vector((side * (0.056 + x_off), -0.178 + y_off, 0.098 + z_off))
            bpy.context.collection.objects.link(eo)
            eo.data.materials.append(mat)
            parts_by_bone.append((eo, 'Head'))

    # 5 glowing crown crest plumes
    for k in range(5):
        ang = (k - 2) * 0.22
        plume = make_feather_blade(
            f'BeijaLuz_Crest_{k}',
            [
                (0.015 * math.sin(ang), -0.135, 0.140),
                (0.032 * math.sin(ang), -0.09 + 0.02 * k, 0.195 + 0.015 * (2 - abs(k - 2))),
                (0.045 * math.sin(ang), -0.03 + 0.025 * k, 0.235 + 0.018 * (2 - abs(k - 2))),
            ],
            [0.006, 0.014, 0.003],
            mat_ribbon,
        )
        parts_by_bone.append((plume, 'Head'))

    # Layered sculpted wings (inner + outer feather fan per side)
    for side, sname in [(-1, 'L'), (1, 'R')]:
        for k in range(8):
            frac = k / 7.0
            length = 0.34 - 0.13 * frac
            sweep_y = -0.02 + 0.14 * frac
            z_tip = 0.14 - 0.07 * frac
            pts = [
                (side * 0.055, -0.02 + 0.02 * frac, 0.045),
                (side * (0.055 + length * 0.55), sweep_y * 0.5, 0.045 + z_tip * 0.65),
                (side * (0.055 + length), sweep_y, 0.045 + z_tip),
            ]
            f_obj = make_feather_blade(f'BeijaLuz_Wing_{sname}_{k}', pts, [0.012, 0.026, 0.006], mat_wing if k < 6 else mat_ribbon)
            parts_by_bone.append((f_obj, f'WING_{sname}'))

    # 4 Flowing luminous ribbon tail feathers!
    for k in range(4):
        side_off = (k - 1.5) * 0.032
        curl = (1 if k % 2 == 0 else -1) * 0.055
        pts = [
            (side_off * 0.5, 0.15, 0.005),
            (side_off * 1.4, 0.32, -0.035),
            (side_off * 2.3 + curl * 0.5, 0.52, -0.085 + 0.02 * (k % 2)),
            (side_off * 3.0 + curl, 0.68, -0.035),
            (side_off * 2.6 + curl * 1.4, 0.78, 0.035),
        ]
        rib = make_feather_blade(f'BeijaLuz_TailRibbon_{k}', pts, [0.010, 0.024, 0.020, 0.014, 0.003], mat_ribbon)
        parts_by_bone.append((rib, 'TAIL_SOFT'))

    # 10-Bone Skeleton
    bones = {
        'Root':  ((0, 0, 0),            (0, 0, 0.08),        None),
        'Body':  ((0, 0.05, 0.02),      (0, -0.10, 0.05),    'Root'),
        'Head':  ((0, -0.10, 0.05),     (0, -0.24, 0.09),    'Body'),
        'WingL1':((-0.055, -0.01, 0.045),(-0.20, 0.02, 0.10),'Body'),
        'WingL2':((-0.20, 0.02, 0.10),  (-0.38, 0.06, 0.14), 'WingL1'),
        'WingR1':((0.055, -0.01, 0.045), (0.20, 0.02, 0.10), 'Body'),
        'WingR2':((0.20, 0.02, 0.10),    (0.38, 0.06, 0.14), 'WingR1'),
        'Tail1': ((0, 0.15, 0.005),     (0, 0.36, -0.04),    'Body'),
        'Tail2': ((0, 0.36, -0.04),     (0, 0.58, -0.07),    'Tail1'),
        'Tail3': ((0, 0.58, -0.07),     (0, 0.78, 0.02),     'Tail2'),
    }

    arm = bpy.data.armatures.new('BeijaLuz_Skeleton')
    rig = bpy.data.objects.new('BeijaLuz_Rig', arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bname, (head_p, tail_p, parent) in bones.items():
        eb = arm.edit_bones.new(bname)
        eb.head = Vector(head_p)
        eb.tail = Vector(tail_p)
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
        if tag.startswith('WING_'):
            s = tag[-1]
            obj.vertex_groups.new(name=f'Wing{s}1')
            obj.vertex_groups.new(name=f'Wing{s}2')
            for v in obj.data.vertices:
                ax = abs(v.co.x)
                t = max(0.0, min(1.0, (ax - 0.16) / 0.12))
                obj.vertex_groups[f'Wing{s}1'].add([v.index], 1.0 - t, 'REPLACE')
                obj.vertex_groups[f'Wing{s}2'].add([v.index], t, 'REPLACE')
        elif tag == 'TAIL_SOFT':
            for bn in ('Tail1', 'Tail2', 'Tail3'):
                obj.vertex_groups.new(name=bn)
            for v in obj.data.vertices:
                y = v.co.y
                if y < 0.34:
                    obj.vertex_groups['Tail1'].add([v.index], 1.0, 'REPLACE')
                elif y < 0.56:
                    t = (y - 0.34) / 0.22
                    obj.vertex_groups['Tail1'].add([v.index], 1.0 - t, 'REPLACE')
                    obj.vertex_groups['Tail2'].add([v.index], t, 'REPLACE')
                else:
                    t = max(0.0, min(1.0, (y - 0.56) / 0.22))
                    obj.vertex_groups['Tail2'].add([v.index], 1.0 - t, 'REPLACE')
                    obj.vertex_groups['Tail3'].add([v.index], t, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=tag)
            vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')

    # 6 Fluid Contextual Animations
    rig.animation_data_create()
    pb = rig.pose.bones

    def rec(name, frames, flap_cycles, pitch_body, tail_wave, head_yaw):
        act = bpy.data.actions.new(name)
        rig.animation_data.action = act
        samples = 17
        for s in range(samples):
            t = s / (samples - 1)
            f = 1 + round((frames - 1) * t)
            ph = t * TAU
            flap = math.sin(ph * flap_cycles)
            for b in pb:
                b.rotation_mode = 'XYZ'
                b.rotation_euler = (0, 0, 0)
            pb['Body'].rotation_euler = (pitch_body + 0.08 * math.sin(ph), 0, 0.06 * math.sin(ph))
            pb['Head'].rotation_euler = (-pitch_body * 0.5, head_yaw * math.sin(ph), 0)
            pb['WingL1'].rotation_euler = (0.15 * flap, -0.78 * flap, 0)
            pb['WingL2'].rotation_euler = (0, -0.35 * math.sin(ph * flap_cycles - 0.6), 0)
            pb['WingR1'].rotation_euler = (0.15 * flap, 0.78 * flap, 0)
            pb['WingR2'].rotation_euler = (0, 0.35 * math.sin(ph * flap_cycles - 0.6), 0)
            pb['Tail1'].rotation_euler = (tail_wave * math.sin(ph), 0, 0.14 * math.sin(ph))
            pb['Tail2'].rotation_euler = (tail_wave * 1.3 * math.sin(ph - 0.9), 0, 0.18 * math.sin(ph - 0.9))
            pb['Tail3'].rotation_euler = (tail_wave * 1.5 * math.sin(ph - 1.8), 0, 0.22 * math.sin(ph - 1.8))
            for b in pb:
                b.keyframe_insert(data_path='rotation_euler', frame=f)
        tr = rig.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)
        tr.mute = True

    rec('Hover', 24, 3, 0.12, 0.18, 0.18)
    rec('Dart', 16, 4, -0.28, 0.28, 0.06)
    rec('Alert', 18, 4, 0.22, 0.24, 0.42)
    rec('Guide', 24, 3, -0.14, 0.32, 0.25)
    rec('Celebrate', 28, 4, -0.20, 0.42, 0.35)
    rec('MagicAssist', 24, 5, -0.35, 0.48, 0.12)
    rig.animation_data.action = None

    save_and_export('spirit', save_blend=True, export_animations=True)
    print(f'[SPIRIT V2] Bones: {len(rig.data.bones)} | Clips: {len(rig.animation_data.nla_tracks)}')


if __name__ == '__main__':
    build_spirit()
