#!/usr/bin/env python3
"""Otimiza modelos fotogrametricos reais CC0-1.0 (Poly Haven) para GLBs enxutos,
centralizados na base (z=0) e prontos para THREE.InstancedMesh na Floresta do Brasil!
  - island_tree_01 (arvore tropical fotogrametrica) -> cc0_island_tree.glb
  - jacaranda_tree (jacaranda brasileiro fotogrametrico) -> cc0_jacaranda_tree.glb
  - coastal_cliff_01 & coastal_cliff_02 (falesias rochosas naturais!) -> cc0_cliff_01.glb / cc0_cliff_02.glb
  - rock_moss_set_01 (rochas reais cobertas de musgo) -> cc0_moss_rock.glb
  - shrub_01 (arbusto natural organico) -> cc0_shrub.glb
  - grass_medium_01 (tufos de capim real) -> cc0_grass_tuft.glb
  - pachira_aquatica_01 (munguba / castanheira brasileira tropical) -> cc0_pachira.glb
"""
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent.parent
CC0_V2 = ROOT / 'art/v2/models-cc0'
CC0_1B = ROOT / 'art/phase1b/cc0'
OUT_DIR = ROOT / 'public/assets/forest-v2/nature'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def optimize_gltf(src_gltf: Path, out_glb: Path, target_tris: int, target_height=None, max_tex=512, select_largest_only=False, keep_leaf_alpha=True):
    if not src_gltf.exists():
        print(f'[SKIP] Missing {src_gltf}')
        return
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=str(src_gltf))
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if not meshes:
        print(f'[SKIP] No meshes in {src_gltf}')
        return

    # Apply transforms cleanly
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Optionally pick the 1 largest hero rock/shrub from a multi-variant set (so InstancedMesh places 1 clean hero!)
    if select_largest_only and len(meshes) > 1:
        def bbox_vol(obj):
            pts = [obj.matrix_world @ Vector(b) for b in obj.bound_box]
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            return (max(xs) - min(xs)) * (max(ys) - min(ys)) * (max(zs) - min(zs))
        meshes.sort(key=bbox_vol, reverse=True)
        for extra in meshes[1:]:
            bpy.data.objects.remove(extra, do_unlink=True)
        meshes = [meshes[0]]

    # Join all remaining parts into a SINGLE multi-material mesh (so InstancedMultiMeshSpecies uses 1 instancedMesh per material!)
    if len(meshes) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
        obj = bpy.context.view_layer.objects.active
    else:
        obj = meshes[0]
        bpy.context.view_layer.objects.active = obj

    # Remove empty parent objects
    for o in list(bpy.context.scene.objects):
        if o != obj:
            bpy.data.objects.remove(o, do_unlink=True)
    obj.parent = None

    # Center XY and sit bottom at Z = 0, optionally normalize height!
    pts = [Vector(b) for b in obj.bound_box]
    min_x, max_x = min(p.x for p in pts), max(p.x for p in pts)
    min_y, max_y = min(p.y for p in pts), max(p.y for p in pts)
    min_z, max_z = min(p.z for p in pts), max(p.z for p in pts)
    cx, cy = (min_x + max_x) * 0.5, (min_y + max_y) * 0.5
    h = max(1e-4, max_z - min_z)
    scale_f = (target_height / h) if target_height else 1.0
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * scale_f, (v.co.y - cy) * scale_f, (v.co.z - min_z) * scale_f))
    obj.data.update()

    # Decimate cleanly while preserving UVs and material boundaries!
    cur_tris = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    if cur_tris > target_tris:
        ratio = max(0.004, min(1.0, target_tris / float(cur_tris)))
        mod = obj.modifiers.new('Decimate', 'DECIMATE')
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier='Decimate')

    # Resize large embedded textures so GLBs stay lean & fast offline
    for img in bpy.data.images:
        w, h_i = img.size[0], img.size[1]
        if w > max_tex or h_i > max_tex:
            scale_t = max_tex / float(max(w, h_i))
            img.scale(max(64, int(w * scale_t)), max(64, int(h_i * scale_t)))
        try:
            img.pack()
        except Exception:
            pass

    # Ensure foliage materials render double-sided with clean alpha cutout (no black leaf backs!)
    if keep_leaf_alpha:
        for mat in obj.data.materials:
            if not mat or not mat.use_nodes:
                continue
            mn = mat.name.lower()
            if any(k in mn for k in ('leaf', 'leaves', 'foliage', 'grass', 'shrub', 'branch', 'plant', 'frond')):
                mat.use_backface_culling = False
                if mat.blend_method == 'BLEND':
                    mat.blend_method = 'CLIP'
                    mat.alpha_threshold = 0.35

    final_tris = sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb),
        export_format='GLB',
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=82,
        export_yup=True,
    )
    print(f'[OPT] {out_glb.name}: {cur_tris} -> {final_tris} tris | {out_glb.stat().st_size / 1024:.1f} KB')


def main():
    jobs = [
        # Real photogrammetric tropical & Brazilian trees (already on disk!)
        (CC0_V2 / 'island_tree_01/island_tree_01_1k.gltf', OUT_DIR / 'cc0_island_tree.glb', 16000, 11.5, 512, False),
        (CC0_V2 / 'jacaranda_tree/jacaranda_tree_1k.gltf', OUT_DIR / 'cc0_jacaranda_tree.glb', 18000, 12.2, 512, False),
        # Real photogrammetric towering natural rock cliffs (NO MORE BRICK WALLS!)
        (CC0_1B / 'coastal_cliff_01/coastal_cliff_01_1k.gltf', OUT_DIR / 'cc0_cliff_01.glb', 7000, 14.0, 1024, False),
        (CC0_1B / 'coastal_cliff_02/coastal_cliff_02_1k.gltf', OUT_DIR / 'cc0_cliff_02.glb', 7000, 13.5, 1024, False),
        # Real photogrammetric mossy boulders, shrubs, grass tufts & Brazilian tropical foliage!
        (CC0_1B / 'rock_moss_set_01/rock_moss_set_01_1k.gltf', OUT_DIR / 'cc0_moss_rock.glb', 4500, 2.2, 512, True),
        (CC0_1B / 'shrub_01/shrub_01_1k.gltf', OUT_DIR / 'cc0_shrub.glb', 5500, 1.85, 512, True),
        (CC0_1B / 'grass_medium_01/grass_medium_01_1k.gltf', OUT_DIR / 'cc0_grass_tuft.glb', 3000, 0.78, 512, True),
        (CC0_1B / 'pachira_aquatica_01/pachira_aquatica_01_1k.gltf', OUT_DIR / 'cc0_pachira.glb', 6500, 3.6, 512, False),
    ]
    for args in jobs:
        out_p = args[1]
        if out_p.exists() and out_p.stat().st_size < 3_500_000 and out_p.stat().st_size > 50_000:
            print(f'[OPT] Skipping already lean {out_p.name} ({out_p.stat().st_size / 1024:.1f} KB)')
            continue
        optimize_gltf(*args)


if __name__ == '__main__':
    main()
