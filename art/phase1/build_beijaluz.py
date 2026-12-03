#!/usr/bin/env python3
"""Beija-luz (OS-TVX-004 Fase 1 — Ref 03):
Companheiro espiritual beija-flor organico de fantasia estilizada:
  - Corpo anatomico esculpido suave com plumagem dourada iridescente e ventre creme-ouro
  - Bico fino levemente curvado para baixo em bronze-obsidiana
  - Olhos expressivos brilhantes com palpebras emplumadas e pezinhos delicados recolhidos
  - Asas arqueadas em 3 camadas anatomicas (22 penas curvas individuais por asa = 44 penas PBR com
    coberturas verde-esmeralda transicionando para pontas douradas translucidas — ZERO laminas rigidas!)
  - Cauda longa fluida em 9 plumas turquesa luminosas com poeira estelar dourada + 2 filamentos enrolados
  - Armadura de 14 ossos + todos os 6 clipes obrigatorios (Hover, Dart, Alert, Guide, Celebrate, MagicAssist)
  - Exporta public/assets/forest-v2/spirit.glb + salva .blend + 4 renders Cycles de homologacao!
"""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_DIR = ROOT / 'art/phase1/textures'
SRC_DIR = ROOT / 'art/phase1/sources'
OUT_GLB = ROOT / 'public/assets/forest-v2/spirit.glb'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase1/beijaluz'
SRC_DIR.mkdir(parents=True, exist_ok=True)
OUT_RENDERS.mkdir(parents=True, exist_ok=True)

TAU = math.tau


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_image(name: str, colorspace='sRGB'):
    path = TEX_DIR / name
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_mat(
    name: str,
    albedo_img=None,
    normal_img=None,
    rough_img=None,
    emissive_img=None,
    base_color=(1, 1, 1, 1),
    metallic=0.15,
    roughness=0.32,
    emissive_color=(0, 0, 0, 1),
    emissive_strength=0.0,
    alpha_mode='OPAQUE',
    double_sided=False,
    coat=0.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    if alpha_mode == 'CLIP':
        mat.blend_method = 'CLIP'
        mat.alpha_threshold = 0.35
    elif alpha_mode == 'BLEND':
        mat.blend_method = 'BLEND'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    bsdf.inputs['Emission Color'].default_value = emissive_color
    bsdf.inputs['Emission Strength'].default_value = emissive_strength
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if albedo_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = albedo_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if alpha_mode in ('CLIP', 'BLEND'):
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    if rough_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = rough_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
    if normal_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = normal_img
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = 0.65
        nt.links.new(tex.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    if emissive_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = emissive_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emissive_strength
    return mat


def create_organic_hummingbird_body(mat):
    """Esculpe o corpo anatomico do beija-flor (facing -Y forward, Z up) com UVs limpos."""
    # Spine profile from rump (t=0) -> belly/chest -> neck -> head/crown (t=1)
    # Each entry: (y_pos, z_pos, rx_width, rz_up, rz_down)
    stations = [
        (0.28,  -0.06, 0.032, 0.028, 0.026),  # tail root / rump
        (0.22,  -0.03, 0.062, 0.052, 0.058),
        (0.14,   0.01, 0.098, 0.084, 0.098),
        (0.05,   0.04, 0.128, 0.112, 0.132),  # plump breast
        (-0.04,  0.07, 0.138, 0.120, 0.140),  # deepest chest
        (-0.12,  0.12, 0.124, 0.106, 0.118),  # upper chest
        (-0.18,  0.18, 0.096, 0.088, 0.086),  # slender throat / neck
        (-0.22,  0.25, 0.084, 0.084, 0.076),  # lower head
        (-0.26,  0.31, 0.094, 0.094, 0.082),  # expressive head cheeks & crown
        (-0.31,  0.33, 0.078, 0.082, 0.066),  # forehead / lore
        (-0.36,  0.33, 0.042, 0.044, 0.038),  # beak base
        (-0.39,  0.325, 0.016, 0.016, 0.014),
    ]
    seg_u = 28
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    n_st = len(stations)

    for si, (yc, zc, rx, rzu, rzd) in enumerate(stations):
        ring = []
        for ui in range(seg_u):
            # angle 0 = top (+Z), pi/2 = right (+X), pi = belly (-Z), 3pi/2 = left (-X)
            ang = TAU * ui / seg_u
            sx = math.sin(ang)
            cz = math.cos(ang)
            rz = rzu if cz >= 0 else rzd
            # Subtle chest keel fullness & gentle eye-ridge sculpting on head
            x = sx * rx
            z = zc + cz * rz
            if 7 <= si <= 9 and abs(sx) > 0.65 and cz > -0.15 and cz < 0.45:
                x *= 0.94  # slight orbital socket indentation for eyes!
            ring.append(bm.verts.new(Vector((x, yc, z))))
        rings.append(ring)

    # Cap ends cleanly with pole verts
    v_tail_cap = bm.verts.new(Vector((0.0, 0.305, -0.07)))
    v_front_cap = bm.verts.new(Vector((0.0, -0.405, 0.322)))

    for si in range(n_st - 1):
        v0 = si / (n_st - 1)
        v1 = (si + 1) / (n_st - 1)
        for ui in range(seg_u):
            un = (ui + 1) % seg_u
            u0 = ui / seg_u
            u1 = (ui + 1) / seg_u
            f = bm.faces.new((rings[si][ui], rings[si][un], rings[si + 1][un], rings[si + 1][ui]))
            f.smooth = True
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    for ui in range(seg_u):
        un = (ui + 1) % seg_u
        u0 = ui / seg_u
        u1 = (ui + 1) / seg_u
        f_b = bm.faces.new((v_tail_cap, rings[0][un], rings[0][ui]))
        f_b.smooth = True
        for loop, uv in zip(f_b.loops, [(u0, 0.0), (u1, 0.02), (u0, 0.02)]):
            loop[uv_layer].uv = uv
        f_f = bm.faces.new((rings[-1][ui], rings[-1][un], v_front_cap))
        f_f.smooth = True
        for loop, uv in zip(f_f.loops, [(u0, 0.98), (u1, 0.98), (u0, 1.0)]):
            loop[uv_layer].uv = uv

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('BeijaLuz_Body_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('BeijaLuz_Body', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)

    mod = obj.modifiers.new('Subsurf', 'SUBSURF')
    mod.levels = 2
    mod.render_levels = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier='Subsurf')
    return obj


def create_curved_beak(mat):
    """Bico longo, fino e sutilmente curvado para baixo como um beija-flor real (Ref 03)."""
    n_pts = 14
    seg = 14
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    rings = []
    for i in range(n_pts):
        t = i / (n_pts - 1)
        y = -0.35 - t * 0.34
        z = 0.326 - 0.028 * (t ** 1.85)  # delicate downward hummingbird arch!
        rx = 0.024 * ((1.0 - t) ** 0.78) + 0.0022
        rz = 0.022 * ((1.0 - t) ** 0.80) + 0.0020
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            ring.append(bm.verts.new(Vector((math.sin(a) * rx, y, z + math.cos(a) * rz))))
        rings.append(ring)
    tip = bm.verts.new(Vector((0.0, -0.696, 0.296)))
    for i in range(n_pts - 1):
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
            f.smooth = True
            for loop in f.loops:
                loop[uv_l].uv = (j / seg, i / n_pts)
    for j in range(seg):
        jn = (j + 1) % seg
        f = bm.faces.new((rings[-1][j], rings[-1][jn], tip))
        f.smooth = True
        for loop in f.loops:
            loop[uv_l].uv = (0.5, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('BeijaLuz_Beak_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('BeijaLuz_Beak', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def create_eyes_and_lids(mat_eye, mat_gold_rim, mat_catchlight):
    objs = []
    for side, sname in ((-1, 'L'), (1, 'R')):
        ex, ey, ez = side * 0.076, -0.268, 0.330
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.024, location=(ex, ey, ez))
        eye = bpy.context.active_object
        eye.name = f'BeijaLuz_Eye_{sname}'
        eye.scale = (0.86, 1.0, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        for p in eye.data.polygons:
            p.use_smooth = True
        eye.data.materials.append(mat_eye)
        objs.append(('Head', eye))

        # Subtle bright specular catchlight jewel on upper-front iris (gives soul & warmth!)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.0055, location=(ex + side * 0.017, ey - 0.011, ez + 0.009))
        cl = bpy.context.active_object
        cl.name = f'BeijaLuz_Catchlight_{sname}'
        for p in cl.data.polygons:
            p.use_smooth = True
        cl.data.materials.append(mat_catchlight)
        objs.append(('Head', cl))

        # Delicate feathered golden eyelid rim cradling the eye
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.025,
            minor_radius=0.0052,
            major_segments=20,
            minor_segments=8,
            location=(ex - side * 0.004, ey, ez),
            rotation=(0.0, math.radians(side * 86.0), math.radians(side * 14.0)),
        )
        rim = bpy.context.active_object
        rim.name = f'BeijaLuz_EyeRim_{sname}'
        for p in rim.data.polygons:
            p.use_smooth = True
        rim.data.materials.append(mat_gold_rim)
        objs.append(('Head', rim))
    return objs


def create_tucked_feet(mat_beak):
    """Pezinhos delicados de beija-flor recolhidos sob o ventre (Ref 03)."""
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    def add_tube(pts, rads):
        seg = 7
        rings = []
        for idx, (pt, r) in enumerate(zip(pts, rads)):
            p = Vector(pt)
            tan = (Vector(pts[min(len(pts) - 1, idx + 1)]) - Vector(pts[max(0, idx - 1)])).normalized()
            n1 = tan.cross(Vector((1, 0, 0)))
            if n1.length < 1e-4:
                n1 = tan.cross(Vector((0, 0, 1)))
            n1.normalize()
            n2 = tan.cross(n1).normalized()
            rings.append([bm.verts.new(p + (n1 * math.cos(TAU * j / seg) + n2 * math.sin(TAU * j / seg)) * r) for j in range(seg)])
        for i in range(len(rings) - 1):
            for j in range(seg):
                jn = (j + 1) % seg
                f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
                f.smooth = True
                for loop in f.loops:
                    loop[uv_l].uv = (0.5, 0.5)

    for side in (-1, 1):
        x = side * 0.042
        # Tarsus leg
        add_tube([(x, 0.04, -0.06), (x * 1.05, 0.02, -0.12), (x * 1.02, -0.02, -0.15)], [0.011, 0.008, 0.007])
        # 3 delicate curled forward toes + 1 rear hallux
        for dx, dy in ((-0.016, -0.042), (0.0, -0.048), (0.016, -0.040)):
            add_tube([(x * 1.02, -0.02, -0.15), (x + dx * 0.6, -0.02 + dy * 0.6, -0.162), (x + dx, -0.02 + dy, -0.175)], [0.0055, 0.0042, 0.0022])
        add_tube([(x * 1.02, -0.02, -0.15), (x, 0.02, -0.165)], [0.005, 0.0025])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('BeijaLuz_Feet_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('BeijaLuz_Feet', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_beak)
    return obj


def build_curved_feather_vane(bm, uv_layer, base_pos, dir_vec, up_vec, length, width, arch_height, twist_rad, seg_l=8, seg_w=4):
    """Adiciona uma pena 3D curva com arqueamento organico, nervura central e UVs exatos (0..1, 0..1)."""
    d = dir_vec.normalized()
    u_ax = up_vec.normalized()
    lat = d.cross(u_ax)
    if lat.length < 1e-4:
        lat = d.cross(Vector((0, 1, 0)))
    lat.normalize()
    u_ax = lat.cross(d).normalized()

    grid = []
    for li in range(seg_l + 1):
        v = li / seg_l
        # Graceful swept arch along feather length
        center = (
            base_pos
            + d * (v * length)
            + u_ax * (math.sin(v * math.pi) * arch_height - 0.035 * length * (v ** 2.2))
        )
        # Organic feather width envelope (narrow quill -> broad rounded vane -> tapered soft tip)
        w_prof = width * (0.28 + 0.72 * math.sin(min(1.0, v ** 0.72) * math.pi) ** 0.55)
        tw = twist_rad * v
        ct, st = math.cos(tw), math.sin(tw)
        loc_lat = lat * ct + u_ax * st
        loc_up = -lat * st + u_ax * ct

        row = []
        for wi in range(seg_w + 1):
            u = wi / seg_w
            s = (u - 0.5) * 2.0  # -1..1
            # Slight convex camber across feather width + subtle quill ridge at center
            camber = (1.0 - s * s) * (width * 0.14)
            pt = center + loc_lat * (s * w_prof * 0.5) + loc_up * camber
            row.append(bm.verts.new(pt))
        grid.append(row)

    for li in range(seg_l):
        v0 = li / seg_l
        v1 = (li + 1) / seg_l
        for wi in range(seg_w):
            u0 = wi / seg_w
            u1 = (wi + 1) / seg_w
            f = bm.faces.new((grid[li][wi], grid[li][wi + 1], grid[li + 1][wi + 1], grid[li + 1][wi]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv


def create_layered_wings(mat_wing, mat_shoulder):
    """Constroi as duas asas com 3 camadas anatomicas de 22 penas curvas individuais ancoradas no corpo (Ref 03)."""
    wing_objs = []
    for side, sname in ((-1, 'L'), (1, 'R')):
        bm = bmesh.new()
        uv_l = bm.loops.layers.uv.verify()

        # Anchored inside the upper back/shoulder so ZERO floating gap ever appears!
        sh_root = Vector((side * 0.052, -0.02, 0.10))

        # Tier 1: 9 Long sweeping Primary flight feathers (outermost & tallest — Ref 03 iconic silhouette!)
        for i in range(9):
            t = i / 8.0
            base = sh_root + Vector((side * (0.01 + 0.15 * (1.0 - t)), -0.01 + 0.09 * t, 0.01 + 0.04 * (1.0 - t)))
            spread_x = side * (0.76 - 0.18 * t)
            sweep_y = 0.20 + 0.44 * t
            lift_z = 0.65 - 0.24 * t
            length = 0.60 - 0.14 * t
            width = 0.118 + 0.016 * math.sin(t * math.pi)
            build_curved_feather_vane(
                bm, uv_l, base,
                Vector((spread_x, sweep_y, lift_z)),
                Vector((-side * 0.2, -0.6, 0.78)),
                length=length, width=width, arch_height=0.052 * (1.0 - 0.25 * t),
                twist_rad=side * (0.16 - 0.10 * t),
            )

        # Tier 2: 8 Arched Secondary flight feathers (mid-wing emerald-to-gold overlap)
        for i in range(8):
            t = i / 7.0
            base = sh_root + Vector((side * (0.005 + 0.10 * (1.0 - t)), 0.01 + 0.10 * t, 0.01 + 0.02 * (1.0 - t)))
            spread_x = side * (0.64 - 0.16 * t)
            sweep_y = 0.40 + 0.36 * t
            lift_z = 0.42 - 0.22 * t
            length = 0.42 - 0.10 * t
            width = 0.118
            build_curved_feather_vane(
                bm, uv_l, base,
                Vector((spread_x, sweep_y, lift_z)),
                Vector((-side * 0.15, -0.5, 0.85)),
                length=length, width=width, arch_height=0.042,
                twist_rad=side * 0.12,
            )

        # Tier 3: 8 Lush Emerald Covert shoulder feathers bridging seamlessly into the torso!
        for i in range(8):
            t = i / 7.0
            base = sh_root + Vector((side * (-0.01 + 0.07 * (1.0 - t)), -0.02 + 0.10 * t, 0.02 + 0.015 * (1.0 - t)))
            spread_x = side * (0.70 - 0.14 * t)
            sweep_y = 0.26 + 0.36 * t
            lift_z = 0.50 - 0.20 * t
            length = 0.28 - 0.05 * t
            width = 0.108
            build_curved_feather_vane(
                bm, uv_l, base,
                Vector((spread_x, sweep_y, lift_z)),
                Vector((-side * 0.2, -0.55, 0.82)),
                length=length, width=width, arch_height=0.032,
                twist_rad=side * 0.08,
                seg_l=6, seg_w=3,
            )

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f'BeijaLuz_Wing_{sname}_Mesh')
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f'BeijaLuz_Wing_{sname}', mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat_wing)
        wing_objs.append((sname, obj))

        # Sculpted feathered wing-shoulder pad tucked into body/wing junction!
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.068, location=(side * 0.095, 0.02, 0.11))
        pad = bpy.context.active_object
        pad.name = f'BeijaLuz_WingPad_{sname}'
        pad.scale = (0.75, 1.35, 0.65)
        pad.rotation_euler = (0.2, side * 0.45, side * -0.25)
        bpy.ops.object.transform_apply(scale=True, rotation=True)
        for p in pad.data.polygons:
            p.use_smooth = True
        pad.data.materials.append(mat_shoulder)
        wing_objs.append((sname, pad))
    return wing_objs


def create_flowing_luminous_tail(mat_tail, mat_tendril):
    """Cauda exuberante de 11 plumas largas turquesa com curva em S + 2 filamentos delicados (Ref 03)."""
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    plumes = [
        # (offset_x, offset_z, spread_x, droop_z, length, width, arch)
        (0.000,   0.006,  0.00, -0.34, 0.86, 0.205, 0.085),
        (-0.022,  0.003, -0.13, -0.36, 0.82, 0.190, 0.078),
        (0.022,   0.003,  0.13, -0.36, 0.82, 0.190, 0.078),
        (-0.040, -0.003, -0.25, -0.33, 0.72, 0.175, 0.068),
        (0.040,  -0.003,  0.25, -0.33, 0.72, 0.175, 0.068),
        (-0.054, -0.009, -0.36, -0.27, 0.60, 0.155, 0.056),
        (0.054,  -0.009,  0.36, -0.27, 0.60, 0.155, 0.056),
        (-0.030,  0.020, -0.16, -0.22, 0.56, 0.150, 0.058),
        (0.030,   0.020,  0.16, -0.22, 0.56, 0.150, 0.058),
        (-0.015, -0.015, -0.08, -0.44, 0.70, 0.165, 0.064),
        (0.015,  -0.015,  0.08, -0.44, 0.70, 0.165, 0.064),
    ]
    root = Vector((0.0, 0.23, -0.05))
    for ox, oz, sx, dz, length, width, arch in plumes:
        base = root + Vector((ox, 0.0, oz))
        d = Vector((sx, 0.92, dz)).normalized()
        build_curved_feather_vane(
            bm, uv_l, base, d, Vector((0, 0.32, 0.95)),
            length=length, width=width, arch_height=arch,
            twist_rad=sx * 0.32, seg_l=12, seg_w=4,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('BeijaLuz_Tail_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    tail_obj = bpy.data.objects.new('BeijaLuz_Tail', mesh)
    bpy.context.collection.objects.link(tail_obj)
    tail_obj.data.materials.append(mat_tail)

    # 2 ultra-delicate emerald-turquoise curled whisper tendrils tucked softly into the tail plume!
    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.verify()
    for side in (-1, 1):
        pts = []
        rads = []
        for i in range(22):
            t = i / 21.0
            curl = (t ** 2.4) * 0.11
            x = side * (0.025 + 0.13 * t + math.sin(t * 4.8) * curl)
            y = 0.25 + t * 0.86
            z = -0.055 - 0.30 * t + math.cos(t * 4.8) * curl * 0.55
            pts.append(Vector((x, y, z)))
            rads.append(0.0052 * (1.0 - 0.72 * t) + 0.0014)
        seg = 6
        rings = []
        for idx, (p, r) in enumerate(zip(pts, rads)):
            tan = (pts[min(len(pts) - 1, idx + 1)] - pts[max(0, idx - 1)]).normalized()
            n1 = tan.cross(Vector((0, 0, 1)))
            if n1.length < 1e-4:
                n1 = Vector((1, 0, 0))
            n1.normalize()
            n2 = tan.cross(n1).normalized()
            rings.append([bm_t.verts.new(p + (n1 * math.cos(TAU * j / seg) + n2 * math.sin(TAU * j / seg)) * r) for j in range(seg)])
        for i in range(len(rings) - 1):
            for j in range(seg):
                jn = (j + 1) % seg
                f = bm_t.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
                f.smooth = True
                for loop in f.loops:
                    loop[uv_t].uv = (0.5, i / len(rings))
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    m_t = bpy.data.meshes.new('BeijaLuz_Tendrils_Mesh')
    bm_t.to_mesh(m_t)
    bm_t.free()
    tendril_obj = bpy.data.objects.new('BeijaLuz_Tendrils', m_t)
    bpy.context.collection.objects.link(tendril_obj)
    tendril_obj.data.materials.append(mat_tendril)
    return tail_obj, tendril_obj


def build_rig_and_animations(body_obj, beak_obj, eye_objs, feet_obj, wing_objs, tail_obj, tendril_obj):
    arm_data = bpy.data.armatures.new('BeijaLuz_Rig')
    arm = bpy.data.objects.new('BeijaLuz_Armature', arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')

    bone_specs = {
        'Root':     ((0, 0, 0),            (0, 0, 0.14),         None),
        'Body':     ((0, 0.08, 0.03),      (0, -0.08, 0.09),     'Root'),
        'Chest':    ((0, -0.08, 0.09),     (0, -0.20, 0.21),     'Body'),
        'Head':     ((0, -0.20, 0.21),     (0, -0.34, 0.33),     'Chest'),
        'Beak':     ((0, -0.34, 0.33),     (0, -0.68, 0.30),     'Head'),
        'WingL1':   ((-0.11, -0.02, 0.12), (-0.28, 0.06, 0.24),  'Chest'),
        'WingL2':   ((-0.28, 0.06, 0.24),  (-0.48, 0.18, 0.40),  'WingL1'),
        'WingL3':   ((-0.48, 0.18, 0.40),  (-0.68, 0.28, 0.56),  'WingL2'),
        'WingR1':   ((0.11, -0.02, 0.12),  (0.28, 0.06, 0.24),   'Chest'),
        'WingR2':   ((0.28, 0.06, 0.24),   (0.48, 0.18, 0.40),   'WingR1'),
        'WingR3':   ((0.48, 0.18, 0.40),   (0.68, 0.28, 0.56),   'WingR2'),
        'Tail1':    ((0, 0.25, -0.05),     (0, 0.54, -0.15),     'Body'),
        'Tail2':    ((0, 0.54, -0.15),     (0, 0.82, -0.26),     'Tail1'),
        'Tail3':    ((0, 0.82, -0.26),     (0, 1.10, -0.36),     'Tail2'),
    }
    eb = {}
    for bn, (head, tail, parent) in bone_specs.items():
        b = arm_data.edit_bones.new(bn)
        b.head = Vector(head)
        b.tail = Vector(tail)
        eb[bn] = b
    for bn, (_, _, parent) in bone_specs.items():
        if parent:
            eb[bn].parent = eb[parent]
    bpy.ops.object.mode_set(mode='OBJECT')

    def bind_smooth(obj, assign_fn):
        obj.parent = arm
        mod = obj.modifiers.new('Armature', 'ARMATURE')
        mod.object = arm
        vgs = {}
        for bn in bone_specs:
            vgs[bn] = obj.vertex_groups.new(name=bn)
        for v in obj.data.vertices:
            weights = assign_fn(v.co)
            s = sum(weights.values()) or 1.0
            for bn, w in weights.items():
                if w > 1e-4:
                    vgs[bn].add([v.index], w / s, 'REPLACE')

    # Smooth anatomical skinning across spine, wings, and tail!
    bind_smooth(body_obj, lambda p: (
        {'Head': 1.0} if p.y < -0.21 else
        {'Chest': max(0.0, (-0.02 - p.y) / 0.19), 'Body': max(0.0, (p.y + 0.21) / 0.19)} if p.y < -0.02 else
        {'Body': 1.0}
    ))
    bind_smooth(beak_obj, lambda p: {'Beak': 0.85, 'Head': 0.15})
    bind_smooth(feet_obj, lambda p: {'Body': 1.0})
    for bn, eo in eye_objs:
        bind_smooth(eo, lambda p, b=bn: {b: 1.0})

    for sname, wobj in wing_objs:
        def wing_w(p, sn=sname):
            ax = abs(p.x)
            if ax < 0.26:
                t = max(0.0, min(1.0, (ax - 0.11) / 0.15))
                return {f'Wing{sn}1': 1.0 - 0.35 * t, f'Wing{sn}2': 0.35 * t}
            elif ax < 0.48:
                t = max(0.0, min(1.0, (ax - 0.26) / 0.22))
                return {f'Wing{sn}1': max(0.0, 0.55 * (1.0 - t)), f'Wing{sn}2': 0.45 + 0.45 * (1.0 - t), f'Wing{sn}3': 0.55 * t}
            else:
                return {f'Wing{sn}2': 0.22, f'Wing{sn}3': 0.78}
        bind_smooth(wobj, wing_w)

    for tobj in (tail_obj, tendril_obj):
        def tail_w(p):
            y = p.y
            if y < 0.52:
                t = max(0.0, min(1.0, (y - 0.25) / 0.27))
                return {'Tail1': 1.0 - 0.35 * t, 'Tail2': 0.35 * t}
            elif y < 0.82:
                t = max(0.0, min(1.0, (y - 0.52) / 0.30))
                return {'Tail1': max(0.0, 0.45 * (1.0 - t)), 'Tail2': 0.55 + 0.35 * (1.0 - t), 'Tail3': 0.55 * t}
            else:
                return {'Tail2': 0.18, 'Tail3': 0.82}
        bind_smooth(tobj, tail_w)

    # Create all 6 fluid hummingbird animation clips!
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'

    def bake_clip(name, frames, pose_fn):
        act = bpy.data.actions.new(name)
        arm.animation_data_create()
        arm.animation_data.action = act
        for f in range(frames + 1):
            t = f / frames
            bpy.context.scene.frame_set(f + 1)
            for pb in arm.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_euler = (0, 0, 0)
            pose_fn(arm.pose.bones, t)
            for pb in arm.pose.bones:
                pb.keyframe_insert(data_path='location', frame=f + 1)
                pb.keyframe_insert(data_path='rotation_euler', frame=f + 1)
        track = arm.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, act)

    def flap_wings(pbs, phase, amp=0.58, sweep=0.22, flex=0.28):
        s = math.sin(phase)
        c = math.cos(phase)
        # Figure-8 hummingbird wingbeat!
        pbs['WingL1'].rotation_euler = (sweep * c, amp * s, 0.14 * c)
        pbs['WingR1'].rotation_euler = (sweep * c, -amp * s, -0.14 * c)
        pbs['WingL2'].rotation_euler = (0.08 * c, flex * math.sin(phase - 0.55), 0.0)
        pbs['WingR2'].rotation_euler = (0.08 * c, -flex * math.sin(phase - 0.55), 0.0)
        pbs['WingL3'].rotation_euler = (0.0, flex * 0.85 * math.sin(phase - 1.0), 0.0)
        pbs['WingR3'].rotation_euler = (0.0, -flex * 0.85 * math.sin(phase - 1.0), 0.0)

    def wave_tail(pbs, phase, amp=0.14, yaw_amp=0.08):
        pbs['Tail1'].rotation_euler = (amp * math.sin(phase), 0.0, yaw_amp * math.cos(phase))
        pbs['Tail2'].rotation_euler = (amp * 1.3 * math.sin(phase - 0.8), 0.0, yaw_amp * 1.2 * math.cos(phase - 0.8))
        pbs['Tail3'].rotation_euler = (amp * 1.6 * math.sin(phase - 1.6), 0.0, yaw_amp * 1.4 * math.cos(phase - 1.6))

    bake_clip('Hover', 24, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.0, 0.0, 0.045 * math.sin(t * TAU))),
        setattr(pbs['Body'], 'rotation_euler', (0.05 * math.sin(t * TAU), 0.0, 0.04 * math.cos(t * TAU))),
        setattr(pbs['Head'], 'rotation_euler', (-0.04 * math.sin(t * TAU), 0.0, 0.06 * math.sin(t * TAU))),
        flap_wings(pbs, t * TAU * 4.0, amp=0.58, sweep=0.22, flex=0.28),
        wave_tail(pbs, t * TAU, amp=0.12, yaw_amp=0.07),
    ))
    bake_clip('Dart', 20, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.0, -0.08 * math.sin(t * TAU), 0.025 * math.cos(t * TAU))),
        setattr(pbs['Body'], 'rotation_euler', (-0.28, 0.0, 0.0)),
        setattr(pbs['Head'], 'rotation_euler', (0.24, 0.0, 0.0)),
        flap_wings(pbs, t * TAU * 5.0, amp=0.66, sweep=0.32, flex=0.34),
        wave_tail(pbs, t * TAU * 2.0, amp=0.08, yaw_amp=0.05),
    ))
    bake_clip('Alert', 24, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.0, 0.0, 0.07 * math.sin(t * TAU * 2.0))),
        setattr(pbs['Head'], 'rotation_euler', (0.06, 0.16 * math.sin(t * TAU), 0.24 * math.sin(t * TAU))),
        flap_wings(pbs, t * TAU * 5.0, amp=0.64, sweep=0.26, flex=0.32),
        wave_tail(pbs, t * TAU * 2.0, amp=0.18, yaw_amp=0.12),
    ))
    bake_clip('Guide', 28, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.07 * math.sin(t * TAU), -0.05 * math.cos(t * TAU), 0.06 * math.sin(t * TAU * 2.0))),
        setattr(pbs['Body'], 'rotation_euler', (-0.12, 0.12 * math.sin(t * TAU), 0.18 * math.cos(t * TAU))),
        setattr(pbs['Head'], 'rotation_euler', (0.10, -0.08 * math.sin(t * TAU), -0.14 * math.cos(t * TAU))),
        flap_wings(pbs, t * TAU * 4.0, amp=0.60, sweep=0.24, flex=0.30),
        wave_tail(pbs, t * TAU * 2.0, amp=0.16, yaw_amp=0.16),
    ))
    bake_clip('Celebrate', 28, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.0, 0.0, 0.11 * math.sin(t * TAU * 2.0))),
        setattr(pbs['Root'], 'rotation_euler', (0.0, 0.0, t * TAU)),
        setattr(pbs['Body'], 'rotation_euler', (0.14 * math.sin(t * TAU * 2.0), 0.0, 0.0)),
        flap_wings(pbs, t * TAU * 5.0, amp=0.70, sweep=0.28, flex=0.35),
        wave_tail(pbs, t * TAU * 2.0, amp=0.22, yaw_amp=0.18),
    ))
    bake_clip('MagicAssist', 24, lambda pbs, t: (
        setattr(pbs['Root'], 'location', (0.0, 0.0, 0.08 + 0.05 * math.sin(t * TAU * 2.0))),
        setattr(pbs['Body'], 'rotation_euler', (0.22, 0.0, 0.0)),
        setattr(pbs['Head'], 'rotation_euler', (-0.18, 0.0, 0.0)),
        flap_wings(pbs, t * TAU * 6.0, amp=0.74, sweep=0.30, flex=0.38),
        wave_tail(pbs, t * TAU * 3.0, amp=0.24, yaw_amp=0.14),
    ))

    # Rest pose at Hover mid-upstroke for gorgeous studio presentation
    arm.animation_data.action = bpy.data.actions['Hover']
    bpy.context.scene.frame_set(4)
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def render_studio_views(arm):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 40
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.25

    world = bpy.data.worlds.new('BeijaStudioWorld')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.04, 0.09, 0.12, 1.0)
    bg.inputs['Strength'].default_value = 0.85

    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lo)
        return lo

    lights = [
        add_light('Key',  (-1.8, -2.2, 2.2), (48, 0, -38), 115, 1.4, (1.0, 0.95, 0.85)),
        add_light('Fill', (2.2, -1.2, 1.0),  (65, 0, 58),  42,  2.2, (0.68, 0.92, 0.96)),
        add_light('Rim',  (0.4, 2.4, 1.8),   (118, 0, 170), 85, 1.5, (0.45, 0.98, 0.90)),
    ]

    cam_d = bpy.data.cameras.new('StudioCam')
    cam_d.lens = 58
    cam = bpy.data.objects.new('StudioCam', cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def look_at(obj, target):
        direction = Vector(target) - obj.location
        obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    # Pose gracefully with wings elevated (Ref 03 silhouette!)
    bpy.context.view_layer.objects.active = arm
    arm.animation_data.action = bpy.data.actions['Hover']
    scene.frame_set(2)

    views = [
        ('01-beijaluz-front.jpg',      (0.0,  -1.85, 0.36), (0.0, 0.02, 0.16), 54),
        ('02-beijaluz-3q.jpg',         (-1.55, -1.65, 0.50), (0.0, 0.16, 0.14), 50),
        ('03-beijaluz-profile.jpg',    (2.65,  0.22, 0.22), (0.0, 0.22, 0.10), 46),
        ('04-beijaluz-fullbody.jpg',   (-2.05, -1.35, 0.65), (0.0, 0.24, 0.12), 45),
    ]
    for fname, loc, tgt, lens in views:
        cam.location = Vector(loc)
        cam_d.lens = lens
        look_at(cam, tgt)
        scene.render.filepath = str(OUT_RENDERS / fname)
        bpy.ops.render.render(write_still=True)

    for o in lights + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)


def main():
    clear_scene()
    img_body_al = load_image('beijaluz_body_albedo.png', 'sRGB')
    img_body_no = load_image('beijaluz_body_normal.png', 'Non-Color')
    img_body_ro = load_image('beijaluz_body_rough.png', 'Non-Color')
    img_body_em = load_image('beijaluz_body_emissive.png', 'sRGB')

    img_wing_al = load_image('beijaluz_wing_rgba.png', 'sRGB')
    img_wing_no = load_image('beijaluz_wing_normal.png', 'Non-Color')
    img_wing_em = load_image('beijaluz_wing_emissive.png', 'sRGB')

    img_tail_al = load_image('beijaluz_tail_rgba.png', 'sRGB')
    img_tail_no = load_image('beijaluz_tail_normal.png', 'Non-Color')
    img_tail_em = load_image('beijaluz_tail_emissive.png', 'sRGB')

    mat_body = make_mat('BeijaLuz_PlumageBody', albedo_img=img_body_al, normal_img=img_body_no, rough_img=img_body_ro, emissive_img=img_body_em, metallic=0.42, emissive_strength=0.45, coat=0.25)
    # Soften normal map on body so feathers feel silky & velvety (not scaly!)
    for node in mat_body.node_tree.nodes:
        if node.type == 'NORMAL_MAP':
            node.inputs['Strength'].default_value = 0.18
    mat_shoulder = make_mat('BeijaLuz_EmeraldShoulder', base_color=(0.10, 0.62, 0.46, 1.0), metallic=0.28, roughness=0.30, emissive_color=(0.12, 0.72, 0.56, 1.0), emissive_strength=0.28)
    mat_beak = make_mat('BeijaLuz_Beak', base_color=(0.14, 0.10, 0.08, 1.0), metallic=0.22, roughness=0.26, coat=0.35)
    mat_eye = make_mat('BeijaLuz_Eye', base_color=(0.02, 0.03, 0.04, 1.0), metallic=0.05, roughness=0.04, coat=0.85)
    mat_catch = make_mat('BeijaLuz_EyeCatchlight', base_color=(1.0, 0.98, 0.92, 1.0), roughness=0.05, emissive_color=(1.0, 0.96, 0.85, 1.0), emissive_strength=1.4)
    mat_rim = make_mat('BeijaLuz_GoldRim', base_color=(0.92, 0.74, 0.28, 1.0), metallic=0.35, roughness=0.28, emissive_color=(0.85, 0.65, 0.22, 1.0), emissive_strength=0.20)
    mat_wing = make_mat('BeijaLuz_WingFeathers', albedo_img=img_wing_al, normal_img=img_wing_no, emissive_img=img_wing_em, metallic=0.18, roughness=0.28, emissive_strength=0.58, alpha_mode='CLIP', double_sided=True)
    mat_tail = make_mat('BeijaLuz_TailPlumes', albedo_img=img_tail_al, normal_img=img_tail_no, emissive_img=img_tail_em, metallic=0.16, roughness=0.24, emissive_strength=0.82, alpha_mode='CLIP', double_sided=True)
    mat_tendril = make_mat('BeijaLuz_MagicTendrils', base_color=(0.14, 0.82, 0.74, 1.0), metallic=0.1, roughness=0.22, emissive_color=(0.18, 0.88, 0.78, 1.0), emissive_strength=0.68)

    body_obj = create_organic_hummingbird_body(mat_body)
    beak_obj = create_curved_beak(mat_beak)
    eye_objs = create_eyes_and_lids(mat_eye, mat_rim, mat_catch)
    feet_obj = create_tucked_feet(mat_beak)
    wing_objs = create_layered_wings(mat_wing, mat_shoulder)
    tail_obj, tendril_obj = create_flowing_luminous_tail(mat_tail, mat_tendril)

    arm = build_rig_and_animations(body_obj, beak_obj, eye_objs, feet_obj, wing_objs, tail_obj, tendril_obj)

    # Save editable .blend
    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_DIR / 'beijaluz_v4.blend'))

    # Export real playable spirit.glb
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        export_apply=False,
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_yup=True,
    )
    print(f'[PHASE1] Exported Beija-luz GLB: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')

    # Render 4 studio Cycles views of the EXACT same model!
    render_studio_views(arm)
    print('[PHASE1] Beija-luz 4 studio renders saved in', OUT_RENDERS)


if __name__ == '__main__':
    main()
