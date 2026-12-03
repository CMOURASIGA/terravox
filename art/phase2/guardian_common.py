#!/usr/bin/env python3
"""Shared sculptural Guardian rig, MPFB2 CC0 anatomical loader, Catmull-Rom curve builder,
14 official Guardian animations, and Cycles 4-view studio renderer for Phase 2 Guardians.
Each territory Guardian builds 100% unique silhouette, armor, crown, mask, materials, and textures!
"""
import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

TAU = math.tau
MPFB_DATA = Path('/home/antigravity/.cache/mpfb2/repo/src/mpfb/data')
MH_EYES_DIR = Path('/home/antigravity/.cache/mpfb2/mh_assets/makehuman/data/eyes/high-poly')


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def parse_obj_with_groups(path: Path):
    verts, uvs, groups = [], [], {}
    cur_group = 'default'
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('v '):
                p = line.split()
                verts.append([float(p[1]), float(p[2]), float(p[3])])
            elif line.startswith('vt '):
                p = line.split()
                uvs.append((float(p[1]), float(p[2])))
            elif line.startswith('g '):
                cur_group = line[2:].strip()
                groups.setdefault(cur_group, [])
            elif line.startswith('f '):
                parts = line.split()[1:]
                vi, ui = [], []
                for tok in parts:
                    sp = tok.split('/')
                    vi.append(int(sp[0]) - 1)
                    ui.append(int(sp[1]) - 1 if len(sp) > 1 and sp[1] else -1)
                groups.setdefault(cur_group, []).append((vi, ui))
    return verts, uvs, groups


def apply_mh_target(verts, rel_path: str, weight: float):
    tpath = MPFB_DATA / 'targets' / rel_path
    if not tpath.exists():
        return
    with open(tpath, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#'):
                continue
            p = s.split()
            if len(p) < 4:
                continue
            idx = int(p[0])
            if 0 <= idx < len(verts):
                verts[idx][0] += float(p[1]) * weight
                verts[idx][1] += float(p[2]) * weight
                verts[idx][2] += float(p[3]) * weight


def mh_to_blender(v, scale: float, z_shift: float) -> Vector:
    return Vector((v[0] * 0.1 * scale, -v[2] * 0.1 * scale, v[1] * 0.1 * scale + z_shift))


def create_mesh_from_groups(name, verts_bl, uvs, groups, group_names):
    used, new_verts, faces, face_uvs, old_to_new = {}, [], [], [], {}
    for gname in group_names:
        for v_idx, uv_idx in groups.get(gname, []):
            mapped = []
            for vi in v_idx:
                if vi not in used:
                    used[vi] = len(new_verts)
                    old_to_new[vi] = used[vi]
                    new_verts.append(verts_bl[vi])
                mapped.append(used[vi])
            faces.append(mapped)
            face_uvs.append([(uvs[ui][0], uvs[ui][1]) if 0 <= ui < len(uvs) else (0.0, 0.0) for ui in uv_idx])
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(new_verts, [], faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name='UVMap')
    for poly, fuv in zip(mesh.polygons, face_uvs):
        for loop_idx, uv_co in zip(poly.loop_indices, fuv):
            uv_layer.data[loop_idx].uv = uv_co
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj, old_to_new


def load_fitted_mhclo_eyes(verts_bl, mat_eyes):
    mhclo = MH_EYES_DIR / 'high-poly.mhclo'
    obj_p = MH_EYES_DIR / 'high-poly.obj'
    _, e_uvs, e_groups = parse_obj_with_groups(obj_p)
    fitted = []
    in_verts = False
    with open(mhclo, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if s == 'verts 0':
                in_verts = True
                continue
            if not in_verts or not s or s.startswith('#'):
                continue
            parts = s.split()
            if len(parts) == 1:
                fitted.append(verts_bl[int(parts[0])].copy())
            elif len(parts) >= 9:
                v0, v1, v2 = int(parts[0]), int(parts[1]), int(parts[2])
                w0, w1, w2 = float(parts[3]), float(parts[4]), float(parts[5])
                ox, oy, oz = float(parts[6]), float(parts[7]), float(parts[8])
                p = verts_bl[v0] * w0 + verts_bl[v1] * w1 + verts_bl[v2] * w2
                fitted.append(p + Vector((ox, -oz, oy)) * 0.21)
    kept_groups = [g for g in e_groups if 'cornea' not in g.lower()] or list(e_groups.keys())
    eye_obj, _ = create_mesh_from_groups('Guardian_EyesMask', fitted, e_uvs, e_groups, kept_groups)
    eye_obj.data.materials.append(mat_eyes)
    return eye_obj


def compute_joint_centers(verts_bl, groups):
    joints = {}
    for gname, flist in groups.items():
        if not gname.startswith('joint-'):
            continue
        idxs = set()
        for vi, _ in flist:
            idxs.update(vi)
        if idxs:
            c = Vector((0, 0, 0))
            for vi in idxs:
                c += verts_bl[vi]
            joints[gname] = c / len(idxs)
    return joints


def load_sculpted_mpfb_base(morphs, target_height: float, body_name='Guardian_Body'):
    """Loads MPFB2 CC0 base.obj, applies custom morphs, scales to target_height, returns body_obj, verts_bl, joints, old_to_new."""
    raw_verts, uvs, groups = parse_obj_with_groups(MPFB_DATA / '3dobjs/base.obj')
    for rel, w in morphs:
        apply_mh_target(raw_verts, rel, w)

    body_groups = [g for g in groups if not g.startswith('joint-') and 'helper' not in g.lower() and 'tights' not in g.lower() and 'skirt' not in g.lower() and 'hair' not in g.lower() and 'genital' not in g.lower()]
    ys = [raw_verts[vi][1] for g in body_groups for fvi, _ in groups[g] for vi in fvi]
    min_y, max_y = min(ys), max(ys)
    h_raw = (max_y - min_y) * 0.1
    scale = target_height / h_raw
    z_shift = -min_y * 0.1 * scale
    verts_bl = [mh_to_blender(v, scale, z_shift) for v in raw_verts]
    joints = compute_joint_centers(verts_bl, groups)
    body_obj, old_to_new = create_mesh_from_groups(body_name, verts_bl, uvs, groups, body_groups)
    return body_obj, verts_bl, joints, old_to_new, scale, z_shift


def build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift, rig_name='Guardian_Rig'):
    rig_def = json.loads((MPFB_DATA / 'rigs/standard/rig.game_engine.json').read_text(encoding='utf-8'))
    w_def = json.loads((MPFB_DATA / 'rigs/standard/weights.game_engine.json').read_text(encoding='utf-8'))
    weights_map = w_def.get('weights', w_def)

    arm_data = bpy.data.armatures.new(rig_name + '_Arm')
    arm_obj = bpy.data.objects.new(rig_name, arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')

    def resolve_pt(spec):
        cname = spec.get('cube_name')
        if cname and cname in joints:
            return joints[cname].copy()
        dp = spec['default_position']
        return Vector((dp[0] * scale, dp[1] * scale, dp[2] * scale + z_shift))

    ebones = {}
    for bname, info in rig_def.items():
        eb = arm_data.edit_bones.new(bname)
        head = resolve_pt(info['head'])
        tail = resolve_pt(info['tail'])
        if (tail - head).length < 0.01:
            tail = head + Vector((0, 0, 0.05))
        eb.head = head
        eb.tail = tail
        eb.roll = float(info.get('roll', 0.0))
        ebones[bname] = eb

    for bname, info in rig_def.items():
        par = info.get('parent', '')
        if par and par in ebones:
            ebones[bname].parent = ebones[par]
    bpy.ops.object.mode_set(mode='OBJECT')

    body_obj.vertex_groups.clear()
    for bname in rig_def.keys():
        vg = body_obj.vertex_groups.new(name=bname)
        for pair in weights_map.get(bname, []):
            old_vi, wt = int(pair[0]), float(pair[1])
            if old_vi in old_to_new and wt > 1e-4:
                vg.add([old_to_new[old_vi]], wt, 'REPLACE')

    body_obj.parent = arm_obj
    mod = body_obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj
    return arm_obj


def attach_to_bone(obj, arm, bone_name: str):
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    obj.parent = arm
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm


def transfer_skin_weights(obj, body_obj, arm):
    obj.vertex_groups.clear()
    for vg in body_obj.vertex_groups:
        obj.vertex_groups.new(name=vg.name)
    dt = obj.modifiers.new('TransferWeights', 'DATA_TRANSFER')
    dt.object = body_obj
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier='TransferWeights')
    obj.parent = arm
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm


def subdivide_catmull_rom(pts, rads, steps=4):
    pts = [Vector(p) for p in pts]
    rads = [float(r) for r in rads]
    if len(pts) < 3:
        return pts, rads
    out_p, out_r = [], []
    n = len(pts)
    for i in range(n - 1):
        p0, p1 = pts[max(0, i - 1)], pts[i]
        p2, p3 = pts[i + 1], pts[min(n - 1, i + 2)]
        r1, r2 = rads[i], rads[i + 1]
        for s in range(steps):
            t = s / float(steps)
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out_p.append(p)
            out_r.append(r1 + (r2 - r1) * t)
    out_p.append(pts[-1].copy())
    out_r.append(rads[-1])
    return out_p, out_r


def add_curved_tube(bm, uv_l, pts, rads, seg=8, ridge=0.0, twist=0.0, smooth_steps=4, flat_aspect=1.0):
    pts, rads = subdivide_catmull_rom(pts, rads, steps=smooth_steps)
    n = len(pts)
    rings = []
    acc = 0.0
    prev_n1 = None
    for i, (p, r) in enumerate(zip(pts, rads)):
        if i > 0:
            acc += (p - pts[i - 1]).length
        tan = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        if prev_n1 is None:
            ref = Vector((1, 0, 0)) if abs(tan.x) < 0.85 else Vector((0, 0, 1))
            n1 = tan.cross(ref).normalized()
        else:
            n1 = prev_n1 - tan * prev_n1.dot(tan)
            if n1.length < 1e-4:
                n1 = tan.cross(Vector((0, 1, 0)))
            n1.normalize()
        prev_n1 = n1
        n2 = tan.cross(n1).normalized()
        tf = i / max(1, n - 1)
        ring = []
        for j in range(seg):
            a = TAU * j / seg + twist * tf
            rr = max(0.004, r * (1.0 + ridge * math.sin(a * 4.0 + tf * 6.0)))
            ring.append(bm.verts.new(p + (n1 * math.cos(a) * flat_aspect + n2 * math.sin(a)) * rr))
        rings.append((ring, acc * 1.4))
    for i in range(n - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(j / seg, v0), ((j + 1) / seg, v0), ((j + 1) / seg, v1), (j / seg, v1)]):
                lp[uv_l].uv = uv
    tip_end = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * (rads[-1] * 0.5))
    for j in range(seg):
        jn = (j + 1) % seg
        f = bm.faces.new((rings[-1][0][j], rings[-1][0][jn], tip_end))
        f.smooth = True
        for lp in f.loops:
            lp[uv_l].uv = (0.5, 1.0)


def make_faceted_crystal(name, loc, sx, sy, sz, mat):
    bm = bmesh.new()
    top = bm.verts.new(Vector((0, 0, sz)))
    bot = bm.verts.new(Vector((0, 0, -sz)))
    ru = [bm.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.80, math.sin(TAU * i / 6) * sy * 0.80, sz * 0.36))) for i in range(6)]
    rm = [bm.verts.new(Vector((math.cos(TAU * (i + 0.5) / 6) * sx, math.sin(TAU * (i + 0.5) / 6) * sy, 0.0))) for i in range(6)]
    rd = [bm.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.76, math.sin(TAU * i / 6) * sy * 0.76, -sz * 0.38))) for i in range(6)]
    for i in range(6):
        ni = (i + 1) % 6
        bm.faces.new((ru[i], ru[ni], top))
        bm.faces.new((rm[i], ru[ni], ru[i]))
        bm.faces.new((rm[i], rm[ni], ru[ni]))
        bm.faces.new((rd[i], rm[i], rd[ni]))
        bm.faces.new((rm[i], rm[ni], rd[ni]))
        bm.faces.new((rd[ni], rd[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name + '_Mesh')
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new(name, m)
    ob.location = Vector(loc)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def bake_14_guardian_animations(arm, stance_style='sentinel'):
    """Bakes all 14 official Guardian combat & state animations with verified MPFB2 game_engine axes."""
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'

    def set_rot(pbs, name, rx=0.0, ry=0.0, rz=0.0):
        if name in pbs:
            pbs[name].rotation_euler = (rx, ry, rz)

    def set_loc(pbs, name, x=0.0, y=0.0, z=0.0):
        if name in pbs:
            pbs[name].location = (x, y, z)

    def relax_arms(pbs):
        if stance_style == 'regal':  # Egypt Sphinx: proud royal guardian stance, slightly wider elbows
            set_rot(pbs, 'upperarm_l', 0.16, 0.0, -0.78)
            set_rot(pbs, 'upperarm_r', 0.16, 0.0, 0.78)
            set_rot(pbs, 'lowerarm_l', 0.42, 0.0, -0.18)
            set_rot(pbs, 'lowerarm_r', 0.42, 0.0, 0.18)
        elif stance_style == 'martial':  # Japan Wind Kami: martial poise, ready arms
            set_rot(pbs, 'upperarm_l', 0.22, 0.0, -0.68)
            set_rot(pbs, 'upperarm_r', 0.26, 0.0, 0.64)
            set_rot(pbs, 'lowerarm_l', 0.48, 0.0, -0.22)
            set_rot(pbs, 'lowerarm_r', 0.56, 0.0, 0.22)
        else:  # Mexico Sun Colossus: commanding wide sentinel stance
            set_rot(pbs, 'upperarm_l', 0.14, 0.0, -0.72)
            set_rot(pbs, 'upperarm_r', 0.14, 0.0, 0.72)
            set_rot(pbs, 'lowerarm_l', 0.34, 0.0, -0.14)
            set_rot(pbs, 'lowerarm_r', 0.34, 0.0, 0.14)
        for pref in ('index', 'middle', 'ring', 'pinky'):
            for side_s in ('l', 'r'):
                set_rot(pbs, f'{pref}_01_{side_s}', 0.44, 0.0, 0.0)
                set_rot(pbs, f'{pref}_02_{side_s}', 0.48, 0.0, 0.0)

    def bake(name, frames, fn):
        act = bpy.data.actions.new(name)
        arm.animation_data_create()
        arm.animation_data.action = act
        for f in range(frames + 1):
            t = f / frames
            bpy.context.scene.frame_set(f + 1)
            for pb in arm.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_euler = (0, 0, 0)
            relax_arms(arm.pose.bones)
            fn(arm.pose.bones, t)
            for pb in arm.pose.bones:
                pb.keyframe_insert(data_path='location', frame=f + 1)
                pb.keyframe_insert(data_path='rotation_euler', frame=f + 1)
        tr = arm.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)

    bake('Rest', 24, lambda p, t: (
        set_rot(p, 'spine_02', 0.04 + 0.03 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'head', 0.05 + 0.03 * math.sin(t * TAU), 0.04 * math.cos(t * TAU), 0),
    ))
    bake('Awaken', 28, lambda p, t: (
        set_rot(p, 'spine_01', 0.26 * (1 - t), 0, 0),
        set_rot(p, 'head', 0.26 * (1 - t) - 0.15 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 0.55 * math.sin(t * math.pi), 0.0, -0.72 + 0.42 * math.sin(t * math.pi)),
        set_rot(p, 'upperarm_r', 0.14 + 0.55 * math.sin(t * math.pi), 0.0, 0.72 - 0.42 * math.sin(t * math.pi)),
    ))
    bake('Alert', 24, lambda p, t: (
        set_rot(p, 'spine_02', 0.08 + 0.04 * math.sin(t * TAU), 0.05 * math.sin(t * TAU), 0),
        set_rot(p, 'head', -0.04, 0.08 * math.sin(t * TAU), 0),
        set_rot(p, 'upperarm_l', 0.28, 0.0, -0.60),
        set_rot(p, 'upperarm_r', 0.28, 0.0, 0.60),
    ))
    bake('Move', 28, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, 0.08 * abs(math.sin(t * TAU))),
        set_rot(p, 'thigh_l', 0.36 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'thigh_r', -0.36 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'calf_l', 0.30 * max(0.0, math.sin(t * TAU)), 0, 0),
        set_rot(p, 'calf_r', 0.30 * max(0.0, -math.sin(t * TAU)), 0, 0),
        set_rot(p, 'spine_02', 0.09, -0.09 * math.sin(t * TAU), 0),
        set_rot(p, 'upperarm_l', 0.14 - 0.32 * math.sin(t * TAU), 0.0, -0.70),
        set_rot(p, 'upperarm_r', 0.14 + 0.32 * math.sin(t * TAU), 0.0, 0.70),
    ))
    bake('Windup', 20, lambda p, t: (
        set_rot(p, 'spine_02', -0.20 * t, -0.22 * t, 0),
        set_rot(p, 'upperarm_r', 0.14 + 1.15 * t, 0.0, 0.74 - 0.52 * t),
        set_rot(p, 'lowerarm_r', 0.65 * t, 0, 0.25 * t),
    ))
    bake('AttackMelee', 22, lambda p, t: (
        set_rot(p, 'spine_02', -0.18 + 0.46 * math.sin(t * math.pi), -0.20 + 0.50 * math.sin(t * math.pi), 0),
        set_rot(p, 'upperarm_r', 1.20 - 1.65 * math.sin(t * math.pi * 0.85), 0.0, 0.38),
    ))
    bake('AttackMagic', 24, lambda p, t: (
        set_rot(p, 'spine_02', -0.18 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'head', -0.20 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 0.92 * math.sin(t * math.pi), 0.0, -0.72 + 0.52 * math.sin(t * math.pi)),
        set_rot(p, 'upperarm_r', 0.14 + 0.92 * math.sin(t * math.pi), 0.0, 0.72 - 0.52 * math.sin(t * math.pi)),
    ))
    bake('AttackAoE', 26, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.26 * max(0.0, math.sin((t - 0.35) * math.pi * 1.4))),
        set_rot(p, 'spine_02', -0.22 * (1 - t) + 0.42 * max(0.0, t - 0.35), 0, 0),
        set_rot(p, 'upperarm_l', 1.25 - 1.75 * max(0.0, (t - 0.35) / 0.65), 0.0, -0.45),
        set_rot(p, 'upperarm_r', 1.25 - 1.75 * max(0.0, (t - 0.35) / 0.65), 0.0, 0.45),
    ))
    bake('Defend', 20, lambda p, t: (
        set_rot(p, 'spine_02', 0.14, 0, 0),
        set_rot(p, 'upperarm_l', 0.72, 0.0, -0.35),
        set_rot(p, 'upperarm_r', 0.72, 0.0, 0.35),
        set_rot(p, 'lowerarm_l', 0.85, 0, -0.35),
        set_rot(p, 'lowerarm_r', 0.85, 0, 0.35),
    ))
    bake('Hit', 16, lambda p, t: (
        set_rot(p, 'spine_02', -0.26 * math.sin(t * math.pi), 0.20 * math.sin(t * math.pi), 0),
        set_rot(p, 'head', -0.22 * math.sin(t * math.pi), -0.16 * math.sin(t * math.pi), 0),
    ))
    bake('Recover', 24, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.20),
        set_rot(p, 'spine_02', 0.26 + 0.05 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'head', 0.24, 0.10 * math.sin(t * TAU), 0),
    ))
    bake('PhaseChange', 28, lambda p, t: (
        set_rot(p, 'spine_02', -0.26 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'head', -0.30 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 1.05 * math.sin(t * math.pi), 0.0, -0.30),
        set_rot(p, 'upperarm_r', 0.14 + 1.05 * math.sin(t * math.pi), 0.0, 0.30),
    ))
    bake('Purify', 28, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.38 * t),
        set_rot(p, 'spine_02', 0.20 * t, 0, 0),
        set_rot(p, 'head', 0.22 * t, 0, 0),
    ))
    bake('Defeat', 24, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.72 * t),
        set_rot(p, 'pelvis', 0.48 * t, 0, 0),
        set_rot(p, 'spine_02', 0.36 * t, 0, 0),
    ))

    arm.animation_data.action = bpy.data.actions['Rest']
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode='OBJECT')


def make_pbr_mat(name, al=None, no=None, ro=None, em=None, base=(0.4, 0.3, 0.2, 1), rough=0.72, met=0.05, em_col=(0, 0, 0, 1), em_str=0.0, coat=0.0, n_str=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = met
    bsdf.inputs['Emission Color'].default_value = em_col
    bsdf.inputs['Emission Strength'].default_value = em_str
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    if al:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = al
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    if ro:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = ro
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
    if no:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = no
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if em:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = em
        nt.links.new(t.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = max(em_str, 0.85)
    return m


def load_packed_image(path: Path, cs='sRGB'):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = cs
    try:
        im.pack()
    except Exception:
        pass
    return im


def render_guardian_studio(arm, joints, out_dir: Path, prefix: str, bg_color=(0.04, 0.08, 0.09, 1.0), rim_color=(1.0, 0.85, 0.45)):
    out_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 38
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.25

    world = bpy.data.worlds.new(f'{prefix}_World')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = bg_color
    bg.inputs['Strength'].default_value = 0.80

    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy, ld.size, ld.color = energy, size, color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lo)
        return lo

    lights = [
        add_light('Key', (-3.4, -4.6, 5.2), (52, 0, -35), 460, 2.8, (1.0, 0.94, 0.84)),
        add_light('Fill', (4.2, -2.8, 3.0), (68, 0, 56), 190, 3.8, (0.65, 0.85, 0.92)),
        add_light('Rim', (0.0, 5.0, 5.2), (116, 0, 180), 420, 3.2, rim_color),
    ]

    cam_d = bpy.data.cameras.new('StudioCam')
    cam = bpy.data.objects.new('StudioCam', cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def look_at(obj, target):
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    hz = joints['joint-head'].z
    cz = joints['joint-spine-3'].z
    bpy.context.view_layer.objects.active = arm
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    arm.animation_data.action = bpy.data.actions['Rest']
    scene.frame_set(1)
    bpy.context.view_layer.update()

    views = [
        (f'01-{prefix}-front.jpg', (0.0, -3.5, hz + 0.14), (0.0, 0.0, hz - 0.14), 54),
        (f'02-{prefix}-3q.jpg', (-3.1, -3.5, hz + 0.08), (0.0, 0.0, cz + 0.36), 48),
        (f'03-{prefix}-profile.jpg', (4.2, 0.0, hz + 0.08), (0.0, 0.0, hz - 0.08), 50),
        (f'04-{prefix}-fullbody.jpg', (-2.1, -7.0, 2.50), (0.0, 0.0, 2.20), 42),
    ]
    for fname, loc, tgt, lens in views:
        cam.location = Vector(loc)
        cam_d.lens = lens
        look_at(cam, tgt)
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)

    for tr in arm.animation_data.nla_tracks:
        tr.mute = False
    for o in lights + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)
