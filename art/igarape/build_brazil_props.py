"""Blender 4.0+: blender -b -P art/igarape/build_brazil_props.py (run at repository root).
Original TerraVox 3D assets for Floresta do Brasil:
  - public/assets/forest-v2/guardian.glb  (Guardião das Raízes - rigged & animated)
  - public/assets/forest-v2/shrine.glb    (Marco do Saber - animated checkpoint shrine)
  - public/assets/forest-v2/relic.glb     (Semente de Luz - animated collectible relic)

Coordinates: Blender +X right, +Y forward/portal, +Z up (meters). Exported as glTF +Y up.
"""
import bpy
import math
import random
import sys
from math import cos, pi, sin
from pathlib import Path
from mathutils import Vector

OUT = Path.cwd() / 'public/assets/forest-v2'
TAU = 2.0 * pi


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def linear(hex_color: str):
    rgb = [int(hex_color[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb) + (1.0,)


class Surface:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.colors = []
        self.groups = {}

    def ring_mesh(self, rings, color, bone=None, close=True):
        start = len(self.vertices)
        n = len(rings[0])
        for ring in rings:
            self.vertices.extend(ring)
        col = linear(color)
        self.colors.extend([col] * (n * len(rings)))
        if bone:
            self.groups.setdefault(bone, []).extend(range(start, len(self.vertices)))
        for j in range(len(rings) - 1):
            for i in range(n):
                a = start + j * n + i
                b = start + j * n + (i + 1) % n
                self.faces.append((a, b, b + n, a + n))
        if close:
            self.faces.append(tuple(reversed(range(start, start + n))))
            self.faces.append(tuple(range(len(self.vertices) - n, len(self.vertices))))

    def tube(self, points, radii, color, n=10, bone=None):
        rings = []
        pts = [Vector(p) for p in points]
        for j, (p, r) in enumerate(zip(pts, radii)):
            axis = (pts[min(j + 1, len(pts) - 1)] - pts[max(0, j - 1)]).normalized()
            if axis.length < 1e-5:
                axis = Vector((0, 0, 1))
            ref = Vector((0, 1, 0)) if abs(axis.y) < 0.92 else Vector((1, 0, 0))
            u = axis.cross(ref).normalized()
            v = axis.cross(u)
            rings.append([p + r * (u * cos(TAU * i / n) + v * sin(TAU * i / n)) for i in range(n)])
        self.ring_mesh(rings, color, bone)

    def bulb(self, center, size, color, bone=None, n=14, lat_steps=8, twist=0.0):
        x, y, z = center
        a, b, c = size
        rings = []
        for j in range(lat_steps):
            lat = -pi * 0.495 + pi * 0.99 * j / (lat_steps - 1)
            rings.append([
                (
                    x + a * cos(lat) * cos(TAU * i / n + twist * lat),
                    y + b * cos(lat) * sin(TAU * i / n + twist * lat),
                    z + c * sin(lat),
                )
                for i in range(n)
            ])
        self.ring_mesh(rings, color, bone)

    def crystal(self, center, radius, height, color, bone=None, sides=6):
        cx, cy, cz = center
        half = height * 0.5
        rings = [
            [(cx + 0.002 * cos(TAU * i / sides), cy + 0.002 * sin(TAU * i / sides), cz - half) for i in range(sides)],
            [(cx + radius * 0.72 * cos(TAU * i / sides), cy + radius * 0.72 * sin(TAU * i / sides), cz - half * 0.35) for i in range(sides)],
            [(cx + radius * cos(TAU * i / sides + pi / sides * 0.2), cy + radius * sin(TAU * i / sides + pi / sides * 0.2), cz + half * 0.15) for i in range(sides)],
            [(cx + 0.002 * cos(TAU * i / sides), cy + 0.002 * sin(TAU * i / sides), cz + half) for i in range(sides)],
        ]
        self.ring_mesh(rings, color, bone, close=False)

    def torus(self, center, major_r, minor_r, color, bone=None, seg_u=28, seg_v=8, tilt_x=0.0):
        cx, cy, cz = center
        start = len(self.vertices)
        col = linear(color)
        for i in range(seg_u):
            u = TAU * i / seg_u
            cu, su = cos(u), sin(u)
            for j in range(seg_v):
                v = TAU * j / seg_v
                cv, sv = cos(v), sin(v)
                lx = (major_r + minor_r * cv) * cu
                ly = (major_r + minor_r * cv) * su
                lz = minor_r * sv
                # tilt around X
                ry = ly * cos(tilt_x) - lz * sin(tilt_x)
                rz = ly * sin(tilt_x) + lz * cos(tilt_x)
                self.vertices.append((cx + lx, cy + ry, cz + rz))
                self.colors.append(col)
        if bone:
            self.groups.setdefault(bone, []).extend(range(start, len(self.vertices)))
        for i in range(seg_u):
            ni = (i + 1) % seg_u
            for j in range(seg_v):
                nj = (j + 1) % seg_v
                a = start + i * seg_v + j
                b = start + ni * seg_v + j
                c = start + ni * seg_v + nj
                d = start + i * seg_v + nj
                self.faces.append((a, b, c, d))

    def to_object(self, name, material, smooth=True):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        attr = mesh.color_attributes.new(name='Pigment', type='BYTE_COLOR', domain='POINT')
        attr.data.foreach_set('color', [c for col in self.colors for c in col])
        mesh.materials.append(material)
        for poly in mesh.polygons:
            poly.use_smooth = smooth
        for bone, indices in self.groups.items():
            obj.vertex_groups.new(name=bone).add(indices, 1.0, 'REPLACE')
        return obj


def make_pigment_material(name, roughness=0.84, metallic=0.05):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    vcol = nodes.new('ShaderNodeVertexColor')
    vcol.layer_name = 'Pigment'
    mat.node_tree.links.new(vcol.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    return mat


def make_emissive_material(name, base_hex, emit_hex, strength=2.4, roughness=0.25):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = linear(base_hex)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = 0.15
    if 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = linear(emit_hex)
        bsdf.inputs['Emission Strength'].default_value = strength
    return mat


def build_guardian():
    """Guardião das Raízes: ancient mossy stone-and-root forest protector (~3.4m tall)."""
    reset()
    rng = random.Random(7731)
    body = Surface()
    glow = Surface()

    bones = {
        'Root': ((0, 0, 0.0), (0, 0, 0.9), None),
        'Torso': ((0, 0, 0.9), (0, 0, 2.15), 'Root'),
        'Head': ((0, 0, 2.15), (0, 0, 2.95), 'Torso'),
        'Core': ((0, -0.25, 1.65), (0, -0.25, 2.05), 'Torso'),
        'Halo': ((0, 0.18, 2.2), (0, 0.18, 2.7), 'Torso'),
        'ArmL': ((-0.88, 0, 2.05), (-1.25, -0.15, 0.95), 'Torso'),
        'ArmR': ((0.88, 0, 2.05), (1.25, -0.15, 0.95), 'Torso'),
    }

    # --- Root pedestal / flowing lower sapopema roots ---
    for k in range(10):
        ang = TAU * k / 10.0 + rng.uniform(-0.14, 0.14)
        spread = rng.uniform(0.75, 1.18)
        ca, sa = cos(ang), sin(ang)
        body.tube([
            (ca * 0.28, sa * 0.24, 1.05),
            (ca * 0.52, sa * 0.48, 0.58),
            (ca * spread * 0.85, sa * spread * 0.85, 0.18),
            (ca * spread, sa * spread, 0.02),
        ], [0.16, 0.14, 0.10, 0.04], '4e4437' if k % 2 == 0 else '5b503e', n=8, bone='Root')

    # Mossy stone plinth core under roots
    body.bulb((0, 0, 0.42), (0.62, 0.52, 0.46), '596a56', bone='Root', n=14)
    body.bulb((0, 0, 0.88), (0.50, 0.42, 0.34), '485c48', bone='Root', n=14)

    # --- Sculpted mossy stone & root Torso ---
    # Back monolith carapace
    body.bulb((0, 0.18, 1.68), (0.76, 0.48, 0.68), '546356', bone='Torso', n=16)
    # Moss mantle across upper back/shoulders
    body.bulb((0, 0.12, 2.04), (0.86, 0.50, 0.30), '3c6b47', bone='Torso', n=16)
    # Intertwined rib-cage roots framing the glowing heart crystal
    for side in (-1, 1):
        for r_idx in range(4):
            z0 = 1.18 + r_idx * 0.24
            body.tube([
                (side * 0.14, 0.42, z0 + 0.05),
                (side * 0.68, 0.14, z0 + 0.08),
                (side * 0.56, -0.34, z0),
                (side * 0.26, -0.44, z0 - 0.06),
            ], [0.11, 0.13, 0.10, 0.06], '5c4c3a' if r_idx % 2 == 0 else '4c5f49', n=8, bone='Torso')
        # Broad stone shoulder pauldrons
        body.bulb((side * 0.88, 0.02, 2.08), (0.38, 0.36, 0.30), '667465', bone='Torso', n=12)
        body.bulb((side * 0.92, 0.02, 2.24), (0.32, 0.28, 0.14), '457a4e', bone='Torso', n=12)

    # --- Glowing Heart Core & Runic Halo ---
    glow.crystal((0, -0.22, 1.66), 0.24, 0.62, '4bf2d8', bone='Core', sides=6)
    glow.torus((0, 0.22, 2.26), 1.18, 0.045, 'f2c868', bone='Halo', seg_u=32, seg_v=8, tilt_x=pi * 0.44)
    for k in range(8):
        ang = TAU * k / 8.0
        glow.crystal((cos(ang) * 1.18, 0.22 + sin(ang) * 0.18, 2.26 + sin(ang) * 1.16), 0.085, 0.20, '68ffe4', bone='Halo', sides=4)

    # --- Ancient Botanical Spirit Mask Head & Ipê Antler Crest ---
    # Carved wooden-stone mask facing -Y (toward the player on the trail)
    body.bulb((0, -0.05, 2.55), (0.40, 0.34, 0.46), '635543', bone='Head', n=18)
    # Brow crest & cheek ridges
    body.bulb((0, -0.30, 2.74), (0.36, 0.16, 0.13), '4a714a', bone='Head', n=14)
    body.tube([(0, -0.37, 2.73), (0, -0.43, 2.54), (0, -0.37, 2.38)], [0.06, 0.055, 0.04], '76644f', n=8, bone='Head')
    # Glowing eyes & forehead rune
    for side in (-1, 1):
        glow.bulb((side * 0.15, -0.35, 2.61), (0.068, 0.045, 0.042), '70fff0', bone='Head', n=10)
    glow.crystal((0, -0.37, 2.82), 0.055, 0.16, 'ffd773', bone='Head', sides=4)

    # Sweeping Atlantic Forest root antlers with pink ipê blossoms
    for side in (-1, 1):
        antler_main = [
            (side * 0.22, -0.02, 2.86),
            (side * 0.56, 0.05, 3.16),
            (side * 0.88, 0.08, 3.42),
            (side * 0.78, 0.02, 3.72),
        ]
        body.tube(antler_main, [0.10, 0.075, 0.052, 0.022], '5c4a38', n=8, bone='Head')
        tine = [
            (side * 0.56, 0.05, 3.16),
            (side * 0.42, -0.08, 3.48),
            (side * 0.32, -0.10, 3.68),
        ]
        body.tube(tine, [0.062, 0.042, 0.018], '67533f', n=7, bone='Head')
        # Pink ipê flower clusters & moss leaves on antlers
        for bx, by, bz, col in [
            (side * 0.84, 0.06, 3.45, 'd87fa1'),
            (side * 0.76, 0.02, 3.68, 'ea9bb6'),
            (side * 0.40, -0.08, 3.52, 'cf7295'),
            (side * 0.62, 0.08, 3.22, '4c8750'),
        ]:
            body.bulb((bx, by, bz), (0.14, 0.13, 0.11), col, bone='Head', n=10)

    # --- Articulated Stone-and-Root Arms ---
    for side, suffix in [(-1, 'L'), (1, 'R')]:
        bname = 'Arm' + suffix
        # Upper arm vine-wrapped root
        body.tube([
            (side * 0.88, 0.0, 2.02),
            (side * 1.12, -0.06, 1.62),
            (side * 1.18, -0.16, 1.28),
        ], [0.18, 0.15, 0.17], '594a39', n=9, bone=bname)
        # Carved basalt gauntlet forearm + hand
        body.bulb((side * 1.22, -0.20, 1.06), (0.24, 0.25, 0.34), '647364', bone=bname, n=12)
        body.bulb((side * 1.24, -0.22, 1.26), (0.22, 0.22, 0.10), '46784d', bone=bname, n=10)
        # Glowing rune ring around wrist
        glow.torus((side * 1.22, -0.20, 1.08), 0.24, 0.026, '54f0d4', bone=bname, seg_u=18, seg_v=6)
        # Three sculpted stone fingers
        for f in (-1, 0, 1):
            body.tube([
                (side * (1.16 + f * 0.06), -0.24 + f * 0.05, 0.82),
                (side * (1.12 + f * 0.05), -0.30 + f * 0.04, 0.66),
            ], [0.06, 0.035], '586659', n=6, bone=bname)

    stone_mat = make_pigment_material('Guardian_StoneRoot', roughness=0.84, metallic=0.06)
    rune_mat = make_emissive_material('Guardian_Runes', '68ffe4', '46f5d4', strength=2.4)

    body_obj = body.to_object('Guardiao_Corpo', stone_mat, smooth=True)
    glow_obj = glow.to_object('Guardiao_Runas', rune_mat, smooth=False)

    # --- Armature & Animations ---
    arm_data = bpy.data.armatures.new('Guardiao_Armature')
    rig = bpy.data.objects.new('Guardiao_Rig', arm_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bname, (head, tail, parent) in bones.items():
        eb = arm_data.edit_bones.new(bname)
        eb.head = head
        eb.tail = tail
        if parent:
            eb.parent = arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')

    for mesh_obj in (body_obj, glow_obj):
        mesh_obj.parent = rig
        mod = mesh_obj.modifiers.new('Armature', 'ARMATURE')
        mod.object = rig

    rig.animation_data_create()
    clips = [
        ('Idle', 60),
        ('Telegraph', 36),
        ('Hit', 26),
        ('Purify', 48),
    ]
    for clip_name, length in clips:
        action = bpy.data.actions.new(clip_name)
        rig.animation_data.action = action
        steps = 9
        for i in range(steps):
            t = i / (steps - 1)
            phase = TAU * t
            frame = 1 + round(length * t)
            for bname in bones:
                pb = rig.pose.bones[bname]
                pb.rotation_mode = 'XYZ'
                pb.rotation_euler = (0.0, 0.0, 0.0)
                pb.location = (0.0, 0.0, 0.0)
                pb.scale = (1.0, 1.0, 1.0)
                if clip_name == 'Idle':
                    if bname == 'Torso':
                        pb.location.z = 0.07 * sin(phase)
                    elif bname == 'Head':
                        pb.rotation_euler.x = 0.06 * sin(phase)
                        pb.rotation_euler.z = 0.08 * sin(phase * 0.5)
                    elif bname == 'Core':
                        s = 1.0 + 0.08 * sin(phase * 2.0)
                        pb.scale = (s, s, s)
                    elif bname == 'Halo':
                        pb.rotation_euler.y = phase
                    elif bname == 'ArmL':
                        pb.rotation_euler.x = 0.12 * sin(phase)
                        pb.rotation_euler.z = 0.06 * cos(phase)
                    elif bname == 'ArmR':
                        pb.rotation_euler.x = -0.12 * sin(phase)
                        pb.rotation_euler.z = -0.06 * cos(phase)
                elif clip_name == 'Telegraph':
                    surge = sin(pi * t)
                    if bname == 'Torso':
                        pb.location.z = 0.22 * surge
                        pb.rotation_euler.x = -0.16 * surge
                    elif bname == 'Head':
                        pb.rotation_euler.x = -0.22 * surge
                    elif bname == 'Core':
                        s = 1.0 + 0.28 * surge
                        pb.scale = (s, s, s)
                    elif bname == 'Halo':
                        pb.rotation_euler.y = phase * 2.0
                    elif bname == 'ArmL':
                        pb.rotation_euler.x = -1.15 * surge
                        pb.rotation_euler.z = -0.35 * surge
                    elif bname == 'ArmR':
                        pb.rotation_euler.x = -1.15 * surge
                        pb.rotation_euler.z = 0.35 * surge
                elif clip_name == 'Hit':
                    recoil = sin(pi * t) * (1.0 - 0.3 * t)
                    if bname == 'Torso':
                        pb.rotation_euler.x = 0.28 * recoil
                        pb.location.y = 0.16 * recoil
                    elif bname == 'Head':
                        pb.rotation_euler.x = 0.35 * recoil
                        pb.rotation_euler.z = 0.22 * sin(phase * 2.0) * recoil
                    elif bname == 'ArmL':
                        pb.rotation_euler.z = -0.55 * recoil
                        pb.rotation_euler.x = 0.35 * recoil
                    elif bname == 'ArmR':
                        pb.rotation_euler.z = 0.55 * recoil
                        pb.rotation_euler.x = 0.35 * recoil
                    elif bname == 'Core':
                        s = 1.0 - 0.22 * recoil
                        pb.scale = (s, s, s)
                elif clip_name == 'Purify':
                    rise = sin(pi * 0.5 * t)
                    if bname == 'Torso':
                        pb.location.z = 0.35 * rise
                    elif bname == 'Head':
                        pb.rotation_euler.x = 0.24 * rise
                    elif bname == 'ArmL':
                        pb.rotation_euler.z = -0.78 * rise
                        pb.rotation_euler.x = -0.25 * rise
                    elif bname == 'ArmR':
                        pb.rotation_euler.z = 0.78 * rise
                        pb.rotation_euler.x = -0.25 * rise
                    elif bname == 'Halo':
                        pb.rotation_euler.y = phase * 1.5
                pb.keyframe_insert(data_path='rotation_euler', frame=frame)
                pb.keyframe_insert(data_path='location', frame=frame)
                pb.keyframe_insert(data_path='scale', frame=frame)
        track = rig.animation_data.nla_tracks.new()
        track.name = clip_name
        track.strips.new(clip_name, 1, action)
        track.mute = True

    rig.animation_data.action = None
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / 'guardian.glb'),
        export_format='GLB',
        export_yup=True,
        export_animation_mode='NLA_TRACKS',
        export_force_sampling=True,
    )


def build_shrine():
    """Marco do Saber: sculpted mossy stone stele with golden runes and hovering crystal."""
    reset()
    stone = Surface()
    gold = Surface()
    crystal = Surface()

    # Tiered carved river-stone pedestal
    pedestal_levels = [
        (0.0, 0.74, '566659'),
        (0.14, 0.70, '627262'),
        (0.18, 0.58, '4c634d'),
        (0.34, 0.52, '667465'),
        (0.42, 0.36, '5d6c5d'),
        (1.05, 0.26, '6b7968'),
        (1.26, 0.32, '5b6d5b'),
    ]
    rings = []
    for z, rad, _ in pedestal_levels:
        rings.append([(rad * cos(TAU * i / 8.0), rad * sin(TAU * i / 8.0), z) for i in range(8)])
    stone.ring_mesh(rings, '647364', close=True)

    # Moss cushions & hugging roots at pedestal base
    for k in range(6):
        ang = TAU * k / 6.0 + 0.3
        ca, sa = cos(ang), sin(ang)
        stone.tube([
            (ca * 0.34, sa * 0.34, 0.45),
            (ca * 0.62, sa * 0.62, 0.16),
            (ca * 0.86, sa * 0.86, 0.02),
        ], [0.065, 0.055, 0.025], '594a39', n=6)
        stone.bulb((ca * 0.54, sa * 0.54, 0.20), (0.18, 0.16, 0.09), '427549', n=8)

    # Twin curved botanical stone cradle petals around floating crystal
    for side in (-1, 1):
        stone.tube([
            (side * 0.26, 0.0, 1.18),
            (side * 0.46, 0.0, 1.48),
            (side * 0.42, 0.0, 1.84),
            (side * 0.22, 0.0, 2.08),
        ], [0.095, 0.085, 0.062, 0.028], '677867', n=8)

    # Golden cartographic inlays on stele
    gold.torus((0, 0, 0.54), 0.35, 0.024, 'e8c26c', seg_u=20, seg_v=6)
    gold.torus((0, 0, 0.94), 0.29, 0.022, 'e8c26c', seg_u=20, seg_v=6)

    # Hovering faceted knowledge crystal
    crystal.crystal((0, 0, 0.0), 0.20, 0.56, 'ffe082', sides=6)
    crystal.torus((0, 0, 0.0), 0.30, 0.018, '70ffe6', seg_u=24, seg_v=6, tilt_x=0.45)

    stone_mat = make_pigment_material('Shrine_Stone', roughness=0.86, metallic=0.04)
    gold_mat = make_emissive_material('Shrine_Gold', 'e8c26c', 'd9a441', strength=1.1, roughness=0.35)
    crystal_mat = make_emissive_material('Shrine_Crystal', 'ffdf80', 'ffbe42', strength=2.6, roughness=0.18)

    stone.to_object('Marco_Pedestal', stone_mat, smooth=True)
    gold.to_object('Marco_Runas', gold_mat, smooth=True)
    c_obj = crystal.to_object('Cristal_do_Saber', crystal_mat, smooth=False)
    c_obj.location = (0.0, 0.0, 1.68)
    c_obj.rotation_mode = 'XYZ'

    c_obj.animation_data_create()
    action = bpy.data.actions.new('Idle')
    c_obj.animation_data.action = action
    for i in range(9):
        t = i / 8.0
        frame = 1 + round(48 * t)
        c_obj.location = (0.0, 0.0, 1.68 + 0.09 * sin(TAU * t))
        c_obj.rotation_euler = (0.0, 0.0, TAU * t)
        c_obj.keyframe_insert(data_path='location', frame=frame)
        c_obj.keyframe_insert(data_path='rotation_euler', frame=frame)
    track = c_obj.animation_data.nla_tracks.new()
    track.name = 'Idle'
    track.strips.new('Idle', 1, action)
    c_obj.animation_data.action = None

    bpy.ops.export_scene.gltf(
        filepath=str(OUT / 'shrine.glb'),
        export_format='GLB',
        export_yup=True,
        export_animation_mode='NLA_TRACKS',
        export_force_sampling=True,
    )


def build_relic():
    """Semente de Luz: sculpted bromeliad lotus cup with glowing spirit dewdrop."""
    reset()
    petals = Surface()
    seed = Surface()

    for k in range(6):
        ang = TAU * k / 6.0
        ca, sa = cos(ang), sin(ang)
        petals.tube([
            (ca * 0.06, sa * 0.06, 0.05),
            (ca * 0.24, sa * 0.24, 0.18),
            (ca * 0.34, sa * 0.34, 0.34),
        ], [0.06, 0.09, 0.02], '3a7e53' if k % 2 == 0 else '4c935b', n=6)

    seed.crystal((0, 0, 0.38), 0.14, 0.38, '88ffe8', sides=6)

    petal_mat = make_pigment_material('Relic_Petals', roughness=0.72)
    seed_mat = make_emissive_material('Relic_Seed', 'a8fff0', '4ef5d6', strength=2.8, roughness=0.15)

    p_obj = petals.to_object('Reliquia_Folhas', petal_mat, smooth=True)
    s_obj = seed.to_object('Semente_de_Luz', seed_mat, smooth=False)
    s_obj.parent = p_obj
    p_obj.rotation_mode = 'XYZ'
    p_obj.animation_data_create()
    action = bpy.data.actions.new('Idle')
    p_obj.animation_data.action = action
    for i in range(9):
        t = i / 8.0
        frame = 1 + round(40 * t)
        p_obj.location = (0.0, 0.0, 0.35 + 0.08 * sin(TAU * t))
        p_obj.rotation_euler = (0.0, 0.0, TAU * t)
        p_obj.keyframe_insert(data_path='location', frame=frame)
        p_obj.keyframe_insert(data_path='rotation_euler', frame=frame)
    track = p_obj.animation_data.nla_tracks.new()
    track.name = 'Idle'
    track.strips.new('Idle', 1, action)
    p_obj.animation_data.action = None

    bpy.ops.export_scene.gltf(
        filepath=str(OUT / 'relic.glb'),
        export_format='GLB',
        export_yup=True,
        export_animation_mode='NLA_TRACKS',
        export_force_sampling=True,
    )


BUILDERS = {
    'guardian': build_guardian,
    'shrine': build_shrine,
    'relic': build_relic,
}

selected = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(BUILDERS.keys())
for name in selected:
    BUILDERS[name]()
    print(f'EXPORTED {name}.glb', flush=True)
