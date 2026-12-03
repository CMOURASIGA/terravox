"""Utilitarios V3 (OS-TVX-003) estendendo common_pbr.py com unificacao de malhas
para reducao drastica de draw calls (preserving 100% PBR, UVs, materials and vertex groups).
"""
import bpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / 'art' / 'v2'))
from common_pbr import (
    ROOT,
    TEX_CC0,
    OUT_TEX_DIR,
    reset_scene as _reset_v2,
    srgb_to_linear,
    make_pbr_material,
    make_image_pbr_material,
    set_smooth,
    apply_box_uv,
    create_organic_tube_mesh,
    create_sculpted_rock,
    create_bromeliad_cluster,
    assign_smooth_weights,
)

SRC_BLEND_V3 = ROOT / 'art' / 'v3' / 'sources'
OUT_FOREST_V2 = ROOT / 'public' / 'assets' / 'forest-v2'
OUT_V3_ROOT = ROOT / 'public' / 'assets' / 'v3'


def reset_scene_v3():
    _reset_v2()
    SRC_BLEND_V3.mkdir(parents=True, exist_ok=True)
    OUT_FOREST_V2.mkdir(parents=True, exist_ok=True)
    (OUT_V3_ROOT / 'guardians').mkdir(parents=True, exist_ok=True)
    (OUT_V3_ROOT / 'biomes').mkdir(parents=True, exist_ok=True)


def join_meshes(objs, joined_name, rig_obj=None):
    """Une uma lista de objetos MESH em um unico objeto multi-material preservando
    vertex groups, transformacoes de mundo e modificador Armature (se informado).
    Reduz dezenas/centenas de draw calls para 1 draw call por material!
    """
    mesh_objs = [o for o in objs if o is not None and o.type == 'MESH' and o.name in bpy.data.objects]
    if not mesh_objs:
        return None
    if len(mesh_objs) == 1:
        target = mesh_objs[0]
        target.name = joined_name
    else:
        bpy.ops.object.select_all(action='DESELECT')
        # Apply transforms before join so world positions bake cleanly
        for o in mesh_objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = mesh_objs[0]
        try:
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        except Exception:
            pass
        bpy.ops.object.join()
        target = bpy.context.view_layer.objects.active
        target.name = joined_name

    if rig_obj is not None:
        target.parent = rig_obj
        # Ensure single clean Armature modifier
        for mod in list(target.modifiers):
            if mod.type == 'ARMATURE':
                target.modifiers.remove(mod)
        mod = target.modifiers.new('Armature', 'ARMATURE')
        mod.object = rig_obj
    return target


def export_v3(name, target_paths, save_blend=True, export_animations=True):
    """Empacota texturas, salva .blend editavel em art/v3/sources/ e exporta GLB
    para um ou mais caminhos de destino."""
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass
    if save_blend:
        blend_path = SRC_BLEND_V3 / f'{name}.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    if isinstance(target_paths, (str, Path)):
        target_paths = [Path(target_paths)]
    else:
        target_paths = [Path(p) for p in target_paths]

    first = target_paths[0]
    first.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(first),
        export_format='GLB',
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='JPEG',
        export_jpeg_quality=82,
        export_animations=export_animations,
        export_animation_mode='NLA_TRACKS' if export_animations else 'ACTIONS',
        export_force_sampling=True,
        export_optimize_animation_size=True,
    )
    data = first.read_bytes()
    for extra in target_paths[1:]:
        extra.parent.mkdir(parents=True, exist_ok=True)
        extra.write_bytes(data)
    print(f'[EXPORT V3] {first.name}: {len(data) / 1024:.1f} KB (copies: {len(target_paths)})')
    return first
