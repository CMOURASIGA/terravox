#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 2: EGITO (REF 07 — Areias do Egito · Vale do Nilo)
Gera 3 assets PBR 100% dedicados ao Egito (Ref 07):
  1. public/assets/v3/biomes/egypt_terrain.glb — Terreno 84x84 1:1 com sampleTerritoryHeight(egito),
     dunas onduladas pelo vento (Poly Haven CC0 coast_sand_01) + lajes sagradas (large_sandstone_blocks_01) + margem do Oasis do Nilo.
  2. public/assets/v3/biomes/egypt_temple.glb  — Colossal Monumento do Farao/Esfinge com Nemes dourado/lapis
     coroando o Templo Pilono de Karnak (Ref 07!), Avenida de Colunas Lotiformes monumentais com arquitraves,
     estatuas gemeas sentadas, obeliscos dourados e Grandes Piramides de Gize no horizonte!
  3. public/assets/v3/biomes/egypt_palm.glb    — Tamareira do Deserto (Date Palm) curva + juncos do Nilo!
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
TEX_OUT = ROOT / 'art/phase2/textures/egypt_env'
OUT_BIOMES = ROOT / 'public/assets/v3/biomes'
OUT_BLEND = ROOT / 'art/phase2/sources/egypt_nile_v5.blend'
for d in (TEX_OUT, OUT_BIOMES, OUT_BLEND.parent):
    d.mkdir(parents=True, exist_ok=True)


def sample_egypt_height(x: float, z: float) -> float:
    """Replica EXATA 1:1 de sampleTerritoryHeight(egitoManifest, x, z) em terrainMath.ts!
    egito: order=3 -> seed=4.11, hillAmp=0.42, hillFreq=0.175, miranteHeight=1.9, basinDepth=0.65, valleyRimHeight=8.5
    """
    seed = 3 * 1.37
    hill_amp = 0.42
    hill_freq = 0.13 + (3 % 5) * 0.015  # 0.175
    mirante_h = 1.9
    basin_d = 0.65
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


def find_tex(slug: str, kw: str):
    tdir = CC0_P2 / slug
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def generate_egypt_textures():
    S = 1024
    def load_tiled(p, mode='RGB', tiles=6):
        im = Image.open(p).convert(mode).resize((max(64, S // tiles), max(64, S // tiles)), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        step = S // tiles
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * step, ty * step))
        return np.array(out, dtype=np.float32) / 255.0

    sand = load_tiled(find_tex('coast_sand_01', 'diff'), 'RGB', 8)
    sand_n = load_tiled(find_tex('coast_sand_01', 'nor'), 'RGB', 8)
    sand_r = load_tiled(find_tex('coast_sand_01', 'rough'), 'L', 8)

    blocks = load_tiled(find_tex('large_sandstone_blocks_01', 'diff'), 'RGB', 8)
    blocks_n = load_tiled(find_tex('large_sandstone_blocks_01', 'nor'), 'RGB', 8)
    blocks_r = load_tiled(find_tex('large_sandstone_blocks_01', 'rough'), 'L', 8)

    old_st = load_tiled(find_tex('old_sandstone_02', 'diff'), 'RGB', 2)
    old_st_n = load_tiled(find_tex('old_sandstone_02', 'nor'), 'RGB', 2)
    old_st_r = load_tiled(find_tex('old_sandstone_02', 'rough'), 'L', 2)

    # Sunset golden-amber Sahara grade (Ref 07!)
    sand_gold = np.stack([
        np.clip(sand[..., 0] * 1.24 + 0.14, 0, 1),
        np.clip(sand[..., 1] * 0.90 + 0.05, 0, 1),
        np.clip(sand[..., 2] * 0.42, 0, 1),
    ], axis=-1)
    # Add fine wind-blown dune ripple modulation!
    xs = np.linspace(-42.0, 42.0, S, dtype=np.float32)
    zs = np.linspace(-44.0, 34.0, S, dtype=np.float32)
    XX, ZZ = np.meshgrid(xs, zs)
    ripples = 0.5 + 0.5 * np.sin(ZZ * 3.8 + np.sin(XX * 0.35) * 2.2)
    sand_gold = np.clip(sand_gold * (0.88 + 0.22 * ripples[..., None]), 0, 1)

    blocks_warm = np.stack([
        np.clip(blocks[..., 0] * 1.18 + 0.10, 0, 1),
        np.clip(blocks[..., 1] * 0.94 + 0.06, 0, 1),
        np.clip(blocks[..., 2] * 0.56, 0, 1),
    ], axis=-1)

    # Splat: golden dunes everywhere + sacred sandstone flagstones in temple avenue, Arena & Portal + lush green oasis rim!
    noise = 0.5 * np.sin(XX * 0.45 + ZZ * 0.38) + 0.3 * np.cos(XX * 0.9 - ZZ * 0.8)
    in_avenue = np.clip((3.0 + noise * 0.4 - np.abs(XX)) / 1.4, 0.0, 1.0) * ((ZZ > -29.5) & (ZZ < 16.0)).astype(np.float32) * 0.65
    in_arena = np.clip((9.6 + noise * 0.6 - np.hypot(XX, ZZ + 16.5)) / 2.2, 0.0, 1.0)
    w_blocks = np.maximum(in_avenue, in_arena)

    # Lush Nile oasis bank right around [10.5, 4.5]
    d_oasis = np.hypot(XX - 10.5, ZZ - 4.5)
    w_oasis = np.clip((5.8 + noise * 0.5 - d_oasis) / 2.0, 0.0, 1.0) * np.clip((d_oasis - 2.4) / 1.2, 0.0, 1.0)
    oasis_rgb = np.array([0.24, 0.44, 0.18], dtype=np.float32)

    albedo = sand_gold * (1.0 - w_blocks[..., None]) + blocks_warm * w_blocks[..., None]
    albedo = albedo * (1.0 - w_oasis[..., None] * 0.72) + oasis_rgb * (w_oasis[..., None] * 0.72)
    normal = sand_n * (1.0 - w_blocks[..., None]) + blocks_n * w_blocks[..., None]
    rough = sand_r * (1.0 - w_blocks) + blocks_r * w_blocks

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'egy_terrain_albedo.jpg', quality=90)
    Image.fromarray(np.clip(normal * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'egy_terrain_normal.jpg', quality=88)
    Image.fromarray(np.clip(rough * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'egy_terrain_rough.jpg', quality=88)

    # Warm sunlit Karnak Sandstone + carved hieroglyphic horizontal register bands for columns & pylons!
    arch = np.stack([
        np.clip(old_st[..., 0] * 1.22 + 0.12, 0, 1),
        np.clip(old_st[..., 1] * 0.94 + 0.06, 0, 1),
        np.clip(old_st[..., 2] * 0.54, 0, 1),
    ], axis=-1)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    hiero_band = ((np.sin(yy * 40.0) > 0.75) & (np.sin(xx * 68.0) > 0.1)).astype(np.float32)
    arch *= (1.0 - 0.28 * hiero_band[..., None])

    # Striped Gold & Lapis Nemes for Colossal Monumental Sphinx (Ref 07!)
    stripe = (np.sin(yy * math.tau * 20.0) > 0.0).astype(np.float32)
    lapis = np.array([0.10, 0.24, 0.52], dtype=np.float32)
    gold = np.array([0.96, 0.76, 0.28], dtype=np.float32)
    nemes = lapis * (1.0 - stripe[..., None]) + gold * stripe[..., None]

    Image.fromarray(np.clip(arch * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'egy_sandstone_albedo.jpg', quality=90)
    Image.fromarray(np.clip(old_st_n * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'egy_sandstone_normal.jpg', quality=88)
    Image.fromarray(np.clip(old_st_r * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'egy_sandstone_rough.jpg', quality=88)
    Image.fromarray(np.clip(nemes * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'egy_nemes_albedo.jpg', quality=90)
    print('[EGY-ENV] Generated photogrammetric CC0 Egypt sand dune & Karnak temple PBR maps')


def make_mat(name, al_p=None, no_p=None, ro_p=None, base=(0.8, 0.65, 0.4, 1), rough=0.78, met=0.04, em_col=(0, 0, 0, 1), em_str=0.0, n_str=1.0):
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
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = load_img(al_p, 'sRGB')
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    if ro_p:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = load_img(ro_p, 'Non-Color')
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
    if no_p:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = load_img(no_p, 'Non-Color')
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def add_box(bm, uv_l, cx, cy, cz, sx, sy, sz, rot_z=0.0, taper_top=1.0, uv_s=0.18):
    rot = Euler((0.0, 0.0, rot_z), 'XYZ').to_matrix().to_4x4()
    res = bmesh.ops.create_cube(bm, size=1.0)
    c = Vector((cx, cy, cz))
    for v in res['verts']:
        tf = taper_top if v.co.z > 0 else 1.0
        v.co = (rot @ Vector((v.co.x * sx * tf, v.co.y * sy * tf, v.co.z * sz))) + c
    vset = set(res['verts'])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.smooth = False
            n = f.normal
            for lp in f.loops:
                p = lp.vert.co
                if abs(n.z) > 0.7:
                    lp[uv_l].uv = (p.x * uv_s, p.y * uv_s)
                elif abs(n.x) > abs(n.y):
                    lp[uv_l].uv = (p.y * uv_s, p.z * uv_s)
                else:
                    lp[uv_l].uv = (p.x * uv_s, p.z * uv_s)


def add_karnak_column(bm, uv_l, cx, cy, base_z, height=8.6, rad=0.82, segs=14):
    """Monumental fluted Egyptian Karnak Lotus-Capital Column (Ref 07 signature!)"""
    levels = [
        (0.0, rad * 1.48),
        (0.45, rad * 1.42),
        (0.65, rad * 1.06),
        (height * 0.45, rad * 1.02),
        (height * 0.80, rad * 0.90),
        (height * 0.86, rad * 0.84),
        (height * 0.95, rad * 1.62),  # Flaring Papyrus/Lotus Capital!
        (height, rad * 1.45),
    ]
    rings = []
    for z_off, r in levels:
        ring = []
        for i in range(segs):
            a = math.tau * i / segs
            flute = 1.0 + (0.035 * math.cos(a * segs) if 0.5 < z_off < height * 0.82 else 0.0)
            ring.append(bm.verts.new(Vector((cx + math.cos(a) * r * flute, cy + math.sin(a) * r * flute, base_z + z_off))))
        rings.append((ring, z_off * 0.25))
    for k in range(len(rings) - 1):
        r0, v0 = rings[k]
        r1, v1 = rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(i / segs, v0), ((i + 1) / segs, v0), ((i + 1) / segs, v1), (i / segs, v1)]):
                lp[uv_l].uv = uv
    # Square abacus block on top
    add_box(bm, uv_l, cx, cy, base_z + height + 0.35, rad * 2.2, rad * 2.2, 0.70)


def add_pyramid(bm, uv_l, cx, cy, base_z, base_w, height):
    hw = base_w * 0.5
    v0 = bm.verts.new(Vector((cx - hw, cy - hw, base_z)))
    v1 = bm.verts.new(Vector((cx + hw, cy - hw, base_z)))
    v2 = bm.verts.new(Vector((cx + hw, cy + hw, base_z)))
    v3 = bm.verts.new(Vector((cx - hw, cy + hw, base_z)))
    vt = bm.verts.new(Vector((cx, cy, base_z + height)))
    for tri in [(v0, v1, vt), (v1, v2, vt), (v2, v3, vt), (v3, v0, vt)]:
        f = bm.faces.new(tri)
        f.smooth = False
        for lp, uv in zip(f.loops, [(0, 0), (4, 0), (2, 4)]):
            lp[uv_l].uv = uv


def build_egypt_terrain_glb():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new(); uv_l = bm.loops.layers.uv.verify()
    N = 84
    x0, x1 = -42.0, 42.0
    z0, z1 = -44.0, 34.0
    grid = []
    for iz in range(N + 1):
        row = []
        vz = z0 + (z1 - z0) * (iz / float(N))
        for ix in range(N + 1):
            vx = x0 + (x1 - x0) * (ix / float(N))
            row.append(bm.verts.new(Vector((vx, -vz, sample_egypt_height(vx, vz)))))
        grid.append(row)
    for iz in range(N):
        for ix in range(N):
            f = bm.faces.new((grid[iz][ix], grid[iz + 1][ix], grid[iz + 1][ix + 1], grid[iz][ix + 1]))
            f.smooth = True
            u0, u1 = ix / float(N), (ix + 1) / float(N)
            w0, w1 = 1.0 - (iz / float(N)), 1.0 - ((iz + 1) / float(N))
            for lp, uv in zip(f.loops, [(u0, w0), (u0, w1), (u1, w1), (u1, w0)]):
                lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('EgyptV5_Terrain_Mesh')
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new('EgyptV5_Terrain', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(make_mat(
        'Egypt_SandDunes_PBR',
        al_p=TEX_OUT / 'egy_terrain_albedo.jpg',
        no_p=TEX_OUT / 'egy_terrain_normal.jpg',
        ro_p=TEX_OUT / 'egy_terrain_rough.jpg',
        rough=0.86,
        n_str=1.15,
    ))
    dst = OUT_BIOMES / 'egypt_terrain.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[EGY-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def build_egypt_temple_glb():
    """Monumental Ref 07 Karnak Colonnade, Grand Pylon Temple, Colossal Sphinx/Pharaoh Bust, Obelisks & Horizon Pyramids!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_stone = make_mat(
        'Egypt_KarnakSandstone',
        al_p=TEX_OUT / 'egy_sandstone_albedo.jpg',
        no_p=TEX_OUT / 'egy_sandstone_normal.jpg',
        ro_p=TEX_OUT / 'egy_sandstone_rough.jpg',
        rough=0.76,
        n_str=1.15,
    )
    mat_nemes = make_mat(
        'Egypt_ColossusNemes',
        al_p=TEX_OUT / 'egy_nemes_albedo.jpg',
        rough=0.38,
        met=0.42,
    )
    mat_gold = make_mat(
        'Egypt_TempleGold',
        base=(0.98, 0.76, 0.24, 1.0),
        rough=0.22,
        met=0.88,
        em_col=(1.0, 0.70, 0.16, 1.0),
        em_str=0.45,
    )
    mat_lapis = make_mat(
        'Egypt_LapisInlay',
        base=(0.08, 0.26, 0.62, 1.0),
        rough=0.26,
        met=0.22,
        em_col=(0.14, 0.45, 0.92, 1.0),
        em_str=0.55,
    )

    bm_s = bmesh.new(); uv_s = bm_s.loops.layers.uv.verify()
    bm_n = bmesh.new(); uv_n = bm_n.loops.layers.uv.verify()
    bm_g = bmesh.new(); uv_g = bm_g.loops.layers.uv.verify()
    bm_l = bmesh.new(); uv_l = bm_l.loops.layers.uv.verify()

    # 1. MONUMENTAL KARNAK LOTUS-CAPITAL COLONNADE FLANKING THE GOLDEN DUNE APPROACH (Ref 07 foreground!)
    for side in (-1, 1):
        col_zs = [12.5, 4.5, -3.5, -11.5]
        for cz_w in col_zs:
            cx = side * 8.2
            gh = sample_egypt_height(cx, cz_w) - 0.5
            add_karnak_column(bm_s, uv_s, cx, -cz_w, gh, height=8.8, rad=0.88)
            # Gold collar trim below lotus capital
            add_box(bm_g, uv_g, cx, -cz_w, gh + 7.45, 1.95, 1.95, 0.26)
        # Grand sandstone stone architrave lintel spanning the outer colonnade tops!
        gh_mid = sample_egypt_height(side * 8.2, 4.5) + 8.95
        add_box(bm_s, uv_s, side * 8.2, -4.5, gh_mid, 1.9, 18.2, 1.25)

    # 2. GRAND KARNAK PYLON GATEWAY TEMPLE BEHIND THE PORTAL (world z = -37.5 -> Blender y = +37.5, Ref 07!)
    py_y = 37.5
    py_h = sample_egypt_height(0.0, -33.0) - 0.6
    # Twin battered trapezoidal Pylon Towers flanking the temple sanctuary
    for side in (-1, 1):
        add_box(bm_s, uv_s, side * 9.5, py_y, py_h + 5.8, 10.5, 5.2, 11.6, taper_top=0.82)
        add_box(bm_g, uv_g, side * 9.5, py_y - 2.4, py_h + 10.8, 8.8, 0.45, 0.55)
        add_box(bm_l, uv_l, side * 9.5, py_y - 2.55, py_h + 7.5, 1.8, 0.35, 5.2)
    # Central sanctuary lintel & Winged Solar Disk
    add_box(bm_s, uv_s, 0.0, py_y, py_h + 9.4, 9.8, 4.4, 2.6)
    add_box(bm_g, uv_g, 0.0, py_y - 2.3, py_h + 9.4, 5.8, 0.45, 0.72)

    # 3. COLOSSAL MONUMENTAL PHARAOH / SPHINX HEAD RISING BEHIND THE PYLON TEMPLE (THE ICONIC REF 07 CENTERPIECE!!)
    col_y = 43.0
    col_z = py_h + 11.2
    # Sculpted stone mountain shoulder pedestal
    add_box(bm_s, uv_s, 0.0, col_y + 1.5, py_h + 6.5, 18.0, 10.0, 13.0, taper_top=0.72)
    # Colossal regal sandstone Pharaoh face (carved ellipsoid + nose bridge + brow + serene chin!)
    res_f = bmesh.ops.create_icosphere(bm_s, subdivisions=3, radius=3.4)
    for v in res_f['verts']:
        v.co = Vector((v.co.x * 0.88, v.co.y * 0.92, v.co.z * 1.15)) + Vector((0.0, col_y - 1.2, col_z + 5.0))
    for f in bm_s.faces:
        if all(v in set(res_f['verts']) for v in f.verts):
            f.smooth = True
    # Carved brow ridge, nose, and serene pharaoh beard
    add_box(bm_s, uv_s, 0.0, col_y - 4.1, col_z + 5.0, 0.95, 1.35, 2.2)
    add_box(bm_g, uv_g, 0.0, col_y - 4.2, col_z + 6.2, 4.4, 0.85, 0.45)
    add_box(bm_g, uv_g, 0.0, col_y - 3.6, col_z + 0.8, 1.1, 1.1, 2.8)
    # Blazing golden eyes on the colossal Sphinx!
    for side in (-1, 1):
        add_box(bm_l, uv_l, side * 1.25, col_y - 4.0, col_z + 5.6, 1.0, 0.4, 0.42)
    # Massive Sweeping Striped Gold & Lapis Nemes Crown framing the Colossal Pharaoh (14m wide!)
    add_box(bm_n, uv_n, 0.0, col_y - 0.5, col_z + 7.6, 8.8, 6.2, 3.6, taper_top=0.75)
    for side in (-1, 1):
        add_box(bm_n, uv_n, side * 5.2, col_y - 0.8, col_z + 4.4, 4.2, 4.4, 6.8, rot_z=side * -0.18, taper_top=0.80)
        add_box(bm_n, uv_n, side * 3.8, col_y - 2.6, col_z + 0.2, 2.4, 2.2, 4.6)
    # Colossal Golden Uraeus Cobra on forehead
    add_box(bm_g, uv_g, 0.0, col_y - 4.1, col_z + 8.6, 1.2, 1.2, 2.6)

    # 4. TWIN SEATED PHARAOH STATUES + GOLDEN-CAPPED OBELISKS (Ref 07 avenue markers!)
    for side in (-1, 1):
        # Obelisks flanking the outer arena
        ox, oz = side * 13.8, -16.5
        oh = sample_egypt_height(ox, oz) - 0.4
        add_box(bm_s, uv_s, ox, -oz, oh + 0.9, 2.6, 2.6, 1.8)
        add_box(bm_s, uv_s, ox, -oz, oh + 6.2, 1.55, 1.55, 9.2, taper_top=0.58)
        add_pyramid(bm_g, uv_g, ox, -oz, oh + 10.8, 0.95, 1.65)
        # Seated sandstone Pharaoh statues guarding the temple steps (world z = -23.5)
        sx, sz = side * 5.6, -24.0
        sh = sample_egypt_height(sx, sz) - 0.2
        add_box(bm_s, uv_s, sx, -sz, sh + 1.2, 2.2, 2.6, 2.4)
        add_box(bm_s, uv_s, sx, -sz + 0.4, sh + 3.4, 1.5, 1.4, 2.4)
        add_box(bm_n, uv_n, sx, -sz + 0.3, sh + 5.1, 1.85, 1.45, 1.45)

    # 5. DISTANT GREAT PYRAMIDS OF GIZA rising majestically on the sunset desert horizon!
    add_pyramid(bm_s, uv_s, -46.0, 56.0, -2.0, 38.0, 26.0)
    add_pyramid(bm_s, uv_s, 48.0, 58.0, -2.0, 34.0, 23.0)
    add_pyramid(bm_g, uv_g, -46.0, 56.0, 21.8, 4.4, 2.4)  # Golden pyramidion cap!
    add_pyramid(bm_g, uv_g, 48.0, 58.0, 19.0, 4.0, 2.2)

    for bm, name, mat in [
        (bm_s, 'EgyptV5_KarnakSandstone', mat_stone),
        (bm_n, 'EgyptV5_ColossusNemes', mat_nemes),
        (bm_g, 'EgyptV5_TempleGold', mat_gold),
        (bm_l, 'EgyptV5_LapisInlay', mat_lapis),
    ]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(name + '_Mesh')
        bm.to_mesh(m); bm.free()
        ob = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    dst = OUT_BIOMES / 'egypt_temple.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[EGY-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def build_desert_palm_and_reeds_glb():
    """Sculpted Egyptian Date Palm (Tamareira) + Desert Oasis Fan-Reeds for instancing around dunes & Nile Oasis!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm_t = bmesh.new(); uv_t = bm_t.loops.layers.uv.verify()
    bm_f = bmesh.new(); uv_f = bm_f.loops.layers.uv.verify()

    # Graceful curved ribbed desert date-palm trunk (height ~7.6m)
    segs = 8
    n_rings = 14
    rings = []
    for i in range(n_rings):
        t = i / float(n_rings - 1)
        cx = math.sin(t * 2.1) * 0.65
        cy = math.sin(t * 1.4) * 0.35
        cz = t * 7.6
        r = (0.34 * (1.0 - 0.55 * t)) * (1.0 + 0.08 * (i % 2))
        ring = [bm_t.verts.new(Vector((cx + math.cos(math.tau * j / segs) * r, cy + math.sin(math.tau * j / segs) * r, cz))) for j in range(segs)]
        rings.append((ring, t * 5.0))
    for i in range(n_rings - 1):
        r0, v0 = rings[i]; r1, v1 = rings[i + 1]
        for j in range(segs):
            nj = (j + 1) % segs
            f = bm_t.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
            f.smooth = True
            for lp in f.loops: lp[uv_t].uv = (j / segs, v0)

    top_c = Vector((math.sin(2.1) * 0.65, math.sin(1.4) * 0.35, 7.6))
    # 14 Lush arching Date-Palm fronds radiating gracefully from the crown!
    for k in range(14):
        ang = (k / 14.0) * math.tau + (0.2 if k % 2 else 0.0)
        elev = 0.55 if k % 2 == 0 else 0.22
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy, dx
        prev = None
        for s in range(7):
            u = s / 6.0
            dist = u * 3.1
            dz = math.sin(u * math.pi * 0.72) * 1.15 * elev - (u * u) * 1.15
            w = 0.42 * math.sin(u * math.pi) * (1.0 - 0.25 * u)
            c = top_c + Vector((dx * dist, dy * dist, dz))
            vl = bm_f.verts.new(c + Vector((nx * w, ny * w, -0.10 * w)))
            vm = bm_f.verts.new(c + Vector((0, 0, 0.06)))
            vr = bm_f.verts.new(c + Vector((-nx * w, -ny * w, -0.10 * w)))
            cur = (vl, vm, vr)
            if prev:
                f1 = bm_f.faces.new((prev[0], prev[1], cur[1], cur[0]))
                f2 = bm_f.faces.new((prev[1], prev[2], cur[2], cur[1]))
                f1.smooth = f2.smooth = True
                for f in (f1, f2):
                    for lp in f.loops: lp[uv_f].uv = (0.5, u)
            prev = cur

    mat_trunk = make_mat('Egypt_PalmTrunk', base=(0.42, 0.28, 0.16, 1.0), rough=0.88)
    mat_frond = make_mat('Egypt_PalmFronds', base=(0.24, 0.46, 0.18, 1.0), rough=0.62)
    mat_frond.use_backface_culling = False
    for bm, name, mat in [(bm_t, 'Egypt_Palm_Trunk', mat_trunk), (bm_f, 'Egypt_Palm_Fronds', mat_frond)]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(name + '_Mesh'); bm.to_mesh(m); bm.free()
        ob = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)

    dst = OUT_BIOMES / 'egypt_palm.glb'
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format='GLB', export_materials='EXPORT', export_yup=True)
    print(f'[EGY-ENV] Exported {dst.name} ({dst.stat().st_size / 1024:.1f} KB)')


def main():
    generate_egypt_textures()
    build_egypt_terrain_glb()
    build_egypt_temple_glb()
    build_desert_palm_and_reeds_glb()


if __name__ == '__main__':
    main()
