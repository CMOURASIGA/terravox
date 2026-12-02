"""Reconstrucao do Portal das Aguas, Marcos do Saber, Nascente Comprometida e Semente de Luz V2.
OS-TVX-002 - NC-002 / Secoes 14 e 15.
- Portal das Aguas (portal.glb): dois monolitos assimetricos erodidos de granito PBR, lintel fraturado,
  raizes entrelacadas abracando os pilares, bromelias vivas, degraus antigos e runas turquesa gravadas.
- Marco do Saber (shrine.glb): estela ancestral esculpida com musgo, raizes e cristal natural.
- Nascente Comprometida (spring.glb): bacia de pedras musgosas escalonadas com raizes ciliares e bromelias.
- Semente de Luz (relic.glb): capsula botanica organica esculpida em espiral com nucleo bioluminescente.

Uso: blender -b -P art/v2/build_portal_props_v2.py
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


def paint_rune_pillar_textures():
    albedo = OUT_TEX_DIR / 'portal_runes_albedo.png'
    emit = OUT_TEX_DIR / 'portal_runes_emit.png'
    w, h = 512, 1024
    img = Image.new('RGB', (w, h), (44, 50, 46))
    d = ImageDraw.Draw(img)
    rng = random.Random(303)
    for _ in range(3200):
        x, y = rng.randint(0, w - 1), rng.randint(0, h - 1)
        v = rng.randint(-14, 14)
        d.rectangle([x, y, x + 5, y + 5], fill=(max(16, 44 + v), max(20, 50 + v), max(18, 46 + v)))

    em = Image.new('RGB', (w, h), (0, 0, 0))
    ed = ImageDraw.Draw(em)
    # Original TerraVox water-spiral & river geometric glyphs carved vertically
    for idx in range(7):
        cy = 120 + idx * 125
        cx = w // 2
        if idx % 3 == 0:
            ed.polygon([(cx, cy - 36), (cx + 44, cy), (cx, cy + 36), (cx - 44, cy)], outline=(72, 245, 235), width=9)
            ed.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(120, 255, 245))
        elif idx % 3 == 1:
            ed.arc([cx - 48, cy - 28, cx + 48, cy + 28], 180, 360, fill=(72, 245, 235), width=9)
            ed.arc([cx - 48, cy - 6, cx + 48, cy + 44], 180, 360, fill=(72, 245, 235), width=9)
        else:
            ed.polygon([(cx, cy - 34), (cx + 42, cy + 26), (cx - 42, cy + 26)], outline=(72, 245, 235), width=9)
            ed.line([(cx, cy - 12), (cx, cy + 22)], fill=(120, 255, 245), width=7)
    em = em.filter(ImageFilter.GaussianBlur(radius=2.2))

    # Blend subtle glowing etchings into stone albedo
    ipx, epx = img.load(), em.load()
    for y in range(h):
        for x in range(w):
            er, eg, eb = epx[x, y]
            if eg > 16:
                r, g, b = ipx[x, y]
                ipx[x, y] = (min(255, int(r * 0.4 + er * 0.7)), min(255, int(g * 0.4 + eg * 0.7)), min(255, int(b * 0.4 + eb * 0.7)))

    img.save(albedo)
    em.save(emit)
    return albedo, emit


def create_carved_monolith(name, base_pos, height, width, depth, tilt_x, seed):
    bm = bmesh.new()
    rings = []
    n_u = 16
    n_v = 12
    for j in range(n_v):
        t = j / (n_v - 1)
        z = t * height
        # Wider weathered base, organic stepped erosion toward top
        taper = 1.08 - 0.32 * (t ** 1.25)
        cx = tilt_x * (t ** 1.35)
        ring = []
        for i in range(n_u):
            a = TAU * i / n_u
            # Chamfered rectangular monolith cross-section
            ca, sa = math.cos(a), math.sin(a)
            sx = math.copysign(abs(ca) ** 0.55, ca) * (width * 0.5 * taper)
            sy = math.copysign(abs(sa) ** 0.55, sa) * (depth * 0.5 * taper)
            n = noise.noise(Vector((sx * 1.4 + seed, sy * 1.4, z * 0.9 + seed)))
            crag = 1.0 + 0.14 * n
            ring.append(bm.verts.new((base_pos[0] + cx + sx * crag, base_pos[1] + sy * crag, base_pos[2] + z)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for j in range(n_v - 1):
        for i in range(n_u):
            ni = (i + 1) % n_u
            f = bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
            f.smooth = True
    bm.faces.new(list(reversed(rings[0]))).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    apply_box_uv(obj, scale=0.45)
    return obj


def build_portal():
    reset_scene()
    rune_albedo, rune_emit = paint_rune_pillar_textures()

    mat_stone = make_pbr_material('Portal_Granite_PBR', tex_id='dark_rock', base_hex='#66736A', tint_strength=0.30, roughness=0.82, normal_strength=0.95, uv_scale=(1.2, 1.2))
    mat_moss = make_pbr_material('Portal_MossStone_PBR', tex_id='aerial_grass_rock', base_hex='#52734A', tint_strength=0.35, roughness=0.86, normal_strength=0.9, uv_scale=(1.4, 1.4))
    mat_bark = make_pbr_material('Portal_RootBark_PBR', tex_id='bark_brown_01', base_hex='#5E4432', tint_strength=0.35, roughness=0.88, normal_strength=0.95, uv_scale=(2.0, 4.0))
    mat_runes = make_image_pbr_material('Portal_Runes_PBR', rune_albedo, roughness=0.68, normal_cc0_id='dark_rock', normal_strength=0.6, uv_scale=(1.0, 2.0), emission_image_path=rune_emit, emission_strength=1.7)
    mat_leaf = make_pbr_material('Portal_Leaf_PBR', base_hex='#2C663A', roughness=0.60, double_sided=True)
    mat_brom = make_pbr_material('Portal_BromRed_PBR', base_hex='#CC4638', roughness=0.50, double_sided=True)

    # Asymmetric ancient stone monolith pillars leaning gently toward an organic arch
    left_p = create_carved_monolith('Portal_Monolith_L', (-2.45, 0.0, -0.15), 5.3, 1.45, 1.35, 0.65, 1.7)
    left_p.data.materials.append(mat_stone)
    right_p = create_carved_monolith('Portal_Monolith_R', (2.45, 0.05, -0.15), 5.85, 1.55, 1.40, -0.78, 4.3)
    right_p.data.materials.append(mat_stone)

    # Eroded mossy capstone arch & flanking cliff boulders
    lintel = create_sculpted_rock('Portal_Capstone', radius=(2.75, 0.85, 0.68), subdivisions=3, noise_amp=0.22, noise_freq=1.5, seed=8.2, flatten_bottom=False)
    lintel.location = Vector((-0.05, 0.05, 5.15))
    lintel.rotation_euler = Euler((0.04, 0.08, 0.02))
    lintel.data.materials.append(mat_moss)

    for idx, (loc, rad) in enumerate([
        ((-3.55, 0.3, 0.85), (1.45, 1.25, 1.35)),
        ((3.65, 0.25, 0.95), (1.55, 1.30, 1.55)),
        ((-2.9, -0.55, 0.25), (0.95, 0.85, 0.55)),
        ((2.95, -0.45, 0.28), (1.05, 0.85, 0.58)),
    ]):
        b = create_sculpted_rock(f'Portal_FlankBoulder_{idx}', radius=rad, subdivisions=3, noise_amp=0.24, seed=12.1 + idx)
        b.location = Vector(loc)
        b.data.materials.append(mat_moss if idx % 2 == 0 else mat_stone)

    # Weathered ancient steps approaching portal
    for s in range(3):
        step = create_sculpted_rock(f'Portal_Step_{s}', radius=(2.2 + s * 0.32, 0.62, 0.16), subdivisions=2, noise_amp=0.10, seed=21 + s, flatten_bottom=True)
        step.location = Vector((0, -0.8 - s * 0.72, 0.16 * (2 - s)))
        step.data.materials.append(mat_stone)

    # Inner carved runic slabs glowing softly on both monolith faces
    for side, sname in [(-1, 'L'), (1, 'R')]:
        bm = bmesh.new()
        uv_l = bm.loops.layers.uv.verify()
        v0 = bm.verts.new((0, -0.34, 0.75))
        v1 = bm.verts.new((0, 0.34, 0.75))
        v2 = bm.verts.new((0, 0.28, 4.35))
        v3 = bm.verts.new((0, -0.28, 4.35))
        f = bm.faces.new((v0, v1, v2, v3) if side == -1 else (v1, v0, v3, v2))
        for loop, uv in zip(f.loops, [(0.15, 0.05), (0.85, 0.05), (0.85, 0.95), (0.15, 0.95)]):
            loop[uv_l].uv = uv
        m = bpy.data.meshes.new(f'Portal_RunePanel_{sname}')
        bm.to_mesh(m)
        bm.free()
        rp = bpy.data.objects.new(f'Portal_RunePanel_{sname}', m)
        rp.location = Vector((side * 1.72, -0.35, 0.0))
        rp.rotation_euler = Euler((0, side * -0.11, side * 0.38))
        bpy.context.collection.objects.link(rp)
        rp.data.materials.append(mat_runes)

    # Massive living roots wrapping organically around both monoliths and capstone!
    for side in (-1, 1):
        for k in range(4):
            pts = []
            rads = []
            for s in range(11):
                t = s / 10.0
                ang = k * 1.45 + side * t * 3.2
                rx = 0.82 * (1 - 0.25 * t)
                ry = 0.78 * (1 - 0.25 * t)
                cx = side * (2.45 - 0.65 * t)
                cz = -0.1 + 5.3 * t
                pts.append((cx + rx * math.cos(ang), ry * math.sin(ang), cz))
                rads.append(0.16 * (1 - 0.55 * t) + 0.04)
            r = create_organic_tube_mesh(f'Portal_RootWrap_{side}_{k}', pts, rads, segments=9, noise_amp=0.025, noise_freq=3.8, seed=k + side * 2)
            r.data.materials.append(mat_bark)

    # Living bromeliads perched on portal moss & roots
    for idx, loc in enumerate([
        (-2.65, -0.65, 1.45), (-2.15, -0.45, 3.85), (2.75, -0.55, 1.65), (2.25, -0.35, 4.15), (-0.8, -0.5, 5.55), (1.1, -0.3, 5.45)
    ]):
        create_bromeliad_cluster(f'Portal_Brom_{idx}', loc, scale=1.25, mat_leaf=mat_leaf, mat_flower=mat_brom, seed=idx + 4)

    save_and_export('portal', save_blend=True, export_animations=False)


def build_shrine():
    """Marco do Saber V2: estela de pedra talhada com musgo, raizes e cristal natural."""
    reset_scene()
    rune_albedo, rune_emit = paint_rune_pillar_textures()
    mat_stone = make_pbr_material('Shrine_Stone_PBR', tex_id='dark_rock', base_hex='#647066', tint_strength=0.30, roughness=0.82, normal_strength=0.9)
    mat_moss = make_pbr_material('Shrine_Moss_PBR', tex_id='aerial_grass_rock', base_hex='#4D7046', tint_strength=0.35, roughness=0.86, normal_strength=0.85)
    mat_bark = make_pbr_material('Shrine_Root_PBR', tex_id='bark_brown_01', base_hex='#5D4432', tint_strength=0.35, roughness=0.86)
    mat_rune = make_image_pbr_material('Shrine_Rune_PBR', rune_albedo, roughness=0.62, emission_image_path=rune_emit, emission_strength=1.5)
    mat_crystal = make_pbr_material('Shrine_Crystal_PBR', base_hex='#52F5E0', roughness=0.14, emission_hex='#38E8D8', emission_strength=1.8)

    base = create_sculpted_rock('Shrine_Base', radius=(0.92, 0.86, 0.34), subdivisions=3, noise_amp=0.18, seed=2.2)
    base.location = Vector((0, 0, 0.16))
    base.data.materials.append(mat_moss)

    stele = create_carved_monolith('Shrine_Stele', (0, 0, 0.22), 2.15, 0.72, 0.44, 0.08, 6.4)
    stele.data.materials.append(mat_stone)

    # Carved rune face plate
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    f = bm.faces.new((
        bm.verts.new((-0.20, -0.23, 0.52)),
        bm.verts.new((0.20, -0.23, 0.52)),
        bm.verts.new((0.16, -0.21, 1.98)),
        bm.verts.new((-0.16, -0.21, 1.98)),
    ))
    for loop, uv in zip(f.loops, [(0.2, 0.1), (0.8, 0.1), (0.8, 0.9), (0.2, 0.9)]):
        loop[uv_l].uv = uv
    m = bpy.data.meshes.new('Shrine_RuneFace')
    bm.to_mesh(m)
    bm.free()
    rf = bpy.data.objects.new('Shrine_RuneFace', m)
    bpy.context.collection.objects.link(rf)
    rf.data.materials.append(mat_rune)

    # Embracing roots at base
    for k in range(3):
        ang = k * TAU / 3.0
        pts = [(0.95 * math.cos(ang), 0.95 * math.sin(ang), 0.02), (0.48 * math.cos(ang + 0.3), 0.48 * math.sin(ang + 0.3), 0.55), (0.28 * math.cos(ang + 0.8), 0.28 * math.sin(ang + 0.8), 1.25)]
        rt = create_organic_tube_mesh(f'Shrine_Root_{k}', pts, [0.10, 0.068, 0.028], segments=8, noise_amp=0.014, noise_freq=5.0)
        rt.data.materials.append(mat_bark)

    # Floating natural crystal with gentle Idle animation
    crys = create_sculpted_rock('Shrine_Crystal', radius=(0.14, 0.12, 0.28), subdivisions=2, noise_amp=0.14, seed=9.9, flatten_bottom=False)
    crys.location = Vector((0, 0, 2.68))
    crys.data.materials.append(mat_crystal)
    crys.animation_data_create()
    act = bpy.data.actions.new('Idle')
    crys.animation_data.action = act
    for fr, dz, rz in [(1, 0.0, 0.0), (24, 0.12, math.pi), (48, 0.0, TAU)]:
        crys.location.z = 2.68 + dz
        crys.rotation_euler.z = rz
        crys.keyframe_insert(data_path='location', frame=fr)
        crys.keyframe_insert(data_path='rotation_euler', frame=fr)
    tr = crys.animation_data.nla_tracks.new()
    tr.name = 'Idle'
    tr.strips.new('Idle', 1, act)
    crys.animation_data.action = None

    save_and_export('shrine', save_blend=True, export_animations=True)


def build_spring():
    """Nascente Comprometida V2: bacia natural de pedras musgosas escalonadas com bromelias e raizes."""
    reset_scene()
    mat_moss = make_pbr_material('Spring_MossRock_PBR', tex_id='aerial_grass_rock', base_hex='#4D7348', tint_strength=0.35, roughness=0.80, normal_strength=0.9)
    mat_rock = make_pbr_material('Spring_WetRock_PBR', tex_id='dark_rock', base_hex='#495852', tint_strength=0.30, roughness=0.36, normal_strength=0.9)
    mat_bark = make_pbr_material('Spring_Root_PBR', tex_id='bark_brown_01', base_hex='#5A4230', tint_strength=0.35, roughness=0.85)
    mat_leaf = make_pbr_material('Spring_Leaf_PBR', base_hex='#2C6A3D', roughness=0.58, double_sided=True)
    mat_brom = make_pbr_material('Spring_Brom_PBR', base_hex='#D2473A', roughness=0.48, double_sided=True)

    # Ring of sculpted mossy boulders forming natural spring basin
    for i in range(9):
        ang = TAU * i / 9.0
        r = 1.65 + 0.25 * math.sin(i * 2.1)
        b = create_sculpted_rock(
            f'Spring_RimRock_{i}',
            radius=(0.72 + 0.22 * (i % 3), 0.62, 0.48 + 0.35 * (1 if i in (1, 2, 3) else 0)),
            subdivisions=3,
            noise_amp=0.22,
            seed=30 + i,
        )
        b.location = Vector((r * math.cos(ang), r * math.sin(ang), 0.24))
        b.rotation_euler = Euler((0, 0, ang))
        b.data.materials.append(mat_moss if i % 2 == 0 else mat_rock)

    # Exposed riparian roots stabilizing the bank
    for k in range(4):
        ang = 0.5 + k * 0.55
        pts = [
            (2.4 * math.cos(ang), 2.4 * math.sin(ang), 0.65),
            (1.7 * math.cos(ang + 0.1), 1.7 * math.sin(ang + 0.1), 0.38),
            (1.1 * math.cos(ang + 0.2), 1.1 * math.sin(ang + 0.2), 0.05),
        ]
        rt = create_organic_tube_mesh(f'Spring_RiparianRoot_{k}', pts, [0.11, 0.075, 0.03], segments=8, noise_amp=0.015, noise_freq=5.0)
        rt.data.materials.append(mat_bark)

    for idx, loc in enumerate([(1.55, 0.85, 0.68), (-1.45, 0.95, 0.56), (0.35, 1.85, 0.78)]):
        create_bromeliad_cluster(f'Spring_Brom_{idx}', loc, scale=1.1, mat_leaf=mat_leaf, mat_flower=mat_brom, seed=idx + 9)

    save_and_export('spring', save_blend=True, export_animations=False)


def build_relic():
    """Semente de Luz V2: capsula botanica organica em espiral com petala e nucleo bioluminescente."""
    reset_scene()
    mat_petal = make_pbr_material('Relic_Petal_PBR', base_hex='#2D8A70', roughness=0.42, emission_hex='#186E58', emission_strength=0.4, double_sided=True)
    mat_seed = make_pbr_material('Relic_Core_PBR', base_hex='#B2FFF0', roughness=0.14, emission_hex='#4BF5E0', emission_strength=2.2)

    core = create_sculpted_rock('Relic_SeedCore', radius=(0.14, 0.14, 0.22), subdivisions=3, noise_amp=0.08, seed=4.4, flatten_bottom=False)
    core.location = Vector((0, 0, 0.42))
    core.data.materials.append(mat_seed)

    # 5 spiraling botanical calyx petals cradling the glowing seed
    petals = []
    for k in range(5):
        ang = TAU * k / 5.0
        pts = [
            (0.06 * math.cos(ang), 0.06 * math.sin(ang), 0.18),
            (0.22 * math.cos(ang + 0.35), 0.22 * math.sin(ang + 0.35), 0.36),
            (0.18 * math.cos(ang + 0.75), 0.18 * math.sin(ang + 0.75), 0.58),
            (0.06 * math.cos(ang + 1.15), 0.06 * math.sin(ang + 1.15), 0.72),
        ]
        p = create_organic_tube_mesh(f'Relic_Petal_{k}', pts, [0.025, 0.042, 0.028, 0.008], segments=8)
        p.data.materials.append(mat_petal)
        petals.append(p)

    # Parent under Empty for clean Idle animation
    pivot = bpy.data.objects.new('Relic_Pivot', None)
    bpy.context.collection.objects.link(pivot)
    for obj in [core] + petals:
        obj.parent = pivot
    pivot.animation_data_create()
    act = bpy.data.actions.new('Idle')
    pivot.animation_data.action = act
    for fr, dz, rz in [(1, 0.0, 0.0), (24, 0.10, math.pi), (48, 0.0, TAU)]:
        pivot.location.z = dz
        pivot.rotation_euler.z = rz
        pivot.keyframe_insert(data_path='location', frame=fr)
        pivot.keyframe_insert(data_path='rotation_euler', frame=fr)
    tr = pivot.animation_data.nla_tracks.new()
    tr.name = 'Idle'
    tr.strips.new('Idle', 1, act)
    pivot.animation_data.action = None

    save_and_export('relic', save_blend=True, export_animations=True)


if __name__ == '__main__':
    build_portal()
    build_shrine()
    build_spring()
    build_relic()
    print('[PORTAL & PROPS V2] All exported cleanly.')
