"""Otimiza modelos naturais CC0-1.0 baixados do Poly Haven em GLBs leves PBR para instancing.
Uso: blender -b -P art/v2/optimize_cc0_nature.py
"""
import bpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from common_pbr import reset_scene, MOD_CC0, OUT_GLB_DIR

OUT_CC0 = OUT_GLB_DIR / 'cc0'
OUT_CC0.mkdir(parents=True, exist_ok=True)

TARGETS = [
    ('jacaranda_tree', 0.14, 512),
    ('island_tree_01', 0.18, 512),
    ('anthurium_botany_01', 0.35, 512),
    ('calathea_orbifolia_01', 0.38, 512),
    ('dead_tree_trunk', 0.25, 512),
]


def downscale_images(max_size):
    for img in bpy.data.images:
        if not img.has_data:
            try:
                img.pack()
            except Exception:
                continue
        w, h = img.size
        if w > max_size or h > max_size:
            scale = max_size / max(w, h)
            nw = max(64, int(round(w * scale)))
            nh = max(64, int(round(h * scale)))
            try:
                img.scale(nw, nh)
            except Exception:
                pass


for asset_id, decimate_ratio, max_tex in TARGETS:
    gltf_path = MOD_CC0 / asset_id / f'{asset_id}_1k.gltf'
    if not gltf_path.exists():
        print(f'[SKIP] {asset_id}: {gltf_path} not found')
        continue
    reset_scene()
    bpy.ops.import_scene.gltf(filepath=str(gltf_path))
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    total_before = sum(len(o.data.polygons) for o in meshes)
    for obj in meshes:
        if len(obj.data.polygons) > 1200 and decimate_ratio < 0.99:
            mod = obj.modifiers.new('Decimate', 'DECIMATE')
            mod.ratio = decimate_ratio
            bpy.context.view_layer.objects.active = obj
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        for p in obj.data.polygons:
            p.use_smooth = True

    downscale_images(max_tex)
    total_after = sum(len(o.data.polygons) for o in meshes)
    out_path = OUT_CC0 / f'{asset_id}.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format='GLB',
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=76,
    )
    print(f'[CC0-OPT] {asset_id}: {total_before} -> {total_after} polys | {out_path.stat().st_size / 1024:.1f} KB')
