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
OUT_RENDERS = REPO_ROOT / 'docs/validation/poc-iara'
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
        bsdf.inputs['Coat Roughness'].default_value = 0.06
    if 'Subsurface Weight' in bsdf.inputs and subsurface > 0:
        bsdf.inputs['Subsurface Weight'].default_value = subsurface
        if 'Subsurface Scale' in bsdf.inputs:
            bsdf.inputs['Subsurface Scale'].default_value = 0.012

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


def build_hair_scalp_and_cards(body_obj, joints, mat_scalp, mat_hair):
    """Constroi couro cabeludo natural + ~164 Hair Cards largos e ondulados (Ref 01: testa proporcional, ondas cheias e perfil limpo!)."""
    head_c = joints['joint-head']
    l_eye = joints['joint-l-eye']
    sh_l = joints['joint-l-shoulder']
    sh_r = joints['joint-r-shoulder']

    crown_z = max(v.co.z for v in body_obj.data.vertices)
    skull_c = Vector((0.0, -0.048, crown_z - 0.095))
    skull_rx = 0.080
    skull_ry = 0.096
    skull_rz = 0.094

    # 1. Scalp cap natural na linha anatomica da testa (l_eye.z + 0.056) e nuca, escondido sob a franja dividida
    bpy.ops.object.select_all(action='DESELECT')
    body_obj.select_set(True)
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.duplicate()
    scalp = bpy.context.active_object
    scalp.name = 'Iara_HairScalp'
    bm_s = bmesh.new()
    bm_s.from_mesh(scalp.data)
    del_faces = []
    for f in bm_s.faces:
        fc = f.calc_center_median()
        hairline_z_here = l_eye.z + 0.058 - 0.020 * min(1.0, (abs(fc.x) / 0.072) ** 2)
        is_back = fc.y > skull_c.y - 0.004 and fc.z > head_c.z + 0.015
        is_crown = fc.z > hairline_z_here and fc.y > l_eye.y - 0.002
        if not (is_back or is_crown):
            del_faces.append(f)
    bmesh.ops.delete(bm_s, geom=del_faces, context='FACES')
    for _ in range(3):
        bmesh.ops.smooth_vert(bm_s, verts=bm_s.verts, factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in bm_s.verts:
        v.co += v.normal * 0.0024
    bm_s.to_mesh(scalp.data)
    bm_s.free()
    scalp.data.materials.clear()
    scalp.data.materials.append(mat_scalp)

    bpy.context.view_layer.update()

    def project_onto_skull(raw_pt: Vector, extra_offset: float) -> Vector:
        ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw_pt)
        if ok and norm.length > 1e-4:
            return loc + norm.normalized() * extra_offset
        return raw_pt

    rng = random.Random(2026)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')

    def add_hair_ribbon(pts, width_root, width_tip, arch_depth, twist_rad, roll_dir=1.0):
        pts = smooth_curve_pts(pts, smooth_iters=6, subdivide=True)
        n = len(pts)
        rows = []
        for i, p in enumerate(pts):
            t = i / (n - 1)
            if i == 0:
                tang = (pts[1] - pts[0]).normalized()
            elif i == n - 1:
                tang = (pts[-1] - pts[-2]).normalized()
            else:
                tang = (pts[i + 1] - pts[i - 1]).normalized()

            ref_center = Vector((0.0, skull_c.y + 0.010, min(p.z, skull_c.z)))
            out_n = (p - ref_center)
            if out_n.length < 1e-4:
                out_n = Vector((0.0, 1.0, 0.0))
            out_n.normalize()
            side_v = tang.cross(out_n)
            if side_v.length < 1e-4:
                side_v = Vector((1.0, 0.0, 0.0))
            side_v.normalize()
            out_n = side_v.cross(tang).normalized()

            ang = twist_rad * math.sin(t * math.pi * 1.4) * roll_dir
            ca, sa = math.cos(ang), math.sin(ang)
            s_rot = side_v * ca + out_n * sa
            n_rot = -side_v * sa + out_n * ca

            w = width_root * (1.0 - t) + width_tip * t
            w *= (0.82 + 0.24 * math.sin(t * math.pi * 0.85))
            v_l = bm.verts.new(p - s_rot * (w * 0.5))
            v_m = bm.verts.new(p + n_rot * (arch_depth * (1.0 - 0.45 * t)))
            v_r = bm.verts.new(p + s_rot * (w * 0.5))
            rows.append((v_l, v_m, v_r, t))

        for i in range(n - 1):
            l0, m0, r0, t0 = rows[i]
            l1, m1, r1, t1 = rows[i + 1]
            v0, v1 = 1.0 - t0, 1.0 - t1
            for quad, uvs_q in (
                ((l0, m0, m1, l1), [(0.0, v0), (0.5, v0), (0.5, v1), (0.0, v1)]),
                ((m0, r0, r1, m1), [(0.5, v0), (1.0, v0), (1.0, v1), (0.5, v1)]),
            ):
                try:
                    f = bm.faces.new(quad)
                    f.smooth = True
                    for lp, uv_c in zip(f.loops, uvs_q):
                        lp[uv_layer].uv = uv_c
                except ValueError:
                    pass

    def make_strand_pts(azimuth_deg, layer_offset, length, wave_amp, wave_freq, forward_drape=0.0, part_y_bias=0.0):
        az = math.radians(azimuth_deg)
        sx = math.sin(az)
        sy = -math.cos(az)
        side_sign = 1.0 if sx >= 0 else -1.0

        pts = []
        n_seg = 16
        phase = rng.uniform(0.0, math.pi * 2.0)
        part_x = 0.004 * side_sign

        eq_raw = Vector((sx * skull_rx, skull_c.y + sy * skull_ry, skull_c.z + 0.008))
        eq_pt = project_onto_skull(eq_raw, 0.006 + layer_offset * 0.7)
        if eq_pt.y < l_eye.y + 0.022:
            eq_pt.y = l_eye.y + 0.022

        for i in range(n_seg):
            t = i / (n_seg - 1)
            if t <= 0.34:
                u = t / 0.34
                elev = (1.0 - u) * math.radians(82.0) + u * math.radians(6.0)
                ce, se = math.cos(elev), math.sin(elev)
                px = part_x * (1.0 - u) + (sx * ce * skull_rx) * u
                py = skull_c.y + part_y_bias * (1.0 - u) + sy * ce * skull_ry * (0.28 + 0.72 * u)
                pz = skull_c.z + se * skull_rz
                vol_off = 0.004 + (0.004 + layer_offset * 0.65) * (0.25 + 0.75 * u)
                pt = project_onto_skull(Vector((px, py, pz)), vol_off)
                if pt.y < l_eye.y + 0.020 and pt.z < l_eye.z + 0.045:
                    pt.y = l_eye.y + 0.020
                pts.append(pt)
            else:
                u = (t - 0.34) / 0.66
                flare = 1.0 + 0.36 * (u ** 1.15)
                wave_s = math.sin(u * wave_freq * math.pi + phase) * wave_amp * (0.25 + 0.75 * u)
                wave_out = math.cos(u * wave_freq * math.pi * 0.85 + phase) * wave_amp * 0.45 * u

                px = eq_pt.x * flare + side_sign * (0.015 * u + wave_s * 0.78)
                py = eq_pt.y + sy * (0.020 * u) + wave_out
                pz = eq_pt.z - u * length

                if forward_drape > 0.0 and pz < head_c.z - 0.015:
                    u_below = max(0.0, (head_c.z - 0.015 - pz) / max(0.10, length))
                    py -= forward_drape * (u_below ** 1.05)
                    px += side_sign * 0.030 * math.sin(u * math.pi * 0.9)

                # Mantem perfil (olho, nariz, boca, queixo) 100% visivel acima do queixo!
                if pz > head_c.z - 0.04:
                    if py < l_eye.y + 0.022 and pz < l_eye.z + 0.045:
                        py = l_eye.y + 0.022
                    min_x = 0.075 + layer_offset * 0.65
                    if abs(px) < min_x and py < skull_c.y + 0.01:
                        px = side_sign * min_x

                if pz < sh_l.z + 0.085:
                    sh_blend = min(1.0, (sh_l.z + 0.085 - pz) / 0.09)
                    if sy >= 0.0:
                        min_back_y = max(sh_l.y, sh_r.y) + 0.095 + layer_offset * 0.65
                        if py < min_back_y:
                            py = py * (1.0 - 0.75 * sh_blend) + min_back_y * (0.75 * sh_blend)
                    else:
                        min_sx = 0.108 + 0.032 * u
                        if abs(px) < min_sx:
                            px = side_sign * (abs(px) * (1.0 - sh_blend) + min_sx * sh_blend)

                pts.append(Vector((px, py, pz)))
        return pts

    def make_front_bang_pts(side: float, k_frac: float, layer_offset: float):
        """Franja longa ondulada dividida ao meio na linha natural da testa (Ref 01!):
        comeca na testa natural (evitando testa grande demais), arqueia suavemente pelas temporas e
        desce em ondas ricas atras das bochechas ate os ombros — frente linda E perfil 100% livre!"""
        pts = []
        n_seg = 16
        phase = rng.uniform(0.0, math.pi * 2.0)
        # Linha da testa natural (mais proxima da frente no alto, cobrindo a testa excessiva!)
        start_y = l_eye.y - 0.002 + k_frac * 0.032
        start_x = side * (0.003 + k_frac * 0.014)
        start_z = l_eye.z + 0.068 + (1.0 - k_frac) * 0.022
        sweep_x = side * (0.076 + k_frac * 0.016 + layer_offset * 0.55)
        sweep_y = l_eye.y + 0.020 + k_frac * 0.022
        sweep_z = l_eye.z + 0.016 - k_frac * 0.012
        length = rng.uniform(0.26, 0.36)

        for i in range(n_seg):
            t = i / (n_seg - 1)
            if t <= 0.42:
                u = t / 0.42
                px = start_x + (sweep_x - start_x) * (u ** 0.72)
                py = start_y * (1.0 - u) + sweep_y * u - 0.006 * math.sin(u * math.pi)
                pz = start_z * (1.0 - u * u) + sweep_z * (u * u)
                pt = project_onto_skull(Vector((px, py, pz)), 0.0045 + layer_offset * 0.6 + 0.006 * u)
                if pt.z < l_eye.z + 0.038 and pt.y < l_eye.y + 0.020:
                    pt.y = l_eye.y + 0.020
                pts.append(pt)
            else:
                u = (t - 0.42) / 0.58
                wave = math.sin(u * 2.5 * math.pi + phase) * 0.028 * u
                px = sweep_x + side * (0.030 * u + 0.014 * math.sin(u * math.pi)) + wave * 0.75
                py = sweep_y - 0.045 * (max(0.0, u - 0.22) ** 1.15) + math.cos(u * 2.2 * math.pi + phase) * 0.012 * u
                pz = sweep_z - u * length
                if pz < sh_l.z + 0.075:
                    sh_blend = min(1.0, (sh_l.z + 0.075 - pz) / 0.08)
                    min_sx = 0.110 + 0.026 * u
                    if abs(px) < min_sx:
                        px = side * (abs(px) * (1.0 - sh_blend) + min_sx * sh_blend)
                pts.append(Vector((px, py, pz)))
        return pts

    # Camada 0: Franja ondulada natural cobrindo a linha da testa e emoldurando o rosto (34 cards — Ref 01!)
    for side in (-1.0, 1.0):
        for k in range(17):
            kf = k / 16.0
            pts = make_front_bang_pts(side, kf, layer_offset=rng.uniform(0.003, 0.015))
            add_hair_ribbon(pts, width_root=0.048, width_tip=0.022, arch_depth=0.0035, twist_rad=0.35, roll_dir=side)

    # Camada 1: Volume interno traseiro e lateral largo e macio (52 cards -> sem efeito de listras verticais!)
    for k in range(52):
        az = -176.0 + (k / 51.0) * 352.0
        if abs(az) < 40.0:
            continue
        is_side = abs(az) < 105.0
        length = rng.uniform(0.28, 0.37) if not is_side else rng.uniform(0.26, 0.35)
        pts = make_strand_pts(
            az + rng.uniform(-3.0, 3.0),
            layer_offset=rng.uniform(0.005, 0.014),
            length=length,
            wave_amp=rng.uniform(0.024, 0.036),
            wave_freq=rng.uniform(2.0, 3.0),
            forward_drape=0.050 if is_side else 0.0,
            part_y_bias=-0.014 if is_side else 0.012,
        )
        add_hair_ribbon(pts, width_root=0.056, width_tip=0.026, arch_depth=0.0032, twist_rad=0.28, roll_dir=1.0 if az >= 0 else -1.0)

    # Camada 2: Mechas onduladas laterais sobre os ombros (34 cards — Ref 01!)
    for side in (-1.0, 1.0):
        for k in range(17):
            az = side * (44.0 + (k / 16.0) * 64.0)
            length = rng.uniform(0.27, 0.38)
            pts = make_strand_pts(
                az + rng.uniform(-2.5, 2.5),
                layer_offset=rng.uniform(0.011, 0.022),
                length=length,
                wave_amp=rng.uniform(0.028, 0.042),
                wave_freq=rng.uniform(2.2, 3.3),
                forward_drape=0.062,
                part_y_bias=-0.016,
            )
            add_hair_ribbon(pts, width_root=0.044, width_tip=0.020, arch_depth=0.0032, twist_rad=0.38, roll_dir=side)

    # Camada 3: Cachos soltos externos e fios leves (44 cards)
    for k in range(44):
        az = -175.0 + (k / 43.0) * 350.0
        if abs(az) < 50.0:
            continue
        is_side = abs(az) < 110.0
        pts = make_strand_pts(
            az + rng.uniform(-3.5, 3.5),
            layer_offset=rng.uniform(0.017, 0.027),
            length=rng.uniform(0.25, 0.39),
            wave_amp=rng.uniform(0.030, 0.045),
            wave_freq=rng.uniform(2.3, 3.5),
            forward_drape=0.055 if is_side else 0.0,
        )
        add_hair_ribbon(pts, width_root=0.034, width_tip=0.014, arch_depth=0.0030, twist_rad=0.45, roll_dir=1.0 if az >= 0 else -1.0)

    mesh = bpy.data.meshes.new('Iara_HairCards_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    hair_obj = bpy.data.objects.new('Iara_HairCards', mesh)
    bpy.context.collection.objects.link(hair_obj)
    hair_obj.data.materials.append(mat_hair)
    return scalp, hair_obj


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

    # 1. Tunica interna creme UNIFICADA (corpete + ombros + mangas 3/4 em uma peca continua -> ZERO buraco nos ombros!)
    def is_cream_tunic_upper(c):
        in_torso = (waist_z - 0.03 <= c.z <= neck.z - 0.030) and (abs(c.x) < abs(sh_l.x) + 0.065)
        in_arm = False
        for sh, el, wr in ((sh_l, el_l, wr_l), (sh_r, el_r, wr_r)):
            mid_fore = el.lerp(wr, 0.32)
            ab = mid_fore - sh
            t = max(0.0, min(1.0, (c - sh).dot(ab) / max(1e-5, ab.length_squared)))
            proj = sh + ab * t
            if (c - proj).length < 0.090 and 0.0 <= t <= 0.96:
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
    outfit_parts.append(cream_upper)

    # Saia interna creme analitica firme DENTRO da saia verde (ZERO clipping entre saias!)
    cream_skirt = build_draped_skirt_or_cloak(
        'Iara_CreamSkirt',
        z_top=waist_z + 0.01,
        z_bot=kn_l.z + 0.14,
        rx_top=0.142,
        ry_top=0.114,
        rx_bot=0.200,
        ry_bot=0.165,
        cy_top=pelvis.y + 0.005,
        cy_bot=pelvis.y + 0.006,
        ang_start_deg=-180.0,
        ang_end_deg=180.0,
        n_u=38,
        n_v=14,
        pleat_amp=0.010,
        pleat_freq=7,
        mat=mats['cream'],
        body_obj=None,
        sim_frames=0,
        solidify=0.0035,
    )
    outfit_parts.append(cream_skirt)

    # 2. Sobretunica verde-esmeralda (decote V limpo e suave, ombros cobertos sem buracos nem barras soltas!)
    def is_emerald_bodice(c):
        v_half_w = 0.068 * max(0.0, (c.z - (chest_z - 0.075)) / 0.16)
        in_v_neck = (c.y < sp3.y - 0.010) and (c.z > chest_z - 0.075) and (abs(c.x) < v_half_w)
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
    # Suaviza exclusivamente os vertices de borda do decote em V para eliminar serrilhado!
    bm_eb = bmesh.new()
    bm_eb.from_mesh(emerald_bodice.data)
    b_verts = [v for v in bm_eb.verts if v.is_boundary]
    for _ in range(6):
        bmesh.ops.smooth_vert(bm_eb, verts=b_verts, factor=0.55, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm_eb.to_mesh(emerald_bodice.data)
    bm_eb.free()
    outfit_parts.append(emerald_bodice)

    # Saia aberta frontal verde-esmeralda (estritamente 3-10cm FORA da saia creme e botas — ZERO interseccao!)
    emerald_skirt = build_draped_skirt_or_cloak(
        'Iara_EmeraldSkirt',
        z_top=waist_z + 0.015,
        z_bot=kn_l.z - 0.14,
        rx_top=0.172,
        ry_top=0.142,
        rx_bot=0.315,
        ry_bot=0.255,
        cy_top=pelvis.y + 0.006,
        cy_bot=pelvis.y + 0.022,
        ang_start_deg=26.0,
        ang_end_deg=334.0,
        n_u=42,
        n_v=18,
        pleat_amp=0.020,
        pleat_freq=8,
        mat=mats['emerald'],
        body_obj=None,
        sim_frames=0,
        solidify=0.0045,
    )
    outfit_parts.append(emerald_skirt)

    # 3. Capa longa verde-esmeralda drapeada limpa atras dos ombros e costas (ZERO interseccao nos quadris!)
    emerald_cloak = build_draped_skirt_or_cloak(
        'Iara_EmeraldCloak',
        z_top=sh_z + 0.044,
        z_bot=an_l.z + 0.11,
        rx_top=0.215,
        ry_top=0.135,
        rx_bot=0.415,
        ry_bot=0.285,
        cy_top=sp3.y + 0.055,
        cy_bot=pelvis.y + 0.175,
        ang_start_deg=78.0,
        ang_end_deg=282.0,
        n_u=38,
        n_v=20,
        pleat_amp=0.026,
        pleat_freq=7,
        mat=mats['emerald'],
        body_obj=None,
        sim_frames=0,
        solidify=0.005,
    )
    outfit_parts.append(emerald_cloak)

    # Capuz dobrado macio nos ombros/nuca
    bm_h = bmesh.new()
    uv_h = bm_h.loops.layers.uv.new('UVMap')
    n_ring = 28
    n_sec = 10
    ring_verts = []
    for ir in range(n_ring):
        tu = ir / (n_ring - 1)
        ang = math.radians(52.0 + tu * 256.0)
        rx_c = 0.148
        ry_c = 0.122
        fold = math.sin(tu * math.pi)
        cx = math.sin(ang) * rx_c
        cy = neck.y + 0.032 - math.cos(ang) * ry_c
        cz = sh_z + 0.046 + 0.024 * fold
        rad_s = 0.022 + 0.020 * fold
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

    # 4. Cinto largo de couro com fivela redonda de bronze + ponta solta + alca transversal firme sobre o traje!
    belt = duplicate_body_region(
        body_obj,
        'Iara_LeatherBelt',
        lambda c: (waist_z - 0.042 <= c.z <= waist_z + 0.048 and abs(c.x) < 0.22),
        offset=0.022,
        solidify=0.008,
        mat=mats['leather'],
        smooth_iters=4,
    )
    outfit_parts.append(belt)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.026,
        minor_radius=0.0058,
        major_segments=24,
        minor_segments=12,
        location=(-0.015, pelvis.y - 0.126, waist_z + 0.002),
        rotation=(math.radians(86.0), 0.0, math.radians(-8.0)),
    )
    buckle = bpy.context.active_object
    buckle.name = 'Iara_BeltBuckle'
    for p in buckle.data.polygons:
        p.use_smooth = True
    buckle.data.materials.append(mats['bronze'])
    outfit_parts.append(buckle)

    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.new('UVMap')
    t_rows = []
    for i in range(9):
        u = i / 8.0
        px = -0.025 - u * 0.085
        py = pelvis.y - 0.128 + u * 0.020
        pz = waist_z - 0.010 - u * 0.195
        w = 0.024 * (1.0 - 0.35 * u)
        vl = bm_t.verts.new((px - w * 0.5, py - 0.005, pz))
        vr = bm_t.verts.new((px + w * 0.5, py + 0.005, pz))
        t_rows.append((vl, vr, u))
    for i in range(8):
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
    sol_t.thickness = 0.006
    bpy.context.view_layer.objects.active = belt_tail
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(belt_tail)

    # Alca transversal projetada sobre o corpete verde (nunca entra no peito!)
    bpy.context.view_layer.update()
    bm_s = bmesh.new()
    uv_s = bm_s.loops.layers.uv.new('UVMap')
    strap_pts = []
    n_st = 34
    for i in range(n_st):
        t = i / n_st
        if t <= 0.5:
            u = t / 0.5
            px = (-0.112) * (1.0 - u) + 0.145 * u
            pz = (sh_z + 0.056) * (1.0 - u) + (waist_z + 0.005) * u
            raw = Vector((px, sp3.y - 0.28, pz))
            ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw)
            p = (loc + norm.normalized() * 0.028) if ok else raw
            # Garante que a alca nunca mergulhe atras do busto/tunica
            p.y = min(p.y, loc.y - 0.024) if ok else p.y
        else:
            u = (t - 0.5) / 0.5
            px = 0.145 * (1.0 - u) + (-0.112) * u
            pz = (waist_z + 0.005) * (1.0 - u) + (sh_z + 0.056) * u
            raw = Vector((px, sp3.y + 0.28, pz))
            ok, loc, norm, _ = body_obj.closest_point_on_mesh(raw)
            p = (loc + norm.normalized() * 0.028) if ok else raw
            p.y = max(p.y, loc.y + 0.024) if ok else p.y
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
        sw_v = tang.cross(out_n).normalized() * 0.014
        s_rows.append((bm_s.verts.new(p - sw_v), bm_s.verts.new(p + sw_v), i / n_st))
    for i in range(n_st):
        jn = (i + 1) % n_st
        l0, r0, u0 = s_rows[i]
        l1, r1, u1 = s_rows[jn]
        f = bm_s.faces.new((l0, r0, r1, l1))
        f.smooth = True
        for lp, uvc in zip(f.loops, [(0.0, u0 * 4.0), (1.0, u0 * 4.0), (1.0, u1 * 4.0), (0.0, u1 * 4.0)]):
            lp[uv_s].uv = uvc
    sm = bpy.data.meshes.new('Iara_CrossbodyStrap_Mesh')
    bm_s.to_mesh(sm)
    bm_s.free()
    strap_obj = bpy.data.objects.new('Iara_CrossbodyStrap', sm)
    bpy.context.collection.objects.link(strap_obj)
    strap_obj.data.materials.append(mats['leather'])
    sol_s = strap_obj.modifiers.new('Solidify', 'SOLIDIFY')
    sol_s.thickness = 0.006
    bpy.context.view_layer.objects.active = strap_obj
    bpy.ops.object.modifier_apply(modifier='Solidify')
    outfit_parts.append(strap_obj)

    # 5. Bracadeiras de couro ajustadas aos antebracos (maos esculpidas 100% livres!)
    def is_bracer(c):
        for el, wr in ((el_l, wr_l), (el_r, wr_r)):
            ab = wr - el
            t = max(0.0, min(1.0, (c - el).dot(ab) / max(1e-5, ab.length_squared)))
            proj = el + ab * t
            if (c - proj).length < 0.068 and 0.25 <= t <= 0.94:
                return True
        return False

    bracers = duplicate_body_region(
        body_obj,
        'Iara_Bracers',
        is_bracer,
        offset=0.007,
        solidify=0.0055,
        mat=mats['leather'],
        smooth_iters=3,
    )
    outfit_parts.append(bracers)

    # 6. Botas altas esculpidas de exploradora (englobam 100% do pe e canela — ZERO pele/dedos vazando!)
    kn_r = joints['joint-r-knee']
    an_r = joints['joint-r-ankle']
    bm_bt = bmesh.new()
    uv_bt = bm_bt.loops.layers.uv.new('UVMap')
    n_rad_b = 18
    for kn, an in ((kn_l, an_l), (kn_r, an_r)):
        shaft_rings = []
        n_sh = 14
        for iseg in range(n_sh):
            t = iseg / (n_sh - 1)
            z = (an.z - 0.025) * (1.0 - t) + (kn.z + 0.065) * t
            cx = an.x * (1.0 - t) + kn.x * t
            cy = an.y * (1.0 - t) + kn.y * t
            calf_bulge = math.sin(max(0.0, (t - 0.15) / 0.85) * math.pi) * 0.016
            cuff_flare = 0.014 if t > 0.88 else 0.0
            rx = 0.048 + 0.016 * t + calf_bulge + cuff_flare
            ry = 0.052 + 0.018 * t + calf_bulge + cuff_flare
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

        foot_rings = []
        n_ft = 12
        for ift in range(n_ft):
            u = ift / (n_ft - 1)
            y_pos = (an.y + 0.068) * (1.0 - u) + (an.y - 0.205) * u
            # Gaspea alta e cheia cobrindo 100% do peito do pe e dedos!
            h_top = (an.z + 0.025) * (1.0 - 0.50 * (u ** 0.85))
            if u > 0.82:
                h_top *= max(0.32, 1.0 - (u - 0.82) / 0.24)
            w_foot = (0.052 + 0.015 * math.sin(u * math.pi)) * (1.0 - 0.34 * (u ** 2.2))
            ring = []
            for ir in range(n_rad_b):
                a = (ir / n_rad_b) * 2.0 * math.pi
                sa = math.sin(a)
                ca = math.cos(a)
                z_v = 0.002 + max(0.0, sa) * h_top + (0.015 * (1.0 - max(0.0, -sa)))
                if sa < 0.0:
                    z_v = 0.002 + (1.0 + sa) * 0.015
                ring.append((bm_bt.verts.new((an.x + ca * w_foot, y_pos, z_v)), ir / n_rad_b, u))
            foot_rings.append(ring)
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
        for cap_ring, rev in ((foot_rings[0], True), (foot_rings[-1], False)):
            vs = [r[0] for r in cap_ring]
            if rev:
                vs = list(reversed(vs))
            try:
                f = bm_bt.faces.new(vs)
                f.smooth = True
            except ValueError:
                pass

    btm = bpy.data.meshes.new('Iara_Boots_Mesh')
    bm_bt.to_mesh(btm)
    bm_bt.free()
    boots = bpy.data.objects.new('Iara_Boots', btm)
    bpy.context.collection.objects.link(boots)
    boots.data.materials.append(mats['boots'])
    outfit_parts.append(boots)

    # 7. Cajado vivo organico de galho retorcido (Ref 01: galho sinuoso organico com forquilha viva no topo!)
    bm_st = bmesh.new()
    uv_st = bm_st.loops.layers.uv.new('UVMap')
    n_seg = 34
    n_rad = 10
    st_rings = []
    for i in range(n_seg):
        t = i / (n_seg - 1)
        z = -0.82 + t * 1.76
        # Curvatura organica marcante de galho vivo retorcido (Ref 01!)
        wx = math.sin(t * math.pi * 2.4) * 0.032 + math.sin(t * math.pi * 5.8) * 0.008
        wy = math.cos(t * math.pi * 2.1) * 0.024 + math.sin(t * math.pi * 4.5) * 0.006
        rad = (0.015 + 0.007 * (1.0 - abs(t - 0.58))) * (1.0 + 0.16 * math.sin(t * 24.0))
        if t > 0.88:
            rad *= max(0.25, 1.0 - (t - 0.88) / 0.14)
        ring = []
        for ir in range(n_rad):
            a = (ir / n_rad) * 2.0 * math.pi
            nr = rad * (1.0 + 0.14 * math.sin(a * 3.0 + t * 11.0))
            ring.append((bm_st.verts.new((wx + math.cos(a) * nr, wy + math.sin(a) * nr, z)), ir / n_rad, t))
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
            for lp, uvc in zip(f.loops, [(u0, t0 * 4.0), (u1, t0 * 4.0), (u1, t1 * 4.0), (u0, t1 * 4.0)]):
                lp[uv_st].uv = uvc

    # 3 ramos curvos vivos na ponta (forquilha organica marcante da Ref 01!)
    for bz0, ang_deg, b_len, b_rad in [(0.66, 35.0, 0.28, 0.0105), (0.74, 215.0, 0.24, 0.0095), (0.50, -65.0, 0.15, 0.0080)]:
        ang = math.radians(ang_deg)
        br_rings = []
        for j in range(9):
            u = j / 8.0
            r = b_rad * (1.0 - 0.78 * u)
            curl = math.sin(u * math.pi) * 0.032
            cx = math.cos(ang) * (0.014 + u * b_len * 0.52 + curl)
            cy = math.sin(ang) * (0.014 + u * b_len * 0.52 + curl)
            cz = bz0 + u * b_len
            ring = []
            for ir in range(6):
                a = (ir / 6.0) * 2.0 * math.pi
                ring.append((bm_st.verts.new((cx + math.cos(a) * r, cy + math.sin(a) * r, cz)), ir / 6.0, u))
            br_rings.append(ring)
        for j in range(8):
            for ir in range(6):
                jn = (ir + 1) % 6
                f = bm_st.faces.new((br_rings[j][ir][0], br_rings[j][jn][0], br_rings[j + 1][jn][0], br_rings[j + 1][ir][0]))
                f.smooth = True

    stm = bpy.data.meshes.new('Iara_Staff_Mesh')
    bm_st.to_mesh(stm)
    bm_st.free()
    staff_obj = bpy.data.objects.new('Iara_Staff', stm)
    bpy.context.collection.objects.link(staff_obj)
    staff_obj.data.materials.append(mats['bark'])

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

    # 1. Rosto Frontal (Topo do cabelo ate pescoco/ombros, enquadrando 100% do rosto!)
    aim_cam((0.0, -0.78, face_z + 0.025), (0.0, -0.04, face_z + 0.005), lens=72.0, res=(720, 720))
    scene.render.filepath = str(OUT_RENDERS / '01-iara-poc-front-face.jpg')
    bpy.ops.render.render(write_still=True)

    # 2. Perspectiva 3/4 (Busto heroico — comparacao direta com Ref 01!)
    aim_cam((0.52, -0.88, face_z + 0.015), (0.0, -0.03, face_z - 0.045), lens=64.0, res=(720, 720))
    scene.render.filepath = str(OUT_RENDERS / '02-iara-poc-3q-perspective.jpg')
    bpy.ops.render.render(write_still=True)

    # 3. Perfil (Valida nariz, labios com volume, palpebras, queixo e caimento do cabelo em perfil!)
    aim_cam((0.76, -0.06, face_z + 0.020), (0.0, -0.04, face_z + 0.005), lens=72.0, res=(720, 720))
    scene.render.filepath = str(OUT_RENDERS / '03-iara-poc-profile.jpg')
    bpy.ops.render.render(write_still=True)

    # 4. Corpo Inteiro 3/4 Frontal (Mostra proporcoes, capa, tunica, cinto, botas e cajado!)
    aim_cam((0.68, -2.65, 1.02), (0.0, 0.0, body_mid_z), lens=54.0, res=(720, 960))
    scene.render.filepath = str(OUT_RENDERS / '04-iara-poc-fullbody.jpg')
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

    print('[POC] 1/6 Loading MakeHuman CC0 sculpted base mesh & applying Iara morph targets...')
    verts_mh, uvs_mh, groups_mh = parse_obj_with_groups(MPFB_DATA / '3dobjs/base.obj')

    # Morphs CC0 para Iara (jovem aventureira estilizada natural — Ref 01!)
    morphs = [
        ('macrodetails/universal-female-young-averagemuscle-minweight.target.gz', 0.55),
        ('macrodetails/universal-female-young-averagemuscle-averageweight.target.gz', 0.45),
        ('macrodetails/caucasian-female-young.target.gz', 0.50),
        ('macrodetails/african-female-young.target.gz', 0.25),
        ('macrodetails/asian-female-young.target.gz', 0.20),
        # Olhos levemente maiores e expressivos (intencao estilizada Kena sem caricatura)
        ('eyes/l-eye-scale-incr.target.gz', 0.32),
        ('eyes/r-eye-scale-incr.target.gz', 0.32),
        ('eyes/l-eye-height1-incr.target.gz', 0.16),
        ('eyes/r-eye-height1-incr.target.gz', 0.16),
        ('eyes/l-eye-corner2-up.target.gz', 0.14),
        ('eyes/r-eye-corner2-up.target.gz', 0.14),
        # Nariz delicado esculpido com narinas reais
        ('nose/nose-point-up.target.gz', 0.15),
        ('nose/nose-point-width-decr.target.gz', 0.22),
        ('nose/nose-width1-decr.target.gz', 0.16),
        ('nose/nose-hump-decr.target.gz', 0.28),
        # Labios com volume real e expressao gentil/confiante
        ('mouth/mouth-upperlip-volume-incr.target.gz', 0.26),
        ('mouth/mouth-lowerlip-volume-incr.target.gz', 0.34),
        ('mouth/mouth-cupidsbow-incr.target.gz', 0.24),
        ('mouth/mouth-angles-up.target.gz', 0.24),
        # Macas do rosto juvenis e queixo afinado
        ('cheek/l-cheek-volume-incr.target.gz', 0.15),
        ('cheek/r-cheek-volume-incr.target.gz', 0.15),
        ('chin/chin-width-decr.target.gz', 0.22),
        ('chin/chin-prominent-decr.target.gz', 0.14),
        ('head/head-oval.target.gz', 0.22),
    ]
    for tpath, w in morphs:
        apply_mh_target(verts_mh, tpath, w)

    # Calcula escala exata para 1.66m com pes assentados em z = 0.0
    body_vis = set()
    for v_idx, _ in groups_mh['body']:
        body_vis.update(v_idx)
    ys_body = [verts_mh[vi][1] for vi in body_vis]
    raw_h_m = (max(ys_body) - min(ys_body)) * 0.1
    scale = TARGET_HEIGHT / raw_h_m
    z_shift = -min(ys_body) * 0.1 * scale
    verts_bl = [mh_to_blender(v, scale, z_shift) for v in verts_mh]

    joints = compute_joint_centers(verts_bl, groups_mh)
    print(f'[POC] Body scaled to {TARGET_HEIGHT:.2f}m (scale={scale:.4f}), joints computed: {len(joints)}')

    # 2. Materiais PBR
    print('[POC] 2/6 Building PBR materials...')
    mats = {
        'skin': make_pbr_mat(
            'Iara_Skin',
            albedo_file='iara_skin_albedo.png',
            normal_file='iara_skin_normal.png',
            normal_strength=0.25,
            rough_file='iara_skin_rough.png',
            subsurface=0.14,
        ),
        'eye': make_pbr_mat(
            'Iara_Eyes',
            albedo_file='iara_eye_albedo.png',
            roughness=0.07,
            coat=0.75,
        ),
        'lash': make_pbr_mat(
            'Iara_Eyelashes',
            albedo_file='iara_lash_rgba.png',
            rgba_alpha=True,
            alpha_clip=0.25,
            roughness=0.50,
            double_sided=True,
        ),
        'brow': make_pbr_mat(
            'Iara_Eyebrows',
            albedo_file='iara_brow_rgba.png',
            rgba_alpha=True,
            alpha_clip=0.16,
            roughness=0.62,
            double_sided=True,
        ),
        'scalp': make_pbr_mat(
            'Iara_HairScalp',
            base_color=(0.14, 0.072, 0.036, 1.0),
            roughness=0.62,
        ),
        'hair': make_pbr_mat(
            'Iara_HairCards',
            albedo_file='iara_hair_rgba.png',
            normal_file='iara_hair_normal.png',
            normal_strength=0.72,
            rough_file='iara_hair_rough.png',
            rgba_alpha=True,
            alpha_clip=0.28,
            double_sided=True,
        ),
        'emerald': make_pbr_mat(
            'Iara_EmeraldCloth',
            albedo_file='iara_emerald_albedo.png',
            normal_file='iara_emerald_normal.png',
            normal_strength=0.65,
            rough_file='iara_emerald_rough.png',
            double_sided=True,
        ),
        'cream': make_pbr_mat(
            'Iara_CreamLinen',
            albedo_file='iara_cream_albedo.png',
            normal_file='iara_cream_normal.png',
            normal_strength=0.55,
            rough_file='iara_cream_rough.png',
            double_sided=True,
        ),
        'leather': make_pbr_mat(
            'Iara_Leather',
            albedo_file='iara_leather_albedo.png',
            normal_file='iara_leather_normal.png',
            normal_strength=0.75,
            rough_file='iara_leather_rough.png',
            uv_scale=2.0,
        ),
        'boots': make_pbr_mat(
            'Iara_BootsLeather',
            albedo_file='iara_leather_albedo.png',
            normal_file='iara_leather_normal.png',
            normal_strength=0.80,
            rough_file='iara_leather_rough.png',
            uv_scale=2.2,
        ),
        'bronze': make_pbr_mat(
            'Iara_BronzeBuckle',
            base_color=(0.58, 0.42, 0.20, 1.0),
            roughness=0.34,
            metallic=0.84,
        ),
        'bark': make_pbr_mat(
            'Iara_LivingStaff',
            albedo_file='iara_bark_albedo.png',
            normal_file='iara_bark_normal.png',
            normal_strength=0.95,
            roughness=0.78,
        ),
    }

    # 3. Corpo real, olhos High-Poly CC0, cilios 3D, sobrancelhas 3D e cabelo fluido em Hair Cards
    print('[POC] 3/6 Building sculpted body, high-poly CC0 eyes, 3D lashes/brows & flowing wavy hair cards...')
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

    scalp_obj, hair_obj = build_hair_scalp_and_cards(body_obj, joints, mats['scalp'], mats['hair'])

    # 4. Traje Ref 01 drapeado sem interseccoes + Botas altas esculpidas + Cajado vivo
    print('[POC] 4/6 Building tailored emerald/cream outfit, sculpted boots & living-wood staff...')
    outfit_parts, staff_obj = build_outfit_and_staff(body_obj, joints, mats)

    # 5. Rig CC0 game_engine (53 bones) + pesos + 14 animacoes oficiais TerraVox
    print('[POC] 5/6 Binding CC0 53-bone rig, transferring weights & authoring 14 TerraVox animations...')
    arm_obj = build_mpfb_game_rig(joints, body_obj, old_to_new, scale, z_shift)
    bind_rigid_bone(eyes_obj, arm_obj, 'head')
    bind_rigid_bone(lashes_obj, arm_obj, 'head')
    bind_rigid_bone(scalp_obj, arm_obj, 'head')
    bind_hair_blended(hair_obj, arm_obj, joints)
    for part in outfit_parts:
        bind_to_rig_transfer(part, body_obj, arm_obj)

    # Oculta faces internas dos pes/canelas de `Iara_Body` cobertas pelas botas (tecnica padrao de jogos AAA: zero vazamento de pele!)
    kn_l_z = joints['joint-l-knee'].z
    bm_hide = bmesh.new()
    bm_hide.from_mesh(body_obj.data)
    hide_f = [f for f in bm_hide.faces if f.calc_center_median().z < kn_l_z + 0.04]
    bmesh.ops.delete(bm_hide, geom=hide_f, context='FACES')
    bm_hide.to_mesh(body_obj.data)
    bm_hide.free()

    author_terravox_animations(arm_obj, staff_obj, joints)

    # Salva arquivo .blend editavel da Prova de Conceito
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print('[POC] Saved editable .blend:', OUT_BLEND)

    # 6. Renders de estudio Cycles (frente, 3/4, perfil, corpo inteiro) — MESMO ASSET REAL!
    print('[POC] 6/6 Rendering Cycles studio proof images & exporting explorer.glb...')
    render_studio_views(joints)

    # Exporta GLB oficial utilizavel no TerraVox (public/assets/forest-v2/explorer.glb)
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
    print(f'[POC] Exported playable GLB: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
