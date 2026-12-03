#!/usr/bin/env python3
"""Floresta do Brasil (OS-TVX-004 Fase 1 — Refs 04 & 05):
Constroi o cenario organico exuberante de fantasia estilizada:
  1. public/assets/forest-v2/environment.glb:
     - Terreno organico 72x72 sincronizado 1:1 com sampleBrazilExactHeight(x, z) + mapa PBR 2048x2048
       continuo (grama ensolarada, trilha de terra organica com pedras, leito de rio, encostas — ZERO faixas retangulares!)
     - Falesias rochosas em terracos com prateleiras de musgo aveludado emoldurando o vale norte e leste
     - Ruinas ancestrais em arenito musgoso (colunata oeste, arco-ponte sobre a cascata, escadarias de pedra,
       anel da arena, raizes trepadeiras e cipos pendentes — Ref 04 & 05!)
  2. public/assets/forest-v2/nature/brazil_canopy_tree.glb:
     - Arvore monumental brasileira (Jequitiba/Samauama) com raizes sapopemas, galhos curvos, cipos e
       28 buques de folhagem tropical pictorica (para THREE.InstancedMesh!)
  3. public/assets/forest-v2/nature/brazil_palm.glb:
     - Palmeira tropical elegante com tronco anelado curvo e 14 frondes arqueadas (Ref 05 — para THREE.InstancedMesh!)
  4. Salva art/phase1/sources/brazil_forest_v4.blend
"""
import math
import random
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_DIR = ROOT / 'art/phase1/textures'
SRC_DIR = ROOT / 'art/phase1/sources'
OUT_ENV = ROOT / 'public/assets/forest-v2/environment.glb'
OUT_NATURE = ROOT / 'public/assets/forest-v2/nature'
SRC_DIR.mkdir(parents=True, exist_ok=True)
OUT_NATURE.mkdir(parents=True, exist_ok=True)

TAU = math.tau


def sample_brazil_exact_height(x: float, z: float) -> float:
    """Formula 1:1 identica a sampleBrazilExactHeight em src/game/territories/terrainMath.ts!"""
    spring_dx = x - 10.5
    spring_dz = z - 4.5
    spring_basin = -0.72 * math.exp(-(spring_dx * spring_dx + spring_dz * spring_dz) / 22.0)

    stream_cx = 10.5 + 2.4 * math.sin(z * 0.14)
    stream_dist = abs(x - stream_cx)
    stream_mask = math.exp(-(stream_dist * stream_dist) / 5.2) if (-10.0 < z < 16.0) else 0.0
    stream_bed = -0.42 * stream_mask

    mirante_dx = x - 14.8
    mirante_dz = z + 5.5
    mirante_plateau = 1.65 * math.exp(-(mirante_dx * mirante_dx + mirante_dz * mirante_dz) / 28.0)

    ruins_dx = x + 13.5
    ruins_dz = z + 5.0
    ruins_terrace = 0.85 * math.exp(-(ruins_dx * ruins_dx + ruins_dz * ruins_dz) / 34.0)

    arena_dist = math.hypot(x, z + 16.5)
    arena_flat = min(1.0, max(0.0, (arena_dist - 7.5) / 5.5))

    portal_dais = 0.65 * math.exp(-(x * x + (z + 28.5) * (z + 28.5)) / 20.0)

    undulation = (0.28 * math.sin(x * 0.14 + z * 0.09) + 0.22 * math.cos(z * 0.16 - x * 0.08)) * arena_flat
    rim_radial = max(0.0, math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.0)
    valley_walls = min(8.5, rim_radial * rim_radial * 0.048)

    return (
        (spring_basin + stream_bed + mirante_plateau + ruins_terrace + undulation) * (0.2 + 0.8 * arena_flat)
        + portal_dais
        + valley_walls
    )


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
    base_color=(0.5, 0.5, 0.5, 1.0),
    metallic=0.02,
    roughness=0.82,
    alpha_mode='OPAQUE',
    double_sided=False,
    normal_strength=1.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = not double_sided
    if alpha_mode == 'CLIP':
        mat.blend_method = 'CLIP'
        mat.alpha_threshold = 0.42
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if albedo_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = albedo_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if alpha_mode == 'CLIP':
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    if rough_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = rough_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
    if normal_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = normal_img
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        nt.links.new(tex.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def add_tube(bm, uv_l, pts, rads, seg=8, ridge=0.10, uv_scale=0.6):
    pts = [Vector(p) for p in pts]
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
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            rr = r * (1.0 + ridge * math.sin(a * 5.0 + i * 0.7))
            ring.append(bm.verts.new(p + (n1 * math.cos(a) + n2 * math.sin(a)) * rr))
        rings.append((ring, acc * uv_scale))
    for i in range(n - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(j / seg, v0), ((j + 1) / seg, v0), ((j + 1) / seg, v1), (j / seg, v1)]):
                lp[uv_l].uv = uv


def add_curved_leaf_card(bm, uv_l, center, normal_dir, up_hint, width, height, bend=0.22):
    """Adiciona uma carta curva 3x3 de folhagem tropical com curvatura organica (zero plano duro!)."""
    n = normal_dir.normalized()
    right = up_hint.cross(n)
    if right.length < 1e-4:
        right = Vector((1, 0, 0)).cross(n)
    right.normalize()
    up = n.cross(right).normalized()

    grid = []
    for vi in range(3):
        v = vi / 2.0
        row = []
        for ui in range(3):
            u = ui / 2.0
            sx = (u - 0.5) * width
            sy = (v - 0.5) * height
            bulge = (1.0 - ((u - 0.5) * 2.0) ** 2 - ((v - 0.5) * 2.0) ** 2) * bend
            pt = center + right * sx + up * sy + n * bulge
            row.append(bm.verts.new(pt))
        grid.append(row)
    for vi in range(2):
        for ui in range(2):
            f = bm.faces.new((grid[vi][ui], grid[vi][ui + 1], grid[vi + 1][ui + 1], grid[vi + 1][ui]))
            f.smooth = True
            u0, u1 = ui / 2.0, (ui + 1) / 2.0
            v0, v1 = vi / 2.0, (vi + 1) / 2.0
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_l].uv = uv


# ==============================================================================
# 1. GIANT BRAZILIAN CANOPY TREE (InstancedMesh GLB — Jequitiba / Samauama)
# ==============================================================================
def build_canopy_tree_glb():
    clear_scene()
    mat_bark = make_mat(
        'BrazilTree_Bark',
        albedo_img=load_image('guardian_bark_albedo.png', 'sRGB'),
        normal_img=load_image('guardian_bark_normal.png', 'Non-Color'),
        rough_img=load_image('guardian_bark_rough.png', 'Non-Color'),
        roughness=0.86, normal_strength=1.0,
    )
    mat_foliage = make_mat(
        'BrazilTree_CanopyLeaves',
        albedo_img=load_image('brazil_canopy_rgba.png', 'sRGB'),
        roughness=0.62, alpha_mode='CLIP', double_sided=True,
    )
    mat_vine = make_mat('BrazilTree_Vines', base_color=(0.18, 0.38, 0.14, 1.0), roughness=0.78)

    bm_wood = bmesh.new()
    uv_w = bm_wood.loops.layers.uv.verify()

    # Main curving monumental trunk (height ~8.2m to crown fork!)
    trunk_pts = [
        (0.0, 0.0, -0.4),
        (0.05, 0.03, 1.2),
        (0.16, -0.08, 3.2),
        (0.08, -0.14, 5.4),
        (-0.04, -0.06, 7.4),
    ]
    add_tube(bm_wood, uv_w, trunk_pts, [0.88, 0.64, 0.52, 0.44, 0.34], seg=12, ridge=0.14, uv_scale=0.35)

    # 5 Buttress sapopema roots flaring gracefully into the forest floor!
    for i in range(5):
        a = TAU * i / 5.0 + 0.3
        ca, sa = math.cos(a), math.sin(a)
        add_tube(
            bm_wood, uv_w,
            [(ca * 0.42, sa * 0.42, 2.2), (ca * 0.95, sa * 0.95, 0.72), (ca * 1.65, sa * 1.65, 0.12), (ca * 2.15, sa * 2.15, -0.35)],
            [0.34, 0.28, 0.18, 0.06], seg=8, ridge=0.15, uv_scale=0.45,
        )

    # 6 Sweeping wide-spreading crown boughs + secondary branches
    bough_tips = []
    bough_specs = [
        (0.0,   4.4, 9.6, 0.28),
        (1.05,  4.8, 9.2, 0.26),
        (2.15,  4.2, 9.8, 0.26),
        (3.25,  4.6, 9.0, 0.25),
        (4.35,  4.3, 9.5, 0.26),
        (5.40,  3.8, 10.2, 0.24),
    ]
    for ang, reach, top_z, r0 in bough_specs:
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = Vector((-0.02, -0.04, 6.4))
        p1 = Vector((ca * reach * 0.42, sa * reach * 0.42, 7.6 + (top_z - 9.0) * 0.3))
        p2 = Vector((ca * reach * 0.78, sa * reach * 0.78, top_z - 0.5))
        p3 = Vector((ca * reach, sa * reach, top_z))
        add_tube(bm_wood, uv_w, [p0, p1, p2, p3], [r0, r0 * 0.72, r0 * 0.45, 0.08], seg=8, ridge=0.10, uv_scale=0.5)
        bough_tips.append((p2, 2.8))
        bough_tips.append((p3, 3.2))
        # Forked secondary branch
        ang2 = ang + 0.42
        p_sub = p1 + Vector((math.cos(ang2) * reach * 0.48, math.sin(ang2) * reach * 0.48, 1.5))
        add_tube(bm_wood, uv_w, [p1, (p1 + p_sub) * 0.5 + Vector((0, 0, 0.35)), p_sub], [r0 * 0.55, r0 * 0.32, 0.06], seg=7, ridge=0.08)
        bough_tips.append((p_sub, 2.5))
    bough_tips.append((Vector((0.0, 0.0, 10.6)), 3.6))

    bmesh.ops.recalc_face_normals(bm_wood, faces=bm_wood.faces)
    m_wood = bpy.data.meshes.new('BrazilTree_Trunk_Mesh')
    bm_wood.to_mesh(m_wood)
    bm_wood.free()
    o_wood = bpy.data.objects.new('BrazilTree_Trunk', m_wood)
    bpy.context.collection.objects.link(o_wood)
    o_wood.data.materials.append(mat_bark)

    # Lush Painterly Canopy Foliage Boughs (crossed organic curved bough clusters!)
    bm_leaf = bmesh.new()
    uv_l = bm_leaf.loops.layers.uv.verify()
    rng = random.Random(501)
    for center, sz in bough_tips:
        for k in range(3):
            yaw = rng.uniform(0, TAU)
            tilt = rng.uniform(0.18, 0.62)
            nd = Vector((math.cos(yaw) * math.cos(tilt), math.sin(yaw) * math.cos(tilt), math.sin(tilt)))
            off = Vector((rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), rng.uniform(-0.25, 0.45)))
            add_curved_leaf_card(bm_leaf, uv_l, center + off, nd, Vector((0, 0, 1)), sz * rng.uniform(0.95, 1.25), sz * rng.uniform(0.85, 1.15), bend=0.35)
        # Crown top umbrella card
        add_curved_leaf_card(bm_leaf, uv_l, center + Vector((0, 0, 0.55)), Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 1.0)), Vector((0, 1, 0)), sz * 1.15, sz * 1.15, bend=0.45)

    bmesh.ops.recalc_face_normals(bm_leaf, faces=bm_leaf.faces)
    m_leaf = bpy.data.meshes.new('BrazilTree_Leaves_Mesh')
    bm_leaf.to_mesh(m_leaf)
    bm_leaf.free()
    o_leaf = bpy.data.objects.new('BrazilTree_Leaves', m_leaf)
    bpy.context.collection.objects.link(o_leaf)
    o_leaf.data.materials.append(mat_foliage)

    # Delicate hanging jungle lianas draping down from the main limbs (Ref 04 & 05!)
    bm_v = bmesh.new()
    uv_v = bm_v.loops.layers.uv.verify()
    for idx in range(7):
        ang = idx * (TAU / 7.0) + 0.5
        r_v = rng.uniform(2.2, 3.8)
        vx, vy = math.cos(ang) * r_v, math.sin(ang) * r_v
        z_top = rng.uniform(7.6, 8.8)
        z_bot = rng.uniform(3.2, 4.8)
        add_tube(bm_v, uv_v, [(vx, vy, z_top), (vx + 0.14, vy - 0.10, (z_top + z_bot) * 0.5), (vx - 0.08, vy + 0.12, z_bot)], [0.035, 0.026, 0.014], seg=5, ridge=0.0)
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    m_v = bpy.data.meshes.new('BrazilTree_Vines_Mesh')
    bm_v.to_mesh(m_v)
    bm_v.free()
    o_v = bpy.data.objects.new('BrazilTree_Vines', m_v)
    bpy.context.collection.objects.link(o_v)
    o_v.data.materials.append(mat_vine)

    # Export clean multi-primitive GLB
    out_path = OUT_NATURE / 'brazil_canopy_tree.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(out_path), export_format='GLB', export_materials='EXPORT', export_yup=True)
    print(f'[PHASE1] Exported {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)')


# ==============================================================================
# 2. TROPICAL PALM TREE (InstancedMesh GLB — Ref 05 Signature!)
# ==============================================================================
def build_tropical_palm_glb():
    clear_scene()
    mat_bark = make_mat(
        'BrazilPalm_Trunk',
        albedo_img=load_image('guardian_bark_albedo.png', 'sRGB'),
        normal_img=load_image('guardian_bark_normal.png', 'Non-Color'),
        roughness=0.86,
    )
    mat_frond = make_mat(
        'BrazilPalm_Fronds',
        albedo_img=load_image('brazil_palm_rgba.png', 'sRGB'),
        roughness=0.55, alpha_mode='CLIP', double_sided=True,
    )

    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.verify()
    pts = []
    rads = []
    for i in range(12):
        t = i / 11.0
        x = 0.55 * math.sin(t * math.pi * 0.65)
        y = 0.22 * (t ** 1.5)
        z = -0.25 + t * 5.6
        pts.append((x, y, z))
        rads.append(0.24 * (1.0 - 0.52 * t) + 0.015 * math.sin(i * 3.0))
    add_tube(bm_t, uv_t, pts, rads, seg=9, ridge=0.05, uv_scale=0.65)
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    m_t = bpy.data.meshes.new('BrazilPalm_Trunk_Mesh')
    bm_t.to_mesh(m_t)
    bm_t.free()
    o_t = bpy.data.objects.new('BrazilPalm_Trunk', m_t)
    bpy.context.collection.objects.link(o_t)
    o_t.data.materials.append(mat_bark)

    # 13 Gracefully arching tropical palm fronds radiating from crown (0.55, 0.22, 5.35)
    crown = Vector((0.55, 0.22, 5.32))
    bm_f = bmesh.new()
    uv_f = bm_f.loops.layers.uv.verify()
    for tier, (cnt, lift, flen, fw) in enumerate([(7, 0.52, 2.75, 1.05), (6, 0.92, 2.25, 0.92)]):
        for i in range(cnt):
            ang = TAU * i / cnt + tier * 0.45
            d_h = Vector((math.cos(ang), math.sin(ang), 0.0))
            lat = Vector((-math.sin(ang), math.cos(ang), 0.0))
            grid = []
            for li in range(8):
                v = li / 7.0
                # Graceful outward & downward palm frond arch!
                c = crown + d_h * (v * flen) + Vector((0, 0, lift * flen * 0.45 * math.sin(v * math.pi * 0.85) - 0.72 * (v ** 2.2)))
                row = []
                for wi in range(3):
                    u = wi / 2.0
                    s = (u - 0.5) * 2.0
                    droop = -abs(s) * 0.14 * fw
                    row.append(bm_f.verts.new(c + lat * (s * fw * 0.5) + Vector((0, 0, droop))))
                grid.append(row)
            for li in range(7):
                v0, v1 = li / 7.0, (li + 1) / 7.0
                for wi in range(2):
                    u0, u1 = wi / 2.0, (wi + 1) / 2.0
                    f = bm_f.faces.new((grid[li][wi], grid[li][wi + 1], grid[li + 1][wi + 1], grid[li + 1][wi]))
                    f.smooth = True
                    for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                        lp[uv_f].uv = uv
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    m_f = bpy.data.meshes.new('BrazilPalm_Fronds_Mesh')
    bm_f.to_mesh(m_f)
    bm_f.free()
    o_f = bpy.data.objects.new('BrazilPalm_Fronds', m_f)
    bpy.context.collection.objects.link(o_f)
    o_f.data.materials.append(mat_frond)

    out_path = OUT_NATURE / 'brazil_palm.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(out_path), export_format='GLB', export_materials='EXPORT', export_yup=True)
    print(f'[PHASE1] Exported {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)')


# ==============================================================================
# 3. FLORESTA DO BRASIL ENVIRONMENT (environment.glb — Ref 04 & 05!)
# ==============================================================================
def add_sculpted_cliff_slab(bm, uv_l, center, rx, ry, rz, yaw=0.0, seed=1):
    """Cria uma falesia rochosa organica facetada em camadas naturais (Ref 05)."""
    res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    rot_m = Euler((0, 0, yaw)).to_matrix()
    c_vec = Vector(center)
    for v in res['verts']:
        p = v.co.copy()
        # Flatten top slightly for mossy ledge terrace!
        if p.z > 0.35:
            p.z = 0.35 + (p.z - 0.35) * 0.45
        # Stratified horizontal cliff bands + organic rock crags
        strata = 1.0 + 0.14 * math.sin(p.z * 7.5 + seed) + 0.12 * math.cos(p.x * 4.5 + p.y * 5.2 + seed * 1.7)
        p = Vector((p.x * rx * strata, p.y * ry * strata, p.z * rz))
        p = rot_m @ p + c_vec
        v.co = p
    for f in bm.faces:
        if all(v in res['verts'] for v in f.verts):
            f.smooth = True
            for lp in f.loops:
                lp[uv_l].uv = ((lp.vert.co.x + lp.vert.co.y) * 0.16, lp.vert.co.z * 0.18)


def add_weathered_block(bm, uv_l, center, sx, sy, sz, yaw=0.0, bevel=0.08):
    """Bloco de cantaria ancestral com arestas chanfradas e desgaste organico."""
    res = bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler((0, 0, yaw)).to_matrix()
    c_vec = Vector(center)
    verts = res['verts']
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        # Subtle weathering jitter
        wob = 0.03 * math.sin(p.x * 3.1 + p.z * 2.7 + center[0])
        p.x += wob
        p.y -= wob * 0.8
        v.co = rot_m @ p + c_vec
    edges = [e for e in bm.edges if e.verts[0] in verts and e.verts[1] in verts]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    for f in bm.faces:
        if any(v in verts for v in f.verts):
            f.smooth = False
            n = f.normal
            for lp in f.loops:
                co = lp.vert.co
                if abs(n.z) > 0.7:
                    lp[uv_l].uv = (co.x * 0.35, co.y * 0.35)
                elif abs(n.x) > abs(n.y):
                    lp[uv_l].uv = (co.y * 0.35, co.z * 0.35)
                else:
                    lp[uv_l].uv = (co.x * 0.35, co.z * 0.35)


def build_brazil_environment_glb():
    clear_scene()
    mat_terrain = make_mat(
        'Brazil_OrganicTerrain',
        albedo_img=load_image('brazil_terrain_albedo.png', 'sRGB'),
        normal_img=load_image('brazil_terrain_normal.png', 'Non-Color'),
        rough_img=load_image('brazil_terrain_rough.png', 'Non-Color'),
        roughness=0.86, normal_strength=0.85,
    )
    mat_stone = make_mat(
        'Brazil_AncientRuinsStone',
        albedo_img=load_image('brazil_stone_albedo.png', 'sRGB'),
        normal_img=load_image('brazil_stone_normal.png', 'Non-Color'),
        rough_img=load_image('brazil_stone_rough.png', 'Non-Color'),
        roughness=0.84, normal_strength=1.15,
    )
    mat_moss = make_mat(
        'Brazil_CliffMossCap',
        albedo_img=load_image('guardian_moss_albedo.png', 'sRGB'),
        normal_img=load_image('guardian_moss_normal.png', 'Non-Color'),
        rough_img=load_image('guardian_moss_rough.png', 'Non-Color'),
        roughness=0.88, normal_strength=0.9,
    )
    mat_roots = make_mat(
        'Brazil_OvergrownRoots',
        albedo_img=load_image('guardian_bark_albedo.png', 'sRGB'),
        normal_img=load_image('guardian_bark_normal.png', 'Non-Color'),
        rough_img=load_image('guardian_bark_rough.png', 'Non-Color'),
        roughness=0.85,
    )

    # 1. Exact 1:1 Organic Terrain Mesh (Blender: X = Three X, Y = -Three Z, Z = Three Y!)
    # Wait: in Blender glTF export with export_yup=True:
    #   glTF X = Blender X
    #   glTF Y = Blender Z
    #   glTF Z = -Blender Y  ==>  Blender Y = -Three Z !
    # Let's verify this coordinate mapping carefully!
    # In Three.js: x in [-38, 38], z_three in [-43, 33], y_three = sampleBrazilExactHeight(x, z_three).
    # So in Blender: bx = x, by = -z_three, bz = y_three!
    N = 76
    bm_terr = bmesh.new()
    uv_t = bm_terr.loops.layers.uv.verify()
    grid = []
    for iz in range(N + 1):
        vz = iz / N
        z_three = -43.0 + vz * 76.0
        row = []
        for ix in range(N + 1):
            ux = ix / N
            x_three = -38.0 + ux * 76.0
            h = sample_brazil_exact_height(x_three, z_three)
            row.append(bm_terr.verts.new(Vector((x_three, -z_three, h))))
        grid.append(row)

    for iz in range(N):
        v0 = 1.0 - iz / N
        v1 = 1.0 - (iz + 1) / N
        for ix in range(N):
            u0 = ix / N
            u1 = (ix + 1) / N
            # Winding so normal points +Z (up!)
            f = bm_terr.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_t].uv = uv
    bmesh.ops.recalc_face_normals(bm_terr, faces=bm_terr.faces)
    # Ensure normals face upward (+Z)
    for f in bm_terr.faces:
        if f.normal.z < 0:
            f.normal_flip()
    m_terr = bpy.data.meshes.new('Brazil_Terrain_Mesh')
    bm_terr.to_mesh(m_terr)
    bm_terr.free()
    o_terr = bpy.data.objects.new('Brazil_Terrain', m_terr)
    bpy.context.collection.objects.link(o_terr)
    o_terr.data.materials.append(mat_terrain)

    # 2. Towering Layered Mossy Cliffs framing the Northern & Eastern Waterfall Valley (Ref 04 & 05!)
    bm_cliff = bmesh.new()
    uv_c = bm_cliff.loops.layers.uv.verify()
    bm_moss = bmesh.new()
    uv_m = bm_moss.loops.layers.uv.verify()

    # Format: (x_three, z_three, rx, ry, height, yaw)
    cliff_specs = [
        # Dramatic Northern Cathedral Waterfall Cliffs behind Portal (-28.5 -> -36..-44)
        (-18.0, -37.0, 9.5, 6.5, 13.5, 0.25),
        ( -7.5, -40.5, 8.2, 5.8, 16.5, -0.15),
        (  0.0, -43.0, 9.8, 6.2, 18.8, 0.05),   # central temple waterfall crag (Ref 04/05!)
        (  8.8, -40.0, 8.5, 6.0, 16.2, 0.20),
        ( 19.5, -36.5, 9.8, 6.8, 14.0, -0.30),
        # Eastern Waterfall Cliff Alcove (Ref 05 cascading falls into turquoise stream x~11..15!)
        ( 20.5, -14.5, 7.2, 6.5, 12.2, 0.40),
        ( 23.0,  -6.5, 6.8, 7.2, 11.4, -0.20),
        ( 24.5,   3.5, 7.5, 7.8, 10.5, 0.15),
        ( 23.5,  14.5, 7.2, 6.5,  8.8, -0.35),
        # Western Mossy Sanctuary Cliffs
        (-24.5, -24.0, 7.6, 7.2, 12.6, -0.25),
        (-25.5, -11.5, 7.2, 8.2, 11.8, 0.30),
        (-25.0,   2.0, 7.5, 7.8, 10.2, -0.15),
        (-22.5,  15.5, 7.0, 6.8,  8.6, 0.25),
    ]
    for idx, (xt, zt, rx, ry, h, yaw) in enumerate(cliff_specs):
        by = -zt
        base_z = sample_brazil_exact_height(xt, zt) - 1.5
        add_sculpted_cliff_slab(bm_cliff, uv_c, (xt, by, base_z + h * 0.42), rx, ry, h * 0.56, yaw=yaw, seed=idx + 11)
        # Lush verdant moss shelf crowning the cliff ledge (Ref 05!)
        add_sculpted_cliff_slab(bm_moss, uv_m, (xt, by, base_z + h * 0.86), rx * 0.92, ry * 0.88, 1.35, yaw=yaw, seed=idx + 41)

    bmesh.ops.recalc_face_normals(bm_cliff, faces=bm_cliff.faces)
    m_cl = bpy.data.meshes.new('Brazil_Cliffs_Mesh')
    bm_cliff.to_mesh(m_cl)
    bm_cliff.free()
    o_cl = bpy.data.objects.new('Brazil_Cliffs', m_cl)
    bpy.context.collection.objects.link(o_cl)
    o_cl.data.materials.append(mat_stone)

    bmesh.ops.recalc_face_normals(bm_moss, faces=bm_moss.faces)
    m_ms = bpy.data.meshes.new('Brazil_CliffMoss_Mesh')
    bm_moss.to_mesh(m_ms)
    bm_moss.free()
    o_ms = bpy.data.objects.new('Brazil_CliffMoss', m_ms)
    bpy.context.collection.objects.link(o_ms)
    o_ms.data.materials.append(mat_moss)

    # 3. Overgrown Ancient Sanctuary Ruins, Stone Bridge Archway, Terraced Steps & Fluted Pillars (Ref 04 & 05!)
    bm_ruin = bmesh.new()
    uv_r = bm_ruin.loops.layers.uv.verify()
    bm_rv = bmesh.new()
    uv_rv = bm_rv.loops.layers.uv.verify()

    # A. Iconic Overgrown Ancient Stone Bridge-Arch spanning the Waterfall Gorge (x=11.4, z=-10.8 — Ref 05!)
    bx_br, bz_br = 11.4, -10.8
    by_br = -bz_br
    h_br = sample_brazil_exact_height(bx_br, bz_br)
    # Left & right terraced temple piers
    add_weathered_block(bm_ruin, uv_r, (bx_br - 3.6, by_br, h_br + 2.4), 2.4, 2.6, 5.4, yaw=-0.16, bevel=0.14)
    add_weathered_block(bm_ruin, uv_r, (bx_br + 3.6, by_br, h_br + 2.8), 2.8, 2.8, 6.2, yaw=-0.16, bevel=0.14)
    # Arched lintel bridge deck connecting the waterfall cliffs!
    add_weathered_block(bm_ruin, uv_r, (bx_br, by_br, h_br + 5.2), 9.6, 2.3, 1.15, yaw=-0.16, bevel=0.12)
    add_weathered_block(bm_ruin, uv_r, (bx_br, by_br, h_br + 6.0), 10.2, 2.6, 0.45, yaw=-0.16, bevel=0.08)
    # Draping ancient roots across the waterfall bridge!
    add_tube(bm_rv, uv_rv, [(bx_br - 4.2, by_br - 1.1, h_br + 5.9), (bx_br - 2.6, by_br - 1.25, h_br + 3.8), (bx_br - 2.2, by_br - 1.1, h_br + 0.6)], [0.22, 0.16, 0.08], seg=7)
    add_tube(bm_rv, uv_rv, [(bx_br + 3.8, by_br - 1.2, h_br + 6.1), (bx_br + 2.4, by_br - 1.35, h_br + 4.1), (bx_br + 2.6, by_br - 1.1, h_br + 0.8)], [0.24, 0.17, 0.08], seg=7)

    # B. Western Ancient Sanctuary Terrace ("Santuário Oeste — Ruínas do Saber", x=-13.5, z=-5.0 — Ref 04!)
    wx, wz = -14.2, -5.2
    wy = -wz
    wh = sample_brazil_exact_height(wx, wz)
    add_weathered_block(bm_ruin, uv_r, (wx, wy, wh + 0.25), 6.4, 7.6, 0.75, yaw=0.22, bevel=0.10)
    # 4 Weathered sanctuary columns + broken carved architrave lintel
    for cx_o, cy_o, ch in [(-2.2, -2.6, 5.2), (-2.2, 2.6, 4.6), (2.2, -2.6, 3.8), (2.2, 2.6, 5.4)]:
        px = wx + cx_o * math.cos(0.22) - cy_o * math.sin(0.22)
        py = wy + cx_o * math.sin(0.22) + cy_o * math.cos(0.22)
        add_weathered_block(bm_ruin, uv_r, (px, py, wh + 0.8), 1.15, 1.15, 0.55, yaw=0.22, bevel=0.06)
        add_tube(bm_ruin, uv_r, [(px, py, wh + 1.0), (px, py, wh + 1.0 + ch)], [0.46, 0.40], seg=12, ridge=0.05, uv_scale=0.35)
        add_weathered_block(bm_ruin, uv_r, (px, py, wh + 1.0 + ch + 0.2), 1.22, 1.22, 0.42, yaw=0.22, bevel=0.06)
    # Spanning carved lintel beam across back columns
    add_weathered_block(bm_ruin, uv_r, (wx - 2.1, wy + 0.4, wh + 6.1), 1.4, 6.2, 0.85, yaw=0.22, bevel=0.09)
    # Twining giant roots embracing the western temple columns!
    add_tube(bm_rv, uv_rv, [(wx - 3.6, wy - 2.8, wh), (wx - 2.0, wy - 2.2, wh + 3.2), (wx - 1.6, wy + 1.6, wh + 6.3), (wx - 2.4, wy + 3.4, wh + 2.5)], [0.28, 0.20, 0.16, 0.10], seg=7)

    # C. Ancient Sunlit Stepped Stone Stairs along the Trail & Leading to Arena + Portal Dais (Ref 05!)
    for step_i, z_st in enumerate([10.5, 9.2, 7.9, -4.5, -5.8, -23.5, -24.6, -25.7]):
        x_st = 1.4 * math.sin(z_st * 0.16) if z_st > -10 else 0.0
        h_st = sample_brazil_exact_height(x_st, z_st)
        add_weathered_block(bm_ruin, uv_r, (x_st, -z_st, h_st + 0.04), 3.4, 0.95, 0.22, yaw=0.08 * math.cos(z_st * 0.2), bevel=0.04)

    # D. Sculpted Mossy Sanctuary Ring Stones & Ruined Monolith Arches framing the Arena (z=-16.5)
    for k in range(8):
        ang = TAU * k / 8.0 + 0.38
        # Leave front entrance & portal exit clear!
        if abs(math.sin(ang)) < 0.28:
            continue
        ax = math.cos(ang) * 10.6
        az = -16.5 + math.sin(ang) * 10.6
        ah = sample_brazil_exact_height(ax, az)
        mh = 2.6 + (k % 3) * 1.15
        add_weathered_block(bm_ruin, uv_r, (ax, -az, ah + mh * 0.48), 1.25, 1.05, mh, yaw=ang + 1.57, bevel=0.10)
        # Wrapped root vine curling up each arena monolith
        add_tube(bm_rv, uv_rv, [(ax + 0.5, -az - 0.4, ah), (ax - 0.3, -az + 0.4, ah + mh * 0.55), (ax + 0.2, -az, ah + mh * 0.92)], [0.14, 0.10, 0.05], seg=6)

    # E. Distant Temple Citadel Silhouette atop the Northern Cliff (Ref 04 & 05 depth focal point!)
    tx, tz = 0.0, -40.8
    ty = -tz
    th = 13.8
    add_weathered_block(bm_ruin, uv_r, (tx, ty, th), 11.5, 6.5, 5.2, yaw=0.0, bevel=0.16)
    add_weathered_block(bm_ruin, uv_r, (tx, ty, th + 4.4), 7.2, 4.8, 4.6, yaw=0.0, bevel=0.14)
    add_weathered_block(bm_ruin, uv_r, (tx, ty, th + 7.8), 4.2, 3.6, 3.2, yaw=0.0, bevel=0.12)
    add_weathered_block(bm_ruin, uv_r, (tx - 6.8, ty + 0.8, th - 0.6), 4.2, 4.2, 4.4, yaw=0.18, bevel=0.12)
    add_weathered_block(bm_ruin, uv_r, (tx + 6.8, ty + 0.8, th - 0.6), 4.2, 4.2, 4.4, yaw=-0.18, bevel=0.12)

    bmesh.ops.recalc_face_normals(bm_ruin, faces=bm_ruin.faces)
    m_ru = bpy.data.meshes.new('Brazil_SanctuaryRuins_Mesh')
    bm_ruin.to_mesh(m_ru)
    bm_ruin.free()
    o_ru = bpy.data.objects.new('Brazil_SanctuaryRuins', m_ru)
    bpy.context.collection.objects.link(o_ru)
    o_ru.data.materials.append(mat_stone)

    bmesh.ops.recalc_face_normals(bm_rv, faces=bm_rv.faces)
    m_rv = bpy.data.meshes.new('Brazil_RuinsRoots_Mesh')
    bm_rv.to_mesh(m_rv)
    bm_rv.free()
    o_rv = bpy.data.objects.new('Brazil_RuinsRoots', m_rv)
    bpy.context.collection.objects.link(o_rv)
    o_rv.data.materials.append(mat_roots)

    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_DIR / 'brazil_forest_v4.blend'))

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_ENV),
        export_format='GLB',
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_yup=True,
    )
    print(f'[PHASE1] Exported Floresta do Brasil environment: {OUT_ENV} ({OUT_ENV.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    build_canopy_tree_glb()
    build_tropical_palm_glb()
    build_brazil_environment_glb()
