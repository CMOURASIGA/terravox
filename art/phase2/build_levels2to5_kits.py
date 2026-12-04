#!/usr/bin/env python3
"""Fundacao Modular — Kits Arquitetonicos PBR e Props Botanicos/Rochosos (Niveis 2 a 5).

Reaproveita texturas PBR 1K e modelos fotogrametricos CC0-1.0 da Poly Haven (art/phase2/cc0/)
com arquitetura culturalmente diferenciada para os 16 territorios dos Niveis 2-5.
Todos os kits respeitam o layout de fisica 1:1:
  - Spawn do jogador: (0, 14.5)  |  Corredor central livre: |x| < 5.5
  - Foco de investigacao: (10.5, 4.5)
  - Arena do Guardiao: (0, -16.5), raio 10.6 livre
  - Portal de destino: (0, -28.5)  |  Marco monumental principal ao fundo (z ~ -34..-37) e alas laterais (|x| ~ 14..24)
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

TAU = math.tau
OUT = cc.ROOT / 'public/assets/v3/biomes'
CC0_MOD = cc.ROOT / 'art/phase2/cc0/models'


def box(bm, center, size, rot_z=0.0):
    m = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def cyl(bm, center, r_bot, r_top, depth, segs=12, rot=(0, 0, 0)):
    m = Matrix.Translation(center) @ Euler(rot).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=depth, matrix=m)


def fluted_pillar_bm(bm, center, r_bot, r_top, height, flutes=12):
    segs = flutes * 2
    cx, cy, cz = center
    z0, z1 = cz, cz + height
    ring0, ring1 = [], []
    for j in range(segs):
        a = TAU * j / segs
        k = 0.92 if j % 2 else 1.0
        ring0.append(bm.verts.new((cx + math.cos(a) * r_bot * k, cy + math.sin(a) * r_bot * k, z0)))
        ring1.append(bm.verts.new((cx + math.cos(a) * r_top * k, cy + math.sin(a) * r_top * k, z1)))
    for j in range(segs):
        jn = (j + 1) % segs
        bm.faces.new((ring0[j], ring0[jn], ring1[jn], ring1[j]))
    bm.faces.new(ring0[::-1])
    bm.faces.new(ring1)


def arch_bm(bm, center, span, height, thickness, depth, segs=10, pointed=False):
    """Arco de pedra/marmore com 2 pilares + aduelas curvas (sem bloqueio no centro)."""
    cx, cy, cz = center
    hw = span * 0.5
    pw = thickness
    pillar_h = height * 0.62
    box(bm, (cx - hw - pw * 0.5, cy, cz + pillar_h * 0.5), (pw, depth, pillar_h))
    box(bm, (cx + hw + pw * 0.5, cy, cz + pillar_h * 0.5), (pw, depth, pillar_h))
    r_in = hw
    r_out = hw + pw
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        am = 0.5 * (a0 + a1)
        boost = 1.25 * math.sin(am) if pointed else 1.0
        x0, z0 = cx - math.cos(a0) * r_in, cz + pillar_h + math.sin(a0) * (height - pillar_h) * boost
        x1, z1 = cx - math.cos(a1) * r_in, cz + pillar_h + math.sin(a1) * (height - pillar_h) * boost
        ox0, oz0 = cx - math.cos(a0) * r_out, cz + pillar_h + math.sin(a0) * (height - pillar_h + pw * 0.85) * boost
        ox1, oz1 = cx - math.cos(a1) * r_out, cz + pillar_h + math.sin(a1) * (height - pillar_h + pw * 0.85) * boost
        y0, y1 = cy - depth * 0.5, cy + depth * 0.5
        v = [bm.verts.new(p) for p in [
            (x0, y0, z0), (x1, y0, z1), (ox1, y0, oz1), (ox0, y0, oz0),
            (x0, y1, z0), (x1, y1, z1), (ox1, y1, oz1), (ox0, y1, oz0),
        ]]
        for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (0, 3, 7, 4), (1, 5, 6, 2)]:
            bm.faces.new([v[k] for k in f])


def dome_bm(bm, center, radius, height, segs=16, rings=7, lotus=False):
    cx, cy, cz = center
    ring_verts = []
    for i in range(rings):
        t = i / (rings - 1)
        ang = t * math.pi * 0.5
        r = radius * math.cos(ang) * (1.0 + 0.14 * math.sin(t * math.pi) if lotus else 1.0)
        z = cz + height * math.sin(ang)
        if i == rings - 1:
            r = 0.04
        rv = []
        for j in range(segs):
            a = TAU * j / segs
            rib = 1.0 + (0.06 * math.cos(a * 8) if lotus else 0.0)
            rv.append(bm.verts.new((cx + math.cos(a) * r * rib, cy + math.sin(a) * r * rib, z)))
        ring_verts.append(rv)
    for i in range(rings - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((ring_verts[i][j], ring_verts[i][jn], ring_verts[i + 1][jn], ring_verts[i + 1][j]))
    bm.faces.new(ring_verts[-1])


def roof_gable_bm(bm, center, width, length, height, rot_z=0.0):
    """Telhado de duas aguas com beiral saliente (grecia/italia/noruega/china)."""
    cx, cy, cz = center
    hw, hl = width * 0.5, length * 0.5
    pts = [
        Vector((-hw, -hl, 0)), Vector((hw, -hl, 0)), Vector((0, -hl, height)),
        Vector((-hw, hl, 0)), Vector((hw, hl, 0)), Vector((0, hl, height)),
    ]
    R = Matrix.Rotation(rot_z, 4, 'Z')
    vs = [bm.verts.new(Vector((cx, cy, cz)) + (R @ p)) for p in pts]
    bm.faces.new((vs[0], vs[1], vs[2]))
    bm.faces.new((vs[5], vs[4], vs[3]))
    bm.faces.new((vs[0], vs[3], vs[5], vs[2]))
    bm.faces.new((vs[1], vs[2], vs[5], vs[4]))
    bm.faces.new((vs[0], vs[1], vs[4], vs[3]))


def finish_bm(name, bm, mat, tile=2.0, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = cc.obj_from_bm(name, bm, mat, smooth=smooth)
    cc.triplanar_uv(ob, tile=tile)
    return ob


def export_kit(filename):
    path = OUT / filename
    tris, mn, mx = cc.stats()
    cc.export_glb(path)
    print(f'[L25-KIT] {filename}: {path.stat().st_size/1024:.0f} KB · {tris} tris · bbox {mn} -> {mx}')


# ============================================================================ 1. OCEAN RUINS (Recifes do Pacifico)

def build_ocean_ruins():
    cc.clear_scene()
    stone = cc.cc0_mat('Ocean_SunkenStone', 'seaworn_stone_tiles', (0.76, 0.96, 1.02), 1.08, sat=0.75)
    coral = cc.cc0_mat('Ocean_CoralTrim', 'coral_gravel', (1.18, 0.62, 0.68), 1.12, sat=1.25)
    pearl = cc.pbr('Ocean_PearlGlow', base=(0.75, 1.0, 0.98, 1), rough=0.1, emit=(0.25, 0.92, 0.96, 1), emit_str=1.8)

    bm = bmesh.new()
    # Grande Santuario Submerso atras do portal (z = -35) — 3 arcos atlantianos + frontao partido
    box(bm, (0, 35.5, 0.6), (17.5, 6.2, 1.2))
    box(bm, (0, 35.5, 1.5), (15.2, 4.8, 0.7))
    arch_bm(bm, (0, 35.2, 1.8), 5.6, 8.2, 1.15, 2.2, segs=12)
    arch_bm(bm, (-5.8, 35.8, 1.8), 3.2, 6.2, 0.95, 1.9, segs=10)
    arch_bm(bm, (5.8, 35.8, 1.8), 3.2, 6.2, 0.95, 1.9, segs=10)
    box(bm, (0, 35.2, 10.3), (15.8, 2.5, 0.9))
    # Colunata submersa ao longo da avenida (algumas intactas, outras partidas)
    for s in (-1, 1):
        for y, h in [(-11.5, 5.4), (-3.5, 4.2), (4.5, 5.8), (13.5, 3.6), (22.5, 5.6)]:
            x = s * (10.5 if y < 8 else 12.2)
            box(bm, (x, y, 0.3), (1.45, 1.45, 0.6))
            fluted_pillar_bm(bm, (x, y, 0.6), 0.52, 0.44, h, flutes=10)
            if h > 5.0:
                box(bm, (x, y, 0.6 + h + 0.25), (1.35, 1.35, 0.5))
    # Arco lateral oeste (santuario)
    arch_bm(bm, (-14.5, 4.5, 0.2), 4.2, 6.0, 0.9, 1.6, segs=10)
    finish_bm('Ocean_TempleStone', bm, stone, tile=2.4)

    # Concha-Altar de Coral e Perolas Bioluminescentes
    bm_c = bmesh.new()
    for s in (-1, 1):
        for y in (-11.5, 4.5, 22.5):
            cyl(bm_c, (s * 10.5, y, 0.8), 0.72, 0.48, 0.55, segs=8)
    box(bm_c, (0, 35.2, 11.1), (4.6, 1.8, 1.1))
    finish_bm('Ocean_CoralAccents', bm_c, coral, tile=1.4)

    bm_p = bmesh.new()
    for px, py, pz, r in [(0, 35.2, 7.6, 0.85), (-5.8, 35.8, 5.8, 0.52), (5.8, 35.8, 5.8, 0.52), (-14.5, 4.5, 4.6, 0.48)]:
        bmesh.ops.create_icosphere(bm_p, subdivisions=2, radius=r, matrix=Matrix.Translation((px, py, pz)))
    finish_bm('Ocean_Pearls', bm_p, pearl, tile=1.0, smooth=True)
    export_kit('ocean_ruins.glb')


# ============================================================================ 2. LUNAR OUTPOST (Estacao Estelar)

def build_lunar_outpost():
    cc.clear_scene()
    hull = cc.cc0_mat('Orbital_TitaniumHull', 'metal_plate_02', (0.86, 0.94, 1.06), 1.18, sat=0.35, met=0.72)
    dark = cc.cc0_mat('Orbital_CarbonFrame', 'metal_plate_02', (0.28, 0.34, 0.44), 0.95, sat=0.3, met=0.82)
    glass = cc.pbr('Orbital_HoloGlass', base=(0.18, 0.52, 0.78, 1), rough=0.12, met=0.2, emit=(0.12, 0.58, 0.95, 1), emit_str=0.85)
    neon = cc.pbr('Orbital_EnergyCyan', base=(0.55, 0.95, 1.0, 1), rough=0.1, emit=(0.25, 0.88, 1.0, 1), emit_str=2.6)

    bm_h = bmesh.new()
    # Grande Biodomo Geodesico de Observacao atras do portal (z = -35 -> y = +35 in Blender!)
    cyl(bm_h, (0, 35.5, 1.2), 8.2, 7.6, 2.4, segs=16)
    # Torres de comunicacao flanqueando
    for s in (-1, 1):
        cyl(bm_h, (s * 12.0, 33.5, 4.5), 1.4, 0.65, 9.0, segs=12)
        cyl(bm_h, (s * 12.0, 33.5, 9.5), 2.4, 0.25, 1.1, segs=14)
        # Modulos de habitacao laterais com paineis solares
        box(bm_h, (s * 15.5, 4.0, 2.0), (5.2, 7.5, 3.6))
        box(bm_h, (s * 14.5, -10.0, 1.8), (4.4, 5.2, 3.2))
        # Pilares de balizamento da pista
        for y in (-12.0, -3.0, 6.0, 16.0):
            cyl(bm_h, (s * 8.8, y, 1.8), 0.45, 0.32, 3.6, segs=8)
    # Plataforma hexagonal de pouso na clareira central
    cyl(bm_h, (0, 16.5, 0.14), 8.8, 8.6, 0.28, segs=8)
    finish_bm('Orbital_Hull', bm_h, hull, tile=2.2)

    bm_d = bmesh.new()
    # Paineis solares + trelicas de suporte
    for s in (-1, 1):
        for y in (-10.0, 4.0, 26.0):
            box(bm_d, (s * 18.8, y, 4.6), (5.6, 2.4, 0.14), rot_z=s * 0.25)
            cyl(bm_d, (s * 18.0, y, 2.3), 0.25, 0.2, 4.6, segs=8)
    # Aneis estruturais do biodomo
    for k in range(8):
        a = k / 8 * math.pi
        box(bm_d, (0, 35.5, 5.6), (14.6, 0.45, 0.45), rot_z=a)
    finish_bm('Orbital_SolarFrames', bm_d, dark, tile=1.8)

    bm_g = bmesh.new()
    dome_bm(bm_g, (0, 35.5, 2.3), 7.2, 6.6, segs=16, rings=7)
    dome_bm(bm_g, (-15.5, 4.0, 3.8), 2.4, 2.1, segs=12, rings=5)
    dome_bm(bm_g, (15.5, 4.0, 3.8), 2.4, 2.1, segs=12, rings=5)
    finish_bm('Orbital_Biodomes', bm_g, glass, tile=1.5, smooth=True)

    bm_n = bmesh.new()
    for s in (-1, 1):
        for y in (-12.0, -3.0, 6.0, 16.0):
            cyl(bm_n, (s * 8.8, y, 3.8), 0.28, 0.12, 0.9, segs=8)
        cyl(bm_n, (s * 12.0, 33.5, 10.4), 0.32, 0.08, 1.4, segs=8)
    # Anel holografico na arena
    for k in range(16):
        a = k / 16 * TAU
        box(bm_n, (math.cos(a) * 8.4, 16.5 + math.sin(a) * 8.4, 0.32), (2.4, 0.22, 0.12), rot_z=a + math.pi * 0.5)
    finish_bm('Orbital_EnergyBeacons', bm_n, neon, tile=1.0)
    export_kit('lunar_outpost.glb')


# ============================================================================ 3. ALPINE PEAK (Andes / Canada / Russia)

def build_alpine_peak():
    cc.clear_scene()
    stone = cc.cc0_mat('Alpine_GraniteMasonry', 'stacked_stone_wall', (0.86, 0.92, 1.0), 1.1, sat=0.55)
    snow = cc.cc0_mat('Alpine_SnowRoof', 'snow_02', (0.97, 0.99, 1.0), 1.12)
    timber = cc.cc0_mat('Alpine_Timber', 'weathered_brown_planks', (0.95, 0.85, 0.72), 1.05)
    ice = cc.pbr('Alpine_GlacierCrystal', base=(0.6, 0.92, 1.0, 1), rough=0.1, emit=(0.25, 0.78, 1.0, 1), emit_str=0.65)

    bm_s = bmesh.new()
    # Santuario Alpino em pedra ciclópica atras do portal (z = -35 -> y = 35)
    box(bm_s, (0, 35.5, 1.0), (16.0, 6.0, 2.0))
    arch_bm(bm_s, (0, 35.2, 2.0), 5.4, 8.0, 1.35, 2.4, segs=10)
    for s in (-1, 1):
        box(bm_s, (s * 6.8, 35.5, 4.2), (3.8, 4.2, 6.4))
        # Marcos de pedra (apachetas / cairns andinos) ao longo da trilha
        for y in (-10.0, 2.0, 14.0):
            x = s * 10.5
            box(bm_s, (x, y, 0.6), (1.7, 1.7, 1.2))
            box(bm_s, (x, y, 1.65), (1.25, 1.25, 0.95))
            box(bm_s, (x, y, 2.45), (0.8, 0.8, 0.75))
    # Torre observatorio oeste
    box(bm_s, (-14.8, 4.8, 2.8), (4.6, 4.6, 5.6))
    finish_bm('Alpine_SanctuaryStone', bm_s, stone, tile=2.0)

    bm_w = bmesh.new()
    roof_gable_bm(bm_w, (-14.8, 4.8, 5.6), 5.8, 5.8, 2.6)
    for s in (-1, 1):
        roof_gable_bm(bm_w, (s * 6.8, 35.5, 7.4), 4.6, 5.0, 2.2)
    finish_bm('Alpine_TimberRoofs', bm_w, timber, tile=1.8)

    bm_n = bmesh.new()
    roof_gable_bm(bm_n, (-14.8, 4.8, 5.75), 5.6, 5.6, 2.55)
    for s in (-1, 1):
        roof_gable_bm(bm_n, (s * 6.8, 35.5, 7.55), 4.4, 4.8, 2.15)
    finish_bm('Alpine_SnowCaps', bm_n, snow, tile=2.0)

    bm_i = bmesh.new()
    for px, py, h in [(-11.5, 28.0, 5.5), (11.5, 28.0, 5.8), (-16.5, -4.0, 4.2), (16.5, -2.0, 4.5)]:
        cyl(bm_i, (px, py, h * 0.5), 1.15, 0.12, h, segs=6)
    finish_bm('Alpine_IceSpires', bm_i, ice, tile=1.4)
    export_kit('alpine_peak.glb')


# ============================================================================ 4. CLASSICAL MONUMENT (Grecia / Italia)

def build_classical_monument():
    cc.clear_scene()
    marble = cc.cc0_mat('Classical_CarraraMarble', 'marble_01', (1.03, 1.0, 0.95), 1.06, rough=0.34)
    terracotta = cc.cc0_mat('Classical_TerracottaRoof', 'roof_tiles', (1.14, 0.86, 0.72), 1.05, sat=1.12)
    gold = cc.pbr('Classical_BronzeGold', base=(0.94, 0.76, 0.36, 1), rough=0.28, met=0.85)

    bm_m = bmesh.new()
    # Templo estilo Partenon atras do portal (z = -35 -> y = 35)
    box(bm_m, (0, 35.5, 0.45), (18.4, 8.6, 0.9))
    box(bm_m, (0, 35.5, 1.15), (17.2, 7.6, 0.5))
    box(bm_m, (0, 35.5, 1.65), (16.2, 6.8, 0.5))
    for i in range(6):
        x = -6.8 + i * 2.72
        fluted_pillar_bm(bm_m, (x, 32.8, 1.9), 0.52, 0.44, 6.6, flutes=12)
        box(bm_m, (x, 32.8, 8.7), (1.28, 1.28, 0.42))
        fluted_pillar_bm(bm_m, (x, 38.2, 1.9), 0.52, 0.44, 6.6, flutes=12)
    # Arquitrave + friso
    box(bm_m, (0, 35.5, 9.45), (16.8, 7.2, 1.1))
    # Colunata classica flanqueando a avenida central
    for s in (-1, 1):
        for y in (-11.0, -3.5, 4.0, 12.5, 21.5):
            x = s * 10.6
            box(bm_m, (x, y, 0.3), (1.35, 1.35, 0.6))
            fluted_pillar_bm(bm_m, (x, y, 0.6), 0.44, 0.38, 5.4, flutes=12)
            box(bm_m, (x, y, 6.2), (1.18, 1.18, 0.38))
        # Entablamento lateral ligando 3 colunas
        box(bm_m, (s * 10.6, -3.5, 6.75), (1.3, 16.5, 0.72))
    # Arco do Triunfo / Rotunda Oeste
    arch_bm(bm_m, (-14.5, 5.0, 0.0), 4.0, 6.4, 1.0, 1.8, segs=12)
    finish_bm('Classical_MarbleTemple', bm_m, marble, tile=2.2)

    bm_r = bmesh.new()
    roof_gable_bm(bm_r, (0, 35.5, 10.0), 17.6, 8.0, 2.8)
    finish_bm('Classical_PedimentRoof', bm_r, terracotta, tile=2.0)

    bm_g = bmesh.new()
    cyl(bm_g, (0, 32.1, 11.4), 0.65, 0.65, 0.25, segs=16, rot=(math.pi * 0.5, 0, 0))
    for s in (-1, 1):
        cyl(bm_g, (s * 8.4, 32.2, 10.3), 0.32, 0.14, 0.85, segs=10)
    finish_bm('Classical_BronzeEmblems', bm_g, gold, tile=1.0)
    export_kit('classical_monument.glb')


# ============================================================================ 5. SAVANNA MONOLITH (Savana / Quenia / Australia)

def build_savanna_monolith():
    cc.clear_scene()
    rock = cc.cc0_mat('Savanna_UluruSandstone', 'red_sandstone_wall', (1.28, 0.76, 0.48), 1.12, sat=1.18)
    wood = cc.cc0_mat('Savanna_CarvedTotem', 'wood_trunk_wall', (0.98, 0.78, 0.56), 1.06)
    ochre = cc.pbr('Savanna_SunOchreEmblem', base=(1.0, 0.74, 0.24, 1), rough=0.35, emit=(1.0, 0.58, 0.12, 1), emit_str=0.85)

    bm_r = bmesh.new()
    # Grande Arco Monolito tipo Uluru/Kopje atras do portal (z = -36 -> y = 36)
    box(bm_r, (-8.8, 36.0, 4.2), (6.8, 5.4, 8.4), rot_z=0.14)
    box(bm_r, (8.8, 36.0, 4.4), (7.2, 5.6, 8.8), rot_z=-0.12)
    box(bm_r, (0.0, 36.2, 9.2), (17.5, 4.8, 3.2))
    box(bm_r, (0.0, 36.4, 11.4), (12.8, 3.6, 1.8))
    # Pedras esculpidas / kopjes flanqueando
    for px, py, sx, sy, sz, rz in [(-15.5, 5.5, 5.2, 4.4, 4.6, 0.3), (16.5, -2.5, 5.6, 4.2, 4.2, -0.4),
                                    (-16.0, -10.5, 4.5, 3.8, 3.4, 0.5), (16.2, 14.0, 4.8, 4.0, 3.8, -0.2)]:
        box(bm_r, (px, py, sz * 0.45), (sx, sy, sz), rot_z=rz)
    ob_r = finish_bm('Savanna_SandstoneArch', bm_r, rock, tile=2.8, smooth=True)
    cc.remesh(ob_r, voxel=0.22)
    cc.displace(ob_r, strength=0.45, scale=1.4, kind='CLOUDS')
    cc.decimate(ob_r, target_faces=7500)
    cc.shade_smooth(ob_r)
    cc.triplanar_uv(ob_r, tile=2.6)

    bm_w = bmesh.new()
    # Totens tribais esculpidos ladeando a rota
    for s in (-1, 1):
        for y in (-10.5, 2.5, 14.5):
            x = s * 9.8
            cyl(bm_w, (x, y, 2.1), 0.42, 0.34, 4.2, segs=10)
            box(bm_w, (x, y, 3.5), (1.35, 0.42, 0.55), rot_z=s * 0.2)
    finish_bm('Savanna_TribalTotems', bm_w, wood, tile=1.2)

    bm_o = bmesh.new()
    for s in (-1, 1):
        for y in (-10.5, 2.5, 14.5):
            cyl(bm_o, (s * 9.8, y, 4.4), 0.32, 0.12, 0.55, segs=8)
    finish_bm('Savanna_SunCrowns', bm_o, ochre, tile=1.0)
    export_kit('savanna_monolith.glb')


# ============================================================================ 6. INDIA LOTUS TEMPLE (Templos da India)

def build_india_lotus_temple():
    cc.clear_scene()
    red = cc.cc0_mat('India_RedSandstone', 'red_sandstone_wall', (1.18, 0.78, 0.62), 1.08, sat=1.15)
    marble = cc.cc0_mat('India_WhiteMarble', 'marble_01', (1.04, 1.01, 0.96), 1.08, rough=0.26)
    gold = cc.pbr('India_BrassGold', base=(1.0, 0.78, 0.28, 1), rough=0.22, met=0.9, emit=(0.8, 0.52, 0.1, 1), emit_str=0.25)

    bm_r = bmesh.new()
    # Base escalonada Mandapa + Torana monumental
    box(bm_r, (0, 35.5, 0.75), (18.5, 9.2, 1.5))
    box(bm_r, (0, 35.5, 1.85), (15.6, 7.6, 0.8))
    arch_bm(bm_r, (0, 31.8, 2.2), 5.2, 7.2, 1.05, 1.4, segs=12, pointed=True)
    # 4 minaretes / chhatris laterais
    for s in (-1, 1):
        cyl(bm_r, (s * 7.8, 35.5, 5.2), 1.25, 1.0, 6.8, segs=12)
        for y in (-10.5, 2.0, 14.0):
            x = s * 10.4
            box(bm_r, (x, y, 0.4), (1.5, 1.5, 0.8))
            cyl(bm_r, (x, y, 2.8), 0.45, 0.36, 4.0, segs=10)
            box(bm_r, (x, y, 5.0), (1.6, 1.6, 0.45))
    # Arco Torana de boas-vindas no corredor (z = -6 -> y = +6)
    arch_bm(bm_r, (0, -6.5, 0.0), 8.2, 7.6, 0.9, 1.2, segs=12, pointed=True)
    finish_bm('India_RedSandstoneBase', bm_r, red, tile=2.2)

    bm_m = bmesh.new()
    # Grande Cupula de Lotus em Marmore Branco + 2 cupulas secundarias
    box(bm_m, (0, 35.8, 4.8), (9.2, 6.8, 5.2))
    dome_bm(bm_m, (0, 35.8, 7.4), 4.6, 5.8, segs=16, rings=8, lotus=True)
    for s in (-1, 1):
        dome_bm(bm_m, (s * 7.8, 35.5, 8.6), 1.65, 2.4, segs=12, rings=6, lotus=True)
        for y in (-10.5, 2.0, 14.0):
            dome_bm(bm_m, (s * 10.4, y, 5.2), 0.92, 1.35, segs=10, rings=5, lotus=True)
    finish_bm('India_LotusDomes', bm_m, marble, tile=2.0, smooth=True)

    bm_g = bmesh.new()
    cyl(bm_g, (0, 35.8, 14.2), 0.32, 0.05, 2.2, segs=10)
    for s in (-1, 1):
        cyl(bm_g, (s * 7.8, 35.5, 11.5), 0.18, 0.04, 1.2, segs=8)
    finish_bm('India_GoldenKalasha', bm_g, gold, tile=1.0)
    export_kit('india_lotus_temple.glb')


# ============================================================================ 7. CHINA GREAT WALL (Muralhas da China)

def build_china_great_wall():
    cc.clear_scene()
    wall = cc.cc0_mat('China_FortressStone', 'stone_block_wall', (0.96, 0.94, 0.90), 1.06, sat=0.55)
    roof = cc.cc0_mat('China_SlateRoof', 'grey_roof_tiles', (0.72, 0.78, 0.86), 1.05)
    lacquer = cc.pbr('China_ImperialLacquer', base=(0.74, 0.12, 0.10, 1), rough=0.28, met=0.12)
    gold = cc.pbr('China_ImperialGold', base=(0.98, 0.78, 0.28, 1), rough=0.24, met=0.88)

    bm_w = bmesh.new()
    # Grande Torre-Fortaleza da Muralha atras do portal (z = -35 -> y = 35)
    box(bm_w, (0, 35.8, 3.2), (11.5, 7.6, 6.4))
    # Alas da Muralha com ameias (crenelations) serpenteando pelos dois lados
    for s in (-1, 1):
        box(bm_w, (s * 13.5, 34.5, 2.4), (16.0, 3.2, 4.8), rot_z=-s * 0.18)
        for k in range(7):
            cx = s * (7.2 + k * 2.1)
            box(bm_w, (cx, 33.2 - k * 0.35, 5.2), (1.15, 0.55, 0.9))
        # Muros baixos com ameias ladeando o vale
        for y in (-9.0, 5.0, 19.0):
            box(bm_w, (s * 13.2, y, 1.5), (2.2, 8.8, 3.0))
            for dy in (-3.0, 0.0, 3.0):
                box(bm_w, (s * 12.2, y + dy, 3.35), (0.45, 1.4, 0.8))
    finish_bm('China_GreatWallStone', bm_w, wall, tile=2.4)

    bm_l = bmesh.new()
    # Pavilhao imperial vermelho sobre a torre + Portal Paifang na entrada
    for s in (-1, 1):
        for sx in (-3.8, -1.6, 1.6, 3.8):
            cyl(bm_l, (sx, 33.0, 8.2), 0.28, 0.24, 3.6, segs=10)
            cyl(bm_l, (sx, 38.4, 8.2), 0.28, 0.24, 3.6, segs=10)
        # Paifang de boas-vindas (y = -8 -> z = +8)
        cyl(bm_l, (s * 4.4, -8.0, 3.4), 0.34, 0.28, 6.8, segs=10)
        cyl(bm_l, (s * 6.8, -8.0, 2.6), 0.28, 0.24, 5.2, segs=10)
    box(bm_l, (0, -8.0, 6.2), (9.8, 0.55, 0.72))
    box(bm_l, (0, -8.0, 4.8), (14.4, 0.45, 0.55))
    finish_bm('China_LacquerPillars', bm_l, lacquer, tile=1.2)

    bm_r = bmesh.new()
    roof_gable_bm(bm_r, (0, 35.7, 9.9), 12.8, 8.4, 2.8)
    roof_gable_bm(bm_r, (0, 35.7, 12.2), 8.2, 5.6, 2.2)
    roof_gable_bm(bm_r, (0, -8.0, 6.6), 10.6, 2.1, 1.45)
    for s in (-1, 1):
        roof_gable_bm(bm_r, (s * 5.6, -8.0, 5.1), 3.6, 1.7, 1.0)
    finish_bm('China_CurvedRoofs', bm_r, roof, tile=1.8)

    bm_g = bmesh.new()
    box(bm_g, (0, -8.0, 5.5), (3.2, 0.62, 0.95))
    box(bm_g, (0, 35.7, 14.5), (4.2, 0.45, 0.45))
    finish_bm('China_GoldPlaque', bm_g, gold, tile=1.0)
    export_kit('china_great_wall.glb')


# ============================================================================ 8. MOROCCO KASBAH (Desertos de Marrocos)

def build_morocco_kasbah():
    cc.clear_scene()
    clay = cc.cc0_mat('Morocco_KasbahClay', 'patterned_clay_plaster', (1.22, 0.84, 0.62), 1.12, sat=1.12)
    zellige = cc.cc0_mat('Morocco_ZelligeTile', 'marble_mosaic_tiles', (0.72, 1.02, 1.18), 1.08, sat=1.15)
    brass = cc.pbr('Morocco_BrassLantern', base=(0.95, 0.72, 0.28, 1), rough=0.25, met=0.85, emit=(1.0, 0.68, 0.22, 1), emit_str=1.2)

    bm_c = bmesh.new()
    # Grande Kasbah de barro terracota atras do portal com 4 torres de canto e ameias
    box(bm_c, (0, 35.8, 3.8), (15.5, 6.4, 7.6))
    arch_bm(bm_c, (0, 32.4, 0.0), 4.6, 6.6, 1.0, 1.4, segs=12, pointed=True)
    for s in (-1, 1):
        box(bm_c, (s * 8.2, 35.6, 5.2), (3.8, 4.2, 10.4))
        for dx in (-1.3, 0.0, 1.3):
            for dy in (-1.5, 1.5):
                box(bm_c, (s * 8.2 + dx, 35.6 + dy, 10.85), (0.65, 0.55, 0.9))
        # Arcadas Mouriscas do Souk ladeando o corredor
        for y in (-9.5, 3.5, 15.5):
            arch_bm(bm_c, (s * 11.8, y, 0.0), 3.6, 5.2, 0.8, 1.6, segs=10, pointed=True)
    finish_bm('Morocco_KasbahWalls', bm_c, clay, tile=2.4)

    bm_z = bmesh.new()
    dome_bm(bm_z, (0, 35.8, 7.6), 3.4, 3.8, segs=14, rings=6)
    box(bm_z, (0, 32.2, 6.8), (6.4, 0.5, 1.1))
    finish_bm('Morocco_ZelligeDome', bm_z, zellige, tile=1.4, smooth=True)

    bm_b = bmesh.new()
    for s in (-1, 1):
        for y in (-9.5, 3.5, 15.5):
            cyl(bm_b, (s * 11.8, y, 4.2), 0.28, 0.14, 0.72, segs=8)
    cyl(bm_b, (0, 35.8, 11.9), 0.22, 0.04, 1.4, segs=8)
    finish_bm('Morocco_Lanterns', bm_b, brass, tile=1.0)
    export_kit('morocco_kasbah.glb')


# ============================================================================ 9. PERU MACHU TERRACE (Trilhas do Peru)

def build_peru_machu_terrace():
    cc.clear_scene()
    inca = cc.cc0_mat('Peru_IncaGranite', 'stacked_stone_wall', (0.94, 0.92, 0.86), 1.1, sat=0.72)
    thatch = cc.cc0_mat('Peru_AndeanThatch', 'withered_grass', (1.12, 0.96, 0.68), 1.08)
    gold = cc.pbr('Peru_IntiGold', base=(1.0, 0.80, 0.24, 1), rough=0.22, met=0.92, emit=(1.0, 0.68, 0.12, 1), emit_str=0.85)

    bm_i = bmesh.new()
    # Terraços agricolas Incas (andenes) escalonados atras do portal + Portal Trapezoidal do Sol
    for k in range(4):
        box(bm_i, (0, 33.5 + k * 1.9, 0.6 + k * 1.15), (22.0 - k * 2.2, 2.2, 1.2 + k * 2.3))
    # Santuario Intihuatana no topo dos terracos
    box(bm_i, (-4.2, 37.5, 6.8), (3.8, 3.6, 4.2))
    box(bm_i, (4.2, 37.5, 6.8), (3.8, 3.6, 4.2))
    box(bm_i, (0.0, 37.2, 6.2), (2.4, 2.4, 1.4))
    cyl(bm_i, (0.0, 37.2, 7.6), 0.45, 0.28, 1.8, segs=6)
    # Terraços laterais + Portal Inca trapezoidal no corredor
    for s in (-1, 1):
        for y in (-8.5, 4.0, 16.5):
            box(bm_i, (s * 13.5, y, 1.1), (4.6, 7.4, 2.2))
            box(bm_i, (s * 15.8, y, 2.3), (3.4, 6.2, 2.4))
        box(bm_i, (s * 3.8, -6.0, 2.4), (1.35, 1.35, 4.8), rot_z=0.0)
    box(bm_i, (0, -6.0, 5.1), (9.6, 1.5, 1.1))
    finish_bm('Peru_IncaStonework', bm_i, inca, tile=2.0)

    bm_t = bmesh.new()
    roof_gable_bm(bm_t, (-4.2, 37.5, 8.9), 4.6, 4.6, 2.0)
    roof_gable_bm(bm_t, (4.2, 37.5, 8.9), 4.6, 4.6, 2.0)
    finish_bm('Peru_ThatchRoofs', bm_t, thatch, tile=1.4)

    bm_g = bmesh.new()
    cyl(bm_g, (0, -5.2, 5.1), 0.72, 0.72, 0.22, segs=16, rot=(math.pi * 0.5, 0, 0))
    cyl(bm_g, (0, 37.2, 8.7), 0.45, 0.45, 0.16, segs=16, rot=(math.pi * 0.5, 0, 0))
    finish_bm('Peru_IntiSunDiscs', bm_g, gold, tile=1.0)
    export_kit('peru_machu_terrace.glb')


# ============================================================================ 10. NORDIC FJORD HALL (Fiordes da Noruega)

def build_nordic_fjord_hall():
    cc.clear_scene()
    timber = cc.cc0_mat('Nordic_DarkTimber', 'wood_trunk_wall', (0.68, 0.54, 0.44), 0.95)
    slate = cc.cc0_mat('Nordic_SlateShingles', 'roof_slates_02', (0.52, 0.62, 0.74), 1.0)
    rune_stone = cc.cc0_mat('Nordic_Runestone', 'rock_wall_10', (0.82, 0.88, 0.96), 1.05, sat=0.4)
    aurora = cc.pbr('Nordic_RuneGlow', base=(0.45, 1.0, 0.85, 1), rough=0.15, emit=(0.18, 0.95, 0.72, 1), emit_str=2.2)

    bm_t = bmesh.new()
    # Grande Stave Church / Salao Nordico escalonado atras do portal
    box(bm_t, (0, 35.8, 2.2), (11.2, 7.6, 4.4))
    box(bm_t, (0, 35.8, 5.8), (7.6, 5.4, 3.2))
    box(bm_t, (0, 35.8, 8.8), (4.2, 3.4, 2.8))
    # Portico de madeira entalhada na frente
    for s in (-1, 1):
        cyl(bm_t, (s * 4.4, -7.0, 2.8), 0.36, 0.3, 5.6, segs=10)
    box(bm_t, (0, -7.0, 5.6), (9.8, 0.75, 0.8))
    finish_bm('Nordic_StaveTimber', bm_t, timber, tile=1.8)

    bm_s = bmesh.new()
    roof_gable_bm(bm_s, (0, 35.8, 4.4), 12.6, 8.8, 2.6)
    roof_gable_bm(bm_s, (0, 35.8, 7.4), 8.8, 6.4, 2.4)
    roof_gable_bm(bm_s, (0, 35.8, 10.2), 5.2, 4.2, 3.2)
    roof_gable_bm(bm_s, (0, -7.0, 6.0), 10.8, 2.2, 1.8)
    finish_bm('Nordic_SteepRoofs', bm_s, slate, tile=1.6)

    bm_r = bmesh.new()
    # Pedras Runicas monumentais ladeando o fiorde
    for s in (-1, 1):
        for y in (-11.0, 1.0, 14.0):
            box(bm_r, (s * 10.2, y, 1.9), (1.35, 0.65, 3.8), rot_z=s * 0.22)
    finish_bm('Nordic_Runestones', bm_r, rune_stone, tile=1.5)

    bm_a = bmesh.new()
    for s in (-1, 1):
        for y in (-11.0, 1.0, 14.0):
            box(bm_a, (s * 9.55, y, 2.1), (0.14, 0.32, 2.0), rot_z=s * 0.22)
    cyl(bm_a, (0, 35.8, 13.8), 0.2, 0.05, 1.2, segs=6)
    finish_bm('Nordic_AuroraRunes', bm_a, aurora, tile=1.0)
    export_kit('nordic_fjord_hall.glb')


# ============================================================================ 11. THAILAND WAT TEMPLE (Templos da Tailandia)

def build_thailand_wat_temple():
    cc.clear_scene()
    stucco = cc.cc0_mat('Thai_WhiteStucco', 'white_plaster_02', (1.03, 1.02, 0.99), 1.06)
    roof = cc.cc0_mat('Thai_CrimsonRoof', 'red_slate_roof_tiles_01', (1.18, 0.44, 0.32), 1.12, sat=1.3)
    gold = cc.pbr('Thai_TempleGold', base=(1.0, 0.80, 0.26, 1), rough=0.18, met=0.92, emit=(0.85, 0.58, 0.1, 1), emit_str=0.35)

    bm_w = bmesh.new()
    # Grande Templo Wat com base branca + colunas brancas
    box(bm_w, (0, 35.8, 0.9), (17.5, 9.0, 1.8))
    box(bm_w, (0, 35.8, 4.2), (11.8, 6.8, 4.8))
    for s in (-1, 1):
        for y in (-10.5, 2.0, 14.0):
            x = s * 10.4
            box(bm_w, (x, y, 0.45), (1.6, 1.6, 0.9))
            cyl(bm_w, (x, y, 2.9), 0.38, 0.3, 4.0, segs=12)
    finish_bm('Thai_WhiteTemple', bm_w, stucco, tile=2.2)

    bm_r = bmesh.new()
    # Telhados escalonados triplos tipicos dos Wat tailandeses
    roof_gable_bm(bm_r, (0, 35.8, 6.6), 14.2, 8.6, 2.4)
    roof_gable_bm(bm_r, (0, 35.8, 8.4), 10.8, 6.8, 2.4)
    roof_gable_bm(bm_r, (0, 35.8, 10.2), 7.4, 5.2, 2.2)
    finish_bm('Thai_TieredRoofs', bm_r, roof, tile=1.8)

    bm_g = bmesh.new()
    # 2 Estupas Chedi douradas em sino + pinaculos Chofah
    for s in (-1, 1):
        cx = s * 7.8
        cyl(bm_g, (cx, 35.2, 2.6), 1.85, 1.45, 1.8, segs=16)
        dome_bm(bm_g, (cx, 35.2, 3.5), 1.45, 2.6, segs=16, rings=7)
        cyl(bm_g, (cx, 35.2, 8.2), 0.72, 0.08, 4.6, segs=12)
        for y in (-10.5, 2.0, 14.0):
            cyl(bm_g, (s * 10.4, y, 5.6), 0.65, 0.08, 1.6, segs=10)
    # Pinaculo dourado central
    cyl(bm_g, (0, 33.2, 13.0), 0.25, 0.04, 2.0, segs=8)
    finish_bm('Thai_GoldenChedis', bm_g, gold, tile=1.0, smooth=True)
    export_kit('thailand_wat_temple.glb')


# ============================================================================ MODULAR FLORA & ROCK PROPS

def import_cc0_prop(slug, out_name, scale=1.0, tint_top_snow=False, target_faces=6500):
    cc.clear_scene()
    mdir = CC0_MOD / slug
    gltf_files = list(mdir.glob('*.gltf')) + list(mdir.glob('*.glb'))
    if not gltf_files:
        print(f'[WARN] Missing CC0 model {slug}')
        return
    bpy.ops.import_scene.gltf(filepath=str(gltf_files[0]))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in meshes:
        o.scale = Vector((scale, scale, scale))
    bpy.context.view_layer.update()
    # Decimate lightly if very heavy so instancing stays blazing fast
    total_f = sum(len(o.data.polygons) for o in meshes)
    if total_f > target_faces:
        ratio = max(0.08, target_faces / total_f)
        for o in meshes:
            if len(o.data.polygons) > 600:
                m = o.modifiers.new('Dec', 'DECIMATE')
                m.ratio = ratio
                cc.apply_mod(o, m)
    if tint_top_snow:
        snow = cc.cc0_mat('Prop_SnowDust', 'snow_02', (0.96, 0.99, 1.0), 1.12)
        for o in meshes:
            cc.assign_material_by_normal(o, snow, threshold=0.45)
    export_kit(out_name)


def build_baobab_tree():
    cc.clear_scene()
    rng = random.Random(77)
    bark = cc.cc0_mat('Baobab_Bark', 'japanese_cedar_bark', (1.12, 0.90, 0.72), 1.15, sat=0.7)
    leaf = cc.cc0_mat('Baobab_Canopy', 'sparse_grass', (0.92, 1.08, 0.56), 1.05, sat=1.15)
    # Tronco largo caracteristico de baoba + galhos em coroa
    E = cc.capsule_chain([(0, 0, 0.1), (0, 0, 1.4), (0, 0, 2.8), (0, 0, 4.1)], [1.15, 0.95, 0.88, 0.72], step=0.3)
    for k in range(6):
        a = k / 6 * TAU + 0.2
        E += cc.capsule_chain([(0, 0, 3.9), (math.cos(a) * 1.4, math.sin(a) * 1.4, 5.1),
                               (math.cos(a) * 2.5, math.sin(a) * 2.5, 5.8)], [0.46, 0.30, 0.16], step=0.32)
    trunk = cc.organic_body('Baobab_Trunk', E, bark, voxel=0.14, disp=(0.06, 0.5, 'CLOUDS'), faces=3200, tile=1.2, res=0.18, smooth_iters=1)
    canopy = []
    for k in range(14):
        a = k / 14 * TAU
        r = rng.uniform(0.6, 2.8)
        z = rng.uniform(5.7, 6.6)
        canopy.append(cc.ico_obj(f'Can{k}', (math.cos(a) * r, math.sin(a) * r, z), rng.uniform(0.95, 1.45), leaf, subdiv=2, scale=(1.35, 1.35, 0.42)))
    can_ob = cc.join(canopy, 'Baobab_CanopyMesh')
    cc.triplanar_uv(can_ob, 1.5)
    export_kit('l25_baobab_tree.glb')


def build_cypress_tree():
    cc.clear_scene()
    bark = cc.cc0_mat('Cypress_Bark', 'japanese_cedar_bark', (0.85, 0.72, 0.58), 1.0)
    leaf = cc.cc0_mat('Cypress_Foliage', 'forest_ground_04', (0.58, 0.95, 0.52), 0.95, sat=1.15)
    bm_t = bmesh.new()
    cyl(bm_t, (0, 0, 1.0), 0.24, 0.16, 2.0, segs=8)
    finish_bm('Cypress_Trunk', bm_t, bark, tile=1.0)
    fol = []
    for k in range(9):
        t = k / 8.0
        z = 1.6 + t * 5.8
        r = 1.05 * math.sin(math.pow(t, 0.72) * math.pi * 0.88 + 0.18)
        fol.append(cc.ico_obj(f'Cyp{k}', (math.sin(k * 2.1) * 0.08, math.cos(k * 1.7) * 0.08, z), max(0.28, r), leaf, subdiv=2, scale=(0.82, 0.82, 1.35)))
    fol_ob = cc.join(fol, 'Cypress_FoliageMesh')
    cc.triplanar_uv(fol_ob, 1.2)
    export_kit('l25_cypress_tree.glb')


def build_coral_cluster():
    cc.clear_scene()
    rng = random.Random(88)
    pink = cc.cc0_mat('CoralProp_Pink', 'coral_gravel', (1.28, 0.52, 0.68), 1.15, sat=1.3)
    teal = cc.pbr('CoralProp_BioTeal', base=(0.24, 0.92, 0.90, 1), rough=0.35, emit=(0.12, 0.82, 0.88, 1), emit_str=0.85)
    gold = cc.cc0_mat('CoralProp_BrainGold', 'coral_gravel', (1.18, 0.92, 0.42), 1.1, sat=1.25)
    parts = []
    for k in range(7):
        a = k / 7 * TAU
        r = rng.uniform(0.15, 0.65)
        b0 = Vector((math.cos(a) * r, math.sin(a) * r, 0.0))
        b1 = b0 + Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, rng.uniform(0.7, 1.3)))
        b2 = b1 + Vector((math.cos(a + 0.4) * 0.3, math.sin(a + 0.4) * 0.3, rng.uniform(0.45, 0.8)))
        parts.append(cc.tube_obj(f'CBr{k}', [tuple(b0), tuple(b1), tuple(b2)], [0.14, 0.10, 0.04], pink if k % 2 else teal, seg=6))
    parts.append(cc.ico_obj('BrainBase', (0, 0, 0.35), 0.72, gold, subdiv=2, scale=(1.2, 1.0, 0.65)))
    ob = cc.join(parts, 'Coral_Cluster')
    cc.triplanar_uv(ob, 0.8)
    export_kit('l25_coral_cluster.glb')


def build_kelp_frond():
    cc.clear_scene()
    kelp = cc.pbr('Kelp_Seaweed', base=(0.14, 0.62, 0.48, 1), rough=0.45, emit=(0.05, 0.28, 0.24, 1), emit_str=0.25)
    parts = []
    for k in range(5):
        a = k / 5 * TAU
        ox, oy = math.cos(a) * 0.28, math.sin(a) * 0.28
        h = 3.2 + (k % 3) * 0.85
        pts = [(ox, oy, 0.0), (ox + math.cos(a) * 0.25, oy + math.sin(a) * 0.25, h * 0.33),
               (ox - math.cos(a) * 0.2, oy - math.sin(a) * 0.2, h * 0.68), (ox + math.cos(a) * 0.18, oy, h)]
        parts.append(cc.tube_obj(f'Kelp{k}', pts, [0.10, 0.09, 0.06, 0.02], kelp, seg=6))
    cc.join(parts, 'Kelp_FrondCluster')
    export_kit('l25_kelp_frond.glb')


def build_ice_spire():
    cc.clear_scene()
    ice = cc.pbr('Glacier_IceCrystal', base=(0.64, 0.92, 1.0, 1), rough=0.08, met=0.06, emit=(0.22, 0.76, 1.0, 1), emit_str=0.55)
    parts = [
        cc.crystal_obj('IceMain', (0, 0, 2.2), 0.68, 0.62, 2.4, ice, rot=(0.06, -0.04, 0.2)),
        cc.crystal_obj('IceSide1', (0.65, 0.2, 1.3), 0.42, 0.38, 1.45, ice, rot=(0.12, -0.25, 0.9)),
        cc.crystal_obj('IceSide2', (-0.58, -0.25, 1.15), 0.38, 0.35, 1.25, ice, rot=(-0.15, 0.28, 1.6)),
    ]
    cc.join(parts, 'Glacier_IceCluster')
    export_kit('l25_ice_spire.glb')


def build_all():
    # 11 kits arquitetonicos
    build_ocean_ruins()
    build_lunar_outpost()
    build_alpine_peak()
    build_classical_monument()
    build_savanna_monolith()
    build_india_lotus_temple()
    build_china_great_wall()
    build_morocco_kasbah()
    build_peru_machu_terrace()
    build_nordic_fjord_hall()
    build_thailand_wat_temple()
    # 8 props modulares botanicos / rochosos (CC0 + esculpidos)
    import_cc0_prop('fir_sapling_medium', 'l25_pine_tree.glb', scale=1.55, tint_top_snow=False, target_faces=5000)
    import_cc0_prop('fir_sapling_medium', 'l25_snow_pine.glb', scale=1.55, tint_top_snow=True, target_faces=5000)
    import_cc0_prop('moon_rock_01', 'l25_lunar_rock.glb', scale=1.35, tint_top_snow=False, target_faces=3500)
    import_cc0_prop('namaqualand_boulder_02', 'l25_red_mesa_rock.glb', scale=1.15, tint_top_snow=False, target_faces=3500)
    build_baobab_tree()
    build_cypress_tree()
    build_coral_cluster()
    build_kelp_frond()
    build_ice_spire()


if __name__ == '__main__':
    build_all()
