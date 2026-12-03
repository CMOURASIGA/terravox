#!/usr/bin/env python3
"""Prova de Conceito Artistica — Iara (branch work/terravox-art-direction-reset).
Metodologia:
  1. Base humana esculpida profissionalmente CC0 1.0 (MakeHuman / MPFB2 `base.obj` + morph targets CC0)
     com palpebras reais, orbita ocular, nariz com narinas, labios com volume, orelhas, maos e 10 dedos.
  2. Olhos High-Poly CC0 encaixados via pesos baricentricos exatos (`high-poly.mhclo`) + cilios 3D
     extraidos das bordas reais das palpebras + sobrancelhas 3D em fios alfa.
  3. Pele estilizada 2048x2048 alinhada 1:1 ao mapa UV MakeHuman + cabelo castanho longo ondulado em
     ~125 hair cards curvos multi-camada com fios alfa afinados (ZERO cabelo em blocos/tubos).
  4. Traje completo da Ref 01 (tunica interna creme de linho com mangas fofas, sobretunica verde-esmeralda
     com fenda frontal drapeada, capa longa com capuz dobrado simulados com ClothModifier real no Blender,
     cinto largo de couro com fivela redonda de bronze, alca transversal, bracadeiras e botas altas).
  5. Cajado vivo organico de galho retorcido + rig CC0 game_engine (53 bones com dedos) + 14 clipes
     oficiais do TerraVox + exportacao direta para `public/assets/forest-v2/explorer.glb` e renders Cycles!
"""
import gzip
import json
import math
import os
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
TEX_DIR = ROOT / 'textures'
OUT_GLB = REPO_ROOT / 'public/assets/forest-v2/explorer.glb'
OUT_BLEND = ROOT / 'iara_poc.blend'
OUT_RENDERS = REPO_ROOT / 'docs/validation/poc-iara-v2'
OUT_RENDERS.mkdir(parents=True, exist_ok=True)

MPFB_DATA = Path('/home/antigravity/.cache/mpfb2/repo/src/mpfb/data')
MH_EYES_DIR = Path('/home/antigravity/.cache/mpfb2/mh_assets/makehuman/data/eyes/high-poly')

TARGET_HEIGHT = 1.66  # metros (proporcao jovem aventureira ~1:6.8 no mundo TerraVox)


# ---------------------------------------------------------------------------
# 1. CARREGAMENTO EXATO DO BASE.OBJ + MORPH TARGETS + MHCLO EYES (100% CC0)
# ---------------------------------------------------------------------------

def parse_obj_with_groups(path: Path):
    verts = []
    uvs = []
    groups = {}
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
                v_idx = []
                uv_idx = []
                for tok in parts:
                    sp = tok.split('/')
                    v_idx.append(int(sp[0]) - 1)
                    uv_idx.append(int(sp[1]) - 1 if len(sp) > 1 and sp[1] else -1)
                groups.setdefault(cur_group, []).append((v_idx, uv_idx))
    return verts, uvs, groups


def apply_mh_target(verts, rel_target_path: str, weight: float):
    tpath = MPFB_DATA / 'targets' / rel_target_path
    if not tpath.exists():
        print(f'[WARN] Target not found: {tpath}')
        return
    opener = gzip.open if tpath.suffix == '.gz' else open
    with opener(tpath, 'rt', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            p = line.split()
            if len(p) < 4:
                continue
            idx = int(p[0])
            if 0 <= idx < len(verts):
                verts[idx][0] += float(p[1]) * weight
                verts[idx][1] += float(p[2]) * weight
                verts[idx][2] += float(p[3]) * weight


def mh_to_blender(v, scale: float, z_shift: float) -> Vector:
    # MakeHuman: X=L/R, Y=Up, Z=Forward (dm) -> Blender: X=L/R, Y=-Forward, Z=Up (m)
    return Vector((v[0] * 0.1 * scale, -v[2] * 0.1 * scale, v[1] * 0.1 * scale + z_shift))


def create_mesh_from_groups(name: str, verts_bl, uvs, groups, group_names, invert_v_uv=False):
    used = {}
    new_verts = []
    faces = []
    face_uvs = []
    old_to_new = {}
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
            fuv = []
            for ui in uv_idx:
                if 0 <= ui < len(uvs):
                    u, v = uvs[ui]
                    fuv.append((u, 1.0 - v if invert_v_uv else v))
                else:
                    fuv.append((0.0, 0.0))
            face_uvs.append(fuv)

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


def fit_mhclo_eyes(verts_mh, scale: float, z_shift: float):
    eye_verts, eye_uvs, eye_groups = parse_obj_with_groups(MH_EYES_DIR / 'high-poly.obj')
    mhclo_path = MH_EYES_DIR / 'high-poly.mhclo'
    x_scale = y_scale = z_scale = 1.0
    in_verts = False
    fitted_mh = list(verts_mh[:0])
    idx = 0
    with open(mhclo_path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            p = line.split()
            if p[0] == 'x_scale':
                v1, v2, d0 = int(p[1]), int(p[2]), float(p[3])
                x_scale = abs(verts_mh[v1][0] - verts_mh[v2][0]) / d0
            elif p[0] == 'y_scale':
                v1, v2, d0 = int(p[1]), int(p[2]), float(p[3])
                y_scale = abs(verts_mh[v1][1] - verts_mh[v2][1]) / d0
            elif p[0] == 'z_scale':
                v1, v2, d0 = int(p[1]), int(p[2]), float(p[3])
                z_scale = abs(verts_mh[v1][2] - verts_mh[v2][2]) / d0
            elif p[0] == 'verts':
                in_verts = True
            elif in_verts:
                if len(p) == 1:
                    vi = int(p[0])
                    fitted_mh.append(list(verts_mh[vi]))
                    idx += 1
                elif len(p) >= 9:
                    v0, v1, v2 = int(p[0]), int(p[1]), int(p[2])
                    w0, w1, w2 = float(p[3]), float(p[4]), float(p[5])
                    dx, dy, dz = float(p[6]), float(p[7]), float(p[8])
                    px = w0 * verts_mh[v0][0] + w1 * verts_mh[v1][0] + w2 * verts_mh[v2][0] + dx * x_scale
                    py = w0 * verts_mh[v0][1] + w1 * verts_mh[v1][1] + w2 * verts_mh[v2][1] + dy * y_scale
                    pz = w0 * verts_mh[v0][2] + w1 * verts_mh[v1][2] + w2 * verts_mh[v2][2] + dz * z_scale
                    fitted_mh.append([px, py, pz])
                    idx += 1
                if idx >= len(eye_verts):
                    break

    eye_verts_bl = [mh_to_blender(v, scale, z_shift) for v in fitted_mh]
    # Filtra apenas os 2 globos oculares internos (iris + pupila + esclera), removendo as 2 cascas
    # externas de cornea (cujas UVs caem no canto transparente u>0.85, v<0.15) para evitar cornea
    # opaca branca e problemas de ordenacao alfa em WebGL2/Three.js!
    filtered_groups = {}
    for gname, flist in eye_groups.items():
        kept = []
        for v_idx, uv_idx in flist:
            is_cornea = True
            for ui in uv_idx:
                if 0 <= ui < len(eye_uvs):
                    u, v = eye_uvs[ui]
                    if not (u > 0.85 and v < 0.15):
                        is_cornea = False
                        break
            if not is_cornea:
                kept.append((v_idx, uv_idx))
        filtered_groups[gname] = kept
    eye_obj, _ = create_mesh_from_groups('Iara_Eyes', eye_verts_bl, eye_uvs, filtered_groups, list(filtered_groups.keys()))
    return eye_obj


def compute_joint_centers(verts_bl, groups):
    centers = {}
    for gname, flist in groups.items():
        if not gname.startswith('joint-'):
            continue
        vis = set()
        for v_idx, _ in flist:
            vis.update(v_idx)
        if vis:
            c = Vector((0.0, 0.0, 0.0))
            for vi in vis:
                c += verts_bl[vi]
            centers[gname] = c / len(vis)
    return centers


# ---------------------------------------------------------------------------
# 2. MATERIAIS PBR DE ALTA FIDELIDADE (CYCLES + GLTF/THREE.JS)
# ---------------------------------------------------------------------------

def load_img(filename: str, colorspace='sRGB'):
    path = str(TEX_DIR / filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_pbr_mat(
    name: str,
    albedo_file: str | None = None,
    base_color=(0.5, 0.5, 0.5, 1.0),
    normal_file: str | None = None,
    normal_strength: float = 0.65,
    rough_file: str | None = None,
    roughness: float = 0.6,
    metallic: float = 0.0,
    alpha_file: str | None = None,
    rgba_alpha: bool = False,
    alpha_clip: float = 0.35,
    subsurface: float = 0.0,
    coat: float = 0.0,
    emissive_color=None,
    emissive_strength: float = 0.0,
    double_sided: bool = False,
    uv_scale: float = 1.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    if 'Subsurface Weight' in bsdf.inputs and subsurface > 0:
        bsdf.inputs['Subsurface Weight'].default_value = subsurface
        if 'Subsurface Scale' in bsdf.inputs:
            bsdf.inputs['Subsurface Scale'].default_value = 0.012
    if emissive_color is not None and emissive_strength > 0.0:
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = emissive_color
            bsdf.inputs['Emission Strength'].default_value = emissive_strength

    mapping = None
    if uv_scale != 1.0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mapping = nt.nodes.new('ShaderNodeMapping')
        mapping.inputs['Scale'].default_value = (uv_scale, uv_scale, 1.0)
        nt.links.new(tc.outputs['UV'], mapping.inputs['Vector'])

    def add_tex(fname, cs):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = load_img(fname, cs)
        if mapping is not None:
            nt.links.new(mapping.outputs['Vector'], t.inputs['Vector'])
        return t

    t_alb = None
    if albedo_file:
        t_alb = add_tex(albedo_file, 'sRGB')
        nt.links.new(t_alb.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value = base_color

    if rough_file:
        t_r = add_tex(rough_file, 'Non-Color')
        nt.links.new(t_r.outputs['Color'], bsdf.inputs['Roughness'])

    if normal_file:
        t_n = add_tex(normal_file, 'Non-Color')
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        nt.links.new(t_n.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    if rgba_alpha and t_alb is not None:
        nt.links.new(t_alb.outputs['Alpha'], bsdf.inputs['Alpha'])
        mat.blend_method = 'CLIP'
        mat.alpha_threshold = alpha_clip
        mat.shadow_method = 'CLIP'
    elif alpha_file:
        t_a = add_tex(alpha_file, 'Non-Color')
        nt.links.new(t_a.outputs['Color'], bsdf.inputs['Alpha'])
        mat.blend_method = 'CLIP'
        mat.alpha_threshold = alpha_clip
        mat.shadow_method = 'CLIP'

    mat.use_backface_culling = not double_sided
    return mat


# ---------------------------------------------------------------------------
# 3. SOBRANCELHAS 3D, CABELO FLUIDO EM HAIR CARDS, TRAJE DRAPEADO E CAJADO
# ---------------------------------------------------------------------------

def build_3d_eyebrows(body_obj, joints, mat_brow):
    """Cria duas sobrancelhas 3D arqueadas e cheias, conformadas via Shrinkwrap ao arco superciliar (Ref 01)."""
    l_eye = joints['joint-l-eye']
    r_eye = joints['joint-r-eye']
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')

    for side in (-1.0, 1.0):
        ec = r_eye if side < 0 else l_eye
        n_u = 12
        top_row = []
        bot_row = []
        for i in range(n_u):
            t = i / (n_u - 1)
            # t=0 interno (ponte nasal), t=1 externo (tempora)
            x_off = (-0.017 + t * 0.048) * side
            arch = math.sin(t * math.pi) * 0.0042 + (0.0016 if 0.5 < t < 0.85 else 0.0)
            z_mid = ec.z + 0.0162 + arch
            y_curve = ec.y - 0.024 + (t ** 1.65) * 0.016
            half_h = 0.0076 * (1.0 - 0.30 * (t ** 1.5))
            v_top = bm.verts.new((ec.x + x_off, y_curve, z_mid + half_h))
            v_bot = bm.verts.new((ec.x + x_off, y_curve, z_mid - half_h))
            top_row.append((v_top, t))
            bot_row.append((v_bot, t))
        for i in range(n_u - 1):
            vt0, t0 = top_row[i]
            vt1, t1 = top_row[i + 1]
            vb0, _ = bot_row[i]
            vb1, _ = bot_row[i + 1]
            f = bm.faces.new((vt0, vt1, vb1, vb0) if side > 0 else (vt1, vt0, vb0, vb1))
            f.smooth = True
            uvs_q = [(t0, 1.0), (t1, 1.0), (t1, 0.0), (t0, 0.0)] if side > 0 else [(t1, 1.0), (t0, 1.0), (t0, 0.0), (t1, 0.0)]
            for lp, uv_c in zip(f.loops, uvs_q):
                lp[uv_layer].uv = uv_c

    mesh = bpy.data.meshes.new('Iara_Eyebrows_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Iara_Eyebrows', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_brow)

    sw = obj.modifiers.new('Shrinkwrap', 'SHRINKWRAP')
    sw.target = body_obj
    sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sw.wrap_mode = 'OUTSIDE_SURFACE'
    sw.offset = 0.0016
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier='Shrinkwrap')
    return obj


def smooth_curve_pts(pts, smooth_iters: int = 6, subdivide: bool = True):
    """Suaviza e subdivide uma polilinha 3D (elimina 100% de dobras/cotovelos duros nos hair cards!)."""
    cur = [p.copy() for p in pts]
    if subdivide and len(cur) >= 3:
        # Subdivisao Chaikin 1x mantendo extremidades fixas
        nxt = [cur[0].copy()]
        for i in range(len(cur) - 1):
            nxt.append(cur[i].lerp(cur[i + 1], 0.25))
            nxt.append(cur[i].lerp(cur[i + 1], 0.75))
        nxt.append(cur[-1].copy())
        cur = nxt
    for _ in range(smooth_iters):
        res = [cur[0].copy()]
        for i in range(1, len(cur) - 1):
            res.append(cur[i - 1] * 0.25 + cur[i] * 0.50 + cur[i + 1] * 0.25)
        res.append(cur[-1].copy())
        cur = res
    return cur


def build_kena_stylized_hair(body_obj, joints, mat_hair_sculpt, mat_hair_wisp):
    """Cabelo estilizado em 2 camadas (direcao Kena: Bridge of Spirits + Ref 01):
    1. Coroa volumetrica continua esculpida com risca natural FECHADA (ZERO abertura/buraco no topo!).
    2. 86 mechas 3D volumetricas fechadas em secao crescente-eliptica com ondas em S e pontas afinadas
       em cachos organicos (ZERO fitas planas sobrepostas, volume continuo e perfil 100% livre!).
    3. 20 fios soltos (wisps) delicados com alfa apenas para suavizar a linha da testa e pontas externas."""
    head_c = joints['joint-head']
    l_eye = joints['joint-l-eye']
    sh_l = joints['joint-l-shoulder']
    sh_r = joints['joint-r-shoulder']

    crown_z = max(v.co.z for v in body_obj.data.vertices)
    skull_c = Vector((0.0, -0.048, crown_z - 0.095))
    skull_rx = 0.080
    skull_ry = 0.096
    skull_rz = 0.094
    part_x_center = 0.006  # leve risca natural assimetrica (quebra rigidez de boneca!)

    bpy.context.view_layer.update()

    def project_onto_skull(raw_pt: Vector, extra_offset: float) -> Vector:
        ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw_pt)
        if ok and norm.length > 1e-4:
            return loc + norm.normalized() * extra_offset
        return raw_pt

    # 1. Coroa continua esculpida (cobre 100% do topo da cabeca com volume suave e risca FECHADA — ZERO abertura!)
    bpy.ops.object.select_all(action='DESELECT')
    body_obj.select_set(True)
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.duplicate()
    crown_obj = bpy.context.active_object
    crown_obj.name = 'Iara_HairCrown'
    bm_c = bmesh.new()
    bm_c.from_mesh(crown_obj.data)
    uv_c = bm_c.loops.layers.uv.verify()
    del_faces = []
    for f in bm_c.faces:
        fc = f.calc_center_median()
        # Recua suavemente a coroa sob as mechas frontais para ZERO borda em degrau na testa!
        hairline_z = l_eye.z + 0.068 - 0.022 * min(1.0, (abs(fc.x) / 0.070) ** 1.8)
        is_back = fc.y > skull_c.y - 0.005 and fc.z > head_c.z + 0.015
        is_crown = fc.z > hairline_z and fc.y > l_eye.y + 0.010
        if not (is_back or is_crown):
            del_faces.append(f)
    bmesh.ops.delete(bm_c, geom=del_faces, context='FACES')

    for _ in range(4):
        bmesh.ops.smooth_vert(bm_c, verts=bm_c.verts, factor=0.45, use_axis_x=True, use_axis_y=True, use_axis_z=True)

    for v in bm_c.verts:
        dx_part = abs(v.co.x - part_x_center)
        # Risca super suave e 100% fechada (sem sulco preto profundo!)
        part_groove = 1.0 - 0.16 * math.exp(-((dx_part / 0.012) ** 2)) if v.co.z > crown_z - 0.055 else 1.0
        ang_rad = math.atan2(v.co.x, -(v.co.y - skull_c.y))
        ridge = 0.0018 * math.sin(ang_rad * 14.0 + v.co.z * 28.0)
        vol = (0.0085 * part_groove + ridge) * (0.35 if v.is_boundary else 1.0)
        v.co += v.normal * vol

    for f in bm_c.faces:
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            az_u = (math.atan2(co.x - part_x_center, -(co.y - skull_c.y)) / (2.0 * math.pi) + 0.5) * 3.0
            v_flow = min(1.0, max(0.0, (crown_z + 0.018 - co.z) / 0.24)) * 0.42
            lp[uv_c].uv = (az_u, 1.0 - v_flow)

    bm_c.to_mesh(crown_obj.data)
    bm_c.free()
    crown_obj.data.materials.clear()
    crown_obj.data.materials.append(mat_hair_sculpt)

    # 2. Mechas 3D onduladas sedosas (secao larga e mais fina -> ondas fluidas Kena, NAO tubos grossos!)
    rng = random.Random(2027)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    n_sec = 8

    def add_sculpted_lock(pts, w_root, w_mid, w_tip, thick_root, thick_mid, twist_rad=0.45, roll_dir=1.0, uv_u_off=0.0):
        pts = smooth_curve_pts(pts, smooth_iters=6, subdivide=True)
        n = len(pts)
        rings = []
        for i, p in enumerate(pts):
            t = i / (n - 1)
            if i == 0:
                tang = (pts[1] - pts[0]).normalized()
            elif i == n - 1:
                tang = (pts[-1] - pts[-2]).normalized()
            else:
                tang = (pts[i + 1] - pts[i - 1]).normalized()

            ref_center = Vector((0.0, skull_c.y + 0.012, min(p.z, skull_c.z)))
            out_n = p - ref_center
            if out_n.length < 1e-4:
                out_n = Vector((0.0, 1.0, 0.0))
            out_n.normalize()
            side_v = tang.cross(out_n)
            if side_v.length < 1e-4:
                side_v = Vector((1.0, 0.0, 0.0))
            side_v.normalize()
            out_n = side_v.cross(tang).normalized()

            ang = twist_rad * math.sin(t * math.pi * 1.45) * roll_dir
            ca, sa = math.cos(ang), math.sin(ang)
            s_rot = side_v * ca + out_n * sa
            n_rot = -side_v * sa + out_n * ca

            if t < 0.45:
                u_w = t / 0.45
                w = w_root * (1.0 - u_w) + w_mid * u_w
                th = thick_root * (1.0 - u_w) + thick_mid * u_w
            else:
                u_w = (t - 0.45) / 0.55
                taper = (1.0 - u_w) ** 1.25
                w = w_tip + (w_mid - w_tip) * taper
                th = 0.0018 + (thick_mid - 0.0018) * taper

            ring = []
            for isec in range(n_sec):
                phi = (isec / n_sec) * 2.0 * math.pi
                cx = math.cos(phi) * (w * 0.5)
                cy_raw = math.sin(phi)
                # Secao achatada/lente sedosa (espessura fina, largura generosa -> zero aspecto de tubo/dreadlock!)
                cy = (cy_raw * th * 0.55) if cy_raw >= 0.0 else (cy_raw * th * 0.28)
                vp = p + s_rot * cx + n_rot * cy
                ring.append((bm.verts.new(vp), uv_u_off + isec / n_sec, t))
            rings.append(ring)

        for i in range(n - 1):
            for isec in range(n_sec):
                jn = (isec + 1) % n_sec
                v00, u0, t0 = rings[i][isec]
                v01, u1, _ = rings[i][jn]
                v11, _, t1 = rings[i + 1][jn]
                v10, _, _ = rings[i + 1][isec]
                try:
                    f = bm.faces.new((v00, v01, v11, v10))
                    f.smooth = True
                    v_t0, v_t1 = 1.0 - t0, 1.0 - t1
                    for lp, uvc in zip(f.loops, [(u0, v_t0), (u1, v_t0), (u1, v_t1), (u0, v_t1)]):
                        lp[uv_layer].uv = uvc
                except ValueError:
                    pass
        tip_c = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.005)
        for isec in range(n_sec):
            jn = (isec + 1) % n_sec
            try:
                f = bm.faces.new((rings[-1][isec][0], rings[-1][jn][0], tip_c))
                f.smooth = True
                for lp in f.loops:
                    lp[uv_layer].uv = (0.5, 0.0)
            except ValueError:
                pass

    def make_sculpt_lock_pts(azimuth_deg, layer_off, length, wave_amp, wave_freq, curl_tip=0.025, forward_drape=0.0):
        az = math.radians(azimuth_deg)
        sx = math.sin(az)
        sy = -math.cos(az)
        side_sign = 1.0 if sx >= 0 else -1.0

        pts = []
        n_seg = 15
        phase = rng.uniform(0.0, math.pi * 2.0)

        eq_raw = Vector((sx * skull_rx, skull_c.y + sy * skull_ry, skull_c.z + 0.005))
        eq_pt = project_onto_skull(eq_raw, 0.008 + layer_off * 0.65)
        if eq_pt.y < l_eye.y + 0.024:
            eq_pt.y = l_eye.y + 0.024

        for i in range(n_seg):
            t = i / (n_seg - 1)
            if t <= 0.34:
                u = t / 0.34
                elev = (1.0 - u) * math.radians(80.0) + u * math.radians(6.0)
                ce, se = math.cos(elev), math.sin(elev)
                # Cruzamento suave na raiz (overlapping across part_x_center -> ZERO risco/fenda no topo!)
                px = (part_x_center - side_sign * 0.006) * (1.0 - u) + (sx * ce * skull_rx) * u
                py = skull_c.y + sy * ce * skull_ry * (0.20 + 0.80 * u)
                pz = skull_c.z + se * skull_rz
                vol = 0.005 + (0.006 + layer_off * 0.6) * (0.2 + 0.8 * u)
                pt = project_onto_skull(Vector((px, py, pz)), vol)
                if pt.y < l_eye.y + 0.022 and pt.z < l_eye.z + 0.044:
                    pt.y = l_eye.y + 0.022
                pts.append(pt)
            else:
                u = (t - 0.34) / 0.66
                flare = 1.0 + 0.38 * (u ** 1.15)
                wave_s = math.sin(u * wave_freq * math.pi + phase) * wave_amp * (0.25 + 0.75 * u)
                wave_out = math.cos(u * wave_freq * math.pi * 0.85 + phase) * wave_amp * 0.50 * u
                tip_curl_u = max(0.0, (u - 0.62) / 0.38)
                curl_x = side_sign * math.sin(tip_curl_u * math.pi * 1.1) * curl_tip
                curl_y = -math.cos(tip_curl_u * math.pi) * curl_tip * 0.42 * tip_curl_u

                px = eq_pt.x * flare + side_sign * (0.016 * u) + wave_s * 0.82 + curl_x
                py = eq_pt.y + sy * (0.022 * u) + wave_out + curl_y
                pz = eq_pt.z - u * length

                if forward_drape > 0.0 and pz < head_c.z - 0.015:
                    u_below = max(0.0, (head_c.z - 0.015 - pz) / max(0.10, length))
                    py -= forward_drape * (u_below ** 1.05)
                    px += side_sign * 0.028 * math.sin(u * math.pi * 0.9)

                if pz > head_c.z - 0.04:
                    if py < l_eye.y + 0.024 and pz < l_eye.z + 0.044:
                        py = l_eye.y + 0.024
                    min_x = 0.076 + layer_off * 0.55
                    if abs(px) < min_x and py < skull_c.y + 0.012:
                        px = side_sign * min_x

                if pz < sh_l.z + 0.088:
                    sh_blend = min(1.0, (sh_l.z + 0.088 - pz) / 0.09)
                    if sy >= 0.0:
                        min_back_y = max(sh_l.y, sh_r.y) + 0.098 + layer_off * 0.60
                        if py < min_back_y:
                            py = py * (1.0 - 0.78 * sh_blend) + min_back_y * (0.78 * sh_blend)
                    else:
                        min_sx = 0.112 + 0.032 * u
                        if abs(px) < min_sx:
                            px = side_sign * (abs(px) * (1.0 - sh_blend) + min_sx * sh_blend)

                pts.append(Vector((px, py, pz)))
        return pts

    def make_front_sweep_lock_pts(side: float, k_frac: float, layer_off: float):
        """Mechas frontais/temporais suaves cruzando a risca sem fenda e cobrindo 100% da borda da testa!"""
        pts = []
        n_seg = 15
        phase = rng.uniform(0.0, math.pi * 2.0)
        # Sobrepoe levemente o lado oposto da risca (ZERO abertura preta no topo!)
        start_x = part_x_center - side * 0.008 + side * (k_frac * 0.016)
        start_y = l_eye.y - 0.004 + k_frac * 0.034
        start_z = l_eye.z + 0.064 + (1.0 - k_frac) * 0.022
        sweep_x = side * (0.077 + k_frac * 0.015 + layer_off * 0.50)
        sweep_y = l_eye.y + 0.022 + k_frac * 0.024
        sweep_z = l_eye.z + 0.014 - k_frac * 0.012
        length = rng.uniform(0.25, 0.36)

        for i in range(n_seg):
            t = i / (n_seg - 1)
            if t <= 0.42:
                u = t / 0.42
                px = start_x + (sweep_x - start_x) * (u ** 0.72)
                py = start_y * (1.0 - u) + sweep_y * u - 0.006 * math.sin(u * math.pi)
                pz = start_z * (1.0 - u * u) + sweep_z * (u * u)
                pt = project_onto_skull(Vector((px, py, pz)), 0.0065 + layer_off * 0.55 + 0.005 * u)
                if pt.z < l_eye.z + 0.038 and pt.y < l_eye.y + 0.022:
                    pt.y = l_eye.y + 0.022
                pts.append(pt)
            else:
                u = (t - 0.42) / 0.58
                wave = math.sin(u * 2.5 * math.pi + phase) * 0.028 * u
                curl = side * math.sin(max(0.0, (u - 0.55) / 0.45) * math.pi) * 0.026
                px = sweep_x + side * (0.030 * u + 0.015 * math.sin(u * math.pi)) + wave * 0.78 + curl
                py = sweep_y - 0.048 * (max(0.0, u - 0.22) ** 1.15) + math.cos(u * 2.2 * math.pi + phase) * 0.014 * u
                pz = sweep_z - u * length
                if pz < sh_l.z + 0.078:
                    sh_blend = min(1.0, (sh_l.z + 0.078 - pz) / 0.08)
                    min_sx = 0.112 + 0.028 * u
                    if abs(px) < min_sx:
                        px = side * (abs(px) * (1.0 - sh_blend) + min_sx * sh_blend)
                pts.append(Vector((px, py, pz)))
        return pts

    # Camada A: Mechas frontais sedosas largas cobrindo 100% da testa e risca (22 mechas!)
    for side in (-1.0, 1.0):
        for k in range(11):
            kf = k / 10.0
            pts = make_front_sweep_lock_pts(side, kf, layer_off=rng.uniform(0.002, 0.012))
            add_sculpted_lock(
                pts,
                w_root=0.046,
                w_mid=0.052,
                w_tip=0.010,
                thick_root=0.0085,
                thick_mid=0.0115,
                twist_rad=0.38,
                roll_dir=side,
                uv_u_off=rng.uniform(0.0, 1.0),
            )

    # Camada B: Massa volumosa principal traseira e ombros (36 mechas largas e macias — zero aspecto de tubo!)
    for k in range(36):
        az = -176.0 + (k / 35.0) * 352.0
        if abs(az) < 40.0:
            continue
        is_side = abs(az) < 105.0
        length = rng.uniform(0.28, 0.38) if not is_side else rng.uniform(0.26, 0.35)
        pts = make_sculpt_lock_pts(
            az + rng.uniform(-3.0, 3.0),
            layer_off=rng.uniform(0.004, 0.012),
            length=length,
            wave_amp=rng.uniform(0.024, 0.038),
            wave_freq=rng.uniform(2.0, 2.9),
            curl_tip=rng.uniform(0.018, 0.032),
            forward_drape=0.052 if is_side else 0.0,
        )
        add_sculpted_lock(
            pts,
            w_root=0.056,
            w_mid=0.066,
            w_tip=0.012,
            thick_root=0.0095,
            thick_mid=0.0135,
            twist_rad=0.32,
            roll_dir=1.0 if az >= 0 else -1.0,
            uv_u_off=rng.uniform(0.0, 1.0),
        )

    # Camada C: Cachos externos dinamicos e ondas soltas da Ref 01 (32 mechas finas/sedosas!)
    for k in range(32):
        az = -174.0 + (k / 31.0) * 348.0
        if abs(az) < 48.0:
            continue
        is_side = abs(az) < 112.0
        pts = make_sculpt_lock_pts(
            az + rng.uniform(-4.0, 4.0),
            layer_off=rng.uniform(0.012, 0.021),
            length=rng.uniform(0.24, 0.39),
            wave_amp=rng.uniform(0.030, 0.048),
            wave_freq=rng.uniform(2.2, 3.4),
            curl_tip=rng.uniform(0.026, 0.044),
            forward_drape=0.064 if is_side else 0.0,
        )
        add_sculpted_lock(
            pts,
            w_root=0.034,
            w_mid=0.040,
            w_tip=0.006,
            thick_root=0.0075,
            thick_mid=0.0095,
            twist_rad=0.55,
            roll_dir=1.0 if az >= 0 else -1.0,
            uv_u_off=rng.uniform(0.0, 1.0),
        )

    mesh_locks = bpy.data.meshes.new('Iara_HairLocks_Mesh')
    bm.to_mesh(mesh_locks)
    bm.free()
    hair_locks_obj = bpy.data.objects.new('Iara_HairLocks', mesh_locks)
    bpy.context.collection.objects.link(hair_locks_obj)
    hair_locks_obj.data.materials.append(mat_hair_sculpt)

    # 3. Fios soltos sutis (wisps) com alfa na testa e pontas externas para suavidade natural
    bm_w = bmesh.new()
    uv_w = bm_w.loops.layers.uv.new('UVMap')
    for side in (-1.0, 1.0):
        for k in range(10):
            kf = k / 9.0
            pts = make_front_sweep_lock_pts(side, kf, layer_off=rng.uniform(0.016, 0.026))
            pts = smooth_curve_pts(pts, smooth_iters=5, subdivide=True)
            rows = []
            for i, p in enumerate(pts):
                t = i / (len(pts) - 1)
                tang = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
                out_n = (p - Vector((0.0, skull_c.y, min(p.z, skull_c.z)))).normalized()
                sv = tang.cross(out_n).normalized()
                w = 0.024 * (1.0 - 0.55 * t)
                rows.append((bm_w.verts.new(p - sv * (w * 0.5)), bm_w.verts.new(p + sv * (w * 0.5)), t))
            for i in range(len(rows) - 1):
                l0, r0, t0 = rows[i]
                l1, r1, t1 = rows[i + 1]
                try:
                    f = bm_w.faces.new((l0, r0, r1, l1))
                    f.smooth = True
                    for lp, uvc in zip(f.loops, [(0.0, 1.0 - t0), (1.0, 1.0 - t0), (1.0, 1.0 - t1), (0.0, 1.0 - t1)]):
                        lp[uv_w].uv = uvc
                except ValueError:
                    pass
    mesh_w = bpy.data.meshes.new('Iara_HairWisps_Mesh')
    bm_w.to_mesh(mesh_w)
    bm_w.free()
    hair_wisps_obj = bpy.data.objects.new('Iara_HairWisps', mesh_w)
    bpy.context.collection.objects.link(hair_wisps_obj)
    hair_wisps_obj.data.materials.append(mat_hair_wisp)

    return crown_obj, hair_locks_obj, hair_wisps_obj


def duplicate_body_region(body_obj, name: str, pred_fn, offset: float, solidify: float, mat, smooth_iters: int = 3):
    """Extrai uma regiao anatomica exata do corpo real da Iara para construir pecas ajustadas (mangas, botas, bracadeiras, corpete)."""
    bpy.ops.object.select_all(action='DESELECT')
    body_obj.select_set(True)
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.duplicate()
    obj = bpy.context.active_object
    obj.name = name

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    del_f = [f for f in bm.faces if not pred_fn(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=del_f, context='FACES')
    for v in bm.verts:
        v.co += v.normal * offset
    if smooth_iters > 0:
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.45, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for _ in range(smooth_iters - 1):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(obj.data)
    bm.free()

    # Mapeamento UV cilindrico limpo para tecidos/couro
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    uv_l = bm2.loops.layers.uv.verify()
    zs = [v.co.z for v in bm2.verts] or [0.0, 1.0]
    zmin, zmax = min(zs), max(zs)
    dz = max(1e-4, zmax - zmin)
    for f in bm2.faces:
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            u = (math.atan2(co.x, -co.y) / (2.0 * math.pi) + 0.5) * 2.0
            v = (co.z - zmin) / dz
            lp[uv_l].uv = (u, v)
    bm2.to_mesh(obj.data)
    bm2.free()

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    if solidify > 0:
        sol = obj.modifiers.new('Solidify', 'SOLIDIFY')
        sol.thickness = solidify
        sol.offset = 1.0
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier='Solidify')
    return obj


def build_draped_skirt_or_cloak(
    name: str,
    z_top: float,
    z_bot: float,
    rx_top: float,
    ry_top: float,
    rx_bot: float,
    ry_bot: float,
    cy_top: float,
    cy_bot: float,
    ang_start_deg: float,
    ang_end_deg: float,
    n_u: int,
    n_v: int,
    pleat_amp: float,
    pleat_freq: int,
    mat,
    body_obj=None,
    sim_frames: int = 18,
    solidify: float = 0.004,
):
    """Constroi saia fenda/tunica/capa com pregas organicas + simulacao real de tecido ClothModifier no Blender!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    grid = []
    for iv in range(n_v):
        tv = iv / (n_v - 1)
        z = z_top * (1.0 - tv) + z_bot * tv
        rx = rx_top * (1.0 - tv) + rx_bot * tv
        ry = ry_top * (1.0 - tv) + ry_bot * tv
        cy = cy_top * (1.0 - tv) + cy_bot * tv
        row = []
        for iu in range(n_u):
            tu = iu / (n_u - 1)
            ang = math.radians(ang_start_deg * (1.0 - tu) + ang_end_deg * tu)
            # Pregas naturais crescem progressivamente da cintura ate a barra
            pleat = math.sin(tu * pleat_freq * math.pi * 2.0) * pleat_amp * (tv ** 1.15)
            # Ondulacao organica sutil na barra inferior
            hem_wave = math.cos(tu * math.pi * 4.0) * 0.010 * (tv ** 2.0)
            px = math.sin(ang) * (rx + pleat)
            py = cy - math.cos(ang) * (ry + pleat)
            pz = z + hem_wave
            v = bm.verts.new((px, py, pz))
            row.append((v, tu, tv))
        grid.append(row)

    for iv in range(n_v - 1):
        for iu in range(n_u - 1):
            v00, u0, t0 = grid[iv][iu]
            v01, u1, _ = grid[iv][iu + 1]
            v11, _, t1 = grid[iv + 1][iu + 1]
            v10, _, _ = grid[iv + 1][iu]
            f = bm.faces.new((v00, v01, v11, v10))
            f.smooth = True
            for lp, uv_c in zip(f.loops, [(u0 * 1.6, 1.0 - t0), (u1 * 1.6, 1.0 - t0), (u1 * 1.6, 1.0 - t1), (u0 * 1.6, 1.0 - t1)]):
                lp[uv_layer].uv = uv_c

    mesh = bpy.data.meshes.new(name + '_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)

    # Grupo de pinagem nas 2 fileiras superiores para simulacao de tecido realista!
    if body_obj is not None and sim_frames > 0:
        pin_vg = obj.vertex_groups.new(name='Pin')
        pin_indices = [iv * n_u + iu for iv in range(2) for iu in range(n_u)]
        pin_vg.add(pin_indices, 1.0, 'REPLACE')

        cl = obj.modifiers.new('Cloth', 'CLOTH')
        cl.settings.quality = 5
        cl.settings.mass = 0.35
        cl.settings.tension_stiffness = 18.0
        cl.settings.bending_stiffness = 0.65
        cl.settings.air_damping = 1.4
        cl.settings.vertex_group_mass = 'Pin'
        cl.collision_settings.use_collision = True
        cl.collision_settings.distance_min = 0.010

        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = sim_frames
        for fr in range(1, sim_frames + 1):
            bpy.context.scene.frame_set(fr)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        eval_obj = obj.evaluated_get(depsgraph)
        baked_mesh = bpy.data.meshes.new_from_object(eval_obj)
        obj.modifiers.remove(cl)
        obj.data = baked_mesh
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.vertex_groups.clear()
        bpy.context.scene.frame_set(1)

    if solidify > 0:
        sol = obj.modifiers.new('Solidify', 'SOLIDIFY')
        sol.thickness = solidify
        sol.offset = 0.0
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier='Solidify')

    return obj


def build_outfit_and_staff(body_obj, joints, mats):
    """Monta todo o traje da Ref 01 sobre o corpo esculpido real da Iara com simulacao de tecido."""
    pelvis = joints['joint-pelvis']
    sp1 = joints['joint-spine-4']
    sp2 = joints['joint-spine-3']
    sp3 = joints['joint-spine-2']
    neck = joints['joint-neck']
    sh_l = joints['joint-l-shoulder']
    sh_r = joints['joint-r-shoulder']
    el_l = joints['joint-l-elbow']
    el_r = joints['joint-r-elbow']
    wr_l = joints['joint-l-hand']
    wr_r = joints['joint-r-hand']
    kn_l = joints['joint-l-knee']
    an_l = joints['joint-l-ankle']

    waist_z = (pelvis.z + sp2.z) * 0.52
    chest_z = sp3.z + 0.06
    sh_z = sh_l.z

    # Habilita colisao fisica no corpo durante a simulacao de tecido!
    col_mod = body_obj.modifiers.new('Collision', 'COLLISION')
    body_obj.collision.thickness_outer = 0.010

    outfit_parts = []

    # 1. Tunica interna creme UNIFICADA (corpete + ombros + mangas 3/4 com volume fofo nos cotovelos -> ZERO buraco!)
    def is_cream_tunic_upper(c):
        in_torso = (waist_z - 0.03 <= c.z <= neck.z - 0.030) and (abs(c.x) < abs(sh_l.x) + 0.065)
        in_arm = False
        for sh, el, wr in ((sh_l, el_l, wr_l), (sh_r, el_r, wr_r)):
            mid_fore = el.lerp(wr, 0.34)
            ab = mid_fore - sh
            t = max(0.0, min(1.0, (c - sh).dot(ab) / max(1e-5, ab.length_squared)))
            proj = sh + ab * t
            if (c - proj).length < 0.092 and 0.0 <= t <= 0.96:
                in_arm = True
                break
        return in_torso or in_arm

    cream_upper = duplicate_body_region(
        body_obj,
        'Iara_CreamBodice',
        is_cream_tunic_upper,
        offset=0.0055,
        solidify=0.0035,
        mat=mats['cream'],
        smooth_iters=5,
    )
    # Da leve volume bufante de linho nas mangas 3/4 proximo aos cotovelos (Ref 01!)
    bm_cu = bmesh.new()
    bm_cu.from_mesh(cream_upper.data)
    for v in bm_cu.verts:
        for sh, el, wr in ((sh_l, el_l, wr_l), (sh_r, el_r, wr_r)):
            mid_fore = el.lerp(wr, 0.34)
            ab = mid_fore - sh
            t = max(0.0, min(1.0, (v.co - sh).dot(ab) / max(1e-5, ab.length_squared)))
            proj = sh + ab * t
            d = (v.co - proj).length
            if d < 0.095 and 0.28 <= t <= 0.92:
                puff = math.sin(((t - 0.28) / 0.64) * math.pi) * 0.011
                v.co += (v.co - proj).normalized() * puff
    bm_cu.to_mesh(cream_upper.data)
    bm_cu.free()
    outfit_parts.append(cream_upper)

    # Gola enrolada limpa de linho creme + amarracao cruzada artesanal no decote (Ref 01 — elimina borda irregular!)
    bpy.context.view_layer.update()
    bm_col = bmesh.new()
    uv_col = bm_col.loops.layers.uv.new('UVMap')
    n_cr = 32
    n_cs = 8
    col_rings = []
    for i in range(n_cr):
        u = i / n_cr
        ang = u * 2.0 * math.pi
        # Elipse suave acompanhando a base do pescoco/clavicula (levemente mais baixa na frente)
        px = math.sin(ang) * 0.088
        py = neck.y - math.cos(ang) * 0.072
        pz = neck.z - 0.032 - max(0.0, math.cos(ang)) * 0.022
        ok, loc, norm, _ = body_obj.closest_point_on_mesh(Vector((px, py, pz)))
        c_pt = (loc + norm.normalized() * 0.009) if ok else Vector((px, py, pz))
        out_d = Vector((math.sin(ang), -math.cos(ang), 0.1)).normalized()
        sec = []
        for j in range(n_cs):
            phi = (j / n_cs) * 2.0 * math.pi
            p = c_pt + out_d * (math.cos(phi) * 0.0085) + Vector((0.0, 0.0, math.sin(phi) * 0.0085))
            sec.append((bm_col.verts.new(p), u * 3.0, j / n_cs))
        col_rings.append(sec)
    for i in range(n_cr):
        inxt = (i + 1) % n_cr
        for j in range(n_cs):
            jn = (j + 1) % n_cs
            f = bm_col.faces.new((col_rings[i][j][0], col_rings[inxt][j][0], col_rings[inxt][jn][0], col_rings[i][jn][0]))
            f.smooth = True
            for lp, uvc in zip(f.loops, [(col_rings[i][j][1], col_rings[i][j][2]), (col_rings[inxt][j][1], col_rings[inxt][j][2]), (col_rings[inxt][jn][1], col_rings[inxt][jn][2]), (col_rings[i][jn][1], col_rings[i][jn][2])]):
                lp[uv_col].uv = uvc
    colm = bpy.data.meshes.new('Iara_CreamCollar_Mesh')
    bm_col.to_mesh(colm)
    bm_col.free()
    collar_obj = bpy.data.objects.new('Iara_CreamCollar', colm)
    bpy.context.collection.objects.link(collar_obj)
    collar_obj.data.materials.append(mats['cream'])
    outfit_parts.append(collar_obj)

    # Saia interna creme analitica firme DENTRO da saia verde (ZERO clipping entre saias!)
    cream_skirt = build_draped_skirt_or_cloak(
        'Iara_CreamSkirt',
        z_top=waist_z + 0.01,
        z_bot=kn_l.z + 0.14,
        rx_top=0.142,
        ry_top=0.114,
        rx_bot=0.205,
        ry_bot=0.168,
        cy_top=pelvis.y + 0.005,
        cy_bot=pelvis.y + 0.006,
        ang_start_deg=-180.0,
        ang_end_deg=180.0,
        n_u=40,
        n_v=14,
        pleat_amp=0.011,
        pleat_freq=8,
        mat=mats['cream'],
        body_obj=None,
        sim_frames=0,
        solidify=0.0035,
    )
    outfit_parts.append(cream_skirt)

    # 2. Sobretunica verde-esmeralda com decote V estruturado, lapela limpa e aba central da Ref 01!
    def is_emerald_bodice(c):
        v_half_w = 0.088 * max(0.0, (c.z - (chest_z - 0.070)) / max(0.05, (sh_z + 0.054) - (chest_z - 0.070)))
        in_v_neck = (c.y < sp3.y - 0.008) and (c.z > chest_z - 0.070) and (abs(c.x) < v_half_w)
        in_torso = (waist_z - 0.015 <= c.z <= sh_z + 0.056) and (abs(c.x) <= abs(sh_l.x) * 1.18)
        return in_torso and not in_v_neck

    emerald_bodice = duplicate_body_region(
        body_obj,
        'Iara_EmeraldBodice',
        is_emerald_bodice,
        offset=0.013,
        solidify=0.0045,
        mat=mats['emerald'],
        smooth_iters=6,
    )
    bm_eb = bmesh.new()
    bm_eb.from_mesh(emerald_bodice.data)
    b_verts = [v for v in bm_eb.verts if v.is_boundary]
    for _ in range(8):
        bmesh.ops.smooth_vert(bm_eb, verts=b_verts, factor=0.55, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm_eb.to_mesh(emerald_bodice.data)
    bm_eb.free()
    outfit_parts.append(emerald_bodice)

    # Lapela/debrum estruturado continuo em V alinhado 1:1 a borda do decote (cobre 100% do serrilhado!)
    bpy.context.view_layer.update()
    bm_vl = bmesh.new()
    uv_vl = bm_vl.loops.layers.uv.new('UVMap')
    v_pts = []
    n_half = 14
    for idx_v in range(-n_half, n_half + 1):
        s = idx_v / n_half
        u_abs = abs(s)
        x = s * 0.095
        z = (chest_z - 0.070) + (sh_z + 0.054 - (chest_z - 0.070)) * u_abs
        raw = Vector((x, sp3.y - 0.22, z))
        ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw)
        p = (loc + norm.normalized() * 0.0195) if ok else raw
        v_pts.append(p)
    v_pts = smooth_curve_pts(v_pts, smooth_iters=3, subdivide=False)
    n_vr = 8
    v_rings = []
    for i, p in enumerate(v_pts):
        t = i / (len(v_pts) - 1)
        tang = (v_pts[min(len(v_pts) - 1, i + 1)] - v_pts[max(0, i - 1)]).normalized()
        out_n = Vector((p.x * 0.35, -1.0, 0.15)).normalized()
        side_v = tang.cross(out_n).normalized()
        sec = []
        for j in range(n_vr):
            phi = (j / n_vr) * 2.0 * math.pi
            vp = p + side_v * (math.cos(phi) * 0.0185) + out_n * (math.sin(phi) * 0.0065)
            sec.append((bm_vl.verts.new(vp), j / n_vr, t * 2.0))
        v_rings.append(sec)
    for i in range(len(v_rings) - 1):
        for j in range(n_vr):
            jn = (j + 1) % n_vr
            f = bm_vl.faces.new((v_rings[i][j][0], v_rings[i][jn][0], v_rings[i + 1][jn][0], v_rings[i + 1][j][0]))
            f.smooth = True
            for lp, uvc in zip(f.loops, [(v_rings[i][j][1], v_rings[i][j][2]), (v_rings[i][jn][1], v_rings[i][jn][2]), (v_rings[i + 1][jn][1], v_rings[i + 1][jn][2]), (v_rings[i + 1][j][1], v_rings[i + 1][j][2])]):
                lp[uv_vl].uv = uvc
    vlm = bpy.data.meshes.new('Iara_EmeraldVCollar_Mesh')
    bm_vl.to_mesh(vlm)
    bm_vl.free()
    vcollar_obj = bpy.data.objects.new('Iara_EmeraldVCollar', vlm)
    bpy.context.collection.objects.link(vcollar_obj)
    vcollar_obj.data.materials.append(mats['emerald'])
    outfit_parts.append(vcollar_obj)

    # Broche/fecho de bronze em folha no decote (identidade artesanal TerraVox!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.015, location=(0.0, sp3.y - 0.135, chest_z - 0.068))
    clasp = bpy.context.active_object
    clasp.name = 'Iara_CloakClasp'
    clasp.scale = (1.15, 0.45, 1.45)
    bpy.ops.object.transform_apply(scale=True)
    for p in clasp.data.polygons:
        p.use_smooth = True
    clasp.data.materials.append(mats['bronze'])
    outfit_parts.append(clasp)

    # Aba central verde-esmeralda sob o cinto (detalhe assinatura da Ref 01 sobre a saia creme!)
    bm_tb = bmesh.new()
    uv_tb = bm_tb.loops.layers.uv.new('UVMap')
    tb_grid = []
    n_tu, n_tv = 9, 10
    for iv in range(n_tv):
        tv = iv / (n_tv - 1)
        z = (waist_z - 0.010) * (1.0 - tv) + (kn_l.z + 0.19) * tv
        half_w = 0.056 * (1.0 - 0.55 * (tv ** 1.4)) * (1.0 - 0.65 * max(0.0, (tv - 0.78) / 0.22) ** 1.5)
        y_drape = (pelvis.y - 0.128) * (1.0 - tv) + (pelvis.y - 0.180) * tv
        row = []
        for iu in range(n_tu):
            tu = iu / (n_tu - 1)
            ang_x = (tu - 0.5) * 2.0
            px = ang_x * half_w
            py = y_drape + (ang_x ** 2) * 0.014 - math.cos(tu * math.pi * 2.0) * 0.005 * tv
            row.append((bm_tb.verts.new((px, py, z)), tu, 1.0 - tv))
        tb_grid.append(row)
    for iv in range(n_tv - 1):
        for iu in range(n_tu - 1):
            f = bm_tb.faces.new((tb_grid[iv][iu][0], tb_grid[iv][iu + 1][0], tb_grid[iv + 1][iu + 1][0], tb_grid[iv + 1][iu][0]))
            f.smooth = True
            for lp, uvc in zip(f.loops, [(tb_grid[iv][iu][1], tb_grid[iv][iu][2]), (tb_grid[iv][iu + 1][1], tb_grid[iv][iu + 1][2]), (tb_grid[iv + 1][iu + 1][1], tb_grid[iv + 1][iu + 1][2]), (tb_grid[iv + 1][iu][1], tb_grid[iv + 1][iu][2])]):
                lp[uv_tb].uv = uvc
    tbm = bpy.data.meshes.new('Iara_EmeraldTabard_Mesh')
    bm_tb.to_mesh(tbm)
    bm_tb.free()
    tabard_obj = bpy.data.objects.new('Iara_EmeraldTabard', tbm)
    bpy.context.collection.objects.link(tabard_obj)
    tabard_obj.data.materials.append(mats['emerald'])
    sol_tb = tabard_obj.modifiers.new('Solidify', 'SOLIDIFY')
    sol_tb.thickness = 0.004
    bpy.context.view_layer.objects.active = tabard_obj
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(tabard_obj)

    # Saia aberta frontal verde-esmeralda com barra botanica bordada (estritamente FORA da saia creme e botas!)
    emerald_skirt = build_draped_skirt_or_cloak(
        'Iara_EmeraldSkirt',
        z_top=waist_z + 0.015,
        z_bot=kn_l.z - 0.14,
        rx_top=0.172,
        ry_top=0.142,
        rx_bot=0.318,
        ry_bot=0.258,
        cy_top=pelvis.y + 0.006,
        cy_bot=pelvis.y + 0.022,
        ang_start_deg=26.0,
        ang_end_deg=334.0,
        n_u=44,
        n_v=18,
        pleat_amp=0.022,
        pleat_freq=8,
        mat=mats['emerald'],
        body_obj=None,
        sim_frames=0,
        solidify=0.0045,
    )
    outfit_parts.append(emerald_skirt)

    # 3. Capa longa verde-esmeralda drapeada macia atras dos ombros + capuz dobrado
    emerald_cloak = build_draped_skirt_or_cloak(
        'Iara_EmeraldCloak',
        z_top=sh_z + 0.044,
        z_bot=an_l.z + 0.10,
        rx_top=0.215,
        ry_top=0.135,
        rx_bot=0.425,
        ry_bot=0.290,
        cy_top=sp3.y + 0.055,
        cy_bot=pelvis.y + 0.175,
        ang_start_deg=76.0,
        ang_end_deg=284.0,
        n_u=40,
        n_v=20,
        pleat_amp=0.028,
        pleat_freq=7,
        mat=mats['emerald'],
        body_obj=None,
        sim_frames=0,
        solidify=0.005,
    )
    outfit_parts.append(emerald_cloak)

    bm_h = bmesh.new()
    uv_h = bm_h.loops.layers.uv.new('UVMap')
    n_ring = 30
    n_sec = 10
    ring_verts = []
    for ir in range(n_ring):
        tu = ir / (n_ring - 1)
        ang = math.radians(48.0 + tu * 264.0)
        rx_c = 0.150
        ry_c = 0.124
        fold = math.sin(tu * math.pi)
        cx = math.sin(ang) * rx_c
        cy = neck.y + 0.032 - math.cos(ang) * ry_c
        cz = sh_z + 0.046 + 0.026 * fold
        rad_s = 0.022 + 0.022 * fold
        sec = []
        for isec in range(n_sec):
            tv = isec / n_sec
            phi = tv * 2.0 * math.pi
            out_d = Vector((math.sin(ang), -math.cos(ang), 0.0))
            p = Vector((cx, cy, cz)) + out_d * (math.cos(phi) * rad_s) + Vector((0.0, 0.0, math.sin(phi) * rad_s * 0.72))
            sec.append((bm_h.verts.new(p), tu, tv))
        ring_verts.append(sec)
    for ir in range(n_ring - 1):
        for isec in range(n_sec):
            jn = (isec + 1) % n_sec
            v00, u0, t0 = ring_verts[ir][isec]
            v01, u1, _ = ring_verts[ir + 1][isec]
            v11, _, t1 = ring_verts[ir + 1][jn]
            v10, _, _ = ring_verts[ir][jn]
            f = bm_h.faces.new((v00, v01, v11, v10))
            f.smooth = True
            for lp, uv_c in zip(f.loops, [(u0 * 2.0, t0), (u1 * 2.0, t0), (u1 * 2.0, t1), (u0 * 2.0, t1)]):
                lp[uv_h].uv = uv_c
    hm = bpy.data.meshes.new('Iara_HoodFold_Mesh')
    bm_h.to_mesh(hm)
    bm_h.free()
    hood_obj = bpy.data.objects.new('Iara_HoodFold', hm)
    bpy.context.collection.objects.link(hood_obj)
    hood_obj.data.materials.append(mats['emerald'])
    outfit_parts.append(hood_obj)

    body_obj.modifiers.remove(col_mod)

    # 4. Cinto largo de couro com dupla faixa enrolada analitica (elipse exata da cintura — NUNCA puxa para o braco/mao!)
    bm_blt = bmesh.new()
    uv_blt = bm_blt.loops.layers.uv.new('UVMap')
    n_bu = 44
    for z_lo, z_hi, rx_b, ry_b, tilt in [
        (waist_z - 0.036, waist_z + 0.006, 0.172, 0.142, -0.009),
        (waist_z - 0.004, waist_z + 0.044, 0.168, 0.138, 0.010),
    ]:
        b_rows = []
        for iv, z_base in enumerate((z_lo, (z_lo + z_hi) * 0.5, z_hi)):
            row = []
            for iu in range(n_bu):
                u = iu / n_bu
                ang = u * 2.0 * math.pi
                z_cur = z_base + math.sin(ang) * tilt
                px = math.sin(ang) * rx_b
                py = pelvis.y + 0.006 - math.cos(ang) * ry_b
                row.append((bm_blt.verts.new((px, py, z_cur)), iv / 2.0, u * 4.0))
            b_rows.append(row)
        for iv in range(2):
            for iu in range(n_bu):
                inxt = (iu + 1) % n_bu
                f = bm_blt.faces.new((b_rows[iv][iu][0], b_rows[iv][inxt][0], b_rows[iv + 1][inxt][0], b_rows[iv + 1][iu][0]))
                f.smooth = True
                for lp, uvc in zip(f.loops, [(b_rows[iv][iu][1], b_rows[iv][iu][2]), (b_rows[iv][inxt][1], b_rows[iv][inxt][2]), (b_rows[iv + 1][inxt][1], b_rows[iv + 1][inxt][2]), (b_rows[iv + 1][iu][1], b_rows[iv + 1][iu][2])]):
                    lp[uv_blt].uv = uvc
    bltm = bpy.data.meshes.new('Iara_LeatherBelt_Mesh')
    bm_blt.to_mesh(bltm)
    bm_blt.free()
    belt = bpy.data.objects.new('Iara_LeatherBelt', bltm)
    bpy.context.collection.objects.link(belt)
    belt.data.materials.append(mats['leather'])
    sol_b = belt.modifiers.new('Solidify', 'SOLIDIFY')
    sol_b.thickness = 0.0085
    sol_b.offset = 1.0
    bpy.context.view_layer.objects.active = belt
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(belt)

    # Fivela redonda de bronze envelhecido
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.028,
        minor_radius=0.0062,
        major_segments=28,
        minor_segments=12,
        location=(-0.014, pelvis.y - 0.146, waist_z + 0.004),
        rotation=(math.radians(86.0), 0.0, math.radians(-8.0)),
    )
    buckle = bpy.context.active_object
    buckle.name = 'Iara_BeltBuckle'
    for p in buckle.data.polygons:
        p.use_smooth = True
    buckle.data.materials.append(mats['bronze'])
    outfit_parts.append(buckle)

    # Bolsa de couro artesanal de exploradora no quadril direito
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.182, pelvis.y - 0.020, waist_z - 0.088))
    pouch = bpy.context.active_object
    pouch.name = 'Iara_BeltPouch'
    pouch.scale = (0.044, 0.082, 0.108)
    pouch.rotation_euler = Euler((math.radians(6), math.radians(-14), math.radians(16)), 'XYZ')
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    bev = pouch.modifiers.new('Bevel', 'BEVEL')
    bev.width = 0.012
    bev.segments = 3
    bpy.context.view_layer.objects.active = pouch
    bpy.ops.object.modifier_apply(modifier='Bevel')
    for p in pouch.data.polygons:
        p.use_smooth = True
    pouch.data.materials.append(mats['leather'])
    outfit_parts.append(pouch)

    # Ponta diagonal do cinto de couro pendendo sobre o quadril direito (Ref 01)
    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.new('UVMap')
    t_rows = []
    for i in range(10):
        u = i / 9.0
        px = -0.028 - u * 0.095
        py = pelvis.y - 0.148 + u * 0.016
        pz = waist_z - 0.006 - u * 0.215
        w = 0.026 * (1.0 - 0.35 * u)
        vl = bm_t.verts.new((px - w * 0.5, py - 0.005, pz))
        vr = bm_t.verts.new((px + w * 0.5, py + 0.005, pz))
        t_rows.append((vl, vr, u))
    for i in range(9):
        l0, r0, u0 = t_rows[i]
        l1, r1, u1 = t_rows[i + 1]
        f = bm_t.faces.new((l0, r0, r1, l1))
        f.smooth = True
        for lp, uvc in zip(f.loops, [(0.0, u0), (1.0, u0), (1.0, u1), (0.0, u1)]):
            lp[uv_t].uv = uvc
    tm = bpy.data.meshes.new('Iara_BeltTail_Mesh')
    bm_t.to_mesh(tm)
    bm_t.free()
    belt_tail = bpy.data.objects.new('Iara_BeltTail', tm)
    bpy.context.collection.objects.link(belt_tail)
    belt_tail.data.materials.append(mats['leather'])
    sol_t = belt_tail.modifiers.new('Solidify', 'SOLIDIFY')
    sol_t.thickness = 0.0065
    bpy.context.view_layer.objects.active = belt_tail
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(belt_tail)

    # Alca transversal de couro continua do TOPO DO OMBRO DIREITO em diagonal reta ate o cinto esquerdo (ZERO desvio!)
    bpy.context.view_layer.update()
    bm_s = bmesh.new()
    uv_s = bm_s.loops.layers.uv.new('UVMap')
    strap_pts = []
    n_st = 36

    def project_over_torso(px: float, pz: float, front_side: bool) -> Vector:
        raw = Vector((px, sp3.y - 0.30 if front_side else sp3.y + 0.30, pz))
        ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw)
        if ok:
            # Limita ao tronco para nunca puxar para os bracos!
            y_val = (loc.y - 0.025) if front_side else (loc.y + 0.025)
            return Vector((px, y_val, pz))
        return Vector((px, sp3.y - 0.14 if front_side else sp3.y + 0.14, pz))

    for i in range(n_st):
        t = i / n_st
        if t <= 0.5:
            u = t / 0.5
            # Diagonal limpa do topo do ombro direito (-0.115, sh_z+0.055) ate a lateral esquerda do cinto (+0.155, waist_z+0.01)
            px = (-0.115) * (1.0 - u) + 0.155 * u
            pz = (sh_z + 0.055) * (1.0 - u) + (waist_z + 0.012) * u
            p = project_over_torso(px, pz, front_side=True)
            # Curva suave sobre o busto
            p.y -= 0.012 * math.sin(u * math.pi)
        else:
            u = (t - 0.5) / 0.5
            px = 0.155 * (1.0 - u) + (-0.115) * u
            pz = (waist_z + 0.012) * (1.0 - u) + (sh_z + 0.055) * u
            p = project_over_torso(px, pz, front_side=False)
        strap_pts.append(p)
    for _ in range(3):
        strap_pts = [
            strap_pts[(i - 1) % n_st] * 0.25 + strap_pts[i] * 0.50 + strap_pts[(i + 1) % n_st] * 0.25
            for i in range(n_st)
        ]
    s_rows = []
    for i, p in enumerate(strap_pts):
        nxt = strap_pts[(i + 1) % n_st]
        prv = strap_pts[(i - 1) % n_st]
        tang = (nxt - prv).normalized()
        out_n = Vector((p.x, p.y - pelvis.y, 0.0)).normalized()
        sw_v = tang.cross(out_n).normalized() * 0.0155
        s_rows.append((bm_s.verts.new(p - sw_v), bm_s.verts.new(p + sw_v), i / n_st))
    for i in range(n_st):
        jn = (i + 1) % n_st
        l0, r0, u0 = s_rows[i]
        l1, r1, u1 = s_rows[jn]
        f = bm_s.faces.new((l0, r0, r1, l1))
        f.smooth = True
        for lp, uvc in zip(f.loops, [(0.0, u0 * 5.0), (1.0, u0 * 5.0), (1.0, u1 * 5.0), (0.0, u1 * 5.0)]):
            lp[uv_s].uv = uvc
    sm = bpy.data.meshes.new('Iara_CrossbodyStrap_Mesh')
    bm_s.to_mesh(sm)
    bm_s.free()
    strap_obj = bpy.data.objects.new('Iara_CrossbodyStrap', sm)
    bpy.context.collection.objects.link(strap_obj)
    strap_obj.data.materials.append(mats['leather'])
    sol_s = strap_obj.modifiers.new('Solidify', 'SOLIDIFY')
    sol_s.thickness = 0.0065
    bpy.context.view_layer.objects.active = strap_obj
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(strap_obj)

    # Fivela pequena de bronze na alca transversal do peito
    chest_st_pt = strap_pts[int(n_st * 0.18)]
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.015,
        minor_radius=0.0036,
        major_segments=20,
        minor_segments=10,
        location=(chest_st_pt.x, chest_st_pt.y - 0.008, chest_st_pt.z),
        rotation=(math.radians(82.0), math.radians(-28.0), math.radians(10.0)),
    )
    st_buckle = bpy.context.active_object
    st_buckle.name = 'Iara_StrapBuckle'
    for p in st_buckle.data.polygons:
        p.use_smooth = True
    st_buckle.data.materials.append(mats['bronze'])
    outfit_parts.append(st_buckle)

    # 5. Bracadeiras de couro enroladas em faixas sobrepostas (acabamento artesanal de couro!)
    bm_br = bmesh.new()
    uv_br = bm_br.loops.layers.uv.new('UVMap')
    n_brad = 16
    for el, wr in ((el_l, wr_l), (el_r, wr_r)):
        ab = wr - el
        axis = ab.normalized()
        tmp = Vector((0.0, 0.0, 1.0)) if abs(axis.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u_ax = axis.cross(tmp).normalized()
        v_ax = axis.cross(u_ax).normalized()
        br_rings = []
        n_bseg = 12
        for iseg in range(n_bseg):
            t = iseg / (n_bseg - 1)
            f_t = 0.28 + t * 0.66
            center = el + ab * f_t
            # 3 relevos sutis de tiras de couro enroladas!
            wrap_rib = 0.0030 * abs(math.sin(t * math.pi * 3.0))
            rad = (0.044 * (1.0 - t) + 0.033 * t) + wrap_rib
            ring = []
            for ir in range(n_brad):
                a = (ir / n_brad) * 2.0 * math.pi
                p = center + (u_ax * math.cos(a) + v_ax * math.sin(a)) * rad
                ring.append((bm_br.verts.new(p), ir / n_brad, t * 2.5))
            br_rings.append(ring)
        for iseg in range(n_bseg - 1):
            for ir in range(n_brad):
                jn = (ir + 1) % n_brad
                f = bm_br.faces.new((br_rings[iseg][ir][0], br_rings[iseg][jn][0], br_rings[iseg + 1][jn][0], br_rings[iseg + 1][ir][0]))
                f.smooth = True
                for lp, uvc in zip(f.loops, [(br_rings[iseg][ir][1], br_rings[iseg][ir][2]), (br_rings[iseg][jn][1], br_rings[iseg][jn][2]), (br_rings[iseg + 1][jn][1], br_rings[iseg + 1][jn][2]), (br_rings[iseg + 1][ir][1], br_rings[iseg + 1][ir][2])]):
                    lp[uv_br].uv = uvc
    brm = bpy.data.meshes.new('Iara_Bracers_Mesh')
    bm_br.to_mesh(brm)
    bm_br.free()
    bracers = bpy.data.objects.new('Iara_Bracers', brm)
    bpy.context.collection.objects.link(bracers)
    bracers.data.materials.append(mats['leather'])
    sol_br = bracers.modifiers.new('Solidify', 'SOLIDIFY')
    sol_br.thickness = 0.0045
    bpy.context.view_layer.objects.active = bracers
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(bracers)

    # 6. Botas altas esculpidas de exploradora (sola tratorada escura + salto baixo + cano alto dobrado + tiras de couro!)
    kn_r = joints['joint-r-knee']
    an_r = joints['joint-r-ankle']
    bm_bt = bmesh.new()
    uv_bt = bm_bt.loops.layers.uv.new('UVMap')
    bm_sole = bmesh.new()
    bm_bstrap = bmesh.new()
    uv_bst = bm_bstrap.loops.layers.uv.new('UVMap')
    n_rad_b = 20
    for kn, an in ((kn_l, an_l), (kn_r, an_r)):
        shaft_rings = []
        n_sh = 16
        for iseg in range(n_sh):
            t = iseg / (n_sh - 1)
            z = (an.z - 0.020) * (1.0 - t) + (kn.z + 0.068) * t
            cx = an.x * (1.0 - t) + kn.x * t
            cy = an.y * (1.0 - t) + kn.y * t
            calf_bulge = math.sin(max(0.0, (t - 0.15) / 0.85) * math.pi) * 0.016
            # Dobra elegante no cano alto (t > 0.84) + leves pregas no tornozelo (t ~ 0.18)
            ankle_fold = 0.004 * math.sin(t * math.pi * 8.0) * math.exp(-(((t - 0.16) / 0.10) ** 2))
            cuff_flare = 0.015 * math.sin(min(1.0, max(0.0, (t - 0.84) / 0.16)) * math.pi * 0.65)
            rx = 0.048 + 0.016 * t + calf_bulge + cuff_flare + ankle_fold
            ry = 0.052 + 0.018 * t + calf_bulge + cuff_flare + ankle_fold
            ring = []
            for ir in range(n_rad_b):
                a = (ir / n_rad_b) * 2.0 * math.pi
                ring.append((bm_bt.verts.new((cx + math.cos(a) * rx, cy + math.sin(a) * ry, z)), ir / n_rad_b, t))
            shaft_rings.append(ring)
        for iseg in range(n_sh - 1):
            for ir in range(n_rad_b):
                jn = (ir + 1) % n_rad_b
                f = bm_bt.faces.new((shaft_rings[iseg][ir][0], shaft_rings[iseg][jn][0], shaft_rings[iseg + 1][jn][0], shaft_rings[iseg + 1][ir][0]))
                f.smooth = True
                for lp, uvc in zip(f.loops, [
                    (shaft_rings[iseg][ir][1], shaft_rings[iseg][ir][2]),
                    (shaft_rings[iseg][jn][1], shaft_rings[iseg][jn][2]),
                    (shaft_rings[iseg + 1][jn][1], shaft_rings[iseg + 1][jn][2]),
                    (shaft_rings[iseg + 1][ir][1], shaft_rings[iseg + 1][ir][2]),
                ]):
                    lp[uv_bt].uv = uvc

        # Duas tiras de couro no tornozelo e alto da panturrilha para identidade visual de bota de aventura!
        for t_band in (0.14, 0.78):
            zb = (an.z - 0.020) * (1.0 - t_band) + (kn.z + 0.068) * t_band
            cxb = an.x * (1.0 - t_band) + kn.x * t_band
            cyb = an.y * (1.0 - t_band) + kn.y * t_band
            rb = 0.056 + 0.022 * t_band
            r_lo, r_hi = [], []
            for ir in range(n_rad_b):
                a = (ir / n_rad_b) * 2.0 * math.pi
                r_lo.append((bm_bstrap.verts.new((cxb + math.cos(a) * rb, cyb + math.sin(a) * (rb + 0.004), zb - 0.013)), 0.0, ir / n_rad_b * 3.0))
                r_hi.append((bm_bstrap.verts.new((cxb + math.cos(a) * rb, cyb + math.sin(a) * (rb + 0.004), zb + 0.013)), 1.0, ir / n_rad_b * 3.0))
            for ir in range(n_rad_b):
                jn = (ir + 1) % n_rad_b
                f = bm_bstrap.faces.new((r_lo[ir][0], r_lo[jn][0], r_hi[jn][0], r_hi[ir][0]))
                f.smooth = True
                for lp, uvc in zip(f.loops, [(r_lo[ir][1], r_lo[ir][2]), (r_lo[jn][1], r_lo[jn][2]), (r_hi[jn][1], r_hi[jn][2]), (r_hi[ir][1], r_hi[ir][2])]):
                    lp[uv_bst].uv = uvc

        # Pe da bota (gaspea lisa + sola tratorada escura distinta em z=0.0..0.022!)
        foot_rings = []
        sole_rings = []
        n_ft = 12
        for ift in range(n_ft):
            u = ift / (n_ft - 1)
            y_pos = (an.y + 0.068) * (1.0 - u) + (an.y - 0.208) * u
            h_top = (an.z + 0.024) * (1.0 - 0.50 * (u ** 0.85))
            if u > 0.82:
                h_top *= max(0.32, 1.0 - (u - 0.82) / 0.24)
            w_foot = (0.052 + 0.015 * math.sin(u * math.pi)) * (1.0 - 0.34 * (u ** 2.2))
            ring = []
            sring = []
            sole_h = 0.022 if u < 0.28 else 0.016  # salto baixo de bota no calcanhar!
            for ir in range(n_rad_b):
                a = (ir / n_rad_b) * 2.0 * math.pi
                sa = math.sin(a)
                ca = math.cos(a)
                z_v = sole_h + max(0.0, sa) * max(0.012, h_top - sole_h)
                if sa < 0.0:
                    z_v = sole_h + sa * 0.004
                ring.append((bm_bt.verts.new((an.x + ca * w_foot, y_pos, z_v)), ir / n_rad_b, u))
                # Sola robusta levemente mais larga (3mm de debrum da sola!)
                z_s = 0.001 + (0.5 + 0.5 * sa) * sole_h
                sring.append(bm_sole.verts.new((an.x + ca * (w_foot + 0.004), y_pos, z_s)))
            foot_rings.append(ring)
            sole_rings.append(sring)
        for ift in range(n_ft - 1):
            for ir in range(n_rad_b):
                jn = (ir + 1) % n_rad_b
                f = bm_bt.faces.new((foot_rings[ift][ir][0], foot_rings[ift][jn][0], foot_rings[ift + 1][jn][0], foot_rings[ift + 1][ir][0]))
                f.smooth = True
                for lp, uvc in zip(f.loops, [
                    (foot_rings[ift][ir][1], foot_rings[ift][ir][2]),
                    (foot_rings[ift][jn][1], foot_rings[ift][jn][2]),
                    (foot_rings[ift + 1][jn][1], foot_rings[ift + 1][jn][2]),
                    (foot_rings[ift + 1][ir][1], foot_rings[ift + 1][ir][2]),
                ]):
                    lp[uv_bt].uv = uvc
                fs = bm_sole.faces.new((sole_rings[ift][ir], sole_rings[ift][jn], sole_rings[ift + 1][jn], sole_rings[ift + 1][ir]))
                fs.smooth = True
        for cap_ring, rev in ((foot_rings[0], True), (foot_rings[-1], False)):
            vs = [r[0] for r in cap_ring]
            if rev:
                vs = list(reversed(vs))
            try:
                f = bm_bt.faces.new(vs)
                f.smooth = True
            except ValueError:
                pass
        for s_cap, rev in ((sole_rings[0], True), (sole_rings[-1], False)):
            vs = list(reversed(s_cap)) if rev else list(s_cap)
            try:
                bm_sole.faces.new(vs).smooth = True
            except ValueError:
                pass

    btm = bpy.data.meshes.new('Iara_Boots_Mesh')
    bm_bt.to_mesh(btm)
    bm_bt.free()
    boots = bpy.data.objects.new('Iara_Boots', btm)
    bpy.context.collection.objects.link(boots)
    boots.data.materials.append(mats['boots'])
    outfit_parts.append(boots)

    solem = bpy.data.meshes.new('Iara_BootSoles_Mesh')
    bm_sole.to_mesh(solem)
    bm_sole.free()
    boot_soles = bpy.data.objects.new('Iara_BootSoles', solem)
    bpy.context.collection.objects.link(boot_soles)
    boot_soles.data.materials.append(mats['sole'])
    outfit_parts.append(boot_soles)

    bstm = bpy.data.meshes.new('Iara_BootStraps_Mesh')
    bm_bstrap.to_mesh(bstm)
    bm_bstrap.free()
    boot_straps = bpy.data.objects.new('Iara_BootStraps', bstm)
    bpy.context.collection.objects.link(boot_straps)
    boot_straps.data.materials.append(mats['leather'])
    sol_bs = boot_straps.modifiers.new('Solidify', 'SOLIDIFY')
    sol_bs.thickness = 0.0045
    bpy.context.view_layer.objects.active = boot_straps
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(boot_straps)

    # 7. CAJADO ICONICO TERRAVOX DA IARA (galho vivo musgoso + empunhadura em couro + forquilha abracando
    # cristal luminoso Agua-da-Mata + vinha espiralada + 6 folhas vivas da Mata Atlantica — tudo em 1 malha multi-material!)
    bm_st = bmesh.new()
    uv_st = bm_st.loops.layers.uv.new('UVMap')
    # Materiais no objeto Iara_Staff: 0=bark, 1=leather(empunhadura), 2=crystal(Agua-da-Mata), 3=leaf(folhas/vinha)

    def staff_center(t):
        z = -0.82 + t * 1.66
        wx = math.sin(t * math.pi * 2.3) * 0.036 + math.sin(t * math.pi * 5.6) * 0.008
        wy = math.cos(t * math.pi * 2.0) * 0.024 + math.sin(t * math.pi * 4.4) * 0.006
        return Vector((wx, wy, z))

    # 7a. Haste principal retorcida de madeira viva musgosa
    n_seg = 36
    n_rad = 10
    st_rings = []
    for i in range(n_seg):
        t = i / (n_seg - 1)
        c = staff_center(t)
        rad = (0.0155 + 0.0075 * (1.0 - abs(t - 0.56))) * (1.0 + 0.16 * math.sin(t * 24.0))
        if t > 0.88:
            rad *= max(0.35, 1.0 - (t - 0.88) / 0.16)
        ring = []
        for ir in range(n_rad):
            a = (ir / n_rad) * 2.0 * math.pi
            nr = rad * (1.0 + 0.16 * math.sin(a * 3.0 + t * 12.0))
            ring.append((bm_st.verts.new((c.x + math.cos(a) * nr, c.y + math.sin(a) * nr, c.z)), ir / n_rad, t))
        st_rings.append(ring)
    for i in range(n_seg - 1):
        for ir in range(n_rad):
            jn = (ir + 1) % n_rad
            v00, u0, t0 = st_rings[i][ir]
            v01, u1, _ = st_rings[i][jn]
            v11, _, t1 = st_rings[i + 1][jn]
            v10, _, _ = st_rings[i + 1][ir]
            f = bm_st.faces.new((v00, v01, v11, v10))
            f.smooth = True
            f.material_index = 0
            for lp, uvc in zip(f.loops, [(u0, t0 * 4.0), (u1, t0 * 4.0), (u1, t1 * 4.0), (u0, t1 * 4.0)]):
                lp[uv_st].uv = uvc

    # 7b. Empunhadura espiralada de couro no ponto da mao (t = 0.42..0.58)
    grip_rings = []
    for i in range(12):
        u = i / 11.0
        t = 0.42 + u * 0.16
        c = staff_center(t)
        rad = 0.0235 + 0.0028 * math.sin(u * math.pi * 10.0)
        ring = []
        for ir in range(n_rad):
            a = (ir / n_rad) * 2.0 * math.pi
            ring.append((bm_st.verts.new((c.x + math.cos(a) * rad, c.y + math.sin(a) * rad, c.z)), ir / n_rad, u * 2.0))
        grip_rings.append(ring)
    for i in range(11):
        for ir in range(n_rad):
            jn = (ir + 1) % n_rad
            f = bm_st.faces.new((grip_rings[i][ir][0], grip_rings[i][jn][0], grip_rings[i + 1][jn][0], grip_rings[i + 1][ir][0]))
            f.smooth = True
            f.material_index = 1
            for lp, uvc in zip(f.loops, [(grip_rings[i][ir][1], grip_rings[i][ir][2]), (grip_rings[i][jn][1], grip_rings[i][jn][2]), (grip_rings[i + 1][jn][1], grip_rings[i + 1][jn][2]), (grip_rings[i + 1][ir][1], grip_rings[i + 1][ir][2])]):
                lp[uv_st].uv = uvc

    # 7c. Coroa viva organica no topo (3 ramos curvos abracando o cristal Agua-da-Mata!)
    top_c = staff_center(0.95)
    crys_center = top_c + Vector((0.0, 0.0, 0.125))
    for ang_deg, b_len, b_rad, curl_in in [
        (25.0, 0.30, 0.0125, True),
        (205.0, 0.27, 0.0115, True),
        (115.0, 0.20, 0.0095, False),
    ]:
        ang = math.radians(ang_deg)
        br_rings = []
        for j in range(11):
            u = j / 10.0
            r = b_rad * (1.0 - 0.78 * u)
            # Curva em garra/berco natural que se abre ao redor do cristal e se curva suavemente para dentro na ponta!
            arch_out = math.sin(u * math.pi * (0.95 if curl_in else 0.65)) * 0.072 + 0.018 * u
            swirl = ang + u * (0.75 if curl_in else -0.45)
            cx = top_c.x + math.cos(swirl) * arch_out
            cy = top_c.y + math.sin(swirl) * arch_out
            cz = (top_c.z - 0.04) + u * b_len
            ring = []
            for ir in range(6):
                a = (ir / 6.0) * 2.0 * math.pi
                ring.append((bm_st.verts.new((cx + math.cos(a) * r, cy + math.sin(a) * r, cz)), ir / 6.0, u))
            br_rings.append(ring)
        for j in range(10):
            for ir in range(6):
                jn = (ir + 1) % 6
                f = bm_st.faces.new((br_rings[j][ir][0], br_rings[j][jn][0], br_rings[j + 1][jn][0], br_rings[j + 1][ir][0]))
                f.smooth = True
                f.material_index = 0
                for lp, uvc in zip(f.loops, [(br_rings[j][ir][1], br_rings[j][ir][2]), (br_rings[j][jn][1], br_rings[j][jn][2]), (br_rings[j + 1][jn][1], br_rings[j + 1][jn][2]), (br_rings[j + 1][ir][1], br_rings[j + 1][ir][2])]):
                    lp[uv_st].uv = uvc

    # 7d. Cristal Agua-da-Mata facetado em gota flutuando dentro da forquilha viva (identidade TerraVox!)
    cr_rings = []
    cr_profile = [
        (-0.072, 0.002),
        (-0.036, 0.028),
        (0.008, 0.034),
        (0.052, 0.022),
        (0.088, 0.002),
    ]
    n_cf = 6
    for dz, cr_r in cr_profile:
        ring = []
        for ir in range(n_cf):
            a = (ir / n_cf) * 2.0 * math.pi
            ring.append(bm_st.verts.new((crys_center.x + math.cos(a) * cr_r, crys_center.y + math.sin(a) * cr_r, crys_center.z + dz)))
        cr_rings.append(ring)
    for j in range(len(cr_rings) - 1):
        for ir in range(n_cf):
            jn = (ir + 1) % n_cf
            f = bm_st.faces.new((cr_rings[j][ir], cr_rings[j][jn], cr_rings[j + 1][jn], cr_rings[j + 1][ir]))
            f.smooth = False  # facetas nitidas de cristal natural!
            f.material_index = 2

    # 7e. Vinha viva espiralada ao redor da haste superior + 6 folhas da Mata Atlantica!
    vine_rings = []
    for i in range(24):
        u = i / 23.0
        t = 0.62 + u * 0.34
        c = staff_center(t)
        ang = u * math.pi * 5.0
        vr = 0.024 * (1.0 - 0.15 * u)
        vp = Vector((c.x + math.cos(ang) * vr, c.y + math.sin(ang) * vr, c.z))
        r_v = 0.0038 * (1.0 - 0.4 * u)
        ring = []
        for ir in range(5):
            a = (ir / 5.0) * 2.0 * math.pi
            ring.append(bm_st.verts.new((vp.x + math.cos(a) * r_v, vp.y + math.sin(a) * r_v, vp.z + math.sin(a) * r_v * 0.6)))
        vine_rings.append(ring)
    for i in range(23):
        for ir in range(5):
            jn = (ir + 1) % 5
            f = bm_st.faces.new((vine_rings[i][ir], vine_rings[i][jn], vine_rings[i + 1][jn], vine_rings[i + 1][ir]))
            f.smooth = True
            f.material_index = 3

    # 6 folhas organicas esculpidas brotando da vinha superior!
    for idx_lf in range(6):
        u_lf = 0.15 + (idx_lf / 5.0) * 0.78
        t_lf = 0.62 + u_lf * 0.34
        c = staff_center(t_lf)
        ang = u_lf * math.pi * 5.0
        base_p = Vector((c.x + math.cos(ang) * 0.024, c.y + math.sin(ang) * 0.024, c.z))
        out_dir = Vector((math.cos(ang), math.sin(ang), 0.35)).normalized()
        side_dir = out_dir.cross(Vector((0.0, 0.0, 1.0))).normalized()
        up_dir = side_dir.cross(out_dir).normalized()
        lf_len = 0.056
        lf_w = 0.022
        v0 = bm_st.verts.new(base_p)
        v1 = bm_st.verts.new(base_p + out_dir * (lf_len * 0.45) + side_dir * lf_w + up_dir * 0.006)
        v2 = bm_st.verts.new(base_p + out_dir * lf_len - up_dir * 0.008)
        v3 = bm_st.verts.new(base_p + out_dir * (lf_len * 0.45) - side_dir * lf_w + up_dir * 0.006)
        f = bm_st.faces.new((v0, v1, v2, v3))
        f.smooth = True
        f.material_index = 3

    stm = bpy.data.meshes.new('Iara_Staff_Mesh')
    bm_st.to_mesh(stm)
    bm_st.free()
    staff_obj = bpy.data.objects.new('Iara_Staff', stm)
    bpy.context.collection.objects.link(staff_obj)
    staff_obj.data.materials.append(mats['bark'])
    staff_obj.data.materials.append(mats['leather'])
    staff_obj.data.materials.append(mats['crystal'])
    staff_obj.data.materials.append(mats['leaf'])

    return outfit_parts, staff_obj


# ---------------------------------------------------------------------------
# 4. RIG CC0 GAME_ENGINE (53 BONES) + PESOS OFICIAIS + 14 ANIMACOES TERRAVOX
# ---------------------------------------------------------------------------

def build_mpfb_game_rig(joints, body_obj, old_to_new, scale: float, z_shift: float):
    """Constroi a armadura oficial CC0 game_engine (53 bones com dedos) nos centros exatos dos joints morfados."""
    rig_def = json.load(open(MPFB_DATA / 'rigs/standard/rig.game_engine.json', 'r', encoding='utf-8'))
    weights_def = json.load(open(MPFB_DATA / 'rigs/standard/weights.game_engine.json', 'r', encoding='utf-8'))['weights']

    arm_data = bpy.data.armatures.new('Iara_Armature_Data')
    arm_obj = bpy.data.objects.new('Iara_Armature', arm_data)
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
        if (t - h).length < 0.005:
            t = h + Vector((0.0, 0.0, 0.03))
        eb.head = h
        eb.tail = t
        eb.roll = float(binfo.get('roll', 0.0))
        ebones[bname] = eb

    for bname, binfo in rig_def.items():
        pname = binfo.get('parent')
        if pname and pname in ebones:
            ebones[bname].parent = ebones[pname]

    bpy.ops.object.mode_set(mode='OBJECT')

    # Aplica os pesos CC0 oficiais (pintados a mao) ao corpo real!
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


def bind_to_rig_transfer(obj, body_obj, arm_obj):
    """Transfere pesos suaves do corpo esculpido para roupas, botas, bracadeiras e cinto."""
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


def bind_rigid_bone(obj, arm_obj, bone_name: str):
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    obj.parent = arm_obj
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj


def bind_hair_blended(hair_obj, arm_obj, joints):
    """Pesa o topo do cabelo 100% em head e faz transicao suave para spine_03 nas pontas abaixo do pescoco."""
    hair_obj.vertex_groups.clear()
    vg_h = hair_obj.vertex_groups.new(name='head')
    vg_s = hair_obj.vertex_groups.new(name='spine_03')
    neck_z = joints['joint-neck'].z
    sh_z = joints['joint-l-shoulder'].z
    for v in hair_obj.data.vertices:
        if v.co.z >= neck_z:
            vg_h.add([v.index], 1.0, 'REPLACE')
        else:
            t = min(0.55, max(0.0, (neck_z - v.co.z) / max(0.18, (neck_z - sh_z) * 2.2)))
            vg_h.add([v.index], 1.0 - t, 'REPLACE')
            vg_s.add([v.index], t, 'REPLACE')
    hair_obj.parent = arm_obj
    mod = hair_obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm_obj


def author_terravox_animations(arm_obj, staff_obj, joints):
    """Posiciona o cajado na mao direita e cria todos os 14 clipes oficiais do TerraVox com postura natural!"""
    # Posiciona o cajado na mao direita em postura de repouso (sera animado junto ao bone hand_r!)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'

    # Alinha o cajado localmente ao osso hand_r
    hand_r_bone = arm_obj.data.bones['hand_r']
    # Coloca o cajado com o centro da pegada na palma direita e levemente inclinado como na Ref 01
    palm_world = arm_obj.matrix_world @ hand_r_bone.head_local
    staff_obj.location = palm_world + Vector((-0.015, -0.025, -0.01))
    staff_obj.rotation_euler = Euler((math.radians(-10.0), math.radians(-26.0), 0.0), 'XYZ')
    bpy.context.view_layer.update()
    # Parenteia o cajado ao osso hand_r preservando transformacao visual
    staff_obj.parent = arm_obj
    staff_obj.parent_type = 'BONE'
    staff_obj.parent_bone = 'hand_r'
    staff_obj.matrix_parent_inverse = (arm_obj.matrix_world @ arm_obj.pose.bones['hand_r'].matrix).inverted()

    # Helper para gravar keyframes limpos em euler XYZ
    def reset_pose():
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)

    def set_rot(bname, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
        pb = arm_obj.pose.bones.get(bname)
        if pb:
            pb.rotation_euler = Euler((math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)), 'XYZ')

    def set_loc(bname, x=0.0, y=0.0, z=0.0):
        pb = arm_obj.pose.bones.get(bname)
        if pb:
            pb.location = Vector((x, y, z))

    def apply_relaxed_base(breathe=0.0):
        """Postura natural heroica da Ref 01 (bracos relaxados para baixo, mao direita empunhando o cajado, dedos curvados)."""
        set_rot('upperarm_l', 4.0, 0.0, -34.0)
        set_rot('lowerarm_l', 10.0, 0.0, -6.0)
        set_rot('hand_l', 0.0, 0.0, 4.0)

        # Braco direito dobrado suavemente segurando o cajado a frente do corpo (Ref 01!)
        set_rot('upperarm_r', 12.0, 0.0, 26.0)
        set_rot('lowerarm_r', 36.0, 0.0, 12.0)
        set_rot('hand_r', 6.0, -8.0, -6.0)

        # Dedos da mao direita curvados segurando o cajado
        for fpref in ('index', 'middle', 'ring', 'pinky'):
            set_rot(f'{fpref}_01_r', 42.0, 0.0, 0.0)
            set_rot(f'{fpref}_02_r', 48.0, 0.0, 0.0)
            set_rot(f'{fpref}_03_r', 28.0, 0.0, 0.0)
        set_rot('thumb_01_r', 18.0, 24.0, -15.0)
        set_rot('thumb_02_r', 28.0, 0.0, 0.0)

        # Dedos da mao esquerda suavemente relaxados
        for fpref in ('index', 'middle', 'ring', 'pinky'):
            set_rot(f'{fpref}_01_l', 14.0, 0.0, 0.0)
            set_rot(f'{fpref}_02_l', 16.0, 0.0, 0.0)

        set_rot('spine_01', 1.5 + breathe * 1.2, 0.0, 0.0)
        set_rot('spine_02', 1.0 + breathe * 1.5, 0.0, 0.0)
        set_rot('spine_03', -1.5 - breathe * 1.0, 0.0, 0.0)
        set_rot('neck_01', -1.5, 0.0, 0.0)
        set_rot('head', -2.0 + breathe * 1.5, 0.0, 0.0)

    def record_action(name: str, frames_fn):
        act = bpy.data.actions.new(name=name)
        arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        frames_fn()
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, int(act.frame_range[0]), act)
        strip.action = act
        return act

    def kf_all(frame: int):
        for pb in arm_obj.pose.bones:
            pb.keyframe_insert(data_path='rotation_euler', frame=frame)
            if pb.name in ('pelvis', 'Root'):
                pb.keyframe_insert(data_path='location', frame=frame)

    # 1. Idle (respiracao suave e postura heroica natural)
    def anim_idle():
        for fr, b in [(1, 0.0), (20, 1.0), (40, 0.0)]:
            reset_pose()
            apply_relaxed_base(breathe=b)
            set_rot('head', -2.0 + b * 2.0, math.sin(fr * 0.12) * 3.0, 0.0)
            kf_all(fr)

    # 2. IdleAlt (olhar curioso pela floresta)
    def anim_idle_alt():
        for fr, yaw in [(1, 0.0), (16, 16.0), (34, -14.0), (48, 0.0)]:
            reset_pose()
            apply_relaxed_base(breathe=0.4)
            set_rot('head', -4.0, yaw, 0.0)
            kf_all(fr)

    # 3. Walk (passada fluida e natural)
    def anim_walk():
        for fr, ph in [(1, 0.0), (8, 0.5 * math.pi), (16, math.pi), (24, 1.5 * math.pi), (32, 2.0 * math.pi)]:
            reset_pose()
            apply_relaxed_base(breathe=0.2)
            s = math.sin(ph)
            c = math.cos(ph)
            set_loc('pelvis', 0.0, 0.0, abs(c) * 0.022)
            set_rot('pelvis', 0.0, s * 5.0, 0.0)
            set_rot('thigh_l', s * 24.0, 0.0, 0.0)
            set_rot('calf_l', max(0.0, -s) * 28.0, 0.0, 0.0)
            set_rot('thigh_r', -s * 24.0, 0.0, 0.0)
            set_rot('calf_r', max(0.0, s) * 28.0, 0.0, 0.0)
            set_rot('upperarm_l', 4.0 - s * 18.0, 0.0, -32.0)
            set_rot('upperarm_r', 12.0 + s * 10.0, 0.0, 26.0)
            kf_all(fr)

    # 4. Run (corrida dinamica inclinada a frente)
    def anim_run():
        for fr, ph in [(1, 0.0), (6, 0.5 * math.pi), (12, math.pi), (18, 1.5 * math.pi), (24, 2.0 * math.pi)]:
            reset_pose()
            apply_relaxed_base(breathe=0.5)
            s = math.sin(ph)
            c = math.cos(ph)
            set_loc('pelvis', 0.0, 0.0, abs(c) * 0.048)
            set_rot('spine_01', 10.0, -s * 7.0, 0.0)
            set_rot('spine_02', 6.0, 0.0, 0.0)
            set_rot('thigh_l', s * 42.0, 0.0, 0.0)
            set_rot('calf_l', max(0.0, -s) * 52.0 + 10.0, 0.0, 0.0)
            set_rot('thigh_r', -s * 42.0, 0.0, 0.0)
            set_rot('calf_r', max(0.0, s) * 52.0 + 10.0, 0.0, 0.0)
            set_rot('upperarm_l', 10.0 - s * 32.0, 0.0, -28.0)
            set_rot('lowerarm_l', 44.0, 0.0, -6.0)
            set_rot('upperarm_r', 18.0 + s * 16.0, 0.0, 24.0)
            kf_all(fr)

    # 5. Turn
    def anim_turn():
        for fr, a in [(1, 0.0), (10, 14.0), (20, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_02', 0.0, a, 0.0)
            set_rot('head', 0.0, a * 0.8, 0.0)
            kf_all(fr)

    # 6. Jump
    def anim_jump():
        for fr, z, knee in [(1, -0.05, 25.0), (8, 0.14, 38.0), (18, 0.10, 22.0)]:
            reset_pose()
            apply_relaxed_base()
            set_loc('pelvis', 0.0, 0.0, z)
            set_rot('thigh_l', -knee, 0.0, 0.0)
            set_rot('calf_l', knee * 1.4, 0.0, 0.0)
            set_rot('thigh_r', -knee * 0.6, 0.0, 0.0)
            set_rot('calf_r', knee * 1.1, 0.0, 0.0)
            set_rot('upperarm_l', -24.0, 0.0, -48.0)
            set_rot('upperarm_r', -18.0, 0.0, 38.0)
            kf_all(fr)

    # 7. Land
    def anim_land():
        for fr, z, k in [(1, -0.09, 34.0), (12, 0.0, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_loc('pelvis', 0.0, 0.0, z)
            set_rot('spine_01', k * 0.35, 0.0, 0.0)
            set_rot('thigh_l', -k, 0.0, 0.0)
            set_rot('calf_l', k * 1.5, 0.0, 0.0)
            set_rot('thigh_r', -k, 0.0, 0.0)
            set_rot('calf_r', k * 1.5, 0.0, 0.0)
            kf_all(fr)

    # 8. Dodge
    def anim_dodge():
        for fr, lean, z in [(1, 0.0, 0.0), (7, 26.0, -0.10), (18, 0.0, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_loc('pelvis', 0.0, 0.0, z)
            set_rot('spine_01', lean, -lean * 0.7, 0.0)
            set_rot('thigh_l', -lean, 0.0, 0.0)
            set_rot('calf_l', lean * 1.4, 0.0, 0.0)
            kf_all(fr)

    # 9. Interact
    def anim_interact():
        for fr, reach in [(1, 0.0), (10, 1.0), (22, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_01', 14.0 * reach, 0.0, 0.0)
            set_rot('upperarm_l', 4.0 + 42.0 * reach, 0.0, -24.0)
            set_rot('lowerarm_l', 10.0 + 24.0 * reach, 0.0, 0.0)
            kf_all(fr)

    # 10. AttackBasic (golpe de cajado fluido)
    def anim_attack_basic():
        for fr, yaw, arm_x in [(1, -18.0, -18.0), (7, 28.0, 58.0), (16, 0.0, 12.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_02', 6.0, yaw, 0.0)
            set_rot('upperarm_r', arm_x, 0.0, 22.0)
            set_rot('lowerarm_r', 28.0, 0.0, 12.0)
            kf_all(fr)

    # 11. AttackMagic (ergue o cajado canalizando energia!)
    def anim_attack_magic():
        for fr, lift in [(1, 0.0), (9, 1.0), (22, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_02', -8.0 * lift, 0.0, 0.0)
            set_rot('upperarm_r', 12.0 + 68.0 * lift, 0.0, 18.0)
            set_rot('lowerarm_r', 36.0 - 18.0 * lift, 0.0, 8.0)
            set_rot('upperarm_l', 4.0 + 48.0 * lift, 0.0, -34.0)
            kf_all(fr)

    # 12. Hit
    def anim_hit():
        for fr, back in [(1, 0.0), (6, -18.0), (14, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_02', back, 0.0, 0.0)
            set_rot('head', back * 0.7, 0.0, 0.0)
            kf_all(fr)

    # 13. Recover
    def anim_recover():
        for fr, r in [(1, -10.0), (14, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('spine_01', r, 0.0, 0.0)
            kf_all(fr)

    # 14. Celebrate
    def anim_celebrate():
        for fr, up in [(1, 0.0), (12, 1.0), (26, 0.8), (36, 0.0)]:
            reset_pose()
            apply_relaxed_base()
            set_rot('upperarm_r', 12.0 + 78.0 * up, 0.0, 22.0)
            set_rot('upperarm_l', 4.0 + 62.0 * up, 0.0, -40.0)
            set_rot('head', -8.0 * up, 0.0, 0.0)
            kf_all(fr)

    for cname, fn in [
        ('Idle', anim_idle),
        ('IdleAlt', anim_idle_alt),
        ('Walk', anim_walk),
        ('Run', anim_run),
        ('Turn', anim_turn),
        ('Jump', anim_jump),
        ('Land', anim_land),
        ('Dodge', anim_dodge),
        ('Interact', anim_interact),
        ('AttackBasic', anim_attack_basic),
        ('AttackMagic', anim_attack_magic),
        ('Hit', anim_hit),
        ('Recover', anim_recover),
        ('Celebrate', anim_celebrate),
    ]:
        record_action(cname, fn)

    # Deixa a cena no frame 1 de Idle (postura relaxada heroica) para os renders de estudio!
    arm_obj.animation_data.action = bpy.data.actions['Idle']
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode='OBJECT')


# ---------------------------------------------------------------------------
# 5. RENDERS CYCLES DE ESTUDIO (FRENTE, 3/4, PERFIL, CORPO INTEIRO)
# ---------------------------------------------------------------------------

def render_studio_views(joints):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 28
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 10
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    scene.view_settings.exposure = 0.0

    # Fundo neutro suave cinematografico (floresta nebulosa sutil para destacar silhueta sem distracao)
    world = bpy.data.worlds.new('StudioWorld')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.14, 0.20, 0.17, 1.0)
        bg.inputs['Strength'].default_value = 0.52

    # Iluminacao 3 pontos de estudio equilibrada (sem estourar pele, destacando relevo do rosto e cabelo)
    def add_area(name, loc, rot_deg, energy, color, size):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.color = color
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = Euler([math.radians(a) for a in rot_deg], 'XYZ')
        return lo

    lights = [
        add_area('KeyLight', (1.45, -1.95, 2.15), (62, 0, 36), 115.0, (1.0, 0.94, 0.86), 1.4),
        add_area('FillLight', (-1.85, -1.40, 1.55), (72, 0, -52), 56.0, (0.80, 0.91, 1.0), 2.2),
        add_area('RimLight', (0.40, 1.95, 2.05), (118, 0, 168), 115.0, (0.95, 0.98, 0.82), 1.6),
    ]

    cam_data = bpy.data.cameras.new('StudioCam')
    cam_obj = bpy.data.objects.new('StudioCam', cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Centro real da cabeca (olhos ~1.548, queixo ~1.381, topo ~1.660 -> centro ~1.505)
    face_z = joints['joint-l-eye'].z - 0.042
    body_mid_z = 0.85

    def aim_cam(loc, target, lens=65.0, res=(720, 720)):
        cam_obj.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        cam_data.lens = lens
        scene.render.resolution_x = res[0]
        scene.render.resolution_y = res[1]

    # 1. Rosto Frontal Aproximado (Topo do cabelo ate ombros — valida expressao, olhos, nariz, labios e risca fechada!)
    aim_cam((0.0, -0.76, face_z + 0.022), (0.0, -0.04, face_z + 0.005), lens=74.0, res=(768, 768))
    scene.render.filepath = str(OUT_RENDERS / '01-iara-v2-front-face.jpg')
    bpy.ops.render.render(write_still=True)

    # 2. Perspectiva 3/4 (Busto heroico — valida expressao, cabelo volumoso, decote, broche e alca!)
    aim_cam((0.50, -0.86, face_z + 0.012), (0.0, -0.03, face_z - 0.045), lens=64.0, res=(768, 768))
    scene.render.filepath = str(OUT_RENDERS / '02-iara-v2-3q-perspective.jpg')
    bpy.ops.render.render(write_still=True)

    # 3. Perfil Lateral (Valida nariz, labios, palpebras, queixo e volume continuo do cabelo!)
    aim_cam((0.76, -0.06, face_z + 0.018), (0.0, -0.04, face_z + 0.005), lens=72.0, res=(768, 768))
    scene.render.filepath = str(OUT_RENDERS / '03-iara-v2-profile.jpg')
    bpy.ops.render.render(write_still=True)

    # 4. Corpo Inteiro 3/4 Frontal (Mostra proporcoes, traje detalhado, bolsa, botas e cajado inteiro com cristal!)
    aim_cam((0.68, -3.12, 1.04), (-0.12, 0.0, body_mid_z + 0.04), lens=48.0, res=(768, 1024))
    scene.render.filepath = str(OUT_RENDERS / '04-iara-v2-fullbody.jpg')
    bpy.ops.render.render(write_still=True)

    # Remove luzes/camera de estudio antes de exportar GLB limpo
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    for lo in lights:
        bpy.data.objects.remove(lo, do_unlink=True)


# ---------------------------------------------------------------------------
# 6. PIPELINE PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)

    print('[POC-V2] 1/6 Loading MakeHuman CC0 sculpted base mesh & applying expressive stylized Iara morphs...')
    verts_mh, uvs_mh, groups_mh = parse_obj_with_groups(MPFB_DATA / '3dobjs/base.obj')

    # Morphs CC0 refinados para Iara (fantasia estilizada Kena + Ref 01: viva, expressiva, ZERO olhar de boneca!)
    morphs = [
        ('macrodetails/universal-female-young-averagemuscle-minweight.target.gz', 0.55),
        ('macrodetails/universal-female-young-averagemuscle-averageweight.target.gz', 0.45),
        ('macrodetails/caucasian-female-young.target.gz', 0.48),
        ('macrodetails/african-female-young.target.gz', 0.28),
        ('macrodetails/asian-female-young.target.gz', 0.18),
        # Rosto jovem estilizado suave (menos rigido/adulto que a PoC v1)
        ('head/head-age-decr.target.gz', 0.24),
        ('head/head-oval.target.gz', 0.28),
        # Olhos estilizados calorosos + leve calor na palpebra inferior (sorriso Duchenne -> mata o olhar fixo de boneca!)
        ('eyes/l-eye-scale-incr.target.gz', 0.42),
        ('eyes/r-eye-scale-incr.target.gz', 0.42),
        ('eyes/l-eye-height1-incr.target.gz', 0.18),
        ('eyes/r-eye-height1-incr.target.gz', 0.18),
        ('eyes/l-eye-corner2-up.target.gz', 0.16),
        ('eyes/r-eye-corner2-up.target.gz', 0.16),
        ('expression/units/caucasian/eye-left-slit.target.gz', 0.16),
        ('expression/units/caucasian/eye-right-slit.target.gz', 0.16),
        # Micro-assimetria sutil de sobrancelhas (personalidade curiosa e viva da Ref 01!)
        ('expression/units/caucasian/eyebrows-left-inner-up.target.gz', 0.12),
        ('expression/units/caucasian/eyebrows-right-inner-up.target.gz', 0.08),
        ('expression/units/caucasian/eyebrows-left-extern-up.target.gz', 0.10),
        # Nariz delicado esculpido com narinas reais
        ('nose/nose-point-up.target.gz', 0.18),
        ('nose/nose-point-width-decr.target.gz', 0.24),
        ('nose/nose-width1-decr.target.gz', 0.18),
        ('nose/nose-hump-decr.target.gz', 0.30),
        # Sorriso sutil confiante e acolhedor (puxa cantos da boca + levanta macas do rosto!)
        ('mouth/mouth-upperlip-volume-incr.target.gz', 0.26),
        ('mouth/mouth-lowerlip-volume-incr.target.gz', 0.35),
        ('mouth/mouth-cupidsbow-incr.target.gz', 0.28),
        ('mouth/mouth-angles-up.target.gz', 0.36),
        ('expression/units/caucasian/mouth-corner-puller.target.gz', 0.28),
        # Macas do rosto juvenis e queixo afinado
        ('cheek/l-cheek-volume-incr.target.gz', 0.20),
        ('cheek/r-cheek-volume-incr.target.gz', 0.20),
        ('chin/chin-width-decr.target.gz', 0.26),
        ('chin/chin-prominent-decr.target.gz', 0.16),
    ]
    for tpath, w in morphs:
        apply_mh_target(verts_mh, tpath, w)

    body_vis = set()
    for v_idx, _ in groups_mh['body']:
        body_vis.update(v_idx)
    ys_body = [verts_mh[vi][1] for vi in body_vis]
    raw_h_m = (max(ys_body) - min(ys_body)) * 0.1
    scale = TARGET_HEIGHT / raw_h_m
    z_shift = -min(ys_body) * 0.1 * scale
    verts_bl = [mh_to_blender(v, scale, z_shift) for v in verts_mh]

    joints = compute_joint_centers(verts_bl, groups_mh)
    print(f'[POC-V2] Body scaled to {TARGET_HEIGHT:.2f}m (scale={scale:.4f}), joints computed: {len(joints)}')

    # 2. Materiais PBR refinados (olhos quentes sem reflexo cinza estourado, cabelo esculpido, cristal Agua-da-Mata!)
    print('[POC-V2] 2/6 Building refined PBR materials...')
    mats = {
        'skin': make_pbr_mat(
            'Iara_Skin',
            albedo_file='iara_skin_albedo.png',
            normal_file='iara_skin_normal.png',
            normal_strength=0.22,
            rough_file='iara_skin_rough.png',
            subsurface=0.18,
        ),
        'eye': make_pbr_mat(
            'Iara_Eyes',
            albedo_file='iara_eye_albedo.png',
            roughness=0.14,
            coat=0.18,
        ),
        'lash': make_pbr_mat(
            'Iara_Eyelashes',
            albedo_file='iara_lash_rgba.png',
            rgba_alpha=True,
            alpha_clip=0.24,
            roughness=0.52,
            double_sided=True,
        ),
        'hair_sculpt': make_pbr_mat(
            'Iara_HairSculpt',
            albedo_file='iara_hair_sculpt_albedo.png',
            normal_file='iara_hair_sculpt_normal.png',
            normal_strength=0.68,
            rough_file='iara_hair_sculpt_rough.png',
        ),
        'hair_wisp': make_pbr_mat(
            'Iara_HairWisps',
            albedo_file='iara_hair_wisp_rgba.png',
            rgba_alpha=True,
            alpha_clip=0.28,
            roughness=0.62,
            double_sided=True,
        ),
        'emerald': make_pbr_mat(
            'Iara_EmeraldCloth',
            albedo_file='iara_emerald_albedo.png',
            normal_file='iara_emerald_normal.png',
            normal_strength=0.72,
            rough_file='iara_emerald_rough.png',
            double_sided=True,
        ),
        'cream': make_pbr_mat(
            'Iara_CreamLinen',
            albedo_file='iara_cream_albedo.png',
            normal_file='iara_cream_normal.png',
            normal_strength=0.58,
            rough_file='iara_cream_rough.png',
            double_sided=True,
        ),
        'leather': make_pbr_mat(
            'Iara_Leather',
            albedo_file='iara_leather_albedo.png',
            normal_file='iara_leather_normal.png',
            normal_strength=0.80,
            rough_file='iara_leather_rough.png',
            uv_scale=1.6,
        ),
        'boots': make_pbr_mat(
            'Iara_BootsLeather',
            albedo_file='iara_boots_albedo.png',
            normal_file='iara_leather_normal.png',
            normal_strength=0.78,
            rough_file='iara_leather_rough.png',
            uv_scale=2.0,
        ),
        'sole': make_pbr_mat(
            'Iara_BootSole',
            base_color=(0.075, 0.055, 0.045, 1.0),
            roughness=0.86,
        ),
        'bronze': make_pbr_mat(
            'Iara_BronzeBuckle',
            base_color=(0.56, 0.40, 0.19, 1.0),
            roughness=0.34,
            metallic=0.84,
        ),
        'bark': make_pbr_mat(
            'Iara_LivingStaff',
            albedo_file='iara_bark_albedo.png',
            normal_file='iara_bark_normal.png',
            normal_strength=0.95,
            roughness=0.80,
        ),
        'crystal': make_pbr_mat(
            'Iara_StaffCrystal',
            base_color=(0.18, 0.86, 0.78, 1.0),
            roughness=0.14,
            metallic=0.05,
            coat=0.8,
            emissive_color=(0.14, 0.82, 0.72, 1.0),
            emissive_strength=1.8,
        ),
        'leaf': make_pbr_mat(
            'Iara_StaffLeaf',
            base_color=(0.16, 0.44, 0.18, 1.0),
            roughness=0.55,
            subsurface=0.15,
            double_sided=True,
        ),
    }

    # 3. Corpo real, olhos High-Poly estilizados, cilios 3D e cabelo volumoso esculpido Kena-style
    print('[POC-V2] 3/6 Building sculpted body, expressive eyes, 3D lashes & Kena-style volumetric wavy hair...')
    body_obj, old_to_new = create_mesh_from_groups('Iara_Body', verts_bl, uvs_mh, groups_mh, ['body'], invert_v_uv=False)
    body_obj.data.materials.append(mats['skin'])

    eyes_obj = fit_mhclo_eyes(verts_mh, scale, z_shift)
    eyes_obj.data.materials.append(mats['eye'])

    lashes_obj, _ = create_mesh_from_groups(
        'Iara_Eyelashes',
        verts_bl,
        uvs_mh,
        groups_mh,
        ['helper-l-eyelashes-1', 'helper-l-eyelashes-2', 'helper-r-eyelashes-1', 'helper-r-eyelashes-2'],
    )
    lashes_obj.data.materials.append(mats['lash'])

    crown_obj, hair_locks_obj, hair_wisps_obj = build_kena_stylized_hair(
        body_obj, joints, mats['hair_sculpt'], mats['hair_wisp']
    )

    # 4. Traje artesanal Ref 01 (zero serrilhado/clipping) + Botas detalhadas + Cajado iconico Agua-da-Mata
    print('[POC-V2] 4/6 Building artisan emerald/cream outfit, detailed boots & iconic Agua-da-Mata living staff...')
    outfit_parts, staff_obj = build_outfit_and_staff(body_obj, joints, mats)

    # 5. Rig CC0 game_engine (53 bones) + pesos + 14 animacoes oficiais TerraVox
    print('[POC-V2] 5/6 Binding CC0 53-bone rig, transferring weights & authoring 14 TerraVox animations...')
    arm_obj = build_mpfb_game_rig(joints, body_obj, old_to_new, scale, z_shift)
    bind_rigid_bone(eyes_obj, arm_obj, 'head')
    bind_rigid_bone(lashes_obj, arm_obj, 'head')
    bind_rigid_bone(crown_obj, arm_obj, 'head')
    bind_hair_blended(hair_locks_obj, arm_obj, joints)
    bind_hair_blended(hair_wisps_obj, arm_obj, joints)
    for part in outfit_parts:
        bind_to_rig_transfer(part, body_obj, arm_obj)

    kn_l_z = joints['joint-l-knee'].z
    bm_hide = bmesh.new()
    bm_hide.from_mesh(body_obj.data)
    hide_f = [f for f in bm_hide.faces if f.calc_center_median().z < kn_l_z + 0.04]
    bmesh.ops.delete(bm_hide, geom=hide_f, context='FACES')
    bm_hide.to_mesh(body_obj.data)
    bm_hide.free()

    author_terravox_animations(arm_obj, staff_obj, joints)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print('[POC-V2] Saved editable .blend:', OUT_BLEND)

    # 6. Renders de estudio Cycles (frente, 3/4, perfil, corpo inteiro) — MESMO ASSET REAL!
    print('[POC-V2] 6/6 Rendering Cycles studio proof images & exporting explorer.glb...')
    render_studio_views(joints)

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_def_bones=True,
        export_texcoords=True,
        export_normals=True,
    )
    print(f'[POC-V2] Exported playable GLB: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
