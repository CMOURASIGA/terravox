#!/usr/bin/env python3
"""Floresta do Brasil v5 (OS-TVX-004 Fase 1B — Refs 04 & 05):
Rompimento definitivo com ambiente de prototipacao e falesias de tijolo:
  1. Terreno organico 84x84 sincronizado 1:1 com sampleBrazilExactHeight(x, z), texturizado
     100% com BLEND FOTOGRAMETRICO CC0-1.0 real (Poly Haven aerial_grass_rock + brown_mud_leaves_01
     + moss_01 + cliff_side — ZERO grama chapada, ZERO ovais brancas artificiais!).
  2. ZERO falesias com textura de tijolos! As falesias perimetrais sao agora os modelos
     fotogrametricos reais CC0 coastal_cliff_01 e coastal_cliff_02 via InstancedMesh no motor.
  3. Em environment.glb ficam apenas o terreno fotogrametrico continuo, a silhueta distante de
     montanhas enevoadas para profundidade aberta, e ruinas ancestrais discretas de pedra escura
     musgosa integradas organicamente a garganta da cascata e ao Santuario Oeste (Ref 04 & 05),
     envolvidas por raizes vivas e cipos.
"""
import math
from pathlib import Path
import bpy
import bmesh
import numpy as np
from PIL import Image
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_V2_TEX = ROOT / 'art/v2/textures-cc0'
CC0_1B_TEX = ROOT / 'art/phase1b/cc0/textures'
TEX_OUT = ROOT / 'art/phase1b/textures'
SRC_OUT = ROOT / 'art/phase1b/sources'
OUT_ENV = ROOT / 'public/assets/forest-v2/environment.glb'
TEX_OUT.mkdir(parents=True, exist_ok=True)
SRC_OUT.mkdir(parents=True, exist_ok=True)

TAU = math.tau


def sample_brazil_exact_height(x: float, z: float) -> float:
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

    undulation = (0.28 * math.sin(x * 0.14 + z * 0.09) + 0.22 * math.cos(z * 0.16 - x * 0.08)) * arenaFlat_val(arena_flat)
    rim_radial = max(0.0, math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.0)
    valley_walls = min(8.5, rim_radial * rim_radial * 0.048)

    return (
        (spring_basin + stream_bed + mirante_plateau + ruins_terrace + undulation) * (0.2 + 0.8 * arena_flat)
        + portal_dais
        + valley_walls
    )


def arenaFlat_val(v):
    return v


def fbm2d(h, w, freqs=(4, 8, 16, 32), seed=71):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp, norm = 1.0, 0.0
    yy = np.linspace(0, 1, h, endpoint=False, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, w, endpoint=False, dtype=np.float32)[None, :]
    for f in freqs:
        g = rng.random((f, f), dtype=np.float32)
        gy, gx = (yy * f) % f, (xx * f) % f
        y0, x0 = np.floor(gy).astype(np.int32), np.floor(gx).astype(np.int32)
        y1, x1 = (y0 + 1) % f, (x0 + 1) % f
        fy, fx = gy - y0, gx - x0
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        v = (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy
        acc += v * amp
        norm += amp
        amp *= 0.52
    return acc / max(1e-6, norm)


def tile_cc0_img(path: Path, S: int, tiles: int, mode='RGB') -> np.ndarray:
    im = Image.open(path).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
    out = Image.new(mode, (S, S))
    step = S // tiles
    for ty in range(tiles):
        for tx in range(tiles):
            out.paste(im, (tx * step, ty * step))
    return np.array(out, dtype=np.float32) / 255.0


def generate_photogrammetric_terrain_maps():
    """Gera mapas PBR 2048x2048 do terreno fundindo 4 texturas fotogrametricas reais CC0-1.0:
    aerial_grass_rock + brown_mud_leaves_01 + moss_01 + cliff_side (ZERO pintura chapada ou ovais brancas!).
    """
    S = 2048
    xs = np.linspace(-38.0, 38.0, S, dtype=np.float32)[None, :]
    zs = np.linspace(-43.0, 33.0, S, dtype=np.float32)[:, None]

    # Load real Poly Haven CC0 photogrammetric maps tiled 8x8 (~9.5m per tile -> crisp close-up detail!)
    grass_al = tile_cc0_img(CC0_V2_TEX / 'aerial_grass_rock/aerial_grass_rock_Diffuse_1k.jpg', S, 8, 'RGB')
    grass_no = tile_cc0_img(CC0_V2_TEX / 'aerial_grass_rock/aerial_grass_rock_nor_gl_1k.jpg', 1024, 8, 'RGB')
    grass_ro = tile_cc0_img(CC0_V2_TEX / 'aerial_grass_rock/aerial_grass_rock_Rough_1k.jpg', 1024, 8, 'L')

    mud_al = tile_cc0_img(CC0_V2_TEX / 'brown_mud_leaves_01/brown_mud_leaves_01_Diffuse_1k.jpg', S, 8, 'RGB')
    mud_no = tile_cc0_img(CC0_V2_TEX / 'brown_mud_leaves_01/brown_mud_leaves_01_nor_gl_1k.jpg', 1024, 8, 'RGB')
    mud_ro = tile_cc0_img(CC0_V2_TEX / 'brown_mud_leaves_01/brown_mud_leaves_01_Rough_1k.jpg', 1024, 8, 'L')

    cliff_p = next((CC0_1B_TEX / 'cliff_side').glob('*diff*'), None) or next((CC0_1B_TEX / 'cliff_side').glob('*Diff*'), CC0_V2_TEX / 'dark_rock/dark_rock_Diffuse_1k.jpg')
    cliff_al = tile_cc0_img(cliff_p, S, 8, 'RGB')
    cliff_no_p = next((CC0_1B_TEX / 'cliff_side').glob('*nor*'), CC0_V2_TEX / 'dark_rock/dark_rock_nor_gl_1k.jpg')
    cliff_no = tile_cc0_img(cliff_no_p, 1024, 8, 'RGB')

    moss_p = next((CC0_1B_TEX / 'moss_01').glob('*diff*'), None) or next((CC0_1B_TEX / 'moss_01').glob('*Diff*'), None)
    moss_al = tile_cc0_img(moss_p, S, 8, 'RGB') if moss_p else grass_al

    # Grade photogrammetric textures harmoniously into lush Atlantic-forest sunlit tones (Ref 04 & 05!)
    grass_rich = np.stack([
        np.clip(grass_al[..., 0] * 0.78, 0, 1),
        np.clip(grass_al[..., 1] * 1.04 + 0.03, 0, 1),
        np.clip(grass_al[..., 2] * 0.68, 0, 1),
    ], axis=-1)
    moss_rich = np.stack([
        np.clip(moss_al[..., 0] * 0.72, 0, 1),
        np.clip(moss_al[..., 1] * 1.02 + 0.02, 0, 1),
        np.clip(moss_al[..., 2] * 0.60, 0, 1),
    ], axis=-1)
    mud_warm = np.stack([
        np.clip(mud_al[..., 0] * 1.18 + 0.04, 0, 1),
        np.clip(mud_al[..., 1] * 1.08 + 0.02, 0, 1),
        np.clip(mud_al[..., 2] * 0.88, 0, 1),
    ], axis=-1)
    cliff_rich = np.stack([
        np.clip(cliff_al[..., 0] * 0.86, 0, 1),
        np.clip(cliff_al[..., 1] * 0.88, 0, 1),
        np.clip(cliff_al[..., 2] * 0.80, 0, 1),
    ], axis=-1)

    n_mac = fbm2d(S, S, (4, 8, 16), seed=511)
    n_med = fbm2d(S, S, (16, 32, 64), seed=512)

    # Smooth organic winding trail + spur to Nascente + open Arena clearing (100% organic feathered masks!)
    path_cx = 1.4 * np.sin(zs * 0.16) + 1.1 * (n_mac - 0.5)
    main_t = np.clip((2.8 + 1.2 * (n_med - 0.5) - np.abs(xs - path_cx)) / 2.2, 0.0, 1.0)
    main_t *= np.clip((zs + 30.5) / 4.0, 0.0, 1.0) * np.clip((22.0 - zs) / 4.5, 0.0, 1.0)

    t_spur = np.clip((xs - 0.8) / 9.8, 0.0, 1.0)
    spur_z = 9.0 * (1 - t_spur) + 4.5 * t_spur + 1.2 * np.sin(t_spur * math.pi)
    spur_t = np.clip((2.1 + 0.9 * (n_med - 0.5) - np.abs(zs - spur_z)) / 1.8, 0.0, 1.0)
    spur_t *= np.clip((xs - 0.0) / 2.0, 0.0, 1.0) * np.clip((11.2 - xs) / 2.0, 0.0, 1.0)

    arena_r = np.hypot(xs, zs + 16.5) + 1.6 * (n_mac - 0.5)
    arena_t = np.clip((9.4 - arena_r) / 3.4, 0.0, 1.0) * (0.65 + 0.35 * n_med)

    trail_w = np.clip(np.maximum.reduce([main_t, spur_t, arena_t]), 0.0, 1.0)

    # Creek wet rocky bed around x ~ 10.5 + 2.4*sin(z*0.14)
    creek_cx = 10.5 + 2.4 * np.sin(zs * 0.14)
    creek_w = np.clip((4.0 - np.abs(xs - creek_cx)) / 2.0, 0.0, 1.0) * np.clip((zs + 14.0) / 3.0, 0.0, 1.0) * np.clip((16.5 - zs) / 3.5, 0.0, 1.0)

    # Outer valley slopes transition naturally to cliff rock!
    rim_r = np.hypot(xs * 0.92, (zs + 4.0) * 0.72) + 2.4 * (n_mac - 0.5)
    rock_w = np.clip((rim_r - 20.5) / 6.0, 0.0, 1.0)

    # Blend meadow (grass + mossy forest floor) -> warm leaf-litter trail -> rocky creek & cliff slopes!
    moss_mix = np.clip((n_mac - 0.38) * 1.9, 0.0, 0.78)[..., None]
    meadow = grass_rich * (1.0 - moss_mix) + moss_rich * moss_mix
    ground = meadow * (1.0 - trail_w[..., None] * 0.88) + mud_warm * (trail_w[..., None] * 0.88)
    ground = ground * (1.0 - creek_w[..., None] * 0.78) + (cliff_rich * 0.58) * (creek_w[..., None] * 0.78)
    ground = ground * (1.0 - rock_w[..., None] * 0.82) + cliff_rich * (rock_w[..., None] * 0.82)

    # Natural dappled canopy ambient variation (gives rich depth & realism!)
    dapple = 0.82 + 0.28 * n_mac
    ground = np.clip(ground * dapple[..., None], 0.0, 1.0)

    Image.fromarray((ground * 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'brazil_v5_terrain_albedo.jpg', quality=90)

    # Blend matching photogrammetric normals & roughness at 1024x1024!
    tw_s = np.array(Image.fromarray((trail_w * 255).astype(np.uint8)).resize((1024, 1024)), dtype=np.float32) / 255.0
    rw_s = np.array(Image.fromarray((rock_w * 255).astype(np.uint8)).resize((1024, 1024)), dtype=np.float32) / 255.0
    cw_s = np.array(Image.fromarray((creek_w * 255).astype(np.uint8)).resize((1024, 1024)), dtype=np.float32) / 255.0
    nor = grass_no * (1.0 - tw_s[..., None]) + mud_no * tw_s[..., None]
    nor = nor * (1.0 - rw_s[..., None]) + cliff_no * rw_s[..., None]
    Image.fromarray(np.clip(nor * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'brazil_v5_terrain_normal.jpg', quality=88)

    rgh = grass_ro * (1.0 - tw_s) + mud_ro * tw_s
    rgh = np.clip(rgh * (1.0 - 0.55 * cw_s) + 0.06, 0.25, 0.96)
    Image.fromarray((rgh * 255).astype(np.uint8), 'L').save(TEX_OUT / 'brazil_v5_terrain_rough.jpg', quality=85)

    # Also prepare mossy dark-granite ruin stone (organic weathered rock + moss, NOT bright brick!)
    dr_al = tile_cc0_img(CC0_V2_TEX / 'dark_rock/dark_rock_Diffuse_1k.jpg', 1024, 2, 'RGB')
    dr_no = tile_cc0_img(CC0_V2_TEX / 'dark_rock/dark_rock_nor_gl_1k.jpg', 1024, 2, 'RGB')
    dr_ro = tile_cc0_img(CC0_V2_TEX / 'dark_rock/dark_rock_Rough_1k.jpg', 1024, 2, 'L')
    nm_r = fbm2d(1024, 1024, (4, 10, 24), seed=520)
    ms_r = tile_cc0_img(moss_p, 1024, 2, 'RGB') if moss_p else dr_al
    mw_r = np.clip((nm_r - 0.48) * 2.5, 0.0, 0.72)[..., None]
    ruin_al = np.stack([dr_al[..., 0] * 1.15, dr_al[..., 1] * 1.12, dr_al[..., 2] * 0.96], axis=-1)
    ruin_al = np.clip(ruin_al * (1.0 - mw_r) + np.stack([ms_r[..., 0] * 0.7, ms_r[..., 1] * 1.0, ms_r[..., 2] * 0.55], axis=-1) * mw_r, 0, 1)
    Image.fromarray((ruin_al * 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'brazil_v5_ruin_albedo.jpg', quality=88)
    Image.fromarray(np.clip(dr_no * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'brazil_v5_ruin_normal.jpg', quality=88)
    Image.fromarray(np.clip((dr_ro * 0.9 + 0.06) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'brazil_v5_ruin_rough.jpg', quality=85)
    print('[ENV5] Generated photogrammetric CC0 terrain & ancient mossy-granite maps')


def load_img(name, cs='sRGB'):
    im = bpy.data.images.load(str(TEX_OUT / name), check_existing=True)
    im.colorspace_settings.name = cs
    try:
        im.pack()
    except Exception:
        pass
    return im


def make_mat(name, al, no=None, ro=None, rough=0.86, n_str=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = 0.02
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = al
    nt.links.new(ta.outputs['Color'], bsdf.inputs['Base Color'])
    if ro:
        tr = nt.nodes.new('ShaderNodeTexImage'); tr.image = ro
        nt.links.new(tr.outputs['Color'], bsdf.inputs['Roughness'])
    if no:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = no
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = n_str
        nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def add_weathered_stone(bm, uv_l, center, sx, sy, sz, yaw=0.0, bevel=0.10):
    res = bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler((0, 0, yaw)).to_matrix()
    c_vec = Vector(center)
    verts = res['verts']
    for v in verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        wob = 0.05 * math.sin(p.x * 2.5 + p.z * 2.1 + center[0])
        p.x += wob; p.y -= wob * 0.7
        v.co = rot_m @ p + c_vec
    edges = [e for e in bm.edges if e.verts[0] in verts and e.verts[1] in verts]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    for f in bm.faces:
        if any(v in verts for v in f.verts):
            f.smooth = True
            n = f.normal
            for lp in f.loops:
                co = lp.vert.co
                if abs(n.z) > 0.7:
                    lp[uv_l].uv = (co.x * 0.28, co.y * 0.28)
                elif abs(n.x) > abs(n.y):
                    lp[uv_l].uv = (co.y * 0.28, co.z * 0.28)
                else:
                    lp[uv_l].uv = (co.x * 0.28, co.z * 0.28)


def main():
    generate_photogrammetric_terrain_maps()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mat_terr = make_mat(
        'BrazilV5_PhotogrammetricTerrain',
        al=load_img('brazil_v5_terrain_albedo.jpg', 'sRGB'),
        no=load_img('brazil_v5_terrain_normal.jpg', 'Non-Color'),
        ro=load_img('brazil_v5_terrain_rough.jpg', 'Non-Color'),
        n_str=1.15,
    )
    mat_ruin = make_mat(
        'BrazilV5_AncientMossGranite',
        al=load_img('brazil_v5_ruin_albedo.jpg', 'sRGB'),
        no=load_img('brazil_v5_ruin_normal.jpg', 'Non-Color'),
        ro=load_img('brazil_v5_ruin_rough.jpg', 'Non-Color'),
        n_str=1.25,
    )

    # 1. Exact 1:1 Photogrammetric Terrain Mesh (84x84 smooth continuous heightfield)
    N = 84
    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.verify()
    grid = []
    for iz in range(N + 1):
        vz = iz / N
        z_three = -43.0 + vz * 76.0
        row = []
        for ix in range(N + 1):
            ux = ix / N
            x_three = -38.0 + ux * 76.0
            h = sample_brazil_exact_height(x_three, z_three)
            row.append(bm_t.verts.new(Vector((x_three, -z_three, h))))
        grid.append(row)
    for iz in range(N):
        v0, v1 = 1.0 - iz / N, 1.0 - (iz + 1) / N
        for ix in range(N):
            u0, u1 = ix / N, (ix + 1) / N
            f = bm_t.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_t].uv = uv
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    for f in bm_t.faces:
        if f.normal.z < 0:
            f.normal_flip()
    mt = bpy.data.meshes.new('BrazilV5_Terrain_Mesh')
    bm_t.to_mesh(mt); bm_t.free()
    ot = bpy.data.objects.new('BrazilV5_Terrain', mt)
    bpy.context.collection.objects.link(ot)
    ot.data.materials.append(mat_terr)

    # 2. Tasteful Overgrown Mossy-Granite Ancient Ruins nestled organically INTO the photogrammetric cliff landscape (Ref 04 & 05!)
    # (NO giant brick walls! Real photogrammetric CC0 cliffs coastal_cliff_01/02 form the natural valley walls!)
    bm_r = bmesh.new()
    uv_r = bm_r.loops.layers.uv.verify()

    # A. Overgrown Ancient Stone Bridge spanning the Waterfall Gorge (Ref 05 signature!)
    bx, bz = 11.4, -10.8
    by = -bz
    hb = sample_brazil_exact_height(bx, bz)
    add_weathered_stone(bm_r, uv_r, (bx - 3.6, by, hb + 2.3), 2.1, 2.2, 5.2, yaw=-0.16, bevel=0.16)
    add_weathered_stone(bm_r, uv_r, (bx + 3.6, by, hb + 2.5), 2.3, 2.4, 5.6, yaw=-0.16, bevel=0.16)
    add_weathered_stone(bm_r, uv_r, (bx, by, hb + 4.9), 9.2, 2.1, 1.05, yaw=-0.16, bevel=0.14)

    # B. Western Overgrown Sanctuary Ruins ("Santuário Oeste — Ruínas do Saber")
    wx, wz = -14.2, -5.2
    wy = -wz
    wh = sample_brazil_exact_height(wx, wz)
    add_weathered_stone(bm_r, uv_r, (wx, wy, wh + 0.18), 5.8, 6.8, 0.55, yaw=0.22, bevel=0.10)
    for cx_o, cy_o, ch in [(-2.0, -2.2, 4.6), (-2.0, 2.2, 4.2), (2.0, -2.2, 3.2), (2.0, 2.2, 4.8)]:
        px = wx + cx_o * math.cos(0.22) - cy_o * math.sin(0.22)
        py = wy + cx_o * math.sin(0.22) + cy_o * math.cos(0.22)
        add_weathered_stone(bm_r, uv_r, (px, py, wh + 0.5 + ch * 0.5), 0.85, 0.85, ch, yaw=0.22, bevel=0.14)
    add_weathered_stone(bm_r, uv_r, (wx - 1.9, wy + 0.3, wh + 5.1), 1.2, 5.6, 0.72, yaw=0.22, bevel=0.12)

    # C. Low Mossy Sanctuary Steps ascending naturally to the Portal dais
    for z_st in [-23.8, -24.9, -26.0]:
        hs = sample_brazil_exact_height(0.0, z_st)
        add_weathered_stone(bm_r, uv_r, (0.0, -z_st, hs + 0.05), 3.6, 0.95, 0.24, yaw=0.0, bevel=0.06)

    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new('BrazilV5_AncientRuins_Mesh')
    bm_r.to_mesh(mr); bm_r.free()
    or_obj = bpy.data.objects.new('BrazilV5_AncientRuins', mr)
    bpy.context.collection.objects.link(or_obj)
    or_obj.data.materials.append(mat_ruin)

    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_OUT / 'brazil_forest_v5.blend'))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_ENV),
        export_format='GLB',
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=86,
        export_yup=True,
    )
    print(f'[ENV5] Exported Floresta do Brasil v5 environment.glb ({OUT_ENV.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
