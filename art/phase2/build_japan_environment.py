#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 3: JAPAO (REF 08 — MONTANHAS DE MOMIJI)
Gera o cenario 100% EXCLUSIVO das Ilhas do Japao (Jardim dos Ventos):
1. public/assets/v3/biomes/japan_terrain.glb
   - Malha continua 84x84 em paridade 1:1 com sampleTerritoryHeight(japao)!
   - Texturas fotogrametricas reais Poly Haven CC0:
     * japanese_stone_wall (calcada de pedras tradicionais & patio zen)
     * mossy_rock (encostas musgosas de montanha)
     * tapete carmim/ambar de folhas de outono Momiji!
2. public/assets/v3/biomes/japan_pagoda.glb
   - Grande Pagode Vermelhao/Cedro de 4 andares (Goju-no-to) com telhados curvos erguidos,
     janelas shoji iluminadas em ambar e pinaculo dourado (Sorin) atras do Portal!
   - Dois Pavilhoes de Templo de Encosta (Ref 08!) sobre muros de pedra japonesa (x = ±16.5, z = -5.5)!
   - Avenida de Portoes Torii Vermelhoes (z = 11.5, 2.5, -6.5)!
   - Lanternas de Pedra Toro com luz ambar + Ponte Zen arqueada vermelha junto ao Lago Zen!
3. public/assets/v3/biomes/japan_maple_crimson.glb & japan_maple_gold.glb & japan_cedar.glb
   - Bordos Japoneses Momiji (carmim-escarlate e ouro-outono, Ref 08!) com troncos nodosos
     texturizados com Poly Haven CC0 japanese_cedar_bark + Cedros Sugi de montanha!
"""
import math
import random
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_TEX = ROOT / 'art/phase2/cc0/textures'
BRAZIL_CC0 = ROOT / 'art/v3_phase1b/cc0/textures'
TEX_OUT = ROOT / 'art/phase2/textures/japan_env'
OUT_TERRAIN = ROOT / 'public/assets/v3/biomes/japan_terrain.glb'
OUT_PAGODA = ROOT / 'public/assets/v3/biomes/japan_pagoda.glb'
OUT_MAPLE_RED = ROOT / 'public/assets/v3/biomes/japan_maple_crimson.glb'
OUT_MAPLE_GOLD = ROOT / 'public/assets/v3/biomes/japan_maple_gold.glb'
OUT_CEDAR = ROOT / 'public/assets/v3/biomes/japan_cedar.glb'
OUT_BLEND = ROOT / 'art/phase2/sources/japan_momiji_v5.blend'
for d in (TEX_OUT, OUT_TERRAIN.parent, OUT_BLEND.parent):
    d.mkdir(parents=True, exist_ok=True)


def find_tex(base: Path, slug: str, kw: str):
    tdir = base / slug
    if not tdir.exists():
        return None
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def sample_japan_height(x: float, z: float) -> float:
    """EXACT 1:1 parity with src/game/territories/terrainMath.ts sampleTerritoryHeight(japao)!
    japao: order=4, seed=5.48, hillAmp=0.36, hillFreq=0.19, miranteHeight=1.85, basinDepth=0.55,
           valleyRimHeight=8.5, focus=(10.5, 4.5).
    """
    seed = 4 * 1.37  # 5.48
    hill_amp = 0.36
    hill_freq = 0.13 + (4 % 5) * 0.015  # 0.19
    mirante_h = 1.85
    basin_d = 0.55
    rim_h = 8.5

    h = (
        math.sin(x * hill_freq + seed) * math.cos(z * (hill_freq * 0.85) - seed * 0.5) * hill_amp
        + math.sin((x + z) * 0.085 + seed * 1.4) * (hill_amp * 0.55)
    )
    h += math.exp(-((x - 14.5) ** 2 + (z + 6.0) ** 2) / 56.0) * mirante_h
    h += math.exp(-((x + 14.0) ** 2 + (z + 6.0) ** 2) / 54.0) * (mirante_h * 0.82)
    h -= math.exp(-((x - 10.5) ** 2 + (z - 4.5) ** 2) / 28.0) * basin_d

    path_x = math.sin(z * 0.12 + seed * 0.3) * 1.25
    d_path = abs(x - path_x)
    if d_path < 3.4 and -28.0 < z < 20.0:
        f = max(0.0, 1.0 - d_path / 3.4)
        h *= 1.0 - f * 0.72

    d_arena = math.hypot(x, z + 19.5)
    if d_arena < 11.2:
        blend = min(1.0, max(0.0, (11.2 - d_arena) / 4.2))
        h = h * (1.0 - blend) + 0.16 * blend

    d_start = math.hypot(x, z - 16.0)
    if d_start < 6.4:
        blend = min(1.0, max(0.0, (6.4 - d_start) / 3.2))
        h *= 1.0 - blend * 0.85

    edge = max(0.0, math.hypot(x * 0.84, (z + 4.0) * 0.78) - 21.8)
    h += min(rim_h, edge * edge * 0.075)
    return float(h)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_packed(path: Path, cs='sRGB'):
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = cs
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_mat(name, al=None, no=None, ro=None, base=(0.6, 0.5, 0.4, 1.0), rough=0.75, met=0.0, em_col=None, em_str=0.0, n_str=1.0, coat=0.0, alpha_cut=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Metallic'].default_value = met
    bsdf.inputs['Roughness'].default_value = rough
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
    if al:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = al
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = base
    if ro:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = ro
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
    if no:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = no
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if em_col is not None and em_str > 0:
        bsdf.inputs['Emission Color'].default_value = em_col
        bsdf.inputs['Emission Strength'].default_value = em_str
    return mat


def generate_japan_textures():
    S = 1024

    def tile_img(p, mode='RGB', tiles=4):
        im = Image.open(p).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * (S // tiles), ty * (S // tiles)))
        return np.array(out, dtype=np.float32) / 255.0

    stone_al = tile_img(find_tex(CC0_TEX, 'japanese_stone_wall', 'diff'), 'RGB', 4)
    stone_no = tile_img(find_tex(CC0_TEX, 'japanese_stone_wall', 'nor'), 'RGB', 4)
    stone_rg = tile_img(find_tex(CC0_TEX, 'japanese_stone_wall', 'rough'), 'L', 4)

    moss_al = tile_img(find_tex(CC0_TEX, 'mossy_rock', 'diff'), 'RGB', 4)
    moss_no = tile_img(find_tex(CC0_TEX, 'mossy_rock', 'nor'), 'RGB', 4)
    moss_rg = tile_img(find_tex(CC0_TEX, 'mossy_rock', 'rough'), 'L', 4)

    leaves_p = find_tex(BRAZIL_CC0, 'brown_mud_leaves_01', 'diff')
    leaves_raw = tile_img(leaves_p, 'RGB', 4) if leaves_p else moss_al.copy()
    # Grade fallen autumn Momiji maple carpet (rich warm crimson-russet-gold autumn floor!)
    momiji_floor = np.stack([
        np.clip(leaves_raw[..., 0] * 1.45 + 0.16, 0, 1),
        np.clip(leaves_raw[..., 1] * 0.72 + 0.05, 0, 1),
        np.clip(leaves_raw[..., 2] * 0.38 + 0.02, 0, 1),
    ], axis=-1)

    moss_garden = np.stack([
        np.clip(moss_al[..., 0] * 0.78, 0, 1),
        np.clip(moss_al[..., 1] * 0.96 + 0.04, 0, 1),
        np.clip(moss_al[..., 2] * 0.62, 0, 1),
    ], axis=-1)

    stone_walk = np.stack([
        np.clip(stone_al[..., 0] * 1.05 + 0.06, 0, 1),
        np.clip(stone_al[..., 1] * 1.02 + 0.05, 0, 1),
        np.clip(stone_al[..., 2] * 0.98 + 0.04, 0, 1),
    ], axis=-1)

    # World-space splat map matching X=[-42,42], Z=[-44,34]
    u = np.linspace(0.0, 1.0, S, dtype=np.float32)
    v = np.linspace(0.0, 1.0, S, dtype=np.float32)
    U, V = np.meshgrid(u, v)
    WX = -42.0 + U * 84.0
    WZ = 34.0 - V * 78.0

    seed = 5.48
    path_x = np.sin(WZ * 0.12 + seed * 0.3) * 1.25
    d_path = np.abs(WX - path_x)
    w_path = np.clip(1.0 - (d_path - 2.0) / 1.8, 0.0, 1.0) * ((WZ > -30.0) & (WZ < 22.0)).astype(np.float32)
    d_arena = np.hypot(WX, WZ + 19.5)
    w_arena = np.clip(1.0 - (d_arena - 8.2) / 3.2, 0.0, 1.0)
    w_stone = np.clip(np.maximum(w_path, w_arena), 0.0, 1.0)

    # Mossy Zen Garden around pond (10.5, 4.5) + hillside crimson Momiji fallen leaf drifts!
    d_pond = np.hypot(WX - 10.5, WZ - 4.5)
    w_moss = np.clip(1.0 - (d_pond - 5.5) / 7.5, 0.0, 1.0) * (1.0 - w_stone)
    # Autumn leaf patches scattered across valley & hillsides
    leaf_noise = 0.5 + 0.5 * np.sin(WX * 0.24 + np.cos(WZ * 0.20) * 1.8)
    w_leaves = np.clip((1.0 - w_stone) * (0.42 + 0.58 * leaf_noise) * (1.0 - 0.65 * w_moss), 0.0, 1.0)
    w_moss_rem = np.clip(1.0 - w_stone - w_leaves, 0.0, 1.0)
    w_moss_tot = np.clip(w_moss + w_moss_rem, 0.0, 1.0)
    tot = np.maximum(w_stone + w_leaves + w_moss_tot, 1e-4)
    w_stone /= tot; w_leaves /= tot; w_moss_tot /= tot

    ter_al = stone_walk * w_stone[..., None] + momiji_floor * w_leaves[..., None] + moss_garden * w_moss_tot[..., None]
    ter_no = stone_no * w_stone[..., None] + moss_no * (1.0 - w_stone[..., None])
    ter_rg = stone_rg * w_stone + moss_rg * (1.0 - w_stone)

    Image.fromarray(np.clip(ter_al * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_terrain_albedo.png')
    Image.fromarray(np.clip(ter_no * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_terrain_normal.png')
    Image.fromarray(np.clip((ter_rg * 0.85 + 0.10) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'japan_terrain_rough.png')

    # Architecture PBR textures (real CC0 Japanese Cedar Planks & Japanese Stone Wall!)
    cedar_al = tile_img(find_tex(CC0_TEX, 'japanese_cedar_planks', 'diff'), 'RGB', 2)
    cedar_no = tile_img(find_tex(CC0_TEX, 'japanese_cedar_planks', 'nor'), 'RGB', 2)
    # Rich dark warm hinoki timber & vermilion-lacquered cedar
    cedar_warm = np.stack([
        np.clip(cedar_al[..., 0] * 0.92 + 0.04, 0, 1),
        np.clip(cedar_al[..., 1] * 0.72 + 0.02, 0, 1),
        np.clip(cedar_al[..., 2] * 0.52, 0, 1),
    ], axis=-1)
    vermilion_wood = np.stack([
        np.clip(cedar_al[..., 0] * 0.55 + 0.58, 0, 1),
        np.clip(cedar_al[..., 1] * 0.22 + 0.08, 0, 1),
        np.clip(cedar_al[..., 2] * 0.16 + 0.06, 0, 1),
    ], axis=-1)

    Image.fromarray(np.clip(cedar_warm * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_cedar_albedo.png')
    Image.fromarray(np.clip(cedar_no * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_cedar_normal.png')
    Image.fromarray(np.clip(vermilion_wood * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_vermilion_albedo.png')

    # Stone foundation walls (japanese_stone_wall CC0)
    st_wall = tile_img(find_tex(CC0_TEX, 'japanese_stone_wall', 'diff'), 'RGB', 2)
    st_wall_no = tile_img(find_tex(CC0_TEX, 'japanese_stone_wall', 'nor'), 'RGB', 2)
    Image.fromarray(np.clip(st_wall * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_stonewall_albedo.png')
    Image.fromarray(np.clip(st_wall_no * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_stonewall_normal.png')

    # Tree Bark (japanese_cedar_bark CC0)
    bark_al = tile_img(find_tex(CC0_TEX, 'japanese_cedar_bark', 'diff'), 'RGB', 2)
    bark_no = tile_img(find_tex(CC0_TEX, 'japanese_cedar_bark', 'nor'), 'RGB', 2)
    Image.fromarray(np.clip(bark_al * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_bark_albedo.png')
    Image.fromarray(np.clip(bark_no * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'japan_bark_normal.png')

    # Fiery Ref 08 Momiji Crimson Maple & Autumn Gold Maple foliage canopy textures (organic dappled leaf clusters!)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    leaf_pat = (
        0.50
        + 0.25 * np.sin(xx * 42.0 + np.cos(yy * 38.0) * 2.2)
        + 0.25 * np.cos(yy * 46.0 - np.sin(xx * 34.0) * 2.0)
    )
    leaf_pat = np.clip(leaf_pat, 0.0, 1.0)
    red_dark = np.array([0.48, 0.05, 0.06], dtype=np.float32)[None, None, :]
    red_bright = np.array([0.96, 0.16, 0.12], dtype=np.float32)[None, None, :]
    red_tip = np.array([1.0, 0.42, 0.14], dtype=np.float32)[None, None, :]
    crimson_tex = red_dark * (1.0 - leaf_pat[..., None]) + red_bright * leaf_pat[..., None]
    crimson_tex = crimson_tex * 0.80 + red_tip * (np.clip((leaf_pat - 0.65) / 0.35, 0, 1)[..., None] * 0.45)

    gold_dark = np.array([0.62, 0.18, 0.05], dtype=np.float32)[None, None, :]
    gold_bright = np.array([0.98, 0.56, 0.10], dtype=np.float32)[None, None, :]
    gold_tip = np.array([1.0, 0.84, 0.22], dtype=np.float32)[None, None, :]
    gold_tex = gold_dark * (1.0 - leaf_pat[..., None]) + gold_bright * leaf_pat[..., None]
    gold_tex = gold_tex * 0.82 + gold_tip * (np.clip((leaf_pat - 0.62) / 0.38, 0, 1)[..., None] * 0.48)

    pine_dark = np.array([0.08, 0.22, 0.14], dtype=np.float32)[None, None, :]
    pine_mid = np.array([0.16, 0.36, 0.22], dtype=np.float32)[None, None, :]
    cedar_fol = pine_dark * (1.0 - leaf_pat[..., None]) + pine_mid * leaf_pat[..., None]

    Image.fromarray(np.clip(crimson_tex * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'momiji_crimson.png')
    Image.fromarray(np.clip(gold_tex * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'momiji_gold.png')
    Image.fromarray(np.clip(cedar_fol * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'sugi_needles.png')
    print('[JPN-ENV] Generated photogrammetric CC0 Japan stone, cedar, bark & Ref 08 Momiji autumn PBR maps')


def build_terrain():
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    NX, NZ = 84, 84
    grid = []
    for iz in range(NZ + 1):
        v_coord = iz / NZ
        wz = 34.0 - v_coord * 78.0
        row = []
        for ix in range(NX + 1):
            u_coord = ix / NX
            wx = -42.0 + u_coord * 84.0
            wy = sample_japan_height(wx, wz)
            # Blender Z-up -> glTF Y-up: (wx, -wz, wy)
            row.append(bm.verts.new((wx, -wz, wy)))
        grid.append(row)
    for iz in range(NZ):
        for ix in range(NX):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
            uvs = [(ix / NX, 1.0 - iz / NZ), ((ix + 1) / NX, 1.0 - iz / NZ), ((ix + 1) / NX, 1.0 - (iz + 1) / NZ), (ix / NX, 1.0 - (iz + 1) / NZ)]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new('JapanV5_Terrain_Mesh')
    bm.to_mesh(m); bm.free()
    ob = bpy.data.objects.new('JapanV5_Terrain', m)
    bpy.context.collection.objects.link(ob)
    mat = make_mat(
        'JapanV5_TerrainMat',
        al=load_packed(TEX_OUT / 'japan_terrain_albedo.png', 'sRGB'),
        no=load_packed(TEX_OUT / 'japan_terrain_normal.png', 'Non-Color'),
        ro=load_packed(TEX_OUT / 'japan_terrain_rough.png', 'Non-Color'),
        rough=0.84,
        n_str=0.90,
    )
    ob.data.materials.append(mat)
    return ob


def add_box(bm, uv_l, cx, cy, cz, sx, sy, sz, rot_z=0.0, uv_s=0.35):
    res = bmesh.ops.create_cube(bm, size=1.0)
    rz = Euler((0, 0, rot_z), 'XYZ').to_matrix().to_4x4()
    c = Vector((cx, cy, cz))
    for v in res['verts']:
        v.co = (rz @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))) + c
    vs = set(res['verts'])
    for f in bm.faces:
        if all(v in vs for v in f.verts):
            f.smooth = False
            for lp in f.loops:
                lp[uv_l].uv = ((lp.vert.co.x + lp.vert.co.y) * uv_s, lp.vert.co.z * uv_s)


def add_cyl(bm, uv_l, cx, cy, z0, z1, r0, r1, segs=12, uv_s=0.45):
    h = z1 - z0
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=h)
    c = Vector((cx, cy, z0 + h * 0.5))
    for v in res['verts']:
        v.co += c
    vs = set(res['verts'])
    for f in bm.faces:
        if all(v in vs for v in f.verts):
            f.smooth = True
            for lp in f.loops:
                ang = math.atan2(lp.vert.co.y - cy, lp.vert.co.x - cx)
                lp[uv_l].uv = (ang / math.pi * 1.5, lp.vert.co.z * uv_s)


def add_upturned_pagoda_roof(bm, uv_l, cx, cy, base_z, w_bot, d_bot, w_top, d_top, height, flare=0.48, rot_z=0.0):
    """Authentic Japanese curved upturned pagoda roof (Irimoya / Hogyo sweep) with sculpted corner eaves!"""
    rz = Euler((0, 0, rot_z), 'XYZ').to_matrix()
    rings = []
    n_rings = 5
    for ri in range(n_rings):
        t = ri / (n_rings - 1)
        # Concave Japanese roof curve + upturned corners!
        curve = t * t
        rw = (w_bot * 0.5) * (1.0 - t) + (w_top * 0.5) * t
        rd = (d_bot * 0.5) * (1.0 - t) + (d_top * 0.5) * t
        z_mid = base_z + height * (0.28 * t + 0.72 * curve)
        pts_ring = []
        # 8 perimeter points (4 corners upturned + 4 edge midpoints sagging smoothly)
        perim = [
            (-rw, -rd, True), (0.0, -rd * 0.94, False),
            (rw, -rd, True), (rw * 0.94, 0.0, False),
            (rw, rd, True), (0.0, rd * 0.94, False),
            (-rw, rd, True), (-rw * 0.94, 0.0, False),
        ]
        for px, py, is_corner in perim:
            up_lift = flare * (1.0 - t) * (1.0 - t) if is_corner else 0.0
            local = rz @ Vector((px, py, z_mid + up_lift))
            pts_ring.append(bm.verts.new(Vector((cx + local.x, cy + local.y, local.z))))
        rings.append(pts_ring)
    for ri in range(n_rings - 1):
        for si in range(8):
            ni = (si + 1) % 8
            f = bm.faces.new((rings[ri][si], rings[ri][ni], rings[ri + 1][ni], rings[ri + 1][si]))
            f.smooth = True
            for lp in f.loops:
                lp[uv_l].uv = ((lp.vert.co.x + lp.vert.co.y) * 0.35, lp.vert.co.z * 0.35)
    # Close roof cap
    f_cap = bm.faces.new(rings[-1])
    f_cap.smooth = False
    for lp in f_cap.loops:
        lp[uv_l].uv = (lp.vert.co.x * 0.3, lp.vert.co.y * 0.3)


def add_torii_gate(bm_verm, uv_v, bm_dark, uv_d, bm_gold, uv_g, wx, wz, scale=1.0, rot_z=0.0):
    """Iconic Japanese Vermilion Torii Gate with curved upturned Kasagi beam & black stone bases!"""
    cy = -wz
    gz = sample_japan_height(wx, wz) - 0.25
    rz = Euler((0, 0, rot_z), 'XYZ').to_matrix()

    def pt(lx, ly, lz):
        v = rz @ Vector((lx * scale, ly * scale, lz * scale))
        return (wx + v.x, cy + v.y, gz + v.z)

    # Twin Vermilion Pillars (Hashira) + Black Basalt Footings (Kamebara)
    for sx in (-2.55, 2.55):
        px, py, _ = pt(sx, 0.0, 0.0)
        add_cyl(bm_dark, uv_d, px, py, gz, gz + 0.95 * scale, 0.42 * scale, 0.36 * scale, segs=10)
        add_cyl(bm_verm, uv_v, px, py, gz + 0.90 * scale, gz + 5.65 * scale, 0.30 * scale, 0.25 * scale, segs=12)

    # Lower horizontal tie beam (Nuki) + Center Tablet (Gakuzuka)
    nx, ny, nz = pt(0.0, 0.0, 4.45)
    add_box(bm_verm, uv_v, nx, ny, nz, 6.8 * scale, 0.32 * scale, 0.42 * scale, rot_z=rot_z)
    gx, gy, gz_t = pt(0.0, 0.0, 5.05)
    add_box(bm_dark, uv_d, gx, gy, gz_t, 0.72 * scale, 0.36 * scale, 0.92 * scale, rot_z=rot_z)
    add_box(bm_gold, uv_g, gx, gy, gz_t, 0.48 * scale, 0.40 * scale, 0.68 * scale, rot_z=rot_z)

    # Upper curved Kasagi lintel (center + 2 upturned wings!)
    kx, ky, kz = pt(0.0, 0.0, 5.65)
    add_box(bm_verm, uv_v, kx, ky, kz, 6.2 * scale, 0.56 * scale, 0.44 * scale, rot_z=rot_z)
    add_box(bm_dark, uv_d, kx, ky, kz + 0.26 * scale, 6.4 * scale, 0.68 * scale, 0.20 * scale, rot_z=rot_z)
    for side in (-1, 1):
        wx_p, wy_p, wz_p = pt(side * 3.65, 0.0, 5.88)
        res = bmesh.ops.create_cube(bm_dark, size=1.0)
        m_rot = Euler((0.0, -side * 0.22, rot_z), 'XYZ').to_matrix().to_4x4()
        for v in res['verts']:
            v.co = (m_rot @ Vector((v.co.x * 1.45 * scale, v.co.y * 0.68 * scale, v.co.z * 0.42 * scale))) + Vector((wx_p, wy_p, wz_p))
        for f in bm_dark.faces:
            if all(v in set(res['verts']) for v in f.verts):
                for lp in f.loops:
                    lp[uv_d].uv = (lp.vert.co.x * 0.3, lp.vert.co.z * 0.3)


def build_japan_architecture():
    bm_stone = bmesh.new(); uv_st = bm_stone.loops.layers.uv.verify()
    bm_cedar = bmesh.new(); uv_cd = bm_cedar.loops.layers.uv.verify()
    bm_verm = bmesh.new(); uv_vm = bm_verm.loops.layers.uv.verify()
    bm_dark = bmesh.new(); uv_dk = bm_dark.loops.layers.uv.verify()
    bm_gold = bmesh.new(); uv_gd = bm_gold.loops.layers.uv.verify()
    bm_glow = bmesh.new(); uv_gl = bm_glow.loops.layers.uv.verify()

    # 1. GRAND 4-TIERED GOJU-NO-TO PAGODA rising majestically behind the Portal (x=0, wz=-38.5 -> cy=+38.5)!
    px, py = 0.0, 38.5
    base_z = sample_japan_height(0.0, -38.5) - 1.5
    # Massive Japanese Stone Foundation Terrace (Ishigaki!)
    add_box(bm_stone, uv_st, px, py, base_z + 1.8, 13.5, 13.5, 3.6)
    add_box(bm_stone, uv_st, px, py - 6.8, base_z + 1.4, 5.4, 2.2, 2.8)
    z_cur = base_z + 3.6
    for tier in range(4):
        sc = 1.0 - tier * 0.14
        w_body = 7.4 * sc
        h_body = 3.15 * (1.0 - tier * 0.06)
        # Warm Cedar Wall Core + Vermilion Corner Pillars + Warm Glowing Shoji Windows!
        add_box(bm_cedar, uv_cd, px, py, z_cur + h_body * 0.5, w_body, w_body, h_body)
        add_box(bm_glow, uv_gl, px, py, z_cur + h_body * 0.52, w_body + 0.14, w_body * 0.56, h_body * 0.52)
        add_box(bm_glow, uv_gl, px, py, z_cur + h_body * 0.52, w_body * 0.56, w_body + 0.14, h_body * 0.52)
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_cyl(bm_verm, uv_vm, px + sx * (w_body * 0.50), py + sy * (w_body * 0.50), z_cur, z_cur + h_body, 0.28 * sc, 0.24 * sc, segs=8)
        # Balcony railing
        add_box(bm_verm, uv_vm, px, py, z_cur + 0.55, w_body + 1.05, w_body + 1.05, 0.35)
        # Upturned Vermilion-Crimson Curved Roof!
        roof_w = w_body + 4.4 * sc
        add_upturned_pagoda_roof(bm_verm, uv_vm, px, py, z_cur + h_body - 0.15, roof_w, roof_w, w_body * 0.72, w_body * 0.72, 1.95 * sc, flare=0.68 * sc)
        # Dark wooden under-eave trim & golden ridge ornament
        add_box(bm_dark, uv_dk, px, py, z_cur + h_body - 0.22, w_body + 1.4, w_body + 1.4, 0.26)
        z_cur += h_body + 1.45 * sc

    # Towering Golden Sorin Pagoda Spire crowning the 4th roof!
    add_cyl(bm_gold, uv_gd, px, py, z_cur - 0.3, z_cur + 6.4, 0.36, 0.08, segs=12)
    for ri in range(5):
        add_cyl(bm_gold, uv_gd, px, py, z_cur + 1.0 + ri * 0.75, z_cur + 1.24 + ri * 0.75, 0.62 - ri * 0.06, 0.62 - ri * 0.06, segs=12)

    # 2. REF 08 TWIN CLIFFSIDE AUTUMN TEMPLE PAVILIONS perched on Eastern & Western Momiji Terraces!
    for side in (-1, 1):
        tx, wz = side * 16.8, -6.5
        ty = -wz
        tz = sample_japan_height(tx, wz) - 0.9
        rot_t = -side * 0.28
        # Japanese Stone Foundation Wall (Ishigaki) + Cedar Pavilion + Double Curved Crimson Roof + Warm Shoji Glow!
        add_box(bm_stone, uv_st, tx, ty, tz + 1.6, 8.8, 7.6, 3.4, rot_z=rot_t)
        add_box(bm_cedar, uv_cd, tx, ty, tz + 4.8, 6.6, 5.6, 3.0, rot_z=rot_t)
        add_box(bm_glow, uv_gl, tx, ty, tz + 4.85, 6.75, 3.4, 1.55, rot_z=rot_t)
        add_box(bm_glow, uv_gl, tx, ty, tz + 4.85, 3.8, 5.75, 1.55, rot_z=rot_t)
        add_box(bm_verm, uv_vm, tx, ty, tz + 3.65, 7.6, 6.6, 0.38, rot_z=rot_t)
        add_upturned_pagoda_roof(bm_verm, uv_vm, tx, ty, tz + 6.1, 10.6, 9.2, 5.4, 4.6, 2.25, flare=0.62, rot_z=rot_t)
        # Upper Pavilion Lantern Tier
        add_box(bm_cedar, uv_cd, tx, ty, tz + 9.1, 4.4, 3.8, 1.9, rot_z=rot_t)
        add_box(bm_glow, uv_gl, tx, ty, tz + 9.15, 4.55, 2.2, 0.95, rot_z=rot_t)
        add_upturned_pagoda_roof(bm_verm, uv_vm, tx, ty, tz + 9.9, 7.4, 6.4, 1.2, 1.0, 1.85, flare=0.52, rot_z=rot_t)
        add_cyl(bm_gold, uv_gd, tx, ty, tz + 11.6, tz + 13.9, 0.22, 0.05, segs=10)

    # 3. AVENUE OF ICONIC VERMILION TORII GATES framing the ceremonial stone approach!
    for wz_g, sc_g in [(12.0, 1.04), (2.2, 1.00), (-7.2, 1.06)]:
        px_g = math.sin(wz_g * 0.12 + 5.48 * 0.3) * 1.25
        add_torii_gate(bm_verm, uv_vm, bm_dark, uv_dk, bm_gold, uv_gd, px_g, wz_g, scale=sc_g, rot_z=0.0)

    # 4. CARVED GRANITE TORO STONE LANTERNS with warm glowing amber paper windows!
    lantern_spots = [
        (-4.2, 14.2), (4.4, 14.0),
        (-4.4, 6.2), (5.0, 5.8),
        (-4.8, -2.5), (5.2, -2.8),
        (-6.2, -12.8), (6.4, -13.0),
        (7.4, 7.2), (13.6, 2.2),
    ]
    for lx, lwz in lantern_spots:
        ly = -lwz
        lz = sample_japan_height(lx, lwz) - 0.1
        add_box(bm_stone, uv_st, lx, ly, lz + 0.22, 0.85, 0.85, 0.44)
        add_cyl(bm_stone, uv_st, lx, ly, lz + 0.40, lz + 1.55, 0.24, 0.18, segs=8)
        add_box(bm_stone, uv_st, lx, ly, lz + 1.62, 0.72, 0.72, 0.20)
        add_box(bm_glow, uv_gl, lx, ly, lz + 2.02, 0.48, 0.48, 0.60)
        add_upturned_pagoda_roof(bm_stone, uv_st, lx, ly, lz + 2.30, 1.28, 1.28, 0.22, 0.22, 0.42, flare=0.14)
        add_cyl(bm_gold, uv_gd, lx, ly, lz + 2.70, lz + 2.95, 0.10, 0.02, segs=8)

    # 5. CURVED VERMILION ZEN ARCH BRIDGE beside the Zen Garden Pond (x=10.5, wz=4.5)!
    bx, bwz = 10.5, 8.2
    by = -bwz
    bz = sample_japan_height(bx, bwz) - 0.08
    for bi in range(9):
        t = (bi / 8.0) * 2.0 - 1.0  # -1..+1
        lx = bx + t * 2.8
        arch_z = bz + 0.85 * (1.0 - t * t)
        add_box(bm_cedar, uv_cd, lx, by, arch_z, 0.78, 1.95, 0.22)
        for ry_s in (-0.92, 0.92):
            add_box(bm_verm, uv_vm, lx, by + ry_s, arch_z + 0.58, 0.82, 0.14, 0.16)
            if bi % 2 == 0:
                add_cyl(bm_verm, uv_vm, lx, by + ry_s, arch_z, arch_z + 0.92, 0.09, 0.08, segs=8)
                add_cyl(bm_gold, uv_gd, lx, by + ry_s, arch_z + 0.92, arch_z + 1.06, 0.11, 0.05, segs=8)

    mat_stone = make_mat('Japan_StoneWall', al=load_packed(TEX_OUT / 'japan_stonewall_albedo.png', 'sRGB'), no=load_packed(TEX_OUT / 'japan_stonewall_normal.png', 'Non-Color'), rough=0.84, n_str=1.0)
    mat_cedar = make_mat('Japan_CedarPlanks', al=load_packed(TEX_OUT / 'japan_cedar_albedo.png', 'sRGB'), no=load_packed(TEX_OUT / 'japan_cedar_normal.png', 'Non-Color'), rough=0.72, n_str=0.9)
    mat_verm = make_mat('Japan_VermilionLacquer', al=load_packed(TEX_OUT / 'japan_vermilion_albedo.png', 'sRGB'), no=load_packed(TEX_OUT / 'japan_cedar_normal.png', 'Non-Color'), rough=0.38, coat=0.45, n_str=0.6)
    mat_dark = make_mat('Japan_CharredTimber', base=(0.11, 0.10, 0.11, 1.0), rough=0.72, met=0.08)
    mat_gold = make_mat('Japan_PagodaGold', base=(0.98, 0.78, 0.24, 1.0), rough=0.22, met=0.92, coat=0.45)
    mat_glow = make_mat('Japan_ShojiWarmGlow', base=(1.0, 0.86, 0.54, 1.0), rough=0.20, em_col=(1.0, 0.68, 0.24, 1.0), em_str=2.6)

    objs = []
    for name, bm, mat in [
        ('JapanV5_StoneFoundations', bm_stone, mat_stone),
        ('JapanV5_CedarPavilion', bm_cedar, mat_cedar),
        ('JapanV5_VermilionRoofsTorii', bm_verm, mat_verm),
        ('JapanV5_DarkTimberTrim', bm_dark, mat_dark),
        ('JapanV5_GoldSpires', bm_gold, mat_gold),
        ('JapanV5_ShojiLanternGlow', bm_glow, mat_glow),
    ]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(name + '_Mesh')
        bm.to_mesh(m); bm.free()
        ob = bpy.data.objects.new(name, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        objs.append(ob)
    return objs


def export_japan_maple(out_path: Path, foliage_tex: Path, name_prefix: str, seed_val: int):
    """Sculpted Japanese Momiji Autumn Maple Tree (gnarled cedar-bark trunk + layered crimson/gold leaf cloud canopies!)."""
    clear_scene()
    rng = random.Random(seed_val)
    bm_tr = bmesh.new(); uv_tr = bm_tr.loops.layers.uv.verify()
    bm_lf = bmesh.new(); uv_lf = bm_lf.loops.layers.uv.verify()

    def add_branch(pts, rads, segs=7):
        rings = []
        for idx, (pt, r) in enumerate(zip(pts, rads)):
            p = Vector(pt)
            t = (Vector(pts[min(idx + 1, len(pts) - 1)]) - Vector(pts[max(idx - 1, 0)])).normalized()
            up = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
            b1 = t.cross(up).normalized()
            b2 = t.cross(b1).normalized()
            ring = []
            for s in range(segs):
                a = math.tau * s / segs
                ring.append(bm_tr.verts.new(p + (b1 * math.cos(a) + b2 * math.sin(a)) * r))
            rings.append(ring)
        for ri in range(len(rings) - 1):
            for s in range(segs):
                ns = (s + 1) % segs
                f = bm_tr.faces.new((rings[ri][s], rings[ri][ns], rings[ri + 1][ns], rings[ri + 1][s]))
                f.smooth = True
                for lp in f.loops:
                    lp[uv_tr].uv = (s / segs * 2.0, lp.vert.co.z * 0.45)

    # Graceful S-curved gnarled Japanese maple main trunk
    lean_x = rng.uniform(-0.35, 0.35)
    lean_y = rng.uniform(-0.30, 0.30)
    trunk_pts = [
        (0.0, 0.0, -0.25),
        (lean_x * 0.3, lean_y * 0.3, 1.15),
        (lean_x * 0.85, lean_y * 0.75, 2.45),
        (lean_x * 0.65, lean_y * 0.95, 3.65),
    ]
    add_branch(trunk_pts, [0.36, 0.26, 0.19, 0.11], segs=8)

    # 6 spreading Japanese maple boughs crowned with organic ruffled foliage pads (Ref 08!)
    canopy_centers = []
    for bi in range(6):
        a = bi * (math.tau / 6.0) + rng.uniform(-0.22, 0.22)
        start_z = 2.15 + (bi % 3) * 0.48
        reach = rng.uniform(1.85, 2.75)
        end_z = start_z + rng.uniform(1.05, 1.85)
        p0 = Vector((lean_x * 0.7, lean_y * 0.7, start_z))
        p1 = p0 + Vector((math.cos(a) * reach * 0.55, math.sin(a) * reach * 0.55, (end_z - start_z) * 0.55))
        p2 = p0 + Vector((math.cos(a) * reach, math.sin(a) * reach, end_z - start_z))
        add_branch([p0, p1, p2], [0.14, 0.09, 0.04], segs=6)
        canopy_centers.append((p2, rng.uniform(1.45, 1.95)))
        canopy_centers.append((p1.lerp(p2, 0.55) + Vector((0, 0, 0.45)), rng.uniform(1.15, 1.55)))
    # Top crown pad
    canopy_centers.append((Vector((lean_x * 0.65, lean_y * 0.95, 4.75)), 2.05))

    for center, rad in canopy_centers:
        res = bmesh.ops.create_icosphere(bm_lf, subdivisions=2, radius=1.0)
        vs = set(res['verts'])
        for v in res['verts']:
            # Sculpted horizontal Japanese maple layered cloud silhouette with organic leafy ruffling!
            n = 1.0 + 0.24 * math.sin(v.co.x * 5.2 + seed_val) * math.cos(v.co.y * 5.0 - v.co.z * 4.0)
            v.co = Vector((v.co.x * rad * n, v.co.y * rad * n, v.co.z * rad * 0.52 * n)) + center
        for f in bm_lf.faces:
            if all(v in vs for v in f.verts):
                f.smooth = True
                for lp in f.loops:
                    lp[uv_lf].uv = ((lp.vert.co.x + lp.vert.co.z) * 0.32, (lp.vert.co.y + lp.vert.co.z) * 0.32)

    mat_bark = make_mat('Japan_MapleBark', al=load_packed(TEX_OUT / 'japan_bark_albedo.png', 'sRGB'), no=load_packed(TEX_OUT / 'japan_bark_normal.png', 'Non-Color'), rough=0.88, n_str=1.0)
    mat_leaf = make_mat(f'{name_prefix}_Foliage', al=load_packed(foliage_tex, 'sRGB'), rough=0.62)

    for nm, bm, mat in [(f'{name_prefix}_Trunk', bm_tr, mat_bark), (f'{name_prefix}_Canopy', bm_lf, mat_leaf)]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(nm + '_Mesh')
        bm.to_mesh(m); bm.free()
        ob = bpy.data.objects.new(nm, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(out_path), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[JPN-ENV] Exported {out_path.name} ({out_path.stat().st_size / 1024:.1f} KB)')


def export_japan_cedar():
    """Tall misty Japanese Mountain Sugi Cedar (framing Ref 08 mountain slopes behind fiery Momiji!)."""
    clear_scene()
    bm_tr = bmesh.new(); uv_tr = bm_tr.loops.layers.uv.verify()
    bm_lf = bmesh.new(); uv_lf = bm_lf.loops.layers.uv.verify()

    add_cyl(bm_tr, uv_tr, 0.0, 0.0, -0.3, 9.6, 0.34, 0.07, segs=8)
    for ti in range(6):
        t = ti / 5.0
        z0 = 2.4 + t * 6.8
        rad = 2.45 * (1.0 - t * 0.72)
        h = 2.25 * (1.0 - t * 0.35)
        res = bmesh.ops.create_cone(bm_lf, cap_ends=True, cap_tris=False, segments=10, radius1=rad, radius2=rad * 0.14, depth=h)
        vs = set(res['verts'])
        for v in res['verts']:
            n = 1.0 + 0.18 * math.sin(math.atan2(v.co.y, v.co.x) * 5.0 + ti * 1.4)
            v.co = Vector((v.co.x * n, v.co.y * n, v.co.z + z0 + h * 0.5))
        for f in bm_lf.faces:
            if all(v in vs for v in f.verts):
                f.smooth = True
                for lp in f.loops:
                    lp[uv_lf].uv = (lp.vert.co.x * 0.35, lp.vert.co.z * 0.35)

    mat_bark = make_mat('Japan_CedarBark', al=load_packed(TEX_OUT / 'japan_bark_albedo.png', 'sRGB'), no=load_packed(TEX_OUT / 'japan_bark_normal.png', 'Non-Color'), rough=0.88)
    mat_need = make_mat('Japan_SugiNeedles', al=load_packed(TEX_OUT / 'sugi_needles.png', 'sRGB'), rough=0.72)

    for nm, bm, mat in [('Japan_Cedar_Trunk', bm_tr, mat_bark), ('Japan_Cedar_Canopy', bm_lf, mat_need)]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new(nm + '_Mesh')
        bm.to_mesh(m); bm.free()
        ob = bpy.data.objects.new(nm, m)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(OUT_CEDAR), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=84, export_yup=True)
    print(f'[JPN-ENV] Exported {OUT_CEDAR.name} ({OUT_CEDAR.stat().st_size / 1024:.1f} KB)')


def main():
    generate_japan_textures()

    # 1. Terrain GLB
    clear_scene()
    build_terrain()
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(OUT_TERRAIN), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=85, export_yup=True)
    print(f'[JPN-ENV] Exported {OUT_TERRAIN.name} ({OUT_TERRAIN.stat().st_size / 1024:.1f} KB)')

    # 2. Pagoda + Cliffside Temples + Torii Avenue + Lanterns + Zen Bridge GLB
    clear_scene()
    build_japan_architecture()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(OUT_PAGODA), export_format='GLB', export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=85, export_yup=True)
    print(f'[JPN-ENV] Exported {OUT_PAGODA.name} ({OUT_PAGODA.stat().st_size / 1024:.1f} KB)')

    # 3. Exclusive Japanese Momiji Crimson Maple, Autumn Gold Maple & Mountain Sugi Cedar GLBs!
    export_japan_maple(OUT_MAPLE_RED, TEX_OUT / 'momiji_crimson.png', 'Japan_MomijiCrimson', seed_val=11)
    export_japan_maple(OUT_MAPLE_GOLD, TEX_OUT / 'momiji_gold.png', 'Japan_MomijiGold', seed_val=29)
    export_japan_cedar()


if __name__ == '__main__':
    main()
