#!/usr/bin/env python3
"""Kits arquitetonicos culturalmente variados e vegetacao organica fotogrametrica (Niveis 6 a 10).

Tambem substitui l25_pine_tree.glb e l25_snow_pine.glb (antes cones geometricos) por coniferas
organicas reais baseadas no ativo fotogrametrico CC0 `japan_cedar.glb` (fir_tree_01), elevando
a naturalidade de TODOS os biomas alpinos/polares (Niveis 2 a 10) ao padrao Floresta do Brasil v5!
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creature_common as cc  # noqa: E402
import build_levels2to5_kits as bk  # noqa: E402

TAU = math.tau
OUT = cc.ROOT / 'public/assets/v3/biomes'


def rebuild_organic_pines():
    """Substitui cones geometricos por coniferas fotogrametricas CC0 reais (com versao nevada)."""
    cedar = OUT / 'japan_cedar.glb'
    for out_name, snow in [('l25_pine_tree.glb', False), ('l25_snow_pine.glb', True)]:
        cc.clear_scene()
        bpy.ops.import_scene.gltf(filepath=str(cedar))
        meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        for o in meshes:
            o.scale = Vector((1.05, 1.05, 1.05))
        bpy.context.view_layer.update()
        if snow:
            snow_mat = cc.cc0_mat('Pine_RealSnowCap', 'snow_02', (0.96, 0.99, 1.0), 1.16)
            for o in meshes:
                cc.assign_material_by_normal(o, snow_mat, threshold=0.36)
        bk.export_kit(out_name)


# ============================================================================ 1. USA / KOREA INNOVATION PLAZA

def build_usa_innovation_plaza():
    cc.clear_scene()
    steel = cc.cc0_mat('USA_BrushedSteel', 'metal_plate_02', (0.88, 0.94, 1.02), 1.18, sat=0.25, met=0.78)
    marble = cc.cc0_mat('USA_WhiteConcrete', 'marble_01', (0.98, 0.99, 1.02), 1.06, rough=0.35)
    glass = cc.pbr('USA_SkyGlass', base=(0.24, 0.68, 0.94, 1), rough=0.08, met=0.25, emit=(0.14, 0.62, 0.96, 1), emit_str=0.65)
    neon = cc.pbr('USA_CyberCyan', base=(0.55, 0.96, 1.0, 1), rough=0.1, emit=(0.22, 0.88, 1.0, 1), emit_str=2.4)

    # Grande Arco de Ponte Suspensa assimetrico atras do portal (z = -35 -> y = 35)
    bm_s = bmesh.new()
    bk.arch_bm(bm_s, (0, 35.5, 0.0), 18.0, 13.5, 1.35, 2.0, segs=18)
    for x in (-7.2, -3.6, 3.6, 7.2):
        bk.cyl(bm_s, (x, 35.5, 5.2), 0.14, 0.14, 10.4, segs=8)
    # Pavilhao curvo oeste + torre mirante leste (composicao assimetrica!)
    bk.box(bm_s, (-15.5, 6.0, 2.2), (5.5, 11.0, 4.4), rot_z=0.18)
    bk.cyl(bm_s, (16.5, 16.0, 6.5), 1.8, 1.1, 13.0, segs=12)
    bk.cyl(bm_s, (16.5, 16.0, 13.2), 3.6, 2.4, 1.4, segs=16)
    bk.finish_bm('USA_SteelBridge', bm_s, steel, tile=2.0)

    bm_m = bmesh.new()
    bk.box(bm_m, (0, 35.5, 0.5), (22.0, 7.0, 1.0))
    for x, y, rz in [(-11.5, -8.0, 0.25), (12.2, -4.5, -0.3), (-13.0, 18.0, 0.15)]:
        bk.box(bm_m, (x, y, 2.2), (1.4, 3.2, 4.4), rot_z=rz)
    bk.finish_bm('USA_ConcreteBases', bm_m, marble, tile=2.2)

    bm_g = bmesh.new()
    bk.dome_bm(bm_g, (-15.5, 6.0, 4.4), 3.6, 3.2, segs=14, rings=6)
    bk.dome_bm(bm_g, (0, 36.2, 1.0), 6.2, 5.8, segs=16, rings=6)
    bk.finish_bm('USA_GlassPavilion', bm_g, glass, tile=1.4, smooth=True)

    bm_n = bmesh.new()
    for x, y in [(-11.5, -8.0), (12.2, -4.5), (-13.0, 18.0), (16.5, 16.0)]:
        bk.cyl(bm_n, (x, y, 5.0 if x != 16.5 else 14.5), 0.25, 0.08, 1.4, segs=8)
    bk.finish_bm('USA_HoloBeacons', bm_n, neon, tile=1.0)
    bk.export_kit('usa_innovation_plaza.glb')


# ============================================================================ 2. FRANCE / TURKEY PALACE & GLASS PYRAMID

def build_france_louvre_chateau():
    cc.clear_scene()
    limestone = cc.cc0_mat('France_ParisLimestone', 'white_sandstone_blocks_02', (1.06, 1.01, 0.90), 1.08)
    slate = cc.cc0_mat('France_MansardSlate', 'roof_slates_02', (0.42, 0.48, 0.58), 0.98)
    glass = cc.pbr('France_LouvreGlass', base=(0.68, 0.88, 0.98, 1), rough=0.06, met=0.18, emit=(0.25, 0.55, 0.72, 1), emit_str=0.45)
    gold = cc.pbr('France_GildedTrim', base=(1.0, 0.80, 0.28, 1), rough=0.22, met=0.90)

    bm_l = bmesh.new()
    # Palacio do Louvre em U atras do portal com arcadas e mansardas
    bk.box(bm_l, (0, 37.0, 3.8), (22.0, 5.2, 7.6))
    for s in (-1, 1):
        bk.box(bm_l, (s * 12.2, 31.0, 3.4), (4.6, 13.0, 6.8))
        # Arcadas laterais elegantes em galeria
        for y in (-9.0, 2.0, 13.0):
            bk.arch_bm(bm_l, (s * 12.6, y, 0.0), 3.4, 5.2, 0.75, 1.4, segs=10)
    bk.finish_bm('France_PalaceLimestone', bm_l, limestone, tile=2.2)

    bm_s = bmesh.new()
    bk.roof_gable_bm(bm_s, (0, 37.0, 7.6), 23.0, 6.2, 3.2)
    for s in (-1, 1):
        bk.roof_gable_bm(bm_s, (s * 12.2, 31.0, 6.8), 5.6, 14.0, 2.6)
    bk.finish_bm('France_MansardRoofs', bm_s, slate, tile=1.8)

    # Piramide de Vidro luminosa flanqueada no patio leste/fundo
    bm_g = bmesh.new()
    bk.cyl(bm_g, (0, 31.8, 2.4), 4.6, 0.06, 4.8, segs=4, rot=(0, 0, math.pi * 0.25))
    bk.cyl(bm_g, (-14.5, -3.0, 1.4), 2.4, 0.05, 2.8, segs=4, rot=(0, 0, math.pi * 0.25))
    bk.finish_bm('France_GlassPyramids', bm_g, glass, tile=1.0)

    bm_gd = bmesh.new()
    bk.dome_bm(bm_gd, (0, 37.0, 10.6), 2.4, 2.6, segs=14, rings=6)
    bk.finish_bm('France_GoldenDome', bm_gd, gold, tile=1.0, smooth=True)
    bk.export_kit('france_louvre_chateau.glb')


# ============================================================================ 3. VOLCANO CALDERA SHRINE (Indonesia / Islandia / Havai)

def build_volcano_caldera_shrine():
    cc.clear_scene()
    basalt = cc.cc0_mat('Volc_HexBasalt', 'rock_face', (0.30, 0.28, 0.30), 0.78, sat=0.2)
    lava = cc.pbr('Volc_MoltenLava', base=(1.0, 0.36, 0.04, 1), rough=0.25, emit=(1.0, 0.35, 0.03, 1), emit_str=2.6)
    shrine = cc.cc0_mat('Volc_CarvedStone', 'stacked_stone_wall', (0.48, 0.44, 0.42), 0.88)

    bm_b = bmesh.new()
    # Colunas hexagonais de basalto vulcanico em alturas organicas irregulares (estilo Islandia/Havai)
    rng = random.Random(71)
    spots = [(-11, 35, 11.5), (-7, 36, 14.0), (7, 36, 13.5), (11, 35, 10.8),
             (-16, 14, 7.8), (-15, -4, 6.2), (16, 12, 8.2), (15, -8, 5.8),
             (-13, 24, 9.2), (13, 24, 9.5)]
    for cx, cy, h in spots:
        for k in range(5):
            ox = cx + rng.uniform(-2.2, 2.2)
            oy = cy + rng.uniform(-2.0, 2.0)
            kh = h * rng.uniform(0.55, 1.05)
            bk.cyl(bm_b, (ox, oy, kh * 0.5), rng.uniform(0.95, 1.55), rng.uniform(0.85, 1.35), kh, segs=6)
    bk.finish_bm('Volc_BasaltStacks', bm_b, basalt, tile=2.2)

    bm_s = bmesh.new()
    bk.box(bm_s, (0, 35.5, 1.4), (13.0, 5.8, 2.8))
    bk.arch_bm(bm_s, (0, 35.2, 2.8), 5.6, 8.0, 1.25, 2.0, segs=10)
    bk.finish_bm('Volc_CalderaGate', bm_s, shrine, tile=2.0)

    bm_l = bmesh.new()
    # Fissuras de lava brilhante nas bases dos penhascos
    for lx, ly, w, l, rz in [(-12, 6, 1.2, 14.0, 0.2), (12, 8, 1.1, 13.0, -0.25), (0, 35.5, 10.0, 1.2, 0.0)]:
        bk.box(bm_l, (lx, ly, 0.25), (w, l, 0.35), rot_z=rz)
    bk.finish_bm('Volc_LavaFissures', bm_l, lava, tile=1.0)
    bk.export_kit('volcano_caldera_shrine.glb')


# ============================================================================ 4. SCOTTISH HIGHLAND CASTLE (Escocia / Suica)

def build_scottish_highland_castle():
    cc.clear_scene()
    stone = cc.cc0_mat('Castle_HighlandStone', 'stone_block_wall', (0.78, 0.80, 0.84), 0.98, sat=0.45)
    slate = cc.cc0_mat('Castle_TurretSlate', 'roof_slates_02', (0.36, 0.44, 0.56), 0.95)
    banner = cc.pbr('Castle_RoyalBanner', base=(0.68, 0.12, 0.14, 1), rough=0.65)

    bm_s = bmesh.new()
    # Fortaleza medieval assimetrica atras do portal: torreao alto a esquerda + muralha + torre redonda a direita
    bk.box(bm_s, (-3.5, 36.2, 5.2), (9.5, 6.6, 10.4))
    bk.box(bm_s, (4.8, 36.2, 3.4), (8.2, 4.8, 6.8))
    bk.cyl(bm_s, (-9.2, 34.8, 6.8), 2.5, 2.35, 13.6, segs=14)
    bk.cyl(bm_s, (9.8, 35.2, 5.4), 2.2, 2.05, 10.8, segs=14)
    # Ameias
    for k in range(8):
        bk.box(bm_s, (-7.5 + k * 2.1, 33.4, 10.8 if k < 4 else 7.2), (1.0, 0.55, 0.95))
    # Pedras megaliticas celtas (standing stones) em arco assimetrico pelo vale
    for px, py, h, rz in [(-12.5, -7.5, 4.8, 0.3), (-14.8, 5.5, 5.4, -0.2), (13.2, -3.0, 4.4, 0.5),
                          (15.2, 12.0, 5.2, -0.4), (-11.8, 17.5, 4.6, 0.15)]:
        bk.box(bm_s, (px, py, h * 0.5), (1.45, 0.72, h), rot_z=rz)
    bk.finish_bm('Castle_Masonry', bm_s, stone, tile=2.2)

    bm_r = bmesh.new()
    bk.cyl(bm_r, (-9.2, 34.8, 15.2), 2.8, 0.12, 3.6, segs=14)
    bk.cyl(bm_r, (9.8, 35.2, 12.2), 2.5, 0.12, 3.2, segs=14)
    bk.finish_bm('Castle_ConicalRoofs', bm_r, slate, tile=1.6)

    bm_b = bmesh.new()
    for bx in (-6.0, -1.0, 5.0):
        bk.box(bm_b, (bx, 32.8, 5.6), (1.1, 0.12, 3.2))
    bk.finish_bm('Castle_Banners', bm_b, banner, tile=1.0)
    bk.export_kit('scottish_highland_castle.glb')


# ============================================================================ 5. DUTCH WINDMILL CANAL (Holanda / Argentina)

def build_dutch_windmill_canal():
    cc.clear_scene()
    brick = cc.cc0_mat('Dutch_CanalBrick', 'red_sandstone_wall', (1.08, 0.58, 0.44), 1.02, sat=1.12)
    wood = cc.cc0_mat('Dutch_MillTimber', 'weathered_brown_planks', (0.76, 0.64, 0.52), 1.0)
    sail = cc.pbr('Dutch_WindmillSail', base=(0.96, 0.94, 0.88, 1), rough=0.65)
    tulip_r = cc.pbr('Dutch_TulipsCrimson', base=(0.94, 0.18, 0.28, 1), rough=0.55)
    tulip_y = cc.pbr('Dutch_TulipsGold', base=(1.0, 0.82, 0.14, 1), rough=0.55)

    bm_w = bmesh.new()
    # Grande Moinho de Vento Holandes octogonal atras do portal + 2o moinho a esquerda!
    for mx, my, sc in [(0.0, 36.0, 1.15), (-15.5, 11.0, 0.88), (16.5, 21.0, 0.82)]:
        bk.cyl(bm_w, (mx, my, 4.8 * sc), 3.4 * sc, 2.0 * sc, 9.6 * sc, segs=8)
        bk.dome_bm(bm_w, (mx, my, 9.5 * sc), 2.15 * sc, 2.0 * sc, segs=12, rings=5)
    bk.finish_bm('Dutch_WindmillTowers', bm_w, wood, tile=1.8)

    bm_s = bmesh.new()
    for mx, my, sc in [(0.0, 36.0, 1.15), (-15.5, 11.0, 0.88), (16.5, 21.0, 0.82)]:
        hub_y = my - 2.25 * sc
        hub_z = 8.4 * sc
        for ang in (0.35, 0.35 + math.pi * 0.5, 0.35 + math.pi, 0.35 + math.pi * 1.5):
            # Pas do moinho inclinadas em X
            ln = 6.2 * sc
            cx = mx + math.cos(ang) * ln * 0.5
            cz = hub_z + math.sin(ang) * ln * 0.5
            m = Matrix.Translation((cx, hub_y, cz)) @ Matrix.Rotation(ang, 4, 'Y') @ Matrix.Diagonal((ln, 0.16 * sc, 1.15 * sc, 1.0))
            bmesh.ops.create_cube(bm_s, size=1.0, matrix=m)
    bk.finish_bm('Dutch_WindmillSails', bm_s, sail, tile=1.0)

    bm_b = bmesh.new()
    # Ponte arqueada de tijolo sobre canal + muretas
    bk.arch_bm(bm_b, (12.8, -2.0, 0.0), 4.8, 3.8, 0.75, 2.4, segs=10)
    bk.box(bm_b, (0, 36.0, 0.7), (10.5, 8.0, 1.4))
    bk.finish_bm('Dutch_BrickBridges', bm_b, brick, tile=1.6)

    # Canteiros de tulipas vibrantes ladeando o caminho
    bm_tr, bm_ty = bmesh.new(), bmesh.new()
    for s in (-1, 1):
        for y in (-11.0, -5.0, 1.0, 7.0):
            bk.box(bm_tr, (s * 8.6, y, 0.32), (2.2, 4.2, 0.65))
            bk.box(bm_ty, (s * 11.2, y + 1.2, 0.32), (2.0, 4.0, 0.65))
    bk.finish_bm('Dutch_TulipBedsRed', bm_tr, tulip_r, tile=1.0)
    bk.finish_bm('Dutch_TulipBedsYellow', bm_ty, tulip_y, tile=1.0)
    bk.export_kit('dutch_windmill_canal.glb')


# ============================================================================ 6. PORTUGAL CARAVEL HARBOR (Portugal / Galapagos / Nova Zelandia)

def build_portugal_caravel_harbor():
    cc.clear_scene()
    limestone = cc.cc0_mat('Port_BelemStone', 'white_sandstone_blocks_02', (1.06, 0.98, 0.84), 1.08)
    wood = cc.cc0_mat('Port_CaravelOak', 'weathered_brown_planks', (0.82, 0.62, 0.44), 1.02)
    sail = cc.pbr('Port_CaravelSail', base=(0.98, 0.96, 0.92, 1), rough=0.62)
    cross = cc.pbr('Port_OrderCross', base=(0.82, 0.14, 0.14, 1), rough=0.45)

    bm_l = bmesh.new()
    # Torre de Belem / Farol Maritimo atras do portal com guaritas nos cantos
    bk.box(bm_l, (0, 36.2, 5.4), (8.4, 7.2, 10.8))
    bk.box(bm_l, (0, 31.8, 2.2), (11.2, 4.4, 4.4))
    for s in (-1, 1):
        bk.cyl(bm_l, (s * 4.4, 33.2, 9.6), 1.15, 1.05, 3.6, segs=10)
        bk.dome_bm(bm_l, (s * 4.4, 33.2, 11.4), 1.2, 1.5, segs=10, rings=5)
    bk.finish_bm('Port_BelemTower', bm_l, limestone, tile=2.0)

    bm_w = bmesh.new()
    # Casco de Caravela ancorada a leste + pier de madeira a oeste!
    bk.box(bm_w, (15.5, 4.0, 1.6), (4.6, 13.5, 2.8), rot_z=-0.22)
    bk.cyl(bm_w, (15.5, 4.0, 7.6), 0.26, 0.18, 10.4, segs=8)
    bk.cyl(bm_w, (15.5, 4.0, 8.8), 0.18, 0.16, 7.8, segs=8, rot=(0, math.pi * 0.5, -0.22))
    bk.box(bm_w, (-13.5, 2.0, 0.6), (4.2, 14.0, 1.2))
    bk.finish_bm('Port_CaravelPier', bm_w, wood, tile=1.6)

    bm_s = bmesh.new()
    bk.box(bm_s, (15.2, 3.6, 7.6), (6.6, 0.25, 5.2), rot_z=-0.22)
    bk.finish_bm('Port_SailCloth', bm_s, sail, tile=1.0)

    bm_c = bmesh.new()
    bk.box(bm_c, (15.05, 3.45, 7.6), (0.85, 0.32, 3.2), rot_z=-0.22)
    bk.box(bm_c, (15.05, 3.45, 7.6), (3.0, 0.32, 0.85), rot_z=-0.22)
    bk.finish_bm('Port_CrossEmblem', bm_c, cross, tile=1.0)
    bk.export_kit('portugal_caravel_harbor.glb')


# ============================================================================ 7. ANTARCTICA ICE STATION (Antartida / Alasca)

def build_antarctica_ice_station():
    cc.clear_scene()
    ice = cc.pbr('Ant_GlacierArch', base=(0.66, 0.92, 1.0, 1), rough=0.10, met=0.05, emit=(0.18, 0.68, 0.96, 1), emit_str=0.45)
    hull = cc.cc0_mat('Ant_PolarDome', 'metal_plate_02', (1.12, 0.64, 0.28), 1.12, sat=1.1, met=0.45)
    snow = cc.cc0_mat('Ant_SnowRidge', 'snow_02', (0.97, 0.99, 1.0), 1.14)

    bm_i = bmesh.new()
    # Grande Arco de Caverna Glacial esculpido atras do portal + seracs de gelo
    bk.arch_bm(bm_i, (0, 35.5, 0.0), 14.0, 11.5, 2.6, 4.2, segs=12)
    for px, py, h in [(-13.5, 24.0, 8.5), (14.0, 22.0, 9.2), (-15.5, -2.0, 6.4), (15.2, -6.0, 6.8)]:
        bk.cyl(bm_i, (px, py, h * 0.5), 2.1, 0.25, h, segs=6)
    bk.finish_bm('Ant_IceCathedral', bm_i, ice, tile=2.0)

    bm_h = bmesh.new()
    # Estacao cientifica polar laranja de alta visibilidade (domo geodesico + antena)
    bk.dome_bm(bm_h, (-14.8, 8.5, 0.4), 4.2, 3.8, segs=14, rings=6)
    bk.dome_bm(bm_h, (15.0, 10.0, 0.4), 3.4, 3.0, segs=12, rings=5)
    bk.finish_bm('Ant_ResearchDomes', bm_h, hull, tile=1.5, smooth=True)

    bm_sn = bmesh.new()
    bk.box(bm_sn, (-14.8, 8.5, 0.25), (9.6, 9.6, 0.5))
    bk.box(bm_sn, (15.0, 10.0, 0.25), (8.0, 8.0, 0.5))
    bk.finish_bm('Ant_SnowPads', bm_sn, snow, tile=2.0)
    bk.export_kit('antarctica_ice_station.glb')


# ============================================================================ 8. FINAL TEMPLE OF KNOWLEDGE (#40 — GRAND FINALE!)

def build_final_temple_of_knowledge():
    cc.clear_scene()
    marble = cc.cc0_mat('Final_CelestialMarble', 'marble_01', (1.06, 1.04, 0.99), 1.12, rough=0.22)
    gold = cc.pbr('Final_SovereignGold', base=(1.0, 0.82, 0.28, 1), rough=0.18, met=0.92, emit=(0.88, 0.62, 0.14, 1), emit_str=0.42)
    prism = cc.pbr('Final_KnowledgePrism', base=(0.45, 0.98, 0.96, 1), rough=0.06, met=0.1, emit=(0.24, 0.94, 0.92, 1), emit_str=2.2)

    bm_m = bmesh.new()
    # Grande Santuario Escalonado do Templo Final do Saber (z = -35 -> y = 35)
    bk.box(bm_m, (0, 35.8, 0.7), (24.0, 11.5, 1.4))
    bk.box(bm_m, (0, 35.8, 1.7), (20.5, 9.6, 0.9))
    bk.box(bm_m, (0, 35.8, 2.6), (17.0, 8.0, 0.9))
    bk.arch_bm(bm_m, (0, 32.5, 3.0), 7.2, 10.5, 1.35, 2.2, segs=14, pointed=True)
    # 10 Pilares Monumentais em anfiteatro curvo representando os 10 Niveis da campanha TerraVox!
    for k in range(10):
        side = -1 if k < 5 else 1
        idx = k if k < 5 else k - 5
        y = -11.0 + idx * 9.5
        x = side * (11.2 + math.sin(idx * 0.6) * 2.4)
        bk.box(bm_m, (x, y, 0.5), (1.8, 1.8, 1.0))
        bk.fluted_pillar_bm(bm_m, (x, y, 1.0), 0.62, 0.52, 7.2, flutes=14)
        bk.box(bm_m, (x, y, 8.5), (1.75, 1.75, 0.55))
    bk.finish_bm('Final_SanctumMarble', bm_m, marble, tile=2.4)

    bm_g = bmesh.new()
    # Grande Cupula Dourada de Lotus + 2 cupulas gemeas + aneis solares
    bk.dome_bm(bm_g, (0, 36.2, 10.8), 6.2, 7.6, segs=18, rings=8, lotus=True)
    bk.cyl(bm_g, (0, 36.2, 19.6), 0.38, 0.05, 3.2, segs=12)
    for s in (-1, 1):
        bk.dome_bm(bm_g, (s * 8.6, 35.6, 8.2), 2.4, 3.2, segs=14, rings=6, lotus=True)
        bk.cyl(bm_g, (s * 8.6, 35.6, 12.2), 0.22, 0.04, 1.8, segs=8)
    bk.finish_bm('Final_GoldenDomes', bm_g, gold, tile=1.0, smooth=True)

    bm_p = bmesh.new()
    # 10 Cristais do Saber flutuando sobre os 10 pilares da campanha + grande prisma central
    for k in range(10):
        side = -1 if k < 5 else 1
        idx = k if k < 5 else k - 5
        y = -11.0 + idx * 9.5
        x = side * (11.2 + math.sin(idx * 0.6) * 2.4)
        bk.cyl(bm_p, (x, y, 10.1), 0.52, 0.06, 1.8, segs=6)
        bk.cyl(bm_p, (x, y, 9.2), 0.06, 0.52, 1.0, segs=6)
    bk.cyl(bm_p, (0, 32.5, 10.2), 1.15, 0.12, 3.0, segs=8)
    bk.finish_bm('Final_KnowledgeCrystals', bm_p, prism, tile=1.0)
    bk.export_kit('final_temple_of_knowledge.glb')


if __name__ == '__main__':
    rebuild_organic_pines()
    build_usa_innovation_plaza()
    build_france_louvre_chateau()
    build_volcano_caldera_shrine()
    build_scottish_highland_castle()
    build_dutch_windmill_canal()
    build_portugal_caravel_harbor()
    build_antarctica_ice_station()
    build_final_temple_of_knowledge()
