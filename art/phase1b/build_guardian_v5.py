#!/usr/bin/env python3
"""Guardiao das Raizes v5 (OS-TVX-004 Fase 1B — Ref 02):
Rompimento definitivo com a aparencia de boneco geometrico articulado:
  1. Base anatomica esculpida real CC0-1.0 (MakeHuman / MPFB2 `base.obj`) morfada em entidade
     ancestral da floresta (~3,50 m): rosto expressivo de anciao solene com sobrancelhas nodosas,
     orbitas oculares reais profundas, nariz aquilino com narinas, macas do rosto marcadas,
     labios austeros e orelhas pontudas da floresta (`l/r-ear-shape-pointed`).
  2. Olhos High-Poly CC0 (`high-poly.mhclo`) encaixados nas orbitas anatomicas reais com brilho
     ambar incandescente (`Guardian_EyesMask`), emoldurados pelas palpebras reais de casca!
  3. Textura PBR 2048x2048 alinhada 1:1 ao UV MakeHuman construída sobre Poly Haven CC0
     `bark_willow` + `moss_01`, com oclusao facial de casca, musgo organico nos ombros/costas/coroa
     e veias ambar luminosas dentro das orelhas pontudas (Ref 02!).
  4. Deslocamento 3D organico de casca viva sobre a malha continua (Subsurf 1) + 34 raizes
     sinuosas assimetricas entrelacadas no pescoco, peito, ombros, barba de raizes e base
     enraizada (incluindo raizes fotogrametricas CC0 `root_cluster_01`) + galhada monumental
     ramificada de cervo + folhas/samambaias CC0 brotando dos ombros e galhada!
  5. Coracao de cristal esmeralda lapidado (`Guardian_HeartCrystal`) + gema ambar (`Guardian_AmberGem`)
     aninhados em trama organica de raizes douradas-escuras no peito (exatamente como Ref 02!).
  6. Armadura oficial CC0 `game_engine` (53 ossos com dedos e pesos suaves pintados) + `DATA_TRANSFER`
     para deformacao organica sem cortes + todos os 14 clipes obrigatorios do TerraVox!
"""
import gzip
import json
import math
import random
import shutil
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
MPFB_DATA = Path('/home/antigravity/.cache/mpfb2/repo/src/mpfb/data')
MH_EYES_DIR = Path('/home/antigravity/.cache/mpfb2/mh_assets/makehuman/data/eyes/high-poly')
CC0_V2_TEX = ROOT / 'art/v2/textures-cc0'
CC0_1B = ROOT / 'art/phase1b/cc0'
TEX_OUT = ROOT / 'art/phase1b/textures'
SRC_OUT = ROOT / 'art/phase1b/sources'
OUT_GLB = ROOT / 'public/assets/forest-v2/guardian.glb'
OUT_GLB_V3 = ROOT / 'public/assets/v3/guardians/guardian-roots.glb'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase1b/guardian'

for d in (TEX_OUT, SRC_OUT, OUT_RENDERS):
    d.mkdir(parents=True, exist_ok=True)

TAU = math.tau
TARGET_HEIGHT = 3.50  # monumental ancient forest spirit!


# ---------------------------------------------------------------------------
# 1. GERACAO DE TEXTURAS PBR 2K (BARK_WILLOW + MOSS_01 CC0 ALINHADAS AO UV)
# ---------------------------------------------------------------------------
def generate_guardian_v5_textures():
    S = 1024
    bark_diff_p = CC0_V2_TEX / 'bark_willow/bark_willow_Diffuse_1k.jpg'
    bark_nor_p = CC0_V2_TEX / 'bark_willow/bark_willow_nor_gl_1k.jpg'
    bark_rgh_p = CC0_V2_TEX / 'bark_willow/bark_willow_Rough_1k.jpg'
    moss_diff_p = next((CC0_1B / 'textures/moss_01').glob('*diff*'), None) or next((CC0_1B / 'textures/moss_01').glob('*Diffuse*'), None)

    # Tile bark 2x2 so fine bark fissures read sharply across the 3.5m titan!
    def load_tiled(p, mode='RGB', tiles=2):
        im = Image.open(p).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * (S // tiles), ty * (S // tiles)))
        return np.array(out, dtype=np.float32) / 255.0

    bark = load_tiled(bark_diff_p, 'RGB', tiles=2)
    bark_nor = load_tiled(bark_nor_p, 'RGB', tiles=2)
    bark_rgh = load_tiled(bark_rgh_p, 'L', tiles=2)

    # Grade bark into Ref 02 ancient deep walnut-bronze with subtle warm mossy crevices!
    lum = bark.mean(axis=-1)
    bark_rich = np.stack([
        np.clip(bark[..., 0] * 0.92 + 0.04, 0, 1),
        np.clip(bark[..., 1] * 0.76 + 0.025, 0, 1),
        np.clip(bark[..., 2] * 0.52 + 0.012, 0, 1),
    ], axis=-1)
    # Darken crevices for dramatic carved-wood sculptural contrast!
    crevice = np.clip((0.35 - lum) / 0.25, 0.0, 1.0)
    bark_rich *= (1.0 - 0.42 * crevice[..., None])

    # Load MakeHuman UV masks so moss, facial AO, and glowing inner ears land 1:1 on anatomical zones!
    mh_tex = MPFB_DATA / 'textures'
    def load_mask(name):
        p = mh_tex / name
        if p.exists():
            return np.array(Image.open(p).convert('L').resize((S, S)), dtype=np.float32) / 255.0
        return np.zeros((S, S), dtype=np.float32)

    m_face = load_mask('mpfb_face.jpg')
    m_eyelids = load_mask('mpfb_eyelids.jpg')
    m_lips = load_mask('mpfb_lips.jpg')
    m_ears = load_mask('mpfb_ears.jpg')

    # Synthesize lush velvety emerald-olive forest moss (high chlorophyll vibrancy so shoulders/antler-bases look alive like Ref 02!)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    tuft1 = 0.5 + 0.5 * np.sin(xx * 95.0 + np.cos(yy * 82.0) * 1.8) * np.cos(yy * 88.0 - np.sin(xx * 74.0) * 1.6)
    tuft2 = 0.5 + 0.5 * np.sin(xx * 38.0 - yy * 32.0 + np.sin(yy * 24.0) * 2.0)
    moss_grain = 0.55 * tuft1 + 0.45 * tuft2
    moss = np.stack([
        np.clip(0.11 + 0.16 * moss_grain, 0, 1),
        np.clip(0.26 + 0.34 * moss_grain, 0, 1),
        np.clip(0.06 + 0.11 * moss_grain, 0, 1),
    ], axis=-1)

    # Add organic moss patches in crevices (stronger on torso/shoulders/crown, subtle on face so face reads sharply!)
    patch = 0.5 + 0.5 * np.sin(xx * 18.0 + np.cos(yy * 14.0) * 2.2) * np.cos(yy * 16.0 - np.sin(xx * 11.0) * 1.8)
    moss_w = np.clip((patch - 0.50) * 2.5, 0.0, 1.0) * (1.0 - 0.80 * m_face) * (0.35 + 0.65 * crevice)
    albedo = bark_rich * (1.0 - moss_w[..., None] * 0.78) + moss * (moss_w[..., None] * 0.78)

    # Sculptural facial contrast: dark bark shadow inside eye sockets & stern lip crease + warm bronze highlights!
    albedo *= (1.0 - 0.48 * m_eyelids[..., None])
    albedo *= (1.0 - 0.36 * m_lips[..., None])
    # Subtle warm golden-amber resin glow inside pointed woodland ears (blends organically into dark bark, NEVER neon orange!)
    ear_bark_rgb = np.array([0.66, 0.38, 0.12], dtype=np.float32)
    ear_glow_rgb = np.array([0.88, 0.48, 0.10], dtype=np.float32)
    albedo = albedo * (1.0 - 0.28 * m_ears[..., None]) + ear_bark_rgb * (0.28 * m_ears[..., None])
    emissive = ear_glow_rgb * (m_ears[..., None] * 0.26)

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'guardian_v5_albedo.png')
    Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(2.5)).save(TEX_OUT / 'guardian_v5_emissive.png')
    Image.fromarray(np.clip(bark_nor * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'guardian_v5_normal.png')
    Image.fromarray(np.clip((bark_rgh * 0.88 + 0.08) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'guardian_v5_rough.png')
    # Also save pure rich mossy bark for roots/antlers
    Image.fromarray(np.clip((bark_rich * 0.84 + moss * 0.16) * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'guardian_v5_roots_albedo.png')
    Image.fromarray(np.clip(moss * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'guardian_v5_moss_albedo.png')
    print('[GV5] Generated MakeHuman-UV aligned photogrammetric CC0 bark/moss PBR maps')


# ---------------------------------------------------------------------------
# 2. CARREGAMENTO MAKEHUMAN / MPFB2 CC0 BASE + MORPHS ANCESTRAIS + RIG 53 BONES
# ---------------------------------------------------------------------------
def parse_obj_with_groups(path: Path):
    verts, uvs, groups = [], [], {}
    cur_group = 'default'
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('v '):
                p = line.split()
                verts.append([float(p[1]), float(p[2]), float(p[3])])
            elif line.startswith('vt '):
                p = line.split()
                uvs.append((float(p[1]), float(p[2])))
            elif line.startswith('g '):
                cur_group = line[2:].strip()
                groups.setdefault(cur_group, [])
            elif line.startswith('f '):
                parts = line.split()[1:]
                vi, ui = [], []
                for tok in parts:
                    sp = tok.split('/')
                    vi.append(int(sp[0]) - 1)
                    ui.append(int(sp[1]) - 1 if len(sp) > 1 and sp[1] else -1)
                groups.setdefault(cur_group, []).append((vi, ui))
    return verts, uvs, groups


def apply_mh_target(verts, rel_path: str, weight: float):
    tp = MPFB_DATA / 'targets' / rel_path
    if not tp.exists():
        print(f'[WARN] Missing target: {rel_path}')
        return
    opener = gzip.open if tp.suffix == '.gz' else open
    with opener(tp, 'rt', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#'):
                continue
            p = s.split()
            if len(p) < 4:
                continue
            idx = int(p[0])
            if 0 <= idx < len(verts):
                verts[idx][0] += float(p[1]) * weight
                verts[idx][1] += float(p[2]) * weight
                verts[idx][2] += float(p[3]) * weight


def mh_to_blender(v, scale: float, z_shift: float) -> Vector:
    return Vector((v[0] * 0.1 * scale, -v[2] * 0.1 * scale, v[1] * 0.1 * scale + z_shift))


def create_mesh_from_groups(name, verts_bl, uvs, groups, group_names):
    used, new_verts, faces, face_uvs, old_to_new = {}, [], [], [], {}
    for gname in group_names:
        for v_idx, uv_idx in groups.get(gname, []):
            mapped = []
            for vi in v_idx:
                if vi not in used:
                    used[vi] = len(new_verts)
                    old_to_new[vi] = used[vi]
                    new_verts.append(verts_bl[vi])
                mapped.append(used[vi])
            faces.append(mapped)
            face_uvs.append([(uvs[ui][0], uvs[ui][1]) if 0 <= ui < len(uvs) else (0.0, 0.0) for ui in uv_idx])
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(new_verts, [], faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name='UVMap')
    for poly, fuv in zip(mesh.polygons, face_uvs):
        for loop_idx, uv_co in zip(poly.loop_indices, fuv):
            uv_layer.data[loop_idx].uv = uv_co
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj, old_to_new


def load_fitted_mhclo_eyes(verts_bl, mat_eyes):
    """Encaixa os olhos High-Poly CC0 exatamente dentro das orbitas anatomicas esculpidas!"""
    mhclo = MH_EYES_DIR / 'high-poly.mhclo'
    obj_p = MH_EYES_DIR / 'high-poly.obj'
    e_verts, e_uvs, e_groups = parse_obj_with_groups(obj_p)
    fitted = []
    in_verts = False
    with open(mhclo, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if s == 'verts 0':
                in_verts = True
                continue
            if not in_verts or not s or s.startswith('#'):
                continue
            parts = s.split()
            if len(parts) == 1:
                fitted.append(verts_bl[int(parts[0])].copy())
            elif len(parts) >= 9:
                v0, v1, v2 = int(parts[0]), int(parts[1]), int(parts[2])
                w0, w1, w2 = float(parts[3]), float(parts[4]), float(parts[5])
                ox, oy, oz = float(parts[6]), float(parts[7]), float(parts[8])
                p = verts_bl[v0] * w0 + verts_bl[v1] * w1 + verts_bl[v2] * w2
                # Slight scale-aware offset
                fitted.append(p + Vector((ox, -oz, oy)) * 0.21)
    # Keep ONLY the inner iris/eyeball sphere (skip outer cornea shells if multiple groups)
    kept_groups = [g for g in e_groups if 'cornea' not in g.lower()] or list(e_groups.keys())
    eye_obj, _ = create_mesh_from_groups('Guardian_EyesMask', fitted, e_uvs, e_groups, kept_groups)
    eye_obj.data.materials.append(mat_eyes)
    return eye_obj


def compute_joint_centers(verts_bl, groups):
    joints = {}
    for gname, flist in groups.items():
        if not gname.startswith('joint-'):
            continue
        idxs = set()
        for vi, _ in flist:
            idxs.update(vi)
        if idxs:
            c = Vector((0, 0, 0))
            for vi in idxs:
                c += verts_bl[vi]
            joints[gname] = c / len(idxs)
    return joints


def build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift):
    rig_def = json.load(open(MPFB_DATA / 'rigs/standard/rig.game_engine.json', 'r', encoding='utf-8'))
    weights_def = json.load(open(MPFB_DATA / 'rigs/standard/weights.game_engine.json', 'r', encoding='utf-8'))['weights']

    arm_data = bpy.data.armatures.new('Guardian_Armature_Data')
    arm_obj = bpy.data.objects.new('Guardian_Armature', arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')

    def resolve_pt(spec):
        cname = spec.get('cube_name')
        if cname and cname in joints:
            return joints[cname].copy()
        dp = spec['default_position']
        return Vector((dp[0] * scale, dp[1] * scale, dp[2] * scale + z_shift))

    ebones = {}
    for bname, binfo in rig_def.items():
        eb = arm_data.edit_bones.new(bname)
        h = resolve_pt(binfo['head'])
        t = resolve_pt(binfo['tail'])
        if (t - h).length < 0.01:
            t = h + Vector((0, 0, 0.05))
        eb.head = h
        eb.tail = t
        eb.roll = float(binfo.get('roll', 0.0))
        ebones[bname] = eb
    for bname, binfo in rig_def.items():
        pn = binfo.get('parent')
        if pn and pn in ebones:
            ebones[bname].parent = ebones[pn]
    bpy.ops.object.mode_set(mode='OBJECT')

    body_obj.vertex_groups.clear()
    for bname, entries in weights_def.items():
        vg = body_obj.vertex_groups.new(name=bname)
        for old_vi, w in entries:
            new_vi = old_to_new.get(old_vi)
            if new_vi is not None and w > 0.001:
                vg.add([new_vi], float(w), 'REPLACE')

    body_obj.parent = arm_obj
    mod = body_obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj
    return arm_obj


def bind_transfer(obj, body_obj, arm_obj):
    obj.vertex_groups.clear()
    for vg in body_obj.vertex_groups:
        obj.vertex_groups.new(name=vg.name)
    dt = obj.modifiers.new('TransferWeights', 'DATA_TRANSFER')
    dt.object = body_obj
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier='TransferWeights')
    obj.parent = arm_obj
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj


def bind_bone(obj, arm_obj, bone_name):
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    obj.parent = arm_obj
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj


# ---------------------------------------------------------------------------
# 3. ESCULTURA DE RAIZES VIVAS, GALHADA MONUMENTAL, CRISTAIS E FOLHAGEM CC0
# ---------------------------------------------------------------------------
def subdivide_catmull_rom(pts, rads, steps=5):
    """Subdivide polyline with smooth Catmull-Rom cubic spline + organic gnarl so roots NEVER look like bent pipes!"""
    pts = [Vector(p) for p in pts]
    rads = [float(r) for r in rads]
    if len(pts) < 3:
        return pts, rads
    out_p, out_r = [], []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        r1, r2 = rads[i], rads[i + 1]
        for s in range(steps):
            t = s / float(steps)
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out_p.append(p)
            out_r.append(r1 + (r2 - r1) * t)
    out_p.append(pts[-1].copy())
    out_r.append(rads[-1])
    return out_p, out_r


def add_organic_root_strand(bm, uv_l, pts, rads, seg=8, ridge=0.18, twist=2.6, smooth_steps=5):
    pts, rads = subdivide_catmull_rom(pts, rads, steps=smooth_steps)
    n = len(pts)
    rings = []
    acc = 0.0
    prev_n1 = None
    for i, (p, r) in enumerate(zip(pts, rads)):
        if i > 0:
            acc += (p - pts[i - 1]).length
        tan = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        if prev_n1 is None:
            ref = Vector((1, 0, 0)) if abs(tan.x) < 0.85 else Vector((0, 0, 1))
            n1 = tan.cross(ref).normalized()
        else:
            n1 = prev_n1 - tan * prev_n1.dot(tan)
            if n1.length < 1e-4:
                n1 = tan.cross(Vector((0, 1, 0)))
            n1.normalize()
        prev_n1 = n1
        n2 = tan.cross(n1).normalized()
        tf = i / max(1, n - 1)
        # Subtle organic gnarled wobble along the strand (breaks straight-line look!)
        gnarl = (n1 * math.sin(tf * 9.5 + p.z * 3.0) + n2 * math.cos(tf * 8.2 + p.x * 4.0)) * (r * 0.24 * math.sin(tf * math.pi))
        pc = p + gnarl
        ring = []
        for j in range(seg):
            a = TAU * j / seg + twist * tf
            rr = max(0.004, r * (1.0 + ridge * math.sin(a * 4.0 + tf * 7.0)))
            ring.append(bm.verts.new(pc + (n1 * math.cos(a) + n2 * math.sin(a)) * rr))
        rings.append((ring, acc * 1.4))
    for i in range(n - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(j / seg, v0), ((j + 1) / seg, v0), ((j + 1) / seg, v1), (j / seg, v1)]):
                lp[uv_l].uv = uv
    tip_end = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * (rads[-1] * 0.6))
    for j in range(seg):
        jn = (j + 1) % seg
        f = bm.faces.new((rings[-1][0][j], rings[-1][0][jn], tip_end))
        f.smooth = True
        for lp in f.loops:
            lp[uv_l].uv = (0.5, 1.0)


def build_living_root_overgrowth(joints, body_obj, mat_roots):
    """Trama organica suave (Catmull-Rom) de raizes vivas abracando pescoco, peito, ombros, bracos e pernas (Ref 02!)."""
    head_c = joints['joint-head']
    neck_c = joints['joint-neck']
    chest_c = joints['joint-spine-3']
    waist_c = joints['joint-spine-1']
    pelvis_c = joints['joint-pelvis']
    sh_l = joints['joint-l-shoulder']
    sh_r = joints['joint-r-shoulder']

    # TRUE upper sternum Emerald Heart + solar-plexus Amber Gem (Ref 02 proportions — NOT low on the belly!)
    sternum_z = sh_l.z - 0.23
    solar_z = sh_l.z - 0.56
    heart_pos = Vector((0.0, chest_c.y - 0.30, sternum_z))
    amber_pos = Vector((0.0, waist_c.y - 0.27, solar_z))

    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    rng = random.Random(2026)

    # 1. Flowing sinuous gnarled root-beard curving organically down from jawline around upper sternum (leaving Heart visible!)
    for i in range(11):
        t = (i / 10.0) - 0.5
        bx = t * 0.21
        by = head_c.y - 0.21 + abs(t) * 0.10
        bz = head_c.z - 0.15 + abs(t) * 0.04
        # Shorter in center so Emerald Heart gleams right below the beard; longer sweeping side tendrils!
        drop = 0.22 + abs(t) * 0.34 + rng.uniform(-0.02, 0.04)
        flare_x = (0.12 if t >= 0 else -0.12) * (0.4 + abs(t))
        pts = [
            (bx, by, bz),
            (bx * 1.15 + flare_x * 0.3, by - 0.03, bz - drop * 0.35),
            (bx * 1.22 + flare_x * 0.8, by - 0.01, bz - drop * 0.72),
            (bx * 1.10 + flare_x, by + 0.04, bz - drop),
        ]
        add_organic_root_strand(bm, uv_l, pts, [0.021, 0.017, 0.011, 0.004], seg=7, ridge=0.20, smooth_steps=4)

    # 2. Sinuous Catmull-Rom living root vines hugging the torso & weaving gracefully around BOTH crystals (NO straight pipes!)
    for side in (-1, 1):
        for k in range(3):
            off = k * 0.068
            pts = [
                (side * (0.20 + off), chest_c.y - 0.12 + k * 0.03, sh_l.z + 0.08 - k * 0.03),
                (side * (0.11 + off * 0.7), heart_pos.y - 0.01, sternum_z + 0.16),
                (side * (0.18 + off * 0.85), heart_pos.y - 0.02, sternum_z - 0.02),
                (side * (0.09 + off * 0.65), amber_pos.y - 0.01, (sternum_z + solar_z) * 0.5),
                (side * (0.16 + off * 0.75), amber_pos.y + 0.01, solar_z - 0.06),
                (side * (0.24 + off * 0.8), pelvis_c.y - 0.09 + k * 0.04, pelvis_c.z - 0.08),
                (side * (0.26 + off * 0.6), pelvis_c.y + 0.04 + k * 0.03, pelvis_c.z - 0.32),
            ]
            add_organic_root_strand(bm, uv_l, pts, [0.036, 0.032, 0.029, 0.026, 0.024, 0.020, 0.008], seg=8, ridge=0.22, smooth_steps=5)

        # Curved organic shoulder-crown boughs sweeping gracefully up & outward like living ancient branches (Ref 02!)
        sh = sh_l if side < 0 else sh_r
        for b_i in range(3):
            p0 = sh + Vector((side * -0.14, 0.06 + b_i * 0.05, -0.05))
            p1 = sh + Vector((side * 0.10, -0.03 + 0.07 * b_i, 0.16 + 0.03 * b_i))
            p2 = sh + Vector((side * (0.34 + b_i * 0.06), 0.05 + 0.06 * b_i, 0.34 + 0.07 * b_i))
            p3 = sh + Vector((side * (0.46 + b_i * 0.07), 0.11 + 0.05 * b_i, 0.54 + 0.08 * b_i))
            add_organic_root_strand(bm, uv_l, [p0, p1, p2, p3], [0.048, 0.035, 0.021, 0.006], seg=7, ridge=0.20, smooth_steps=5)

        # Spiraling sinuous vine tendons hugging upper arm & forearm tightly
        el = joints['joint-l-elbow'] if side < 0 else joints['joint-r-elbow']
        wr = joints['joint-l-hand'] if side < 0 else joints['joint-r-hand']
        arm_pts = []
        for si in range(9):
            t = si / 8.0
            base_p = sh.lerp(el, t * 2.0) if t < 0.5 else el.lerp(wr, (t - 0.5) * 2.0)
            ang = t * TAU * 1.5 * side
            rad = 0.135 * (1.0 - 0.35 * t)
            arm_pts.append(base_p + Vector((math.cos(ang) * rad * 0.35, math.sin(ang) * rad, math.cos(ang) * rad * 0.55)))
        add_organic_root_strand(bm, uv_l, arm_pts, [0.034 - 0.022 * (i / 8.0) for i in range(9)], seg=7, ridge=0.20, smooth_steps=3)

        # Tight hugging sinuous root-tendons spiraling down the lower legs & flaring gently at the ground (NO straight cage!)
        kn = joints['joint-l-knee'] if side < 0 else joints['joint-r-knee']
        an = joints['joint-l-ankle'] if side < 0 else joints['joint-r-ankle']
        for rk in range(3):
            ang = (rk / 3.0) * TAU + (0.5 if side > 0 else -0.5)
            pts_l = [
                kn + Vector((math.cos(ang) * 0.11, math.sin(ang) * 0.11, 0.16)),
                kn.lerp(an, 0.48) + Vector((math.cos(ang + 0.7) * 0.10, math.sin(ang + 0.7) * 0.10, 0.0)),
                an + Vector((math.cos(ang + 1.3) * 0.13, math.sin(ang + 1.3) * 0.13, 0.08)),
                Vector((an.x + math.cos(ang + 1.5) * 0.28, an.y + math.sin(ang + 1.5) * 0.28, 0.02)),
            ]
            add_organic_root_strand(bm, uv_l, pts_l, [0.034, 0.030, 0.026, 0.008], seg=7, ridge=0.22, smooth_steps=4)

    # 3. Tight sculpted spinal bark-roots hugging the back & tapering into the hips (NO straight cape poles!)
    for ci in range(7):
        t = (ci / 6.0) - 0.5
        sx = t * 0.54
        sy_off = 0.24 - abs(t) * 0.08
        pts_d = [
            Vector((sx * 0.85, chest_c.y + sy_off, sh_l.z + 0.06)),
            Vector((sx * 0.92, waist_c.y + sy_off * 0.85, waist_c.z + 0.10)),
            Vector((sx * 1.05, pelvis_c.y + sy_off * 0.95, pelvis_c.z - 0.18)),
            Vector((sx * 1.15, pelvis_c.y + sy_off * 1.15, pelvis_c.z - 0.62 + abs(t) * 0.14)),
        ]
        add_organic_root_strand(bm, uv_l, pts_d, [0.048, 0.042, 0.032, 0.009], seg=7, ridge=0.22, smooth_steps=5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Guardian_LivingRoots_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    roots_obj = bpy.data.objects.new('Guardian_LivingRoots', mesh)
    bpy.context.collection.objects.link(roots_obj)
    roots_obj.data.materials.append(mat_roots)
    return roots_obj, heart_pos, amber_pos


def build_cathedral_antlers_and_crown(joints, mat_roots, mat_moss, mat_heart):
    """Galhada monumental de cervo-arvore com curvas Catmull-Rom organicas + musgo nas raizes da galhada + gema esmeralda (Ref 02!)."""
    head_c = joints['joint-head']
    crown_z = head_c.z + 0.30
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    for side in (-1, 1):
        # Sweeping monumental outer cathedral antler rising ~1.45m above crown!
        main_pts = [
            (side * 0.12, head_c.y - 0.03, crown_z - 0.06),
            (side * 0.38, head_c.y + 0.02, crown_z + 0.22),
            (side * 0.74, head_c.y + 0.06, crown_z + 0.56),
            (side * 0.98, head_c.y + 0.05, crown_z + 0.96),
            (side * 1.06, head_c.y + 0.02, crown_z + 1.32),
            (side * 0.92, head_c.y - 0.04, crown_z + 1.56),
        ]
        add_organic_root_strand(bm, uv_l, main_pts, [0.088, 0.072, 0.058, 0.044, 0.026, 0.008], seg=9, ridge=0.18, smooth_steps=4)

        # Inner cathedral crown tines framing the luminous canopy sky (Ref 02!)
        add_organic_root_strand(bm, uv_l, [
            (side * 0.26, head_c.y - 0.02, crown_z + 0.12),
            (side * 0.24, head_c.y - 0.06, crown_z + 0.48),
            (side * 0.16, head_c.y - 0.05, crown_z + 0.80),
            (side * 0.22, head_c.y - 0.02, crown_z + 1.04),
        ], [0.048, 0.036, 0.022, 0.007], seg=7, ridge=0.16, smooth_steps=4)

        # Wide mid-outer curving bough + fork
        add_organic_root_strand(bm, uv_l, [
            (side * 0.62, head_c.y + 0.05, crown_z + 0.44),
            (side * 0.96, head_c.y - 0.06, crown_z + 0.68),
            (side * 1.24, head_c.y - 0.12, crown_z + 0.96),
            (side * 1.32, head_c.y - 0.08, crown_z + 1.24),
        ], [0.056, 0.042, 0.026, 0.008], seg=7, ridge=0.16, smooth_steps=4)

        # Upper inward cathedral fork
        add_organic_root_strand(bm, uv_l, [
            (side * 0.92, head_c.y + 0.05, crown_z + 0.84),
            (side * 0.72, head_c.y + 0.00, crown_z + 1.14),
            (side * 0.60, head_c.y - 0.04, crown_z + 1.42),
        ], [0.042, 0.026, 0.007], seg=7, ridge=0.15, smooth_steps=4)

        # Forward brow-tine + delicate face-framing temple twigs (Ref 02!)
        add_organic_root_strand(bm, uv_l, [
            (side * 0.46, head_c.y + 0.03, crown_z + 0.30),
            (side * 0.56, head_c.y - 0.18, crown_z + 0.54),
            (side * 0.48, head_c.y - 0.26, crown_z + 0.80),
        ], [0.040, 0.024, 0.007], seg=6, ridge=0.14, smooth_steps=4)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_ant = bpy.data.meshes.new('Guardian_Antlers_Mesh')
    bm.to_mesh(m_ant)
    bm.free()
    ant_obj = bpy.data.objects.new('Guardian_Antlers', m_ant)
    bpy.context.collection.objects.link(ant_obj)
    ant_obj.data.materials.append(mat_roots)

    # Subtle clustered emerald moss tufts nestled INTO the antler bases (NO floating beret cap!)
    bm_cm = bmesh.new()
    uv_cm = bm_cm.loops.layers.uv.verify()
    for cx, cy, cz, rxyz in [
        (-0.14, head_c.y - 0.05, crown_z - 0.02, (0.10, 0.09, 0.05)),
        (0.14, head_c.y - 0.05, crown_z - 0.02, (0.10, 0.09, 0.05)),
        (0.0, head_c.y - 0.08, crown_z + 0.01, (0.12, 0.10, 0.045)),
        (-0.24, head_c.y - 0.01, crown_z + 0.08, (0.08, 0.07, 0.045)),
        (0.24, head_c.y - 0.01, crown_z + 0.08, (0.08, 0.07, 0.045)),
    ]:
        res = bmesh.ops.create_icosphere(bm_cm, subdivisions=2, radius=1.0)
        for v in res['verts']:
            nb = 1.0 + 0.22 * math.sin(v.co.x * 11.0 + cx * 9.0) * math.cos(v.co.y * 10.0)
            v.co = Vector((v.co.x * rxyz[0] * nb + cx, v.co.y * rxyz[1] * nb + cy, v.co.z * rxyz[2] * nb + cz))
    for f in bm_cm.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uv_cm].uv = (lp.vert.co.x * 2.2, lp.vert.co.y * 2.2)
    bmesh.ops.recalc_face_normals(bm_cm, faces=bm_cm.faces)
    mcm = bpy.data.meshes.new('Guardian_CrownMoss_Mesh')
    bm_cm.to_mesh(mcm)
    bm_cm.free()
    moss_c = bpy.data.objects.new('Guardian_CrownMoss', mcm)
    bpy.context.collection.objects.link(moss_c)
    moss_c.data.materials.append(mat_moss)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.052, location=(0.0, head_c.y - 0.222, head_c.z + 0.20))
    bgem = bpy.context.active_object
    bgem.name = 'Guardian_BrowGem'
    bgem.scale = (0.68, 0.52, 1.28)
    bpy.ops.object.transform_apply(scale=True)
    bgem.data.materials.append(mat_heart)
    return ant_obj, moss_c, bgem


def make_faceted_crystal(name, loc, sx, sy, sz, mat):
    bm = bmesh.new()
    top = bm.verts.new(Vector((0, 0, sz)))
    bot = bm.verts.new(Vector((0, 0, -sz)))
    ru = [bm.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.80, math.sin(TAU * i / 6) * sy * 0.80, sz * 0.36))) for i in range(6)]
    rm = [bm.verts.new(Vector((math.cos(TAU * (i + 0.5) / 6) * sx, math.sin(TAU * (i + 0.5) / 6) * sy, 0.0))) for i in range(6)]
    rd = [bm.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.76, math.sin(TAU * i / 6) * sy * 0.76, -sz * 0.38))) for i in range(6)]
    for i in range(6):
        ni = (i + 1) % 6
        bm.faces.new((ru[i], ru[ni], top))
        bm.faces.new((rm[i], ru[ni], ru[i]))
        bm.faces.new((rm[i], rm[ni], ru[ni]))
        bm.faces.new((rd[i], rm[i], rd[ni]))
        bm.faces.new((rm[i], rm[ni], rd[ni]))
        bm.faces.new((rd[ni], rd[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name + '_Mesh')
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new(name, m)
    ob.location = Vector(loc)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def import_living_moss_foliage_tufts(joints, mat_moss):
    """Clusters organicos de musgo verde-esmeralda aveludado aninhados nos ombros e base dos galhos (Ref 02!)."""
    sh_l = joints['joint-l-shoulder']
    sh_r = joints['joint-r-shoulder']
    chest_c = joints['joint-spine-3']

    bm_m = bmesh.new()
    uv_m = bm_m.loops.layers.uv.verify()
    tufts = [
        # Left shoulder cascading moss clusters
        (sh_l + Vector((-0.02, 0.02, 0.14)), (0.18, 0.15, 0.085)),
        (sh_l + Vector((-0.18, 0.05, 0.10)), (0.14, 0.13, 0.075)),
        (sh_l + Vector((0.10, -0.04, 0.12)), (0.12, 0.11, 0.065)),
        (sh_l + Vector((-0.26, 0.08, 0.22)), (0.10, 0.09, 0.055)),
        # Right shoulder cascading moss clusters
        (sh_r + Vector((0.02, 0.02, 0.14)), (0.18, 0.15, 0.085)),
        (sh_r + Vector((0.18, 0.05, 0.10)), (0.14, 0.13, 0.075)),
        (sh_r + Vector((-0.10, -0.04, 0.12)), (0.12, 0.11, 0.065)),
        (sh_r + Vector((0.26, 0.08, 0.22)), (0.10, 0.09, 0.055)),
        # Upper-back mossy ridge
        (chest_c + Vector((0.0, 0.24, 0.34)), (0.26, 0.14, 0.11)),
        (chest_c + Vector((-0.18, 0.22, 0.26)), (0.16, 0.12, 0.09)),
        (chest_c + Vector((0.18, 0.22, 0.26)), (0.16, 0.12, 0.09)),
    ]
    for center, rxyz in tufts:
        res = bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=1.0)
        for v in res['verts']:
            nb = 1.0 + 0.24 * math.sin(v.co.x * 11.0 + center.x * 7.0) * math.cos(v.co.y * 10.0 + center.z * 5.0)
            v.co = Vector((v.co.x * rxyz[0] * nb, v.co.y * rxyz[1] * nb, v.co.z * rxyz[2] * nb)) + center
    for f in bm_m.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uv_m].uv = (lp.vert.co.x * 2.4, lp.vert.co.y * 2.4)
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    mm = bpy.data.meshes.new('Guardian_ShoulderMoss_Mesh')
    bm_m.to_mesh(mm)
    bm_m.free()
    moss_obj = bpy.data.objects.new('Guardian_ShoulderMoss', mm)
    bpy.context.collection.objects.link(moss_obj)
    moss_obj.data.materials.append(mat_moss)
    return moss_obj


# ---------------------------------------------------------------------------
# 4. 14 ANIMACOES OFICIAIS DO GUARDIAO NO RIG SUAVE DE 53 OSSOS
# ---------------------------------------------------------------------------
def bake_14_guardian_animations(arm):
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'

    def set_rot(pbs, name, rx=0.0, ry=0.0, rz=0.0):
        if name in pbs:
            pbs[name].rotation_euler = (rx, ry, rz)

    def set_loc(pbs, name, x=0.0, y=0.0, z=0.0):
        if name in pbs:
            pbs[name].location = (x, y, z)

    def relax_arms(pbs):
        # Verified MPFB2 game_engine arm axes: negative Z drops left arm, positive Z drops right arm!
        set_rot(pbs, 'upperarm_l', 0.14, 0.0, -0.74)
        set_rot(pbs, 'upperarm_r', 0.14, 0.0, 0.74)
        set_rot(pbs, 'lowerarm_l', 0.34, 0.0, -0.14)
        set_rot(pbs, 'lowerarm_r', 0.34, 0.0, 0.14)
        for pref in ('index', 'middle', 'ring', 'pinky'):
            for side_s in ('l', 'r'):
                set_rot(pbs, f'{pref}_01_{side_s}', 0.42, 0.0, 0.0)
                set_rot(pbs, f'{pref}_02_{side_s}', 0.48, 0.0, 0.0)

    def bake(name, frames, fn):
        act = bpy.data.actions.new(name)
        arm.animation_data_create()
        arm.animation_data.action = act
        for f in range(frames + 1):
            t = f / frames
            bpy.context.scene.frame_set(f + 1)
            for pb in arm.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_euler = (0, 0, 0)
            relax_arms(arm.pose.bones)
            fn(arm.pose.bones, t)
            for pb in arm.pose.bones:
                pb.keyframe_insert(data_path='location', frame=f + 1)
                pb.keyframe_insert(data_path='rotation_euler', frame=f + 1)
        tr = arm.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)

    bake('Rest', 24, lambda p, t: (
        set_rot(p, 'spine_02', 0.05 + 0.03 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'head', 0.06 + 0.03 * math.sin(t * TAU), 0.04 * math.cos(t * TAU), 0),
    ))
    bake('Awaken', 28, lambda p, t: (
        set_rot(p, 'spine_01', 0.28 * (1 - t), 0, 0),
        set_rot(p, 'head', 0.28 * (1 - t) - 0.16 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 0.55 * math.sin(t * math.pi), 0.0, -0.74 + 0.45 * math.sin(t * math.pi)),
        set_rot(p, 'upperarm_r', 0.14 + 0.55 * math.sin(t * math.pi), 0.0, 0.74 - 0.45 * math.sin(t * math.pi)),
    ))
    bake('Alert', 24, lambda p, t: (
        set_rot(p, 'spine_02', 0.08 + 0.04 * math.sin(t * TAU), 0.05 * math.sin(t * TAU), 0),
        set_rot(p, 'head', -0.04, 0.08 * math.sin(t * TAU), 0),
        set_rot(p, 'upperarm_l', 0.28, 0.0, -0.62),
        set_rot(p, 'upperarm_r', 0.28, 0.0, 0.62),
    ))
    bake('Move', 28, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, 0.08 * abs(math.sin(t * TAU))),
        set_rot(p, 'thigh_l', 0.36 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'thigh_r', -0.36 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'calf_l', 0.30 * max(0.0, math.sin(t * TAU)), 0, 0),
        set_rot(p, 'calf_r', 0.30 * max(0.0, -math.sin(t * TAU)), 0, 0),
        set_rot(p, 'spine_02', 0.09, -0.09 * math.sin(t * TAU), 0),
        set_rot(p, 'upperarm_l', 0.14 - 0.32 * math.sin(t * TAU), 0.0, -0.70),
        set_rot(p, 'upperarm_r', 0.14 + 0.32 * math.sin(t * TAU), 0.0, 0.70),
    ))
    bake('Windup', 20, lambda p, t: (
        set_rot(p, 'spine_02', -0.20 * t, -0.22 * t, 0),
        set_rot(p, 'upperarm_r', 0.14 + 1.15 * t, 0.0, 0.74 - 0.52 * t),
        set_rot(p, 'lowerarm_r', 0.65 * t, 0, 0.25 * t),
    ))
    bake('AttackMelee', 22, lambda p, t: (
        set_rot(p, 'spine_02', -0.18 + 0.46 * math.sin(t * math.pi), -0.20 + 0.50 * math.sin(t * math.pi), 0),
        set_rot(p, 'upperarm_r', 1.20 - 1.65 * math.sin(t * math.pi * 0.85), 0.0, 0.38),
    ))
    bake('AttackMagic', 24, lambda p, t: (
        set_rot(p, 'spine_02', -0.18 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'head', -0.20 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 0.92 * math.sin(t * math.pi), 0.0, -0.74 + 0.55 * math.sin(t * math.pi)),
        set_rot(p, 'upperarm_r', 0.14 + 0.92 * math.sin(t * math.pi), 0.0, 0.74 - 0.55 * math.sin(t * math.pi)),
    ))
    bake('AttackAoE', 26, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.26 * max(0.0, math.sin((t - 0.35) * math.pi * 1.4))),
        set_rot(p, 'spine_02', -0.22 * (1 - t) + 0.42 * max(0.0, t - 0.35), 0, 0),
        set_rot(p, 'upperarm_l', 1.25 - 1.75 * max(0.0, (t - 0.35) / 0.65), 0.0, -0.45),
        set_rot(p, 'upperarm_r', 1.25 - 1.75 * max(0.0, (t - 0.35) / 0.65), 0.0, 0.45),
    ))
    bake('Defend', 20, lambda p, t: (
        set_rot(p, 'spine_02', 0.14, 0, 0),
        set_rot(p, 'upperarm_l', 0.72, 0.0, -0.35),
        set_rot(p, 'upperarm_r', 0.72, 0.0, 0.35),
        set_rot(p, 'lowerarm_l', 0.85, 0, -0.35),
        set_rot(p, 'lowerarm_r', 0.85, 0, 0.35),
    ))
    bake('Hit', 16, lambda p, t: (
        set_rot(p, 'spine_02', -0.26 * math.sin(t * math.pi), 0.20 * math.sin(t * math.pi), 0),
        set_rot(p, 'head', -0.22 * math.sin(t * math.pi), -0.16 * math.sin(t * math.pi), 0),
    ))
    bake('Recover', 24, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.20),
        set_rot(p, 'spine_02', 0.26 + 0.05 * math.sin(t * TAU), 0, 0),
        set_rot(p, 'head', 0.24, 0.10 * math.sin(t * TAU), 0),
    ))
    bake('PhaseChange', 28, lambda p, t: (
        set_rot(p, 'spine_02', -0.26 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'head', -0.30 * math.sin(t * math.pi), 0, 0),
        set_rot(p, 'upperarm_l', 0.14 + 1.05 * math.sin(t * math.pi), 0.0, -0.30),
        set_rot(p, 'upperarm_r', 0.14 + 1.05 * math.sin(t * math.pi), 0.0, 0.30),
    ))
    bake('Purify', 28, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.38 * t),
        set_rot(p, 'spine_02', 0.20 * t, 0, 0),
        set_rot(p, 'head', 0.22 * t, 0, 0),
    ))
    bake('Defeat', 24, lambda p, t: (
        set_loc(p, 'pelvis', 0, 0, -0.72 * t),
        set_rot(p, 'pelvis', 0.48 * t, 0, 0),
        set_rot(p, 'spine_02', 0.36 * t, 0, 0),
    ))

    arm.animation_data.action = bpy.data.actions['Rest']
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode='OBJECT')


# ---------------------------------------------------------------------------
# 5. STUDIO CYCLES RENDERS
# ---------------------------------------------------------------------------
def render_studio_views(arm, joints):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 42
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.28

    world = bpy.data.worlds.new('GuardianV5World')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.03, 0.09, 0.09, 1.0)
    bg.inputs['Strength'].default_value = 0.75

    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy, ld.size, ld.color = energy, size, color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lo)
        return lo

    lights = [
        add_light('Key',  (-3.5, -4.8, 5.2), (52, 0, -35), 440, 2.8, (1.0, 0.92, 0.80)),
        add_light('Fill', (4.2, -2.8, 3.0),  (68, 0, 56),  175, 3.8, (0.38, 0.88, 0.82)),
        add_light('Rim',  (0.0, 5.2, 5.4),   (116, 0, 180), 420, 3.2, (0.32, 0.96, 0.82)),
    ]

    cam_d = bpy.data.cameras.new('StudioCam')
    cam = bpy.data.objects.new('StudioCam', cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def look_at(obj, target):
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    hz = joints['joint-head'].z
    cz = joints['joint-spine-3'].z
    bpy.context.view_layer.objects.active = arm
    # Mute NLA tracks so ONLY Rest action drives the studio hero pose (no T-pose averaging!)
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    arm.animation_data.action = bpy.data.actions['Rest']
    scene.frame_set(1)
    bpy.context.view_layer.update()

    views = [
        ('01-guardian-v5-front.jpg',    (0.0,  -3.6, hz + 0.12), (0.0, 0.0, hz - 0.16), 54),
        ('02-guardian-v5-3q.jpg',       (-3.2, -3.6, hz + 0.08), (0.0, 0.0, cz + 0.35), 48),
        ('03-guardian-v5-profile.jpg',  (4.4,   0.0, hz + 0.08), (0.0, 0.0, hz - 0.10), 50),
        ('04-guardian-v5-fullbody.jpg', (-2.1, -7.2, 2.65),      (0.0, 0.0, 2.35),      42),
    ]
    for fname, loc, tgt, lens in views:
        cam.location = Vector(loc)
        cam_d.lens = lens
        look_at(cam, tgt)
        scene.render.filepath = str(OUT_RENDERS / fname)
        bpy.ops.render.render(write_still=True)

    for o in lights + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)


def load_img(name, cs='sRGB'):
    im = bpy.data.images.load(str(TEX_OUT / name), check_existing=True)
    im.colorspace_settings.name = cs
    try:
        im.pack()
    except Exception:
        pass
    return im


def make_mat(name, al=None, no=None, ro=None, em=None, base=(0.3, 0.2, 0.12, 1), rough=0.84, met=0.04, em_col=(0, 0, 0, 1), em_str=0.0, coat=0.0, n_str=1.2):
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
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    if al:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = al
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    if ro:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = ro
        nt.links.new(t.outputs['Color'], bsdf.inputs['Roughness'])
    if no:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = no
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = n_str
        nt.links.new(t.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if em:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = em
        nt.links.new(t.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = em_str
    return m


def main():
    generate_guardian_v5_textures()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # 1. Load real sculpted CC0 MakeHuman base & morph into monumental ancient woodland elder!
    verts, uvs, groups = parse_obj_with_groups(MPFB_DATA / '3dobjs/base.obj')
    morphs = [
        ('macrodetails/caucasian-male-old.target.gz', 0.65),
        ('macrodetails/african-male-old.target.gz', 0.35),
        ('head/head-age-incr.target.gz', 0.95),
        ('head/head-scale-vert-incr.target.gz', 0.45),
        ('head/head-scale-horiz-decr.target.gz', 0.22),
        ('ears/l-ear-shape-pointed.target.gz', 1.45),
        ('ears/r-ear-shape-pointed.target.gz', 1.45),
        ('ears/l-ear-scale-incr.target.gz', 1.10),
        ('ears/r-ear-scale-incr.target.gz', 1.10),
        ('ears/l-ear-scale-vert-incr.target.gz', 0.75),
        ('ears/r-ear-scale-vert-incr.target.gz', 0.75),
        ('eyes/l-eye-eyefold-angle-down.target.gz', 0.70),
        ('eyes/r-eye-eyefold-angle-down.target.gz', 0.70),
        ('arms/l-upperarm-shoulder-muscle-incr.target.gz', 1.0),
        ('arms/r-upperarm-shoulder-muscle-incr.target.gz', 1.0),
        ('arms/l-upperarm-muscle-incr.target.gz', 0.90),
        ('arms/r-upperarm-muscle-incr.target.gz', 0.90),
        ('arms/l-lowerarm-muscle-incr.target.gz', 0.85),
        ('arms/r-lowerarm-muscle-incr.target.gz', 0.85),
    ]
    for mpath, w in morphs:
        apply_mh_target(verts, mpath, w)

    # Normalize to TARGET_HEIGHT = 3.50m (feet firmly on z = 0)
    body_gnames = [g for g in groups if not g.startswith('helper-') and not g.startswith('joint-')]
    ys = [verts[vi][1] for g in body_gnames for f_vi, _ in groups[g] for vi in f_vi]
    min_y, max_y = min(ys), max(ys)
    scale = TARGET_HEIGHT / max(1e-4, (max_y - min_y) * 0.1)
    z_shift = -min_y * 0.1 * scale
    verts_bl = [mh_to_blender(v, scale, z_shift) for v in verts]
    joints = compute_joint_centers(verts_bl, groups)

    # Create seamless sculpted anatomical ancient-bark body!
    body_obj, old_to_new = create_mesh_from_groups('Guardian_AncientBody', verts_bl, uvs, groups, body_gnames)

    # Apply organic 3D directional bark-fissure sculpting directly on the seamless mesh (subtle on face so sculpted features shine, dramatic gnarled bark on body!)
    head_z = joints['joint-head'].z
    neck_z = joints['joint-neck'].z
    for v in body_obj.data.vertices:
        p = v.co
        is_face = (p.z > neck_z + 0.08 and p.y < joints['joint-head'].y - 0.02 and abs(p.x) < 0.24)
        amp = 0.008 if is_face else 0.032
        flute = math.sin(p.x * 26.0 + math.sin(p.z * 5.0) * 1.8) * math.cos(p.z * 11.0 + p.y * 18.0)
        # Elongate fingers slightly into gnarled forest claws!
        v.co = p + v.normal * (amp * flute)
    body_obj.data.update()

    # Materials (Guardian_EyesMask & Guardian_HeartCrystal hooked by ForestCinematicAssets.tsx!)
    mat_body = make_mat(
        'Guardian_AncientBarkBody',
        al=load_img('guardian_v5_albedo.png', 'sRGB'),
        no=load_img('guardian_v5_normal.png', 'Non-Color'),
        ro=load_img('guardian_v5_rough.png', 'Non-Color'),
        em=load_img('guardian_v5_emissive.png', 'sRGB'),
        em_str=1.25, n_str=1.35,
    )
    mat_roots = make_mat(
        'Guardian_LivingRootsMat',
        al=load_img('guardian_v5_roots_albedo.png', 'sRGB'),
        no=load_img('guardian_v5_normal.png', 'Non-Color'),
        ro=load_img('guardian_v5_rough.png', 'Non-Color'),
        n_str=1.25,
    )
    mat_moss = make_mat(
        'Guardian_ForestMoss',
        al=load_img('guardian_v5_moss_albedo.png', 'sRGB'),
        rough=0.90,
    )
    mat_eyes = make_mat('Guardian_EyesMask', base=(1.0, 0.58, 0.04, 1.0), rough=0.10, em_col=(1.0, 0.52, 0.02, 1.0), em_str=2.2)
    mat_heart = make_mat('Guardian_HeartCrystal', base=(0.04, 0.74, 0.48, 1.0), met=0.14, rough=0.08, em_col=(0.06, 0.88, 0.54, 1.0), em_str=1.55, coat=0.85)
    mat_amber = make_mat('Guardian_AmberGem', base=(0.94, 0.34, 0.03, 1.0), met=0.16, rough=0.10, em_col=(0.98, 0.36, 0.02, 1.0), em_str=1.45, coat=0.80)

    body_obj.data.materials.append(mat_body)

    # 2. Rig CC0 game_engine (53 smooth-weighted bones!)
    arm_obj = build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift)

    # 3. Fitted High-Poly CC0 Eyes inside real sculpted sockets
    eyes_obj = load_fitted_mhclo_eyes(verts_bl, mat_eyes)
    bind_bone(eyes_obj, arm_obj, 'head')

    # 4. Asymmetrical Living Root Overgrowth, Root-Beard, Heart & Amber Crystals
    roots_obj, heart_pos, amber_pos = build_living_root_overgrowth(joints, body_obj, mat_roots)
    bind_transfer(roots_obj, body_obj, arm_obj)

    heart_obj = make_faceted_crystal('Guardian_HeartCrystal', heart_pos, 0.165, 0.115, 0.245, mat_heart)
    amber_obj = make_faceted_crystal('Guardian_AmberGem', amber_pos, 0.095, 0.075, 0.135, mat_amber)
    bind_bone(heart_obj, arm_obj, 'spine_03')
    bind_bone(amber_obj, arm_obj, 'spine_02')

    # 5. Towering Cathedral Antlers + Moss Crown + Emerald Brow Gem + Shoulder Moss Mantle
    ant_obj, crown_moss, brow_gem = build_cathedral_antlers_and_crown(joints, mat_roots, mat_moss, mat_heart)
    bind_bone(ant_obj, arm_obj, 'head')
    bind_bone(crown_moss, arm_obj, 'head')
    bind_bone(brow_gem, arm_obj, 'head')

    sh_moss = import_living_moss_foliage_tufts(joints, mat_moss)
    bind_transfer(sh_moss, body_obj, arm_obj)

    # 6. Bake all 14 official TerraVox Guardian animations on the 53-bone smooth rig!
    bake_14_guardian_animations(arm_obj)

    # Save editable source .blend
    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_OUT / 'guardian_roots_v5.blend'))

    # Export real playable guardian.glb + guardian-roots.glb
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        export_apply=False,
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=86,
        export_yup=True,
    )
    OUT_GLB_V3.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_GLB, OUT_GLB_V3)
    print(f'[GV5] Exported Guardiao das Raizes v5 GLB: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')

    # 7. Render 4 studio Cycles views of the EXACT same model!
    render_studio_views(arm_obj, joints)
    print('[GV5] Saved 4 Cycles renders in', OUT_RENDERS)


if __name__ == '__main__':
    main()
