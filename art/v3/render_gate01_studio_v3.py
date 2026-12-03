"""Renders de estudio Cycles reais para GATE 01 / OS-TVX-003 (Secao 28).
Gera em docs/validation/os-tvx-003/renders/:
- iara_v3_front.jpg, iara_v3_back.jpg, iara_v3_profile.jpg
- iara_v3_face_close.jpg, iara_v3_hair_close.jpg, iara_v3_outfit_close.jpg
- guardian_roots_v3_front.jpg, guardian_roots_v3_threequarter.jpg, guardian_roots_v3_back.jpg
- guardian_sunstone_v3.jpg, guardian_wind_v3.jpg, guardian_coral_v3.jpg, guardian_frost_v3.jpg, guardian_astral_v3.jpg
- beijaluz_v3_studio.jpg

Uso: blender -b -P art/v3/render_gate01_studio_v3.py
"""
import bpy
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path.cwd()
OUT_DIR = ROOT / 'docs' / 'validation' / 'os-tvx-003' / 'renders'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_studio(res=(768, 768), samples=24, bg=(0.14, 0.22, 0.20, 1.0)):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    scene.view_settings.exposure = 0.25

    world = bpy.data.worlds.new('StudioWorldV3')
    scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get('Background')
    if bg_node:
        bg_node.inputs[0].default_value = bg
        bg_node.inputs[1].default_value = 0.85

    # Warm sunlight key + cool sky fill + crisp rim light
    for name, loc, energy, color, size in [
        ('KeySun', (3.4, -4.2, 4.6), 420, (1.0, 0.94, 0.82), 2.4),
        ('FillSky', (-3.8, -2.5, 2.8), 165, (0.76, 0.92, 1.0), 3.0),
        ('RimGlow', (0.2, 4.2, 3.8), 240, (0.82, 1.0, 0.95), 2.0),
    ]:
        ldata = bpy.data.lights.new(name, type='AREA')
        ldata.energy = energy
        ldata.color = color
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = Vector(loc)
        direction = Vector((0, 0, 1.2)) - lobj.location
        lobj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.collection.objects.link(lobj)

    cam_data = bpy.data.cameras.new('StudioCam')
    cam_data.lens = 50.0
    cam = bpy.data.objects.new('StudioCam', cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    return cam


def shoot(cam, loc, target, out_name, lens=50.0):
    cam.data.lens = lens
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.render.filepath = str(OUT_DIR / out_name)
    bpy.ops.render.render(write_still=True)
    print(f'[RENDER V3] {out_name}')


def render_glb(glb_path, shots, bg=(0.14, 0.22, 0.20, 1.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    cam = setup_studio(res=(768, 768), samples=20, bg=bg)
    for loc, target, name, lens in shots:
        shoot(cam, loc, target, name, lens=lens)


def main():
    f2 = ROOT / 'public' / 'assets' / 'forest-v2'
    v3g = ROOT / 'public' / 'assets' / 'v3' / 'guardians'

    # 1. Iara V3 — 6 mandatory angles (glTF imported faces -Y in Blender!)
    render_glb(
        f2 / 'explorer.glb',
        [
            ((0.0, -3.05, 1.02), (0.0, 0.0, 0.92), 'iara_v3_front.jpg', 50.0),
            ((0.0, 3.05, 1.02), (0.0, 0.0, 0.92), 'iara_v3_back.jpg', 50.0),
            ((2.95, -0.35, 1.02), (0.0, 0.0, 0.92), 'iara_v3_profile.jpg', 50.0),
            ((0.06, -0.82, 1.56), (0.0, 0.0, 1.54), 'iara_v3_face_close.jpg', 70.0),
            ((-0.85, 0.82, 1.48), (0.0, 0.0, 1.42), 'iara_v3_hair_close.jpg', 58.0),
            ((0.42, -1.42, 1.06), (0.0, 0.0, 1.02), 'iara_v3_outfit_close.jpg', 55.0),
        ],
        bg=(0.18, 0.28, 0.22, 1.0),
    )

    # 2. Guardian of Roots V3 — front, 3/4, back
    render_glb(
        f2 / 'guardian.glb',
        [
            ((0.0, -6.8, 2.75), (0.0, 0.0, 2.55), 'guardian_roots_v3_front.jpg', 46.0),
            ((4.6, -5.2, 2.95), (0.0, 0.0, 2.55), 'guardian_roots_v3_threequarter.jpg', 46.0),
            ((0.0, 6.8, 2.75), (0.0, 0.0, 2.55), 'guardian_roots_v3_back.jpg', 46.0),
        ],
        bg=(0.08, 0.16, 0.16, 1.0),
    )

    # 3. Other 5 Guardian Family Archetypes (true front 3/4 view!)
    for arch, bg in [
        ('sunstone', (0.28, 0.18, 0.10, 1.0)),
        ('wind', (0.24, 0.10, 0.12, 1.0)),
        ('coral', (0.06, 0.22, 0.30, 1.0)),
        ('frost', (0.10, 0.18, 0.28, 1.0)),
        ('astral', (0.06, 0.08, 0.18, 1.0)),
    ]:
        render_glb(
            v3g / f'guardian-{arch}.glb',
            [((2.4, -6.2, 2.7), (0.0, 0.0, 2.45), f'guardian_{arch}_v3.jpg', 46.0)],
            bg=bg,
        )

    # 4. Beija-luz V3
    render_glb(
        f2 / 'spirit.glb',
        [((1.15, -0.65, 0.32), (0.0, 0.12, 0.06), 'beijaluz_v3_studio.jpg', 55.0)],
        bg=(0.06, 0.14, 0.22, 1.0),
    )


if __name__ == '__main__':
    main()
