"""7 Kits Arquitetonicos e Naturais 3D PBR para os 40 Territorios (OS-TVX-003).
Alinhados diretamente as referencias visuais anexadas (Refs 06-10) e unificados
em 1 objeto multi-material por kit (apenas 3-6 draw calls por territorio!).

Saidas em public/assets/v3/biomes/:
- mexico_pyramid.glb     (Ref 06: Piramide escalonada mesoamericana + portal solar + relevos turquesa)
- egypt_temple.glb       (Ref 07: Templo hipostilo de colunas papiriformes + esfinge monumental + obeliscos)
- japan_pagoda.glb       (Ref 08: Pagode 3 andares carmim/dourado + Torii + lanternas + bordos momiji)
- ocean_ruins.glb        (Ref 09: Arcos de ruinas submersas musgosas + corais-prato coloridos + aguas-vivas)
- lunar_outpost.glb      (Ref 10: Modulos espaciais com farois ambar + antenas + rochedos lunares)
- classical_monument.glb (Colunata classica, arcos monumentais e cupula adaptavel para Europa/Asia/Templo Final)
- alpine_peak.glb        (Picos escarpados, monolitos cristalinos/basalticos e plataforma de observacao)

Uso: blender -b -P art/v3/build_biome_kits_v3.py
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector, Euler

sys.path.insert(0, str(Path.cwd() / 'art' / 'v3'))
from common_v3 import (
    OUT_V3_ROOT,
    reset_scene_v3,
    make_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    create_sculpted_rock,
    join_meshes,
    export_v3,
)

TAU = 2.0 * math.pi


def make_box(name, size_xyz, loc, mat, rot=(0, 0, 0), uv_scale=0.5):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size_xyz[0]
        v.co.y *= size_xyz[1]
        v.co.z *= size_xyz[2]
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    apply_box_uv(obj, uv_scale)
    return obj


def make_cyl(name, rad_b, rad_t, height, segs, loc, mat, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=rad_b, radius2=rad_t, depth=height)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    apply_box_uv(obj, 0.4)
    return obj


def make_arch(name, center, span, height, thickness, mat, segs=14):
    pts = []
    # Left pillar + semicircular arch + right pillar
    pts.append((center[0] - span * 0.5, center[1], center[2]))
    pts.append((center[0] - span * 0.5, center[1], center[2] + height * 0.55))
    for i in range(segs + 1):
        a = math.pi * (1.0 - i / float(segs))
        x = center[0] + math.cos(a) * (span * 0.5)
        z = center[2] + height * 0.55 + math.sin(a) * (span * 0.5)
        pts.append((x, center[1], z))
    pts.append((center[0] + span * 0.5, center[1], center[2] + height * 0.55))
    pts.append((center[0] + span * 0.5, center[1], center[2]))
    obj = create_organic_tube_mesh(name, pts, [thickness] * len(pts), segments=10, noise_amp=0.05, noise_freq=2.5)
    obj.data.materials.append(mat)
    return obj


def build_mexico_pyramid():
    """Ref 06: Piramides escalonadas mesoamericanas em pedra terracota/areia com relevos turquesa."""
    reset_scene_v3()
    mat_stone = make_pbr_material('Mex_Stone_PBR', tex_id='dark_rock', base_hex='#B9956A', tint_strength=0.65, roughness=0.80, normal_strength=0.85, uv_scale=(2.0, 2.0))
    mat_terra = make_pbr_material('Mex_Terracotta_PBR', tex_id='dark_rock', base_hex='#C86B43', tint_strength=0.72, roughness=0.74, normal_strength=0.75, uv_scale=(2.0, 2.0))
    mat_turq = make_pbr_material('Mex_Turquoise_PBR', base_hex='#2AD8C4', roughness=0.28, emission_hex='#14B8A6', emission_strength=0.85)
    mat_moss = make_pbr_material('Mex_Moss_PBR', tex_id='aerial_grass_rock', base_hex='#4D7C3E', tint_strength=0.5, roughness=0.86)

    objs = []
    # Main stepped temple backdrop behind portal (z = -32 -> Blender y = +32; note glTF -Z = Blender +Y)
    for tier in range(5):
        w = 18.0 - tier * 2.8
        d = 12.0 - tier * 1.8
        h = 2.1
        z = tier * h + h * 0.5
        objs.append(make_box(f'Mex_Tier_{tier}', (w, d, h), (0, 34.0, z), mat_stone if tier % 2 == 0 else mat_terra))
        # Turquoise geometric relief band
        objs.append(make_box(f'Mex_Trim_{tier}', (w + 0.25, 0.35, 0.32), (0, 34.0 - d * 0.5, z + 0.55), mat_turq))

    # Central stepped grand staircase
    for st in range(10):
        objs.append(make_box(f'Mex_Stair_{st}', (4.6, 1.2, 0.9), (0, 27.5 + st * 0.55, 0.45 + st * 0.95), mat_stone))
    # Top sanctuary temple chamber
    objs.append(make_box('Mex_Sanctum', (6.4, 5.2, 3.6), (0, 34.0, 12.2), mat_terra))
    objs.append(make_box('Mex_SanctumRoof', (7.4, 6.0, 0.8), (0, 34.0, 14.3), mat_turq))

    # Flanking stepped ruin towers on left/right cliffs (framing the valley!)
    for side in (-1, 1):
        for t in range(3):
            objs.append(make_box(f'Mex_SideTower_{side}_{t}', (6.2 - t * 1.3, 6.2 - t * 1.3, 2.2), (side * 16.5, 10.0 - t * 0.2, 1.1 + t * 2.2), mat_stone))
        objs.append(make_box(f'Mex_SideCap_{side}', (3.2, 3.2, 0.6), (side * 16.5, 10.0, 7.6), mat_terra))
        # Carved monolith stelae flanking entrance avenue
        objs.append(make_box(f'Mex_Stele_{side}', (1.3, 1.1, 4.4), (side * 7.8, -9.5, 2.2), mat_stone))
        objs.append(make_box(f'Mex_SteleGem_{side}', (0.7, 1.2, 0.7), (side * 7.8, -9.5, 3.4), mat_turq))
        # Mossy rocks at base
        rk = create_sculpted_rock(f'Mex_Rock_{side}', (2.4, 2.0, 1.3), subdivisions=2, noise_amp=0.2, seed=side * 4.0)
        rk.location = Vector((side * 12.0, 2.0, 0.5))
        rk.data.materials.append(mat_moss)
        objs.append(rk)

    join_meshes(objs, 'Mexico_Pyramid_Kit')
    export_v3('biome_mexico_pyramid', [OUT_V3_ROOT / 'biomes' / 'mexico_pyramid.glb'], save_blend=False, export_animations=False)


def build_egypt_temple():
    """Ref 07: Templo hipostilo egipcio, colunas papiriformes gigantes, esfinge monumental e obeliscos."""
    reset_scene_v3()
    mat_sand = make_pbr_material('Eg_Sandstone_PBR', tex_id='dark_rock', base_hex='#D8A05E', tint_strength=0.72, roughness=0.76, normal_strength=0.82, uv_scale=(2.0, 2.0))
    mat_gold = make_pbr_material('Eg_Gold_PBR', base_hex='#F0BE48', roughness=0.28, metallic=0.78)
    mat_lapis = make_pbr_material('Eg_Lapis_PBR', base_hex='#1E4B8A', roughness=0.38, metallic=0.15, emission_hex='#2563EB', emission_strength=0.25)

    objs = []
    # Grand Avenue of Papyriform Columns flanking the trail (Ref 07!)
    for side in (-1, 1):
        for idx, y in enumerate([-12.0, -4.0, 4.0, 12.0, 20.0]):
            x = side * (9.5 if idx < 3 else 11.2)
            objs.append(make_cyl(f'Eg_ColBase_{side}_{idx}', 1.35, 1.25, 0.8, 12, (x, y, 0.4), mat_sand))
            objs.append(make_cyl(f'Eg_ColShaft_{side}_{idx}', 0.92, 0.78, 7.6, 14, (x, y, 4.6), mat_sand))
            # Flared lotus/papyrus capital
            objs.append(make_cyl(f'Eg_ColCap_{side}_{idx}', 0.80, 1.55, 1.4, 14, (x, y, 8.9), mat_gold if idx % 2 == 0 else mat_sand))
        # Architrave stone beam connecting outer columns
        objs.append(make_box(f'Eg_Beam_{side}', (1.6, 26.0, 1.2), (side * 9.5, -4.0, 10.1), mat_sand))

    # Monumental Temple Pylon & Seated Great Sphinx Monument at Horizon (y = +36 -> Three.js z = -36!)
    objs.append(make_box('Eg_PylonL', (9.5, 4.2, 11.5), (-7.2, 35.0, 5.75), mat_sand))
    objs.append(make_box('Eg_PylonR', (9.5, 4.2, 11.5), (7.2, 35.0, 5.75), mat_sand))
    objs.append(make_box('Eg_Lintel', (8.0, 3.8, 2.6), (0, 35.0, 9.6), mat_gold))
    # Great Carved Pharaoh Head / Nemes rising majestically behind the temple (Ref 07!)
    head = create_sculpted_rock('Eg_ColossusHead', (3.6, 3.2, 4.6), subdivisions=2, noise_amp=0.06, flatten_bottom=False)
    head.location = Vector((0, 42.0, 15.2))
    head.data.materials.append(mat_sand)
    objs.append(head)
    for side in (-1, 1):
        nemes = make_box(f'Eg_Nemes_{side}', (2.6, 2.4, 6.2), (side * 4.4, 42.2, 14.5), mat_lapis if side < 0 else mat_gold, rot=(0, side * 0.25, 0))
        objs.append(nemes)

    # Twin Obelisks with golden pyramidions
    for side in (-1, 1):
        objs.append(make_cyl(f'Eg_Obelisk_{side}', 1.15, 0.65, 12.0, 4, (side * 15.0, 26.0, 6.0), mat_sand, rot=(0, 0, math.pi / 4)))
        objs.append(make_cyl(f'Eg_ObTip_{side}', 0.65, 0.02, 1.8, 4, (side * 15.0, 26.0, 12.9), mat_gold, rot=(0, 0, math.pi / 4)))

    # Distant Great Pyramids silhouette on horizon
    objs.append(make_cyl('Eg_Pyramid1', 22.0, 0.2, 19.0, 4, (-32.0, 54.0, 9.5), mat_sand, rot=(0, 0, math.pi / 4)))
    objs.append(make_cyl('Eg_Pyramid2', 16.0, 0.2, 14.0, 4, (30.0, 52.0, 7.0), mat_sand, rot=(0, 0, math.pi / 4)))

    join_meshes(objs, 'Egypt_Temple_Kit')
    export_v3('biome_egypt_temple', [OUT_V3_ROOT / 'biomes' / 'egypt_temple.glb'], save_blend=False, export_animations=False)


def build_japan_pagoda():
    """Ref 08: Pagode 3 andares vermelho-carmim, portal Torii, lanternas e bordos momiji rubros."""
    reset_scene_v3()
    mat_crimson = make_pbr_material('Jp_Crimson_PBR', base_hex='#B92020', roughness=0.42, metallic=0.10)
    mat_wood = make_pbr_material('Jp_Cedar_PBR', tex_id='bark_brown_01', base_hex='#5D3B24', tint_strength=0.45, roughness=0.76)
    mat_gold = make_pbr_material('Jp_Gold_PBR', base_hex='#EAB844', roughness=0.26, metallic=0.78)
    mat_stone = make_pbr_material('Jp_Stone_PBR', tex_id='dark_rock', base_hex='#6C7278', tint_strength=0.35, roughness=0.82)
    mat_momiji = make_pbr_material('Jp_MomijiRed_PBR', base_hex='#C82218', roughness=0.66)
    mat_autumn = make_pbr_material('Jp_AutumnGold_PBR', base_hex='#E07A1C', roughness=0.68)

    objs = []
    # Grand Vermilion Torii Gate welcoming the player at z=+10 (Blender y=-10)
    for side in (-1, 1):
        objs.append(make_cyl(f'Jp_ToriiPost_{side}', 0.48, 0.42, 7.4, 12, (side * 4.4, -10.0, 3.7), mat_crimson))
        objs.append(make_cyl(f'Jp_ToriiBase_{side}', 0.65, 0.58, 1.0, 12, (side * 4.4, -10.0, 0.5), mat_stone))
    objs.append(make_box('Jp_ToriiKasagi', (11.8, 0.85, 0.65), (0, -10.0, 7.4), mat_crimson))
    objs.append(make_box('Jp_ToriiTop', (12.6, 1.05, 0.35), (0, -10.0, 7.85), mat_stone))
    objs.append(make_box('Jp_ToriiNuki', (10.2, 0.45, 0.45), (0, -10.0, 6.0), mat_crimson))

    # Multi-tiered Crimson Pagodas perched on misty hills (Ref 08!)
    for px, py, pz, scale in [(-14.5, 22.0, 1.0, 1.0), (15.5, 28.0, 2.2, 1.15)]:
        for lv in range(3):
            bw = (5.4 - lv * 1.1) * scale
            bh = 2.6 * scale
            cz = pz + lv * (bh + 0.5 * scale) + bh * 0.5
            objs.append(make_box(f'Jp_PagBody_{px}_{lv}', (bw, bw, bh), (px, py, cz), mat_wood))
            # Sweeping crimson pagoda roof
            objs.append(make_cyl(f'Jp_PagRoof_{px}_{lv}', (bw * 1.05), (bw * 0.45), 1.3 * scale, 4, (px, py, cz + bh * 0.62), mat_crimson, rot=(0, 0, math.pi / 4)))
        # Golden spire finial
        objs.append(make_cyl(f'Jp_Spire_{px}', 0.25 * scale, 0.04, 3.6 * scale, 8, (px, py, pz + 10.6 * scale), mat_gold))

    # Stone Lanterns (Toro) lining path + Sculpted Crimson/Gold Momiji Maple Trees!
    for side in (-1, 1):
        for ly in [-4.0, 6.0, 16.0]:
            lx = side * 6.8
            objs.append(make_cyl(f'Jp_LanternP_{side}_{ly}', 0.28, 0.22, 1.6, 8, (lx, ly, 0.8), mat_stone))
            objs.append(make_box(f'Jp_LanternBox_{side}_{ly}', (0.65, 0.65, 0.65), (lx, ly, 1.9), mat_gold))
            objs.append(make_cyl(f'Jp_LanternCap_{side}_{ly}', 0.85, 0.12, 0.55, 4, (lx, ly, 2.48), mat_stone, rot=(0, 0, math.pi / 4)))

    # 12 Dramatic Red & Gold Autumn Maple Trees (Ref 08!)
    maple_spots = [
        (-11.0, -4.0, 1.1), (11.5, -2.0, 1.2), (-14.0, 8.0, 1.3), (13.8, 10.0, 1.15),
        (-10.5, 16.0, 1.25), (10.8, 18.0, 1.2), (-19.0, 20.0, 1.4), (19.5, 22.0, 1.35),
        (-8.5, 31.0, 1.2), (8.5, 31.0, 1.2), (-18.0, -8.0, 1.15), (18.0, -6.0, 1.15),
    ]
    for idx, (mx, my, ms) in enumerate(maple_spots):
        tr = create_organic_tube_mesh(f'Jp_Trunk_{idx}', [(mx, my, 0), (mx + 0.3, my, 2.2 * ms), (mx - 0.2, my + 0.2, 4.4 * ms)], [0.42 * ms, 0.28 * ms, 0.16 * ms], segments=8)
        tr.data.materials.append(mat_wood)
        objs.append(tr)
        for ci, (ox, oy, oz, rad) in enumerate([(0, 0, 4.8, 2.4), (1.3, 0.6, 4.1, 1.7), (-1.2, -0.5, 4.2, 1.6)]):
            cn = create_sculpted_rock(f'Jp_Canopy_{idx}_{ci}', (rad * ms, rad * ms * 0.9, rad * ms * 0.58), subdivisions=2, noise_amp=0.22, seed=idx * 2.1 + ci, flatten_bottom=False)
            cn.location = Vector((mx + ox * ms, my + oy * ms, oz * ms))
            cn.data.materials.append(mat_momiji if (idx + ci) % 3 != 0 else mat_autumn)
            objs.append(cn)

    join_meshes(objs, 'Japan_Pagoda_Kit')
    export_v3('biome_japan_pagoda', [OUT_V3_ROOT / 'biomes' / 'japan_pagoda.glb'], save_blend=False, export_animations=False)


def build_ocean_ruins():
    """Ref 09: Arcos de ruinas submersas musgosas, recifes de corais-prato vibrantes e aguas-vivas."""
    reset_scene_v3()
    mat_stone = make_pbr_material('Oc_Ruins_PBR', tex_id='dark_rock', base_hex='#4D7B7E', tint_strength=0.55, roughness=0.78, normal_strength=0.88)
    mat_yellow = make_pbr_material('Oc_CoralGold_PBR', base_hex='#F2C12E', roughness=0.45, emission_hex='#D99B16', emission_strength=0.28)
    mat_blue = make_pbr_material('Oc_CoralBlue_PBR', base_hex='#1898D8', roughness=0.42, emission_hex='#0EA5E9', emission_strength=0.35)
    mat_magenta = make_pbr_material('Oc_CoralPink_PBR', base_hex='#E0347E', roughness=0.44, emission_hex='#EC4899', emission_strength=0.35)
    mat_jelly = make_pbr_material('Oc_Jelly_PBR', base_hex='#B8F6FF', roughness=0.14, emission_hex='#67E8F9', emission_strength=1.45, alpha=0.78)

    objs = []
    # Triple Sunken Stone Arches (signature silhouette of Ref 09!)
    objs.append(make_arch('Oc_ArchL', (-8.5, 22.0, 0.0), 5.2, 8.2, 0.85, mat_stone))
    objs.append(make_arch('Oc_ArchMid', (0.0, 26.0, 0.0), 6.8, 10.4, 0.95, mat_stone))
    objs.append(make_arch('Oc_ArchR', (8.5, 22.0, 0.0), 5.2, 8.2, 0.85, mat_stone))
    objs.append(make_arch('Oc_ArchSideL', (-13.5, 4.0, 0.0), 4.8, 7.0, 0.72, mat_stone))
    objs.append(make_arch('Oc_ArchSideR', (13.5, 4.0, 0.0), 4.8, 7.0, 0.72, mat_stone))

    # Vibrant Layered Plate-Coral Reefs lining the sea floor (Ref 09!)
    coral_spots = [
        (-7.5, -8.0), (7.8, -7.5), (-9.8, 0.5), (10.2, 1.5), (-8.4, 11.0), (8.8, 12.0),
        (-13.5, -4.0), (14.0, -3.5), (-12.0, 16.0), (12.5, 16.5), (-5.5, 19.0), (5.5, 19.0),
    ]
    mats = [mat_yellow, mat_blue, mat_magenta]
    for idx, (cx, cy) in enumerate(coral_spots):
        for lv in range(3):
            plate = create_sculpted_rock(f'Oc_Plate_{idx}_{lv}', (1.8 - lv * 0.35, 1.6 - lv * 0.3, 0.16), subdivisions=2, noise_amp=0.14, seed=idx * 3.1 + lv, flatten_bottom=False)
            plate.location = Vector((cx + (lv - 1) * 0.55, cy + (lv % 2) * 0.4, 0.35 + lv * 0.42))
            plate.data.materials.append(mats[(idx + lv) % 3])
            objs.append(plate)

    # Bioluminescent Jellyfish hovering in mid-water (Ref 09!)
    for idx, (jx, jy, jz) in enumerate([(-8.0, -2.0, 4.6), (8.5, 2.0, 5.2), (-10.5, 14.0, 6.0), (10.0, 15.0, 5.6), (0.0, 12.0, 7.2)]):
        bell = create_sculpted_rock(f'Oc_JellyBell_{idx}', (0.72, 0.72, 0.48), subdivisions=2, noise_amp=0.05, flatten_bottom=True)
        bell.location = Vector((jx, jy, jz))
        bell.data.materials.append(mat_jelly)
        objs.append(bell)
        for ti in range(4):
            a = TAU * ti / 4.0
            tx, ty = jx + math.cos(a) * 0.28, jy + math.sin(a) * 0.28
            tent = create_organic_tube_mesh(f'Oc_JellyTent_{idx}_{ti}', [(tx, ty, jz - 0.1), (tx + 0.12, ty, jz - 1.2), (tx - 0.1, ty, jz - 2.4)], [0.05, 0.03, 0.01], segments=6)
            tent.data.materials.append(mat_jelly)
            objs.append(tent)

    join_meshes(objs, 'Ocean_Ruins_Kit')
    export_v3('biome_ocean_ruins', [OUT_V3_ROOT / 'biomes' / 'ocean_ruins.glb'], save_blend=False, export_animations=False)


def build_lunar_outpost():
    """Ref 10: Modulos espaciais com farois ambar quentes, antenas, paineis solares e rochedos lunares."""
    reset_scene_v3()
    mat_hull = make_pbr_material('Lun_Hull_PBR', base_hex='#43556E', roughness=0.38, metallic=0.72)
    mat_dark = make_pbr_material('Lun_Rock_PBR', tex_id='dark_rock', base_hex='#2C3A4E', tint_strength=0.45, roughness=0.86, normal_strength=0.9)
    mat_amber = make_pbr_material('Lun_AmberBeacon_PBR', base_hex='#FFAE24', roughness=0.14, emission_hex='#FF9214', emission_strength=3.2)
    mat_cyan = make_pbr_material('Lun_Solar_PBR', base_hex='#1E5B88', roughness=0.20, metallic=0.65, emission_hex='#38BDF8', emission_strength=0.6)

    objs = []
    # Iconic Space Lander Modules with Warm Amber Headlights (Ref 10!)
    for idx, (lx, ly, sc) in enumerate([(-11.5, 16.0, 1.05), (12.5, 22.0, 1.25), (0.0, 34.0, 1.45)]):
        # Saucer base + boxy command turret + dual glowing amber beacons
        objs.append(make_cyl(f'Lun_Base_{idx}', 4.2 * sc, 2.4 * sc, 1.5 * sc, 16, (lx, ly, 2.2 * sc), mat_hull))
        objs.append(make_box(f'Lun_Turret_{idx}', (3.0 * sc, 2.8 * sc, 2.4 * sc), (lx, ly, 4.0 * sc), mat_hull))
        objs.append(make_cyl(f'Lun_BeaconL_{idx}', 0.42 * sc, 0.42 * sc, 0.3 * sc, 12, (lx - 0.65 * sc, ly - 1.45 * sc, 4.2 * sc), mat_amber, rot=(math.pi / 2, 0, 0)))
        objs.append(make_cyl(f'Lun_BeaconR_{idx}', 0.42 * sc, 0.42 * sc, 0.3 * sc, 12, (lx + 0.65 * sc, ly - 1.45 * sc, 4.2 * sc), mat_amber, rot=(math.pi / 2, 0, 0)))
        # 4 landing struts
        for leg in range(4):
            a = TAU * leg / 4.0 + math.pi / 4.0
            strut = create_organic_tube_mesh(
                f'Lun_Strut_{idx}_{leg}',
                [(lx + math.cos(a) * 2.4 * sc, ly + math.sin(a) * 2.4 * sc, 1.8 * sc), (lx + math.cos(a) * 3.9 * sc, ly + math.sin(a) * 3.9 * sc, 0.0)],
                [0.22 * sc, 0.16 * sc], segments=6,
            )
            strut.data.materials.append(mat_hull)
            objs.append(strut)
        # Communications mast
        objs.append(make_cyl(f'Lun_Mast_{idx}', 0.14 * sc, 0.06 * sc, 3.8 * sc, 8, (lx + 0.8 * sc, ly + 0.6 * sc, 6.8 * sc), mat_cyan))

    # Solar Arrays + Sharp Crater Ridge Boulders flanking canyon (Ref 10!)
    for side in (-1, 1):
        objs.append(make_box(f'Lun_SolarPanel_{side}', (4.8, 0.25, 2.4), (side * 12.0, -2.0, 2.4), mat_cyan, rot=(0.35, 0, side * 0.3)))
        objs.append(make_cyl(f'Lun_SolarPost_{side}', 0.24, 0.24, 2.2, 8, (side * 12.0, -2.0, 1.1), mat_hull))
        for ri, ry in enumerate([-10.0, 4.0, 18.0, 30.0]):
            rk = create_sculpted_rock(f'Lun_Ridge_{side}_{ri}', (4.5, 4.2, 3.2 + (ri % 2) * 1.8), subdivisions=1, noise_amp=0.28, seed=side * 7.0 + ri)
            rk.location = Vector((side * 19.5, ry, 1.4))
            rk.data.materials.append(mat_dark)
            objs.append(rk)

    join_meshes(objs, 'Lunar_Outpost_Kit')
    export_v3('biome_lunar_outpost', [OUT_V3_ROOT / 'biomes' / 'lunar_outpost.glb'], save_blend=False, export_animations=False)


def build_classical_monument():
    """Colunata classica, arcos monumentais e rotunda adaptavel (Grecia, Italia, Franca, India, Turquia, Escocia, Holanda, Portugal, Russia, Argentina, Templo Final)."""
    reset_scene_v3()
    mat_marble = make_pbr_material('Cl_Marble_PBR', tex_id='dark_rock', base_hex='#DDD6C8', tint_strength=0.78, roughness=0.58, normal_strength=0.45)
    mat_trim = make_pbr_material('Cl_GoldTrim_PBR', base_hex='#D8AE52', roughness=0.30, metallic=0.72)
    mat_glow = make_pbr_material('Cl_Accent_PBR', base_hex='#48E6D8', roughness=0.22, emission_hex='#2DD4BF', emission_strength=1.1)

    objs = []
    # Grand Classical Colonnade framing avenue
    for side in (-1, 1):
        for idx, y in enumerate([-10.0, -2.0, 6.0, 14.0]):
            x = side * 10.5
            objs.append(make_cyl(f'Cl_Col_{side}_{idx}', 0.68, 0.58, 7.2, 14, (x, y, 3.6), mat_marble))
            objs.append(make_box(f'Cl_Cap_{side}_{idx}', (1.6, 1.6, 0.55), (x, y, 7.45), mat_trim))
        objs.append(make_box(f'Cl_Entablature_{side}', (1.7, 26.5, 1.1), (side * 10.5, 2.0, 8.25), mat_marble))

    # Monumental Rotunda Sanctuary & Arches at northern horizon
    objs.append(make_cyl('Cl_Plinth', 12.0, 11.4, 1.4, 24, (0, 34.0, 0.7), mat_marble))
    for i in range(10):
        a = TAU * i / 10.0
        cx, cy = math.cos(a) * 9.2, 34.0 + math.sin(a) * 9.2
        objs.append(make_cyl(f'Cl_RotCol_{i}', 0.58, 0.52, 8.4, 12, (cx, cy, 5.6), mat_marble))
    objs.append(make_cyl('Cl_DomeRing', 10.2, 9.8, 1.2, 24, (0, 34.0, 10.2), mat_trim))
    dome = create_sculpted_rock('Cl_Dome', (9.2, 9.2, 5.4), subdivisions=3, noise_amp=0.02, flatten_bottom=True)
    dome.location = Vector((0, 34.0, 10.8))
    dome.data.materials.append(mat_marble)
    objs.append(dome)
    objs.append(make_cyl('Cl_Finial', 0.45, 0.08, 3.2, 10, (0, 34.0, 17.2), mat_glow))

    join_meshes(objs, 'Classical_Monument_Kit')
    export_v3('biome_classical_monument', [OUT_V3_ROOT / 'biomes' / 'classical_monument.glb'], save_blend=False, export_animations=False)


def build_alpine_peak():
    """Picos escarpados, arcos rochosos naturais e monolitos cristalinos/glaciais (Andes, Canada, Noruega, Antartida, Islandia, Suica, Alasca, Havai, Savanas, Outback, Nova Zelandia)."""
    reset_scene_v3()
    mat_rock = make_pbr_material('Alp_Rock_PBR', tex_id='dark_rock', base_hex='#6C7A88', tint_strength=0.45, roughness=0.80, normal_strength=0.92)
    mat_cap = make_pbr_material('Alp_Cap_PBR', base_hex='#DCEBF6', roughness=0.42, metallic=0.10)
    mat_crystal = make_pbr_material('Alp_Crystal_PBR', base_hex='#5EEAD4', roughness=0.18, emission_hex='#2DD4BF', emission_strength=1.2)

    objs = []
    # Dramatic framing cliffs & sharp peaks around the valley
    peak_specs = [
        (-22.0, 26.0, 9.0, 18.0), (22.0, 28.0, 10.0, 20.0), (0.0, 44.0, 14.0, 24.0),
        (-20.0, 4.0, 7.0, 12.0), (20.0, 6.0, 7.5, 13.0), (-18.0, -14.0, 6.5, 10.0), (18.0, -12.0, 6.5, 10.0),
    ]
    for idx, (px, py, rad, h) in enumerate(peak_specs):
        pk = make_cyl(f'Alp_Peak_{idx}', rad, rad * 0.14, h, 7, (px, py, h * 0.46), mat_rock)
        objs.append(pk)
        cap = make_cyl(f'Alp_SnowCap_{idx}', rad * 0.46, rad * 0.12, h * 0.34, 7, (px, py, h * 0.78), mat_cap)
        objs.append(cap)

    # Natural stone bridge arch framing the vista
    objs.append(make_arch('Alp_NaturalArch', (0, 29.0, 0), 12.5, 11.5, 1.4, mat_rock))

    # Glowing resonant monolith spires flanking the arena
    for side in (-1, 1):
        for si, sy in enumerate([-6.0, 8.0, 20.0]):
            sp = make_cyl(f'Alp_Monolith_{side}_{si}', 0.85, 0.18, 4.2 + si * 0.9, 5, (side * 11.5, sy, 2.0 + si * 0.4), mat_crystal if si == 1 else mat_rock)
            objs.append(sp)

    join_meshes(objs, 'Alpine_Peak_Kit')
    export_v3('biome_alpine_peak', [OUT_V3_ROOT / 'biomes' / 'alpine_peak.glb'], save_blend=False, export_animations=False)


def main():
    build_mexico_pyramid()
    build_egypt_temple()
    build_japan_pagoda()
    build_ocean_ruins()
    build_lunar_outpost()
    build_classical_monument()
    build_alpine_peak()
    print('[BIOME KITS V3] All 7 distinct 3D architectural/natural biome kits exported!')


if __name__ == '__main__':
    main()
