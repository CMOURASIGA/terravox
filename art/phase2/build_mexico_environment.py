#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 1: MEXICO (REF 06 — Vale do Mexico · Templos do Sol)
Gera 3 assets PBR 100% dedicados ao Mexico (sem recolor do Brasil):
  1. public/assets/v3/biomes/mexico_terrain.glb  — Terreno 84x84 1:1 com sampleTerritoryHeight(mexico),
     texturizado com splatting fotogrametrico CC0 (cobblestone_02 + aerial_grass_rock + mossy_sandstone + brown_mud_leaves_01).
  2. public/assets/v3/biomes/mexico_pyramid.glb  — Grande Piramide Escalonada de Teotihuacan/El Castillo,
     Santuario de Terracota & Jade (Ref 06!), Templo Oeste, Estelas Maias esculpidas, Altar do Calendario Solar e calçadas!
  3. public/assets/v3/biomes/mexico_agave.glb    — Agave/Maguey azul-esverdeado + Palmeira Mesoamericana de tronco entalhado (Ref 06!).
"""
import math
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_P2 = ROOT / 'art/phase2/cc0/textures'
CC0_V2 = ROOT / 'art/v2/textures-cc0'
TEX_OUT = ROOT / 'art/phase2/textures/mexico_env'
OUT_BIOMES = ROOT / 'public/assets/v3/biomes'
OUT_BLEND = ROOT / 'art/phase2/sources/mexico_valley_v5.blend'
for d in (TEX_OUT, OUT_BIOMES, OUT_BLEND.parent):
    d.mkdir(parents=True, exist_ok=True)


def sample_mexico_height(x: float, z: float) -> float:
    """Replica EXATA 1:1 de sampleTerritoryHeight(mexicoManifest, x, z) em terrainMath.ts!
    mexico: order=2 -> seed=2.74, hillAmp=0.34, hillFreq=0.16, miranteHeight=1.8, basinDepth=0.55, valleyRimHeight=8.5, focus=(10.5, 4.5)
    """
    seed = 2 * 1.37
    hill_amp = 0.34
    hill_freq = 0.13 + (2 % 5) * 0.015  # 0.16
    mirante_h = 1.8
    basin_d = 0.55
    rim_h = 8.5

    focus_dx = x - 10.5
    focus_dz = z - 4.5
    focus_basin = -basin_d * math.exp(-(focus_dx * focus_dx + focus_dz * focus_dz) / 24.0)

    mir_dx = x - 14.5
    mir_dz = z + 5.5
    mir_plat = mirante_h * math.exp(-(mir_dx * mir_dx + mir_dz * mir_dz) / 30.0)

    west_dx = x + 13.5
    west_dz = z + 4.5
    west_ter = mirante_h * 0.55 * math.exp(-(west_dx * west_dx + west_dz * west_dz) / 34.0)

    arena_dist = math.hypot(x, z + 16.5)
    arena_flat = min(1.0, max(0.0, (arena_dist - 7.8) / 5.5))
    portal_dais = 0.65 * math.exp(-(x * x + (z + 28.5) * (z + 28.5)) / 22.0)

    spawn_dist = math.hypot(x, z - 14.5)
    spawn_flat = min(1.0, max(0.0, (spawn_dist - 3.5) / 4.0))

    ph = seed * 0.73
    undul = (
        hill_amp * math.sin(x * hill_freq + z * (hill_freq * 0.7) + ph)
        + hill_amp * 0.75 * math.cos(z * (hill_freq * 1.1) - x * (hill_freq * 0.6) - ph)
    ) * arena_flat * spawn_flat

    rim_rad = max(0.0, math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.5)
    valley_walls = min(rim_h, rim_rad * rim_rad * 0.045)

    return (focus_basin + mir_plat + west_ter + undul) * (0.22 + 0.78 * arena_flat) + portal_dais + valley_walls


def find_tex(base_dir: Path, slug: str, kw: str):
    tdir = base_dir / slug
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def generate_mexico_textures():
    S = 1024
    def load_tiled(p, mode='RGB', tiles=6):
        im = Image.open(p).convert(mode).resize((max(64, S // tiles), max(64, S // tiles)), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        step = S // tiles
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * step, ty * step))
        return np.array(out, dtype=np.float32) / 255.0

    # Real Poly Haven CC0 maps!
    grass = load_tiled(find_tex(CC0_V2, 'aerial_grass_rock', 'diff'), 'RGB', 8)
    grass_n = load_tiled(find_tex(CC0_V2, 'aerial_grass_rock', 'nor'), 'RGB', 8)
    grass_r = load_tiled(find_tex(CC0_V2, 'aerial_grass_rock', 'rough'), 'L', 8)

    cobble = load_tiled(find_tex(CC0_P2, 'cobblestone_02', 'diff'), 'RGB', 10)
    cobble_n = load_tiled(find_tex(CC0_P2, 'cobblestone_02', 'nor'), 'RGB', 10)
    cobble_r = load_tiled(find_tex(CC0_P2, 'cobblestone_02', 'rough'), 'L', 10)

    moss_st = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'diff'), 'RGB', 6)
    moss_st_n = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'nor'), 'RGB', 6)
    moss_st_r = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'rough'), 'L', 6)

    mud = load_tiled(find_tex(CC0_V2, 'brown_mud_leaves_01', 'diff'), 'RGB', 8)

    # Warm sunlit Mesoamerican grade on cobble & grass (Ref 06!)
    cobble_warm = np.stack([
        np.clip(cobble[..., 0] * 1.25 + 0.08, 0, 1),
        np.clip(cobble[..., 1] * 1.12 + 0.05, 0, 1),
        np.clip(cobble[..., 2] * 0.85, 0, 1),
    ], axis=-1)
    grass_rich = np.stack([
        np.clip(grass[..., 0] * 0.78, 0, 1),
        np.clip(grass[..., 1] * 1.08 + 0.04, 0, 1),
        np.clip(grass[..., 2] * 0.68, 0, 1),
    ], axis=-1)

    # World-aligned terrain splat covering x in [-42, 42], z in [-44, 34] (78m x 78m)
    xs = np.linspace(-42.0, 42.0, S, dtype=np.float32)
    zs = np.linspace(-44.0, 34.0, S, dtype=np.float32)
    XX, ZZ = np.meshgrid(xs, zs)

    # Curved ceremonial cobblestone causeway + Arena plaza + Focus calendar plaza + Portal dais (Ref 06!)
    trail_cx = 1.4 * np.sin(ZZ * 0.16)
    trail_d = np.abs(XX - trail_cx)
    noise = 0.55 * np.sin(XX * 0.55 + ZZ * 0.42) + 0.35 * np.cos(XX * 1.1 - ZZ * 0.9)
    in_trail = np.clip((3.1 + noise * 0.45 - trail_d) / 1.3, 0.0, 1.0) * ((ZZ > -29.5) & (ZZ < 18.5)).astype(np.float32)
    in_arena = np.clip((9.8 + noise * 0.6 - np.hypot(XX, ZZ + 16.5)) / 2.2, 0.0, 1.0)
    in_focus = np.clip((4.8 + noise * 0.4 - np.hypot(XX - 10.5, ZZ - 4.5)) / 1.5, 0.0, 1.0)
    w_cobble = np.maximum.reduce([in_trail, in_arena, in_focus])

    # Outer rim & temple terraces -> mossy sandstone + jungle floor
    radial = np.hypot(XX * 0.92, (ZZ + 4.0) * 0.72)
    w_stone = np.clip((radial - 21.0 + noise * 1.8) / 5.5, 0.0, 1.0)
    w_mud = np.clip((np.sin(XX * 0.25) * np.cos(ZZ * 0.22) - 0.15) * 1.6, 0.0, 0.65) * (1.0 - w_cobble)

    albedo = grass_rich * (1.0 - w_mud[..., None]) + mud * w_mud[..., None]
    albedo = albedo * (1.0 - w_stone[..., None]) + moss_st * w_stone[..., None]
    albedo = albedo * (1.0 - w_cobble[..., None]) + cobble_warm * w_cobble[..., None]

    normal = grass_n * (1.0 - w_stone[..., None]) + moss_st_n * w_stone[..., None]
    normal = normal * (1.0 - w_cobble[..., None]) + cobble_n * w_cobble[..., None]
    rough = grass_r * (1.0 - w_cobble) + cobble_r * w_cobble
    rough = rough * (1.0 - w_stone) + moss_st_r * w_stone

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_terrain_albedo.jpg', quality=90)
    Image.fromarray(np.clip(normal * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_terrain_normal.jpg', quality=88)
    Image.fromarray(np.clip(rough * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'mex_terrain_rough.jpg', quality=88)

    # Architectural textures: sunlit mossy Mayan sandstone + warm Ref 06 terracotta!
    arch_st = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'diff'), 'RGB', 2)
    arch_st = np.stack([np.clip(arch_st[..., 0] * 1.16 + 0.06, 0, 1), np.clip(arch_st[..., 1] * 1.06 + 0.04, 0, 1), np.clip(arch_st[..., 2] * 0.88, 0, 1)], axis=-1)
    arch_st_n = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'nor'), 'RGB', 2)
    arch_st_r = load_tiled(find_tex(CC0_P2, 'mossy_sandstone', 'rough'), 'L', 2)

    terra = load_tiled(find_tex(CC0_P2, 'red_sandstone_tiles', 'diff'), 'RGB', 2)
    terra = np.stack([np.clip(terra[..., 0] * 1.18 + 0.09, 0, 1), np.clip(terra[..., 1] * 0.78 + 0.04, 0, 1), np.clip(terra[..., 2] * 0.48, 0, 1)], axis=-1)
    terra_n = load_tiled(find_tex(CC0_P2, 'red_sandstone_tiles', 'nor'), 'RGB', 2)
    terra_r = load_tiled(find_tex(CC0_P2, 'red_sandstone_tiles', 'rough'), 'L', 2)

    Image.fromarray(np.clip(arch_st * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_sandstone_albedo.jpg', quality=90)
    Image.fromarray(np.clip(arch_st_n * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_sandstone_normal.jpg', quality=88)
    Image.fromarray(np.clip(arch_st_r * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'mex_sandstone_rough.jpg', quality=88)

    Image.fromarray(np.clip(terra * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_terracotta_albedo.jpg', quality=90)
    Image.fromarray(np.clip(terra_n * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'mex_terracotta_normal.jpg', quality=88)
    Image.fromarray(np.clip(terra_r * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'mex_terracotta_rough.jpg', quality=88)
    print('[MEX-ENV] Generated photogrammetric CC0 Mexico terrain & temple PBR maps')


def make_tex_mat(name, al_p=None, no_p=None, ro_p=None, base=(0.6, 0.5, 0.4, 1), rough=0.82, met=0.04, em_col=(0, 0, 0, 1), em_str=0.0, n_str=1.0):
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
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    def load_img(p, cs):
        im = bpy.data.images.load(str(p), check_existing=True)
        im.colorspace_settings.name = cs
        try:
            im.pack()
        except Exception:
            pass
        return im

    if al_p:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = load_img(al_p, 'sRGB')
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    if ro_p:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = load_img(ro_p, 'Non-Color')
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
    if no_p:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = load_img(no_p, 'Non-Color')
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def add_beveled_block(bm, uv_l, cx, cy, cz, sx, sy, sz, rot_z=0.0, uv_scale=0.22):
    """Blender coords (X=world X, Y=-world Z, Z=world Y) — clean box-projected UVs!"""
    rot = Euler((0.0, 0.0, rot_z), 'XYZ').to_matrix().to_4x4()
    res = bmesh.ops.create_cube(bm, size=1.0)
    c = Vector((cx, cy, cz))
    for v in res['verts']:
        v.co = (rot @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))) + c
    vset = set(res['verts'])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.smooth = False
            n = f.normal
            for lp in f.loops:
                p = lp.vert.co
                if abs(n.z) > 0.7:
                    lp[uv_l].uv = (p.x * uv_scale, p.y * uv_scale)
                elif abs(n.x) > abs(n.y):
                    lp[uv_l].uv = (p.y * uv_scale, p.z * uv_scale)
                else:
                    lp[uv_l].uv = (p.x * uv_scale, p.z * uv_scale)


def build_mexico_terrain_glb():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    N = 84
    x0, x1 = -42.0, 42.0
    z0, z1 = -44.0, 34.0  # world Z; Blender Y = -world_Z!

    grid = []
    for iz in range(N + 1):
        row = []
        vz = z0 + (z1 - z0) * (iz / float(N))
        for ix in range(N + 1):
            vx = x0 + (x1 - x0) * (ix / float(N))
            vy_h = sample_mexico_height(vx, vz)
            # glTF export_yup=True maps Blender (x, y, z) -> Three.js (x, z, -y)
            # So Blender Y = -world_Z and Blender Z = world_Y (height)!
            row.append(bm.verts.new(Vector((vx, -vz, vy_h))))
        grid.append(row)

    for iz in range(N):
        for ix in range(N):
            v00, v10 = grid[iz][ix], grid[iz][ix + 1]
            v11, v01 = grid[iz + 1][ix + 1], grid[iz + 1][ix]
            f = bm.faces.new((v00, v01, v11, v10))
            f.smooth = True
            u0, u1 = ix / float(N), (ix + 1) / float(N)
            w0, w1 = 1.0 - (iz / float(N)), 1.0 - ((iz + 1) / float(N))
            for lp, uv in zip(f.loops, [(u0, w0), (u0, w1), (u1, w1), (u1, w0)]):
                lp[uv_l].uv = uv

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('MexicoV5_Terrain_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('MexicoV5_Terrain', mesh)
    bpy.context.collection.objects.link(obj)

    mat = make_tex_mat(
        'Mexico_Terrain_PBR',
        al_p=TEX_OUT / 'mex_terrain_albedo.jpg',
        no_p=TEX_OUT / 'mex_terrain_normal.jpg',
        ro_p=TEX_OUT / 'mex_terrain_rough.jpg',
        rough=0.88,
        n_str=1.1,
    )
    obj.data.materials.append(mat)

    dst = OUT_BIOMES / 'mexico_terrain.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[MEX-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def build_mexico_architecture_glb():
    """Builds El Castillo Sun Pyramid, Ref 06 Terracotta & Turquoise Sun Sanctuary, West Stepped Ruin,
    Mayan Stelae, and Sun-Calendar Altar Plaza in exact world coordinates (Blender Y = -world_Z)!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_stone = make_tex_mat(
        'Mexico_MossySandstone',
        al_p=TEX_OUT / 'mex_sandstone_albedo.jpg',
        no_p=TEX_OUT / 'mex_sandstone_normal.jpg',
        ro_p=TEX_OUT / 'mex_sandstone_rough.jpg',
        rough=0.80,
        n_str=1.15,
    )
    mat_terra = make_tex_mat(
        'Mexico_TerracottaRelief',
        al_p=TEX_OUT / 'mex_terracotta_albedo.jpg',
        no_p=TEX_OUT / 'mex_terracotta_normal.jpg',
        ro_p=TEX_OUT / 'mex_terracotta_rough.jpg',
        rough=0.72,
        n_str=1.1,
    )
    mat_jade = make_tex_mat(
        'Mexico_TurquoiseJadeGlyphs',
        base=(0.14, 0.88, 0.78, 1.0),
        rough=0.20,
        met=0.12,
        em_col=(0.16, 0.94, 0.82, 1.0),
        em_str=1.45,
    )
    mat_gold = make_tex_mat(
        'Mexico_SolarGold',
        base=(0.94, 0.70, 0.22, 1.0),
        rough=0.28,
        met=0.82,
        em_col=(0.96, 0.62, 0.14, 1.0),
        em_str=0.45,
    )

    bm_s = bmesh.new(); uv_s = bm_s.loops.layers.uv.verify()
    bm_t = bmesh.new(); uv_t = bm_t.loops.layers.uv.verify()
    bm_j = bmesh.new(); uv_j = bm_j.loops.layers.uv.verify()
    bm_g = bmesh.new(); uv_g = bm_g.loops.layers.uv.verify()

    # 1. GRAND STEPPED SUN PYRAMID (El Castillo / Teotihuacan) rising majestically behind the Portal (world z = -39.5 -> Blender y = +39.5)!
    py_x, py_z = 0.0, -39.5
    py_y = -py_z
    base_h = sample_mexico_height(py_x, -33.0) - 0.8
    for tier in range(6):
        w = 22.0 - tier * 2.8
        d = 18.0 - tier * 2.2
        th = 2.05
        cz = base_h + tier * th + th * 0.5
        add_beveled_block(bm_s, uv_s, py_x, py_y, cz, w, d, th)
        # Warm terracotta frieze trim + glowing turquoise Mayan glyph dashes on each tier!
        add_beveled_block(bm_t, uv_t, py_x, py_y, cz + th * 0.42, w + 0.35, d + 0.35, 0.32)
        for gx in (-w * 0.32, w * 0.32):
            add_beveled_block(bm_j, uv_j, py_x + gx, py_y - d * 0.5 - 0.12, cz + 0.15, 1.8, 0.18, 0.26)

    # Grand central staircase descending toward the Portal & Arena!
    for st in range(18):
        sz_h = base_h + 0.35 + st * 0.68
        sy_p = py_y - 10.6 + st * 0.34
        add_beveled_block(bm_s, uv_s, py_x, sy_p, sz_h, 4.8, 0.85, 0.68)
    # Twin carved terracotta serpent balustrades flanking the grand stair
    for side in (-1, 1):
        for st in range(9):
            add_beveled_block(bm_t, uv_t, py_x + side * 2.75, py_y - 10.4 + st * 0.68, base_h + 0.9 + st * 1.32, 0.65, 1.15, 0.95)
        # Carved serpent head pedestal at stair foot
        add_beveled_block(bm_t, uv_t, py_x + side * 2.85, py_y - 11.2, base_h + 1.0, 1.35, 1.45, 1.4)
        add_beveled_block(bm_j, uv_j, py_x + side * 2.85, py_y - 11.9, base_h + 1.25, 0.55, 0.20, 0.28)

    # Summit Sun-Temple Sanctuary Pavilion + Golden Solar Disk Crown!
    top_z = base_h + 6 * 2.05
    add_beveled_block(bm_t, uv_t, py_x, py_y, top_z + 1.6, 6.2, 5.2, 3.2)
    add_beveled_block(bm_s, uv_s, py_x, py_y, top_z + 3.45, 7.2, 6.0, 0.75)
    add_beveled_block(bm_g, uv_g, py_x, py_y - 2.65, top_z + 1.9, 2.2, 0.30, 2.2, rot_z=0.0)
    add_beveled_block(bm_j, uv_j, py_x, py_y - 2.82, top_z + 1.9, 1.25, 0.16, 1.25)

    # 2. REF 06 SIGNATURE TERRACOTTA & TURQUOISE TEMPLE SANCTUARY (East Terrace: world x = +16.5, z = -6.0)!
    ex, ez = 16.5, -6.0
    ey = -ez
    eh = sample_mexico_height(ex, ez) - 0.4
    rot_e = -0.35
    add_beveled_block(bm_s, uv_s, ex, ey, eh + 1.0, 8.8, 7.6, 2.0, rot_z=rot_e)
    add_beveled_block(bm_s, uv_s, ex, ey, eh + 2.7, 7.2, 6.2, 1.6, rot_z=rot_e)
    # Ornate terracotta upper temple cornice with turquoise Mayan inlays (Ref 06 hero motif!)
    add_beveled_block(bm_t, uv_t, ex, ey, eh + 4.4, 6.0, 5.0, 2.1, rot_z=rot_e)
    add_beveled_block(bm_t, uv_t, ex, ey, eh + 5.75, 6.8, 5.6, 0.65, rot_z=rot_e)
    add_beveled_block(bm_j, uv_j, ex - 2.6, ey - 1.2, eh + 4.8, 0.25, 1.8, 0.34, rot_z=rot_e)
    add_beveled_block(bm_g, uv_g, ex - 2.7, ey - 1.2, eh + 3.8, 0.25, 1.4, 1.4, rot_z=rot_e)

    # 3. WESTERN STEPPED JUNGLE TEMPLE RUIN (world x = -16.5, z = -5.5)!
    wx, wz = -16.5, -5.5
    wy = -wz
    wh = sample_mexico_height(wx, wz) - 0.4
    rot_w = 0.32
    add_beveled_block(bm_s, uv_s, wx, wy, wh + 1.1, 8.2, 7.2, 2.2, rot_z=rot_w)
    add_beveled_block(bm_s, uv_s, wx, wy, wh + 2.8, 6.4, 5.6, 1.5, rot_z=rot_w)
    add_beveled_block(bm_t, uv_t, wx, wy, wh + 4.3, 4.8, 4.2, 1.7, rot_z=rot_w)
    add_beveled_block(bm_j, uv_j, wx + 2.2, wy - 0.8, wh + 4.5, 0.24, 1.6, 0.30, rot_z=rot_w)

    # 4. CARVED MAYAN STONE STELAE & SOLAR BRAZIERS lining the ceremonial causeway (world coordinates!)
    stelae = [
        (-5.6, 10.5, 0.25, 3.1),
        (5.8, 10.2, -0.25, 3.2),
        (-6.2, -2.5, 0.18, 3.4),
        (6.4, -2.8, -0.20, 3.3),
        (-9.6, -12.8, 0.45, 3.8),
        (9.8, -12.6, -0.45, 3.8),
        (-8.6, -24.5, 0.35, 3.5),
        (8.6, -24.5, -0.35, 3.5),
    ]
    for sx, sz, srot, sh_h in stelae:
        sy = -sz
        gh = sample_mexico_height(sx, sz) - 0.25
        add_beveled_block(bm_s, uv_s, sx, sy, gh + 0.35, 1.45, 1.45, 0.70, rot_z=srot)
        add_beveled_block(bm_s, uv_s, sx, sy, gh + 0.70 + sh_h * 0.5, 0.92, 0.62, sh_h, rot_z=srot)
        add_beveled_block(bm_t, uv_t, sx, sy, gh + 0.70 + sh_h + 0.18, 1.12, 0.82, 0.36, rot_z=srot)
        add_beveled_block(bm_j, uv_j, sx, sy, gh + 0.70 + sh_h * 0.65, 0.46, 0.68, 0.26, rot_z=srot)
        add_beveled_block(bm_g, uv_g, sx, sy, gh + 0.70 + sh_h + 0.48, 0.52, 0.52, 0.24, rot_z=srot)

    # 5. CEREMONIAL SUN-CALENDAR STEPPED PLAZA RING around the Focus Site (10.5, 4.5)!
    fx, fz = 10.5, 4.5
    fy = -fz
    fh = sample_mexico_height(fx, fz) - 0.12
    for i in range(12):
        a = (i / 12.0) * math.tau
        px = fx + math.cos(a) * 3.4
        py = fy + math.sin(a) * 3.4
        add_beveled_block(bm_t, uv_t, px, py, fh + 0.16, 1.5, 0.55, 0.32, rot_z=a + math.pi * 0.5)
        if i % 3 == 0:
            add_beveled_block(bm_j, uv_j, px, py, fh + 0.38, 0.42, 0.32, 0.16, rot_z=a)

    for bm, name, mat in [
        (bm_s, 'MexicoV5_SandstoneTemples', mat_stone),
        (bm_t, 'MexicoV5_TerracottaTrim', mat_terra),
        (bm_j, 'MexicoV5_TurquoiseGlyphs', mat_jade),
        (bm_g, 'MexicoV5_SolarGold', mat_gold),
    ]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(name + '_Mesh')
        bm.to_mesh(m)
        bm.free()
        ob = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    dst = OUT_BIOMES / 'mexico_pyramid.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[MEX-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def build_mexico_agave_glb():
    """Sculpted blue-green Mesoamerican Agave / Magüey rosette for instancing around Mexican temples & plazas!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    for ring_idx, (count, elev_deg, length, width) in enumerate([
        (10, 18.0, 1.35, 0.24),
        (9, 40.0, 1.18, 0.21),
        (7, 64.0, 0.92, 0.17),
        (4, 80.0, 0.62, 0.12),
    ]):
        elev = math.radians(elev_deg)
        for i in range(count):
            ang = (i / float(count)) * math.tau + ring_idx * 0.35
            dx, dy = math.cos(ang), math.sin(ang)
            nx, ny = -dy, dx
            segs = 6
            prev_ring = None
            for s in range(segs + 1):
                t = s / float(segs)
                r_dist = t * length * math.cos(elev)
                z_h = t * length * math.sin(elev) + 0.14 * math.sin(t * math.pi)
                w = width * math.sin((1.0 - t * 0.88) * math.pi * 0.72) * (1.0 - t * 0.85)
                th = 0.032 * (1.0 - t * 0.8)
                c = Vector((dx * r_dist, dy * r_dist, max(0.02, z_h)))
                v_l = bm.verts.new(c + Vector((nx * w, ny * w, th)))
                v_m = bm.verts.new(c + Vector((0, 0, -th * 0.6)))
                v_r = bm.verts.new(c + Vector((-nx * w, -ny * w, th)))
                cur = (v_l, v_m, v_r)
                if prev_ring is not None:
                    f1 = bm.faces.new((prev_ring[0], prev_ring[1], cur[1], cur[0]))
                    f2 = bm.faces.new((prev_ring[1], prev_ring[2], cur[2], cur[1]))
                    f1.smooth = f2.smooth = True
                    for f in (f1, f2):
                        for lp in f.loops:
                            lp[uv_l].uv = (0.5, t)
                prev_ring = cur

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Mexico_Agave_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Mexico_Agave', mesh)
    bpy.context.collection.objects.link(obj)
    mat = make_tex_mat('Mexico_Agave_BlueGreen', base=(0.16, 0.44, 0.36, 1.0), rough=0.58, met=0.04)
    mat.use_backface_culling = False
    obj.data.materials.append(mat)

    dst = OUT_BIOMES / 'mexico_agave.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_yup=True)
    print(f'[MEX-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def main():
    generate_mexico_textures()
    build_mexico_terrain_glb()
    build_mexico_architecture_glb()
    build_mexico_agave_glb()


if __name__ == '__main__':
    main()
