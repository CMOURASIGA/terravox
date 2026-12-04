#!/usr/bin/env python3
"""Guardioes tematicos dos Niveis 6 a 10 (OS-TVX-004 Fase 2).

Gera 4 novos Guardioes PBR distintos em public/assets/v3/guardians/ (contrato de 14 clipes):
- guardian-magma.glb     Tita de Magma / Obsidiana (vulcanico com fissuras de lava)   -> Indonesia, Islandia, Havai
- guardian-phoenix.glb   Espirito Alado / Fenix Solar (asas esculpidas, sem corpo humano) -> Franca, Turquia, Holanda, Argentina, Chile
- guardian-turtle.glb    Colosso Tartaruga-Ilha (casco vulcanico/musgo + nadadeiras)  -> Galapagos, Nova Zelandia, Portugal, Vietna
- guardian-archon.glb    Arconte Supremo do Templo Final do Saber (6 asas prismáticas + anéis do saber) -> Templo do Saber, EUA, Coreia, Estacao Lunar
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creature_common as cc  # noqa: E402

TAU = math.tau
OUT = cc.ROOT / 'public/assets/v3/guardians'


def finish(name, arm, mapper):
    cc.bake_clips(arm, mapper)
    tris, mn, mx = cc.stats()
    path = OUT / f'guardian-{name}.glb'
    cc.export_glb(path)
    print(f'[L610-GD] {name}: {path.stat().st_size/1024:.0f} KB · {tris} tris · bbox {mn} -> {mx}')


# ============================================================================ 1. MAGMA TITAN

def magma_mapper(p, c, t, name):
    g = math.sin(c['gait'] * TAU) * c['gaitAmp']
    p.move('root', 0, 0, c['bob'] - 0.30 * c['crouch'] - c['sink'])
    p.rot('hips', c['lean'] * 0.35, c['tilt'], c['twist'] * 0.4)
    p.rot('chest', c['lean'] * 0.55 + 0.12 * c['crouch'], c['tilt'] * 0.35, c['twist'] + 0.25 * c['strike'])
    p.rot('head', c['nod'], 0, c['look'])
    for side, sgn in (('l', 1), ('r', -1)):
        raise_ = c['armL'] if side == 'l' else c['armR']
        swing = -0.32 * g * sgn
        p.rot(f'upperarm_{side}', -raise_ * 0.92 - c['guard'] * 0.65 + swing, -sgn * c['spread'] * 0.5, (0.5 * c['strike'] * -sgn if side == 'r' else 0.0))
        p.rot(f'forearm_{side}', -(raise_ * 0.35 + c['guard'] * 0.8), 0, 0)
        p.rot(f'thigh_{side}', 0.4 * g * sgn - 0.5 * c['crouch'], 0, 0)
        p.rot(f'shin_{side}', 0.28 * max(0.0, g * sgn) + 0.7 * c['crouch'], 0, 0)


def build_magma():
    cc.clear_scene()
    rng = random.Random(61)
    basalt = cc.cc0_mat('Magma_ObsidianBasalt', 'rock_face', (0.24, 0.20, 0.22), 0.72, sat=0.25, rough=0.82)
    crust = cc.pbr('Magma_LavaCrust', base=(0.98, 0.34, 0.06, 1), rough=0.35, emit=(1.0, 0.32, 0.04, 1), emit_str=2.2)
    obsidian = cc.pbr('Magma_ObsidianSpire', base=(0.06, 0.05, 0.08, 1), rough=0.14, met=0.35)
    heart_mat = cc.pbr('Magma_HeartCore', base=(1.0, 0.72, 0.22, 1), rough=0.08, emit=(1.0, 0.48, 0.08, 1), emit_str=3.0)
    mask_mat = cc.pbr('Magma_MaskEyes', base=(1.0, 0.86, 0.38, 1), rough=0.1, emit=(1.0, 0.65, 0.14, 1), emit_str=3.6)

    E = [
        {'type': 'ELLIPSOID', 'co': (0, 0.25, 1.3), 'radius': 0.65, 'size': (1.2, 0.95, 0.85)},
        {'type': 'ELLIPSOID', 'co': (0, -0.05, 2.0), 'radius': 0.92, 'size': (1.35, 1.05, 1.05)},
        {'type': 'ELLIPSOID', 'co': (0, -0.25, 2.68), 'radius': 0.96, 'size': (1.52, 1.0, 0.92)},
        {'type': 'ELLIPSOID', 'co': (0, -0.95, 2.72), 'radius': 0.44, 'size': (1.1, 1.0, 0.95)},
    ]
    for s in (1, -1):
        E.append({'type': 'BALL', 'co': (s * 1.1, -0.15, 2.88), 'radius': 0.66})
        E += cc.capsule_chain([(s * 1.38, -0.22, 2.65), (s * 1.68, -0.68, 1.65), (s * 1.60, -1.02, 0.65)], [0.56, 0.48, 0.54])
        E += cc.capsule_chain([(s * 0.58, 0.32, 1.18), (s * 0.74, 0.18, 0.62), (s * 0.76, 0.26, 0.18)], [0.46, 0.40, 0.38])
    body = cc.organic_body('Magma_Body', E, basalt, voxel=0.048, disp=(0.18, 0.38, 'VORONOI'), faces=13500, tile=1.2, res=0.075, smooth_iters=1)

    # Coroa de caldera vulcanica + espinhos de obsidiana + fissuras de lava incandescente
    spires = []
    for k in range(10):
        a = k / 10 * TAU
        r = 0.65 + (k % 2) * 0.25
        spires.append(cc.crystal_obj(f'Obs{k}', (math.cos(a) * r, 0.22 + math.sin(a) * 0.45, 3.35 + rng.uniform(0.1, 0.45)),
                                     0.16, 0.14, rng.uniform(0.45, 0.82), obsidian, rot=(0.22, -math.cos(a) * 0.45, a)))
    for s in (1, -1):
        spires.append(cc.ico_obj(f'LavaFist{s}', (s * 1.60, -1.06, 0.55), 0.46, crust, subdiv=2))
        spires.append(cc.crystal_obj(f'LavaSh{s}', (s * 1.15, -0.15, 3.25), 0.18, 0.15, 0.55, crust, rot=(0.1, -s * 0.4, 0)))
    crown = cc.join(spires, 'Magma_ObsidianCrown')

    heart = cc.join([
        cc.crystal_obj('MagmaCore', (0, -1.02, 2.02), 0.28, 0.18, 0.36, heart_mat),
        cc.torus_obj('CalderaRim', (0, 0.22, 3.22), 0.58, 0.10, crust, major=24, minor=6),
    ], 'Magma_HeartCaldera')
    mask = cc.join([
        cc.ico_obj('EyeL', (0.20, -1.36, 2.82), 0.08, mask_mat),
        cc.ico_obj('EyeR', (-0.20, -1.36, 2.82), 0.08, mask_mat),
        cc.ico_obj('JawGlow', (0, -1.34, 2.52), 0.09, mask_mat, scale=(2.2, 0.5, 0.4)),
    ], 'Magma_MaskEyes')

    specs = [('root', (0, 0, 0), (0, 0, 0.6), None), ('hips', (0, 0.25, 1.15), (0, 0.05, 1.9), 'root'),
             ('chest', (0, 0.05, 1.9), (0, -0.3, 2.85), 'hips'), ('head', (0, -0.75, 2.68), (0, -1.3, 2.8), 'chest')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'upperarm_{side}', (s * 1.38, -0.22, 2.65), (s * 1.68, -0.68, 1.65), 'chest'),
                  (f'forearm_{side}', (s * 1.68, -0.68, 1.65), (s * 1.60, -1.02, 0.2), f'upperarm_{side}'),
                  (f'thigh_{side}', (s * 0.58, 0.32, 1.18), (s * 0.74, 0.18, 0.62), 'hips'),
                  (f'shin_{side}', (s * 0.74, 0.18, 0.62), (s * 0.76, 0.26, 0.0), f'thigh_{side}')]
    arm = cc.build_armature('Magma_Rig', specs)
    cc.skin_proximity(body, arm, power=5.0)
    cc.attach_rigid(crown, arm, 'chest')
    cc.attach_rigid(heart, arm, 'chest')
    cc.attach_rigid(mask, arm, 'head')
    finish('magma', arm, magma_mapper)


# ============================================================================ 2. SOLAR PHOENIX SPIRIT (Non-Humanoid Avian)

def phoenix_mapper(p, c, t, name):
    flap = math.sin(t * TAU * (2.0 if name in ('Move', 'AttackMagic', 'PhaseChange') else 1.0))
    p.move('root', 0, 0, 0.25 * math.sin(t * TAU) + c['bob'] * 1.6 - c['sink'] * 1.4)
    p.rot('body', c['lean'] * 0.55 - 0.15 * c['spread'], c['tilt'], c['twist'] * 0.7)
    p.rot('neck', c['nod'] * 0.5 - 0.25 * c['spread'], 0, c['look'] * 0.5)
    p.rot('head', c['nod'] * 0.4, 0, c['look'] * 0.4)
    p.rot('wing_l', -0.25 * c['armL'], -0.42 * flap - 0.35 * c['spread'], 0.35 * c['guard'])
    p.rot('wing_r', -0.25 * c['armR'] - 0.35 * c['strike'], 0.42 * flap + 0.35 * c['spread'], -0.35 * c['guard'])
    p.rot('tail', 0.25 * math.sin(t * TAU) - 0.35 * c['lean'], 0, 0)


def build_phoenix():
    cc.clear_scene()
    plumage = cc.pbr('Phoenix_SolarPlumage', base=(0.94, 0.34, 0.12, 1), rough=0.38, met=0.18, emit=(0.85, 0.25, 0.04, 1), emit_str=0.38)
    gold = cc.pbr('Phoenix_GoldFeathers', base=(1.0, 0.78, 0.24, 1), rough=0.22, met=0.88, emit=(0.95, 0.62, 0.10, 1), emit_str=0.55)
    heart_mat = cc.pbr('Phoenix_HeartSun', base=(1.0, 0.94, 0.72, 1), rough=0.06, emit=(1.0, 0.76, 0.22, 1), emit_str=2.8)
    mask_mat = cc.pbr('Phoenix_MaskEyes', base=(1.0, 0.98, 0.85, 1), rough=0.08, emit=(1.0, 0.88, 0.35, 1), emit_str=3.5)

    E = [
        {'type': 'ELLIPSOID', 'co': (0, 0.0, 2.25), 'radius': 0.58, 'size': (0.82, 1.35, 0.78)},
        {'type': 'ELLIPSOID', 'co': (0, -0.58, 2.75), 'radius': 0.32, 'size': (0.85, 0.95, 1.25)},
        {'type': 'ELLIPSOID', 'co': (0, -0.78, 3.25), 'radius': 0.26, 'size': (0.85, 1.15, 0.95)},
        {'type': 'ELLIPSOID', 'co': (0, -1.12, 3.20), 'radius': 0.14, 'size': (0.65, 1.65, 0.65)},
    ]
    body = cc.organic_body('Phoenix_Body', E, plumage, voxel=0.032, disp=(0.025, 0.16, 'CLOUDS'), faces=9500, tile=0.7, res=0.05, smooth_iters=2)

    crest = [cc.tube_obj(f'Crest{k}', [(0, -0.68, 3.45), (0, -0.35 + k * 0.12, 3.85 - k * 0.08), (0, 0.15 + k * 0.14, 4.05 - k * 0.16)],
                         [0.06, 0.04, 0.01], gold, seg=6) for k in range(5)]
    crest_ob = cc.join(crest, 'Phoenix_Crest')

    wings = {}
    for side, s in (('l', 1), ('r', -1)):
        ws = []
        for k in range(11):
            t = k / 10.0
            span = 1.2 + t * 1.45
            b0 = Vector((s * (0.45 + t * 0.45), -0.15 + t * 0.35, 2.45 + math.sin(t * math.pi) * 0.25))
            b1 = b0 + Vector((s * span * 0.55, 0.15 + t * 0.2, 0.35 - t * 0.25))
            b2 = b0 + Vector((s * span, 0.42 + t * 0.25, 0.15 - t * 0.55))
            ws.append(cc.tube_obj(f'W{side}{k}', [tuple(b0), tuple(b1), tuple(b2)], [0.09, 0.075, 0.015], gold if k % 2 == 0 else plumage, seg=6))
        wings[side] = cc.join(ws, f'Phoenix_Wing_{side}')

    tail_parts = []
    for k in range(7):
        ang = (k - 3) * 0.22
        b0 = Vector((0, 0.72, 2.15))
        b1 = b0 + Vector((math.sin(ang) * 0.65, 0.85, -0.45))
        b2 = b1 + Vector((math.sin(ang) * 0.95, 0.95, -0.85))
        tail_parts.append(cc.tube_obj(f'Tail{k}', [tuple(b0), tuple(b1), tuple(b2)], [0.08, 0.055, 0.015], gold if k % 2 == 0 else plumage, seg=6))
    tail_ob = cc.join(tail_parts, 'Phoenix_TailPlumes')

    heart = cc.join([cc.crystal_obj('SunHeart', (0, -0.68, 2.28), 0.18, 0.12, 0.26, heart_mat),
                     cc.torus_obj('SunHalo', (0, 0.0, 3.15), 0.72, 0.035, gold, rot=(math.pi * 0.5, 0, 0), major=32, minor=6)], 'Phoenix_HeartSun')
    mask = cc.join([cc.ico_obj('EyeL', (0.15, -0.96, 3.30), 0.055, mask_mat), cc.ico_obj('EyeR', (-0.15, -0.96, 3.30), 0.055, mask_mat)], 'Phoenix_MaskEyes')

    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('body', (0, 0, 1.9), (0, 0, 2.6), 'root'),
             ('neck', (0, -0.5, 2.5), (0, -0.75, 3.15), 'body'), ('head', (0, -0.75, 3.15), (0, -1.15, 3.25), 'neck'),
             ('wing_l', (0.45, 0.0, 2.45), (2.2, 0.2, 2.5), 'body'), ('wing_r', (-0.45, 0.0, 2.45), (-2.2, 0.2, 2.5), 'body'),
             ('tail', (0, 0.72, 2.15), (0, 1.9, 1.2), 'body')]
    arm = cc.build_armature('Phoenix_Rig', specs)
    cc.skin_proximity(body, arm, bones=['body', 'neck', 'head'], power=4.5)
    cc.attach_rigid(crest_ob, arm, 'head')
    cc.attach_rigid(mask, arm, 'head')
    cc.attach_rigid(heart, arm, 'body')
    cc.attach_rigid(wings['l'], arm, 'wing_l')
    cc.attach_rigid(wings['r'], arm, 'wing_r')
    cc.attach_rigid(tail_ob, arm, 'tail')
    finish('phoenix', arm, phoenix_mapper)


# ============================================================================ 3. ISLAND TURTLE COLOSSUS (Non-Humanoid Quadruped)

def turtle_mapper(p, c, t, name):
    g = math.sin(c['gait'] * TAU) * c['gaitAmp']
    p.move('root', 0, 0, c['bob'] * 0.7 - 0.25 * c['crouch'] - c['sink'])
    p.rot('shell', c['lean'] * 0.35, c['tilt'] * 0.6, c['twist'] * 0.5)
    p.rot('head', c['nod'] * 0.6 - 0.2 * c['spread'], 0, c['look'] * 0.6)
    for side, s in (('l', 1), ('r', -1)):
        r = c['armL'] if side == 'l' else c['armR']
        p.rot(f'fin_f_{side}', -0.35 * g * s - 0.65 * r, 0, s * 0.35 * c['guard'])
        p.rot(f'fin_b_{side}', 0.32 * g * s, 0, 0)


def build_turtle():
    cc.clear_scene()
    shell_m = cc.cc0_mat('Turtle_BasaltShell', 'rock_face', (0.48, 0.62, 0.56), 1.05, sat=0.7)
    moss_m = cc.cc0_mat('Turtle_IslandMoss', 'forest_ground_04', (0.58, 0.98, 0.56), 1.08, sat=1.18)
    skin_m = cc.cc0_mat('Turtle_SeaSkin', 'seaworn_stone_tiles', (0.42, 0.72, 0.76), 1.05, sat=0.85)
    heart_mat = cc.pbr('Turtle_HeartAqua', base=(0.45, 0.98, 0.94, 1), rough=0.08, emit=(0.15, 0.92, 0.88, 1), emit_str=2.4)
    mask_mat = cc.pbr('Turtle_MaskEyes', base=(0.85, 1.0, 0.95, 1), rough=0.1, emit=(0.35, 1.0, 0.92, 1), emit_str=3.2)

    E_shell = [
        {'type': 'ELLIPSOID', 'co': (0, 0.15, 1.45), 'radius': 1.25, 'size': (1.35, 1.55, 0.78)},
        {'type': 'ELLIPSOID', 'co': (0, 0.2, 2.08), 'radius': 0.82, 'size': (1.15, 1.32, 0.65)},
        {'type': 'BALL', 'co': (0, 0.25, 2.48), 'radius': 0.52},
    ]
    shell = cc.organic_body('Turtle_Shell', E_shell, shell_m, voxel=0.05, disp=(0.14, 0.38, 'VORONOI'), faces=11000, tile=1.3, res=0.08, smooth_iters=1)
    cc.assign_material_by_normal(shell, moss_m, threshold=0.48)

    E_head = [
        {'type': 'ELLIPSOID', 'co': (0, -1.65, 1.45), 'radius': 0.45, 'size': (0.95, 1.25, 0.85)},
        {'type': 'ELLIPSOID', 'co': (0, -2.18, 1.38), 'radius': 0.32, 'size': (0.92, 1.35, 0.72)},
    ]
    head = cc.organic_body('Turtle_Head', E_head, skin_m, voxel=0.035, disp=(0.04, 0.18, 'VORONOI'), faces=4500, tile=0.8, res=0.05, smooth_iters=2)

    fins = {}
    for side, s in (('l', 1), ('r', -1)):
        fins[f'fin_f_{side}'] = cc.organic_body(
            f'FinF_{side}',
            cc.capsule_chain([(s * 1.15, -0.75, 0.95), (s * 1.78, -1.05, 0.65), (s * 2.05, -1.25, 0.22)], [0.42, 0.34, 0.24]),
            skin_m, voxel=0.04, disp=(0.04, 0.2, 'VORONOI'), faces=2600, tile=0.9, res=0.06, smooth_iters=1)
        fins[f'fin_b_{side}'] = cc.organic_body(
            f'FinB_{side}',
            cc.capsule_chain([(s * 1.05, 1.15, 0.88), (s * 1.55, 1.35, 0.52), (s * 1.72, 1.45, 0.18)], [0.38, 0.30, 0.22]),
            skin_m, voxel=0.04, disp=(0.04, 0.2, 'VORONOI'), faces=2400, tile=0.9, res=0.06, smooth_iters=1)

    crys = [cc.crystal_obj(f'Crys{k}', (math.cos(k * TAU / 5) * 0.55, 0.25 + math.sin(k * TAU / 5) * 0.55, 2.75), 0.14, 0.12, 0.45, heart_mat) for k in range(5)]
    heart = cc.join(crys + [cc.crystal_obj('ShellCore', (0, -1.35, 1.25), 0.22, 0.12, 0.25, heart_mat)], 'Turtle_HeartCrystals')
    mask = cc.join([cc.ico_obj('EyeL', (0.24, -2.28, 1.52), 0.075, mask_mat), cc.ico_obj('EyeR', (-0.24, -2.28, 1.52), 0.075, mask_mat)], 'Turtle_MaskEyes')

    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('shell', (0, 0, 0.9), (0, 0, 2.2), 'root'),
             ('head', (0, -1.25, 1.35), (0, -2.25, 1.45), 'shell')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'fin_f_{side}', (s * 1.15, -0.75, 0.95), (s * 2.05, -1.25, 0.2), 'shell'),
                  (f'fin_b_{side}', (s * 1.05, 1.15, 0.88), (s * 1.72, 1.45, 0.18), 'shell')]
    arm = cc.build_armature('Turtle_Rig', specs)
    cc.attach_rigid(shell, arm, 'shell')
    cc.attach_rigid(heart, arm, 'shell')
    cc.attach_rigid(head, arm, 'head')
    cc.attach_rigid(mask, arm, 'head')
    for k, ob in fins.items():
        cc.attach_rigid(ob, arm, k)
    finish('turtle', arm, turtle_mapper)


# ============================================================================ 4. SUPREME ARCHON OF KNOWLEDGE (Final Boss #40!)

def archon_mapper(p, c, t, name):
    p.move('root', 0, 0, 0.22 * math.sin(t * TAU) + c['bob'] * 1.8 - c['sink'] * 1.5)
    p.rot('core', c['lean'] * 0.5, c['tilt'] * 0.5, c['twist'] * 0.7)
    p.rot('ring1', 0, 0, c['spin'])
    p.rot('ring2', -c['spin'] * 0.7, 0, c['spin'] * 0.4)
    f = c['flare'] - 0.35
    p.rot('wing_l', -0.45 * c['armL'], -0.5 * f - 0.45 * c['spread'], 0.35 * c['guard'])
    p.rot('wing_r', -0.45 * c['armR'] - 0.45 * c['strike'], 0.5 * f + 0.45 * c['spread'], -0.35 * c['guard'])
    p.rot('crown', 0, 0, -c['spin'] * 0.5)


def build_archon():
    cc.clear_scene()
    gold = cc.pbr('Archon_CelestialGold', base=(1.0, 0.82, 0.32, 1), rough=0.18, met=0.94, emit=(0.85, 0.62, 0.14, 1), emit_str=0.35)
    marble = cc.cc0_mat('Archon_IvoryMarble', 'marble_01', (1.05, 1.03, 0.98), 1.08, rough=0.22)
    prism = cc.pbr('Archon_PrismCrystal', base=(0.45, 0.96, 1.0, 1), rough=0.06, met=0.15, emit=(0.24, 0.88, 1.0, 1), emit_str=1.9)
    heart_mat = cc.pbr('Archon_HeartWisdom', base=(1.0, 0.96, 0.75, 1), rough=0.04, emit=(0.45, 1.0, 0.82, 1), emit_str=3.2)
    mask_mat = cc.pbr('Archon_MaskCrown', base=(1.0, 0.95, 0.8, 1), rough=0.06, emit=(1.0, 0.84, 0.32, 1), emit_str=3.4)

    C = Vector((0, 0, 2.65))
    # Nucleo prismatico central + torso escultorico de marmore e ouro flutuante
    core_parts = [
        cc.crystal_obj('CoreUpper', tuple(C + Vector((0, 0, 0.25))), 0.48, 0.36, 0.95, marble),
        cc.crystal_obj('CoreLower', tuple(C + Vector((0, 0, -0.95))), 0.34, 0.26, 0.85, gold),
        cc.torus_obj('ShoulderHalo', tuple(C + Vector((0, 0, 0.65))), 0.78, 0.06, gold, major=48, minor=8),
    ]
    core_ob = cc.join(core_parts, 'Archon_SovereignCore')
    heart = cc.join([cc.ico_obj('WisdomOrb', tuple(C + Vector((0, -0.45, 0.15))), 0.24, heart_mat, subdiv=3),
                     cc.torus_obj('WisdomRing', tuple(C + Vector((0, -0.42, 0.15))), 0.34, 0.03, heart_mat, rot=(math.pi * 0.5, 0, 0), major=32, minor=6)],
                    'Archon_HeartWisdom')

    # 2 aneis armilares monumentais giratorios com 10 gemas (os 10 niveis do TerraVox!)
    r1_parts = [cc.torus_obj('KnowRing1', tuple(C), 1.65, 0.055, gold, rot=(1.35, 0.0, 0.0), major=64, minor=8)]
    r2_parts = [cc.torus_obj('KnowRing2', tuple(C), 2.05, 0.048, gold, rot=(0.25, 1.15, 0.3), major=64, minor=8)]
    for k in range(10):
        a = k / 10 * TAU
        w = C + Euler((1.35, 0, 0)).to_matrix() @ Vector((math.cos(a) * 1.65, math.sin(a) * 1.65, 0))
        r1_parts.append(cc.crystal_obj(f'LevelGem{k}', tuple(w), 0.10, 0.10, 0.22, prism))
    ring1 = cc.join(r1_parts, 'Archon_KnowledgeRing1')
    ring2 = cc.join(r2_parts, 'Archon_KnowledgeRing2')

    # 6 asas seraficas prismatico-douradas (3 por lado)
    wings = {}
    for side, s in (('l', 1), ('r', -1)):
        ws = []
        for tier in range(3):
            for k in range(4):
                ang = 0.2 + tier * 0.32 + k * 0.14
                ln = 1.65 - tier * 0.22 + k * 0.12
                p0 = C + Vector((s * (0.62 + tier * 0.12), 0.22, 0.55 - tier * 0.35))
                p1 = p0 + Vector((s * math.cos(ang) * ln, 0.32, math.sin(ang) * ln * 0.85))
                ws.append(cc.tube_obj(f'AW{side}{tier}_{k}', [tuple(p0), tuple(p0.lerp(p1, 0.55) + Vector((0, 0.1, 0.12))), tuple(p1)],
                                      [0.08, 0.07, 0.015], prism if k % 2 == 0 else gold, seg=6))
        wings[side] = cc.join(ws, f'Archon_Wing_{side}')

    # Coroa solar radiante
    crown_parts = [cc.torus_obj('CrownBase', tuple(C + Vector((0, 0, 1.35))), 0.42, 0.04, gold, major=36, minor=6)]
    for k in range(8):
        a = k / 8 * TAU
        crown_parts.append(cc.crystal_obj(f'CSpike{k}', tuple(C + Vector((math.cos(a) * 0.44, math.sin(a) * 0.44, 1.56))),
                                          0.05, 0.05, 0.26, mask_mat, rot=(math.sin(a) * 0.25, -math.cos(a) * 0.25, a)))
    mask = cc.join(crown_parts, 'Archon_MaskCrown')

    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('core', (0, 0, 1.6), (0, 0, 3.6), 'root'),
             ('ring1', tuple(C), tuple(C + Vector((0, 0, 0.5))), 'core'),
             ('ring2', tuple(C), tuple(C + Vector((0.01, 0, 0.5))), 'core'),
             ('wing_l', (0.6, 0.2, 2.9), (2.2, 0.4, 3.4), 'core'),
             ('wing_r', (-0.6, 0.2, 2.9), (-2.2, 0.4, 3.4), 'core'),
             ('crown', (0, 0, 3.8), (0, 0, 4.4), 'core')]
    arm = cc.build_armature('Archon_Rig', specs)
    cc.attach_rigid(core_ob, arm, 'core')
    cc.attach_rigid(heart, arm, 'core')
    cc.attach_rigid(ring1, arm, 'ring1')
    cc.attach_rigid(ring2, arm, 'ring2')
    cc.attach_rigid(wings['l'], arm, 'wing_l')
    cc.attach_rigid(wings['r'], arm, 'wing_r')
    cc.attach_rigid(mask, arm, 'crown')
    finish('archon', arm, archon_mapper)


if __name__ == '__main__':
    build_magma()
    build_phoenix()
    build_turtle()
    build_archon()
