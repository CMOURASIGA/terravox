"""Renderiza capturas de estudio Cycles/CPU dos assets reais V2 (GATE 02 - Secao 27).
Gera:
- iara_front.png, iara_back.png, iara_profile.png, iara_face_close.png, iara_outfit_close.png
- guardian_front.png, guardian_threequarter.png, guardian_back.png
- beijaluz_studio.png, portal_studio.png

Uso: blender -b -P art/v2/render_gate02_studio.py
"""
import bpy
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path.cwd()
GLB_DIR = ROOT / 'public' / 'assets' / 'forest-v2'
OUT_DIR = ROOT / 'docs' / 'validation' / 'os-tvx-002' / 'renders'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_studio_scene(bg_color=(0.14, 0.19, 0.18, 1.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 90
    scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    scene.view_settings.exposure = 0.25

    world = bpy.data.worlds.new('StudioWorld')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = bg_color
    bg.inputs['Strength'].default_value = 0.65

    # Warm key sun + cool rim light + soft fill
    for name, energy, color, loc, rot in [
        ('KeySun', 3.4, (1.0, 0.93, 0.80), (4, -5, 6), (0.85, 0.1, 0.55)),
        ('FillArea', 95.0, (0.72, 0.88, 1.0), (-4.2, -3.5, 3.2), (1.1, 0.0, -0.85)),
        ('RimArea', 130.0, (0.65, 1.0, 0.95), (2.2, 4.5, 3.8), (1.1, 0.0, 2.55)),
    ]:
        ltype = 'SUN' if 'Sun' in name else 'AREA'
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == 'AREA':
            ld.size = 2.8
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = rot
        bpy.context.collection.objects.link(lo)

    cam_d = bpy.data.cameras.new('StudioCam')
    cam_d.lens = 52
    cam = bpy.data.objects.new('StudioCam', cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def aim_camera(cam, eye, target, lens=52):
    cam.data.lens = lens
    cam.location = Vector(eye)
    direction = Vector(target) - Vector(eye)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def render_shots(glb_name, shots, bg=(0.14, 0.19, 0.18, 1.0)):
    scene, cam = setup_studio_scene(bg)
    bpy.ops.import_scene.gltf(filepath=str(GLB_DIR / f'{glb_name}.glb'))
    for filename, eye, target, lens in shots:
        aim_camera(cam, eye, target, lens)
        out_path = OUT_DIR / filename
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f'[RENDER] {filename}')


if __name__ == '__main__':
    render_shots('explorer', [
        ('iara_front.jpg', (0.0, -3.0, 1.05), (0.0, 0.0, 0.95), 55),
        ('iara_back.jpg', (0.0, 3.0, 1.08), (0.0, 0.0, 0.96), 55),
        ('iara_profile.jpg', (2.9, -0.35, 1.05), (0.0, 0.0, 0.95), 55),
        ('iara_face_close.jpg', (0.14, -0.78, 1.56), (0.0, -0.02, 1.54), 72),
        ('iara_outfit_close.jpg', (0.48, -1.55, 1.08), (0.02, 0.0, 1.02), 60),
    ], bg=(0.16, 0.20, 0.19, 1.0))

    render_shots('guardian', [
        ('guardian_front.jpg', (0.0, -7.2, 2.35), (0.0, 0.0, 2.10), 48),
        ('guardian_threequarter.jpg', (5.4, -5.6, 2.65), (0.0, 0.0, 2.15), 48),
        ('guardian_back.jpg', (0.8, 7.2, 2.55), (0.0, 0.0, 2.15), 48),
    ], bg=(0.09, 0.14, 0.13, 1.0))

    render_shots('spirit', [
        ('beijaluz_studio.jpg', (0.85, -0.82, 0.22), (0.0, 0.14, 0.04), 56),
    ], bg=(0.08, 0.12, 0.14, 1.0))

    render_shots('portal', [
        ('portal_studio.jpg', (1.8, -10.2, 3.2), (0.0, 0.0, 2.6), 44),
    ], bg=(0.10, 0.15, 0.14, 1.0))
