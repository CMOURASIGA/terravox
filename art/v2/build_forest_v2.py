"""Reconstrucao completa da Floresta do Brasil V2 (OS-TVX-002 - NC-002 / Secao 13).
- Terreno continuo multi-altura sincronizado exatamente com `src/game/worldData.ts` (`sampleTerrainHeight`)
- Texturas PBR CC0 (brown_mud_leaves_01 + aerial_grass_rock + dark_rock + bark_brown_01)
- Leito do riacho, cachoeira nordeste e espelho d'agua da nascente
- Arvores monumentais (Jequitibas com raizes sapopemas e copas frondosas), ruinas megaliticas na zona oeste,
  pedras escalonadas para salto no Mirante das Samambaias, e bromelias rubras
- Horizonte 3D real em camadas (anel de serras/montanhas da Mata Atlantica ao fundo - ZERO parede plana!)

Uso: blender -b -P art/v2/build_forest_v2.py
"""
import bpy
import bmesh
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Euler, noise

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from common_pbr import (
    reset_scene,
    make_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    create_sculpted_rock,
    create_bromeliad_cluster,
    save_and_export,
)

TAU = 2.0 * math.pi


def sample_terrain_height(x, z_three):
    """Formula identica a `sampleTerrainHeight(x, z)` em `src/game/worldData.ts`!
    Nota de eixos: em Three.js Y=up, Z=frente/tras; em Blender Z=up, Y_blender = -Z_three.
    """
    z = z_three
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
    arena_flat = max(0.0, min(1.0, (arena_dist - 7.5) / 5.5))

    portal_dais = 0.65 * math.exp(-(x * x + (z + 28.5) * (z + 28.5)) / 20.0)

    undulation = (0.28 * math.sin(x * 0.14 + z * 0.09) + 0.22 * math.cos(z * 0.16 - x * 0.08)) * arena_flat
    rim_radial = max(0.0, math.hypot(x * 0.92, (z + 4.0) * 0.72) - 22.0)
    valley_walls = min(8.5, rim_radial * rim_radial * 0.048)

    return (spring_basin + stream_bed + mirante_plateau + ruins_terrace + undulation) * (0.2 + 0.8 * arena_flat) + portal_dais + valley_walls


def to_blender(x, z_three, y_offset=0.0):
    """Converte coordenada Three.js (x, z) para Blender (x, y=-z, z=height)."""
    return Vector((x, -z_three, sample_terrain_height(x, z_three) + y_offset))


def build_terrain_mesh(mat_ground, mat_trail):
    """Cria malha continua do terreno (74m x 74m) com separacao natural de material solo/trilha."""
    nx, nz = 92, 92
    x_min, x_max = -36.0, 36.0
    z_min, z_max = -42.0, 30.0  # Three.js Z

    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    grid = []
    for j in range(nz):
        tz = j / (nz - 1)
        z_t = z_min + (z_max - z_min) * tz
        row = []
        for i in range(nx):
            tx = i / (nx - 1)
            x = x_min + (x_max - x_min) * tx
            h = sample_terrain_height(x, z_t)
            # Blender Y = -z_three, Blender Z = height
            row.append(bm.verts.new((x, -z_t, h)))
        grid.append(row)

    bm.verts.ensure_lookup_table()
    for j in range(nz - 1):
        for i in range(nx - 1):
            v00 = grid[j][i]
            v10 = grid[j][i + 1]
            v11 = grid[j + 1][i + 1]
            v01 = grid[j + 1][i]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            # Determine if quad lies on central footpath or Guardian arena
            cx = (v00.co.x + v11.co.x) * 0.5
            cz_three = -(v00.co.y + v11.co.y) * 0.5
            trail_x = 1.6 * math.sin(cz_three * 0.18)
            on_trail = (-12.0 < cz_three < 18.0 and abs(cx - trail_x) < 2.35) or (math.hypot(cx, cz_three + 16.5) < 8.8)
            f.material_index = 1 if on_trail else 0
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_l].uv = (co.x * 0.16, co.y * 0.16)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Floresta_Terreno')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Floresta_Terreno', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_ground)
    obj.data.materials.append(mat_trail)
    return obj


def build_distant_mountains_3d(mat_mountain, mat_canopy_far):
    """Cria cadeias de montanhas e morros 3D reais ao redor do vale (sem parede plana!)."""
    # Inner mountain ridge ring (r=42..68m) + outer tall Serra do Mar peaks (r=68..105m)
    for ring_idx, (r_in, r_out, base_h, peak_h, segs, mat) in enumerate([
        (36.0, 62.0, 2.5, 16.5, 56, mat_canopy_far),
        (58.0, 108.0, 6.0, 34.0, 64, mat_mountain),
    ]):
        bm = bmesh.new()
        uv_l = bm.loops.layers.uv.verify()
        rings = []
        for s_r in range(5):
            tr = s_r / 4.0
            rad = r_in + (r_out - r_in) * tr
            row = []
            for i in range(segs):
                a = TAU * i / segs
                x = rad * math.cos(a)
                y = rad * math.sin(a) + 6.0  # centered roughly around arena/forest
                ridge = math.sin(tr * math.pi)
                n1 = noise.noise(Vector((x * 0.032 + ring_idx * 4.1, y * 0.032, ring_idx * 2.0)))
                n2 = noise.noise(Vector((x * 0.075, y * 0.075, 1.5))) * 0.45
                z = base_h + ridge * (peak_h * (0.65 + 0.55 * (n1 + n2)))
                if s_r == 0:
                    z = 1.2
                row.append(bm.verts.new((x, y, z)))
            rings.append(row)
        for s_r in range(4):
            for i in range(segs):
                ni = (i + 1) % segs
                f = bm.faces.new((rings[s_r][i], rings[s_r][ni], rings[s_r + 1][ni], rings[s_r + 1][i]))
                f.smooth = True
                for loop in f.loops:
                    loop[uv_l].uv = (loop.vert.co.x * 0.05, loop.vert.co.z * 0.05)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(f'Serra_MataAtlantica_{ring_idx}')
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f'Serra_MataAtlantica_{ring_idx}', mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)


def build_monumental_jequitiba(name, loc_bl, height, seed, mat_bark, mat_canopy, mat_flower=None):
    """Cria um Jequitiba/Ipe organico com raizes sapopemas, galhos sinuosos e copa em camadas."""
    rng = random.Random(seed)
    x0, y0, z0 = loc_bl
    bend_x = rng.uniform(-1.1, 1.1)
    bend_y = rng.uniform(-1.1, 1.1)
    r_base = height * 0.058

    trunk_pts = [
        (x0, y0, z0 - 0.5),
        (x0 + bend_x * 0.15, y0 + bend_y * 0.15, z0 + height * 0.25),
        (x0 + bend_x * 0.55, y0 + bend_y * 0.45, z0 + height * 0.58),
        (x0 + bend_x, y0 + bend_y, z0 + height * 0.88),
    ]
    tr = create_organic_tube_mesh(
        f'{name}_Trunk', trunk_pts, [r_base * 1.65, r_base, r_base * 0.72, r_base * 0.36],
        segments=10, noise_amp=0.045, noise_freq=2.6, seed=seed, twist=0.8
    )
    tr.data.materials.append(mat_bark)

    # Buttress roots (sapopemas) gripping terrain
    for k in range(4):
        ang = k * TAU / 4.0 + rng.uniform(-0.35, 0.35)
        dx, dy = math.cos(ang), math.sin(ang)
        r_pts = [
            (x0 + dx * 0.2, y0 + dy * 0.2, z0 + 1.8),
            (x0 + dx * 1.1, y0 + dy * 1.1, z0 + 0.55),
            (x0 + dx * 2.1, y0 + dy * 2.1, z0 - 0.35),
        ]
        rt = create_organic_tube_mesh(f'{name}_Sapopema_{k}', r_pts, [r_base * 0.52, r_base * 0.42, 0.10], segments=7, noise_amp=0.02, noise_freq=4.0)
        rt.data.materials.append(mat_bark)

    # Spreading boughs + sculpted layered foliage clusters
    top = Vector(trunk_pts[-1])
    for k in range(5):
        ang = k * TAU / 5.0 + rng.uniform(-0.25, 0.25)
        span = rng.uniform(2.8, 4.4)
        tip = Vector((top.x + span * math.cos(ang), top.y + span * math.sin(ang), top.z + rng.uniform(0.6, 2.2)))
        bough = create_organic_tube_mesh(
            f'{name}_Branch_{k}',
            [Vector(trunk_pts[2]), (Vector(trunk_pts[2]) + tip) * 0.5 + Vector((0, 0, 0.5)), tip],
            [r_base * 0.46, r_base * 0.28, 0.08],
            segments=7,
            noise_amp=0.02,
            noise_freq=3.5,
        )
        bough.data.materials.append(mat_bark)

        cl = create_sculpted_rock(
            f'{name}_Canopy_{k}',
            radius=(rng.uniform(2.1, 3.0), rng.uniform(1.9, 2.8), rng.uniform(1.1, 1.6)),
            subdivisions=2,
            noise_amp=0.28,
            noise_freq=1.5,
            seed=seed * 7 + k,
            flatten_bottom=False,
        )
        cl.location = tip
        cl.data.materials.append(mat_flower if (mat_flower and k % 2 == 0) else mat_canopy)


def build_ruins_west(mat_stone, mat_moss, mat_bark, mat_leaf, mat_brom):
    """Constroi as Ruinas do Saber na zona oeste (x ~ -13.5, z_three ~ -5.0)."""
    # Broken weathered archway + stepped ruin wall + mossy floor slabs
    arch_center = (-13.5, -5.0)
    for side in (-1, 1):
        p = create_sculpted_rock(f'Ruin_Pillar_{side}', radius=(0.55, 0.55, 1.85 if side == -1 else 1.35), subdivisions=3, noise_amp=0.20, seed=51 + side)
        p.location = to_blender(arch_center[0] + side * 1.9, arch_center[1] - 1.4, 1.2 if side == -1 else 0.9)
        p.data.materials.append(mat_stone)

    lintel = create_sculpted_rock('Ruin_BrokenLintel', radius=(1.65, 0.52, 0.36), subdivisions=2, noise_amp=0.18, seed=55, flatten_bottom=False)
    lintel.location = to_blender(arch_center[0] - 0.65, arch_center[1] - 1.4, 2.85)
    lintel.rotation_euler = Euler((0.05, -0.18, 0.1))
    lintel.data.materials.append(mat_moss)

    # Flagstones scattered naturally on terrace
    for idx, (ox, oz) in enumerate([(-12.2, -3.8), (-14.2, -5.2), (-12.8, -7.2), (-14.8, -7.5)]):
        slab = create_sculpted_rock(f'Ruin_Slab_{idx}', radius=(1.35, 1.15, 0.16), subdivisions=2, noise_amp=0.10, seed=60 + idx)
        slab.location = to_blender(ox, oz, -0.02)
        slab.data.materials.append(mat_stone)

    create_bromeliad_cluster('Ruin_Brom_1', to_blender(-15.2, -6.3, 1.4), scale=1.15, mat_leaf=mat_leaf, mat_flower=mat_brom, seed=71)


def build_forest():
    reset_scene()

    mat_ground = make_pbr_material('Forest_Ground_PBR', tex_id='aerial_grass_rock', base_hex='#4D6B43', tint_strength=0.35, roughness=0.90, normal_strength=0.95, uv_scale=(1.0, 1.0))
    mat_trail = make_pbr_material('Forest_Trail_PBR', tex_id='brown_mud_leaves_01', base_hex='#8A6F50', tint_strength=0.28, roughness=0.88, normal_strength=0.95, uv_scale=(1.0, 1.0))
    mat_bark = make_pbr_material('Forest_Bark_PBR', tex_id='bark_brown_01', base_hex='#614937', tint_strength=0.35, roughness=0.88, normal_strength=0.95, uv_scale=(2.0, 4.0))
    mat_canopy = make_pbr_material('Forest_Canopy_PBR', tex_id='aerial_grass_rock', base_hex='#2F613B', tint_strength=0.55, roughness=0.78, normal_strength=0.6, uv_scale=(1.2, 1.2))
    mat_jacaranda_bloom = make_pbr_material('Forest_Jacaranda_PBR', base_hex='#8D5EB5', roughness=0.72)
    mat_stone = make_pbr_material('Forest_Stone_PBR', tex_id='dark_rock', base_hex='#5D6B62', tint_strength=0.30, roughness=0.82, normal_strength=0.95)
    mat_moss = make_pbr_material('Forest_MossRock_PBR', tex_id='aerial_grass_rock', base_hex='#4B7045', tint_strength=0.38, roughness=0.86, normal_strength=0.9)
    mat_mountain = make_pbr_material('Forest_Mountain_PBR', tex_id='dark_rock', base_hex='#345448', tint_strength=0.65, roughness=0.92, normal_strength=0.5)
    mat_canopy_far = make_pbr_material('Forest_FarCanopy_PBR', base_hex='#284E3C', roughness=0.90)
    mat_leaf = make_pbr_material('Forest_BromLeaf_PBR', base_hex='#2D6A3E', roughness=0.58, double_sided=True)
    mat_brom = make_pbr_material('Forest_BromRed_PBR', base_hex='#CE4538', roughness=0.48, double_sided=True)

    # 1. Continuous multi-elevation terrain
    build_terrain_mesh(mat_ground, mat_trail)

    # 2. True 3D distant Atlantic mountain ridges (zero flat backdrop!)
    build_distant_mountains_3d(mat_mountain, mat_canopy_far)

    # 3. Monumental Jequitiba & Flowering Jacaranda Trees matching STATIC_OBSTACLES in worldData.ts!
    tree_specs = [
        (-6.8, 13.8, 11.5, False),
        (6.4, 13.2, 12.2, False),
        (-8.5, 7.4, 10.8, True),   # Bosque dos Jacarandas
        (-14.5, 9.2, 11.6, True),
        (-6.4, 1.2, 10.5, False),
        (5.6, -1.4, 10.2, False),
        (16.5, 8.5, 12.5, False),
        (18.8, -1.2, 13.0, False),
        (-18.5, -1.5, 12.0, True),
        (-17.5, -11.5, 13.5, False),
        (16.2, -12.5, 13.2, False),
        (-12.8, -18.8, 14.0, False),
        (12.8, -18.5, 13.8, False),
        (-9.5, -25.8, 13.0, True),
        (9.8, -25.6, 13.2, False),
        # Outer rim framing trees for lush depth
        (-22.0, 14.0, 14.0, False),
        (21.0, 14.5, 13.5, False),
        (-24.0, -7.0, 14.5, True),
        (24.0, -7.5, 14.5, False),
        (-20.0, -24.0, 15.0, False),
        (20.0, -24.5, 15.0, False),
        (-5.5, -34.5, 15.5, True),
        (6.2, -34.0, 15.0, False),
    ]
    for idx, (tx, tz, h, is_jac) in enumerate(tree_specs):
        build_monumental_jequitiba(
            f'Tree_{idx}',
            to_blender(tx, tz, 0.0),
            h,
            seed=200 + idx * 13,
            mat_bark=mat_bark,
            mat_canopy=mat_canopy,
            mat_flower=mat_jacaranda_bloom if is_jac else None,
        )

    # 4. Composition Boulders matching STATIC_OBSTACLES + stepping stones up to Mirante das Samambaias
    rock_specs = [
        (-4.6, 5.2, (1.15, 0.95, 0.78)),
        (4.8, 9.0, (1.05, 0.92, 0.72)),
        (14.2, 2.2, (1.35, 1.10, 0.95)),
        (-9.2, -11.8, (1.28, 1.05, 0.88)),
        (9.6, -9.8, (1.25, 1.05, 0.92)),
        # Waterfall cliff head northeast of stream
        (13.8, -10.8, (2.8, 2.2, 3.6)),
        (9.2, -11.4, (2.2, 1.8, 2.8)),
        # Jumpable stepping rocks up to Mirante plateau
        (11.4, -2.6, (0.85, 0.75, 0.45)),
        (12.8, -3.9, (0.90, 0.80, 0.55)),
    ]
    for idx, (rx, rz, rad) in enumerate(rock_specs):
        rk = create_sculpted_rock(f'Forest_Boulder_{idx}', radius=rad, subdivisions=3, noise_amp=0.22, seed=400 + idx)
        rk.location = to_blender(rx, rz, rad[2] * 0.35)
        rk.data.materials.append(mat_moss if idx % 2 == 0 else mat_stone)
        if idx < 6:
            create_bromeliad_cluster(f'Forest_RockBrom_{idx}', to_blender(rx, rz, rad[2] * 0.88), scale=1.05, mat_leaf=mat_leaf, mat_flower=mat_brom, seed=idx + 30)

    # 5. West Ruins of Knowledge
    build_ruins_west(mat_stone, mat_moss, mat_bark, mat_leaf, mat_brom)

    # 6. Fallen mossy log in Bosque dos Jacarandas (organic environmental storytelling)
    log_pts = [to_blender(-8.8, 4.2, 0.25), to_blender(-10.8, 4.9, 0.28), to_blender(-13.2, 5.2, 0.22)]
    log = create_organic_tube_mesh('Forest_FallenLog', log_pts, [0.42, 0.36, 0.26], segments=10, noise_amp=0.03, noise_freq=4.0)
    log.data.materials.append(mat_bark)

    save_and_export('environment', save_blend=True, export_animations=False)
    print('[FOREST V2] Environment exported cleanly.')


if __name__ == '__main__':
    build_forest()
