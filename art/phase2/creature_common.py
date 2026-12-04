#!/usr/bin/env python3
"""Fundacao Modular — infraestrutura compartilhada para Guardioes NAO-humanoides (Niveis 2-5).

- Esculturas organicas continuas via metaballs -> remesh voxel -> deslocamento procedural -> decimacao.
- UV triplanar deterministico (texturas CC0 Poly Haven tingidas por territorio).
- Rig proprio por criatura + skin por proximidade de segmentos osseos (sem depender de anatomia humana).
- 14 clipes oficiais do contrato de combate (Rest, Awaken, Alert, Move, Windup, AttackMelee, AttackMagic,
  AttackAoE, Defend, Hit, Recover, PhaseChange, Purify, Defeat) gerados por canais semanticos
  (bob, lean, twist, armL/armR, strike, guard, gait, crouch, sink, tilt, flare, spin) mapeados por criatura.
"""
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

TAU = math.tau
ROOT = Path(__file__).resolve().parent.parent.parent
CC0_TEX = ROOT / 'art/phase2/cc0/textures'
TINT_DIR = ROOT / 'art/phase2/textures/l25'
TINT_DIR.mkdir(parents=True, exist_ok=True)

CLIP_NAMES = [
    'Rest', 'Awaken', 'Alert', 'Move', 'Windup', 'AttackMelee', 'AttackMagic',
    'AttackAoE', 'Defend', 'Hit', 'Recover', 'PhaseChange', 'Purify', 'Defeat',
]


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ----------------------------------------------------------------------------- materials

def _tex_path(slug: str, kind: str):
    d = CC0_TEX / slug
    for ext in ('jpg', 'png'):
        p = d / f'{slug}_{kind}_1k.{ext}'
        if p.exists():
            return p
    return None


def tinted_image(slug: str, tint=(1.0, 1.0, 1.0), gain=1.0, size=1024, sat=1.0):
    """Gera (cache) uma copia JPEG tingida do albedo CC0 e devolve a imagem Blender."""
    key = f'{slug}_{int(tint[0]*255):02x}{int(tint[1]*255):02x}{int(tint[2]*255):02x}_{int(gain*100)}_{int(sat*100)}_{size}'
    out = TINT_DIR / f'{key}.jpg'
    if not out.exists():
        src = _tex_path(slug, 'diff')
        img = bpy.data.images.load(str(src))
        if img.size[0] != size:
            img.scale(size, size)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(-1, 4)
        rgb = px[:, :3]
        if sat != 1.0:
            lum = (rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32))[:, None]
            rgb = lum + (rgb - lum) * sat
        rgb = np.clip(rgb * np.array(tint, dtype=np.float32) * gain, 0.0, 1.0)
        px[:, :3] = rgb
        new = bpy.data.images.new(key, w, h)
        new.pixels.foreach_set(px.ravel())
        new.filepath_raw = str(out)
        new.file_format = 'JPEG'
        new.save()
        bpy.data.images.remove(new)
        bpy.data.images.remove(img)
    im = bpy.data.images.load(str(out), check_existing=True)
    im.colorspace_settings.name = 'sRGB'
    return im


def data_image(slug: str, kind: str, size=512):
    p = _tex_path(slug, kind)
    if p is None:
        return None
    key = f'{slug}_{kind}_{size}'
    out = TINT_DIR / f'{key}.jpg'
    if not out.exists():
        img = bpy.data.images.load(str(p))
        img.colorspace_settings.name = 'Non-Color'
        if img.size[0] != size:
            img.scale(size, size)
        img.filepath_raw = str(out)
        img.file_format = 'JPEG'
        img.save()
        bpy.data.images.remove(img)
    im = bpy.data.images.load(str(out), check_existing=True)
    im.colorspace_settings.name = 'Non-Color'
    return im


def pbr(name, base=(0.5, 0.5, 0.5, 1), rough=0.7, met=0.0, emit=None, emit_str=0.0, albedo=None,
        normal=None, roughmap=None, n_str=1.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = base
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = met
    if emit is not None:
        b.inputs['Emission Color'].default_value = emit
        b.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1.0:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    if albedo is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = albedo
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if roughmap is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = roughmap
        nt.links.new(t.outputs['Color'], b.inputs['Roughness'])
    if normal is not None:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = normal
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m


def cc0_mat(name, slug, tint=(1, 1, 1), gain=1.0, sat=1.0, met=0.0, n_str=1.0, emit=None, emit_str=0.0, rough=None):
    al = tinted_image(slug, tint, gain, sat=sat)
    no = data_image(slug, 'nor_gl')
    ro = None if rough is not None else data_image(slug, 'rough')
    return pbr(name, albedo=al, normal=no, roughmap=ro, met=met, n_str=n_str, emit=emit, emit_str=emit_str,
               rough=rough if rough is not None else 0.75)


# ----------------------------------------------------------------------------- geometry

def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def obj_from_bm(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name + '_Mesh')
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    if mat is not None:
        ob.data.materials.append(mat)
    return ob


def metaball_mesh(name, elements, resolution=0.05, threshold=0.6):
    """elements: list of dict(type='BALL'|'ELLIPSOID'|'CAPSULE', co, radius, size=(x,y,z), rot=(euler), neg=False, stiff=2)."""
    mb = bpy.data.metaballs.new(name + '_MB')
    mb.resolution = resolution
    mb.render_resolution = resolution
    mb.threshold = threshold
    for e in elements:
        el = mb.elements.new()
        el.type = e.get('type', 'BALL')
        el.co = Vector(e['co'])
        el.radius = e.get('radius', 0.5)
        el.stiffness = e.get('stiff', 2.0)
        el.use_negative = e.get('neg', False)
        sx, sy, sz = e.get('size', (1.0, 1.0, 1.0))
        el.size_x, el.size_y, el.size_z = sx, sy, sz
        if 'rot' in e:
            el.rotation = Euler(e['rot']).to_quaternion()
    mbo = link(bpy.data.objects.new(name + '_MBObj', mb))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg))
    bpy.data.objects.remove(mbo, do_unlink=True)
    ob = link(bpy.data.objects.new(name, me))
    return ob


def capsule_chain(points, radii, step=0.18, stiff=2.0):
    """Converte uma polilinha em cadeia de metaballs BALL (membros organicos continuos)."""
    els = []
    for i in range(len(points) - 1):
        a, b = Vector(points[i]), Vector(points[i + 1])
        ra, rb = radii[i], radii[i + 1]
        n = max(1, int((b - a).length / step))
        for k in range(n + (1 if i == len(points) - 2 else 0)):
            t = k / n
            els.append({'type': 'BALL', 'co': a.lerp(b, t), 'radius': ra + (rb - ra) * t, 'stiff': stiff})
    return els


def apply_mod(ob, mod):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def remesh(ob, voxel=0.035):
    m = ob.modifiers.new('Remesh', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    m.adaptivity = 0.0
    apply_mod(ob, m)


def displace(ob, strength=0.06, scale=0.35, kind='VORONOI', mid=0.5, seed_off=(0, 0, 0)):
    tex = bpy.data.textures.new(ob.name + '_dispTex', type=kind)
    if kind == 'VORONOI':
        tex.noise_scale = scale
        tex.distance_metric = 'DISTANCE'
        tex.color_mode = 'INTENSITY'
    elif kind == 'CLOUDS':
        tex.noise_scale = scale
        tex.noise_depth = 3
    elif kind == 'MUSGRAVE':
        tex.noise_scale = scale
    m = ob.modifiers.new('Disp', 'DISPLACE')
    m.texture = tex
    m.strength = strength
    m.mid_level = mid
    m.texture_coords = 'LOCAL'
    apply_mod(ob, m)


def smooth(ob, factor=0.5, iters=3):
    m = ob.modifiers.new('Smooth', 'SMOOTH')
    m.factor = factor
    m.iterations = iters
    apply_mod(ob, m)


def decimate(ob, target_faces=18000):
    nf = len(ob.data.polygons)
    if nf <= target_faces:
        return
    m = ob.modifiers.new('Dec', 'DECIMATE')
    m.ratio = max(0.02, target_faces / nf)
    apply_mod(ob, m)


def shade_smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def triplanar_uv(ob, tile=1.2):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            co = lp.vert.co
            if ax == 0:
                u, v = co.y, co.z
            elif ax == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            lp[uvl].uv = (u / tile, v / tile)
    bm.to_mesh(me)
    bm.free()


def assign_material_by_normal(ob, mat_top, threshold=0.62, slot_top=1):
    """Material secundario (neve/musgo/areia) nas faces voltadas para cima."""
    if mat_top.name not in [m.name for m in ob.data.materials if m]:
        ob.data.materials.append(mat_top)
    idx = [m.name for m in ob.data.materials].index(mat_top.name)
    mw = ob.matrix_world.to_3x3()
    for p in ob.data.polygons:
        nz = (mw @ p.normal).normalized().z
        if nz > threshold:
            p.material_index = idx


def tube(bm, uvl, pts, rads, seg=8, smooth_steps=3):
    from guardian_common import add_curved_tube
    add_curved_tube(bm, uvl, pts, rads, seg=seg, smooth_steps=smooth_steps)


def tube_obj(name, pts, rads, mat, seg=8, smooth_steps=3):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    tube(bm, uvl, pts, rads, seg, smooth_steps)
    return obj_from_bm(name, bm, mat)


def crystal_obj(name, loc, sx, sy, sz, mat, rot=(0, 0, 0)):
    from guardian_common import make_faceted_crystal
    ob = make_faceted_crystal(name, loc, sx, sy, sz, mat)
    ob.rotation_euler = rot
    apply_transform(ob)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def ico_obj(name, loc, r, mat, subdiv=2, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(loc)
    return obj_from_bm(name, bm, mat)


def torus_obj(name, loc, R, r, mat, rot=(0, 0, 0), major=48, minor=8):
    bm = bmesh.new()
    rings = []
    for i in range(major):
        a = TAU * i / major
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        ring = []
        for j in range(minor):
            b = TAU * j / minor
            d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * r
            ring.append(bm.verts.new(c + d))
        rings.append(ring)
    for i in range(major):
        for j in range(minor):
            a0, a1 = rings[i], rings[(i + 1) % major]
            bm.faces.new((a0[j], a1[j], a1[(j + 1) % minor], a0[(j + 1) % minor]))
    ob = obj_from_bm(name, bm, mat)
    ob.rotation_euler = rot
    ob.location = loc
    apply_transform(ob)
    return ob


def apply_transform(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def join(objs, name):
    objs = [o for o in objs if o is not None]
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def organic_body(name, elements, mat, voxel=0.035, disp=(0.05, 0.4, 'VORONOI'), disp2=None, faces=20000,
                 tile=1.1, res=0.06, smooth_iters=2):
    ob = metaball_mesh(name, elements, resolution=res)
    remesh(ob, voxel)
    if disp:
        displace(ob, disp[0], disp[1], disp[2])
    if disp2:
        displace(ob, disp2[0], disp2[1], disp2[2])
    if smooth_iters:
        smooth(ob, 0.45, smooth_iters)
    decimate(ob, faces)
    shade_smooth(ob)
    triplanar_uv(ob, tile)
    ob.data.materials.append(mat)
    return ob


# ----------------------------------------------------------------------------- rig & skin

def build_armature(name, specs):
    """specs: list of (bone, head, tail, parent or None)."""
    ad = bpy.data.armatures.new(name + '_Arm')
    arm = link(bpy.data.objects.new(name, ad))
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.selected_objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, h, t, par in specs:
        b = ad.edit_bones.new(bn)
        b.head = Vector(h)
        b.tail = Vector(t)
        b.roll = 0.0
        eb[bn] = b
    for bn, h, t, par in specs:
        if par:
            eb[bn].parent = eb[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def attach_rigid(ob, arm, bone):
    ob.vertex_groups.clear()
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    ob.parent = arm
    md = ob.modifiers.new('Armature', 'ARMATURE')
    md.object = arm


def _seg_dist(p, a, b):
    ab = b - a
    L2 = ab.length_squared
    if L2 < 1e-9:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / L2))
    return (p - (a + ab * t)).length


def skin_proximity(ob, arm, bones=None, power=5.0, max_inf=3):
    ob.vertex_groups.clear()
    bl = [b for b in arm.data.bones if bones is None or b.name in bones]
    segs = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in bl]
    groups = {n: ob.vertex_groups.new(name=n) for n, _, _ in segs}
    mw = ob.matrix_world
    for v in ob.data.vertices:
        p = mw @ v.co
        ds = sorted(((_seg_dist(p, a, b), n) for n, a, b in segs))[:max_inf]
        ws = [1.0 / max(1e-3, d) ** power for d, _ in ds]
        s = sum(ws)
        for (d, n), w in zip(ds, ws):
            if w / s > 0.02:
                groups[n].add([v.index], w / s, 'REPLACE')
    ob.parent = arm
    md = ob.modifiers.new('Armature', 'ARMATURE')
    md.object = arm


# ----------------------------------------------------------------------------- animation channels

def clip_channels(name, t):
    s = math.sin
    pi = math.pi
    c = dict(bob=0.0, lean=0.0, twist=0.0, look=0.0, nod=0.0, armL=0.0, armR=0.0, strike=0.0, spread=0.0,
             guard=0.0, gait=0.0, gaitAmp=0.0, crouch=0.0, sink=0.0, tilt=0.0, flare=0.35, spin=t * TAU)
    if name == 'Rest':
        c.update(bob=0.035 * s(t * TAU), nod=0.04 * s(t * TAU), armL=0.05 * s(t * TAU), armR=0.05 * s(t * TAU + 0.6))
    elif name == 'Awaken':
        c.update(crouch=1.0 - t, nod=0.35 * (1 - t), flare=t, armL=0.6 * s(t * pi), armR=0.6 * s(t * pi), bob=0.05 * s(t * pi))
    elif name == 'Alert':
        c.update(lean=0.10, look=0.30 * s(t * TAU), guard=0.35, bob=0.02 * s(t * TAU * 2), flare=0.6)
    elif name == 'Move':
        c.update(gait=t, gaitAmp=1.0, bob=0.07 * abs(s(t * TAU)), lean=0.10, twist=0.06 * s(t * TAU))
    elif name == 'Windup':
        c.update(armR=1.3 * t, twist=-0.32 * t, lean=-0.16 * t, flare=0.35 + 0.65 * t, crouch=0.2 * t)
    elif name == 'AttackMelee':
        k = s(t * pi)
        c.update(armR=1.3 - 1.7 * s(t * pi * 0.85), strike=k, twist=-0.32 + 0.70 * k, lean=0.30 * k, flare=1.0)
    elif name == 'AttackMagic':
        k = s(t * pi)
        c.update(armL=1.05 * k, armR=1.05 * k, spread=0.6 * k, lean=-0.22 * k, nod=-0.28 * k, flare=1.0, bob=0.12 * k)
    elif name == 'AttackAoE':
        up = max(0.0, 1.0 - t / 0.38)
        down = max(0.0, (t - 0.38) / 0.62)
        slam = max(0.0, s((t - 0.35) * pi * 1.4))
        c.update(armL=1.35 * (1 - down) - 0.3 * down, armR=1.35 * (1 - down) - 0.3 * down, lean=-0.22 * up + 0.42 * down,
                 crouch=0.55 * slam, sink=0.1 * slam, flare=1.0)
    elif name == 'Defend':
        c.update(guard=1.0, lean=0.16, crouch=0.30, flare=0.8)
    elif name == 'Hit':
        k = s(t * pi)
        c.update(lean=-0.30 * k, tilt=0.20 * k, nod=-0.22 * k, look=-0.15 * k)
    elif name == 'Recover':
        c.update(crouch=0.6, nod=0.32, bob=0.03 * s(t * TAU), lean=0.18, flare=0.2)
    elif name == 'PhaseChange':
        k = s(t * pi)
        c.update(lean=-0.32 * k, nod=-0.38 * k, spread=1.0 * k, armL=1.1 * k, armR=1.1 * k, flare=1.0, bob=0.15 * k)
    elif name == 'Purify':
        c.update(sink=0.40 * t, lean=0.26 * t, nod=0.26 * t, flare=0.35 * (1 - t), crouch=0.5 * t)
    elif name == 'Defeat':
        c.update(sink=0.75 * t, tilt=0.50 * t, lean=0.40 * t, crouch=t, flare=0.0)
    return c


CLIP_FRAMES = {'Rest': 24, 'Awaken': 28, 'Alert': 24, 'Move': 28, 'Windup': 20, 'AttackMelee': 22, 'AttackMagic': 24,
               'AttackAoE': 26, 'Defend': 20, 'Hit': 16, 'Recover': 24, 'PhaseChange': 28, 'Purify': 28, 'Defeat': 24}


class Poser:
    """Rotacoes em eixos do ARMATURE (X = inclinar p/ frente quando osso aponta p/ cima; Z = guinada; Y = rolagem)."""

    def __init__(self, arm):
        self.arm = arm
        self.rest = {b.name: b.matrix_local.to_quaternion() for b in arm.data.bones}

    def rot(self, name, rx=0.0, ry=0.0, rz=0.0):
        pb = self.arm.pose.bones.get(name)
        if pb is None:
            return
        q = Euler((rx, ry, rz), 'XYZ').to_quaternion()
        r = self.rest[name]
        pb.rotation_quaternion = r.inverted() @ q @ r

    def move(self, name, x=0.0, y=0.0, z=0.0):
        pb = self.arm.pose.bones.get(name)
        if pb is None:
            return
        pb.location = self.rest[name].inverted() @ Vector((x, y, z))


def bake_clips(arm, mapper):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    poser = Poser(arm)
    arm.animation_data_create()
    for name in CLIP_NAMES:
        frames = CLIP_FRAMES[name]
        act = bpy.data.actions.new(name)
        arm.animation_data.action = act
        for f in range(frames + 1):
            t = f / frames
            for pb in arm.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_quaternion = (1, 0, 0, 0)
            mapper(poser, clip_channels(name, t), t, name)
            for pb in arm.pose.bones:
                pb.keyframe_insert('location', frame=f + 1)
                pb.keyframe_insert('rotation_quaternion', frame=f + 1)
        tr = arm.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)
    arm.animation_data.action = bpy.data.actions['Rest']
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode='OBJECT')


def export_glb(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format='GLB',
        export_materials='EXPORT',
        export_animations=True,
        export_nla_strips=True,
        export_image_format='JPEG',
        export_jpeg_quality=84,
        export_yup=True,
        export_apply=False,
    )


def stats(arm_or_none=None):
    tris = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            mins = Vector((min(mins.x, p.x), min(mins.y, p.y), min(mins.z, p.z)))
            maxs = Vector((max(maxs.x, p.x), max(maxs.y, p.y), max(maxs.z, p.z)))
    return tris, tuple(round(x, 2) for x in mins), tuple(round(x, 2) for x in maxs)
