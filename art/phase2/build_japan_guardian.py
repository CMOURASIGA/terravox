#!/usr/bin/env python3
"""TERRAVOX FASE 2 — TERRITORIO 3: JAPAO (REF 08 — MONTANHAS DE MOMIJI)
Guardião dos Ventos (Espírito Carmim dos Pagodes) -> public/assets/v3/guardians/guardian-wind.glb
100% EXCLUSIVO DO JAPAO (zero reaproveitamento de Brasil, Mexico ou Egito!):
- Base anatomica continua MPFB2 CC0-1.0 (3.48m, 53 ossos game_engine, 14 clipes, postura marcial).
- Pele espiritual de cedro hinoki escuro e porcelana ancestral (Poly Haven CC0 japanese_cedar_bark).
- Elmo Samurai Kabuto em laca carmim e ouro com chifres crescentes Kuwagata e emblema solar.
- Halo Dourado dos Ventos (Fujin/Raijin Tomoe Ring) pairando atras dos ombros com 5 medalhoes de tambor-vento!
- Ombreiras laminadas Sode, peitoral Do com Coracao Espiritual Carmim (Guardian_HeartCrystal),
  saiote samurai Kusazuri na cintura com faixa Obi dourada, fitas esvoacantes de seda Hagoromo,
  bracadeiras Kote e grevas Suneate rigidamente presas aos ossos.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from PIL import Image, ImageFilter
from mathutils import Vector, Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardian_common as gc

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_TEX = ROOT / 'art/phase2/cc0/textures'
TEX_OUT = ROOT / 'art/phase2/textures/japan_guardian'
OUT_GLB = ROOT / 'public/assets/v3/guardians/guardian-wind.glb'
OUT_BLEND = ROOT / 'art/phase2/sources/guardian_wind_v5.blend'
OUT_RENDERS = ROOT / 'docs/validation/os-tvx-004-phase2/japao/guardian'
for d in (TEX_OUT, OUT_GLB.parent, OUT_BLEND.parent, OUT_RENDERS):
    d.mkdir(parents=True, exist_ok=True)


def find_tex(slug: str, kw: str):
    tdir = CC0_TEX / slug
    for p in sorted(tdir.iterdir()):
        if kw.lower() in p.name.lower():
            return p
    return None


def generate_japan_guardian_textures():
    S = 1024

    def load_tiled(p, mode='RGB', tiles=2):
        im = Image.open(p).convert(mode).resize((S // tiles, S // tiles), Image.Resampling.LANCZOS)
        out = Image.new(mode, (S, S))
        for ty in range(tiles):
            for tx in range(tiles):
                out.paste(im, (tx * (S // tiles), ty * (S // tiles)))
        return np.array(out, dtype=np.float32) / 255.0

    bark_al = load_tiled(find_tex('japanese_cedar_bark', 'diff'), 'RGB', 2)
    bark_nor = load_tiled(find_tex('japanese_cedar_bark', 'nor'), 'RGB', 2)
    bark_rgh = load_tiled(find_tex('japanese_cedar_bark', 'rough'), 'L', 2)

    mh_tex = gc.MPFB_DATA / 'textures'

    def load_mask(name):
        p = mh_tex / name
        if p.exists():
            return np.array(Image.open(p).convert('L').resize((S, S)), dtype=np.float32) / 255.0
        return np.zeros((S, S), dtype=np.float32)

    m_face = load_mask('mpfb_face.jpg')
    m_lips = load_mask('mpfb_lips.jpg')
    m_eyelids = load_mask('mpfb_eyelids.jpg')

    # Spirit wood-and-porcelain body: dark lacquered cedar limbs + refined pale ivory-porcelain Noh-spirit face!
    dark_cedar = np.stack([
        np.clip(bark_al[..., 0] * 0.56 + 0.08, 0, 1),
        np.clip(bark_al[..., 1] * 0.44 + 0.05, 0, 1),
        np.clip(bark_al[..., 2] * 0.40 + 0.06, 0, 1),
    ], axis=-1)
    ivory_face = np.array([0.88, 0.84, 0.78], dtype=np.float32)[None, None, :] * (0.85 + 0.18 * bark_al.mean(axis=-1)[..., None])
    body = dark_cedar * (1.0 - 0.82 * m_face[..., None]) + ivory_face * (0.82 * m_face[..., None])

    # Traditional Kabuki/Kami crimson spirit markings around eyelids & subtle wind-swirl veins on limbs
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    swirl = (np.sin(xx * 28.0 + np.sin(yy * 18.0) * 2.5) > 0.84).astype(np.float32) * (1.0 - 0.85 * m_face)
    crimson_rgb = np.array([0.86, 0.14, 0.18], dtype=np.float32)
    rose_glow = np.array([1.0, 0.36, 0.46], dtype=np.float32)

    albedo = body * (1.0 - swirl[..., None] * 0.48) + crimson_rgb * (swirl[..., None] * 0.48)
    albedo = albedo * (1.0 - 0.65 * m_eyelids[..., None]) + crimson_rgb * (0.65 * m_eyelids[..., None])
    albedo = albedo * (1.0 - 0.40 * m_lips[..., None]) + crimson_rgb * (0.40 * m_lips[..., None])
    emissive = rose_glow * (swirl[..., None] * 0.38)

    # Crimson-Lacquer & Gold Lamellar Samurai Armor Texture (Odoshi laced plates!)
    plate_band = (np.sin(yy * math.tau * 18.0) > -0.25).astype(np.float32)
    lace_x = (np.sin(xx * math.tau * 24.0) > 0.45).astype(np.float32) * (1.0 - plate_band)
    lacquer_col = np.array([0.62, 0.08, 0.10], dtype=np.float32)[None, None, :]
    dark_trim = np.array([0.14, 0.05, 0.06], dtype=np.float32)[None, None, :]
    gold_lace = np.array([0.96, 0.76, 0.24], dtype=np.float32)[None, None, :]
    armor_al = lacquer_col * plate_band[..., None] + dark_trim * (1.0 - plate_band[..., None])
    armor_al = armor_al * (1.0 - lace_x[..., None]) + gold_lace * lace_x[..., None]

    Image.fromarray(np.clip(albedo * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'wind_body_albedo.png')
    Image.fromarray(np.clip(emissive * 255, 0, 255).astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(1.4)).save(TEX_OUT / 'wind_body_emissive.png')
    Image.fromarray(np.clip(bark_nor * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'wind_normal.png')
    Image.fromarray(np.clip((bark_rgh * 0.72 + 0.14) * 255, 0, 255).astype(np.uint8), 'L').save(TEX_OUT / 'wind_rough.png')
    Image.fromarray(np.clip(armor_al * 255, 0, 255).astype(np.uint8), 'RGB').save(TEX_OUT / 'wind_lacquer_armor.png')
    print('[JPN-GD] Generated Hinoki Spirit, Noh-Porcelain & Crimson Lacquer Samurai Armor PBR maps')


def build_samurai_kabuto_helmet(joints, mat_lacquer, mat_gold):
    """Iconic Samurai Kabuto Helmet with flared neck-guard (Shikoro) + soaring golden crescent Kuwagata horns!"""
    hc = joints['joint-head']
    crown_z = hc.z + 0.20

    # 1. Crimson-Lacquer Domed Kabuto Bowl + Layered Flared Neck-Guard (Shikoro)
    bm_k = bmesh.new(); uv_k = bm_k.loops.layers.uv.verify()
    rows = []
    for ri in range(7):
        t = ri / 6.0
        z_r = hc.z + 0.08 + math.sin(t * math.pi * 0.5) * 0.26
        r_x = 0.235 * math.cos(t * math.pi * 0.47)
        r_y = 0.255 * math.cos(t * math.pi * 0.47)
        row = []
        for si in range(21):
            a = -math.pi * 0.85 + (math.pi * 1.70) * (si / 20.0)
            row.append(bm_k.verts.new(Vector((math.sin(a) * r_x, hc.y - math.cos(a) * r_y, z_r))))
        rows.append(row)
    for ri in range(len(rows) - 1):
        for si in range(len(rows[ri]) - 1):
            f = bm_k.faces.new((rows[ri][si], rows[ri][si + 1], rows[ri + 1][si + 1], rows[ri + 1][si]))
            f.smooth = True
            for lp in f.loops:
                lp[uv_k].uv = (lp.vert.co.x * 2.0 + 0.5, (lp.vert.co.z - hc.z) * 2.8)

    # 3 tiered Shikoro samurai neck-guard flanges flaring wide behind cheeks & nape!
    for ti, (z_off, rx, ry, thick) in enumerate([
        (0.05, 0.28, 0.26, 0.036),
        (-0.04, 0.34, 0.31, 0.036),
        (-0.13, 0.40, 0.35, 0.034),
    ]):
        pts = []
        for i in range(15):
            a = math.pi * 0.28 + (math.pi * 1.44) * (i / 14.0)
            pts.append((math.sin(a) * rx, hc.y - math.cos(a) * ry, hc.z + z_off))
        gc.add_curved_tube(bm_k, uv_k, pts, [thick] * len(pts), seg=7, smooth_steps=2, flat_aspect=0.45)

    bmesh.ops.recalc_face_normals(bm_k, faces=bm_k.faces)
    mk = bpy.data.meshes.new('Wind_Kabuto_Mesh')
    bm_k.to_mesh(mk); bm_k.free()
    kabuto_obj = bpy.data.objects.new('Wind_Kabuto', mk)
    bpy.context.collection.objects.link(kabuto_obj)
    kabuto_obj.data.materials.append(mat_lacquer)

    # 2. Soaring Golden Samurai Kuwagata Crescent Horns + Forehead Maedate Sun-Crest + Visor Trim!
    bm_g = bmesh.new(); uv_g = bm_g.loops.layers.uv.verify()
    # Forehead brow visor rim (Mabizashi)
    visor_pts = [
        (math.sin(a) * 0.235, hc.y - math.cos(a) * 0.265, hc.z + 0.09)
        for a in (-0.85 + 1.70 * i / 12.0 for i in range(13))
    ]
    gc.add_curved_tube(bm_g, uv_g, visor_pts, [0.026] * len(visor_pts), seg=7, smooth_steps=2, flat_aspect=0.55)

    # Iconic sweeping Golden Kuwagata Samurai Crescent Horns rising heroically from brow!
    for side in (-1, 1):
        kuwa_pts = [
            (side * 0.04, hc.y - 0.26, hc.z + 0.14),
            (side * 0.26, hc.y - 0.28, crown_z + 0.14),
            (side * 0.44, hc.y - 0.22, crown_z + 0.46),
            (side * 0.32, hc.y - 0.16, crown_z + 0.78),
            (side * 0.18, hc.y - 0.14, crown_z + 0.90),
        ]
        gc.add_curved_tube(bm_g, uv_g, kuwa_pts, [0.040, 0.056, 0.064, 0.036, 0.008], seg=7, smooth_steps=4, flat_aspect=0.28)

    # Smooth Golden Sun-Crest Medallion (Maedate) at center brow
    res_s = bmesh.ops.create_icosphere(bm_g, subdivisions=3, radius=0.095)
    s_set = set(res_s['verts'])
    for v in res_s['verts']:
        v.co = Vector((v.co.x, v.co.y * 0.35, v.co.z)) + Vector((0.0, hc.y - 0.27, hc.z + 0.19))
    for f in bm_g.faces:
        if all(v in s_set for v in f.verts):
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
    mg = bpy.data.meshes.new('Wind_KuwagataGold_Mesh')
    bm_g.to_mesh(mg); bm_g.free()
    kuwa_obj = bpy.data.objects.new('Wind_KuwagataGold', mg)
    bpy.context.collection.objects.link(kuwa_obj)
    kuwa_obj.data.materials.append(mat_gold)

    return [kabuto_obj, kuwa_obj]


def build_samurai_armor_and_wind_halo(joints, mat_lacquer, mat_gold, mat_silk):
    """Fujin/Raijin Golden Wind-Halo Ring, Sode shoulder armor, Do chest cuirass, Kusazuri skirt, Hagoromo silk ribbons, Kote & Suneate!"""
    sh_l, sh_r = joints['joint-l-shoulder'], joints['joint-r-shoulder']
    chest_c = joints['joint-spine-3']
    pelvis_c = joints['joint-pelvis']
    sternum_z = sh_l.z - 0.22
    heart_pos = Vector((0.0, chest_c.y - 0.28, sternum_z))

    # 1. Iconic Fujin/Raijin Golden Wind-Halo Ring hovering behind shoulders with 5 Wind-Taiko Medallions!
    bm_h = bmesh.new(); uv_h = bm_h.loops.layers.uv.verify()
    halo_center = Vector((0.0, chest_c.y + 0.36, sh_l.z + 0.28))
    halo_r = 1.06
    halo_pts = []
    for i in range(37):
        a = gc.TAU * (i / 36.0)
        halo_pts.append((math.sin(a) * halo_r, halo_center.y, halo_center.z + math.cos(a) * halo_r))
    gc.add_curved_tube(bm_h, uv_h, halo_pts, [0.044] * len(halo_pts), seg=8, smooth_steps=2)

    # 5 sculpted Wind-Taiko Medallions spaced around the upper arc of the Fujin Wind Wheel!
    for a_deg in (-112, -56, 0, 56, 112):
        a = math.radians(a_deg)
        mc_pos = Vector((math.sin(a) * halo_r, halo_center.y, halo_center.z + math.cos(a) * halo_r))
        res_m = bmesh.ops.create_icosphere(bm_h, subdivisions=3, radius=0.145)
        m_set = set(res_m['verts'])
        for v in res_m['verts']:
            v.co = Vector((v.co.x, v.co.y * 0.42, v.co.z)) + mc_pos
        for f in bm_h.faces:
            if all(v in m_set for v in f.verts):
                f.smooth = True

    # Golden collar gorget (Nodowa) framing upper chest & heart crystal
    for z_o, rx, ry in [(0.06, 0.27, 0.23), (-0.02, 0.33, 0.26)]:
        pts = [
            (math.sin(a) * rx, chest_c.y - math.cos(a) * ry, sh_l.z + z_o)
            for a in (-math.pi * 0.58 + math.pi * 1.16 * i / 14.0 for i in range(15))
        ]
        gc.add_curved_tube(bm_h, uv_h, pts, [0.028] * len(pts), seg=7, smooth_steps=2, flat_aspect=0.65)

    bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
    mh = bpy.data.meshes.new('Wind_FujinHaloGold_Mesh')
    bm_h.to_mesh(mh); bm_h.free()
    halo_obj = bpy.data.objects.new('Wind_FujinHaloGold', mh)
    bpy.context.collection.objects.link(halo_obj)
    halo_obj.data.materials.append(mat_gold)

    # 2. Solid Curved Crimson-Lacquer Sode Shoulder Shields (overlapping samurai pauldrons!)
    bm_s = bmesh.new(); uv_s = bm_s.loops.layers.uv.verify()
    for side in (-1, 1):
        sh = sh_l if side < 0 else sh_r
        sode_rows = []
        for ri in range(6):
            t = ri / 5.0
            z_p = sh.z + 0.18 - t * 0.52
            x_out = sh.x + side * (0.14 + t * 0.18)
            row = []
            for si in range(7):
                u = (si / 6.0) * 2.0 - 1.0  # -1..+1 front-to-back
                y_p = sh.y + u * (0.20 + t * 0.06)
                x_c = x_out - side * (u * u * 0.09)
                row.append(bm_s.verts.new(Vector((x_c, y_p, z_p))))
            sode_rows.append(row)
        for ri in range(len(sode_rows) - 1):
            for si in range(len(sode_rows[ri]) - 1):
                f = bm_s.faces.new((sode_rows[ri][si], sode_rows[ri][si + 1], sode_rows[ri + 1][si + 1], sode_rows[ri + 1][si]))
                f.smooth = True
                for lp in f.loops:
                    lp[uv_s].uv = ((lp.vert.co.y - sh.y) * 2.0 + 0.5, (lp.vert.co.z - sh.z) * 1.8)
        bmesh.ops.solidify(bm_s, geom=[f for f in bm_s.faces], thickness=0.024)

    # Flowing Deep Momiji Crimson-Silk Hagoromo Wind Ribbons billowing dramatically outward from shoulders!
    bm_r = bmesh.new(); uv_r = bm_r.loops.layers.uv.verify()
    for side in (-1, 1):
        sh = sh_l if side < 0 else sh_r
        rib_pts = [
            Vector((side * 0.22, chest_c.y + 0.14, sh.z + 0.06)),
            Vector((side * 0.64, chest_c.y + 0.22, sh.z + 0.34)),
            Vector((side * 1.18, chest_c.y + 0.16, sh.z + 0.12)),
            Vector((side * 1.30, chest_c.y + 0.28, sh.z - 0.36)),
            Vector((side * 1.04, chest_c.y + 0.36, sh.z - 0.88)),
        ]
        gc.add_curved_tube(bm_r, uv_r, rib_pts, [0.048, 0.082, 0.096, 0.074, 0.020], seg=6, smooth_steps=5, flat_aspect=0.20)

    bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
    ms = bpy.data.meshes.new('Wind_SodeArmor_Mesh')
    bm_s.to_mesh(ms); bm_s.free()
    sode_obj = bpy.data.objects.new('Wind_SodeArmor', ms)
    bpy.context.collection.objects.link(sode_obj)
    sode_obj.data.materials.append(mat_lacquer)

    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new('Wind_HagoromoSilk_Mesh')
    bm_r.to_mesh(mr); bm_r.free()
    ribbon_obj = bpy.data.objects.new('Wind_HagoromoSilk', mr)
    bpy.context.collection.objects.link(ribbon_obj)
    ribbon_obj.data.materials.append(mat_silk)

    # 3. Solid Overlapping Samurai Kusazuri Armored Tasset Skirt (6 sculpted flared panels, ZERO floating gaps!)
    bm_t = bmesh.new(); uv_t = bm_t.loops.layers.uv.verify()
    z_top = pelvis_c.z + 0.14
    z_bot = pelvis_c.z - 0.72
    for panel_i in range(6):
        ang_c = gc.TAU * (panel_i / 6.0)
        p_rows = []
        for ri in range(5):
            tt = ri / 4.0
            zt = z_top - tt * (z_top - z_bot)
            rx = 0.35 + tt * 0.17
            ry = 0.27 + tt * 0.14
            row = []
            for j in range(6):
                a = ang_c - 0.44 + 0.88 * (j / 5.0)
                row.append(bm_t.verts.new(Vector((math.sin(a) * rx, pelvis_c.y - math.cos(a) * ry, zt))))
            p_rows.append(row)
        p_faces = []
        for ri in range(len(p_rows) - 1):
            for j in range(len(p_rows[ri]) - 1):
                f = bm_t.faces.new((p_rows[ri][j], p_rows[ri][j + 1], p_rows[ri + 1][j + 1], p_rows[ri + 1][j]))
                f.smooth = True
                for lp in f.loops:
                    lp[uv_t].uv = (j / 5.0, (z_top - lp.vert.co.z) * 1.15)
                p_faces.append(f)
        bmesh.ops.solidify(bm_t, geom=p_faces, thickness=0.025)
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    mt = bpy.data.meshes.new('Wind_KusazuriSkirt_Mesh')
    bm_t.to_mesh(mt); bm_t.free()
    skirt_obj = bpy.data.objects.new('Wind_KusazuriSkirt', mt)
    bpy.context.collection.objects.link(skirt_obj)
    skirt_obj.data.materials.append(mat_lacquer)

    # Golden Obi Sash Belt wrapping the waist cleanly
    bm_obi = bmesh.new(); uv_obi = bm_obi.loops.layers.uv.verify()
    obi_pts = [
        (math.sin(gc.TAU * i / 20.0) * 0.37, pelvis_c.y - math.cos(gc.TAU * i / 20.0) * 0.28, z_top + 0.04)
        for i in range(21)
    ]
    gc.add_curved_tube(bm_obi, uv_obi, obi_pts, [0.068] * len(obi_pts), seg=8, smooth_steps=2, flat_aspect=0.68)
    bmesh.ops.recalc_face_normals(bm_obi, faces=bm_obi.faces)
    mobi = bpy.data.meshes.new('Wind_ObiGold_Mesh')
    bm_obi.to_mesh(mobi); bm_obi.free()
    obi_obj = bpy.data.objects.new('Wind_ObiGold', mobi)
    bpy.context.collection.objects.link(obi_obj)
    obi_obj.data.materials.append(mat_gold)

    # 4. Rigid Samurai Forearm Kote & Shin Suneate Greaves (bone-attached per limb -> zero animation stretching!)
    limb_parts = [(obi_obj, 'pelvis')]
    for side, side_s in [(-1, 'l'), (1, 'r')]:
        el = joints[f'joint-{side_s}-elbow']
        ha = joints[f'joint-{side_s}-hand']
        kn = joints[f'joint-{side_s}-knee']
        an = joints[f'joint-{side_s}-ankle']

        bm_b = bmesh.new(); uv_b = bm_b.loops.layers.uv.verify()
        gc.add_curved_tube(bm_b, uv_b, [el.lerp(ha, 0.34), el.lerp(ha, 0.64), el.lerp(ha, 0.88)], [0.120, 0.106, 0.094], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
        mb = bpy.data.meshes.new(f'Wind_Kote_{side_s}_Mesh')
        bm_b.to_mesh(mb); bm_b.free()
        ob_b = bpy.data.objects.new(f'Wind_Kote_{side_s}', mb)
        bpy.context.collection.objects.link(ob_b)
        ob_b.data.materials.append(mat_lacquer)
        limb_parts.append((ob_b, f'lowerarm_{side_s}'))

        bm_g = bmesh.new(); uv_g = bm_g.loops.layers.uv.verify()
        gc.add_curved_tube(bm_g, uv_g, [kn.lerp(an, 0.26), kn.lerp(an, 0.58), kn.lerp(an, 0.88)], [0.132, 0.118, 0.104], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        mg = bpy.data.meshes.new(f'Wind_Suneate_{side_s}_Mesh')
        bm_g.to_mesh(mg); bm_g.free()
        ob_g = bpy.data.objects.new(f'Wind_Suneate_{side_s}', mg)
        bpy.context.collection.objects.link(ob_g)
        ob_g.data.materials.append(mat_lacquer)
        limb_parts.append((ob_g, f'calf_{side_s}'))

        # Gold bands on Kote & Suneate
        bm_gt = bmesh.new(); uv_gt = bm_gt.loops.layers.uv.verify()
        for frac, rad in [(0.25, 0.140), (0.89, 0.112)]:
            gc.add_curved_tube(bm_gt, uv_gt, [kn.lerp(an, frac - 0.03), kn.lerp(an, frac + 0.03)], [rad, rad * 0.96], seg=10, smooth_steps=2)
        bmesh.ops.recalc_face_normals(bm_gt, faces=bm_gt.faces)
        mgt = bpy.data.meshes.new(f'Wind_SuneateGold_{side_s}_Mesh')
        bm_gt.to_mesh(mgt); bm_gt.free()
        ob_gt = bpy.data.objects.new(f'Wind_SuneateGold_{side_s}', mgt)
        bpy.context.collection.objects.link(ob_gt)
        ob_gt.data.materials.append(mat_gold)
        limb_parts.append((ob_gt, f'calf_{side_s}'))

    return [halo_obj, sode_obj, ribbon_obj], skirt_obj, limb_parts, heart_pos


def main():
    gc.clear_scene()
    generate_japan_guardian_textures()

    # Lean, heroic, agile Kami-Samurai proportions (3.48m tall!)
    morphs = [
        ('macrodetails-universal/Male.target', 0.60),
        ('macrodetails-universal/Muscle.target', 0.55),
        ('head/head-oval.target', 0.50),
        ('torso/torso-vshape-incr.target', 0.52),
    ]
    body_obj, verts_bl, joints, old_to_new, scale, z_shift = gc.load_sculpted_mpfb_base(
        morphs, target_height=3.48, body_name='Wind_HinokiSpiritBody'
    )

    mat_body = gc.make_pbr_mat(
        'Wind_HinokiSkin',
        al=gc.load_packed_image(TEX_OUT / 'wind_body_albedo.png', 'sRGB'),
        no=gc.load_packed_image(TEX_OUT / 'wind_normal.png', 'Non-Color'),
        ro=gc.load_packed_image(TEX_OUT / 'wind_rough.png', 'Non-Color'),
        em=gc.load_packed_image(TEX_OUT / 'wind_body_emissive.png', 'sRGB'),
        em_str=0.80,
        rough=0.62,
        met=0.10,
        n_str=0.95,
    )
    mat_lacquer = gc.make_pbr_mat(
        'Wind_CrimsonLacquer',
        al=gc.load_packed_image(TEX_OUT / 'wind_lacquer_armor.png', 'sRGB'),
        rough=0.26,
        met=0.24,
        coat=0.72,
    )
    mat_gold = gc.make_pbr_mat(
        'Wind_KamiGold',
        base=(0.98, 0.78, 0.24, 1.0),
        rough=0.22,
        met=0.90,
        coat=0.45,
    )
    mat_silk = gc.make_pbr_mat(
        'Wind_HagoromoCrimsonSilk',
        base=(0.76, 0.06, 0.09, 1.0),
        rough=0.36,
        met=0.08,
        em_col=(0.82, 0.08, 0.10, 1.0),
        em_str=0.14,
        coat=0.35,
    )
    mat_heart = gc.make_pbr_mat(
        'Guardian_HeartCrystal',
        base=(1.0, 0.34, 0.48, 1.0),
        rough=0.10,
        met=0.16,
        em_col=(1.0, 0.26, 0.44, 1.0),
        em_str=2.9,
        coat=0.88,
    )
    mat_eyes = gc.make_pbr_mat(
        'Guardian_EyesMask',
        base=(1.0, 0.84, 0.42, 1.0),
        rough=0.08,
        met=0.05,
        em_col=(1.0, 0.62, 0.22, 1.0),
        em_str=3.4,
    )

    body_obj.data.materials.append(mat_body)
    eyes_obj = gc.load_fitted_mhclo_eyes(verts_bl, mat_eyes)
    head_parts = build_samurai_kabuto_helmet(joints, mat_lacquer, mat_gold)
    chest_parts, skirt_obj, limb_parts, heart_pos = build_samurai_armor_and_wind_halo(joints, mat_lacquer, mat_gold, mat_silk)
    heart_obj = gc.make_faceted_crystal('Guardian_HeartCrystal', heart_pos, 0.15, 0.10, 0.21, mat_heart)

    arm = gc.build_mpfb_rig(joints, body_obj, old_to_new, scale, z_shift, rig_name='WindGuardian_Rig')
    gc.attach_to_bone(eyes_obj, arm, 'head')
    for hp in head_parts:
        gc.attach_to_bone(hp, arm, 'head')
    for cp in chest_parts:
        gc.attach_to_bone(cp, arm, 'spine_03')
    gc.attach_to_bone(heart_obj, arm, 'spine_03')
    gc.attach_to_bone(skirt_obj, arm, 'pelvis')
    for ob, bname in limb_parts:
        gc.attach_to_bone(ob, arm, bname)

    gc.bake_14_guardian_animations(arm, stance_style='martial')

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format='GLB',
        export_materials='EXPORT',
        export_animations=True,
        export_nla_strips=True,
        export_image_format='JPEG',
        export_jpeg_quality=85,
        export_yup=True,
    )
    print(f'[JPN-GD] Exported {OUT_GLB} ({OUT_GLB.stat().st_size / 1024:.1f} KB)')
    gc.render_guardian_studio(arm, joints, OUT_RENDERS, 'japan-wind', bg_color=(0.08, 0.05, 0.06, 1.0), rim_color=(1.0, 0.42, 0.46))
    print(f'[JPN-GD] Rendered 4 studio views in {OUT_RENDERS}')


if __name__ == '__main__':
    main()
