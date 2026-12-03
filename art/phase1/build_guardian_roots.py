#!/usr/bin/env python3
"""Guardiao das Raizes (OS-TVX-004 Fase 1 — Ref 02):
Espirito ancestral monumental da Mata Atlantica (~3,85 m):
  - Rosto arboreo profundamente esculpido: sobrancelhas nodosas franzidas, orbitas oculares profundas,
    nariz esculpido com narinas, macas do rosto marcadas, barba pendente em tiras de casca,
    orelhas pontudas de madeira com brilho ambar interno e olhos ambar incandescentes (Guardian_EyesMask)
  - Galhada monumental ramificada de cervo-arvore (~1,25 m acima da coroa) com galhos secundarios,
    pontas organicas e coroa de musgo com gema esmeralda na testa
  - Tronco, bracos e pernas formados por dezenas de raizes nodosas entrelacadas sobre musculatura
    organica, manto aveludado de musgo nos ombros, garras articuladas de 4 dedos e raizes pendentes
  - Coracao de cristal esmeralda lapidado aninhado em teia de raizes no peito (Guardian_HeartCrystal)
    + gema secundaria ambar no plexo solar (exatamente como Ref 02!)
  - PBR fotogrametrico CC0 (Poly Haven bark_willow aprimorado) + musgo aveludado
  - Armadura compativel de 24 ossos + todos os 14 clipes obrigatorios do motor TerraVox
  - Exporta public/assets/forest-v2/guardian.glb + public/assets/v3/guardians/guardian-roots.glb
    + salva .blend + 4 renders Cycles de homologacao!
"""
import math
import random
import shutil
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_DIR = ROOT / 'art/phase1/textures'
SRC_DIR = ROOT / 'art/phase1/sources'
OUT_GLB = ROOT / 'public/assets/forest-v2/guardian.glb'
OUT_GLB_V3 = ROOT / 'public/assets/v3/guardians/guardian-roots.glb'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase1/guardian'
SRC_DIR.mkdir(parents=True, exist_ok=True)
OUT_RENDERS.mkdir(parents=True, exist_ok=True)

TAU = math.tau


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_image(name: str, colorspace='sRGB'):
    path = TEX_DIR / name
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_mat(
    name: str,
    albedo_img=None,
    normal_img=None,
    rough_img=None,
    base_color=(0.3, 0.22, 0.14, 1.0),
    metallic=0.05,
    roughness=0.82,
    emissive_color=(0, 0, 0, 1),
    emissive_strength=0.0,
    coat=0.0,
    normal_strength=1.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Coat Weight' in bsdf.inputs and coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.08
    bsdf.inputs['Emission Color'].default_value = emissive_color
    bsdf.inputs['Emission Strength'].default_value = emissive_strength
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    if albedo_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = albedo_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if rough_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = rough_img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
    if normal_img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = normal_img
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        nt.links.new(tex.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def add_gnarled_tube(bm, uv_l, pts, rads, seg=10, ridge_amp=0.14, ridge_freq=5, twist=1.2, uv_v_scale=1.5, cap=True):
    """Adiciona uma raiz ou galho organico sulcado e torcido ao bmesh."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rings = []
    acc_len = 0.0
    prev_n1 = None
    for i, (p, r) in enumerate(zip(pts, rads)):
        if i > 0:
            acc_len += (p - pts[i - 1]).length
        if i == 0:
            tan = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tan = (pts[-1] - pts[-2]).normalized()
        else:
            tan = (pts[i + 1] - pts[i - 1]).normalized()
        if prev_n1 is None:
            ref = Vector((1, 0, 0)) if abs(tan.x) < 0.85 else Vector((0, 0, 1))
            n1 = tan.cross(ref).normalized()
        else:
            n1 = (prev_n1 - tan * prev_n1.dot(tan))
            if n1.length < 1e-4:
                n1 = tan.cross(Vector((0, 1, 0)))
            n1.normalize()
        prev_n1 = n1
        n2 = tan.cross(n1).normalized()
        t_frac = i / max(1, n - 1)
        ring = []
        for j in range(seg):
            a = TAU * j / seg + twist * t_frac
            # Organic bark fluting / ridges!
            flute = 1.0 + ridge_amp * math.sin(a * ridge_freq + t_frac * 5.0) + (ridge_amp * 0.45) * math.cos(a * (ridge_freq + 2) - t_frac * 7.0)
            rr = max(0.004, r * flute)
            v = bm.verts.new(p + (n1 * math.cos(a) + n2 * math.sin(a)) * rr)
            ring.append(v)
        rings.append((ring, acc_len * uv_v_scale))

    for i in range(n - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for j in range(seg):
            jn = (j + 1) % seg
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.smooth = True
            u0, u1 = j / seg, (j + 1) / seg
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_l].uv = uv

    if cap:
        tip_start = bm.verts.new(pts[0] - (pts[1] - pts[0]).normalized() * (rads[0] * 0.45))
        tip_end = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * (rads[-1] * 0.55))
        for j in range(seg):
            jn = (j + 1) % seg
            f0 = bm.faces.new((tip_start, rings[0][0][jn], rings[0][0][j]))
            f0.smooth = True
            for lp in f0.loops:
                lp[uv_l].uv = (0.5, 0.0)
            f1 = bm.faces.new((rings[-1][0][j], rings[-1][0][jn], tip_end))
            f1.smooth = True
            for lp in f1.loops:
                lp[uv_l].uv = (0.5, 1.0)


def create_sculpted_guardian_head(mat_bark, mat_moss, mat_eyes, mat_emerald):
    """Esculpe o rosto solene e ancestral do Guardiao das Raizes (exatamente inspirado na Ref 02!)."""
    # Base sculpted head shell (facing -Y forward, centered around z=3.32)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    rows, cols = 22, 28
    grid = []
    for ri in range(rows + 1):
        v = ri / rows  # 0 = chin/beard base (z=2.92), 1 = crown top (z=3.80)
        z = 2.94 + v * 0.84
        # Narrow stern jaw -> broad prominent cheekbones -> brow -> mossy crown
        if v < 0.25:
            rx = 0.20 + 0.14 * (v / 0.25)
            ry_f = 0.22 + 0.14 * (v / 0.25)
        elif v < 0.72:
            t = (v - 0.25) / 0.47
            rx = 0.34 + 0.06 * math.sin(t * math.pi)
            ry_f = 0.36 + 0.05 * math.sin(t * math.pi)
        else:
            t = (v - 0.72) / 0.28
            rx = 0.34 * (1.0 - 0.42 * t)
            ry_f = 0.35 * (1.0 - 0.45 * t)
        ry_b = ry_f * 0.96

        ring = []
        for ci in range(cols):
            u = ci / cols
            ang = TAU * u  # 0 = -Y front, pi/2 = +X right, pi = +Y back, 3pi/2 = -X left
            sx = math.sin(ang)
            cy = -math.cos(ang)  # -1 at front face!
            x = sx * rx
            y = cy * (ry_f if cy < 0 else ry_b)

            # Deep anatomical wood-spirit face sculpting on the front hemisphere (cy < -0.18)!
            if cy < -0.18:
                front_w = max(0.0, (-cy - 0.18) / 0.82)
                ax = abs(x)
                # 1. Deep-set stern eye sockets around z=3.44, |x|=0.132
                eye_d = math.hypot((ax - 0.132) / 0.088, (z - 3.44) / 0.062)
                if eye_d < 1.35:
                    recess = math.cos(min(1.0, eye_d / 1.35) * math.pi * 0.5) ** 1.4
                    y += 0.155 * recess * front_w
                # 2. Bold furrowed V-shaped wooden brow plates arching over eyes (Ref 02!)
                brow_z = 3.53 + 0.056 * (ax / 0.24)
                brow_d = math.hypot((ax - 0.12) / 0.18, (z - brow_z) / 0.058)
                if brow_d < 1.3:
                    y -= 0.115 * (math.cos(min(1.0, brow_d / 1.3) * math.pi * 0.5) ** 1.3) * front_w
                # 3. Bold sculpted hooked wooden nose bridge & nostrils (z=3.22..3.52)
                if 3.20 <= z <= 3.54 and ax < 0.105:
                    nt = (z - 3.20) / 0.34
                    nose_prof = math.sin(nt * math.pi) ** 0.55
                    nose_w = math.cos(min(1.0, ax / 0.098) * math.pi * 0.5) ** 1.35
                    y -= (0.135 * nose_prof + 0.045 * (1.0 - nt)) * nose_w * front_w
                    nos_d = math.hypot((ax - 0.046) / 0.028, (z - 3.265) / 0.028)
                    if nos_d < 1.0:
                        y += 0.052 * math.cos(nos_d * math.pi * 0.5)
                # 4. Prominent sculpted wooden cheekbones & hollowed lower cheeks
                chk_d = math.hypot((ax - 0.19) / 0.11, (z - 3.32) / 0.072)
                if chk_d < 1.25:
                    y -= 0.082 * math.cos(min(1.0, chk_d / 1.25) * math.pi * 0.5) * front_w
                # 5. Stern downturned bark mouth fissure (z ~ 3.16)
                m_z = 3.165 - 0.046 * ((ax / 0.14) ** 1.5)
                if ax < 0.155 and abs(z - m_z) < 0.046:
                    m_dep = math.cos(abs(z - m_z) / 0.046 * math.pi * 0.5) * math.cos(ax / 0.155 * math.pi * 0.5)
                    y += 0.085 * m_dep * front_w
                # 6. Deep vertical carved wood-grain flutes across face!
                bark_rib = 0.024 * math.sin(x * 46.0 + z * 8.0) + 0.014 * math.cos(x * 84.0 - z * 14.0)
                y -= bark_rib * front_w
            else:
                rib = 0.028 * math.sin(ang * 12.0 + z * 6.0)
                x += sx * rib
                y += cy * rib

            ring.append(bm.verts.new(Vector((x, y - 0.04, z))))
        grid.append((ring, v))

    v_bot = bm.verts.new(Vector((0.0, -0.04, 2.91)))
    v_top = bm.verts.new(Vector((0.0, -0.02, 3.81)))
    for ri in range(rows):
        r0, v0 = grid[ri]
        r1, v1 = grid[ri + 1]
        for ci in range(cols):
            cn = (ci + 1) % cols
            f = bm.faces.new((r0[ci], r0[cn], r1[cn], r1[ci]))
            f.smooth = True
            for lp, uv in zip(f.loops, [(ci / cols * 2.0, v0 * 1.6), ((ci + 1) / cols * 2.0, v0 * 1.6), ((ci + 1) / cols * 2.0, v1 * 1.6), (ci / cols * 2.0, v1 * 1.6)]):
                lp[uv_l].uv = uv
    for ci in range(cols):
        cn = (ci + 1) % cols
        f0 = bm.faces.new((v_bot, grid[0][0][cn], grid[0][0][ci]))
        f0.smooth = True
        for lp in f0.loops:
            lp[uv_l].uv = (0.5, 0.0)
        f1 = bm.faces.new((grid[-1][0][ci], grid[-1][0][cn], v_top))
        f1.smooth = True
        for lp in f1.loops:
            lp[uv_l].uv = (0.5, 1.0)

    # Flowing sculpted bark beard & cheek-framing gnarled root strands (Ref 02!)
    rng = random.Random(42)
    for bi in range(13):
        t = (bi / 12.0) - 0.5
        bx = t * 0.34
        by = -0.35 + abs(t) * 0.16
        blen = 0.56 - abs(t) * 0.30 + rng.uniform(-0.05, 0.08)
        pts = [
            (bx, by, 3.12),
            (bx * 1.08 + rng.uniform(-0.025, 0.025), by - 0.045, 3.12 - blen * 0.48),
            (bx * 0.88, by - 0.015, 3.12 - blen),
        ]
        add_gnarled_tube(bm, uv_l, pts, [0.040, 0.028, 0.008], seg=7, ridge_amp=0.18, twist=0.8)

    # Pointed sculpted woodland bark ears sweeping outward & slightly up (Ref 02!)
    for side in (-1, 1):
        ear_pts = [
            (side * 0.30, -0.05, 3.45),
            (side * 0.49, -0.02, 3.56),
            (side * 0.66,  0.03, 3.68),
            (side * 0.78,  0.07, 3.77),
        ]
        add_gnarled_tube(bm, uv_l, ear_pts, [0.095, 0.076, 0.044, 0.010], seg=9, ridge_amp=0.14, twist=0.4)
        for tw_i in range(3):
            tw_pts = [
                (side * (0.30 + tw_i * 0.04), -0.10 + tw_i * 0.04, 3.32 - tw_i * 0.05),
                (side * (0.48 + tw_i * 0.05), -0.16 + tw_i * 0.03, 3.38 + tw_i * 0.04),
                (side * (0.58 + tw_i * 0.06), -0.18 + tw_i * 0.02, 3.50 + tw_i * 0.06),
            ]
            add_gnarled_tube(bm, uv_l, tw_pts, [0.018, 0.011, 0.004], seg=6, ridge_amp=0.12)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Guardian_Head_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    head_obj = bpy.data.objects.new('Guardian_Head', mesh)
    bpy.context.collection.objects.link(head_obj)
    head_obj.data.materials.append(mat_bark)

    parts = [('Head', head_obj)]

    # Blazing warm amber-gold eyes + subtle glowing inner-ear ember (FIXED res['verts']!)
    bm_e = bmesh.new()
    for side in (-1, 1):
        res_eye = bmesh.ops.create_uvsphere(bm_e, u_segments=14, v_segments=10, radius=0.052)
        rot_e = Euler((0.0, side * 0.16, side * -0.18)).to_matrix()
        for v in res_eye['verts']:
            p = rot_e @ Vector((v.co.x * 1.24, v.co.y * 0.72, v.co.z * 0.84))
            v.co = p + Vector((side * 0.132, -0.348, 3.435))
        # Warm glowing inner ear ember nestled cleanly INSIDE the pointed ear!
        res_ear = bmesh.ops.create_uvsphere(bm_e, u_segments=10, v_segments=8, radius=0.036)
        rot_ear = Euler((0.0, side * -0.42, side * 0.15)).to_matrix()
        for v in res_ear['verts']:
            p = rot_ear @ Vector((v.co.x * 2.8, v.co.y * 0.42, v.co.z * 0.62))
            v.co = p + Vector((side * 0.53, -0.072, 3.59))
    for f in bm_e.faces:
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces)
    m_e = bpy.data.meshes.new('Guardian_EyesMask_Mesh')
    bm_e.to_mesh(m_e)
    bm_e.free()
    eyes_obj = bpy.data.objects.new('Guardian_EyesMask', m_e)
    bpy.context.collection.objects.link(eyes_obj)
    eyes_obj.data.materials.append(mat_eyes)
    parts.append(('Head', eyes_obj))

    # Mossy forehead crown + small emerald brow crystal (Ref 02!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.16, location=(0.0, -0.10, 3.79))
    mc = bpy.context.active_object
    mc.name = 'Guardian_CrownMoss'
    mc.scale = (1.35, 1.25, 0.62)
    bpy.ops.object.transform_apply(scale=True)
    for v in mc.data.vertices:
        v.co += v.normal * (0.028 * math.sin(v.co.x * 26.0) * math.cos(v.co.y * 22.0))
    for p in mc.data.polygons:
        p.use_smooth = True
    mc.data.materials.append(mat_moss)
    parts.append(('Head', mc))

    # Small faceted emerald crystal nestled in the mossy brow!
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.072, location=(0.0, -0.305, 3.67))
    bgem = bpy.context.active_object
    bgem.name = 'Guardian_BrowGem'
    bgem.scale = (0.72, 0.55, 1.28)
    bpy.ops.object.transform_apply(scale=True)
    bgem.data.materials.append(mat_emerald)
    parts.append(('Head', bgem))
    return parts


def create_monumental_antlers(mat_bark):
    """Galhada monumental de cervo-arvore ramificada (Ref 02: arcos altos, galhos secundarios e pontas vivas!)."""
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    for side in (-1, 1):
        # Main sweeping antler bough rising from temple/crown up to z=5.05m!
        main_pts = [
            (side * 0.22, -0.04, 3.70),
            (side * 0.46,  0.00, 3.92),
            (side * 0.78,  0.04, 4.22),
            (side * 1.02,  0.06, 4.60),
            (side * 1.12,  0.05, 4.98),
            (side * 1.04,  0.02, 5.26),
        ]
        add_gnarled_tube(bm, uv_l, main_pts, [0.105, 0.088, 0.074, 0.058, 0.038, 0.014], seg=10, ridge_amp=0.16, twist=1.6)

        # Inner crown bough curving upward toward center (framing the emerald forehead — Ref 02!)
        inner_pts = [
            (side * 0.36, -0.02, 3.84),
            (side * 0.32, -0.06, 4.18),
            (side * 0.24, -0.05, 4.48),
            (side * 0.30, -0.02, 4.74),
        ]
        add_gnarled_tube(bm, uv_l, inner_pts, [0.056, 0.042, 0.028, 0.010], seg=8, ridge_amp=0.14)

        # Mid-outer sweeping antler branch
        mid_pts = [
            (side * 0.68,  0.03, 4.12),
            (side * 0.96, -0.08, 4.34),
            (side * 1.24, -0.14, 4.62),
            (side * 1.34, -0.12, 4.92),
        ]
        add_gnarled_tube(bm, uv_l, mid_pts, [0.064, 0.048, 0.032, 0.011], seg=8, ridge_amp=0.15)

        # Upper inward-curving cathedral tine
        up_in = [
            (side * 0.96,  0.05, 4.52),
            (side * 0.76,  0.02, 4.82),
            (side * 0.66, -0.02, 5.12),
        ]
        add_gnarled_tube(bm, uv_l, up_in, [0.048, 0.032, 0.010], seg=7, ridge_amp=0.14)

        # Upper rear-sweeping tine
        up_bk = [
            (side * 0.84,  0.05, 4.34),
            (side * 0.94,  0.24, 4.66),
            (side * 0.88,  0.34, 4.96),
        ]
        add_gnarled_tube(bm, uv_l, up_bk, [0.046, 0.030, 0.010], seg=7, ridge_amp=0.14)

        # Forward brow-tine
        brow_t = [
            (side * 0.56,  0.01, 4.02),
            (side * 0.64, -0.22, 4.24),
            (side * 0.58, -0.32, 4.48),
        ]
        add_gnarled_tube(bm, uv_l, brow_t, [0.044, 0.028, 0.009], seg=7, ridge_amp=0.14)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new('Guardian_Antlers_Mesh')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Guardian_Antlers', mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_bark)
    return obj


def create_woven_torso_and_crystals(mat_bark, mat_moss, mat_heart, mat_amber):
    """Tronco monumental de raizes entrelacadas + Coracao Esmeralda lapidado + Gema Ambar (Ref 02)."""
    parts = []
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()

    # Core organic trunk column (neck -> broad chest -> tapered woven waist -> sturdy pelvis)
    trunk_pts = [(0, 0.02, 1.12), (0, 0.01, 1.56), (0, 0.0, 2.02), (0, -0.02, 2.52), (0, -0.02, 2.98)]
    trunk_rads = [0.46, 0.40, 0.54, 0.62, 0.30]
    add_gnarled_tube(bm, uv_l, trunk_pts, trunk_rads, seg=18, ridge_amp=0.12, ridge_freq=7, twist=0.9)

    # Broad organic twisted-wood pectoral/shoulder mass
    for side in (-1, 1):
        add_gnarled_tube(
            bm, uv_l,
            [(side * 0.14, 0.02, 2.56), (side * 0.48, 0.02, 2.68), (side * 0.88, 0.04, 2.72), (side * 1.12, 0.02, 2.58)],
            [0.34, 0.38, 0.36, 0.28], seg=12, ridge_amp=0.14, twist=1.1,
        )

    # 18 Sculpted interwoven root-tendon ribbons sweeping around chest, cradling the Emerald Heart & Amber Gem!
    for i in range(10):
        side = -1 if i % 2 == 0 else 1
        k = i // 2
        # Left & right spiraling roots framing the chest diamond!
        pts = [
            (side * (0.20 + k * 0.11), -0.36 + k * 0.08, 1.24),
            (side * (0.14 + k * 0.09), -0.44 + k * 0.06, 1.66),
            (side * (0.28 + k * 0.08), -0.50 + k * 0.06, 2.26),  # bows gracefully AROUND heart crystal at (0, -0.52, 2.26)!
            (side * (0.18 + k * 0.12), -0.42 + k * 0.08, 2.74),
            (side * (0.10 + k * 0.06), -0.22 + k * 0.06, 3.04),
        ]
        add_gnarled_tube(bm, uv_l, pts, [0.072, 0.064, 0.058, 0.052, 0.036], seg=8, ridge_amp=0.16, twist=1.5)

    # Diagonal cross-woven neck & collarbone root tendrils (signature Ref 02 lattice!)
    for side in (-1, 1):
        pts_c = [
            (side * 0.78, -0.24, 2.62),
            (side * 0.38, -0.44, 2.54),
            (side * 0.16, -0.54, 2.38),
            (side * 0.14, -0.54, 2.08),
            (side * 0.24, -0.46, 1.72),
            (side * 0.08, -0.48, 1.54),
        ]
        add_gnarled_tube(bm, uv_l, pts_c, [0.058, 0.048, 0.042, 0.040, 0.034, 0.022], seg=8, ridge_amp=0.16)

        # Upward jagged shoulder root-spurs (dramatic ancient silhouette from Ref 02!)
        for sp_i in range(3):
            sx = side * (0.62 + sp_i * 0.20)
            sy = -0.10 + sp_i * 0.14
            add_gnarled_tube(
                bm, uv_l,
                [(sx, sy, 2.68), (sx + side * 0.18, sy - 0.06, 2.98 + sp_i * 0.06), (sx + side * 0.28, sy - 0.04, 3.24 + sp_i * 0.08)],
                [0.052, 0.030, 0.009], seg=7, ridge_amp=0.15,
            )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_t = bpy.data.meshes.new('Guardian_Torso_Mesh')
    bm.to_mesh(m_t)
    bm.free()
    torso_obj = bpy.data.objects.new('Guardian_Torso', m_t)
    bpy.context.collection.objects.link(torso_obj)
    torso_obj.data.materials.append(mat_bark)
    parts.append(('Chest', torso_obj))

    # Velvety Atlantic-forest moss shoulder mantle & collar pads!
    bm_m = bmesh.new()
    uv_m = bm_m.loops.layers.uv.verify()
    for sx, sy, sz, rx, ry, rz in [
        (-0.74, 0.04, 2.86, 0.42, 0.34, 0.16),
        ( 0.74, 0.04, 2.86, 0.42, 0.34, 0.16),
        ( 0.00, 0.32, 2.74, 0.56, 0.28, 0.22),
        (-0.42, 0.22, 2.92, 0.30, 0.24, 0.14),
        ( 0.42, 0.22, 2.92, 0.30, 0.24, 0.14),
    ]:
        res = bmesh.ops.create_uvsphere(bm_m, u_segments=14, v_segments=10, radius=1.0)
        for v in res['verts']:
            n_bump = 1.0 + 0.12 * math.sin(v.co.x * 8.0 + sx * 5.0) * math.cos(v.co.y * 8.0)
            v.co = Vector((v.co.x * rx * n_bump + sx, v.co.y * ry * n_bump + sy, v.co.z * rz * n_bump + sz))
    for f in bm_m.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uv_m].uv = (lp.vert.co.x * 1.4, lp.vert.co.y * 1.4)
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    m_m = bpy.data.meshes.new('Guardian_MossMantle_Mesh')
    bm_m.to_mesh(m_m)
    bm_m.free()
    moss_obj = bpy.data.objects.new('Guardian_MossMantle', m_m)
    bpy.context.collection.objects.link(moss_obj)
    moss_obj.data.materials.append(mat_moss)
    parts.append(('Chest', moss_obj))

    # LARGE Faceted Emerald Diamond Heart Crystal cradled in chest roots (Guardian_HeartCrystal — Ref 02!)
    def make_diamond(name, loc, sx, sy, sz, mat):
        bm_g = bmesh.new()
        top = bm_g.verts.new(Vector((0, 0, sz)))
        bot = bm_g.verts.new(Vector((0, 0, -sz)))
        ring_u = [bm_g.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.82, math.sin(TAU * i / 6) * sy * 0.82, sz * 0.35))) for i in range(6)]
        ring_m = [bm_g.verts.new(Vector((math.cos(TAU * (i + 0.5) / 6) * sx, math.sin(TAU * (i + 0.5) / 6) * sy, 0.0))) for i in range(6)]
        ring_d = [bm_g.verts.new(Vector((math.cos(TAU * i / 6) * sx * 0.78, math.sin(TAU * i / 6) * sy * 0.78, -sz * 0.38))) for i in range(6)]
        for i in range(6):
            ni = (i + 1) % 6
            bm_g.faces.new((ring_u[i], ring_u[ni], top))
            bm_g.faces.new((ring_m[i], ring_u[ni], ring_u[i]))
            bm_g.faces.new((ring_m[i], ring_m[ni], ring_u[ni]))
            bm_g.faces.new((ring_d[i], ring_m[i], ring_d[ni]))
            bm_g.faces.new((ring_m[i], ring_m[ni], ring_d[ni]))
            bm_g.faces.new((ring_d[ni], ring_d[i], bot))
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        mg = bpy.data.meshes.new(name + '_Mesh')
        bm_g.to_mesh(mg)
        bm_g.free()
        ob = bpy.data.objects.new(name, mg)
        ob.location = Vector(loc)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return ob

    heart_obj = make_diamond('Guardian_HeartCrystal', (0.0, -0.50, 2.24), 0.21, 0.14, 0.30, mat_heart)
    amber_obj = make_diamond('Guardian_AmberGem', (0.0, -0.45, 1.66), 0.11, 0.09, 0.15, mat_amber)
    parts.append(('Core', heart_obj))
    parts.append(('Spine', amber_obj))
    return parts


def create_gnarled_limbs(mat_bark):
    """Bracos musculosos de raizes torcidas com garras de 4 dedos + pernas enraizadas monumentais."""
    parts = []
    for side, sname in ((-1, 'L'), (1, 'R')):
        # Upper Arm + Forearm + 4-Fingered Gnarled Root Claws
        bm_ua = bmesh.new()
        uv_ua = bm_ua.loops.layers.uv.verify()
        add_gnarled_tube(bm_ua, uv_ua, [(side * 1.02, 0.04, 2.68), (side * 1.24, -0.02, 2.34), (side * 1.40, -0.10, 2.00)], [0.26, 0.23, 0.20], seg=12, ridge_amp=0.16, twist=1.8)
        # Wrapped outer root vine along bicep
        add_gnarled_tube(bm_ua, uv_ua, [(side * 0.96, -0.14, 2.74), (side * 1.38, -0.18, 2.36), (side * 1.44, -0.02, 2.02)], [0.068, 0.056, 0.046], seg=7, ridge_amp=0.15)
        bmesh.ops.recalc_face_normals(bm_ua, faces=bm_ua.faces)
        m_ua = bpy.data.meshes.new(f'Guardian_UpperArm{sname}_Mesh')
        bm_ua.to_mesh(m_ua)
        bm_ua.free()
        ua_obj = bpy.data.objects.new(f'Guardian_UpperArm{sname}', m_ua)
        bpy.context.collection.objects.link(ua_obj)
        ua_obj.data.materials.append(mat_bark)
        parts.append((f'UpperArm{sname}', ua_obj))

        bm_fa = bmesh.new()
        uv_fa = bm_fa.loops.layers.uv.verify()
        add_gnarled_tube(bm_fa, uv_fa, [(side * 1.40, -0.10, 2.02), (side * 1.48, -0.22, 1.62), (side * 1.50, -0.34, 1.24)], [0.21, 0.24, 0.17], seg=12, ridge_amp=0.18, twist=2.0)
        # Elbow bark spur
        add_gnarled_tube(bm_fa, uv_fa, [(side * 1.42, 0.02, 2.02), (side * 1.58, 0.18, 2.18), (side * 1.64, 0.24, 2.32)], [0.062, 0.036, 0.012], seg=7)
        bmesh.ops.recalc_face_normals(bm_fa, faces=bm_fa.faces)
        m_fa = bpy.data.meshes.new(f'Guardian_Forearm{sname}_Mesh')
        bm_fa.to_mesh(m_fa)
        bm_fa.free()
        fa_obj = bpy.data.objects.new(f'Guardian_Forearm{sname}', m_fa)
        bpy.context.collection.objects.link(fa_obj)
        fa_obj.data.materials.append(mat_bark)
        parts.append((f'Forearm{sname}', fa_obj))

        # Sculpted Hand + 4 gnarled claw fingers
        bm_h = bmesh.new()
        uv_h = bm_h.loops.layers.uv.verify()
        add_gnarled_tube(bm_h, uv_h, [(side * 1.50, -0.34, 1.26), (side * 1.52, -0.44, 1.06), (side * 1.50, -0.50, 0.94)], [0.16, 0.15, 0.12], seg=10, ridge_amp=0.14)
        for fi, (ox, oy) in enumerate([(-0.09, -0.04), (-0.03, -0.07), (0.04, -0.06), (0.10, -0.01)]):
            fx = side * 1.50 + ox * side
            fy = -0.46 + oy
            add_gnarled_tube(
                bm_h, uv_h,
                [(fx, fy, 0.98), (fx - side * 0.04, fy - 0.06, 0.80), (fx - side * 0.09, fy - 0.02, 0.66)],
                [0.046, 0.032, 0.011], seg=7, ridge_amp=0.14,
            )
        bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
        m_h = bpy.data.meshes.new(f'Guardian_Hand{sname}_Mesh')
        bm_h.to_mesh(m_h)
        bm_h.free()
        h_obj = bpy.data.objects.new(f'Guardian_Hand{sname}', m_h)
        bpy.context.collection.objects.link(h_obj)
        h_obj.data.materials.append(mat_bark)
        parts.append((f'Hand{sname}', h_obj))

        # Powerful Rooted Thigh, Shin, and Spreading Buttress Root Foot
        bm_th = bmesh.new()
        uv_th = bm_th.loops.layers.uv.verify()
        add_gnarled_tube(bm_th, uv_th, [(side * 0.42, 0.0, 1.20), (side * 0.48, -0.04, 0.90), (side * 0.52, -0.05, 0.62)], [0.27, 0.24, 0.21], seg=12, ridge_amp=0.16, twist=1.4)
        bmesh.ops.recalc_face_normals(bm_th, faces=bm_th.faces)
        m_th = bpy.data.meshes.new(f'Guardian_Thigh{sname}_Mesh')
        bm_th.to_mesh(m_th)
        bm_th.free()
        th_obj = bpy.data.objects.new(f'Guardian_Thigh{sname}', m_th)
        bpy.context.collection.objects.link(th_obj)
        th_obj.data.materials.append(mat_bark)
        parts.append((f'Thigh{sname}', th_obj))

        bm_sh = bmesh.new()
        uv_sh = bm_sh.loops.layers.uv.verify()
        add_gnarled_tube(bm_sh, uv_sh, [(side * 0.52, -0.05, 0.64), (side * 0.54, 0.02, 0.34), (side * 0.54, -0.02, 0.08)], [0.22, 0.20, 0.24], seg=12, ridge_amp=0.18, twist=1.6)
        # 4 spreading root toes anchoring firmly on ground z=0!
        for rx, ry in [(side * 0.22, -0.34), (side * 0.02, -0.38), (side * -0.14, -0.28), (side * 0.12, 0.26)]:
            add_gnarled_tube(
                bm_sh, uv_sh,
                [(side * 0.54, -0.02, 0.16), (side * 0.54 + rx * 0.55, -0.02 + ry * 0.55, 0.07), (side * 0.54 + rx, -0.02 + ry, 0.015)],
                [0.10, 0.068, 0.024], seg=8, ridge_amp=0.16,
            )
        bmesh.ops.recalc_face_normals(bm_sh, faces=bm_sh.faces)
        m_sh = bpy.data.meshes.new(f'Guardian_Shin{sname}_Mesh')
        bm_sh.to_mesh(m_sh)
        bm_sh.free()
        sh_obj = bpy.data.objects.new(f'Guardian_Shin{sname}', m_sh)
        bpy.context.collection.objects.link(sh_obj)
        sh_obj.data.materials.append(mat_bark)
        parts.append((f'Shin{sname}', sh_obj))
    return parts


def build_rig_and_14_anims(parts_by_bone):
    """Armadura oficial de 24 ossos + todos os 14 clipes obrigatorios do motor TerraVox."""
    bones = {
        'Root':        ((0, 0, 0),              (0, 0, 0.35),           None),
        'Pelvis':      ((0, 0, 1.15),           (0, 0, 1.45),           'Root'),
        'Spine':       ((0, 0, 1.45),           (0, 0, 2.05),           'Pelvis'),
        'Chest':       ((0, 0, 2.05),           (0, 0, 2.82),           'Spine'),
        'Core':        ((0, -0.35, 2.24),       (0, -0.62, 2.24),       'Chest'),
        'Neck':        ((0, 0, 2.82),           (0, 0, 3.12),           'Chest'),
        'Head':        ((0, 0, 3.12),           (0, -0.10, 3.74),       'Neck'),
        'Crown':       ((0, 0, 3.68),           (0, 0.05, 4.85),        'Head'),
        'ShoulderL':   ((-0.38, 0, 2.74),       (-1.02, 0.04, 2.74),    'Chest'),
        'UpperArmL':   ((-1.02, 0.04, 2.74),    (-1.40, -0.10, 2.02),   'ShoulderL'),
        'ForearmL':    ((-1.40, -0.10, 2.02),   (-1.50, -0.34, 1.24),   'UpperArmL'),
        'HandL':       ((-1.50, -0.34, 1.24),   (-1.52, -0.50, 0.90),   'ForearmL'),
        'ShoulderR':   ((0.38, 0, 2.74),        (1.02, 0.04, 2.74),     'Chest'),
        'UpperArmR':   ((1.02, 0.04, 2.74),     (1.40, -0.10, 2.02),    'ShoulderR'),
        'ForearmR':    ((1.40, -0.10, 2.02),    (1.50, -0.34, 1.24),    'UpperArmR'),
        'HandR':       ((1.50, -0.34, 1.24),    (1.52, -0.50, 0.90),    'ForearmR'),
        'ThighL':      ((-0.44, 0, 1.18),       (-0.52, -0.05, 0.62),   'Pelvis'),
        'ShinL':       ((-0.52, -0.05, 0.62),   (-0.54, 0.0, 0.12),     'ThighL'),
        'FootL':       ((-0.54, 0.0, 0.12),     (-0.54, -0.32, 0.02),   'ShinL'),
        'ThighR':      ((0.44, 0, 1.18),        (0.52, -0.05, 0.62),    'Pelvis'),
        'ShinR':       ((0.52, -0.05, 0.62),    (0.54, 0.0, 0.12),      'ThighR'),
        'FootR':       ((0.54, 0.0, 0.12),      (0.54, -0.32, 0.02),    'ShinR'),
        'CloakBack':   ((0, 0.34, 2.60),        (0, 0.44, 1.60),        'Chest'),
        'CloakLow':    ((0, 0.44, 1.60),        (0, 0.48, 0.75),        'CloakBack'),
    }

    arm_data = bpy.data.armatures.new('Guardian_Rig')
    arm = bpy.data.objects.new('Guardian_Armature', arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, (h, t, p) in bones.items():
        b = arm_data.edit_bones.new(bn)
        b.head = Vector(h)
        b.tail = Vector(t)
        eb[bn] = b
    for bn, (_, _, p) in bones.items():
        if p:
            eb[bn].parent = eb[p]
    bpy.ops.object.mode_set(mode='OBJECT')

    # Assign clean weights (smoothly blending torso across Pelvis/Spine/Chest)
    for bname, obj in parts_by_bone:
        obj.parent = arm
        mod = obj.modifiers.new('Armature', 'ARMATURE')
        mod.object = arm
        if obj.name == 'Guardian_Torso':
            vg_p = obj.vertex_groups.new(name='Pelvis')
            vg_s = obj.vertex_groups.new(name='Spine')
            vg_c = obj.vertex_groups.new(name='Chest')
            vg_n = obj.vertex_groups.new(name='Neck')
            for v in obj.data.vertices:
                z = v.co.z
                if z < 1.50:
                    t = max(0.0, min(1.0, (z - 1.25) / 0.25))
                    vg_p.add([v.index], 1.0 - t, 'REPLACE')
                    vg_s.add([v.index], t, 'REPLACE')
                elif z < 2.15:
                    t = max(0.0, min(1.0, (z - 1.50) / 0.65))
                    vg_s.add([v.index], 1.0 - t, 'REPLACE')
                    vg_c.add([v.index], t, 'REPLACE')
                elif z < 2.86:
                    vg_c.add([v.index], 1.0, 'REPLACE')
                else:
                    t = max(0.0, min(1.0, (z - 2.86) / 0.22))
                    vg_c.add([v.index], 1.0 - t, 'REPLACE')
                    vg_n.add([v.index], t, 'REPLACE')
        else:
            vg = obj.vertex_groups.new(name=bname)
            vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')

    # Bake all 14 expressive boss animations
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'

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
            fn(arm.pose.bones, t)
            for pb in arm.pose.bones:
                pb.keyframe_insert(data_path='location', frame=f + 1)
                pb.keyframe_insert(data_path='rotation_euler', frame=f + 1)
        tr = arm.animation_data.nla_tracks.new()
        tr.name = name
        tr.strips.new(name, 1, act)

    bake('Rest', 24, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (0.04 * math.sin(t * TAU), 0, 0)),
        setattr(p['Head'], 'rotation_euler', (0.14 + 0.04 * math.sin(t * TAU), 0, 0.05 * math.cos(t * TAU))),
        setattr(p['UpperArmL'], 'rotation_euler', (0.10, 0, 0.08 * math.sin(t * TAU))),
        setattr(p['UpperArmR'], 'rotation_euler', (0.10, 0, -0.08 * math.sin(t * TAU))),
    ))
    bake('Awaken', 28, lambda p, t: (
        setattr(p['Spine'], 'rotation_euler', (0.32 * (1 - t) - 0.12 * math.sin(t * math.pi), 0, 0)),
        setattr(p['Head'], 'rotation_euler', (0.35 * (1 - t) - 0.18 * math.sin(t * math.pi), 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.65 * math.sin(t * math.pi), 0, -0.55 * math.sin(t * math.pi))),
        setattr(p['UpperArmR'], 'rotation_euler', (-0.65 * math.sin(t * math.pi), 0, 0.55 * math.sin(t * math.pi))),
    ))
    bake('Alert', 24, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (0.08 + 0.05 * math.sin(t * TAU), 0, 0.06 * math.sin(t * TAU))),
        setattr(p['Head'], 'rotation_euler', (-0.04, 0, 0.10 * math.sin(t * TAU))),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.28, 0, -0.18)),
        setattr(p['UpperArmR'], 'rotation_euler', (-0.28, 0, 0.18)),
        setattr(p['ForearmL'], 'rotation_euler', (-0.36, 0, 0)),
        setattr(p['ForearmR'], 'rotation_euler', (-0.36, 0, 0)),
    ))
    bake('Move', 28, lambda p, t: (
        setattr(p['Pelvis'], 'location', (0, 0, 0.08 * abs(math.sin(t * TAU)))),
        setattr(p['Pelvis'], 'rotation_euler', (0.08, 0.07 * math.sin(t * TAU), 0.08 * math.sin(t * TAU))),
        setattr(p['ThighL'], 'rotation_euler', (0.42 * math.sin(t * TAU), 0, 0)),
        setattr(p['ThighR'], 'rotation_euler', (-0.42 * math.sin(t * TAU), 0, 0)),
        setattr(p['ShinL'], 'rotation_euler', (-0.32 * max(0.0, math.sin(t * TAU)), 0, 0)),
        setattr(p['ShinR'], 'rotation_euler', (-0.32 * max(0.0, -math.sin(t * TAU)), 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.38 * math.sin(t * TAU), 0, -0.12)),
        setattr(p['UpperArmR'], 'rotation_euler', (0.38 * math.sin(t * TAU), 0, 0.12)),
        setattr(p['Chest'], 'rotation_euler', (0.10, 0, -0.10 * math.sin(t * TAU))),
    ))
    bake('Windup', 20, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (-0.24 * t, 0, -0.28 * t)),
        setattr(p['Head'], 'rotation_euler', (-0.18 * t, 0, 0)),
        setattr(p['UpperArmR'], 'rotation_euler', (-1.55 * t, 0, 0.45 * t)),
        setattr(p['ForearmR'], 'rotation_euler', (-0.65 * t, 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.45 * t, 0, -0.35 * t)),
    ))
    bake('AttackMelee', 22, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (-0.22 + 0.55 * math.sin(t * math.pi), 0, -0.25 + 0.65 * math.sin(t * math.pi))),
        setattr(p['UpperArmR'], 'rotation_euler', (-1.45 + 2.15 * math.sin(t * math.pi * 0.85), 0, 0.35 - 0.55 * math.sin(t * math.pi))),
        setattr(p['ForearmR'], 'rotation_euler', (-0.45 + 0.35 * math.sin(t * math.pi), 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.35, 0, -0.25)),
    ))
    bake('AttackMagic', 24, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (-0.24 * math.sin(t * math.pi), 0, 0)),
        setattr(p['Core'], 'location', (0, -0.12 * math.sin(t * math.pi), 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.95 * math.sin(t * math.pi), 0, -0.78 * math.sin(t * math.pi))),
        setattr(p['UpperArmR'], 'rotation_euler', (-0.95 * math.sin(t * math.pi), 0, 0.78 * math.sin(t * math.pi))),
        setattr(p['Head'], 'rotation_euler', (-0.25 * math.sin(t * math.pi), 0, 0)),
    ))
    bake('AttackAoE', 26, lambda p, t: (
        setattr(p['Pelvis'], 'location', (0, 0, -0.32 * max(0.0, math.sin((t - 0.35) * math.pi * 1.4)))),
        setattr(p['Chest'], 'rotation_euler', (-0.30 * (1 - t) + 0.58 * max(0.0, t - 0.35), 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-1.75 + 2.35 * max(0.0, (t - 0.35) / 0.65), 0, -0.22)),
        setattr(p['UpperArmR'], 'rotation_euler', (-1.75 + 2.35 * max(0.0, (t - 0.35) / 0.65), 0, 0.22)),
    ))
    bake('Defend', 20, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (0.14, 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.92, 0, 0.58)),
        setattr(p['UpperArmR'], 'rotation_euler', (-0.92, 0, -0.58)),
        setattr(p['ForearmL'], 'rotation_euler', (-0.85, 0, 0.32)),
        setattr(p['ForearmR'], 'rotation_euler', (-0.85, 0, -0.32)),
    ))
    bake('Hit', 16, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (-0.34 * math.sin(t * math.pi), 0, 0.24 * math.sin(t * math.pi))),
        setattr(p['Head'], 'rotation_euler', (-0.28 * math.sin(t * math.pi), 0, -0.22 * math.sin(t * math.pi))),
        setattr(p['UpperArmL'], 'rotation_euler', (-0.42 * math.sin(t * math.pi), 0, -0.35 * math.sin(t * math.pi))),
        setattr(p['UpperArmR'], 'rotation_euler', (-0.42 * math.sin(t * math.pi), 0, 0.35 * math.sin(t * math.pi))),
    ))
    bake('Recover', 24, lambda p, t: (
        setattr(p['Pelvis'], 'location', (0, 0, -0.26 * (1 - 0.3 * math.sin(t * TAU)))),
        setattr(p['Chest'], 'rotation_euler', (0.34 + 0.08 * math.sin(t * TAU), 0, 0)),
        setattr(p['Head'], 'rotation_euler', (0.32, 0, 0.14 * math.sin(t * TAU))),
        setattr(p['UpperArmL'], 'rotation_euler', (0.24, 0, -0.18)),
        setattr(p['UpperArmR'], 'rotation_euler', (0.24, 0, 0.18)),
    ))
    bake('PhaseChange', 28, lambda p, t: (
        setattr(p['Chest'], 'rotation_euler', (-0.32 * math.sin(t * math.pi), 0, 0)),
        setattr(p['Head'], 'rotation_euler', (-0.38 * math.sin(t * math.pi), 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (-1.45 * math.sin(t * math.pi), 0, -0.82 * math.sin(t * math.pi))),
        setattr(p['UpperArmR'], 'rotation_euler', (-1.45 * math.sin(t * math.pi), 0, 0.82 * math.sin(t * math.pi))),
    ))
    bake('Purify', 28, lambda p, t: (
        setattr(p['Pelvis'], 'location', (0, 0, -0.45 * t)),
        setattr(p['Chest'], 'rotation_euler', (0.22 * t, 0, 0)),
        setattr(p['Head'], 'rotation_euler', (0.26 * t, 0, 0)),
        setattr(p['UpperArmL'], 'rotation_euler', (0.18 * t, 0, -0.35 * t)),
        setattr(p['UpperArmR'], 'rotation_euler', (0.18 * t, 0, 0.35 * t)),
    ))
    bake('Defeat', 24, lambda p, t: (
        setattr(p['Pelvis'], 'location', (0, 0, -0.85 * t)),
        setattr(p['Pelvis'], 'rotation_euler', (0.55 * t, 0, 0)),
        setattr(p['Chest'], 'rotation_euler', (0.45 * t, 0, 0)),
        setattr(p['Head'], 'rotation_euler', (0.42 * t, 0, 0)),
    ))

    arm.animation_data.action = bpy.data.actions['Alert']
    bpy.context.scene.frame_set(1)
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def render_studio_views(arm):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 40
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.35

    world = bpy.data.worlds.new('GuardianStudioWorld')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.04, 0.11, 0.10, 1.0)
    bg.inputs['Strength'].default_value = 0.85

    def add_light(name, loc, rot_deg, energy, size, color):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.collection.objects.link(lo)
        return lo

    lights = [
        add_light('Key',  (-3.8, -5.2, 5.5), (52, 0, -34), 480, 3.0, (1.0, 0.94, 0.84)),
        add_light('Fill', (4.5, -3.0, 3.0),  (68, 0, 56),  190, 4.0, (0.52, 0.92, 0.86)),
        add_light('Rim',  (0.0, 5.5, 5.2),   (115, 0, 180), 360, 3.5, (0.35, 0.96, 0.82)),
    ]

    cam_d = bpy.data.cameras.new('StudioCam')
    cam = bpy.data.objects.new('StudioCam', cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def look_at(obj, target):
        direction = Vector(target) - obj.location
        obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

    bpy.context.view_layer.objects.active = arm
    arm.animation_data.action = bpy.data.actions['Rest']
    scene.frame_set(1)

    views = [
        ('01-guardian-front.jpg',    (0.0,  -4.6, 3.45), (0.0, 0.0, 3.25), 54),
        ('02-guardian-3q.jpg',       (-3.8, -4.4, 3.55), (0.0, 0.0, 3.05), 48),
        ('03-guardian-profile.jpg',  (5.2,   0.0, 3.35), (0.0, 0.0, 3.20), 50),
        ('04-guardian-fullbody.jpg', (-2.4, -7.8, 3.00), (0.0, 0.0, 2.60), 42),
    ]
    for fname, loc, tgt, lens in views:
        cam.location = Vector(loc)
        cam_d.lens = lens
        look_at(cam, tgt)
        scene.render.filepath = str(OUT_RENDERS / fname)
        bpy.ops.render.render(write_still=True)

    for o in lights + [cam]:
        bpy.data.objects.remove(o, do_unlink=True)


def main():
    clear_scene()
    img_bark_al = load_image('guardian_bark_albedo.png', 'sRGB')
    img_bark_no = load_image('guardian_bark_normal.png', 'Non-Color')
    img_bark_ro = load_image('guardian_bark_rough.png', 'Non-Color')
    img_moss_al = load_image('guardian_moss_albedo.png', 'sRGB')
    img_moss_no = load_image('guardian_moss_normal.png', 'Non-Color')
    img_moss_ro = load_image('guardian_moss_rough.png', 'Non-Color')

    mat_bark = make_mat('Guardian_AncientBark', albedo_img=img_bark_al, normal_img=img_bark_no, rough_img=img_bark_ro, metallic=0.04, roughness=0.84, normal_strength=1.25)
    mat_moss = make_mat('Guardian_ForestMoss', albedo_img=img_moss_al, normal_img=img_moss_no, rough_img=img_moss_ro, metallic=0.02, roughness=0.88, normal_strength=0.95)
    # Name includes 'Mask' & 'Heart' so ForestCinematicAssets.tsx dynamically drives combat glow!
    mat_eyes = make_mat('Guardian_EyesMask', base_color=(1.0, 0.56, 0.04, 1.0), metallic=0.05, roughness=0.14, emissive_color=(1.0, 0.48, 0.02, 1.0), emissive_strength=1.85)
    mat_heart = make_mat('Guardian_HeartCrystal', base_color=(0.04, 0.72, 0.44, 1.0), metallic=0.14, roughness=0.10, emissive_color=(0.04, 0.85, 0.48, 1.0), emissive_strength=1.45, coat=0.80)
    mat_amber = make_mat('Guardian_AmberGem', base_color=(0.92, 0.32, 0.03, 1.0), metallic=0.16, roughness=0.12, emissive_color=(0.98, 0.34, 0.02, 1.0), emissive_strength=1.35, coat=0.75)

    parts = []
    parts.extend(create_sculpted_guardian_head(mat_bark, mat_moss, mat_eyes, mat_heart))
    antlers_obj = create_monumental_antlers(mat_bark)
    parts.append(('Crown', antlers_obj))
    parts.extend(create_woven_torso_and_crystals(mat_bark, mat_moss, mat_heart, mat_amber))
    parts.extend(create_gnarled_limbs(mat_bark))

    # Smooth Subdivision level 1 on sculpted organic bark meshes for fluid, non-faceted silhouette!
    for _, ob in parts:
        if any(k in ob.name for k in ('Head', 'Torso', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Shin')):
            mod_s = ob.modifiers.new('Subsurf', 'SUBSURF')
            mod_s.levels = 1
            mod_s.render_levels = 1
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier='Subsurf')

    arm = build_rig_and_14_anims(parts)

    bpy.ops.wm.save_as_mainfile(filepath=str(SRC_DIR / 'guardian_roots_v4.blend'))

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        export_apply=False,
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_yup=True,
    )
    OUT_GLB_V3.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_GLB, OUT_GLB_V3)
    print(f'[PHASE1] Exported Guardiao das Raizes GLB: {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')

    render_studio_views(arm)
    print('[PHASE1] Guardiao das Raizes 4 studio renders saved in', OUT_RENDERS)


if __name__ == '__main__':
    main()
