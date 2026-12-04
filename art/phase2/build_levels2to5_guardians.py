#!/usr/bin/env python3
"""Fundacao Modular — Guardioes dos Niveis 2-5 (NAO obrigatoriamente humanoides).

Uso: blender -b -P art/phase2/build_levels2to5_guardians.py -- [frost coral astral lion serpent citadel]

Gera (public/assets/v3/guardians/):
- guardian-frost.glb     Colosso Glacial (quadrupede-gorila de rocha/gelo)  -> Andes, Canada, Russia
- guardian-monolith.glb  Tita de Arenito (mesma anatomia, lajes ocre)        -> Australia, Marrocos
- guardian-coral.glb     Tita dos Corais (caranguejo-recife colossal)         -> Recifes do Pacifico
- guardian-astral.glb    Astrolabio Celeste levitante (sem corpo)             -> Estacao Estelar
- guardian-lion.glb      Fera-Baoba Solar (quadrupede leonino de casca)       -> Savanas da Africa, Quenia
- guardian-dragon.glb    Serpente-Dragao (jade/escamas + chifres)             -> China, Noruega
- guardian-naga.glb      Naga de 3 cabecas com capuz e coroa                  -> India, Tailandia
- guardian-citadel.glb   Automato alado de marmore e bronze                   -> Grecia, Italia
Todos exportam o contrato de 14 clipes (Rest..Defeat) e materiais 'Heart'/'Mask' unicos.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creature_common as cc  # noqa: E402

TAU = math.tau
OUT = cc.ROOT / 'public/assets/v3/guardians'


def mirror(v):
    return (-v[0], v[1], v[2])


def assign_below(ob, mat, threshold=-0.25):
    ob.data.materials.append(mat)
    idx = len(ob.data.materials) - 1
    for p in ob.data.polygons:
        if p.normal.z < threshold:
            p.material_index = idx


def finish(name, arm, mapper):
    cc.bake_clips(arm, mapper)
    tris, mn, mx = cc.stats()
    path = OUT / f'guardian-{name}.glb'
    cc.export_glb(path)
    print(f'[L25-GD] {name}: {path.stat().st_size/1024:.0f} KB · {tris} tris · bbox {mn} -> {mx}')


# ============================================================================ FROST / MONOLITH

def humanoid_beast_mapper(p, c, t, name):
    """Mapeamento para bipedes/quadrupedes com bracos (Colosso, Automato)."""
    g = math.sin(c['gait'] * TAU) * c['gaitAmp']
    p.move('root', 0, 0, c['bob'] - 0.32 * c['crouch'] - c['sink'])
    p.rot('hips', c['lean'] * 0.35, c['tilt'], c['twist'] * 0.4)
    p.rot('chest', c['lean'] * 0.6 + 0.12 * c['crouch'], c['tilt'] * 0.4, c['twist'] + 0.25 * c['strike'])
    p.rot('head', c['nod'], 0, c['look'])
    for side, sgn in (('l', 1), ('r', -1)):
        raise_ = c['armL'] if side == 'l' else c['armR']
        swing = -0.35 * g * sgn
        p.rot(f'upperarm_{side}', -raise_ * 0.95 - c['guard'] * 0.65 + swing, -sgn * c['spread'] * 0.6 + sgn * 0.25 * c['guard'],
              (0.5 * c['strike'] * -sgn if side == 'r' else 0.0))
        p.rot(f'forearm_{side}', -(raise_ * 0.35 + c['guard'] * 0.85), 0, 0)
        leg = 0.42 * g * sgn
        p.rot(f'thigh_{side}', leg - 0.55 * c['crouch'], 0, 0)
        p.rot(f'shin_{side}', 0.30 * max(0.0, g * sgn) + 0.75 * c['crouch'], 0, 0)
    p.rot('wing_l', 0, -(c['flare'] - 0.35) * 0.7, -0.25 * c['flare'])
    p.rot('wing_r', 0, (c['flare'] - 0.35) * 0.7, 0.25 * c['flare'])


def build_colossus(variant='frost'):
    cc.clear_scene()
    random.seed(7 if variant == 'frost' else 11)
    ice = variant == 'frost'
    if ice:
        body_mat = cc.cc0_mat('Frost_GraniteBody', 'rock_face', (0.78, 0.94, 1.16), 1.48, sat=0.28)
        top_mat = cc.cc0_mat('Frost_SnowMantle', 'snow_02', (0.96, 0.99, 1.0), 1.15)
        crys_mat = cc.pbr('Frost_GlacierCrystal', base=(0.55, 0.88, 1.0, 1), rough=0.08, met=0.05,
                          emit=(0.22, 0.78, 1.0, 1), emit_str=0.65)
    else:
        body_mat = cc.cc0_mat('Mono_SandstoneBody', 'rocky_terrain_02', (1.35, 0.78, 0.48), 1.28, sat=1.05)
        top_mat = cc.cc0_mat('Mono_RedDust', 'red_sand', (1.18, 0.88, 0.68), 1.12)
        crys_mat = cc.cc0_mat('Mono_LayeredSlab', 'red_sandstone_wall', (1.22, 0.82, 0.58), 1.12)
    heart_mat = cc.pbr('Colossus_Heart', base=(0.7, 0.95, 1.0, 1) if ice else (1.0, 0.65, 0.25, 1), rough=0.1,
                       emit=(0.3, 0.85, 1.0, 1) if ice else (1.0, 0.55, 0.12, 1), emit_str=2.0)
    mask_mat = cc.pbr('Colossus_Mask', base=(0.9, 1.0, 1.0, 1), rough=0.2,
                      emit=(0.45, 0.95, 1.0, 1) if ice else (1.0, 0.75, 0.3, 1), emit_str=3.0)

    E = []
    E += [{'type': 'ELLIPSOID', 'co': (0, 0.35, 1.25), 'radius': 0.6, 'size': (1.15, 0.95, 0.8)},
          {'type': 'ELLIPSOID', 'co': (0, 0.0, 1.85), 'radius': 0.82, 'size': (1.2, 1.0, 1.0)},
          {'type': 'ELLIPSOID', 'co': (0, -0.35, 2.42), 'radius': 0.95, 'size': (1.45, 1.0, 0.95)},
          {'type': 'BALL', 'co': (0, 0.25, 2.85), 'radius': 0.72},
          {'type': 'ELLIPSOID', 'co': (0, -0.98, 2.55), 'radius': 0.42, 'size': (1.05, 1.15, 0.95)},
          {'type': 'ELLIPSOID', 'co': (0, -1.16, 2.30), 'radius': 0.32, 'size': (1.3, 1.0, 0.72)}]
    for s in (1, -1):
        E.append({'type': 'BALL', 'co': (s * 0.95, -0.2, 2.75), 'radius': 0.64})
        E += cc.capsule_chain([(s * 1.25, -0.3, 2.6), (s * 1.58, -0.75, 1.6), (s * 1.52, -1.05, 0.62)], [0.52, 0.44, 0.38])
        E.append({'type': 'ELLIPSOID', 'co': (s * 1.52, -1.12, 0.36), 'radius': 0.5, 'size': (1.0, 1.15, 0.85)})
        E += cc.capsule_chain([(s * 0.55, 0.4, 1.15), (s * 0.72, 0.2, 0.65), (s * 0.72, 0.35, 0.22)], [0.44, 0.37, 0.33])
        E.append({'type': 'ELLIPSOID', 'co': (s * 0.72, 0.15, 0.14), 'radius': 0.36, 'size': (1.0, 1.45, 0.6)})
    body = cc.organic_body('Colossus_Body', E, body_mat, voxel=0.045, disp=(0.14, 0.42, 'VORONOI'),
                           disp2=(0.04, 0.12, 'CLOUDS'), faces=13500, tile=1.3, res=0.075, smooth_iters=1)
    cc.assign_material_by_normal(body, top_mat, threshold=0.52)

    # Cristas de cristal glacial (ou lajes de arenito) profundamente cravadas nas costas/ombros
    crystals = []
    spots = [(0, 0.32, 3.05, 0.0), (0.42, 0.25, 2.95, -0.32), (-0.42, 0.25, 2.95, 0.32), (0.88, -0.12, 2.86, -0.55),
             (-0.88, -0.12, 2.86, 0.55), (0.25, 0.65, 2.70, -0.2), (-0.25, 0.65, 2.70, 0.2), (0.0, 0.78, 2.40, 0.0),
             (1.18, -0.28, 2.62, -0.78), (-1.18, -0.28, 2.62, 0.78), (0.55, 0.52, 2.55, -0.45), (-0.55, 0.52, 2.55, 0.45)]
    for i, (x, y, z, tilt) in enumerate(spots):
        h = random.uniform(0.36, 0.68) * (1.22 if i < 3 else 1.0)
        if ice:
            ob = cc.crystal_obj(f'Crys{i}', (x, y, z + h * 0.42), 0.16, 0.16, h, crys_mat, rot=(0.25, tilt, random.uniform(0, 1)))
        else:
            ob = cc.crystal_obj(f'Slab{i}', (x, y, z + h * 0.36), 0.32, 0.09, h * 0.78, crys_mat, rot=(0.15, tilt, random.uniform(-0.3, 0.3)))
            cc.triplanar_uv(ob, 0.9)
        crystals.append(ob)
    crys = cc.join(crystals, 'Colossus_Crest')

    heart_parts = [cc.crystal_obj('HeartCore', (0, -1.06, 1.95), 0.19, 0.14, 0.28, heart_mat)]
    for k in range(5):
        a = k / 5 * TAU
        heart_parts.append(cc.crystal_obj(f'HV{k}', (math.cos(a) * 0.30, -0.98, 1.95 + math.sin(a) * 0.30), 0.05, 0.05, 0.13,
                                          heart_mat, rot=(0, a, 0)))
    heart = cc.join(heart_parts, 'Colossus_HeartCore')
    mask = cc.join([cc.ico_obj('EyeL', (0.18, -1.32, 2.62), 0.07, mask_mat), cc.ico_obj('EyeR', (-0.18, -1.32, 2.62), 0.07, mask_mat),
                    cc.crystal_obj('BrowRune', (0, -1.34, 2.82), 0.06, 0.03, 0.09, mask_mat)], 'Colossus_MaskEyes')

    specs = [('root', (0, 0, 0), (0, 0, 0.6), None), ('hips', (0, 0.3, 1.1), (0, 0.1, 1.8), 'root'),
             ('chest', (0, 0.1, 1.8), (0, -0.4, 2.7), 'hips'), ('head', (0, -0.75, 2.5), (0, -1.25, 2.7), 'chest'),
             ('wing_l', (0.4, 0.4, 2.9), (0.9, 0.5, 3.4), 'chest'), ('wing_r', (-0.4, 0.4, 2.9), (-0.9, 0.5, 3.4), 'chest')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'upperarm_{side}', (s * 1.25, -0.3, 2.6), (s * 1.58, -0.75, 1.6), 'chest'),
                  (f'forearm_{side}', (s * 1.58, -0.75, 1.6), (s * 1.52, -1.1, 0.15), f'upperarm_{side}'),
                  (f'thigh_{side}', (s * 0.55, 0.4, 1.15), (s * 0.72, 0.2, 0.65), 'hips'),
                  (f'shin_{side}', (s * 0.72, 0.2, 0.65), (s * 0.72, 0.3, 0.0), f'thigh_{side}')]
    arm = cc.build_armature('Colossus_Rig', specs)
    cc.skin_proximity(body, arm, bones=[b[0] for b in specs if not b[0].startswith('wing')], power=5.0)
    cc.attach_rigid(crys, arm, 'chest')
    cc.attach_rigid(heart, arm, 'chest')
    cc.attach_rigid(mask, arm, 'head')
    finish('frost' if ice else 'monolith', arm, humanoid_beast_mapper)


# ============================================================================ CORAL CRAB TITAN

def coral_mapper(p, c, t, name):
    g = c['gait'] * TAU
    p.move('root', 0, 0, c['bob'] - 0.25 * c['crouch'] - c['sink'])
    p.rot('body', c['lean'] * 0.45, c['tilt'], c['twist'] * 0.7)
    p.rot('head', c['nod'] * 0.5, 0, c['look'])
    for side, s in (('l', 1), ('r', -1)):
        r = c['armL'] if side == 'l' else c['armR']
        strike = c['strike'] if side == 'r' else 0.0
        p.rot(f'arm_{side}', -r * 0.75 - c['guard'] * 0.35 - 0.3 * strike, 0, s * (0.35 * c['guard'] + 0.6 * strike) - s * 0.45 * c['spread'])
        p.rot(f'fore_{side}', -r * 0.3, 0, s * 0.3 * c['guard'])
        p.rot(f'dact_{side}', 0, 0, -s * (0.45 * max(c['flare'] - 0.35, 0) + 0.5 * strike))
        for i in range(3):
            ph = g + i * 2.1 + (0 if side == 'l' else math.pi)
            p.rot(f'leg_{side}{i}', 0, -s * (0.25 * c['crouch'] + 0.18 * math.sin(ph) * c['gaitAmp']), 0.28 * math.cos(ph) * c['gaitAmp'])
            p.rot(f'shin_{side}{i}', 0, s * 0.35 * c['crouch'], 0)


def staghorn(parts, mat, tip_mat, base, direction, length, rad, depth, rng):
    d = Vector(direction).normalized()
    pts = [Vector(base)]
    for k in range(1, 4):
        jitter = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(-0.05, 0.08)))
        pts.append(pts[-1] + (d + jitter).normalized() * (length / 3))
    parts.append(cc.tube_obj('Stag', [tuple(v) for v in pts], [rad, rad * 0.8, rad * 0.6, rad * 0.45], mat, seg=7))
    parts.append(cc.ico_obj('StagTip', tuple(pts[-1]), rad * 0.55, tip_mat, subdiv=1))
    if depth > 0:
        for k in range(2):
            nd = (d + Vector((rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(0.1, 0.6)))).normalized()
            staghorn(parts, mat, tip_mat, tuple(pts[rng.randint(1, 2)]), nd, length * 0.62, rad * 0.62, depth - 1, rng)


def build_coral():
    cc.clear_scene()
    rng = random.Random(21)
    shell = cc.cc0_mat('Coral_EncrustedShell', 'coral_gravel', (1.05, 0.62, 0.56), 1.05, sat=1.15)
    under = cc.cc0_mat('Coral_AbyssChitin', 'rock_face', (0.42, 0.62, 0.78), 0.95, sat=0.7)
    chitin = cc.cc0_mat('Coral_LimbChitin', 'rock_face', (0.55, 0.62, 0.86), 1.0, sat=0.8)
    coral = cc.cc0_mat('Coral_Staghorn', 'coral_gravel', (1.15, 0.5, 0.62), 1.15, sat=1.3)
    brain = cc.cc0_mat('Coral_BrainDome', 'coral_gravel', (0.85, 0.95, 0.45), 1.1, sat=1.2)
    tip = cc.pbr('Coral_PolypGlow', base=(0.6, 1.0, 0.95, 1), rough=0.3, emit=(0.2, 1.0, 0.9, 1), emit_str=1.6)
    anem = cc.pbr('Coral_Anemone', base=(0.75, 0.3, 0.9, 1), rough=0.45, emit=(0.6, 0.15, 0.9, 1), emit_str=0.6)
    heart_mat = cc.pbr('Coral_HeartPearl', base=(0.85, 1.0, 1.0, 1), rough=0.08, emit=(0.3, 0.95, 1.0, 1), emit_str=2.2)
    mask_mat = cc.pbr('Coral_MaskEyes', base=(0.9, 1.0, 0.95, 1), rough=0.1, emit=(0.4, 1.0, 0.85, 1), emit_str=3.0)

    E = [{'type': 'ELLIPSOID', 'co': (0, 0.05, 1.55), 'radius': 1.0, 'size': (1.45, 1.15, 0.62)},
         {'type': 'ELLIPSOID', 'co': (0, -0.75, 1.6), 'radius': 0.7, 'size': (1.3, 0.6, 0.55)},
         {'type': 'ELLIPSOID', 'co': (0, 0.0, 1.15), 'radius': 0.8, 'size': (1.15, 0.95, 0.55)},
         {'type': 'ELLIPSOID', 'co': (0, -1.05, 1.38), 'radius': 0.42, 'size': (1.1, 0.7, 0.8)}]
    for s in (1, -1):
        E += [{'type': 'BALL', 'co': (s * 1.0, 0.1, 1.45), 'radius': 0.45}, {'type': 'BALL', 'co': (s * 0.55, 0.85, 1.45), 'radius': 0.5},
              {'type': 'BALL', 'co': (s * 0.95, -0.55, 1.4), 'radius': 0.36}]
    body = cc.organic_body('Coral_Carapace', E, shell, voxel=0.035, disp=(0.09, 0.22, 'VORONOI'), disp2=(0.04, 0.09, 'CLOUDS'),
                           faces=20000, tile=0.9, res=0.06, smooth_iters=1)
    assign_below(body, under, -0.2)

    limbs = {}

    def limb(bone, pts, rads):
        ob = cc.tube_obj(bone + '_seg', pts, rads, chitin, seg=10)
        cc.triplanar_uv(ob, 0.6)
        knob = cc.ico_obj(bone + '_knob', pts[0], rads[0] * 1.15, chitin)
        limbs.setdefault(bone, []).extend([ob, knob])

    for side, s in (('l', 1), ('r', -1)):
        limb(f'arm_{side}', [(s * 1.05, -0.6, 1.4), (s * 1.45, -0.85, 1.62), (s * 1.75, -1.05, 1.75)], [0.22, 0.2, 0.18])
        limb(f'fore_{side}', [(s * 1.75, -1.05, 1.75), (s * 1.7, -1.45, 1.88), (s * 1.6, -1.8, 1.95)], [0.2, 0.19, 0.2])
        palm = cc.organic_body(f'Palm_{side}', [{'type': 'ELLIPSOID', 'co': (s * 1.6, -2.15, 1.92), 'radius': 0.45, 'size': (0.85, 1.25, 0.75)},
                                                {'type': 'ELLIPSOID', 'co': (s * 1.58, -2.65, 1.84), 'radius': 0.24, 'size': (0.9, 1.6, 0.8)}],
                               chitin, voxel=0.03, disp=(0.04, 0.18, 'VORONOI'), faces=5000, tile=0.6, res=0.04, smooth_iters=1)
        limbs.setdefault(f'claw_{side}', []).append(palm)
        limbs.setdefault(f'dact_{side}', []).append(cc.tube_obj(f'Dact_{side}', [(s * 1.42, -2.05, 2.08), (s * 1.3, -2.45, 2.12),
                                                                                 (s * 1.38, -2.85, 2.02), (s * 1.5, -3.0, 1.92)],
                                                                [0.16, 0.14, 0.09, 0.03], chitin, seg=9))
        for i, y in enumerate([-0.15, 0.3, 0.75]):
            limb(f'leg_{side}{i}', [(s * 1.05, y, 1.2), (s * 1.5, y + 0.05 * i, 1.5), (s * 1.9, y + 0.1 * i, 1.6)], [0.15, 0.14, 0.13])
            limbs.setdefault(f'shin_{side}{i}', []).append(cc.tube_obj(f'Shin_{side}{i}', [(s * 1.9, y + 0.1 * i, 1.6), (s * 2.25, y + 0.15 * i, 0.9),
                                                                                            (s * 2.45, y + 0.2 * i, 0.0)], [0.13, 0.1, 0.03], chitin, seg=8))
    # Recife vivo sobre a carapaca
    reef = []
    for k in range(9):
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.2, 0.95)
        base = (math.cos(a) * r * 1.2, 0.1 + math.sin(a) * r * 0.9, 1.95 + 0.25 * (1 - r))
        staghorn(reef, coral, tip, base, (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0), rng.uniform(0.55, 0.9), 0.075, 1, rng)
    for k in range(5):
        a = rng.uniform(0, TAU)
        b = cc.ico_obj(f'Brain{k}', (math.cos(a) * 0.9, 0.2 + math.sin(a) * 0.6, 1.9), rng.uniform(0.16, 0.26), brain, subdiv=3, scale=(1, 1, 0.7))
        cc.displace(b, 0.03, 0.05, 'VORONOI')
        cc.triplanar_uv(b, 0.4)
        reef.append(b)
    for k in range(14):
        a = k / 14 * TAU
        base = Vector((math.cos(a) * 0.35, -0.55 + math.sin(a) * 0.22, 2.02))
        pts = [tuple(base), tuple(base + Vector((math.cos(a) * 0.15, math.sin(a) * 0.1, 0.25))),
               tuple(base + Vector((math.cos(a) * 0.3, math.sin(a) * 0.2, 0.45)))]
        reef.append(cc.tube_obj(f'Anem{k}', pts, [0.035, 0.03, 0.012], anem, seg=6))
    reef_ob = cc.join(reef, 'Coral_LivingReef')
    # Olhos pedunculados (Mask) e Perola-nautilo (Heart)
    stalks = [cc.tube_obj('StalkL', [(0.3, -1.05, 1.75), (0.36, -1.15, 2.0), (0.38, -1.2, 2.12)], [0.06, 0.05, 0.05], chitin),
              cc.tube_obj('StalkR', [(-0.3, -1.05, 1.75), (-0.36, -1.15, 2.0), (-0.38, -1.2, 2.12)], [0.06, 0.05, 0.05], chitin)]
    mask = cc.join([cc.ico_obj('EyeL', (0.38, -1.22, 2.16), 0.09, mask_mat), cc.ico_obj('EyeR', (-0.38, -1.22, 2.16), 0.09, mask_mat)], 'Coral_MaskEyes')
    spiral = []
    for k in range(40):
        a = k / 40 * TAU * 1.6
        r = 0.04 + 0.16 * k / 40
        spiral.append((math.cos(a) * r, -1.45, 1.32 + math.sin(a) * r))
    heart = cc.join([cc.ico_obj('Pearl', (0, -1.45, 1.32), 0.13, heart_mat, subdiv=3),
                     cc.tube_obj('Nautilus', spiral, [0.02 + 0.06 * k / 40 for k in range(40)], heart_mat, seg=8, smooth_steps=1)], 'Coral_HeartNautilus')

    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('body', (0, 0, 1.1), (0, 0, 1.9), 'root'),
             ('head', (0, -0.95, 1.5), (0, -1.35, 1.75), 'body')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'arm_{side}', (s * 1.05, -0.6, 1.4), (s * 1.75, -1.05, 1.75), 'body'),
                  (f'fore_{side}', (s * 1.75, -1.05, 1.75), (s * 1.6, -1.8, 1.95), f'arm_{side}'),
                  (f'claw_{side}', (s * 1.6, -1.8, 1.95), (s * 1.58, -2.6, 1.9), f'fore_{side}'),
                  (f'dact_{side}', (s * 1.42, -2.05, 2.08), (s * 1.45, -2.9, 2.0), f'claw_{side}')]
        for i, y in enumerate([-0.15, 0.3, 0.75]):
            specs += [(f'leg_{side}{i}', (s * 1.05, y, 1.2), (s * 1.9, y + 0.1 * i, 1.6), 'body'),
                      (f'shin_{side}{i}', (s * 1.9, y + 0.1 * i, 1.6), (s * 2.45, y + 0.2 * i, 0.0), f'leg_{side}{i}')]
    arm = cc.build_armature('Coral_Rig', specs)
    cc.attach_rigid(body, arm, 'body')
    cc.attach_rigid(reef_ob, arm, 'body')
    cc.attach_rigid(heart, arm, 'body')
    cc.attach_rigid(cc.join(stalks, 'Coral_Stalks'), arm, 'head')
    cc.attach_rigid(mask, arm, 'head')
    for bone, objs in limbs.items():
        cc.attach_rigid(cc.join(objs, f'Coral_{bone}'), arm, bone)
    finish('coral', arm, coral_mapper)


# ============================================================================ ASTRAL ASTROLABE

def astral_mapper(p, c, t, name):
    p.move('root', 0, 0, 2.2 * c['bob'] - 0.3 * c['crouch'] - c['sink'] * 1.6)
    p.rot('core', c['lean'], c['tilt'], c['twist'] + 0.6 * c['strike'])
    sp = c['spin']
    p.rot('ring1', 0, 0, sp)
    p.rot('ring2', -sp, 0, 0)
    p.rot('ring3', 0, sp, 0)
    f = c['flare'] - 0.35
    p.rot('wing_l', -0.6 * c['armL'], -0.55 * f - 0.4 * c['spread'], 0.4 * c['guard'])
    p.rot('wing_r', -0.6 * c['armR'] - 0.5 * c['strike'], 0.55 * f + 0.4 * c['spread'], -0.4 * c['guard'])
    p.rot('crown', 0, 0, -sp)
    p.rot('tail', 0.25 * math.sin(t * TAU) - 0.3 * c['lean'], 0, 0)


def build_astral():
    cc.clear_scene()
    gold = cc.cc0_mat('Astral_GoldArmillary', 'metal_plate_02', (1.25, 0.9, 0.42), 1.15, sat=0.8, met=1.0)
    obsidian = cc.pbr('Astral_ObsidianShard', base=(0.04, 0.05, 0.09, 1), rough=0.12, met=0.3)
    glow = cc.pbr('Astral_PrismWing', base=(0.55, 0.85, 1.0, 1), rough=0.05, emit=(0.35, 0.7, 1.0, 1), emit_str=1.8)
    heart_mat = cc.pbr('Astral_HeartStar', base=(1.0, 0.95, 0.8, 1), rough=0.05, emit=(1.0, 0.85, 0.5, 1), emit_str=3.0)
    mask_mat = cc.pbr('Astral_MaskHalo', base=(0.8, 0.95, 1.0, 1), rough=0.1, emit=(0.45, 0.8, 1.0, 1), emit_str=2.5)
    C = Vector((0, 0, 2.3))
    heart = cc.crystal_obj('Astral_HeartCore', tuple(C), 0.34, 0.34, 0.62, heart_mat)
    shards = []
    for k in range(8):
        a = k / 8 * TAU
        pos = C + Vector((math.cos(a) * 0.52, math.sin(a) * 0.52, 0.0))
        shards.append(cc.crystal_obj(f'Shard{k}', tuple(pos), 0.12, 0.08, 0.62, obsidian, rot=(math.sin(a) * 0.45, -math.cos(a) * 0.45, a)))
        shards.append(cc.ico_obj(f'Stud{k}', tuple(C + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0.62))), 0.05, gold, subdiv=1))
    shell = cc.join(shards, 'Astral_ObsidianCorona')
    rings = []
    for i, (R, rot) in enumerate([(1.25, (1.2, 0.0, 0.0)), (1.45, (0.0, 1.05, 0.3)), (1.65, (0.45, 0.3, 0.0))]):
        parts = [cc.torus_obj(f'Ring{i}', tuple(C), R, 0.05, gold, rot=rot, major=72, minor=8)]
        ob = parts[0]
        # marcadores zodiacais + satelites cristalinos
        for k in range(12):
            a = k / 12 * TAU
            local = Vector((math.cos(a) * R, math.sin(a) * R, 0))
            from mathutils import Euler
            w = C + Euler(rot).to_matrix() @ local
            if k % 4 == 0:
                parts.append(cc.crystal_obj(f'Sat{i}{k}', tuple(w), 0.09, 0.09, 0.16, glow))
            else:
                parts.append(cc.ico_obj(f'Tick{i}{k}', tuple(w), 0.07, gold, subdiv=1))
        rings.append(cc.join(parts, f'Astral_Ring{i + 1}'))
    wings = {}
    for side, s in (('l', 1), ('r', -1)):
        ws = []
        for k in range(3):
            ang = 0.35 + k * 0.32
            pos = C + Vector((s * (0.95 + k * 0.18), 0.25 + k * 0.12, 0.35 + k * 0.28))
            ws.append(cc.crystal_obj(f'Wing{side}{k}', tuple(pos), 0.1, 0.05, 0.75 - k * 0.12, glow, rot=(0.2, -s * ang, 0)))
        wings[side] = cc.join(ws, f'Astral_Wing_{side}')
    halo = [cc.torus_obj('HaloRing', tuple(C + Vector((0, 0, 1.0))), 0.32, 0.025, mask_mat, major=40, minor=6)]
    for k in range(6):
        a = k / 6 * TAU
        halo.append(cc.crystal_obj(f'HaloSpike{k}', tuple(C + Vector((math.cos(a) * 0.32, math.sin(a) * 0.32, 1.12))), 0.03, 0.03, 0.12, mask_mat))
    mask = cc.join(halo, 'Astral_MaskHalo')
    tail = []
    for k in range(5):
        tail.append(cc.crystal_obj(f'Tail{k}', (0, 0, 1.55 - k * 0.24), 0.11 - k * 0.016, 0.11 - k * 0.016, 0.12, obsidian if k % 2 else glow))
    tail_ob = cc.join(tail, 'Astral_Pendulum')
    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('core', (0, 0, 1.7), (0, 0, 2.9), 'root'),
             ('ring1', (0, 0, 2.3), (0, 0, 2.8), 'core'), ('ring2', (0, 0.0, 2.3), (0, 0.01, 2.8), 'core'),
             ('ring3', (0, 0, 2.3), (0.01, 0, 2.8), 'core'), ('wing_l', (0.5, 0, 2.4), (1.6, 0, 2.9), 'core'),
             ('wing_r', (-0.5, 0, 2.4), (-1.6, 0, 2.9), 'core'), ('crown', (0, 0, 3.0), (0, 0, 3.5), 'core'),
             ('tail', (0, 0, 1.75), (0, 0, 0.9), 'core')]
    arm = cc.build_armature('Astral_Rig', specs)
    cc.attach_rigid(heart, arm, 'core')
    cc.attach_rigid(shell, arm, 'core')
    for i, r in enumerate(rings):
        cc.attach_rigid(r, arm, f'ring{i + 1}')
    cc.attach_rigid(wings['l'], arm, 'wing_l')
    cc.attach_rigid(wings['r'], arm, 'wing_r')
    cc.attach_rigid(mask, arm, 'crown')
    cc.attach_rigid(tail_ob, arm, 'tail')
    finish('astral', arm, astral_mapper)


# ============================================================================ BAOBAB LION

def lion_mapper(p, c, t, name):
    g = c['gait'] * TAU
    roar = max(c['spread'], 0.0)
    pounce = 0.0
    if name == 'AttackAoE':
        pounce = 0.45 * max(0.0, math.sin(min(1.0, t / 0.6) * math.pi))
    p.move('root', 0, 0, c['bob'] + pounce - 0.35 * c['crouch'] - c['sink'])
    p.rot('hips', 0.15 * c['crouch'] - 0.25 * pounce, c['tilt'], c['twist'] * 0.5)
    p.rot('chest', c['lean'] * 0.5 - 0.3 * pounce + 0.2 * c['guard'], 0, c['twist'] + 0.3 * c['strike'])
    p.rot('neck', -0.45 * roar + 0.6 * c['nod'] + 0.25 * c['guard'], 0, c['look'] * 0.6)
    p.rot('head', -0.35 * roar + 0.3 * c['nod'], 0, c['look'] * 0.4)
    for side, s in (('l', 1), ('r', -1)):
        raise_ = c['armL'] if side == 'l' else c['armR']
        fwd = math.sin(g + (0 if side == 'l' else math.pi)) * c['gaitAmp']
        p.rot(f'fl_u_{side}' if False else f'f{side}_u', -0.45 * fwd - 0.85 * raise_ * 0.8 - 0.5 * pounce + 0.4 * c['crouch'], 0,
              (-0.4 * c['strike'] * s if side == 'r' else 0))
        p.rot(f'f{side}_l', 0.35 * max(0.0, -fwd) - 0.5 * raise_ * 0.6, 0, 0)
        p.rot(f'b{side}_u', 0.45 * fwd - 0.55 * c['crouch'] + 0.3 * pounce, 0, 0)
        p.rot(f'b{side}_l', 0.35 * max(0.0, fwd) + 0.7 * c['crouch'], 0, 0)
    p.rot('tail1', 0.2 * math.sin(t * TAU) - 0.3 * c['flare'], 0, 0.35 * math.sin(t * TAU))
    p.rot('tail2', 0.15 * math.sin(t * TAU + 1), 0, 0.4 * math.sin(t * TAU + 0.8))


def build_lion():
    cc.clear_scene()
    rng = random.Random(33)
    bark = cc.cc0_mat('Lion_BaobabBark', 'japanese_cedar_bark', (1.08, 0.86, 0.7), 1.18, sat=0.75)
    mane_gold = cc.pbr('Lion_SunMane_Gold', base=(1.0, 0.62, 0.16, 1), rough=0.32, met=0.55, emit=(1.0, 0.45, 0.05, 1), emit_str=0.35)
    mane_grass = cc.cc0_mat('Lion_DryGrassMane', 'withered_grass', (1.2, 0.95, 0.6), 1.1)
    leaf = cc.pbr('Lion_BaobabLeaf', base=(0.32, 0.55, 0.16, 1), rough=0.6)
    heart_mat = cc.pbr('Lion_HeartAmber', base=(1.0, 0.7, 0.2, 1), rough=0.08, emit=(1.0, 0.6, 0.1, 1), emit_str=2.2)
    mask_mat = cc.pbr('Lion_MaskEyes', base=(1.0, 0.9, 0.5, 1), rough=0.1, emit=(1.0, 0.75, 0.2, 1), emit_str=3.2)
    E = cc.capsule_chain([(0, 1.0, 1.45), (0, 0.3, 1.55), (0, -0.5, 1.62)], [0.56, 0.62, 0.7], step=0.16)
    E += [{'type': 'ELLIPSOID', 'co': (0, -0.62, 1.25), 'radius': 0.5, 'size': (1.0, 1.0, 1.1)}]
    E += cc.capsule_chain([(0, -0.8, 1.85), (0, -1.1, 2.2)], [0.46, 0.4])
    E += [{'type': 'ELLIPSOID', 'co': (0, -1.4, 2.3), 'radius': 0.42, 'size': (0.92, 1.1, 0.85)},
          {'type': 'ELLIPSOID', 'co': (0, -1.8, 2.17), 'radius': 0.25, 'size': (0.95, 1.25, 0.75)},
          {'type': 'BALL', 'co': (0, -2.0, 2.24), 'radius': 0.1},
          {'type': 'ELLIPSOID', 'co': (0, -1.58, 2.5), 'radius': 0.2, 'size': (1.7, 0.6, 0.5)},
          {'type': 'ELLIPSOID', 'co': (0, -1.72, 2.0), 'radius': 0.2, 'size': (0.9, 1.2, 0.6)}]
    for s in (1, -1):
        E += [{'type': 'BALL', 'co': (s * 0.28, -1.25, 2.66), 'radius': 0.13}]
        E += cc.capsule_chain([(s * 0.45, -0.7, 1.45), (s * 0.5, -0.85, 0.75), (s * 0.5, -0.88, 0.16)], [0.33, 0.23, 0.18])
        E += [{'type': 'ELLIPSOID', 'co': (s * 0.5, -1.0, 0.1), 'radius': 0.21, 'size': (1.0, 1.4, 0.6)}]
        E += [{'type': 'BALL', 'co': (s * 0.42, 0.95, 1.38), 'radius': 0.44}]
        E += cc.capsule_chain([(s * 0.48, 1.0, 1.3), (s * 0.55, 1.25, 0.75), (s * 0.55, 1.05, 0.16)], [0.36, 0.24, 0.18])
        E += [{'type': 'ELLIPSOID', 'co': (s * 0.55, 0.95, 0.1), 'radius': 0.2, 'size': (1.0, 1.4, 0.6)}]
    body = cc.organic_body('Lion_Body', E, bark, voxel=0.03, disp=(0.035, 0.28, 'CLOUDS'), disp2=(0.025, 0.08, 'VORONOI'),
                           faces=24000, tile=0.55, res=0.05, smooth_iters=2)
    # Juba solar em dois aneis (laminas douradas + fios de capim seco)
    mane = []
    center = Vector((0, -1.15, 2.35))
    for layer, (n, R, ln, mat) in enumerate([(26, 0.42, 0.85, mane_grass), (18, 0.55, 1.05, mane_gold)]):
        for k in range(n):
            a = k / n * TAU + layer * 0.12
            d = Vector((math.cos(a), 0.35, math.sin(a))).normalized()
            base = center + Vector((math.cos(a) * R, 0.15 + layer * 0.08, math.sin(a) * R))
            mid = base + d * ln * 0.5 + Vector((0, 0.18, 0))
            tipp = base + d * ln + Vector((0, 0.35 + rng.uniform(-0.05, 0.1), 0))
            r0 = 0.09 if layer == 1 else 0.06
            ob = cc.tube_obj(f'Mane{layer}_{k}', [tuple(base), tuple(mid), tuple(tipp)], [r0, r0 * 0.7, 0.012], mat, seg=6)
            if mat is mane_grass:
                cc.triplanar_uv(ob, 0.5)
            mane.append(ob)
    mane_ob = cc.join(mane, 'Lion_SolarMane')
    sprouts = []
    for k, (y, z) in enumerate([(0.85, 2.0), (0.3, 2.15), (-0.25, 2.25)]):
        for s in (1, -1):
            b0 = Vector((s * 0.15, y, z - 0.1))
            b1 = b0 + Vector((s * 0.25, 0.05, 0.35))
            b2 = b1 + Vector((s * 0.15, -0.05, 0.25))
            sprouts.append(cc.tube_obj(f'Br{k}{s}', [tuple(b0), tuple(b1), tuple(b2)], [0.07, 0.045, 0.02], bark, seg=6))
            for q in range(3):
                sprouts.append(cc.ico_obj(f'Lf{k}{s}{q}', tuple(b2 + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, 0.12)))),
                                          rng.uniform(0.1, 0.16), leaf, subdiv=1, scale=(1.3, 1.3, 0.6)))
    sprout_ob = cc.join(sprouts, 'Lion_BaobabSprouts')
    tail = cc.tube_obj('Lion_Tail', [(0, 1.4, 1.6), (0, 2.0, 1.35), (0, 2.45, 0.95), (0, 2.6, 0.7)], [0.12, 0.09, 0.06, 0.04], bark, seg=8)
    cc.triplanar_uv(tail, 0.5)
    tuft = [cc.tube_obj(f'Tuft{k}', [(0, 2.6, 0.7), (math.cos(k) * 0.12, 2.7 + 0.05 * math.sin(k), 0.48)], [0.05, 0.01], mane_gold, seg=5) for k in range(7)]
    tail_ob = cc.join([tail] + tuft, 'Lion_TailTuft')
    mask = cc.join([cc.ico_obj('EyeL', (0.18, -1.74, 2.4), 0.06, mask_mat), cc.ico_obj('EyeR', (-0.18, -1.74, 2.4), 0.06, mask_mat),
                    cc.crystal_obj('BrowGlyph', (0, -1.75, 2.58), 0.05, 0.02, 0.08, mask_mat)], 'Lion_MaskEyes')
    heart = cc.join([cc.crystal_obj('Amber', (0, -1.1, 1.38), 0.15, 0.08, 0.22, heart_mat),
                     cc.torus_obj('Setting', (0, -1.08, 1.38), 0.2, 0.03, heart_mat, rot=(math.pi / 2, 0, 0), major=32, minor=6)], 'Lion_HeartAmber')
    specs = [('root', (0, 0, 0), (0, 0, 0.5), None), ('hips', (0, 0.9, 1.5), (0, 0.2, 1.6), 'root'),
             ('chest', (0, 0.2, 1.6), (0, -0.7, 1.75), 'hips'), ('neck', (0, -0.7, 1.8), (0, -1.15, 2.3), 'chest'),
             ('head', (0, -1.15, 2.3), (0, -1.85, 2.25), 'neck'),
             ('tail1', (0, 1.4, 1.6), (0, 2.0, 1.35), 'hips'), ('tail2', (0, 2.0, 1.35), (0, 2.6, 0.7), 'tail1')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'f{side}_u', (s * 0.45, -0.7, 1.45), (s * 0.5, -0.85, 0.75), 'chest'),
                  (f'f{side}_l', (s * 0.5, -0.85, 0.75), (s * 0.5, -0.95, 0.0), f'f{side}_u'),
                  (f'b{side}_u', (s * 0.48, 1.0, 1.35), (s * 0.55, 1.25, 0.75), 'hips'),
                  (f'b{side}_l', (s * 0.55, 1.25, 0.75), (s * 0.55, 1.0, 0.0), f'b{side}_u')]
    arm = cc.build_armature('Lion_Rig', specs)
    cc.skin_proximity(body, arm, bones=[b[0] for b in specs if not b[0].startswith('tail')], power=5.0)
    cc.attach_rigid(mane_ob, arm, 'neck')
    cc.attach_rigid(sprout_ob, arm, 'chest')
    cc.skin_proximity(tail_ob, arm, bones=['tail1', 'tail2'], power=4.0)
    cc.attach_rigid(mask, arm, 'head')
    cc.attach_rigid(heart, arm, 'chest')
    finish('lion', arm, lion_mapper)


# ============================================================================ SERPENT (DRAGON / NAGA)

N_SPINE = 8


def serpent_mapper(p, c, t, name):
    p.move('root', 0, 0, c['bob'] * 0.5 - c['sink'] * 0.6)
    sway = 0.10 + 0.08 * c['gaitAmp']
    lunge = c['strike']
    rear = c['spread'] + max(0.0, -c['lean'])
    for i in range(N_SPINE):
        w = (i + 1) / N_SPINE
        p.rot(f'sp{i}', (c['lean'] * 0.35 + 0.25 * lunge * w - 0.12 * rear + 0.18 * c['crouch'] + 0.25 * c['tilt'] * (i % 2)),
              c['tilt'] * 0.15, sway * math.sin(t * TAU + i * 0.75) + c['twist'] * 0.2 + c['look'] * 0.1 * w)
    p.rot('neck', -0.3 * lunge + 0.5 * c['nod'] - 0.25 * rear + 0.3 * c['guard'], 0, c['look'] * 0.5)
    p.rot('head', 0.4 * c['nod'] - 0.2 * rear + 0.35 * lunge, 0, c['look'] * 0.4)
    p.rot('arm_l', -0.8 * c['armL'] - 0.5 * c['guard'], 0, 0)
    p.rot('arm_r', -0.8 * c['armR'] - 0.5 * c['guard'], 0, 0)


def serpent_path():
    pts, rads = [], []
    for k in range(18):  # espiral da cauda no chao
        a = k / 17 * TAU * 1.05
        r = 1.25 - 0.55 * k / 17
        pts.append(Vector((math.cos(a + 2.4) * r, 0.55 + math.sin(a + 2.4) * r, 0.28 + 0.02 * k)))
        rads.append(0.06 + 0.28 * min(1.0, k / 9))
    rise = [(0.1, 0.05, 0.75), (0.0, -0.15, 1.35), (-0.05, 0.0, 1.95), (0.0, 0.12, 2.5), (0.0, -0.1, 2.95), (0.0, -0.45, 3.22), (0.0, -0.75, 3.3)]
    for i, q in enumerate(rise):
        pts.append(Vector(q))
        rads.append(0.36 - 0.012 * i)
    return pts, rads


def serpent_head(prefix, origin, yaw, scale, mats, kind, parts_head, parts_mask, rng, with_mask=True):
    skin, horn, mane, mask_mat = mats
    def T(v):
        v = Vector(v) * scale
        cy, sy = math.cos(yaw), math.sin(yaw)
        return Vector((v.x * cy - v.y * sy, v.x * sy + v.y * cy, v.z)) + Vector(origin)
    E = [{'type': 'ELLIPSOID', 'co': T((0, 0, 0)), 'radius': 0.34 * scale, 'size': (1.0, 1.1, 0.8)},
         {'type': 'ELLIPSOID', 'co': T((0, -0.42, -0.04)), 'radius': 0.22 * scale, 'size': (0.95, 1.6, 0.6)},
         {'type': 'ELLIPSOID', 'co': T((0, -0.3, -0.2)), 'radius': 0.18 * scale, 'size': (0.9, 1.6, 0.45)}]
    for s in (1, -1):
        E.append({'type': 'BALL', 'co': T((s * 0.17, -0.12, 0.17)), 'radius': 0.11 * scale})
    if kind == 'naga':
        E.append({'type': 'ELLIPSOID', 'co': T((0, 0.3, -0.35)), 'radius': 0.55 * scale, 'size': (1.35, 0.32, 1.1)})
    head = cc.organic_body(prefix + '_Head', E, skin, voxel=0.022 * max(scale, 0.7), disp=(0.012, 0.06, 'VORONOI'), faces=6000,
                           tile=0.35, res=0.035, smooth_iters=2)
    parts_head.append(head)
    if kind == 'dragon':
        for s in (1, -1):
            parts_head.append(cc.tube_obj(prefix + f'Horn{s}', [tuple(T((s * 0.15, 0.05, 0.25))), tuple(T((s * 0.25, 0.35, 0.5))),
                                                                tuple(T((s * 0.3, 0.75, 0.62))), tuple(T((s * 0.28, 1.0, 0.8)))],
                                          [0.07 * scale, 0.055 * scale, 0.035 * scale, 0.01], horn, seg=7))
            parts_head.append(cc.tube_obj(prefix + f'Whisk{s}', [tuple(T((s * 0.12, -0.6, -0.02))), tuple(T((s * 0.45, -0.75, 0.05))),
                                                                 tuple(T((s * 0.8, -0.6, -0.15))), tuple(T((s * 1.0, -0.35, -0.4)))],
                                          [0.025, 0.02, 0.014, 0.005], mane, seg=5))
        for k in range(9):
            a = -1.2 + k * 0.3
            parts_head.append(cc.tube_obj(prefix + f'Fl{k}', [tuple(T((math.sin(a) * 0.3, 0.2, math.cos(a) * 0.15))),
                                                              tuple(T((math.sin(a) * 0.55, 0.55, math.cos(a) * 0.3 - 0.05))),
                                                              tuple(T((math.sin(a) * 0.7, 0.85, math.cos(a) * 0.25 - 0.25)))],
                                          [0.07, 0.045, 0.01], mane, seg=6))
    else:
        tiers = []
        for k in range(5):
            tiers.append(cc.ico_obj(prefix + f'Crown{k}', tuple(T((0, 0.02, 0.3 + k * 0.13))), (0.16 - k * 0.028) * scale, horn, subdiv=2, scale=(1, 1, 0.55)))
        tiers.append(cc.crystal_obj(prefix + 'Spire', tuple(T((0, 0.02, 1.0))), 0.04 * scale, 0.04 * scale, 0.18 * scale, horn))
        parts_head.extend(tiers)
    if with_mask:
        for s in (1, -1):
            parts_mask.append(cc.ico_obj(prefix + f'Eye{s}', tuple(T((s * 0.19, -0.2, 0.16))), 0.055 * scale, mask_mat))


def build_serpent(kind='dragon'):
    cc.clear_scene()
    rng = random.Random(44 if kind == 'dragon' else 45)
    if kind == 'dragon':
        skin = cc.cc0_mat('Dragon_JadeScales', 'red_slate_roof_tiles_01', (0.45, 1.05, 0.72), 1.1, sat=0.55)
        horn = cc.pbr('Dragon_Horn_Gold', base=(0.95, 0.78, 0.45, 1), rough=0.35, met=0.6)
        mane = cc.pbr('Dragon_FlameMane', base=(0.95, 0.22, 0.12, 1), rough=0.5, emit=(0.9, 0.2, 0.05, 1), emit_str=0.4)
        fin = cc.pbr('Dragon_DorsalFin', base=(0.85, 0.2, 0.14, 1), rough=0.45)
        heart_c, emit_c = (0.9, 1.0, 0.9, 1), (0.5, 1.0, 0.6, 1)
    else:
        skin = cc.cc0_mat('Naga_GoldenScales', 'red_slate_roof_tiles_01', (1.25, 0.95, 0.42), 1.15, sat=0.5)
        horn = cc.pbr('Naga_Crown_Gold', base=(1.0, 0.76, 0.3, 1), rough=0.25, met=0.9)
        mane = cc.pbr('Naga_HoodGem', base=(0.1, 0.55, 0.45, 1), rough=0.2, met=0.2)
        fin = cc.pbr('Naga_DorsalPlate', base=(0.95, 0.7, 0.28, 1), rough=0.3, met=0.75)
        heart_c, emit_c = (1.0, 0.9, 0.7, 1), (1.0, 0.7, 0.25, 1)
    heart_mat = cc.pbr('Serpent_HeartPearl', base=heart_c, rough=0.06, emit=emit_c, emit_str=2.4)
    mask_mat = cc.pbr('Serpent_MaskEyes', base=(1, 1, 0.8, 1), rough=0.1, emit=emit_c, emit_str=3.2)
    pts, rads = serpent_path()
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    cc.tube(bm, uvl, [tuple(p) for p in pts], rads, seg=16, smooth_steps=4)
    body = cc.obj_from_bm('Serpent_Body', bm, skin)
    # Escudos dorsais ao longo da coluna
    fins = []
    for k in range(6, len(pts) - 1):
        a, b = pts[k], pts[k + 1]
        d = (b - a).normalized()
        up = Vector((0, 1, 0)).cross(d).normalized() if abs(d.z) > 0.5 else Vector((0, 0, 1))
        back = Vector((0, 1, 0)) if abs(d.z) > 0.5 else up
        pos = a + back * rads[k] * 0.95
        fins.append(cc.crystal_obj(f'Fin{k}', tuple(pos), 0.03, 0.14, 0.2 + 0.05 * (k % 2), fin, rot=(0.5, 0, 0)))
    fins_ob = cc.join(fins, 'Serpent_DorsalFins')
    head_parts, mask_parts = [], []
    hpos = (0.0, -0.95, 3.38)
    serpent_head('H0', hpos, 0.0, 1.0, (skin, horn, mane, mask_mat), kind, head_parts, mask_parts, rng)
    if kind == 'naga':
        for s in (1, -1):
            serpent_head(f'H{s}', (s * 0.62, -0.7, 3.2), s * 0.35, 0.72, (skin, horn, mane, mask_mat), kind, head_parts, mask_parts, rng)
            head_parts.append(cc.tube_obj(f'NeckSide{s}', [(s * 0.15, -0.55, 3.0), (s * 0.45, -0.62, 3.1), (s * 0.62, -0.7, 3.15)],
                                          [0.22, 0.2, 0.18], skin, seg=12))
    head = cc.join(head_parts, 'Serpent_HeadCrown')
    mask = cc.join(mask_parts, 'Serpent_MaskEyes')
    arms = {}
    for side, s in (('l', 1), ('r', -1)):
        ap = [cc.tube_obj(f'Arm{side}', [(s * 0.28, -0.25, 2.6), (s * 0.55, -0.55, 2.4), (s * 0.45, -0.95, 2.35)], [0.11, 0.08, 0.07], skin, seg=8)]
        for k in range(3):
            ap.append(cc.tube_obj(f'Claw{side}{k}', [(s * 0.45, -0.95, 2.35), (s * (0.4 + 0.06 * k), -1.15, 2.3 + 0.05 * k)], [0.035, 0.008], horn, seg=5))
        arms[side] = cc.join(ap, f'Serpent_Arm_{side}')
    heart = cc.join([cc.ico_obj('Pearl', (0, -1.15, 2.42), 0.17, heart_mat, subdiv=3)] +
                    [cc.crystal_obj(f'PearlFlame{k}', (math.cos(k * TAU / 5) * 0.2, -1.15, 2.42 + math.sin(k * TAU / 5) * 0.2), 0.03, 0.03, 0.08, heart_mat)
                     for k in range(5)], 'Serpent_HeartPearl')
    # Rig em cadeia acompanhando a subida do corpo
    chain = [Vector(q) for q in [(0.1, 0.05, 0.55), (0.1, 0.05, 0.75), (0.0, -0.15, 1.35), (-0.05, 0.0, 1.95), (0.0, 0.12, 2.5),
                                  (0.0, -0.1, 2.95), (0.0, -0.3, 3.15), (0.0, -0.5, 3.25), (0.0, -0.65, 3.3)]]
    specs = [('root', (0, 0, 0), (0, 0, 0.5), None)]
    par = 'root'
    for i in range(N_SPINE):
        specs.append((f'sp{i}', tuple(chain[i]), tuple(chain[i + 1]), par))
        par = f'sp{i}'
    specs += [('neck', tuple(chain[-1]), (0, -0.8, 3.35), par), ('head', (0, -0.8, 3.35), (0, -1.35, 3.35), 'neck'),
              ('arm_l', (0.28, -0.25, 2.6), (0.45, -0.95, 2.35), 'sp4'), ('arm_r', (-0.28, -0.25, 2.6), (-0.45, -0.95, 2.35), 'sp4')]
    arm = cc.build_armature('Serpent_Rig', specs)
    # cauda enrolada presa ao root; restante por proximidade na cadeia
    cc.skin_proximity(body, arm, bones=['root'] + [f'sp{i}' for i in range(N_SPINE)] + ['neck'], power=4.0)
    for v in body.data.vertices:
        if v.co.z < 0.62:
            for vg in body.vertex_groups:
                try:
                    vg.remove([v.index])
                except RuntimeError:
                    pass
            body.vertex_groups['root'].add([v.index], 1.0, 'REPLACE')
    cc.skin_proximity(fins_ob, arm, bones=[f'sp{i}' for i in range(N_SPINE)] + ['neck'], power=4.0)
    cc.attach_rigid(head, arm, 'head')
    cc.attach_rigid(mask, arm, 'head')
    cc.attach_rigid(arms['l'], arm, 'arm_l')
    cc.attach_rigid(arms['r'], arm, 'arm_r')
    cc.attach_rigid(heart, arm, 'sp5')
    finish(kind, arm, serpent_mapper)


# ============================================================================ CITADEL AUTOMATON

def fluted_column(name, base, top, r0, r1, mat, flutes=16):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    base, top = Vector(base), Vector(top)
    rings = []
    steps = 6
    seg = flutes * 2
    for i in range(steps + 1):
        t = i / steps
        c = base.lerp(top, t)
        r = r0 + (r1 - r0) * t
        ring = []
        for j in range(seg):
            a = TAU * j / seg
            rr = r * (0.93 if j % 2 else 1.0)
            ring.append(bm.verts.new(c + Vector((math.cos(a) * rr, math.sin(a) * rr, 0))))
        rings.append(ring)
    for i in range(steps):
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
            for lp, uv in zip(f.loops, [(j / seg, i / steps), ((j + 1) / seg, i / steps), ((j + 1) / seg, (i + 1) / steps), (j / seg, (i + 1) / steps)]):
                lp[uvl].uv = (uv[0] * 2, uv[1] * (top - base).length)
    bm.faces.new(rings[-1][::-1])
    bm.faces.new(rings[0])
    return cc.obj_from_bm(name, bm, mat)


def build_citadel():
    cc.clear_scene()
    marble = cc.cc0_mat('Citadel_Marble', 'marble_01', (1.02, 1.0, 0.96), 1.05, rough=0.28)
    bronze = cc.cc0_mat('Citadel_BronzeGold', 'metal_plate_02', (1.05, 0.68, 0.36), 1.1, sat=0.8, met=1.0)
    crest = cc.pbr('Citadel_CrestPlume', base=(0.7, 0.08, 0.06, 1), rough=0.7)
    heart_mat = cc.pbr('Citadel_HeartHearth', base=(1.0, 0.85, 0.6, 1), rough=0.05, emit=(1.0, 0.7, 0.3, 1), emit_str=2.4)
    mask_mat = cc.pbr('Citadel_MaskVisor', base=(1.0, 0.95, 0.8, 1), rough=0.1, emit=(1.0, 0.8, 0.4, 1), emit_str=3.4)
    parts = {}

    def add(bone, ob):
        parts.setdefault(bone, []).append(ob)
    torso = cc.organic_body('Citadel_Cuirass', [
        {'type': 'ELLIPSOID', 'co': (0, 0, 2.35), 'radius': 0.55, 'size': (1.15, 0.75, 1.0)},
        {'type': 'BALL', 'co': (0.22, -0.2, 2.5), 'radius': 0.32}, {'type': 'BALL', 'co': (-0.22, -0.2, 2.5), 'radius': 0.32},
        {'type': 'ELLIPSOID', 'co': (0, -0.08, 2.0), 'radius': 0.42, 'size': (1.0, 0.8, 0.9)},
        {'type': 'BALL', 'co': (0.12, -0.25, 2.12), 'radius': 0.16}, {'type': 'BALL', 'co': (-0.12, -0.25, 2.12), 'radius': 0.16},
        {'type': 'BALL', 'co': (0.12, -0.24, 1.92), 'radius': 0.15}, {'type': 'BALL', 'co': (-0.12, -0.24, 1.92), 'radius': 0.15},
        {'type': 'ELLIPSOID', 'co': (0, 0, 2.75), 'radius': 0.3, 'size': (1.9, 0.9, 0.5)}],
        marble, voxel=0.022, disp=None, faces=9000, tile=0.8, res=0.04, smooth_iters=2)
    add('chest', torso)
    add('chest', cc.torus_obj('Collar', (0, 0, 2.86), 0.2, 0.05, bronze, major=32, minor=8))
    add('hips', fluted_column('Pelvis', (0, 0, 1.5), (0, 0, 1.85), 0.36, 0.38, marble))
    for k in range(14):
        a = k / 14 * TAU
        add('hips', cc.ico_obj(f'Pteruge{k}', (math.cos(a) * 0.4, math.sin(a) * 0.32, 1.42), 0.11, bronze, subdiv=1, scale=(0.9, 0.5, 2.0)))
    helm = cc.organic_body('Citadel_Helm', [
        {'type': 'ELLIPSOID', 'co': (0, 0, 3.12), 'radius': 0.25, 'size': (0.92, 1.05, 1.15)},
        {'type': 'ELLIPSOID', 'co': (0, -0.16, 3.0), 'radius': 0.12, 'size': (0.9, 0.7, 1.6)},
        {'type': 'ELLIPSOID', 'co': (0, 0.12, 2.98), 'radius': 0.16, 'size': (1.2, 0.8, 1.0)},
        {'type': 'BALL', 'co': (0.14, -0.12, 2.95), 'radius': 0.1}, {'type': 'BALL', 'co': (-0.14, -0.12, 2.95), 'radius': 0.1},
        {'type': 'ELLIPSOID', 'co': (0, -0.22, 3.06), 'radius': 0.1, 'size': (1.6, 0.4, 0.3), 'neg': True}],
        bronze, voxel=0.015, disp=None, faces=6000, tile=0.4, res=0.025, smooth_iters=1)
    add('head', helm)
    crest_pts = [(0, -0.2, 3.32), (0, -0.05, 3.48), (0, 0.18, 3.5), (0, 0.38, 3.35), (0, 0.45, 3.1)]
    add('head', cc.tube_obj('Crest', crest_pts, [0.05, 0.1, 0.11, 0.08, 0.03], crest, seg=10))
    for k in range(10):
        a = math.pi * 0.15 + k / 9 * math.pi * 0.7
        add('head', cc.ico_obj(f'Laurel{k}', (math.cos(a) * 0.24, 0.02 + math.sin(a) * 0.1 - 0.05, 3.22 - 0.02 * abs(k - 4.5)), 0.05, bronze, subdiv=1, scale=(1.6, 0.6, 0.4)))
    mask = cc.join([cc.ico_obj('Visor', (0, -0.21, 3.06), 0.06, mask_mat, scale=(2.6, 0.5, 0.45))], 'Citadel_MaskVisor')
    for side, s in (('l', 1), ('r', -1)):
        add(f'upperarm_{side}', cc.ico_obj(f'Pauldron{side}', (s * 0.62, 0, 2.68), 0.24, bronze, subdiv=2, scale=(1.1, 1.0, 0.7)))
        add(f'upperarm_{side}', fluted_column(f'UArm{side}', (s * 0.62, 0, 2.6), (s * 0.75, 0, 1.98), 0.15, 0.13, marble, 10))
        add(f'forearm_{side}', fluted_column(f'FArm{side}', (s * 0.75, 0, 1.98), (s * 0.84, -0.1, 1.42), 0.14, 0.12, bronze, 10))
        add(f'forearm_{side}', cc.ico_obj(f'Fist{side}', (s * 0.85, -0.12, 1.32), 0.13, marble, subdiv=2, scale=(0.9, 1.1, 1.2)))
        add(f'thigh_{side}', fluted_column(f'Thigh{side}', (s * 0.24, 0, 1.52), (s * 0.27, 0, 0.86), 0.2, 0.16, marble, 12))
        add(f'shin_{side}', fluted_column(f'Greave{side}', (s * 0.27, 0, 0.86), (s * 0.28, 0.03, 0.16), 0.16, 0.12, bronze, 12))
        add(f'shin_{side}', cc.ico_obj(f'Foot{side}', (s * 0.28, -0.1, 0.08), 0.13, marble, subdiv=2, scale=(1.0, 1.7, 0.6)))
        for k in range(9):
            ln = 1.1 - abs(k - 3) * 0.1
            a = 0.25 + k * 0.17
            base = Vector((s * 0.25, 0.3, 2.65))
            tipv = base + Vector((s * math.cos(a) * ln, 0.25 + 0.03 * k, math.sin(a) * ln * 0.9 + 0.2))
            add(f'wing_{side}', cc.tube_obj(f'Feather{side}{k}', [tuple(base), tuple(base.lerp(tipv, 0.55) + Vector((0, 0.08, 0.06))), tuple(tipv)],
                                            [0.06, 0.07, 0.01], bronze, seg=6))
    shield = cc.torus_obj('ShieldRim', (1.05, -0.25, 1.75), 0.55, 0.05, bronze, rot=(0, math.pi / 2, 0.25), major=48)
    disc = cc.ico_obj('ShieldDisc', (1.06, -0.25, 1.75), 0.55, bronze, subdiv=3, scale=(0.12, 1.0, 1.0))
    add('forearm_l', shield)
    add('forearm_l', disc)
    add('forearm_l', cc.crystal_obj('ShieldOwl', (1.13, -0.25, 1.75), 0.06, 0.14, 0.18, bronze))
    add('forearm_r', cc.tube_obj('Spear', [(-0.85, -0.12, 0.2), (-0.85, -0.12, 2.6)], [0.035, 0.03], bronze, seg=8))
    add('forearm_r', cc.crystal_obj('SpearTip', (-0.85, -0.12, 2.82), 0.06, 0.03, 0.24, bronze))
    heart = cc.join([cc.crystal_obj('Hearth', (0, -0.36, 2.35), 0.1, 0.06, 0.15, heart_mat),
                     cc.torus_obj('HearthRing', (0, -0.33, 2.35), 0.15, 0.025, heart_mat, rot=(math.pi / 2, 0, 0), major=28, minor=6)], 'Citadel_Heart')
    specs = [('root', (0, 0, 0), (0, 0, 0.6), None), ('hips', (0, 0, 1.5), (0, 0, 1.95), 'root'), ('chest', (0, 0, 1.95), (0, 0, 2.8), 'hips'),
             ('head', (0, 0, 2.85), (0, 0, 3.3), 'chest')]
    for side, s in (('l', 1), ('r', -1)):
        specs += [(f'upperarm_{side}', (s * 0.62, 0, 2.62), (s * 0.75, 0, 1.98), 'chest'),
                  (f'forearm_{side}', (s * 0.75, 0, 1.98), (s * 0.85, -0.1, 1.35), f'upperarm_{side}'),
                  (f'thigh_{side}', (s * 0.24, 0, 1.52), (s * 0.27, 0, 0.86), 'hips'),
                  (f'shin_{side}', (s * 0.27, 0, 0.86), (s * 0.28, 0.03, 0.1), f'thigh_{side}'),
                  (f'wing_{side}', (s * 0.25, 0.3, 2.65), (s * 1.0, 0.5, 3.2), 'chest')]
    arm = cc.build_armature('Citadel_Rig', specs)
    for bone, objs in parts.items():
        cc.attach_rigid(cc.join(objs, f'Citadel_{bone}'), arm, bone)
    cc.attach_rigid(heart, arm, 'chest')
    cc.attach_rigid(mask, arm, 'head')
    finish('citadel', arm, humanoid_beast_mapper)


BUILDERS = {
    'frost': lambda: build_colossus('frost'),
    'monolith': lambda: build_colossus('monolith'),
    'coral': build_coral,
    'astral': build_astral,
    'lion': build_lion,
    'dragon': lambda: build_serpent('dragon'),
    'naga': lambda: build_serpent('naga'),
    'citadel': build_citadel,
}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for key in (argv or list(BUILDERS.keys())):
        BUILDERS[key]()
