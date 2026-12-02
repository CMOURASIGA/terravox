"""Utilitarios compartilhados PBR, bmesh organico, rigging e exportacao V2 (Blender 4.0.2).
Projeto TerraVox - OS-TVX-002.
"""
import bpy
import bmesh
import math
from pathlib import Path
from mathutils import Vector, Matrix, Euler, noise

ROOT = Path.cwd()
TEX_CC0 = ROOT / 'art' / 'v2' / 'textures-cc0'
MOD_CC0 = ROOT / 'art' / 'v2' / 'models-cc0'
SRC_BLEND_DIR = ROOT / 'art' / 'v2' / 'sources'
OUT_GLB_DIR = ROOT / 'public' / 'assets' / 'forest-v2'
OUT_TEX_DIR = ROOT / 'art' / 'v2' / 'generated-textures'


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SRC_BLEND_DIR.mkdir(parents=True, exist_ok=True)
    OUT_GLB_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TEX_DIR.mkdir(parents=True, exist_ok=True)


def srgb_to_linear(hex_color):
    h = hex_color.lstrip('#')
    rgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb) + (1.0,)


def _find_cc0_map(tex_id, map_key):
    folder = TEX_CC0 / tex_id
    if not folder.exists():
        return None
    for ext in ('jpg', 'png'):
        p = folder / f'{tex_id}_{map_key}_1k.{ext}'
        if p.exists():
            return p
    return None


def make_pbr_material(
    name,
    tex_id=None,
    base_hex='#808080',
    tint_strength=0.0,
    roughness=0.72,
    metallic=0.0,
    normal_strength=0.7,
    uv_scale=(1.0, 1.0),
    emission_hex=None,
    emission_strength=0.0,
    alpha=1.0,
    double_sided=False,
):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = srgb_to_linear(base_hex)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if alpha < 0.999:
        bsdf.inputs['Alpha'].default_value = alpha
        mat.blend_method = 'BLEND'
    if emission_hex and emission_strength > 0.0:
        bsdf.inputs['Emission Color'].default_value = srgb_to_linear(emission_hex)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if tex_id:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mapping = nt.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tc.outputs['UV'], mapping.inputs['Vector'])

        diff_path = _find_cc0_map(tex_id, 'Diffuse')
        if diff_path:
            tex_diff = nt.nodes.new('ShaderNodeTexImage')
            tex_diff.image = bpy.data.images.load(str(diff_path), check_existing=True)
            nt.links.new(mapping.outputs['Vector'], tex_diff.inputs['Vector'])
            if tint_strength > 0.01:
                mix = nt.nodes.new('ShaderNodeMix')
                mix.data_type = 'RGBA'
                mix.blend_type = 'MULTIPLY'
                mix.inputs['Factor'].default_value = tint_strength
                mix.inputs['B'].default_value = srgb_to_linear(base_hex)
                nt.links.new(tex_diff.outputs['Color'], mix.inputs['A'])
                nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
            else:
                nt.links.new(tex_diff.outputs['Color'], bsdf.inputs['Base Color'])

        rough_path = _find_cc0_map(tex_id, 'Rough')
        if rough_path:
            tex_r = nt.nodes.new('ShaderNodeTexImage')
            tex_r.image = bpy.data.images.load(str(rough_path), check_existing=True)
            tex_r.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mapping.outputs['Vector'], tex_r.inputs['Vector'])
            nt.links.new(tex_r.outputs['Color'], bsdf.inputs['Roughness'])

        nor_path = _find_cc0_map(tex_id, 'nor_gl')
        if nor_path:
            tex_n = nt.nodes.new('ShaderNodeTexImage')
            tex_n.image = bpy.data.images.load(str(nor_path), check_existing=True)
            tex_n.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mapping.outputs['Vector'], tex_n.inputs['Vector'])
            n_node = nt.nodes.new('ShaderNodeNormalMap')
            n_node.inputs['Strength'].default_value = normal_strength
            nt.links.new(tex_n.outputs['Color'], n_node.inputs['Color'])
            nt.links.new(n_node.outputs['Normal'], bsdf.inputs['Normal'])

    return mat


def make_image_pbr_material(
    name,
    image_path,
    roughness=0.65,
    metallic=0.0,
    normal_cc0_id=None,
    normal_strength=0.45,
    uv_scale=(1.0, 1.0),
    emission_image_path=None,
    emission_strength=0.0,
    double_sided=False,
):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(image_path), check_existing=True)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])

    if emission_image_path and emission_strength > 0:
        tex_e = nt.nodes.new('ShaderNodeTexImage')
        tex_e.image = bpy.data.images.load(str(emission_image_path), check_existing=True)
        nt.links.new(tex_e.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emission_strength

    if normal_cc0_id:
        nor_path = _find_cc0_map(normal_cc0_id, 'nor_gl')
        if nor_path:
            tc = nt.nodes.new('ShaderNodeTexCoord')
            mapping = nt.nodes.new('ShaderNodeMapping')
            mapping.inputs['Scale'].default_value = (uv_scale[0], uv_scale[1], 1.0)
            nt.links.new(tc.outputs['UV'], mapping.inputs['Vector'])
            tex_n = nt.nodes.new('ShaderNodeTexImage')
            tex_n.image = bpy.data.images.load(str(nor_path), check_existing=True)
            tex_n.image.colorspace_settings.name = 'Non-Color'
            nt.links.new(mapping.outputs['Vector'], tex_n.inputs['Vector'])
            n_node = nt.nodes.new('ShaderNodeNormalMap')
            n_node.inputs['Strength'].default_value = normal_strength
            nt.links.new(tex_n.outputs['Color'], n_node.inputs['Color'])
            nt.links.new(n_node.outputs['Normal'], bsdf.inputs['Normal'])

    return mat


def set_smooth(obj):
    if obj.type != 'MESH':
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def apply_box_uv(obj, scale=1.0):
    """Project clean tri-planar / box UVs directly in bmesh without needing edit-mode ops."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def create_organic_tube_mesh(name, points, radii, segments=12, noise_amp=0.0, noise_freq=2.5, seed=0.0, twist=0.0, cap_ends=True):
    """Creates a smooth organic lofted tube with optional 3D noise ridges and UVs."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    pts = [Vector(p) for p in points]
    rings = []
    cum_len = [0.0]
    for idx in range(1, len(pts)):
        cum_len.append(cum_len[-1] + (pts[idx] - pts[idx - 1]).length)
    total_len = max(cum_len[-1], 1e-4)

    prev_u = None
    for j, (p, r) in enumerate(zip(pts, radii)):
        if j == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif j == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[j + 1] - pts[j - 1]).normalized()
        if tangent.length < 1e-5:
            tangent = Vector((0, 0, 1))
        if prev_u is None:
            ref = Vector((0, 1, 0)) if abs(tangent.y) < 0.9 else Vector((1, 0, 0))
            u = tangent.cross(ref).normalized()
        else:
            u = (prev_u - tangent * prev_u.dot(tangent))
            if u.length < 1e-5:
                ref = Vector((1, 0, 0)) if abs(tangent.x) < 0.9 else Vector((0, 1, 0))
                u = tangent.cross(ref)
            u.normalize()
        prev_u = u
        v = tangent.cross(u).normalized()

        ring = []
        v_coord = cum_len[j] / total_len
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments + twist * v_coord
            radial = u * math.cos(ang) + v * math.sin(ang)
            pos = p + radial * r
            if noise_amp > 0.0:
                nv = noise.noise(pos * noise_freq + Vector((seed, seed * 1.7, seed * 0.5)))
                pos += radial * (nv * noise_amp)
            ring.append(bm.verts.new(pos))
        rings.append((ring, v_coord))

    bm.verts.ensure_lookup_table()
    for j in range(len(rings) - 1):
        r0, v0 = rings[j]
        r1, v1 = rings[j + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            u0 = i / segments
            u1 = (i + 1) / segments
            face = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            face.smooth = True
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for loop, uv in zip(face.loops, uvs):
                loop[uv_layer].uv = uv

    if cap_ends:
        f_start = bm.faces.new(list(reversed(rings[0][0])))
        f_end = bm.faces.new(rings[-1][0])
        f_start.smooth = True
        f_end.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def create_sculpted_rock(name, radius=(1.0, 0.85, 0.7), subdivisions=3, noise_amp=0.22, noise_freq=1.6, seed=1.0, flatten_bottom=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    offset = Vector((seed * 3.1, seed * 1.7, seed * 5.3))
    for v in bm.verts:
        p = v.co.copy()
        n1 = noise.noise(p * noise_freq + offset)
        n2 = noise.noise(p * (noise_freq * 2.4) + offset * 1.9) * 0.4
        # Faceted geological crags
        disp = 1.0 + (n1 + n2) * noise_amp
        v.co.x = p.x * radius[0] * disp
        v.co.y = p.y * radius[1] * disp
        v.co.z = p.z * radius[2] * disp
        if flatten_bottom and v.co.z < -radius[2] * 0.35:
            v.co.z = -radius[2] * 0.35 + (v.co.z + radius[2] * 0.35) * 0.25
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    apply_box_uv(obj, scale=0.65)
    return obj


def create_bromeliad_cluster(name, location, scale=1.0, mat_leaf=None, mat_flower=None, seed=0):
    """Creates a realistic Brazilian bromeliad rosette (outer green leaves + inner crimson bracts)."""
    objs = []
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()

    def add_blade(length, width, arch, angle, tilt, z_off, mat_idx):
        steps = 6
        prev = None
        ca, sa = math.cos(angle), math.sin(angle)
        for s in range(steps + 1):
            t = s / steps
            r = length * t
            w = width * math.sin(math.pi * (t ** 0.75)) * (1.0 - 0.35 * t)
            z = z_off + r * math.tan(tilt) - arch * (t * t) * length
            cx = r * ca
            cy = r * sa
            lx = -sa * w
            ly = ca * w
            vl = bm.verts.new((cx + lx, cy + ly, z))
            vm = bm.verts.new((cx, cy, z - w * 0.18))
            vr = bm.verts.new((cx - lx, cy - ly, z))
            row = (vl, vm, vr)
            if prev is not None:
                f1 = bm.faces.new((prev[0], prev[1], row[1], row[0]))
                f2 = bm.faces.new((prev[1], prev[2], row[2], row[1]))
                for f in (f1, f2):
                    f.smooth = True
                    f.material_index = mat_idx
                    for loop in f.loops:
                        loop[uv_layer].uv = (t, 0.5)
            prev = row

    # Outer green rosette
    for i in range(12):
        ang = (2.0 * math.pi * i / 12.0) + seed * 0.37
        add_blade(0.36 * scale, 0.065 * scale, 0.42, ang, 0.42, 0.0, 0)
    # Mid leaves
    for i in range(9):
        ang = (2.0 * math.pi * i / 9.0) + 0.3 + seed * 0.37
        add_blade(0.26 * scale, 0.052 * scale, 0.32, ang, 0.68, 0.02 * scale, 0)
    # Crimson center bracts
    for i in range(7):
        ang = (2.0 * math.pi * i / 7.0) + 0.15 + seed * 0.37
        add_blade(0.18 * scale, 0.036 * scale, 0.22, ang, 1.05, 0.04 * scale, 1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    bpy.context.collection.objects.link(obj)
    if mat_leaf:
        obj.data.materials.append(mat_leaf)
    if mat_flower:
        obj.data.materials.append(mat_flower)
    return obj


def assign_smooth_weights(mesh_obj, rig_obj, bone_rules):
    """Assigns smooth multi-bone weights based on closest distance to bone segments.
    bone_rules: list of (bone_name, head_vec, tail_vec, radius, power)
    """
    for name, *_ in bone_rules:
        if name not in mesh_obj.vertex_groups:
            mesh_obj.vertex_groups.new(name=name)

    mesh = mesh_obj.data
    for v in mesh.vertices:
        p = v.co
        scores = []
        for name, head, tail, radius, power in bone_rules:
            ab = tail - head
            ab_len2 = max(ab.length_squared, 1e-6)
            t = max(0.0, min(1.0, (p - head).dot(ab) / ab_len2))
            closest = head + ab * t
            dist = (p - closest).length
            w = 1.0 / ((dist / max(radius, 0.02)) ** power + 0.015)
            scores.append((w, name))
        scores.sort(reverse=True)
        top = scores[:3]
        total = sum(w for w, _ in top)
        if total > 0:
            for w, name in top:
                norm_w = w / total
                if norm_w >= 0.03:
                    mesh_obj.vertex_groups[name].add([v.index], norm_w, 'REPLACE')


def save_and_export(name, save_blend=True, export_animations=True):
    """Packs images, saves source .blend and exports optimized GLB."""
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    if save_blend:
        blend_path = SRC_BLEND_DIR / f'{name}.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    glb_path = OUT_GLB_DIR / f'{name}.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format='GLB',
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=82,
        export_animations=export_animations,
        export_animation_mode='NLA_TRACKS' if export_animations else 'ACTIONS',
        export_force_sampling=True,
        export_optimize_animation_size=True,
    )
    print(f'[EXPORT] {glb_path.name}: {glb_path.stat().st_size / 1024:.1f} KB')
    return glb_path
