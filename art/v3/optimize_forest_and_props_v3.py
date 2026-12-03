"""Floresta do Brasil V3 (Refs 04 & 05) + Unificacao de Malhas (OS-TVX-003).
1. Enriquece a Floresta do Brasil com ruinas monumentais abraçadas por raizes,
   arco de pedra natural com ponte sobre a lagoa turquesa, degraus de pedra dourada
   ao sol e materiais mais vibrantes/luminosos, unificando os 372 objetos em
   1 unico objeto multi-material (~11 draw calls — queda de 97%!).
2. Unifica tambem portal.glb, spring.glb e flora CC0 para InstancedMesh.

Uso: blender -b -P art/v3/optimize_forest_and_props_v3.py
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector, Euler

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
sys.path.insert(0, str(Path.cwd() / 'art' / 'v3'))
import build_forest_v2 as bf2
from common_v3 import (
    OUT_FOREST_V2,
    SRC_BLEND_V3,
    make_pbr_material,
    apply_box_uv,
    create_organic_tube_mesh,
    create_sculpted_rock,
    join_meshes,
    export_v3,
)


def make_stone_arch(name, center_three, span, height, thickness, mat_stone, mat_root):
    """Arco de pedra monumental coberto por raizes gigantes (Refs 04 & 05!)."""
    cx, cz = center_three
    base_z = bf2.sample_terrain_height(cx, cz)
    cy = -cz
    pts = [(cx - span * 0.5, cy, base_z - 0.5), (cx - span * 0.5, cy, base_z + height * 0.52)]
    for i in range(13):
        a = math.pi * (1.0 - i / 12.0)
        pts.append((cx + math.cos(a) * span * 0.5, cy, base_z + height * 0.52 + math.sin(a) * span * 0.45))
    pts.append((cx + span * 0.5, cy, base_z + height * 0.52))
    pts.append((cx + span * 0.5, cy, base_z - 0.5))
    arch = create_organic_tube_mesh(name, pts, [thickness] * len(pts), segments=10, noise_amp=0.14, noise_freq=2.2)
    arch.data.materials.append(mat_stone)

    # Living roots draping over the ruin arch (Ref 04!)
    root_objs = [arch]
    for ri in range(3):
        off = (ri - 1) * 1.4
        rpts = [
            (cx + off - 1.2, cy - 0.6, base_z + height * 0.92),
            (cx + off, cy - 0.3, base_z + height * 0.68),
            (cx + off + 0.6, cy + 0.3, base_z + height * 0.30),
            (cx + off + 1.1, cy + 0.4, base_z - 0.3),
        ]
        rt = create_organic_tube_mesh(f'{name}_Root_{ri}', rpts, [0.24, 0.20, 0.16, 0.10], segments=7, noise_amp=0.04)
        rt.data.materials.append(mat_root)
        root_objs.append(rt)
    return root_objs


def build_forest_v3_unified():
    # Open the V2 forest source or rebuild fresh, then enrich with Ref 04/05 monumental ruins + brighten + join!
    v2_blend = Path.cwd() / 'art' / 'v2' / 'sources' / 'environment.blend'
    if v2_blend.exists():
        bpy.ops.wm.open_mainfile(filepath=str(v2_blend))
    else:
        bf2.build_forest()

    # Brighten ground & moss materials slightly so sunlit tropical forest matches Ref 04/05 warmth!
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == 'MIX' and node.data_type == 'RGBA':
                c = node.inputs['B'].default_value
                # Lift shadowed albedo subtly for vibrant sunlit Kena-style readability
                node.inputs['B'].default_value = (min(1.0, c[0] * 1.24), min(1.0, c[1] * 1.28), min(1.0, c[2] * 1.18), 1.0)
            elif node.type == 'BSDF_PRINCIPLED' and not node.inputs['Base Color'].is_linked:
                c = node.inputs['Base Color'].default_value
                node.inputs['Base Color'].default_value = (min(1.0, c[0] * 1.22), min(1.0, c[1] * 1.26), min(1.0, c[2] * 1.16), 1.0)

    mat_ruin = make_pbr_material('ForestV3_RuinStone_PBR', tex_id='dark_rock', base_hex='#8A9284', tint_strength=0.45, roughness=0.78, normal_strength=0.90, uv_scale=(1.5, 1.5))
    mat_gold_step = make_pbr_material('ForestV3_SunStep_PBR', tex_id='dark_rock', base_hex='#C8AA74', tint_strength=0.62, roughness=0.72, normal_strength=0.75, uv_scale=(2.0, 2.0))
    mat_root = make_pbr_material('ForestV3_GiantRoot_PBR', tex_id='bark_brown_01', base_hex='#78563A', tint_strength=0.35, roughness=0.84, normal_strength=0.9)

    # Ref 04 & 05: Monumental stone bridge arch over the stream/lagoon & canyon temple ruins wrapped in giant roots!
    make_stone_arch('V3_LagoonArch', (11.2, -5.0), 8.2, 7.6, 0.95, mat_ruin, mat_root)
    make_stone_arch('V3_WestTempleArch', (-13.5, -5.0), 6.4, 6.2, 0.80, mat_ruin, mat_root)

    # Sunlit golden stone steps leading up toward Mirante & Portal Sanctuary (Ref 05!)
    for idx in range(6):
        sz = -21.5 - idx * 1.1
        bh = bf2.sample_terrain_height(0.0, sz)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= 4.6
            v.co.y *= 1.15
            v.co.z *= 0.32
        m = bpy.data.meshes.new(f'V3_SunStep_{idx}')
        bm.to_mesh(m)
        bm.free()
        o = bpy.data.objects.new(f'V3_SunStep_{idx}', m)
        o.location = Vector((0.0, -sz, bh + 0.10))
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat_gold_step)
        apply_box_uv(o, 0.6)

    # Flanking ancient ruined sanctuary pillars embraced by roots (Ref 04!)
    for side in (-1, 1):
        for py_t in [8.0, -2.0, -24.5]:
            px = side * (9.2 if py_t > -15 else 6.8)
            bh = bf2.sample_terrain_height(px, py_t)
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            for v in bm.verts:
                v.co.x *= 1.55
                v.co.y *= 1.55
                v.co.z *= 5.6
            m = bpy.data.meshes.new(f'V3_RuinPillar_{side}_{py_t}')
            bm.to_mesh(m)
            bm.free()
            o = bpy.data.objects.new(f'V3_RuinPillar_{side}_{py_t}', m)
            o.location = Vector((px, -py_t, bh + 2.4))
            o.rotation_euler = Euler((0.04 * side, -0.03, 0.15 * side))
            bpy.context.collection.objects.link(o)
            o.data.materials.append(mat_ruin)
            apply_box_uv(o, 0.5)

    # JOIN ALL MESHES INTO ONE SINGLE MULTI-MATERIAL MESH (380 draw calls -> ~13 draw calls!!)
    all_meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    print(f'[FOREST V3] Joining {len(all_meshes)} meshes into 1 unified multi-material mesh...')
    join_meshes(all_meshes, 'ForestBrazil_V3_Unified')
    export_v3('environment_v3', [OUT_FOREST_V2 / 'environment.glb'], save_blend=True, export_animations=False)


def unify_static_glb(glb_path: Path, joined_name: str):
    """Imports a static GLB, joins all meshes into 1 multi-material mesh, and re-exports."""
    if not glb_path.exists():
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if len(meshes) <= 1:
        print(f'[UNIFY] {glb_path.name} already unified ({len(meshes)} mesh)')
        return
    print(f'[UNIFY] {glb_path.name}: joining {len(meshes)} meshes -> 1')
    join_meshes(meshes, joined_name)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format='GLB',
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=82,
        export_animations=False,
    )


def main():
    build_forest_v3_unified()
    # Also unify static props & CC0 botanical assets so InstancedMesh uses 1 draw call per species!
    unify_static_glb(OUT_FOREST_V2 / 'portal.glb', 'Portal_V3_Unified')
    unify_static_glb(OUT_FOREST_V2 / 'spring.glb', 'Spring_V3_Unified')
    unify_static_glb(OUT_FOREST_V2 / 'nature' / 'fern_02.glb', 'Fern_CC0_Unified')
    unify_static_glb(OUT_FOREST_V2 / 'nature' / 'pine_roots.glb', 'Roots_CC0_Unified')
    unify_static_glb(OUT_FOREST_V2 / 'cc0' / 'anthurium_botany_01.glb', 'Anthurium_CC0_Unified')
    unify_static_glb(OUT_FOREST_V2 / 'cc0' / 'calathea_orbifolia_01.glb', 'Calathea_CC0_Unified')
    print('[OPTIMIZE V3] Forest + static props + CC0 botanical meshes unified!')


if __name__ == '__main__':
    main()
